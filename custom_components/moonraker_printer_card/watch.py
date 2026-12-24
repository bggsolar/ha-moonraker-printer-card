"""Spaghetti detection: checks camera pictures during a print with the app "Print Watch" from this repository.

One suspicious picture means little: a purge line, a reflection or a busy background can be the reason.
So the score is averaged over about two minutes, and several pictures must be suspicious themselves.
The printer is never paused without being asked to.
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

from .const import ACTIVE, CONF_CAMERA, CONF_SENSITIVITY, DEFAULT_SENSITIVITY, DOMAIN, EVENT_SPAGHETTI, SENSITIVITIES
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


class Watch:
    """Exists only if the detection is switched on in the options."""

    def __init__(self, printer: Printer) -> None:
        """Prepare; nothing runs before start()."""
        self.printer = printer
        self.hass = printer.hass
        self.camera: str = printer.entry.options.get(CONF_CAMERA, "")
        self.limit = SENSITIVITIES[printer.entry.options.get(CONF_SENSITIVITY, DEFAULT_SENSITIVITY)]
        self.alarm = False
        self.ignored = False  # for this print
        self._average = 0.0
        self._suspicious: deque[bool] = deque(maxlen=SPAN)
        self._since = time.monotonic()
        self._pushed: float | None = None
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

    # --- state -------------------------------------------------------------

    @property
    def phase(self) -> str:
        """What the detection does right now."""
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
                self.ignored, self._pushed, self._failures = False, None, 0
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
        if self.printer.busy:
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
            if self._pushed is None or now - self._pushed >= REPEAT:
                self._pushed = now
                self._push()

    @callback
    def _push(self) -> None:
        printer = self.printer
        printer.push(
            EVENT_SPAGHETTI, text(self.hass, "spaghetti", name=printer.name),
            text(self.hass, "spaghetti_text"), urgent=True, image=True, tag="spaghetti",
            actions=[
                {"action": printer.action("PAUSE"), "title": text(self.hass, "pause")},
                {"action": printer.action("IGNORE"), "title": text(self.hass, "ignore")},
            ],
        )
