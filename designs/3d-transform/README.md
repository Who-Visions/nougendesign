# 3D Transform Instrument

Clean-room absorption of the OBS **3D Effect** filter pattern (Dave,
2026-12-14): perspective-transform a source in 3D — tilt, rotate, warp,
keystone — rebuilt native in the NouGen render stack. No plugin code.
Content planes (headline card, B-roll panel, tracker card) sit as planes
in one projected space, assemble from depth with spring overshoot, settle
to a seeded idle sway, and parallax against each other. Motion is a pure
function of `t ∈ [0,1]`; scrubbing to the same `t` shows the same frame.

## Files

- `scene.html` — single scene, 1920×1080, or 1080×1920 with `?v=1`.
  Exposes `window.__setProgress(t)`; `?t=0.5` opens mid-motion,
  `?clean` hides the scrub slider. Fonts are local (`fonts/`), no CDN.
- `render.py` — sequential headless renderer (stills t=0.35/0.65/0.9,
  then 24fps H.264 yuv420p MP4). Resumable, retries, font verification,
  JS errors reported (zero is the bar), determinism hash check.
  `MOTION_CHROMIUM` overrides the Chromium executable.
- Demo: `demo-g20-doral.mp4` + `demo-g20-doral-v.mp4`, stills beside them.

```bash
../motion-template/.venv/bin/python render.py            # landscape
../motion-template/.venv/bin/python render.py --vertical # 9:16
../motion-template/.venv/bin/python render.py --stills-only
```

## CONFIG — the only customization step

Everything lives in the `CONFIG` object at the top of the script:
content (`kicker/title/subline/chips/brollCaption/tracker`), palette,
fonts, duration, and the instrument block:

```js
camera: { perspective: 1500, vanishingX: 62, vanishingY: 38 },
planes: {
  headline: { rotateX: 6,  rotateY: -14, rotateZ: -1.5, depth: 0,
              keystone: { top:0, bottom:0, left:0, right:0 } },
  broll:    { rotateX: -4, rotateY: 22,  rotateZ: 2,    depth: -260, keystone:{...} },
  tracker:  { rotateX: 10, rotateY: -20, rotateZ: 1,    depth: 140,  keystone:{...} }
},
sway: { amplitudeDeg: 1.6, periodT: 0.9 }
```

### Angle guide

- `camera.perspective` — camera distance in px. Lower (700–1000) =
  stronger warp/foreshortening; higher (1800–2600) = flatter, safer for
  dense text. 1500 is the house default.
- `vanishingX/Y` — vanishing point as % of stage. Put it toward the
  plane you want the eye pulled to; off-center vanishing points are what
  make planes feel placed in a room instead of pasted on glass.
- `rotateY` — yaw. Negative turns the left edge toward camera (headline
  default −14°); positive turns the right edge in (B-roll default +22°,
  counter-angled against the headline so the pair reads as one space).
  Keep text planes within ±22° or legibility dies.
- `rotateX` — pitch. Positive tips the top away (looking down at a desk
  card); negative tips the top toward camera. ±12° is plenty.
- `rotateZ` — roll, keep within ±3°; the floor-grid horizon aligns to
  the headline roll automatically.
- `depth` — translateZ in px. Negative = farther/smaller, positive =
  nearer. Parallax comes from depth spread, not from moving x/y.
- `sway` — idle sway after settle (degrees + period in t units). Seeded
  phase per plane; set `amplitudeDeg: 0` for a locked-off card.

### Keystone recipe

`keystone: {top,bottom,left,right}` applies counter-skew in degrees
(`skewX = left−right`, `skewY = top−bottom`) — the OBS use case:
correcting a camera/window that isn't square to its frame.

1. Set the plane's rotate angles to match the surface it should sit on.
2. If vertical edges converge too much at top, add `top: +n` (start
   n = 1–3); if they converge at bottom, `bottom: +n`.
3. If horizontal edges slope, balance with `left/right`.
4. Re-check at t=0.9 (settled) — keystone judged mid-entrance lies.

## When to use

- **B-roll plane** — footage as an angled plane in space instead of
  full-bleed or a flat inset; pair with a counter-angled headline.
- **Tracker card** — counters/bars on a nearer plane (positive depth)
  so data floats in front of the story card.
- **Chapter card** — single headline plane, big yaw entrance settling
  to near-flat; sway off.
- Not for: dense body text, grave stories (straight, always), or more
  than three planes — beyond that it reads as a screensaver.

## Integration with motion-template

This is **instrument 09** candidate for
`~/workspace/your_files/motion-template/` (01 Text Animator …
08 Graph Easing): same CONFIG discipline, material system (frosted
glass, bloom quartering, HUD mono labels), easing tokens, seeded
expressions, and renderer contract. To fold in: lift `camera`/`planes`
CONFIG + `planeTransform()` into the template scene and label the HUD
chip `09 3D TRANSFORM`.

## Verification bar

View the stills (both orientations); every rendered word matches CONFIG
exactly; ffprobe the MP4s; JS errors = 0; determinism hash at t=0.65
matches across visits (backdrop-blur raster rounding can differ by
≤3/255 in some Chromium builds — report it, don't claim byte-match).
