"""Unit tests for tools/nougendesign_studio.py (OKLCH theme synthesizer & brand kit exporter)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import color_harmony as ch  # noqa: E402
import nougendesign_studio as studio  # noqa: E402


def test_synthesize_dark_and_light_themes_pass_color_harmony():
    for mode in ("dark", "light"):
        tokens = studio.synthesize_theme_tokens("#f2b84b", mode=mode)
        spec = {
            "name": f"synth-{mode}",
            "tokens": tokens,
            "contrastPairs": [
                {"ink": "--text", "ground": "--bg"},
                {"ink": "--muted", "ground": "--panel"},
                {"ink": "--control-ink", "ground": "--accent"},
                {"ink": "--focus", "ground": "--bg", "role": "ui"},
            ],
        }
        report = ch.audit_design(spec)
        assert report["passed"] is True, f"{mode} findings: {report['findings']}"
        assert report["ramp_monotonic"] is True
        assert report["contrast_ok"] is True
        assert report["hue_collisions"] == []


def test_export_brand_kit_generates_all_five_artifacts(tmp_path: Path):
    res = studio.export_brand_kit(ROOT / "designs" / "nougen-snap" / "design.json", tmp_path, tagline="Capture -> Ctrl+V")
    assert res["passed"] is True
    assert set(res["files"]) == {
        "tailwind.theme.json",
        "og-1200x630.svg",
        "x-header-1500x500.svg",
        "launch-beats-30s.json",
        "gate-report.json",
    }
    for fname in res["files"]:
        assert (tmp_path / fname).exists()
