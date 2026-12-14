#!/usr/bin/env python3
"""Sequential headless renderer + chain-math unit checks for scene.html.

Stills at each filter stage (landscape) + t=0.35/0.65/0.9 (vertical),
then 24fps frame sequences both orientations, H.264 yuv420p MP4.
Resumable: existing frames skipped. Retries on failure. Fonts verified
before screenshots. JS errors reported; zero is the bar.

Usage: ../motion-template/.venv/bin/python render.py [--stills-only]
"""
import argparse, base64, hashlib, json, math, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
FPS = 24

def ease_out_expo(x):
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)

def expected_strength(cfg, i, ms):
    f = cfg["filters"][i]
    if not f["enabled"]:
        return 0.0
    start = cfg["chainStartMs"] + i * cfg["staggerMs"]
    x = min(1.0, max(0.0, (ms - start) / f["animateInMs"]))
    return ease_out_expo(x)

def unit_checks(page, cfg):
    checks = []
    dur = cfg["durationMs"]
    samples = [0, 599, 600, 1050, 1500, 2700, 5000, 7500, 9900, 12000]
    for i in range(len(cfg["filters"])):
        got = page.evaluate(
            "([i, samples]) => samples.map(ms => window.__fxMath.strengthAt(i, ms))",
            [i, samples])
        for ms, g in zip(samples, got):
            e = expected_strength(cfg, i, ms)
            checks.append((f"strength f{i}@{ms}ms", abs(g - e) < 1e-9,
                           f"got {g} want {e}"))
    # chain string at full strength names every stage in CONFIG order
    chain = page.evaluate("() => window.__applyChain(window.__config.durationMs)")
    tokens = ["saturate", "blur(", "url(\"#fx-sharpen\")", "url(\"#fx-chroma\")",
              "url(\"#fx-luma\")", "url(\"#fx-disp\")", "drop-shadow"]
    # Chromium serializes url(#id) with or without quotes; normalize
    norm = chain.replace('"', "")
    pos = [norm.find(t.replace('"', "")) for t in tokens]
    checks.append(("chain stages present", all(p >= 0 for p in pos),
                   f"chain={chain[:220]}"))
    checks.append(("chain order = CONFIG order",
                   pos == sorted(pos), f"pos={pos}"))
    # bypass: disabled filter contributes nothing (simulate via strength)
    got = page.evaluate("""() => { const c = window.__config;
        const was = c.filters[1].enabled; c.filters[1].enabled = false;
        const s = window.__fxMath.strengthAt(1, c.durationMs);
        const ch = window.__applyChain(c.durationMs);
        c.filters[1].enabled = was; window.__applyChain(c.durationMs);
        return {s, hasBlur: ch.includes("blur(")}; }""")
    checks.append(("disabled filter bypassed",
                   got["s"] == 0 and not got["hasBlur"], f"got {got}"))
    # wipe monotone + endpoints
    wipes = page.evaluate(
        "([dur]) => [0, .25, .5, .75, 1].map(f => window.__fxMath.wipeAt(f*dur))",
        [dur])
    checks.append(("wipe endpoints", abs(wipes[0] - 0.08) < 0.02
                   and abs(wipes[-1] - 0.5) < 0.02, f"wipes={wipes}"))
    checks.append(("wipe sweeps then settles 50/50",
                   wipes[3] > 0.8 and abs(wipes[-1] - 0.5) < 0.02,
                   f"wipes={wipes}"))
    passed = sum(1 for _, ok, _ in checks if ok)
    fails = [f"{n}: {d}" for n, ok, d in checks if not ok]
    return passed, len(checks), fails

def render_orientation(pw, vertical, stills_only, js_errors):
    w, h = (1080, 1920) if vertical else (1920, 1080)
    tag = "vertical" if vertical else "landscape"
    url = (HERE / "scene.html").as_uri() + "?clean&t=0" + ("&v=1" if vertical else "")
    frames_dir = HERE / f"frames-{tag}"; frames_dir.mkdir(exist_ok=True)
    browser = pw.chromium.launch(
        executable_path=str(CHROME) if CHROME.exists() else None,
        args=["--no-sandbox", "--disable-dev-shm-usage", "--force-color-profile=srgb",
              "--disable-gpu", "--disable-software-rasterizer",
              "--run-all-compositor-stages-before-draw"])
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    page.on("pageerror", lambda e: js_errors.append(str(e)))
    page.on("console", lambda m: js_errors.append(m.text) if m.type == "error" else None)
    page.goto(url, wait_until="load", timeout=60000)
    page.evaluate("() => document.fonts.ready.then(() => true)")
    cfg = page.evaluate("() => window.__config")
    font_report = {}
    for role in ("display", "secondary", "mono"):
        fam = cfg["fonts"][role]
        ok = page.evaluate(f"() => document.fonts.check('700 40px \"{fam}\"')")
        font_report[role] = {"family": fam, "loaded": bool(ok)}
    print(tag, "fonts:", json.dumps(font_report))

    cdp = page.context.new_cdp_session(page)
    def shoot(t, path, jpeg=False):
        # raw CDP capture: Playwright screenshot stability/font waits
        # cost ~30s/frame under fleet load; fonts verified once above.
        for attempt in range(3):
            try:
                page.evaluate(f"() => window.__setProgress({t!r})")
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                params = {"format": "jpeg" if jpeg else "png",
                          "captureBeyondViewport": False}
                if jpeg:
                    params["quality"] = 92
                shot = cdp.send("Page.captureScreenshot", params)
                path.write_bytes(base64.b64decode(shot["data"]))
                return path.stat().st_size > 0
            except Exception as e:
                print(f"retry {attempt+1} {tag} t={t}: {e}", file=sys.stderr)
                time.sleep(1.5 * (attempt + 1))
        return False

    if vertical:
        still_ts = [0.35, 0.65, 0.9]
        names = [f"still-v-t{int(t*100):02d}.png" for t in still_ts]
    else:
        # one still per filter stage: just after that filter finishes ramping
        still_ts, names = [], []
        for i, f in enumerate(cfg["filters"]):
            end_ms = cfg["chainStartMs"] + i * cfg["staggerMs"] + f["animateInMs"] + 120
            still_ts.append(min(1.0, end_ms / cfg["durationMs"]))
            names.append(f"still-stage{i+1:02d}-{f['type']}.png")
        still_ts.append(0.97); names.append("still-t97.png")
    stills = []
    for t, name in zip(still_ts, names):
        p = HERE / name
        ok = shoot(t, p)
        stills.append({"t": t, "path": str(p), "ok": ok,
                       "md5": hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None})
        print(tag, "still", name, round(t, 4), "ok" if ok else "FAILED")

    result = {"orientation": tag, "size": [w, h], "stills": stills,
              "fonts": font_report}
    if not vertical:
        passed, total, fails = unit_checks(page, cfg)
        result["unit_checks"] = {"passed": passed, "total": total, "fails": fails}
        print(f"unit checks: {passed}/{total}", fails if fails else "")

    if not stills_only:
        duration = cfg["durationMs"] / 1000.0
        n = int(round(duration * FPS))
        for i in range(n):
            fp = frames_dir / f"frame-{i:04d}.jpg"
            if fp.exists() and fp.stat().st_size > 0:
                continue
            if not shoot(i / max(n - 1, 1), fp, jpeg=True):
                print(f"{tag} frame {i} FAILED after retries", file=sys.stderr)
                browser.close()
                result["error"] = f"frame {i} failed"
                return result
            if i % 48 == 0:
                print(tag, f"frame {i}/{n}")
        out = HERE / f"demo-fx-stack-{tag}.mp4"
        cmd = ["ffmpeg", "-y", "-framerate", str(FPS),
               "-i", str(frames_dir / "frame-%04d.jpg"),
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
               "-preset", "medium", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        result["video"] = {"path": str(out), "frames": n, "fps": FPS,
                           "md5": hashlib.md5(out.read_bytes()).hexdigest()}
        print(tag, "video:", result["video"])
    browser.close()
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills-only", action="store_true")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright
    js_errors = []
    results = []
    with sync_playwright() as pw:
        for vertical in (False, True):
            results.append(render_orientation(pw, vertical, args.stills_only, js_errors))
    report = {"results": results, "js_errors": js_errors}
    (HERE / "render-report.json").write_text(json.dumps(report, indent=1))
    print("JS errors:", len(js_errors), js_errors[:5])
    uc = results[0].get("unit_checks", {})
    ok = (not js_errors and uc.get("passed") == uc.get("total")
          and all("error" not in r for r in results)
          and all(s["ok"] for r in results for s in r["stills"]))
    return 0 if ok else 2

if __name__ == "__main__":
    sys.exit(main())
