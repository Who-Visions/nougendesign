# Universal Motion-Graphics Scene Template

A deterministic 1920×1080 animated title scene — single HTML file,
HTML/SVG/canvas, rendered to stills and video. No project, brand, or
story assumed. All motion is a pure function of `t ∈ [0,1]`:
scrubbing to the same `t` always shows the same frame (see
Verification for the one raster caveat).

## Retarget via CONFIG only

Open `scene.html`. At the top of the script is one `CONFIG` object —
editing it is the only customization step:

```js
const CONFIG = {
  kicker:   "YOUR KICKER LINE",
  title:    "YOUR TITLE",
  subline:  "YOUR SUBLINE / LOCATION / DATE",
  chips:    ["LABEL ONE", "LABEL TWO", "LABEL THREE"],
  colors: {           // five-ish colors max; everything derives from these
    bg:"#050505", accent:"#7C3AED", accent2:"#A855F7",
    hot:"#FFB020", ink:"#F5F0FF", dim:"#6B7280"
  },
  fonts: { display:"Unbounded", secondary:"Chakra Petch", mono:"JetBrains Mono" },
  durationMs: 6000,
  particleCount: 130
};
```

The shipped `scene.html` carries a demo swap (Nou Gen News,
green+gold on obsidian: "META FELL OVER"); the generic defaults are
in the comment above it and in `config.example.js`. Display type
auto-fits the panel width, so long titles shrink instead of
overflowing. Fonts are self-hosted in `fonts/` (Unbounded,
Chakra Petch, JetBrains Mono — no CDN at render time). To use other
families, drop the files in `fonts/`, add `@font-face` rules, and
name them in `CONFIG.fonts`.

Open in a browser: it autoplays and loops with a scrub slider.
`scene.html?t=0.5` opens frozen at a progress point;
`scene.html?clean` hides the scrub UI. Programmatic:
`window.__setProgress(t)`.

## The eight instruments (HUD-labeled 01–08 in scene)

1. **Text Animator** — per-character stagger, damped-spring
   overshoot + inertial bounce tail, range-selector style. Never
   whole-line fades.
2. **Trim Paths** — SVG stroke draw-on via `stroke-dashoffset`:
   gold ring, geometric diamond mark, HUD lines.
3. **Repeater** — 12 procedural copies of one path (360/12 radial
   burst) with looping pulses.
4. **Track Matte** — stationary clip window; the subline travels
   underneath and is revealed by the window, not by fading.
5. **Physical Bloom** — layered blur stack on title and panel;
   opacity quarters as radius doubles (inverse-square falloff).
6. **Expressions** — wiggle / loop-pulse / spring / inertia as pure
   functions of `t`. No `Math.random()` in the render path;
   everything seeded (mulberry32).
7. **Adjustment Pass** — seeded canvas grain (seed = frame index) +
   chromatic split on the title + scanlines/vignette overlay. No
   SVG turbulence filters.
8. **Graph Easing** — named tokens (`ease-out-expo`, `back-out`,
   `spring`, `ease-in-out`) reused everywhere; linear motion
   banned; staggered secondary motion — particles drift, rings
   counter-rotate, scan sweep crosses. Nothing is static.

Material: frosted glass panel (backdrop blur + saturation,
specular top edge, corner brackets with accent bloom) over a
volumetric accent light field; perspective floor grid with glowing
horizon; orbital HUD rings (dashed, tick-marked, counter-rotating);
depth particles; living chrome (status bar, side rails counting
with `t`, bottom tick strip, frame brackets). Left-anchored mixed
type scales; entrances assemble from depth (translate + scale +
rotateY, overshoot).

## Renderer

```bash
cd motion-template
python3 -m venv .venv && .venv/bin/pip install playwright
.venv/bin/python render.py                 # stills + 24fps MP4 (demo.mp4)
.venv/bin/python render.py --stills-only   # stills + determinism check
.venv/bin/python render.py --out my.mp4 --fps 24
```

Sequential headless Chromium (uses the Playwright-cached Chromium
binary if present), one page at a time: stills at t=0.35/0.65/0.9,
then the full frame sequence via `__setProgress(t)`, assembled with
ffmpeg to H.264 yuv420p. Resumable — existing frames in `frames/`
are skipped (delete them to force a re-render after a CONFIG
change). Retries each shot 3×. Waits for fonts and verifies the
CONFIG families actually loaded before every screenshot. JS errors
are collected and reported; zero is the bar. Results land in
`render-report.json`.

## Variation recipes (CONFIG swaps; instruments stay)

- **Product launch** — kicker = product line, title = product name,
  subline = tagline / date, chips = price / spec / CTA.
- **Event title** — kicker = series, title = event, subline =
  city / date, chips = venue / doors / tickets.
- **Stream overlay** — short title, chips = handle / schedule /
  goal; render `--fps 24` and loop the MP4, or drive
  `__setProgress` live from OBS browser source.
- **Chapter card** — kicker = "CHAPTER 04", title = chapter name,
  subline = one-line premise, chips = runtime / topic tags.
- **Stat reveal** — chips carry the counting stats ("32,900
  REPORTS"); title = the headline number's story.
- **Hierarchy diagram** — title = root node, chips = child nodes;
  the orbital rings read as the hierarchy field.
- **Quote card** — title = short quote (auto-fit handles length),
  subline = attribution, chips = source / date / context.

## Verification checklist

- [ ] View the three stills. Modern projected interface, or flat
      and dated? Fix flatness with material/motion, not more text.
- [ ] Every rendered word matches CONFIG exactly. Invented text,
      numbers, or names are defects. (HUD chrome readouts — T+,
      FRAME, ORBIT, SCAN — are derived from `t`, not content.)
- [ ] `ffprobe` the MP4: 1920×1080, 24fps, frame count =
      durationMs/1000×24, H.264 yuv420p.
- [ ] JS errors = 0 in `render-report.json`; fonts all `loaded`.
- [ ] Determinism: renderer shoots t=0.65 twice (with a detour to
      t=0.2) and compares hashes. Motion state is a pure function
      of `t`; Chromium's backdrop-blur raster can differ by ≤3/255
      per channel between visits, so PNG hashes may differ while
      pixels are visually identical — the report records both
      hashes honestly rather than claiming a byte match.
