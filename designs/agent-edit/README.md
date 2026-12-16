# Agent Edit — native instrument

Clean-room absorption of the CapCut AI-editor walkthrough
(YouTube D-aVSINtnWQ, transcript pasted by Dave 2026-12-14). No donor
code, no CapCut install: the patterns, rebuilt as house instruments.

Demo: a timeline assembling itself op by op. Each plain sentence is a
CONFIG edit op; the HUD types the prompt, the tracks obey. Pure
function of t (`__setProgress(t)`, `?t=`, `?clean`, `?v=vertical`),
one CONFIG, green+gold obsidian, local fonts, seeded/deterministic,
named easings (easeOutExpo / easeInCubic / spring). 14s, both
orientations. `render.py` resumable, stills-first, sequential.

## Pattern mapping — donor → native

| Donor pattern | Native equivalent |
|---|---|
| Character sheet front/back/face, one image, reused every episode | Locked anchor sheets (Nou/Kaedra/Rhea) riding in every render call — reference-before-render, already doctrine |
| State-variant sheet derived from the sheet (tired Benny) | Variant derivation from the locked sheet, never a fresh prompt-only person; identity holds, state changes |
| Prop sheets (the mug), logo from sheet | Prop/brand reference set per series; cover/end-card art derived from the same anchors |
| One wide environment shot, whole room | One wide master plate per location; scenes crop/move inside it instead of regenerating geography |
| Day-card backgrounds: props at sides, middle empty | Title-card template: frame dressing at edges, center reserved for type; stat under title |
| Multi-shot video prompt, shots held longer than needed | Generate long, cut to narration: handles on every clip are cut room, not waste |
| Character noises only, never talks over narrator | Scene audio is texture; voice lane owns speech. Chair chunks own-voice, B-roll never speaks over Nou |
| Day cards exact-first-frame, no sound | First-frame-locked card renders, silent by design; type animates over a still world |
| Agent timeline by plain sentences | **CONFIG edit ops** — the sentence is the interface, the op list is the receipt (this instrument) |
| Story-order layout in one prompt | Rundown-as-data: segment order declared once, splice obeys; living rundown evolves the list |
| Silence/false-start cut, natural pauses kept | VAD/whisper-timestamp cut with pause floor: cut dead air between paragraphs, never inside one |
| Moment-keep list, name the jokes | Keep-list is explicit data; "make it shorter" is banned as an instruction — name what survives |
| Volume described: duck music under voice | Ducking curve derived from voice envelope (scale-to-sound / loudness-meter siblings), stated in LUFS not vibes |
| Caption batch style, delete over intro/cards | Caption-track instrument: one style token set, exclusion zones declared (intro, cards, lower thirds) |
| Word-timed hook text | Karaoke/kinetic type from whisper word timestamps, subordinate to hero type in shorts |
| Escalating stat (168 hours > day seven) | Title cards carry the worsening number, not the calendar label |
| Label + arrow sync fade | Label/arrow as one CONFIG event, same enter/exit — lower-thirds instrument owns the trigger |
| SFX list placed on moments | Named SFX layer as data (pop/thock/boing at timestamps), never filler |
| Reusable end card from logo | End card is a series asset, built once from anchors, reused verbatim |
| AI extend from last frame, same framing | Last-frame continuation: fix missing seconds, never regenerate the scene; framing lock is the point |
| Noise/echo/loudness voice cleanup toggles | Measured chain: loudnorm two-pass to target, denoise named per defect, verified by meter not ear alone |

## Already ours vs new

Already ours: locked sheets/reference-before-render, storyboard-first,
whisper word timestamps, kinetic hook type, caption track, lower
thirds as data+trigger, loudness measurement, reusable covers/end
cards, fix-only-the-named-shot.

New locks from this donor:
- **Keep-list over length target.** An edit instruction names moments
  to keep; a bare duration goal is not an edit. (Op 03 dims non-keep
  clips instead of deleting blind.)
- **Handles by generation.** Shots generated longer than the cut needs;
  narration decides the trim. Applies to B-roll pulls too: pull long.
- **Pause floor.** Silence cutting preserves intra-paragraph pauses;
  rushed narration is a failed cut even if shorter.
- **Escalating stat on cards.** The number that gets worse beats the
  ordinal label.
- **Extend, don't regenerate.** Missing tail seconds come from
  last-frame continuation with framing lock; a regenerated scene is a
  different shot and breaks the joke timing.
- **Caption exclusion zones** declared up front (intro/cards), not
  cleaned up after.

## Retarget

Edit CONFIG only: `ops[]` prompts/times, `tracks[]` clips, `hook`,
`stat`. A real edit session = a longer ops list; each op must name
its track effect. Render: `~/workspace/your_files/motion-template/.venv/bin/python render.py [--stills-only]`.
