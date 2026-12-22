"""Labels designed in Spoolman: read the design and turn it into a drawing for the label printer.

Follows client_v2/src/lib/labels of Spoolman 0.27; sizes there are in millimetres.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util

from .const import DOMAIN

DOTS = 8  # per mm, 203 dpi
MIN_MODULE = 2  # a QR code with smaller dots cannot be read reliably on thermal paper

# File name; as a share of the font size: baseline of the font, correction of its line height
BOLD = ("ppb.ttf", 1.05, -0.12)
NORMAL = ("rbm.ttf", 0.928, 0)
BASELINE = 0.92  # of a line of text in Spoolman
LINE = 1.15
SMALLEST = 0.5  # text that is too long shrinks down to this, then it is cut

# Bytes that fit into QR codes of 21, 25, 29 … modules per side
QR_BYTES = {
    "L": (17, 32, 53, 78, 106, 134, 154, 192, 230, 271),
    "M": (14, 26, 42, 62, 84, 106, 122, 152, 180, 213),
    "Q": (11, 20, 32, 46, 60, 74, 86, 108, 130, 151),
    "H": (7, 14, 24, 34, 44, 58, 64, 84, 98, 119),
}

NUMBERS = {
    "spool.remaining": "remaining_weight",
    "filament.diameter": "diameter",
    "filament.density": "density",
    "filament.weight": "weight",
    "filament.spoolWeight": "spool_weight",
    "filament.price": "price",
    "filament.nozzleTemp": "settings_extruder_temp",
    "filament.bedTemp": "settings_bed_temp",
    "vendor.emptyWeight": "empty_spool_weight",
}
TEXTS = {
    "spool.id": "id",
    "spool.location": "location",
    "spool.lot": "lot_nr",
    "spool.comment": "comment",
    "filament.id": "id",
    "filament.name": "name",
    "filament.material": "material",
    "filament.articleNumber": "article_number",
    "filament.comment": "comment",
    "filament.externalId": "external_id",
    "vendor.name": "name",
    "vendor.comment": "comment",
    "vendor.externalId": "external_id",
}
DATES = {
    "spool.registered": "registered",
    "spool.firstUsed": "first_used",
    "spool.lastUsed": "last_used",
    "filament.registered": "registered",
    "vendor.registered": "registered",
}


def error(key: str, **values: Any) -> HomeAssistantError:
    """Error with a translated message."""
    return HomeAssistantError(
        translation_domain=DOMAIN,
        translation_key=key,
        translation_placeholders={name: str(value) for name, value in values.items()},
    )


async def _get(hass: HomeAssistant, url: str, path: str) -> Any:
    """Read from Spoolman; None if it does not know the item."""
    try:
        async with async_get_clientsession(hass).get(
            f"{url}/api/v1/{path}", timeout=aiohttp.ClientTimeout(total=10)
        ) as response:
            if response.status == 404:
                return None
            response.raise_for_status()
            return await response.json()
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise error("spoolman_unreachable", error=str(err) or type(err).__name__) from err


async def _setting(hass: HomeAssistant, url: str, name: str) -> Any:
    try:
        return json.loads((await _get(hass, url, f"setting/{name}"))["value"])
    except (KeyError, TypeError, ValueError):  # a version of Spoolman without this setting
        return None


async def async_designs(hass: HomeAssistant, url: str) -> dict[str, dict[str, Any]]:
    """Designs for spools by their id; those for filaments have no spool to print."""
    designs = await _setting(hass, url, "label_designs")
    return {
        str(design["id"]): design
        for design in (designs if isinstance(designs, list) else [])
        if isinstance(design, dict) and "id" in design and (design.get("kind") or "spool") == "spool"
    }


def design_name(design: dict[str, Any]) -> str:
    """Name with the size, because the labels in the printer have to match it."""
    size = design.get("label") or {}
    return f"{design.get('name') or design['id']} ({size.get('w', '?')} × {size.get('h', '?')} mm)"


async def async_layout(
    hass: HomeAssistant, url: str, design_id: str, spool_id: int, link_url: str
) -> dict[str, Any]:
    """Print data for a spool, always from the design as it is saved right now."""
    design = (await async_designs(hass, url)).get(design_id)
    if design is None:
        raise error("label_layout_gone")
    spool = await _get(hass, url, f"spool/{spool_id}")
    if spool is None:
        raise error("unknown_spool", spool=spool_id)
    base = str(await _setting(hass, url, "base_url") or link_url).rstrip("/")
    try:
        return draw(design, spool, base)
    except (AttributeError, KeyError, TypeError, ValueError) as err:
        raise error("label_layout_broken", layout=design_name(design)) from err


def _number(value: Any) -> str:
    return "" if value is None else f"{float(value):.2f}".rstrip("0").rstrip(".")


def _date(value: Any) -> str:
    """With the year, which Spoolman leaves out."""
    if not value or (day := dt_util.parse_datetime(str(value))) is None:
        return ""
    if day.tzinfo is None:  # Spoolman stores UTC
        day = day.replace(tzinfo=dt_util.UTC)
    return datetime.strftime(dt_util.as_local(day), "%d.%m.%Y")


def _colors(filament: dict[str, Any]) -> list[str]:
    colors = str(filament.get("multi_color_hexes") or filament.get("color_hex") or "")
    return [color.strip().removeprefix("#") for color in colors.split(",") if color.strip()]


def value_of(path: str, spool: dict[str, Any]) -> str:
    """Value of a field such as `filament.name`; empty if there is none."""
    if path == "filament.vendor.name":
        path = "vendor.name"
    filament = spool.get("filament") or {}
    source = {"spool": spool, "filament": filament, "vendor": filament.get("vendor") or {}}
    entity, _, field = path.partition(".")
    if entity not in source:
        return ""
    item = source[entity]
    if field.startswith("extra."):
        raw = (item.get("extra") or {}).get(field.removeprefix("extra."))
        try:
            raw = json.loads(raw) if isinstance(raw, str) else raw
        except ValueError:
            pass
        if isinstance(raw, bool):
            return str(raw).lower()
        if isinstance(raw, list):
            return ",".join(str(part) for part in raw)
        return "" if raw is None else str(raw)
    if path in NUMBERS:
        return _number(item.get(NUMBERS[path]))
    if path in TEXTS:
        return str(item.get(TEXTS[path]) or "")
    if path in DATES:
        return _date(item.get(DATES[path]))
    initial = spool.get("initial_weight") or filament.get("weight")
    match path:
        case "spool.initial":
            return _number(initial)
        case "spool.used":
            return _number((initial or 0) - (spool.get("remaining_weight") or 0))
        case "spool.price":
            return _number(spool["price"] if spool.get("price") is not None else filament.get("price"))
        case "spool.spoolWeight":
            return _number(
                spool["spool_weight"] if spool.get("spool_weight") is not None else filament.get("spool_weight")
            )
        case "filament.color":
            return f"#{colors[0]}" if (colors := _colors(filament)) else ""
    return ""


def fill_in(template: str, spool: dict[str, Any]) -> str:
    """`{field}` becomes the value or `?`; `{text {field} text}` disappears without a value."""

    def block(match: re.Match[str]) -> str:
        parts = re.fullmatch(r"\{([^{}]*)\{([^{}]*)\}([^{}]*)\}", match[0])
        if parts:
            value = value_of(parts[2], spool)
            return f"{parts[1]}{value}{parts[3]}" if value else ""
        if match[0].count("{") == 1:
            return value_of(match[0][1:-1], spool) or "?"
        return match[0]

    text = re.sub(r"\{(?:[^{}]|\{[^{}]*\})*\}", block, template)
    return re.sub(r"\*\*(.*?)\*\*", r"\1", text, flags=re.DOTALL)


def _ink(color: Any, limit: int = 200) -> str:
    """The printer only knows black and white."""
    digits = str(color or "").removeprefix("#")
    if len(digits) == 3:
        digits = "".join(digit * 2 for digit in digits)
    try:
        red, green, blue = (int(digits[i : i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return "black"
    return "white" if 0.299 * red + 0.587 * green + 0.114 * blue > limit else "black"


def _dots(millimetres: Any) -> int:
    return round(float(millimetres) * DOTS)


def _modules(data: str, level: str) -> int | None:
    """Modules per side of the QR code."""
    size = len(data.encode())
    if re.fullmatch(r"[0-9A-Z $%*+\-./:]*", data):  # stored in 5.5 bits per character
        size = -(-size * 11 // 16)
    return next((21 + 4 * i for i, limit in enumerate(QR_BYTES[level]) if size <= limit), None)


def _qr(element: dict[str, Any], spool: dict[str, Any], base: str) -> dict[str, Any]:
    """QR code with dots of equal size; it gets less error correction if that makes them bigger."""
    match element.get("encoding"):
        case "custom":
            data = fill_in(str(element.get("urlTemplate") or "").replace("{id}", str(spool["id"]), 1), spool)
        case "url":
            data = f"{base}/spool/show/{spool['id']}"
        case _:
            data = f"WEB+SPOOLMAN:S-{spool['id']}"
    side = _dots(element["size"])
    levels = "HQML"
    best = (0, 0, "")
    for level in levels[max(levels.find(str(element.get("ec") or "H")), 0) :]:
        modules = _modules(data, level)
        if modules and side // modules > best[0]:
            best = (side // modules, modules, level)
        if best[0] > MIN_MODULE:
            break
    box, modules, level = best
    if box < MIN_MODULE:
        raise error("label_qr_too_small")
    free = (side - box * modules) // 2
    return {
        "type": "qrcode",
        "data": data,
        "x": _dots(element["x"]) + free,
        "y": _dots(element["y"]) + free,
        "boxsize": box,
        "border": 0,
        "eclevel": level.lower(),
    }


def _room(element: dict[str, Any], design: dict[str, Any]) -> float:
    """Millimetres between the top of a text and whatever comes below it."""
    left, right = element["x"], element["x"] + element["w"]
    below = [design["label"]["h"]]
    for other in design["elements"]:
        width = other.get("w", other.get("size", 0))
        if other["y"] > element["y"] and other["x"] < right and other["x"] + width > left:
            below.append(other["y"])
    return min(below) - element["y"]


def _text(element: dict[str, Any], spool: dict[str, Any], design: dict[str, Any]) -> list[dict[str, Any]]:
    """Text that shrinks if it is too wide, and wraps where the design has room for more lines."""
    size = _dots(element["fontSize"])
    font, ascent, spacing = BOLD if element.get("bold") else NORMAL
    lines = fill_in(str(element.get("template") or ""), spool).split("\n")
    room = int(_room(element, design) / (element["fontSize"] * LINE) + 0.1) if element.get("wrap", True) else 1
    result = []
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        rows = max(1, room - i) if i == len(lines) - 1 else 1
        result.append(
            {
                "type": "text_fit",
                "value": line.strip(),
                "font": font,
                "size": size,
                "min_size": max(8, round(size * SMALLEST)),
                "fit": "shrink_ellipsis",
                "max_lines": rows,
                "line_spacing": round(spacing * size),
                "x": _dots(element["x"]),
                "y": round(_dots(element["y"]) + i * LINE * size + (BASELINE - ascent) * size),
                "width": _dots(element["w"]),
                "height": 2 * rows * size,
                "align": element.get("align") or "left",
                "color": _ink(element.get("color")),
            }
        )
    return result


def _box(element: dict[str, Any], fill: str | None, outline: str | None, width: int) -> dict[str, Any]:
    x, y = _dots(element["x"]), _dots(element["y"])
    box = {
        "type": "rectangle",
        "x_start": x,
        "y_start": y,
        "x_end": x + _dots(element["w"]) - 1,
        "y_end": y + _dots(element["h"]) - 1,
        "radius": _dots(element.get("radius") or 0),
        "outline": outline or fill,
        "width": width,
    }
    return {**box, "fill": fill} if fill else box


def draw(design: dict[str, Any], spool: dict[str, Any], base: str) -> dict[str, Any]:
    """The fields of the print action that depend on the design."""
    payload: list[dict[str, Any]] = []
    for element in design["elements"]:
        match element.get("type"):
            case "qr":
                payload.append(_qr(element, spool, base))
            case "text":
                payload += _text(element, spool, design)
            case "swatch":  # only light or dark, a frame keeps light colours visible
                colors = _colors(spool.get("filament") or {})
                payload.append(_box(element, _ink(colors[0] if colors else "fff", 128), "black", 1))
            case "rect":
                fill = _ink(element["fill"]) if element.get("fill") else None
                line = _dots(element.get("strokeWidth") or 0) if element.get("stroke") else 0
                if fill or line:
                    payload.append(_box(element, fill, _ink(element["stroke"]) if line else None, max(1, line)))
    width, height = _dots(design["label"]["w"]), _dots(design["label"]["h"])
    # The long side runs through the printer
    return {"payload": payload, "width": width, "height": height, "rotate": 90 if width >= height else 0}
