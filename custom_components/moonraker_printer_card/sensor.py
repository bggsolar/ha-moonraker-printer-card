"""Maintenance sensor: number of due items."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PrinterEntry
from .entity import PrinterEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: PrinterEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the maintenance sensor."""
    async_add_entities([MaintenanceSensor(entry.runtime_data, "maintenance")])


class MaintenanceSensor(PrinterEntity, SensorEntity):
    """Counts due items, the card reads the details from the attributes."""

    @property
    def native_value(self) -> int:
        """Number of due items."""
        return sum(item["due"] for item in self.printer.maintenance_items())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Items for the card."""
        return {
            "items": self.printer.maintenance_items(),
            "printer_prefix": self.printer.prefix,
            "config_entry_id": self.printer.entry.entry_id,
        }
