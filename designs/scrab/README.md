# Scrab — native (OBS donor 845, absorbed clean-room 2026-12-14)

Dedicated build; the earlier `screen-grab/` fold stands as lineage doc.

## Donor pattern → native mapping
| Scrab (OBS) | Native |
|---|---|
| Grab screen region into a source | CONFIG `grabs[]` region (fractions of desktop) → marquee drag → source panel |
| Grab whole window | `kind:'window'` grab, region = window rect |
| Freeze frame | Placed panel is a frozen clone: `❄ FREEZE <lock time>` badge + ice scanlines; desktop behind keeps ticking (wire scrolls, radar sweeps, clocks run) proving the freeze |
| Region select overlay | Gold dashed marquee + drag handle + cursor, HUD region x,y · w×h live during drag |
| Source lands in scene layout | Panel flies (easeInOutCubic) into dashed SOURCE SLOT, content scale-interpolated |

## Scene
`scene.html` single self-contained, pure function of t,
`__setProgress(t)`, `?t=`, `?clean`, `?v=vertical`, one CONFIG
(grabs as data: label/source/kind/region/slot/select/lock/fly windows),
green+gold obsidian, local fonts, seeded radar dots, named easings.
Demo 12s: wire-region grab → slot 1, weather-window grab → slot 2,
both frozen while desktop stays live. HUD: state / source / region / clock.

## Render
`~/workspace/your_files/motion-template/.venv/bin/python render.py`
(stills t=0.15/0.38/0.62/0.85 + 24fps MP4 both orientations, resumable,
font-verified, JS errors collected; `--stills-only` for stills).

## Later wiring
Live capture adapter replaces the desktop world + grab content with real
screen pixels; region/slot/freeze/HUD math unchanged. A recorded grab
(region + lock time) replays deterministically.
