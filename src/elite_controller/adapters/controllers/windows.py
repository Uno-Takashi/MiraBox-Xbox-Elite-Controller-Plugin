"""Controllers on Windows, from the properties Windows keeps for Bluetooth LE devices (contracts/controller.md)."""

from __future__ import annotations

import datetime as dt
import re

from ...domain.models import model_name, short_id
from ...domain.reading import Controller, clean_percent
from .cfgmgr import CfgMgr, PropertyKey

BYTE, BOOLEAN, FILETIME = 0x03, 0x11, 0x10  # DEVPROP_TYPE_*
BATTERY = PropertyKey.of("104EA319-6EE2-4701-BD47-8DDBF425BBE5", 2)  # undocumented; equals the Battery Level
CONNECTED = PropertyKey.of("83DA6326-97A6-4088-9453-A1923F573B29", 15)
LAST_CHANGE = PropertyKey.of("2BD67D8B-8BEB-48D5-87E0-6CDA3428040A", 11)

_DEVICE = re.compile(r"BTHLE\\DEV_([0-9A-F]{12})\\", re.IGNORECASE)
_SERVICE = re.compile(r"_VID&[0-9A-F]{2}([0-9A-F]{4})_PID&([0-9A-F]{4})_REV&[0-9A-F]{4}_([0-9A-F]{12})\\", re.I)
_EPOCH = dt.datetime(1601, 1, 1)


def _time(data: bytes | None) -> dt.datetime | None:
    """LAST_CHANGE holds the local wall clock, unlike other file times (seen on a real controller, research.md)."""
    if data is None or len(data) != 8 or not any(data):
        return None
    try:
        return (_EPOCH + dt.timedelta(microseconds=int.from_bytes(data, "little") // 10)).astimezone()
    except (OverflowError, OSError, ValueError):  # outside what the system's calendar can convert
        return None


class WindowsControllers:
    interval = 2.0

    def __init__(self, api: CfgMgr | None = None):
        self._api = api or CfgMgr()

    def read(self) -> list[Controller]:
        models = {}
        for instance in self._api.ids("BTHLEDEVICE"):  # one node per service; their names hold the product id
            if match := _SERVICE.search(instance):
                vendor, product, address = match.groups()
                if model := model_name(vendor, product):
                    models[address.upper()] = model
        found = []
        for instance in self._api.ids("BTHLE"):
            match = _DEVICE.match(instance)
            model = models.get(match[1].upper()) if match else None
            node = self._api.node(instance) if model else None
            if model is None or node is None:
                continue
            level = self._api.value(node, BATTERY, BYTE)
            connected = self._api.value(node, CONNECTED, BOOLEAN)
            found.append(
                Controller(
                    short_id(match[1]),
                    model,
                    any(connected) if connected else None,
                    clean_percent(level[0] if level else None),
                    _time(self._api.value(node, LAST_CHANGE, FILETIME)),
                )
            )
        return found
