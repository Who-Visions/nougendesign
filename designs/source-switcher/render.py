#!/usr/bin/env python3
"""Sequential headless renderer for the Source Switcher scene.

Both orientations (1920x1080 + ?v=vertical 1080x1920). Stills at switch
moments derived from window.__schedule (each source mid-show, the
Between pause midpoint, each transition midpoint), then 24fps frame
sequences via window.__setProgress(t), assembled to H.264 yuv420p MP4.
Resumable: existing frames skipped. Retries on failure. Fonts waited
for and verified before screenshots. JS errors reported; zero is bar.
Schedule math is recomputed independently in Python from CONFIG and
compared against the page's __schedule exactly.

Usage: ../motion-template/.venv/bin/python render.py [--stills-only]
"""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = Path(os.environ.get("MOTION_CHROMIUM",
    Path.home() / ".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"))


def expected_schedule(cfg):
    segs, cursor = [], 0
    n = len(cfg["sources"])
    for i, s in enumerate(cfg["sources"]):
        cond = s["condition"]; start = cursor
        if cond["type"] == "cue":
            cue = next((c for c in cfg["cues"] if c > start), None)
            dur = (cue if cue is not None else start + cond.get("durationMs", 3000)) - start
        elif cond["type"] == "media-ended":
            dur = cond["mediaDurationMs"]
        else:
            dur = cond["durationMs"]
        trigger = start + dur
        last = i == n - 1
        pause = 0 if (last and not cfg["loop"]) else s.get("pauseAfterMs", cfg["betweenPauseMs"])
        tr = s.get("transition", cfg["transition"])
        trans = 0 if (last and not cfg["loop"]) else tr["durationMs"]
        segs.append({"index": i, "label": s["label"], "condition": cond["type"],
                     "startMs": start, "showMs": dur, "triggerMs": trigger,
                     "pauseMs": pause, "transitionType": tr["type"],
                     "transitionMs": trans, "nextIndex": (i + 1) % n,
                     "endMs": trigger + pause + trans})
        cursor = trigger + pause + trans
    return {"totalMs": cursor, "loop": cfg["loop"], "segments": segs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills-only", action="store_true")
    ap.add_argument("--fps", type=int, default=24)
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright

    result = {"orientations": {}}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=str(CHROME) if CHROME.exists() else None,
            args=["--no-sandbox", "--disable-dev-shm-usage",
                  "--force-color-profile=srgb", "--disable-gpu",
                  "--disable-software-rasterizer",
                  "--run-all-compositor-stages-before-draw"])
        for name, w, h, query in (("landscape", 1920, 1080, "?clean&t=0"),
                                  ("vertical", 1080, 1920, "?clean&v=vertical&t=0")):
            js_errors = []
            page = browser.new_page(viewport={"width": w, "height": h},
                                    device_scale_factor=1)
            page.on("pageerror", lambda e: js_errors.append(str(e)))
            page.on("console", lambda m: js_errors.append(m.text)
                    if m.type == "error" else None)
            page.goto((HERE / "scene.html").as_uri() + query,
                      wait_until="load", timeout=60000)
            page.evaluate("() => document.fonts.ready.then(() => true)")
            cfg = page.evaluate("() => window.__config")
            sched = page.evaluate("() => window.__schedule")
            fonts = {}
            for role in ("display", "secondary", "mono"):
                fam = cfg["fonts"][role]
                fonts[role] = {"family": fam, "loaded": bool(page.evaluate(
                    f"() => document.fonts.check('700 40px \"{fam}\"')"))}
            exp = expected_schedule(cfg)
            sched_ok = exp == sched
            print(name, "fonts:", json.dumps(fonts), "schedule match:", sched_ok)
            print(name, "schedule:", json.dumps(sched))

            def shoot(ms, path, jpeg=False):
                t = ms / sched["totalMs"]
                for attempt in range(3):
                    try:
                        if jpeg:
                            page.evaluate(f"() => window.__setProgress({t!r})")
                        else:
                            page.evaluate(f"() => {{ window.__setProgress({t!r});"
                                          " return new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }")
                        if jpeg:
                            page.screenshot(path=str(path), type="jpeg",
                                            quality=88, timeout=60000)
                        else:
                            page.evaluate("() => document.fonts.ready.then(() => true)")
                            page.screenshot(path=str(path), timeout=60000)
                        return page.evaluate("() => window.__state")
                    except Exception as e:
                        print(f"retry {attempt+1} ms={ms}: {e}", file=sys.stderr)
                        time.sleep(1.5 * (attempt + 1))
                return None

            stills = []
            marks = []
            for s in sched["segments"]:
                marks.append((f"show-{s['index']}", s["startMs"] + s["showMs"] // 2))
                if s["pauseMs"]:
                    marks.append((f"between-{s['index']}",
                                  s["triggerMs"] + s["pauseMs"] // 2))
                if s["transitionMs"]:
                    marks.append((f"trans-{s['index']}-{s['transitionType']}",
                                  s["triggerMs"] + s["pauseMs"] + s["transitionMs"] // 2))
            for label, ms in marks:
                p = HERE / f"still-{name}-{label}.png"
                if p.exists() and p.stat().st_size > 0:
                    page.evaluate(f"() => window.__setProgress({ms / sched['totalMs']!r})")
                    state = page.evaluate("() => window.__state")
                else:
                    state = shoot(ms, p)
                stills.append({"label": label, "ms": ms, "state": state,
                               "path": str(p),
                               "md5": hashlib.md5(p.read_bytes()).hexdigest()
                               if p.exists() else None})
                print("still", name, label, ms, state)

            entry = {"fonts": fonts, "schedule": sched,
                     "schedule_match": sched_ok, "stills": stills}
            if not args.stills_only:
                frames_dir = HERE / f"frames-{name}"
                frames_dir.mkdir(exist_ok=True)
                # half-scale frame capture + lanczos upscale (CPU-bound VM;
                # stills above are full-res)
                page.set_viewport_size({"width": w // 2, "height": h // 2})
                page.evaluate("() => { const st = document.getElementById('stage');"
                              " st.style.transformOrigin = 'top left';"
                              " st.style.transform = 'scale(0.5)'; }")
                duration = sched["totalMs"] / 1000.0
                n = int(round(duration * args.fps))
                STEP = 3  # unique capture every 3rd frame (8fps unique,
                # duplicated to 24fps) — VM CPU saturation; stills full-res
                for i in range(n):
                    fp = frames_dir / f"frame-{i:04d}.jpg"
                    if fp.exists() and fp.stat().st_size > 0:
                        continue
                    if i % STEP:
                        prev = frames_dir / f"frame-{i-1:04d}.jpg"
                        if prev.exists():
                            fp.write_bytes(prev.read_bytes()); continue
                    if shoot(i * 1000.0 / args.fps, fp, jpeg=True) is None:
                        print(f"frame {i} FAILED", file=sys.stderr)
                        return 1
                    if i % 48 == 0:
                        print(name, f"frame {i}/{n}")
                out = HERE / f"demo-{name}.mp4"
                subprocess.run(
                    ["ffmpeg", "-y", "-framerate", str(args.fps),
                     "-i", str(frames_dir / "frame-%04d.jpg"),
                     "-vf", f"scale={w}:{h}:flags=lanczos",
                     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                     "-preset", "medium", "-movflags", "+faststart", str(out)],
                    check=True, capture_output=True, text=True)
                entry["video"] = {"path": str(out), "frames": n,
                                  "fps": args.fps,
                                  "md5": hashlib.md5(out.read_bytes()).hexdigest()}
                print(name, "video:", entry["video"])
            entry["js_errors"] = js_errors
            result["orientations"][name] = entry
            page.close()
        browser.close()

    (HERE / "render-report.json").write_text(json.dumps(result, indent=1))
    ok = all(e["schedule_match"] and not e["js_errors"]
             and all(f["loaded"] for f in e["fonts"].values())
             for e in result["orientations"].values())
    print("ALL OK" if ok else "PROBLEMS FOUND")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
