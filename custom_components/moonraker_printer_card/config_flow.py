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
from homeassistant.helpers.service_info.hassio import HassioServiceInfo

from .const import (
    CONF_CAMERA,
    CONF_EVENTS,
    CONF_IDLE_OFF,
    CONF_LABEL_PRINTER,
    CONF_LABEL_SCRIPT,
    CONF_LABEL_URL,
    CONF_NOTIFY,
    CONF_OFF_DELAY,
    CONF_OFF_TEMP,
    CONF_POWER_SWITCH,
    CONF_SENSITIVITY,
    CONF_SHUTDOWN,
    CONF_WATCH,
    CONF_WATCH_CRITICAL,
    CONF_WATCH_PAUSE,
    DEFAULT_OFF_DELAY,
    DEFAULT_OFF_TEMP,
    DEFAULT_SENSITIVITY,
    DOMAIN,
    EVENT_POWER,
    EVENT_SPAGHETTI,
    EVENTS,
    MAINTENANCE,
    SENSITIVITIES,
)
from .label import MARKLIFE, spoolman_url
from .printer import printer_prefix
from .watch import async_set_app, with_event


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

    async def async_step_hassio(self, discovery_info: HassioServiceInfo) -> ConfigFlowResult:
        """The app for the spaghetti detection has started; there is nothing to ask."""
        known = await async_set_app(self.hass, discovery_info.slug, discovery_info.config)
        return self.async_abort(reason="app_connected" if known else "unknown_app")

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
    """Notifications, labels and maintenance intervals."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose what to change."""
        return self.async_show_menu(step_id="init", menu_options=["settings", "power", "watch", "labels", "maintenance"])

    async def async_step_settings(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Camera and notifications."""
        if user_input is not None:
            return self._save((CONF_CAMERA, CONF_NOTIFY, CONF_EVENTS), user_input)
        return self.async_show_form(
            step_id="settings",
            data_schema=self.add_suggested_values_to_schema(_schema(self.hass), self.config_entry.options),
        )

    async def async_step_power(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Smart plug and when it goes off."""
        fields = (CONF_POWER_SWITCH, CONF_OFF_TEMP, CONF_OFF_DELAY, CONF_IDLE_OFF, CONF_SHUTDOWN)
        options = self.config_entry.options
        if user_input is not None:
            for key in (CONF_OFF_TEMP, CONF_OFF_DELAY, CONF_IDLE_OFF):
                user_input[key] = int(user_input[key])
            if user_input.get(CONF_POWER_SWITCH) and not options.get(CONF_POWER_SWITCH):
                self._add_event(EVENT_POWER, user_input)
            return self._save(fields, user_input)

        def box(low: int, high: int, unit: str) -> selector.NumberSelector:
            return selector.NumberSelector(selector.NumberSelectorConfig(
                min=low, max=high, step=1, unit_of_measurement=unit, mode=selector.NumberSelectorMode.BOX))

        own = [
            entity.entity_id
            for entity in er.async_get(self.hass).entities.values()
            if entity.platform == DOMAIN and entity.domain == "switch"
        ]
        schema = vol.Schema({
            vol.Optional(CONF_POWER_SWITCH): selector.EntitySelector(selector.EntitySelectorConfig(
                domain=["switch", "input_boolean"], exclude_entities=own)),
            vol.Required(CONF_OFF_TEMP, default=DEFAULT_OFF_TEMP): box(35, 100, "°C"),
            vol.Required(CONF_OFF_DELAY, default=DEFAULT_OFF_DELAY): box(1, 240, "min"),
            vol.Required(CONF_IDLE_OFF, default=0): box(0, 1440, "min"),
            vol.Required(CONF_SHUTDOWN, default=True): selector.BooleanSelector(),
        })
        return self.async_show_form(
            step_id="power", data_schema=self.add_suggested_values_to_schema(schema, options))

    async def async_step_watch(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Spaghetti detection with the camera of the printer."""
        options = self.config_entry.options
        errors = {}
        if user_input is not None:
            if not user_input[CONF_WATCH] or user_input.get(CONF_CAMERA):
                if user_input[CONF_WATCH] and not options.get(CONF_WATCH):
                    self._add_event(EVENT_SPAGHETTI, user_input)
                return self._save(
                    (CONF_WATCH, CONF_CAMERA, CONF_SENSITIVITY, CONF_WATCH_CRITICAL, CONF_WATCH_PAUSE), user_input)
            errors[CONF_CAMERA] = "no_camera"
        schema = vol.Schema({
            vol.Required(CONF_WATCH, default=False): selector.BooleanSelector(),
            vol.Optional(CONF_CAMERA): selector.EntitySelector(selector.EntitySelectorConfig(domain="camera")),
            vol.Required(CONF_SENSITIVITY, default=DEFAULT_SENSITIVITY): selector.SelectSelector(
                selector.SelectSelectorConfig(options=list(SENSITIVITIES), translation_key="sensitivity")),
            vol.Required(CONF_WATCH_CRITICAL, default=False): selector.BooleanSelector(),
            vol.Required(CONF_WATCH_PAUSE, default=False): selector.BooleanSelector(),
        })
        return self.async_show_form(
            step_id="watch", errors=errors,
            data_schema=self.add_suggested_values_to_schema(schema, user_input or options),
        )

    def _add_event(self, event: str, user_input: dict[str, Any]) -> None:
        """Switch on messages of a kind that did not exist yet when the others were chosen."""
        if (events := self.config_entry.options.get(CONF_EVENTS)) is not None:
            user_input[CONF_EVENTS] = with_event(events, event)

    async def async_step_labels(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Label printer, or a script that prints."""
        fields = (CONF_LABEL_PRINTER, CONF_LABEL_URL, CONF_LABEL_SCRIPT)
        if user_input is not None:
            return self._save(fields, user_input)
        options = self.config_entry.options
        suggested = {key: options[key] for key in fields if key in options}
        if not suggested:
            printers = {
                entity.device_id
                for entry in self.hass.config_entries.async_entries(MARKLIFE)
                for entity in er.async_entries_for_config_entry(er.async_get(self.hass), entry.entry_id)
                if entity.device_id
            }
            if len(printers) == 1:
                suggested[CONF_LABEL_PRINTER] = printers.pop()
        if url := spoolman_url(self.hass):
            suggested.setdefault(CONF_LABEL_URL, url)
        schema = vol.Schema({
            vol.Optional(CONF_LABEL_PRINTER): selector.DeviceSelector(
                selector.DeviceSelectorConfig(integration=MARKLIFE)),
            vol.Optional(CONF_LABEL_URL): selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.URL)),
            vol.Optional(CONF_LABEL_SCRIPT): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="script")),
        })
        return self.async_show_form(
            step_id="labels", data_schema=self.add_suggested_values_to_schema(schema, suggested)
        )

    def _save(self, fields: tuple[str, ...], user_input: dict[str, Any]) -> ConfigFlowResult:
        """Replace the values of one page and keep those of the others."""
        kept = {key: value for key, value in self.config_entry.options.items() if key not in fields}
        return self.async_create_entry(data={**kept, **user_input})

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
