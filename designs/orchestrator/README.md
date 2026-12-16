# Orchestrator — Fully Automate Claude course, absorbed native

Donor: "How to Fully Automate Your Video Editing with Claude (Full Course)"
(damQlMUf3Y8), transcript pasted by Dave 2026-12-14. Clean-room: patterns
only, no donor code, no community/package pitch.

## Instrument
`scene.html` — 18s, 7 chapters, pure function of t, `__setProgress(t)`,
`?t=`, `?clean`, `?v=vertical`, one CONFIG, green+gold obsidian, local
fonts. HUD chapter readout + ticks + live pipeline diagram
(INTAKE→ROUGH→AUDIO→GRADE→GFX→SFX→MUSIC→REVIEW→EXPORT, current step lit,
done steps gold). `render.py` resumable, stills-first, sequential,
load-aware; run with motion-template venv.

## Patterns absorbed
1. **System, not one skill** — 21 step-skills, orchestrator skill calls
   them in order. One bloated edit skill fails.
2. **Department project folders** — folder = department, master
   instructions load per session, separate context per agent.
3. **Skills scoped to project, not global** — load only where used.
4. **Rough cut on word timestamps** (WhisperX) — cuts at word
   boundaries; last-best-take; script-logic removal of outtakes/ums.
5. **Audio polish + grade as presets** — limiter/enhance calibrated;
   LUT/saturation/intensity baked; probe app changes, don't assume.
6. **Graphics plan/build/QA separate skills** — transparent one layer
   over A-roll; captions built as graphics, not app defaults.
7. **SFX taught, then automatic** — placement protocol + known library;
   synth-from-math pack; music under voice with options.
8. **Human review gate** — 80–90% first pass, voice notes at
   timestamps, 1–2 revision rounds.
9. **Export once** — researched settings locked in preset; no
   re-encode detours.
10. **Manual fix → bake into skill/preset** — reverse-engineer timeline
    + conversation so next video comes out first-try.
11. **Preset = taste baked** — frame-by-frame effect replication one by
    one; preset per style.
12. **Bridge self-reconnect** — never stuck on a disconnected bridge;
    reconnect/control end-to-end is part of the system docs.
13. **Sell the replacement** — positioning: dialed preset charged
    against years of editor cost saved. Candidate, Dave's call.

## Already ours
Orchestrator-over-skills = coach/lanes + skill library; department
folders = goal workspaces; bake-fix-into-skill = recursion doctrine;
preset-as-taste = locked looks/style cards; review gate = Dave Post/Hold;
export-once = declared export settings. New locks: word-timestamp bar
for rough cuts, graphics plan/build/QA as separate named steps,
bridge self-reconnect as a written system requirement, skills-scoped-
not-global as context hygiene.

## Receipts
scene.html md5 4fd4778efbd0b523a7c2d635041389a6 · render.py 6aba54a5…
10 stills both orientations, JS errors 0, fonts loaded.
MP4 landscape 1920×1080 18.000s 432f md5 becb62d1c966a73c61b0763650737ea0
MP4 vertical 1080×1920 18.000s 432f md5 2f0bcae3c1f7d1f7201b20407422c329
