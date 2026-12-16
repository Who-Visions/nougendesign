#!/usr/bin/env python3
"""Resumable headless renderer for stinger-transition scene.html.

Stills at t=0.35/0.65/0.9 + 24fps H.264 yuv420p MP4, both
orientations (landscape 1920x1080, vertical 1080x1920 via
?v=vertical). Font families verified before screenshots; JS
errors collected and reported — zero is the bar. Existing frames
are skipped (resumable). Run with the motion-template venv:
  ~/workspace/your_files/motion-template/.venv/bin/python render.py
"""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = Path(os.environ.get(
    "MOTION_CHROMIUM",
    Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"))

def render_orientation(page, name, query, viewport, fps, stills_only, result):
    url = (HERE / "scene.html").as_uri() + "?clean&t=0" + query
    page.set_viewport_size(viewport)
    page.goto(url, wait_until="load", timeout=60000)
    page.evaluate("() => document.fonts.ready.then(() => true)")
    cfg = page.evaluate("() => window.__config")
    legs = page.evaluate("() => [window.__config.transitionPointMs + \"ms tp\", window.__config.matteShape, window.__config.duckDepthDb + \"dB\"]")
    fonts = {}
    for role in ("display", "secondary", "mono"):
        fam = cfg["fonts"][role]
        page.evaluate(f"() => document.fonts.load('700 40px \"{fam}\"').then(() => true)")
        ok = page.evaluate(f"() => document.fonts.check('700 40px \"{fam}\"')")
        fonts[role] = {"family": fam, "loaded": bool(ok)}
    print(name, "fonts:", json.dumps(fonts))
    print(name, "legs:", json.dumps(legs))

    def shoot(t, path, careful=True):
        for attempt in range(3):
            try:
                if careful:
                    page.evaluate("() => document.fonts.ready.then(() => true)")
                page.evaluate(f"() => window.__setProgress({t!r})")
                if careful:
                    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                    page.wait_for_timeout(30)
                if str(path).endswith(".jpg"):
                    page.screenshot(path=str(path), timeout=180000,
                                    animations="disabled", type="jpeg", quality=90)
                else:
                    page.screenshot(path=str(path), timeout=180000,
                                    animations="disabled")
                return True
            except Exception as e:
                print(f"retry {attempt+1} {name} t={t}: {e}", file=sys.stderr)
                time.sleep(1.5 * (attempt + 1))
        return False

    entry = {"fonts": fonts, "legs": legs, "stills": []}
    for t in (0.15, 0.42, 0.5, 0.62, 0.85):
        p = HERE / f"still-{name}-t{int(t*100):02d}.png"
        ok = shoot(t, p)
        entry["stills"].append({"t": t, "path": str(p), "ok": ok,
            "md5": hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None})
        print(name, "still", t, "ok" if ok else "FAILED")

    if not stills_only:
        frames_dir = HERE / f"frames-{name}"; frames_dir.mkdir(exist_ok=True)
        duration = cfg["durationMs"] / 1000.0
        n = int(round(duration * fps))
        for i in range(n):
            fp = frames_dir / f"frame-{i:04d}.jpg"
            if fp.exists() and fp.stat().st_size > 0:
                continue
            if not shoot(i / max(n - 1, 1), fp, careful=False):
                print(f"{name} frame {i} FAILED after retries", file=sys.stderr)
                result[name] = entry
                return False
            if i % 48 == 0:
                print(name, f"frame {i}/{n}")
        out = HERE / f"demo-{name}.mp4"
        subprocess.run(["ffmpeg", "-y", "-framerate", str(fps),
                        "-i", str(frames_dir / "frame-%04d.jpg"),
                        "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                        "-preset", "medium", "-movflags", "+faststart", str(out)],
                       check=True, capture_output=True, text=True)
        entry["video"] = {"path": str(out), "frames": n, "fps": fps,
                          "md5": hashlib.md5(out.read_bytes()).hexdigest()}
        print(name, "video:", entry["video"])
    result[name] = entry
    return True

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills-only", action="store_true")
    ap.add_argument("--fps", type=int, default=24)
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright
    js_errors, result = [], {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=str(CHROME) if CHROME.exists() else None,
            args=["--no-sandbox", "--disable-dev-shm-usage",
                  "--force-color-profile=srgb", "--disable-gpu",
                  "--disable-software-rasterizer",
                  "--run-all-compositor-stages-before-draw"])
        page = browser.new_page(viewport={"width": 1920, "height": 1080},
                                device_scale_factor=1)
        page.on("pageerror", lambda e: js_errors.append(str(e)))
        page.on("console", lambda m: js_errors.append(m.text) if m.type == "error" else None)
        ok = render_orientation(page, "landscape", "",
                                {"width": 1920, "height": 1080},
                                args.fps, args.stills_only, result)
        ok = render_orientation(page, "vertical", "&v=vertical",
                                {"width": 1080, "height": 1920},
                                args.fps, args.stills_only, result) and ok
        browser.close()
    result["js_errors"] = js_errors
    print("JS errors:", len(js_errors), js_errors[:5])
    (HERE / "render-report.json").write_text(json.dumps(result, indent=1))
    return 0 if ok and not js_errors else 2

if __name__ == "__main__":
    sys.exit(main())
