#!/usr/bin/env python3
"""Perceptual color-theory & OKLCH/WCAG harmony auditor for NouGenDesign specs.

Zero external dependencies. Evaluates any `design.json` on:
1. Exact sRGB -> Linear -> OKLab -> OKLCH conversion (Bjorn Ottosson 2020).
2. Surface elevation monotonicity (--bg -> --panel -> --panel-2 -> --panel-hover).
3. Semantic signal hue separation (ensuring accent/green/cyan/purple/danger do not collide).
4. WCAG 2.1 contrast ratios across declared contrastPairs.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


def parse_hex(color: str) -> tuple[float, float, float] | None:
    s = str(color or "").strip()
    if not s.startswith("#"):
        return None
    h = s[1:]
    if len(h) in (3, 4):  # #rgb / #rgba
        h = "".join(c * 2 for c in h)
    if len(h) == 8:  # #rrggbbaa: alpha is ignored, the colour is measured
        h = h[:6]
    if len(h) != 6:
        return None
    try:
        r = int(h[0:2], 16) / 255.0
        g = int(h[2:4], 16) / 255.0
        b = int(h[4:6], 16) / 255.0
    except ValueError:
        return None
    return (r, g, b)


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_color: str) -> float:
    rgb = parse_hex(hex_color)
    if rgb is None:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    r, g, b = (_srgb_to_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = relative_luminance(fg_hex)
    l2 = relative_luminance(bg_hex)
    hi, lo = (l1, l2) if l1 >= l2 else (l2, l1)
    return round((hi + 0.05) / (lo + 0.05), 2)


def hex_to_oklch(hex_color: str) -> tuple[float, float, float]:
    """Convert #RRGGBB to perceptual OKLCH (L in [0,1], C >= 0, H in [0,360))."""
    rgb = parse_hex(hex_color)
    if rgb is None:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    r, g, b = (_srgb_to_linear(c) for c in rgb)

    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b

    l_ = math.copysign(abs(l) ** (1.0 / 3.0), l)
    m_ = math.copysign(abs(m) ** (1.0 / 3.0), m)
    s_ = math.copysign(abs(s) ** (1.0 / 3.0), s)

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_ = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_

    C = math.hypot(a, b_)
    H = (math.degrees(math.atan2(b_, a)) + 360.0) % 360.0 if C > 1e-6 else 0.0
    return (round(L, 4), round(C, 4), round(H, 2))


def apca_lc(fg_hex: str, bg_hex: str) -> float:
    """APCA-W3 0.0.98G-4g lightness contrast (Lc). Positive = dark text on light, negative = light on dark."""
    def y(hex_color: str) -> float:
        r, g, b = parse_hex(hex_color)
        lum = 0.2126729 * (r ** 2.4) + 0.7151522 * (g ** 2.4) + 0.0721750 * (b ** 2.4)
        return lum + (0.022 - lum) ** 1.414 if lum < 0.022 else lum

    yt, yb = y(fg_hex), y(bg_hex)
    if abs(yb - yt) < 0.0005:
        return 0.0
    if yb > yt:
        c = (yb ** 0.56 - yt ** 0.57) * 1.14
        sapc = 0.0 if c < 0.1 else c - 0.027
    else:
        c = (yb ** 0.65 - yt ** 0.62) * 1.14
        sapc = 0.0 if c > -0.1 else c + 0.027
    return round(sapc * 100, 1)


def hue_distance(h1: float, h2: float) -> float:
    diff = abs(h1 - h2) % 360.0
    return round(min(diff, 360.0 - diff), 2)


# Surface elevation tokens, darkest to lightest on a dark theme.
RAMP_KEYS = ("--bg", "--panel", "--panel-2", "--panel-hover")


def pair_keys(pair: dict[str, Any]) -> tuple[Any, Any]:
    """(ink, ground) token names; accepts the legacy foreground/background shape."""
    return (pair.get("ink") or pair.get("foreground"),
            pair.get("ground") or pair.get("background"))


def audit_design(spec: dict[str, Any]) -> dict[str, Any]:
    tokens: dict[str, str] = spec.get("tokens") or {}
    findings: list[str] = []

    # 1. Surface elevation ramp monotonicity
    ramp_keys = list(RAMP_KEYS)
    ramp: list[dict[str, Any]] = []
    for k in ramp_keys:
        val = tokens.get(k)
        if val and parse_hex(val):
            L, C, H = hex_to_oklch(val)
            ramp.append({"token": k, "hex": val, "L": L, "C": C, "H": H})

    ramp_monotonic = True
    if len(ramp) >= 2:
        is_dark = ramp[0]["L"] < 0.5
        for i in range(len(ramp) - 1):
            delta = (ramp[i + 1]["L"] - ramp[i]["L"]) if is_dark else (ramp[i]["L"] - ramp[i + 1]["L"])
            if delta <= 0:
                ramp_monotonic = False
                findings.append(
                    f"Surface ramp non-monotonic between {ramp[i]['token']} (L={ramp[i]['L']}) and {ramp[i+1]['token']} (L={ramp[i+1]['L']})"
                )
            elif delta < 0.02:
                findings.append(
                    f"Surface step too subtle (dL={delta:.4f}) between {ramp[i]['token']} and {ramp[i+1]['token']}"
                )

    # 2. Semantic signal hue separation
    signal_keys = ["--accent", "--accent-green", "--accent-cyan", "--accent-purple", "--danger"]
    signals: list[dict[str, Any]] = []
    for k in signal_keys:
        val = tokens.get(k)
        if val and parse_hex(val):
            L, C, H = hex_to_oklch(val)
            signals.append({"token": k, "hex": val, "L": L, "C": C, "H": H})

    hue_collisions: list[dict[str, Any]] = []
    for i in range(len(signals)):
        for j in range(i + 1, len(signals)):
            s1, s2 = signals[i], signals[j]
            if s1["C"] < 0.04 or s2["C"] < 0.04:
                continue  # Achromatic tokens do not participate in hue collision checks
            dist = hue_distance(s1["H"], s2["H"])
            if dist < 25.0:
                hue_collisions.append({"a": s1["token"], "b": s2["token"], "degrees": dist})
                findings.append(f"Semantic hue collision ({dist} deg) between {s1['token']} and {s2['token']}")

    # 3. Declared contrastPairs audit
    contrast_results: list[dict[str, Any]] = []
    contrast_ok = True
    for pair in spec.get("contrastPairs") or []:
        ink_k, gnd_k = pair_keys(pair)
        ink_v, gnd_v = tokens.get(ink_k, ""), tokens.get(gnd_k, "")
        if not (parse_hex(ink_v) and parse_hex(gnd_v)):
            continue
        ratio = contrast_ratio(ink_v, gnd_v)
        min_req = 3.0 if pair.get("role") == "ui" else 4.5
        ok = ratio >= min_req
        if not ok:
            contrast_ok = False
            findings.append(f"Contrast fail: {ink_k} on {gnd_k} = {ratio}:1 (need >= {min_req}:1)")
        contrast_results.append({
            "ink": ink_k,
            "ground": gnd_k,
            "ratio": ratio,
            "apca_lc": apca_lc(ink_v, gnd_v),
            "required": min_req,
            "passed": ok,
        })

    return {
        "name": spec.get("name", "unknown"),
        "passed": ramp_monotonic and contrast_ok and len(hue_collisions) == 0,
        "ramp_monotonic": ramp_monotonic,
        "contrast_ok": contrast_ok,
        "hue_collisions": hue_collisions,
        "ramp": ramp,
        "signals": signals,
        "contrast": contrast_results,
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit NouGenDesign color theory (OKLCH + WCAG).")
    parser.add_argument("design_json", type=Path, help="Path to design.json")
    parser.add_argument("--json", action="store_true", help="Emit full JSON report")
    args = parser.parse_args(argv)

    spec = json.loads(args.design_json.read_text(encoding="utf-8"))
    report = audit_design(spec)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status = "PASS" if report["passed"] else "FAIL"
        print(f"[{status}] {report['name']} — ramp={report['ramp_monotonic']} contrast={report['contrast_ok']} collisions={len(report['hue_collisions'])}")
        for f in report["findings"]:
            print(f"  - {f}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
