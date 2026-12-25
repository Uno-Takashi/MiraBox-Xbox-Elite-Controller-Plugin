"""In-memory stand-ins for the ports. No test reaches a real controller."""

from __future__ import annotations

from elite_controller.application.ports import ReadFailed
from elite_controller.domain.reading import Controller


class FakeSource:
    interval = 2.0

    def __init__(self, *controllers: Controller):
        self.controllers = controllers
        self.fail: str | None = None
        self.reads = 0

    def read(self):
        self.reads += 1
        if self.fail:
            raise ReadFailed(self.fail)
        return self.controllers


class FakeLog:
    def __init__(self):
        self.lines: list[tuple[str, str]] = []

    def info(self, message):
        self.lines.append(("info", message))

    def warning(self, message):
        self.lines.append(("warning", message))

    def error(self, message):
        self.lines.append(("error", message))
