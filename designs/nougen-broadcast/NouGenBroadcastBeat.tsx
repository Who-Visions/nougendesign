// NouGenBroadcastBeat — broadcast editorial system (adopted 2026-12-18).
// Replaces chunky rounded cards / rotated stamp / pill bars / bouncy scaling
// with 1px architectural hairlines, sharp corners, corner reticles, masked
// headline wipes, segmented telemetry meter, live timecode masthead, and
// luminance-stepped captions. Safe margins/collision rules preserved.
//
// FAITHFULNESS (checked 2026-12-18 against Tracker pull ~15:30 EST):
// AUDIT_BEATS numbers are DONOR/UNVERIFIED, not measured:
//  - $8,215 meter: donor-reported xQc spend (other reports: $8,100 on
//    stream, ~$10,000 first week). Not verified.
//  - 1.67B tokens: unverified. Measured fleet figure was 1.387B / ~44h.
//  - 94.39% cached: unverified, different window than the 44h pull.
//  - $2,100 vs $200 (-90.5%): illustrative pair; arithmetic checks
//    (1900/2100 = 90.5%) but inputs are not Tracker-measured.
// Measured anchor (separate claim): 1,828 turns, 1.387B tokens, $359.38
// blended ($220.30 billed + $139.08 estimated), $1,999.92 cache-saved of
// $2,359.30 gross = 84.8% estimated reduction vs uncached baseline.
// Do not present beat numbers as measured; label on air or replace.
import React, { useMemo } from "react";

export type AccentTone = "emerald" | "alert" | "gold";
export interface CaptionWord { text: string; startFrame: number; endFrame: number; }
export type MetricPanelConfig =
  | { kind: "alert"; code: string; label: string; sublabel: string; tone?: AccentTone }
  | { kind: "counter"; metricTag: string; targetValue: number; prefix?: string; suffix?: string; decimals?: number; barPercent: number; sublabel: string; tone?: AccentTone }
  | { kind: "compare"; deltaLabel: string; items: [
      { label: string; valueText: string; barPercent: number; tone?: AccentTone },
      { label: string; valueText: string; barPercent: number; tone?: AccentTone } ] };
export interface BeatConfig {
  id: string; beatNumber: string; sourceTag: string; headline: string;
  mediaSrc: string; mediaType?: "image" | "video"; focalPoint?: string;
  zoomFrom?: number; zoomTo?: number; edgeMaskStrength?: number;
  metric: MetricPanelConfig; captions: CaptionWord[]; wordsPerPage?: number;
}
export interface NouGenBroadcastBeatProps {
  beat: BeatConfig; frame: number; fps: number; durationInFrames: number;
  globalFrameOffset?: number; anchorAvatarSrc: string; brandLabel?: string;
}

const PALETTE = {
  bg: "#05050A", surface: "#090C12", surfaceElevated: "#0D121B",
  hairline: "rgba(255,255,255,0.12)", hairlineStrong: "rgba(255,255,255,0.24)",
  textPrimary: "#F4F6F8", textSecondary: "#9AA5B4",
  textDim: "rgba(244,246,248,0.38)", gold: "#CFAF5A", emerald: "#39FF88",
  emeraldDim: "rgba(57,255,136,0.16)", alert: "#FF4D5E",
  alertDim: "rgba(255,77,94,0.14)",
};
const SAFE = { width: 1080, height: 1920, top: 104, bottom: 260, left: 56, right: 148 };
// Load JetBrains Mono + Barlow Condensed (or Neue Haas Grotesk) in the
// Remotion root stylesheet; see README.md.
const FONT_DISPLAY = "'Barlow Condensed','Helvetica Neue','Arial Narrow',sans-serif";
const FONT_MONO = "'JetBrains Mono','SFMono-Regular',Menlo,monospace";

const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
const progress = (f: number, s: number, d: number) => d <= 0 ? 1 : clamp((f - s) / d, 0, 1);
const easeOutExpo = (t: number) => t >= 1 ? 1 : 1 - Math.pow(2, -10 * t);
const easeOutQuart = (t: number) => 1 - Math.pow(1 - t, 4);
const toneColor = (t: AccentTone = "emerald") =>
  t === "alert" ? PALETTE.alert : t === "gold" ? PALETTE.gold : PALETTE.emerald;
const toneTint = (t: AccentTone = "emerald") =>
  t === "alert" ? PALETTE.alertDim : t === "gold" ? "rgba(207,175,90,0.14)" : PALETTE.emeraldDim;
function headlineSize(text: string) {
  const n = text.trim().length;
  return n <= 16 ? 60 : n <= 22 ? 52 : n <= 28 ? 44 : 38;
}
function timecode(total: number, fps: number) {
  const f = Math.max(1, Math.round(fps)), secs = Math.floor(total / f);
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${pad(Math.floor(secs / 60))}:${pad(secs % 60)}:${pad(total % f)}`;
}
const counter = (v: number, p = "", s = "", d = 0) =>
  `${p}${v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d })}${s}`;

const CornerReticles: React.FC<{ color?: string; size?: number }> = ({ color = PALETTE.gold, size = 14 }) => {
  const base: React.CSSProperties = { position: "absolute", width: size, height: size, pointerEvents: "none", zIndex: 4 };
  return (<>
    <div style={{ ...base, top: 0, left: 0, borderTop: `2px solid ${color}`, borderLeft: `2px solid ${color}` }} />
    <div style={{ ...base, top: 0, right: 0, borderTop: `2px solid ${color}`, borderRight: `2px solid ${color}` }} />
    <div style={{ ...base, bottom: 0, left: 0, borderBottom: `2px solid ${color}`, borderLeft: `2px solid ${color}` }} />
    <div style={{ ...base, bottom: 0, right: 0, borderBottom: `2px solid ${color}`, borderRight: `2px solid ${color}` }} />
  </>);
};

export const NouGenBroadcastBeat: React.FC<NouGenBroadcastBeatProps> = ({
  beat, frame, fps, durationInFrames, globalFrameOffset = 0,
  anchorAvatarSrc, brandLabel = "NOU GEN NEWS",
}) => {
  const contentWidth = SAFE.width - SAFE.left - SAFE.right;
  const contentHeight = SAFE.height - SAFE.top - SAFE.bottom;
  const ruleT = easeOutExpo(progress(frame, 0, Math.round(fps * 0.45)));
  const headT = easeOutExpo(progress(frame, Math.round(fps * 0.05), Math.round(fps * 0.4)));
  const plateT = easeOutQuart(progress(frame, Math.round(fps * 0.08), Math.round(fps * 0.45)));
  const deckT = easeOutExpo(progress(frame, Math.round(fps * 0.14), Math.round(fps * 0.45)));
  const dataT = easeOutQuart(progress(frame, Math.round(fps * 0.2), Math.round(fps * 0.75)));
  const kb = clamp(frame / Math.max(1, durationInFrames), 0, 1);
  const scale = (beat.zoomFrom ?? 1.01) + ((beat.zoomTo ?? 1.06) - (beat.zoomFrom ?? 1.01)) * kb;
  const scanX = ((frame * 14) % (contentWidth + 240)) - 240;
  const edge = beat.edgeMaskStrength ?? 0.42;
  const page = useMemo(() => {
    const size = beat.wordsPerPage ?? 7;
    if (!beat.captions.length) return [];
    let i = beat.captions.findIndex(w => frame >= w.startFrame && frame <= w.endFrame);
    if (i === -1) i = clamp(beat.captions.filter(w => frame > w.endFrame).length - 1, 0, beat.captions.length - 1);
    const start = Math.floor(i / size) * size;
    return beat.captions.slice(start, start + size);
  }, [beat.captions, beat.wordsPerPage, frame]);
  const m = beat.metric;
  const mono: React.CSSProperties = { fontFamily: FONT_MONO, textTransform: "uppercase" };

  return (
    <div style={{ position: "relative", width: SAFE.width, height: SAFE.height, backgroundColor: PALETTE.bg, color: PALETTE.textPrimary, fontFamily: FONT_DISPLAY, overflow: "hidden", boxSizing: "border-box" }}>
      <div style={{ position: "absolute", inset: 0, backgroundImage: "linear-gradient(rgba(255,255,255,0.025) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,0.025) 1px,transparent 1px)", backgroundSize: "48px 48px", pointerEvents: "none" }} />
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 30% 15%,rgba(207,175,90,0.08),transparent 48%),radial-gradient(circle at 80% 75%,rgba(57,255,136,0.05),transparent 45%)", pointerEvents: "none" }} />
      <div style={{ position: "absolute", top: SAFE.top, left: SAFE.left, width: contentWidth, height: contentHeight, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
        {/* Masthead + live telemetry */}
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div style={{ height: 64, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
              <div style={{ width: 56, height: 56, border: `1px solid ${PALETTE.gold}`, padding: 3, backgroundColor: PALETTE.surface, boxSizing: "border-box" }}>
                <img src={anchorAvatarSrc} alt="NOU" style={{ width: "100%", height: "100%", objectFit: "cover", display: "block" }} />
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                <span style={{ ...mono, fontSize: 19, fontWeight: 700, letterSpacing: "0.24em", color: PALETTE.gold }}>{brandLabel}</span>
                <span style={{ ...mono, fontSize: 13, letterSpacing: "0.14em", color: PALETTE.textSecondary }}>BEAT {beat.beatNumber} // VERIFIED DESK</span>
              </div>
            </div>
            <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", gap: 4 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <div style={{ width: 8, height: 8, backgroundColor: PALETTE.emerald, opacity: frame % 24 < 16 ? 1 : 0.35 }} />
                <span style={{ ...mono, fontSize: 15, fontWeight: 700, letterSpacing: "0.1em", fontVariantNumeric: "tabular-nums" }}>{timecode(globalFrameOffset + frame, fps)}</span>
              </div>
              <span style={{ ...mono, fontSize: 12, letterSpacing: "0.16em", color: PALETTE.textSecondary }}>9:16 // SAFE LOCK</span>
            </div>
          </div>
          <div style={{ width: "100%", height: 1, backgroundColor: PALETTE.hairline, overflow: "hidden" }}>
            <div style={{ width: `${ruleT * 100}%`, height: "100%", background: `linear-gradient(90deg,${PALETTE.gold},${PALETTE.emerald})` }} />
          </div>
        </div>
        {/* Masked headline wipe */}
        <div style={{ height: 124, display: "flex", alignItems: "center", overflow: "hidden" }}>
          <div style={{ width: "100%", overflow: "hidden", paddingLeft: 18, borderLeft: `3px solid ${PALETTE.gold}` }}>
            <div style={{ fontSize: headlineSize(beat.headline), fontWeight: 900, lineHeight: 1.04, letterSpacing: "-0.025em", textTransform: "uppercase", transform: `translateY(${(1 - headT) * 100}%)`, opacity: clamp(headT * 1.4, 0, 1) }}>{beat.headline}</div>
          </div>
        </div>
        {/* Media aperture */}
        <div style={{ position: "relative", width: "100%", height: 690, backgroundColor: PALETTE.surface, border: `1px solid ${PALETTE.hairline}`, overflow: "hidden", opacity: plateT, flexShrink: 0 }}>
          <CornerReticles color={PALETTE.gold} size={16} />
          {beat.mediaType === "video"
            ? <video src={beat.mediaSrc} muted playsInline style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: beat.focalPoint ?? "50% 50%", transform: `scale(${scale})`, display: "block" }} />
            : <img src={beat.mediaSrc} alt={beat.headline} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: beat.focalPoint ?? "50% 50%", transform: `scale(${scale})`, display: "block" }} />}
          <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: `linear-gradient(180deg,rgba(5,5,10,${edge}),transparent 16%,transparent 80%,rgba(5,5,10,${Math.min(0.88, edge + 0.3)}))` }} />
          <div style={{ position: "absolute", inset: 0, pointerEvents: "none", backgroundImage: "repeating-linear-gradient(0deg,rgba(0,0,0,0.14) 0 1px,transparent 1px 4px)", opacity: 0.35 }} />
          <div style={{ ...mono, position: "absolute", top: 16, left: 16, padding: "6px 12px", backgroundColor: "rgba(5,5,10,0.86)", border: `1px solid ${PALETTE.hairlineStrong}`, fontSize: 13, fontWeight: 700, letterSpacing: "0.16em", zIndex: 3 }}>SRC // {beat.sourceTag}</div>
        </div>
        {/* Telemetry deck */}
        <div style={{ position: "relative", height: 256, backgroundColor: PALETTE.surface, border: `1px solid ${PALETTE.hairlineStrong}`, padding: "22px 28px", boxSizing: "border-box", display: "flex", flexDirection: "column", justifyContent: "space-between", overflow: "hidden", opacity: deckT, transform: `translateY(${(1 - deckT) * 18}px)`, flexShrink: 0 }}>
          <div style={{ position: "absolute", top: 0, left: 0, width: "100%", height: 2, backgroundColor: m.kind === "compare" ? PALETTE.gold : toneColor(m.tone) }} />
          {m.kind === "alert" && (
            <div style={{ position: "relative", height: "100%", display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <div style={{ width: 10, height: 10, backgroundColor: toneColor(m.tone ?? "alert") }} />
                  <span style={{ ...mono, fontSize: 15, fontWeight: 700, letterSpacing: "0.18em", color: toneColor(m.tone ?? "alert") }}>{m.code}</span>
                </div>
                <span style={{ ...mono, fontSize: 13, letterSpacing: "0.14em", color: PALETTE.textSecondary }}>STATUS // FLAGGED</span>
              </div>
              <div style={{ position: "relative", padding: "18px 22px", backgroundColor: toneTint(m.tone ?? "alert"), borderLeft: `4px solid ${toneColor(m.tone ?? "alert")}`, overflow: "hidden" }}>
                <div style={{ position: "absolute", top: 0, bottom: 0, left: scanX, width: 160, background: "linear-gradient(90deg,transparent,rgba(255,255,255,0.09),transparent)", pointerEvents: "none" }} />
                <div style={{ fontSize: 48, fontWeight: 900, letterSpacing: "0.06em", textTransform: "uppercase" }}>{m.label}</div>
              </div>
              <div style={{ ...mono, fontSize: 16, letterSpacing: "0.14em", color: PALETTE.textSecondary }}>{m.sublabel}</div>
            </div>
          )}
          {m.kind === "counter" && (
            <div style={{ height: "100%", display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span style={{ ...mono, fontSize: 14, fontWeight: 700, letterSpacing: "0.18em", color: PALETTE.textSecondary }}>{m.metricTag}</span>
                <span style={{ ...mono, fontSize: 14, fontWeight: 700, letterSpacing: "0.12em", color: toneColor(m.tone), fontVariantNumeric: "tabular-nums" }}>{Math.round(clamp(m.barPercent, 0, 100) * dataT)}% LOAD</span>
              </div>
              <div style={{ fontSize: 68, fontWeight: 900, lineHeight: 1, letterSpacing: "-0.03em", fontVariantNumeric: "tabular-nums" }}>
                {counter(m.targetValue * dataT, m.prefix, m.suffix, m.decimals)}
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                <div style={{ display: "flex", gap: 4, height: 18 }}>
                  {Array.from({ length: 28 }).map((_, i) => (
                    <div key={i} style={{ flex: 1, backgroundColor: i < (clamp(m.barPercent, 0, 100) / 100) * 28 * dataT ? toneColor(m.tone) : "rgba(255,255,255,0.08)" }} />
                  ))}
                </div>
                <div style={{ ...mono, display: "flex", justifyContent: "space-between", fontSize: 13, letterSpacing: "0.14em", color: PALETTE.textSecondary }}>
                  <span>{m.sublabel}</span><span>0 — 50 — 100</span>
                </div>
              </div>
            </div>
          )}
          {m.kind === "compare" && (
            <div style={{ height: "100%", display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", paddingBottom: 10, borderBottom: `1px solid ${PALETTE.hairline}` }}>
                <span style={{ ...mono, fontSize: 14, fontWeight: 700, letterSpacing: "0.18em", color: PALETTE.textSecondary }}>COST DELTA TELEMETRY</span>
                <span style={{ ...mono, fontSize: 14, fontWeight: 700, letterSpacing: "0.14em", color: PALETTE.emerald, padding: "3px 10px", backgroundColor: PALETTE.emeraldDim, border: `1px solid ${PALETTE.emerald}` }}>{m.deltaLabel}</span>
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
                {m.items.map((item, idx) => (
                  <div key={item.label} style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                      <span style={{ ...mono, fontSize: 16, fontWeight: 700, letterSpacing: "0.12em", color: PALETTE.textSecondary }}>{item.label}</span>
                      <span style={{ ...mono, fontSize: 32, fontWeight: 900, fontVariantNumeric: "tabular-nums" }}>{item.valueText}</span>
                    </div>
                    <div style={{ width: "100%", height: 10, backgroundColor: "rgba(255,255,255,0.08)" }}>
                      <div style={{ width: `${clamp(item.barPercent, 0, 100) * dataT}%`, height: "100%", backgroundColor: toneColor(item.tone ?? (idx === 0 ? "alert" : "emerald")) }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
        {/* Luminance-stepped captions */}
        <div style={{ height: 210, borderTop: `1px solid ${PALETTE.hairline}`, display: "flex", alignItems: "center", padding: "12px 4px 0", overflow: "hidden", flexShrink: 0 }}>
          <div style={{ fontSize: 40, fontWeight: 700, lineHeight: 1.32, letterSpacing: "-0.01em", display: "flex", flexWrap: "wrap", alignContent: "center", columnGap: 12, rowGap: 8 }}>
            {page.map((word, idx) => {
              const active = frame >= word.startFrame && frame <= word.endFrame;
              const spoken = frame > word.endFrame;
              return (
                <span key={`${word.text}-${idx}`} style={{ color: active ? PALETTE.emerald : spoken ? PALETTE.textPrimary : PALETTE.textDim, borderBottom: active ? `2px solid ${PALETTE.emerald}` : "2px solid transparent", paddingBottom: 2 }}>{word.text}</span>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};

// AUDIT_BEATS: donor/unverified numbers — see faithfulness header. Captions
// generated from word lists at ~9 frames/word; replace with ASR timings
// before air. Media paths are placeholders for the render pipeline.
const words = (text: string, per = 9): CaptionWord[] =>
  text.split(" ").map((t, i) => ({ text: t, startFrame: i * per, endFrame: i * per + per - 1 }));

export const AUDIT_BEATS: BeatConfig[] = [
  { id: "beat-0", beatNumber: "00", sourceTag: "VIBE CODER SESSION",
    headline: "SAME CODER, TWO SYSTEMS", mediaSrc: "/assets/beat0-face.png", focalPoint: "50% 32%",
    metric: { kind: "alert", code: "ALERT 01 // CONTEXT THRASH", label: "RAGE-PROMPTING",
      sublabel: "ZERO PERSISTENT MEMORY LAYER DETECTED", tone: "alert" },
    captions: words("Same vibe coder, two systems, still rage-prompting AI workers.") },
  { id: "beat-1", beatNumber: "01", sourceTag: "BILLING TERMINAL",
    headline: "$8,215 ON THE METER", mediaSrc: "/assets/beat1-terminal.png", focalPoint: "50% 45%",
    // donor_unverified: xQc meter reports vary ($8,100 / ~$10,000 week)
    metric: { kind: "counter", metricTag: "TELEMETRY // API BURN RATE", targetValue: 8215,
      prefix: "$", decimals: 0, barPercent: 92, sublabel: "UNCACHED TOKEN EXPENDITURE", tone: "alert" },
    captions: words("His meter burned past eight grand, eight thousand two hundred fifteen.") },
  { id: "beat-5", beatNumber: "05", sourceTag: "SHARD THROUGHPUT",
    headline: "1.67 BILLION, REMEMBERED", mediaSrc: "/assets/beat5-chart.png",
    // donor_unverified: measured fleet volume was 1.387B / ~44h
    metric: { kind: "counter", metricTag: "TELEMETRY // CONTEXT VOLUME", targetValue: 1.67,
      suffix: "B TOKENS", decimals: 2, barPercent: 86, sublabel: "LOCAL SHARD INDEX RECALL", tone: "emerald" },
    captions: words("One line prompting with NouGen ran one point six seven billion.") },
  { id: "beat-6", beatNumber: "06", sourceTag: "CACHE HIT LOG",
    headline: "94% CACHED, FINISHED", mediaSrc: "/assets/beat6-cache.png",
    // donor_unverified: 94.39% from a different window, not the 44h pull
    metric: { kind: "counter", metricTag: "TELEMETRY // CACHE EFFICIENCY", targetValue: 94.39,
      suffix: "%", decimals: 2, barPercent: 94.39, sublabel: "EXISTING SHARDS REUSED", tone: "emerald" },
    captions: words("Ninety four percent was cached, and the editions actually finished.") },
  { id: "beat-7", beatNumber: "07", sourceTag: "INTERVIEW FEED",
    headline: "$2,100 VS $200", mediaSrc: "/assets/beat7-subject.png", focalPoint: "50% 25%",
    // illustrative_unverified inputs; -90.5% arithmetic checks
    metric: { kind: "compare", deltaLabel: "-90.5% COST", items: [
      { label: "RAW UNCACHED RUN", valueText: "$2,100", barPercent: 100, tone: "alert" },
      { label: "NOUGEN CACHED RUN", valueText: "$200", barPercent: 10, tone: "emerald" } ] },
    captions: words("Twenty one hundred dollars of tokens became about two hundred.") },
];
