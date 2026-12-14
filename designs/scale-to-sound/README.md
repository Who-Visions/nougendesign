# Scale To Sound — continuous amplitude → scale instrument

Clean-room absorption of the OBS **Scale To Sound** filter pattern
(Dave ruling 2026-12-14: absorb / reverse / make native; no plugin
code, never OBS install). The plugin scales a source by a chosen
audio source's level, tunable, with inverse scaling. Ours is a
deterministic scene: scale is a pure function of t through a real
extracted envelope — same frame every render, seekable, no live
audio device.

Sibling: `../voice-reactive-presence/` is the **discrete** version
(idle/speaking image swap on threshold + hysteresis). This is the
**continuous** version — the source breathes with every syllable.
Pair them: presence swap for state, scale-to-sound for life. Same
envelope, same attack/release language, so they stay in sync.

## Demo

`scene.html` — NOU GEN NEWS badge + anchor card breathing with Nou's
voice. Envelope: RMS (10 ms windows, 100/sec) from the real Midnight
Dec 14 chunk `nou-anthropic-thinking-survey-c01.mp3`, window
1.0–7.0 s, peak-normalized (`envelope.py` → `envelope.json`, embedded
in CONFIG). First 6 s normal (loud grows), second 6 s the same
envelope replayed **inverse** (loud shrinks) so the flip reads
side-by-side. Waveform strip, level meter with threshold-floor tick,
live scale readout HUD, mode pill.

## CONFIG (the whole instrument)

| key | meaning | demo |
|---|---|---|
| `minScale` / `maxScale` | scale at/below floor .. at ceiling | 0.92 / 1.14 |
| `thresholdDb` | level floor (dB rel. peak): below = minScale | −36 |
| `ceilDb` | level ceiling: at/above = maxScale | 0 |
| `attack` / `release` | per-10 ms smoothing coefficients | 0.50 / 0.10 |
| `inverse` | loud shrinks, quiet grows | false (demo flips 2nd half) |
| `axis` | `"x"` \| `"y"` \| `"both"` | both |
| `anchor` | transform-origin of the scaled source | `"50% 62%"` |
| `envelope` | `{source, sampleRate, amplitude[]}` | real chunk |
| `demoInverseSecondHalf` | demo-only replay flip | true |

Math: `level` = attack/release-smoothed RMS;
`norm = clamp((20·log10(level) − thresholdDb)/(ceilDb − thresholdDb))`;
`scale = min + (max−min)·norm`, inverse mirrors around the midpoint.
`window.__scale` exposes `scaleAt(tMs[, inverse])`, peak/trough.

## Tuning

- **Subtle desk breathing:** min 0.98 / max 1.05, release 0.06.
- **Shorts punch:** min 0.90 / max 1.20, attack 0.65, axis both,
  anchor low (`50% 80%`) so it lunges toward camera.
- **Lower-third / ticker:** axis `"y"`, anchor `"50% 100%"` — grows
  up from its baseline, never drifts sideways.
- **Inverse** is for background plates / glow cards: loud voice
  pushes the backdrop down so the anchor pops. Never inverse the
  speaker's own card in a news read — it reads as shrinking away.
- Floor too high = card pinned at minScale through soft speech;
  watch the waveform strip: bars under the dashed floor line don't
  move the card. Voice chunks: −36 dB floor / 0 ceiling worked;
  music beds want −24 / −6.

## Files

- `scene.html` — deterministic t, `__setProgress(t)`, `?t=`, `?clean`,
  `?v` vertical; local fonts, seeded grain, named easings.
- `envelope.py` — extract envelope from any chunk:
  `python3 envelope.py CHUNK.mp3 --window-start 1 --window-duration 6`
  then embed `amplitude[]` into CONFIG.
- `check-math.js` — independent recompute: peak/trough scale vs
  CONFIG math, inverse sign flip, bounds, floor/ceiling pinning,
  monotonicity (9 checks).
- `render.py` — resumable stills (normal/inverse × loud/quiet) +
  24 fps MP4 both orientations, font verify, JS-error zero bar,
  in-page probe: `../motion-template/.venv/bin/python render.py`
