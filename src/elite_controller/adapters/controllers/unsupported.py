"""For operating systems without a reader (Stream Dock runs on Windows and macOS only)."""

from __future__ import annotations

from ...application.ports import Log
from ...domain.reading import Controller


class NoControllers:
    interval = 60.0

    def __init__(self, system: str, log: Log):
        self._message: str | None = f"reading controllers is not supported on {system}"
        self._log = log

    def read(self) -> list[Controller]:
        if self._message:
            self._log.warning(self._message)
            self._message = None
        return []
