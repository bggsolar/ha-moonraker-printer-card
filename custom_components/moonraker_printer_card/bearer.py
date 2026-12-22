"""Makes BlueZ connect to a label printer with Bluetooth Low Energy.

Printers such as the P15 offer classic Bluetooth and Low Energy under the same address. Left to
itself BlueZ often picks classic Bluetooth, and the connection fails with
`BREDR.ProfileUnavailable`. It can be told otherwise, but forgets that together with the device.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

_LOGGER = logging.getLogger(__name__)

BLUEZ = "org.bluez"
PROPERTIES = "org.freedesktop.DBus.Properties"
INTERVAL = 1  # seconds; a failed attempt to connect may remove the device, the next one needs it again


async def _connect(address: str) -> tuple[Any, list[str]]:
    """Connection to the system bus and where the printer is found there, once per adapter."""
    from dbus_fast import BusType, Message
    from dbus_fast.aio import MessageBus

    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    reply = await bus.call(
        Message(destination=BLUEZ, path="/", interface="org.freedesktop.DBus.ObjectManager", member="GetManagedObjects")
    )
    objects = reply.body[0] if reply and reply.body and isinstance(reply.body[0], dict) else {}
    device = f"dev_{address.upper().replace(':', '_')}"
    return bus, [f"{path}/{device}" for path, interfaces in objects.items() if "org.bluez.Adapter1" in interfaces]


async def _prefer(bus: Any, paths: list[str]) -> None:
    """Choose Low Energy; BlueZ refuses this for devices that only have one of the two, which is fine."""
    from dbus_fast import Message, Variant

    for path in paths:
        await bus.call(
            Message(
                destination=BLUEZ,
                path=path,
                interface=PROPERTIES,
                member="Set",
                signature="ssv",
                body=["org.bluez.Device1", "PreferredBearer", Variant("s", "le")],
            )
        )


@asynccontextmanager
async def low_energy(address: str | None) -> AsyncIterator[None]:
    """Prefer Low Energy for the time of a print. Without BlueZ, as with Bluetooth proxies, nothing happens."""
    if not address:
        yield
        return
    bus = None
    task = None
    try:
        async with asyncio.timeout(5):
            bus, paths = await _connect(address)
            await _prefer(bus, paths)
    except Exception as err:  # noqa: BLE001 - only an aid, printing reports its own errors
        _LOGGER.debug("Bluetooth Low Energy not preferred: %s", err)
    else:

        async def repeat() -> None:
            while True:
                await asyncio.sleep(INTERVAL)
                await _prefer(bus, paths)

        task = asyncio.create_task(repeat())
    try:
        yield
    finally:
        if task:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        if bus:
            bus.disconnect()
