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


def _themes_of(tree, key):
    for group in tree.values():
        if isinstance(group, dict) and key in group and "$value" in group[key]:
            return group[key]["$extensions"]["com.nougen"].get("themes", {})
    return None


def test_theme_override_with_changed_type_is_kept():
    from dtcg_export import export_dtcg
    tree = export_dtcg({"name": "x", "tokens": {"--gap": "8"},
                        "themes": {"dense": {"--gap": "4px"}}})
    assert _themes_of(tree, "gap") == {"dense": {"value": 4, "unit": "px"}}


def test_theme_override_for_unknown_token_is_not_dropped():
    from dtcg_export import export_dtcg
    tree = export_dtcg({"name": "x", "tokens": {"--bg": "#101014"},
                        "themes": {"light": {"--only-light": "#ffffff"}}})
    assert all("only-light" not in group for group in tree.values()
               if isinstance(group, dict))
    token = tree["$extensions"]["com.nougen"]["themeOnly"]["light"]["only-light"]
    assert token["$type"] == "color"


def test_theme_only_token_keeps_each_themes_value_and_type_without_a_base():
    from dtcg_export import export_dtcg
    spec = {"tokens": {"--gap": "8"}, "themes": {
        "wide": {"--badge": "12px", "--gap": "12px"},
        "compact": {"--badge": "4"},
    }}
    tree = export_dtcg(spec)
    theme_only = tree["$extensions"]["com.nougen"]["themeOnly"]
    assert theme_only["wide"]["badge"] == {
        "$type": "dimension", "$value": {"value": 12, "unit": "px"},
    }
    assert theme_only["compact"]["badge"] == {"$type": "number", "$value": 4}
    assert all("badge" not in group for group in tree.values() if isinstance(group, dict))
    assert _themes_of(tree, "gap") == {"wide": {"value": 12, "unit": "px"}}
    spec["themes"] = dict(reversed(list(spec["themes"].items())))
    assert export_dtcg(spec)["$extensions"]["com.nougen"]["themeOnly"] == theme_only
    assert "themeOnly" not in export_dtcg({"tokens": {"--gap": "8"}})["$extensions"]["com.nougen"]

def test_unitless_number_is_typed_number_not_raw():
    from dtcg_export import convert_token
    assert convert_token("1080") == ("number", {"$type": "number", "$value": 1080})
    kind, tok = convert_token("0.5")
    assert kind == "number" and tok["$value"] == 0.5


def test_non_numeric_strings_stay_raw():
    from dtcg_export import convert_token
    for v in ("1080px-wide", "-16 LUFS", "1.2.3", "var(--x)"):
        assert convert_token(v)[0] == "raw", v
    assert convert_token("12px")[0] == "dimension"
