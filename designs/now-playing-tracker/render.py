#!/usr/bin/env python3
"""Resumable headless renderer: stills t=.35/.65/.9 + 24fps MP4, both orientations.
Usage: ../motion-template/.venv/bin/python render.py [--stills-only]"""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
CHROME = Path(os.environ.get("MOTION_CHROMIUM",
    Path.home()/".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"))

TOKEN_CASES = [
    ("{artists} - {title}", "Nou Gen News - Meta Fell Over (Fourth Meal Special)"),
    ("{first_artist}: {TITLE}", "Nou Gen News: META FELL OVER (FOURTH MEAL SPECIAL)"),
    ("{TITLE:10}", "META FELL ..."),
    ("{album} / {artists}", "Nou Gen News / Nou Gen News"),
    ("{unknown} {title:4}", "{unknown} Meta..."),
]

def render(pw, vertical, stills_only, js_errors):
    tag = "vertical" if vertical else "landscape"
    W, H = (1080, 1920) if vertical else (1920, 1080)
    url = (HERE/"scene.html").as_uri() + "?clean&t=0" + ("&v=vertical" if vertical else "")
    frames = HERE/f"frames-{tag}"; frames.mkdir(exist_ok=True)
    browser = pw.chromium.launch(
        executable_path=str(CHROME) if CHROME.exists() else None,
        args=["--no-sandbox","--disable-dev-shm-usage","--force-color-profile=srgb",
              "--disable-gpu","--disable-software-rasterizer",
              "--run-all-compositor-stages-before-draw"])
    page = browser.new_page(viewport={"width":W,"height":H}, device_scale_factor=1)
    page.on("pageerror", lambda e: js_errors.append(str(e)))
    page.on("console", lambda m: js_errors.append(m.text) if m.type=="error" else None)
    page.goto(url, wait_until="load", timeout=60000)
    page.evaluate("() => document.fonts.ready.then(() => true)")
    cfg = page.evaluate("() => window.__config")
    fonts = {}
    for role in ("display","secondary","mono"):
        fam = cfg["fonts"][role]
        fonts[role] = {"family": fam, "loaded": bool(
            page.evaluate(f"() => document.fonts.check('700 40px \"{fam}\"')"))}
    print(tag, "fonts:", json.dumps(fonts))

    tokens = None
    if not vertical:
        tokens = []
        for fmt, expected in TOKEN_CASES:
            got = page.evaluate(
                "([f]) => window.__formatTrack(f, window.__config.track)", [fmt])
            tokens.append({"format": fmt, "expected": expected, "got": got,
                           "pass": got == expected})
            print("token", fmt, "->", repr(got), "PASS" if got==expected else "FAIL")

    def shoot(t, path):
        for attempt in range(3):
            try:
                page.evaluate("() => document.fonts.ready.then(() => true)")
                page.evaluate(f"() => window.__setProgress({t!r})")
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                page.wait_for_timeout(40)
                page.screenshot(path=str(path), timeout=60000, type="jpeg", quality=92) if str(path).endswith(".jpg") else page.screenshot(path=str(path), timeout=60000)
                return True
            except Exception as e:
                print(f"retry {attempt+1} {tag} t={t}: {e}", file=sys.stderr)
                time.sleep(1.5*(attempt+1))
        return False

    stills = []
    for t in (0.35, 0.65, 0.9):
        p = HERE/f"still-{tag}-t{int(t*100):02d}.png"
        ok = shoot(t, p)
        stills.append({"t": t, "path": str(p), "ok": ok,
                       "md5": hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None})
        print(tag, "still", t, "ok" if ok else "FAILED")

    det = frames/"determinism-check.png"
    shoot(0.65, det); h1 = hashlib.md5(det.read_bytes()).hexdigest()
    shoot(0.2, frames/"determinism-away.png")
    shoot(0.65, det); h2 = hashlib.md5(det.read_bytes()).hexdigest()
    print(tag, "determinism t=0.65:", h1, "vs", h2, "MATCH" if h1==h2 else "MISMATCH")

    result = {"orientation": tag, "size": [W,H], "fonts": fonts, "stills": stills,
              "determinism": {"hash1": h1, "hash2": h2, "match": h1==h2}}
    if tokens is not None: result["token_checks"] = tokens

    if not stills_only:
        fps, n = 24, int(round(cfg["durationMs"]/1000*24))
        for i in range(n):
            fp = frames/f"frame-{i:04d}.jpg"
            if fp.exists() and fp.stat().st_size > 0: continue
            if not shoot(i/max(n-1,1), fp):
                browser.close(); raise SystemExit(f"frame {i} FAILED {tag}")
            if i % 24 == 0: print(tag, f"frame {i}/{n}")
        out = HERE/f"demo-now-playing-{tag}.mp4"
        subprocess.run(["ffmpeg","-y","-framerate",str(fps),
            "-i",str(frames/"frame-%04d.jpg"),"-c:v","libx264","-pix_fmt","yuv420p",
            "-crf","17","-preset","medium","-movflags","+faststart",str(out)],
            check=True, capture_output=True, text=True)
        result["video"] = {"path": str(out), "frames": n, "fps": fps,
                           "md5": hashlib.md5(out.read_bytes()).hexdigest()}
        print(tag, "video:", result["video"])
    browser.close()
    return result

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--stills-only", action="store_true")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright
    js_errors, results = [], []
    with sync_playwright() as pw:
        for vertical in (False, True):
            results.append(render(pw, vertical, args.stills_only, js_errors))
    report = {"results": results, "js_errors": js_errors}
    (HERE/"render-report.json").write_text(json.dumps(report, indent=1))
    print("JS errors:", len(js_errors), js_errors[:5])
    tokens_ok = all(c["pass"] for c in results[0].get("token_checks", []))
    return 0 if not js_errors and tokens_ok else 2

if __name__ == "__main__":
    sys.exit(main())
