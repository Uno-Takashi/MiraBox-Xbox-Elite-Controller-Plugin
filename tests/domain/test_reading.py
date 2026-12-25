"""Controllers and the states a display shows (data-model.md Controller, States)."""

import datetime as dt

import pytest

from elite_controller.domain.reading import Controller, automatic, clean_percent, merged, state

UTC = dt.UTC
EARLY, LATE = dt.datetime(2026, 1, 1, tzinfo=UTC), dt.datetime(2026, 1, 2, tzinfo=UTC)


def pad(id="aaaaaaaa", model="ELITE 2", connected=True, percent=93, last_change=None):
    return Controller(id, model, connected, percent, last_change)


@pytest.mark.parametrize(
    ("value", "expected"), [(0, 0), (100, 100), (93, 93), (101, None), (-1, None), (255, None), (None, None)]
)
def test_percent_outside_the_range_is_unknown(value, expected):
    assert clean_percent(value) == expected


@pytest.mark.parametrize(
    ("percent", "expected"),
    [(100, "normal"), (21, "normal"), (20, "low"), (11, "low"), (10, "critical"), (0, "critical"), (None, "unknown")],
)
def test_states_of_a_connected_controller(percent, expected):
    assert state(pad(percent=percent), failed=False) == expected


def test_off_none_and_error_come_first():
    assert state(pad(connected=False, percent=4), failed=False) == "off"
    assert state(None, failed=False) == "none"
    assert state(pad(), failed=True) == "error"
    assert state(None, failed=True) == "error"


def test_one_controller_paired_twice_is_shown_once():
    old = pad(connected=False, percent=50, last_change=LATE)
    new = pad(connected=True, percent=93, last_change=EARLY)
    assert merged([old, new]) == merged([new, old]) == (new,)
    older = pad(connected=False, percent=40, last_change=EARLY)
    assert merged([older, old]) == merged([old, older]) == (old,)
    assert merged([pad(connected=False, last_change=None), old]) == (old,)


def test_automatic_stays_with_the_controller_connected_first():
    first, second = pad("bbbbbbbb", last_change=EARLY), pad("aaaaaaaa", last_change=LATE)
    assert automatic([first, second]) == automatic([second, first]) == first
    undated = pad("cccccccc", last_change=None)
    assert automatic([undated, second]) == automatic([second, undated]) == second
    assert automatic([undated, pad("dddddddd")]) == undated


def test_automatic_without_a_connected_controller_shows_the_one_connected_last():
    older, newer = (
        pad("aaaaaaaa", connected=False, last_change=EARLY),
        pad("bbbbbbbb", connected=None, last_change=LATE),
    )
    assert automatic([older, newer]) == automatic([newer, older]) == newer
    on = pad("cccccccc", last_change=EARLY)
    assert automatic([older, newer, on]) == on
    assert automatic([]) is None


def test_controllers_are_sorted_by_model_then_id():
    b, a, x = pad("bbbbbbbb"), pad("aaaaaaaa"), pad("00000000", "XBOX")
    assert merged([x, b, a]) == (a, b, x)
