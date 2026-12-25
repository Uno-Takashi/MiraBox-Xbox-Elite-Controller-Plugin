# Quickstart: Xbox Elite Controller battery

Prerequisites: uv, Python 3.12, Node.js 24+ for the skill's checks (`<skill folder>`). Scenarios 1 to 4 need no
controller, network or Stream Dock.

## 1. Tests

    uv run --frozen pytest -q
    uv run --frozen ruff check . && uv run --frozen ruff format --check .

Expected: all pass, branch coverage at least 90 %.

## 2. The plugin folder

    node <skill folder>/scripts/check-plugin.mjs com.unotakashi.xbox-elite-controller.sdPlugin

Expected: no errors.

## 3. Against a fake Stream Dock and the simulator

    ELITE_CONTROLLER_SIMULATOR=1 node <skill folder>/scripts/fake-streamdock.mjs --plugin-dir com.unotakashi.xbox-elite-controller.sdPlugin --scenario tests/e2e/scenario.json -- uv run --frozen python main.py

Expected: the plugin registers; every picture is 144x144 (keys) or 176x112 (knobs).

## 4. The binary's smoke test

    uv run --frozen python scripts/exe_smoke.py -- uv run --frozen python main.py

Expected: registers, draws, answers a press, exits when the connection closes, logs no error.

## 5. On the device (with the user)

1. Quit Stream Dock (tray icon), copy the plugin folder with the binary into `%APPDATA%\HotSpot\StreamDock\plugins\`,
   start Stream Dock, place the action on a knob and on a key.
2. Compare the percentage with Windows' Bluetooth settings (SC-003).
3. Switch the controller off and on: the picture follows within 5 s (SC-002).
4. Leave the controller idle: it still goes to sleep by itself (SC-004).
5. Play a game: the picture keeps following (FR-005).

6. With several controllers paired: open the settings page, turn the knob, change Look; the chosen controller stays. Turning another
   knob while the page is open does not change the page.
7. Restart the PC with the controller off: the control shows OFF, not READ ERR.
8. Switch Bluetooth off on the PC, if nothing else needs it: note whether the control shows OFF or NOT FOUND.

Record what was seen in `research.md`. macOS: `docs/testing-macos.md`.
