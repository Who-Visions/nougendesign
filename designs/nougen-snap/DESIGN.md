---
name: "nougen-snap"
version: "1.0.0"
description: "Warm obsidian and burnished gold visual capture instrument with split-complementary semantic signals for instant clipboard-to-LLM workflows."
colors: {"--bg": "#0d0d0f", "--panel": "#16161a", "--panel-solid": "#16161a", "--panel-2": "#1f1f26", "--panel-hover": "#2a2a34", "--line": "#2e2e38", "--line-glow": "#464654", "--text": "#f7f5f0", "--muted": "#a6a29a", "--accent": "#f2b84b", "--accent-2": "#ffd27d", "--accent-purple": "#a78bfa", "--accent-green": "#4ade80", "--accent-cyan": "#38bdf8", "--danger": "#fb7185", "--warn": "#f2b84b", "--focus": "#f2b84b", "--control-ink": "#0d0d0f"}
---

# nougen-snap

## referenceWorld

Chrome MV3 extension toolbar popup (320px wide), GoFullPage-style Preview & Crop Studio tab, Shadow-DOM region crosshair overlay, and Options workspace.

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

Evolved from nougen-capture and nougen-core with upgraded split-complementary color theory designed in Figma (file GEwDbi4dcQ5qHpurZql5Sc) and validated live in the NouGenSnap Chrome MV3 extension.
