# Countdown Timer — native instrument

Clean-room absorption of the OBS **Ashmanix Countdown Timer** pattern
(multiple timers count up/down in real time, dock widget, message or
scene-switch at zero), rebuilt native for the NouGen render stack.
No plugin code.

**The native difference:** the plugin's known bug is numbers skipping
seconds, because a live timer accumulates ticks. Here every value is
**derived from scene `t` by exact arithmetic** —
`remaining = max(0, durationMs - (startOffsetMs + t*durationMs))` —
nothing accumulates, so seconds cannot skip and drift is zero by
construction. The renderer proves it: sampled values match exact
arithmetic to the millisecond, every second 11→0 is visited on the
24fps frame grid, and the zero crossing lands on the exact frame.

## Files

- `scene.html` — deterministic scene, motion pure function of `t`.
  `window.__setProgress(t)`, `?t=0.5`, `?clean`, `?v=vertical`
  (1080×1920; default 1920×1080). One `CONFIG` object is the only
  customization step. Local fonts only, no CDN.
- `render.py` — resumable headless renderer: stills (including the
  exact zero moment) + 24fps H.264 yuv420p MP4, both orientations,
  font verification, JS-error report, timer-math unit checks.
  Run: `../motion-template/.venv/bin/python render.py`
- `fonts/` — Unbounded, Chakra Petch, JetBrains Mono (local).

## CONFIG

```js
timers: [
  { label:"MORNING EDITION AIRS IN", mode:"count-down",
    durationMs:20000, startOffsetMs:9000, format:"{hh}:{mm}:{ss}",
    zeroAction:"scene-switch", zeroMessage:"WE'RE LIVE",
    zeroSub:"MORNING EDITION · G20 AT DORAL" },
  { label:"ON AIR", mode:"count-up",
    durationMs:0, startOffsetMs:3723000, format:"{hh}:{mm}:{ss}",
    zeroAction:null, zeroMessage:"" },
  { label:"SHORT / 90S", mode:"count-down",
    durationMs:90000, startOffsetMs:0, format:"{mm}:{ss}.{mmm}",
    zeroAction:"message", zeroMessage:"SHORT COMPLETE" }
]
```

- First timer is the hero card (progress ring, trim-paths); the rest
  stack as side cards.
- `durationMs` — count-down: total span. Count-up: cap, `0` = no cap
  (elapsed runs forever, no zero).
- `startOffsetMs` — how far into the timer the scene starts. This is
  how a 20s countdown shows its final 11s inside a 12s scene, and how
  an edition countdown joins mid-flight without faking the clock.
- `zeroAction` — `"scene-switch"` (hero card swaps to the
  `zeroMessage` card, e.g. WE'RE LIVE), `"message"` (pulsing message
  line in the card), or `null`. Zero flash fires on the exact
  crossing frame either way.

## Format tokens

| Token   | Meaning                  | Example |
|---------|--------------------------|---------|
| `{hh}`  | hours, zero-padded       | `01`    |
| `{mm}`  | minutes mod 60, padded   | `02`    |
| `{ss}`  | seconds mod 60, padded   | `03`    |
| `{mmm}` | milliseconds, 3-digit    | `004`   |

Literal text passes through (`"{mm}:{ss}.{mmm}"` → `01:30.000`).
Digit cells respect token wrap: `{mm}` tens digit is minutes-mod-60,
never total-minutes — unit-checked via `cellsString` vs `formatMs`.

## Motion

- **Flip digits** — each digit's previous value and flip progress are
  derived arithmetically from `t` (time since that digit's last
  boundary), spring rotateX. Sub-second digits flip on their own
  place cycle.
- **Progress ring** — trim-paths stroke draw-on around the hero,
  dot riding the arc; turns hot-gold in the final 10s.
- **Final-10s** — digits go hot-gold, glow warms, scale heartbeat
  phase-locked to the remaining value's own second boundary.
- **Zero** — flash decays from the exact crossing; scene-switch card
  assembles from depth with back-out overshoot.
- Material system matches `motion-template`: frosted glass panel,
  volumetric accent field, perspective floor grid, particles,
  living chrome, seeded grain/scanlines, named easings, no linear,
  no `Math.random` in the render path.

## Integration

- **Edition countdowns** — "MORNING EDITION AIRS IN" pre-show card;
  set `durationMs` to the real span and `startOffsetMs` so zero
  lands on airtime inside the scene; scene-switch to WE'RE LIVE.
- **Teaser timers** — 90s short-format `{mm}:{ss}.{mmm}` under a
  teaser voice line; message action at zero ("SHORT COMPLETE",
  "FULL EDITION AT 8").
- **ON AIR elapsed** — count-up with a real `startOffsetMs` from
  show start; uncapped.
- Rotate with spike-chart, counter, clock, split-flap, status-grid,
  percentage-bar, heartbeat, input-overlay, and now-playing
  trackers — no tracker type back-to-back.

## Verification bar

View stills (including zero moment), every word matches CONFIG,
ffprobe both MP4s, JS errors = 0, unit checks all pass
(`render-report.json`). Determinism caveat as motion-template:
motion state is a pure function of `t`; Chromium backdrop-blur
raster rounding can differ by ≤3/255 between visits.
