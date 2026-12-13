#!/usr/bin/env python3
"""Deterministic Design DNA primitives grafted from Awwwards-mcp into NouGenDesign.

Zero external dependencies. Offline-only (no network, no browser required):
1. verify_bands: Dice-score structural comparison between reference and build band maps.
2. extract_ordinal_tokens: Frequency-ranked, deduped ordinal CSS token extraction
   (--color-1, --space-1, --radius-1, --font-1) without semantic guessing or URLs.
3. build_motion_manifest: Deterministic motion.manifest.json scaffold with explicit
   `measured` flag and always-on prefers-reduced-motion guard.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
RGB_RE = re.compile(r"rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+(?:\s*,\s*[\d.]+)?\s*\)")
PX_REM_RE = re.compile(r"\b\d+(?:\.\d+)?(?:px|rem|em)\b")
URL_RE = re.compile(r"url\([^)]*\)", re.IGNORECASE)


def _norm_label(band: dict[str, Any]) -> str:
    return str(band.get("label") or band.get("tag") or "").strip().lower()


def verify_bands(ref_bands: list[dict[str, Any]], build_bands: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare reference vs build section band maps using Dice similarity + diagnostics."""
    ref_labels = [_norm_label(b) for b in ref_bands if _norm_label(b)]
    build_labels = [_norm_label(b) for b in build_bands if _norm_label(b)]

    if not ref_labels and not build_labels:
        return {
            "score": 0,
            "verdict": "unknown",
            "matched": [],
            "refOnly": [],
            "buildOnly": [],
            "diagnostics": [],
        }

    ref_idx = {lbl: i for i, lbl in enumerate(ref_labels)}
    build_idx = {lbl: i for i, lbl in enumerate(build_labels)}
    ref_set, build_set = set(ref_idx), set(build_idx)

    matched = sorted(ref_set & build_set, key=lambda l: ref_idx[l])
    ref_only = [l for l in ref_labels if l not in build_set]
    build_only = [l for l in build_labels if l not in ref_set]

    dice = (2.0 * len(matched)) / (len(ref_set) + len(build_set)) if (ref_set or build_set) else 0.0
    score = round(dice * 100)
    verdict = "pass" if score >= 80 else ("warn" if score >= 50 else "fail")

    diagnostics: list[dict[str, Any]] = []
    prev_build_pos = -1
    for lbl in matched:
        ri, bi = ref_idx[lbl], build_idx[lbl]
        rb, bb = ref_bands[ri], build_bands[bi]
        order_ok = bi > prev_build_pos
        prev_build_pos = bi
        rh = float(rb.get("height", 0) or 0)
        bh = float(bb.get("height", 0) or 0)
        diagnostics.append({
            "label": lbl,
            "refIndex": ri,
            "buildIndex": bi,
            "orderPreserved": order_ok,
            "heightDelta": round(bh - rh, 1),
            "bgChanged": str(rb.get("background", "")).lower() != str(bb.get("background", "")).lower(),
        })

    return {
        "score": score,
        "verdict": verdict,
        "matched": matched,
        "refOnly": ref_only,
        "buildOnly": build_only,
        "diagnostics": diagnostics,
    }


def extract_ordinal_tokens(css_text: str, cap: int = 16) -> dict[str, Any]:
    """Deterministically extract frequency-ranked ordinal tokens from raw CSS (no URLs, no semantic guesses)."""
    sanitized = URL_RE.sub("", str(css_text or ""))
    colors: Counter[str] = Counter()
    radii: Counter[str] = Counter()
    spaces: Counter[str] = Counter()
    fonts: Counter[str] = Counter()

    for m in HEX_RE.findall(sanitized):
        colors[m.lower()] += 1
    for m in RGB_RE.findall(sanitized):
        norm = re.sub(r"\s+", "", m.lower())
        if norm not in ("rgba(0,0,0,0)", "rgb(0,0,0)"):
            colors[norm] += 1

    for decl in re.split(r"[;{}]", sanitized):
        if ":" not in decl:
            continue
        prop, val_raw = decl.split(":", 1)
        prop_l = prop.strip().lower()
        val_s = val_raw.strip()
        if "border-radius" in prop_l:
            for v in PX_REM_RE.findall(val_s):
                radii[v] += 1
        elif any(k in prop_l for k in ("padding", "margin", "gap")):
            for v in PX_REM_RE.findall(val_s):
                if v not in ("0px", "0rem"):
                    spaces[v] += 1
        elif prop_l == "font-family":
            val = val_s.strip("\"'")
            if val:
                fonts[val] += 1

    notes: list[str] = []
    truncated = False

    def _to_ordinals(prefix: str, counter: Counter[str]) -> dict[str, str]:
        nonlocal truncated
        ranked = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))
        if len(ranked) > cap:
            truncated = True
            notes.append(f"{prefix} capped at {cap} of {len(ranked)} unique values")
            ranked = ranked[:cap]
        return {f"--{prefix}-{i + 1}": val for i, (val, _) in enumerate(ranked)}

    tokens = {
        "colors": _to_ordinals("color", colors),
        "spaces": _to_ordinals("space", spaces),
        "radii": _to_ordinals("radius", radii),
        "fonts": _to_ordinals("font", fonts),
    }

    css_lines = [":root {"]
    for group in ("colors", "spaces", "radii", "fonts"):
        for k, v in tokens[group].items():
            css_lines.append(f"  {k}: {v};")
    css_lines.append("}")

    return {
        "tokens": tokens,
        "css": "\n".join(css_lines),
        "truncated": truncated,
        "notes": notes,
    }


def build_motion_manifest(
    bands: list[dict[str, Any]],
    census_anims: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a deterministic motion.manifest.json scaffold with reduced-motion guard."""
    anims = list(census_anims or [])
    warnings: list[str] = []
    sections: list[dict[str, Any]] = []

    for i, b in enumerate(bands or []):
        label = _norm_label(b) or f"section-{i}"
        selector = str(b.get("selector") or b.get("tag") or f"[data-band='{label}']")
        matched_anims = [a for a in anims if str(a.get("selector", "")).strip() == selector]
        sections.append({
            "index": i,
            "label": label,
            "selector": selector,
            "triggers": matched_anims,
        })

    measured = len(anims) > 0
    if not measured:
        warnings.append("No measured animation census supplied; manifest.measured remains false.")

    return {
        "schema": "nougen-motion-manifest/v1",
        "measured": measured,
        "reducedMotionPolicy": "prefers-reduced-motion: reduce -> disable scrub/parallax and snap to final opacity/transform",
        "sectionCount": len(sections),
        "censusAnimCount": len(anims),
        "sections": sections,
        "warnings": warnings,
    }
