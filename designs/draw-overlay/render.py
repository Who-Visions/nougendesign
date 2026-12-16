#!/usr/bin/env python3
"""Resumable headless renderer: stills (circle/route/undo/final) +
24fps MP4, both orientations. Font verify + JS errors (zero bar).
Usage: ../motion-template/.venv/bin/python render.py [--stills-only]"""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
CHROME = Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
STILLS = [("circle", 1500/12000), ("route", 5600/12000),
          ("undo", 8050/12000), ("final", 11800/12000)]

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
    print(tag, "fonts:", fonts)
    # in-page math cross-check
    probe = page.evaluate("""() => {
      const D=window.__draw.strokeState, near=(a,b)=>Math.abs(a-b)<1e-6;
      const checks=[
        ["circle mid-draw p~0.5", Math.abs(D("circle-doral",1350).p-0.5)<0.01],
        ["circle done p=1", near(D("circle-doral",3000).p,1)],
        ["arrow not started", near(D("arrow-miami",2000).p,0)],
        ["undo1 takes x-closed-2", D("x-closed-2",8400).p<0.01 && D("x-closed",8400).p>0.99],
        ["undo2 takes x-closed", D("x-closed",9100).p<0.01],
        ["clear fades all pre-clear ink", D("circle-doral",9750).opacity<0.01 && D("route",9750).opacity<0.01],
        ["final circle redraws post-clear", near(D("circle-final",11500).p,1) && D("circle-final",11500).opacity>0.99],
        ["final arrow done", near(D("arrow-final",12000).p,1)],
      ];
      return checks; }""")
    print(tag, "draw checks:", probe)
    assert all(ok for _,ok in probe), probe
    def shoot(t, path):
        for attempt in range(3):
            try:
                page.evaluate(f"() => window.__setProgress({t!r})")
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                page.wait_for_timeout(5)
                page.screenshot(path=str(path), timeout=60000, type="jpeg", quality=88) if str(path).endswith(".jpg") else page.screenshot(path=str(path), timeout=60000)
                return True
            except Exception as e:
                print(f"retry {attempt+1} t={t}: {e}", file=sys.stderr); time.sleep(1.5*(attempt+1))
        return False
    stills = []
    for name, t in STILLS:
        p = HERE / f"still-{tag}-{name}.png"; ok = shoot(t, p)
        stills.append({"name": name, "t": t, "ok": ok,
                       "md5": hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None})
        print(tag, "still", name, "ok" if ok else "FAILED")
    result = {"orientation": tag, "fonts": fonts, "probe": probe, "stills": stills}
    if not stills_only:
        n = int(round(cfg["durationMs"]/1000*fps))
        for i in range(n):
            fp = frames / f"frame-{i:04d}.jpg"
            if fp.exists() and fp.stat().st_size > 0: continue
            if not shoot(i/max(n-1, 1), fp):
                print("frame", i, "FAILED", file=sys.stderr); break
        out = HERE / f"demo-draw-overlay-{tag}.mp4"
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
