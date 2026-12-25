"""What is known about a controller, and the state a display shows (data-model.md)."""

from __future__ import annotations

import datetime as dt
from collections.abc import Iterable
from dataclasses import dataclass

LOW = 20
CRITICAL = 10


@dataclass(frozen=True)
class Controller:
    id: str
    model: str
    connected: bool | None  # None: the operating system does not say
    percent: int | None
    last_change: dt.datetime | None  # the last connection or disconnection, in the local time of that moment


def clean_percent(value: int | None) -> int | None:
    return value if value is not None and 0 <= value <= 100 else None


def on_off(controller: Controller) -> str:
    return "?" if controller.connected is None else "on" if controller.connected else "off"


def _freshness(controller: Controller) -> tuple[bool, float]:
    changed = controller.last_change
    return controller.connected is True, changed.timestamp() if changed else float("-inf")


def automatic(controllers: Iterable[Controller]) -> Controller | None:
    """The first connected one, so that a second one does not take over the display; else the one connected last."""
    known = tuple(controllers)
    on = [c for c in known if c.connected]
    if on:
        return min(on, key=lambda c: c.last_change.timestamp() if c.last_change else float("inf"))
    return max(known, key=_freshness, default=None)


def merged(controllers: Iterable[Controller]) -> tuple[Controller, ...]:
    """One entry per controller (it can be paired twice), in a stable order."""
    found: dict[str, Controller] = {}
    for controller in controllers:
        known = found.get(controller.id)
        if known is None or _freshness(controller) > _freshness(known):
            found[controller.id] = controller
    return tuple(sorted(found.values(), key=lambda c: (c.model, c.id)))


def state(controller: Controller | None, failed: bool) -> str:
    if failed:
        return "error"
    if controller is None:
        return "none"
    if controller.connected is None:
        return "error"
    if not controller.connected:
        return "off"
    if controller.percent is None:
        return "unknown"
    if controller.percent <= CRITICAL:
        return "critical"
    return "low" if controller.percent <= LOW else "normal"
