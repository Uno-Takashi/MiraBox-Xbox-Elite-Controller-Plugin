"""The "Controller battery" action on keys and knobs (contracts/streamdock.md).

A visible control subscribes to the monitor, which tells it after every read; it draws only when its view model changed.
"""

from __future__ import annotations

import datetime as dt
import threading
from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import dataclass

from ...application.monitor import Monitor
from ...application.presenter import present
from ...domain import controls
from ...domain.reading import on_off
from ..render.pictures import picture as render_picture
from .runtime import Action, Plugin


@dataclass
class Services:
    monitor: Monitor
    now: Callable[[], dt.datetime]  # the local time, for "OFF 13:07"
    picture: Callable[[Mapping], str] = render_picture


class BatteryAction(Action):
    def __init__(self, action: str, context: str, settings: dict, plugin: Plugin, services: Services):
        super().__init__(action, context, settings, plugin)
        self.services = services
        self._visible = False
        self._model: dict | None = None
        self._draw_lock = threading.Lock()

    # --- lifecycle ---
    def on_appeared(self) -> None:
        self._visible = True
        self.set_title("")
        try:
            self.redraw()
        finally:  # a first picture that fails must not stop the readings: the next one draws again
            self.services.monitor.subscribe(self.context, self.redraw)

    def on_will_disappear(self) -> None:
        with self._draw_lock:  # a redraw already running on the monitor's thread finishes first
            self._visible = False
        self.services.monitor.unsubscribe(self.context)

    def on_did_receive_settings(self, settings: dict) -> None:
        super().on_did_receive_settings(settings)
        self.redraw()

    # --- input ---
    def on_key_up(self, payload: dict) -> None:
        self.services.monitor.read_now(self._pressed)

    def on_dial_up(self, payload: dict) -> None:
        self.services.monitor.read_now(self._pressed)

    def on_dial_rotate(self, payload: dict) -> None:
        ticks = payload.get("ticks")
        snapshot = self.services.monitor.snapshot
        if type(ticks) is not int or snapshot is None:
            return
        current = controls.read_settings(self.settings)
        turned = controls.turn(snapshot.controllers, current, ticks)
        if turned != current:
            self.set_settings(controls.settings_to_save(self.settings, turned))
            self.send_to_inspector({"settings": self.settings})  # an open settings page saves its whole copy
            self.redraw()

    def on_send_to_plugin(self, payload: dict) -> None:
        if payload.get("request") == "listDevices":
            self.services.monitor.read_now(self._list_devices)

    # --- after a read, on the monitor's thread ---
    def _pressed(self, ok: bool) -> None:
        if not ok and self._visible:
            self.show_alert()

    def _list_devices(self, ok: bool) -> None:
        snapshot = self.services.monitor.snapshot
        if not ok or snapshot is None:
            self.send_to_inspector({"error": "the controllers could not be read"})
            return
        models = Counter(c.model for c in snapshot.controllers)
        devices = []
        for c in snapshot.controllers:
            name = c.model if models[c.model] == 1 else f"{c.model} {c.id[:4]}"
            devices.append({"id": c.id, "name": f"{name} ({on_off(c)})"})
        self.send_to_inspector({"devices": devices})

    # --- drawing ---
    def redraw(self) -> None:
        with self._draw_lock:
            if not self._visible:
                return
            settings = controls.read_settings(self.settings)
            model = present(self.controller, settings, self.services.monitor.snapshot, self.services.now())
            if model == self._model:
                return
            self.set_image(self.services.picture(model))
            self._model = model  # only once drawn: a picture that failed is tried again


def action_factory(services: Services) -> Callable[[str, str, dict, Plugin], BatteryAction | None]:
    def create(action: str, context: str, settings: dict, plugin: Plugin) -> BatteryAction | None:
        if action.rsplit(".", 1)[-1] not in controls.ACTIONS:
            return None
        return BatteryAction(action, context, settings, plugin, services)

    return create
