"""Number of due maintenance items and the layer that is being printed."""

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
    """Add the sensors."""
    async_add_entities([MaintenanceSensor(entry.runtime_data, "maintenance"), LayerSensor(entry.runtime_data, "layer")])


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


class LayerSensor(PrinterEntity, SensorEntity):
    """Layer worked out from the print file and the height of the nozzle."""

    @property
    def native_value(self) -> int | None:
        """Layer, unknown without a print."""
        return self.printer.job.layer

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The rest for the card."""
        job = self.printer.job
        return {"total": job.total, "height": job.height, "layer_of": self.printer.prefix}
