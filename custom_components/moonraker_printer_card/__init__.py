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
    SERVICE_CANCEL_START,
    SERVICE_IGNORE_WARNING,
    SERVICE_KEEP_ON,
    SERVICE_MAINTENANCE_DONE,
    SERVICE_POWER_OFF,
    SERVICE_POWER_ON,
    SERVICE_SET_INTERVAL,
    SERVICE_START_PRINT,
)
from .power import Power
from .printer import STORAGE_VERSION, Printer, storage_key
from .watch import async_load_app

type PrinterEntry = ConfigEntry[Printer]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

_ENTRY = {vol.Required("config_entry_id"): cv.string}
_ITEM = {**_ENTRY, vol.Required("item"): vol.In(list(MAINTENANCE))}
_INTERVAL = vol.All(vol.Coerce(int), vol.Range(min=0, max=100000))


def _printer_of(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> Printer | None:
    """Printer of a device; answers with an error if it is not set up."""
    for entry in hass.config_entries.async_loaded_entries(DOMAIN):
        if entry.data["device_id"] == msg["device_id"]:
            return entry.runtime_data
    connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Printer not set up")
    return None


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
    if printer := _printer_of(hass, connection, msg):
        connection.send_result(msg["id"], [await printer.async_file_details(file) for file in msg["files"]])


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/files", vol.Required("device_id"): cv.string})
@websocket_api.async_response
async def _files(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Files on the printer, or the last known ones while it is off."""
    if printer := _printer_of(hass, connection, msg):
        connection.send_result(msg["id"], await printer.async_files())


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the card and register the actions."""
    await resource.async_install(hass)
    await async_load_app(hass)
    websocket_api.async_register_command(hass, _file_details)
    websocket_api.async_register_command(hass, _files)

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

    def power(call: ServiceCall) -> Power:
        if (found := printer(call).power) is None:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_power_switch")
        return found

    async def power_on(call: ServiceCall) -> None:
        await power(call).async_on(wait=call.data["wait"])

    async def power_off(call: ServiceCall) -> None:
        await power(call).async_off(force=call.data["force"])

    async def start_print(call: ServiceCall) -> None:
        await printer(call).async_start_print(call.data["filename"], call.data["wait"])

    async def cancel_start(call: ServiceCall) -> None:
        power(call).cancel_start()

    async def keep_on(call: ServiceCall) -> None:
        power(call).keep_on()

    async def ignore_warning(call: ServiceCall) -> None:
        if (watch := printer(call).watch) is None:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_watch")
        watch.ignore()

    wait = {vol.Optional("wait", default=False): cv.boolean}
    for name, action, fields in (
        (SERVICE_POWER_ON, power_on, wait),
        (SERVICE_POWER_OFF, power_off, {vol.Optional("force", default=False): cv.boolean}),
        (SERVICE_START_PRINT, start_print, {vol.Required("filename"): cv.string, **wait}),
        (SERVICE_CANCEL_START, cancel_start, {}),
        (SERVICE_KEEP_ON, keep_on, {}),
        (SERVICE_IGNORE_WARNING, ignore_warning, {}),
    ):
        hass.services.async_register(DOMAIN, name, action, vol.Schema({**_ENTRY, **fields}))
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
