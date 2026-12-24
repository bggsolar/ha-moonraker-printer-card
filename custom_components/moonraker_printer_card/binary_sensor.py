"""Suspicion of a failed print."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PrinterEntry
from .entity import PrinterEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: PrinterEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the sensor."""
    async_add_entities([SpaghettiSensor(entry.runtime_data, "spaghetti")])


class SpaghettiSensor(PrinterEntity, BinarySensorEntity):
    """On while the print looks failed."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _unrecorded_attributes = frozenset({"level"})

    @property
    def is_on(self) -> bool:
        """The print looks failed."""
        return self.printer.watch.alarm

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """For the card."""
        return {
            "printer_prefix": self.printer.prefix,
            "config_entry_id": self.printer.entry.entry_id,
            "phase": self.printer.watch.phase,
            "level": self.printer.watch.level,
        }
