# Motion Transition (native)

Clean-room absorption of the OBS **motion-effect** plugin pattern (Dave
ruling 2026-12-14: absorb / reverse / make native — no plugin code, no OBS).
Two instruments in one scene:

- **Motion transition** — animate all sources between a scene switch.
- **Motion filter** — animate one source to a destination along a path,
  forward and backward.

## FLIP rules

One `CONFIG` in `scene.html`: `scenes.A.els[]` and `scenes.B.els[]`, each
element `{id, rect:[x,y,w,h]}` in normalized stage coordinates (so the same
CONFIG renders 1920×1080 and 1080×1920).

1. **Matched id in both scenes** → FLIP interpolation: rect lerps A→B.
   Per-axis acceleration curves (`CONFIG.easing.x/y/w/h`) — motion-effect's
   "different acceleration on x-axis & y-axis" curve-path trick. Demo:
   x `easeInOutCubic`, y `easeOutBackSoft` (slight overshoot settle),
   w/h `easeInOutQuad`. Named easings only, never whole-scene fades.
2. **Only in previous scene** → zoom out (scale 1→0.55) + fade.
3. **Only in next scene** → zoom in (scale 0.55→1, `easeOutExpo`) + fade.
4. **Hero element** (`CONFIG.hero.id`) → motion-filter mode: its center
   travels a cubic Bézier from scene-A center to scene-B center through
   `hero.bezier.p1/p2` control points (normalized). The dashed gold path
   is drawn on stage so the curve is auditable in stills.
5. **Forward / backward** — timeline phases hold A → morph A→B → hold B →
   morph back B→A → hold A. One morph parameter `u(t)` drives everything;
   backward is the same function reversed, so paths retrace exactly.

Restrictions from the plugin, designed out: no bounding-box mode to set
(rects are explicit), same id may appear once per scene by construction
(id-keyed maps), no hotkeys (t is the trigger).

## Determinism

Pure `f(t)`: `window.__setProgress(t)`, `?t=`, `?clean` hides HUD.
Seeded RNG only (mulberry32), local fonts (`fonts/`), no CDN, no
`Math.random`. Seek any t, get the same frame — preview = render.

## Demo

NOU DESK → KAEDRA layout morph: anchor (hero, Bézier arc), lower third,
bug, ticker, clock FLIP; weather card only-A zooms out; fun-meter only-B
zooms in. 7 s at 24 fps, both orientations.

## Render

```
~/workspace/your_files/motion-template/.venv/bin/python render.py
```
Stills at t=0.05/0.30/0.55/0.78 per orientation, then frame sequence →
H.264 yuv420p MP4 (`demo-landscape.mp4`, `demo-vertical.mp4`). Resumable
(existing frames skipped), font-load verified, JS errors reported in
`render-report.json` — zero is the bar.

## Use

Chair toss visual: desk layout morphs Nou→Kaedra as the toss lands.
Retarget by editing CONFIG rects only. Compose with transition-table
(which transition fires) and source-switcher (when scenes rotate).
