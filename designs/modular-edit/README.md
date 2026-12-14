# Modular Edit — Claude video-editing workflow, absorbed native

Donor: "The #1 Claude Video Editing Workflow Just Dropped"
(youtube.com/watch?v=EYzW3slyG24, transcript pasted by Dave
2026-12-14). Clean-room: patterns only, no donor code/assets.

## Doctrine: NEVER ONE-GO

The first edit is never the final one, so the workflow is modular
and every change lands at the **lowest possible level** — timing
before graphics exist, storyboard stills before frames render, one
beat re-renders alone, notes batch-apply, sound curated before it
touches the edit. Iterating at the top of the stack is the black
hole; iterating at the bottom is cheap.

## The 7 chapters (18s demo, pure t, one CONFIG)

1. **SETUP** — folders `raw/ references/ b-roll/ final/` + creative
   direction and named references up front.
2. **ROUGH CUT ∥ STORYBOARD** — parallel lanes: Lane A locks timing
   (dead air/filler out, manual trim player, lip-sync/clap check)
   while Lane B storyboards beats as stills tied to words
   (53 beats / 10 min in the donor). Approve stills **before frames
   exist**; trims don't break the board because beats hang on words.
3. **EDIT PER-BEAT** — every beat is its own clip; "beat 28 too
   muddy" re-renders beat 28 only, 52 untouched. Never the whole
   20-minute video.
4. **VERIFY + NOTES** — a fresh subagent that didn't build it checks
   rendered frames; notes pinned at the exact second, batch-applied
   on the human's word; notes use real editing terms (catalog
   vocabulary), not vibes.
5. **SOUND CURATION** — curated library, yay/nay player, keep 10–15.
   Hundreds of sounds in = junk out; generated SFX uncurated = junk.
6. **RENDER** — hardware-aware: "check my hardware, research the
   best path" in the prompt every time; CPU-only hours-for-45s is
   refused, GPU path researched not assumed.
7. **TEMPLATE ↑** — every run upgrades the template (v1→v2…);
   recolor variants = trial-reel fan (5 recolors, same body);
   hook A/B/C over an untouched body, winner promoted.

## Already ours vs new

Already ours: storyboard stills before render (outage short),
per-beat/per-chunk splice with dynamic tosses (desk), fresh-eye
frame review, resumable sequential renderers, template library
(motion-template + instruments), hook variants thinking.
New locks from this pass: **timing-lock lane runs parallel to
storyboard** (not sequential), **approve-stills gate is explicit**
before any frame renders, **per-beat clip = unit of re-render**
named as doctrine, **notes-at-exact-second batch-apply** (collect
first, apply on word — never drip-edit), **sound yay/nay curation
player** keeping 10–15, **hardware-research line in every render
prompt**, **template version increments every run** as a ritual,
recolor fan for trial reels.

## Files

- `scene.html` — single self-contained, pure function of t,
  `__setProgress(t)`, `?t=`, `?clean`, `?v=vertical`, one CONFIG,
  green+gold obsidian, local fonts, seeded (no Math.random).
- `render.py` — resumable, stills-first, sequential; 24fps H.264
  yuv420p both orientations; fonts verified, JS errors collected.
  Run: `~/workspace/your_files/motion-template/.venv/bin/python render.py`
- `demo-landscape.mp4` 1920×1080 · `demo-vertical.mp4` 1080×1920,
  18.000s, 432 frames each.
