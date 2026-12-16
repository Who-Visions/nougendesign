# FX Stack — deterministic filter-chain instrument

Clean-room absorption of the StreamFX / FreeFX filter-suite pattern
(blur, color grading, chroma/luma key, SDF effects, masks, mirror,
custom-shader-style displacement) into the NouGen render stack.
No plugin code. Dave's ruling 2026-12-14: absorb, reverse, make native.

One CONFIG object in `scene.html` is the only customization step.
Motion is a pure function of `t`; `window.__setProgress(t)`,
`?t=0.5`, `?clean`, `?v=1` for 1080×1920 (default 1920×1080).
Local fonts only, seeded everything, named easings, no
`feTurbulence`, no `Math.random` in the render path.

## The chain

`CONFIG.filters[]` applies **in order** to the source card. Filter *i*
starts at `chainStartMs + i*staggerMs` and ramps strength 0 → 1 over
its `animateInMs` (easeOutExpo), so the viewer sees each filter's
contribution land. The HUD lists the stack with per-filter
BYPASS/ON pill, live highlight while animating, and strength bar.
A before/after wipe sweeps the card (smoothstep) so raw vs chained
is always comparable. `enabled:false` is a permanent bypass — the
filter contributes nothing to the chain string (unit-checked).

| type | execution | params |
|---|---|---|
| `color-grade` | CSS `saturate/contrast/brightness/hue-rotate` | `saturate, contrast, brightness, hueDeg` |
| `blur` | CSS `blur()` (gaussian) | `radiusPx` |
| `sharpen` | SVG `feConvolveMatrix`, kernel lerped identity → sharpen | `amount` |
| `chroma-key` | SVG `feColorMatrix`: alpha = 1 − s·(2.4G − 2.4R − 1.2B + 0.1), spill desaturates greens | `key:[r,g,b], spill` |
| `luma-key` | SVG `feColorMatrix`: alpha floor from luminance | `floor` |
| `displacement` | SVG `feDisplacementMap` over a seeded value-noise canvas map (`feImage`) | `scalePx` |
| `sdf-glow` | layered `drop-shadow` (tight + wide) off the alpha edge | `radiusPx, color` |
| `mask` | `clip-path: inset(... round ...)` | `insetPct, radiusPx` |
| `mirror` | `scaleX` 1 → −1 on damped spring | `axis` |

Chain authoring notes:

- **Order is the effect.** Grade before key changes what the key sees;
  blur before sharpen is a poor-man's detail pass; displacement after
  key fringes the matte edge. The demo order is deliberate.
- Strength is a ramp, not a switch — every param interpolates from
  identity, so any `t` is a valid still.
- The demo card's sky is chroma green on purpose: stage 04 keys it
  clear and the stage backdrop shows through the card.

## Performance — filter cost order

Cheapest → most expensive in headless Chromium raster:
color-grade (per-pixel matrix, GPU-ish) < mask/clip < mirror
(transform) < blur (radius²) < sharpen (3×3 convolve) <
chroma/luma key (full-frame matrix) < sdf-glow (two drop-shadow
blurs) < displacement (per-pixel fetch). Put cheap structural
filters early, keep at most one big-radius blur/glow in a chain,
and never stack displacement under a second displacement.
Backdrop-filter was removed from the HUD for render speed — the
frosted look is baked into the gradient (same lesson as the
now-playing tracker lane).

## Sibling, not duplicate

3D transform is absorbed separately at `../3d-transform/`
(perspective planes, keystone). StreamFX bundles it; we keep the
instruments separate and compose them in a scene when needed.

## Render

```
../motion-template/.venv/bin/python render.py [--stills-only]
```

Sequential headless Chromium, resumable frames, 3× retry, font
verification before screenshots, JS errors reported (zero is the
bar). Stills: one per filter stage (landscape) + t 0.35/0.65/0.9
(vertical). Videos: 24 fps H.264 yuv420p, both orientations.
Chain-math unit checks (strength vs exact easeOutExpo arithmetic,
stage order in the composed filter string, disabled-filter bypass,
wipe endpoints) run in-page and are reported in
`render-report.json`.
