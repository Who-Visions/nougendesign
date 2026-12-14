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


def run_package_gate(design_json: Path, designs_root: Path | None = None) -> dict[str, Any]:
    spec = json.loads(design_json.read_text(encoding="utf-8"))
    color_res = color_harmony.audit_design(spec)
    layout_res = safe_zones.check_design(spec)
    hygiene_res = redesign_board.validate_borrow_hygiene(spec)
    docs_res = (
        resource_hygiene.audit_directory(designs_root)
        if designs_root and designs_root.is_dir()
        else {"passed": True, "files_checked": 0, "results": []}
    )
    passed = bool(color_res["passed"] and hygiene_res["passed"] and docs_res["passed"] and layout_res["passed"])
    return {
        "package": spec.get("name", design_json.parent.name),
        "passed": passed,
        "color_harmony": color_res["passed"],
        "borrow_hygiene": hygiene_res["passed"],
        "docs_hygiene": docs_res["passed"],
        "layout_safe_zone": layout_res["passed"],
        "findings": [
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
