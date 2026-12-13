# NouGenMorph: `reinaldosimoes/design-resources`

- **Source**: `https://github.com/reinaldosimoes/design-resources` (93 stars, inspected 2026-12-13)
- **Target**: `Who-Visions/nougendesign` (`tools/resource_hygiene.py`, `tests/test_resource_hygiene.py`)
- **Rule**: Native Fleet Graft Law — keep the disciplined taxonomy & link-hygiene verification pattern, reject raw 20-category link-dump bloat.

## Five-Tier Atom Classification

| Atom | Source | Classification | Action / Target |
| :--- | :--- | :--- | :--- |
| Curated category taxonomy (Colors, Fonts, Icons, Design Systems, UI Kits) | `README.md` | `CORROBORATE` | Aligns with `designs/discovery.json` & `designs/nougen-snap` asset governance |
| **Automated link & provenance hygiene check** | `.github/workflows/link-health.yml` | **`GRAFT`** | Implemented offline in `tools/resource_hygiene.py::audit_markdown_links()` |
| Wholesale 20-category external link dump (Music, Contests, Stock Videos) | `README.md` | `REJECT` | Out of scope for NouGenDesign's deterministic design compiler |

## Core Curated Reference Buckets (NouGen-Relevant Only)
- **Color & Perceptual Spaces**: OKLCH Color Picker, Realtime Colors, Radix Colors, Leonardo (Adobe adaptive contrast).
- **Typography**: Google Fonts, Fontshare, Inter, JetBrains Mono / Cascadia Code.
- **Icons**: Lucide, Phosphor Icons, Heroicons, Tabler Icons.
- **Design Systems**: Radix UI, Material 3, Apple HIG, Primer, Polaris.
