# Wave 2 Ralph Mech Primitives & Master STL Audit Report

- **Date:** 2026-12-29
- **Auditor:** Wave 2 Ralph Mech Primitives & Master STL Auditor
- **Scope:**
  1. DFM + Rigid-Body Physics + Raycast Through-Bore unit test suite for all 6 mechanical CAD primitives in [`worker_ralph/cad/mech_primitives.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/mech_primitives.py) via [`product_studio/tests/test_mech_primitives.py`](file:///home/antigravity/3d-design-p1s/product_studio/tests/test_mech_primitives.py).
  2. Root-cause fixes in [`mech_primitives.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/mech_primitives.py) for every discovered DFM/physics defect, re-verified to **100% pytest pass**.
  3. Master watertight + Bambu Lab P1S (`240 mm` safe / `256 mm` hard) envelope audit across **all 58 STLs** in `/home/antigravity/3d-design-p1s/outputs/` plus **#004 Ring** (live `sandworm_ring.py` generator & legacy `ring_studio/outputs/` STLs).
  4. Möller–Trumbore raycast through-bore verification on the newly rebuilt **T-Rex v4.3** plates ([`trex_v4_09_ankles_pair.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_09_ankles_pair.stl) & [`trex_v4_10_feet_pair.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_10_feet_pair.stl)).

---

## 1. Mechanical CAD Primitives Audit & Fixes (`mech_primitives.py`)

### A. Initial Audit Findings (2 Real DFM/Physics Defects Caught)

Running [`audit_p1s_dfm`](file:///home/antigravity/3d-design-p1s/product_studio/app/dfm_engine.py#L122-L237) and [`analyze_mesh_physics`](file:///home/antigravity/3d-design-p1s/product_studio/app/physics_engine.py#L241-L416) on the initial `mech_primitives.py` caught **2 real printability/geometry defects**:

| Primitive | Initial Defect Found | Root Cause in Original `mech_primitives.py` | Fix Applied |
|---|---|---|---|
| **`make_pip_hinge_pair()`** | **FAIL (`66.7%` DFM):** `bed_flat = 92.4 mm²` (`min_part = 29.8 mm² < 50 mm²`), `oh45 = 30.4%`, `oh60 = 28.5%`, both leaves individually unstable (`margin = -6.97 mm`, `-10.99 mm`), **AND Leaf A physically penetrated knuckle `k_b` by `1.8 mm` (fused solid in slicer!)** | Both leaves were centered at `Z = barrel_radius_mm = 4.5 mm` (bottom floating at `Z = 2.5 mm` above the `Z = 0.6 mm` bed cut), `leaf_a` had no clearance cutout around `k_b`, and `bore_b` was subtracted only from `k_b` instead of `(leaf_b + k_b)`. | Dropped both leaves flush onto `bed_z = R·(1 - cos 45°) = 1.318 mm` (self-supporting `<=45°` barrel underside); added symmetric `0.35 mm` radial/axial clearance reliefs around opposing knuckles; subtracted `bore_b` from `((leaf_b - clear_ka) + k_b)`. Verified `(part_a ^ part_b).volume() == 0.0 mm³` and `(part_a + part_b).decompose() == 2` shells. |
| **`make_nozzle_safe_claw()`** | **FAIL (`66.7%` DFM, UNSTABLE):** `bed_flat = 0.2 mm²`, `oh45 = 19.36%`, `oh60 = 9.65%`, `tipping_margin = -9.81 mm` (`-64.2°`) | Claw extended horizontally along `+X` while curving downward in `-Z`, causing `_place_flat()` to balance the entire part upside-down on its `0.9 mm` radius tip. | Built claw upright along `+Z` (curving in `+X` with `<=27°` max slope) rooted on an integral flat circular mounting flange (`r = 6.2 mm`, `h = 2.0 mm`, `120.0 mm²` bed contact) with a `45°` stress-relief transition fillet. Preserves blunted `Ø 1.8 mm` collector tip (`>=1.6 mm` nozzle-safe). |

### B. Final Verified Primitive Metrics (`6 / 6 PASSED`, `1.50 s`)

Executed via `python3 -m pytest -v tests/test_mech_primitives.py`: **6 / 6 PASSED in 1.50 s** (all `100.0%` DFM score, all `ROCK SOLID` physics stability).

| Primitive | WT / WC | Shells | Voids / Float | BBox (`X × Y × Z` mm) | Bed Flat (`mm²`) | Min Part Bed (`mm²`) | OH `>45°` / `>60°` | Printed Mass (PLA) | Tipping Margin (`mm` / `°`) | Raycast / Collision Gate | Result |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|---|
| `make_involute_spur_gear(18T, m1.5, t6, d3.4)` | True / True | 1 | 0 / 0 | `29.8 × 29.6 × 6.0` | `540.8` | `540.8` | `0.0% / 0.0%` | `2.97 g` | `+14.77 mm` (`78.5°`) | Z bore `(0,0)`: **OPEN (`0` hits)**; web `(6,0)`: `2` hits | **PASS** |
| `make_double_shear_clevis()` | True / True | 1 | 0 / 0 | `28.8 × 19.6 × 17.0` | `390.1` | `390.1` | `1.85% / 0.56%` | `4.38 g` | `+9.80 mm` (`49.1°`) | Y pin bore `(5.88, 8.50)`: **OPEN (`0` hits)**; ears: `4` hits | **PASS** |
| `make_m3_heatset_boss()` | True / True | 1 | 0 / 0 | `18.0 × 18.0 × 10.0` | `235.7` | `235.7` | `0.0% / 0.0%` | `1.32 g` | `+8.96 mm` (`68.0°`) | Z M3 bore `(0,0)`: **OPEN (`0` hits)**; wall `(3.7,1.5)`: `2` hits | **PASS** |
| `make_pip_hinge_pair()` *(fixed)* | True / True | 2 | 0 / 0 | `52.5 × 22.0 × 7.7` | `1114.4` | `528.6` | `1.85% / 1.07%` | `4.80 g` | `+11.00 mm` (`77.9°`) | Overlap vol **`0.0 mm³`**; union = `2` shells; Leaf B bore **OPEN (`0` hits)** | **PASS** |
| `make_snap_ball_socket()` | True / True | 2 | 0 / 0 | `43.7 × 17.3 × 17.7` | `304.1` | `135.7` | `2.20% / 0.0%` | `3.04 g` | `+6.99 mm` (`45.6°`) | Overlap vol **`0.0 mm³`**; socket `+7.31 mm`, stud `+6.56 mm` | **PASS** |
| `make_nozzle_safe_claw()` *(fixed)* | True / True | 1 | 0 / 0 | `12.4 × 12.4 × 22.2` | `120.0` | `120.0` | `0.50% / 0.50%` | `0.79 g` | `+5.82 mm` (`46.4°`) | Upright `45°`-filleted flange, `Ø 1.8 mm` rounded tip | **PASS** |

---

## 2. Master STL Watertight & Bambu Lab P1S Envelope Audit

### A. Active Production Deliverables (30 Printable Plates + 2 Assembled Previews in `outputs/` + `#004` Ring)

| Design Line | Printable STL | WT | Shells | Voids / Float | BBox (`mm`) | `<=240` Safe | Bed Flat (`mm²`) | Min Part Bed (`mm²`) | OH `>45°` | Stable | Status |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| **#001 v1.3.1 DX8 Stand** | `001_dx8_accent_rails.stl` | True | 2 | 0 / 0 | `20.0 × 33.4 × 5.2` | True | `400.8` | `200.4` | `0.0%` | True | **PASS (100%)** |
| **#001 v1.3.1 DX8 Stand** | `001_dx8_coupon_varABC.stl` | True | 3 | 0 / 0 | `108.0 × 46.0 × 11.0` | True | `4416.0` | `1472.0` | `0.9%` | True | **PASS (100%)** |
| **#001 v1.3.1 DX8 Stand** | `001_dx8_stand_body.stl` | True | 1 | 0 / 0 | `178.0 × 148.0 × 92.0` | True | `18115.3` | `18115.3` | `2.0%` | True | **PASS (100%)** |
| **#002 v1.2 Crawler Garage** | `002_garage_coupon_varABC.stl` | True | 3 | 0 / 0 | `96.0 × 28.0 × 12.0` | True | `2014.8` | `667.4` | `1.4%` | True | **PASS (100%)** |
| **#002 v1.2 Crawler Garage** | `002_jack_stands_4x_flatpin.stl` | True | 12 | 0 / 0 | `206.0 × 94.0 × 47.0` | True | `7527.8` | `91.0` | `2.6%` | True | **PASS (100%)** |
| **#002 v1.2 Crawler Garage** | `002_recovery_boards_2x.stl` | True | 2 | 0 / 0 | `132.0 × 86.0 × 7.2` | True | `9163.0` | `4581.5` | `0.0%` | True | **PASS (100%)** |
| **#002 v1.2 Crawler Garage** | `002_scale_jerry_can_rack.stl` | True | 3 | 0 / 0 | `88.0 × 53.9 × 47.0` | True | `3029.5` | `527.6` | `2.5%` | True | **PASS (100%)** |
| **#002 v1.2 Crawler Garage** | `002_scale_tow_shackles_pair.stl` | True | 4 | 0 / 0 | `48.1 × 35.1 × 7.8` | True | `467.0` | `50.9` | `2.9%` | True | **PASS (100%)** |
| **#003 v1.2 Tech Deck** | `003_dovetail_keys_4x.stl` | True | 4 | 0 / 0 | `104.0 × 15.6 × 16.0` | True | `1024.0` | `256.0` | `0.0%` | True | **PASS (100%)** |
| **#003 v1.2 Tech Deck** | `003_kicker_ramp.stl` | True | 1 | 0 / 0 | `145.0 × 82.0 × 44.0` | True | `11295.4` | `11295.4` | `3.1%` | True | **PASS (100%)** |
| **#003 v1.2 Tech Deck** | `003_manual_box_coping.stl` | True | 1 | 0 / 0 | `165.0 × 70.0 × 34.0` | True | `10820.8` | `10820.8` | `3.6%` | True | **PASS (100%)** |
| **#003 v1.2 Tech Deck** | `003_techdeck_coupon_varABC.stl` | True | 4 | 0 / 0 | `102.0 × 57.8 × 12.0` | True | `2730.4` | `256.0` | `0.0%` | True | **PASS (100%)** |
| **#005 Heli Cradle** | `005_heli_coupon_varABC.stl` | True | 3 | 0 / 0 | `96.0 × 22.0 × 22.0` | True | `1848.0` | `616.0` | `3.4%` | True | **PASS (100%)** |
| **#005 Heli Cradle** | `005_heli_cradle_pair.stl` | True | 2 | 0 / 0 | `132.0 × 70.0 × 56.0` | True | `7392.0` | `3696.0` | `3.6%` | True | **PASS (100%)** |
| **#005 Heli Cradle** | `005_lipo_checker_dock.stl` | True | 1 | 0 / 0 | `96.0 × 56.0 × 24.0` | True | `5376.0` | `5376.0` | `0.0%` | True | **PASS (100%)** |
| **#007 v1.1 RC Hoist** | `007_hoist_boom_and_ram.stl` | True | 9 | 0 / 0 | `178.0 × 69.3 × 26.0` | True | `4780.6` | `166.1` | `7.0%` | True | **PASS (100%)** |
| **#007 v1.1 RC Hoist** | `007_hoist_coupon_varABC.stl` | True | 2 | 0 / 0 | `78.0 × 51.0 × 18.0` | True | `2541.3` | `100.0` | `0.0%` | True | **PASS (100%)** |
| **#007 v1.1 RC Hoist** | `007_hoist_frame_and_legs.stl` | True | 7 | 0 / 0 | `195.2 × 180.8 × 26.0` | True | `9662.4` | `184.9` | `0.9%` | True | **PASS (100%)** |
| *#007 v1.1 Preview* | *`007_hoist_assembled_preview.stl`* | *True* | *16* | *0 / 12* | *`173.0 × 127.1 × 222.4`* | *True* | *`51.2`* | *`0.0`* | *`16.1%`* | *True* | *SHOWCASE* |
| **T-Rex v4.3 Plate 00** | `trex_v4_00_coupon_varABC.stl` | True | 1 | 0 / 0 | `96.0 × 36.0 × 18.0` | True | `3456.0` | `3456.0` | `0.8%` | True | **PASS (100%)** |
| **T-Rex v4.3 Plate 01** | `trex_v4_01_skull_upper.stl` | True | 1 | 0 / 0 | `115.2 × 68.8 × 46.9` | True | `1465.1` | `1465.1` | `14.6%` | True | **WT+ENV PASS** (`OH>12%`) |
| **T-Rex v4.3 Plate 02** | `trex_v4_02_jaw_lower.stl` | True | 1 | 0 / 0 | `98.4 × 67.4 × 25.0` | True | `287.9` | `287.9` | `20.9%` | True | **WT+ENV PASS** (`OH>12%`) |
| **T-Rex v4.3 Plate 03** | `trex_v4_03_neck_pack.stl` | True | 3 | 0 / 0 | `106.0 × 66.0 × 62.6` | True | `648.0` | `216.0` | `13.6%` | True | **WT+ENV PASS** (`OH>12%`) |
| **T-Rex v4.3 Plate 04** | `trex_v4_04_chassis_core.stl` | True | 1 | 0 / 0 | `172.0 × 80.0 × 94.0` | True | `4032.0` | `4032.0` | `16.8%` | True | **WT+ENV PASS** (`OH>12%`) |
| **T-Rex v4.3 Plate 05** | `trex_v4_05_torso_ribs_L_R.stl` | True | 2 | 0 / 0 | `136.1 × 190.0 × 63.9` | True | `1165.3` | `121.3` | `18.7%` | True | **WT+ENV PASS** (`OH>12%`) |
| **T-Rex v4.3 Plate 06** | `trex_v4_06_forearms_pair.stl` | True | 2 | 0 / 0 | `88.4 × 26.7 × 13.3` | True | `146.6` | `73.3` | `14.7%` | True | **WT+ENV PASS** (`OH>12%`) |
| **T-Rex v4.3 Plate 07** | `trex_v4_07_thighs_pair.stl` | True | 2 | 0 / 0 | `144.2 × 85.5 × 38.9` | True | `2799.5` | `1399.8` | `14.1%` | True | **WT+ENV PASS** (`OH>12%`) |
| **T-Rex v4.3 Plate 08** | `trex_v4_08_shins_linkages.stl` | True | 4 | 0 / 0 | `194.0 × 83.7 × 23.8` | True | `1904.3` | `144.8` | `14.9%` | True | **WT+ENV PASS** (`OH>12%`) |
| **T-Rex v4.3 Plate 09** | `trex_v4_09_ankles_pair.stl` | True | 2 | 0 / 0 | `64.8 × 48.0 × 26.9` | True | `111.1` | `55.5` | `17.2%` | True | **WT+ENV PASS** (`OH>12%`) |
| **T-Rex v4.3 Plate 10** | `trex_v4_10_feet_pair.stl` | True | 2 | 0 / 0 | `192.7 × 51.0 × 27.1` | True | `5557.0` | `2778.5` | `1.5%` | True | **PASS (100%)** |
| **T-Rex v4.3 Plate 11** | `trex_v4_11_tail_segments.stl` | True | 10 | 0 / 0 | `187.3 × 123.1 × 41.7` | True | `5156.9` | `170.5` | `7.8%` | True | **PASS (100%)** |
| *T-Rex v4.3 Showcase* | *`trex_v4_assembled_walker.stl`* | *True* | *30* | *0 / 29* | *`521.4 × 118.0 × 220.1`* | *False* | *`2778.5`* | *`0.0`* | *`17.0%`* | *True* | *SHOWCASE* |
| **#004 Ring (Live Gen)** | `sandworm_ring.py` (US 9 in-mem) | True | 1 | 0 / 0 | `26.2 × 26.8 × 21.9` | True | `13.5` | `13.5` | `13.0%` | False | **WT+ENV PASS** *(curved band, brim/cast)* |

**Active Fleet Summary (`outputs/` Production Set):**
- **30 / 30 active printable STLs** (`#001`, `#002`, `#003`, `#005`, `#007`, and all **12 T-Rex v4.3 plates**) are **100% watertight (`wt=True, wc=True`)**, have **0 sealed negative voids**, **0 floating shells**, fit inside the **Bambu Lab P1S safe envelope (`<=240 mm`, max `206.0 mm`)**, satisfy **`bed_flat >= 100 mm²` & `min_part >= 50 mm²`**, and are **100% rigid-body stable (`is_stable=True`)**.
- **21 / 30** score **100.0% DFM** (support-free); the remaining **9 / 30** are T-Rex v4.3 organic/cylindrical plates (`01`–`09`) scoring **83.3% DFM** solely because `oh45_pct` is `13.6%–20.9%` vs. the strict `12.0%` auto-support warning threshold (tree support / normal bridging recommended on skull, jaw, and chassis cutouts).

### B. Legacy Archive & `#004` Legacy Ring STLs Audited (`26` Archive STLs + `7` `ring_studio/outputs/` STLs)

- **`outputs/trex_plates/` (v1, 7 plates):** `7/7` watertight, `0` voids/floating; `trex_02_neck_rib_pack.stl` exceeds the `240 mm` safe margin (`243.9 × 210.0 × 10.2 mm`, fits `256 mm` hard); `trex_04_jaw_lower.stl` (`bed=0.0 mm²`) and `trex_07_skull_upper.stl` (`bed=27.2 mm²`) were superseded by v4.3 flat-land orientations.
- **`outputs/trex_v2_full_plates/` (v2, 7 plates):** `7/7` watertight, `7/7 <= 240 mm`; `trex_v2_01_skull_jaw.stl` has `1` floating shell and `bed=20.6 mm²` (superseded by v4.3).
- **`outputs/trex_v3_organic/` & `outputs/trex_v3_2_organic/` (v3/v3.2, 10 printable + 2 showcases):** Legacy organic sculpts prior to v4.3 manifold consolidation — `trex_v3_truss_stand.stl` and both assembled showcases are non-watertight (`wt=False`), and skull/jaw/rib samples contain `3–21` unmerged floating tooth/rib shells (`0–34 mm²` bed contact). All resolved in v4.3.
- **`ring_studio/outputs/` (#004 Legacy Exports, 7 STLs):** Legacy pre-manifold exports (`dune_sandworm_ring*.stl`, `ring_sandworm_lattice_us4/9/11.stl`) are **non-watertight (`wt=False`)** with `23–666` fragmented shells; `ring_studio/outputs/current_ring*.stl` currently hold an overwritten T-Rex showcase mesh (`512.9 mm`, `53` shells). The active `product_studio/app/generators/sandworm_ring.py` generator produces a clean **1-shell watertight 2-manifold (`wt=True, voids=0`)**.

---

## 3. Raycast Through-Bore Verification on Modified T-Rex v4.3 Plates

Verified directly against on-disk STLs (`0.0000 mm` bounding-box delta vs. [`build_trex_v4_walker.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) v4.3) using pure-NumPy Möller–Trumbore [`raycast_through_bore()`](file:///home/antigravity/3d-design-p1s/product_studio/app/dfm_engine.py#L38-L73):

| Plate STL | Bore Feature | Ray Axis | Plate Coordinates (`mm`) | Centerline Hits | Open Through-Bore | Off-Axis Solid Sanity Ray (`+3.5/+4.0 mm`) | Result |
|---|---|---|---:|---:|---:|---:|---|
| `trex_v4_09_ankles_pair.stl` | Left Upper Ankle Pivot (Ø 3.5 mm) | `+Z` | `XY = (-18.42, +16.10)` | `0` | **True** | `2` hits (top/bottom boss) | **PASS** |
| `trex_v4_09_ankles_pair.stl` | Left Lower Foot Pivot (Ø 3.5 mm) | `+Z` | `XY = (-14.42, -15.90)` | `0` | **True** | `2` hits (top/bottom boss) | **PASS** |
| `trex_v4_09_ankles_pair.stl` | Left Rear Linkage Bore (Ø 3.5 mm) | `+Z` | `XY = (-28.42, +14.10)` | `0` | **True** | `2` hits (top/bottom lug) | **PASS** |
| `trex_v4_09_ankles_pair.stl` | Right Upper Ankle Pivot (Ø 3.5 mm) | `+Z` | `XY = (+19.00, -16.10)` | `0` | **True** | `2` hits (top/bottom boss) | **PASS** |
| `trex_v4_09_ankles_pair.stl` | Right Lower Foot Pivot (Ø 3.5 mm) | `+Z` | `XY = (+23.00, +15.90)` | `0` | **True** | `2` hits (top/bottom boss) | **PASS** |
| `trex_v4_09_ankles_pair.stl` | Right Rear Linkage Bore (Ø 3.5 mm) | `+Z` | `XY = (+9.00, -14.10)` | `0` | **True** | `2` hits (top/bottom lug) | **PASS** |
| `trex_v4_10_feet_pair.stl` | Left Foot Ankle Clevis (Ø 3.5 mm) | `+Y` | `XZ = (-58.81, +19.00)` | `0` | **True** | `4` hits (`2` ears × `2` faces) | **PASS** |
| `trex_v4_10_feet_pair.stl` | Right Foot Ankle Clevis (Ø 3.5 mm) | `+Y` | `XZ = (+42.51, +19.00)` | `0` | **True** | `4` hits (`2` ears × `2` faces) | **PASS** |

**Result:** **8 / 8 M3.5 joint through-bores** across the modified T-Rex v4.3 ankle and foot plates are 100% unobstructed (`0` centerline hits) with verified solid ear/boss walls surrounding every bore.
