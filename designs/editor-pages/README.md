# Editor Pages — Top 5 Free Editors, reversed native

Donor: "Top 5 Best Free Video Editing Software for YouTube (2026)"
(youtu.be/jKyiKAe6Eow), transcript pasted by Dave 2026-12-14.
Clean-room: patterns only, no install pitch, no donor code/assets.

15s countdown #5→#1, pure function of t (`__setProgress(t)`,
`?t=`, `?clean`, `?v=vertical`), one CONFIG, green+gold obsidian,
local fonts, HUD rank/name/signature + progress ticks.

## Signature gestures → native mapping

| Rank | Editor | Signature gesture (donor) | Native form |
|---|---|---|---|
| 5 | VSDC | Motion tracking; launch capture modes (blank/slideshow/import/video/screen capture) | Track box follows subject with lag on a sine path, trail dots; capture-mode chips cycle. Tracking = CONFIG path + lag; capture modes = source-type enum chips. |
| 4 | OpenShot | Unlimited layers; drag transition onto clip end, overlap second clip, drag edges to size | Layer stack grows (∞ label); transition chip drags to clip end, CLIP B overlaps, OVERLAP SET. Layers = unbounded CONFIG track list; transition = overlap op with edge-resize. |
| 3 | Shotcut | Overlap clip ends = crossfade, no menu; compositing/blending modes | CLIP B slides over A, dashed crossfade region; blend-mode chips cycle. Gesture-as-op: overlap duration IS the transition — same as our splice overlap/fade data. |
| 2 | Kdenlive | Customizable layout, light/dark themes, multitrack | Panels rearrange (bin/preview/effects/timeline), theme flips green→gold, multitrack bars. Layout = CONFIG panel rects; theme = token swap. |
| 1 | DaVinci Resolve | Page workflow Edit/Fusion/Color/Fairlight/Deliver; barn-door transition drag + edge resize; free 4K, no watermark | Page tabs switch: barn-door wipe, Fusion node graph, color wheels, Fairlight meters, Deliver export bar + NO WATERMARK ✓. Pages = lanes in our stack (edit/fx/grade/audio/deliver as separate CONFIG surfaces). |

## Doctrine harvested

- **Pages = lanes.** Resolve's page split is our lane split: one
  surface per job, state carries across pages, never one mega-UI.
- **Gestures = CONFIG ops.** Overlap-to-crossfade and
  drag-transition-to-end are both "transition as overlap data" —
  duration lives in the overlap, not a menu. Our splice fades
  already work this way; keep it.
- **No-watermark 4K is the qualifying bar** the donor used
  (no branded watermark, no time limit, HD–4K export). Our
  renders meet it by construction — say so in deliverables.
- Bonus picks (iMovie/Blender VSE/Clipchamp) noted, not built:
  Clipchamp's watermark-gated export is the anti-pattern.

## Render

`~/workspace/your_files/motion-template/.venv/bin/python render.py`
(stills-first `--stills-only`, resumable frames, sequential,
load-aware). Stills at slice mids t=0.10/0.30/0.50/0.70/0.90.
