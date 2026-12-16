#!/usr/bin/env python3
"""Sequential headless renderer + timer-math unit checks for scene.html.

Stills (incl. the exact zero moment) and 24fps frame sequences for
landscape 1920x1080 and vertical 1080x1920 (?v=vertical), assembled
to H.264 yuv420p MP4. Resumable: existing frames skipped. Retries on
failure. Fonts verified before screenshots. JS errors reported;
zero is the bar.

Timer-math checks run in-page against window.__timerMath and are
compared to exact arithmetic computed here in Python: sampled values
must match to the millisecond, no second may be skipped across the
24fps frame grid, and the zero crossing must land on the exact
expected frame.

Usage: ../motion-template/.venv/bin/python render.py [--stills-only]
"""
import argparse, hashlib, json, math, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
FPS = 24

def expected_value(timer, scene_ms):
    pos = timer["startOffsetMs"] + scene_ms
    if timer["mode"] == "count-down":
        return max(0, timer["durationMs"] - pos)
    return min(timer["durationMs"], pos) if timer["durationMs"] > 0 else pos

def expected_format(ms, fmt):
    ms = max(0, round(ms))
    return (fmt.replace("{hh}", f"{ms//3600000:02d}")
               .replace("{mm}", f"{(ms//60000)%60:02d}")
               .replace("{ss}", f"{(ms//1000)%60:02d}")
               .replace("{mmm}", f"{ms%1000:03d}"))

def unit_checks(page, cfg):
    """Exact-arithmetic checks. Returns (passed, total, details)."""
    checks = []
    dur = cfg["durationMs"]
    # 1. sampled values + formatted strings match exact arithmetic
    samples = [0, 1, 41.667, 999, 1000, 1234.5, 4200, 7800, 10999,
               11000, 11001, 11500, 11999, 12000]
    for ti, timer in enumerate(cfg["timers"]):
        got = page.evaluate(
            """([ti, samples]) => samples.map(ms => {
                 const t = window.__config.timers[ti];
                 const v = window.__timerMath.valueMs(t, ms);
                 return {ms, v, f: window.__timerMath.formatMs(v, t.format)};
               })""", [ti, samples])
        for g in got:
            ev = expected_value(timer, g["ms"])
            ef = expected_format(ev, timer["format"])
            checks.append((f"timer{ti} value@{g['ms']}ms", g["v"] == ev,
                           f"got {g['v']} want {ev}"))
            checks.append((f"timer{ti} format@{g['ms']}ms", g["f"] == ef,
                           f"got {g['f']} want {ef}"))
        cells = page.evaluate(
            """([ti, samples]) => samples.map(ms =>
                 window.__timerMath.cellsString(window.__config.timers[ti], ms))""",
            [ti, samples])
        for ms, cs in zip(samples, cells):
            ef = expected_format(expected_value(timer, ms), timer["format"])
            checks.append((f"timer{ti} cells@{ms}ms", cs == ef,
                           f"got {cs} want {ef}"))
    # 2. no skipped seconds across the 24fps frame grid (hero timer):
    #    floor(remaining/1000) must visit every integer 11..0
    n = int(round(dur / 1000 * FPS))
    secs = page.evaluate(
        """([n, dur]) => { const t = window.__config.timers[0]; const out=[];
             for (let i=0;i<n;i++){ const ms = i/(n-1)*dur;
               out.push(Math.floor(window.__timerMath.valueMs(t,ms)/1000)); }
             return out; }""", [n, dur])
    visited = sorted(set(secs), reverse=True)
    checks.append(("no skipped seconds (hero, frame grid)",
                   visited == list(range(11, -1, -1)),
                   f"visited {visited}"))
    mono = all(secs[i] >= secs[i+1] for i in range(len(secs)-1))
    checks.append(("hero seconds monotone non-increasing", mono, ""))
    # 3. zero crossing on the exact frame: zero at sceneMs=11000,
    #    frame i sceneMs = i/(n-1)*dur -> first i with ms>=11000
    zero_ms = cfg["timers"][0]["durationMs"] - cfg["timers"][0]["startOffsetMs"]
    want_frame = math.ceil(zero_ms / dur * (n - 1))
    got_frame = page.evaluate(
        """([n, dur]) => { const t = window.__config.timers[0];
             for (let i=0;i<n;i++){ const ms = i/(n-1)*dur;
               if (window.__timerMath.atZero(t,ms)) return i; }
             return -1; }""", [n, dur])
    checks.append(("zero crossing exact frame", got_frame == want_frame,
                   f"got frame {got_frame} want {want_frame} (zeroMs={zero_ms})"))
    # 4. format token edge cases
    edge = page.evaluate(
        """() => { const m = window.__timerMath; return [
             m.formatMs(3723004, "{hh}:{mm}:{ss}.{mmm}"),
             m.formatMs(0, "{hh}:{mm}:{ss}.{mmm}"),
             m.formatMs(90000, "{mm}:{ss}.{mmm}"),
             m.formatMs(59999, "{mm}:{ss}"),
             m.zeroSceneMs({mode:"count-up",durationMs:0,startOffsetMs:5}),
             m.atZero({mode:"count-down",durationMs:90000,startOffsetMs:0}, 90000),
             m.atZero({mode:"count-down",durationMs:90000,startOffsetMs:0}, 89999)
           ]; }""")
    want_edge = ["01:02:03.004", "00:00:00.000", "01:30.000", "00:59",
                 None, True, False]
    checks.append(("format/zero edge cases", edge == want_edge,
                   f"got {edge} want {want_edge}"))
    passed = sum(1 for _, ok, _ in checks if ok)
    fails = [f"{name}: {detail}" for name, ok, detail in checks if not ok]
    return passed, len(checks), fails

def render_orientation(pw, vertical, stills_only, js_errors):
    w, h = (1080, 1920) if vertical else (1920, 1080)
    tag = "vertical" if vertical else "landscape"
    url = (HERE / "scene.html").as_uri() + "?clean&t=0" + ("&v=vertical" if vertical else "")
    frames_dir = HERE / f"frames-{tag}"; frames_dir.mkdir(exist_ok=True)
    browser = pw.chromium.launch(
        executable_path=str(CHROME) if CHROME.exists() else None,
        args=["--no-sandbox", "--disable-dev-shm-usage", "--force-color-profile=srgb",
              "--disable-gpu", "--disable-software-rasterizer",
              "--run-all-compositor-stages-before-draw"])
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    page.on("pageerror", lambda e: js_errors.append(str(e)))
    page.on("console", lambda m: js_errors.append(m.text) if m.type == "error" else None)
    for attempt in range(4):
        try:
            page.goto(url, wait_until="load", timeout=240000)
            break
        except Exception as e:
            print(f"goto retry {attempt+1} {tag}: {e}", file=sys.stderr)
            if attempt == 3:
                raise
            time.sleep(5)
    page.evaluate("() => document.fonts.ready.then(() => true)")
    cfg = page.evaluate("() => window.__config")
    font_report = {}
    for role in ("display", "secondary", "mono"):
        fam = cfg["fonts"][role]
        page.evaluate(f"() => document.fonts.load('700 40px \"{fam}\"').then(() => true)")
        ok = page.evaluate(f"() => document.fonts.check('700 40px \"{fam}\"')")
        font_report[role] = {"family": fam, "loaded": bool(ok)}
    print(tag, "fonts:", json.dumps(font_report))

    cdp = page.context.new_cdp_session(page)
    import base64 as _b64
    def shoot(t, path):
        for attempt in range(3):
            try:
                page.evaluate(f"() => window.__setProgress({t!r})")
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                fmt = "jpeg" if str(path).endswith(".jpg") else "png"
                params = {"format": fmt, "captureBeyondViewport": False}
                if fmt == "jpeg":
                    params["quality"] = 92
                res = cdp.send("Page.captureScreenshot", params)
                path.write_bytes(_b64.b64decode(res["data"]))
                return True
            except Exception as e:
                print(f"retry {attempt+1} {tag} t={t}: {e}", file=sys.stderr)
                time.sleep(1.5 * (attempt + 1))
        return False

    zero_t = (cfg["timers"][0]["durationMs"] - cfg["timers"][0]["startOffsetMs"]) / cfg["durationMs"]
    still_ts = [0.08, 0.35, 0.65, 0.9, zero_t, 0.97]
    stills = []
    for t in still_ts:
        name = f"still-{tag}-t{int(round(t*1000)):04d}.png"
        p = HERE / name
        ok = shoot(t, p)
        stills.append({"t": t, "path": str(p), "ok": ok,
                       "md5": hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None})
        print(tag, "still", round(t, 4), "ok" if ok else "FAILED")

    result = {"orientation": tag, "size": [w, h], "stills": stills,
              "fonts": font_report, "zero_t": zero_t}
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
            if not shoot(i / max(n - 1, 1), fp):
                print(f"{tag} frame {i} FAILED after retries", file=sys.stderr)
                browser.close()
                result["error"] = f"frame {i} failed"
                return result
            if i % 48 == 0:
                print(tag, f"frame {i}/{n}")
        out = HERE / f"demo-countdown-{tag}.mp4"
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
