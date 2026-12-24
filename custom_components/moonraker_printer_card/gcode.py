"""Slicer details, layers and preview of a print file, read from the file itself.

Some printers run an old Moonraker that does not know OrcaSlicer (e.g. the stock firmware
of the Elegoo Neptune 4) and lists its files without weight, time and material. OrcaSlicer,
PrusaSlicer and SuperSlicer write these values into the last lines of a file, so only
the end of it is downloaded. The preview and the number of layers stand at the beginning.
"""

from __future__ import annotations

import base64
import logging
import re
from collections.abc import Mapping
from typing import Any
from urllib.parse import quote

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from yarl import URL

_LOGGER = logging.getLogger(__name__)

TAIL = 128 * 1024  # the settings, which stand next to the values, take up to about 60 KB
HEAD = 256 * 1024  # OrcaSlicer writes a few numbers and then the previews, even before the first move
TIMEOUT = aiohttp.ClientTimeout(total=15)
FIELDS = ("filament_weight_total", "filament_total", "estimated_time", "filament_type")

_LINE = re.compile(r"^; ?([a-z][a-z \[\]()_0-9]*?) = (.+?)\s*$", re.MULTILINE)
_COLON = re.compile(r"^; ?([a-z][a-z _]*?): (.+?)\s*$", re.MULTILINE)
_PREVIEW = re.compile(r"^; (thumbnail(?:_JPG)?) begin (\d{1,4})x(\d{1,4}) \d+\s*$", re.MULTILINE)
_IMAGES = {b"\x89PNG\r\n\x1a\n": "image/png", b"\xff\xd8\xff": "image/jpeg"}
_TIME = re.compile(r"(\d+)\s*([dhms])")
_SECONDS = {"d": 86400, "h": 3600, "m": 60, "s": 1}


def _total(value: str | None) -> float | None:
    """Sum of the values per filament, e.g. "12.5, 3.1"."""
    try:
        total = sum(float(part) for part in (value or "").split(","))
    except ValueError:
        return None
    return round(total, 2) if 0 < total < float("inf") else None


def parse_tail(tail: str) -> dict[str, Any]:
    """Details as Moonraker names them: grams, millimetres, seconds, material."""
    values = dict(_LINE.findall(tail))
    seconds = sum(
        int(count) * _SECONDS[unit]
        for count, unit in _TIME.findall(values.get("estimated printing time (normal mode)", ""))
    )
    details = {
        "filament_weight_total": _total(values.get("filament used [g]")) or _total(values.get("total filament used [g]")),
        "filament_total": _total(values.get("filament used [mm]")),
        "estimated_time": seconds or None,
        "filament_type": values.get("filament_type"),
    }
    return {key: value for key, value in details.items() if value}


def parse_layers(head: str, tail: str) -> dict[str, float]:
    """Height of the first and of all other layers and their number; empty unless all layers are alike."""
    start, end = dict(_COLON.findall(head)), dict(_LINE.findall(tail))
    try:
        layers = {
            "count": int(start.get("total layer number") or end["total layers count"]),
            "first": float(end.get("initial_layer_print_height") or end["first_layer_height"]),
            "height": float(end["layer_height"]),
        }
        top = float(start["max_z_height"])
    except (KeyError, ValueError):
        return {}
    if layers["count"] < 1 or not 0 < layers["height"] < 10 or not 0 < layers["first"] < 10:
        return {}
    # Variable layer heights, or objects printed one after the other: the height does not tell the layer
    expected = layers["first"] + (layers["count"] - 1) * layers["height"]
    return layers if abs(expected - top) < layers["height"] / 2 else {}


def parse_preview(head: str) -> tuple[bytes, str] | None:
    """Largest preview as picture and its type."""
    for found in sorted(_PREVIEW.finditer(head), key=lambda m: -int(m[2]) * int(m[3])):
        end = head.find(f"; {found[1]} end", found.end())
        if end < 0:
            continue
        try:
            picture = base64.b64decode(re.sub(r"[;\s]", "", head[found.end():end]), validate=True)
        except ValueError:
            continue
        for magic, kind in _IMAGES.items():
            if picture.startswith(magic):
                return picture, kind
    return None


def _request(moonraker: Mapping[str, Any], path: str) -> tuple[URL, dict[str, str]]:
    scheme = "https" if moonraker.get("tls") else "http"
    url = URL(f"{scheme}://{moonraker['url']}:{moonraker.get('port') or 7125}{path}", encoded=True)
    return url, {"X-Api-Key": moonraker["api_key"]} if moonraker.get("api_key") else {}


async def _read(
    hass: HomeAssistant, moonraker: Mapping[str, Any], filename: str, part: str, limit: int
) -> str | None:
    """Part of a file; empty if there is none, None if the printer did not answer."""
    if not moonraker.get("url") or any(piece in ("", ".", "..") for piece in filename.split("/")):
        return ""
    url, headers = _request(moonraker, f"/server/files/gcodes/{quote(filename)}")
    headers |= {"Range": f"bytes={part}", "Accept-Encoding": "identity"}
    try:
        async with async_get_clientsession(hass, verify_ssl=False).get(
            url, headers=headers, timeout=TIMEOUT, allow_redirects=False
        ) as response:
            # Without support for ranges the whole file would come, which can be very large
            size = response.content_length
            if response.status != 206 and not (response.status == 200 and size is not None and size <= limit):
                _LOGGER.debug("No details of %s: HTTP %s", filename, response.status)
                return ""
            data = await response.read()
    except (aiohttp.ClientError, TimeoutError) as err:
        _LOGGER.debug("No details of %s: %s", filename, err)
        return None
    return data.decode("utf-8", "replace")


async def async_details(hass: HomeAssistant, moonraker: Mapping[str, Any], filename: str) -> dict[str, Any] | None:
    """Details of one file; empty if it has none, None if the printer did not answer."""
    tail = await _read(hass, moonraker, filename, f"-{TAIL}", TAIL)
    return None if tail is None else parse_tail(tail)


async def async_job(
    hass: HomeAssistant, moonraker: Mapping[str, Any], filename: str
) -> tuple[dict[str, float], tuple[bytes, str] | None] | None:
    """Layers and preview of one file, None if the printer did not answer."""
    head = await _read(hass, moonraker, filename, f"0-{HEAD - 1}", HEAD)
    tail = await _read(hass, moonraker, filename, f"-{TAIL}", TAIL) if head is not None else None
    return None if head is None or tail is None else (parse_layers(head, tail), parse_preview(head))


async def async_height(hass: HomeAssistant, moonraker: Mapping[str, Any]) -> float | None:
    """Height of the nozzle as the slicer planned it, without Z offset; None if unknown."""
    if not moonraker.get("url"):
        return None
    url, headers = _request(moonraker, "/printer/objects/query?gcode_move=gcode_position")
    try:
        async with async_get_clientsession(hass, verify_ssl=False).get(
            url, headers=headers, timeout=TIMEOUT, allow_redirects=False
        ) as response:
            response.raise_for_status()
            return float((await response.json())["result"]["status"]["gcode_move"]["gcode_position"][2])
    except (aiohttp.ClientError, TimeoutError, ValueError, KeyError, IndexError, TypeError) as err:
        _LOGGER.debug("No height: %s", err)
        return None
