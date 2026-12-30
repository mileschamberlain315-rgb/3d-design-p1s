# T-Rex `v7.2` Bench-Ready CAD Report (`trex_v7_2_bench_ready`)

- **Lane:** Producer (`worker_ralph/`) → Findings (`ralph_part3_self_improving/findings/`)
- **New Script:** [build_trex_v7_2_bench_ready.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_2_bench_ready.py) (exports `assemble_v7_2_walker` & `DEFAULT_V7_2_PARAMS`)
- **Audited `v7.1` Baseline (Untouched):** [build_trex_v7_1_fixed.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_1_fixed.py)
- **Source Audits:** [trex_v7_brutal_mech_critic.md](file:///Users/mileschamberlain/3d-design-p1s/ralph_part3_self_improving/findings/trex_v7_brutal_mech_critic.md), [trex_v7_1_fixed_report.md](file:///Users/mileschamberlain/3d-design-p1s/ralph_part3_self_improving/findings/trex_v7_1_fixed_report.md)
- **Output Directory:** [outputs/trex_v7_2_bench_ready/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v7_2_bench_ready) (`15` printable STLs + `trex_v7_2_assembled_walker.stl` + `metrics.json`)
- **Tooling:** `product_studio/.venv/bin/python` (`trimesh` + `manifold3d`, `app/dfm_engine.py`, `app/physics_engine.py`)
- **Release Status:** **`DRAFT / BENCH-READY CAD FOR CRITIC RE-AUDIT`** (NOT `SHIP` — no physical print logged in `TRACKER.md`).

---

## 1. Summary of All 3 `v7.2` Fixes (`v7.1` → `v7.2`)

| # | Remaining Blocker from `v7.1` | Exact `v7.2` Engineering Fix | Verified Result |
| :-: | :--- | :--- | :--- |
| **1** | **`NEEDS_OUTBOARD_GEARBOX_CHEEK_PLATE`** (cantilevered `2:1` gear stage at `Y = ±84.0 mm` with asymmetric pinion hub sticking outboard on L) | Added mirrored **`5.0 mm`-thick outboard gearbox cheek plates** ([trex_v7_2_14_gearbox_cheeks.stl](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v7_2_bench_ready/trex_v7_2_14_gearbox_cheeks.stl), **NEW 15th plate**) at `|Y| = [89.0, 94.0] mm` (`2.0 mm` clear outside the `|Y| = 87.0 mm` gear face). Oriented `12T` pinion `4.0 mm` hub boss symmetrically **inboard** (`|Y| = [77.0, 81.0]`) on both L & R. Added **`Ø8.2 mm` hip axle bore** + inboard **`Ø22.25 × 3.2 mm` `608ZZ` seat pocket** (`1.8 mm` solid outboard retaining lip) at `(-12.0, -6.0)`, **`Ø6.2 mm` pinion shaft support bore** at `(-39.0, -6.0)` (`27.0 mm` exact CD), and **2× rear mounting standoff bridges** tied by a vertical web pylon at **`X = -71.5 mm, Z = +6.0 / -18.0 mm`** (`|Y| = [34.4, 94.0]`, well aft of `rod_l` `[-33.0, +42.0]`, `pinion` `[-49.4, -28.6]`, `rib_0` `-63.5`, and `ds3218` bay `-69.5`) with coaxial **`M3` (`Ø3.4 mm`) through-bores** bolting straight into `chassis_core`'s reinforced rear flange (`X = [-80, -64]`). | **`0` hits / `0.0000 mm³`** across all `39` shells × `7` gait phases + `10/10` L/R gear mesh angles; **`25/25` bores raycast `OPEN`**; plate prints flat at **`0.00%` `oh > 45°`**, **`1,875.5 mm²`** bed per cheek. **`bench_ready_with_steel_shafts = True`** (`BENCH_READY_WITH_STEEL_SHAFTS`). |
| **2** | **`neck_pack` low bed contact (`102.1 mm²` min collar)** | Integrated a flat ventral mounting pad / wider base chord (`11.4 mm` X-width matching ring, `26.0 → 24.0 mm` Y-span, flat bottom at `Z = -rz + 1.8 mm`) on `neck_0..2` and printed upright (`0°`), preserving `Ø10.6 mm` Dupont wire bore and `Ø3.6 mm` Bowden-sheath clip guide. | Per-collar bed jumped **`102.1 → 273.6 mm²` min** (`neck_0 = 296.4`, `neck_1 = 285.0`, `neck_2 = 273.6 mm²`, all `>= 180 mm²` target); `oh45` dropped **`15.72% → 14.61%`**; all `6/6` neck bores `OPEN`; `0.0000 mm³` collision. |
| **3** | **`forearms_pair` low bed contact (`73.3 mm²` per arm)** | Enlarged shoulder boss (`r = 5.0 → 6.2 mm`) and added a flush shoulder-to-elbow mounting pad trimmed clean on the bed-facing plane (`Y_local = side * 3.25 mm`). | Per-arm bed jumped **`73.3 → 258.6 mm²`** (`>= 110 mm²` target); `oh45` slashed **`14.68% → 5.28%`**; `0.0000 mm³` collision. |

---

## 2. Verification Results

### A. Negative-Cutter, Positive Assembly & Gear-Mesh `manifold3d` Audits
- **Negative cutters inside `chassis_core` (`9` named cavities, `36` pairs):** **`0` hits, `0.0000 mm³` overlap.**
- **Positive assembled rig (`39` shells × `7` gait phases `0.00, 0.15, 0.35, 0.55, 0.70, 0.75, 0.90`):** **`0` hits, `0.0000 mm³` overlap**, **`0` non-watertight shells** at every phase.
- **Spur-gear mesh sweep (`12T` vs `24T`, `m = 1.5 mm`, `CD = 27.0 mm`, `10` angles × `L & R` = `20` checks):** **`0` hits, `0.0000 mm³` overlap.**

### B. Through-Bore Raycast Verification (`dfm_engine.raycast_through_bore`, Möller–Trumbore)
All **`25 / 25`** checked bores (center + `4` off-axis perimeter rays each) raycast **`OPEN`**:
- `gearbox_cheek_l` & `gearbox_cheek_r`: hip `Ø8.2 mm` (`r = 3.9 mm`), `608ZZ` counterbore `Ø22.25 mm` (`r = 10.5 mm`), pinion `Ø6.2 mm` (`r = 2.9 mm`), `M3_hi` & `M3_lo` `Ø3.4 mm` (`r = 1.4 mm`) — **`10 / 10 OPEN`**.
- `chassis_core`: hip `Ø8.2 mm`, pinion `Ø6.4 mm`, `4×` coaxial rear cheek-mount `M3` `Ø3.4 mm` bores (`L/R × hi/lo`) — **`6 / 6 OPEN`**.
- `thigh_l` (`Ø8.2 mm`), `bull_gear` (`Ø8.2 mm`), `pinion_gear` (`Ø6.2 mm`) — **`3 / 3 OPEN`**.
- `neck_0..2`: `Ø10.6 mm` Dupont wire bore (`r = 4.8 mm`) & `Ø3.6 mm` Bowden-sheath bore (`r = 1.3 mm`) — **`6 / 6 OPEN`**.

### C. `dfm_engine.py` Audit — All `15 / 15` Reloaded STLs (PLA, 3 Walls, 15% Infill)

| Plate File | Shells | Total Bed (`mm²`) | Min Comp Bed (`mm²`) | `oh > 45°` (%) | WT | `<= 240 mm` | Float / Voids | `dfm_engine` (`g`) |
| :--- | :---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: |
| `trex_v7_2_00_coupon_varABC.stl` | `1/1` | `3,456.0` | `3,456.0` | `0.76%` | `True` | `True` | `0 / 0` | `17.3` |
| `trex_v7_2_01_skull_upper.stl` | `1/1` | `1,684.3` | `1,684.3` | `13.13%` | `True` | `True` | `0 / 0` | `48.7` |
| `trex_v7_2_02_jaw_lower.stl` | `1/1` | `216.6` | `216.6` | `20.81%` | `True` | `True` | `0 / 0` | `18.7` |
| `trex_v7_2_03_neck_pack.stl` | `3/3` | `855.0` | **`273.6`** | `14.61%` | `True` | `True` | `0 / 0` | `42.9` |
| `trex_v7_2_04_chassis_core.stl` | `1/1` | `1,728.5` | `1,728.5` | `14.88%` | `True` | `True` | `0 / 0` | `229.8` |
| `trex_v7_2_05_torso_ribs_L_R.stl` | `2/2` | `1,325.2` | `329.8` | `14.91%` | `True` | `True` | `0 / 0` | `83.3` |
| `trex_v7_2_06_forearms_pair.stl` | `2/2` | `517.3` | **`258.6`** | `5.28%` | `True` | `True` | `0 / 0` | `4.3` |
| `trex_v7_2_07_thighs_pair.stl` | `2/2` | `2,721.2` | `1,360.6` | `14.05%` | `True` | `True` | `0 / 0` | `58.2` |
| `trex_v7_2_08_shins_linkages.stl` | `4/4` | `1,836.3` | `110.8` | `16.46%` | `True` | `True` | `0 / 0` | `29.8` |
| `trex_v7_2_09_ankles_pair.stl` | `2/2` | `520.6` | `260.3` | `8.23%` | `True` | `True` | `0 / 0` | `9.7` |
| `trex_v7_2_10_feet_pair.stl` | `4/4` | `5,804.1` | `821.0` | `2.60%` | `True` | `True` | `0 / 0` | `40.9` |
| `trex_v7_2_11_tail_segments.stl` | `10/10` | `3,127.8` | `176.7` | `5.83%` | `True` | `True` | `0 / 0` | `91.5` |
| `trex_v7_2_12_belly_tray.stl` | `1/1` | `6,339.3` | `6,339.3` | `0.67%` | `True` | `True` | `0 / 0` | `37.3` |
| `trex_v7_2_13_hip_gears.stl` | `4/4` | `2,201.9` | `204.2` | `0.00%` | `True` | `True` | `0 / 0` | `13.4` |
| `trex_v7_2_14_gearbox_cheeks.stl` | `2/2` | `3,751.1` | **`1,875.5`** | **`0.00%`** | `True` | `True` | `0 / 0` | `30.6` |

- **Total Printed Mass (`metrics.json` synced 1:1 from `dfm_engine.py`):** **`756.43 g`** (`est_grams == dfm_printed_grams`, **`0.0 g` drift**).
- **Gate Summary:** `15/15` watertight, `15/15 <= 240 mm`, `15/15` exact shells, `15/15` min component bed `>= 110 mm²`, `0` floating components, `0` sealed negative voids.
- **Assembled Showcase (`trex_v7_2_assembled_walker.stl`):** `96,652` tris, bbox `[627.7, 198.1, 235.0] mm`.

### D. `physics_engine.py` Bipedal Gait Stability (`20 / 20`)
*(PLA, 3 walls, 20% infill; `+320.4 g` real RC hardware: 2× `DS3218MG` @ `X = -49.0`, `MG996R` @ `X = 44.0`, chest `MG90S` @ `(59.5, 0, -21.0)`, `2S 1500mAh LiPo`, `Lemon Rx + 8A UBEC`, `608ZZ` bearings + `25T` horns.)*
- **Polymer-only:** **`20 / 20 STABLE`** — min **`+4.18 mm`** @ `ph = 0.70` (up from `+3.83 mm` in `v7.1`), peak **`+42.41 mm`** @ `ph = 0.65`.
- **`+320.4 g` real RC hardware:** **`20 / 20 STABLE`** — min **`+4.32 mm`** @ `ph = 0.70` (up from `+4.16 mm` in `v7.1`), peak **`+39.98 mm`** @ `ph = 0.15`.

---

## 3. Mandatory Post-Loop Report
- **What I Need / Wish I Had:**
  - Physical P1S test print of `trex_v7_2_00_coupon_varABC.stl`, `trex_v7_2_13_hip_gears.stl`, and `trex_v7_2_14_gearbox_cheeks.stl` to verify `608ZZ` (`Ø22.25 mm`) press-fit, `Ø8.2 mm` steel hip shaft + `Ø6.2 mm` pinion shaft slip-fit, and `M3 × 65 mm` (or `M3` threaded rod) tie-bolt alignment into `chassis_core`.
  - Caliper check of your physical `DS3218MG` spline offset (`10.0 mm` assumed) and `25T` spline-to-`Ø6 mm` shaft coupler length.
- **Anything Running Wrong or Out of Sync:**
  - `build_trex_v7_1_fixed.py` (`v7.1`) was left untouched as baseline.
  - `product_studio/app/generators/product_studio.py` still points to `v7.1` (outside Producer lane — Website/Studio Hub lane can wire `v7.2` after Critic re-audit).
  - `designs/INDEX.md`, `BACKLOG.md`, `TRACKER.md`, and `critic_ralph/reviews/*` were intentionally NOT edited.
