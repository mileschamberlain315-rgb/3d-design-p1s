# SPEC v010 Round 2 Independent Critic Verification Audit (`critic_ralph`)

- **Audit Scope:** SPEC v010 Apex Robotics Round 2 Verification across Adult T-Rex (`1.24×`), Allosaurus (`1.50×`), Utahraptor (`1.36×`), all 9 SPEC v007 predator variants, and the full 18-dinosaur roster
- **Auditor:** Independent Critic (`critic_ralph` Lane — Read-Only Verification, Zero Producer Edits)
- **Overall Verdict:** **CONDITIONAL PASS — 0× P0 DEFECTS (ALL 5/5 ROUND 1 P0s RESOLVED)**
- **Composite Score:** **89.3 / 100** *(up **+43.6 pts** from Round 1's `45.7 / 100`; 2× P1 & 2× P2 remaining)*

---

## Executive Gate Scorecard

| Gate | Round 1 | Round 2 | Status | Remaining Findings |
| :--- | :---: | :---: | :---: | :--- |
| **`[GATE:REAL_ACTUATOR_PHYSICS]`** | `45 / 100` (FAIL) | **`96 / 100`** | **PASS** | Zero P0/P1. All 12 museum predators pass Walk & Sprint `APEX_ROBOTICS` + negative UVLO/OVERVOLT/ZMP tests. Minor P2 (`walk_zmp_margin_mm` label during sprint). |
| **`[GATE:BIOMECHANICAL_GAIT_FLUIDITY]`** | `50 / 100` (FAIL) | **`84 / 100`** | **CONDITIONAL** | P0-4 & P1-1 fully resolved (true aerial lift `+10.41 / +13.04 mm`, zero floor penetration, natural `0.9178` blink). **New P1-R2-1:** 2/68 pytest regressions (`test_trex_walk_telemetry_endpoint` & `test_spec_v009_sprint_and_eye_blink_endpoints`). |
| **`[GATE:REAL_HARDWARE_VISUALS]`** | `42 / 100` (FAIL) | **`88 / 100`** | **PASS** | P0-5 vertical alignment, P1-2 (`bed_shift_z` sync), P1-3 (`eyelidHorn`), P2-1/P2-2, and 18/18 `0.000000 mm³` overlap resolved. **Minor P1-R2-2:** Allosaurus/Utahraptor JS `legLateralY` inboard by `8.4–14.7 mm` & Utahraptor `cadLegBaseScale` `0.70` vs `0.76`. |
| **Composite** | **`45.7 / 100`** | **`89.3 / 100`** | **CONDITIONAL PASS** | **0× P0**, **2× P1**, **2× P2** |

---

## Round 1 Defect Closure Verification (Every P0, P1, P2 Re-Audited)

### 1. P0-1 (6S 24V Bus & `voltage_bus_ok`) — **RESOLVED (PASS)**
- **Adult T-Rex (`1.24×`, `2980.77 g` walk = `1512.57 g` PLA + `1468.20 g` RC):**
  - Confirmed manifest contains `2× CubeMars_AK60_6`, `LiPo_6S_2200mAh_50C` (`22.2 V`), `Buck_12V_10A` (`12.0 V`), and `Dual_UBEC_10A` (`6.0 V`).
  - `physics.dynamic_locomotion`: `voltage_bus_ok = True`, `battery_voltage_v = 22.2`, `regulated_rails_v = [6.0, 12.0]`, `voltage_bus_issues = []`.
- **Independent Negative Tests (`analyze_mesh_physics`):**
  - **Negative Test A (24V `CubeMars_AK60_6` on 3S `11.1 V` LiPo):** `voltage_bus_ok = False`, `grade = "UNDERPOWERED"`, `issues = ["UVLO: CubeMars_AK60_6 requires >= 18.0V (battery bus is 11.1V)"]`.
  - **Negative Test B (8.4V `KST_X08H_Plus` on 6S `22.2 V` LiPo without UBEC):** `voltage_bus_ok = False`, `grade = "UNDERPOWERED"`, `issues = ["OVERVOLT: KST_X08H_Plus (8.4V) on 22.2V battery lacks step-down rail"]`.

### 2. P0-2 (Adult T-Rex, Allosaurus, Utahraptor + 9 Variants in BOTH `walk` & `sprint`) — **RESOLVED (PASS)**
- **Zero Silent Clamping:** `generate_product_model(slug, {"gait_mode": "sprint"})` now passes `"sprint"` cleanly through to `analyze_mesh_physics` on all 12/12 museum predators (`reported == "sprint"`).
- **Full 12-Predator Quantitative Matrix (`walk` & `sprint`):**

| Model Slug | Mode | Total Mass (g) | Static Tip (mm) | Walk ZMP (mm) | Min Dyn SF | Speed OK | Peak Current (A) | C-Rate & V-Bus OK | Grade |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_walking_mech` | `walk` | `2980.77` | `+27.55` | **`+15.06`** | **`6.32`** | `True` | `15.33 / 110.0` | `True / True` | **`APEX_ROBOTICS`** |
| `trex_walking_mech` | `sprint` | `3016.74` | `-21.97` | *(SLIP)* | **`2.90`** | `True` | `23.69 / 110.0` | `True / True` | **`APEX_ROBOTICS`** |
| `allosaurus_v1_0` | `walk` | `1404.61` | `+24.29` | **`+13.41`** | **`7.56`** | `True` | `3.51 / 110.0` | `True / True` | **`APEX_ROBOTICS`** |
| `allosaurus_v1_0` | `sprint` | `1439.22` | `-20.62` | *(SLIP)* | **`3.44`** | `True` | `4.57 / 110.0` | `True / True` | **`APEX_ROBOTICS`** |
| `utahraptor_v1_0` | `walk` | `1183.63` | `+26.48` | **`+16.45`** | **`9.92`** | `True` | `3.23 / 110.0` | `True / True` | **`APEX_ROBOTICS`** |
| `utahraptor_v1_0` | `sprint` | `1213.24` | `-26.26` | *(SLIP)* | **`4.52`** | `True` | `4.05 / 110.0` | `True / True` | **`APEX_ROBOTICS`** |
| `trex_varA_tendon_apex` | `walk` / `sprint` | `2976.86` / `3015.82` | `+23.83` | **`+11.33`** | `6.33` / **`2.90`** | `True` | `15.33` / `23.69` | `True / True` | **`APEX_ROBOTICS`** |
| `trex_varB_intellisaurus_gimbal` | `walk` / `sprint` | `2995.58` / `3034.03` | `+23.57` | **`+11.36`** | `6.42` / **`2.95`** | `True` | `15.23` / `23.48` | `True / True` | **`APEX_ROBOTICS`** |
| `trex_varC_biomech_muscular` | `walk` / `sprint` | `3027.19` / `3066.87` | `+22.79` | **`+9.71`** | `5.92` / **`2.71`** | `True` | `15.81` / `24.75` | `True / True` | **`APEX_ROBOTICS`** |
| `allosaurus_varA_jurassic_tendon` | `walk` / `sprint` | `1451.86` / `1485.68` | `+24.66` | **`+13.80`** | `7.32` / **`3.33`** | `True` | `3.53` / `4.64` | `True / True` | **`APEX_ROBOTICS`** |
| `allosaurus_varB_intellisaurus_hatchet` | `walk` / `sprint` | `1463.38` / `1496.43` | `+23.41` | **`+12.77`** | `7.41` / **`3.38`** | `True` | `3.53` / `4.62` | `True / True` | **`APEX_ROBOTICS`** |
| `allosaurus_varC_crested_biomech` | `walk` / `sprint` | `1460.94` / `1494.79` | `+23.64` | **`+12.31`** | `6.92` / **`3.14`** | `True` | `3.59` / `4.76` | `True / True` | **`APEX_ROBOTICS`** |
| `utahraptor_varA_stalker_tendon` | `walk` / `sprint` | `1217.72` / `1246.85` | `+26.79` | **`+16.77`** | `9.64` / **`4.40`** | `True` | `3.25` / `4.10` | `True / True` | **`APEX_ROBOTICS`** |
| `utahraptor_varB_intellisaurus_sprint` | `walk` / `sprint` | `1224.62` / `1253.14` | `+26.44` | **`+16.61`** | `9.79` / **`4.47`** | `True` | `3.26` / `4.06` | `True / True` | **`APEX_ROBOTICS`** |
| `utahraptor_varC_sickle_biomech` | `walk` / `sprint` | `1230.29` / `1259.52` | `+25.99` | **`+15.51`** | `9.08` / **`4.14`** | `True` | `3.30` / `4.18` | `True / True` | **`APEX_ROBOTICS`** |

### 3. P0-3 (Walk ZMP Margin `>= +8.0 mm` & Closed Grading Loophole) — **RESOLVED (PASS)**
- All 12/12 museum predators exceed `+8.0 mm` walk ZMP (`+9.71 mm` min on `trex_varC` up to `+16.77 mm` on `utahraptor_varA`).
- **Independent Negative Test (`26×26×200 mm` tall box + industrial `Feetech_STS3250`):** `statTip = +13.00 mm`, `walkZMP = +7.49 mm (< 8.0 mm)` → properly capped at `grade = "INDUSTRIAL"` (cannot earn `APEX_ROBOTICS`).

### 4. P0-4 (True Ballistic Aerial Phase & Ground-Lock on Exported Sprint STLs) — **RESOLVED (PASS)**
Measured across all 10 sprint phases (`0.00..0.90`) directly on exported `trimesh` STLs:
- **Adult T-Rex (`1.24×`):**
  - `min(stl_min_z) = +0.000 mm` (zero floor penetration), `max(stl_min_z) = +0.467 mm`.
  - Smooth, monotonic crouch/rebound: `stl_max_z` progresses `322.01 → 318.38 → 311.88 → 312.86 → 317.70 → 322.01 mm` (`max_step_delta = 6.51 mm`; Round 1's `+28.1 mm` jump is completely eliminated; max `bed_shift_z` reduced from `+34.37 mm` to `+1.406 mm`).
- **Allosaurus (`1.50×`):**
  - `min(stl_min_z) = +0.000 mm` (zero floor penetration), genuine ballistic aerial lift at phases `0.40` & `0.90` with **`stl_min_z = +10.410 mm`** (`>= +4.0 mm` target!), `stl_max_z = 269.15 mm`, `heave = +4.31 mm`.
- **Utahraptor (`1.36×`):**
  - `min(stl_min_z) = +0.000 mm` (zero floor penetration), genuine ballistic aerial lift at phases `0.40` & `0.90` with **`stl_min_z = +13.043 mm`** (`>= +4.0 mm` target!), `stl_max_z = 256.29 mm`, `heave = +5.59 mm`.

### 5. P1-1, P1-2, P1-3, P2-1, P2-2 & 18/18 Roster Integrity — **RESOLVED (PASS)**
- **P1-1 (`/api/trex_pose_stl` via FastAPI `TestClient`):**
  - Omitted `eye_blink` at `phase=0.4722` (`mode=sprint`) returns real non-zero `eye_blink_01 = 0.9178` (~0.92), `bed_shift_z_mm = 0.0`, and `heave_mm = 2.424 / 3.951 / 3.771` across `v18.2`, `allosaurus`, and `utahraptor`.
  - Manual overrides (`eye_blink=0.25` → `0.25`, `eye_blink=0.0` → `0.0`) are honored cleanly.
- **P1-2 (Hardware-to-Mesh Vertical Sync):** `applyServoRigAngles` in `product_studio_addon.js` now computes `yOffset = heaveMmVal * effScale + bedShiftZ`, eliminating the `39.5 mm` sprint detachment.
- **P1-3 (Telemetry Wiring):** `eyelidHorn`, `linearJawPiston`, `shockPistonL/R`, `shockSpringL/R`, and QDD `hipHornL/R` all receive live non-zero telemetry during `stepWalk3D`.
- **18/18 Dinosaurs Pairwise AABB Overlap & Enclosure:** **18/18 PASS** — `0.000000 mm³` max pairwise overlap and `all_inside = True` on every single base dinosaur and SPEC v007 variant.
- **On-Disk Print Plate DFM Envelope:** **33/33 checked plate STLs** in `outputs/` pass `<= 240 mm XY` and `<= 250 mm Z` (`0` violations).

---

## Remaining Findings (0× P0, 2× P1, 2× P2)

### P1-R2-1: 2/68 Pytest Suite Regressions in `product_studio/tests/test_studio_api.py`
Running `product_studio/.venv/bin/pytest -q product_studio/tests/` yields **`66 passed, 2 failed`**:
1. **`test_trex_walk_telemetry_endpoint` (`test_studio_api.py:778`):**
   - `edition=v18.2` (`mode=walk`, `frames=36`) reports `max(|neck_yaw_deg|) = 2.826°`, failing `assert max(...) > 5.0`. (All other 5 editions pass at `11.47°–13.96°`.)
2. **`test_spec_v009_sprint_and_eye_blink_endpoints` (`test_studio_api.py:939`):**
   - `GET /api/trex_pose_stl?phase=0.25&mode=sprint&edition=allosaurus` returns `sprint_pushoff_ext_deg = -5.7445`, failing `assert float(telem.get("sprint_pushoff_ext_deg", 0.0)) > 0.0`.
   - Diagnostic sweep on Allosaurus sprint shows `sprint_pushoff_ext_deg` is negative across `0.00..0.25` (`-0.58°, -4.65°, -11.34°, -5.74°`) and only turns positive at `0.30..0.40` (`+1.62°..+7.44°`).

### P1-R2-2: Residual Inboard `legLateralY` & Utahraptor `cadLegBaseScale` in `product_studio_addon.js`
While vertical knee/ankle scaling is vastly improved (eliminating Round 1's `+31..+101 mm` vertical errors), mathematical comparison against actual scaled CAD constants (`Y_FEMUR_OUT_*`, `FEMUR_VEC_*`) shows two residual JS linkage offsets (`product_studio_addon.js:3310-3320, 3512-3522`):

| Species | Museum Scale | Actual Scaled Femur Outer Clevis Y | JS `legLateralY` / `coilover Y` | Lateral Offset | Leg Scale (JS vs Actual CAD) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Adult T-Rex** | `1.24×` | `71.92 mm` (`58.0 × 1.24`) | `70.00` / `74.96 mm` | **`-1.92` / `+3.04 mm` (PASS)** | `1.240` vs `1.240` (**exact**) |
| **Allosaurus** | `1.50×` | `67.20 mm` (`44.8 × 1.50`) | `52.50` / `56.40 mm` | **`-14.70` / `-10.80 mm` (inboard)** | `1.050` vs `1.050` (**exact**) |
| **Utahraptor** | `1.36×` | `60.93 mm` (`44.8 × 1.36`) | `52.50` / `56.04 mm` | **`-8.43` / `-4.89 mm` (inboard)** | `0.952` (`0.70`) vs `1.034` (`0.76`, `-8.6%`) |

- **Fix:** Scale `legLateralY` outboard anchor using the actual scaled femur clevis Y (or emit `knee_pos_mm` / `ankle_pos_mm` / `thigh_outer_y_mm` in `hardware_breakdown`), and set Utahraptor's `cadLegBaseScale` to `0.76` (matching `FEMUR_VEC_UR = (20.9, -44.764)`).

### P2-R2-1: Residual Legacy Servo Labels on Individual Sub-Plates `01` & `02` in `PRODUCT_PLATE_CATALOG`
- `product_studio/app/generators/product_studio.py:296-312`: While the `assembled` labels for `utahraptor_v1_0` and `allosaurus_v1_0` now accurately reflect `STS3250/STS3215 + 3S LiPo` and museum masses (`620.43 g` / `841.41 g PLA`), individual sub-plate labels `01` & `02` still mention `MG90S Bay`, `2× MG92B Hips`, and `2S 500mAh LiPo Belly`.

### P2-R2-2: Misleading `walk_zmp_margin_mm` Value When `gait_mode="sprint"`
- `product_studio/app/physics_engine.py:610-613`: When `gait_mode == "sprint"`, `walk_zmp_margin_mm` is computed from the single-stance sprint mesh's negative `signed_margin_mm` (`-21..-27 mm`), outputting `-30..-36 mm` even though the dinosaur's actual walk ZMP is `+13..+16 mm`.

---

## Mandatory Post-Loop Critic Report
- **What I Need / Wish I Had:** Physical bench verification of `CubeMars_AK60_6` thermal rise under sustained 6S sprint load and a real P1S test print of `varA/varB/varC` coupons in `idea-to-print/07_track/TRACKER.md` before any `SHIP` award.
- **Anything Running Wrong or Out of Sync:** `pytest` currently stands at **66/68** (2 regressions listed in `P1-R2-1`). Fixing those 2 tests + the 2-line JS `legLateralY`/`0.76` alignment will push SPEC v010 cleanly above **95 / 100 PASS**.
