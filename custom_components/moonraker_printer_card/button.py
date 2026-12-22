"""Button on every spool of the Spoolman integration that prints its label."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from homeassistant.components.button import ButtonEntity
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback, async_get_current_platform
from homeassistant.util import dt as dt_util

from . import PrinterEntry
from .const import CONF_LABEL_PRINTER, CONF_LABEL_SCRIPT, CONF_LABEL_URL, DOMAIN, SERVICE_MARK_LABEL
from .label import SPOOLMAN, async_print, label_entry
from .printer import Printer


def spool_of(device: dr.DeviceEntry) -> int | None:
    """Spool number of a device of the Spoolman integration."""
    for identifier in device.identifiers:
        if identifier[0] == SPOOLMAN and str(identifier[-1]).startswith("spool_"):
            number = str(identifier[-1]).removeprefix("spool_")
            if number.isdecimal():
                return int(number)
    return None


async def async_setup_entry(
    hass: HomeAssistant, entry: PrinterEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add a button to every spool, also to those that come later."""
    entities = er.async_get(hass)
    devices = dr.async_get(hass)

    def own_buttons() -> list[er.RegistryEntry]:
        return [e for e in er.async_entries_for_config_entry(entities, entry.entry_id) if e.domain == "button"]

    if label_entry(hass) is not entry:
        for button in own_buttons():
            entities.async_remove(button.entity_id)
        return

    async_get_current_platform().async_register_entity_service(
        SERVICE_MARK_LABEL, {vol.Optional("printed", default=True): cv.boolean}, "async_mark_label"
    )
    known: set[str] = set()

    @callback
    def add(device: dr.DeviceEntry | None) -> None:
        if device and device.id not in known and (spool := spool_of(device)) is not None:
            known.add(device.id)
            async_add_entities([LabelButton(device, spool, entry.runtime_data, entry.options)])

    @callback
    def changed(event: Event[dr.EventDeviceRegistryUpdatedData]) -> None:
        device_id = event.data["device_id"]
        if event.data["action"] != "remove":
            add(devices.async_get(device_id))
        elif device_id in known:
            known.discard(device_id)
            if entity_id := entities.async_get_entity_id("button", DOMAIN, f"label_{device_id}"):
                entities.async_remove(entity_id)

    for button in own_buttons():  # spools that went away while Home Assistant was not running
        if devices.async_get(button.unique_id.removeprefix("label_")) is None:
            entities.async_remove(button.entity_id)
    for device in list(devices.devices.values()):
        add(device)
    entry.async_on_unload(hass.bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, changed))


class LabelButton(ButtonEntity):
    """Prints on the chosen label printer, or runs a script with the number of the spool."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "label"
    _attr_icon = "mdi:printer-pos"

    def __init__(
        self, device: dr.DeviceEntry, spool: int, printer: Printer, options: Mapping[str, Any]
    ) -> None:
        """Attach the button to the device of the spool."""
        self.device_entry = device
        self._attr_unique_id = f"label_{device.id}"
        self._attr_translation_placeholders = {"spool": str(spool)}
        self._spool = spool
        self._printer = printer
        self._options = options
        self._printed: str | None = None

    async def async_added_to_hass(self) -> None:
        """Remember when the label was printed."""
        if state := await self.async_get_last_state():
            self._printed = state.attributes.get("label_printed")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Lets the cards find the button of a spool and show which labels are printed."""
        return {"label_spool_id": self._spool, "label_printed": self._printed}

    async def async_press(self) -> None:
        """Print the label; errors reach the person who pressed."""
        if script := self._options.get(CONF_LABEL_SCRIPT):
            await self._run_script(script.removeprefix("script."))
        else:
            await async_print(
                self.hass,
                self._options[CONF_LABEL_PRINTER],
                self._spool,
                self._options.get(CONF_LABEL_URL),
                self._printer.label_design,
                self._context,
            )
        # The state says when the button was pressed, this one that it went well
        await self.async_mark_label(True)

    async def async_mark_label(self, printed: bool) -> None:
        """Note the label as printed or not, e.g. if the printer did not confirm a good label."""
        self._printed = dt_util.utcnow().isoformat() if printed else None
        self.async_write_ha_state()

    async def _run_script(self, name: str) -> None:
        if not self.hass.services.has_service("script", name):
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="no_label_script", translation_placeholders={"script": name}
            )
        await self.hass.services.async_call(
            "script", name, {"spool_id": self._spool, "spule": self._spool}, blocking=True, context=self._context
        )
