# Feature Specification: Xbox Elite Controller battery

**Feature Branch**: `feat/initial` (feature folder `specs/001-controller-battery`)

**Created**: 2026-12-25

**Status**: Draft (waiting for the user's confirmation)

**Input**: User description: "Show the charging status and so on of my Xbox Elite controller, connected over Bluetooth,
on the Stream Dock control bar, the same way as the other plugins."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The controller's battery on the control bar (Priority: P1)

The user glances at the control bar and sees how much battery the controller has and whether it is connected.

- **Shows (knob, 176x112)**: the controller's name, a battery gauge, the percentage and the connection state.
- **Press**: reads the state again at once.
- **Turn**: steps through the paired controllers when there are several; nothing changes with one.

**Why this priority**: it is the user's request.

**Independent Test**: start the plugin with a fake Stream Dock and the simulated controller, place a knob, step the
simulator through its states and check each picture.

**Acceptance Scenarios**:

1. **Given** a connected controller at 93 %, **When** the knob appears, **Then** it shows 93 % and "connected".
2. **Given** the level changes to 92 %, **When** the operating system reports it, **Then** the knob shows 92 %.
3. **Given** a connected controller, **When** it switches off or goes to sleep, **Then** the knob shows it as off with
   the last known percentage dimmed, never as a current reading.
4. **Given** no level has ever been reported, **When** the knob appears, **Then** it shows `--`, not 0 %.
5. **Given** the level is at or below the low limit, **Then** the gauge shows the low state.

---

### User Story 2 - Charging (Priority: P2)

The user sees whether the controller is charging while it stays on Bluetooth.

**Why this priority**: the user named it, but it depends on what the controller reports.

**Independent Test**: the simulator starts and stops charging; check the picture for each.

**Acceptance Scenarios**:

1. **Given** a connected controller, **When** it is put on its charger, **Then** [NEEDS CLARIFICATION: the controller
   reports no charging flag over Bluetooth; what the display may say depends on the device check in research.md].

---

### User Story 3 - The same on a key (Priority: P3)

The user places the same display on a key (144x144); releasing the key reads the state again.

**Why this priority**: the sibling plugins offer both, and it reuses the same reading.

**Independent Test**: as story 1, with a key.

**Acceptance Scenarios**:

1. **Given** a connected controller at 93 %, **When** the key appears, **Then** it shows 93 % and "connected".

### Edge Cases

- No controller paired: a "no controller" picture, not an error.
- Bluetooth switched off: the controller is shown as off.
- The same controller paired twice in the past: only the present pairing is shown.
- Several controllers: each control follows the first connected one, or the one chosen for it.
- Several controls showing one controller: its state is read once for all of them.
- The controller connected by cable or by the Xbox wireless adapter: [to be stated after the feasibility check].
- A failed read: the last value stays, marked old; the plugin keeps trying.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The plugin MUST show the controller's battery percentage as the operating system reports it.
- **FR-002**: It MUST show whether the controller is connected, and MUST show the last level of a controller that is off
  in a way that cannot be mistaken for a current one.
- **FR-003**: It MUST show unknown values as `--`.
- **FR-004**: It MUST only read; it MUST NOT send anything to the controller, wake it or keep it awake.
- **FR-005**: It MUST work while a game has the focus and while other applications use the controller.
- **FR-006**: The knob MUST offer a choice of controller when several are paired; the choice MUST survive restarts
  without storing the controller's address.
- **FR-007**: Mono MUST be the default theme, with a colour theme as a setting.
- **FR-008**: Tests MUST NOT touch a real controller and MUST be written before the code.
- **FR-009**: The README MUST say the plugin is unofficial.

### Key Entities

- **Controller**: a paired game controller; model, short id, connected or not.
- **Reading**: percentage or unknown, and when it was reported.
- **Control**: one placed key or knob, with its chosen controller and theme.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A connected controller's level appears within 2 seconds after the control is placed.
- **SC-002**: Switching the controller on or off shows on the control within 5 seconds of the operating system knowing.
- **SC-003**: The percentage equals the one in the operating system's Bluetooth settings.
- **SC-004**: With the plugin running, an idle controller still goes to sleep by itself.
- **SC-005**: Every state has a picture the user approved.

## Assumptions

- The user's controller is an Xbox Elite Wireless Controller Series 2 on Bluetooth, with Windows 11, an N4 Pro E and
  Stream Dock 3.10.206 or later.
- Keys act on release, knobs on release of a press and on each turn step.

### Out of Scope

- Anything that changes the controller: vibration, light, profiles, button mapping, firmware, pairing, power.
- The battery of other Bluetooth devices.
