"""The macOS reader on answers with invented values. The field names are not verified on a Mac with this controller."""

import json
import subprocess

import pytest

from elite_controller.adapters.controllers.macos import COMMAND, MacControllers
from elite_controller.application.ports import ReadFailed
from elite_controller.domain.models import short_id
from elite_controller.domain.reading import Controller


def entry(battery="93%", pid="0x0B22", vid="0x045E", address="01:23:45:67:89:AB"):
    fields = {"device_address": address, "device_productID": pid, "device_vendorID": vid}
    return {"Xbox Wireless Controller": fields | ({"device_batteryLevelMain": battery} if battery else {})}


def reader(on=(), off=(), text=None, code=0, error=None):
    seen = []

    def run(command, **options):
        seen.append((command, options["timeout"]))
        if error:
            raise error
        answer = {"SPBluetoothDataType": [{"device_connected": list(on), "device_not_connected": list(off)}]}
        return subprocess.CompletedProcess(command, code, stdout=json.dumps(answer) if text is None else text)

    source = MacControllers(run)
    source.seen = seen
    return source


ID = short_id("0123456789AB")


def test_connected_and_not_connected():
    source = reader(on=[entry()], off=[entry("40%", address="01:23:45:67:89:CD")])
    assert source.read() == [
        Controller(ID, "ELITE 2", True, 93, None),
        Controller(short_id("0123456789CD"), "ELITE 2", False, 40, None),
    ]
    assert source.seen == [(COMMAND, 10)] and source.interval == 30.0


def test_a_missing_or_strange_battery_is_unknown():
    for value in (None, "", "full", "150%", 93):
        assert reader(on=[entry(value)]).read()[0].percent is None


def test_other_devices_and_shapes_are_left_out():
    assert reader(on=[entry(pid="0x0823"), entry(vid="0x004C"), {"x": "y"}, "z", {"No address": {}}]).read() == []
    for text in ("{}", '{"SPBluetoothDataType": []}', '{"SPBluetoothDataType": [{"device_connected": 5}, 7]}'):
        assert reader(text=text).read() == []


@pytest.mark.parametrize(
    "source",
    [
        reader(text="not json"),
        reader(text="[]"),
        reader(code=1),
        reader(error=subprocess.TimeoutExpired("x", 10)),
        reader(error=FileNotFoundError("/usr/sbin/system_profiler")),
    ],
)
def test_failures(source):
    with pytest.raises(ReadFailed):
        source.read()
