# T-Rex `v7.1` P0 Hardware-Fixed CAD Report (`trex_v7_1_p0_hardware_fixes`)

- **Lane:** Producer (`worker_ralph/`) → Findings (`ralph_part3_self_improving/findings/`)
- **New Script:** [build_trex_v7_1_fixed.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_1_fixed.py)
- **Audited `v7.0` Baseline (Untouched):** [build_trex_v7_skeletal.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_skeletal.py)
- **Source Audit:** [trex_v7_brutal_mech_critic.md](file:///Users/mileschamberlain/3d-design-p1s/ralph_part3_self_improving/findings/trex_v7_brutal_mech_critic.md)
- **Output Directory:** [outputs/trex_v7_1_fixed/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v7_1_fixed) (`14` printable STLs + `trex_v7_1_assembled_walker.stl` + `metrics.json`)
- **Tooling:** `product_studio/.venv/bin/python` (`trimesh 4.12.2` + `manifold3d`, `app/dfm_engine.py`, `app/physics_engine.py`)
- **Release Status:** **`DRAFT / READY FOR CRITIC RE-AUDIT`** (NOT `SHIP` — no physical print logged in `TRACKER.md`, and the outboard `2:1` gear stage **still requires an outboard gearbox cheek plate** before full torque).

---

## 1. Summary of All 5 Fixes Applied (`v7.0` → `v7.1`)

| # | Flaw Caught in `v7.0` | Exact `v7.1` Engineering Fix | Verified Result |
| :-: | :--- | :--- | :--- |
| **1** | **`2,074.8 mm³` internal servo-bay cutter collision** (`MG996R` vs chest `MG90S` + pushrod slot) | Reoriented `MG90S` horizontally **below** `MG996R` at `center=(59.5, 0.0, -21.0)` `(25.0 × 23.4 × 13.0 mm)` and moved `bowden_pushrod_slot` forward to `center=(69.5, 0.0, 0.0)` `(5.0 × 6.0 × 22.0 mm)`. Separated `upper_torso_window`, `rear_wire_bay`, and `front_wire_bay` so all exterior ports open cleanly (`0` sealed voids). | **`0` hits / `0.0000 mm³`** across `9` named cutters (`36` pairs). Walls: `MG996R`→`MG90S` = **`3.00 mm`**, `slot`→`MG996R` = **`2.20 mm`**, `slot`→`MG90S` = **`3.50 mm`**. |
| **2** | **`DS3218MG` `10.0 mm` output spline offset error** | Kept pinion spline bore locked at `X = -39.0 mm, Z = -6.0 mm` (`27.0 mm` exact CD to hip shaft). Shifted `DS3218MG` servo body pockets & mounting ears (`49.6 × 10.0 mm` pitch) `10.0 mm` rearward to **`X = -49.0 mm`** (`ears` at `X = -73.8` & `-24.2 mm`), backed by rear ear flanges `X=[-80.0, -64.0]`. Extended ear bores to `38.0 mm` centered at `Y = ±24.0` for through-cheek M3 access. | Spline bore at `X = -39.0 mm` raycast **`OPEN`**; rear `10.0 mm` mass shift also boosted `+320.4 g` RC worst-case gait margin **`+3.46 → +4.16 mm`**. |
| **3** | **3-way hip bore mismatch (`Ø8.4` / `Ø6.2` / `Ø6.4`) + missing gear couplings** | Standardized **`Ø8.2 mm`** M8/steel axle bore across `chassis_core`, `thigh_l/r`, and `24T` bull gear (`608ZZ` press-fit `Ø22.25 × 7.2 mm` pockets preserved). Added **`4× M3` (`Ø3.2 mm`) `Ø14.0 mm` PCD** bolt circle (`45°, 135°, 225°, 315°`) on `24T` bull gear matching `thigh_l/r`. Enlarged `12T` pinion bore to **`Ø6.2 mm`** with raised **`4.0 mm` hub boss** (`Ø12.4 mm` OD, total height `10.00 mm`). | `r = 3.9 mm` ray **`OPEN`** in `chassis`, `thigh_l`, and `bull`; `4× M3` PCD **`[True, True, True, True]`** in both `bull` and `thigh_l`; `12T` `r = 2.9 mm` ray **`OPEN`**. |
| **4** | **Unguided `103.6 mm` jaw pushrod through `neck_0..2`** | Added integrated dorsal **Bowden-sheath clip guide boss** (`r_outer = 3.2 mm`, **`Ø3.6 mm` inner bore**) at `Z = 8.2 mm` inside `neck_0..2` alongside the `Ø10.6 mm` wire bore (`Z = -1.0 mm`, `2.1 mm` solid septum wall). | `neck_0..2`: wire `Ø10.6 mm` **`OPEN`** & Bowden `Ø3.6 mm` **`OPEN`** (center + `4` off-axis rays `r = 1.3 mm`). |
| **5** | **`metrics.json` mass drift (`-138.1 g`) + docstring drift** | Updated `build_trex_v7_1_fixed.py` to reload every exported STL (`process=True`) and run `dfm_engine.audit_p1s_dfm()` directly into `metrics.json` (`est_grams == dfm_printed_grams`). Updated docstring coordinates to exact values. | **`0.0 g` drift** — `metrics.json` reports exact `dfm_engine.py` total **`723.24 g`**. |

### Honest Drivetrain Bench-Readiness Statement
- **`bench_ready_with_steel_shafts`:** **`False`** (`status_label = "NEEDS_OUTBOARD_GEARBOX_CHEEK_PLATE"`).
- **Why:** Even though the `Ø8.2 mm` hip axle, `4× M3` `Ø14.0 mm` PCD bolt circle, `Ø6.2 mm` pinion boss, and `DS3218MG` `10.0 mm` spline offset are now physically aligned, the `2:1` spur-gear plane still sits outboard at **`Y = ±84.0 mm`** past `rod_l` (`Y = [74.25, 79.75]`) with **no outboard bearing cheek plate** bridging `Y = 30.4 → 87.0 mm`. Do **not** apply full walking torque to the cantilevered outboard gear stage without either adding an outboard cheek plate or running direct-drive `DS3218MG` → `25T` CNC aluminum horn → `thigh`.

---

## 2. Verification Results

### A. Negative-Cutter & Positive Assembly `manifold3d` Collision Audits
- **Negative cutters inside `chassis_core` (`9` named cavities, `36` pairs):** **`0` hits, `0.0000 mm³` overlap.**
- **Spur-gear mesh sweep (`12T` vs `24T`, `m = 1.5 mm`, `CD = 27.0 mm`, `10` angles):** **`0` hits.**
- **Positive assembled rig (`37` shells × `7` gait phases `0.00, 0.15, 0.35, 0.55, 0.70, 0.75, 0.90`):** **`0` hits, `0.0000 mm³` overlap** (`0` non-watertight shells at every phase).

### B. `dfm_engine.py` Audit — All `14 / 14` Reloaded STLs (PLA, 3 Walls, 15% Infill)

| Plate File | Shells | Bed (`mm²`) | `oh > 45°` (%) | WT | `<= 240 mm` | Float / Voids | `dfm_engine` (`g`) |
| :--- | :---: | ---: | ---: | :---: | :---: | :---: | ---: |
| `trex_v7_1_00_coupon_varABC.stl` | `1/1` | `3,456.0` | `0.76%` | `True` | `True` | `0 / 0` | `17.3` |
| `trex_v7_1_01_skull_upper.stl` | `1/1` | `1,684.3` | `13.13%` | `True` | `True` | `0 / 0` | `48.7` |
| `trex_v7_1_02_jaw_lower.stl` | `1/1` | `216.6` | `20.81%` | `True` | `True` | `0 / 0` | `18.7` |
| `trex_v7_1_03_neck_pack.stl` | `3/3` | `352.1` | `15.72%` | `True` | `True` | `0 / 0` | `42.8` |
| `trex_v7_1_04_chassis_core.stl` | `1/1` | `1,728.5` | `14.90%` | `True` | `True` | `0 / 0` | `228.1` |
| `trex_v7_1_05_torso_ribs_L_R.stl` | `2/2` | `1,325.2` | `14.91%` | `True` | `True` | `0 / 0` | `83.3` |
| `trex_v7_1_06_forearms_pair.stl` | `2/2` | `146.6` | `14.68%` | `True` | `True` | `0 / 0` | `3.5` |
| `trex_v7_1_07_thighs_pair.stl` | `2/2` | `2,721.2` | `14.05%` | `True` | `True` | `0 / 0` | `58.2` |
| `trex_v7_1_08_shins_linkages.stl` | `4/4` | `1,836.3` | `16.46%` | `True` | `True` | `0 / 0` | `29.8` |
| `trex_v7_1_09_ankles_pair.stl` | `2/2` | `520.6` | `8.23%` | `True` | `True` | `0 / 0` | `9.7` |
| `trex_v7_1_10_feet_pair.stl` | `4/4` | `5,804.1` | `2.60%` | `True` | `True` | `0 / 0` | `40.9` |
| `trex_v7_1_11_tail_segments.stl` | `10/10` | `3,127.8` | `5.83%` | `True` | `True` | `0 / 0` | `91.5` |
| `trex_v7_1_12_belly_tray.stl` | `1/1` | `6,339.3` | `0.67%` | `True` | `True` | `0 / 0` | `37.3` |
| `trex_v7_1_13_hip_gears.stl` | `4/4` | `2,201.9` | `0.00%` | `True` | `True` | `0 / 0` | `13.4` |

- **Total Printed Mass:** **`723.24 g`** (`14/14` watertight, `14/14 <= 240 mm`, `14/14` exact shells, `0` floating, `0` sealed negative voids).
- **Assembled Showcase:** `94,836` tris, bbox `[627.7, 191.1, 235.0] mm`.

### C. `physics_engine.py` Bipedal Gait Stability (`20 / 20`)
*(PLA, 3 walls, 20% infill; `+320.4 g` real RC hardware updated to `DS3218MG` body center `X = -49.0 mm` & chest `MG90S` center `(59.5, 0.0, -21.0)`.)*
- **Polymer-only:** **`20 / 20 STABLE`** (min **`+3.83 mm`** @ `ph = 0.70`, peak `+40.70 mm` @ `ph = 0.65`).
- **`+320.4 g` real RC hardware:** **`20 / 20 STABLE`** (min **`+4.16 mm`** @ `ph = 0.70`, peak `+40.59 mm` @ `ph = 0.15`).
  - Improvement vs `v7.0`: min `+320.4 g` margin rose from `+3.46 mm` to **`+4.16 mm`** (`+0.70 mm`).

---

## 3. Mandatory Post-Loop Report
- **What I Need / Wish I Had:**
  - Decision on `v7.2` drivetrain architecture: either **(a)** add a real double-shear outboard gearbox cheek plate bridging `Y = 30.4 → 87.0 mm` (and relocate `rod_l` inboard/outboard of the bull gear coupling), OR **(b)** switch the walking build to direct-drive `DS3218MG` → `25T` CNC horn → `thigh` (`608ZZ` opposing bearing).
  - Physical P1S caliper check of the `DS3218MG` spline offset (confirming `10.0 mm` exact on your servo unit) and `Ø3.6 mm` PTFE/Bowden sheath fit inside `neck_0..2`.
- **Anything Running Wrong or Out of Sync:**
  - `build_trex_v7_skeletal.py` (`v7.0`) was left untouched as the audited record.
  - `designs/INDEX.md`, `BACKLOG.md`, `TRACKER.md`, and `critic_ralph/reviews/*` were intentionally NOT edited.
