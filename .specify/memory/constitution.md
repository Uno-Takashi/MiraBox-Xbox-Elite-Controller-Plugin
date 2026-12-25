<!--
Sync Impact Report
Version change: template -> 1.0.0
Added principles: I Real controllers are read-only; II Nothing personal is published; III Test-first against fakes;
IV Clean Architecture; V Verified facts, honest states
Added sections: Product Constraints; Development Workflow
Removed sections: none
Follow-ups: none
-->
# Xbox Elite Controller Plugin Constitution

## Core Principles

### I. Real controllers are read-only (NON-NEGOTIABLE)

- The plugin only displays state. It MUST NOT send anything to a controller: no vibration, no LED change, no
  profile, mapping or firmware change, no raw HID output or feature report, no write to a Bluetooth characteristic.
- It MUST NOT pair, unpair, connect, disconnect, power off or keep awake a controller, and MUST NOT stop or change
  another application (Xbox Accessories, Steam) or a Windows service, driver or setting.
- The plugin uses only the read operations listed in `specs/*/contracts/controller.md`. A new operation amends the
  contract first, and this principle first if it is not a read.
- Tests, CI and development runs MUST NOT open a real controller: they use fakes and a simulator. Reads of the
  user's real controller during development happen only with the user's consent, and are recorded in `research.md`.

Rationale: a display has no reason to change anything, and a controller in use must never be disturbed.

### II. Nothing personal is published

- A Bluetooth address, serial number, device instance path or container id identifies one person's controller. They
  MUST NOT appear in the repository, logs, images or Stream Dock settings; a control that must remember one controller
  stores a one-way short id.
- The public repository MUST NOT contain a person's e-mail address or a path from a developer's machine in its files.
  Every push is preceded by a scan. The plugin needs no network, account or credentials.

### III. Test-first against fakes

- Tests are written before the code they cover and fail first: domain and application tests, adapter tests against
  fakes of the operating system calls, and an end-to-end test that starts the plugin with a fake Stream Dock and the
  simulator.
- The suite passes with no controller, no network and no Stream Dock. Branch coverage stays at or above 90 %;
  `ruff check` and `ruff format --check` pass.

### IV. Clean Architecture

- `domain <- application <- adapters <- composition root`. The domain is pure Python (no I/O, threads or clocks);
  application code reaches time and the controller only through ports. The renderer takes plain view models. A test
  fails when an inner layer imports an outer one.
- Reads of the controller's state run off the WebSocket thread.

### V. Verified facts, honest states

- Every statement about Stream Dock or a controller is verified (device, firmware, OS and date) or labelled
  "upstream" with its source, "CI only" or "unverified".
- The display MUST NOT present a guess as a reading: an old value is shown as old, an unknown value as unknown.

## Product Constraints

- Unofficial: the README's first paragraph says the plugin is not affiliated with or endorsed by Microsoft or MiraBox;
  Xbox, Elite and Stream Dock are named only to say what it works with, and no Microsoft or Xbox logo is used.
- The user makes every user-facing choice: the spec, go / no-go, icons, colours, control-bar layout and releases. The
  default theme is mono (white on black).
- Action UUIDs never change after a release. Versions agree in `pyproject.toml`, `manifest.json` and the version module.
- Stack: Python 3.12, uv, websocket-client, Pillow, PyInstaller built per OS in CI; licence MIT.
- Supported: MiraBox Stream Dock 3.10.206 or later on Windows 11 (verified device: N4 Pro E). A platform not tried on
  hardware ships with `docs/testing-<platform>.md`, or is stated as unsupported with the reason.

## Development Workflow

- Spec Kit flow per feature: specify, clarify, feasibility (approved by the user before design or code), design, plan,
  tasks, analyze, implement, converge.
- English for code, comments, documents, UI strings and commit messages; Conventional Commits.
- Installing anything outside the project, tagging and publishing a release happen only with the user's consent.
- CI runs tests, lint and the per-OS builds on every pull request; GitHub Actions are pinned to commit SHAs.

## Governance

This constitution overrides other practices in this repository. Amendments go through `speckit-constitution` with a
version bump (MAJOR for removing or redefining a principle, MINOR for a new one, PATCH for wording) and a note in the
pull request. Every plan re-checks these principles; reviews check the read-only rule and the public-repository scan.

**Version**: 1.0.0 | **Ratified**: 2026-12-25 | **Last Amended**: 2026-12-25
