"""The pictures: sizes, states and themes (design.md layout C and the key face)."""

import base64
import io
import struct

import pytest
from PIL import Image

from elite_controller.adapters.render import pictures
from elite_controller.adapters.render.pictures import THEMES, picture, render

STATES = {
    "loading": (None, ""),
    "normal": (93, "ON"),
    "low": (15, "LOW"),
    "critical": (4, "VERY LOW"),
    "off": (93, "OFF 13:07"),
    "unknown": (None, "ON"),
    "none": (None, "NOT FOUND"),
    "error": (93, "READ ERR"),
}
BAR = {"knob": (92, 70), "key": (22, 114)}  # a point just inside the bar's left end
SIZES = {"knob": (176, 112), "key": (144, 144)}


def model(kind="knob", state="normal", theme="mono", **changes):
    percent, caption = STATES[state]
    values = {"kind": kind, "label": "ELITE 2", "state": state, "percent": percent, "caption": caption}
    return values | {"dots": None, "theme": theme} | changes


def near(colour, expected):
    want = tuple(int(expected[i : i + 2], 16) for i in (1, 3, 5))
    return all(abs(a - b) <= 40 for a, b in zip(colour, want, strict=True))


@pytest.mark.parametrize("theme", ["mono", "status", "green"])
@pytest.mark.parametrize("state", STATES)
@pytest.mark.parametrize("kind", ["knob", "key"])
def test_every_state_and_theme_has_its_size(kind, state, theme):
    url = picture(model(kind, state, theme))
    data = base64.b64decode(url.removeprefix("data:image/png;base64,"))
    assert struct.unpack(">II", data[16:24]) == SIZES[kind]
    with Image.open(io.BytesIO(data)) as image:
        assert len(image.convert("RGB").getcolors(100_000)) > 5


@pytest.mark.parametrize("kind", ["knob", "key"])
def test_mono_uses_no_colour(kind):
    for state in STATES:
        for _, (r, g, b) in render(model(kind, state)).getcolors(100_000):
            assert r == g == b


@pytest.mark.parametrize("kind", ["knob", "key"])
@pytest.mark.parametrize(
    ("theme", "state", "colour"),
    [
        ("mono", "low", "#ffffff"),
        ("status", "normal", "#ffffff"),
        ("status", "low", "#f5a623"),
        ("status", "critical", "#ef4444"),
        ("green", "normal", "#34d399"),
        ("green", "low", "#f5a623"),
        ("green", "critical", "#ef4444"),
        ("mono", "off", "#8a8a8a"),
        ("status", "error", "#6a6a6a"),
        ("green", "unknown", "#3c3c3c"),
    ],
)
def test_the_bar_s_colour_tells_the_state(kind, theme, state, colour):
    percent = STATES[state][0]
    image = render(model(kind, state, theme, percent=percent if percent is None else max(percent, 15)))
    assert near(image.getpixel(BAR[kind]), colour)


@pytest.mark.parametrize("kind", ["knob", "key"])
def test_the_bar_grows_with_the_percentage(kind):
    def lit(percent):
        image = render(model(kind, percent=percent))
        y = BAR[kind][1]
        return sum(near(image.getpixel((x, y)), "#ffffff") for x in range(image.width))

    widths = [lit(p) for p in (0, 5, 50, 100)]
    assert widths[0] == 0 and widths == sorted(widths) and widths[1] >= 2 and widths[3] > 1.8 * widths[2]


def ink(image, box):
    return sum(count for count, colour in image.crop(box).getcolors(100_000) if max(colour) > 60)


@pytest.mark.parametrize(
    ("label", "caption", "percent"),
    [("XBOX ONE", "OFF 12-24", 100), ("GAMEPAD", "NOT FOUND", None), ("XBOX ONE", "VERY LOW", 4)],
)
def test_long_texts_stay_apart_and_inside(label, caption, percent):
    image = render(model(label=label, caption=caption, percent=percent))
    for box in ((0, 0, 176, 4), (0, 106, 176, 112), (0, 0, 6, 112), (170, 0, 176, 112), (78, 24, 84, 58)):
        assert ink(image, box) == 0
    end = max(x for x in range(176) if ink(render(model(label=label, caption="")), (x, 86, x + 1, 104)))
    start = min(x for x in range(176) if ink(render(model(label="", caption=caption)), (x, 86, x + 1, 104)))
    assert ink(image, (start, 86, 176, 104)) and start - end >= 6  # the label and the caption do not touch


DOTS = [160 - 11 * i for i in range(6)][::-1]


@pytest.mark.parametrize(("count", "shown"), [(2, 0), (2, 1), (3, 1), (6, 5), (6, None)])
def test_the_dot_of_the_shown_controller_is_bright(count, shown):
    image = render(model(dots=(count, shown)))
    for i, x in enumerate(DOTS[-count:]):
        assert near(image.getpixel((x, 14)), "#ffffff" if i == shown else "#3c3c3c")
    assert ink(render(model()), (90, 8, 176, 20)) == 0


def test_only_ascii_is_drawn():
    with pytest.raises(ValueError):
        render(model(caption="\u2014"))


def test_theme_names_match_the_domain():
    from elite_controller.domain.controls import THEMES as names

    assert tuple(THEMES) == names
    assert set(pictures.TONES) == set(STATES)
