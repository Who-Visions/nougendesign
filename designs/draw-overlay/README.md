# Draw Overlay — telestrator instrument

Clean-room absorption of the OBS **Draw** plugin pattern (exeldro,
obsproject.com/forum/resources/draw.2081): draw on the stream output from a
dock — pencil, brush, line, rectangle/ellipse outline+fill, select, colors,
transparency, trace size, undo/redo, favorite tools, hotkeys, and a global
draw source that persists across scene changes. No plugin code, no OBS.

## The native turn: strokes are data

Live drawing is a performance; a render needs a score. Here every mark is a
CONFIG entry replayed deterministically as a pure function of t — seekable,
frame-exact, re-renderable at any size, and timed to narration word onsets
instead of a hand on a mouse.

```js
strokes: [
  {id:"circle-doral", tool:"ellipse", color:"#ffd24a", width:9,
   atMs:600, drawMs:1500, fadeMs:0, points: ellipsePts(430,360,215,128)},
  {id:"arrow-miami", tool:"arrow", color:"#39ff8e", width:9,
   atMs:2400, drawMs:900, fadeMs:0, points:[[700,180],[742,238],[776,300],[798,352]]},
]
events: [ {atMs:7800,type:"undo",durMs:500}, {atMs:9200,type:"clear",durMs:500} ]
```

- `points` — board coordinates (1000×700 demo board; the card scales them).
  `ellipsePts(cx,cy,rx,ry)` is authoring sugar that expands to points with a
  slight overshoot so the close reads hand-drawn.
- `tool` — `pencil | line | ellipse | arrow` (arrow grows a head at p>0.86;
  drives the dock HUD highlight).
- `atMs` / `drawMs` — when the stroke starts / how long the hand takes.
  Author `atMs` on the spoken word that names the thing being circled.
- `fadeMs` — auto-fade after completion (the plugins' fade-after-release);
  `0` = keep ink until undo/clear.
- `events` — `undo` reverse-trims the newest live stroke (stack semantics:
  repeated undos walk backwards, clear takes everything started before it);
  `clear` fades all existing ink. Strokes authored after an event are
  unaffected — that's how the demo redraws the two verdict marks post-clear.

Rendering: Catmull-Rom smoothing to cubic Beziers, trim-paths draw-on
(`pathLength=1`, dashoffset = 1−p, easeInOut hand speed), glow underlay,
white pointer dot riding `getPointAtLength(p)` while drawing.

## Use

- **News telestration:** circle the summit zone on the map as Nou names it,
  arrow to the city, underline the headline, X the closed road, undo the X
  when it reopens, clear for the next story. Weather: trace the storm track,
  circle the cone. Sports: route lines and X/O marks over a freeze frame —
  pair with dynamic-delay's freeze/rewind for replay telestration.
- **Board swap:** replace the demo map card with any plate (Eye still, chart,
  document-source page); strokes only need board coordinates over it.
- Keep ≤3 live marks on screen; gold = the point, green = direction,
  red = closed/wrong, white = route. Clear before the next beat.

## Files

- `scene.html` — deterministic t, `__setProgress(t)`, `?t=`, `?clean`, `?v`
  vertical; one CONFIG; local fonts; `window.__draw.strokeState(id,t)` probe.
- `render.py` — resumable stills (circle/route/undo/final) + 24fps MP4, both
  orientations, font verify, 8 timeline checks, JS-errors-zero bar.
  Run: `../motion-template/.venv/bin/python render.py [--stills-only]`
