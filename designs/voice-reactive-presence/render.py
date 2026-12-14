#!/usr/bin/env python3
"""Resumable headless renderer: stills + 24fps MP4, both orientations.
Usage: ../motion-template/.venv/bin/python render.py [--stills-only]
Demo MP4s mux the real envelope-source audio window so swaps are audible.
"""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
AUDIO = Path.home() / "workspace/your_files/nou-gen-news-muse-outage-90s-third-party-v4-2026-12-14.mp3"

def render(pw, vert: bool, stills_only: bool, report: dict):
    tag = "vert" if vert else "land"
    W, H = (1080, 1920) if vert else (1920, 1080)
    url = (HERE / "scene.html").as_uri() + "?clean&t=0" + ("&v=1" if vert else "")
    frames = HERE / f"frames-{tag}"; frames.mkdir(exist_ok=True)
    errors = []
    browser = pw.chromium.launch(
        executable_path=str(CHROME) if CHROME.exists() else None,
        args=["--no-sandbox", "--disable-dev-shm-usage", "--force-color-profile=srgb",
              "--disable-gpu", "--disable-software-rasterizer",
              "--run-all-compositor-stages-before-draw"])
    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(url, wait_until="load", timeout=60000)
    page.evaluate("() => document.fonts.ready.then(() => true)")
    page.wait_for_timeout(600)
    cfg = page.evaluate("() => window.__config")
    fonts = {}
    for role, fam in cfg["fonts"].items():
        fonts[role] = bool(page.evaluate(
            f"() => document.fonts.check('700 40px \"{fam}\"')"))
    crossings = page.evaluate("() => window.__crossings")

    def shoot(t, path):
        for attempt in range(3):
            try:
                page.evaluate("() => document.fonts.ready.then(() => true)")
                page.evaluate(f"() => window.__setProgress({t!r})")
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                page.wait_for_timeout(5)
                page.screenshot(path=str(path), timeout=60000, type="jpeg", quality=88) if path.suffix==".jpg" else page.screenshot(path=str(path), timeout=60000)
                return True
            except Exception as e:
                print(f"retry {attempt+1} {tag} t={t}: {e}", file=sys.stderr)
                time.sleep(1.5 * (attempt + 1))
        return False

    stills = []
    for t in (0.35, 0.65, 0.9):
        p = HERE / f"still-{tag}-t{int(t*100):02d}.png"
        ok = shoot(t, p)
        stills.append({"t": t, "path": p.name, "ok": ok,
                       "md5": hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None})
    out = None
    if not stills_only:
        fps, dur = 24, cfg["durationMs"] / 1000
        total = int(fps * dur)
        for i in range(total):
            p = frames / f"f{i:04d}.jpg"
            if p.exists() and p.stat().st_size > 0:
                continue
            if not shoot(i / (total - 1), p):
                raise RuntimeError(f"frame {i} failed")
        out = HERE / f"demo-presence-{tag}.mp4"
        cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps),
               "-i", str(frames / "f%04d.jpg")]
        if AUDIO.exists():
            cmd += ["-ss", str(cfg["envelope"]["windowStartSec"]), "-t", str(dur),
                    "-i", str(AUDIO), "-map", "0:v", "-map", "1:a",
                    "-c:a", "aac", "-shortest"]
        cmd += ["-vf", f"scale={W}:{H}:flags=lanczos", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), str(out)]
        subprocess.run(cmd, check=True)
    browser.close()
    report[tag] = {"fonts": fonts, "crossings": crossings, "stills": stills,
                   "jsErrors": errors,
                   "mp4": {"path": out.name,
                           "md5": hashlib.md5(out.read_bytes()).hexdigest(),
                           "bytes": out.stat().st_size} if out else None}
    print(tag, json.dumps(report[tag]))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills-only", action="store_true")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright
    report = {}
    with sync_playwright() as pw:
        render(pw, False, args.stills_only, report)
        render(pw, True, args.stills_only, report)
    (HERE / "render-report.json").write_text(json.dumps(report, indent=1))
    errs = sum(len(v["jsErrors"]) for v in report.values())
    print("JS errors total:", errs)
    sys.exit(1 if errs else 0)

if __name__ == "__main__":
    main()
