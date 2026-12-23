"""Smart plug of the printer: switch on and wait, start a print after that, switch off after a print or when idle."""

from __future__ import annotations

import asyncio
import contextlib
import logging
import re
import time
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import Event, EventStateChangedData, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.entity_component import async_update_entity
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval

from .const import (
    ACTIVE,
    CONF_IDLE_OFF,
    CONF_OFF_DELAY,
    CONF_OFF_TEMP,
    CONF_POWER_SWITCH,
    CONF_SHUTDOWN,
    DEFAULT_OFF_DELAY,
    DEFAULT_OFF_TEMP,
    DOMAIN,
    EVENT_POWER,
)
from .texts import reason, text

if TYPE_CHECKING:
    from .printer import Printer

_LOGGER = logging.getLogger(__name__)

OFFLINE = ("", "unavailable", "unknown")
BAD_NAME = re.compile(r'["\\;\r\n]')  # would end the file name in the G-code line
TICK = timedelta(seconds=30)
POLL = 5
BOOT_MIN = 10  # right after switching on the values may still be the old ones
BOOT_MAX = 300
RELOAD = 20  # the Moonraker integration waits up to 10 minutes between two tries of its own
SHUTDOWN_MAX = 60
SHUTDOWN_SETTLE = 10  # the system ends later than its network
BOOKING_MAX = 30
COOL_STEP = 1.0
ARMED_MAX = 6 * 3600  # Home Assistant was off for long; the printer may have been used since
COOL_STALL = 1800  # no longer getting colder counts as cooled down, e.g. in summer
IDLE_WARN = 300


def failure(key: str, **values: str) -> HomeAssistantError:
    """Error with a translated message."""
    return HomeAssistantError(translation_domain=DOMAIN, translation_key=key, translation_placeholders=values)


class Power:
    """Exists only if a smart plug is selected in the options."""

    def __init__(self, printer: Printer) -> None:
        """Prepare; nothing runs before start()."""
        self.printer = printer
        self.hass = printer.hass
        self.options = printer.entry.options
        self.plug: str = self.options[CONF_POWER_SWITCH]
        self.phase = ""  # "starting" or "stopping"
        self.file = ""  # print that starts as soon as the printer is ready
        self.error = ""
        self._boot: asyncio.Task[None] | None = None
        self._cool: tuple[float, float] | None = None
        self._idle: float | None = None
        self._warned = False

    def start(self) -> list[Callable[[], None]]:
        """Begin to follow plug and printer."""
        if self.armed and time.time() - self._data["armed"] > ARMED_MAX:
            self._disarm()
        return [
            async_track_state_change_event(self.hass, self.plug, self._on_plug),
            async_track_state_change_event(self.hass, self.printer.state_id, self._on_state),
            async_track_time_interval(self.hass, self._on_tick, TICK),
        ]

    # --- state -------------------------------------------------------------

    @property
    def _data(self) -> dict[str, Any]:
        return self.printer.power_data

    @property
    def is_on(self) -> bool | None:
        """State of the plug, None if it does not answer."""
        state = self.hass.states.get(self.plug)
        return {STATE_ON: True, STATE_OFF: False}.get(state.state) if state else None

    @property
    def online(self) -> bool:
        """The printer reports a print state."""
        return self.printer.print_state not in OFFLINE

    @property
    def ready(self) -> bool:
        """The printer accepts a print."""
        return self.online and not self.printer.busy and self.printer.klipper_state in ("ready", "")

    @property
    def printing(self) -> bool:
        """Printing or paused; while the printer does not answer, the last known state counts."""
        return self.printer.busy or (not self.online and self._data["active"] and self.is_on is not False)

    @property
    def armed(self) -> bool:
        """The print is over and the printer goes off once it has cooled down."""
        return self._data["armed"] is not None

    @property
    def auto_off(self) -> bool:
        """Switch off after every print."""
        return self._data["auto_off"]

    def attributes(self) -> dict[str, Any]:
        """Details for the card."""
        return {
            "phase": self.phase,
            "file": self.file,
            "error": self.error,
            "off_waiting": self.armed,
            "off_temperature": self.options.get(CONF_OFF_TEMP, DEFAULT_OFF_TEMP),
        }

    # --- events ------------------------------------------------------------

    @callback
    def _on_plug(self, event: Event[EventStateChangedData]) -> None:
        new = event.data["new_state"]
        if new and new.state == STATE_OFF:
            self._disarm()
            self._reset_idle()
        self.printer.changed()

    @callback
    def _on_state(self, event: Event[EventStateChangedData]) -> None:
        old, new = event.data["old_state"], event.data["new_state"]
        # Straight from printing to standby: cancelled. After a power failure it goes through unavailable.
        self._follow(bool(old and new and old.state in ACTIVE and new.state == "standby"))

    @callback
    def _follow(self, cancelled: bool = False) -> None:
        """Notice the start and the end of a print, also one that ended while Home Assistant was restarting."""
        state = self.printer.print_state
        if state in OFFLINE:
            return
        if state in ACTIVE:
            if not self._data["active"] or self.armed:
                self._data["active"] = True
                self._disarm()
                self.printer.changed()
        elif self._data["active"]:
            self._data["active"] = False
            if self.auto_off and (cancelled or state in ("complete", "cancelled")):
                self._data["armed"] = time.time()
                self._cool = None
            self.printer.changed()

    @callback
    def _on_tick(self, _now: datetime) -> None:
        self._follow()
        self._check_auto_off()
        self._check_idle()

    # --- switching off by itself --------------------------------------------

    @callback
    def set_auto_off(self, value: bool) -> None:
        """Counts from the next end of a print; switching it off also stops a waiting one."""
        self._data["auto_off"] = value
        if not value:
            self._disarm()
        self.printer.changed()

    @callback
    def keep_on(self) -> None:
        """Do not switch off this time."""
        self._disarm()
        self._reset_idle()
        self.printer.changed()

    @callback
    def _disarm(self) -> None:
        self._data["armed"] = None
        self._cool = None

    @callback
    def _reset_idle(self, since: float | None = None) -> None:
        self._idle, self._warned = since, False

    @callback
    def _check_auto_off(self) -> None:
        """Wait for the delay and until nozzle and bed are cold."""
        if not self.armed or self.phase or not self.online or not self.is_on:
            return
        now, (temps, heating) = time.time(), self.printer.heaters()
        if heating or not temps:
            self._cool = None
            return
        if now - self._data["armed"] < max(self.options.get(CONF_OFF_DELAY, DEFAULT_OFF_DELAY), 1) * 60:
            return
        hottest = max(temps)
        if hottest >= self.options.get(CONF_OFF_TEMP, DEFAULT_OFF_TEMP):
            if self._cool is None or hottest <= self._cool[0] - COOL_STEP:
                self._cool = (hottest, now)
            if now - self._cool[1] < COOL_STALL:
                return
        self._disarm()
        self._start(self._off_by_itself())

    @callback
    def _check_idle(self) -> None:
        """Switch off when nothing was printed or heated for a while."""
        limit = self.options.get(CONF_IDLE_OFF, 0) * 60
        if not limit or not self.is_on or not self.online:
            self._reset_idle()
            return
        now = time.time()
        if self._idle is None or self.printer.busy or self.phase or self.armed or self.printer.heaters()[1]:
            self._reset_idle(now)
            return
        idle = now - self._idle
        if idle >= limit:
            self._reset_idle()
            self._start(self._off_by_itself())
        elif not self._warned and limit > IDLE_WARN and idle >= limit - IDLE_WARN:
            self._warned = True
            self._push("idle", minutes=round(idle / 60), left=round((limit - idle) / 60), keep=True)

    async def _off_by_itself(self) -> None:
        bed = self.printer.removable_bed()
        try:
            await self.async_off(automatic=True)
        except (HomeAssistantError, vol.Invalid) as err:
            self._push("not_off", error=reason(self.hass, err))
            return
        if self.is_on:
            return
        if bed is None:
            self._push("off")
        else:  # the message that the part can be taken off will not come any more
            self._push("off_warm", temp=round(bed))

    def _start(self, job: Any) -> asyncio.Task[None]:
        return self.printer.entry.async_create_background_task(self.hass, job, f"{DOMAIN} power")

    @callback
    def _push(self, key: str, *, keep: bool = False, **values: Any) -> None:
        actions = [{"action": self.printer.action("KEEP_ON"), "title": text(self.hass, "keep_on")}] if keep else None
        self.printer.push(
            EVENT_POWER, text(self.hass, f"power_{key}", name=self.printer.name),
            text(self.hass, f"power_{key}_text", **values), actions=actions, tag="power",
        )

    # --- off ----------------------------------------------------------------

    async def async_off(self, *, force: bool = False, automatic: bool = False) -> None:
        """Shut the printer down, then cut the power. Refused while printing."""
        if self.phase:
            raise failure("power_busy", name=self.printer.name)
        if self.is_on is False:
            return
        self._refuse(force)
        self._set("stopping")
        try:
            await self.printer.async_booked(BOOKING_MAX)
            await self._refresh()
            if automatic and (not self.online or self.printer.heaters()[1]):
                return
            self._refuse(force)
            if self.online and self.options.get(CONF_SHUTDOWN, True):
                await self._shutdown()
                if self.online:
                    self._refuse(force)
            await self._switch("turn_off")
            self._data["active"] = False
            self._disarm()
        finally:
            self._set("")

    def _refuse(self, force: bool) -> None:
        if not force and self.printing:
            raise failure("power_printing", name=self.printer.name)

    async def _shutdown(self) -> None:
        """Let the system on the printer end properly, if it can be told to."""
        if not self.hass.states.get(self.printer.shutdown_id):
            return
        try:
            await self.hass.services.async_call(
                "button", "press", {"entity_id": self.printer.shutdown_id}, blocking=True)
        except (HomeAssistantError, OSError, TimeoutError) as err:  # the connection may end before the answer
            _LOGGER.debug("Shutting down: %s", err)
        end = time.monotonic() + SHUTDOWN_MAX
        while self.online and time.monotonic() < end:
            await asyncio.sleep(POLL)
            await self._refresh()
        await asyncio.sleep(SHUTDOWN_SETTLE)

    async def _switch(self, action: str) -> None:
        await self.hass.services.async_call("homeassistant", action, {"entity_id": self.plug}, blocking=True)

    async def _refresh(self) -> None:
        """Ask the printer now instead of waiting for the next poll."""
        entry = self.printer.moonraker_entry()
        if entry and entry.state is ConfigEntryState.LOADED:
            await async_update_entity(self.hass, self.printer.state_id)

    @callback
    def _set(self, phase: str) -> None:
        self.phase = phase
        if phase:
            self.error = ""
        self.printer.changed()

    # --- on -----------------------------------------------------------------

    async def async_on(self, *, file: str = "", wait: bool = False) -> None:
        """Switch on; the waiting for the printer goes on in the background."""
        if self.phase == "stopping":
            raise failure("power_busy", name=self.printer.name)
        if file:
            check_file(file)
            if self.printing:
                raise failure("power_printing", name=self.printer.name)
            self.file = file
        if self._boot is None or self._boot.done():
            if self.is_on is None:
                self.file = ""
                raise failure("power_no_plug", plug=self.plug)
            self._set("starting")
            self._boot = self._start(self._wait_ready())
        else:
            self.printer.changed()
        if wait:
            await asyncio.shield(self._boot)
            if self.error:
                raise HomeAssistantError(self.error)

    @callback
    def cancel_start(self) -> None:
        """Leave the printer on, but do not print."""
        self.file = ""
        self.printer.changed()

    async def _wait_ready(self) -> None:
        """Until Klipper is ready, then start the print that was asked for."""
        try:
            if not self.is_on:
                self._data["active"] = False
                await self._switch("turn_on")
                await asyncio.sleep(BOOT_MIN)
            end, reloaded = time.monotonic() + BOOT_MAX, time.monotonic()
            await self._refresh()
            while not self.ready:
                if self.printer.busy:
                    raise failure("power_printing", name=self.printer.name)
                if time.monotonic() > end:
                    raise failure("power_timeout", name=self.printer.name, minutes=str(BOOT_MAX // 60))
                await asyncio.sleep(POLL)
                entry = self.printer.moonraker_entry()
                if entry and entry.state is ConfigEntryState.SETUP_RETRY:
                    if time.monotonic() - reloaded >= RELOAD:
                        with contextlib.suppress(HomeAssistantError):
                            await self.hass.config_entries.async_reload(entry.entry_id)
                        reloaded = time.monotonic()
                else:
                    await self._refresh()
            if self.file:
                if self.printer.heaters()[1]:  # somebody uses the printer
                    raise failure("power_in_use", name=self.printer.name)
                await self.printer.async_print(self.file)
        except (HomeAssistantError, vol.Invalid) as err:
            self.error = reason(self.hass, err)
            if self.file:
                self._push("no_print", file=self.file, error=self.error)
        finally:
            self.file = ""
            self._reset_idle()
            self._set("")


def check_file(name: str) -> None:
    """Refuse names that would change the G-code line."""
    if not name or BAD_NAME.search(name):
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="bad_file_name")
