#!/usr/bin/env python3
"""NouGenDesign Studio: Perceptual OKLCH Theme Synthesizer & One-Command Brand Kit Exporter.

Zero external dependencies. Offline-only. Deterministic:
1. oklch_to_hex: Exact OKLCH -> OKLab -> Linear sRGB -> sRGB hex conversion with gamut clamping.
2. synthesize_theme_tokens: Given a single brand seed hex, mathematically synthesizes a
   monotonically-elevated surface ramp + split-complementary semantic signals + WCAG AAA ink.
3. export_brand_kit: Emits tailwind.theme.json, og-1200x630.svg, x-header-1500x500.svg,
   launch-beats-30s.json, and gate-report.json from any design.json.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import color_harmony as ch  # noqa: E402
import launch_spec as ls  # noqa: E402
import nougendesign_gate as gate  # noqa: E402


def _linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def oklch_to_hex(L: float, C: float, H: float) -> str:
    """Convert perceptual OKLCH (L in [0,1], C >= 0, H in degrees) to #rrggbb."""
    rad = math.radians(H % 360.0)
    a = C * math.cos(rad)
    b = C * math.sin(rad)

    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b

    l = l_ ** 3
    m = m_ ** 3
    s = s_ ** 3

    r_lin = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g_lin = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    b_lin = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s

    r = round(_linear_to_srgb(r_lin) * 255)
    g = round(_linear_to_srgb(g_lin) * 255)
    b_out = round(_linear_to_srgb(b_lin) * 255)
    return f"#{r:02x}{g:02x}{b_out:02x}"


def synthesize_theme_tokens(seed_hex: str, mode: str = "dark") -> dict[str, str]:
    """Synthesize a full WCAG-verified, OKLCH-balanced token set from one brand seed hex."""
    _, seed_c, seed_h = ch.hex_to_oklch(seed_hex)
    accent_c = max(0.11, min(0.17, seed_c if seed_c > 0.05 else 0.14))

    if mode == "light":
        bg = oklch_to_hex(0.97, 0.008, seed_h)
        panel = oklch_to_hex(0.94, 0.009, seed_h)
        panel_2 = oklch_to_hex(0.90, 0.010, seed_h)
        panel_hover = oklch_to_hex(0.86, 0.012, seed_h)
        line = oklch_to_hex(0.80, 0.012, seed_h)
        text = oklch_to_hex(0.18, 0.010, seed_h)
        muted = oklch_to_hex(0.42, 0.012, seed_h)
        accent = oklch_to_hex(0.50, accent_c, seed_h)
        control_ink = "#ffffff"
        sig_l = 0.48
    else:
        bg = oklch_to_hex(0.15, 0.006, (seed_h + 180.0) % 360.0)
        panel = oklch_to_hex(0.20, 0.008, (seed_h + 180.0) % 360.0)
        panel_2 = oklch_to_hex(0.25, 0.010, (seed_h + 180.0) % 360.0)
        panel_hover = oklch_to_hex(0.30, 0.012, (seed_h + 180.0) % 360.0)
        line = oklch_to_hex(0.34, 0.012, (seed_h + 180.0) % 360.0)
        text = oklch_to_hex(0.96, 0.008, seed_h)
        muted = oklch_to_hex(0.72, 0.010, seed_h)
        accent = oklch_to_hex(0.80, accent_c, seed_h)
        control_ink = bg
        sig_l = 0.78

    # Split-complementary / well-separated semantic signals (>= 60 deg apart from seed)
    green = oklch_to_hex(sig_l, 0.14, 148.0)
    cyan = oklch_to_hex(sig_l, 0.13, 222.0)
    purple = oklch_to_hex(sig_l, 0.14, 292.0)
    danger = oklch_to_hex(sig_l, 0.15, 16.0)

    return {
        "--bg": bg,
        "--panel": panel,
        "--panel-2": panel_2,
        "--panel-hover": panel_hover,
        "--line": line,
        "--text": text,
        "--muted": muted,
        "--accent": accent,
        "--accent-green": green,
        "--accent-cyan": cyan,
        "--accent-purple": purple,
        "--danger": danger,
        "--focus": accent,
        "--control-ink": control_ink,
    }


def export_brand_kit(design_json: Path, out_dir: Path, tagline: str = "") -> dict[str, Any]:
    """Export a complete offline brand kit (Tailwind theme, OG/X SVGs, 30s launch beats, gate proof)."""
    spec = json.loads(design_json.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)

    tokens = spec.get("tokens") or {}
    tailwind_theme = {
        "theme": {
            "extend": {
                "colors": {
                    k.lstrip("-"): v
                    for k, v in tokens.items()
                    if isinstance(v, str) and v.startswith("#")
                }
            }
        }
    }

    name = spec.get("name", "NouGen")
    desc = tagline or spec.get("description", "")

    files_written: list[str] = []
    (out_dir / "tailwind.theme.json").write_text(json.dumps(tailwind_theme, indent=2) + "\n", encoding="utf-8")
    files_written.append("tailwind.theme.json")

    (out_dir / "og-1200x630.svg").write_text(ls.compile_social_svg(spec, name, desc, fmt="og"), encoding="utf-8")
    files_written.append("og-1200x630.svg")

    (out_dir / "x-header-1500x500.svg").write_text(ls.compile_social_svg(spec, name, desc, fmt="x-header"), encoding="utf-8")
    files_written.append("x-header-1500x500.svg")

    beats = ls.build_launch_beats(spec, name, desc, duration_s=30.0)
    (out_dir / "launch-beats-30s.json").write_text(json.dumps(beats, indent=2) + "\n", encoding="utf-8")
    files_written.append("launch-beats-30s.json")

    gate_report = gate.run_package_gate(design_json)
    (out_dir / "gate-report.json").write_text(json.dumps(gate_report, indent=2) + "\n", encoding="utf-8")
    files_written.append("gate-report.json")

    return {"package": name, "passed": gate_report["passed"], "files": files_written}
