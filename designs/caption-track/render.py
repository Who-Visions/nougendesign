#!/usr/bin/env python3
"""Headless renderer: stills + 24fps MP4, landscape and vertical.
Run with the motion-template venv python (playwright lives there):
  ../motion-template/.venv/bin/python render.py [--stills-only]
Deterministic __setProgress(t); resumable frames; JS errors gate."""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
ORIENTS = [("landscape", 1920, 1080, ""), ("vertical", 1080, 1920, "&v=1")]


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills-only", action="store_true")
    ap.add_argument("--fps", type=int, default=24)
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright

    result = {"orientations": {}, "js_errors": []}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=str(CHROME) if CHROME.exists() else None,
            args=["--no-sandbox", "--disable-dev-shm-usage",
                  "--force-color-profile=srgb", "--disable-gpu",
                  "--disable-software-rasterizer",
                  "--run-all-compositor-stages-before-draw"])
        for name, w, h, extra in ORIENTS:
            page = browser.new_page(viewport={"width": w, "height": h})
            page.on("pageerror", lambda e: result["js_errors"].append(str(e)))
            page.on("console", lambda m: result["js_errors"].append(m.text)
                    if m.type == "error" else None)
            page.goto((HERE / "scene.html").as_uri() + "?clean&t=0" + extra,
                      wait_until="load", timeout=60000)
            page.evaluate("() => document.fonts.ready.then(() => true)")
            cfg = page.evaluate("() => window.__config")
            fonts = {}
            for role, fam in cfg["fonts"].items():
                fonts[role] = bool(page.evaluate(
                    f"() => document.fonts.check('700 40px \"{fam}\"')"))
            print(name, "fonts", fonts)

            def shoot(t, path):
                for attempt in range(3):
                    try:
                        page.evaluate("() => document.fonts.ready.then(() => true)")
                        page.evaluate(f"() => window.__setProgress({t!r})")
                        page.evaluate("() => new Promise(r => requestAnimationFrame("
                                      "() => requestAnimationFrame(r)))")
                        page.wait_for_timeout(100)
                        page.screenshot(path=str(path), timeout=60000)
                        return True
                    except Exception as e:
                        print(f"retry {attempt+1} {name} t={t}: {e}", file=sys.stderr)
                        time.sleep(1.5 * (attempt + 1))
                return False

            entry = {"fonts": fonts, "stills": []}
            for t in (0.15, 0.55, 0.9):
                p = HERE / f"still-{name}-t{int(t*100):02d}.png"
                ok = shoot(t, p)
                entry["stills"].append({"t": t, "path": p.name, "ok": ok,
                                        "md5": md5(p)})
                print(name, "still", t, "ok" if ok else "FAILED")
            # determinism spot-check
            det = HERE / f"frames-{name}" / "determinism.png"
            det.parent.mkdir(exist_ok=True)
            shoot(0.55, det); h1 = md5(det)
            shoot(0.2, HERE / f"frames-{name}" / "away.png")
            shoot(0.55, det); h2 = md5(det)
            entry["determinism"] = {"t": 0.55, "match": h1 == h2,
                                    "hash1": h1, "hash2": h2}
            print(name, "determinism", h1 == h2)

            if not args.stills_only:
                duration = cfg["durationMs"] / 1000.0
                n = int(round(duration * args.fps))
                fdir = HERE / f"frames-{name}"
                for i in range(n):
                    fp = fdir / f"frame-{i:04d}.png"
                    if fp.exists() and fp.stat().st_size > 0:
                        continue
                    if not shoot(i / max(n - 1, 1), fp):
                        print(f"{name} frame {i} FAILED", file=sys.stderr)
                        result["orientations"][name] = entry
                        (HERE / "render-report.json").write_text(
                            json.dumps(result, indent=1))
                        return 1
                    if i % 48 == 0:
                        print(name, f"frame {i}/{n}")
                out = HERE / f"demo-{name}.mp4"
                subprocess.run(
                    ["ffmpeg", "-y", "-framerate", str(args.fps),
                     "-i", str(fdir / "frame-%04d.png"),
                     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                     "-preset", "medium", "-movflags", "+faststart", str(out)],
                    check=True, capture_output=True, text=True)
                entry["video"] = {"path": out.name, "frames": n,
                                  "fps": args.fps, "md5": md5(out),
                                  "bytes": out.stat().st_size}
                print(name, "video", entry["video"])
            result["orientations"][name] = entry
            page.close()
        browser.close()

    (HERE / "render-report.json").write_text(json.dumps(result, indent=1))
    print("JS errors:", len(result["js_errors"]), result["js_errors"][:5])
    ok = (not result["js_errors"] and all(
        e["determinism"]["match"] and all(e["fonts"].values())
        for e in result["orientations"].values()))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
