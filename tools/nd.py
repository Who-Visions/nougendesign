#!/usr/bin/env python3
"""Unified NouGenDesign CLI (`tools/nd.py`).

Subcommands:
  synth <seed_hex> [--mode dark|light]   Synthesize WCAG+OKLCH theme tokens from one hex
  gate <design.json>                     Run unified OKLCH + borrow + docs quality gate
  kit <design.json> <out_dir>            Export 5-file Brand Kit (Tailwind, OG, X-Header, Beats, Gate)
  audit-all [designs_dir]                Audit every designs/*/design.json in the repo
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import nougendesign_gate as gate  # noqa: E402
import nougendesign_studio as studio  # noqa: E402


def audit_all_designs(designs_dir: Path) -> dict:
    specs = sorted(designs_dir.glob("*/design.json"))
    results = []
    passed_count = 0
    for spec_path in specs:
        rep = gate.run_package_gate(spec_path)
        if rep["passed"]:
            passed_count += 1
        results.append(rep)
    return {
        "total": len(results),
        "passed": passed_count,
        "failed": len(results) - passed_count,
        "packages": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="nd", description="NouGenDesign Studio CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_synth = sub.add_parser("synth", help="Synthesize OKLCH+WCAG theme tokens from one hex")
    p_synth.add_argument("seed_hex")
    p_synth.add_argument("--mode", choices=["dark", "light"], default="dark")

    p_gate = sub.add_parser("gate", help="Run unified quality gate on a design.json")
    p_gate.add_argument("design_json", type=Path)

    p_kit = sub.add_parser("kit", help="Export 5-file Brand Kit from a design.json")
    p_kit.add_argument("design_json", type=Path)
    p_kit.add_argument("out_dir", type=Path)
    p_kit.add_argument("--tagline", default="")

    p_all = sub.add_parser("audit-all", help="Audit all designs/*/design.json packages")
    p_all.add_argument("designs_dir", nargs="?", type=Path, default=REPO_ROOT / "designs")

    args = parser.parse_args(argv)

    if args.cmd == "synth":
        print(json.dumps(studio.synthesize_theme_tokens(args.seed_hex, mode=args.mode), indent=2))
        return 0
    if args.cmd == "gate":
        rep = gate.run_package_gate(args.design_json, REPO_ROOT / "designs")
        print(json.dumps(rep, indent=2))
        return 0 if rep["passed"] else 1
    if args.cmd == "kit":
        res = studio.export_brand_kit(args.design_json, args.out_dir, tagline=args.tagline)
        print(json.dumps(res, indent=2))
        return 0 if res["passed"] else 1
    if args.cmd == "audit-all":
        summary = audit_all_designs(args.designs_dir)
        print(json.dumps(summary, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
