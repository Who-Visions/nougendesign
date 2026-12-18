# NouGen Broadcast Beat

Broadcast editorial system for 9:16 NouGen News beats: 1px architectural
hairlines, sharp corners, precision corner reticles, masked headline
wipes, segmented telemetry meter, live timecode masthead,
luminance-stepped captions. Safe zone 1080x1920 (top 104, bottom 260,
left 56, right 148) preserved.

## Fonts (required for headless render proportions)

Load in the Remotion root stylesheet:

- **JetBrains Mono** — telemetry / masthead / slugs
- **Barlow Condensed** (or Neue Haas Grotesk) — display headlines

Without them, fallback stacks render but proportions drift.

## Faithfulness

`AUDIT_BEATS` numbers ($8,215 meter, 1.67B tokens, 94.39% cached,
$2,100 vs $200 / -90.5%) are donor/unverified or illustrative — see the
header comment in `NouGenBroadcastBeat.tsx`. Measured anchor, separate
claim: 1.387B tokens / ~44h, $359.38 blended ($220.30 billed + $139.08
estimated), $1,999.92 saved of $2,359.30 gross = 84.8% estimated
reduction vs uncached baseline (Tracker, 2026-12-18). Label beat
numbers on air or replace with measured values before posting.

Caption timings in `AUDIT_BEATS` are generated placeholders; replace
with ASR timings. Media paths are pipeline placeholders.
