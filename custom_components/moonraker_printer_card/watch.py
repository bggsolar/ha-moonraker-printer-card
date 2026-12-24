"""Spaghetti detection: checks camera pictures during a print with the app "Print Watch" from this repository.

One suspicious picture means little: a purge line, a reflection or a busy background can be the reason.
So the score is averaged over about two minutes, and several pictures must be suspicious themselves.
The print is paused only if that is switched on, and only once per print, so a false alarm can be overruled.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

import aiohttp
from homeassistant.components.camera import async_get_image
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util.hass_dict import HassKey

from .const import (
    ACTIVE,
    CONF_CAMERA,
    CONF_EVENTS,
    CONF_SENSITIVITY,
    CONF_WATCH,
    CONF_WATCH_SOUND,
    CONF_WATCH_PAUSE,
    DEFAULT_SENSITIVITY,
    DOMAIN,
    EVENT_SPAGHETTI,
    SENSITIVITIES,
)
from .texts import text

if TYPE_CHECKING:
    from .printer import Printer

_LOGGER = logging.getLogger(__name__)

APP_SLUG = "print_watch"
APP: HassKey[dict[str, Any]] = HassKey(f"{DOMAIN}_{APP_SLUG}")

INTERVAL = timedelta(seconds=10)
GRACE = 300  # purge line and first layer, seconds
SPAN = 12  # pictures in the average
WEIGHT = 2 / (SPAN + 1)
MIN_SUSPICIOUS = 4  # of the last SPAN pictures
MAX_SCORE = 1.5  # one picture with many places must not decide alone
FAILURES = 3  # in a row, until the card says that nothing is checked
RETRY = 60
REPEAT = 900  # the next message about the same print, at the earliest


def _store(hass: HomeAssistant) -> Store[dict[str, Any]]:
    return Store(hass, 1, f"{DOMAIN}.{APP_SLUG}", private=True)


async def async_load_app(hass: HomeAssistant) -> None:
    """Read how to reach the app; it announces itself again after every start."""
    hass.data.setdefault(APP, {}).update(await _store(hass).async_load() or {})


async def async_set_app(hass: HomeAssistant, slug: str, config: dict[str, Any]) -> bool:
    """Remember the app that the Supervisor announced; False if it is not ours."""
    token, port = config.get("token"), config.get("port")
    if not slug.endswith(f"_{APP_SLUG}") or not isinstance(token, str) or not token or not isinstance(port, int):
        return False
    # The host follows from the slug that the Supervisor vouches for, pictures go nowhere else
    app = {"url": f"http://{slug.replace('_', '-')}:{port}", "token": token}
    hass.data.setdefault(APP, {}).update(app)
    await _store(hass).async_save(app)
    return True


def with_event(events: list[str], event: str) -> list[str]:
    """Switch on messages of a kind that did not exist yet when the others were chosen."""
    return [*(e for e in events if e != event), event]


class Watch:
    """The options are read where they are used, so changing them does not disturb a print."""

    def __init__(self, printer: Printer) -> None:
        """Prepare; nothing runs before start()."""
        self.printer = printer
        self.hass = printer.hass
        self.alarm = False
        self.ignored = False  # for this print
        self._average = 0.0
        self._suspicious: deque[bool] = deque(maxlen=SPAN)
        self._since = time.monotonic()
        self._pushed: float | None = None
        self._paused = False  # already paused this print once
        self._failures = 0
        self._next = 0.0
        self._running = False
        self._shown: Any = None

    def start(self) -> list[Callable[[], None]]:
        """Begin to follow the printer."""
        return [
            async_track_state_change_event(self.hass, self.printer.state_id, self._on_state),
            async_track_time_interval(self.hass, self._on_time, INTERVAL),
        ]

    # --- settings ------------------------------------------------------------

    @property
    def enabled(self) -> bool:
        """Switched on by the user."""
        return self.printer.entry.options.get(CONF_WATCH, False)

    @property
    def camera(self) -> str:
        """Camera to check."""
        return self.printer.entry.options.get(CONF_CAMERA, "")

    @property
    def sensitivity(self) -> str:
        """Chosen level."""
        return self.printer.entry.options.get(CONF_SENSITIVITY, DEFAULT_SENSITIVITY)

    @property
    def limit(self) -> float:
        """Average from which a print counts as failed."""
        return SENSITIVITIES[self.sensitivity]

    @callback
    def set_enabled(self, value: bool) -> None:
        """Switch on or off, also during a print."""
        options = {**self.printer.entry.options, CONF_WATCH: value}
        if value and not self.camera:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="watch_no_camera")
        if value and not self.enabled and CONF_EVENTS in options:
            options[CONF_EVENTS] = with_event(options[CONF_EVENTS], EVENT_SPAGHETTI)
        self.hass.config_entries.async_update_entry(self.printer.entry, options=options)

    def option(self, key: str) -> bool:
        """Additional switch, off unless chosen."""
        return self.printer.entry.options.get(key, False)

    @callback
    def set_option(self, key: str, value: bool) -> None:
        """Change an additional switch, also during a print."""
        self.hass.config_entries.async_update_entry(
            self.printer.entry, options={**self.printer.entry.options, key: value})

    @callback
    def set_sensitivity(self, value: str) -> None:
        """Change the level, also during a print."""
        options = {**self.printer.entry.options, CONF_SENSITIVITY: value}
        self.hass.config_entries.async_update_entry(self.printer.entry, options=options)

    @callback
    def settings_changed(self) -> None:
        """Start again with the new settings."""
        self._reset()
        self._failures, self._next = 0, 0.0
        if not self.enabled:
            self.ignored = False
        self._shown = None
        self._show()

    # --- state -------------------------------------------------------------

    @property
    def phase(self) -> str:
        """What the detection does right now."""
        if not self.enabled:
            return "off"
        if not self.hass.data.get(APP):
            return "no_app"
        if not self.camera:
            return "no_camera"
        if not self.printer.busy:
            return "idle"
        if self.ignored:
            return "ignored"
        if self.printer.print_state == "paused":
            return "paused"
        if self._failures >= FAILURES:
            return "failing"
        return "waiting" if time.monotonic() - self._since < GRACE else "watching"

    @property
    def level(self) -> int:
        """Suspicion in percent of what leads to a message."""
        return min(100, round(100 * self._average / self.limit))

    @callback
    def _show(self) -> None:
        """Update the entity if there is something new."""
        if (now := (self.phase, self.alarm, self.level)) != self._shown:
            self._shown = now
            async_dispatcher_send(self.hass, self.printer.signal)

    # --- events ------------------------------------------------------------

    @callback
    def _on_state(self, event: Event[EventStateChangedData]) -> None:
        old, new = event.data["old_state"], event.data["new_state"]
        if old is None or new is None or old.state == new.state:
            return
        if new.state == "printing":
            if old.state in ACTIVE:  # goes on after a pause, somebody has looked at it
                self._reset()
            elif old.state not in ("unavailable", "unknown"):
                self._reset()
                self.ignored, self._pushed, self._failures, self._paused = False, None, 0, False
                self._since, self._next = time.monotonic(), 0.0
        elif new.state not in (*ACTIVE, "unavailable", "unknown"):
            self._reset()
            self.ignored = False
        self._show()

    @callback
    def _reset(self) -> None:
        self.alarm, self._average = False, 0.0
        self._suspicious.clear()

    @callback
    def ignore(self) -> None:
        """Everything is fine, no more messages for this print."""
        if self.printer.busy and self.enabled:
            self.ignored = True
        self._reset()
        self._show()

    @callback
    def _on_time(self, _now: datetime) -> None:
        self._show()
        if self._running or time.monotonic() < self._next or self.phase not in ("watching", "failing"):
            return
        self._running = True
        self.printer.entry.async_create_background_task(self.hass, self._check(), f"{DOMAIN} watch")

    # --- pictures ------------------------------------------------------------

    async def _check(self) -> None:
        """Have one picture checked."""
        try:
            score = await self._score()
        except (HomeAssistantError, aiohttp.ClientError, TimeoutError, ValueError, KeyError, TypeError) as err:
            self._failures += 1
            log = _LOGGER.warning if self._failures == FAILURES else _LOGGER.debug
            log("%s: the camera picture could not be checked: %s", self.printer.name, err or type(err).__name__)
            if self._failures >= FAILURES:
                self._next = time.monotonic() + RETRY
                self._reset()
        else:
            self._failures = 0
            if self.phase == "watching":  # not paused, finished or ignored in the meantime
                self._add(score)
        finally:
            self._running = False
            self._show()

    async def _score(self) -> float:
        """Sum of the confidence of all suspicious places."""
        app = self.hass.data[APP]
        image = await async_get_image(self.hass, self.camera, timeout=10)
        async with async_get_clientsession(self.hass).post(
            f"{app['url']}/check", data=image.content, headers={"Authorization": f"Bearer {app['token']}"},
            timeout=aiohttp.ClientTimeout(total=45), allow_redirects=False,
        ) as answer:
            answer.raise_for_status()
            return sum(float(place["confidence"]) for place in (await answer.json())["found"])

    @callback
    def _add(self, score: float) -> None:
        """Add one picture and decide."""
        self._average += WEIGHT * (min(score, MAX_SCORE) - self._average)
        self._suspicious.append(score >= self.limit)
        if self.alarm:
            self.alarm = self._average >= self.limit / 2
        elif self._average >= self.limit and sum(self._suspicious) >= MIN_SUSPICIOUS:
            self.alarm = True
            now = time.monotonic()
            pause = self.option(CONF_WATCH_PAUSE) and not self._paused
            if pause:
                self._paused = True
                self.printer.pause()
            if pause or self._pushed is None or now - self._pushed >= REPEAT:
                self._pushed = now
                self._push(pause)

    @callback
    def _push(self, paused: bool) -> None:
        printer = self.printer
        buttons = (("RESUME", "resume"), ("CANCEL", "cancel")) if paused else (("PAUSE", "pause"), ("IGNORE", "ignore"))
        printer.push(
            EVENT_SPAGHETTI, text(self.hass, "spaghetti", name=printer.name),
            text(self.hass, "spaghetti_paused" if paused else "spaghetti_text"),
            urgent=True, critical=True, sound=self.option(CONF_WATCH_SOUND), image=True, tag="spaghetti",
            actions=[{"action": printer.action(action), "title": text(self.hass, title)} for action, title in buttons],
        )
