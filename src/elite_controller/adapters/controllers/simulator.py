"""Invented controllers for tests, screenshots and development. ELITE_CONTROLLER_SIMULATOR is "1", or the path of a JSON
file that is read again each time: a list of {"model", "connected", "percent", "last_change"}, or "fail"."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from ...application.ports import ReadFailed
from ...domain.models import short_id
from ...domain.reading import Controller, clean_percent

BUILT_IN = [
    {"model": "ELITE 2", "connected": True, "percent": 93, "last_change": "2026-12-25T04:07:00+00:00"},
    {"model": "XBOX", "connected": False, "percent": 40, "last_change": "2026-12-24T04:07:00+00:00"},
]


class SimulatedControllers:
    interval = 0.2

    def __init__(self, script: str):
        self._path = None if script == "1" else Path(script)

    def read(self) -> list[Controller]:
        data = json.loads(self._path.read_text(encoding="utf-8")) if self._path else BUILT_IN
        if data == "fail":
            raise ReadFailed("simulated")
        return [
            Controller(
                short_id(f"simulated {i}"),
                entry["model"],
                entry["connected"],
                clean_percent(entry.get("percent")),
                dt.datetime.fromisoformat(entry["last_change"]).astimezone() if entry.get("last_change") else None,
            )
            for i, entry in enumerate(data)
        ]
