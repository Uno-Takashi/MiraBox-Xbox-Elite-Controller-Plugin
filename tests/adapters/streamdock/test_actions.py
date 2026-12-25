"""The action on keys and knobs (contracts/streamdock.md) with an in-memory source."""

import datetime as dt

import pytest

from elite_controller.adapters.streamdock.actions import Services, action_factory
from elite_controller.adapters.streamdock.runtime import Plugin
from elite_controller.application.monitor import Monitor
from elite_controller.domain.reading import Controller
from tests.application.fakes import FakeLog, FakeSource

UUID = "com.unotakashi.xbox-elite-controller.battery"
NOW = dt.datetime(2026, 12, 25, 18, 0, tzinfo=dt.UTC)
A = Controller("aaaaaaaa", "ELITE 2", True, 93, None)
B = Controller("bbbbbbbb", "XBOX", False, 40, None)


class Dock:
    """A plugin whose messages are recorded; `read()` runs one pass of the monitor."""

    def __init__(self, *controllers):
        self.source = FakeSource(*controllers)
        self.monitor = Monitor(self.source, FakeLog())
        self.drawn: list[dict] = []
        self.services = Services(self.monitor, lambda: NOW, self.draw)
        self.plugin = Plugin(1, "u", "r", action_factory(self.services), on_wake=self.monitor.read_now)
        self.sent: list[dict] = []
        self.plugin.send = self.sent.append

    def draw(self, model):
        self.drawn.append(model)
        return f"picture {len(self.drawn)}"

    def event(self, name, context="c", **payload):
        import json

        message = {"event": name, "context": context, "action": UUID, "payload": payload}
        self.plugin.handle(json.dumps(message))

    def appear(self, controller="Knob", context="c", **settings):
        self.event("willAppear", context, controller=controller, settings=settings)

    def events(self, name):
        return [m for m in self.sent if m["event"] == name]


@pytest.fixture
def dock():
    return Dock(A, B)


def test_appearing_draws_then_reads(dock):
    dock.appear()
    assert [m["event"] for m in dock.sent] == ["setTitle", "setImage"]
    assert dock.drawn[0]["state"] == "loading"
    dock.monitor.run_once()
    assert dock.drawn[-1]["percent"] == 93 and dock.drawn[-1]["dots"] == (2, 0)


def test_a_first_picture_that_fails_does_not_stop_the_readings(dock):
    draw, dock.failing = dock.draw, True

    def draw_or_fail(model):
        if dock.failing:
            raise MemoryError
        return draw(model)

    dock.services.picture = draw_or_fail
    dock.appear()
    dock.failing = False
    assert dock.monitor.run_once()
    assert dock.drawn[-1]["percent"] == 93


def test_the_same_picture_is_not_drawn_or_sent_twice(dock):
    dock.appear()
    dock.monitor.run_once()
    dock.monitor.run_once()
    assert len(dock.drawn) == len(dock.events("setImage")) == 2


@pytest.mark.parametrize(("controller", "event"), [("Keypad", "keyUp"), ("Knob", "dialUp"), ("Knob", "touchTap")])
def test_a_press_reads_again(dock, controller, event):
    dock.appear(controller)
    dock.monitor.run_once()
    dock.source.controllers = (Controller("aaaaaaaa", "ELITE 2", True, 92, None),)
    dock.event(event)
    assert dock.monitor._wake.is_set()
    dock.monitor.run_once()
    assert dock.drawn[-1]["percent"] == 92 and dock.events("showAlert") == []


def test_a_press_that_cannot_read_flashes_an_alert(dock):
    dock.appear()
    dock.monitor.run_once()
    dock.source.fail = "x"
    dock.monitor.run_once()
    assert dock.events("showAlert") == [] and dock.drawn[-1]["state"] == "error"
    dock.event("dialUp")
    dock.monitor.run_once()
    assert dock.events("showAlert") == [{"event": "showAlert", "context": "c"}]
    dock.event("dialUp")
    dock.event("willDisappear")
    dock.monitor.run_once()
    assert len(dock.events("showAlert")) == 1  # a control that is gone shows nothing


def test_a_press_down_does_nothing(dock):
    dock.appear()
    dock.monitor.run_once()
    dock.monitor._wake.clear()
    dock.event("dialDown")
    dock.event("keyDown")
    assert not dock.monitor._wake.is_set()


def test_a_turn_chooses_saves_and_draws(dock):
    dock.appear(other=1)
    dock.monitor.run_once()
    dock.event("dialRotate", ticks=1)
    assert dock.events("setSettings")[-1]["payload"] == {"other": 1, "device": "bbbbbbbb", "theme": "mono"}
    assert dock.drawn[-1]["label"] == "XBOX" and dock.drawn[-1]["dots"] == (2, 1)
    (told,) = dock.events("sendToPropertyInspector")  # an open settings page must not save the old choice again
    assert told["payload"] == {"settings": dock.events("setSettings")[-1]["payload"]}
    count = len(dock.sent)
    dock.event("dialRotate", ticks=1)
    for bad in ("1", None, True, 1.5):
        dock.event("dialRotate", ticks=bad)
    assert len(dock.sent) == count


def test_turns_do_nothing_with_one_controller_or_before_a_reading():
    dock = Dock(A)
    dock.appear()
    dock.event("dialRotate", ticks=1)
    dock.monitor.run_once()
    dock.event("dialRotate", ticks=1)
    assert dock.events("setSettings") == []


def test_settings_change_the_picture(dock):
    dock.appear()
    dock.monitor.run_once()
    dock.event("didReceiveSettings", settings={"device": "bbbbbbbb", "theme": "green"})
    assert (dock.drawn[-1]["label"], dock.drawn[-1]["theme"]) == ("XBOX", "green")


def test_a_hidden_control_draws_nothing(dock):
    dock.appear()
    dock.appear(context="d")
    action = dock.plugin.actions["c"]
    dock.event("willDisappear")
    count = len(dock.drawn)
    action.redraw()
    assert len(dock.drawn) == count
    dock.event("deleteAction", "d")
    assert dock.monitor.run_once() is False


def test_the_inspector_gets_the_controllers(dock):
    dock.appear()
    dock.event("sendToPlugin", request="something else")
    dock.event("sendToPlugin", request="listDevices")
    dock.monitor.run_once()
    (answer,) = dock.events("sendToPropertyInspector")
    assert answer["payload"] == {
        "devices": [{"id": "aaaaaaaa", "name": "ELITE 2 (on)"}, {"id": "bbbbbbbb", "name": "XBOX (off)"}]
    }


def test_controllers_of_one_model_are_told_apart():
    dock = Dock(A, Controller("cccccccc", "ELITE 2", False, 1, None))
    dock.appear()
    dock.event("sendToPlugin", request="listDevices")
    dock.monitor.run_once()
    names = [d["name"] for d in dock.events("sendToPropertyInspector")[0]["payload"]["devices"]]
    assert names == ["ELITE 2 aaaa (on)", "ELITE 2 cccc (off)"]


def test_an_unknown_connection_has_a_question_mark_in_the_list():
    dock = Dock(Controller("aaaaaaaa", "ELITE 2", None, 1, None))
    dock.appear()
    dock.event("sendToPlugin", request="listDevices")
    dock.monitor.run_once()
    assert dock.events("sendToPropertyInspector")[0]["payload"]["devices"][0]["name"] == "ELITE 2 (?)"


def test_a_picture_that_could_not_be_drawn_is_tried_again(dock):
    dock.appear()
    action = dock.plugin.actions["c"]
    dock.monitor.run_once()
    action.services.picture = lambda model: 1 / 0
    dock.source.controllers = (Controller("aaaaaaaa", "ELITE 2", True, 50, None),)
    dock.monitor.run_once()
    action.services.picture = dock.draw
    dock.monitor.run_once()
    assert dock.drawn[-1]["percent"] == 50


def test_a_failed_read_tells_the_inspector(dock):
    dock.source.fail = "x"
    dock.appear()
    dock.event("sendToPlugin", request="listDevices")
    dock.monitor.run_once()
    assert dock.events("sendToPropertyInspector")[0]["payload"] == {"error": "the controllers could not be read"}


def test_waking_up_reads_again(dock):
    dock.monitor._wake.clear()
    dock.event("systemDidWakeUp")
    assert dock.monitor._wake.is_set()


def test_unknown_actions_are_refused(dock):
    create = action_factory(Services(dock.monitor, lambda: NOW))
    assert create("com.unotakashi.xbox-elite-controller.other", "c", {}, dock.plugin) is None
