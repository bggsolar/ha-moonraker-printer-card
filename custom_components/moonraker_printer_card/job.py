"""Layer and preview of the running print, for printers whose Moonraker does not know the slicer."""

from __future__ import annotations

import time
from collections import deque
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .gcode import async_height, async_job

if TYPE_CHECKING:
    from .printer import Printer

INTERVAL = timedelta(seconds=10)
SAMPLES = 3  # the nozzle is lifted for some moves, the lowest of the last heights is the layer
RETRY = 60


class Job:
    """Reads the file once per print and then the height of the nozzle every few seconds."""

    def __init__(self, printer: Printer) -> None:
        """Prepare; nothing runs before start()."""
        self.printer = printer
        self.hass = printer.hass
        self.preview: tuple[bytes, str] | None = None
        self.preview_at: datetime | None = None
        self.height: float | None = None
        self._layers: dict[str, float] = {}
        self._file = ""
        self._heights: deque[float] = deque(maxlen=SAMPLES)
        self._next = 0.0
        self._running = False

    def start(self) -> list[Callable[[], None]]:
        """Begin to follow the printer."""
        return [async_track_time_interval(self.hass, self._on_time, INTERVAL)]

    @property
    def total(self) -> int | None:
        """Number of layers of the running print."""
        return int(self._layers["count"]) if self._layers else None

    @property
    def layer(self) -> int | None:
        """Layer that is being printed."""
        if self.height is None or not self._layers:
            return None
        layer = round((self.height - self._layers["first"]) / self._layers["height"]) + 1
        return min(max(layer, 1), int(self._layers["count"]))

    @callback
    def _on_time(self, _now: datetime) -> None:
        if not self.printer.busy:
            if self._file and self.printer.print_state not in ("", "unavailable", "unknown"):
                self._clear("")
            return
        if self._running or self.printer.print_state != "printing" and self._file:
            return
        self._running = True
        self.printer.entry.async_create_background_task(self.hass, self._update(), f"{DOMAIN} job")

    @callback
    def _clear(self, file: str) -> None:
        self._file, self._layers, self.preview, self.preview_at, self.height = file, {}, None, None, None
        self._heights.clear()
        async_dispatcher_send(self.hass, self.printer.signal)

    async def _update(self) -> None:
        try:
            entry = self.printer.moonraker_entry()
            data = entry.data if entry else {}
            file = self.printer.filename
            if file and file != self._file and time.monotonic() >= self._next:
                if self._file:
                    self._clear("")
                if (found := await async_job(self.hass, data, file)) is None:
                    self._next = time.monotonic() + RETRY
                    return
                self._clear(file)
                self._layers, self.preview = found
                self.preview_at = dt_util.utcnow() if self.preview else None
                async_dispatcher_send(self.hass, self.printer.signal)
            # Before the first line the head is only parked somewhere
            if file != self._file or not self.printer.extruded or self.printer.print_state != "printing":
                return
            if (height := await async_height(self.hass, data)) is None:
                return
            self._heights.append(height)
            if (lowest := round(max(min(self._heights), 0), 2)) != self.height:
                self.height = lowest
                async_dispatcher_send(self.hass, self.printer.signal)
        finally:
            self._running = False
