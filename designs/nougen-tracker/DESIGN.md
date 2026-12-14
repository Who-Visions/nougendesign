---
name: "nougen-tracker"
version: "1.0.0"
description: "Light operations dashboard for the NouGen Tracker token and spend ledger: warm paper surfaces, ink text, restrained blue series colors."
colors: {"--bg": "#f2f5fb", "--panel": "#e7ecf1", "--panel-solid": "#e7ecf1", "--panel-2": "#dadee5", "--panel-hover": "#ccd1d9", "--line": "#b9bec6", "--line-glow": "#464654", "--text": "#0f1216", "--muted": "#494d54", "--accent": "#0961bd", "--accent-2": "#ffd27d", "--accent-purple": "#614aa5", "--accent-green": "#00722a", "--accent-cyan": "#006c8e", "--danger": "#a02e40", "--warn": "#f2b84b", "--focus": "#0961bd", "--control-ink": "#ffffff", "--surface-1": "#fcfcfb", "--surface-2": "#f2f2ef", "--text-primary": "#0b0b0b", "--text-secondary": "#52514e", "--text-muted": "#78776f", "--good": "#1a7f4b", "--warn-native": "#b06b00", "--crit": "#c0392b", "--series-1": "#2a78d6", "--series-2": "#eb6834", "--series-3": "#1baf7a"}
---

# nougen-tracker

## referenceWorld

Harvested read-only from NouGenTracker/dashboard.html in the relay-named repo; see evidence.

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

Tokens read read-only from NouGenTracker/dashboard.html. Ramp and signal hues synthesized from seed #2a78d6 by tools/nd.py synth; repo-native values kept as brand tokens.
