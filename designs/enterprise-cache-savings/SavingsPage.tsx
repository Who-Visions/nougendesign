import React, { useEffect, useState } from "react";
import "./SavingsPage.css";

// NouGen Enterprise Cache Savings — React component
// Measured 2026-12-18 (Tracker, ~44h): 1.387B tokens, $359.38 actual,
// $1,999.92 cache-saved of $2,359.30 gross = 84.8%. Billed/estimated never mixed.
const LEDGER = { turns: 1828, tokens: "1.387B", actual: 359.38, billed: 220.30, estimated: 139.08, gross: 2359.30, saved: 1999.92, pct: 84.8 };
const LANES = [["Spark", 99.3], ["Opus", 96.3], ["Sonnet", 96.0], ["Fresh-context lane", 48.1]] as const;
const RATES = [
  { name: "Spark shadow (verified)", fresh: 1.25, cached: 0.15 },
  { name: "Sonnet-class (illustrative)", fresh: 3.0, cached: 0.3 },
  { name: "Opus-class (illustrative)", fresh: 15.0, cached: 1.5 },
];

const money = (n: number) =>
  n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const round2 = (n: number) => Math.round(n * 100) / 100;

export function useCountUp(target: number, ms = 1600) {
  const [v, setV] = useState(0);
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setV(target);
      return;
    }
    let raf = 0;
    const t0 = performance.now();
    const tick = (now: number) => {
      const p = Math.min(1, (now - t0) / ms);
      setV(target * (1 - Math.pow(1 - p, 3))); // easeOutCubic
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [target, ms]);
  return v;
}

export function Hero() {
  const pct = useCountUp(LEDGER.pct);
  return (
    <section className="hero">
      <p className="kicker">NOUGEN · OWNED INTELLIGENCE</p>
      <h1>The memory is how.<br />The meter is why.</h1>
      <div className="big" aria-label={`${LEDGER.pct}% of the bill saved by cache`}>
        {pct.toFixed(1)}%
      </div>
      <p>of the bill, saved by cache — measured, not projected.</p>
    </section>
  );
}

export function Ledger() {
  return (
    <section>
      <h2>Measured on our own fleet</h2>
      <dl>
        <dt>Tokens / ~44h</dt><dd>{LEDGER.tokens} · {LEDGER.turns.toLocaleString("en-US")} turns</dd>
        <dt>Actual</dt>
        <dd>${money(LEDGER.actual)} (${money(LEDGER.billed)} billed / ${money(LEDGER.estimated)} estimated)</dd>
        <dt>Gross without cache</dt><dd>${money(LEDGER.gross)}</dd>
        <dt>Cache saved</dt><dd>${money(LEDGER.saved)} ({LEDGER.pct.toFixed(1)}%)</dd>
      </dl>
      {LANES.map(([n, h]) => (
        <div key={n} className="lane">
          <span>{n}</span>
          <div className="bar">
            <div
              className="bar-fill"
              role="progressbar"
              aria-label={`${n} cache hit rate`}
              aria-valuenow={h}
              aria-valuemin={0}
              aria-valuemax={100}
              style={{ width: `${h}%` }}
            />
          </div>
          <b>{h.toFixed(1)}%</b>
        </div>
      ))}
    </section>
  );
}

export function Calculator() {
  // Hit rate stored as integer tenths of a percent (963 = 96.3%) to avoid float drift.
  const [hitTenths, setHitTenths] = useState(960);
  const [rate, setRate] = useState(RATES[0]);
  const hit = hitTenths / 10;
  const freshM = (1000 * (1000 - hitTenths)) / 1000;
  const cachedM = (1000 * hitTenths) / 1000;
  const allFresh = round2(1000 * rate.fresh);
  const actual = round2(freshM * rate.fresh + cachedM * rate.cached);
  const saved = round2(allFresh - actual);
  return (
    <section>
      <h2>Run your own meter — 1B tokens/day</h2>
      <label htmlFor="rate-card">Rate card</label>
      <select id="rate-card" aria-label="Rate card" onChange={(e) => setRate(RATES[+e.target.value])}>
        {RATES.map((r, i) => <option key={r.name} value={i}>{r.name}</option>)}
      </select>
      <label htmlFor="hit-rate">Cache hit rate: {hit.toFixed(1)}%</label>
      <input
        id="hit-rate"
        type="range"
        min={0}
        max={999}
        step={1}
        value={hitTenths}
        aria-label="Cache hit rate percent"
        aria-valuetext={`${hit.toFixed(1)} percent`}
        onChange={(e) => setHitTenths(+e.target.value)}
      />
      <output htmlFor="hit-rate" aria-live="polite">{hit.toFixed(1)}%</output>
      <p>All fresh ${money(allFresh)} → with discipline ${money(actual)}
         · saved ${money(saved)}/day</p>
    </section>
  );
}

export function DesignedFirst() {
  return (
    <section>
      <h2>Designed first. Measured later.</h2>
      <p>Nov 12, 2025 design doc: 150k direct-tool-call context tokens vs 2k
         with code-execution tool loading — <em>projection</em>. Agent memory /
         state persistence: unchecked, then.</p>
      <p>98% fewer context tokens ≠ 84.8% of the bill saved. Different claims,
         kept separate.</p>
    </section>
  );
}

export default function SavingsPage() {
  return (<main><Hero /><Ledger /><Calculator /><DesignedFirst />
    <footer>Sell the 85% of the bill they stop paying. · nougenai.com</footer></main>);
}
