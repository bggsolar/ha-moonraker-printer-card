"""Slicer details of a print file, read from the file itself.

Some printers run an old Moonraker that does not know OrcaSlicer (e.g. the stock firmware
of the Elegoo Neptune 4) and lists its files without weight, time and material. OrcaSlicer,
PrusaSlicer and SuperSlicer write these values into the last lines of a file, so only
the end of it is downloaded.
"""

from __future__ import annotations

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
TIMEOUT = aiohttp.ClientTimeout(total=15)
FIELDS = ("filament_weight_total", "filament_total", "estimated_time", "filament_type")

_LINE = re.compile(r"^; ?([a-z][a-z \[\]()_0-9]*?) = (.+?)\s*$", re.MULTILINE)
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


async def async_details(hass: HomeAssistant, moonraker: Mapping[str, Any], filename: str) -> dict[str, Any] | None:
    """Details of one file; empty if it has none, None if the printer did not answer."""
    if not moonraker.get("url") or any(part in ("", ".", "..") for part in filename.split("/")):
        return {}
    scheme = "https" if moonraker.get("tls") else "http"
    url = URL(
        f"{scheme}://{moonraker['url']}:{moonraker.get('port') or 7125}/server/files/gcodes/{quote(filename)}",
        encoded=True,
    )
    headers = {"Range": f"bytes=-{TAIL}", "Accept-Encoding": "identity"}
    if moonraker.get("api_key"):
        headers["X-Api-Key"] = moonraker["api_key"]
    try:
        async with async_get_clientsession(hass, verify_ssl=False).get(
            url, headers=headers, timeout=TIMEOUT, allow_redirects=False
        ) as response:
            # Without support for ranges the whole file would come, which can be very large
            size = response.content_length
            if response.status != 206 and not (response.status == 200 and size is not None and size <= TAIL):
                _LOGGER.debug("No details of %s: HTTP %s", filename, response.status)
                return {}
            tail = await response.read()
    except (aiohttp.ClientError, TimeoutError) as err:
        _LOGGER.debug("No details of %s: %s", filename, err)
        return None
    return parse_tail(tail.decode("utf-8", "replace"))
