"""Settings, the shown controller and the knob's turn (data-model.md Settings, Turn)."""

import datetime as dt
from dataclasses import replace

import pytest

from elite_controller.domain.controls import Settings, choose, read_settings, settings_to_save, turn
from elite_controller.domain.reading import Controller

UTC = dt.UTC


def pad(id, connected=False, day=1):
    return Controller(id, "ELITE 2", connected, 50, dt.datetime(2026, 1, day, tzinfo=UTC))


A, B, C = pad("aaaaaaaa", day=1), pad("bbbbbbbb", True, 2), pad("cccccccc", day=3)


def test_defaults_and_invalid_values():
    assert read_settings({}) == Settings("auto", "mono")
    assert read_settings({"device": "0a1b2c3d", "theme": "green"}) == Settings("0a1b2c3d", "green")
    for bad in ("", "0A1B2C3D", "0a1b2c3", "0a1b2c3d\n", "xyzxyzxy", 5, None, ["auto"]):
        assert read_settings({"device": bad, "theme": bad}) == Settings("auto", "mono")
    assert read_settings({"theme": "status"}).theme == "status"


def test_saving_keeps_other_keys():
    assert settings_to_save({"x": 1, "device": "auto"}, Settings("aaaaaaaa", "mono")) == {
        "x": 1,
        "device": "aaaaaaaa",
        "theme": "mono",
    }


def test_auto_follows_the_connected_one_else_the_last_one():
    assert choose((A, B, C), "auto") == B
    assert choose((A, C), "auto") == C
    assert choose((), "auto") is None
    assert choose((replace(C, connected=None), B), "auto") == B
    never = Controller("dddddddd", "XBOX", False, None, None)
    assert choose((never, A), "auto") == A and choose((never,), "auto") == never


def test_a_chosen_controller_is_not_replaced():
    assert choose((A, B, C), "aaaaaaaa") == A
    assert choose((B, C), "aaaaaaaa") is None


@pytest.mark.parametrize(
    ("device", "ticks", "expected"),
    [
        ("aaaaaaaa", 1, "bbbbbbbb"),
        ("aaaaaaaa", 5, "cccccccc"),
        ("cccccccc", 1, "cccccccc"),
        ("aaaaaaaa", -1, "aaaaaaaa"),
        ("auto", 1, "cccccccc"),
        ("auto", -1, "aaaaaaaa"),
        ("aaaaaaaa", 0, "aaaaaaaa"),
        ("dddddddd", 1, "aaaaaaaa"),  # a missing choice starts from the first
    ],
)
def test_turns_step_and_stop_at_the_ends(device, ticks, expected):
    assert turn((A, B, C), Settings(device, "mono"), ticks) == Settings(expected, "mono")


def test_a_turn_against_the_end_keeps_automatic():
    last_on = (A, pad("bbbbbbbb", True, 2))
    assert turn(last_on, Settings("auto", "mono"), 1) == Settings("auto", "mono")
    first_on = (pad("aaaaaaaa", True), pad("bbbbbbbb"))
    assert turn(first_on, Settings("auto", "mono"), -3) == Settings("auto", "mono")


def test_a_turn_with_fewer_than_two_controllers_does_nothing():
    for few in ((), (A,)):
        assert turn(few, Settings("auto", "mono"), 1) == Settings("auto", "mono")
