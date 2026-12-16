#!/usr/bin/env node
/* Unit checks for transition-table.js — precedence + stale-ref
 * validation. Run: node test.js ; exit 0 = all pass. */
'use strict';
const assert = require('assert');
const { createTransitionTable, validateTable } = require('./transition-table.js');

let pass = 0, fail = 0;
function check(name, fn) {
  try { fn(); pass++; console.log('ok   ' + name); }
  catch (e) { fail++; console.log('FAIL ' + name + ' — ' + e.message); }
}

const base = {
  scenes: ['NOU DESK', 'KAEDRA', 'DAVID', 'RHEA', 'B-ROLL'],
  rules: [
    { from: 'NOU DESK', to: 'KAEDRA', transition: 'whip', durationMs: 450 },
    { from: 'KAEDRA', to: 'Any', transition: 'fade', durationMs: 600 },
    { from: 'Any', to: 'RHEA', transition: 'stinger', durationMs: 900 },
    { from: 'Any', to: 'Any', transition: 'flash', durationMs: 300 },
    { from: 'DAVID', to: 'RHEA', transition: 'cut', durationMs: 0 },
  ],
  default: { transition: 'fade', durationMs: 500 },
};
const table = createTransitionTable(base);

/* --- precedence --- */
check('exact pair beats all', () => {
  const r = table.resolve('NOU DESK', 'KAEDRA');
  assert.strictEqual(r.transition, 'whip'); assert.strictEqual(r.tier, 'exact');
  assert.strictEqual(r.durationMs, 450);
});
check('exact cut beats any-to stinger', () => {
  const r = table.resolve('DAVID', 'RHEA');
  assert.strictEqual(r.transition, 'cut'); assert.strictEqual(r.tier, 'exact');
  assert.strictEqual(r.durationMs, 0);
});
check('from->Any beats Any->to and Any->Any', () => {
  const r = table.resolve('KAEDRA', 'RHEA'); // KAEDRA->Any fade vs Any->RHEA stinger
  assert.strictEqual(r.transition, 'fade'); assert.strictEqual(r.tier, 'from-any');
});
check('Any->to beats Any->Any', () => {
  const r = table.resolve('NOU DESK', 'RHEA');
  assert.strictEqual(r.transition, 'stinger'); assert.strictEqual(r.tier, 'any-to');
});
check('Any->Any beats default', () => {
  const r = table.resolve('B-ROLL', 'DAVID');
  assert.strictEqual(r.transition, 'flash'); assert.strictEqual(r.tier, 'any-any');
});
check('default when no rule matches', () => {
  const t2 = createTransitionTable({
    scenes: ['A', 'B'], rules: [], default: { transition: 'fade', durationMs: 500 } });
  const r = t2.resolve('A', 'B');
  assert.strictEqual(r.transition, 'fade'); assert.strictEqual(r.tier, 'default');
  assert.strictEqual(r.rule, null);
});
check('self-transition resolves', () => {
  const r = table.resolve('KAEDRA', 'KAEDRA');
  assert.strictEqual(r.tier, 'from-any');
});
check('matrix covers every pair', () => {
  const m = table.matrix();
  assert.strictEqual(Object.keys(m).length, 5);
  for (const f of base.scenes) assert.strictEqual(Object.keys(m[f]).length, 5);
  assert.strictEqual(m['NOU DESK']['KAEDRA'].transition, 'whip');
});

/* --- stale references fail loud (the Stinger 2 bug) --- */
check('stale transition ref is an explicit error', () => {
  const errs = validateTable({ ...base, rules: [
    { from: 'NOU DESK', to: 'KAEDRA', transition: 'Stinger 2', durationMs: 800 }] });
  assert.strictEqual(errs.length, 1);
  assert.match(errs[0], /unknown transition "Stinger 2"/);
});
check('stale scene ref is an explicit error', () => {
  const errs = validateTable({ ...base, rules: [
    { from: 'JEANNIE', to: 'KAEDRA', transition: 'fade', durationMs: 400 }] });
  assert.strictEqual(errs.length, 1);
  assert.match(errs[0], /unknown from scene "JEANNIE"/);
});
check('createTransitionTable throws listing ALL errors', () => {
  assert.throws(() => createTransitionTable({ ...base, rules: [
    { from: 'GHOST', to: 'KAEDRA', transition: 'Stinger 2', durationMs: 800 },
    { from: 'NOU DESK', to: 'NOWHERE', transition: 'fade', durationMs: 400 },
  ] }), /Invalid transition table \(3 errors\)/);
});
check('resolve unknown scene throws, no silent fallback', () => {
  assert.throws(() => table.resolve('NOU DESK', 'GHOST'), /unknown to scene/);
});
check('duplicate pair rule is an error', () => {
  const errs = validateTable({ ...base, rules: [
    { from: 'A', to: 'B', transition: 'fade', durationMs: 1 },
    { from: 'A', to: 'B', transition: 'whip', durationMs: 1 },
  ], scenes: ['A', 'B'] });
  assert.ok(errs.some(e => /duplicate rule/.test(e)));
});
check('cut with duration and fade with 0 both error', () => {
  const errs = validateTable({ scenes: ['A', 'B'], default: { transition: 'fade', durationMs: 5 },
    rules: [
      { from: 'A', to: 'B', transition: 'cut', durationMs: 250 },
      { from: 'B', to: 'A', transition: 'fade', durationMs: 0 },
    ] });
  assert.strictEqual(errs.length, 2);
});
check('missing default errors; reserved Any scene errors', () => {
  assert.ok(validateTable({ scenes: ['A'], rules: [] })
    .some(e => /default is required/.test(e)));
  assert.ok(validateTable({ scenes: ['Any'], rules: [],
    default: { transition: 'cut', durationMs: 0 } })
    .some(e => /reserved/.test(e)));
});
check('custom transition registry honored', () => {
  const t3 = createTransitionTable({ scenes: ['A', 'B'],
    transitions: ['fade', 'glitch'],
    rules: [{ from: 'A', to: 'B', transition: 'glitch', durationMs: 200 }],
    default: { transition: 'fade', durationMs: 300 } });
  assert.strictEqual(t3.resolve('A', 'B').transition, 'glitch');
  assert.ok(validateTable({ scenes: ['A', 'B'], transitions: ['fade'],
    rules: [{ from: 'A', to: 'B', transition: 'whip', durationMs: 200 }],
    default: { transition: 'fade', durationMs: 300 } })
    .some(e => /unknown transition "whip"/.test(e)));
});
check('valid table validates clean', () => {
  assert.deepStrictEqual(validateTable(base), []);
  assert.deepStrictEqual(table.validate(), []);
});

/* --- determinism + rule-fired logging (Matrix prototype fix) --- */
check('every resolution logs tier + rule, default included', () => {
  const seen = [];
  const t4 = createTransitionTable({ scenes: ['A', 'B', 'C'],
    rules: [
      { from: 'A', to: 'B', transition: 'whip', durationMs: 450 },
      { from: 'B', to: 'Any', transition: 'fade', durationMs: 600 },
      { from: 'Any', to: 'C', transition: 'stinger', durationMs: 900 },
      { from: 'Any', to: 'Any', transition: 'flash', durationMs: 300 },
    ],
    default: { transition: 'fade', durationMs: 500 },
    onResolve: e => seen.push(e) });
  t4.resolve('A', 'B');   // exact
  t4.resolve('B', 'C');   // from-any beats any-to
  t4.resolve('A', 'C');   // any-to
  t4.resolve('C', 'A');   // any-any
  const t5 = createTransitionTable({ scenes: ['A', 'B'], rules: [],
    default: { transition: 'fade', durationMs: 500 },
    onResolve: e => seen.push(e) });
  t5.resolve('A', 'B');   // default
  assert.deepStrictEqual(seen.map(e => e.tier),
    ['exact', 'from-any', 'any-to', 'any-any', 'default']);
  assert.deepStrictEqual(t4.log.map(e => e.seq), [0, 1, 2, 3]);
  assert.strictEqual(seen[0].ruleFrom, 'A'); assert.strictEqual(seen[0].ruleTo, 'B');
  assert.strictEqual(seen[4].ruleFrom, null); assert.strictEqual(seen[4].ruleTo, null);
  assert.strictEqual(seen[4].transition, 'fade');
});
check('deterministic: 100 identical resolves, never random-default', () => {
  const first = table.resolve('NOU DESK', 'KAEDRA');
  for (let i = 0; i < 100; i++) {
    const r = table.resolve('NOU DESK', 'KAEDRA');
    assert.strictEqual(r.transition, first.transition);
    assert.strictEqual(r.tier, 'exact');
    assert.strictEqual(r.durationMs, 450);
  }
  const logTail = table.log.slice(-100);
  assert.ok(logTail.every(e => e.tier === 'exact' && e.transition === 'whip'));
});
check('matrix() resolutions are logged too', () => {
  const before = table.log.length;
  table.matrix();
  assert.strictEqual(table.log.length, before + 25);
});

console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
