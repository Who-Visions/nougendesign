#!/usr/bin/env python3
"""Unified NouGenDesign verification gate.

Runs all deterministic quality checks on a design package in one command:
1. Perceptual OKLCH color harmony & WCAG contrast (color_harmony.audit_design)
2. Borrow/IP hygiene — no external copyrighted asset/font URLs (redesign_board.validate_borrow_hygiene)
3. Markdown link & provenance hygiene across designs/*.md (resource_hygiene.audit_directory)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import color_harmony  # noqa: E402
import redesign_board  # noqa: E402
import resource_hygiene  # noqa: E402
import safe_zones  # noqa: E402


_CSS_COLOUR_FN = re.compile(
    r"^(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix)\(.+\)$", re.IGNORECASE)


def _is_css_colour(value: Any) -> bool:
    """A functional CSS colour (rgba(), oklch(), ...) or a var() reference.
    The colour audit cannot measure these, but they are not garbage."""
    if not isinstance(value, str):
        return False
    v = value.strip()
    return bool(_CSS_COLOUR_FN.match(v)) or v.lower().startswith("var(")


def audit_inputs(spec: dict[str, Any]) -> list[str]:
    """Findings for a spec the colour audit cannot actually check.

    color_harmony skips any token that is missing or does not parse, so a
    spec with no colours at all used to pass with nothing audited. Nothing
    to check is a failure, and so is a surface token that is present but
    is not a colour."""
    tokens = spec.get("tokens")
    if not isinstance(tokens, dict):
        return ["design.json has no tokens object; nothing to audit"]
    colours = [k for k, v in tokens.items()
               if isinstance(v, str) and color_harmony.parse_hex(v)]
    findings: list[str] = []
    if not colours:
        findings.append("design.json has no hex colour tokens; nothing to audit")
    for key, value in tokens.items():
        # Anything written as "#..." claims to be a hex colour. If it does
        # not parse, the audit would silently skip it.
        if isinstance(value, str) and value.strip().startswith("#") and key not in colours:
            findings.append(f"Token {key} looks like a hex colour but does not parse: {value!r}")
    for key in color_harmony.RAMP_KEYS:
        if key in tokens and key not in colours and not _is_css_colour(tokens[key]):
            findings.append(f"Surface token {key} is not a colour: {tokens[key]!r}")
    # Accent and ink tokens, when declared, must be colours too.
    for key in ("--accent", "--text"):
        if key in tokens and key not in colours and not _is_css_colour(tokens[key]):
            findings.append(f"Token {key} is not a colour: {tokens[key]!r}")
    # A contrast pair the audit cannot measure is skipped silently, so it
    # would pass unchecked. Both ends must resolve to a hex colour.
    for pair in spec.get("contrastPairs") or []:
        for end, key in zip(("ink", "ground"), color_harmony.pair_keys(pair)):
            val = tokens.get(key) if isinstance(key, str) else None
            if not (isinstance(val, str) and color_harmony.parse_hex(val)):
                findings.append(
                    f"contrastPair {end} {key!r} is missing or not a hex colour; "
                    "pair cannot be measured (use a solid hex stand-in for rgba/var)")
    return findings


def run_package_gate(design_json: Path, designs_root: Path | None = None) -> dict[str, Any]:
    spec = json.loads(design_json.read_text(encoding="utf-8"))
    color_res = color_harmony.audit_design(spec)
    input_findings = audit_inputs(spec)
    layout_res = safe_zones.check_design(spec)
    hygiene_res = redesign_board.validate_borrow_hygiene(spec)
    docs_res = (
        resource_hygiene.audit_directory(designs_root)
        if designs_root and designs_root.is_dir()
        else {"passed": True, "files_checked": 0, "results": []}
    )
    passed = bool(
        not input_findings
        and color_res["passed"] and hygiene_res["passed"]
        and docs_res["passed"] and layout_res["passed"]
    )
    return {
        "package": spec.get("name", design_json.parent.name),
        "passed": passed,
        "color_harmony": bool(color_res["passed"] and not input_findings),
        "borrow_hygiene": hygiene_res["passed"],
        "docs_hygiene": docs_res["passed"],
        "layout_safe_zone": layout_res["passed"],
        "findings": [
            *input_findings,
            *color_res.get("findings", []),
            *hygiene_res.get("findings", []),
            *layout_res.get("findings", []),
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run unified NouGenDesign quality gate.")
    parser.add_argument("design_json", type=Path, help="Path to designs/<pkg>/design.json")
    parser.add_argument("--designs-root", type=Path, default=None, help="Optional designs/ root for markdown hygiene")
    args = parser.parse_args(argv)

    report = run_package_gate(args.design_json, args.designs_root)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
