# Dynamic Delay — deterministic time-remap instrument

Clean-room absorption of the OBS Dynamic Delay filter pattern (buffer a live
source, slow down, speed up to catch live, rewind / slow-mo / time-skip).
Native version stores **no frames**: delay is a pure function of `t`, so
buffer cost is zero RAM regardless of delay length. The two reviewer lessons
are designed out:

- **A/V desync** (plugin delayed video, not audio): `audioOffsetMs:"=delayMs"`
  in CONFIG locks the audio offset to the video delay at every instant —
  A/V Δ is 0 ms by construction, displayed live in the scene.
- **RAM-hungry raw frames**: there is no frame buffer. `sourceT(t)` is
  piecewise-integrated arithmetic; scrubbing to the same `t` always shows
  the same frame.

## Files
- `scene.html` — deterministic scene, `window.__setProgress(t)`, `?t=0.5`,
  `?clean`, `?v` for 1080×1920 (default 1920×1080). One CONFIG object.
- `render.py` — resumable headless renderer: stills (normal / slow /
  rewind / catchup) + 24 fps MP4, both orientations, font verification,
  JS-error report (zero is the bar).
- `check-math.js` — unit checks for the remap composition (17 checks).
- `fonts/` — local Unbounded / Chakra Petch / JetBrains Mono, no CDN.

## Remap authoring
CONFIG `segments[]`, each `{atMs, mode, speed, durationMs, label}`:

| mode    | speed   | effect                                  |
|---------|---------|-----------------------------------------|
| normal  | 1       | live, delay unchanged                   |
| slow    | 0 < s<1 | delay grows at (1−s) ms per ms          |
| freeze  | 0       | source holds, delay grows 1:1           |
| rewind  | s < 0   | source runs backwards, delay grows fast |
| fast    | s > 1   | delay drains at (s−1) ms per ms         |

`sourceT(t)` integrates segment speeds piecewise; `delayMs(t) = t − sourceT(t)`.
`bufferMs` is the declared cap the HUD bar measures against — size it to the
max delay your segments compose (demo peaks exactly at its 6000 ms cap).
Catch-up time from delay D at speed s is `D/(s−1)` ms. After the last
segment the source runs live at 1×. Rewind clamps at source 0.

Demo timeline (12 s): LIVE 2 s → SLOW-MO 0.25× 4 s (delay 0→3000) →
FREEZE 1 s (→4000) → REWIND −1× 1 s (→6000) → CATCH UP 3× 3 s (→0) →
LIVE 1 s. The main card is the remapped output; the PiP twin is the live
source, so the offset reads at a glance (clock hands, orbit dot, waveform,
timecodes).

## Replay recipe for shorts (viral moment)
1. Play the moment live at 1× until the beat lands.
2. `freeze` 400–700 ms on the peak frame (caption slams here).
3. `rewind` −1.5× back over the moment, then `slow` 0.25× through it —
   the slow-mo replay. Narration continues over; audio offset stays locked.
4. `fast` 2–3× to catch live before the next beat; delay returns to 0 at
   exactly `D/(s−1)` ms, so the catch-up lands on a chosen word.
Author segments against word timestamps: place `atMs` on spoken onsets,
never proportional guesses.

## Verify
```
node check-math.js
../motion-template/.venv/bin/python render.py   # stills + both MP4s
```
Math checks: segment boundaries exact, delay cap peak, catch-up returns
delay to 0 at the computed t, rewind never below 0, monotonic outside the
rewind segment. Renderer also probes `window.__remap` in-page.
