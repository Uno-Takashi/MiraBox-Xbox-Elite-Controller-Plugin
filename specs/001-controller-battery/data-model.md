# Data model: Xbox Elite Controller battery

Names here are the names in the code, the property inspector and `design/states.json`.

## Control

One placed key or knob, identified by Stream Dock's `context`.

| Field | Type | Source |
|---|---|---|
| context | string | `willAppear` |
| controller | `Keypad` / `Knob` | `willAppear` `payload.controller`: 144x144 or 176x112 |
| settings | Settings | `willAppear`, `didReceiveSettings` |

## Settings

| Key | Type | Allowed | Default | Property inspector |
|---|---|---|---|---|
| device | string | `auto` or a short id (8 hexadecimal digits) | `auto` | select, filled by the plugin |
| theme | string | `mono` / `status` / `green` | `mono` | select |

Invalid values fall back to the default. `auto` follows the first connected controller, else the one connected last. A
chosen controller that is no longer paired shows `none`; it is not replaced by another.

## Controller (one per paired controller)

| Field | Type | Notes |
|---|---|---|
| id | string | the first 8 hexadecimal digits of a SHA-256 of the address; the address never leaves the adapter. For settings only, never logged: with the maker's part of the address known, the rest can be found by trying |
| model | string | from the product id: `0B22` "ELITE 2", `0B13` "XBOX", `0B20` "XBOX ONE" |
| connected | bool / None | None: the operating system does not say |
| percent | int 0 to 100 / None | None: never reported, or outside the range |
| last_change | local time / None | the last connection or disconnection, as the clock showed then |

Two present entries with one id count as one: the connected one wins.

## Snapshot (application)

| Field | Type | Notes |
|---|---|---|
| controllers | tuple of Controller | sorted by model, then id |
| failed | bool | the last read failed; `controllers` are then those of the last good read |

## States

Checked in this order; the first that holds is shown.

| State | When | Caption | Percentage | Bar |
|---|---|---|---|---|
| error | the last read failed, or `connected` is None (checked after `none`) | `READ ERR` | last, dimmed (`--` if none) | dimmed |
| none | no controller, or the chosen one is not paired | `NOT FOUND` | `--` | empty |
| off | not connected | `OFF 13:07` (today), `OFF 12-25` (month-day, another day), `OFF` (time unknown) | last, dimmed | dimmed |
| unknown | connected, percent None | `ON` | `--` | empty |
| critical | percent <= 10 | `VERY LOW` | shown | red (status, green) |
| low | percent <= 20 | `LOW` | shown | amber (status, green) |
| normal | otherwise | `ON` | shown | white; green in the green theme |

Before the first read ends, a control shows `--` with no caption (`loading`).

## View model

| Field | Type | Notes |
|---|---|---|
| kind | `knob` / `key` | from the placement |
| label | string | the model, or `GAMEPAD` when there is no controller |
| state | a state above or `loading` | |
| percent | int / None | |
| caption | string | ASCII |
| dots | (count, index) / None | knobs only, when 2 to 6 controllers are paired |
| theme | string | |

## Turn

A turn steps through the paired controllers in the snapshot's order, one per tick, and stops at the ends. The new choice
is drawn at once and saved in `device`; a turn against an end changes nothing, so `auto` stays. With fewer than two controllers a turn does nothing.
