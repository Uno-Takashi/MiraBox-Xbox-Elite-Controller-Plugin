# Xbox Elite Controller for MiraBox Stream Dock

An unofficial plugin for MiraBox Stream Dock, not affiliated with or endorsed by Microsoft or MiraBox. It shows the
battery of an Xbox Elite Wireless Controller Series 2 connected over Bluetooth, on the N4 Pro's control bar and on keys:
the percentage, a bar, and whether the controller is on or off. It only reads what the operating system already knows; it
sends nothing to the controller.

![The knob's picture at 93 %, 15 % and 4 % in the themes White, Colour when low and Green](docs/images/knob-themes.png)

The readings in these pictures are invented (`scripts/screenshots.py` draws them with the plugin's own renderer).

## The action: Controller battery

It works on a knob, whose segment of the control bar (176x112) shows it, and on a key (144x144).

| Input | Does |
|---|---|
| press a knob, or press a key (on release) | reads the battery again now |
| turn a knob | shows the next or previous controller when several are paired, and stops at both ends; the choice is saved |

On Windows the plugin reads every 2 seconds while a control is visible, on macOS every 30 seconds.

| Shows | Means |
|---|---|
| `93%`, ON | connected, with the level the operating system reports |
| LOW, VERY LOW | connected, at 20 % or less, at 10 % or less |
| grey, OFF 13:07 | not connected over Bluetooth since 13:07 (or since a date: OFF 12-24), with the last known level; macOS gives no time, and possibly no level |
| `--`, ON | connected, but no level has been reported |
| NOT FOUND | no known controller is paired, or the one chosen in the settings is gone |
| grey, READ ERR | the last read failed, or Windows does not say whether the controller is connected; the last known level stays and the plugin keeps trying |
| dots at the top right (knob) | several controllers are paired; the bright dot is the one shown |

![Off, level unknown, two controllers, not found, read error and loading on a knob](docs/images/knob-states.png)

![The key's picture in the three themes](docs/images/key-themes.png)

### Settings

| Setting | Values | Default |
|---|---|---|
| Controller | Automatic (the connected one, the first of several, else the one connected last; macOS does not say which that was), or one of the paired controllers | Automatic |
| Look | White, Colour when the battery is low (amber, red), Green (green, then amber and red) | White |

### What it cannot show

- **Whether the controller is charging.** The controller does not report it over Bluetooth, so the plugin does not guess;
  a level that rises is the only sign. How this was tested:
  [research.md](specs/001-controller-battery/research.md).
- **A controller connected by USB cable or by the Xbox Wireless Adapter.** Only the Bluetooth connection is read, so such a
  controller shows as OFF.

## Requirements

- MiraBox Stream Dock 3.10.206 or later on Windows 11, or on macOS 11 or later with Apple silicon (the macOS build is not
  tested on a Mac: see [What was tested](#what-was-tested)).
- A Stream Dock device; the control bar needs a device with knobs, such as the N4 Pro.
- An Xbox Elite Wireless Controller Series 2 paired over Bluetooth. Xbox Series X|S and Xbox One S controllers with the
  Bluetooth LE firmware are recognised by their product ids but were not tried.

## Install

1. Download `com.unotakashi.xbox-elite-controller.sdPlugin.zip` and `SHA256SUMS.txt` from the
   [latest release](https://github.com/Uno-Takashi/MiraBox-Xbox-Elite-Controller-Plugin/releases/latest) and check the zip
   against `SHA256SUMS.txt`. While there is no release, or to try unreleased changes, take the zip from the
   `release-files` artifact of a CI run, or build it yourself ([docs/development.md](docs/development.md), "Building").
2. **Quit MiraBox Stream Dock completely** (right-click its tray icon, Quit): it keeps running in the background
   otherwise.
3. Unzip into the plugins folder, so that `com.unotakashi.xbox-elite-controller.sdPlugin` is a folder there:
   - Windows: `%APPDATA%\HotSpot\StreamDock\plugins\`
   - macOS: `~/Library/Application Support/HotSpot/StreamDock/plugins/`. The binary is not signed by Apple; clear the
     download's quarantine flag once:
     `xattr -dr com.apple.quarantine ~/Library/Application\ Support/HotSpot/StreamDock/plugins/com.unotakashi.xbox-elite-controller.sdPlugin`
4. Start Stream Dock and drag **Controller battery** from the **Xbox Elite Controller** category onto a knob or a key.

**Update**: quit Stream Dock completely, replace the `com.unotakashi.xbox-elite-controller.sdPlugin` folder, start Stream
Dock. **Uninstall**: quit Stream Dock completely, delete that folder, start Stream Dock.

## Privacy and safety

- **Read-only.** On Windows it asks the operating system for the properties it keeps for paired Bluetooth devices (four
  read functions of `cfgmgr32.dll`); on macOS it runs `system_profiler SPBluetoothDataType -json`. It opens no connection to
  the controller and never vibrates, lights, configures, pairs or wakes it. Every operation is listed in
  [contracts/controller.md](specs/001-controller-battery/contracts/controller.md).
- **No network.** It connects only to Stream Dock on this computer. No telemetry.
- **No address stored.** Logs hold the model, the percentage and the state. A chosen controller is remembered in Stream
  Dock's settings by a short hash of its Bluetooth address, never the address itself.

## Troubleshooting

The log is `logs/plugin.log` next to the executable, in the plugin folder. It records the start and stop, changes of the
readings and failed reads.

| Problem | Fix |
|---|---|
| The action does not appear | Check that `com.unotakashi.xbox-elite-controller.sdPlugin` is a folder directly in the plugins folder, then quit Stream Dock completely and start it again: it reads new plugins only at start-up. |
| NOT FOUND | Check that Bluetooth is on, and pair the controller. If you chose a controller in the settings and paired it again, choose Automatic. If it is paired and still not found, open an issue with its model. |
| OFF while you play | The controller is connected by cable or by the Xbox Wireless Adapter; the plugin reads Bluetooth only. |
| `--` with ON | The operating system has no level yet; it usually appears soon after connecting. On macOS it may never appear (untested). |
| macOS: the plugin does not start | Clear the quarantine flag (Install, step 3). |

To report a problem, open an issue with the end of `plugin.log` ([CONTRIBUTING.md](CONTRIBUTING.md)).

## What was tested

- **Reading on Windows 11**: an Elite Series 2 (product id `0B22`) over Bluetooth; the level equals the controller's own
  Battery Level, and switching it off was seen within a second (2026-12-25, [research.md](specs/001-controller-battery/research.md)).
- **On the device**: Stream Dock 3.10.206 on Windows 11 with an N4 Pro E, the action on a knob: off, on and off again
  shown within 5 seconds, the percentage equal to Windows' Bluetooth settings, and the looks (2026-12-26).
- **macOS**: built and smoke-tested by CI on simulated controllers, not run on a Mac. Whether macOS reports this
  controller's battery is unknown. Steps to try it: [docs/testing-macos.md](docs/testing-macos.md).
- **Not tried**: a game in the foreground, an idle controller going to sleep while the plugin runs, a key instead of a
  knob on the device, other Xbox controllers, two controllers at once, the tap on the control bar and waking from sleep
  (upstream Stream Dock events).

## Development

[docs/development.md](docs/development.md) (set-up, tests, the simulator, building, releasing) and
[AGENTS.md](AGENTS.md) (for coding agents). How it was specified, researched and designed (GitHub Spec Kit):
[specs/001-controller-battery/](specs/001-controller-battery/) and the [constitution](.specify/memory/constitution.md).

## License

[MIT](LICENSE). Parts of the plugin runtime are derived from the MiraboxSpace StreamDock-Plugin-SDK (MIT); that notice and
the list of the software bundled in the binaries are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Not affiliated with or endorsed by Microsoft or MiraBox. "Xbox" is a trademark of Microsoft; "MiraBox" and "Stream Dock"
are names of MiraBox. They are used only to say what the plugin works with.
