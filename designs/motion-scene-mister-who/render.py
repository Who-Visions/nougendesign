#!/usr/bin/env python3
"""Sequential headless renderer for scene.html.

One page at a time. On this box Chrome only starts through the sandbox
launcher (/opt/hatch/bin/hatch-chromium-sandbox) with the WebGL domain
policy file + its sha256, and plain --screenshot/--dump-dom produce no
output, so frames are captured over CDP (--remote-debugging-pipe, fds 3/4)
from a small embedded Node driver: load scene.html?clean once, then for
each requested t call window.__setProgress(t), wait for fonts, and
Page.captureScreenshot. Deterministic: same t, same frame.

Resumable: existing stills/frames are skipped unless --force (the driver
only receives the missing shots). Generous timeouts, whole-batch retry.
Reports JS errors + font verification read from the page's __diag node.
"""
import argparse, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAUNCHER = os.environ.get("CHROME_LAUNCHER", "/opt/hatch/bin/hatch-chromium-sandbox")
POLICY = "/var/lib/hatch-browser/rootfs-base/usr/share/hatch/chromium/webgl-allowed-domains.txt"

DRIVER = r"""
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
const [sceneDir, jobsJson] = process.argv.slice(2);
const jobs = JSON.parse(jobsJson);           // [{t, out}]
const policySha = createHash("sha256").update(fs.readFileSync(process.env.WEBGL_POLICY)).digest("hex");
const args = ["--headless","--no-sandbox","--disable-gpu","--disable-dev-shm-usage",
  "--disable-features=HatchFortress","--hide-scrollbars","--force-device-scale-factor=1",
  "--hatch-sandbox-read=" + sceneDir,
  "--hatch-webgl-allowed-domains-file=" + process.env.WEBGL_POLICY,
  "--hatch-webgl-allowed-domains-sha256=" + policySha,
  "--remote-debugging-pipe","--window-size=1920,1080","about:blank"];
const p = spawn(process.env.CHROME_LAUNCHER, args, {stdio:["ignore","pipe","pipe","pipe","pipe"]});
p.stderr.on("data", d => { const s = String(d); if (!/dbus/i.test(s)) process.stderr.write("[chrome] " + s); });
let buf = "", id = 0; const pending = new Map();
p.stdio[4].on("data", d => { buf += d; let i;
  while ((i = buf.indexOf("\0")) >= 0) { const m = JSON.parse(buf.slice(0, i)); buf = buf.slice(i + 1);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } } });
const send = (method, params = {}, sessionId) => new Promise((res, rej) => {
  const i = ++id; pending.set(i, res);
  setTimeout(() => { if (pending.delete(i)) rej(new Error("CDP timeout " + method)); }, 60000);
  p.stdio[3].write(JSON.stringify({id: i, method, params, ...(sessionId ? {sessionId} : {})}) + "\0"); });
const sleep = ms => new Promise(r => setTimeout(r, ms));
try {
  const t = await send("Target.createTarget",
    {url: "file://" + sceneDir + "/scene.html?t=0&clean"});
  const a = await send("Target.attachToTarget", {targetId: t.result.targetId, flatten: true});
  const sid = a.result.sessionId;
  await send("Page.enable", {}, sid); await send("Runtime.enable", {}, sid);
  await send("Emulation.setDeviceMetricsOverride",
    {width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false}, sid);
  // wait for load + fonts before any screenshot
  for (let k = 0; k < 60; k++) {
    const r = await send("Runtime.evaluate",
      {expression: "document.readyState", returnByValue: true}, sid);
    if (r.result?.result?.value === "complete") break;
    await sleep(500);
  }
  await send("Runtime.evaluate",
    {expression: "document.fonts.ready.then(() => 'fonts-ready')",
     awaitPromise: true, returnByValue: true}, sid);
  const diag = await send("Runtime.evaluate",
    {expression: "document.getElementById('__diag').textContent", returnByValue: true}, sid);
  console.log("DIAG " + (diag.result?.result?.value || "unreadable"));
  for (const job of jobs) {
    const r = await send("Runtime.evaluate",
      {expression: `window.__setProgress(${job.t}); 'ok'`, returnByValue: true}, sid);
    if (r.result?.exceptionDetails) throw new Error("setProgress threw at t=" + job.t);
    await sleep(120);
    const shot = await send("Page.captureScreenshot", {format: "png"}, sid);
    if (!shot.result?.data) throw new Error("no screenshot data at t=" + job.t);
    fs.mkdirSync(new URL(".", "file://" + job.out).pathname, {recursive: true});
    fs.writeFileSync(job.out + ".tmp", Buffer.from(shot.result.data, "base64"));
    fs.renameSync(job.out + ".tmp", job.out);
    console.log(`SHOT t=${job.t} ${job.out} ${fs.statSync(job.out).size}B`);
  }
  const diag2 = await send("Runtime.evaluate",
    {expression: "document.getElementById('__diag').textContent", returnByValue: true}, sid);
  console.log("DIAG-END " + (diag2.result?.result?.value || "unreadable"));
} finally { p.kill(); }
process.exit(0);
"""

def render_batch(jobs, retries=3):
    """jobs: list of (t, Path). Returns True if all files landed."""
    if not jobs:
        print("  nothing to render (all exist; --force to redo)")
        return True
    payload = json.dumps([{"t": t, "out": str(out)} for t, out in jobs])
    with tempfile.NamedTemporaryFile("w", suffix=".mjs", delete=False) as f:
        f.write(DRIVER); driver = f.name
    env = {**os.environ, "CHROME_LAUNCHER": LAUNCHER, "WEBGL_POLICY": POLICY}
    for attempt in range(1, retries + 1):
        try:
            r = subprocess.run(["node", driver, str(HERE), payload],
                               capture_output=True, text=True,
                               timeout=max(300, 20 * len(jobs)), env=env)
            print(r.stdout, end="")
            if r.stderr.strip():
                print(r.stderr.strip()[-2000:], file=sys.stderr)
            missing = [str(o) for _, o in jobs
                       if not (o.exists() and o.stat().st_size > 10000)]
            if r.returncode == 0 and not missing:
                return True
            print(f"  batch attempt {attempt}: rc={r.returncode} missing={len(missing)}",
                  file=sys.stderr)
            # resumable retry: only re-shoot what is still missing
            jobs = [(t, o) for t, o in jobs if str(o) in missing]
            payload = json.dumps([{"t": t, "out": str(out)} for t, out in jobs])
            if not jobs:
                return True
        except subprocess.TimeoutExpired:
            print(f"  batch timeout attempt {attempt}", file=sys.stderr)
            jobs = [(t, o) for t, o in jobs
                    if not (o.exists() and o.stat().st_size > 10000)]
            payload = json.dumps([{"t": t, "out": str(out)} for t, out in jobs])
            if not jobs:
                return True
    return False

def wanted(jobs, force):
    out = []
    for t, path in jobs:
        if path.exists() and path.stat().st_size > 10000 and not force:
            print(f"  skip (exists) {path.name}")
        else:
            out.append((t, path))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true", help="render t=0.35/0.65/0.9 stills")
    ap.add_argument("--frames", action="store_true", help="render 24fps frame sequence")
    ap.add_argument("--mp4", action="store_true", help="assemble frames to scene.mp4 (ffmpeg)")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--duration", type=float, default=6.0)
    ap.add_argument("--force", action="store_true", help="re-render even if files exist")
    a = ap.parse_args()
    if a.all:
        a.stills = a.frames = a.mp4 = True
    if not (a.stills or a.frames or a.mp4):
        ap.print_help(); return 2
    ok = True
    if a.stills:
        jobs = [(t, HERE / "stills" / f"still-t{t:.2f}.png") for t in (0.35, 0.65, 0.9)]
        ok &= render_batch(wanted(jobs, a.force))
    if a.frames:
        n = round(a.fps * a.duration)
        jobs = [(i / (n - 1), HERE / "frames" / f"frame-{i:04d}.png") for i in range(n)]
        ok &= render_batch(wanted(jobs, a.force))
    if a.mp4:
        cmd = ["ffmpeg", "-y", "-framerate", str(a.fps),
               "-i", str(HERE / "frames" / "frame-%04d.png"),
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(a.fps),
               "-movflags", "+faststart", str(HERE / "scene.mp4")]
        print(" ".join(cmd))
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        tail = r.stderr.strip().splitlines()
        print(tail[-1] if tail else "")
        ok &= r.returncode == 0 and (HERE / "scene.mp4").exists()
    print("OK" if ok else "FAILED")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
