# Instant Replay — buffer capture instrument (OBS Instant Replay pattern, clean-room)

Dave ruling 2026-12-14: absorb/reverse/native, never OBS install. Sibling of
`dynamic-delay` (continuous time-remap); this is discrete capture: a ring
buffer always holds the last `bufferMs`, a trigger captures the last
`replayWindowMs`, replays it at `replaySpeed` with REPLAY bug + gold wipe
in/out, then returns to the live edge. Pure function of t — `sourceT(t)` and
`phase(t)` in scene.html, probe-checked by render.py.

CONFIG: durationMs, bufferMs (8000), replayAtMs (6000), replayWindowMs
(4000), replaySpeed (0.35), wipeMs (450). Demo feed is a code-drawn orbit so
speed change reads clearly; swap feed content for B-roll in production, keep
bug/clock/buffer HUD. Audio: replay segment audio slows with picture or mutes
under a sting — declare in CONFIG of the consuming render, never desync.

Render: `../motion-template/.venv/bin/python render.py [--stills-only]`
(stills live/replay/back, both orientations, 24fps MP4 resumable).
Use: viral-moment replay in shorts — capture, slow replay, back to live.
