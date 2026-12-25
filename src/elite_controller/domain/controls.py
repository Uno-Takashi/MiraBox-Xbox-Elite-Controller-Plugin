"""A control's settings, the controller it shows and what a turn of the knob does (data-model.md)."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from .reading import Controller, automatic

ACTIONS = ("battery",)
AUTO = "auto"
THEMES = ("mono", "status", "green")
_ID = re.compile(r"[0-9a-f]{8}")


@dataclass(frozen=True)
class Settings:
    device: str = AUTO
    theme: str = "mono"


def read_settings(raw: Mapping) -> Settings:
    """Checked settings; anything invalid becomes the default."""
    device, theme = raw.get("device"), raw.get("theme")
    return Settings(
        device if isinstance(device, str) and _ID.fullmatch(device) else AUTO,
        theme if isinstance(theme, str) and theme in THEMES else THEMES[0],
    )


def settings_to_save(raw: Mapping, settings: Settings) -> dict:
    return {**raw, "device": settings.device, "theme": settings.theme}


def choose(controllers: Sequence[Controller], device: str) -> Controller | None:
    """The controller to show. A chosen one that is gone is not replaced by another."""
    if device == AUTO:
        return automatic(controllers)
    return next((c for c in controllers if c.id == device), None)


def turn(controllers: Sequence[Controller], settings: Settings, ticks: int) -> Settings:
    """Step through the controllers, stopping at the ends."""
    if len(controllers) < 2 or ticks == 0:
        return settings
    shown = choose(controllers, settings.device)
    index = 0 if shown is None else controllers.index(shown) + ticks
    turned = controllers[max(0, min(index, len(controllers) - 1))]
    if turned == shown:  # against an end: "auto" stays "auto"
        return settings
    return replace(settings, device=turned.id)
