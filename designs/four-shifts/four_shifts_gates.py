#!/usr/bin/env python3
"""Four-shifts hard gates (odOBInNTGJA, second pass 2026-12-14).

Doctrine as code, not vibes:
 1 TASTE      flashy needs a declared why + which style serves;
              take choice carries rationale (conviction/context/pacing),
              overriding the pattern pick (last take) is the taste act.
 2 GRUNT      automation list claimed == actual; taste polish is
              never automated; human polish step must exist.
 3 EDITOR EYE notes carry all fields; underneath skills named.
 4 BUILD FIX  repeated friction becomes a logged spec, existing
              fix checked first, verification named.
 5 LADDER     neither -> replaced; technical-only -> struggles;
              technical+taste -> faster (the moat).
Plus scene parity: instrument CONFIG counts == claimed constants.

Run: python3 four_shifts_gates.py   (exit 0 = all pass)
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Claimed instrument shape — must equal scene.html CONFIG (parity gate).
CLAIMED = {"takes": 5, "grunt": 5, "eye": 4, "underneath": 5, "chapters": 5}
UNDERNEATH = {"design sense", "pacing", "sound", "storytelling", "psychology"}
EYE_FIELDS = ["whats_working", "eye_path", "music_when", "felt", "apply_next"]
GRUNT_OK = {"silence", "filler", "bad_takes", "repeated_takes",
            "masking", "noise", "simple_motion_gfx", "captions",
            "rough_cut", "transcription"}
NEVER_AUTOMATE = {"taste_polish", "take_choice", "music_choice",
                  "broll_choice", "color_taste", "pacing_feel"}


def _txt(v):
    return isinstance(v, str) and len(v.strip()) >= 8


# ---- 1 · TASTE -------------------------------------------------------------
def gate_taste(job):
    """job: why_flashy, style_serves, take_choice{chosen,total,rationale{}}"""
    fails = []
    if not _txt(job.get("why_flashy")):
        fails.append("why-flashy not declared (flashy alone does not win)")
    if not _txt(job.get("style_serves")):
        fails.append("which-style-serves not declared")
    tc = job.get("take_choice") or {}
    rat = tc.get("rationale") or {}
    named = [k for k in ("conviction", "context_fit", "pacing")
             if _txt(rat.get(k))]
    if len(named) < 2:
        fails.append(f"take rationale needs >=2 of conviction/context_fit/"
                     f"pacing, got {named}")
    chosen, total = tc.get("chosen"), tc.get("total")
    if not (isinstance(chosen, int) and isinstance(total, int)
            and 1 <= chosen <= total):
        fails.append("take_choice chosen/total invalid")
    elif chosen == total and not _txt(tc.get("override_note")):
        # Last take is the pattern pick; picking it needs a stated reason
        # it is also the taste pick, not just the default.
        fails.append("last-take pattern pick without taste override_note")
    return fails


# ---- 2 · GRUNT -------------------------------------------------------------
def gate_grunt(job):
    """job: grunt_claimed[], grunt_actual[], human_polish (str)"""
    fails = []
    claimed, actual = set(job.get("grunt_claimed") or []), \
        set(job.get("grunt_actual") or [])
    if claimed != actual:
        fails.append(f"grunt claimed!=actual: claimed-only "
                     f"{sorted(claimed-actual)} actual-only "
                     f"{sorted(actual-claimed)}")
    bad = actual & NEVER_AUTOMATE
    if bad:
        fails.append(f"taste work automated: {sorted(bad)}")
    unknown = actual - GRUNT_OK
    if unknown:
        fails.append(f"grunt items outside pattern-detectable set: "
                     f"{sorted(unknown)}")
    if not _txt(job.get("human_polish")):
        fails.append("no human polish step (rough edges are the job)")
    return fails


# ---- 3 · EDITOR'S EYE ------------------------------------------------------
def gate_eye(notes):
    """notes: EYE_FIELDS each filled + underneath[] skills named."""
    fails = []
    for f in EYE_FIELDS:
        if not _txt((notes or {}).get(f)):
            fails.append(f"editor-eye field missing/thin: {f}")
    named = set((notes or {}).get("underneath") or []) & UNDERNEATH
    if len(named) < 3:
        fails.append(f"underneath skills named {sorted(named)} (<3 of "
                     f"design/pacing/sound/storytelling/psychology)")
    return fails


# ---- 4 · BUILD THE FIX -----------------------------------------------------
def gate_build_fix(entry):
    """entry: friction, repeats, existing_fix_checked, spec, verify"""
    fails = []
    if not _txt((entry or {}).get("friction")):
        fails.append("friction not named")
    if not (isinstance((entry or {}).get("repeats"), int)
            and entry["repeats"] >= 2):
        fails.append("repeats <2 (one-off friction is not a tool spec)")
    if (entry or {}).get("existing_fix_checked") is not True:
        fails.append("existing fix not checked first (others hit it too)")
    if not _txt((entry or {}).get("spec")):
        fails.append("no built-tool spec")
    if not _txt((entry or {}).get("verify")):
        fails.append("no verification named for the fix")
    return fails


# ---- 5 · LADDER ------------------------------------------------------------
def classify(technical, taste):
    if technical and taste:
        return "technical+taste: gets faster — the moat"
    if technical:
        return "technical-only: struggles"
    if taste:
        return "taste-only: direct the lanes, technical is askable"
    return "neither: replaced first"


def gate_ladder(job):
    """job: technical (bool), taste (bool), claimed_rung (str prefix)"""
    rung = classify(bool(job.get("technical")), bool(job.get("taste")))
    claimed = job.get("claimed_rung") or ""
    return [] if rung.startswith(claimed) and claimed else \
        [f"ladder claimed {claimed!r} != actual {rung!r}"]


# ---- scene parity ----------------------------------------------------------
def gate_scene_parity():
    html = (HERE / "scene.html").read_text()
    counts = {
        "takes": len(re.findall(r'\{h:"TAKE \d"', html)),
        "grunt": len(re.findall(r'\{lab:"', html)),
        "eye": len(re.findall(r'\{n:"', html)),
        "underneath": len(re.search(r'underneath:\[(.*?)\]', html)
                          .group(1).split(",")),
        "chapters": len(re.findall(r'\{id:"(?:taste|grunt|eye|fix|ladder)"',
                                   html)),
    }
    return [] if counts == CLAIMED else \
        [f"scene parity claimed {CLAIMED} != actual {counts}"]


# ---- fixtures: good job passes, each bad job fails its gate ----------------
GOOD = {
    "why_flashy": "shards eruption marks the story turn, not decoration",
    "style_serves": "kinetic type serves pace; globe serves geography",
    "take_choice": {"chosen": 2, "total": 5, "rationale": {
        "conviction": "take two said with conviction, words land",
        "context_fit": "fits the clip before and after it"}},
    "grunt_claimed": ["silence", "filler", "masking", "noise"],
    "grunt_actual": ["noise", "silence", "masking", "filler"],
    "human_polish": "Dave ear/eye pass on rough edges before post",
    "technical": True, "taste": True,
    "claimed_rung": "technical+taste",
}
GOOD_EYE = {
    "whats_working": "hook lands in first two seconds, no dead air",
    "eye_path": "face, then headline, then shard burst",
    "music_when": "bed enters under second line, ducks on voice",
    "felt": "urgency without panic",
    "apply_next": "same hook shape on Evening cold open",
    "underneath": ["pacing", "sound", "storytelling"],
}
GOOD_FIX = {
    "friction": "keyframes will not drag in a straight easing line",
    "repeats": 9, "existing_fix_checked": True,
    "spec": "straight-line keyframe drag tool, one CONFIG ease",
    "verify": "render stills at t=.35/.65/.9, curve measured linear",
}


def run():
    checks = []

    def check(name, fails, want_fail=False):
        ok = bool(fails) if want_fail else not fails
        checks.append((name, ok, fails))

    check("taste: good job", gate_taste(GOOD))
    check("taste: no why-flashy fails",
          gate_taste({**GOOD, "why_flashy": ""}), want_fail=True)
    check("taste: thin rationale fails", gate_taste({**GOOD,
          "take_choice": {"chosen": 2, "total": 5,
                          "rationale": {"conviction": "felt right ok"}}}),
          want_fail=True)
    check("taste: last-take default fails", gate_taste({**GOOD,
          "take_choice": {**GOOD["take_choice"], "chosen": 5}}),
          want_fail=True)
    check("grunt: claimed==actual", gate_grunt(GOOD))
    check("grunt: claimed!=actual fails",
          gate_grunt({**GOOD, "grunt_actual": ["silence"]}),
          want_fail=True)
    check("grunt: automating taste fails", gate_grunt({**GOOD,
          "grunt_claimed": ["taste_polish"],
          "grunt_actual": ["taste_polish"]}), want_fail=True)
    check("grunt: no human polish fails",
          gate_grunt({**GOOD, "human_polish": ""}), want_fail=True)
    check("eye: full notes", gate_eye(GOOD_EYE))
    check("eye: missing field fails",
          gate_eye({**GOOD_EYE, "felt": ""}), want_fail=True)
    check("eye: underneath <3 fails",
          gate_eye({**GOOD_EYE, "underneath": ["pacing"]}),
          want_fail=True)
    check("build-fix: full entry", gate_build_fix(GOOD_FIX))
    check("build-fix: one-off fails",
          gate_build_fix({**GOOD_FIX, "repeats": 1}), want_fail=True)
    check("build-fix: unchecked existing fails",
          gate_build_fix({**GOOD_FIX, "existing_fix_checked": False}),
          want_fail=True)
    for tech, taste, want in [(True, True, "technical+taste"),
                              (True, False, "technical-only"),
                              (False, True, "taste-only"),
                              (False, False, "neither")]:
        check(f"ladder: {want}", gate_ladder(
            {"technical": tech, "taste": taste, "claimed_rung": want}))
    check("ladder: inflated claim fails", gate_ladder(
        {"technical": True, "taste": False,
         "claimed_rung": "technical+taste"}), want_fail=True)
    check("scene parity claimed==actual", gate_scene_parity())

    passed = sum(1 for _, ok, _ in checks if ok)
    for name, ok, fails in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}"
              + (f"  -> {fails}" if fails and not ok else ""))
    print(f"\n{passed}/{len(checks)} gates pass")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(run())
