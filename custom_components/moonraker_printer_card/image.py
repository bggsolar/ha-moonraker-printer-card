"""Preview of the running print, as the slicer drew it."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.image import ImageEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PrinterEntry
from .entity import PrinterEntity
from .printer import Printer


async def async_setup_entry(
    hass: HomeAssistant, entry: PrinterEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the preview."""
    async_add_entities([PreviewImage(hass, entry.runtime_data)])


class PreviewImage(PrinterEntity, ImageEntity):
    """Picture from the print file."""

    def __init__(self, hass: HomeAssistant, printer: Printer) -> None:
        """Set up both parents."""
        ImageEntity.__init__(self, hass)
        PrinterEntity.__init__(self, printer, "preview")

    @property
    def available(self) -> bool:
        """Only during a print whose file has a picture."""
        return self.printer.job.preview is not None

    @property
    def content_type(self) -> str:
        """Type of the picture."""
        return self.printer.job.preview[1] if self.printer.job.preview else "image/png"

    @property
    def image_last_updated(self) -> datetime | None:
        """When the picture was read."""
        return self.printer.job.preview_at

    async def async_image(self) -> bytes | None:
        """The picture."""
        return self.printer.job.preview[0] if self.printer.job.preview else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """For the card."""
        return {"preview_of": self.printer.prefix}
