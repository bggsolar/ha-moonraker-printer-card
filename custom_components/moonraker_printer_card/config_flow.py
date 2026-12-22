"""Setup and options in the Home Assistant interface."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector

from .const import (
    CONF_CAMERA,
    CONF_EVENTS,
    CONF_LABEL_SCRIPT,
    CONF_NOTIFY,
    DOMAIN,
    EVENTS,
    MAINTENANCE,
)
from .printer import printer_prefix


def _default_camera(hass: HomeAssistant, device_id: str) -> str | None:
    """Camera of the printer, one that works if there are several."""
    cameras = [
        entity.entity_id
        for entity in er.async_entries_for_device(er.async_get(hass), device_id)
        if entity.domain == "camera" and not entity.entity_id.endswith("_thumbnail")
    ]

    def off(entity_id: str) -> bool:
        state = hass.states.get(entity_id)
        return state is None or state.state == "unavailable"

    return min(cameras, key=off, default=None)


def _schema(hass: HomeAssistant) -> vol.Schema:
    phones = sorted(s for s in hass.services.async_services_for_domain("notify") if s.startswith("mobile_app_"))
    return vol.Schema({
        vol.Optional(CONF_CAMERA): selector.EntitySelector(selector.EntitySelectorConfig(domain="camera")),
        vol.Optional(CONF_NOTIFY, default=[]): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=p, label=p.removeprefix("mobile_app_")) for p in phones],
            multiple=True, custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN,
        )),
        vol.Optional(CONF_EVENTS, default=EVENTS): selector.SelectSelector(selector.SelectSelectorConfig(
            options=EVENTS, multiple=True, translation_key="events", mode=selector.SelectSelectorMode.LIST,
        )),
        vol.Optional(CONF_LABEL_SCRIPT): selector.EntitySelector(selector.EntitySelectorConfig(domain="script")),
    })


class PrinterConfigFlow(ConfigFlow, domain=DOMAIN):
    """Pick the printer, then camera and notifications."""

    VERSION = 1

    def __init__(self) -> None:
        """Nothing chosen yet."""
        self._device_id = ""
        self._title = ""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose the printer."""
        if not self.hass.config_entries.async_entries("moonraker"):
            return self.async_abort(reason="no_moonraker")
        errors = {}
        if user_input is not None:
            device_id = user_input["device_id"]
            device = dr.async_get(self.hass).async_get(device_id)
            if device and printer_prefix(self.hass, device_id):
                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()
                self._device_id = device_id
                self._title = device.name_by_user or device.name or "Moonraker"
                return await self.async_step_settings()
            errors["device_id"] = "not_a_printer"
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required("device_id"): selector.DeviceSelector(
                selector.DeviceSelectorConfig(integration="moonraker"))}),
            errors=errors,
        )

    async def async_step_settings(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Camera and notifications."""
        if user_input is not None:
            return self.async_create_entry(title=self._title, data={"device_id": self._device_id}, options=user_input)
        return self.async_show_form(
            step_id="settings",
            data_schema=self.add_suggested_values_to_schema(
                _schema(self.hass), {CONF_CAMERA: _default_camera(self.hass, self._device_id)}
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Change the settings later."""
        return PrinterOptionsFlow()


class PrinterOptionsFlow(OptionsFlow):
    """Notifications and maintenance intervals."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose what to change."""
        return self.async_show_menu(step_id="init", menu_options=["settings", "maintenance"])

    async def async_step_settings(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Camera and notifications."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="settings",
            data_schema=self.add_suggested_values_to_schema(_schema(self.hass), self.config_entry.options),
        )

    async def async_step_maintenance(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Intervals in print hours and months, 0 = off."""
        if self.config_entry.state.name != "LOADED":
            return self.async_abort(reason="not_loaded")
        printer = self.config_entry.runtime_data
        if user_input is not None:
            for key in MAINTENANCE:
                printer.set_interval(key, int(user_input[f"{key}_hours"]), int(user_input[f"{key}_months"]))
            return self.async_create_entry(data=dict(self.config_entry.options))

        def field(unit: str | None = None) -> selector.NumberSelector:
            config = selector.NumberSelectorConfig(
                min=0, max=100000, step=1, mode=selector.NumberSelectorMode.BOX)
            if unit:
                config["unit_of_measurement"] = unit
            return selector.NumberSelector(config)

        schema = {}
        for key, (hours, months) in printer.intervals().items():
            schema[vol.Required(f"{key}_hours", default=hours)] = field("h")
            schema[vol.Required(f"{key}_months", default=months)] = field()
        return self.async_show_form(step_id="maintenance", data_schema=vol.Schema(schema))
