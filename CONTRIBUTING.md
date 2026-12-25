# Contributing

Thanks for helping! Issues and pull requests are welcome.

## Reporting a problem or a platform

Open an issue with the operating system, the MiraBox Stream Dock device and version, the controller and how it is
connected, the control (a key or a knob, which theme), what you expected and what you saw, and the end of `logs/plugin.log` in the plugin's folder (Windows:
`%APPDATA%\HotSpot\StreamDock\plugins\com.unotakashi.xbox-elite-controller.sdPlugin\logs\plugin.log`). The log holds the
model, a short one-way id, the percentage and the state, never the Bluetooth address. A report that macOS works ([docs/testing-macos.md](docs/testing-macos.md))
is as useful as a bug report.

## Pull requests

1. `uv sync`, then make your change with tests (no controller needed: the simulator, `ELITE_CONTROLLER_SIMULATOR=1`,
   and the fakes in `tests/`; tests never read a real controller). Keep the dependency rule of the layers.
2. `uv run pytest -q`, `uv run ruff check .` and `uv run ruff format --check .` must pass.
3. If you changed the drawing, run `scripts/screenshots.py` and commit the new `docs/images`.
4. Add a line to `CHANGELOG.md` under *Unreleased* for user-visible changes.
5. Write code, comments and docs in English.

The plugin only reads. Changes that send anything to a controller (vibration, lights, profiles, mapping, pairing) will not
be merged. A new read goes into the reader and `specs/001-controller-battery/contracts/controller.md` together. A new
controller model needs its product id and a source for it, or a report that it was read from a real one.
Larger changes start as a Spec Kit feature (`specs/<NNN-name>/`, see [docs/development.md](docs/development.md)).
