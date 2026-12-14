#!/usr/bin/env python3
"""Resumable headless renderer: stills (normal/inverse x loud/quiet) +
24fps MP4, both orientations. Font verify + JS errors (zero bar) +
in-page scale-math probe.
Usage: ../motion-template/.venv/bin/python render.py [--stills-only]"""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
CHROME = Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
STILLS = [("normal-loud", 2040/12000), ("normal-quiet", 1280/12000),
          ("inverse-loud", 8040/12000), ("inverse-quiet", 7280/12000)]

def run_orientation(pw, vertical, stills_only, fps=24):
    tag = "v" if vertical else "h"
    W, H = (1080, 1920) if vertical else (1920, 1080)
    url = (HERE / "scene.html").as_uri() + "?clean" + ("&v" if vertical else "")
    frames = HERE / f"frames-{tag}"; frames.mkdir(exist_ok=True)
    js_errors = []
    browser = pw.chromium.launch(
        executable_path=str(CHROME) if CHROME.exists() else None,
        args=["--no-sandbox", "--disable-dev-shm-usage", "--force-color-profile=srgb",
              "--disable-gpu", "--disable-software-rasterizer",
              "--run-all-compositor-stages-before-draw"])
    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    page.on("pageerror", lambda e: js_errors.append(str(e)))
    page.on("console", lambda m: js_errors.append(m.text) if m.type == "error" else None)
    page.goto(url, wait_until="load", timeout=60000)
    page.evaluate("() => document.fonts.ready.then(() => true)")
    cfg = page.evaluate("() => window.__config")
    fonts = {}
    for role, fam in cfg["fonts"].items():
        page.evaluate(f"() => document.fonts.load('700 40px \"{fam}\"').then(() => true)")
        fonts[role] = bool(page.evaluate(f"() => document.fonts.check('700 40px \"{fam}\"')"))
    print(tag, "fonts:", fonts, flush=True)
    probe = page.evaluate("""() => { const S = window.__scale; return {
      peak: S.peak, trough: S.trough, envMs: S.envMs,
      scalePeakNormal: S.scaleAt(S.peak.tMs, false),
      scalePeakInverse: S.scaleAt(S.peak.tMs, true),
      scaleTroughNormal: S.scaleAt(S.trough.tMs, false),
      scaleTroughInverse: S.scaleAt(S.trough.tMs, true),
      inverseFirstHalf: S.inverseAt(1000), inverseSecondHalf: S.inverseAt(7000) }; }""")
    print(tag, "scale probe:", probe, flush=True)
    def shoot(t, path):
        for attempt in range(3):
            try:
                page.evaluate("() => document.fonts.ready.then(() => true)")
                page.evaluate(f"() => window.__setProgress({t!r})")
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                page.wait_for_timeout(5)
                if str(path).endswith(".jpg"):
                    page.screenshot(path=str(path), timeout=60000, type="jpeg", quality=88)
                else:
                    page.screenshot(path=str(path), timeout=60000)
                return True
            except Exception as e:
                print(f"retry {attempt+1} t={t}: {e}", file=sys.stderr); time.sleep(1.5*(attempt+1))
        return False
    stills = []
    for name, t in STILLS:
        p = HERE / f"still-{tag}-{name}.png"; ok = shoot(t, p)
        stills.append({"name": name, "t": t, "ok": ok,
                       "md5": hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None})
        print(tag, "still", name, "ok" if ok else "FAILED", flush=True)
    result = {"orientation": tag, "fonts": fonts, "probe": probe, "stills": stills}
    if not stills_only:
        n = int(round(cfg["durationMs"]/1000*fps))
        for i in range(n):
            fp = frames / f"frame-{i:04d}.jpg"
            if fp.exists() and fp.stat().st_size > 0: continue
            if not shoot(i/max(n-1, 1), fp):
                print("frame", i, "FAILED", file=sys.stderr); break
            if i % 48 == 0: print(tag, "frame", i, "/", n, flush=True)
        out = HERE / f"demo-scale-to-sound-{tag}.mp4"
        subprocess.run(["ffmpeg", "-y", "-framerate", str(fps), "-i", str(frames/"frame-%04d.jpg"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                        "-movflags", "+faststart", str(out)], check=True,
                       capture_output=True, text=True)
        result["mp4"] = str(out)
        result["mp4_md5"] = hashlib.md5(out.read_bytes()).hexdigest()
    result["js_errors"] = js_errors
    browser.close()
    return result

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--stills-only", action="store_true")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        results = [run_orientation(pw, False, args.stills_only),
                   run_orientation(pw, True, args.stills_only)]
    (HERE/"render-report.json").write_text(json.dumps(results, indent=1))
    errs = sum(len(r["js_errors"]) for r in results)
    print("JS errors:", errs)
    print(json.dumps(results, indent=1)[:2000])
    sys.exit(1 if errs else 0)
if __name__ == "__main__": main()
