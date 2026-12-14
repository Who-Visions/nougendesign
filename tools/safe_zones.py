#!/usr/bin/env python3
"""9:16 platform safe-zone data and a layout check for NouGenDesigns packages.

Margins are the published ad-guidance figures at 1080x1920 (YouTube Shorts,
TikTok In-Feed, Instagram/Facebook Reels). Platforms do not promise them for
organic posts; treat as a floor. Sources checked 2026-12-13:
  YouTube Shorts  Google Ads Help vertical video (288 top, 672 bottom, 48 left, 192 right)
  TikTok          In-Feed safe zone file (240 top, 660 bottom, 120 sides, button column below y=840)
  Reels           Meta Ads Guide (14% top, 35% bottom, 6% sides)
Package tokens may tighten, but never relax, these floors via --safe-top/--safe-bottom/--safe-left/--safe-right
and --safe-button-x/--safe-button-y. Smaller button coordinates reserve more area.
"""

from __future__ import annotations

from typing import Any

CANVAS = (1080, 1920)

# top, bottom, left, right margins at 1080x1920, plus button column (x_from, y_from).
PLATFORMS: dict[str, dict[str, Any]] = {
    "shorts": {"top": 288, "bottom": 672, "left": 48, "right": 192, "button": None},
    "tiktok": {"top": 240, "bottom": 660, "left": 120, "right": 120, "button": (780, 840)},
    "reels": {"top": 269, "bottom": 672, "left": 65, "right": 65, "button": None},
}


def all_apps_margins() -> dict[str, Any]:
    return {
        "top": max(p["top"] for p in PLATFORMS.values()),
        "bottom": max(p["bottom"] for p in PLATFORMS.values()),
        "left": max(p["left"] for p in PLATFORMS.values()),
        "right": max(p["right"] for p in PLATFORMS.values()),
        "button": PLATFORMS["tiktok"]["button"],
    }


def check_box(x: float, y: float, w: float, h: float, margins: dict[str, Any] | None = None,
              canvas: tuple[int, int] = CANVAS) -> list[str]:
    m = margins or all_apps_margins()
    cw, ch_ = canvas
    problems: list[str] = []
    if y < m["top"]:
        problems.append("top")
    if y + h > ch_ - m["bottom"]:
        problems.append("bottom")
    if x < m["left"]:
        problems.append("left")
    if x + w > cw - m["right"]:
        problems.append("right")
    btn = m.get("button")
    if btn and (x + w > btn[0]) and (y + h > btn[1]):
        problems.append("button-column")
    return problems


def _int(tokens: dict[str, str], key: str) -> int | None:
    try:
        return int(float(str(tokens[key]).strip()))
    except (KeyError, ValueError, OverflowError):
        return None


def check_design(spec: dict[str, Any]) -> dict[str, Any]:
    """Layout geometry and safe-zone check. Skips packages with no canvas tokens."""
    t: dict[str, str] = spec.get("tokens") or {}
    cw, chh = _int(t, "--canvas-w"), _int(t, "--canvas-h")
    if not (cw and chh):
        return {"passed": True, "checked": False, "findings": []}
    findings: list[str] = []
    fy, fh = _int(t, "--facecam-y"), _int(t, "--facecam-h")
    gy, gh = _int(t, "--gameplay-y"), _int(t, "--gameplay-h")
    dy = _int(t, "--divider-y")
    if None not in (fy, fh, gy, gh):
        if fy + fh != gy:
            findings.append(f"Layout gap/overlap: facecam ends at {fy + fh} but gameplay starts at {gy}")
        if gy + gh != chh:
            findings.append(f"Layout does not fill canvas: gameplay ends at {gy + gh}, canvas height {chh}")
        if dy is not None and dy != gy:
            findings.append(f"Divider y={dy} is not at the facecam/gameplay boundary y={gy}")
    margins = all_apps_margins()
    for key, mk in (("--safe-top", "top"), ("--safe-bottom", "bottom"), ("--safe-left", "left"), ("--safe-right", "right")):
        v = _int(t, key)
        if v is not None:
            margins[mk] = max(margins[mk], v)
    bx, by = _int(t, "--safe-button-x"), _int(t, "--safe-button-y")
    floor_x, floor_y = margins["button"]
    margins["button"] = (min(floor_x, bx) if bx is not None else floor_x,
                         min(floor_y, by) if by is not None else floor_y)
    nx, ny = _int(t, "--nameplate-x"), dy if dy is not None else _int(t, "--nameplate-y")
    if nx is not None and ny is not None:
        bad = check_box(nx, ny, 0, 0, margins, (cw, chh))
        if bad:
            findings.append(f"Nameplate anchor ({nx},{ny}) is inside platform UI: {', '.join(bad)}")
    return {"passed": not findings, "checked": True, "findings": findings}
