# Source Teleport — fleet handoff packet (OBS Teleport, absorbed clean-room)

Dave ruling 2026-12-14: absorb / reverse / make native, never OBS install.
No plugin code used; pattern only.

## What the donor does (researched 2026-12-14, forum page fetch failed in main thread)

OBS Teleport sends video+audio from one OBS instance to another over a LAN:
sender enables Tools > Teleport with an **Identifier** (feed name) and
**Quality** (default 90; above 90 bandwidth climbs sharply), receiver adds a
**Teleport source**; streams are auto-discovered via multicast, gigabit LAN
recommended, no NDI compatibility. Individual sources can be sent via an
audio/video filter, not just whole scenes. (Sources: obsguides.com/obs-teleport,
sourceforge.net/projects/obs-teleport.mirror, gamingpcbuilder.com dual-PC guide;
the Rust fork obs-teleport-rs reports ~50 ms buffered latency at 1440p60 and
317 Mbit/s at 1080p60 JPEG 90 — pixel shipping is expensive.)

## Native equivalent: ship state, not pixels

Our sources are deterministic functions of `t` (motion-template doctrine), so
the fleet version teleports a **handoff packet** (`packet.json`, ~1.8 KB
declared in demo vs hundreds of Mbit/s of JPEG frames):

```json
{ "sourceId": "nou-desk-card",   // Teleport Identifier
  "scene": "morning",
  "rect": {"x":0,"y":130,"w":400,"h":300},
  "state": {"phasePeriodMs":2400,"quality":90},
  "tOffset": 3000,               // global-timeline hop instant
  "originNode": "nou-box", "destNode": "phoebus",
  "checksum": "34cb24b8" }       // FNV-1a over canonical JSON, reject on mismatch
```

Receiver re-renders from global `t`. Phase continuity is therefore a math
property: `phase(t) = 2π·(t mod period)/period`, node-independent — a hop
cannot reset animation because arrival time never enters the formula.
`check-math.js` proves it: 10/10 (continuity at both hops dist=0, derivative
constant across timeline, owner schedule, packet checksums verify).

## Demo scene

`scene.html` — deterministic `t`, `__setProgress` / `?t=` / `?clean` / `?v`,
one CONFIG. Card teleports NOU BOX → PHOEBUS (t=3.0s, declared latency
42 ms) → BLADE (t=7.0s, 118 ms); packet chip + HUD show identifier, quality,
latency, checksum; orbit-dot phase readout never resets. Landscape
1920×1080 + vertical 1080×1920. `render.py` resumable stills + 24 fps MP4,
font verify, JS-error zero bar, in-page packet probe cross-checked against
`packet.json`.

## Mapping to the fleet relay

- Identifier → `sourceId`; discovery → fleet node registry (blade/phoebus/
  nou-box) instead of multicast; Quality → `state.quality` render tier.
- Transport → existing relay/shard channels carry the packet; checksum gate
  = fail loud on corruption, never render a half-state (Transition Table
  stale-ref lesson applied).
- Use: hand a living desk card / tracker / chair presence between nodes
  mid-edition without re-render seams; receiver picks up at exact phase.
- Honest limit: this teleports *our deterministic sources*. Arbitrary live
  pixels (camera, game capture) still need a pixel transport — that is the
  donor's job and stays out of scope.
