"""Unit tests for tools/nougendesign_gate.py (unified quality gate)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import nougendesign_gate as gate  # noqa: E402


def test_nougen_snap_passes_unified_gate():
    report = gate.run_package_gate(ROOT / "designs" / "nougen-snap" / "design.json", ROOT / "designs")
    assert report["passed"] is True, f"Gate findings: {report['findings']}"
    assert report["color_harmony"] is True
    assert report["borrow_hygiene"] is True
    assert report["docs_hygiene"] is True
