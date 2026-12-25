---
name: "nougenstream-cyan-gold"
version: "1.0.0"
description: "NouGen//Stream cyan & gold broadcast overlay: deep cyan clipped panels, cyan neon top edge, brushed gold rail, white pearl lower third."
colors: {"--bg": "#020D12", "--panel": "#084C61", "--panel-2": "#0E7490", "--panel-deep": "#042834", "--line": "#D4AF37", "--text": "#E6FFFF", "--muted": "#7FD8E6", "--accent": "#00E5FF", "--accent-filament": "#E6FFFF", "--gold": "#D4AF37", "--gold-light": "#FFF3B0", "--gold-dark": "#7B5819", "--gold-mid": "#C59B27", "--ink-cyan": "#035E73", "--ink-obsidian": "#0C1B20", "--ink-muted": "#3A5660", "--plate": "#FFFFFF", "--plate-2": "#E6F2F5", "--focus": "#00E5FF", "--danger": "#ff5a6e", "--control-ink": "#042834"}
---

# nougenstream-cyan-gold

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

