"""The plugin folder: every image the manifest names exists at its size, the actions match the code, and the
manifest says the plugin is unofficial (FR-009)."""

import json
import re
from dataclasses import fields
from pathlib import Path

from PIL import Image

from elite_controller.domain.controls import ACTIONS, THEMES, Settings

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "com.unotakashi.xbox-elite-controller.sdPlugin"
MANIFEST = json.loads((PLUGIN / "manifest.json").read_text(encoding="utf-8"))


def size(rel: str) -> tuple[int, int]:
    with Image.open(PLUGIN / rel) as img:
        return img.size


def test_manifest_images_have_their_sizes():
    assert size(MANIFEST["Icon"]) == (144, 144) and size(MANIFEST["CategoryIcon"]) == (56, 56)
    for action in MANIFEST["Actions"]:
        assert size(action["Icon"]) == (72, 72)
        for state in action["States"]:
            assert size(state["Image"]) == (144, 144)


def test_actions_match_the_code():
    suffixes = [a["UUID"].rsplit(".", 1)[1] for a in MANIFEST["Actions"]]
    assert suffixes == list(ACTIONS)
    assert all(a["UUID"].startswith("com.unotakashi.xbox-elite-controller.") for a in MANIFEST["Actions"])
    assert all(a["Controllers"] == ["Keypad", "Knob"] for a in MANIFEST["Actions"])
    assert all(not a["UserTitleEnabled"] for a in MANIFEST["Actions"])
    assert all((PLUGIN / a["PropertyInspectorPath"]).exists() for a in MANIFEST["Actions"])


def test_unofficial():
    assert "Not affiliated with Microsoft or MiraBox" in MANIFEST["Description"]
    assert MANIFEST["CodePathWin"] == "xbox-elite-controller.exe" and MANIFEST["CodePathMac"] == "xbox-elite-controller"


def test_the_property_inspector_offers_the_code_s_settings():
    page = (PLUGIN / "propertyInspector" / "index.html").read_text(encoding="utf-8")
    themes = re.search(r'<select id="theme".*?</select>', page, re.S)[0]
    assert re.findall(r'<option value="(\w+)"', themes) == list(THEMES)
    assert set(re.findall(r'data-setting="(\w+)"', page)) == {f.name for f in fields(Settings)}
    assert 'data-source="devices"' in page and 'src="pi.js"' in page
