<!-- nougen-readme-compiler: v1 -->

# 🎨 nougendesign

NouGenDesigns: reviewed design specifications (`design.json`) compiled deterministically into `DESIGN.md`, `tokens.css`, `manifest.json` and `mutations.json`.

## 📚 Contents
- [Quick Start](#quick-start)
- [Provenance](#provenance)
- [Staying in sync](#staying-in-sync)

## 🚀 Quick Start

See `designs/README.md` for commands and `designs/nougen-core/` for the canonical workbench package.

```sh
python tools/nougendesigns.py check designs/nougen-core/design.json designs/nougen-core
python -m pytest tests -q
```

## 📜 Provenance

Split from Who-Visions/NouGenShards on 2026-10-01 as a fresh import of `designs/`, `tools/nougendesigns.py`, `tools/nougendesign_discover.py`, their tests and workflow, at branch `feat/nougendesigns-morph-three-papers` (commit d9d16e5, PR #638 at the time). Earlier history stays in NouGenShards. `ui/src/styles.css` is a snapshot of that repo's workbench stylesheet, used only by the lint step. NouGenShards still carries its own copy until #638 merges and the two are reconciled.

## 🔄 Staying in sync

NouGenShards is the source of truth; this repo is a mirror. A scheduled "Drift check" workflow goes red when they differ (the organization does not allow Actions to open PRs, so syncing stays a manual PR) of `designs/` and the compiler. Edit there, then:

```sh
python tools/sync_from_shards.py <NouGenShards checkout> --check   # exit 1 on drift
python tools/sync_from_shards.py <NouGenShards checkout>           # copy
```

## 🔗 Links

- [Source Repository](<https://github.com/Who-Visions/nougendesign>)

## Studio CLI (`tools/nd.py`)

Unified offline design studio & quality gate (zero external dependencies):

```sh
python tools/nd.py synth "#f2b84b" --mode dark
python tools/nd.py gate designs/nougen-snap/design.json
python tools/nd.py kit designs/nougen-snap/design.json ./dist/brand-kit
python tools/nd.py audit-all
python tools/nd.py harvest-nextjs <watchtower-root> --out designs/watchtower-nextjs-harvest.json
```

### Grafted Modules
- `tools/color_harmony.py` — OKLCH perceptual surface-ramp, semantic hue separation, and WCAG 2.1 auditor
- `tools/design_dna.py` — Band-map Dice diff, ordinal CSS token extraction, measured motion manifests
- `tools/redesign_board.py` — 3-direction Desktop+Phone review board with Mute-Copy first-screen gate
- `tools/launch_spec.py` — Gapless launch-video beat sheets and token-bound OG/X-header SVG compiler
- `tools/resource_hygiene.py` — Offline markdown link & provenance hygiene auditor
- `tools/nougendesign_studio.py` — One-seed OKLCH theme synthesizer & 5-artifact Brand Kit exporter
