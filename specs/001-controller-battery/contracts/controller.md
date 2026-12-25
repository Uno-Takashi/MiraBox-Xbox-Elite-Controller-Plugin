# Contract: plugin -> controller state

Every operation used to learn a controller's state. All are reads of what the operating system already knows; nothing is
sent to a controller. Sources and measurements: [../research.md](../research.md).

## Windows: `cfgmgr32.dll`

| Function | Used for |
|---|---|
| `CM_Get_Device_ID_List_SizeW` | size of the list below |
| `CM_Get_Device_ID_ListW` | present device nodes of the enumerators `BTHLE` and `BTHLEDEVICE` (flags `0x101`: by enumerator, present only) |
| `CM_Locate_DevNodeW` | a node's handle |
| `CM_Get_DevNode_PropertyW` | the properties below |

| Property | Type | Meaning | Verified |
|---|---|---|---|
| `{104EA319-6EE2-4701-BD47-8DDBF425BBE5} 2` | byte | battery percentage | Elite Series 2, firmware 5.13.3146.0, 2026-12-25; undocumented key |
| `{83DA6326-97A6-4088-9453-A1923F573B29} 15` | boolean | connected | same |
| `{2BD67D8B-8BEB-48D5-87E0-6CDA3428040A} 11` | file time | last connection or disconnection, as the local wall clock (not UTC) | same |

The product id comes from the instance ids of the node's children (`VID&02045E_PID&....`), matched by the address both
contain. Known ids: `0B22` Elite Series 2 (verified); `0B13` Xbox Series X|S and updated models, `0B20` Xbox One S (upstream:
xpadneo and Linux kernel lists).

## macOS: one command

`/usr/sbin/system_profiler SPBluetoothDataType -json`, with a 10 s limit. Expected fields (unverified on a Mac with this
controller): `device_connected` / `device_not_connected` lists, `device_vendorID`, `device_productID`, `device_address`,
`device_batteryLevelMain`. A missing battery field is shown as unknown.

## Errors

| Condition | What the plugin does |
|---|---|
| a property is absent or has another type | that value is unknown; an unknown connection is shown as `error`, never as off |
| the device list cannot be read, or the command fails | the read failed: state `error`, tried again at the next pass |
| another operating system | state `none`, one line in the log |

## Never used

XInput, HID and GATT handles, the vendor service `00000001-5f60-...`, `CM_Set_*`, `CM_Enable_*`, `CM_Disable_*`,
`CM_Uninstall_*`, vibration, pairing functions.
