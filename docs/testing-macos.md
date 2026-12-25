# Testing on macOS

Xbox Elite Controller has not been tried on macOS yet: the macOS binary is built and smoke-tested by CI only, on
simulated controllers and with a fake Stream Dock. These steps check it on a real Mac with MiraBox Stream Dock. They take
about 15 minutes. The plugin only reads what macOS says about the controller (`system_profiler`), sends nothing to it, and
nothing is installed outside Stream Dock's plugins folder.

The main question is whether macOS reports this controller's battery at all. If it does not, the display shows `--` with
ON; that is an answer worth sending back.

## What you need

- A Mac with Apple silicon (the build is arm64 only), macOS 11 or later.
- MiraBox Stream Dock 3.10.206 or later and a Stream Dock device with keys; an N4 Pro (or another device with knobs
  and a control bar) for the knob steps.
- An Xbox Elite Wireless Controller Series 2 (or an Xbox Series X|S or Xbox One S controller) paired with the Mac over
  Bluetooth.
- The plugin zip `com.unotakashi.xbox-elite-controller.sdPlugin.zip`, from the
  [latest release](https://github.com/Uno-Takashi/MiraBox-Xbox-Elite-Controller-Plugin/releases/latest) (or, for unreleased
  changes, from the `release-files` artifact of a CI run).

## Install

1. Quit MiraBox Stream Dock completely (its menu bar icon, Quit).
2. Unzip into `~/Library/Application Support/HotSpot/StreamDock/plugins/`, so that
   `com.unotakashi.xbox-elite-controller.sdPlugin` is a folder there.
3. Clear the download's quarantine flag, or macOS will refuse to start the binary (it is not signed by Apple):
   `xattr -dr com.apple.quarantine ~/Library/Application\ Support/HotSpot/StreamDock/plugins/com.unotakashi.xbox-elite-controller.sdPlugin`
4. Start Stream Dock.

## Steps and expected results

What macOS itself reports, to compare with (the plugin reads the same; the answer holds the controller's Bluetooth
address: do not post it as it is):

```bash
system_profiler SPBluetoothDataType
```

The steps follow the acceptance scenarios of [specs/001-controller-battery/spec.md](../specs/001-controller-battery/spec.md).
The plugin reads every 30 seconds on macOS, and at once on a press.

| # | Do | Expected |
|---|---|---|
| 1 | Open Stream Dock's action list | an **Xbox Elite Controller** category with one action, Controller battery, with its icon; no Terminal window opened when Stream Dock started |
| 2 | Connect the controller, drag the action onto a knob | within a few seconds the control bar shows ELITE 2 (XBOX or XBOX ONE for the others), ON, and the percentage macOS reports, or `--` if macOS reports none |
| 3 | Drag the action onto a key | the same reading on the key |
| 4 | Switch the controller off (hold the Xbox button), wait 30 seconds or press the knob | the picture is grey and says OFF, without a time on macOS, and with `--` if macOS lists no level for a controller that is off |
| 5 | Switch the controller on, press the knob | ON and the percentage again |
| 6 | Turn the knob | with one controller nothing changes; with several, the next one is shown, with a dot for each at the top right |
| 7 | Open the settings of the knob | Controller lists the paired controllers with (on) or (off); Look offers White, Colour when the battery is low and Green |
| 8 | Set Look to "Green" | the bar and ON turn green (above 20 %) |
| 9 | Quit Stream Dock completely and start it again | the control comes back with the same settings |
| 10 | Leave the controller idle | it still switches itself off after its usual time |
| 11 | Optional: remove the pairing in System Settings, then pair again | NOT FOUND while it is not paired |

## If something goes wrong

- The plugin's log:
  `~/Library/Application Support/HotSpot/StreamDock/plugins/com.unotakashi.xbox-elite-controller.sdPlugin/logs/plugin.log`
- Stream Dock's own logs: look under `~/Library/Application Support/HotSpot/StreamDock/` (the exact folder is not
  verified on macOS).
- The actions do not appear, or the controls stay empty: check that step 3 of Install was done, then quit and start
  Stream Dock again.
- NOT FOUND although the controller is connected, or `--` although System Settings shows a level: report the lines of
  `system_profiler SPBluetoothDataType` about the controller, with the address and serial number removed.

## What to send back

Open an issue (the "Bug report or platform report" form) with:

- the Mac model, macOS version, Stream Dock version and device;
- for each step above: OK or not OK, and what you saw (a photo of the device helps);
- whether a Terminal window opened at any point;
- the end of `plugin.log` (it holds the model, the percentage and the state).

## Uninstall

Quit Stream Dock completely, delete the `com.unotakashi.xbox-elite-controller.sdPlugin` folder, start Stream Dock.
