# Universal Motion-Graphics Scene Template — proof build

Dave pasted the template 2026-12-14; this is the working, rendered proof.
Spec as pasted: [PROMPT.md](PROMPT.md).

## Files

- `scene.html` — single self-contained scene, 1920×1080, deterministic.
  All motion is a pure function of `t` in [0,1]. `window.__setProgress(t)`
  scrubs; `?t=0.5` opens at a progress point; `?clean` hides the scrub UI.
- `render.py` — sequential headless renderer (see below).
- `stills/still-t0.35.png`, `still-t0.65.png`, `still-t0.90.png` — mid-motion stills.
- `frames/frame-0000.png` … `frame-0143.png` — 24fps frame sequence.
- `scene.mp4` — assembled H.264 video.

## Retarget via CONFIG

Open `scene.html`, edit the one `CONFIG` object at the top of the script —
that is the only customization step:

```js
const CONFIG = {
  kicker:   "NOUGEN NEWS",
  title:    "EIGHT TROPHIES",
  subline:  "GTA VI TAKES GAME OF THE YEAR",
  chips:    ["31 CATEGORIES", "VERIFIED LIVE", "GAME AWARDS"],
  colors:   { bg:"#050505", accent:"#7C3AED", accent2:"#A855F7",
              hot:"#39FF14", ink:"#F5F0FF", dim:"#9A93AD" },
  fonts:    { display:"Noto Sans", secondary:"Noto Sans", mono:"Noto Sans Mono" },
  durationMs: 6000,
  particleCount: 130
};
```

Content, palette, fonts, duration, and particle count all derive from
CONFIG. The eight instruments (text animator, trim paths, repeater, track
matte, physical bloom, expressions, adjustment pass, graph easing — labeled
in mono HUD chips on screen) and the material system (frosted panel,
volumetric light field, perspective floor, counter-rotating HUD rings,
living chrome) stay put. Swap CONFIG to retarget: product launch, event
title, stream overlay, chapter card, stat reveal, quote card.

Proof CONFIG notes: palette honors Dave's locks — purple grade with signal
green `#39FF14` as the sparing `hot` highlight (replacing the template's
amber). This does not lock style tokens; Dave's taste-board pick is still
pending.

**Font substitution:** the template's Unbounded / Chakra Petch / JetBrains
Mono are not installed on this box and there is no CDN at render time, so
the proof uses installed system fonts — display/secondary "Noto Sans"
(bold, wide-tracked), mono "Noto Sans Mono". `CONFIG.fonts` stays swappable;
install the template families and change three strings to use them.

## Render

```bash
python3 render.py --stills          # t=0.35 / 0.65 / 0.9 PNGs
python3 render.py --frames --mp4    # 144 frames @24fps + scene.mp4
python3 render.py --all             # everything
python3 render.py --all --force     # re-render even if files exist
```

Resumable: existing stills/frames are skipped; a retry only re-shoots what
is missing. One page at a time; generous timeouts; whole-batch retry.

Renderer note for this box: Chrome (`/opt/meta-chromium/chrome`) only
starts through the sandbox launcher `/opt/hatch/bin/hatch-chromium-sandbox`
with the WebGL domain-policy file and its sha256, and plain
`--screenshot`/`--dump-dom` produce no output. So `render.py` drives Chrome
over CDP (`--remote-debugging-pipe`) from a small embedded Node driver:
load `scene.html?clean` once, wait for `document.fonts.ready`, then per
frame call `window.__setProgress(t)` and `Page.captureScreenshot`. JS
errors and font checks are read from the page's `#__diag` node and printed
as `DIAG …` lines. Requires `node` and `ffmpeg` on PATH.

## Verification (2026-12-14 proof render)

- **JS errors: 0** (`DIAG errors=0 []`, start and end of render).
- **Fonts verified loaded:** `Noto Sans=true; Noto Sans=true; Noto Sans Mono=true`
  via `document.fonts.check`, after `document.fonts.ready`.
- **Words checked against CONFIG:** kicker, title, subline, and all three
  chips render exactly as configured. Only extra on-screen text is the
  instrument HUD labels and t-counting readouts (clock, %, side rails).
- **Stills viewed:** t=0.35 shows per-character spring stagger mid-flight
  ("EIGHT T R…" assembling), trim-path ring partially drawn, repeater
  burst pulsing; t=0.65 title settled, subline revealed through the track
  matte, chips staggering in; t=0.9 fully assembled with secondary motion
  still live (rings, particles, sweep, readouts). Reads as a modern
  projected interface — frosted panel over volumetric purple field,
  signal-green accents, bloom stack on solid ink type — not flat poster
  type. Honest shortfalls: the perspective floor grid is subtle (mostly
  visible right of the panel) and the panel's right side carries a strong
  purple wash from the light field behind it.
- **Determinism spot-check:** re-rendering the stills with `--force`
  produced byte-identical file sizes (1,236,017 / 1,352,762 / 1,363,327 B).
- **Video (ffprobe):** `h264`, 1920×1080, `yuv420p`, 24/1 fps,
  144 frames, duration 6.000s, 1,539,001 bytes.
