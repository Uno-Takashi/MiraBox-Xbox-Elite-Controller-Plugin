"""View models (data-model.md View model, States)."""

import datetime as dt

import pytest

from elite_controller.application.monitor import Snapshot
from elite_controller.application.presenter import present
from elite_controller.domain.controls import Settings
from elite_controller.domain.reading import Controller

TOKYO = dt.timezone(dt.timedelta(hours=9))
NOW = dt.datetime(2026, 12, 25, 18, 0, tzinfo=TOKYO)
AT_1307 = dt.datetime(2026, 12, 25, 13, 7, tzinfo=TOKYO)


def pad(connected=True, percent=93, last=AT_1307, id="aaaaaaaa", model="ELITE 2"):
    return Controller(id, model, connected, percent, last)


def show(*controllers, failed=False, controller="Knob", settings=Settings("auto", "mono")):  # noqa: B008
    return present(controller, settings, Snapshot(controllers, failed), NOW)


@pytest.mark.parametrize(
    ("controllers", "state", "percent", "caption"),
    [
        ((pad(),), "normal", 93, "ON"),
        ((pad(percent=15),), "low", 15, "LOW"),
        ((pad(percent=4),), "critical", 4, "VERY LOW"),
        ((pad(percent=None),), "unknown", None, "ON"),
        ((pad(connected=False),), "off", 93, "OFF 13:07"),
        ((), "none", None, "NOT FOUND"),
    ],
)
def test_every_state(controllers, state, percent, caption):
    model = show(*controllers)
    assert (model["state"], model["percent"], model["caption"]) == (state, percent, caption)
    assert model["label"] == ("ELITE 2" if controllers else "GAMEPAD")
    assert model["kind"] == "knob" and model["dots"] is None and model["theme"] == "mono"


def test_a_failed_read_keeps_the_last_percentage():
    assert show(pad(), failed=True)["percent"] == 93
    assert show(pad(), failed=True)["caption"] == "READ ERR"
    assert show(failed=True)["percent"] is None and show(failed=True)["state"] == "error"


def test_the_off_caption():
    yesterday = dt.datetime(2026, 12, 24, 23, 59, tzinfo=TOKYO)
    today = dt.datetime(2026, 12, 25, 0, 1, tzinfo=TOKYO)
    assert show(pad(False, last=yesterday))["caption"] == "OFF 12-24"
    assert show(pad(False, last=today))["caption"] == "OFF 00:01"
    assert show(pad(False, last=None))["caption"] == "OFF"


def test_the_off_caption_is_the_wall_clock_of_that_moment():
    summer, winter = dt.timezone(dt.timedelta(hours=-4)), dt.timezone(dt.timedelta(hours=-5))
    before = pad(False, last=dt.datetime(2026, 10, 31, 0, 30, tzinfo=summer))
    now = dt.datetime(2026, 11, 10, 18, 0, tzinfo=winter)  # the clocks went back in between
    assert present("Knob", Settings(), Snapshot((before,), False), now)["caption"] == "OFF 10-31"


def test_an_unknown_connection_is_an_error_not_off():
    model = show(pad(connected=None))
    assert (model["state"], model["caption"], model["percent"]) == ("error", "READ ERR", 93)


def test_loading_before_the_first_read():
    model = present("Keypad", Settings("auto", "green"), None, NOW)
    assert model == {
        "kind": "key",
        "label": "GAMEPAD",
        "state": "loading",
        "percent": None,
        "caption": "",
        "dots": None,
        "theme": "green",
    }


def test_dots_on_knobs_with_two_to_six_controllers():
    several = [pad(connected=i == 1, id=f"{i:08x}") for i in range(7)]
    assert show(*several[:2])["dots"] == (2, 1)
    assert show(*several[:6])["dots"] == (6, 1)
    assert show(*several)["dots"] is None
    assert show(*several[:2], controller="Keypad")["dots"] is None
    assert show(*several[:2], settings=Settings("ffffffff", "mono"))["dots"] == (2, None)
    assert show(*several[:2], settings=Settings("00000000", "mono"))["dots"] == (2, 0)
