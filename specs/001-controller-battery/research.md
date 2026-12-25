# Research: Xbox Elite Controller battery

## Feasibility verdict

- **Decision**: proposed "go with limits"; waiting for the user.
- **Rationale**: the percentage and the connection state can be read on Windows with documented property functions,
  without talking to the controller.
- Limits: no charging flag and no profile number were found in the standard interfaces; the percentage can stay at
  100 % after charging.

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
| Last connection change | `DEVPKEY_Bluetooth_LastConnectedTime`: updated at connection and at disconnection |
| Level while off | the last level stays readable, so it must be shown as old |
| Charging | the Battery Service holds only `2A19`; `{104EA319-...} 3` stayed false and `Windows.Gaming.Input` stayed "Discharging" after the user reported starting to charge |
| Level around charging | 93 -> 100 % at 12:38:24, about when the user reported starting to charge; still 100 % after the reported unplugging, a power-off and a reconnection |
| `XInputGetBatteryInformation` | not usable: type 0 (disconnected), level 0 while connected |
| `Windows.Gaming.Input` battery report | not usable: 100 of 1000 (10 %) at a real 93 % and at 100 % |
| Active profile | not in the input fields Windows exposes: six axis / hat values and 16 buttons |
| Cost | one pass over all properties took 3 to 8 ms and sent nothing to the controller |

## Undocumented vendor service (not used)

Service `00000001-5f60-4c4f-9c83-a7953298d40d` has four readable values. They were read during the check only. In one
idle recording, a counter rose about once a minute; no value could be tied to charging, because the times of the
charger changes were not known. One value contains the paired computer's Bluetooth address, and one is writable and
looks like the profile configuration (unverified). The plugin does not use this service.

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
- Several controllers, a cable to the PC, the Xbox wireless adapter, a game in the foreground, macOS.

## Risks and safety rules

- The property keys are undocumented and could change with a Windows update: an absent value is shown as unknown.
- Only reads; nothing is sent to the controller.
