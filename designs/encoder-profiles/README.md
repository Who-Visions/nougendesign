# Encoder Profiles — delivery profiles for the render pipeline

Clean-room absorption of the **FFmpeg Encoders for OBS** pattern (ProRes
lossless recording, HEVC space saving, NVENC hardware, rescaling; later
merged into StreamFX). Dave ruling 2026-12-14: absorb / reverse / native —
no OBS install, no plugin code. Encoder choice becomes named, measured
delivery profiles instead of per-render flag soup.

## Files

- `profiles.json` — the profile catalog (args + use-case per profile).
- `profiles.py` — probes encoders (compiled-in **and** a real 3-frame
  test encode; compiled-in ≠ usable), encodes the motion-template demo
  into each available profile, measures size / encode time / PSNR / SSIM,
  writes `results.json`, `REPORT.md`, `measured.js`.
- `scene.html` — deterministic-t demo: profile cards, log-scale size bars,
  quality bars, measured numbers embedded via `measured.js`, HUD.
  `?t=` / `?clean` / `?v=1` (vertical). Pure function of t.
- `render.py` — stills + 24fps MP4 both orientations, font verify,
  encoder-math unit checks against `results.json`, JS errors = 0 bar.
  Run: `../motion-template/.venv/bin/python render.py`
- `out/` — the measured encodes themselves.

## Which profile when

| Job | Profile | Why |
|---|---|---|
| Archive / re-cut master | `archive-prores` | Intra-frame ProRes 422 HQ, near-lossless, scrub-friendly. Big on purpose. |
| YouTube / shorts / social | `platform-h264` | CRF 18 slow, yuv420p, faststart. Visually transparent for graphics, plays everywhere. |
| Drive commons / shelf copy | `space-hevc` | CRF 22 HEVC: much smaller at same perceived quality. Weaker browser support — not the public link. |
| Transparent overlay / stinger | `alpha-webm` | VP9 yuva420p carries alpha. Verify `pix_fmt` on decode; some players drop alpha silently. |
| Board listening copy | `listening-audio` | MP3 64k mono 24kHz, voice-intelligible under the 12MiB board cap. Originals untouched. |
| Live / long render on GPU box | `hardware-nvenc` | NVENC where a card exists. **This VM: encoder compiled in, no GPU — probed unavailable.** |

## Rules learned

- **Probe by encoding, not by listing.** `ffmpeg -encoders` shows
  `h264_nvenc` on this VM; a 3-frame test encode fails (no GPU).
  Availability claims come from the test encode, never the list.
- **PSNR/SSIM reference honesty:** numbers here are vs the decoded demo
  master (itself H.264), i.e. profile loss against what we ship — not
  against a lossless original. Label the reference every time.
- **Alpha is a decode-time check.** Encode yuva420p, then ffprobe the
  output `pix_fmt`; a player that ignores alpha shows black, not error.
- Encode wall times were measured under fleet CPU contention — compare
  profiles relatively, don't quote them as machine benchmarks.
