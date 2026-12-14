#!/usr/bin/env python3
"""Unified NouGenDesign CLI (`tools/nd.py`).

Subcommands:
  synth <seed_hex> [--mode dark|light]   Synthesize WCAG+OKLCH theme tokens from one hex
  gate <design.json>                     Run unified OKLCH + borrow + docs quality gate
  dtcg <design.json> <out.json>          Export tokens as W3C DTCG 2025.10 JSON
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

import design_dna as dna  # noqa: E402
import dtcg_export  # noqa: E402
import nougendesign_gate as gate  # noqa: E402
import nougendesign_studio as studio  # noqa: E402


SKIP_DIRS = {"node_modules", ".next", ".git", ".venv", "venv", "dist", "build", "out"}


def harvest_nextjs_tokens(watchtower_root: Path, max_depth: int = 3) -> dict:
    """Recursively discover Next.js apps under watchtower_root and extract ordinal CSS tokens."""
    apps: list[dict] = []
    root = Path(watchtower_root)
    if not root.exists():
        return {"root": str(root), "apps_found": 0, "apps": []}

    def _walk(d: Path, depth: int) -> None:
        if depth > max_depth:
            return
        try:
            entries = list(d.iterdir())
        except OSError:
            return
        has_next = any(e.is_file() and e.name.startswith("next.config.") for e in entries)
        if has_next:
            css_chunks: list[str] = []
            css_files: list[str] = []
            for rel in ("app/globals.css", "src/app/globals.css", "styles/globals.css", "src/styles/globals.css", "styles/tokens.css"):
                p = d / rel
                if p.is_file():
                    try:
                        css_chunks.append(p.read_text(encoding="utf-8", errors="ignore"))
                        css_files.append(rel)
                    except OSError:
                        pass
            extracted = dna.extract_ordinal_tokens("\n".join(css_chunks), cap=12)
            apps.append({
                "app": d.name,
                "path": str(d),
                "cssFiles": css_files,
                "colorCount": len(extracted["tokens"]["colors"]),
                "tokens": extracted["tokens"],
                "truncated": extracted["truncated"],
            })
            return
        for e in entries:
            if e.is_dir() and e.name not in SKIP_DIRS and not e.name.startswith("."):
                _walk(e, depth + 1)

    _walk(root, 0)
    apps.sort(key=lambda a: a["app"].lower())
    return {"root": str(root), "apps_found": len(apps), "apps": apps}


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

    p_dtcg = sub.add_parser("dtcg", help="Export design.json tokens as W3C DTCG 2025.10 JSON")
    p_dtcg.add_argument("design_json", type=Path)
    p_dtcg.add_argument("out_path", type=Path)

    p_all = sub.add_parser("audit-all", help="Audit all designs/*/design.json packages")
    p_all.add_argument("designs_dir", nargs="?", type=Path, default=REPO_ROOT / "designs")

    p_harv = sub.add_parser("harvest-nextjs", help="Recursively harvest CSS tokens from Next.js apps")
    p_harv.add_argument("root_dir", type=Path)
    p_harv.add_argument("--out", type=Path, default=None)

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
    if args.cmd == "dtcg":
        print(json.dumps(dtcg_export.export_file(args.design_json, args.out_path), indent=2))
        return 0
    if args.cmd == "audit-all":
        summary = audit_all_designs(args.designs_dir)
        print(json.dumps(summary, indent=2))
        return 0
    if args.cmd == "harvest-nextjs":
        report = harvest_nextjs_tokens(args.root_dir)
        payload = json.dumps(report, indent=2) + "\n"
        if args.out:
            args.out.write_text(payload, encoding="utf-8")
        print(json.dumps({"apps_found": report["apps_found"], "out": str(args.out) if args.out else None}))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
