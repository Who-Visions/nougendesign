#!/usr/bin/env python3
"""Headless renderer: stills + 24fps MP4, landscape + vertical. Resumable, JS errors reported."""
import hashlib, json, subprocess, sys, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
CHROME=Path.home()/".cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
FPS=24
def main():
    from playwright.sync_api import sync_playwright
    errors=[]; report={}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=str(CHROME) if CHROME.exists() else None,
            args=["--no-sandbox","--disable-dev-shm-usage","--force-color-profile=srgb","--disable-gpu"])
        for name,(w,h) in {"landscape":(1920,1080),"vertical":(1080,1920)}.items():
            page=browser.new_page(viewport={"width":w,"height":h})
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
            page.goto((HERE/"scene.html").as_uri()+"?clean&t=0",wait_until="load",timeout=60000)
            page.evaluate("()=>document.fonts.ready.then(()=>true)")
            cfg=page.evaluate("()=>window.__config")
            fonts={r:bool(page.evaluate(f"()=>document.fonts.check('700 40px \"{cfg['fonts'][r]}\"')")) for r in cfg["fonts"]}
            def shoot(t,path):
                for a in range(3):
                    try:
                        page.evaluate(f"()=>window.__setProgress({t!r})")
                        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                        page.wait_for_timeout(80); page.screenshot(path=str(path),timeout=60000); return True
                    except Exception as e: print("retry",t,e,file=sys.stderr); time.sleep(1.5*(a+1))
                return False
            stills=[]
            for t in (0.05,0.30,0.55,0.78):
                p=HERE/f"still-{name}-t{int(t*100):02d}.png"; ok=shoot(t,p)
                stills.append({"t":t,"ok":ok,"md5":hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else None})
            dur=cfg["durationMs"]/1000; n=int(dur*FPS)
            fd=HERE/f"frames-{name}"; fd.mkdir(exist_ok=True)
            for i in range(n):
                p=fd/f"f{i:04d}.png"
                if not p.exists(): assert shoot(i/n,p), f"frame {i}"
            out=HERE/f"demo-{name}.mp4"
            subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",str(fd/"f%04d.png"),
                "-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-movflags","+faststart",str(out)],
                check=True,capture_output=True)
            report[name]={"fonts":fonts,"stills":stills,"frames":n,
                "mp4_md5":hashlib.md5(out.read_bytes()).hexdigest(),"mp4_bytes":out.stat().st_size}
            page.close()
        browser.close()
    report["js_errors"]=errors
    (HERE/"render-report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    return 1 if errors else 0
if __name__=="__main__": sys.exit(main())
