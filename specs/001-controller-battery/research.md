# Research: Xbox Elite Controller battery

## Feasibility verdict

- **Decision**: go, without a charging display (the user, 2026-12-25).
- **Rationale**: the percentage and the connection state can be read on Windows with documented property functions,
  without talking to the controller.
- Limits: no charging state and no profile number were found; the percentage can stay at 100 % after charging.

## Summary

- Interface: device properties of the Bluetooth LE device node, read with the Configuration Manager functions
  (`CM_Get_Device_ID_List`, `CM_Get_DevNode_Property`). The functions are documented; the battery property key is not.
- Authentication, network, elevation: none.
- Operating systems: Windows 11 (read on the real controller); macOS not examined on a device.
- Spec Kit: 1.5.1 via `specify init`.

## Findings (Windows 11, Elite Series 2 `045E:0B22`, firmware 5.13.3146.0, Bluetooth LE, 2026-12-25)

| Question | Answer |
|---|---|
| Battery percentage | `{104EA319-6EE2-4701-BD47-8DDBF425BBE5} 2` (byte, percent). Equal to the controller's own Battery Level characteristic (`180F` / `2A19`) each time both were read: 93 and 100 |
| When the level was reported | `{104EA319-...} 7` (file time). It moved when the level changed, not at each connection |
| Connected or not | `{83DA6326-97A6-4088-9453-A1923F573B29} 15` (boolean). A power-off was seen within 1 s |
| Last connection change | `DEVPKEY_Bluetooth_LastConnectedTime`: updated at connection and at disconnection. It holds the local wall clock, not UTC as file times usually do: every change recorded on 2026-12-25 matched the PC's local clock (UTC+9), at connections and at disconnections |
| Level while off | the last level stays readable, so it must be shown as old |
| Charging | the Battery Service holds only `2A19`; `{104EA319-...} 3` stayed false and `Windows.Gaming.Input` stayed "Discharging" after the user reported starting to charge |
| Level around charging | 93 -> 100 % at 12:38:24, about when the user reported starting to charge; still 100 % after the reported unplugging, a power-off and a reconnection |
| `XInputGetBatteryInformation` | not usable: type 0 (disconnected), level 0 while connected |
| `Windows.Gaming.Input` battery report | not usable: 100 of 1000 (10 %) at a real 93 % and at 100 % |
| Active profile | not in the input fields Windows exposes: six axis / hat values and 16 buttons |
| Cost | one pass over all properties took 3 to 8 ms and sent nothing to the controller |

## Undocumented vendor service (not used)

Service `00000001-5f60-4c4f-9c83-a7953298d40d` has four readable values. They were read during the check only. In one
idle recording, a counter rose about once a minute. One value contains the paired computer's Bluetooth address, and one is writable and
looks like the profile configuration (unverified). The plugin does not use this service.

### Charging test (2026-12-25, read every 5 s, the user connected and removed a charger)

Value `0002` (654 bytes) reads as 109 records of a 16-bit number and a 32-bit value, refreshed about once a minute.

| Charger (time given by the user) | Records that changed near it |
|---|---|
| connected 22:55 (*) | 16, 97, 101 at 22:55:56 |
| removed 23:04 (*) | 64, 74, 219, 222, 223 at 23:04:58 |
| connected 23:20 | 16, 97, 101 at 23:20:20, together with many others: the controller had just reconnected |
| removed 23:22 | 64, 74, 218, 219, 222, 223 and others at 23:22:48 |
| connected 23:33 | 16, 97, 101 at 23:33:46 |
| removed 23:36 | none of the removal records by 23:38:31, when the recording was read for the last time |

(*) These two times were offered to the user as a choice after the recording was read, so they are weaker evidence.

- Records 16, 97 and 101 rose at each of three connections and at no other time in these recordings: they look like
  counters of charger connections. The removal records changed at two of three removals.
- They count events. No value read here changed while charging and went back afterwards, so the plugin could not know
  the state at start-up, and a missed removal would leave a charging mark on. **Not used.**
- Record 5 was first taken for charging minutes. It changes every ten minutes after a connection, so it is not.
- Battery Level, the PnP properties, XInput and `Windows.Gaming.Input` showed no charging state. In the second test the
  last one stayed "Discharging" through both connections.

## Device check (2026-12-26, Stream Dock 3.10.206, N4 Pro E, Windows 11)

The user placed the action on a knob, and confirmed quickstart scenario 5 as follows; the times are from `plugin.log`.

| Check | Result |
|---|---|
| Placed with the controller off | read as off, 100 %, at 04:40:47; the grey OFF picture |
| Switched on | shown as on, 100 %, at 04:40:55, within 5 s for the user (SC-002) |
| Switched off | Windows recorded the change at 04:41:17.8, the plugin read it at 04:41:19.3: 1.5 s (SC-002) |
| Percentage | equal to Windows' Bluetooth settings (SC-003) |
| Look | changing it changes the colours |

The controller was on for about 25 seconds, and the PC was not restarted, so this check says nothing about a game in the
foreground (FR-005), an idle controller going to sleep (SC-004) or the picture after a restart.

An enumerator that does not exist gives success and an empty list, not an error (asked with an invented name, 2026-12-26),
so a PC that never had a Bluetooth LE device shows NOT FOUND.

## Sources

| Source | Kind | Covers | Checked |
|---|---|---|---|
| [HyperNylium/Get-Bluetooth-Battery-Persentage](https://github.com/HyperNylium/Get-Bluetooth-Battery-Persentage) | open source | the battery property key (search summary only) | 2026-12-25 |
| [XBatteryStatus issue 22](https://github.com/tommaier123/XBatteryStatus/issues/22) | user report | an Elite Series 2 at 100 % after six hours (search summary only) | 2026-12-25 |
| [xpadneo](https://atar-axis.github.io/xpadneo) | open source | product id `0B22` for the Elite Series 2 on BLE firmware (search summary only) | 2026-12-25 |

## Not verified

- Whether the controller went to sleep by itself at 13:07:32 (18 minutes after connecting, while it was being read every
  10 s) or was switched off.
- How fast the level falls in use, and when it leaves 100 % after charging.
- With the plugin running: a game in the foreground (FR-005), an idle controller going to sleep by itself (SC-004), and the
  picture after restarting the PC with the controller off. The plugin sends nothing to the controller, so no effect on
  its sleep is expected.
- What is shown while Bluetooth is switched off on the PC. Only present device nodes are listed: if Windows removes them
  with the radio, the control shows NOT FOUND instead of OFF.
- Several controllers, a cable to the PC, the Xbox wireless adapter, macOS.

## Risks and safety rules

- The property keys are undocumented and could change with a Windows update: an absent value is shown as unknown.
- Only reads; nothing is sent to the controller.
