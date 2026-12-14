# Encoder profiles — measured report

Source: `/home/hatch/workspace/your_files/motion-template/demo-meta-fell-over.mp4` (5,640,330 bytes, 1920×1080, 24fps, 6.0s H.264 demo). Listening profile source: 30s slice of `/home/hatch/workspace/your_files/midday-edition-2026-12-11.mp3`.
Encoder: ffmpeg version 8.1.2 Copyright (c) 2000-2026 the FFmpeg developers.

PSNR/SSIM reference = decoded source demo (itself H.264), so numbers measure profile loss against the delivered master, not against a lossless original.

| Profile | Encoder | Usable | Size | vs source | Encode | PSNR dB | SSIM |
|---|---|---|---|---|---|---|---|
| archive-prores | prores_ks | yes | 131,010,743 B | 23.23× | 75.22s | 54.653824 | 0.998183 |
| platform-h264 | libx264 | yes | 4,821,642 B | 0.85× | 62.4s | 50.311171 | 0.994898 |
| space-hevc | libx265 | yes | 1,362,230 B | 0.24× | 86.89s | 47.313145 | 0.990695 |
| alpha-webm | libvpx-vp9 | yes | 1,517,274 B | 0.27× | 177.07s | 37.351245 | 0.983500 |
| listening-audio | libmp3lame | yes | 240,621 B | audio slice | 0.3s | — | — |
| hardware-nvenc | h264_nvenc | NO — [out#0/null @ 0x5c80f6d849c0] Nothing was written into output file, because at least one of its streams received no packets. | — | — | — | — | — |

## Files

- `out/archive-prores.mov` md5 `927e32fa93040e00ce8866ea5ea42f3b` — prores yuv422p10le 1920×1080
- `out/platform-h264.mp4` md5 `1493983d256d0a5133867ea94de38aa4` — h264 yuv420p 1920×1080
- `out/space-hevc.mp4` md5 `41f3c533eb9043f9dd80c504ea789294` — hevc yuv420p 1920×1080
- `out/alpha-webm.webm` md5 `b3615c5539460c0b6bac1295bd89a0f7` — vp9 yuv420p 1920×1080
- `out/listening-audio.mp3` md5 `216ca61b12b400b6bfc4aad83c680614` — mp3  ×

## Use cases

- **archive-prores** — Master/archive copy. Intra-frame, edit-friendly, near-lossless; the file you re-cut from, never the file you upload.
- **platform-h264** — YouTube / shorts / social upload. CRF 18 slow is visually transparent for graphics; faststart puts moov first for instant web playback.
- **space-hevc** — Space saving where the player supports HEVC (archive shelf, Drive commons). Same perceived quality at a fraction of H.264 size; slower encode, weaker browser support.
- **alpha-webm** — Transparent overlays (lower-thirds, stingers, HUD) composited over other footage. yuva420p carries the alpha plane; check pix_fmt on decode, some players drop it silently.
- **listening-audio** — Board listening copies (Unposted Audio). 64k mono 24kHz keeps voice intelligible under the 12MiB board cap; originals stay untouched.
- **hardware-nvenc** — GPU hardware encode for live/long renders where an NVIDIA card exists. On this VM: encoder compiled in, no GPU present — probed and marked unavailable, not assumed.
