# NouGenMorph: `ethanplusai/designtaste`

- **Source**: `https://github.com/ethanplusai/designtaste` (349 stars, MIT, inspected 2026-12-13)
- **Target**: `Who-Visions/nougendesign` (`tools/redesign_board.py`, `tests/test_redesign_board.py`)
- **Rule**: Native Fleet Graft Law — extract durable design-review methodology, reject hosted gallery/account/Vercel backend, graft pure offline primitives directly into `tools/`.

## Five-Tier Atom Classification

| Atom | Source | Classification | Action / Target |
| :--- | :--- | :--- | :--- |
| Brand standard artifact (`BRAND.md`) | `skills/design-taste/SKILL.md` | `ALREADY_OWNED` | Covered by `tools/nougendesigns.py` compiling `design.json` -> `DESIGN.md` + `tokens.css` |
| Candidate variant planning | `redesign.md` | `ALREADY_OWNED` | Covered by `tools/variant_plans.py` + `tools/tweaks_manifest.py` |
| Borrow systems, never content | IP hygiene rule | `CORROBORATE` | Enforced via `tools/redesign_board.py::validate_borrow_hygiene()` |
| **3-Direction Desktop+Phone Review Board** | `skills/design-taste/references/redesign.md` | **`GRAFT`** | Implemented in `tools/redesign_board.py::generate_review_board_html()` |
| **Mute-Copy First-Screen Clarity Gate** | Step 4 ("hide marketing copy") | **`GRAFT`** | Built into the review board toggle + `evaluate_first_screen_gate()` |
| Hosted gallery / GitHub OAuth / Vercel API | `api/`, `apps/gallery/` | `REJECT` | Hosted SaaS web app outside NouGenDesign's offline deterministic compiler |

## Grafted Verification Contract
- `tools/redesign_board.py` is pure Python, zero external dependencies, offline-only.
- Produces a self-contained HTML review board comparing `original` + up to 3 directions across Desktop (1440px) and Phone (390px) viewports with a live **Mute Copy** toggle.
- Verified by `tests/test_redesign_board.py` under `pytest tests -q`.
