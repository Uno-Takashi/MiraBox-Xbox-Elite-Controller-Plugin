"""The simulator and the reader for other systems."""

import datetime as dt
import json

import pytest

from elite_controller.adapters.controllers.simulator import SimulatedControllers
from elite_controller.adapters.controllers.unsupported import NoControllers
from elite_controller.application.ports import ReadFailed
from tests.application.fakes import FakeLog


def test_the_built_in_controllers():
    first, second = SimulatedControllers("1").read()
    assert (first.model, first.connected, first.percent) == ("ELITE 2", True, 93)
    assert not second.connected and first.id != second.id


def test_a_script_file_is_read_again_each_time(tmp_path):
    path = tmp_path / "pads.json"
    source = SimulatedControllers(str(path))
    path.write_text(json.dumps([{"model": "XBOX", "connected": False, "last_change": "2026-12-25T04:07:00+00:00"}]))
    (pad,) = source.read()
    moment = dt.datetime(2026, 12, 25, 4, 7, tzinfo=dt.UTC)
    assert (pad.model, pad.connected, pad.percent, pad.last_change) == ("XBOX", False, None, moment)
    assert pad.last_change.utcoffset() == moment.astimezone().utcoffset()  # local time, as the display shows it
    path.write_text("[]")
    assert source.read() == []
    path.write_text('"fail"')
    with pytest.raises(ReadFailed):
        source.read()


def test_other_systems_have_no_controller_and_say_so_once():
    log = FakeLog()
    source = NoControllers("linux", log)
    assert source.read() == [] and source.read() == []
    assert log.lines == [("warning", "reading controllers is not supported on linux")]
