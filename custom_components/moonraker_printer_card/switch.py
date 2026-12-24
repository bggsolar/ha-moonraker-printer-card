"""Spaghetti detection, and with a smart plug the power of the printer and whether it goes off after a print."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PrinterEntry
from .const import CONF_WATCH_CRITICAL, CONF_WATCH_PAUSE
from .entity import PrinterEntity
from .power import Power
from .printer import Printer


async def async_setup_entry(
    hass: HomeAssistant, entry: PrinterEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the switches; those of the plug are removed if it was taken out of the options."""
    printer = entry.runtime_data
    async_add_entities([
        WatchSwitch(printer, "watch"),
        *(WatchOptionSwitch(printer, key) for key in (CONF_WATCH_CRITICAL, CONF_WATCH_PAUSE)),
    ])
    if printer.power:
        async_add_entities([PowerSwitch(printer, printer.power), AutoOffSwitch(printer, printer.power)])
        return
    entities = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(entities, entry.entry_id):
        if entity.unique_id in (f"{entry.entry_id}_power", f"{entry.entry_id}_auto_off"):
            entities.async_remove(entity.entity_id)


class WatchSwitch(PrinterEntity, SwitchEntity):
    """Spaghetti detection on or off."""

    _attr_entity_category = EntityCategory.CONFIG

    @property
    def is_on(self) -> bool:
        """Chosen by the user."""
        return self.printer.watch.enabled

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """For the card."""
        return {"printer_prefix": self.printer.prefix, "printer_switch": "watch"}

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Also in the middle of a print."""
        self.printer.watch.set_enabled(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """No checks any more."""
        self.printer.watch.set_enabled(False)


class WatchOptionSwitch(PrinterEntity, SwitchEntity):
    """What happens when a print looks failed."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, printer: Printer, key: str) -> None:
        """Attach to the printer."""
        super().__init__(printer, key)
        self._key = key

    @property
    def is_on(self) -> bool:
        """Chosen by the user."""
        return self.printer.watch.option(self._key)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """For the card."""
        return {"printer_prefix": self.printer.prefix, "printer_switch": self._key}

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Also in the middle of a print."""
        self.printer.watch.set_option(self._key, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Only an ordinary message."""
        self.printer.watch.set_option(self._key, False)


class PowerSwitch(PrinterEntity, SwitchEntity):
    """The plug, but it stays on during a print and lets the printer shut down first."""

    _attr_device_class = SwitchDeviceClass.OUTLET

    def __init__(self, printer: Printer, power: Power) -> None:
        """Attach to the printer."""
        super().__init__(printer, "power")
        self._power = power

    @property
    def available(self) -> bool:
        """The plug answers."""
        return self._power.is_on is not None

    @property
    def is_on(self) -> bool | None:
        """State of the plug."""
        return self._power.is_on

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """For the card."""
        return {
            "printer_prefix": self.printer.prefix,
            "config_entry_id": self.printer.entry.entry_id,
            "printer_switch": "power",
            **self._power.attributes(),
        }

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Switch on."""
        await self._power.async_on()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Shut down and switch off."""
        await self._power.async_off()


class AutoOffSwitch(PrinterEntity, SwitchEntity):
    """Switch off after a print."""

    def __init__(self, printer: Printer, power: Power) -> None:
        """Attach to the printer."""
        super().__init__(printer, "auto_off")
        self._power = power

    @property
    def is_on(self) -> bool:
        """Chosen by the user."""
        return self._power.auto_off

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """For the card."""
        return {"printer_prefix": self.printer.prefix, "printer_switch": "auto_off"}

    async def async_turn_on(self, **kwargs: Any) -> None:
        """From the next end of a print."""
        self._power.set_auto_off(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Stay on."""
        self._power.set_auto_off(False)
