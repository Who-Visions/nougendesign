import React, { useEffect, useId, useState } from "react";

// NouGen Enterprise Cache Savings — React component
// Tracker ~44h to 2026-12-18: 1.387B tokens. Blended $359.38 =
// $220.30 billed + $139.08 estimated. Versus a $2,359.30 uncached
// counterfactual baseline, estimated API cost reduction is $1,999.92 (84.8%).
const LEDGER = {
  turns: 1828,
  tokens: "1.387B",
  blended: 359.38,
  billed: 220.30,
  estimated: 139.08,
  gross: 2359.3,
  saved: 1999.92,
  pct: 84.8,
} as const;

const LANES = [
  { name: "Spark", hitPct: 99.3, hitTenths: 993 },
  { name: "Opus", hitPct: 96.3, hitTenths: 963 },
  { name: "Sonnet", hitPct: 96.0, hitTenths: 960 },
  { name: "Fresh-context lane", hitPct: 48.1, hitTenths: 481 },
] as const;

const RATES = [
  { name: "Spark shadow (verified)", fresh: 1.25, cached: 0.15 },
  { name: "Sonnet-class (illustrative)", fresh: 3.0, cached: 0.3 },
  { name: "Opus-class (illustrative)", fresh: 15.0, cached: 1.5 },
] as const;

const VOLUMES = [
  { label: "100M / day", billions: 0.1 },
  { label: "500M / day", billions: 0.5 },
  { label: "1B / day", billions: 1 },
  { label: "5B / day", billions: 5 },
] as const;

const USD_EXACT = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

const INT_FMT = new Intl.NumberFormat("en-US");

function formatDollarsFromCents(cents: number) {
  return USD_EXACT.format(cents / 100);
}

export function useCountUp(target: number, ms = 1400) {
  const [value, setValue] = useState(0);

  useEffect(() => {
    const prefersReducedMotion =
      typeof window !== "undefined" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (prefersReducedMotion || ms <= 0) {
      setValue(target);
      return;
    }

    let rafId = 0;
    const start = performance.now();

    const tick = (now: number) => {
      const progress = Math.min(1, (now - start) / ms);
      const eased = 1 - Math.pow(1 - progress, 3);
      setValue(target * eased);
      if (progress < 1) {
        rafId = requestAnimationFrame(tick);
      }
    };

    rafId = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafId);
  }, [target, ms]);

  return value;
}

export function Hero() {
  const pct = useCountUp(LEDGER.pct);

  return (
    <section className="ng-hero" aria-labelledby="ng-hero-title">
      <p className="ng-kicker">NOUGEN · OWNED INTELLIGENCE</p>
      <h1 id="ng-hero-title">
        The memory is how.
        <br />
        The meter is why.
      </h1>
      <div className="ng-big" aria-label={`${LEDGER.pct}% estimated API cost reduction versus an uncached baseline`}>
        {pct.toFixed(1)}%
      </div>
      <p className="ng-lead">
        estimated API cost reduction versus an uncached baseline — blended billed + estimated, not a billed saving.
      </p>
    </section>
  );
}

export function Ledger() {
  return (
    <section className="ng-card" aria-labelledby="ng-ledger-title">
      <div className="ng-section-head">
        <h2 id="ng-ledger-title">Measured on our own fleet</h2>
        <span className="ng-badge">2026-12-18 · ~44h Tracker</span>
      </div>

      <dl className="ng-metrics">
        <div>
          <dt>Tokens / ~44h</dt>
          <dd>
            {LEDGER.tokens}
            <span className="ng-sub">{INT_FMT.format(LEDGER.turns)} turns</span>
          </dd>
        </div>
        <div>
          <dt>Billed + estimated</dt>
          <dd>
            {USD_EXACT.format(LEDGER.blended)}
            <span className="ng-sub">
              {USD_EXACT.format(LEDGER.billed)} billed / {USD_EXACT.format(LEDGER.estimated)} estimated
            </span>
          </dd>
        </div>
        <div>
          <dt>Uncached baseline (counterfactual)</dt>
          <dd>{USD_EXACT.format(LEDGER.gross)}</dd>
        </div>
        <div className="ng-highlight">
          <dt>Estimated reduction</dt>
          <dd>
            {USD_EXACT.format(LEDGER.saved)}
            <span className="ng-sub">{LEDGER.pct.toFixed(1)}% reduction</span>
          </dd>
        </div>
      </dl>

      <div className="ng-lanes">
        <h3>Cache hit rate by lane</h3>
        {LANES.map((lane) => (
          <div key={lane.name} className="ng-lane">
            <span className="ng-lane-name">{lane.name}</span>
            <div
              className="ng-bar"
              role="progressbar"
              aria-label={`${lane.name} cache hit rate`}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={lane.hitPct}
            >
              <div className="ng-bar-fill" style={{ width: `${lane.hitPct}%` }} />
            </div>
            <span className="ng-lane-pct">{lane.hitPct.toFixed(1)}%</span>
          </div>
        ))}
      </div>
    </section>
  );
}

export function Calculator() {
  const [hitTenths, setHitTenths] = useState(960);
  const [rateIndex, setRateIndex] = useState(0);
  const [volumeIndex, setVolumeIndex] = useState(2);

  const rateId = useId();
  const volumeId = useId();
  const hitId = useId();

  const rate = RATES[rateIndex];
  const volume = VOLUMES[volumeIndex];

  // For 1B tokens (1,000M), 0.1% equals exactly 1M tokens.
  const cachedMPerBillion = hitTenths;
  const freshMPerBillion = 1000 - hitTenths;

  const allFreshCents = Math.round(1000 * rate.fresh * volume.billions * 100);
  const actualCents = Math.round(
    (freshMPerBillion * rate.fresh + cachedMPerBillion * rate.cached) *
      volume.billions *
      100
  );
  const savedCents = allFreshCents - actualCents;
  const saved30dCents = savedCents * 30;
  const effectivePct = allFreshCents > 0 ? (savedCents / allFreshCents) * 100 : 0;

  return (
    <section className="ng-card" aria-labelledby="ng-calc-title">
      <div className="ng-section-head">
        <h2 id="ng-calc-title">Run your own meter</h2>
        <span className="ng-badge">{volume.label}</span>
      </div>

      <div className="ng-controls">
        <div className="ng-field">
          <label htmlFor={rateId}>Rate profile ($ / 1M tokens)</label>
          <select
            id={rateId}
            value={rateIndex}
            onChange={(e) => setRateIndex(Number(e.target.value))}
          >
            {RATES.map((r, i) => (
              <option key={r.name} value={i}>
                {r.name} — ${r.fresh.toFixed(2)} fresh / ${r.cached.toFixed(2)} cached
              </option>
            ))}
          </select>
        </div>

        <div className="ng-field">
          <label htmlFor={volumeId}>Daily token volume</label>
          <select
            id={volumeId}
            value={volumeIndex}
            onChange={(e) => setVolumeIndex(Number(e.target.value))}
          >
            {VOLUMES.map((v, i) => (
              <option key={v.label} value={i}>
                {v.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="ng-slider-block">
        <div className="ng-slider-head">
          <label htmlFor={hitId}>Cache hit rate</label>
          <output htmlFor={hitId} className="ng-readout">
            {(hitTenths / 10).toFixed(1)}%
          </output>
        </div>

        <input
          id={hitId}
          type="range"
          min={0}
          max={995}
          step={1}
          value={hitTenths}
          onChange={(e) => setHitTenths(Number(e.target.value))}
        />

        <div className="ng-presets" role="group" aria-label="Measured lane presets">
          {LANES.map((lane) => (
            <button
              key={lane.name}
              type="button"
              className={hitTenths === lane.hitTenths ? "is-active" : undefined}
              onClick={() => setHitTenths(lane.hitTenths)}
            >
              {lane.name} ({lane.hitPct.toFixed(1)}%)
            </button>
          ))}
        </div>
      </div>

      <dl className="ng-metrics ng-calc-out">
        <div>
          <dt>All fresh / day</dt>
          <dd>{formatDollarsFromCents(allFreshCents)}</dd>
        </div>
        <div>
          <dt>With cache discipline / day</dt>
          <dd>{formatDollarsFromCents(actualCents)}</dd>
        </div>
        <div className="ng-highlight">
          <dt>Saved / day</dt>
          <dd>
            {formatDollarsFromCents(savedCents)}
            <span className="ng-sub">{effectivePct.toFixed(1)}% bill reduction</span>
          </dd>
        </div>
        <div>
          <dt>30-day savings</dt>
          <dd>{formatDollarsFromCents(saved30dCents)}</dd>
        </div>
      </dl>
    </section>
  );
}

export function DesignedFirst() {
  return (
    <section className="ng-card" aria-labelledby="ng-designed-title">
      <h2 id="ng-designed-title">Designed first. Measured later.</h2>
      <div className="ng-split">
        <div className="ng-note ng-note-proj">
          <p className="ng-note-label">Projection · Nov 12, 2025 design doc</p>
          <p>
            150k direct-tool-call context tokens reduced to 2k with code-execution
            tool loading. Agent memory and state persistence were unchecked at that
            stage.
          </p>
        </div>
        <div className="ng-note ng-note-meas">
          <p className="ng-note-label">Measured · Dec 18, 2026 fleet tracker</p>
          <p>
            98% fewer context tokens is not the same claim as an estimated 84.8%
            API cost reduction versus an uncached baseline. Both numbers stay
            separated by provenance.
          </p>
        </div>
      </div>
    </section>
  );
}

const STYLES = `
.ng-savings {
  --bg: #05050a;
  --surface: #0c0e16;
  --surface-2: #121623;
  --border: #1e2436;
  --text: #eef1f7;
  --muted: #9aa3b8;
  --accent: #39ff88;
  --emerald: #10b981;
  --gold: #cfaf5a;
  background: var(--bg);
  color: var(--text);
  font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
  line-height: 1.5;
  padding: 3rem 1.25rem 4rem;
}
.ng-savings-inner {
  max-width: 880px;
  margin: 0 auto;
  display: grid;
  gap: 1.5rem;
}
.ng-hero {
  padding: 2rem 0 1rem;
}
.ng-kicker {
  margin: 0 0 0.75rem;
  font-size: 0.75rem;
  letter-spacing: 0.16em;
  color: var(--accent);
  font-weight: 600;
}
.ng-hero h1 {
  margin: 0;
  font-size: clamp(2rem, 5vw, 3.25rem);
  line-height: 1.08;
  letter-spacing: -0.025em;
}
.ng-big {
  margin: 1.25rem 0 0.25rem;
  font-size: clamp(3.5rem, 10vw, 6rem);
  font-weight: 700;
  line-height: 1;
  color: var(--accent);
  font-variant-numeric: tabular-nums;
}
.ng-lead {
  margin: 0;
  color: var(--muted);
  font-size: 1.05rem;
}
.ng-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1.5rem;
}
.ng-section-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-bottom: 1.25rem;
}
.ng-card h2 {
  margin: 0;
  font-size: 1.25rem;
  letter-spacing: -0.01em;
}
.ng-card h3 {
  margin: 0 0 0.75rem;
  font-size: 0.85rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
}
.ng-badge {
  font-size: 0.75rem;
  color: var(--muted);
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 0.25rem 0.65rem;
  font-variant-numeric: tabular-nums;
}
.ng-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 0.9rem;
  margin: 0;
}
.ng-metrics > div {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 0.9rem 1rem;
}
.ng-metrics > div.ng-highlight {
  border-color: rgba(57, 255, 136, 0.4);
}
.ng-metrics dt {
  font-size: 0.78rem;
  color: var(--muted);
  margin-bottom: 0.35rem;
}
.ng-metrics dd {
  margin: 0;
  font-size: 1.35rem;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}
.ng-highlight dd {
  color: var(--accent);
}
.ng-sub {
  display: block;
  margin-top: 0.25rem;
  font-size: 0.75rem;
  font-weight: 400;
  color: var(--muted);
}
.ng-lanes {
  margin-top: 1.5rem;
  display: grid;
  gap: 0.65rem;
}
.ng-lane {
  display: grid;
  grid-template-columns: minmax(130px, 180px) 1fr 56px;
  align-items: center;
  gap: 0.75rem;
  font-size: 0.9rem;
}
.ng-bar {
  height: 10px;
  background: var(--surface-2);
  border-radius: 999px;
  overflow: hidden;
  border: 1px solid var(--border);
}
.ng-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--emerald), var(--accent));
  border-radius: 999px;
}
.ng-lane-pct {
  text-align: right;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}
.ng-controls {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1rem;
  margin-bottom: 1.25rem;
}
.ng-field {
  display: grid;
  gap: 0.4rem;
}
.ng-field label,
.ng-slider-head label {
  font-size: 0.82rem;
  color: var(--muted);
}
.ng-field select {
  background: var(--surface-2);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.6rem 0.75rem;
  font-size: 0.9rem;
}
.ng-slider-block {
  margin-bottom: 1.25rem;
}
.ng-slider-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 0.35rem;
}
.ng-readout {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--accent);
  font-variant-numeric: tabular-nums;
}
.ng-slider-block input[type="range"] {
  width: 100%;
  accent-color: var(--accent);
  cursor: pointer;
}
.ng-presets {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 0.75rem;
}
.ng-presets button {
  background: var(--surface-2);
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 0.3rem 0.7rem;
  font-size: 0.78rem;
  cursor: pointer;
  font-variant-numeric: tabular-nums;
}
.ng-presets button.is-active,
.ng-presets button:hover {
  color: var(--text);
  border-color: var(--accent);
}
.ng-split {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1rem;
  margin-top: 1rem;
}
.ng-note {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1rem;
}
.ng-note p {
  margin: 0;
  font-size: 0.92rem;
  color: var(--muted);
}
.ng-note .ng-note-label {
  margin-bottom: 0.45rem;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  font-weight: 600;
}
.ng-note-proj .ng-note-label {
  color: var(--gold);
}
.ng-note-meas .ng-note-label {
  color: var(--accent);
}
.ng-footer {
  text-align: center;
  color: var(--muted);
  font-size: 0.85rem;
  padding-top: 0.5rem;
}
`;

export default function SavingsPage() {
  return (
    <main className="ng-savings">
      <style>{STYLES}</style>
      <div className="ng-savings-inner">
        <Hero />
        <Ledger />
        <Calculator />
        <DesignedFirst />
        <footer className="ng-footer">
          Sell the estimated 85% API cost reduction versus uncached. · nougenai.com
        </footer>
      </div>
    </main>
  );
}
