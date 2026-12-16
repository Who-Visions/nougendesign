#!/usr/bin/env python3
"""Extract an honest RMS amplitude envelope from a real audio chunk.

Decodes via ffmpeg to mono 16 kHz s16le, RMS in 10 ms windows
(100 samples/sec), normalized to the window peak. Writes envelope.json
with the window slice the scene embeds, plus peak/trough receipts the
scale-math checks consume.

Usage:
  python3 envelope.py INPUT.mp3 [--out envelope.json]
      [--window-start 1.0] [--window-duration 6.0]
"""
import argparse, json, subprocess
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", default=str(HERE / "envelope.json"))
    ap.add_argument("--window-start", type=float, default=1.0)
    ap.add_argument("--window-duration", type=float, default=6.0)
    args = ap.parse_args()

    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", args.input,
         "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
        capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    rate, win = 100, 160
    n = len(x) // win
    rms = np.sqrt(np.mean(x[:n * win].reshape(n, win) ** 2, axis=1))
    s = int(args.window_start * rate)
    e = min(n, s + int(args.window_duration * rate))
    seg = rms[s:e]
    peak = float(seg.max()) if len(seg) else 0.0
    amp = (seg / peak) if peak > 0 else seg
    env = {
        "source": Path(args.input).name,
        "sourcePath": str(Path(args.input).resolve()),
        "sampleRate": rate,
        "fileDurationSec": round(n / rate, 3),
        "window": {"startSec": args.window_start,
                   "durationSec": round(len(seg) / rate, 3)},
        "peakRms": round(peak, 6),
        "amplitude": [round(float(v), 4) for v in amp],
        "peakIndex": int(np.argmax(amp)) if len(amp) else -1,
        "troughIndex": int(np.argmin(amp)) if len(amp) else -1,
    }
    Path(args.out).write_text(json.dumps(env))
    print(json.dumps({k: env[k] for k in
          ("source", "fileDurationSec", "window", "peakRms",
           "peakIndex", "troughIndex")}, indent=1))
    print("wrote", args.out, len(env["amplitude"]), "samples")

if __name__ == "__main__":
    main()
