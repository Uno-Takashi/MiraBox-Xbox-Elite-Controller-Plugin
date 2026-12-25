# Design: Xbox Elite Controller battery

Status: **round 1 shown, waiting for the user's choices** (2026-12-25). All sample figures are invented. The sheets were
rendered with headless Chrome; the device pictures will be drawn by the plugin, so letter shapes will differ a little.
No Microsoft or Xbox logo is used.

## Icons

Round 1 (monochrome): [design/icons-round-1/sheet.png](design/icons-round-1/sheet.png). First row: the plugin and
category icon (a controller); second row: the action icon (a controller above a battery).

| Letters | Family | Description |
|---|---|---|
| A, E | outline | 6 px strokes, sharp corners |
| B, F | rounded | thick strokes, round corners |
| C, G | filled | solid shape with knocked-out details |
| D, H | geometric | a pill-shaped pad |

Proposed: filled (C, G). Chosen: waiting.

## Control bar

Layouts side by side: [design/layouts-compared.png](design/layouts-compared.png); themes:
[design/themes-compared.png](design/themes-compared.png); every state and theme per layout:
[A](design/control-bar-round-1-a/sheet.png), [B](design/control-bar-round-1-b/sheet.png),
[C](design/control-bar-round-1-c/sheet.png).

| Layout | Description |
|---|---|
| A | name and state on top, a large percentage, a bar across the bottom |
| B | a large battery with the percentage beside it, the state below |
| C | a controller on the left; percentage and bar on the right; name and state below |

Proposed: C. Chosen: waiting. Default theme: **mono** (the constitution). Colour themes shown: **status** (colour only
when low), **green** (always green, amber and red when low).

| State | Shown as |
|---|---|
| normal | the percentage and `ON` |
| low | `LOW`; amber in the colour themes |
| critical | `VERY LOW`; red in the colour themes (not `CHARGE`, which reads like "charging") |
| off | the last percentage dimmed, `OFF` and the time of the last connection |
| unknown | `--`, `ON`: connected, but no level was reported |
| none | `--`, `NOT FOUND`: no controller is paired |
| error | the last percentage dimmed, `READ ERR` |
| several | as normal, with one dot per controller |

## Key

One face, in every state and theme: [design/key-round-1/sheet.png](design/key-round-1/sheet.png). Approval: waiting.
