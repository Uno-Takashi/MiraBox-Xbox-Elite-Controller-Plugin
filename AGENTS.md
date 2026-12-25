# AGENTS.md

Guidance for AI coding agents working on this repository. Humans: see [README.md](README.md) and
[docs/development.md](docs/development.md). `CLAUDE.md` only points here (`@AGENTS.md`). The project's rules are in
[.specify/memory/constitution.md](.specify/memory/constitution.md) (GitHub Spec Kit); the feature's spec, research,
design, plan, data model, contracts and tasks are in [specs/001-controller-battery/](specs/001-controller-battery/).

## What this is

A read-only MiraBox Stream Dock plugin written in Python 3.12 and packaged with PyInstaller as `xbox-elite-controller.exe`
(Windows) and `xbox-elite-controller` (macOS, arm64). One action, **Controller battery**, on knobs (a 176x112 control-bar
segment of the N4 Pro) and keys (144x144): the battery percentage and the connection state of an Xbox Elite Wireless
Controller Series 2 over Bluetooth. A press reads again; a turn chooses between several controllers. Themes mono
(default), status and green. Target: Stream Dock 3.10.206 or later on Windows 11; macOS is built and smoke-tested by CI
only. Unofficial: not affiliated with Microsoft or MiraBox.

## Commands

```bash
uv sync --frozen
uv run --frozen pytest -q       # branch coverage, fails under 90 %; no controller or Stream Dock needed
uv run --frozen ruff check . && uv run --frozen ruff format --check .
uv run --frozen python scripts/screenshots.py                   # after changing the renderer or the presenter
uv run --frozen python scripts/exe_smoke.py -- python main.py   # fake Stream Dock, simulated controllers
uv run --frozen python scripts/scan_public.py --commits origin/main..HEAD --allow-git-identity   # before every push
```

Building: `uv run --frozen pyinstaller --noconfirm main.spec` (on Windows or macOS), then `scripts/exe_smoke.py`,
`scripts/licenses.py` and `scripts/package.py plugin` ([docs/development.md](docs/development.md), "Building"). CI
(`ci.yml`) runs `test.yml` (Linux: lint, tests, the `docs/images` check) and `build.yml` (Windows and macOS: tests,
binary, smoke test, licence texts; one zip) on pushes to `main` and pull requests; a `v*` tag runs `release.yml`.
Runbooks: `.claude/skills/maintenance/SKILL.md` and `.claude/skills/release/SKILL.md`.

## Layers

`src/elite_controller/`, with the dependency rule enforced by `tests/test_architecture.py`:

```
domain  <-  application  <-  adapters  <-  composition root (src/elite_controller/main.py)
```

- `domain/`: pure Python. `models` (known product ids, the short id), `reading` (`Controller`, merging, states and
  limits), `controls` (settings, choice, turn).
- `application/`: `ports` (`ControllerSource`, `ReadFailed`, `Log`), `monitor` (one poller for all controls), `presenter`
  (view models).
- `adapters/`: `controllers/` (`windows` over `cfgmgr`, `macos`, `simulator`, `unsupported`), `render/` (Pillow; imports
  neither the domain nor the application), `streamdock/` (the runtime derived from the MiraboxSpace SDK, the action).
- `com.unotakashi.xbox-elite-controller.sdPlugin/`: the manifest, the property inspector, the icons exported from
  `design/final/`.

## Spec Kit

- New or changed behaviour starts with a new feature folder through `speckit-specify`, then `speckit-plan`,
  `speckit-tasks`, `speckit-analyze`, the work, `speckit-converge`. A defect or a code-only fix gets no new folder: update
  the affected documents of the existing one, then the code.
- A fresh clone has no `.specify/feature.json` (git-ignored). Before any Spec Kit command other than
  `speckit-constitution` and `speckit-specify`, write `{"feature_directory": "specs/001-controller-battery"}` to it.
- The constitution overrides other guidance; change it only through `speckit-constitution`.

## Rules

- **The controller is read-only** (constitution I). Only the operations in
  `specs/001-controller-battery/contracts/controller.md`; `tests/test_read_only.py` fails when the native functions differ
  from it. Never send anything to the controller: no vibration, light, profile, mapping, firmware or pairing; no HID, GATT
  or XInput handles; never stop the Xbox Accessories app, Steam or Windows services.
- **Tests and CI never read a real controller.** Use the fakes or the simulator (`ELITE_CONTROLLER_SIMULATOR=1`). Reading
  the user's own controller from a development machine: only with the user agreeing.
- **Nothing personal** (II). A Bluetooth address becomes `short_id` inside the reader and appears nowhere else. The short
  id is for the settings and the settings page only, never for logs or documents: someone who knows the maker's part of the
  address could find the rest by trying. Addresses in tests start with `0123456789`. No person's name, e-mail address, path
  from a developer's machine or list of installed software goes into the repository. Scan before every push (above); the
  owner's commit address is accepted as author and committer only.
- **Test-first** (III): tests before the code, branch coverage at least 90 %, ruff clean (line length 120). Never replace
  `time.sleep` itself (`tests/conftest.py` fails such a test): patch the module's own name.
- **Honest states** (V). Unknown is `--`, never 0 %. A level of a controller that is off is grey. The plugin never claims to
  know whether the controller is charging: it was investigated (research.md) and is not readable over Bluetooth.
- **Verified facts only.** Say where a statement was verified, or label it "upstream" or "CI only" (macOS).
- **Pictures.** Change drawing only in `adapters/render/pictures.py` and what is drawn only in the presenter; ASCII text
  only. Regenerate and commit `docs/images` (CI compares it on Linux).
- **MiraBox Stream Dock.** Do not copy into its plugins folder, quit it or restart it unless the user agrees.
- **Versions** agree in `pyproject.toml`, `manifest.json` and `src/elite_controller/_version.py`. Add a `CHANGELOG.md` entry
  for user-visible changes. Everything in the repository is in English.

## Gotchas

- WSL and containers see no Bluetooth devices; use the Windows Python to read the real controller.
- The battery property's key is undocumented by Microsoft; its value was compared with the GATT Battery Level.
- `DEVPKEY_Bluetooth_LastConnectedTime` holds the local wall clock, not UTC: do not "fix" the conversion in `windows.py`.
- An enumerator without devices returns an empty list, not an error: no Bluetooth LE devices means NOT FOUND.
- Quit Stream Dock before replacing the executable; it reads the manifest only at start-up.
- The packaged plugin has no console on Windows: `logs/plugin.log` next to the executable.
