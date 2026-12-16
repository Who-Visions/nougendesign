# Now-Playing Tracker

Clean-room absorption of the OBS **Tuna** plugin pattern (Dave, 2026-12-14):
a live "currently playing" data feed rendered as a designed tracker card.
No plugin code — the pattern only: formatted text tokens + cover art +
progress, fed by whatever source lane has the track.

## Files

- `scene.html` — deterministic scene, motion pure function of `t`,
  `window.__setProgress(t)`, `?t=0.5`, `?clean`, `?v=vertical`
  (1080×1920; default 1920×1080). One `CONFIG` object is the only
  customization step. Fonts local in `fonts/`, no CDN.
- `render.py` — resumable headless renderer (stills t=0.35/0.65/0.9 +
  24fps H.264 yuv420p MP4, both orientations, font verification,
  JS-error report, token unit checks). Set `MOTION_CHROMIUM` if
  Playwright's pinned Chromium isn't at the default cache path.
  Run with the motion-template venv:
  `../motion-template/.venv/bin/python render.py [--stills-only]`

## Tuna format tokens

`CONFIG.format` is a Tuna-style format string rendered against
`CONFIG.track`:

| Token | Output |
|---|---|
| `{artists}` | all artists, comma-separated |
| `{first_artist}` | first artist only |
| `{title}` | track title |
| `{album}` | album name |
| `{TITLE}` | any token UPPERCASED = caps variant |
| `{TITLE:10}` | truncate to 10 chars, then `...` (only if longer) |
| `{unknown}` | left literal (never silently dropped) |

Examples (verified by render.py token checks):
`{artists} - {title}` → `Nou Gen News - Meta Fell Over (Fourth Meal Special)`;
`{TITLE:10}` → `META FELL ...`.

Long formatted lines wrap at a word boundary into two display rows and
auto-fit; per-character spring stagger, physical bloom (opacity quarters
as blur radius doubles), track-matte album reveal, seeded EQ bars,
progress bar with elapsed/remaining counting with `t`, source badge,
frosted-glass card over volumetric field, grain/scanline adjustment pass.
No `Math.random()` in the render path; named easings only, no linear.

## Feeding it live

A live lane writes `CONFIG.track` as JSON and re-renders (or drives
`__setProgress` in a browser source):

```json
{ "artists": ["..."], "title": "...", "album": "...",
  "durationMs": 359400, "progressMs": 92400,
  "coverArt": "path-or-url-or-null", "source": "SPOTIFY" }
```

Spotify connector now-playing maps directly: artists[], name→title,
album.name→album, duration_ms, progress_ms, album image→coverArt.
`coverArt: null` renders a code-drawn placeholder tile (rings + EQ +
album initials) — never a fake real album cover. Chat-log append mode
(Tuna's history file) is a lane-side concern: append each formatted line
to a log when the track changes; the scene renders the current track.

## Variations

Swap CONFIG only: podcast episode card (source `SPOTIFY`, album = show),
stream lower-third (landscape, short format `{first_artist} - {title:24}`),
shorts overlay (`?v=vertical`), chapter card (title = chapter, progress =
chapter position), quote card (format `{title}`, EQ off via `eqBars: 0`
— note: eqBars 0 is untested, verify before shipping).

## Verification bar

View stills both orientations; every rendered word matches CONFIG/format
output exactly; token checks PASS; ffprobe both MP4s; JS errors 0;
determinism hash at t=0.65 reported (backdrop-blur raster rounding can
differ by ≤3/255 between visits — motion state is pure `t` regardless).
