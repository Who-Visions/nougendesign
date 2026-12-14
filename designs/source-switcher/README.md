# Source Switcher — deterministic scene/source rotation

Clean-room absorption of the OBS **Source Switcher** pattern (Dave ruling
2026-12-14: absorb, reverse, make native — never OBS install). The plugin
is a source that switches between a list of sources on conditions —
hotkey, time duration (with a Between pause), media state ended — with
fade transitions. Native here: a deterministic rotation instrument for
renders. No plugin code.

`scene.html` is one self-contained scene (local fonts in `fonts/`, no
CDN). Motion is a pure function of `t`; `window.__setProgress(t)`,
`?t=0.5`, `?clean`, `?v=vertical` (1080×1920; default 1920×1080).
`window.__schedule` exposes the computed switch table and
`window.__state` the current phase/source/condition — both are the
verification surface `render.py` checks against independent Python math.

## Conditions

| Condition | CONFIG | Fires when |
|---|---|---|
| `time` | `{type:"time", durationMs}` | duration elapses |
| `media-ended` | `{type:"media-ended", mediaDurationMs}` | the source's media ends |
| `cue` | `{type:"cue"}` + `CONFIG.cues:[ms,…]` | next absolute cue point (hotkey) |

After a condition fires: **Between pause** (`pauseAfterMs` per source,
else `CONFIG.betweenPauseMs`) shows a BETWEEN SOURCES slate naming the
next source with a progress bar — the exact feature a plugin reviewer
requested — then the **transition** runs (`fade` | `whip` | `flash`,
global `CONFIG.transition`, per-source override allowed). `loop:true`
wraps to the first source; `loop:false` holds the last.

HUD shows current source, next source + transition, ARMED/FIRED
condition chip, countdown ring (seconds to trigger / pause end /
transition end), and the source list with per-source condition.

## CONFIG guide

One `CONFIG` object at the top of the script is the only customization
step. Per source: `label`, `type` (`card` | `image` | `color-field`),
`kicker`/`title`/`sub`/`chips`, `image` path, `field:[colorA,colorB]`,
`condition`, `pauseAfterMs`, `transition`. Palette/fonts follow the
motion-template material system (green+gold on obsidian default).

## Demo schedule (verified exact)

| # | Source | Condition | Show | Trigger | Pause | Transition |
|---|---|---|---|---|---|---|
| 1 | G20 AT DORAL | time 3000 | 0–3000 | 3000 | 0 | fade 450 |
| 2 | META FELL OVER | media-ended 2800 | 3450–6250 | 6250 | **1000** | whip 450 |
| 3 | CHINA QUAKE | cue @10100 | 7700–10100 | 10100 | 0 | flash 400 |
| 4 | LISA COOK | time 2600 | 10500–13100 | 13100 | 0 | fade 450 → loop |

Total cycle **13,550 ms**.

## Use in shorts

B-roll rotation under narration: one source per spoken beat, `time`
durations from word timestamps, `cue` points on word onsets (the hotkey
becomes the narration), `media-ended` when a clip must play out, Between
pause as a breath slate between grave and light beats. Same instrument
rotates chair cards and cover variants. Scene changes land every
3–7 s by construction; nothing sits static (seeded drift, countdown
ring, floor scroll).

## Render

```
../motion-template/.venv/bin/python render.py [--stills-only] [--fps 24]
```

Sequential headless Chromium (set `MOTION_CHROMIUM` if Playwright's
pinned build is absent), stills at every switch moment (mid-show,
Between midpoint, mid-transition) in both orientations, then 24 fps
JPEG frame sequences → H.264 yuv420p MP4s (`demo-landscape.mp4`,
`demo-vertical.mp4`). Resumable — existing frames skipped. Fonts
verified loaded; JS errors reported (zero is the bar); schedule
recomputed in Python from CONFIG and compared exactly. Receipts in
`render-report.json`.
