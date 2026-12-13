"""Unit tests for tools/launch_spec.py (grafted posts-design beat sheet & social SVG compiler)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import launch_spec as ls  # noqa: E402


def test_build_launch_beats_is_gapless_and_bound_to_tokens():
    spec = json.loads((ROOT / "designs" / "nougen-snap" / "design.json").read_text(encoding="utf-8"))
    out = ls.build_launch_beats(spec, "NouGenSnap", "Instant web capture to LLM clipboard", duration_s=30.0)
    assert out["totalDurationS"] == 30.0
    assert len(out["beats"]) == 5
    assert out["beats"][0]["startS"] == 0.0
    assert out["beats"][-1]["endS"] == 30.0
    for i in range(len(out["beats"]) - 1):
        assert out["beats"][i]["endS"] == out["beats"][i + 1]["startS"]
    assert out["beats"][0]["palette"]["accent"] == "#f2b84b"


def test_compile_social_svg_og_and_x_header():
    spec = json.loads((ROOT / "designs" / "nougen-snap" / "design.json").read_text(encoding="utf-8"))
    og = ls.compile_social_svg(spec, "NouGenSnap", "Capture -> Ctrl+V into any LLM", fmt="og")
    assert 'width="1200" height="630"' in og
    assert "#0d0d0f" in og and "#f2b84b" in og

    hdr = ls.compile_social_svg(spec, "NouGenSnap", "Web Capture to Clipboard", fmt="x-header")
    assert 'width="1500" height="500"' in hdr
