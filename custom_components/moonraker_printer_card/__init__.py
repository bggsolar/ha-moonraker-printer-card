"""Moonraker Printer Card: dashboard card, spool booking, maintenance and notifications."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ConfigEntryNotReady, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from . import resource
from .const import (
    DOMAIN,
    MAINTENANCE,
    PLATFORMS,
    SERVICE_MAINTENANCE_DONE,
    SERVICE_SET_INTERVAL,
)
from .printer import STORAGE_VERSION, Printer, storage_key

type PrinterEntry = ConfigEntry[Printer]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

_ITEM = {vol.Required("config_entry_id"): cv.string, vol.Required("item"): vol.In(list(MAINTENANCE))}
_INTERVAL = vol.All(vol.Coerce(int), vol.Range(min=0, max=100000))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/file_details",
        vol.Required("device_id"): cv.string,
        vol.Required("files"): vol.All(
            [vol.Schema({vol.Required("filename"): cv.string}, extra=vol.ALLOW_EXTRA)], vol.Length(max=20)
        ),
    }
)
@websocket_api.async_response
async def _file_details(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Slicer details of files that Moonraker lists without them, in the order asked for."""
    entry = next(
        (
            entry
            for entry in hass.config_entries.async_loaded_entries(DOMAIN)
            if entry.data["device_id"] == msg["device_id"]
        ),
        None,
    )
    if entry is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Printer not set up")
        return
    connection.send_result(msg["id"], [await entry.runtime_data.async_file_details(file) for file in msg["files"]])


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the card and register the actions."""
    await resource.async_install(hass)
    websocket_api.async_register_command(hass, _file_details)

    def printer(call: ServiceCall) -> Printer:
        entry = hass.config_entries.async_get_entry(call.data["config_entry_id"])
        if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="unknown_printer")
        return entry.runtime_data

    async def done(call: ServiceCall) -> None:
        printer(call).maintenance_done(call.data["item"])

    async def interval(call: ServiceCall) -> None:
        printer(call).set_interval(call.data["item"], call.data["hours"], call.data["months"])

    hass.services.async_register(DOMAIN, SERVICE_MAINTENANCE_DONE, done, vol.Schema(_ITEM))
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_INTERVAL,
        interval,
        vol.Schema({**_ITEM, vol.Required("hours"): _INTERVAL, vol.Required("months"): _INTERVAL}),
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: PrinterEntry) -> bool:
    """Set up one printer."""
    printer = Printer(hass, entry)
    if not printer.resolve():
        raise ConfigEntryNotReady(translation_domain=DOMAIN, translation_key="printer_missing")
    await printer.async_load()
    entry.runtime_data = printer
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    printer.start()
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass: HomeAssistant, entry: PrinterEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: PrinterEntry) -> bool:
    """Unload one printer."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    await entry.runtime_data.async_stop()
    return True


async def async_remove_entry(hass: HomeAssistant, entry: PrinterEntry) -> None:
    """Remove stored values; with the last printer also the dashboard resource."""
    await Store(hass, STORAGE_VERSION, storage_key(entry.entry_id)).async_remove()
    if not hass.config_entries.async_entries(DOMAIN):
        await resource.async_uninstall(hass)
