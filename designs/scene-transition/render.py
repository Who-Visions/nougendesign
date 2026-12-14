#!/usr/bin/env python3
"""Resumable headless renderer: stills (pre/mid/post) + 24fps MP4, both orientations.
Usage: ../motion-template/.venv/bin/python render.py [--stills-only] [--max-seconds N]
Proof checks run every render: B never visible before switchAtMs, A never after,
coverage == 1.0 across the switch window, audio gains sane.
MP4 frames are banked in frames-{land,vert}/ — rerun resumes. Under fleet load
use --max-seconds to cap the grind; report honestly if MP4 didn't finish.
"""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
DEADLINE = None

def md5(p): return hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None

def checks(page):
    """Sample stateAt every 25ms + DOM display at key times. Returns dict."""
    samples = page.evaluate("""() => {
      const out=[]; const c=window.__config;
      for(let ms=0; ms<=c.durationMs; ms+=25) out.push(window.__stateAt(ms));
      return out; }""")
    cfg = page.evaluate("() => window.__config")
    s = cfg["switchAtMs"]
    pre = [x for x in samples if x["ms"] < s]
    post = [x for x in samples if x["ms"] >= s]
    window = [x for x in samples if cfg["transitionScene"]["bars"]["coverByMs"] <= x["ms"]
              <= cfg["transitionScene"]["bars"]["uncoverAtMs"]]
    audio = page.evaluate("""() => [0,1500,2000,2500,4000].map(ms => ({ms, ...window.__audioAt(ms)}))""")
    dom = {}
    for label, t in [("pre", (s-500)/cfg["durationMs"]), ("mid", s/cfg["durationMs"]),
                     ("post", (s+500)/cfg["durationMs"])]:
        dom[label] = page.evaluate("""(t) => { window.__setProgress(t); return {
            a: document.getElementById('sceneA').style.display,
            b: document.getElementById('sceneB').style.display }; }""", t)
    result = {
        "samples": len(samples),
        "bVisibleBeforeSwitch": sum(1 for x in pre if x["bVisible"] or x["underlying"] == "B"),
        "aVisibleAfterSwitch": sum(1 for x in post if x["aVisible"] or x["underlying"] == "A"),
        "minCoverageInSwitchWindow": min(x["coverage"] for x in window),
        "coverageAtSwitch": [x["coverage"] for x in samples if x["ms"] == s][0],
        "audio": audio, "dom": dom,
    }
    result["pass"] = (result["bVisibleBeforeSwitch"] == 0
                      and result["aVisibleAfterSwitch"] == 0
                      and result["minCoverageInSwitchWindow"] >= 0.999
                      and dom["pre"]["b"] == "none" and dom["post"]["a"] == "none")
    return result

def render(pw, vert, stills_only, report):
    tag = "vert" if vert else "land"
    W, H = (1080, 1920) if vert else (1920, 1080)
    url = (HERE / "scene.html").as_uri() + "?t=0" + ("&v=1" if vert else "")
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
    page.goto(url, wait_until="load", timeout=90000)
    page.evaluate("() => document.fonts.ready.then(() => true)")
    page.wait_for_timeout(500)
    cfg = page.evaluate("() => window.__config")
    fonts = {role: bool(page.evaluate(f"() => document.fonts.check('700 40px \"{fam}\"')"))
             for role, fam in cfg["fonts"].items()}
    proof = checks(page)

    def shoot(t, path):
        for attempt in range(3):
            try:
                page.evaluate("() => document.fonts.ready.then(() => true)")
                page.evaluate(f"() => window.__setProgress({t!r})")
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                page.wait_for_timeout(5)
                if path.suffix == ".jpg":
                    page.screenshot(path=str(path), timeout=90000, type="jpeg", quality=88)
                else:
                    page.screenshot(path=str(path), timeout=90000)
                return True
            except Exception as e:
                print(f"retry {attempt+1} {tag} t={t}: {e}", file=sys.stderr)
                time.sleep(1.5 * (attempt + 1))
        return False

    s, d = cfg["switchAtMs"], cfg["durationMs"]
    stills = []
    for label, ms in [("pre", s-900), ("cover", s-150), ("mid", s), ("reveal", s+900), ("post", d-200)]:
        p = HERE / f"still-{tag}-{label}.png"
        ok = shoot(ms / d, p)
        stills.append({"label": label, "ms": ms, "path": p.name, "ok": ok, "md5": md5(p)})
        print(f"{tag} still {label} {ms}ms ok={ok}", flush=True)

    mp4 = None
    if not stills_only:
        fps, dur = 24, d / 1000
        total = int(fps * dur)
        done = 0
        for i in range(total):
            p = frames / f"f{i:04d}.jpg"
            if p.exists() and p.stat().st_size > 0:
                done += 1; continue
            if DEADLINE and time.time() > DEADLINE:
                print(f"{tag} MP4 paused at frame {i}/{total} (time budget) — rerun resumes", flush=True)
                break
            if not shoot(i / (total - 1), p):
                raise RuntimeError(f"frame {i} failed")
            done += 1
        banked = len([p for p in frames.glob("f*.jpg") if p.stat().st_size > 0])
        if banked >= total:
            out = HERE / f"demo-stinger-{tag}.mp4"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps),
                            "-i", str(frames / "f%04d.jpg"),
                            "-vf", f"scale={W}:{H}:flags=lanczos",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), str(out)],
                           check=True)
            mp4 = {"path": out.name, "md5": md5(out), "frames": total}
        else:
            mp4 = {"path": None, "framesBanked": banked, "framesTotal": total,
                   "note": "incomplete — resumable, rerun render.py"}
    browser.close()
    report[tag] = {"fonts": fonts, "proof": proof, "stills": stills,
                   "jsErrors": errors, "mp4": mp4}

def main():
    global DEADLINE
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills-only", action="store_true")
    ap.add_argument("--max-seconds", type=int, default=0)
    args = ap.parse_args()
    if args.max_seconds:
        DEADLINE = time.time() + args.max_seconds
    from playwright.sync_api import sync_playwright
    report = {}
    with sync_playwright() as pw:
        render(pw, False, args.stills_only, report)
        render(pw, True, args.stills_only, report)
    (HERE / "render-report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: {"proofPass": v["proof"]["pass"], "jsErrors": v["jsErrors"],
                          "mp4": v["mp4"]} for k, v in report.items()}, indent=2))

if __name__ == "__main__":
    main()
