"""Unit tests for tools/redesign_board.py (DesignTaste 3-direction board & Mute-Copy gate)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import redesign_board as rb  # noqa: E402


def test_validate_borrow_hygiene_blocks_external_assets():
    clean = {"tokens": {"--bg": "#0d0d0f", "--font-main": "Inter, system-ui, sans-serif"}}
    assert rb.validate_borrow_hygiene(clean)["passed"] is True

    dirty = {"tokens": {"--bg-img": "url(https://competitor.com/hero.png)"}}
    res = rb.validate_borrow_hygiene(dirty)
    assert res["passed"] is False
    assert len(res["findings"]) == 1


def test_evaluate_first_screen_gate():
    good = {"name": "Dir A", "desktopPreview": "a-desk.png", "phonePreview": "a-phone.png", "muteCopyClear": True}
    assert rb.evaluate_first_screen_gate(good)["passed"] is True

    bad = {"name": "Dir B", "desktopPreview": "b-desk.png", "muteCopyClear": False}
    res = rb.evaluate_first_screen_gate(bad)
    assert res["passed"] is False
    assert "phonePreview" in res["missing"]
    assert "muteCopyClear" in res["missing"]


def test_generate_review_board_html_caps_to_three_candidates_and_includes_mute_toggle():
    html_out = rb.generate_review_board_html(
        "NouGenSnap Redesign",
        {"name": "Current", "summary": "Baseline", "desktopPreview": "orig.png", "phonePreview": "orig-m.png"},
        [
            {"name": "D1", "summary": "Obsidian"},
            {"name": "D2", "summary": "Editorial"},
            {"name": "D3", "summary": "Studio"},
            {"name": "D4-overflow", "summary": "Should be capped"},
        ],
    )
    assert "Mute Copy (First-Screen Test)" in html_out
    assert "D3" in html_out
    assert "D4-overflow" not in html_out
