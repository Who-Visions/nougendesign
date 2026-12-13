"""Unit tests for tools/design_dna.py (grafted Awwwards-mcp deterministic primitives)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import design_dna as dna  # noqa: E402


def test_verify_bands_exact_and_partial():
    ref = [
        {"label": "header", "height": 80, "background": "#0d0d0f"},
        {"label": "hero", "height": 600, "background": "#16161a"},
        {"label": "footer", "height": 200, "background": "#0d0d0f"},
    ]
    build = [
        {"label": "header", "height": 80, "background": "#0d0d0f"},
        {"label": "hero", "height": 640, "background": "#16161a"},
        {"label": "footer", "height": 200, "background": "#141414"},
    ]
    res = dna.verify_bands(ref, build)
    assert res["score"] == 100
    assert res["verdict"] == "pass"
    assert res["diagnostics"][1]["heightDelta"] == 40.0
    assert res["diagnostics"][2]["bgChanged"] is True

    partial = dna.verify_bands(ref, [build[0]])
    assert partial["score"] == 50
    assert partial["verdict"] == "warn"
    assert partial["refOnly"] == ["hero", "footer"]


def test_extract_ordinal_tokens_strips_urls_and_ranks_deterministically():
    css = """
    .a { color: #f2b84b; background: url(https://evil.test/x.png) #0d0d0f; padding: 12px; border-radius: 8px; font-family: Inter, sans-serif; }
    .b { color: #f2b84b; gap: 12px; border-radius: 5px; }
    """
    out = dna.extract_ordinal_tokens(css, cap=10)
    assert "evil.test" not in out["css"]
    assert out["tokens"]["colors"]["--color-1"] == "#f2b84b"
    assert out["tokens"]["spaces"]["--space-1"] == "12px"
    assert out["tokens"]["radii"]["--radius-1"] in ("5px", "8px")
    assert out["truncated"] is False


def test_build_motion_manifest_honest_measured_flag():
    bands = [{"label": "hero", "selector": "#hero"}]
    unmeasured = dna.build_motion_manifest(bands)
    assert unmeasured["measured"] is False
    assert len(unmeasured["warnings"]) == 1
    assert "prefers-reduced-motion" in unmeasured["reducedMotionPolicy"]

    measured = dna.build_motion_manifest(bands, [{"selector": "#hero", "prop": "opacity", "durationMs": 320}])
    assert measured["measured"] is True
    assert measured["sections"][0]["triggers"][0]["durationMs"] == 320
