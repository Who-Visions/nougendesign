"""Sequential, resumable renderer for scene.html.
Stills at t=0.35/0.65/0.9, then 24fps frame sequence -> H.264 yuv420p MP4.
Usage: python render.py [stills|frames|video|all]   (default all)
"""
import sys, subprocess, pathlib, json
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
URL = (HERE / "scene_v.html").as_uri()
OUT = HERE / "out_v"; FR = OUT / "frames"
FR.mkdir(parents=True, exist_ok=True)
FPS, DUR = 24, 6.0
N = int(FPS * DUR)
errors = []

FONT_CHECK = """(cfg)=>{const m=(f,b)=>{const c=document.createElement('canvas').getContext('2d');
 c.font='40px "'+f+'",'+b;const w1=c.measureText('Wm@iO0').width;c.font='40px '+b;return w1};
 const r={};for(const [k,f] of Object.entries(cfg.fonts)){const a=m(f,'serif'),b=m(f,'monospace'),
 c2=document.createElement('canvas').getContext('2d');c2.font='40px serif';const s=c2.measureText('Wm@iO0').width;
 c2.font='40px monospace';const mo=c2.measureText('Wm@iO0').width;r[k]={family:f,loaded:(a!==s)||(b!==mo)}}return r}"""

def open_page(p, qs):
    import os
    exe = os.environ.get("MOTION_CHROMIUM")  # optional path to a Chromium build
    b = p.chromium.launch(**({"executable_path": exe} if exe else {}), args=["--headless=new","--disable-gpu-vsync"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.set_default_timeout(60000)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
    pg.goto(URL + qs, wait_until="load")
    pg.wait_for_function("window.__ready===true")
    pg.evaluate("document.fonts.ready")
    return b, pg

def shot(pg, t, path, tries=3):
    for i in range(tries):
        try:
            pg.evaluate(f"window.__setProgress({t})")
            pg.evaluate("document.fonts.ready")
            pg.screenshot(path=str(path), type="png")
            return
        except Exception as e:
            print("retry", path.name, e)
    raise RuntimeError(f"failed {path}")

def stills(p):
    b, pg = open_page(p, "?clean&t=0.5")
    print("fonts:", json.dumps(pg.evaluate(FONT_CHECK, pg.evaluate("window.__config"))))
    for t in (0.35, 0.65, 0.9):
        shot(pg, t, OUT / f"vstill_{int(t*100):02d}.png"); print("still", t)
    b.close()

def frames(p):
    todo = [i for i in range(N) if not (FR / f"f_{i:04d}.png").exists()]
    print(f"{len(todo)} of {N} frames to render")
    if not todo: return
    b, pg = open_page(p, "?clean&t=0")
    for k, i in enumerate(todo):
        shot(pg, i / N, FR / f"f_{i:04d}.png")
        if k % 24 == 0: print("frame", i)
    b.close()

def video():
    mp4 = OUT / "scene_v.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
        "-i", str(FR / "f_%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-crf", "16", "-preset", "medium", "-movflags", "+faststart", str(mp4)], check=True)
    print("wrote", mp4)

if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    with sync_playwright() as p:
        if step in ("stills", "all"): stills(p)
        if step in ("frames", "all"): frames(p)
    if step in ("video", "all"): video()
    print("JS errors:", len(errors)); [print(" ", e) for e in errors]
