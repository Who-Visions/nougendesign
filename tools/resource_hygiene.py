#!/usr/bin/env python3
"""Offline link & provenance hygiene auditor for NouGenDesign markdown and specs.

Grafted from reinaldosimoes/design-resources (link-health discipline).
Zero external dependencies. Offline-only.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def audit_markdown_links(markdown_text: str) -> dict[str, Any]:
    """Audit all Markdown links for HTTPS hygiene, malformed URLs, and duplicate targets."""
    links = MD_LINK_RE.findall(str(markdown_text or ""))
    seen: set[str] = set()
    duplicates: list[str] = []
    insecure: list[str] = []
    malformed: list[str] = []

    for _label, url in links:
        if url.startswith("#") or url.startswith("./") or url.startswith("../"):
            continue
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https", "figma"):
            if "://" in url:
                malformed.append(url)
            continue
        if not parsed.netloc:
            malformed.append(url)
            continue
        if parsed.scheme == "http" and (parsed.hostname or "").lower() not in LOCAL_HOSTS:
            insecure.append(url)
        if url in seen:
            duplicates.append(url)
        else:
            seen.add(url)

    return {
        "passed": len(insecure) == 0 and len(malformed) == 0,
        "total_links": len(links),
        "unique_urls": len(seen),
        "insecure": insecure,
        "malformed": malformed,
        "duplicates": duplicates,
    }


def audit_directory(designs_dir: Path) -> dict[str, Any]:
    """Audit all top-level morph/guide markdown files under a designs directory."""
    files = sorted(designs_dir.glob("*.md"))
    per_file: list[dict[str, Any]] = []
    all_ok = True
    for f in files:
        res = audit_markdown_links(f.read_text(encoding="utf-8"))
        res["file"] = f.name
        if not res["passed"]:
            all_ok = False
        per_file.append(res)
    return {"passed": all_ok, "files_checked": len(per_file), "results": per_file}
