"""Selection of the loaded spool, of the sensitivity of the spaghetti detection and of the label layout."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import PrinterEntry
from .const import CONF_LABEL_PRINTER, CONF_LABEL_SCRIPT, CONF_LABEL_URL, DOMAIN, SENSITIVITIES
from .entity import PrinterEntity
from .label import label_entry, spoolman_url
from .layout import async_designs, design_name
from .printer import Printer

SCAN_INTERVAL = timedelta(minutes=1)
BUILT_IN = "built_in"


async def async_setup_entry(
    hass: HomeAssistant, entry: PrinterEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the spool selection, and the label layout where the built-in print is used."""
    printer = entry.runtime_data
    async_add_entities([SpoolSelect(printer, "spool"), SensitivitySelect(printer, "sensitivity")])

    unique_id = f"{entry.entry_id}_label_layout"
    device = dr.async_get(hass).async_get(entry.options.get(CONF_LABEL_PRINTER) or "")
    if device and label_entry(hass) is entry and not entry.options.get(CONF_LABEL_SCRIPT):
        async_add_entities([LayoutSelect(unique_id, device, entry.runtime_data, entry.options.get(CONF_LABEL_URL))])
        return
    entities = er.async_get(hass)
    if entity_id := entities.async_get_entity_id("select", DOMAIN, unique_id):
        entities.async_remove(entity_id)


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


class SensitivitySelect(PrinterEntity, SelectEntity):
    """How easily the spaghetti detection reports a print."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = list(SENSITIVITIES)

    @property
    def current_option(self) -> str:
        """Chosen level."""
        return self.printer.watch.sensitivity

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """For the card; not printer_prefix, which marks the spool selection."""
        return {"sensitivity_of": self.printer.prefix}

    async def async_select_option(self, option: str) -> None:
        """Also in the middle of a print."""
        self.printer.watch.set_sensitivity(option)


class LayoutSelect(SelectEntity, RestoreEntity):
    """Built-in label or one that was designed in Spoolman."""

    _attr_has_entity_name = True
    _attr_translation_key = "label_layout"

    def __init__(self, unique_id: str, device: dr.DeviceEntry, printer: Printer, url: str | None) -> None:
        """Attach the selection to the label printer."""
        self.device_entry = device
        self._attr_unique_id = unique_id
        self._printer = printer
        self._url = url
        self._names: dict[str, str] = {}  # designs in Spoolman, name by id

    async def async_added_to_hass(self) -> None:
        """Restore the choice, also while Spoolman is not available yet."""
        if (state := await self.async_get_last_state()) and (design := state.attributes.get("label_layout")):
            self._printer.label_design = design
            if state.state in state.attributes.get("options", []):
                self._names[design] = state.state
        self.async_schedule_update_ha_state(True)

    async def async_update(self) -> None:
        """Read the designs; the last known ones stay if Spoolman does not answer."""
        if not (url := spoolman_url(self.hass) or self._url):
            return
        try:
            designs = await async_designs(self.hass, url.rstrip("/"))
        except HomeAssistantError:
            return
        names: dict[str, str] = {}
        for design_id, design in designs.items():
            name, number = design_name(design), 2
            while name in names.values() or name == BUILT_IN:
                name, number = f"{design_name(design)} #{number}", number + 1
            names[design_id] = name
        self._names = names

    @property
    def options(self) -> list[str]:
        """The built-in label first."""
        return [BUILT_IN, *self._names.values()]

    @property
    def current_option(self) -> str | None:
        """None if the chosen design was deleted in Spoolman; printing then asks for another one."""
        design = self._printer.label_design
        return self._names.get(design) if design else BUILT_IN

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Lets the card find the entity; the id survives a new name."""
        return {"label_layout": self._printer.label_design or ""}

    async def async_select_option(self, option: str) -> None:
        """Use this layout from now on."""
        self._printer.label_design = next((key for key, name in self._names.items() if name == option), None)
        self.async_write_ha_state()
