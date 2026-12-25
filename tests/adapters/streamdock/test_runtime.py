"""The Stream Dock runtime: registration, dispatch, sends (contracts/streamdock.md)."""

from __future__ import annotations

import json
import logging

import pytest

from elite_controller.adapters.streamdock import runtime
from elite_controller.adapters.streamdock.runtime import Action, Logger, Plugin


class FakeSocket:
    def __init__(self, fail: bool = False):
        self.sent: list[dict] = []
        self.fail = fail

    def send(self, text: str) -> None:
        if self.fail:
            raise ConnectionError("closed")
        self.sent.append(json.loads(text))


class Recorder(Action):
    def __init__(self, *args):
        super().__init__(*args)
        self.calls: list[tuple] = []

    def on_appeared(self):
        self.calls.append(("appeared", self.controller, self.width))

    def on_will_disappear(self):
        self.calls.append(("disappeared",))

    def on_did_receive_settings(self, settings):
        super().on_did_receive_settings(settings)
        self.calls.append(("settings", settings))

    def on_key_up(self, payload):
        self.calls.append(("keyUp", payload))

    def on_dial_up(self, payload):
        self.calls.append(("dialUp", payload))

    def on_dial_rotate(self, payload):
        if payload.get("ticks") == 99:
            raise RuntimeError("boom")
        self.calls.append(("dialRotate", payload))


@pytest.fixture
def made():
    return []


@pytest.fixture
def plugin(made):
    def create(action, context, settings, plugin):
        if not action.endswith(".battery"):
            return None
        made.append(Recorder(action, context, settings, plugin))
        return made[-1]

    woke = []
    p = Plugin(28196, "uuid-1", "registerPlugin", create, on_wake=lambda: woke.append(True))
    p.ws = FakeSocket()
    p.woke = woke
    return p


def appear(
    plugin, context="c1", controller="Knob", action="com.unotakashi.xbox-elite-controller.battery", settings=None
):
    payload = {"controller": controller, "settings": settings or {}, "width": 176}
    plugin.handle(json.dumps({"event": "willAppear", "action": action, "context": context, "payload": payload}))


def test_register_on_open(plugin):
    plugin._on_open(plugin.ws)
    assert plugin.ws.sent == [{"event": "registerPlugin", "uuid": "uuid-1"}]


def test_will_appear_creates_one_action_per_context(plugin, made):
    appear(plugin, settings={"theme": "green"})
    appear(plugin)  # a repeated willAppear is ignored
    assert len(made) == 1 and made[0].calls == [("appeared", "Knob", 176)]
    assert made[0].settings == {"theme": "green"} and made[0].is_knob


def test_unknown_actions_are_ignored(plugin, made):
    appear(plugin, action="com.unotakashi.xbox-elite-controller.unknown")
    assert made == [] and plugin.actions == {}


def test_events_reach_the_action(plugin, made):
    appear(plugin)
    for event, payload in [("keyUp", {"a": 1}), ("dialUp", {}), ("dialRotate", {"ticks": 2}), ("touchTap", {})]:
        plugin.handle(json.dumps({"event": event, "context": "c1", "payload": payload}))
    plugin.handle(json.dumps({"event": "didReceiveSettings", "context": "c1", "payload": {"settings": {"x": 1}}}))
    assert made[0].calls[1:] == [
        ("keyUp", {"a": 1}),
        ("dialUp", {}),
        ("dialRotate", {"ticks": 2}),
        ("dialUp", {}),  # touchTap (upstream) is a knob press
        ("settings", {"x": 1}),
    ]


def test_will_disappear_and_delete_drop_the_action(plugin, made):
    appear(plugin, "c1")
    appear(plugin, "c2")
    plugin.handle(json.dumps({"event": "willDisappear", "context": "c1"}))
    plugin.handle(json.dumps({"event": "deleteAction", "context": "c2"}))
    assert plugin.actions == {}
    assert made[0].calls[-1] == ("disappeared",) and made[1].calls[-1] == ("disappeared",)


def test_wake_reaches_the_callback(plugin):
    plugin.handle(json.dumps({"event": "systemDidWakeUp"}))
    assert plugin.woke == [True]


@pytest.mark.parametrize(
    "text",
    ["not json", "[1, 2]", '{"event": "keyUp", "context": "nobody"}', '{"event": "keyUp", "context": ["c"]}'],
)
def test_bad_or_stray_messages_are_ignored(plugin, text):
    plugin.handle(text)


def test_a_failing_handler_does_not_raise(plugin, made, caplog):
    appear(plugin)
    with caplog.at_level(logging.ERROR, logger="xbox-elite-controller"):
        plugin.handle(json.dumps({"event": "dialRotate", "context": "c1", "payload": {"ticks": 99}}))
    assert "dialRotate on c1 failed" in caplog.text


def test_outputs(plugin, made):
    appear(plugin)
    action = made[0]
    assert action.set_image("data:image/png;base64,AAA") is True
    assert action.set_image("data:image/png;base64,AAA") is False  # never twice the same picture
    action.set_title("")
    action.set_settings({"theme": "status"})
    action.show_alert()
    action.send_to_inspector({"devices": []})
    assert plugin.ws.sent == [
        {"event": "setImage", "context": "c1", "payload": {"target": 0, "image": "data:image/png;base64,AAA"}},
        {"event": "setTitle", "context": "c1", "payload": {"title": "", "target": 0}},
        {"event": "setSettings", "context": "c1", "payload": {"theme": "status"}},
        {"event": "showAlert", "context": "c1"},
        {
            "event": "sendToPropertyInspector",
            "action": "com.unotakashi.xbox-elite-controller.battery",
            "context": "c1",
            "payload": {"devices": []},
        },
    ]
    assert action.settings == {"theme": "status"}


def test_a_failed_send_is_dropped(plugin, caplog):
    plugin.ws = FakeSocket(fail=True)
    with caplog.at_level(logging.WARNING, logger="xbox-elite-controller"):
        plugin.send({"event": "setTitle"})
    assert "cannot send setTitle" in caplog.text


def test_errors_are_logged_without_detail(caplog):
    with caplog.at_level(logging.INFO, logger="xbox-elite-controller"):
        Plugin._on_error(ConnectionResetError("secret detail"))
        Plugin._on_error(type("Closed", (), {"status_code": 1000})())
    assert "ConnectionResetError" in caplog.text and "secret detail" not in caplog.text
    assert "closed the connection" in caplog.text


def test_stopped_is_set_when_the_connection_ends(plugin):
    class Ends:
        def run_forever(self):
            raise OSError("refused")

    plugin.ws = Ends()
    with pytest.raises(OSError):
        plugin._run()
    assert plugin.stopped.is_set()


def test_logging_goes_to_the_log_folder(tmp_path, monkeypatch):
    monkeypatch.setenv(runtime.LOG_DIR_ENV, str(tmp_path))
    saved = runtime.log.handlers[:]
    runtime.log.handlers.clear()
    try:
        runtime.setup_logging()
        Logger().info("hello")
        Logger().warning("careful")
        Logger().error("broken")
        runtime.setup_logging()  # a second call adds nothing
        for handler in runtime.log.handlers:
            handler.flush()
        text = (tmp_path / "plugin.log").read_text(encoding="utf-8")
        assert "hello" in text and "careful" in text and "broken" in text
    finally:
        for handler in runtime.log.handlers:
            handler.close()
        runtime.log.handlers[:] = saved


def test_app_dir_is_the_repository_root_from_source():
    assert runtime.app_dir() and __import__("os").path.isfile(__import__("os").path.join(runtime.app_dir(), "main.py"))
