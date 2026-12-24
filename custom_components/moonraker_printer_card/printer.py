"""Everything that runs in the background for one printer.

Spool booking: the length used is booked at the end of a print, when it is cancelled
and when the spool is changed during a pause. Safeguards:
- filament removed (filament sensor): the selection is cleared
- filament inserted or print started without a spool: question
- material in the file name does not match the spool: question, nothing is booked
- spool assigned to another printer or to a head of a Snapmaker U1: given up there, or
  refused while that printer is printing with it
- spool changed while printing: a correction for the usage since the last booking
  (filament can only be swapped during a pause)
What cannot be assigned to a spool stays open until the next print starts.
"""

from __future__ import annotations

import asyncio
import logging
import re
from collections.abc import Coroutine
from datetime import date, datetime, timedelta
from typing import Any

import voluptuous as vol
from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, STATE_OFF, STATE_ON
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    ACTIVE,
    BED_COLD,
    CONF_CAMERA,
    CONF_EVENTS,
    CONF_NOTIFY,
    CONF_POWER_SWITCH,
    DAYS_PER_MONTH,
    DOMAIN,
    EVENT_DONE,
    EVENT_ERROR,
    EVENT_MAINTENANCE,
    EVENT_PAUSED,
    EVENT_REMOVABLE,
    EVENT_SPOOL,
    EVENTS,
    LEGACY_AUTOMATIONS,
    LEGACY_ITEMS,
    LIVE_OPTIONS,
    MAINTENANCE,
)
from .gcode import FIELDS, async_details
from .job import Job
from .places import places_of, u1_sensors, u1_spools
from .power import Power, check_file
from .texts import text
from .watch import Watch

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
STATE_SUFFIX = "_current_print_state"
IDLE = ("standby", "complete", "cancelled", "error")
TICK = timedelta(minutes=5)
SETTLE = 5  # state, usage and file name arrive one after the other
SENSOR_STABLE = 10
USAGE_TOLERANCE = 0.1  # share by which slicer and printer may differ
DETAILS_MAX = 200
FILES_MAX = 40  # newest files that stay visible while the printer is off
FILE_FIELDS = ("filename", "modified", "size", *FIELDS)
REMOVABLE_WAIT = timedelta(hours=3)
MATERIAL = re.compile(r"(?:^|[^A-Za-z0-9])(PLA|PETG|PCTG|ABS|ASA|TPU|PVA|HIPS|PA|PC)(?![A-Za-z0-9])")


def storage_key(entry_id: str) -> str:
    """Name of the file in .storage."""
    return f"{DOMAIN}.{entry_id}"


def number(value: Any) -> float | None:
    """Number, or None for unknown, unavailable and text."""
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if result == result and abs(result) != float("inf") else None


def printer_prefix(hass: HomeAssistant, device_id: str) -> str | None:
    """Common start of the entity ids of a Moonraker device."""
    for entity in er.async_entries_for_device(er.async_get(hass), device_id, include_disabled_entities=True):
        if entity.platform == "moonraker" and entity.entity_id.endswith(STATE_SUFFIX):
            return entity.entity_id.removeprefix("sensor.").removesuffix(STATE_SUFFIX)
    return None


class Printer:
    """State and logic of one printer."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Prepare; nothing runs before start()."""
        self.hass = hass
        self.entry = entry
        self.signal = f"{DOMAIN}_{entry.entry_id}"
        self.device: dr.DeviceEntry
        self.prefix = ""
        self.name = ""
        self.label_design: str | None = None  # id of a design in Spoolman, None = built-in label
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, storage_key(entry.entry_id))
        self._data: dict[str, Any] = {
            "spool": 0,  # number of the loaded spool, 0 = none
            "label": "",  # its text, for the time when Spoolman is not available
            "booked": None,  # metres of the current print that are booked; None = never ran
            "last": 0.0,  # last known usage in metres, in case the printer goes off
            "material": "",  # material according to the file name, empty = no check
            "pending": [],  # bookings that Spoolman did not accept yet
            "hours": None,  # last known print hours
            "maintenance": {},
            "notified": [],  # due items that were already reported
            "power": {},  # see power_data
            "files": [],  # newest files of the last successful listing
        }
        self._lock = asyncio.Lock()
        self._reading = asyncio.Lock()  # one file at a time, the printer may be printing
        self._unsubs: list[Any] = []
        self._sensor_timer: dict[str, Any] = {}
        self._removable: tuple[str, datetime] | None = None
        self._missing = 0
        self._twice = ""  # reported second place of the spool
        self._followed: set[str] = set()
        self._details: dict[tuple[Any, ...], dict[str, Any]] = {}  # read from files on the printer
        self.power = Power(self) if entry.options.get(CONF_POWER_SWITCH) else None
        self.watch = Watch(self)
        self.job = Job(self)
        self.fixed_options = self._fixed_options()

    # --- setup -----------------------------------------------------------

    def resolve(self) -> bool:
        """Find the device and its entities."""
        device = dr.async_get(self.hass).async_get(self.entry.data["device_id"])
        prefix = printer_prefix(self.hass, self.entry.data["device_id"])
        if device is None or prefix is None:
            return False
        self.device, self.prefix = device, prefix
        self.name = device.name_by_user or device.name or self.entry.title
        return True

    async def async_load(self) -> None:
        """Read stored values."""
        self._data.update(await self._store.async_load() or {})
        for key, value in {"auto_off": False, "active": False, "armed": None}.items():
            self._data["power"].setdefault(key, value)
        for key, (hours, months) in MAINTENANCE.items():
            self._data["maintenance"].setdefault(
                key, {"at": None, "on": dt_util.now().date().isoformat(), "hours": hours, "months": months}
            )

    @callback
    def start(self) -> None:
        """Begin to follow the printer."""
        hass = self.hass
        self._unsubs = [
            async_track_state_change_event(hass, self._id("sensor", "current_print_state"), self._on_state),
            async_track_state_change_event(hass, self._id("sensor", "bed_temperature"), self._on_bed),
            async_track_state_change_event(hass, self._id("sensor", "totals_print_time"), self._on_hours),
            async_track_time_interval(hass, self._on_tick, TICK),
            async_track_time_change(hass, self._on_morning, hour=9, minute=0, second=0),
            hass.bus.async_listen("mobile_app_notification_action", self._on_action),
            hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, self._on_stop),
            async_at_started(hass, self._on_started),
        ]
        if self.power:
            self._unsubs += self.power.start()
        self._unsubs += self.watch.start() + self.job.start()
        if sensors := self._filament_sensors():
            self._unsubs.append(async_track_state_change_event(hass, sensors, self._on_filament))

    def _fixed_options(self) -> dict[str, Any]:
        return {key: value for key, value in self.entry.options.items() if key not in LIVE_OPTIONS}

    @callback
    def take_over_options(self) -> bool:
        """Use changed options at once; False if the printer has to be set up again for them."""
        if self._fixed_options() != self.fixed_options:
            return False
        self.watch.settings_changed()
        return True

    async def async_stop(self) -> None:
        """Stop following the printer."""
        for unsub in self._unsubs:
            unsub()
        for cancel in self._sensor_timer.values():
            cancel()
        self._unsubs, self._sensor_timer = [], {}
        self._followed.clear()
        await self._store.async_save(self._data)

    def _id(self, domain: str, key: str) -> str:
        return f"{domain}.{self.prefix}_{key}"

    def _state(self, key: str) -> str:
        state = self.hass.states.get(self._id("sensor", key))
        return state.state if state else ""

    def _filament_sensors(self) -> list[str]:
        return [
            entity.entity_id
            for entity in er.async_entries_for_device(er.async_get(self.hass), self.device.id)
            if entity.domain == "binary_sensor"
            and "occupancy" in (entity.device_class, entity.original_device_class)
        ]

    def _run(self, job: Coroutine[Any, Any, None]) -> None:
        self.entry.async_create_task(self.hass, job)

    @callback
    def _changed(self) -> None:
        """Save and update the entities."""
        self._store.async_delay_save(lambda: self._data, 1)
        async_dispatcher_send(self.hass, self.signal)

    # --- for the smart plug and the file list -----------------------------

    changed = _changed

    @property
    def power_data(self) -> dict[str, Any]:
        """Stored values of the smart plug: auto_off, active (printing) and armed (time the print ended)."""
        return self._data["power"]

    @property
    def state_id(self) -> str:
        """Entity with the state of the print."""
        return self._id("sensor", "current_print_state")

    @property
    def shutdown_id(self) -> str:
        """Button that shuts down the system on the printer."""
        return self._id("button", "host_shutdown")

    @property
    def print_state(self) -> str:
        """State of the print."""
        return self._state("current_print_state")

    @property
    def filename(self) -> str:
        """File that is being printed."""
        file = self._state("filename")
        return "" if file in ("unavailable", "unknown") else file

    @property
    def extruded(self) -> bool:
        """The first line has been printed."""
        return (number(self._state("filament_used")) or 0) > 0

    @property
    def klipper_state(self) -> str:
        """State of Klipper, empty if there is no such sensor."""
        return self._state("printer_state")

    def moonraker_entry(self) -> ConfigEntry | None:
        """Entry of this printer in the Moonraker integration."""
        return next(
            (e for e in self.hass.config_entries.async_entries("moonraker") if e.entry_id in self.device.config_entries),
            None,
        )

    def heaters(self) -> tuple[list[float], bool]:
        """Temperatures of everything that can be heated, and whether anything is."""
        temps, heating = [], False
        start, end = f"number.{self.prefix}_", "_target"
        for state in self.hass.states.async_all("number"):
            if not state.entity_id.startswith(start) or not state.entity_id.endswith(end):
                continue
            temp = number(self._state(f"{state.entity_id.removeprefix(start).removesuffix(end)}_temperature"))
            if temp is not None:
                temps.append(temp)
                heating = heating or (number(state.state) or 0) > 0
        return temps, heating

    def removable_bed(self) -> float | None:
        """Temperature of the bed while the message that the part can be taken off is still to come."""
        if self._removable is None or dt_util.utcnow() > self._removable[1] or EVENT_REMOVABLE not in self._events:
            return None
        return number(self._state("bed_temperature"))

    async def async_booked(self, timeout: float) -> None:
        """Wait until a running booking is done; it reads values of the printer."""
        try:
            async with asyncio.timeout(timeout), self._lock:
                pass
        except TimeoutError:
            _LOGGER.warning("The booking takes too long, switching off anyway")

    async def async_print(self, filename: str) -> None:
        """Start a file on the printer."""
        check_file(filename)
        await self.hass.services.async_call(
            "moonraker", "send_gcode",
            {"device_id": self.device.id, "gcode": f'SDCARD_PRINT_FILE FILENAME="{filename}"', "wait": False},
            blocking=True,
        )

    async def async_start_print(self, filename: str, wait: bool = False) -> None:
        """Start a file; with a smart plug the printer is switched on first if necessary."""
        check_file(filename)
        if self.power:
            await self.power.async_on(file=filename, wait=wait)
            return
        if self.busy or self.print_state in ("", "unavailable", "unknown") or self.klipper_state not in ("ready", ""):
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="not_ready", translation_placeholders={"name": self.name})
        await self.async_print(filename)

    async def async_files(self) -> dict[str, Any]:
        """Files on the printer; the last known ones while it is off."""
        files = await self._list_files()
        if files is None:
            return {"files": self._data["files"], "saved": True}
        known = {(f["filename"], f.get("modified"), f.get("size")): f for f in self._data["files"]}
        files = [{**known.get((f.get("filename"), f.get("modified"), f.get("size")), {}),
                  **{k: v for k, v in f.items() if v is not None}} for f in files]
        saved = [{k: f[k] for k in FILE_FIELDS if f.get(k) is not None} for f in files[:FILES_MAX]]
        if saved != self._data["files"]:
            self._data["files"] = saved
            self._changed()
        return {"files": files, "saved": False}

    # --- YAML packages before 0.5.0 --------------------------------------

    def _legacy_active(self) -> bool:
        """True while the old automations still do the work."""
        return any(
            state.attributes.get("id") in LEGACY_AUTOMATIONS and state.state in (STATE_ON, STATE_OFF)
            for state in self.hass.states.async_all("automation")
        )

    @callback
    def _check_legacy(self) -> bool:
        """Take over values of the old packages and ask to remove them."""
        issue = f"legacy_{self.entry.entry_id}"
        if not self._legacy_active():
            ir.async_delete_issue(self.hass, DOMAIN, issue)
            return False
        ir.async_create_issue(
            self.hass, DOMAIN, issue, is_fixable=False, severity=ir.IssueSeverity.WARNING,
            translation_key="legacy_packages", translation_placeholders={"name": self.name},
        )
        # The packages were made for one Neptune; other printers start fresh
        if "neptune" in self.prefix:
            self._import_legacy()
        return True

    @callback
    def _import_legacy(self) -> None:
        def value(entity_id: str) -> str | None:
            state = self.hass.states.get(entity_id)
            return None if state is None or state.state in ("unknown", "unavailable") else state.state

        data = self._data
        if (booked := number(value("input_number.neptune_gebuchter_verbrauch"))) is not None:
            data["booked"] = booked if booked >= 0 else None
        if (last := number(value("input_number.neptune_verbrauch_stand"))) is not None:
            data["last"] = last
        if (material := value("input_text.neptune_material")) is not None:
            data["material"] = material
        if (spool := number(value("input_number.neptune_spulennummer"))) is not None:
            data["spool"] = int(spool)
            label = value("input_select.neptune_spule") or ""
            data["label"] = label if label.startswith(f"#{int(spool)} ") else self._label(int(spool))
        for key, old in LEGACY_ITEMS.items():
            item = data["maintenance"][key]
            if (at := number(value(f"input_number.neptune_wartung_{old}"))) is not None and at >= 0:
                item["at"] = at
            if (hours := number(value(f"input_number.neptune_intervall_{old}"))) is not None and hours >= 0:
                item["hours"] = int(hours)
            if (months := number(value(f"input_number.neptune_monate_{old}"))) is not None and months >= 0:
                item["months"] = int(months)
            on = value(f"input_datetime.neptune_wartung_am_{old}")
            if on and dt_util.parse_date(on[:10]):
                item["on"] = on[:10]
        self._changed()

    # --- events ----------------------------------------------------------

    @callback
    def _on_started(self, _hass: HomeAssistant) -> None:
        self._update_hours()
        self._tick()

    @callback
    def _on_tick(self, _now: datetime) -> None:
        self._tick()

    @callback
    def _tick(self) -> None:
        if self._check_legacy():
            return
        self._refresh_spool()
        self._follow_u1()
        self._check_twice()
        self._check_maintenance()
        self._run(self._book("tick"))

    @callback
    def _on_morning(self, _now: datetime) -> None:
        if not self._legacy_active():
            self._check_maintenance()

    @callback
    def _on_stop(self, _event: Event) -> None:
        if self._legacy_active() and "neptune" in self.prefix:
            self._import_legacy()

    @callback
    def _on_state(self, event: Event[EventStateChangedData]) -> None:
        old, new = event.data["old_state"], event.data["new_state"]
        if old is None or new is None or old.state == new.state or self._legacy_active():
            return
        if old.state in IDLE and new.state == "printing":
            self._removable = None
            self._run(self._book("start"))
            self._run(self._check_weight())
        elif old.state in ACTIVE and new.state == "complete":
            self._run(self._finish())
        elif old.state in ACTIVE and new.state not in ACTIVE:
            self._run(self._book("end"))
        if old.state in ACTIVE:
            self._report_state(new.state)

    @callback
    def _on_bed(self, event: Event[EventStateChangedData]) -> None:
        if self._removable is None or (new := event.data["new_state"]) is None:
            return
        file, until = self._removable
        if dt_util.utcnow() > until:
            self._removable = None
        elif (temp := number(new.state)) is not None and temp < BED_COLD:
            self._removable = None
            self._push(EVENT_REMOVABLE, text(self.hass, "removable", name=self.name),
                       text(self.hass, "removable_text", file=file, temp=BED_COLD))

    @callback
    def _on_filament(self, event: Event[EventStateChangedData]) -> None:
        """Only real changes that last, not the printer going on or off."""
        entity_id = event.data["entity_id"]
        old, new = event.data["old_state"], event.data["new_state"]
        if cancel := self._sensor_timer.pop(entity_id, None):
            cancel()
        states = (STATE_ON, STATE_OFF)
        if old is None or new is None or old.state == new.state or not {old.state, new.state} <= set(states):
            return

        @callback
        def stable(_now: datetime) -> None:
            self._sensor_timer.pop(entity_id, None)
            if self._legacy_active():
                return
            if new.state == STATE_OFF and self._state("current_print_state") != "printing":
                self.select_spool(None)
            elif new.state == STATE_ON and not self._data["spool"] and self._spoolman():
                self._ask_spool("which_spool", "which_spool_text")

        self._sensor_timer[entity_id] = async_call_later(self.hass, SENSOR_STABLE, stable)

    @callback
    def _on_action(self, event: Event) -> None:
        """Buttons in the notifications."""
        start = self._action("")
        action = str(event.data.get("action", ""))
        if not action.startswith(start) or self._legacy_active():
            return
        action = action.removeprefix(start)
        if action == "KEEP_ON" and self.power:
            self.power.keep_on()
            return
        if action == "IGNORE":
            self.watch.ignore()
            return
        if action == "PAUSE":
            self.pause()
            return
        paused = self._state("current_print_state") == "paused"
        if action == "MATERIAL_OK":
            self._data["material"] = ""
            self._dismiss("spool")
            self._changed()
        elif action.startswith("SPOOL_"):
            label = next((o for o in self.spool_options() if o.startswith(f"#{action[6:]} ")), None)
            if label:
                self._run(self._select_by_button(label))
        elif action == "RESUME" and paused:
            self._run(self._press("resume_print"))
        elif action == "CANCEL" and paused:
            self._push(
                EVENT_PAUSED, text(self.hass, "cancel_ask"), text(self.hass, "cancel_ask_text"), urgent=True,
                actions=[{"action": self._action("CANCEL_YES"), "title": text(self.hass, "cancel_yes")}],
            )
        elif action == "CANCEL_YES" and paused:
            self._run(self._press("cancel_print"))

    async def _press(self, button: str) -> None:
        await self.hass.services.async_call("button", "press", {"entity_id": self._id("button", button)}, blocking=True)

    # --- spools ----------------------------------------------------------

    def _spoolman(self) -> bool:
        return self.hass.services.has_service("spoolman", "use_spool_filament")

    def _spools(self) -> dict[int, dict[str, Any]]:
        """Spools of the Spoolman integration that are not archived."""
        spools: dict[int, dict[str, Any]] = {}
        for entity in er.async_get(self.hass).entities.values():
            if entity.platform != "spoolman" or entity.domain != "sensor":
                continue
            if (state := self.hass.states.get(entity.entity_id)) is None:
                continue
            a = state.attributes
            if not isinstance(a.get("id"), int) or a.get("filament_id") is None or a.get("archived"):
                continue
            entry = spools.setdefault(a["id"], {"left": None})
            title = " ".join(str(x) for x in (a.get("filament_material"), a.get("filament_name")) if x)
            vendor = a.get("filament_vendor_name")
            entry["label"] = f"#{a['id']} {title}" + (f" ({vendor})" if vendor else "")
            if (left := number(a.get("remaining_weight"))) is not None:
                entry["left"] = left
        return dict(sorted(spools.items()))

    def _label(self, spool: int) -> str:
        found = self._spools().get(spool)
        return found["label"] if found else f"#{spool} "

    @property
    def spool_label(self) -> str:
        """Text of the loaded spool."""
        return self._data["label"] if self._data["spool"] else text(self.hass, "none")

    def spool_options(self) -> list[str]:
        """Choices, always including the current one."""
        options = [spool["label"] for spool in self._spools().values()]
        if self._data["spool"] and self._data["label"] not in options:
            options.insert(0, self._data["label"])
        return [text(self.hass, "none"), *options]

    @callback
    def _refresh_spool(self) -> None:
        """Follow renamed spools; clear a spool that is gone from Spoolman."""
        spools = self._spools()
        spool = self._data["spool"]
        if not spool or not spools or spool in spools:
            self._missing = 0
            if spool in spools:
                self._data["label"] = spools[spool]["label"]
        else:
            self._missing += 1
            if self._missing >= 2:  # not just Spoolman still loading
                self._missing = 0
                self.select_spool(None)
        async_dispatcher_send(self.hass, self.signal)

    @callback
    def select_spool(self, label: str | None) -> None:
        """Change the loaded spool and book what belongs to the previous one."""
        found = re.match(r"#(\d+) ", label or "")
        new = int(found[1]) if found else 0
        if self._legacy_active():
            _LOGGER.warning("Spool not changed: the old YAML packages are still active")
            async_dispatcher_send(self.hass, self.signal)
            return
        if new == self._data["spool"]:
            return
        previous = (self._data["spool"], self._data["label"])
        self._data["spool"], self._data["label"] = new, label if new else ""
        self._changed()
        self._check_twice()
        self._run(self._book("spool", previous))

    # --- one place per spool ---------------------------------------------

    @property
    def spool(self) -> int:
        """Number of the loaded spool, 0 = none."""
        return self._data["spool"]

    @property
    def busy(self) -> bool:
        """A print is running or paused."""
        return self._state("current_print_state") in ACTIVE

    async def async_release(self) -> None:
        """Give up the spool because it is used elsewhere."""
        self.select_spool(None)

    async def async_select_spool(self, label: str) -> None:
        """Change the loaded spool and take it off any other place."""
        found = re.match(r"#(\d+) ", label)
        spool = int(found[1]) if found else 0
        if not spool or spool == self.spool or self._legacy_active():
            self.select_spool(label)
            return
        places = places_of(self.hass, spool, self)
        if busy := [place.name for place in places if place.busy]:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="spool_in_use",
                translation_placeholders={"spool": str(spool), "place": ", ".join(busy)},
            )
        moved = []
        for place in places:
            try:
                await place.release()
                moved.append(place.name)
            except (HomeAssistantError, vol.Invalid) as err:
                _LOGGER.warning("Spool %s could not be taken off %s: %s", spool, place.name, err)
        self.select_spool(label)
        if moved:
            self._moved(spool, self.name, ", ".join(moved))

    async def _select_by_button(self, label: str) -> None:
        try:
            await self.async_select_spool(label)
        except ServiceValidationError as err:
            values = err.translation_placeholders or {}
            title = text(self.hass, "in_use", spool=values["spool"])
            message = text(self.hass, "in_use_text", old=values["place"])
            self._notice("in_use", title, message)
            self._push(EVENT_SPOOL, title, message, urgent=True, tag="place")

    @callback
    def _moved(self, spool: int, new: str, old: str) -> None:
        self._notice("moved", text(self.hass, "moved", spool=spool),
                     text(self.hass, "moved_text", new=new, old=old))

    @callback
    def _follow_u1(self) -> None:
        """The U1 card does not know the other printers, so watch what it assigns."""
        if new := {entity.entity_id for entity in u1_sensors(self.hass)} - self._followed:
            self._followed |= new
            self._unsubs.append(async_track_state_change_event(self.hass, list(new), self._on_u1))

    @callback
    def _on_u1(self, event: Event[EventStateChangedData]) -> None:
        old, new = u1_spools(event.data["old_state"]), u1_spools(event.data["new_state"])
        spool = self.spool
        if not spool or new is None or self._legacy_active():
            return
        heads = {head for head, assigned in new.items() if assigned["id"] == spool}
        before = {head for head, assigned in (old or {}).items() if assigned["id"] == spool}
        if old is not None and heads == before:
            return
        # Chosen by hand just now: it is there. The U1 card also assigns by colour, that may be wrong.
        chosen = old is not None and not before and any(new[head].get("manual") for head in heads)
        if chosen and not self.busy:
            names = ", ".join(place.name for place in places_of(self.hass, spool, self))
            self.select_spool(None)
            self._moved(spool, names, self.name)
        else:
            self._check_twice()

    @callback
    def _check_twice(self) -> None:
        """Report a spool that is assigned in two places."""
        spool = self.spool
        names = ", ".join(place.name for place in places_of(self.hass, spool, self)) if spool else ""
        key = f"{spool} {names}" if names else ""
        if key == self._twice:
            return
        self._twice = key
        if not key:
            self._dismiss("twice")
            return
        title = text(self.hass, "twice", spool=spool)
        message = text(self.hass, "twice_text", name=self.name, old=names)
        self._notice("twice", title, message)
        self._push(EVENT_SPOOL, title, message, tag="place")

    # --- booking ---------------------------------------------------------

    async def _book(self, trigger: str, previous: tuple[int, str] | None = None) -> None:
        """Compare the usage with what is booked and book the difference."""
        # Values at the moment of the event: after a cancel the usage can drop to 0 at once
        used_then = number(self._state("filament_used"))
        status_then = self._state("current_print_state")
        current = (self._data["spool"], self._data["label"])
        async with self._lock:
            if trigger in ("start", "end"):
                await asyncio.sleep(SETTLE)
                current = (self._data["spool"], self._data["label"])
            if not self._spoolman():
                return
            data = self._data
            status = status_then if trigger == "spool" else self._state("current_print_state")
            used = number(self._state("filament_used"))
            if trigger == "end" and used_then is not None:
                used = max(used_then, used or 0)
            if data["booked"] is None:  # very first run: an old print is not booked
                if used is not None:
                    data["booked"] = data["last"] = round(used, 3)
                    self._changed()
                return

            # Clearly less than before means that the old print is over
            new_print = trigger == "start" or (used is not None and used < data["last"] - 0.2)
            total = data["last"] if new_print else max(used or 0, data["last"])
            data["last"] = round(total, 3)
            missing = round(total - data["booked"], 3)
            # The usage so far belongs to the previous spool if its material fits
            target = next(
                (s for s in (previous, current) if s and s[0] and self._fits(s[1])), (0, "")
            )[0]
            due = missing >= 0.01 and (
                new_print
                or trigger == "end"
                or status in IDLE
                or (trigger == "spool" and status != "printing")
            )
            if due and target:
                data["pending"].append({"spool": target, "length": missing})
                data["booked"] = data["last"]
            if new_print and (status == "printing" or not due or target):
                if due and not target:
                    self._notice("lost", text(self.hass, "lost", name=self.name),
                                 text(self.hass, "lost_text", length=self._length(missing)))
                data["booked"] = 0.0
                data["last"] = round(used or 0, 3)
                if status == "printing":
                    found = MATERIAL.findall(self._state("filename"))
                    data["material"] = found[-1] if found else ""
            self._changed()
            await self._flush()
            self._spool_messages(trigger, current, status, due and not target, missing)

    def _fits(self, label: str) -> bool:
        return re.sub(r"^#\d+ ", "", label).startswith(self._data["material"])

    async def _flush(self) -> None:
        """Hand open bookings to Spoolman; what fails is tried again later."""
        while self._data["pending"]:
            job = self._data["pending"][0]
            try:
                await self.hass.services.async_call(
                    "spoolman", "use_spool_filament",
                    {"id": str(job["spool"]), "use_length": round(job["length"] * 1000, 1)}, blocking=True,
                )
            except (HomeAssistantError, vol.Invalid) as err:
                spools = self._spools()
                if not spools or job["spool"] in spools:
                    _LOGGER.warning("Spoolman did not accept the booking, trying again later: %s", err)
                    return
                self._notice("lost", text(self.hass, "lost", name=self.name),
                             text(self.hass, "gone_text", length=self._length(job["length"]), spool=job["spool"]))
            self._data["pending"].pop(0)
            self._changed()

    @callback
    def _spool_messages(
        self, trigger: str, current: tuple[int, str], status: str, unassigned: bool, missing: float
    ) -> None:
        spool, label = current
        fits = bool(spool) and self._fits(label)
        material = self._data["material"]
        if trigger == "start" and not spool:
            self._ask_spool("no_spool", "no_spool_text")
        elif spool and not fits and (trigger == "start" or (trigger == "spool" and status in ACTIVE)):
            self._ask_spool("wrong", "wrong_text", confirm=True, material=material, spool=label)
        elif trigger == "start":
            self._ask_spool("printing", "printing_text", urgent=False, spool=label)
        elif trigger == "end" and unassigned:
            self._ask_spool("open", "open_text_material" if material else "open_text", confirm=bool(spool),
                            length=self._length(missing), material=material)
        elif trigger == "spool" and fits:
            self._dismiss("spool")

    def _length(self, metres: float) -> str:
        return f"{metres:.2f}".replace(".", "," if self.hass.config.language.startswith("de") else ".")

    async def _file(self, filename: str) -> dict[str, Any]:
        """What the slicer wrote into a file on the printer, empty if unknown."""
        file = next((f for f in await self._list_files() or [] if f.get("filename") == filename), None)
        return {**file, **await self.async_file_details(file)} if file else {}

    async def _list_files(self) -> list[dict[str, Any]] | None:
        """All print files, newest first; None if the printer does not answer."""
        if not self.hass.services.has_service("moonraker", "list_files"):
            return None
        try:
            result = await self.hass.services.async_call(
                "moonraker", "list_files", {"device_id": self.device.id, "recursive": True},
                blocking=True, return_response=True,
            )
        except (HomeAssistantError, vol.Invalid) as err:
            _LOGGER.debug("File list not available: %s", err)
            return None
        return list((result or {}).get("files", []))

    async def async_file_details(self, file: dict[str, Any]) -> dict[str, Any]:
        """Slicer details that Moonraker did not list, read from the file itself."""
        missing = [field for field in FIELDS if not file.get(field)]
        if "filament_weight_total" not in missing and "estimated_time" not in missing:
            return {}
        key = (file["filename"], file.get("modified"), file.get("size"))
        if (details := self._details.get(key)) is None:
            async with self._reading:
                if (details := self._details.get(key)) is None:
                    entry = self.moonraker_entry()
                    details = await async_details(self.hass, entry.data if entry else {}, file["filename"])
                    if details is None:
                        return {}  # try again next time
                    if len(self._details) >= DETAILS_MAX:
                        self._details.pop(next(iter(self._details)))
                    self._details[key] = details
                    for saved in self._data["files"]:
                        if (saved["filename"], saved.get("modified"), saved.get("size")) == key:
                            saved.update(details)
                            self._changed()
        return {field: details[field] for field in missing if field in details}

    async def _check_weight(self) -> None:
        """Warn when the spool has less filament than the file needs."""
        await asyncio.sleep(SETTLE)
        left = (self._spools().get(self._data["spool"]) or {}).get("left")
        if left is None:
            return
        need = number((await self._file(self._state("filename"))).get("filament_weight_total"))
        if need is not None and need > left:
            self._push(EVENT_SPOOL, text(self.hass, "short", name=self.name),
                       text(self.hass, "short_text", need=round(need), left=round(left)), urgent=True, tag="weight")

    # --- maintenance -----------------------------------------------------

    @callback
    def _on_hours(self, _event: Event[EventStateChangedData]) -> None:
        if self._update_hours() and not self._legacy_active():
            self._check_maintenance()

    @callback
    def _update_hours(self) -> bool:
        """Read "346h 44m 10s"; keep the last value while the printer is off."""
        found = re.match(r"(\d+)h (\d+)m", self._state("totals_print_time"))
        if not found:
            return False
        hours = round(int(found[1]) + int(found[2]) / 60, 2)
        if hours == self._data["hours"]:
            return False
        self._data["hours"] = hours
        return True

    def maintenance_items(self) -> list[dict[str, Any]]:
        """Active items with their progress."""
        hours, today = self._data["hours"], dt_util.now().date()
        items = []
        for key in MAINTENANCE:
            item = self._data["maintenance"][key]
            if not item["hours"] and not item["months"]:
                continue
            since = max(hours - item["at"], 0) if hours is not None and item["at"] is not None else 0
            days = max((today - date.fromisoformat(item["on"])).days, 0)
            items.append({
                "key": key,
                "name": text(self.hass, key),
                "interval": item["hours"],
                "since": round(since, 1),
                "months": item["months"],
                "since_days": days,
                "due": bool(item["hours"] and since >= item["hours"])
                or bool(item["months"] and days >= item["months"] * DAYS_PER_MONTH),
            })
        return items

    def intervals(self) -> dict[str, tuple[int, int]]:
        """Intervals of all items in print hours and months."""
        return {key: (i["hours"], i["months"]) for key, i in self._data["maintenance"].items()}

    @callback
    def set_interval(self, key: str, hours: int, months: int) -> None:
        """Change an interval; 0 switches it off."""
        self._data["maintenance"][key].update(hours=hours, months=months)
        self._check_maintenance()

    @callback
    def maintenance_done(self, key: str) -> None:
        """Start counting again."""
        self._data["maintenance"][key].update(at=self._data["hours"], on=dt_util.now().date().isoformat())
        self._check_maintenance()

    @callback
    def _check_maintenance(self) -> None:
        if self._data["hours"] is not None:
            for item in self._data["maintenance"].values():
                if item["at"] is None:
                    item["at"] = self._data["hours"]
        due = {item["key"]: item["name"] for item in self.maintenance_items() if item["due"]}
        new = set(due) - set(self._data["notified"])
        self._data["notified"] = list(due)
        title, names = text(self.hass, "maintenance", name=self.name), ", ".join(due.values())
        if EVENT_MAINTENANCE in self._events and due:
            self._notice("maintenance", title, names)
            if new:
                self._push(EVENT_MAINTENANCE, title, names, tag="maintenance")
        else:
            self._dismiss("maintenance")
        self._changed()

    # --- notifications ---------------------------------------------------

    def action(self, name: str) -> str:
        """Id of a button in a notification."""
        return self._action(name)

    @callback
    def pause(self) -> None:
        """Pause a running print."""
        if self.print_state == "printing":
            self._run(self._press("pause_print"))

    @callback
    def push(self, event: str, title: str, message: str, **more: Any) -> None:
        """Send a notification if its kind is switched on."""
        self._push(event, title, message, **more)

    @property
    def _events(self) -> list[str]:
        return self.entry.options.get(CONF_EVENTS, EVENTS)

    def _action(self, name: str) -> str:
        return f"MPC_{self.entry.entry_id[-8:]}_{name}"

    @callback
    def _notice(self, key: str, title: str, message: str) -> None:
        persistent_notification.async_create(self.hass, message, title, f"{DOMAIN}_{key}_{self.entry.entry_id}")

    @callback
    def _dismiss(self, key: str) -> None:
        """Remove a notice in Home Assistant and, for the spool, on the phones."""
        persistent_notification.async_dismiss(self.hass, f"{DOMAIN}_{key}_{self.entry.entry_id}")
        if key == "spool":
            self._send({"message": "clear_notification", "data": {"tag": f"{DOMAIN}_spool_{self.entry.entry_id}"}})

    @callback
    def _push(
        self, event: str, title: str, message: str, *, urgent: bool = False, critical: bool = False, sound: bool = True,
        actions: list[dict[str, str]] | None = None, image: bool = False, tag: str = "print",
    ) -> None:
        if event not in self._events:
            return
        data: dict[str, Any] = {
            "tag": f"{DOMAIN}_{tag}_{self.entry.entry_id}",
            "actions": actions or [],
            "push": {"interruption-level": "time-sensitive" if urgent else "active"},
        }
        if critical:  # comes through every focus; its sound ignores the mute switch, so it is either loud or none
            loud = {"name": "default", "critical": 1, "volume": 1.0}
            data["push"] = {"interruption-level": "critical", "sound": loud if sound else "none"}
            data |= {"ttl": 0, "priority": "high"}
            if sound:
                data["channel"] = "alarm_stream"  # Android: like the alarm clock
        if image and (camera := self.entry.options.get(CONF_CAMERA)):
            data["image"] = f"/api/camera_proxy/{camera}"
        self._send({"title": title, "message": message, "data": data})

    @callback
    def _send(self, payload: dict[str, Any]) -> None:
        for service in self.entry.options.get(CONF_NOTIFY, []):
            self._run(self._notify(service, payload))

    async def _notify(self, service: str, payload: dict[str, Any]) -> None:
        try:
            await self.hass.services.async_call("notify", service, payload, blocking=True)
        except (HomeAssistantError, vol.Invalid) as err:
            _LOGGER.warning("Notification to %s failed: %s", service, err)

    @callback
    def _ask_spool(self, title: str, message: str, *, urgent: bool = True, confirm: bool = False, **values: Any) -> None:
        """Message with the spools as buttons."""
        if EVENT_SPOOL not in self._events:
            return
        title = text(self.hass, title, name=self.name, **values)
        message = text(self.hass, message, **values)
        actions = []
        if confirm:
            actions.append({"action": self._action("MATERIAL_OK"), "title": text(self.hass, "material_ok")})
        actions += [
            {"action": self._action(f"SPOOL_{option[1:].split(' ')[0]}"), "title": option}
            for option in self.spool_options()[1:]
            if option != self.spool_label
        ]
        if urgent:
            self._notice("spool", title, message)
        self._push(EVENT_SPOOL, title, message, urgent=urgent, actions=actions[:9], tag="spool")

    def _title(self) -> str:
        """File name without its ending."""
        return re.sub(r"(?i)\.gcode$", "", self._state("filename"))

    async def _finish(self) -> None:
        """Book the finished print, then report it with the filament used."""
        title, filename = self._title(), self._state("filename")
        used = number(self._state("filament_used"))
        self._removable = (title, dt_util.utcnow() + REMOVABLE_WAIT)
        await self._book("end")
        if EVENT_DONE not in self._events:
            return
        used = max(used or 0, number(self._state("filament_used")) or 0)
        lines = [title, *await self._usage(filename, used)]
        self._push(EVENT_DONE, text(self.hass, "done", name=self.name), "\n".join(lines), image=True)

    async def _usage(self, filename: str, used: float) -> list[str]:
        """Filament used, compared with the slicer, and what is left on the spool."""
        if used <= 0:
            return []
        file = await self._file(filename)
        # Moonraker gives the planned length in millimetres
        planned, weight = number(file.get("filament_total")), number(file.get("filament_weight_total"))
        ratio = used * 1000 / planned if planned else None
        if ratio is None:
            lines = [text(self.hass, "used_only", used=f"{self._length(used)} m")]
        else:
            values = (f"{round(weight * ratio)} g", f"{round(weight)} g") if weight else (
                f"{self._length(used)} m", f"{self._length(planned / 1000)} m")
            lines = [text(self.hass, "used", used=values[0], planned=values[1])]
            if abs(ratio - 1) > USAGE_TOLERANCE and abs(used - planned / 1000) > 1:
                lines.append(text(self.hass, "used_differs", percent=round(abs(ratio - 1) * 100)))
        spool = self._data["spool"]
        left = (self._spools().get(spool) or {}).get("left")
        booked = self._data["booked"] is not None and abs(self._data["booked"] - self._data["last"]) < 0.01
        if left is not None and booked and not self._data["pending"]:
            lines.append(text(self.hass, "left", spool=spool, left=round(left)))
        return lines

    @callback
    def _report_state(self, status: str) -> None:
        """Paused or failed, with a picture."""
        file = self._title()
        if status == "paused":
            self._push(
                EVENT_PAUSED, text(self.hass, "paused", name=self.name), file, urgent=True, image=True,
                actions=[
                    {"action": self._action("RESUME"), "title": text(self.hass, "resume")},
                    {"action": self._action("CANCEL"), "title": text(self.hass, "cancel")},
                ],
            )
        elif status == "error":
            message = self._state("current_print_message")
            known = message not in ("", "unknown", "unavailable")
            self._push(EVENT_ERROR, text(self.hass, "error", name=self.name),
                       f"{file}: {message}" if known else file, urgent=True, image=True)
