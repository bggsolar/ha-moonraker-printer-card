"""Suspicion of a failed print; only if the spaghetti detection is switched on."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PrinterEntry
from .const import DOMAIN
from .entity import PrinterEntity
from .printer import Printer
from .watch import Watch


async def async_setup_entry(
    hass: HomeAssistant, entry: PrinterEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the sensor, or remove it if the detection was switched off."""
    printer = entry.runtime_data
    if printer.watch:
        async_add_entities([SpaghettiSensor(printer, printer.watch)])
        return
    entities = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(entities, entry.entry_id):
        if entity.domain == "binary_sensor" and entity.platform == DOMAIN:
            entities.async_remove(entity.entity_id)


class SpaghettiSensor(PrinterEntity, BinarySensorEntity):
    """On while the print looks failed."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _unrecorded_attributes = frozenset({"level"})

    def __init__(self, printer: Printer, watch: Watch) -> None:
        """Attach to the printer."""
        super().__init__(printer, "spaghetti")
        self._watch = watch

    @property
    def is_on(self) -> bool:
        """The print looks failed."""
        return self._watch.alarm

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """For the card."""
        return {
            "printer_prefix": self.printer.prefix,
            "config_entry_id": self.printer.entry.entry_id,
            "phase": self._watch.phase,
            "level": self._watch.level,
        }
