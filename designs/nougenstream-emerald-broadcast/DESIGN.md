---
name: "nougenstream-emerald-broadcast"
version: "1.0.0"
description: "NouGen//Stream emerald broadcast overlay: emerald clipped panels, neon green top edge, brushed gold rail, pearl lower third."
colors: {"--bg": "#010D09", "--panel": "#055E44", "--panel-2": "#097A58", "--panel-deep": "#022E22", "--line": "#D4AF37", "--text": "#F4FFF9", "--muted": "#10B981", "--accent": "#00FF87", "--accent-dim": "#10B981", "--gold": "#D4AF37", "--gold-light": "#FFF3B0", "--gold-dark": "#8A6623", "--gold-mid": "#C59B27", "--ink-emerald": "#046C4E", "--ink-obsidian": "#111C18", "--ink-muted": "#3B4D46", "--plate": "#FFFFFF", "--plate-2": "#E8EFEA", "--focus": "#00FF87", "--danger": "#ff5a6e", "--control-ink": "#022C22"}
---

# nougenstream-emerald-broadcast

## referenceWorld

Live Twitch overlay for NouGen//Stream, 1920x1080. Source: Who-Visions/NouGenStream tools/ngs_feed.py (overlay themes, commits 60457a3, 7c2bba8) + Antigravity twitch-emerald-gold-overlay.html / twitch-cyan-gold-v2-pro.html.

## antiPatterns

No flat fills on panels (always gradient + gloss), no asymmetric margins (left and right gutters are both 40px), no neon on body text.

## materiality

Glossy broadcast glass: vertical deep gradient panels, 46% gloss cut, 2px neon inset top edge, 2px gold inset bottom edge, 22px clipped corners, brushed gold seam connectors.

## density

Two 900px columns, 40px outer margins and gutter, upper-sixth title, 104px lower third.

## motionGrammar

Side swap slides columns 0.6s cubic-bezier(.65,0,.35,1); counters ease at 10 fps (NGS_TICK_MS=100) to avoid display flicker.

