#!/usr/bin/env python3
"""Encoder delivery profiles — clean-room absorption of the FFmpeg
Encoders for OBS pattern (Dave ruling 2026-12-14: absorb/reverse/native).

Named profiles in profiles.json. This script:
  1. probes `ffmpeg -encoders` AND actually test-encodes 3 frames with
     each profile encoder (compiled-in != usable: NVENC is in the build
     but this VM has no GPU — verified, marked unavailable honestly),
  2. encodes the motion-template demo into each available video profile
     (listening-audio gets a 30s slice of a real edition MP3),
  3. measures size, encode wall time, PSNR + SSIM vs the source
     (reference = decoded demo MP4; the demo is itself H.264, so these
     numbers measure profile loss against the delivered master),
  4. writes results.json + REPORT.md with the measured table.

Usage: python3 profiles.py [--source PATH] [--audio-source PATH]
"""
import argparse, hashlib, json, re, subprocess, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

def run(cmd, timeout=900):
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p, time.time() - t0

def probe_encoders():
    p, _ = run(["ffmpeg", "-hide_banner", "-encoders"])
    names = set()
    for line in p.stdout.splitlines():
        m = re.match(r"\s*[VAS.][A-Z.]{5}\s+(\S+)", line)
        if m:
            names.add(m.group(1))
    return names

def test_encode(encoder, kind):
    """3-frame (or 0.2s audio) real encode; compiled-in is not usable."""
    if kind == "audio":
        cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-f", "lavfi",
               "-i", "sine=frequency=440:duration=0.2", "-c:a", encoder,
               "-f", "null", "-"]
    else:
        cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-f", "lavfi",
               "-i", "testsrc2=size=320x180:rate=24:duration=0.125",
               "-frames:v", "3", "-c:v", encoder, "-f", "null", "-"]
    p, _ = run(cmd, timeout=120)
    return p.returncode == 0, (p.stderr.strip().splitlines() or [""])[-1][:200]

def ffprobe(path):
    p, _ = run(["ffprobe", "-v", "error", "-show_entries",
                "stream=codec_name,width,height,pix_fmt,channels,sample_rate",
                "-show_entries", "format=duration,size,bit_rate",
                "-of", "json", str(path)])
    return json.loads(p.stdout)

def quality(ref, dist):
    """PSNR + SSIM of dist vs ref, both converted to yuv420p."""
    out = {}
    for name in ("psnr", "ssim"):
        cmd = ["ffmpeg", "-hide_banner", "-i", str(dist), "-i", str(ref),
               "-filter_complex",
               f"[0:v]format=yuv420p[a];[1:v]format=yuv420p[b];[a][b]{name}",
               "-f", "null", "-"]
        p, _ = run(cmd)
        m = re.search(rf"{name}.*?average:([0-9.]+|inf)", p.stderr, re.S)
        if not m and name == "ssim":
            m = re.search(r"All:([0-9.]+)", p.stderr)
        out[name] = m.group(1) if m else None
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=str(
        HERE.parent / "motion-template" / "demo-meta-fell-over.mp4"))
    ap.add_argument("--audio-source", default=str(
        HERE.parent / "midday-edition-2026-12-11.mp3"))
    ap.add_argument("--audio-seconds", type=int, default=30)
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    spec = json.loads((HERE / "profiles.json").read_text())
    compiled = probe_encoders()
    src = Path(args.source)
    src_info = ffprobe(src)
    results = {"source": str(src), "sourceBytes": src.stat().st_size,
               "sourceProbe": src_info, "ffmpeg": subprocess.run(
                   ["ffmpeg", "-version"], capture_output=True,
                   text=True).stdout.splitlines()[0],
               "profiles": []}
    print(f"source {src.name} {src.stat().st_size} bytes")

    for prof in spec["profiles"]:
        row = {"id": prof["id"], "label": prof["label"],
               "encoder": prof["encoder"], "kind": prof["kind"],
               "useCase": prof["useCase"],
               "compiledIn": prof["encoder"] in compiled}
        ok, err = (test_encode(prof["encoder"], prof["kind"])
                   if row["compiledIn"] else (False, "not in ffmpeg -encoders"))
        row["usable"] = ok
        if not ok:
            row["unavailableReason"] = err
            print(f"{prof['id']}: UNAVAILABLE ({err})")
            results["profiles"].append(row)
            continue
        dst = OUT / f"{prof['id']}.{prof['container']}"
        if prof["kind"] == "audio":
            cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y",
                   "-i", args.audio_source, "-t", str(args.audio_seconds),
                   *prof["args"], str(dst)]
        else:
            cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y",
                   "-i", str(src), *prof["args"], str(dst)]
        p, secs = run(cmd)
        if p.returncode != 0:
            row["usable"] = False
            row["unavailableReason"] = p.stderr.strip()[-300:]
            print(f"{prof['id']}: ENCODE FAILED {row['unavailableReason']}")
            results["profiles"].append(row)
            continue
        row["file"] = str(dst.relative_to(HERE))
        row["bytes"] = dst.stat().st_size
        row["encodeSeconds"] = round(secs, 2)
        row["md5"] = hashlib.md5(dst.read_bytes()).hexdigest()
        row["probe"] = ffprobe(dst)
        if prof["kind"] == "video":
            row["ratioVsSource"] = round(row["bytes"] / src.stat().st_size, 3)
            row.update(quality(src, dst))
        print(f"{prof['id']}: {row['bytes']} B in {secs:.1f}s "
              f"psnr={row.get('psnr')} ssim={row.get('ssim')}")
        results["profiles"].append(row)

    (HERE / "results.json").write_text(json.dumps(results, indent=2))
    write_report(results, args)
    write_measured(results)
    print("wrote results.json + REPORT.md + measured.js")

def write_measured(r):
    """Embed measured numbers for scene.html (file:// cannot fetch JSON)."""
    rows = []
    for p in r["profiles"]:
        rows.append({k: p.get(k) for k in
                     ("id", "label", "encoder", "kind", "usable", "bytes",
                      "encodeSeconds", "psnr", "ssim", "ratioVsSource",
                      "unavailableReason")})
    payload = {"sourceBytes": r["sourceBytes"], "profiles": rows}
    (HERE / "measured.js").write_text(
        "window.__measured = " + json.dumps(payload, indent=1) + ";\n")

def write_report(r, args):
    lines = ["# Encoder profiles — measured report", "",
             f"Source: `{r['source']}` ({r['sourceBytes']:,} bytes, "
             "1920×1080, 24fps, 6.0s H.264 demo). "
             f"Listening profile source: 30s slice of `{args.audio_source}`.",
             f"Encoder: {r['ffmpeg']}.", "",
             "PSNR/SSIM reference = decoded source demo (itself H.264), "
             "so numbers measure profile loss against the delivered master, "
             "not against a lossless original.", "",
             "| Profile | Encoder | Usable | Size | vs source | Encode | PSNR dB | SSIM |",
             "|---|---|---|---|---|---|---|---|"]
    for p in r["profiles"]:
        if not p["usable"]:
            lines.append(f"| {p['id']} | {p['encoder']} | NO — "
                         f"{p.get('unavailableReason','')} | — | — | — | — | — |")
        else:
            ratio = (f"{p['ratioVsSource']:.2f}×" if "ratioVsSource" in p
                     else "audio slice")
            lines.append(
                f"| {p['id']} | {p['encoder']} | yes | {p['bytes']:,} B | "
                f"{ratio} | {p['encodeSeconds']}s | {p.get('psnr') or '—'} | "
                f"{p.get('ssim') or '—'} |")
    lines += ["", "## Files", ""]
    for p in r["profiles"]:
        if p["usable"]:
            st = (p["probe"].get("streams") or [{}])[0]
            lines.append(f"- `{p['file']}` md5 `{p['md5']}` — "
                         f"{st.get('codec_name')} {st.get('pix_fmt') or ''} "
                         f"{st.get('width','')}×{st.get('height','')}".rstrip())
    lines += ["", "## Use cases", ""]
    for p in r["profiles"]:
        lines.append(f"- **{p['id']}** — {p['useCase']}")
    (HERE / "REPORT.md").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
