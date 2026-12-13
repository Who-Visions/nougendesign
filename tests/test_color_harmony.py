"""Unit tests for tools/color_harmony.py (OKLCH perceptual color-theory auditor)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import color_harmony as ch  # noqa: E402


def test_hex_to_oklch_bounds_and_order():
    L_black, C_black, _ = ch.hex_to_oklch("#000000")
    L_white, C_white, _ = ch.hex_to_oklch("#ffffff")
    assert L_black == 0.0 and C_black == 0.0
    assert abs(L_white - 1.0) < 1e-3 and C_white < 1e-3

    # Warm Obsidian surface ramp must ascend in perceptual lightness
    Ls = [ch.hex_to_oklch(h)[0] for h in ("#0d0d0f", "#16161a", "#1f1f26", "#2a2a34")]
    assert Ls == sorted(Ls) and len(set(Ls)) == 4


def test_wcag_contrast_ratio():
    assert ch.contrast_ratio("#ffffff", "#000000") == 21.0
    assert ch.contrast_ratio("#f7f5f0", "#0d0d0f") >= 16.0
    assert ch.contrast_ratio("#a6a29a", "#16161a") >= 7.0


def test_hue_distance_wraparound():
    assert ch.hue_distance(350.0, 10.0) == 20.0
    assert ch.hue_distance(80.0, 200.0) == 120.0


def test_nougen_snap_passes_full_color_harmony_audit():
    spec = json.loads((ROOT / "designs" / "nougen-snap" / "design.json").read_text(encoding="utf-8"))
    report = ch.audit_design(spec)
    assert report["passed"] is True, f"Unexpected findings: {report['findings']}"
    assert report["ramp_monotonic"] is True
    assert report["contrast_ok"] is True
    assert report["hue_collisions"] == []


def test_audit_flags_hue_collision_and_bad_ramp():
    bad = {
        "name": "bad-test",
        "tokens": {
            "--bg": "#202020",
            "--panel": "#101010",  # inverted dark ramp
            "--accent": "#f2b84b",
            "--danger": "#f5c050",  # collides with accent hue
            "--text": "#252525",
        },
        "contrastPairs": [{"ink": "--text", "ground": "--bg"}],
    }
    report = ch.audit_design(bad)
    assert report["passed"] is False
    assert report["ramp_monotonic"] is False
    assert report["contrast_ok"] is False
    assert len(report["hue_collisions"]) == 1
