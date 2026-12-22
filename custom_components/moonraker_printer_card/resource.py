"""Serve the card from the integration and register it as a dashboard resource."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.core import HomeAssistant

from .const import CARD_FILENAME, CARD_URL

_LOGGER = logging.getLogger(__name__)
_FILE = Path(__file__).parent / "frontend" / CARD_FILENAME


def _tag() -> str:
    """Part of the URL that changes with the file, so browsers load every update."""
    return hashlib.sha256(_FILE.read_bytes()).hexdigest()[:10]


async def _collection(hass: HomeAssistant) -> Any | None:
    """Dashboard resources, or None if they are managed in YAML."""
    data = hass.data.get(LOVELACE_DATA)
    resources = getattr(data, "resources", None)
    if resources is None or not hasattr(resources, "async_create_item"):
        return None
    if not resources.loaded:
        await resources.async_load()
        resources.loaded = True
    return resources


async def async_install(hass: HomeAssistant) -> None:
    """Make the card available and keep its resource on the current version."""
    await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(_FILE), True)])
    url = f"{CARD_URL}?v={await hass.async_add_executor_job(_tag)}"
    resources = await _collection(hass)
    if resources is None:
        add_extra_js_url(hass, url)
        return
    mine = [i for i in resources.async_items() if i["url"].split("?")[0] == CARD_URL]
    if not mine:
        await resources.async_create_item({"res_type": "module", "url": url})
    elif mine[0]["url"] != url:
        await resources.async_update_item(mine[0]["id"], {"res_type": "module", "url": url})


async def async_uninstall(hass: HomeAssistant) -> None:
    """Remove the resource again."""
    if (resources := await _collection(hass)) is None:
        return
    for item in list(resources.async_items()):
        if item["url"].split("?")[0] == CARD_URL:
            await resources.async_delete_item(item["id"])
