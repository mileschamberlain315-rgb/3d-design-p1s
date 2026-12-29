# `ring_studio` End-to-End Linux Verification (`#004` Ring Sizing/Exports + `trex_walking_mech` Live Edit)

- **Topic / Question:** Verify `/home/antigravity/3d-design-p1s/ring_studio/` end-to-end on Linux (`Python 3.12.16`, `trimesh 5.2.6`, `manifold3d 4.0.0`) for **(1)** `#004 Parametric Sculpted Ring` at **US Women's Size 4** (`14.86 mm` benchmark ID) and **US Men's Size 11** (`20.68 mm` benchmark ID) via `generate_ring_from_image` + `get_ring_size_info` + `export_all_formats` into `/tmp/ring_verify_test/` (actual `.stl` inner bore ID, watertightness, and validity of `.stl`/`.3mf`/`.obj`/`.stp`/`.glb`), and **(2)** `trex_walking_mech` live-edit mode (`skull_width_ratio=0.66`, `jaw_open_deg=35.0`, `rib_count=10`).
- **Verdict:** NEW
- **Novelty Score (0–5):** 4 *(Live Linux execution caught a **P0 total crash blocker** on `manifold3d 4.0.0` affecting 68 ring-generator callsites, exposed a **`-0.11 mm` US 11 sizing formula drift** vs standard `20.68 mm` mandrel spec, pinpointed a **`float32` export micro-sliver** making `us_men_11.stl` non-watertight on reload, and confirmed `trex_walking_mech` live-edit works unmodified on Linux.)*
- **Decision Impact:**
  1. **[P0 BLOCKER — Patch `ring_studio` for `manifold3d 4.0.0`]:** Unmodified `#004` ring generation **crashes immediately on Linux** with `TypeError: cylinder(): incompatible function arguments` at `ring_studio/app/generators/sandworm_ring.py:1167` because `requirements.txt` uses unpinned `manifold3d>=2.5.0` (installing `4.0.0`), where `circular_segments=` was renamed to `quality=` across `Manifold.cylinder`, `Manifold.sphere`, and `Manifold.revolve` (**68 callsites** in `app/generators/*.py`). **Action:** Replace `circular_segments=` with a small compatibility helper (passing `quality=` on `>=4.0` or `circular_segments=` on `<4.0`) or pin `manifold3d>=2.5.0,<4.0.0`.
  2. **[P1 — Calibrate US Men's Ring Sizing (`app/sizing.py`)]:** `app/sizing.py` uses `d = round(11.63 + size * 0.8128, 2)`. At **US 4**, it produces **`14.88 mm`** (`+0.02 mm` vs `14.86 mm` — acceptable), and exported STL bore matches `14.8800 mm` (`0.0000 mm` error). At **US 11**, it produces **`20.57 mm`** (`-0.11 mm` tight vs `20.68 mm` GIA/jeweler mandrel standard, `~0.14` US sizes small). **Action:** Switch `app/sizing.py` to an explicit standard US mandrel lookup table (anchoring US 4 = `14.86 mm`, US 11 = `20.68 mm`).
  3. **[P1 — Strip Degenerate `float32` Slivers Before Export (`app/exporters.py`)]:** After testing with an in-memory `circular_segments -> quality` shim, **US 4** exported 100% watertight (`1` component, `0` non-manifold edges, DFM `100/100`), whereas **US 11** was watertight in-memory (`1` comp, `0` NM edges) but reloaded as **`is_watertight=False`** (`2` components, **`2` non-manifold edges**, DFM `60/100`) due to a single `0.00000 mm³` 2-face micro-sliver (`0.015 × 0.007 × 0.036 mm`). **Action:** Filter degenerate/zero-volume slivers (e.g., `mesh.update_faces(mesh.nondegenerate_faces())` + drop `<0.01 mm³` detached shells) inside `export_all_formats` before serialization.
  4. **[VERIFIED PASS — `trex_walking_mech` Live Edit Mode]:** Runs cleanly **unmodified** on Linux (`manifold3d 4.0.0`) in `3.07 s` (baseline `2.93 s`), returning a **100% watertight** (`53/53` watertight sub-solids, `0` non-manifold edges) modified mesh with verified skull widening (`68.75 → 71.16 mm`), jaw opening (`23.8° → 35.0°`, lower-jaw verts `<155 mm` `2,563 → 4,313`), rib-count expansion (`9 → 10`, torso verts `2,912 → 3,087`), and `+19.80 cm³` volume gain. All 5 exported formats (`.stl`, `.3mf`, `.obj`, `.stp`, `.glb`) are non-empty and valid.

---

## 1. Environment & Test Protocol (`[VERIFIED SOURCE]` — Live Execution on Linux)

- **Host Runtime:** Linux x86_64, `Python 3.12.16`, `manifold3d 4.0.0`, `trimesh 5.2.6`, `numpy 2.6.0`, `scipy 1.18.1`.
- **Test Artifacts Directory:** `/tmp/ring_verify_test/` (`ring_studio/outputs/` and all repo source files left 100% untouched).
- **Two-Stage Ring Protocol:**
  1. **Stage 1 (Unmodified):** Called `generate_ring_from_image(None, {"us_size": 4.0})` and `generate_ring_from_image(None, {"generator_mode": "trex_walking_mech", ...})` directly against untouched `ring_studio` code.
  2. **Stage 2 (In-Memory Compatibility Shim, Test Harness Only):** Mapped `circular_segments` → `quality` in `/tmp/ring_verify_test/run_verify_full.py` without editing any repo file so downstream US 4 / US 11 geometry, inner bore diameter, watertightness, and all 5 export formats could be measured end-to-end.

---

## 2. Finding 1: `manifold3d 4.0.0` Breaking API Crash (Unmodified `#004` Fails)

Running unmodified `generate_ring_from_image(None, {"us_size": 4.0})` immediately fails on Linux:

```text
File "ring_studio/app/generators/sandworm_ring.py", line 1167, in generate_sandworm_lattice_ring
    bore_cutter = m3d.Manifold.cylinder(
TypeError: cylinder(): incompatible function arguments. The following argument types are supported:
    1. cylinder(height: float, radius_low: float, radius_high: float = -1.0,
                quality: manifold3d.CircularQuality | int | None = None, center: bool = False) -> manifold3d.Manifold
Invoked with types: kwargs = { height: float, radius_low: float, radius_high: float, circular_segments: int, center: bool }
```

### Affected Callsites Audit (`rg -c "circular_segments"`)

| File | `circular_segments=` Callsites | Status on `manifold3d 4.0.0` |
| :--- | ---: | :--- |
| `ring_studio/app/generators/sandworm_ring.py` | 5 | **CRASH** (`cylinder` L1171, `sphere` L1021/1033/1046/1059) |
| `ring_studio/app/generators/image_to_ring.py` | 1 | **CRASH** (`cylinder` L231 in sketch-relief modes) |
| `ring_studio/app/generators/antigravity_collection.py` | 16 | **CRASH** |
| `ring_studio/app/generators/heart_rhythm_collection.py` | 12 | **CRASH** |
| `ring_studio/app/generators/startrek_collection.py` | 16 | **CRASH** |
| `ring_studio/app/generators/classical_myth_collection.py` | 18 | **CRASH** |
| `worker_ralph/cad/build_trex_v4_walker.py` | **0** | **PASS** (runs unmodified) |
| **Total `app/generators/`** | **68** | Needs compatibility shim or `manifold3d<4.0.0` pin |

*(Note: `manifold3d 4.0.0` renamed `circular_segments` → `quality` on `Manifold.cylinder`, `Manifold.sphere`, and `Manifold.revolve`.)*

---

## 3. Finding 2 & 3: `#004 Parametric Sculpted Ring` — US Women's 4 & US Men's 11 (Via Test-Only Shim)

### 3.1 Inner Bore Calibration & Mesh Quality (`trimesh` Audit on Reloaded `.stl`)

| Metric | US Women's Size 4 (`ring_us_women_4.stl`) | US Men's Size 11 (`ring_us_men_11.stl`) |
| :--- | :---: | :---: |
| `get_ring_size_info()` ID (`11.63 + s×0.8128`) | `14.88 mm` (`r = 7.440 mm`, circ `46.75 mm`) | `20.57 mm` (`r = 10.285 mm`, circ `64.62 mm`) |
| Standard Benchmark ID (GIA / Mandrel) | `14.86 mm` | `20.68 mm` |
| **Measured STL Bore ID at `Z = 0` (`min / med / max`)** | **`14.8800 / 14.8800 / 14.8800 mm`** | **`20.5700 / 20.5700 / 20.5700 mm`** |
| Radial Out-of-Roundness at `Z = 0` (`241` loop pts) | **`0.0000 mm`** | **`0.0000 mm`** |
| Delta vs `sizing.py` API | **`0.0000 mm`** | **`0.0000 mm`** |
| **Delta vs Standard Benchmark (`14.86` / `20.68 mm`)** | **`+0.02 mm`** (Pass) | **`-0.11 mm`** (**Tight — ~0.14 US sizes small**) |
| Comfort-Fit Court Profile (`Z = ±1 / ±2 mm` median ID) | `14.905 / 14.981 mm` | `20.593 / 20.655 mm` |
| Generation / Export Time (Linux) | `3.39 s` / `2.76 s` | `2.60 s` / `2.89 s` |
| Triangles / Vertices | `196,758` / `98,213` | `197,902` / `98,784` |
| Bounding Box (`X × Y × Z mm`) | `22.72 × 22.42 × 20.67` | `27.65 × 28.55 × 22.38` |
| Volume / Surface Area | `1,678.72 mm³` / `3,975.16 mm²` | `2,277.92 mm³` / `5,334.05 mm²` |
| In-Memory Watertight (Pre-Export) | **Yes** (`1` comp, `0` NM, `0` bnd) | **Yes** (`1` comp, `0` NM, `0` bnd) |
| **Reloaded `.stl` Watertight / Comps / NM Edges** | **PASS (`True` / `1` / `0`)** | **FAIL (`False` / `2` / `2`)* ** |
| Dropship DFM Score (925 Silver) | **`100 / 100`** (`17.39 g`, `~$83.79`) | **`60 / 100`** (`23.60 g`, `~$106.56`) |

*\*Root cause of US 11 reload failure:* `comp[0]` has `197,900` faces (`2,277.924 mm³`, `wt=True`); `comp[1]` is a **`2`-face, `3`-vertex, `0.00000 mm³` zero-volume sliver** at `(3.702, 9.620, -2.159)` (`0.015 × 0.007 × 0.036 mm`) sharing `2` non-manifold edges (`0.0216 mm` and `0.0179 mm`) created when `float32` serialization + vertex merging collapses a micro-sliver from the boolean step.

### 3.2 Multi-Format Export Verification (`/tmp/ring_verify_test/us_women_4/` & `us_men_11/`)

| Format | US 4 Size | US 4 Validation | US 11 Size | US 11 Validation |
| :--- | ---: | :--- | ---: | :--- |
| `.stl` | `9,837,984 B` | **VALID** (`196,758` tris, `wt=True`) | `9,895,184 B` | Non-empty, `197,902` tris, **`wt=False` (2-face sliver)** |
| `.3mf` | `3,748,681 B` | **VALID** (ZIP, `unit="millimeter"`, `196,758` tris, `wt=True`) | `3,764,281 B` | Valid ZIP + `unit="millimeter"`, `197,902` tris (`wt=False` sliver) |
| `.obj` | `6,592,064 B` | **VALID** (`196,758` tris, `wt=True`) | `6,678,794 B` | Valid OBJ, `197,902` tris (`wt=False` sliver) |
| `.stp` | `1,491,782 B` | **VALID** ISO-10303-21 AP214 (`MM`, `MANIFOLD_SOLID_BREP`, `5,653` faces*) | `1,216,988 B` | **VALID** ISO-10303-21 AP214 (`MM`, `MANIFOLD_SOLID_BREP`, `4,515` faces*) |
| `.glb` | `4,719,288 B` | **VALID** binary `glTF v2` (`len` exact, `196,758` tris) | `4,746,748 B` | **VALID** binary `glTF v2` (`len` exact, `197,902` tris) |

*\*Note on `.stp`:* `export_step_iso10303()` intentionally applies 3D grid vertex clustering whenever `faces > 6,000` (`exporters.py:28–50`), yielding lightweight faceted B-Rep STEP files (`4,515–5,653` `ADVANCED_FACE`s) rather than full `~197k`-triangle meshes.

---

## 4. Finding 4: `trex_walking_mech` Live Edit Mode Inside `ring_studio` (Unmodified PASS)

Tested directly on unmodified `ring_studio` (`generate_ring_from_image(None, ...)`):
- **Baseline:** `{"generator_mode": "trex_walking_mech"}` → effective `skull_width_ratio=0.63`, `jaw_open_deg=23.8` *(derived from default `crown_height_mm=5.95 × 4.0` at `image_to_ring.py:495`)*, `rib_count=9`, `tail_segments=10`, `scale=1.0`.
- **Edited:** `{"generator_mode": "trex_walking_mech", "skull_width_ratio": 0.66, "jaw_open_deg": 35.0, "rib_count": 10}`.

### 4.1 Whole-Mesh & Regional Geometry Comparison

| Metric | Baseline (`0.63 / 23.8° / 9 ribs`) | Edited (`0.66 / 35.0° / 10 ribs`) | Delta (`Edited − Base`) |
| :--- | :---: | :---: | :---: |
| Generation Time | `2.925 s` | `3.072 s` | `+0.147 s` |
| Triangles / Vertices | `83,202` / `41,503` | `82,838` / `41,329` | **`-364` tris / `-174` verts** |
| Watertight / Comps / NM Edges | **`True` / `53/53` / `0`** | **`True` / `53/53` / `0`** | **0 defects** |
| Overall BBox (`X × Y × Z mm`)* | `512.88 × 132.95 × 224.10` | `512.88 × 132.95 × 224.10` | `-0.001 / 0.0 / -0.001 mm` |
| Volume (`mm³` / `cm³`) | `1,101,405.2` (`1,101.41 cm³`) | `1,121,205.4` (`1,121.21 cm³`) | **`+19,800.2 mm³` (`+1.80%`)** |
| Surface Area (`mm²`) | `359,893.9` | `367,283.9` | **`+7,390.0 mm²` (`+2.05%`)** |
| **Skull Width (`X>130, Z>140` Y-ext)** | **`68.75 mm`** (`±34.37`) | **`71.16 mm`** (`±35.58`) | **`+2.41 mm` (`+3.51%`)** |
| **Lower Jaw (`X>130, Z<155`)** | `2,563` verts, X-ext `111.32 mm` | `4,313` verts, X-ext `103.00 mm` | **`+1,750` verts**, **`-8.32 mm` X** (jaw swung down) |
| **Torso Ribs (`-40<X<80, Z>105`)** | `2,912` verts | `3,087` verts | **`+175` verts** (`+1` rib/side) |

*\*Overall bbox stays anchored at `512.88 × 132.95 × 224.10 mm` because full-body X is snout-to-tail-tip, Y is foot/hip stance width (`132.95 mm > 71.16 mm` skull), and Z is ground-to-dorsal-crest; regional slice bounds confirm all 3 edited parameters actively reshaped the mesh.*

### 4.2 Edited T-Rex Multi-Format Exports (`/tmp/ring_verify_test/trex_edit/`)

All 5 formats exported in `1.101 s` and passed validation:
- `trex_v4_edited.stl`: `4,141,984 B` (`82,838` tris, **`watertight=True`**)
- `trex_v4_edited.3mf`: `1,579,970 B` (valid ZIP, `unit="millimeter"`, `82,838` tris, **`watertight=True`**)
- `trex_v4_edited.obj`: `2,873,338 B` (`82,838` tris, **`watertight=True`**)
- `trex_v4_edited.stp`: `311,133 B` (valid ISO-10303-21 AP214, `MM`, `MANIFOLD_SOLID_BREP`, `1,051` clustered faces)
- `trex_v4_edited.glb`: `1,986,960 B` (valid `glTF v2`, `82,838` tris)

---

## 5. Recommended Next Patch Order (`[INFERENCE]` from Verified Runs)

1. **P0:** Update the `68` `circular_segments=` callsites in `ring_studio/app/generators/*.py` (or add a tiny `_m3d_cylinder` / `_m3d_sphere` wrapper checking `manifold3d` version) and pin `manifold3d` cleanly in `requirements.txt`.
2. **P1:** In `ring_studio/app/exporters.py`, strip zero-volume / degenerate faces before writing `.stl`/`.3mf`/`.obj` so large-size rings like US Men's 11 never fail watertight checks on `float32` reload.
3. **P1:** Replace the linear `0.8128 mm/size` formula in `ring_studio/app/sizing.py` with the standard US mandrel lookup table (fixing the `-0.11 mm` undersize drift at US 11).
