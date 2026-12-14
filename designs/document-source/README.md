# Document Source — native instrument

Clean-room absorption of the OBS **obs-ghostscript** pattern (PDF/PS/EPS as a
video source, page scrolling, DPI override, PDF password). No plugin code.
Dave's ruling 2026-12-14: absorb, reverse, make native — never OBS install.

Purpose: **show the brief/report/receipt on screen honestly.** The page the
audience sees is the actual rendered document page, highlight sweep over the
exact region being spoken about — not a redrawn summary wearing the document's
name.

## Pipeline

1. `pages.py` renders PDF pages to `pages/page-N.png` at CONFIG DPI.
   - Tooling on this box: **pdftoppm (poppler 24.02)**. Ghostscript and
     PyMuPDF are absent, so PS/EPS input **fails loud** with instructions
     instead of substituting silently.
   - `python3 pages.py --demo` generates the labeled 3-page demo brief
     (`demo-brief.pdf`, raw PDF writer, no dependencies) and renders it.
   - `python3 pages.py brief.pdf --dpi 200`
2. `scene.html` — deterministic scene, motion pure f(t),
   `window.__setProgress(t)`, `?t=0.5`, `?clean`, `?v` vertical,
   `?mode=` override. One CONFIG at top is the only customization:
   `pages[]` (src, label, highlight rect as page fractions), `scrollMode`,
   `dpi`, `tiltDeg`, palette/fonts (local fonts, no CDN), seeded particles
   and grain, named easings only.
3. `render.py` — resumable headless renderer (motion-template venv):
   stills per page + mid-turn + zoom + scroll, then 24fps H.264 yuv420p
   MP4 both orientations (1920×1080, 1080×1920). Font verification before
   screenshots; JS errors reported, zero is the bar.
   `../motion-template/.venv/bin/python render.py [--stills-only]`

## Scroll modes

- **page-turn** (demo default): equal page slots, 3D flip at each boundary,
  gold highlight sweep during the hold.
- **vertical-scroll**: pages stacked, camera scrolls the stack — the
  ghostscript hotkey-scroll feel, authored on narration beats.
- **zoom-to-region**: page scales into the CONFIG highlight rect, then
  releases before the turn. Use when one line is the receipt.

## DPI guidance

- 150 DPI: fast, fine for full-page holds in 1080p.
- **200 DPI (demo)**: page text legible at 1920×1080 with the document
  plane at ~86% frame height; zoom-to-region stays clean to ~1.6×.
- 300 DPI: use when zoom-to-region is the hero shot or the source has
  small print/tables. Page PNGs get large; render time scales with area.
- Match `CONFIG.dpi` to the render DPI — the HUD prints it, and a wrong
  HUD number is a false receipt.

## Password handling

Password comes **only** from an environment variable
(`--password-env NAME`, default `DOC_SOURCE_PDF_PASSWORD`). It is never
hardcoded, printed, logged, or written to disk by pages.py. Caveat:
pdftoppm receives it as a CLI argument, briefly visible in the process
list — render protected documents on a private box, and never put a
password in CONFIG, a shard, Drive, or chat.

## Use

Edition videos and shorts where the document *is* the evidence: the brief,
a filing receipt, a report page, a contract clause. Author page slots and
highlight rects on spoken word onsets; grave lines get the highlight and
nothing else moving. Demo content is labeled DEMO on every page.
