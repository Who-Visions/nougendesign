# Edit Test — planted-test harness (native)

Absorbed clean-room from "I Let Meta Muse Edit My Video. It Did Not Go Well"
(CQDWOYqKWm0). Patterns only, no donor code.

## The pattern

Don't trust an editing lane on a vague brief. Plant known traps in the raw
footage, name each check, and grade the evidence:

1. **Brief** — professional editor, maximum engagement: cut mistakes and
   long pauses, callouts on important mentions, punch-ins.
2. **Test 1 · Pause** — deliberate dead air. Pass = gap gone, no clipped words.
3. **Test 2 · False start** — sentence messed up and restarted.
   Pass = heard exactly once.
4. **Test 3 · Callouts** — three named, countable callouts (free to start;
   17,700 → 25,000 subscribers; tutorial linked) plus a subscribe placement
   trap: on screen, not on the nose. Position is part of the test.
5. **Grade A–F** — audience judges by the checks, not vibes.
   Failure is useful too: a negative result saves the afternoon.

Commitment device: post whatever it gives, no fixes. That only works as
the *last* rung of the trust ladder — planted tests → real footage →
no-fix posting. Never skip rungs.

## Native mapping

- Our lanes get planted tests before trust: known pause, known duplicate,
  known callout list with expected timestamps/positions.
- Checks are named and countable in the brief, so verification is a
  checklist, not a vibe. Fresh verifier grades pass/fail per test.
- Grade card ships with the edit; a failed test names the rung the lane
  falls back to instead of silently shipping.

## Scene

`scene.html` — pure function of t, `__setProgress(t)`, `?t=`, `?clean`,
`?v=vertical`, one CONFIG (5 chapters, cards + timeline strip as data),
green+gold obsidian, local fonts. `render.py` resumable, stills-first,
sequential: stills t=0.10/0.30/0.50/0.70/0.90 both orientations +
24fps MP4s when load allows.
