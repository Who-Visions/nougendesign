#!/usr/bin/env python3
"""Export a NouGenDesigns package to W3C DTCG 2025.10 token JSON.

Colors become structured OKLCH objects with a hex fallback, px/rem strings
become dimension objects, ms/s strings become duration objects, font stacks
become fontFamily arrays. Anything else is kept verbatim under group "raw" so
no token is silently dropped.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import color_harmony as ch  # noqa: E402

_NUM_ONLY = re.compile(r"^-?\d+(?:\.\d+)?$")
_DIM = re.compile(r"^(-?\d+(?:\.\d+)?)(px|rem)$")
_DUR = re.compile(r"^(-?\d+(?:\.\d+)?)(ms|s)$")
_NS = "com.nougen"


def _color(hex_value: str) -> dict[str, Any]:
    L, C, H = ch.hex_to_oklch(hex_value)
    return {
        "$type": "color",
        "$value": {
            "colorSpace": "oklch",
            "components": [round(L, 4), round(C, 4), round(H, 2)],
            "hex": hex_value.lower(),
        },
    }


def _num(text: str) -> float | int:
    value = float(text)
    return int(value) if value.is_integer() else value


def convert_token(value: str) -> tuple[str, dict[str, Any]]:
    v = str(value).strip()
    if v.startswith("#") and ch.parse_hex(v):
        return "color", _color(v)
    m = _DIM.match(v)
    if m:
        return "dimension", {"$type": "dimension", "$value": {"value": _num(m.group(1)), "unit": m.group(2)}}
    m = _DUR.match(v)
    if m:
        return "duration", {"$type": "duration", "$value": {"value": _num(m.group(1)), "unit": m.group(2)}}
    if _NUM_ONLY.match(v):  # unitless number: unit is not guessed from the name
        return "number", {"$type": "number", "$value": _num(v)}
    if "," in v and any(x in v.lower() for x in ("sans", "serif", "mono", "system-ui")):
        fams = [f.strip().strip("'\"") for f in v.split(",") if f.strip()]
        return "fontFamily", {"$type": "fontFamily", "$value": fams}
    return "raw", {"$value": v, "$extensions": {_NS: {"kind": "string"}}}


def export_dtcg(spec: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {
        "$description": spec.get("description", ""),
        "$extensions": {_NS: {"package": spec.get("name"), "version": spec.get("version"), "dtcg": "2025.10"}},
    }
    for name, value in (spec.get("tokens") or {}).items():
        group, token = convert_token(value)
        out.setdefault(group, {})[name.lstrip("-")] = token
    themes = spec.get("themes") or {}
    theme_only: dict[str, dict[str, Any]] = {}
    for theme, overrides in themes.items():
        for name, value in (overrides or {}).items():
            group, token = convert_token(value)
            key = name.lstrip("-")
            # The override may convert to a different group than the base
            # token (e.g. a number overridden by a dimension): find the base
            # token wherever it lives so the override is never dropped.
            node = next((g[key] for g in out.values()
                         if isinstance(g, dict) and key in g and "$value" in g[key]), None)
            if node is None:
                # No base value exists; preserve a typed token under its theme.
                theme_only.setdefault(theme, {})[key] = token
                continue
            entry = node.setdefault("$extensions", {}).setdefault(_NS, {}).setdefault("themes", {})
            entry[theme] = token["$value"]
            if node.get("$type") != token.get("$type"):
                node["$extensions"][_NS].setdefault("themeTypes", {})[theme] = token.get("$type", "raw")
    if theme_only:
        out["$extensions"][_NS]["themeOnly"] = theme_only
    return out


def export_file(design_json: Path, out_path: Path) -> dict[str, Any]:
    tree = export_dtcg(json.loads(design_json.read_text(encoding="utf-8")))
    out_path.write_text(json.dumps(tree, indent=2) + "\n", encoding="utf-8")
    counts = {k: len(v) for k, v in tree.items() if isinstance(v, dict) and not k.startswith("$")}
    return {"out": str(out_path), "groups": counts}


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if len(args) != 2:
        print("usage: dtcg_export.py <design.json> <out.tokens.json>", file=sys.stderr)
        return 2
    print(json.dumps(export_file(Path(args[0]), Path(args[1])), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
