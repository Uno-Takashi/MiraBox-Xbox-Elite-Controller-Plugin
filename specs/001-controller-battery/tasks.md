# Tasks: Xbox Elite Controller battery

**Input**: the documents in `specs/001-controller-battery/`

**Tests**: required (constitution III, FR-008): each phase lists its tests first; they fail before the code exists.

`[P]`: can run in parallel. `[US1]` the knob, `[US2]` the key.

## Phase 1: Setup - skill step 6

- [x] T001 Create `pyproject.toml` (version 0.1.0, coverage gate 90 % branch, ruff line length 120), `uv.lock`, `.python-version`
- [x] T002 [P] Create the package skeleton `src/elite_controller/`, `src/elite_controller/_version.py`, `main.py`, `tests/conftest.py`
- [x] T003 [P] Write `com.unotakashi.xbox-elite-controller.sdPlugin/manifest.json` per `contracts/streamdock.md` Manifest
- [x] T004 Copy the chosen icons into `design/final/`, export them with `svg-tools.mjs export`, run `check-plugin.mjs` until clean
- [x] T005 [P] Write `tests/test_versions.py` and `tests/test_architecture.py`
- [x] T006 [P] Write `scripts/scan_public.py` and `tests/test_public_repo.py` (e-mail addresses, home folders, Bluetooth addresses)
- [x] T007 [P] Add `.github/` (dependabot, issue and pull request templates) and `.devcontainer/`

## Phase 2: Foundation - skill steps 7, 8, 13

### Tests

- [x] T008 [P] `tests/domain/test_models.py`, `tests/domain/test_reading.py`: `data-model.md Controller.id`, `Controller.model`, `Controller.percent`, merging of two entries, every state of "States" at its limits
- [x] T009 [P] `tests/adapters/controllers/test_windows.py` on a fake `cfgmgr32`: list, connected, percentage, time, missing and wrong-typed properties, a mouse of the same maker ignored, a failed list
- [x] T010 [P] `tests/test_read_only.py`: the native functions bound equal the table in `contracts/controller.md`
- [x] T011 [P] `tests/adapters/controllers/test_macos.py`: connected, not connected, no battery field, broken JSON, a timeout
- [x] T012 [P] `tests/application/test_monitor.py`: one read for several controls, no reads without controls, read now, a failure keeps the last snapshot (`data-model.md Snapshot.failed`)
- [x] T013 [P] `tests/adapters/streamdock/test_runtime.py`: registration, dispatch, commands

### Implementation

- [x] T014 [P] `src/elite_controller/domain/models.py` and `domain/reading.py`
- [x] T015 `src/elite_controller/application/ports.py` and `application/monitor.py`
- [x] T016 [P] `src/elite_controller/adapters/controllers/cfgmgr.py` and `windows.py`
- [x] T017 [P] `src/elite_controller/adapters/controllers/macos.py`, `simulator.py`, `unsupported.py`
- [x] T018 `src/elite_controller/adapters/streamdock/runtime.py`
- [x] T019 The composition root `src/elite_controller/main.py`

## Phase 3: User Story 1 - the knob (P1) - skill steps 10 to 12

### Tests

- [x] T020 [P] [US1] `tests/domain/test_controls.py`: `data-model.md Settings.device`, `data-model.md Settings.theme`, `auto`, a chosen controller that is gone, turns stop at the ends
- [x] T021 [P] [US1] `tests/application/test_presenter.py`: a view model for every state, the `OFF` caption today, on another day and unknown, `data-model.md` View model dots
- [x] T022 [P] [US1] `tests/adapters/render/test_pictures.py`: 176x112 for every state and theme, 100 % fits
- [x] T023 [P] [US1] `tests/adapters/streamdock/test_actions.py`: appear, disappear, press, turn and save, settings, the inspector's list, no picture sent twice

### Implementation

- [x] T024 [US1] `src/elite_controller/domain/controls.py`
- [x] T025 [US1] `src/elite_controller/application/presenter.py`
- [x] T026 [US1] `src/elite_controller/adapters/render/pictures.py` (layout C, three themes)
- [x] T027 [US1] `src/elite_controller/adapters/streamdock/actions.py`
- [x] T028 [US1] The property inspector `propertyInspector/index.html`, `pi.js`, `pi.css`
- [x] T029 [US1] `tests/e2e/test_e2e.py`: `main.py` with a fake Stream Dock and the simulator; first reading within 2 s (SC-001)

## Phase 4: User Story 2 - the key (P2) - skill step 9

- [x] T030 [P] [US2] Extend the picture, action and end-to-end tests with the key: 144x144 in every state and theme, release reads again
- [x] T031 [US2] Draw the key face in `src/elite_controller/adapters/render/pictures.py` and handle keys in `src/elite_controller/adapters/streamdock/actions.py`

## Phase 5: Polish - skill steps 13 to 18

- [x] T032 `tests/e2e/scenario.json` and quickstart scenario 3
- [x] T033 [P] `main.spec`, `scripts/exe_smoke.py`, `scripts/package.py`, `scripts/licenses.py`, with tests
- [x] T034 [P] `.github/workflows/`: tests and lint on Linux, build and smoke test on Windows and macOS, release on a tag
- [x] T035 [P] `scripts/screenshots.py`, `README.md` (unofficial; no charging state, FR-010), `docs/development.md`, `docs/testing-macos.md`, `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, `THIRD_PARTY_NOTICES.md`
- [x] T036 [P] `.claude/skills/maintenance/SKILL.md` and `.claude/skills/release/SKILL.md`
- [x] T037 Build on Windows, install into Stream Dock and check quickstart scenario 5, steps 1 to 3, and Look with the user (SC-002, SC-003); record the results in `research.md`
- [x] T038 `speckit-converge`; bring the documents in line with the code
- [x] T039 Review recursively until no problem remains, scan, create the public GitHub repository, push, pull request, CI green, merge
- [x] T040 Final report to the user
- [ ] T041 With the user, in everyday use: quickstart scenario 5, steps 4, 5, 7 and 8 (SC-004, FR-005, the picture after a restart and with Bluetooth off); record the results in `research.md`

## Dependencies

- Phase 1, then 2, then 3, then 4, then 5. T004 waits for the icon colour. T037 and T041 need the user. A release is not part of
  these tasks: it is asked about separately.

## Requirement coverage

| Requirement | Tasks |
|---|---|
| FR-001, FR-002, FR-003 | T008, T009, T014, T016, T021, T025 |
| FR-004 | T010, T016 |
| FR-005 | T041 |
| FR-006 | T008, T020, T024, T027 |
| FR-007 | T020, T022, T026, T028 |
| FR-008 | T008 to T013, T020 to T023, T030 |
| FR-009, FR-010 | T035 |
| SC-001 | T029 |
| SC-002, SC-003 | T037 |
| SC-004 | T041 |
| SC-005 | the user's picks in `design.md`; T022, T030 |
