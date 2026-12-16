# Markdown Source — native instrument

Clean-room absorption of the OBS **Markdown Source** plugin pattern
(markdown typed or from file → HTML browser source, CSS-styled,
live-updating task lists). No plugin code. Dave ruling 2026-12-14:
absorb / reverse / make native, never OBS install.

## Pieces

- `scene.html` — deterministic-t scene (`__setProgress(t)`, `?t=`,
  `?clean`, `?v` vertical, scrub slider when not clean). One `CONFIG`:
  `markdown`, `sourceName`, `allowHtml`, `tickAtMs` (task index → ms
  when it ticks live), reveal/typewriter timing, `durationMs`.
  Green+gold obsidian, local fonts, both orientations (1920×1080 /
  1080×1920). Demo: Morning Edition G20 rundown checklist ticking
  2/7 → 7/7 with readiness counter + bar.
- `md2scene.py` — authoring-time parser, same rules as the JS mirror
  in scene.html. `python3 md2scene.py rundown.md` → HTML fragment;
  `--check` runs 25 unit checks; `--allow-html` passes raw HTML.
- `render.py` — resumable headless stills (reveal/ticking/done) +
  24fps MP4 both orientations, font verify, JS-error zero bar, DOM
  probe (task/box counts, bullet-pseudo check, XSS escape check).
  Run: `../motion-template/.venv/bin/python render.py [--stills-only]`

## Supported markdown (deliberate subset)

`#`–`######` headings · `**bold**` · `*italic*` · `` `code` `` ·
`-`/`*` lists · `1.` ordered · `- [ ]` / `- [x]` tasks ·
`[text](url)` links · `| tables |` · `>` blockquote · fenced code ·
`---` rule · paragraphs.

## Sanitization

Raw HTML is **escaped by default**; `allowHtml: true` (CONFIG) /
`--allow-html` (CLI) passes it through for author-trusted input only.
Link schemes outside `http/https/mailto` render as plain text —
`javascript:` never becomes an anchor. Code spans/fences always escape.

## The checkbox bug, designed out

The OBS plugin was reported rendering Obsidian `- [ ]` as bullet +
checkbox. Here a task item is exactly one `.box` + label; the bullet
pseudo-element is suppressed for task items and unit-checked
(`task-no-bullet-char`, `task-no-literal-brackets`, DOM probe
`bulletPseudo: "none"`).

## Use

Edition rundowns, chair checklists, receipts, task-list overlays:
edit `CONFIG.markdown`, set `tickAtMs` to the spoken beats where items
close, render. For a live file-fed variant, regenerate CONFIG from the
`.md` at build time — the scene stays deterministic.
