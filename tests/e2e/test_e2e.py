"""End to end: the real plugin process (main.py) between a fake MiraBox Stream Dock and the simulator."""

from __future__ import annotations

import asyncio
import base64
import json
import os
import struct
import subprocess
import sys
import time
from pathlib import Path

from websockets.asyncio.server import serve

from elite_controller.adapters.render.pictures import picture

ROOT = Path(__file__).resolve().parents[2]
UUID = "com.unotakashi.xbox-elite-controller.battery"
SIZES = {"knob": (176, 112), "key": (144, 144)}
ELITE = {"model": "ELITE 2", "connected": True, "percent": 93, "last_change": None}


def expected(kind, state, percent, caption, label="ELITE 2", dots=None, theme="mono"):
    return picture({"kind": kind, "label": label, "state": state, "percent": percent, "caption": caption,
                    "dots": dots, "theme": theme})  # fmt: skip


class Session:
    def __init__(self):
        self.messages: list[tuple[float, dict]] = []
        self.connection = None
        self.connected = asyncio.Event()

    async def handler(self, connection):
        self.connection = connection
        self.connected.set()
        async for text in connection:
            self.messages.append((time.monotonic(), json.loads(text)))

    async def send(self, event, context, **payload):
        await self.connection.send(json.dumps({"event": event, "context": context, "action": UUID, "payload": payload}))
        return time.monotonic()

    async def wait(self, event, context, value=None, since=0.0, timeout=10.0):
        """The time of the first such message (with this picture, when given)."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for t, m in self.messages:
                if t >= since and m["event"] == event and m.get("context") == context:
                    if value is None or m["payload"] == value or m["payload"].get("image") == value:
                        return t
            await asyncio.sleep(0.02)
        raise AssertionError(f"no {event} for {context}")


async def scenario(tmp: Path) -> tuple[Session, int]:
    session, pads = Session(), tmp / "pads.json"

    def pair(*entries):
        new = tmp / "new.json"
        new.write_text(json.dumps("fail" if entries == ("fail",) else list(entries)), encoding="utf-8")
        for _ in range(50):  # Windows refuses while the plugin has the file open
            try:
                return new.replace(pads)
            except PermissionError:
                time.sleep(0.01)
        raise AssertionError("the simulator's file could not be replaced")

    pair(ELITE)
    env = {**os.environ, "ELITE_CONTROLLER_SIMULATOR": str(pads), "PLUGIN_LOG_DIR": str(tmp / "logs")}
    async with serve(session.handler, "127.0.0.1", 0) as server:
        port = str(server.sockets[0].getsockname()[1])
        args = ["-port", port, "-pluginUUID", "uuid-e2e", "-registerEvent", "registerPlugin", "-info", "{}"]
        process = subprocess.Popen([sys.executable, str(ROOT / "main.py"), *args], env=env)
        try:
            await asyncio.wait_for(session.connected.wait(), 20)
            sent = await session.send("willAppear", "knob", controller="Knob", settings={})
            shown = await session.wait("setImage", "knob", expected("knob", "normal", 93, "ON"))
            assert shown - sent < 2  # SC-001
            await session.send("willAppear", "key", controller="Keypad", settings={"theme": "green"})
            await session.wait("setImage", "key", expected("key", "normal", 93, "ON", theme="green"))

            for state, percent, caption in (("low", 15, "LOW"), ("critical", 4, "VERY LOW"), ("unknown", None, "ON")):
                pair({**ELITE, "percent": percent})
                await session.wait("setImage", "knob", expected("knob", state, percent, caption))
                await session.wait("setImage", "key", expected("key", state, percent, caption, theme="green"))
            pair({**ELITE, "connected": False})
            changed = time.monotonic()
            off = await session.wait("setImage", "knob", expected("knob", "off", 93, "OFF"))
            assert off - changed < 5  # SC-002, with the simulator's interval
            pair()
            await session.wait("setImage", "knob", expected("knob", "none", None, "NOT FOUND", "GAMEPAD"))

            pair(ELITE, {**ELITE, "model": "XBOX", "connected": False, "percent": 40})
            back = await session.wait("setImage", "knob", expected("knob", "normal", 93, "ON", dots=(2, 0)))
            turned = await session.send("dialRotate", "knob", ticks=1)
            await session.wait("setSettings", "knob", since=turned)
            await session.wait("setImage", "knob", expected("knob", "off", 40, "OFF", "XBOX", dots=(2, 1)), back)

            asked = await session.send("sendToPlugin", "knob", request="listDevices")
            await session.wait("sendToPropertyInspector", "knob", since=asked)
            pair("fail")
            await session.wait("setImage", "knob", expected("knob", "error", 40, "READ ERR", "XBOX", dots=(2, 1)))
            pressed = await session.send("keyUp", "key")
            await session.wait("showAlert", "key", since=pressed)
            await session.connection.close()
            code = await asyncio.to_thread(process.wait, 10)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    return session, code


def test_the_plugin_from_registration_to_the_end(tmp_path):
    session, code = asyncio.run(scenario(tmp_path))
    assert code == 0
    assert session.messages[0][1] == {"event": "registerPlugin", "uuid": "uuid-e2e"}
    images = [(m["context"], m["payload"]["image"]) for _, m in session.messages if m["event"] == "setImage"]
    for context, image in images:
        data = base64.b64decode(image.removeprefix("data:image/png;base64,"))
        assert struct.unpack(">II", data[16:24]) == SIZES[context]
    for context in SIZES:
        own = [image for c, image in images if c == context]
        assert all(a != b for a, b in zip(own, own[1:], strict=False))  # never the same picture twice in a row
    log = (tmp_path / "logs" / "plugin.log").read_text(encoding="utf-8")
    assert "plugin stopped" in log and " ERROR " not in log and "Traceback" not in log
