# Four-Shifts Hard Gates (second pass, odOBInNTGJA re-drop 2026-12-14)

`four_shifts_gates.py` — doctrine as code. Run: `python3 four_shifts_gates.py`
(exit 0 = all pass). **20/20 pass** at build, negative controls included:
every gate is proven to fail on the bad input, not just pass on the good.

| Gate | Rule | Fails when |
|---|---|---|
| Taste | why-flashy + which-style-serves declared; take rationale ≥2 of conviction/context-fit/pacing | flashy with no why; thin rationale; last-take pattern pick with no taste override note |
| Grunt | automation claimed == actual; only pattern-detectable work automated; human polish step exists | claimed≠actual; taste polish / take choice / music choice automated; no human polish |
| Editor's eye | notes carry whats_working, eye_path, music_when, felt, apply_next; ≥3 underneath skills named (design/pacing/sound/storytelling/psychology) | any field missing/thin; underneath <3 |
| Build the fix | friction named, repeats ≥2, existing fix checked first, spec + verification named | one-off friction; unchecked existing fix; no spec/verify |
| Ladder | classify(technical, taste): neither→replaced, technical-only→struggles, taste-only→direct lanes, both→faster/moat | claimed rung ≠ actual (inflated claim) |
| Scene parity | instrument CONFIG counts == claimed (takes 5, grunt 5, eye 4, underneath 5, chapters 5) | scene drifts from claimed shape |

Mapping: taste = Dave's rulings (why-flashy is his call, take two is his ear);
grunt = the lanes (pattern work only, claimed==actual receipts); editor's eye
notes ride every project; repeated friction in any lane becomes a build-fix
entry before it becomes a habit. Gates import cleanly (`gate_taste`,
`gate_grunt`, `gate_eye`, `gate_build_fix`, `gate_ladder`, `classify`) for
splice/render preflight use.
