#!/usr/bin/env python3
"""Deterministic Launch-Video Beat Sheet & Social OG/Header SVG Compiler.

Grafted from posts-design/mcp into NouGenDesign.
Zero external dependencies. Offline-only. Binds directly to any `design.json`.
"""

from __future__ import annotations

import html
from typing import Any

SOCIAL_FORMATS = {
    "og": (1200, 630),
    "x-header": (1500, 500),
}

DEFAULT_BEAT_WEIGHTS = [
    ("hook", "Hook — immediate visual payoff", 0.14),
    ("problem", "Friction — what breaks today", 0.18),
    ("demo", "Product in motion — core workflow", 0.36),
    ("proof", "Scoreboard — verified numbers / craft", 0.18),
    ("end-card", "End card — brand mark + URL", 0.14),
]


def build_launch_beats(
    spec: dict[str, Any],
    product_name: str,
    tagline: str,
    duration_s: float = 30.0,
) -> dict[str, Any]:
    """Compile a gapless, non-overlapping launch-video beat sheet bound to design.json tokens."""
    total = max(5.0, float(duration_s))
    tokens = spec.get("tokens") or {}
    bg = tokens.get("--bg", "#0d0d0f")
    accent = tokens.get("--accent", "#f2b84b")
    text = tokens.get("--text", "#f7f5f0")
    font = tokens.get("--font-main", "Inter, system-ui, sans-serif")

    beats: list[dict[str, Any]] = []
    cursor = 0.0
    for idx, (kind, purpose, weight) in enumerate(DEFAULT_BEAT_WEIGHTS):
        if idx == len(DEFAULT_BEAT_WEIGHTS) - 1:
            end = round(total, 2)
        else:
            end = round(cursor + total * weight, 2)
        beats.append({
            "index": idx,
            "kind": kind,
            "purpose": purpose,
            "startS": round(cursor, 2),
            "endS": end,
            "durationS": round(end - cursor, 2),
            "palette": {"bg": bg, "accent": accent, "text": text},
            "font": font,
        })
        cursor = end

    return {
        "schema": "nougen-launch-beats/v1",
        "design": spec.get("name", "unknown"),
        "product": str(product_name).strip(),
        "tagline": str(tagline).strip(),
        "totalDurationS": round(total, 2),
        "beats": beats,
    }


def compile_social_svg(
    spec: dict[str, Any],
    title: str,
    subtitle: str,
    fmt: str = "og",
) -> str:
    """Render a deterministic, token-bound OG (1200x630) or X Header (1500x500) SVG."""
    if fmt not in SOCIAL_FORMATS:
        raise ValueError(f"Unsupported format {fmt!r}; expected one of {sorted(SOCIAL_FORMATS)}")
    w, h = SOCIAL_FORMATS[fmt]
    tokens = spec.get("tokens") or {}
    bg = tokens.get("--bg", "#0d0d0f")
    panel = tokens.get("--panel", "#16161a")
    line = tokens.get("--line", "#2e2e38")
    accent = tokens.get("--accent", "#f2b84b")
    text = tokens.get("--text", "#f7f5f0")
    muted = tokens.get("--muted", "#a6a29a")
    font = html.escape(str(tokens.get("--font-main", "Inter, system-ui, sans-serif")))

    safe_title = html.escape(str(title or spec.get("name", "NouGen"))[:80])
    safe_sub = html.escape(str(subtitle or spec.get("description", ""))[:140])
    badge = html.escape(str(spec.get("name", "NOUGEN")).upper())

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" fill="{bg}" />
  <rect x="40" y="40" width="{w - 80}" height="{h - 80}" rx="16" fill="{panel}" stroke="{line}" stroke-width="2" />
  <rect x="88" y="96" width="160" height="32" rx="6" fill="{bg}" stroke="{accent}" stroke-width="1.5" />
  <text x="168" y="117" text-anchor="middle" fill="{accent}" font-family="{font}" font-size="13" font-weight="700" letter-spacing="1.2">{badge}</text>
  <text x="88" y="{int(h * 0.48)}" fill="{text}" font-family="{font}" font-size="56" font-weight="700">{safe_title}</text>
  <text x="88" y="{int(h * 0.60)}" fill="{muted}" font-family="{font}" font-size="24" font-weight="400">{safe_sub}</text>
  <rect x="88" y="{h - 110}" width="120" height="4" rx="2" fill="{accent}" />
</svg>
"""
