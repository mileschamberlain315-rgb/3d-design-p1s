# `ring_studio/` STL Hygiene & Hardcoded Path Audit (Read-Only)

- **Lane:** `critic_ralph/` (read-only audit; **zero** files inside `ring_studio/` modified)
- **Target Folder:** `/Users/mileschamberlain/3d-design-p1s/ring_studio/`
- **Tooling:** `product_studio/.venv/bin/python` (`trimesh` with `process=True`, `trimesh.graph.connected_components`)
- **Audit Date:** `2026-12-29`

---

## 1. Executive Summary

- **Total STLs scanned:** `9` (in `ring_studio/` root and `ring_studio/outputs/`)
- **Watertight STLs:** **`2 / 9` (`22.2%`)** — and both are duplicates of the exact same `512.88 mm`-wide T-Rex Walking Mech assembly (exceeds Bambu Lab P1S `256 mm` bed by `>2×`!).
- **Non-watertight STLs:** **`7 / 9` (`77.8%`)** — every single sandworm ring STL has `23` to `666` disconnected components and fails `is_watertight`.
- **Hardcoded `/Users/YI/` references:** **`11` files, `315` total lines** (`4` scripts / `14` lines, `4` JSON manifests / `222` lines, `3` markdown docs / `79` lines).

---

## 2. Complete STL Hygiene Table (All 9 STLs in `ring_studio/`)

| Relative Path | Size (Bytes) | Watertight | Winding Consistent | Components | Triangles | Vertices | BBox (mm) | Vol (mm³) | Vol (cm³) | P1S Fit (≤256 mm) / Notes |
| :--- | ---: | :---: | :---: | ---: | ---: | ---: | :--- | ---: | ---: | :--- |
| `dune_sandworm_ring.stl` | 10,957,184 | **`False`** | `True` | 63 | 219,142 | 110,636 | `26.21 × 26.80 × 21.89` | 2,106.0 | 2.106 | Fits; identical to `outputs/dune_sandworm_ring.stl` & `ring_sandworm_lattice_us9.stl` |
| `dune_sandworm_ring_infilled.stl` | 9,350,384 | **`False`** | `True` | 23 | 187,006 | 93,486 | `26.21 × 26.80 × 21.89` | 3,992.0 | 3.992 | Fits; identical to `outputs/dune_sandworm_ring_infilled.stl` |
| `outputs/current_ring.stl` | 4,160,184 | **`True`** | `True` | 53 | 83,202 | 41,711 | **`512.88 × 132.95 × 224.10`** | 1,101,405.0 | 1,101.405 | **EXCEEDS P1S (`512.88 mm`)**; identical to `outputs/ring_trex_walking_mech_us9.stl` |
| `outputs/dune_sandworm_ring.stl` | 10,957,184 | **`False`** | `True` | 63 | 219,142 | 110,636 | `26.21 × 26.80 × 21.89` | 2,106.0 | 2.106 | Duplicate of root `dune_sandworm_ring.stl` |
| `outputs/dune_sandworm_ring_infilled.stl` | 9,350,384 | **`False`** | `True` | 23 | 187,006 | 93,486 | `26.21 × 26.80 × 21.89` | 3,992.0 | 3.992 | Duplicate of root `dune_sandworm_ring_infilled.stl` |
| `outputs/ring_sandworm_lattice_us11.stl` | 3,485,784 | **`False`** | `True` | **470** | 69,714 | 36,158 | `29.23 × 29.02 × 14.74` | 1,995.0 | 1.995 | Fits; high shell fragmentation (`470` comps) |
| `outputs/ring_sandworm_lattice_us4.stl` | 4,533,184 | **`False`** | `True` | **666** | 90,662 | 47,298 | `23.65 × 23.33 × 13.53` | 1,488.0 | 1.488 | Fits; severe shell fragmentation (`666` comps) |
| `outputs/ring_sandworm_lattice_us9.stl` | 10,957,184 | **`False`** | `True` | 63 | 219,142 | 110,636 | `26.21 × 26.80 × 21.89` | 2,106.0 | 2.106 | Duplicate of `dune_sandworm_ring.stl` |
| `outputs/ring_trex_walking_mech_us9.stl` | 4,160,184 | **`True`** | `True` | 53 | 83,202 | 41,711 | **`512.88 × 132.95 × 224.10`** | 1,101,405.0 | 1,101.405 | **EXCEEDS P1S (`512.88 mm`)**; duplicate of `outputs/current_ring.stl` |

### Key STL Hygiene Takeaways
1. **Zero unique watertight printable rings exist in `ring_studio/`:** The only 2 watertight STLs are copies of the `512.88 × 132.95 × 224.10 mm` T-Rex Walking Mech assembly (`current_ring.stl` and `ring_trex_walking_mech_us9.stl`), which is an assembled full-rig model, not a ring or single P1S plate.
2. **All 7 sandworm ring STLs fail watertightness (`wt=False`):** Before any slicer export or SLA/FDM test print, these need boolean repair / manifold voxel remeshing (note: `us4` has `666` disconnected components and `us11` has `470`).
3. **Heavy duplication:** `dune_sandworm_ring.stl` is stored 3 times (~`32.9 MB`), `dune_sandworm_ring_infilled.stl` twice (~`18.7 MB`), and `ring_trex_walking_mech_us9.stl` twice (~`8.3 MB`).
4. **Non-watertight volume caveat:** `trimesh.volume` values on the 7 `wt=False` STLs are signed-tetrahedron estimates only and cannot be trusted for exact mass/cost until repaired.

---

## 3. Hardcoded `/Users/YI/` Reference Inventory (`11` Files, `315` Lines)

### A. Python Scripts (`4` files, `14` lines) — **Active Portability Risk**
| File | Hits | Exact Lines & Snippets |
| :--- | ---: | :--- |
| `.agents/skills/ring-3d-creator/scripts/ring_cli.py` | 1 | `L23`: `PROJECT_ROOT = Path("/Users/YI/Desktop/projects/3d_ring_creator")` |
| `app/generators/heart_rhythm_collection.py` | 2 | `L7`: docstring path `/Users/YI/Desktop/projects/3d_ring_creator/rithem_of_my_heart/poems/`<br>`L345`: docstring path `/Users/YI/Desktop/projects/3d_ring_creator/rithem_of_my_heart/` |
| `heart_ralph_loop.py` | 6 | `L15`: docstring path `/Users/YI/Desktop/projects/3d_ring_creator`<br>`L43, L46, L49, L52`: docstring CLI examples using `/Users/YI/.conda/envs/moltworld/bin/python`<br>`L73`: **`CONDA_PYTHON = "/Users/YI/.conda/envs/moltworld/bin/python"`** |
| `loop.py` | 5 | `L32, L35, L38, L41`: docstring CLI examples using `/Users/YI/.conda/envs/moltworld/bin/python`<br>`L64`: **`CONDA_PYTHON = "/Users/YI/.conda/envs/moltworld/bin/python"`** |

> **Runtime blockers in scripts:** Only **3 executable lines** hardcode `/Users/YI/`:
> - `.agents/skills/ring-3d-creator/scripts/ring_cli.py:23` (`PROJECT_ROOT`)
> - `heart_ralph_loop.py:73` (`CONDA_PYTHON`)
> - `loop.py:64` (`CONDA_PYTHON`)
> The other 11 script hits are in docstrings/comments.

### B. JSON Manifests (`4` files, `222` lines) — **Stale Absolute Asset Paths**
| File | Hits | Pattern |
| :--- | ---: | :--- |
| `outputs/antigravity_collection/antigravity_decalog_manifest.json` | 13 | `master_showcase_png`, `part1_png`, `part2_png`, and 10× `stl_path` → `/Users/YI/Desktop/projects/3d_ring_creator/...` |
| `outputs/classical_myth_collection/classical_myth_manifest.json` | 13 | `master_showcase_png`, `part1_png`, `part2_png`, and 10× `stl_path` → `/Users/YI/Desktop/projects/3d_ring_creator/...` |
| `outputs/startrek_collection/startrek_collection_manifest.json` | 13 | `master_showcase_png`, `part1_png`, `part2_png`, and 10× `stl_path` → `/Users/YI/Desktop/projects/3d_ring_creator/...` |
| `rithem_of_my_heart/heart_rhythm_manifest.json` | 183 | `showcase_image` + per-ring `stl_path` / `audit_card_path` → `/Users/YI/Desktop/projects/3d_ring_creator/rithem_of_my_heart/...` |

### C. Markdown Documentation (`3` files, `79` lines) — **Broken Local Links / Examples**
| File | Hits | Pattern |
| :--- | ---: | :--- |
| `.agents/skills/ring-3d-creator/SKILL.md` | 15 | `/Users/YI/.conda/envs/moltworld/bin/python` & `/Users/YI/Desktop/projects/3d_ring_creator/...` |
| `README.md` | 5 | `file:///Users/YI/Desktop/projects/3d_ring_creator/...` & conda python examples |
| `RING_BIBLE.md` | 59 | `file:///Users/YI/Desktop/projects/3d_ring_creator/...` links across journal docs |

---

## 4. Recommended Follow-Up (No Changes Made Here)
1. **Replace the 3 executable `/Users/YI/` constants** (in a future dedicated hygiene PR, if desired) with `Path(__file__).resolve().parents[...]` and `sys.executable`.
2. **Convert JSON manifest paths to repo-relative paths** so `ring_studio/` works portably across macOS/Linux hosts.
3. **Repair or quarantine the 7 non-watertight sandworm ring STLs** before exposing any one-click print/export button on them.
