"""Unit tests for tools/nd.py (unified NouGenDesign Studio CLI)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import nd  # noqa: E402


def test_nd_cli_synth_and_gate(capsys):
    rc = nd.main(["synth", "#f2b84b", "--mode", "dark"])
    assert rc == 0
    tokens = json.loads(capsys.readouterr().out)
    assert tokens["--bg"].startswith("#") and tokens["--accent"].startswith("#")

    rc2 = nd.main(["gate", str(ROOT / "designs" / "nougen-snap" / "design.json")])
    assert rc2 == 0
    rep = json.loads(capsys.readouterr().out)
    assert rep["passed"] is True


def test_nd_audit_all_discovers_design_packages():
    summary = nd.audit_all_designs(ROOT / "designs")
    assert summary["total"] >= 5
    snap = [p for p in summary["packages"] if p["package"] == "nougen-snap"]
    assert len(snap) == 1 and snap[0]["passed"] is True


def test_nd_harvest_nextjs_tokens_extracts_css(tmp_path: Path):
    app = tmp_path / "demo-next"
    (app / "src" / "app").mkdir(parents=True)
    (app / "next.config.mjs").write_text("export default {};\n", encoding="utf-8")
    (app / "src" / "app" / "globals.css").write_text(
        ":root { color: #f2b84b; background: #0d0d0f; padding: 16px; border-radius: 8px; }\n",
        encoding="utf-8",
    )
    rep = nd.harvest_nextjs_tokens(tmp_path, max_depth=2)
    assert rep["apps_found"] == 1
    assert rep["apps"][0]["app"] == "demo-next"
    assert rep["apps"][0]["colorCount"] == 2
