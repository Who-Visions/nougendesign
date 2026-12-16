# Scene as Transition — native stinger instrument

Clean-room absorption of StreamUP **Scene as Transition** (OBS plugin, Dave
ruling 2026-12-14: absorb / reverse / native, never install). No plugin code.

## What the plugin does (researched 2026-12-14)

Any OBS scene becomes the transition: it plays over the switch like a stinger,
but it's a live scene (artwork, video, moving sources, text naming the
destination), not a pre-baked video. Knobs: pick the transition scene,
duration (ms), **transition point** (% or ms — when the actual A→B switch
happens underneath, e.g. the moment a curtain is fully closed), audio fade
style (fade-out/fade-in around the point, or cross-fade throughout),
transition-scene volume, and a filter to trigger at start so animations stay
in time. Sources: streamup.tips product page + docs.streamup.tips
(Scene as Transition, v1.3.1, OBS 31.1+).

Plugin bug lessons designed out here: no-scene-selected lockup (CONFIG
validation fails loud at load instead), filter trigger ignored at 0%
transition point (our switch math is pure f(t), 0% is just a value),
stale filter reference (no references to go stale — elements are CONFIG data).

## Native version

`scene.html` — deterministic pure f(t), `__setProgress(t)`, `?t=`, `?clean`
(hides HUD), `?v=1` vertical 1080×1920 (default 1920×1080). One CONFIG:

- `durationMs`, `switchAtMs` — the midpoint where underlying A→B swaps.
- `transitionScene` elements: `bars` (7 staggered skewed wipe bars),
  `logo` (NOU GEN NEWS slam, scale 2.6→1 easeOutExpo), `ring`, `shards`
  (42 seeded mulberry32 burst at the switch), `flash`, `destinationLabel`
  (the text-source naming where we're heading: "→ KAEDRA").
- `audioFadeStyle`: `"fade-out-in"` | `"crossfade"`, `audioFadeMs`;
  `__audioAt(ms)` returns {a, b, transition} gains for the mixer/splice.
- `easing` named token for the bars.

**Cover guarantee, enforced:** `validate()` throws if bars aren't fully
covering before `switchAtMs` (`coverByMs < switchAtMs`) or start uncovering
at/before it (`uncoverAtMs > switchAtMs`). A stinger that shows the cut is a
config error, not a render surprise.

**Proof:** `__stateAt(ms)` exposes {underlying, coverage, aVisible, bVisible}.
`render.py` samples every 25 ms and asserts: B never visible/underlying
before the switch, A never after, coverage = 1.0 across the whole switch
window, DOM display matches. Results in `render-report.json`.

Demo: Scene A NOU ANCHORS (desk) → stinger → Scene B KAEDRA (second chair).

## Render

```
../motion-template/.venv/bin/python render.py --stills-only
../motion-template/.venv/bin/python render.py --max-seconds 600   # MP4, resumable
```

Stills pre/cover/mid/reveal/post both orientations; MP4 frames bank in
`frames-{land,vert}/`, rerun resumes. Local fonts only, JS errors collected.

## Integration with transition-table

Transition Table (sibling lane) decides **which** transition fires for a
scene pair (from→to rules, Any wildcards, duration). This instrument is
**what plays** when the resolved transition is `stinger`: the table's
`durationMs` maps to CONFIG.durationMs, and its rule can carry
`switchAtPct` → `switchAtMs = durationMs * pct/100` (plugin allows % or ms;
ms wins here). Source Switcher fires the switch; this covers it; Dynamic
Delay can slow-mo the reveal. Compose, don't duplicate.

Retarget: swap scene A/B content + destinationLabel per toss (Nou→Kaedra,
Nou→David, desk→Rhea), keep cover window straddling the switch.

## Stinger lineage (Video Transition / Stinger Transition, Dave 2026-12-14)
Classic stinger = video file played over switch, transition point frame where scenes cut underneath, optional audio. Ours generalizes: scene-as-stinger with switchAtMs = transition point, cover verified before cut. Track-matte mode: alpha matte (luma/alpha from CONFIG matte source) reveals Scene B through matte shape instead of full cover — declare matte:'alpha'|'luma'|null in CONFIG; audio ducking: program audio ducks under stinger cue by CONFIG duckDb during cover window, monitoring cue separate. No duplicate instrument.
