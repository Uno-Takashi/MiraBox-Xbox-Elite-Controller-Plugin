"""Settings and readings into view models: plain dictionaries the renderer draws (data-model.md)."""

from __future__ import annotations

import datetime as dt

from ..domain.controls import Settings, choose
from ..domain.reading import Controller, state
from .monitor import Snapshot

CAPTIONS = {
    "loading": "",
    "error": "READ ERR",
    "none": "NOT FOUND",
    "unknown": "ON",
    "critical": "VERY LOW",
    "low": "LOW",
    "normal": "ON",
}
NO_CONTROLLER = "GAMEPAD"
MOST_DOTS = 6


def _off_caption(controller: Controller, now: dt.datetime) -> str:
    if controller.last_change is None:
        return "OFF"
    when = controller.last_change  # already the local time of that moment, whatever the clocks did since
    return f"OFF {when:%H:%M}" if when.date() == now.date() else f"OFF {when:%m-%d}"


def present(controller: str | None, settings: Settings, snapshot: Snapshot | None, now: dt.datetime) -> dict:
    """`controller` is Stream Dock's word for the placement: "Knob" or "Keypad". `now` is the local time."""
    knob = controller == "Knob"
    known = snapshot.controllers if snapshot else ()
    shown = choose(known, settings.device)
    current = state(shown, snapshot.failed) if snapshot else "loading"
    dots = None
    if knob and 2 <= len(known) <= MOST_DOTS:
        dots = (len(known), known.index(shown) if shown else None)
    return {
        "kind": "knob" if knob else "key",
        "label": shown.model if shown else NO_CONTROLLER,
        "state": current,
        "percent": shown.percent if shown else None,
        "caption": _off_caption(shown, now) if current == "off" and shown else CAPTIONS[current],
        "dots": dots,
        "theme": settings.theme,
    }
