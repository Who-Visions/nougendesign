# motion-scene

Deterministic motion-graphics title scene template (HTML/SVG/canvas). All motion is a pure
function of `t` in [0,1]; `window.__setProgress(t)`, `?t=0.5`, `?clean`. Every content/style
choice lives in the `CONFIG` object at the top of `scene.html`.

- `scene.html` 1920x1080 landscape. `make_vertical.py` derives `scene_v.html` (1080x1920, 9:16
  recomposed, not cropped; top 8% / bottom 12% kept clear).
- `render.py` / `render_v.py`: sequential, resumable renderer (stills at t=0.35/0.65/0.9, then 24fps
  frames, H.264 yuv420p via ffmpeg). `python render.py [stills|frames|video|all]`.
  Set `MOTION_CHROMIUM` to a Chromium executable if Playwright's pinned build is not installed.
- Fonts: system families only (no CDN). Defaults Segoe UI Black / Semibold / Consolas; swap
  `CONFIG.fonts` or add `@font-face` for Unbounded / Chakra Petch / JetBrains Mono.
- Delete `out/frames` (or `out_v/frames`) before re-rendering after a change.

## Node/CDP renderer (no Playwright)
`node render.mjs [--vertical] [--stills] [--no-video]` drives Chrome over the DevTools protocol
(one page, `__setProgress(t)`, PNG screenshots, resumable, 3 retries, ffmpeg to H.264 yuv420p).
Finds Chrome via `CHROME_BIN`, else Playwright's Chromium or system Chrome/Edge. Verifies fonts via
`window.__fontsReady()` and exits non-zero on any JS error. Frames span t=0..1 inclusive.
Vertical needs `python make_vertical.py` first. Output: `out_cdp/` and `out_cdp_v/`.
