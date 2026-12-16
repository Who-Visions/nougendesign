#!/usr/bin/env node
/* Independent scale-math checks: recomputes envelope smoothing + dB
   mapping from envelope.json and the CONFIG constants, asserts peak/
   trough scale, inverse sign flip, bounds, monotonicity. */
const fs = require("fs"), path = require("path");
const env = JSON.parse(fs.readFileSync(path.join(__dirname, "envelope.json")));
const C = { minScale: 0.92, maxScale: 1.14, thresholdDb: -36, ceilDb: 0,
            attack: 0.50, release: 0.10 };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const level = []; let lv = 0;
for (const a of env.amplitude) {
  lv += (a - lv) * (a > lv ? C.attack : C.release);
  level.push(lv);
}
const normOf = l => clamp(((l > 1e-6 ? 20 * Math.log10(l) : -Infinity)
  - C.thresholdDb) / (C.ceilDb - C.thresholdDb), 0, 1);
const scale = (l, inv) => inv
  ? C.maxScale - (C.maxScale - C.minScale) * normOf(l)
  : C.minScale + (C.maxScale - C.minScale) * normOf(l);
let peakI = 0, troughI = 0;
level.forEach((l, i) => { if (l > level[peakI]) peakI = i;
                          if (l < level[troughI]) troughI = i; });
const mid = (C.minScale + C.maxScale) / 2;
let pass = 0, fail = 0;
const chk = (name, ok, detail) => {
  console.log((ok ? "PASS" : "FAIL"), name, detail || "");
  ok ? pass++ : fail++;
};
const eps = 1e-9;
chk("peak scale = CONFIG math",
  Math.abs(scale(level[peakI], false) -
    (C.minScale + (C.maxScale - C.minScale) * normOf(level[peakI]))) < eps,
  `peak idx ${peakI} level ${level[peakI].toFixed(4)} scale ${scale(level[peakI], false).toFixed(4)}`);
chk("trough scale = CONFIG math",
  Math.abs(scale(level[troughI], false) -
    (C.minScale + (C.maxScale - C.minScale) * normOf(level[troughI]))) < eps,
  `trough idx ${troughI} level ${level[troughI].toFixed(4)} scale ${scale(level[troughI], false).toFixed(4)}`);
chk("peak > trough (normal)", scale(level[peakI], false) > scale(level[troughI], false));
chk("inverse flips sign around midpoint at peak",
  Math.abs((scale(level[peakI], true) - mid) +
           (scale(level[peakI], false) - mid)) < eps,
  `normal ${scale(level[peakI], false).toFixed(4)} inverse ${scale(level[peakI], true).toFixed(4)} mid ${mid}`);
chk("inverse peak < inverse trough",
  scale(level[peakI], true) < scale(level[troughI], true));
chk("all scales within [minScale,maxScale]",
  level.every(l => { const s = scale(l, false), si = scale(l, true);
    return s >= C.minScale - eps && s <= C.maxScale + eps &&
           si >= C.minScale - eps && si <= C.maxScale + eps; }));
chk("below-floor level pins to minScale (normal) / maxScale (inverse)",
  scale(Math.pow(10, (C.thresholdDb - 6) / 20), false) === C.minScale &&
  scale(Math.pow(10, (C.thresholdDb - 6) / 20), true) === C.maxScale);
chk("at-ceiling level pins to maxScale (normal) / minScale (inverse)",
  scale(1, false) === C.maxScale && scale(1, true) === C.minScale);
chk("monotonic in level (normal)",
  [0, .01, .03, .1, .3, 1].every((l, i, a) =>
    i === 0 || scale(l, false) >= scale(a[i - 1], false)));
console.log(`\n${pass}/${pass + fail} checks pass`);
process.exit(fail ? 1 : 0);
