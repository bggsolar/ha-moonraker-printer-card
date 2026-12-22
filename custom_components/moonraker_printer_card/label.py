"""Layout of the spool label and the print on a Marklife label printer."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Context, HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.util import dt as dt_util

from .bearer import low_energy
from .const import CONF_LABEL_PRINTER, CONF_LABEL_SCRIPT, DOMAIN
from .layout import async_layout, error

MARKLIFE = "marklife"
SPOOLMAN = "spoolman"

# 50 x 15 mm at 8 dots per mm; about 2 mm stay free because the labels move a little in the printer
WIDTH, HEIGHT = 400, 120
MARGIN = 20
TEXT_WIDTH = 440  # divided by the number of characters gives the largest font size that fits
FONT = "ppb.ttf"

# Bytes that fit into a QR code with low error correction, and its modules per side
QR_SIZES = ((17, 21), (32, 25), (53, 29), (78, 33), (106, 37))


def label_entry(hass: HomeAssistant) -> ConfigEntry | None:
    """The entry that prints labels: one is enough, however many printers there are."""
    return next(
        (
            entry
            for entry in hass.config_entries.async_entries(DOMAIN, include_disabled=False)
            if entry.options.get(CONF_LABEL_PRINTER) or entry.options.get(CONF_LABEL_SCRIPT)
        ),
        None,
    )


def spoolman_url(hass: HomeAssistant) -> str | None:
    """Address of Spoolman as entered in its integration."""
    for entry in hass.config_entries.async_entries(SPOOLMAN):
        if url := entry.data.get("spoolman_url"):
            return str(url).rstrip("/")
    return None


def spool_attributes(hass: HomeAssistant, spool: int) -> dict[str, Any] | None:
    """What the Spoolman integration knows about a spool."""
    for state in hass.states.async_all("sensor"):
        if state.attributes.get("id") == spool and state.attributes.get("filament_id") is not None:
            return dict(state.attributes)
    return None


def _opened(spool: dict[str, Any]) -> str:
    """Day the spool was opened: extra field `anbruch` if there is one, otherwise the first use."""
    if text := str(spool.get("extra_anbruch") or "").strip('" '):
        return text
    first = dt_util.parse_datetime(str(spool.get("first_used") or ""))
    if first is None:
        return ""
    if first.tzinfo is None:  # Spoolman stores UTC
        first = first.replace(tzinfo=dt_util.UTC)
    return dt_util.as_local(first).strftime("%d.%m.%Y")


def label(spool_id: int, spool: dict[str, Any], url: str) -> list[dict[str, Any]]:
    """QR code on the left, three lines of text next to it."""
    link = f"{url}/spool/show/{spool_id}"
    modules = next((size for limit, size in QR_SIZES if len(link.encode()) <= limit), None)
    if modules is None:
        raise error("label_url_too_long")
    side = 3 * modules
    lines = (
        (14, 36, f"#{spool_id} {spool.get('filament_material') or ''}"),
        (51, 26, spool.get("filament_name") or ""),
        (80, 24, f"{spool.get('filament_vendor_name') or ''} {_opened(spool)}"),
    )
    return [
        {"type": "qrcode", "data": link, "x": MARGIN, "y": (HEIGHT - side) // 2, "boxsize": 3, "border": 0, "eclevel": "l"},
        *(
            {"type": "text", "value": text, "font": FONT, "x": MARGIN + side + 11, "y": y,
             "size": min(size, TEXT_WIDTH // len(text))}
            for y, size, line in lines
            if (text := str(line).strip())
        ),
    ]


async def async_print(
    hass: HomeAssistant,
    device_id: str,
    spool_id: int,
    url: str | None,
    design_id: str | None,
    context: Context | None,
) -> None:
    """Print the label of a spool; raises if anything is missing or the printer reports an error."""
    if not hass.services.has_service(MARKLIFE, "print"):
        raise error("no_marklife")
    server = spoolman_url(hass)
    link_url = (url or server or "").rstrip("/")
    if not link_url:
        raise error("no_spoolman_url")
    if design_id:
        drawing = await async_layout(hass, server or link_url, design_id, spool_id, link_url)
    else:
        spool = spool_attributes(hass, spool_id)
        if spool is None:
            raise error("unknown_spool", spool=spool_id)
        drawing = {"payload": label(spool_id, spool, link_url), "width": WIDTH, "height": HEIGHT, "rotate": 90}
    device = dr.async_get(hass).async_get(device_id)
    connections = device.connections if device else ()
    async with low_energy(next((value for kind, value in connections if kind == dr.CONNECTION_BLUETOOTH), None)):
        await hass.services.async_call(
            MARKLIFE,
            "print",
            {**drawing, "device_id": [device_id], "paper_type": "gap", "density": 3, "preview": False},
            blocking=True,
            context=context,
        )
