# Implementation Plan: Xbox Elite Controller battery

**Branch**: `feat/initial` (feature folder `specs/001-controller-battery`) | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Note**: written by following the `speckit-plan` command, with the Stream Dock skill's additions.

## Summary

A read-only MiraBox Stream Dock plugin that shows the battery of an Xbox Elite controller connected over Bluetooth: the
percentage, a bar, and whether the controller is on, off, unknown or not found. One action, on knobs and keys. The
feasibility verdict is **go, without a charging display** ([research.md](./research.md)). On Windows the values come from
the properties Windows keeps for the Bluetooth device; nothing is sent to the controller. The pictures follow
[design.md](./design.md): layout C, the key face as shown, filled icons, themes mono (default), status and green.

## Technical Context

**Language/Version**: Python 3.12

**Primary Dependencies**: websocket-client (Stream Dock connection), Pillow (pictures); the standard library's `ctypes`
(Windows) and `subprocess` (macOS) for the readings; PyInstaller for the binaries. Development: pytest, pytest-cov, ruff,
websockets (the fake Stream Dock). uv with `uv.lock`.

**Storage**: action settings in Stream Dock. No files except the log.

**Testing**: pytest with branch coverage (fails under 90 %); a fake `cfgmgr32` and recorded-shape `system_profiler` answers
with invented values; an in-memory controller source and a fake clock; a simulator; a fake Stream Dock.

**Target Platform**: MiraBox Stream Dock 3.10.206 or later on Windows 11 (device: N4 Pro E); macOS 11 or later built and
smoke-tested by CI only.

**Project Type**: desktop plugin (a PyInstaller one-file executable started by Stream Dock).

**Performance Goals**: first picture with a reading within 2 s (SC-001); on / off shown within 5 s (SC-002).

**Constraints**: read operations of [contracts/controller.md](./contracts/controller.md) only; reads only while a control is
visible; pictures 144x144 and 176x112; the manifest is read only at start-up; ASCII text only.

**Scale/Scope**: 1 action; 1 to 4 placed controls; 1 or 2 controllers.

## Constitution Check

*GATE: checked after the design (2026-12-26): passes.*

| Principle | How the plan meets it |
|---|---|
| I. Read-only | The Windows adapter binds only the four `CM_Get_*` / `CM_Locate_*` functions of the contract, in one module; `tests/test_read_only.py` compares them with the contract and fails on any other native function. No Bluetooth, HID or GATT handle is opened. macOS runs one fixed `system_profiler` command. Tests use fakes; the simulator is chosen with `ELITE_CONTROLLER_SIMULATOR`. |
| II. Nothing personal | The adapter turns the device address into a one-way 8-digit id before anything leaves it; logs hold that id, the model, the percentage and the state. `scripts/scan_public.py` runs before every push and in the tests. |
| III. Test-first | `tasks.md` puts tests before code; coverage gate 90 % (branch). |
| IV. Clean Architecture | `src/elite_controller/{domain,application,adapters}` and `main.py`; `tests/test_architecture.py`; reads run on the monitor's thread. |
| V. Honest states | off, unknown, none and error have their own pictures; no charging mark (FR-010); macOS marked "CI only". |

## Project Structure

### Documentation (this feature)

```text
specs/001-controller-battery/
├── spec.md, research.md, design.md, design/, plan.md, data-model.md, quickstart.md, tasks.md
├── contracts/controller.md    # every operation used to read a controller
├── contracts/streamdock.md    # events, commands, manifest
└── checklists/requirements.md
```

### Source Code (repository root)

```text
main.py, main.spec                      entry point and PyInstaller build
src/elite_controller/
├── _version.py, main.py                version; composition root
├── domain/        models.py (known models), reading.py (controller, state rules), controls.py (settings, choice, turn)
├── application/   ports.py, monitor.py (one poller for all controls), presenter.py (view models)
└── adapters/
    ├── controllers/  windows.py (rules) over cfgmgr.py (ctypes), macos.py, simulator.py, unsupported.py
    ├── render/       pictures.py (Pillow, themes)
    └── streamdock/   runtime.py, actions.py
com.unotakashi.xbox-elite-controller.sdPlugin/   manifest.json, propertyInspector/, static/img/
design/, scripts/, tests/, docs/, .github/, .devcontainer/, .claude/skills/
```

**Structure Decision**: the layout of the sibling plugins (d-party Stats, Corsair Headset).

## Integration details

| Trigger | Operation | Cost |
|---|---|---|
| every 2 s while a control is visible | one pass over the Bluetooth LE device properties (Windows) | 3 to 8 ms measured, no traffic to the controller |
| every 30 s while a control is visible | one `system_profiler` run (macOS) | not measured |
| knob press, key press | the same read, at once | as above |
| knob turn | none; the choice changes and is saved | - |

One monitor reads for all controls. A failed read keeps the last reading and shows `error`; the next pass tries again.

## Decisions

| Decision | Reason | Alternatives |
|---|---|---|
| Windows properties through `cfgmgr32` | no package, 3 to 8 ms, no traffic to the controller | GATT Battery Level (opens the device), XInput and `Windows.Gaming.Input` (wrong values, see research) |
| Low at 20 % or less, very low at 10 % or less, fixed | one meaning everywhere; can become a setting later | a setting now |
| Known product ids only (`0B22`, `0B13`, `0B20`) | other Microsoft Bluetooth devices (mice, keyboards) must not appear | any Microsoft device |
| macOS through `system_profiler` | needs no permission or package; whether it lists this controller's battery is unverified, then the plugin shows `--` | GameController framework (needs a native bridge and a Mac to develop on); no macOS build |

## Design

[design.md](./design.md); theme names in code and in the property inspector: `mono`, `status`, `green`.

## Complexity Tracking

No constitution violations.
