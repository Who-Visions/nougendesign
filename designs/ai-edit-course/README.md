# AI Edit Course — native instrument (repeat pass)

Donor: Nick, "AI Video Editing 1 Hour Course" (youtube 5C_l4yBFeq8),
full transcript pasted by Dave 2026-12-14. First pass Dec 12 landed
doctrine + `ai_edit_invariants.py` 38/38 gates. This repeat pass does
NOT dedupe — it deepens: the whole course as one 18s, 9-chapter
deterministic scene (`scene.html`, pure function of t,
`__setProgress(t)` / `?t=` / `?clean` / `?v=vertical`, one CONFIG,
green+gold obsidian, local fonts, seeded, named easings).

## Chapters
1. **Four quadrants** — face/faceless × short/long, our lanes plotted
   (Nou shorts/GTA Nuke, Midnight, outage short, editions/Rhea).
2. **Motion library wall** — 24 named templates, claimed == actual.
3. **VAD cut** — waveform segments; mistake segment shrinks out under
   the guideline (said it twice / said "screwed up").
4. **Style recreate** — compare-wipe source frame vs rebuild; measure
   positions/fonts/colors/timing, then diverge into taste.
5. **Selection is cheap** — 30 font/color pairings generated parallel,
   human pick highlighted (GEOMETRIC).
6. **50-template fan-out** — 5 agents × 10, one style anchor.
7. **Consolidate + bench** — do once → fix → skill → benchmark loop,
   run times halving toward wall-clock (45.8s … 11.4s).
8. **Compute lanes** — neocloud $0.20–0.50/short, VPS ~$64/mo,
   local $0 but blocks recording.
9. **Perception of effort** — crowd zags to slop, zig line climbs;
   effort scarce = moat (49 books/2 weeks > flashy intro).

## Already ours (Dec 12 pass, still standing)
Quadrant declared first; template-library claimed==actual; style
anchor 3–4 pixel-measured then taste divergence (identical copy
fails); selection-cheap batches ≥8 human picks; VAD cuts +
mistake-filter as data; do-once→fix→consolidate→benchmark ≤50%
gates hold; compute lane/cost declared; publishing manual default.
Gates: `ai_edit_invariants.py` 38/38.

## New / deepened this pass
- The course itself is now a playable instrument: every chapter is
  CONFIG data (quadrants, templates, pairings, agents, bench times,
  compute bars) — retarget by editing CONFIG only.
- FDE (forward-deployed editor) + perception-of-effort remain Dave
  candidates from Dec 12 — chapter 9 visualizes, does not lock.
- Publishing-automation caution reinforced: manual default stands
  (platform slop-block risk named in transcript).

## Render
`~/workspace/your_files/motion-template/.venv/bin/python render.py`
(stills-first `--stills-only`, resumable frames, sequential,
load-aware). Stills at chapter mids t=.072/.294/.517/.739/.961,
both orientations. JS errors 0, fonts verified loaded.
