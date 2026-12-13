#!/usr/bin/env python3
"""3-Direction Redesign Review Board & Mute-Copy First-Screen Gate.

Grafted from ethanplusai/designtaste into NouGenDesign.
Zero external dependencies. Offline-only.
"""

from __future__ import annotations

import html
import re
from typing import Any

EXTERNAL_ASSET_RE = re.compile(r"https?://[^\s\"')]+?\.(?:woff2?|ttf|otf|png|jpg|jpeg|svg|webp)\b", re.IGNORECASE)


def validate_borrow_hygiene(spec: dict[str, Any]) -> dict[str, Any]:
    """Ensure a candidate design spec borrows system tokens, never external copyrighted assets or font URLs."""
    findings: list[str] = []
    tokens = spec.get("tokens") or {}
    for k, v in tokens.items():
        if EXTERNAL_ASSET_RE.search(str(v)):
            findings.append(f"External asset/font URL forbidden in token {k}: {v}")
    return {"passed": len(findings) == 0, "findings": findings}


def evaluate_first_screen_gate(candidate: dict[str, Any]) -> dict[str, Any]:
    """Check whether a candidate declares desktop+phone evidence and passes mute-copy visual clarity."""
    has_desktop = bool(candidate.get("desktopPreview"))
    has_phone = bool(candidate.get("phonePreview"))
    mute_copy_clear = bool(candidate.get("muteCopyClear", False))
    missing = []
    if not has_desktop:
        missing.append("desktopPreview")
    if not has_phone:
        missing.append("phonePreview")
    if not mute_copy_clear:
        missing.append("muteCopyClear")
    return {
        "name": str(candidate.get("name") or "unnamed"),
        "passed": len(missing) == 0,
        "missing": missing,
    }


def generate_review_board_html(
    project_name: str,
    original: dict[str, Any],
    candidates: list[dict[str, Any]],
) -> str:
    """Render a self-contained offline Desktop+Phone review board with a live Mute-Copy toggle."""
    items = [{"kind": "original", **original}] + [
        {"kind": "candidate", **c} for c in (candidates or [])[:3]
    ]

    cards_html: list[str] = []
    for item in items:
        name = html.escape(str(item.get("name") or item["kind"].title()))
        summary = html.escape(str(item.get("summary") or ""))
        desk = html.escape(str(item.get("desktopPreview") or ""))
        phone = html.escape(str(item.get("phonePreview") or ""))
        badge = "ORIGINAL" if item["kind"] == "original" else "DIRECTION"
        cards_html.append(f"""
        <article class="card" data-kind="{item['kind']}">
          <header class="card-hdr">
            <span class="badge">{badge}</span>
            <h2>{name}</h2>
          </header>
          <p class="copy-block">{summary}</p>
          <div class="viewports">
            <div class="vp desktop"><span>Desktop 1440px</span><div class="frame">{desk or 'No preview'}</div></div>
            <div class="vp phone"><span>Phone 390px</span><div class="frame">{phone or 'No preview'}</div></div>
          </div>
        </article>""")

    title = html.escape(project_name or "NouGenDesign Review Board")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>{title}</title>
  <style>
    body {{ margin: 0; background: #0d0d0f; color: #f7f5f0; font-family: Inter, system-ui, sans-serif; padding: 20px; }}
    .bar {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px; border-bottom: 1px solid #2e2e38; padding-bottom: 12px; }}
    .btn {{ background: #1f1f26; color: #f7f5f0; border: 1px solid #2e2e38; border-radius: 6px; padding: 8px 12px; cursor: pointer; font-weight: 600; }}
    .btn.active {{ background: #f2b84b; color: #0d0d0f; border-color: #f2b84b; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; }}
    .card {{ background: #16161a; border: 1px solid #2e2e38; border-radius: 10px; padding: 14px; }}
    .badge {{ font-size: 10px; font-weight: 700; color: #4ade80; letter-spacing: 0.06em; }}
    .copy-block {{ color: #a6a29a; font-size: 13px; transition: filter 120ms ease; }}
    body.mute-copy .copy-block {{ filter: blur(6px); user-select: none; }}
    .viewports {{ display: grid; grid-template-columns: 2fr 1fr; gap: 10px; margin-top: 10px; }}
    .vp {{ background: #0d0d0f; border: 1px solid #2e2e38; border-radius: 6px; padding: 8px; font-size: 11px; color: #a6a29a; }}
    .frame {{ margin-top: 6px; color: #f7f5f0; font-family: Consolas, monospace; word-break: break-all; }}
  </style>
</head>
<body>
  <header class="bar">
    <h1>{title}</h1>
    <button id="mute-btn" class="btn" type="button" onclick="document.body.classList.toggle('mute-copy'); this.classList.toggle('active');">Mute Copy (First-Screen Test)</button>
  </header>
  <main class="grid">{"".join(cards_html)}
  </main>
</body>
</html>
"""
