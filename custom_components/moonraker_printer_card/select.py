"""Selection of the loaded spool."""

from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PrinterEntry
from .entity import PrinterEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: PrinterEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the spool selection."""
    async_add_entities([SpoolSelect(entry.runtime_data, "spool")])


class SpoolSelect(PrinterEntity, SelectEntity):
    """Spools from Spoolman; the choice decides where the filament is booked."""

    @property
    def options(self) -> list[str]:
        """No spool and every spool that is not archived."""
        return self.printer.spool_options()

    @property
    def current_option(self) -> str:
        """The loaded spool."""
        return self.printer.spool_label

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Lets the card find the entity."""
        return {"printer_prefix": self.printer.prefix}

    async def async_select_option(self, option: str) -> None:
        """Change the loaded spool."""
        await self.printer.async_select_spool(option)
