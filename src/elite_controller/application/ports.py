"""Ports: what the application needs from the outside, as protocols the adapters implement."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from ..domain.reading import Controller


class ReadFailed(Exception):
    """A failed read. The message is safe to log: an error code or kind, never an address or a device path."""


class ControllerSource(Protocol):
    interval: float  # seconds between two reads

    def read(self) -> Sequence[Controller]:
        """Every known controller that is paired; raise ReadFailed when the list cannot be read."""


class Log(Protocol):
    def info(self, message: str) -> None: ...
    def warning(self, message: str) -> None: ...
    def error(self, message: str) -> None: ...
