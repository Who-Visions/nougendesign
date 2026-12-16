# Voice-Reactive Presence

Native absorption of the OBS **Image Reaction** pattern (two images swap
idle → speaking on volume threshold), rebuilt clean-room for our render
stack. No OBS, no plugin code: the swap is driven by the *actual amplitude
envelope* of a chair/Nou chunk, so presence is honest to the waveform.

## Pieces

- `scene.html` — deterministic scene, motion is a pure function of `t`.
  `window.__setProgress(t)`, `?t=0.5`, `?clean`, `?v=1` for 1080×1920
  (default 1920×1080). One `CONFIG` object is the only customization step.
- `envelope.py` — extracts a 100 Hz RMS amplitude envelope from any chunk
  mp3 (ffmpeg decode, peak-normalized) to `envelope.json`, and counts
  threshold crossings with the same state machine the scene renders.
- `render.py` — resumable headless renderer (stills t=0.35/0.65/0.9 +
  24 fps MP4, both orientations, font verification, JS-error report).
  Demo MP4s mux the real source-audio window so swaps are audible.
- `assets/nou-speaking.png` — locked Nou reference (`nou_1.png`).
  `assets/nou-idle-derived.png` — dimmed/desaturated derivation of the
  same reference, labeled derived; never a generated new Nou.

## How a chair chunk feeds it

```bash
python3 envelope.py path/to/chunk.mp3 --window-start 2 --window-duration 12
# paste the window amplitude array into CONFIG.envelope.amplitude,
# set CONFIG.states to the chair's idle/speaking images, name/role, render:
~/workspace/your_files/motion-template/.venv/bin/python render.py
```

## Threshold tuning (CONFIG)

- `threshold` (0.16 demo) — smoothed level that flips idle → speaking.
  Raise for noisy rooms / quiet chairs; lower for soft voices.
- `hysteresis` (0.05) — speaking holds until level falls below
  `threshold - hysteresis`. This is what stops syllable-gap flicker;
  widen it if the state chatters, narrow it if pauses feel sticky.
- `attack` / `release` (0.45 / 0.08 per 10 ms sample) — smoothing.
  Fast attack catches onsets; slow release bridges word gaps.
- `bounce` — scale/bob proportional to smoothed amplitude while speaking.
- `crossfadeMs` — idle↔speaking image crossfade (deterministic lookback).

Demo receipts: envelope from
`nou-gen-news-muse-outage-90s-third-party-v4-2026-12-14.mp3`
(81.5 s, peak RMS 0.2697); demo window 2.0–14.0 s = **9 crossings**,
81.5% speaking; full file 66 crossings. Scene `window.__crossings`
matches envelope.py — verified in render report.

## Verification bar

View stills both orientations; words match CONFIG; ffprobe both MP4s;
JS errors zero; crossings in scene == crossings from envelope.py.
