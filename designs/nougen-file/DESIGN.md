---
name: "nougen-file"
version: "1.0.0"
description: "Violet-night desktop file manager for NouGenFile (Electron renderer)."
colors: {"--bg": "#0b0b09", "--panel": "#161612", "--panel-solid": "#161612", "--panel-2": "#22221d", "--panel-hover": "#2e2f28", "--line": "#383932", "--line-glow": "#464654", "--text": "#f2f1f7", "--muted": "#a4a3aa", "--accent": "#c2a6ff", "--accent-2": "#ffd27d", "--accent-purple": "#9cb0ff", "--accent-green": "#73d083", "--accent-cyan": "#3ac9f3", "--danger": "#ff8c96", "--warn": "#f2b84b", "--focus": "#c2a6ff", "--control-ink": "#0b0b09", "--native-bg": "#150d22", "--native-panel": "#1f1530", "--native-text": "#ece6fb", "--native-muted": "#a596c4", "--native-accent": "#8b5cf6", "--native-bar": "#4c2f7a", "--native-bar-hot": "#c084fc", "--native-border": "#33244d", "--native-err": "#f08aa8", "--native-ok": "#5fd3a0", "--native-warn": "#f2c14e", "--native-crit": "#ff6b7a"}
---

# nougen-file

## referenceWorld

Harvested read-only from NouGenFile/src/renderer/styles.css.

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

Hex custom properties read read-only from NouGenFile/src/renderer/styles.css (kept as --native-* tokens). Ramp and signals synthesized from seed #8b5cf6 by tools/nd.py synth.
