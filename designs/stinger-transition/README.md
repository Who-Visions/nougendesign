# Stinger Transition — native instrument

Clean-room absorption of the OBS Stinger Transition donor pattern
(obsproject.com/forum/resources/video-transition-stinger-transition.498),
2026-12-14. Dedicated build; the earlier lineage fold into
`scene-transition/` stands as documentation, this is the instrument.

## Donor pattern → native mapping

| OBS stinger | Native |
|---|---|
| Stinger video file (one-shot overlay) | Generated matte, pure function of `t` — no video file |
| Transition point (ms / frame) | `CONFIG.transitionPointMs` (4000ms of 8000ms); coverage = 100% exactly there, cut lands underneath |
| Track matte (alpha wipe shape) | `CONFIG.matteShape`: `"shards"` (purple shards eruption, house signature) or `"logo"` (mark leads the wipe) |
| Audio ducking under stinger | `CONFIG.duckDepthDb` (-14) + `duckRampMs` (450); envelope is data, drawn on HUD |
| Audio monitoring | HUD duck curve + live readout (t ms, phase, cover %, duck dB) |
| Scene A → scene B switch | `sceneA`/`sceneB` CONFIG blocks; B replaces A at the point, never visible as a cut |

## Mechanics

- Coverage envelope: 0 → 1 over `stingerInMs` (pow 1.8, eruption
  accelerates into the point), 1 at `transitionPointMs`, back to 0
  over `stingerOutMs` (pow 1.25 retract).
- Obsidian matte bed fades in over the last 28% of coverage so the
  frame is guaranteed fully covered at the point — the cut never
  peeks through, whatever the shard field does.
- 150 seeded shards (mulberry32, `CONFIG.seed`), staggered lag,
  spin, green/gold edge strokes on purple fills. Deterministic:
  same `t`, same frame, scrub-safe.
- Logo matte ("NOU GEN NEWS / exploding the news with shards")
  resolves at full cover in shards mode; leads earlier in logo mode.
- Duck envelope ramps down ahead of the point, holds through the
  cover, releases on the retract — program audio under the stinger.

## Use

- `scene.html` — `?t=0..1`, `?clean` (no scrub/play loop),
  `?v=vertical` (1080×1920; default 1920×1080), `__setProgress(t)`,
  `window.__config`. Retarget by editing the one CONFIG block.
- `render.py` — resumable, sequential, stills-first
  (`--stills-only`), 24fps H.264 yuv420p both orientations, font
  verification, JS-error collection. Run with the motion-template
  venv: `~/workspace/your_files/motion-template/.venv/bin/python render.py`

## Receipts (2026-12-14)

- scene.html md5 `e3607511f70e6d205e6cb2b7930f3f36`, render.py `15abaf30…`
- 10 stills (t=0.15/0.42/0.5/0.62/0.85 × both orientations),
  visually verified: scene A clean, eruption at 33% cover, full
  cover + CUT at 4000ms, retract revealing scene B
- demo-landscape.mp4 1920×1080 8.000s 192f md5 `c1f4718737a8f4966e76d7c960b397c5`
- demo-vertical.mp4 1080×1920 8.000s 192f md5 `63f5738bf713d84675ef6c39a6f49ca9`
- JS errors 0, fonts all loaded
