"""Places a spool can sit in besides one printer: other printers and heads of a Snapmaker U1.

Every place books the filament used on its own. A spool that is assigned twice would
get the usage of both, so an assignment here gives up the one elsewhere.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import ACTIVE, DOMAIN
from .texts import text

if TYPE_CHECKING:
    from .printer import Printer

U1_DOMAIN = "snapmaker_u1_card"


@dataclass(frozen=True)
class Place:
    """Where a spool is assigned."""

    name: str
    busy: bool
    release: Callable[[], Awaitable[None]]


def u1_sensors(hass: HomeAssistant) -> list[er.RegistryEntry]:
    """Sensors of the U1 card that carry the spool of each head."""
    return [
        entity
        for entity in er.async_get(hass).entities.values()
        if entity.platform == U1_DOMAIN and entity.domain == "sensor"
        and (state := hass.states.get(entity.entity_id)) is not None
        and "spoolman" in state.attributes and "entry_id" in state.attributes
    ]


def u1_spools(state: State | None) -> dict[int, dict[str, Any]] | None:
    """Assigned spool by head (0-3), None if the sensor does not say."""
    slots = (state.attributes.get("spoolman") or {}).get("slots") if state else None
    if not isinstance(slots, dict):
        return None
    return {int(index): spool for index, spool in slots.items() if spool and spool.get("id")}


def places_of(hass: HomeAssistant, spool: int, printer: Printer) -> list[Place]:
    """Where a spool is assigned apart from the given printer."""
    places = []
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is not ConfigEntryState.LOADED or entry.entry_id == printer.entry.entry_id:
            continue
        other: Printer = entry.runtime_data
        if other.spool == spool:
            places.append(Place(other.name, other.busy, other.async_release))
    for entity in u1_sensors(hass):
        state = hass.states.get(entity.entity_id)
        device = dr.async_get(hass).async_get(entity.device_id) if entity.device_id else None
        name = (device and (device.name_by_user or device.name)) or "Snapmaker U1"
        for head, assigned in (u1_spools(state) or {}).items():
            if assigned["id"] == spool:
                places.append(
                    Place(
                        f"{name}, {text(hass, 'head')} {head + 1}",
                        state.attributes.get("print_state") in ACTIVE,
                        _u1_release(hass, state.attributes["entry_id"], head),
                    )
                )
    return places


def _u1_release(hass: HomeAssistant, entry_id: str, head: int) -> Callable[[], Awaitable[None]]:
    async def release() -> None:
        await hass.services.async_call(
            U1_DOMAIN, "set_spool", {"slot": head + 1, "spool_id": 0, "config_entry_id": entry_id}, blocking=True
        )

    return release
