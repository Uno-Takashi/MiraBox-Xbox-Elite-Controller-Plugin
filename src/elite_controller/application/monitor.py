"""One poller for all controls: it reads only while a control is visible, or when someone asks."""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass

from ..domain.reading import Controller, merged
from .ports import ControllerSource, Log, ReadFailed


@dataclass(frozen=True)
class Snapshot:
    controllers: tuple[Controller, ...]
    failed: bool  # the last read failed: `controllers` are those of the last good one


def _summary(controllers: tuple[Controller, ...]) -> str:
    parts = (
        f"{c.model} {c.id} {'on' if c.connected else 'off'} {'--' if c.percent is None else f'{c.percent}%'}"
        for c in controllers
    )
    return "controllers: " + (", ".join(parts) or "none")


class Monitor:
    def __init__(self, source: ControllerSource, log: Log):
        self._source = source
        self._log = log
        self._lock = threading.Lock()
        self._subscribers: dict[str, Callable[[], None]] = {}
        self._requests: list[Callable[[bool], None]] = []
        self._snapshot: Snapshot | None = None
        self._logged: str | None = None
        self._failing = False
        self._wake = threading.Event()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    @property
    def snapshot(self) -> Snapshot | None:
        with self._lock:
            return self._snapshot

    # --- controls ---
    def subscribe(self, context: str, on_read: Callable[[], None]) -> None:
        """Read for this control from now on; `on_read` is called on the monitor's thread after every read."""
        with self._lock:
            self._subscribers[context] = on_read
        self._wake.set()

    def unsubscribe(self, context: str) -> None:
        with self._lock:
            self._subscribers.pop(context, None)
            if not self._subscribers:
                self._snapshot = None  # an old reading must not greet the next control

    def read_now(self, done: Callable[[bool], None] | None = None) -> None:
        """Read soon; `done(ok)` is called on the monitor's thread."""
        if done is not None:
            with self._lock:
                self._requests.append(done)
        self._wake.set()

    # --- reading ---
    def run_once(self) -> bool:
        """One read, if anyone needs it; whether it read."""
        with self._lock:
            requests, self._requests = self._requests, []
            if not self._subscribers and not requests:
                return False
        controllers = self._read()
        with self._lock:
            last = self._snapshot.controllers if self._snapshot else ()
            fresh = Snapshot(last if controllers is None else controllers, controllers is None)
            # Requests are answered from the fresh reading even when no control is visible; it is dropped below.
            self._snapshot = fresh
            callbacks = list(self._subscribers.values())
        for callback in callbacks:
            self._call(callback)
        for done in requests:
            self._call(lambda done=done: done(controllers is not None))
        with self._lock:
            if not self._subscribers:
                self._snapshot = None
        return True

    def _read(self) -> tuple[Controller, ...] | None:
        try:
            controllers = merged(self._source.read())
        except Exception as e:  # whatever fails, the display says so and the next pass tries again
            if not self._failing:
                self._log.warning(f"read failed: {e if isinstance(e, ReadFailed) else type(e).__name__}")
            self._failing = True
            return None
        if self._failing:
            self._log.info("read works again")
        self._failing = False
        summary = _summary(controllers)
        if summary != self._logged:
            self._log.info(summary)
            self._logged = summary
        return controllers

    def _call(self, callback: Callable[[], None]) -> None:
        try:
            callback()
        except Exception as e:  # one broken control must not stop the others
            self._log.error(f"a control failed: {type(e).__name__}")

    # --- the thread ---
    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="monitor", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        while not self._stop.is_set():
            self._wake.clear()
            read = self.run_once()
            # Nothing visible: sleep until a control appears or someone asks.
            self._wake.wait(self._source.interval if read else None)

    def stop(self) -> None:
        self._stop.set()
        self._wake.set()
        if self._thread is not None:
            self._thread.join(timeout=2)
