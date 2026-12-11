---
name: "kaedra-methodology"
version: "0.1.0"
description: "Kaedra design methodology: identity-locked virtual model presence, premium editorial surfaces, measured gates over vibes."
colors: {"--bg": "#0f0e0c", "--panel": "#1d1912", "--panel-solid": "#1d1912", "--panel-2": "#282219", "--panel-hover": "#332b1e", "--line": "#777777", "--line-glow": "#777777", "--text": "#f3f3e6", "--muted": "#cbbfa5", "--accent": "#d2a63c", "--accent-2": "#eecd5c", "--accent-purple": "#8b5cf6", "--accent-green": "#22c55e", "--status-verified-text": "#a9c79b", "--status-verified-border": "#a9c79b", "--status-pending-text": "#e8b86d", "--status-pending-border": "#e8b86d", "--status-conflict-text": "#ffb4ab", "--status-conflict-border": "#ffb4ab", "--status-offline-text": "#bdb8ad", "--status-offline-border": "#777777", "--status-sim-text": "#bdb8ad", "--status-sim-border": "#777777", "--danger": "#ffb4ab", "--warn": "#e8b86d", "--focus": "#eecd5c", "--control-ink": "#141414", "--gold-dark": "#bb8525", "--gold-medium": "#d2a63c", "--gold-light": "#eecd5c", "--cream": "#f3f3e6", "--deep-black": "#0f0e0c"}
---

# kaedra-methodology

## referenceWorld

Beyond 3000 luxury editorial: black glass penthouse, purple shards, green circuitry energy, gold trim, broadcast desk authority.

## antiPatterns

Reject skin lightening, slimming, hip locking, deep V for deep U, costume cheapness, plastic shine, generic SaaS grids, unreadable active states, oversized card images, empty photography sections, stats that contradict the roster.

## materiality

Deep black #0F0E0C ground, cream #F3F3E6 text, whosite gold #BB8525/#D2A63C/#EECD5C, shard purple accent, circuitry green accent. Rich fabric, gold hardware, campaign polish; glass only as measured surface, never decoration.

## density

Editorial breathing room around the model; compact metadata. One hero, one roster, one booking action per region. Portrait 3/4 cards, stats subordinate to face.

## motionGrammar

Short deliberate transitions, pose and expression change carries motion. CSS first, React View Transitions for roster to profile morph, lazy Motion for filter reflow, GSAP only for pinned hero story, no React Spring duplicate, no R3F on roster. Transform and opacity only, LCP never animated in, stagger capped under 300ms. Reduced motion disables morph, parallax, stagger and scrub. Never animate identity away from canonical face.

## interactionPhysics

Search and filters must actually filter with empty states. Shortlist persists. Profile modal, booking prefill. Active pill gold ground black text. Keyboard operable cards, focus visible.

## informationHierarchy

Face first, name second, category and stats third. Featured order is data. Gate score and flaw tags beside every look; seedable count beside rail total (mirror over vanity).

## responsiveBehavior

1 column under 480px, 2 at 640, 3-4 at 1024. Search never overflows panel. Drawer only on mobile, single close button, focus trap.

## Accessibility

Body 4.5:1, focus and status 3:1, 44px touch targets, alt text matches imagery, semantic links not buttons for cards, dark theme default with fully implemented light theme.

## brandVoice

Confident, direct, baddie energy. Confidence is not consent, appearance does not diminish authority. No em dashes. Numbers gated and plain, flaws named.

## iconography

Monochrome line icons with labels; shard earrings and gold N pendant are identity marks, not generic icons.

## dataViz

Gate, wpm, token shadow bills and parity overlap as labelled numbers with thresholds; color never alone. Cached vs fresh tokens separate; uncounted cache excluded from cache math.

## stateGrammar

Default, hover, focus, selected, shortlisted, railed-with-flaw (never remix seed), review gate, reject gate, loading, empty filter, fallback image source. Each state named in UI and log.

## provenance

Observed: whosite src/app/globals.css tokens (gold #BB8525/#D2A63C/#EECD5C, cream #F3F3E6, black #1D1912, deep-black #0F0E0C, radius 0.5rem, Raleway/Marcellus) and tailwind.config.js luxury gold #D4AF37 (conflicting second gold system, flagged). Canon: Dave Dec 8-9 2026, shards purple, NouGenAi green circuitry, deep U, 39-27-42, five seven, identity lock, flaw seed guard, pose and color compilers, facial parity gate. Inferred: purple/green hex values below are implementation choices, not observed whosite tokens.
