"""Render the README's pictures (docs/images) from invented controllers, exactly as the plugin draws them.

    uv run python scripts/screenshots.py            # write docs/images/*.png
    uv run python scripts/screenshots.py --check    # exit 1 when docs/images is not what the code draws now

Everything runs in this process: invented readings at a fixed time through the real presenter and renderer. CI
regenerates the pictures and fails when they differ from the committed ones.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from PIL import Image  # noqa: E402

from elite_controller.adapters.render.pictures import render as draw  # noqa: E402
from elite_controller.application.monitor import Snapshot  # noqa: E402
from elite_controller.application.presenter import present  # noqa: E402
from elite_controller.domain.controls import THEMES, Settings  # noqa: E402
from elite_controller.domain.reading import Controller  # noqa: E402

OUT = ROOT / "docs" / "images"
GAP = 8
BACKGROUND = (32, 33, 36)
NOW = dt.datetime(2026, 12, 25, 18, 0, tzinfo=dt.UTC)
OFF_AT = dt.datetime(2026, 12, 25, 13, 7, tzinfo=dt.UTC)


def pad(percent: int | None, connected: bool = True, model: str = "ELITE 2", id: str = "aaaaaaaa") -> Controller:
    return Controller(id, model, connected, percent, OFF_AT)


LEVELS = [Snapshot((pad(p),), False) for p in (93, 15, 4)]
STATES = [
    Snapshot((pad(93, connected=False),), False),
    Snapshot((pad(None),), False),
    Snapshot((pad(80), pad(40, False, "XBOX", "bbbbbbbb")), False),
    Snapshot((), False),
    Snapshot((pad(93),), True),
    None,
]


def picture(controller: str, snapshot: Snapshot | None, theme: str = "mono") -> Image.Image:
    return draw(present(controller, Settings(theme=theme), snapshot, NOW))


def sheet(images: list[Image.Image], columns: int) -> Image.Image:
    w, h = images[0].size
    rows = (len(images) + columns - 1) // columns
    out = Image.new("RGB", (columns * w + (columns + 1) * GAP, rows * h + (rows + 1) * GAP), BACKGROUND)
    for i, img in enumerate(images):
        out.paste(img, (GAP + (i % columns) * (w + GAP), GAP + (i // columns) * (h + GAP)))
    return out


def render() -> dict[str, Image.Image]:
    found = {}
    for name, controller in (("knob", "Knob"), ("key", "Keypad")):
        found[f"{name}-themes.png"] = sheet([picture(controller, s, theme) for theme in THEMES for s in LEVELS], 3)
        found[f"{name}-states.png"] = sheet([picture(controller, s) for s in STATES], 3)
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with docs/images instead of writing")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    images = render()
    if args.check:
        stale = []
        with tempfile.TemporaryDirectory() as tmp:
            for name, img in images.items():
                img.save(Path(tmp) / name, optimize=False)
                current = args.out / name
                if not current.is_file() or current.read_bytes() != (Path(tmp) / name).read_bytes():
                    stale.append(name)
        if stale:
            print(f"out of date in {args.out}: {', '.join(stale)} (run scripts/screenshots.py)", file=sys.stderr)
            return 1
        print("docs/images is up to date")
        return 0
    args.out.mkdir(parents=True, exist_ok=True)
    for name, img in images.items():
        img.save(args.out / name, optimize=False)
        print(f"wrote {args.out / name} {img.size[0]}x{img.size[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
