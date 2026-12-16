# Lower Thirds — native instrument

Clean-room absorption of the FX Magician pattern (customizable lower-third
FX fired from a virtual deck, a bot engine, or websocket control).
No donor code; the pattern only: **a lower third is data + a trigger**.

## Scene
`scene.html` — single self-contained, pure function of `t`,
`__setProgress(t)`, `?t=`, `?clean` (scrub bar otherwise), `?v=vertical`.
One `CONFIG`: colors, fonts, and `events[]` — the virtual deck.
Green+gold obsidian, local fonts in `fonts/`, named easings
(`easeOutExpo`, `easeInCubic`, `spring`), seeded, deterministic.

## Variants (CONFIG `kind`)
- `anchor` — name + show/edition sub, green bar
- `chair` — name + beat sub, gold bar
- `story` — story slug headline + attribution sub
- `breaking` — full-width red banner, flag + headline

Entrances (`enter`): `slide` (easeOutExpo), `spring` (overshoot),
`wipe` (clip-path). Each event: enter 650ms → `hold` ms → exit 480ms
(easeInCubic), all derived from the master clock — scrub-safe.

## Trigger / control mapping
The donor's three control surfaces collapse into one event list.
A live adapter only has to append/activate events; rendering never changes:

| Donor surface | Native equivalent |
|---|---|
| Virtual Deck pad press | `CONFIG.events[]` entry, `source:"deck"`, `cmd:"LT_<NAME>"` |
| Bot engine command | same entry, `source:"bot"`, `cmd:"!lt <name>"` |
| WebSocket message | same entry, `source:"websocket"`, `cmd:"lt.<name>"` |
| FX list add/remove | add/remove an event object |
| Overlay selector | `kind` + `enter` fields |
| Customize colors/text | `CONFIG.colors`, `tag/name/sub` fields |

The HUD deck pads light while their event is on screen; the trigger log
(left) records each fired event with its source — the audit trail a bot/
websocket adapter would write.

## Render
```
~/workspace/your_files/motion-template/.venv/bin/python render.py [--stills-only]
```
Sequential, resumable (existing frames skipped), 3× retry, fonts verified,
JS errors collected (0 is the bar). Stills at t=0.15/0.38/0.62/0.85
(anchor/chair/story/breaking), both orientations; 24fps H.264 yuv420p MP4.

Demo: 12s, 288 frames, landscape 1920×1080 + vertical 1080×1920.
