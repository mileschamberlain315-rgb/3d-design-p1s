# Independent Critic Audit — Bilateral 2-Axis Differential Gimbal Neck Across All 3 T-Rex Editions (`#006 v16.0`, `#009A Compact M1.1`, `#009B Desktop Micro M2.1`)

- **Critic Lane:** `critic_ralph/` (Independent Critic — strictly read-only on `worker_ralph/`, `designs/`, `product_studio/`)
- **Verification Engine:** Independent `manifold3d` (`trimesh.boolean.intersection(..., engine="manifold")`) + reloaded `.stl` & `.3mf` plate audits (`audit_p1s_dfm`) + independent 9-corner `±22° Yaw × ±15° Pitch` rigid-length SVD & swept-horn collision checks + independent 20-phase Walk & Run stability audits (`analyze_mesh_physics`)
- **Physical Print Status (All 3 Editions):** **`UNTESTED — physical print required`** (No `SHIP` awarded; `-10.0 pts` mandatory untested deduction applied to all 3 editions per `rules/CRITIQUE_RULES.md`)

---

## Executive Scoreboard & Verdict Table

| Edition | Builder & Output Dir | Score (`/100.0`) | Physical Status | Verdict | P0 Blockers | P1 / P2 Findings |
| :--- | :--- | :---: | :---: | :--- | :---: | :--- |
| **#009B Desktop Micro M2.1 (~48%)** | [build_trex_micro_m2_48pct.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_micro_m2_48pct.py) · [outputs/trex_micro_m2_48pct/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_micro_m2_48pct) | **87.5 / 100.0** | `UNTESTED` | **`READY_FOR_TEST_PRINT`** | **0** | 0 P1 · 1 P2 (document `+Z` top drop-in insertion for ES9051 neck servos) |
| **#006 Full-Size T-Rex v16.0** | [build_trex_v16_0_bilateral_2axis.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v16_0_bilateral_2axis.py) · [outputs/trex_v16_0_bilateral_2axis/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v16_0_bilateral_2axis) | **83.5 / 100.0** | `UNTESTED` | **`REVISE`** | **0** | **1 P1** (Manifest calls low-profile `40.5×28.5×19.7 mm` pockets "MG996R" — real full-height MG996R collides by `5,452.17 mm³` & self-overlaps `4,810.74 mm³`!) · **1 P2** (stale v15.2 neck keys left in `trex_v16_0_manifest.json`) |
| **#009A Compact M1.1 (~65%)** | [build_trex_compact_m1_65pct.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_compact_m1_65pct.py) · [outputs/trex_compact_m1_65pct/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_compact_m1_65pct) | **72.0 / 100.0** | `UNTESTED` | **`REVISE`** | **2 P0** | **P0 #1:** Rubber-banding neck pushrods (`21.22 mm` length drift: `42.64..63.86 mm` vs rigid `55.0 mm` printed rod!) · **P0 #2:** Swept L/R MG90S neck servo horns collide with BOTH `05_torso_clamshell_l/r` (`45.68 mm³` swept / `2.27 mm³` at `-45°`) |

> [!IMPORTANT]
> **Only `#009B Desktop Micro M2.1` passed EVERY independent `manifold3d`, rigid-length IK, swept-horn, and BOM hardware check with ZERO P0/P1 defects.**
> Before the 11:50 deadline, fix the **2 P0 blockers on `#009A Compact M1.1`** and the **1 P1 BOM naming fix (+ P2 manifest cleanup) on `#006 Full-Size v16.0`**.

---

## Cross-Edition Independent Verification Matrix

| Independent Gate | #006 Full-Size `v16.0` | #009A `Compact M1.1` (~65%) | #009B `Desktop Micro M2.1` (~48%) |
| :--- | :---: | :---: | :---: |
| **Reloaded Plates (`.stl` + valid `.3mf` @ 100% DFM)** | **15/15 PASS** (max `228.5 mm ≤ 240`, OH45 `8.35%`, `790.49 g` PLA) | **9/9 PASS** (max `200.0 mm ≤ 220`, OH45 `6.83%`, `316.67 g` PLA) | **8/8 PASS** (max `184.15 mm ≤ 200`, OH45 `6.06%`, `199.40 g` PLA) |
| **Watertight / Floating / Sealed Voids / Exact Comps** | `15/15` / `0` / `0` / `EXACT` | `9/9` / `0` / `0` / `EXACT` | `8/8` / `0` / `0` / `EXACT` |
| **Bilateral Pushrods on Print Plate** | YES (`Plate 09`, `15/15` comps, `59.0304 mm` c2c) | YES (`Plate 06`, `15/15` comps, `55.0 mm` c2c) | YES (`Plate 05`, `18/18` comps, `29.0 mm` c2c) |
| **L/R Neck Servo Body + Ears Fit (`manifold3d`)** | Low-Profile (`40.5×28.5×19.7`): **`0.000000 mm³`**<br>Std MG996R (`40.7×37.5×19.7`): **FAIL `5,452.17 mm³`** (P1 BOM mismatch!) | Real MG90S (`12.2×28.5×22.8`): **`0.000000 mm³`** | Real ES9051 (`19.6×19.6×8.0`): **`0.000000 mm³`** |
| **L/R Neck Servo Swept Horn Fit (`±45°` vs Chassis & Clamshells)** | **`0.000000 mm³`** (chassis & clamshells) | **FAIL `45.6785 mm³`** vs `05_torso_clamshell_l/r` (`2.27 mm³` @ `-45°`) (**P0**) | **`0.000000 mm³`** (chassis & clamshells) |
| **Physical Swept Insertion (No Ship-in-a-Bottle Trap)** | **`+Y/-Y: 0.000000 mm³` AND `+Z: 0.000000 mm³`** | **`+Z (top drop-in): 0.000000 mm³`** (`+Y/-Y` keyed by ear shelf `24.72 mm³`) | **`+Z (top drop-in): 0.000000 mm³`** (`+Y/-Y` keyed by ear shelf `91.07 mm³`) |
| **Neck Pocket Spine & Walls (`>= 1.2 mm`)** | Spine `8.5 mm` (`100%` fill), fore `100%`, floor `100%`, aft `93.9%` | Spine `2.2 mm` (`100%` fill), aft `100%`, fore `80.6%` | Spine `2.4 mm` (`100%` fill), fore `98.3%`, aft `99.7%` |
| **9-Pose `±22° Yaw × ±15° Pitch` Pushrod Rigid Closure** | **`0.000000 mm`** (`65.8304 mm` exact SVD length across all 9 poses) | **FAIL `21.217 mm` drift** (`42.638..63.855 mm` rubber-banding vs `55.0 mm` printed!) (**P0**) | **`0.000000 mm`** (`34.4000 mm` exact SVD length across all 9 poses) |
| **9-Pose `±22° Yaw × ±15° Pitch` Collision (`manifold3d`)** | **`0.000000 mm³`** (0 hits) | `0.000000 mm³` (only because pushrod rubber-banded; invalid until fixed) | **`0.000000 mm³`** (0 hits) |
| **`Gate 2B` LiPo Solid Fit (`manifold3d`)** | **`0.000000 mm³`** (`69×35×18 mm`) | **`0.000000 mm³`** (`55×30×12.5 mm`) | **`0.000000 mm³`** (`45×20×11.5 mm`) |
| **`Gate 3B/4B` Arc Slot Closure & Open Channel** | `0.000000 mm` / `0.000000 mm³` | `0.000000 mm` / `0.000000 mm³` | `0.000000 mm` / `0.000000 mm³` |
| **Pelvis Body X-Surge (Walk / Run, 20 phases)** | **`0.000000 mm` / `0.000000 mm`** | **`0.000000 mm` / `0.000000 mm`** | **`0.000000 mm` / `0.000000 mm`** |
| **High-Lift Swing & Toe Curl (Walk / Run)** | `40.52 / 41.49 mm` (44.4 peak @ 0.835) · `-42°..+42°` / `-44°..+44°` | `27.58 / 30.95 mm` · `-40°..+40°` / `-42°..+41.8°` | `24.08 / 28.07 mm` · `-40°..+40°` / `-42°..+42°` |
| **Foot Pitch Range (Walk & Run)** | `-12.0° .. +45.0°` | `-12.0° .. +45.0°` | `-12.0° .. +45.0°` |
| **Walk & Run Stability (Bare & RC-Loaded)** | **20/20 Walk** (`12.36 mm` RC min) · **20/20 Run** (`5.99 mm` RC min) | **20/20 Walk** (`10.97 mm` RC min) · **20/20 Run** (`3.11 mm` RC min) | **20/20 Walk** (`6.04 mm` RC min) · **20/20 Run** (`3.18 mm` RC min) |

---

## Detailed Edition-by-Edition Critique

### 1. `#006 Full-Size T-Rex v16.0` — **83.5 / 100.0 (`REVISE` · `UNTESTED`)**

#### What Passed Ruthless Independent Verification
- **Geometry & Rigid-Body Kinematics are Top-Tier:**
  - All **15/15 plates** (`.stl` + valid `.3mf`) reloaded at **100.0% DFM**, `0` floating components, `0` sealed voids, max bbox `228.5 mm ≤ 240 mm`, max OH45 `8.35%`, `790.49 g` PLA (`430.4 g` RC, `1,220.89 g` ready-to-walk).
  - Exact analytical 1-DOF rotary horn IK (`_solve_bilateral_horn_angle_v16`) keeps BOTH `neck_pushrod_l` and `neck_pushrod_r` at an **exact constant rigid SVD length of `65.8304 mm` (`59.0304 mm` c2c, `0.000000 mm` drift, `0.000000 mm` closure error)** across all 9 extreme `±22° Yaw × ±15° Pitch` poses, with **`0.000000 mm³` collision** against chassis, clamshells, forearms, Cardan yoke, and neck segments!
  - Both lateral (`+Y`/`-Y`) AND top (`+Z`) swept insertion paths are **`0.000000 mm³`** (zero ship-in-a-bottle trap), backed by an `8.5 mm` (`100%` solid) central spine.
  - `Gate 2B` LiPo (`69×35×18 mm`), `Gate 3B/4B` Arc Slot, `0.000000 mm` pelvis X-surge, `-42°/+42°` Walk & `-44°/+44°` Run toe curl, and **20/20 Walk (`12.36 mm` min RC margin) & 20/20 Run (`5.99 mm` min RC margin)** stability all verified independently.

#### Defects Found (Why It Is `REVISE` at `83.5/100`)
1. **[P1 — Critical BOM / Hardware Fit Mismatch (`-4.5 pts`)] Standard `MG996R` Does NOT Fit — Must Explicitly Specify Low-Profile Standard Servo (`SPT4412LV` / `JX PDI-4409MG`, `40.5×20.0×28.5 mm`):**
   - In [build_trex_v16_0_bilateral_2axis.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v16_0_bilateral_2axis.py#L957-L962), the bilateral neck servo envelopes are modeled as `40.5 × 28.5 × 19.7 mm` (`low-profile MG996R-class`), which fit with `0.000000 mm³`.
   - However, [trex_v16_0_manifest.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v16_0_bilateral_2axis/trex_v16_0_manifest.json#L12) and `bilateral_2axis_neck_gimbal.architecture` call them **"Symmetrical L/R MG996R Servos"**. A real standard `MG996R` is `40.7 × 19.7 × 42.9 mm` (`37.5 mm` case height). When our critic dropped two real full-height `MG996R` bodies into `04a_chassis_core` at `|Y_spline| = 34.5 mm`, they suffered **`5,452.17 mm³` chassis collision AND `4,810.74 mm³` L-vs-R servo self-overlap**!
   - **Fix:** Update `DRIVETRAIN_BENCH_STATUS_V16_0`, `trex_v16_0_manifest.json`, and `designs/006_trex_*.md` to explicitly name **2× Low-Profile Standard 25T Servos (e.g., `SPT4412LV` / `JX PDI-4409MG`, `40.5 × 20.0 × 28.5 mm`)** so no user ever orders standard `42.9 mm` MG996Rs that cannot fit!
2. **[P2 — Stale Inherited Manifest Metadata (`-2.0 pts`)] Dead v15.2 Neck Keys Still Present in `trex_v16_0_manifest.json`:**
   - Because `DRIVETRAIN_BENCH_STATUS_V16_0` spreads `**DRIVETRAIN_BENCH_STATUS_V15_2`, [trex_v16_0_manifest.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v16_0_bilateral_2axis/trex_v16_0_manifest.json#L28-L68) still outputs obsolete `neck_yaw_swivel` (`[55.6, 0, 20.55]`) and `neck_pitch_servo` (`[15.0, 0, 14.5]`) blocks alongside `bilateral_2axis_neck_gimbal`. Pop/remove those two legacy keys before rebuilding the manifest.
3. **[Mandatory Untested Deduction (`-10.0 pts`)]** `UNTESTED — physical print required` (`00_coupon_varABC` + real bench print).

---

### 2. `#009A Compact M1.1 (~65%)` — **72.0 / 100.0 (`REVISE` · 2 P0 BLOCKERS · `UNTESTED`)**

#### P0 Blockers Caught by Independent Critic (MUST FIX BEFORE PRINT)
1. **[P0 BLOCKER #1 (`-12.0 pts`)] Bilateral Neck Pushrods Are Rubber-Banding by `21.22 mm` (Zero Rigid-Length Closure!):**
   - On Plate 06 (`trex_compact_m1_06_c07arex_linkages_plate.stl`), the printed `neck_pushrod_l` and `neck_pushrod_r` have a fixed rigid length (`55.0 mm` c2c, `60.6 mm` overall).
   - At neutral `(0°, 0°)`, actual c2c endpoint distance is `54.5229 mm`.
   - Across the 8 extreme `±22° Yaw × ±15° Pitch` corners, `_build_posed_neck_pushrod(p_servo, p_neck)` in [build_trex_compact_m1_65pct.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_compact_m1_65pct.py#L1228) **dynamically stretches/compresses the pushrod mesh** instead of solving rigid-length horn IK:
     - `Y+22°, P+15°`: `posed_L = 42.638 mm` (**`-11.885 mm` error**), `posed_R = 59.873 mm` (`+5.350 mm`)
     - `Y-22°, P-15°`: `posed_L = 63.855 mm` (**`+9.332 mm` error**), `posed_R = 47.118 mm` (`-7.404 mm`)
     - **Total length swing = `21.217 mm`!** A rigid 3D-printed pushrod will lock up or snap the MG90S horn/ears immediately.
   - **Exact Fix:** Port the exact analytical 1-DOF rotary horn solver (`_solve_bilateral_horn_angle_v16` / `_solve_bilateral_neck_pushrod_ik_m2`) into `build_trex_compact_m1_65pct.py`, set the printed pushrod c2c length to the exact neutral distance (and verify `NECK_SERVO_HORN_R_M1` is large enough so `|rhs/amp| <= 1.0` at all 9 `±22° Yaw × ±15° Pitch` corners — likely `R = 14.0–15.0 mm` instead of `12.0 mm`), and pose the **fixed-length** rigid mesh with `0.000000 mm` closure error!
2. **[P0 BLOCKER #2 (`-6.0 pts`)] Swept L/R MG90S Neck Servo Horn Collides with BOTH Torso Clamshells (`45.68 mm³` Swept / `2.27 mm³` at `-45°`):**
   - `build_compact_m1_real_servo_envelopes()` ([build_trex_compact_m1_65pct.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_compact_m1_65pct.py#L1796-L1802)) only checked a **static vertical (`0°`) horn box** (`nl_horn`, `nr_horn`), which falsely reported `0.000000 mm³`.
   - When our critic swept the actual rotary horn (`R = 12.0 mm`, `±45°` around `(X=33.5, |Y|=31.2, Z=17.0)`), it collided with **BOTH `05_torso_clamshell_l` and `05_torso_clamshell_r`** by **`45.6785 mm³`** over the swept arc (`2.2698 mm³` at `-45°`, bounds `X=[22.33, 23.50], |Y|=[30.2, 32.2], Z=[23.75, 25.40]`).
   - **Exact Fix:** Add a clean semicircular horn-clearance relief cutout (`X=[18, 49], Z=[14, 34]`) to the upper anterior rim of `build_compact_m1_torso_clamshell()` AND replace the static horn box in `Gate 2C` with the full `±50°` swept horn cylinder so `horn_swept_vs_rib == 0.000000 mm³` is permanently enforced!

#### What Passed on `#009A Compact M1.1`
- **9/9 plates** (`.stl` + valid `.3mf`) reloaded at **100.0% DFM**, all `<= 220 mm` (max `200.0 mm`), max OH45 `6.83%`, `316.67 g` PLA, `131.4 g` RC (`448.07 g` loaded).
- Real `2× MG90S` neck servo bodies+ears fit with `0.000000 mm³` collision, clean **top drop-in (`+Z`) insertion = `0.000000 mm³`**, and solid `2.2 mm` central spine (`100%` fill).
- `Gate 2B` 2S 500mAh LiPo (`55×30×12.5 mm`) = `0.000000 mm³`, `Gate 3B/4B` Arc Slot = `0.000000 mm` / `0.000000 mm³`, `0.000000 mm` X-surge, `27.58 / 30.95 mm` high lift, `-40°/+40°` Walk & `-42°/+41.8°` Run toe curl, and **20/20 Walk (`10.97 mm` RC min) & 20/20 Run (`3.11 mm` RC min)** stability.
- **[Mandatory Untested Deduction (`-10.0 pts`)]** `UNTESTED — physical print required`.

---

### 3. `#009B Desktop Micro M2.1 (~48%)` — **87.5 / 100.0 (`READY_FOR_TEST_PRINT` · `UNTESTED`)**

#### Why `#009B Micro M2.1` Is the Cleanest Edition of All 3 (Zero P0 / Zero P1)
- **All 8/8 plates** (`.stl` + valid `.3mf`) reloaded at **100.0% DFM**, all `<= 200 mm` (max `184.15 mm`), max OH45 `6.06%`, `0` floating, `0` sealed voids, `199.40 g` PLA (`12.7 h` P1S), `70.7 g` real RC (`270.1 g` loaded).
- **True Bilateral 2-Axis Neck Gimbal Verified Zero-Defect:**
  - Real `2× EMAX ES9051 4.3g` (`19.6×19.6×8.0 mm` body + `27.8×2.0×8.0 mm` ears + full `±45°` swept rotary horns) pass with **`0.000000 mm³` collision** against chassis, gimbal spider/cap/collar, AND both torso clamshells!
  - Clean **top drop-in (`+Z`) physical insertion = `0.000000 mm³`** (no ship-in-a-bottle trap), with `2.4 mm` (`100%` solid) central spine, `2.0 mm` fore wall (`98.3%`), and `2.0 mm` aft web (`99.7%`).
  - Both `neck_pushrod_l` and `neck_pushrod_r` (`29.0000 mm` c2c, **`34.4000 mm` exact rigid SVD length with `0.000000 mm` drift across all 9 `±22° Yaw × ±15° Pitch` corners**, `0.000000 mm` closure error, **`0.000000 mm³` collision**) are exported on Plate 05 (`18/18` components).
- `Gate 2B` 2S 300mAh LiPo (`45×20×11.5 mm`) = `0.000000 mm³`; `Gate 3B/4B` Arc Slot = `0.000000 mm` / `0.000000 mm³`; `0.000000 mm` X-surge; `24.08 / 28.07 mm` lift; `-40°/+40°` Walk & `-42°/+42°` Run toe curl; **20/20 Walk (`6.04 mm` RC min) & 20/20 Run (`3.18 mm` RC min)** stability.
- **Deductions (`-12.5 pts`):** `-10.0 pts` `UNTESTED — physical print required`, `-1.5 pts` tight `3.18 mm` run RC stability margin, `-1.0 pt` P2 assembly note needed to state `+Z` top drop-in insertion for ES9051 neck servos before attaching clamshells.

---

## Top 5 Concrete Fixes for `worker_ralph` (Priority Order Before 11:50 Deadline)

1. **[P0 — `#009A Compact M1.1`]** Replace variable-length `_build_posed_neck_pushrod` in [build_trex_compact_m1_65pct.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_compact_m1_65pct.py#L1228) with an exact analytical 1-DOF rigid-length rotary horn IK solver (matching `v16.0` / `M2.1`), size `NECK_SERVO_HORN_R_M1` (e.g. `14.5 mm`) so all 9 `±22° Yaw × ±15° Pitch` corners close to `0.000000 mm`, and match the Plate 06 printed pushrod length to the exact neutral c2c distance.
2. **[P0 — `#009A Compact M1.1`]** Add a swept horn relief notch (`X=[18, 49], Z=[14, 34]`) to `build_compact_m1_torso_clamshell()` in [build_trex_compact_m1_65pct.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_compact_m1_65pct.py#L989) to eliminate the `45.68 mm³` swept (`2.27 mm³` @ `-45°`) horn-vs-clamshell collision, and add the swept horn arc to `Gate 2C`.
3. **[P1 — `#006 Full-Size v16.0`]** Correct the neck servo BOM label in `DRIVETRAIN_BENCH_STATUS_V16_0` ([build_trex_v16_0_bilateral_2axis.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v16_0_bilateral_2axis.py#L247-L280)) and `trex_v16_0_manifest.json` from generic `"MG996R"` to **"Low-Profile Standard 25T Servo (`SPT4412LV` / `JX PDI-4409MG`, `40.5 × 20.0 × 28.5 mm`)"** — standard `42.9 mm` MG996Rs collide by `5,452 mm³`.
4. **[P2 — `#006 Full-Size v16.0`]** Strip obsolete inherited v15.2 `neck_yaw_swivel` and `neck_pitch_servo` keys from `DRIVETRAIN_BENCH_STATUS_V16_0` so `trex_v16_0_manifest.json` has zero contradictory servo coordinates.
5. **[P2 — All 3 Editions]** Print `00_coupon_varABC` on Bambu Lab P1S (0.4 mm nozzle, PLA), log caliper fit (`varA`/`varB`/`varC`) + real servo test-fit photos in `idea-to-print/07_track/TRACKER.md` to unlock `SHIP`.

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical P1S test print of `00_coupon_varABC` for at least one edition (`#009B Micro M2.1` is ready right now!) plus caliper verification of real `SPT4412LV` / `MG90S` / `ES9051` horn hub heights and wire-exit clearances.
- **Anything Running Wrong or Out of Sync:**
  1. `#009A Compact M1.1` self-audit (`metrics.json`) falsely reported `0.0 mm` closure & `0.0 mm³` Gate 2C because it never checked rigid pushrod length constancy or swept horn rotation (`±45°`).
  2. `#006 Full-Size v16.0` `trex_v16_0_manifest.json` carries stale v15.2 single-axis neck keys (`neck_yaw_swivel`, `neck_pitch_servo`) and mislabels low-profile `28.5 mm` neck servos as generic `"MG996R"`.
