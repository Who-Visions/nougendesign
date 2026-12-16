#!/usr/bin/env python3
"""Sequential headless renderer for the 3D-transform scene.html.

One page at a time. Stills at t=0.35/0.65/0.9, then a 24fps frame
sequence via window.__setProgress(t), assembled to H.264 yuv420p MP4.
Resumable: existing frames are skipped. Retries on failure.
Waits for fonts and verifies the intended families loaded before
every screenshot. Reports JS errors; zero is the bar.

Usage:
  ../motion-template/.venv/bin/python render.py [--vertical]
      [--stills-only] [--out demo.mp4] [--fps 24]
Set MOTION_CHROMIUM to override the Chromium executable.
"""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = Path(os.environ.get(
    "MOTION_CHROMIUM",
    Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vertical", action="store_true", help="1080x1920 (?v=1)")
    ap.add_argument("--stills-only", action="store_true")
    ap.add_argument("--out", default=None)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--scene", default="scene.html")
    args = ap.parse_args()

    from playwright.sync_api import sync_playwright

    W, H = (1080, 1920) if args.vertical else (1920, 1080)
    suffix = "-v" if args.vertical else ""
    out_name = args.out or f"demo-g20-doral{suffix}.mp4"
    scene_url = (HERE / args.scene).as_uri() + "?clean&t=0" + ("&v=1" if args.vertical else "")
    frames_dir = HERE / f"frames{suffix}"; frames_dir.mkdir(exist_ok=True)
    js_errors, font_report = [], {}

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=str(CHROME) if CHROME.exists() else None,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--force-color-profile=srgb",
                  "--disable-gpu"])
        page = browser.new_page(viewport={"width": W, "height": H},
                                device_scale_factor=1)
        page.on("pageerror", lambda e: js_errors.append(str(e)))
        page.on("console", lambda m: js_errors.append(m.text) if m.type == "error" else None)
        page.goto(scene_url, wait_until="load", timeout=60000)
        page.evaluate("() => document.fonts.ready.then(() => true)")
        cfg = page.evaluate("() => window.__config")
        for role in ("display", "secondary", "mono"):
            fam = cfg["fonts"][role]
            ok = page.evaluate(f"() => document.fonts.check('700 40px \"{fam}\"')")
            font_report[role] = {"family": fam, "loaded": bool(ok)}
        print("fonts:", json.dumps(font_report))
        if not all(v["loaded"] for v in font_report.values()):
            print("WARNING: a CONFIG font family did not load", file=sys.stderr)

        def shoot(t, path):
            for attempt in range(3):
                try:
                    page.evaluate("() => document.fonts.ready.then(() => true)")
                    page.evaluate(f"() => window.__setProgress({t!r})")
                    page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                    page.wait_for_timeout(30)
                    page.screenshot(path=str(path), timeout=60000, type="jpeg", quality=92) if str(path).endswith(".jpg") else page.screenshot(path=str(path), timeout=60000)
                    return True
                except Exception as e:
                    print(f"retry {attempt+1} t={t}: {e}", file=sys.stderr)
                    time.sleep(1.5 * (attempt + 1))
            return False

        stills = []
        for t in (0.35, 0.65, 0.9):
            p = HERE / f"still{suffix}-t{int(t*100):02d}.png"
            ok = shoot(t, p)
            stills.append({"t": t, "path": str(p), "ok": ok,
                           "md5": hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None})
            print("still", t, "ok" if ok else "FAILED")

        det = frames_dir / "determinism-check.png"
        shoot(0.65, det); h1 = hashlib.md5(det.read_bytes()).hexdigest()
        shoot(0.2, frames_dir / "determinism-away.png")
        shoot(0.65, det); h2 = hashlib.md5(det.read_bytes()).hexdigest()
        print(f"determinism t=0.65: {h1} vs {h2} -> {'MATCH' if h1 == h2 else 'MISMATCH'}")

        result = {"orientation": "vertical" if args.vertical else "landscape",
                  "stills": stills, "fonts": font_report,
                  "determinism": {"t": 0.65, "hash1": h1, "hash2": h2, "match": h1 == h2}}

        if not args.stills_only:
            duration = cfg["durationMs"] / 1000.0
            n = int(round(duration * args.fps))
            for i in range(n):
                fp = frames_dir / f"frame-{i:04d}.jpg"
                if fp.exists() and fp.stat().st_size > 0:
                    continue
                if not shoot(i / max(n - 1, 1), fp):
                    print(f"frame {i} FAILED after retries", file=sys.stderr)
                    result["js_errors"] = js_errors
                    print(json.dumps(result, indent=1)); return 1
                if i % 24 == 0:
                    print(f"frame {i}/{n}")
            out = HERE / out_name
            cmd = ["ffmpeg", "-y", "-framerate", str(args.fps),
                   "-i", str(frames_dir / "frame-%04d.jpg"),
                   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                   "-preset", "medium", "-movflags", "+faststart", str(out)]
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            result["video"] = {"path": str(out), "frames": n, "fps": args.fps,
                               "md5": hashlib.md5(out.read_bytes()).hexdigest()}
            print("video:", result["video"])

        browser.close()

    result["js_errors"] = js_errors
    print("JS errors:", len(js_errors), js_errors[:5])
    (HERE / f"render-report{suffix}.json").write_text(json.dumps(result, indent=1))
    return 0 if not js_errors else 2

if __name__ == "__main__":
    sys.exit(main())
