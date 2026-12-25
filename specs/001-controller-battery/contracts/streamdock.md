# Contract: Stream Dock <-> Xbox Elite Controller plugin

Plugin id `com.unotakashi.xbox-elite-controller`; MiraBox Stream Dock 3.10.206 or later. The plugin connects to
`ws://127.0.0.1:<port>` and registers with the event and UUID it was started with. The protocol itself is described in the
Stream Dock skill's `references/protocol.md`.

## Events handled

| Event | Fields used | What the plugin does |
|---|---|---|
| willAppear | context, payload.controller, payload.settings | create the control, clear the title, draw, start reading |
| willDisappear, deleteAction | context | drop the control; reading stops when none is left |
| didReceiveSettings | payload.settings | validate, redraw |
| keyUp (keys), dialUp (knobs), touchTap (upstream) | - | read again now |
| dialRotate (knobs) | payload.ticks | choose the next or previous controller, save, redraw |
| sendToPlugin | payload.request | answer the property inspector |
| systemDidWakeUp (upstream) | - | read again now |

`keyDown` and `dialDown` are ignored.

## Commands sent

| Command | When | Payload |
|---|---|---|
| setImage | the picture changed; never the same one twice in a row | target 0, PNG data URL, 144x144 or 176x112 |
| setTitle | once on willAppear | `""` |
| setSettings | a turn changed `device` | the whole settings object |
| showAlert | a read asked for by a press failed | none |
| sendToPropertyInspector | the messages below | |

## Property inspector

| Direction | Message |
|---|---|
| inspector -> plugin | `{"request": "listDevices"}` |
| plugin -> inspector, when the read failed | `{"error": "<reason>"}` |
| plugin -> inspector, after a turn | `{"settings": {...}}`, the saved settings: the page saves its whole copy |
| plugin -> inspector | `{"devices": [{"id": "<short id>", "name": "ELITE 2 (on)"}]}` |

Rows: Controller (`device`: "Automatic" and the list), Look (`theme`: "White", "Colour when low", "Green").

## Manifest

One action, `com.unotakashi.xbox-elite-controller.battery`, "Controller battery", controllers `Keypad` and `Knob`.
`CodePath` `xbox-elite-controller.exe` (Windows), `xbox-elite-controller` (macOS).
