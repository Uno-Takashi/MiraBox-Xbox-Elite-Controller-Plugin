"""Controllers on macOS, from `system_profiler` (contracts/controller.md).

Not verified on a Mac: whether macOS lists this controller's battery is unknown; without it the display shows `--`.
"""

from __future__ import annotations

import json
import re
import subprocess
from collections.abc import Callable, Iterator

from ...application.ports import ReadFailed
from ...domain.models import model_name, short_id
from ...domain.reading import Controller, clean_percent

COMMAND = ("/usr/sbin/system_profiler", "SPBluetoothDataType", "-json")
TIMEOUT = 10
_PERCENT = re.compile(r"(\d{1,3}) ?%")


def _list(value: object) -> list:
    return value if isinstance(value, list) else []


def _devices(answer: dict) -> Iterator[tuple[dict, bool]]:
    for part in _list(answer.get("SPBluetoothDataType")):
        if not isinstance(part, dict):
            continue
        for key, connected in (("device_connected", True), ("device_not_connected", False)):
            for entry in _list(part.get(key)):
                for fields in entry.values() if isinstance(entry, dict) else ():
                    if isinstance(fields, dict):
                        yield fields, connected


class MacControllers:
    interval = 30.0  # each read starts a process

    def __init__(self, run: Callable[..., subprocess.CompletedProcess] = subprocess.run):
        self._run = run

    def read(self) -> list[Controller]:
        try:
            done = self._run(
                COMMAND, capture_output=True, encoding="utf-8", errors="replace", timeout=TIMEOUT, check=False
            )
        except (OSError, subprocess.SubprocessError) as e:
            raise ReadFailed(f"system_profiler: {type(e).__name__}") from None
        if done.returncode != 0:
            raise ReadFailed(f"system_profiler: exit code {done.returncode}")
        try:
            answer = json.loads(done.stdout)
        except ValueError:
            answer = None
        if not isinstance(answer, dict):
            raise ReadFailed("system_profiler: unexpected answer")
        found = []
        for fields, connected in _devices(answer):
            vendor, product, address = (
                str(fields.get(key, "")) for key in ("device_vendorID", "device_productID", "device_address")
            )
            model = model_name(vendor.removeprefix("0x"), product.removeprefix("0x"))
            if model is None or not address:
                continue
            level = _PERCENT.fullmatch(str(fields.get("device_batteryLevelMain", "")))
            percent = clean_percent(int(level[1]) if level else None)
            found.append(Controller(short_id(address), model, connected, percent, None))
        return found
