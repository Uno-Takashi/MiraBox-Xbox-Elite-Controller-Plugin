"""Pictures for keys (144x144) and knob segments (176x112) from plain view models (design.md: layout C, the key face).

The models are dictionaries built by the presenter; this module imports neither the domain nor the application.
Everything is drawn at several times the size with Pillow's built-in font and scaled down; text is ASCII only. The
controller's shape is the one of design/icons/controller/filled-controller.svg.
"""

from __future__ import annotations

import base64
import io
from collections.abc import Mapping
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

S = 4  # supersampling factor

_BASE = {
    "bg": "#000000", "fg": "#ffffff", "dim": "#3c3c3c", "off": "#8a8a8a", "faded": "#6a6a6a",
    "normal": "#ffffff", "low": "#ffffff", "critical": "#ffffff", "error": "#ffffff",
}  # fmt: skip
_ALERTS = {"low": "#f5a623", "critical": "#ef4444", "error": "#f5a623"}
THEMES: dict[str, dict[str, str]] = {
    "mono": _BASE,
    "status": _BASE | _ALERTS,
    "green": _BASE | _ALERTS | {"normal": "#34d399"},
}

# state -> theme colours of (the caption, the bar, the percentage and the controller)
TONES = {
    "loading": ("off", "off", "faded"),
    "normal": ("normal", "normal", "fg"),
    "low": ("low", "low", "fg"),
    "critical": ("critical", "critical", "fg"),
    "off": ("off", "off", "faded"),
    "unknown": ("off", "off", "faded"),
    "none": ("off", "off", "faded"),
    "error": ("error", "faded", "faded"),
}

_ANCHORS = {"start": "ls", "middle": "ms", "end": "rs"}

# The controller's outline in a 144x144 box: points, and curves as (control, control, end).
_PAD_START = (46, 36)
_PAD = (
    (98, 36), ((112, 36), (119, 46), (122, 62)), (130, 96), ((133, 112), (117, 119), (107, 109)), (93, 94), (51, 94),
    (37, 109), ((27, 119), (11, 112), (14, 96)), (22, 62), ((25, 46), (32, 36), (46, 36)),
)  # fmt: skip
_PAD_HOLES = ((48, 60, 11), (97, 49, 5), (97, 71, 5), (86, 60, 5), (108, 60, 5))
_PAD_STICK = (48, 60, 5)


@lru_cache(maxsize=1)
def _pad_outline() -> tuple[tuple[float, float], ...]:
    points: list[tuple[float, float]] = [_PAD_START]
    for part in _PAD:
        if not isinstance(part[0], tuple):
            points.append(part)
            continue
        (x0, y0), ((x1, y1), (x2, y2), (x3, y3)) = points[-1], part
        for i in range(1, 17):
            t = i / 16
            a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3
            points.append((a * x0 + b * x1 + c * x2 + d * x3, a * y0 + b * y1 + c * y2 + d * y3))
    return tuple(points)


@lru_cache(maxsize=64)
def _font(size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.load_default(size=size * S)


def width(text: str, size: float) -> float:
    return _font(size).getlength(text) / S


def fitted(text: str, size: float, room: float, smallest: float) -> float:
    """The largest size, from `size` down to `smallest`, at which the text fits the room."""
    while size > smallest and width(text, size) > room:
        size -= 1
    return size


class _Canvas:
    def __init__(self, w: int, h: int, colours: Mapping[str, str]):
        self.w, self.h, self.c = w, h, colours
        self.image = Image.new("RGB", (w * S, h * S), colours["bg"])
        self.draw = ImageDraw.Draw(self.image)

    def text(self, x: float, y: float, text: str, size: float, colour: str, anchor: str = "start") -> None:
        if not text.isascii():
            raise ValueError("pictures draw ASCII text only (Pillow's built-in font)")
        self.draw.text((x * S, y * S), text, font=_font(size), fill=self.c[colour], anchor=_ANCHORS[anchor])

    def dot(self, x: float, y: float, r: float, colour: str) -> None:
        self.draw.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=self.c[colour])

    def bar(self, x: float, y: float, w: float, h: float, percent: int | None, colour: str) -> None:
        self._pill(x, y, w, h, "dim")
        if percent:
            self._pill(x, y, max(3.0, w * percent / 100), h, colour)

    def _pill(self, x: float, y: float, w: float, h: float, colour: str) -> None:
        box = (x * S, y * S, (x + w) * S - 1, (y + h) * S - 1)
        self.draw.rounded_rectangle(box, min(w, h) / 2 * S, fill=self.c[colour])

    def pad(self, x: float, y: float, scale: float, colour: str) -> None:
        self.draw.polygon([((x + px * scale) * S, (y + py * scale) * S) for px, py in _pad_outline()], self.c[colour])
        for cx, cy, r in _PAD_HOLES:
            self.dot(x + cx * scale, y + cy * scale, r * scale, "bg")
        cx, cy, r = _PAD_STICK
        self.dot(x + cx * scale, y + cy * scale, r * scale, colour)

    def done(self) -> Image.Image:
        return self.image.resize((self.w, self.h), Image.Resampling.LANCZOS)


def _percent(m: Mapping) -> str:
    return "--" if m["percent"] is None else f"{m['percent']}%"


def _knob(cv: _Canvas, m: Mapping) -> None:
    caption, bar, value = TONES[m["state"]]
    cv.pad(6, 8, 0.5, value)
    percent = _percent(m)
    cv.text(163, 54, percent, fitted(percent, 34, 75, 24), value, "end")
    cv.bar(90, 66, 73, 8, m["percent"], bar)
    label = fitted(m["label"], 14, 74, 11)
    cv.text(14, 99, m["label"], label, "fg")
    room = 149 - width(m["label"], label) - 8
    cv.text(163, 99, m["caption"], fitted(m["caption"], 13, room, 9), caption, "end")
    if m["dots"]:
        count, shown = m["dots"]
        for i in range(count):
            cv.dot(160 - 11 * (count - 1 - i), 14, 3, "fg" if i == shown else "dim")


def _key(cv: _Canvas, m: Mapping) -> None:
    caption, bar, value = TONES[m["state"]]
    cv.pad(36, 2, 0.5, value)
    cv.text(72, 100, _percent(m), 34, value, "middle")
    cv.bar(20, 110, 104, 8, m["percent"], bar)
    cv.text(72, 135, m["caption"], fitted(m["caption"], 13, 116, 9), caption, "middle")


def render(m: Mapping) -> Image.Image:
    colours = THEMES[m["theme"]]
    if m["kind"] == "knob":
        canvas = _Canvas(176, 112, colours)
        _knob(canvas, m)
    else:
        canvas = _Canvas(144, 144, colours)
        _key(canvas, m)
    return canvas.done()


def picture(m: Mapping) -> str:
    """The picture as a PNG data URL, as setImage takes it."""
    out = io.BytesIO()
    render(m).save(out, "PNG")
    return "data:image/png;base64," + base64.b64encode(out.getvalue()).decode("ascii")
