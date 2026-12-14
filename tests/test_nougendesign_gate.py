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



def _gate_on(tmp_path, spec):
    import json
    path = tmp_path / "design.json"
    path.write_text(json.dumps(spec), encoding="utf-8")
    return gate.run_package_gate(path)


def test_empty_spec_fails_instead_of_passing_unaudited(tmp_path):
    report = _gate_on(tmp_path, {})
    assert report["passed"] is False
    assert report["color_harmony"] is False
    assert any("nothing to audit" in f for f in report["findings"])


def test_spec_without_any_colour_fails(tmp_path):
    report = _gate_on(tmp_path, {"name": "x", "tokens": {"--radius": "8px"}})
    assert report["passed"] is False


def test_surface_token_that_is_not_a_colour_fails(tmp_path):
    report = _gate_on(tmp_path, {"name": "x", "tokens": {
        "--bg": "notacolor", "--panel": "#1a1a1f", "--accent": "#8b5cf6"}})
    assert report["passed"] is False
    assert any("--bg" in f for f in report["findings"])


def test_every_shipped_package_still_passes_the_input_check():
    import json
    root = Path(__file__).resolve().parents[1] / "designs"
    specs = sorted(root.glob("*/design.json"))
    assert specs
    for path in specs:
        spec = json.loads(path.read_text(encoding="utf-8"))
        assert gate.audit_inputs(spec) == [], path.parent.name


def test_one_junk_hex_among_valid_colours_fails(tmp_path):
    report = _gate_on(tmp_path, {"name": "x", "tokens": {
        "--bg": "#101014", "--panel": "#1a1a1f", "--accent": "#zzzzzz"}})
    assert report["passed"] is False
    assert any("--accent" in f for f in report["findings"])

def test_junk_accent_token_fails(tmp_path):
    report = _gate_on(tmp_path, {"name": "x", "tokens": {
        "--bg": "#101014", "--accent": "zzz", "--text": "#eeeeee"}})
    assert report["passed"] is False
    assert any("--accent" in f for f in report["findings"])


def test_unmeasurable_contrast_pair_fails(tmp_path):
    report = _gate_on(tmp_path, {"name": "x",
        "tokens": {"--bg": "#101014", "--text": "#eeeeee"},
        "contrastPairs": [{"ink": "--text", "ground": "--nope"}]})
    assert report["passed"] is False
    assert any("--nope" in f for f in report["findings"])


def test_contrast_pair_on_rgb_colour_fails(tmp_path):
    report = _gate_on(tmp_path, {"name": "x",
        "tokens": {"--bg": "#101014", "--text": "rgb(10, 10, 10)"},
        "contrastPairs": [{"ink": "--text", "ground": "--bg"}]})
    assert report["passed"] is False
    assert any("--text" in f for f in report["findings"])


def test_alpha_hex_is_a_colour_not_junk(tmp_path):
    report = _gate_on(tmp_path, {"name": "x", "tokens": {
        "--bg": "#11223344", "--panel": "#1a1a1fcc", "--accent": "#8b5cf6"}})
    assert not any("does not parse" in f for f in report["findings"])
    assert gate.color_harmony.parse_hex("#11223344") is not None
    assert gate.color_harmony.parse_hex("#11223") is None
