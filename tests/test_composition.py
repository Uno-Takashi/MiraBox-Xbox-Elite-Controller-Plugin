"""The composition root: which reader runs where."""

from __future__ import annotations

import threading

import pytest

from elite_controller import main as root
from elite_controller.adapters.controllers.macos import MacControllers
from elite_controller.adapters.controllers.simulator import SimulatedControllers
from elite_controller.adapters.controllers.unsupported import NoControllers
from tests.application.fakes import FakeLog


def test_the_simulator_wins_everywhere():
    for system in ("win32", "darwin", "linux"):
        source = root.choose_source({"ELITE_CONTROLLER_SIMULATOR": "1"}, system, FakeLog())
        assert isinstance(source, SimulatedControllers)


def test_one_reader_per_system(monkeypatch):
    built = []
    monkeypatch.setattr(root, "WindowsControllers", lambda: built.append("windows") or "windows")
    assert root.choose_source({}, "win32", FakeLog()) == "windows" and built == ["windows"]
    assert isinstance(root.choose_source({}, "darwin", FakeLog()), MacControllers)
    assert isinstance(root.choose_source({"ELITE_CONTROLLER_SIMULATOR": ""}, "linux", FakeLog()), NoControllers)


def test_the_clock_is_local_and_aware():
    assert root.local_now().tzinfo is not None


def test_arguments():
    args = root.parse_args(["-port", "28196", "-pluginUUID", "u", "-registerEvent", "registerPlugin", "-info", "{}"])
    assert (args.port, args.pluginUUID, args.registerEvent) == (28196, "u", "registerPlugin")


def test_missing_arguments_are_logged(caplog):
    with pytest.raises(SystemExit):
        root.main([], startup_delay=0)
    assert "Stream Dock starts this program" in caplog.text


def test_main_runs_until_the_connection_ends(monkeypatch):
    events = []

    class FakePlugin:
        def __init__(self, port, uuid, register, factory, on_wake=None):
            events.append(("plugin", port, uuid, register, on_wake is not None))
            self.stopped = threading.Event()

        def start(self):
            events.append("start")
            self.stopped.set()

    monkeypatch.setattr(root, "Plugin", FakePlugin)
    monkeypatch.setenv("ELITE_CONTROLLER_SIMULATOR", "1")
    root.main(["-port", "1", "-pluginUUID", "u", "-registerEvent", "r", "-info", "{}"], startup_delay=0)
    assert events == [("plugin", 1, "u", "r", True), "start"]
