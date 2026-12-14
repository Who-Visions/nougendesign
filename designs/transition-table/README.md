# Transition Table — native instrument

Clean-room absorption of the OBS **Transition Table** pattern (per
scene-pair transition overrides, inspired by Transition Matrix).
No plugin code. Dave's ruling 2026-12-14: absorb, reverse, make
native — never OBS install.

Lineage: **Transition Matrix** (discontinued prototype) → **Transition
Table** → this native resolver. The Matrix prototype's reviewer bugs —
sometimes randomly deferring to the default transition, overrides
hit-or-miss — are fixed here by determinism plus rule-fired logging:
same inputs always resolve identically, and every resolution is logged
(`table.log`, optional `config.onResolve`) with tier and rule, default
tier included. The demo HUD names the rule that fired on every leg;
tests assert logging across every precedence tier.

The plugin's known bug — a deleted transition ("Stinger 2") left
stale references that broke overrides silently — is designed out:
every scene/transition reference is validated up front, and unknown
refs are an explicit error list. Resolution never silently falls
back past a broken rule.

## Files

- `transition-table.js` — reusable resolver library. Pure functions,
  no DOM. Node (`require`) and browser (`window.TransitionTable`).
- `test.js` — unit checks: `node test.js` (20 checks).
- `scene.html` — deterministic demo: matrix grid (NOU DESK / KAEDRA /
  DAVID / RHEA / B-ROLL) lighting cell-by-cell as a scripted sequence
  plays, preview pane animating the resolved transition, HUD naming
  the rule that fired + duration. `__setProgress(t)`, `?t=0.5`,
  `?clean`, `?v=vertical`. One CONFIG object is the only
  customization step.
- `render.py` — resumable headless renderer: stills t=0.35/0.65/0.9
  + 24fps H.264 yuv420p MP4, both orientations, font verification,
  JS errors reported (zero is the bar).
  Run: `~/workspace/your_files/motion-template/.venv/bin/python render.py`
  (`MOTION_CHROMIUM` overrides the Chromium path.)

## Rule authoring

```js
const { createTransitionTable } = require('./transition-table.js');
const table = createTransitionTable({
  scenes: ['NOU DESK', 'KAEDRA', 'DAVID', 'RHEA', 'B-ROLL'],
  rules: [
    { from: 'NOU DESK', to: 'KAEDRA', transition: 'whip',    durationMs: 450 },
    { from: 'KAEDRA',   to: 'Any',    transition: 'fade',    durationMs: 600 },
    { from: 'Any',      to: 'RHEA',   transition: 'stinger', durationMs: 900 },
    { from: 'DAVID',    to: 'RHEA',   transition: 'cut',     durationMs: 0   },
    { from: 'Any',      to: 'Any',    transition: 'flash',   durationMs: 300 },
  ],
  default: { transition: 'fade', durationMs: 500 },
});
table.resolve('NOU DESK', 'RHEA');
// { transition:'stinger', durationMs:900, tier:'any-to', rule:{...} }
table.matrix(); // full resolved matrix[from][to]
```

Built-in transitions: `fade`, `whip`, `flash`, `stinger`, `cut`.
Pass `transitions: [...]` to use a custom registry — rules naming a
transition outside the registry are validation errors (that's the
stale-reference trap, caught at build time).

Validation (`validateTable(config)` → error string list, empty =
valid; `createTransitionTable` throws with the full list):

- unknown `from`/`to` scene (not in `scenes`, not `'Any'`)
- unknown transition name
- duplicate rule for the same pair (later rule would be dead)
- `cut` with `durationMs !== 0`; non-cut with `durationMs === 0`
- missing `default`; `'Any'` used as a scene id; duplicate scenes

`resolve()` on an unknown scene throws — no silent fallback, ever.

## Precedence

Highest first:

1. **exact** — `from === A && to === B`
2. **from-any** — `from === A && to === 'Any'` (leaving A, anywhere)
3. **any-to** — `from === 'Any' && to === B` (entering B, from anywhere)
4. **any-any** — `from === 'Any' && to === 'Any'`
5. **default** — table default

Demo sequence exercises four tiers: NOU→KAEDRA whip (exact),
KAEDRA→DAVID fade (from-any), DAVID→RHEA cut (exact, beats the
Any→RHEA stinger), RHEA→B-ROLL flash (any-any), B-ROLL→NOU flash
(any-any), NOU→RHEA stinger (any-to).

## Integration with the source-switcher instrument

The source-switcher (`~/workspace/your_files/source-switcher/`)
decides **when** to switch (time / media-ended / cue conditions,
between-pause). The transition table decides **how** each switch
looks. Wire them by asking the table at every switch event:

```js
const res = table.resolve(currentScene, nextScene);
// hand res.transition + res.durationMs to the switcher's
// transition renderer for this one switch
```

Author rules once per show (desk grammar: whip into chairs, stinger
into Rhea, cut out of grave weather, flash for B-roll) and every
rotation inherits them. If a scene or transition is renamed/deleted,
validation fails at build time with the stale refs named — fix the
table, never ship a silent fallback.
