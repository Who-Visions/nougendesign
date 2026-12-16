# Plan-First Ad — native instrument

Clean-room absorption of the ChatGPT + CapCut ad tutorial (RAPOrFZmtpU).
No plugin, no install pitch — the workflow patterns, native.

`scene.html` — pure function of t, `__setProgress(t)`, `?t=`, `?clean`,
`?v=vertical`, one CONFIG, green+gold obsidian, local fonts.
18s, 6 chapters: PLAN → REFERENCE SHEET → FIVE SCENES → EDIT BRIEF →
FIX PASS → SKILL SAVED. `render.py` resumable, stills-first,
sequential, load-aware (motion-template venv).

## Pattern mapping

| Tutorial pattern | Native form |
|---|---|
| Plan before making anything; approve model/resolution first | Chapter 1 gate: plan card + approval chips + stamp; nothing renders before the plan is checked |
| Product reference sheet, 3 views, plain background, soft light | Chapter 2 sheet; plain bg so only the product carries into scenes |
| Detailed feature description repeated verbatim every scene prompt | `CONFIG.product.features` — one description string, reused; unnamed features are the ones that drift |
| NO text inside generated video | Hard rule in footer + chapter 3; all text is an edit-layer track, editable forever |
| Scenes start mid-action on first frame; 3 quick handheld shots + sound line | Scene cards carry MID-ACTION badge, 3 shot ticks, sound line per scene |
| Edit brief written like to a real editor | Chapter 4 tracks: order, VO over cuts, music under + fade last 1.5s, simple transitions, hook 0–2.5s, CTA last 3s, captions 2–4 words lower third |
| Caption fix pass: remove boxes, +20%, flicker gaps | Chapter 5 before/after |
| Hand-fix quicker than describing (drag hook to top third) | Chapter 5 after-state; doctrine: if dragging is faster than the sentence, drag |
| Save fixed style as a skill for next video | Chapter 6 `caption-style` card; the fix is inherited, never re-explained |

## Doctrine locks

- **Plan is a gate, not a courtesy.** Model/resolution/scene order approved
  before generation spend.
- **Sheet before scenes.** Consistency is solved once, upstream — never
  patched per scene.
- **Verbatim description.** The product/character description string is
  data, repeated exactly; paraphrase = drift.
- **Text never bakes into generated video.** Baked text is uneditable;
  edit-layer text is a track.
- **Mid-action first frame** for social scenes; sound line written into
  the scene prompt, not added later.
- **Fix → skill.** Every manual fix that will recur gets saved as named
  style/skill data before the job closes.

## Retarget

Edit CONFIG only: product name/features, plan steps, scenes, tracks.
Chapter structure and HUD follow the data.
