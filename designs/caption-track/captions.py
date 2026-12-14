#!/usr/bin/env python3
"""Caption track builder — clean-room native absorption of the OBS
"Closed Captioning via Google Speech Recognition" pattern.

The plugin sends mic audio to Google's speech API and emits CEA-608 /
open captions. Ours needs no external API: word timestamps already
exist in our pipeline (whisper), so captions are a pure function of
{word, start, end, speaker} — deterministic, reviewable, shardable.

Input JSON shapes accepted:
  [{"w"|"word"|"text": str, "start": s, "end": s, "speaker": str?}, ...]
  {"words": [...]}                       (whisper word list)
  {"segments": [{"words": [...]}, ...]}  (whisper verbose_json)

Outputs: WebVTT (voice tags), SRT (speaker prefix), ASS (per-speaker
styles + \\k karaoke word timing), cues.json, check report JSON.

Line-breaking rules (defaults, all CLI-tunable):
  max 42 chars/line, max 2 lines/cue, min cue duration 1.0s
  (extended into following silence, never overlapping), max 7.0s,
  break on speaker change, silence gap > 0.9s, or sentence end once
  the cue is reasonably full. Reading-speed check: CPS > 20 flagged.
"""
import argparse, json, re, sys
from pathlib import Path

SPEAKERS = {  # name -> (ASS BGR color, hex for scene/README)
    "NOU":    ("&H0000D7FF", "#ffd700"),  # gold
    "KAEDRA": ("&H00B469FF", "#ff69b4"),  # pink
    "DAVID":  ("&H00FFC864", "#64c8ff"),  # blue
    "RHEA":   ("&H00FF64C8", "#c864ff"),  # violet
}
DEFAULT_COLOR = ("&H00FFFFFF", "#ffffff")


def load_words(path):
    data = json.loads(Path(path).read_text())
    if isinstance(data, dict) and "segments" in data:
        raw = [w for seg in data["segments"] for w in seg.get("words", [])]
    elif isinstance(data, dict):
        raw = data.get("words", [])
    else:
        raw = data
    words = []
    for w in raw:
        text = (w.get("w") or w.get("word") or w.get("text") or "").strip()
        if not text:
            continue
        words.append({
            "w": text,
            "start": float(w["start"]),
            "end": float(w["end"]),
            "speaker": (w.get("speaker") or "NOU").upper(),
        })
    words.sort(key=lambda x: x["start"])
    return words


def wrap_lines(texts, max_chars, max_lines):
    """Split word texts into <=max_lines lines, each <=max_chars when
    possible, minimizing the longest line (balanced break)."""
    full = " ".join(texts)
    if len(full) <= max_chars or max_lines == 1:
        return [full]
    best = None
    for i in range(1, len(texts)):
        a, b = " ".join(texts[:i]), " ".join(texts[i:])
        # prefer breaks after punctuation, then balanced lengths
        punct_bonus = -6 if texts[i - 1].endswith((",", ";", ":", "—", "-")) else 0
        over = max(0, len(a) - max_chars) + max(0, len(b) - max_chars)
        score = over * 1000 + max(len(a), len(b)) + punct_bonus
        if best is None or score < best[0]:
            best = (score, [a, b])
    return best[1]


def build_cues(words, max_chars=42, max_lines=2, min_dur=1.0,
               max_dur=7.0, gap_break=0.9):
    cues, cur = [], []

    def flush():
        if cur:
            cues.append(list(cur))
            cur.clear()

    for i, w in enumerate(words):
        if cur:
            prev = cur[-1]
            joined = " ".join(x["w"] for x in cur + [w])
            # feasible only if some wrap keeps every line within cap
            wrapped = wrap_lines([x["w"] for x in cur + [w]],
                                 max_chars, max_lines)
            too_long = (len(joined) > max_chars * max_lines
                        or max(len(l) for l in wrapped) > max_chars)
            too_slow = (w["end"] - cur[0]["start"]) > max_dur
            speaker_change = w["speaker"] != prev["speaker"]
            silence = (w["start"] - prev["end"]) > gap_break
            sentence_full = (prev["w"].endswith((".", "!", "?"))
                             and len(" ".join(x["w"] for x in cur)) >= max_chars * 0.6)
            if too_long or too_slow or speaker_change or silence or sentence_full:
                flush()
        cur.append(w)
    flush()

    out = []
    for idx, group in enumerate(cues):
        start, end = group[0]["start"], group[-1]["end"]
        # extend to min duration into silence, never into next cue
        nxt = cues[idx + 1][0]["start"] if idx + 1 < len(cues) else None
        want = start + min_dur
        if end < want:
            end = min(want, nxt - 0.08) if nxt is not None else want
            end = max(end, group[-1]["end"])
        lines = wrap_lines([x["w"] for x in group], max_chars, max_lines)
        text = " ".join(x["w"] for x in group)
        dur = max(end - start, 0.001)
        out.append({
            "index": idx + 1, "start": round(start, 3), "end": round(end, 3),
            "speaker": group[0]["speaker"], "lines": lines, "text": text,
            "words": [{"w": x["w"], "start": x["start"], "end": x["end"]}
                      for x in group],
            "cps": round(len(text) / dur, 2),
        })
    return out


def check(cues, max_chars=42, max_cps=20.0, min_dur=1.0):
    violations = []
    for c in cues:
        for ln in c["lines"]:
            if len(ln) > max_chars:
                violations.append({"cue": c["index"], "type": "line-too-long",
                                   "detail": f"{len(ln)} chars > {max_chars}: {ln!r}"})
        if c["cps"] > max_cps:
            violations.append({"cue": c["index"], "type": "cps",
                               "detail": f"{c['cps']} cps > {max_cps}"})
        if c["end"] - c["start"] < min_dur - 0.001:
            violations.append({"cue": c["index"], "type": "min-duration",
                               "detail": f"{c['end']-c['start']:.2f}s < {min_dur}s"})
    for a, b in zip(cues, cues[1:]):
        if b["start"] < a["end"]:
            violations.append({"cue": b["index"], "type": "overlap",
                               "detail": f"starts {b['start']} before prev ends {a['end']}"})
    cps = [c["cps"] for c in cues] or [0]
    return {
        "cues": len(cues), "violations": violations,
        "violation_count": len(violations),
        "max_cps": max(cps), "mean_cps": round(sum(cps) / len(cps), 2),
        "max_line_chars": max((len(l) for c in cues for l in c["lines"]), default=0),
        "speakers": sorted({c["speaker"] for c in cues}),
        "rules": {"max_chars_per_line": max_chars, "max_cps": max_cps,
                  "min_duration_s": min_dur},
    }


def ts(sec, comma=False):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    sep = "," if comma else "."
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def write_vtt(cues, path):
    lines = ["WEBVTT", ""]
    for c in cues:
        lines.append(f"{ts(c['start'])} --> {ts(c['end'])}")
        body = "\n".join(c["lines"])
        lines.append(f"<v {c['speaker']}>{body}</v>")
        lines.append("")
    Path(path).write_text("\n".join(lines))


def write_srt(cues, path, speaker_prefix=True):
    blocks = []
    for c in cues:
        body = "\n".join(c["lines"])
        if speaker_prefix:
            body = f"[{c['speaker']}] " + body
        blocks.append(f"{c['index']}\n{ts(c['start'], True)} --> {ts(c['end'], True)}\n{body}")
    Path(path).write_text("\n\n".join(blocks) + "\n")


def ass_ts(sec):
    cs = int(round(sec * 100))
    h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass(cues, path, play_res=(1920, 1080)):
    styles = []
    for name in sorted({c["speaker"] for c in cues}):
        color = SPEAKERS.get(name, DEFAULT_COLOR)[0]
        styles.append(
            f"Style: {name},Chakra Petch,54,{color},&H0000D7FF,&H00000000,"
            f"&H96000000,-1,0,0,0,100,100,0,0,1,3,1,2,80,80,60,1")
    events = []
    for c in cues:
        # karaoke: \k centiseconds per word, line break at wrapped split
        first_line_words = len(c["lines"][0].split()) if c["lines"] else 0
        parts = []
        for i, w in enumerate(c["words"]):
            k = max(1, int(round((w["end"] - w["start"]) * 100)))
            if i == first_line_words and len(c["lines"]) > 1:
                parts.append(r"\N")
            parts.append(rf"{{\k{k}}}{w['w']} ")
        text = "".join(parts).strip()
        events.append(
            f"Dialogue: 0,{ass_ts(c['start'])},{ass_ts(c['end'])},"
            f"{c['speaker']},,0,0,0,,{text}")
    Path(path).write_text(
        "[Script Info]\nTitle: Nou Gen News captions\nScriptType: v4.00+\n"
        f"PlayResX: {play_res[0]}\nPlayResY: {play_res[1]}\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        + "\n".join(styles)
        + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, "
          "MarginR, MarginV, Effect, Text\n"
        + "\n".join(events) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("words_json")
    ap.add_argument("--out-prefix", default="captions")
    ap.add_argument("--max-chars", type=int, default=42)
    ap.add_argument("--max-lines", type=int, default=2)
    ap.add_argument("--min-dur", type=float, default=1.0)
    ap.add_argument("--max-dur", type=float, default=7.0)
    ap.add_argument("--max-cps", type=float, default=20.0)
    ap.add_argument("--default-speaker", default="NOU")
    ap.add_argument("--scene-data", help="also write scene-data.js with "
                    "cues starting before this many seconds")
    ap.add_argument("--scene-window", type=float, default=10.5)
    args = ap.parse_args()

    words = load_words(args.words_json)
    for w in words:
        if w["speaker"] == "NOU" and args.default_speaker != "NOU":
            w["speaker"] = args.default_speaker.upper()
    if not words:
        print("no words found", file=sys.stderr); return 1
    cues = build_cues(words, args.max_chars, args.max_lines,
                      args.min_dur, args.max_dur)
    report = check(cues, args.max_chars, args.max_cps, args.min_dur)
    p = args.out_prefix
    write_vtt(cues, f"{p}.vtt"); write_srt(cues, f"{p}.srt")
    write_ass(cues, f"{p}.ass")
    Path(f"{p}-cues.json").write_text(json.dumps(cues, indent=1))
    Path(f"{p}-check.json").write_text(json.dumps(report, indent=1))
    if args.scene_data:
        scene_cues = [c for c in cues if c["start"] < args.scene_window]
        Path(args.scene_data).write_text(
            "window.__CUES = " + json.dumps(scene_cues) + ";\n"
            "window.__CHECK = " + json.dumps(report) + ";\n")
    print(json.dumps({k: report[k] for k in
          ("cues", "violation_count", "max_cps", "mean_cps",
           "max_line_chars", "speakers")}, indent=1))
    for v in report["violations"][:20]:
        print("VIOLATION", v)
    return 0


if __name__ == "__main__":
    sys.exit(main())
