"""Tests for DTCG export, APCA contrast and the 9:16 safe-zone layout check."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import color_harmony as ch  # noqa: E402
import dtcg_export  # noqa: E402
import nougendesign_gate as gate  # noqa: E402
import safe_zones  # noqa: E402

GTA = ROOT / "designs" / "nougen-gta" / "design.json"


def test_apca_known_values_and_polarity():
    assert abs(ch.apca_lc("#000000", "#ffffff") - 106.0) < 0.5
    assert abs(ch.apca_lc("#ffffff", "#000000") + 107.9) < 0.5
    assert ch.apca_lc("#777777", "#777777") == 0.0


def test_contrast_results_carry_lc():
    rep = ch.audit_design(json.loads(GTA.read_text(encoding="utf-8")))
    assert rep["contrast"] and all("apca_lc" in r for r in rep["contrast"])


def test_dtcg_types_and_no_dropped_tokens():
    spec = json.loads(GTA.read_text(encoding="utf-8"))
    tree = dtcg_export.export_dtcg(spec)
    accent = tree["color"]["accent"]["$value"]
    assert accent["colorSpace"] == "oklch" and len(accent["components"]) == 3 and accent["hex"].startswith("#")
    assert tree["dimension"]["radius-md"]["$value"] == {"value": 8, "unit": "px"}
    assert tree["fontFamily"]["font-main"]["$type"] == "fontFamily"
    total = sum(len(v) for k, v in tree.items() if isinstance(v, dict) and not k.startswith("$"))
    assert total == len(spec["tokens"])


def test_dtcg_theme_override_kept():
    spec = {"name": "x", "tokens": {"--bg": "#000000"}, "themes": {"light": {"--bg": "#ffffff"}}}
    node = dtcg_export.export_dtcg(spec)["color"]["bg"]
    assert node["$extensions"]["com.nougen"]["themes"]["light"]["hex"] == "#ffffff"


def test_safe_zone_box_checks():
    assert safe_zones.check_box(150, 700, 700, 90) == []
    assert "bottom" in safe_zones.check_box(150, 1250, 780, 90)
    assert "button-column" in safe_zones.check_box(700, 900, 300, 100)


def test_gta_package_passes_layout_check():
    rep = gate.run_package_gate(GTA)
    assert rep["layout_safe_zone"] is True and rep["passed"] is True


def test_layout_negative_controls():
    spec = json.loads(GTA.read_text(encoding="utf-8"))
    gap = copy.deepcopy(spec)
    gap["tokens"]["--gameplay-y"] = "700"
    assert not safe_zones.check_design(gap)["passed"]
    unsafe = copy.deepcopy(spec)
    unsafe["tokens"]["--nameplate-x"] = "1000"
    assert not safe_zones.check_design(unsafe)["passed"]


def test_package_without_canvas_is_skipped():
    spec = json.loads((ROOT / "designs" / "nougen-snap" / "design.json").read_text(encoding="utf-8"))
    assert safe_zones.check_design(spec) == {"passed": True, "checked": False, "findings": []}
