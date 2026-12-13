"""Unit tests for tools/resource_hygiene.py (offline link & provenance hygiene)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import resource_hygiene as rh  # noqa: E402


def test_audit_markdown_links_flags_insecure_and_duplicates():
    md = """
    - [Good](https://example.com/a)
    - [Dup](https://example.com/a)
    - [Local](http://127.0.0.1:8765/health)
    - [Bad](http://insecure.example.org/x)
    """
    res = rh.audit_markdown_links(md)
    assert res["passed"] is False
    assert res["insecure"] == ["http://insecure.example.org/x"]
    assert res["duplicates"] == ["https://example.com/a"]
    assert res["malformed"] == []


def test_designs_directory_morph_docs_pass_hygiene():
    res = rh.audit_directory(ROOT / "designs")
    assert res["files_checked"] >= 3
    assert res["passed"] is True
