#!/usr/bin/env python3
"""Extract an honest amplitude envelope from a real audio chunk.

Decodes via ffmpeg to mono 16 kHz s16le, computes RMS amplitude in
10 ms windows (100 samples/sec), normalizes to the file peak, and
writes JSON the scene consumes. Threshold crossings are counted with
the same hysteresis state machine the scene uses, so the receipt here
matches what renders.

Usage:
  python3 envelope.py INPUT.mp3 [--out envelope.json]
      [--threshold 0.16] [--hysteresis 0.05]
      [--window-start 2.0] [--window-duration 12.0]
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent

def extract(path: Path, rate: int = 100) -> dict:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path),
         "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
        capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    win = 16000 // rate
    n = len(x) // win
    rms = np.sqrt(np.mean(x[:n * win].reshape(n, win) ** 2, axis=1))
    peak = float(rms.max()) if n else 0.0
    amp = (rms / peak) if peak > 0 else rms
    return {"source": path.name, "sampleRate": rate,
            "durationSec": round(n / rate, 3), "peakRms": round(peak, 6),
            "amplitude": [round(float(v), 4) for v in amp]}

def crossings(amp, threshold, hysteresis, attack=0.45, release=0.08):
    """Hysteresis + attack/release smoothing state machine (scene parity)."""
    state, level, count, speaking = False, 0.0, 0, 0
    for a in amp:
        level += (a - level) * (attack if a > level else release)
        if not state and level >= threshold:
            state, count = True, count + 1
        elif state and level < threshold - hysteresis:
            state = False
        speaking += 1 if state else 0
    return count, speaking

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", default=str(HERE / "envelope.json"))
    ap.add_argument("--threshold", type=float, default=0.16)
    ap.add_argument("--hysteresis", type=float, default=0.05)
    ap.add_argument("--window-start", type=float, default=2.0)
    ap.add_argument("--window-duration", type=float, default=12.0)
    args = ap.parse_args()

    env = extract(Path(args.input))
    rate = env["sampleRate"]
    s = int(args.window_start * rate)
    e = s + int(args.window_duration * rate)
    window = env["amplitude"][s:e]
    wc, wsp = crossings(window, args.threshold, args.hysteresis)
    fc, fsp = crossings(env["amplitude"], args.threshold, args.hysteresis)
    env["threshold"] = args.threshold
    env["hysteresis"] = args.hysteresis
    env["window"] = {"startSec": args.window_start,
                     "durationSec": args.window_duration,
                     "crossings": wc,
                     "speakingPct": round(100 * wsp / max(len(window), 1), 1)}
    env["fullFile"] = {"crossings": fc,
                       "speakingPct": round(100 * fsp / max(len(env["amplitude"]), 1), 1)}
    Path(args.out).write_text(json.dumps(env))
    print(json.dumps({k: env[k] for k in
          ("source", "sampleRate", "durationSec", "peakRms",
           "threshold", "hysteresis", "window", "fullFile")}, indent=1))
    print("wrote", args.out, len(env["amplitude"]), "samples")

if __name__ == "__main__":
    main()
