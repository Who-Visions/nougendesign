# NouGenMorph: `INSANE0777/Awwwards-mcp`

- **Source**: `https://github.com/INSANE0777/Awwwards-mcp` (1,200 stars, inspected 2026-12-13)
- **Target**: `Who-Visions/nougendesign` (`tools/design_dna.py`, `tests/test_design_dna.py`)
- **Rule**: Native Fleet Graft Law — decompose into atoms, reject site-specific scrapers, graft deterministic offline primitives directly into `tools/`.

## Five-Tier Atom Classification

| Atom | Source Tool(s) | Classification | Action / Target |
| :--- | :--- | :--- | :--- |
| FTS5 + BM25 local index | `search_sites`, `search_elements` | `ALREADY_OWNED` | Covered by `NouGenShards` FTS5 + `tools/nougendesign_discover.py` |
| Inner-scroller detection | `capture_live_site`, `analyze_page_structure` | `ALREADY_OWNED` | Covered by `NouGenSnap` Shadow-DOM + inner-container full-page capture |
| Honest evidence & coverage disclosure | `analyze_accessibility`, `audit_url`, `verify_flow` | `CORROBORATE` | Reinforces NouGen Scoreboard & Truth Anchor (`coverage`, `truncated`, `unknown`, never fake grades) |
| **Band-map structural diff (Dice score)** | `verify_build` | **`GRAFT`** | Implemented in `tools/design_dna.py::verify_bands()` |
| **Deterministic ordinal token extraction** | `export_design_tokens` | **`GRAFT`** | Implemented in `tools/design_dna.py::extract_ordinal_tokens()` |
| **Measured motion manifest scaffold** | `build_motion_manifest` | **`GRAFT`** | Implemented in `tools/design_dna.py::build_motion_manifest()` |
| Awwwards gallery/directory/nominee scrapers | `get_collections`, `search_directory`, `get_annual_*` | `REJECT` | External site-specific scrapers prone to parser drift; outside deterministic compiler core |
| Wholesale MCP server copy | Full repo | `REJECT` | Violates Native Fleet Graft Law |

## Grafted Verification Contract
- `tools/design_dna.py` is pure Python, zero external dependencies, offline-only (zero network calls).
- Every function returns explicit `coverage` / `truncated` / `measured` fields and never invents semantic names or passing grades when evidence is missing.
- Verified by `tests/test_design_dna.py` under `pytest tests -q`.
