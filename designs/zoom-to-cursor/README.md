# Zoom to Cursor — native instrument

Clean-room absorption of the OBS Zoominator pattern (hotkey zoom that
follows the mouse), rebuilt native. No OBS, no plugin: a camera over a
desk world, driven by data.

## The pattern, mapped

| Zoominator | Native |
|---|---|
| Zoom hotkey (toggle/hold) | Zoom envelope per waypoint: in 25–45% of slice, hold, out 80–97% |
| Zoom factor setting | `CONFIG.zoomFactor`, per-waypoint `zoom` override |
| Smooth zoom animation | Named easing `CONFIG.ease` (`easeInOutCubic` / `easeOutExpo` / `spring`) |
| Mouse tracking | `CONFIG.waypoints[]` — cursor targets as data, visited in order |
| Cursor deadzone | `CONFIG.deadzone` (0.16 of viewport, dashed box on screen); cursor drift inside it never moves the camera |
| Edge clamp (no void past source) | Camera center clamped so the viewport never leaves the world |
| — | HUD zoom readout (×), target label, state line, waypoint dots |

## Demo

12s, four desk targets in sequence — rundown A-block (2.3×), Kaedra
chunk (2.6×), timeline parity (2.1×), weather weave (2.4×). Each slice:
cursor travels wide → hotkey zoom eases in centering the cursor → hold
with deadzone drift → zoom out. Cursor ring + crosshair + label chip
ride the target.

Pure function of `t`: `__setProgress(t)`, `?t=`, `?clean`,
`?v=vertical`. One CONFIG (panels, waypoints, zoom, ease, deadzone,
follow). Green+gold obsidian, local fonts, both orientations
(1920×1080 / 1080×1920). `render.py` resumable, stills-first,
sequential, load-aware; JS errors 0 is the bar.

## Live adapter (later wiring)

A real mouse stream replaces `waypoints[]` only: feed cursor x/y +
hotkey state, camera math / deadzone / clamp / HUD unchanged. Same for
a recorded cursor track from a screen capture — replay becomes a
deterministic zoom edit.
