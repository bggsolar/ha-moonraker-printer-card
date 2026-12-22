"""Base entity, attached to the device of the Moonraker integration."""

from __future__ import annotations

from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .printer import Printer


class PrinterEntity(Entity):
    """Entity that follows the state of a printer."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, printer: Printer, key: str) -> None:
        """Attach the entity to the existing printer device."""
        self.printer = printer
        self._attr_translation_key = key
        self._attr_unique_id = f"{printer.entry.entry_id}_{key}"
        self.device_entry = printer.device

    async def async_added_to_hass(self) -> None:
        """Write the state whenever the printer reports a change."""
        self.async_on_remove(
            async_dispatcher_connect(self.hass, self.printer.signal, self.async_write_ha_state)
        )
