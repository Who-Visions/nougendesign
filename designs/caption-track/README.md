# Caption Track — native caption instrument

Clean-room absorption of the OBS **Closed Captioning via Google Speech
Recognition** pattern (Dave ruling 2026-12-14: absorb / reverse / make
native, never OBS install). The plugin sends mic audio to Google's
Cloud Speech API and emits CEA-608 closed captions plus open captions
via text sources and SRT transcripts. **Ours needs no external API:**
word timestamps already exist in our pipeline (whisper), so captions
are a pure, deterministic function of `{word, start, end, speaker}` —
reviewable before anything airs, shardable with provenance.

## Build captions

```bash
python3 captions.py words.json --out-prefix episode
# -> episode.vtt  episode.srt  episode.ass
#    episode-cues.json  episode-check.json
```

Input shapes: `[{w|word|text, start, end, speaker?}]`, `{"words":[…]}`,
or whisper `{"segments":[{"words":[…]}]}`.

Rules (defaults, all CLI flags): max **42 chars/line**, max **2 lines**,
min cue **1.0s** (extended into silence, never overlapping), max 7.0s,
break on speaker change / silence > 0.9s / sentence end when full.
Wrap feasibility is checked while grouping — a cue only grows if some
wrap keeps every line within cap. Check report flags line-too-long,
CPS > 20 (reading speed), min-duration, and overlaps.

## Formats & platform upload

| Format | Use |
|---|---|
| **WebVTT** (`.vtt`) | YouTube captions upload, web players; `<v NOU>` voice tags carry speaker |
| **SRT** (`.srt`) | Spotify / podcast transcripts, universal fallback; `[NOU]` prefix |
| **ASS** (`.ass`) | Burn-in / styled karaoke: per-speaker styles + `\k` per-word timing for ffmpeg `subtitles=` |

Speaker colors: NOU gold `#ffd700`, KAEDRA pink `#ff69b4`,
DAVID blue `#64c8ff`, RHEA violet `#c864ff` (ASS styles use BGR).

YouTube: Studio → Subtitles → Upload file → With timing → `.vtt`/`.srt`.
Shorts/Reels/TikTok have no sidecar upload — burn the ASS or use the
karaoke band scene below.

## Karaoke band scene

`scene.html` + `scene-data.js` (regenerate:
`python3 captions.py words.json --out-prefix demo --scene-data scene-data.js --scene-window 10.5`).
Deterministic `__setProgress(t)`, `?t=`, `?clean`, `?v=1` vertical.
Word highlight syncs to timestamps (active = gold scale-pop, spoken =
white, upcoming = muted), speaker chip + band border take the speaker
color, HUD shows cue/CPS/chars/check violations. Safe areas: band at
bottom 7% landscape, bottom **19% vertical** (above 9:16 platform UI).

Render stills + MP4 both orientations:

```bash
../motion-template/.venv/bin/python render.py            # full
../motion-template/.venv/bin/python render.py --stills-only
```

## Demo receipts

Demo = outage short v4 word timestamps
(`../muse-outage-short/word-timestamps-v4.json`, 168 words, NOU solo):
18 cues, **0 violations**, max 17.63 CPS, mean 13.77, max line 42 chars
(`demo-check.json`). `demo-multi.*` is a labeled synthetic 3-speaker
check (NOU/KAEDRA/DAVID, 3 cues, 0 violations) proving speaker breaks
and per-speaker ASS styles — not aired copy.
