---
name: "nougen-pulse"
version: "1.0.0"
description: "Dark green telemetry track view for NouGenPulse."
colors: {"--bg": "#0d0a0c", "--panel": "#181518", "--panel-solid": "#181518", "--panel-2": "#252024", "--panel-hover": "#322c31", "--line": "#3c363b", "--line-glow": "#464654", "--text": "#eef3ef", "--muted": "#a0a6a1", "--accent": "#59dc83", "--accent-2": "#ffd27d", "--accent-purple": "#baa6ff", "--accent-green": "#a7c659", "--accent-cyan": "#3ac9f3", "--danger": "#ff8c96", "--warn": "#f2b84b", "--focus": "#59dc83", "--control-ink": "#0d0a0c", "--native-bg": "#0b0f0d", "--native-panel": "#121917", "--native-line": "#1e2b26", "--native-txt": "#d7e5df", "--native-dim": "#7c8f88", "--neon": "#39ff88", "--native-gold": "#e8c26a", "--native-warn": "#ff6b6b", "--native-infer": "#39ff88", "--native-tool": "#5aa9e6", "--native-relay": "#e8c26a", "--native-pulse": "#8b7fd4"}
---

# nougen-pulse

## referenceWorld

Harvested read-only from NouGenPulse/src/nougen_pulse/track.html.

## antiPatterns

Reject muddy neutral grays, decorative glassmorphism, neon glow, redundant confirmation modals, and height-crushed full-page downscaling that breaks text legibility.

## materiality

Warm obsidian surfaces (#0d0d0f -> #16161a -> #1f1f26 -> #2a2a34) with subtle 1px structural borders (#2e2e38), burnished NouGen gold (#f2b84b) primary focus, and split-complementary semantic tints for clipboard, full-page, and vault actions.

## density

Compact 320px single-column popup optimized for zero-scroll instant capture, paired with an expansive dark studio canvas for interactive cropping and inspection.

## motionGrammar

Immediate response on toolbar click; hover-aware 1800ms auto-close timer cancels instantly on pointer entry or focus. Disable nonessential transitions under prefers-reduced-motion.

## interactionPhysics

Clicking the toolbar icon fires instant Visible Tab capture to clipboard while keeping the dropdown accessible for Full Page, Select Area, Preview/Crop, and Send to Shards. Any prior confirmation toast is cleared before capture so UI chrome never contaminates screenshots.

## informationHierarchy

Top status banner surfaces live clipboard confirmation and scaled dimensions (e.g., 1568x882 LLM) above primary capture actions. Each capture mode carries a distinct semantic signal color and keyboard shortcut pill (Alt+P, Alt+Shift+F, Alt+Shift+R).

## responsiveBehavior

Popup stays fixed at 320px without horizontal scroll. Preview & Crop Studio scales captured imagery cleanly within 94vw while preserving exact natural-pixel crop coordinates.

## Accessibility

Warm alabaster ink (#f7f5f0) on obsidian canvas (#0d0d0f) exceeds WCAG AAA (>16:1); secondary warm stone (#a6a29a) on panel (#16161a) exceeds AA (>7:1); gold focus (#f2b84b) on canvas exceeds 10:1. Color is always paired with explicit text labels and shortcut badges.

## brandVoice

Direct, verb-first, zero fluff ('Visible Tab', 'Full Page', 'Select Area', 'Copy PNG', 'Apply Crop & Copy'). Status lines report exact pixel dimensions and scaling state.

## iconography

Geometric viewfinder corner brackets in burnished gold (#f2b84b) framing an emerald-signal center aperture dot on a rounded obsidian square.

## dataViz

Dimension badges and crop reticles report exact pixel coordinates and scaling origin (e.g., 'LLM scaled from 3840x28000'). Never fabricate capture success without verified clipboard or download completion.

## stateGrammar

Four explicit operational states: 'copied' (emerald signal #4ade80), 'capturing' (gold progress badge), 'saved-to-shards' (violet signal #a78bfa), and 'error' (coral signal #fb7185 with exact recovery message).

## provenance

Hex custom properties read read-only from NouGenPulse/src/nougen_pulse/track.html (kept as --native-* tokens). Ramp and signals synthesized from seed #39ff88 by tools/nd.py synth.
