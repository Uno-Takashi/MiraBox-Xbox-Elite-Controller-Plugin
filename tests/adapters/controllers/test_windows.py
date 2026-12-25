"""The Windows reader on a fake cfgmgr32 (contracts/controller.md)."""

import datetime as dt
import time

import pytest

from elite_controller.adapters.controllers.cfgmgr import CfgMgr
from elite_controller.adapters.controllers.windows import WindowsControllers
from elite_controller.application.ports import ReadFailed
from elite_controller.domain.models import short_id
from elite_controller.domain.reading import Controller

from .fake_cfgmgr import (
    BATTERY,
    BOOLEAN,
    BYTE,
    CONNECTED,
    FILETIME,
    LAST_CHANGE,
    MOUSE_ADDRESS,
    PAD_ADDRESS,
    FakeCfgMgr,
    parent,
)

WALL = dt.datetime(2026, 12, 25, 13, 7, 32)  # Windows stores this property as the local wall clock, not as UTC
WHEN = WALL.astimezone()
TICKS = int((WALL - dt.datetime(1601, 1, 1)).total_seconds()) * 10_000_000


@pytest.fixture
def dll():
    return FakeCfgMgr()


def read(dll):
    return WindowsControllers(CfgMgr(dll)).read()


def test_a_connected_controller(dll):
    dll.add(PAD_ADDRESS, last=TICKS)
    assert read(dll) == [Controller(short_id(PAD_ADDRESS), "ELITE 2", True, 93, WHEN)]
    assert dll.flags == {0x101}  # by enumerator, present devices only


def test_a_controller_that_is_off_keeps_its_last_level(dll):
    dll.add(PAD_ADDRESS, percent=40, connected=False)
    assert read(dll) == [Controller(short_id(PAD_ADDRESS), "ELITE 2", False, 40, None)]


@pytest.mark.skipif(not hasattr(time, "tzset"), reason="the time zone of a process cannot be set on Windows")
def test_the_last_change_is_the_local_wall_clock(dll, monkeypatch):
    dll.add(PAD_ADDRESS, last=TICKS)
    monkeypatch.setenv("TZ", "JST-9")
    time.tzset()
    try:
        assert read(dll)[0].last_change == dt.datetime(2026, 12, 25, 4, 7, 32, tzinfo=dt.UTC)
    finally:
        monkeypatch.undo()
        time.tzset()


def test_other_devices_are_left_out(dll):
    dll.add(MOUSE_ADDRESS, pid="0823")
    dll.add("0123456789ef", vid="054c")
    dll.lists["BTHLE"].append("BTHLE\\something else")
    assert read(dll) == []


def test_no_bluetooth_device(dll):
    assert read(dll) == []


def test_missing_and_strange_properties_are_unknown(dll):
    dll.add(PAD_ADDRESS, percent=None)
    assert read(dll)[0].percent is None
    values = dll.properties[parent(PAD_ADDRESS)]
    values[BATTERY] = (BYTE, bytes([200]))
    assert read(dll)[0].percent is None
    values[BATTERY] = (0x07, b"\x5d\x00\x00\x00")  # another type
    assert read(dll)[0].percent is None
    values[BATTERY] = (BYTE, b"")
    assert read(dll)[0].percent is None
    values[LAST_CHANGE] = (FILETIME, b"\x00" * 8)
    assert read(dll)[0].last_change is None
    values[LAST_CHANGE] = (FILETIME, b"\xff" * 8)  # beyond the calendar
    assert read(dll)[0].last_change is None
    values[LAST_CHANGE] = (FILETIME, b"\x01" + b"\x00" * 7)  # 1601: before what the system can convert, or fine
    assert len(read(dll)) == 1
    values[LAST_CHANGE] = (FILETIME, b"\x01")
    assert read(dll)[0].last_change is None
    values[LAST_CHANGE] = (BYTE, b"\x01" * 600)  # does not fit the buffer
    assert read(dll)[0].last_change is None
    values[CONNECTED] = (BYTE, b"\xff")
    assert read(dll)[0].connected is None  # unknown, never "off"
    del values[CONNECTED]
    assert read(dll)[0].connected is None
    values[CONNECTED] = (BOOLEAN, b"\x00")
    assert read(dll)[0].connected is False


def test_a_device_that_vanishes_during_the_read_is_left_out(dll):
    dll.add(PAD_ADDRESS)
    dll.properties.clear()
    assert read(dll) == []


def test_a_list_that_grows_is_read_again(dll):
    dll.add(PAD_ADDRESS)
    dll.small = 2
    assert len(read(dll)) == 1
    dll.small = 100
    with pytest.raises(ReadFailed, match="0x1a"):
        read(dll)


def test_a_failed_list_is_a_failed_read(dll):
    dll.list_error = 0x1F
    with pytest.raises(ReadFailed, match="cfgmgr32 error 0x1f"):
        read(dll)
