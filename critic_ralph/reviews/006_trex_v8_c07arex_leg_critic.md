# Critic Audit — #006 Walking T-Rex `v8.0` (`@c07arex` Parallel-Linkage Leg Replication)

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v8_c07arex_leg/*.stl` (`15` printable plates + `trex_v8_assembled.stl`) + `outputs/trex_v8_c07arex_leg/trex_v8_metrics.json` + `outputs/trex_v8_c07arex_leg/trex_v8_preview.png` + `worker_ralph/cad/build_trex_v8_c07arex_leg.py`
- **Reference Baseline:** `critic_ralph/reviews/006_trex_v7_2_bench_ready_critic.md` (`v7.2.1`: `94.0 / 100`) + `ref_ralph/teardowns/c07arex_leg_mechanism_teardown.md`
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` + `product_studio/app/physics_engine.py` + independent pure-NumPy Möller–Trumbore raycasting + `manifold3d` pairwise boolean intersection
- **Rubric & Spec:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`) + `SPEC v004` (`ralph_part3_self_improving/SPEC.md`)
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(zero physical print logs in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full independent DFM, Möller–Trumbore raycast, `manifold3d` multi-phase collision, Y-plane pin-stackup, and 20-phase rigid-body physics verification complete; awaiting physical print of coupon, linkage kit, gears, and cheek plates)*

---

## Overall Verdict & Comparison vs. `v7.2.1` Baseline

| Metric | `v7.2.1` Bench-Ready | `v8.0` (`@c07arex` Leg) | Delta (`v8.0` vs `v7.2.1`) |
| :--- | :---: | :---: | :--- |
| **200-Rule Critic Score** | `94.0 / 100` | **`93.5 / 100`** | **`-0.5 pt`** *(major visual/kinematic & DFM leap tempered by 3 real physical bench catches below)* |
| **Verdict** | `REVISE` (`UNTESTED`) | **`REVISE` (`UNTESTED`)** | **Never `SHIP` without physical print in `TRACKER.md`** |
| **Printable Plates / Total Shells** | `15` / `40` | **`15` / `50`** | **`+10` shells** *(12-part flat `@c07arex` linkage kit on Plate `09`)* |
| **Watertight / Zero Voids / Zero Floating** | `15 / 15` | **`15 / 15`** (`+` assembled `WT=True`) | **`0` sealed voids, `0` floating shells** |
| **P1S Safe Envelope (`≤240 mm`)** | `15 / 15` (max `196.07 mm`) | **`15 / 15` (max `227.86 mm`)** | `≥28.14 mm` margin inside `256 mm` bed |
| **Plates at `100.0%` DFM** | `8 / 15` | **`9 / 15`** | **`+1` plate** *(both new leg plates `08` & `09` hit `0.00%` OH / `100%` DFM!)* |
| **Total Mass / Print Time (`dfm_engine.py`)** | `757.73 g` · `44.40 h` · `$15.16` | **`717.05 g` · `41.92 h` · `$14.34`** | **`-40.68 g` / `-2.48 h`** · **`0.0000 g` `metrics.json` drift** |
| **Min Component Bed Contact** | `110.8 mm²` (`shins_linkages`) | **`176.7 mm²`** (`tail_segments`) | **`+59.5%`** *(all leg links `≥346.9 mm²`!)* |
| **Assembled Showcase BBox (`mm`)** | `627.67 × 198.07 × 234.96` (`39` comps) | **`628.36 × 190.88 × 262.49` (`49` comps)** | **`-7.19 mm` tighter stance width** · `WT=True`, `WC=True`, `0` collisions (`7` phases) |
| **Raycast Through-Bores (`SPEC v004`)** | All checked OPEN | **`33 / 33` (`100.0%` OPEN)** | Independently confirmed `0` ray hits on all 33 bores |
| **Max Swing Foot Lift** | — | **`29.26 mm`** (`9.78–29.26 mm` range) | Cleanly inside `20–30 mm` `@c07arex` target |
| **20-Phase Gait Stability (Bare PLA, `15%`)** | `20 / 20` (`min +4.18 mm` @ `20%`) | **`20 / 20 STABLE`** (`min +1.57 mm` @ `ph=0.75`) | **`-2.61 mm` narrower min margin** (mean `13.97 mm`) |
| **20-Phase Gait Stability (`+320.4 g` RC, `15%`)** | `20 / 20` (`min +4.25 mm` @ `20%`) | **`20 / 20 STABLE`** (`min +1.50 mm` @ `ph=0.20`) | **`-2.75 mm` narrower min margin** (`+1.67 mm` @ `20%` infill; mean `12.92 mm`) |

> **Honest Critic Summary:** `T-Rex v8.0` is an impressive mechanical & visual leap that **genuinely replicates all 4 elements of `@c07arex`'s triple-parallelogram leg architecture** while passing every automated `SPEC v004` gate (`15/15` watertight, `9/15` @ `100%` DFM, `0.0000 mm³` collision across 7 phases, `33/33` raycast-OPEN bores, `29.26 mm` swing lift, `20/20` STABLE gait, and `0.0000 g` mass drift). However, independent engineering scrutiny caught **3 real physical bench-assembly watch items** that prevent scoring above `v7.2.1` until resolved in `v8.1`: (1) narrower **`+1.50 mm` min RC-loaded CoM stability margin**, (2) **cantilevered single-shear `M3` linkage pins spanning `4.1–5.1 mm` unsupported Y-plane air gaps** (`K_lug`, `Heel A`, `F_rear`), and (3) a **`hip_crank` kinematic grounding ambiguity** (`4× M3` PCD matches rotating `bull_gear`/`femur` while the kinematics hold `hip_crank` stationary at `theta_level`).

---

## 200-Rule Score Breakdown (`93.5 / 100`)

| Section | Score | Delta vs `v7.2.1` | Key Independently Verified Evidence |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | `0.0` | 100% original parametric `manifold3d` Python build (`build_trex_v8_c07arex_leg.py`) extracting `@c07arex` kinematics only; leaves `v7.2.1` untouched. (`-0.5`: final licensing/listing metadata pending.) |
| 2. Buyer Appeal & Demographic Fit | **10.0 / 10** | **`+0.5`** | Major visual & mechanical showcase upgrade verified in `trex_v8_preview.png`: exposed orange hip crank + upper push-rod, yellow dual-beam parallel Z-shin with crisp open daylight gaps, red raised digitigrade triangular heel rocker, and `2:1` rear hip gears. |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | `0.0` | **`15 / 15` printable STLs (`50/50` shells) + `49`-comp assembled showcase** independently confirmed `WT=True`, `WC=True`, **`0` sealed voids**, **`0` floating shells**, `0.0000 mm³` negative-cutter & 7-phase positive collisions, `0.000000 mm` linkage closure error. |
| 4. Bambu Lab P1S Build Volume & Orientation | **9.5 / 10** | `0.0` | **`15 / 15` `≤240 mm`** (max `227.86 mm`), **`9 / 15` @ `100.0%` DFM** (`+1` vs `v7.2.1`), `min_component_bed = 176.7 mm²` (`+59.5%`), **`-40.68 g` / `-2.48 h`** lighter & faster, **`0.0000 g` drift**. (`-0.5`: `04_chassis_core` remains `13.18 h`; `09_c07arex_linkages_plate` packs 12 flat links across `227.86 mm` — brim recommended.) |
| 5. Structural Strength, Walls & Overhangs | **9.0 / 10** | `0.0` | Both new leg plates (`08_tibia_metatarsus_pair` & `09_c07arex_linkages_plate`) print `100%` flat (**`0.00%` OH, `100.0%` DFM**) with strong XY layer grain along axial linkage loads. (`-1.0`: `6/15` plates still exceed `12%` OH, and `07_thighs_pair` jumped `14.05% → 22.06%` `oh45`/`oh60` due to the dual-ear knee clevis slot.) |
| 6. Tolerances, Joints & Fasteners | **9.0 / 10** | **`-0.5`** | Preserves `v7.2.1`'s full-width `M3 × 200 mm` tie-rod cheeks & `9.2 mm` X-web + **`33/33` raycast-OPEN bores**. **Deducted `-1.0` total** (`-0.5` vs `v7.2.1`) for cantilevered single-shear `M3` pins spanning **`4.1–5.1 mm` unsupported Y-plane air gaps** (`K_lug`, `Heel A`, `F_rear`) + `hip_crank` `4× M3` PCD grounding ambiguity. |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | `0.0` | Realistic `$14.34` PLA cost (`717.05 g`); dedicated Plate `09` allows printing the entire linkage kit in accent PLA+/PETG with zero AMS purge waste. (`-1.0`: no pre-painted `.3mf` plates yet; PETG/5-wall spec needed for `09_c07arex_linkages_plate` & `14_gearbox_cheeks`.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **9.5 / 10** | **`-0.5`** | Authentic 4-element `@c07arex` triple-parallelogram leg (`29.26 mm` swing lift, `0.0000 mm³` collision, `20/20` STABLE bare & RC-loaded). **Deducted `-0.5`** for narrower **`min +1.50 mm` RC-loaded CoM stability margin** (`vs +4.25 mm` in `v7.2.1`) and `hip_crank` grounding clarification needed before physical build. |
| 9. Visual Verification, Renders & Documentation | **9.5 / 10** | `0.0` | Crisp dual-panel color-coded `trex_v8_preview.png` (full side profile + unobstructed left-leg cutaway) and `0.0000 g` drift `trex_v8_metrics.json`. (`-0.5`: stale `"trex_v7_2_14_gearbox_cheeks.stl"` string in `trex_v8_metrics.json` L32; no standalone `designs/006_trex_v8_c07arex_leg.md` M3 pin/spacer BOM yet.) |
| 10. Continuous Improvement, Tracking & Test Evidence | **8.5 / 10** | `0.0` | Clean additive evolution (`outputs/trex_v8_c07arex_leg/`) preserving `v7.2.1`; strict 4-agent lane separation. (`-1.5`: **`UNTESTED` physically** — zero printed plates in `idea-to-print/07_track/TRACKER.md`.) |
| **TOTAL** | **`93.5 / 100`** | **`-0.5 pt`** | **Verdict: `REVISE` (`UNTESTED` — Bench-Tune `v8.1` Before Full Print)** |

---

## Independent DFM Audit — All 15 Printable Plates (`dfm_engine.py`)

*Independently executed directly on `outputs/trex_v8_c07arex_leg/*.stl` via `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT / WC | Comps | Voids / Float | BBox (`mm`) | Flat Bed (`mm²`) | Min Comp (`mm²`) | `>45°` OH | `>60°` OH | DFM | Mass (`g`) | Drift (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v8_00_coupon_varABC.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `96.00 × 36.00 × 18.00` | `3,456.0` | `3,456.0` | `0.76%` | `0.45%` | **`100.0%`** | `17.26` | `0.0000` | `1.03` |
| `trex_v8_01_skull_upper.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `117.24 × 68.59 × 46.92` | `1,684.3` | `1,684.3` | **`13.13%`** | `8.12%` | `83.3%` | `48.73` | `0.0000` | `2.90` |
| `trex_v8_02_jaw_lower.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `97.57 × 58.90 × 24.51` | `216.6` | `216.6` | **`20.81%`** | **`13.60%`** | `83.3%` | `18.69` | `0.0000` | `1.14` |
| `trex_v8_03_neck_pack.stl` | ✅ / ✅ | `3/3` | `0 / 0` | `106.00 × 64.20 × 63.76` | `855.0` | `273.6` | **`14.61%`** | `9.87%` | `83.3%` | `42.87` | `0.0000` | `2.64` |
| `trex_v8_04_chassis_core.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `170.00 × 84.00 × 98.00` | `1,728.5` | `1,728.5` | **`14.95%`** | **`13.80%`** | `83.3%` | `229.89` | `0.0000` | `13.18` |
| `trex_v8_05_torso_ribs_L_R.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `134.89 × 194.26 × 52.66` | `1,325.2` | `329.8` | **`14.91%`** | **`12.87%`** | `83.3%` | `83.26` | `0.0000` | `4.84` |
| `trex_v8_06_forearms_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `90.78 × 28.40 × 13.50` | `517.3` | `258.6` | `5.28%` | `3.79%` | **`100.0%`** | `4.27` | `0.0000` | `0.29` |
| `trex_v8_07_thighs_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `128.80 × 77.40 × 15.00` | `676.3` | `338.2` | **`22.06%`** | **`22.06%`** | `83.3%` | `24.02` | `0.0000` | `1.40` |
| `trex_v8_08_tibia_metatarsus_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `109.20 × 121.20 × 6.40` | `2,514.1` | `485.6` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `12.34` | `0.0000` | `0.71` |
| `trex_v8_09_c07arex_linkages_plate.stl` | ✅ / ✅ | `12/12` | `0 / 0` | `227.86 × 90.28 × 4.00` | `5,144.0` | `346.9` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `21.58` | `0.0000` | `1.22` |
| `trex_v8_10_feet_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `131.52 × 109.00 × 30.80` | `5,832.5` | `821.0` | `2.51%` | `1.53%` | **`100.0%`** | `40.12` | `0.0000` | `2.35` |
| `trex_v8_11_tail_segments.stl` | ✅ / ✅ | `10/10` | `0 / 0` | `196.07 × 123.09 × 41.70` | `3,127.8` | `176.7` | `5.83%` | `5.40%` | **`100.0%`** | `91.48` | `0.0000` | `5.25` |
| `trex_v8_12_belly_tray.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `122.00 × 58.00 × 25.20` | `6,339.3` | `6,339.3` | `0.67%` | `0.67%` | **`100.0%`** | `37.28` | `0.0000` | `2.17` |
| `trex_v8_13_hip_gears.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `87.68 × 69.68 × 10.00` | `2,201.9` | `204.2` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `13.45` | `0.0000` | `0.79` |
| `trex_v8_14_gearbox_cheeks.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `170.20 × 33.20 × 59.60` | `3,751.1` | `1,875.5` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `31.81` | `0.0000` | `2.01` |
| **TOTAL (15 Plates)** | **15/15** | **50/50** | **`0 / 0`** | **All `≤227.86 mm`** | **All `≥216.6`** | **All `≥176.7`** | *6 warn* | *Tree sup.* | **`9 @ 100%`** | **`717.05 g`** | **`0.0000 g`** | **`41.92 h`** |

- **Assembled Showcase (`trex_v8_assembled.stl`):** `98,222` tris · `628.36 × 190.88 × 262.49 mm` · `49` comps · `WT=True` · `WC=True`.

---

## Deep Scrutiny — `@c07arex` Leg Replication & Physical Bench Catches

### 1. What Passed Cleanly (Independently Verified)
- **Authentic 4-Element `@c07arex` Replication (`trex_v8_preview.png` + CAD):**
  1. Rear-stacked `DS3218MG` + `12T:24T` `2:1` spur gears + eccentric hip crank (`r = 15.652 mm`) + front-upper push rod (`L = 62.129 mm`, orange) → knee bell-crank (`K_lug`).
  2. Dual-beam upper parallelogram (`tibia` + `upper_para_link`, both `60.000 mm`, `16.0 mm` perp offset, crisp daylight slot) → raised digitigrade triangular heel bell-crank (red rocker).
  3. Dual-beam lower parallelogram (`metatarsus` + `lower_para_link`, both `40.853 mm`, `16.0 mm` perp offset, crisp daylight slot) → dual spaced foot heel ears (`F` + `F_rear`).
  4. Broad 3-toed flat foot with hinged curling toe rack (`M3` knuckle + elastic return band) achieving **`29.26 mm` max swing lift**.
- **Zero Collisions & 100% Open Bores (`SPEC v004`):** Independent `manifold3d` boolean check across all 7 gait phases (`0.00` to `0.85`) returned **`0` hits (`0.0000 mm³`)**; independent Möller–Trumbore raycasting confirmed **`33 / 33` (`100.0%`) OPEN through-bores**.

### 2. BENCH WATCH ITEM #1 — Narrower CoM Stability Margin (`min +1.50 mm` RC-Loaded)
- Independently verified across 20 gait phases:
  - **`15%` infill (matches `trex_v8_metrics.json`):** Polymer-only `20/20 STABLE` (`min = +1.57 mm` @ `ph=0.75`, mean `13.97 mm`); `+320.4 g` RC-loaded `20/20 STABLE` (**`min = +1.50 mm` @ `ph=0.20`**, mean `12.92 mm`).
  - **`20%` infill (matches `v7.2.1` baseline):** Polymer-only `20/20 STABLE` (`min = +1.57 mm` @ `ph=0.75`); `+320.4 g` RC-loaded `20/20 STABLE` (**`min = +1.67 mm` @ `ph=0.20`**, mean `12.98 mm`).
- **Why This Matters on the Bench:** Compared to `v7.2.1`'s `+4.25 mm` minimum RC margin, **`+1.50 mm` is `2.8×` narrower**. Under real dynamic walking (servo start/stop inertia, battery wire drag, or slight table tilt), a `1.5 mm` static margin can tip laterally at the `ph=0.20` / `ph=0.75` single-support transitions. Adding `4–6 mm` of medial plantar pad width or tuning the `90 g` 2S LiPo fore-aft/lateral position in `belly_tray` will restore a comfortable `≥4.0 mm` margin.

### 3. BENCH CATCH #2 — Cantilevered Single-Shear `M3` Pins & `4.1–5.1 mm` Y-Plane Air Gaps
Independently audited every linkage joint Y-plane stackup (`|Y|` in `mm`) from `build_trex_v8_c07arex_leg.py`:

| Joint | Linked Parts (`\|Y\|` Ranges in `mm`) | Total Pin Span | Inter-Part Air Gaps | Shear Mode & Bench Hardware Need |
| :--- | :--- | :---: | :---: | :--- |
| **Hip Crank Pin `C`** | `hip_crank [71.7, 75.7]` → `upper_pushrod [67.4, 70.9]` | `8.3 mm` | `[0.8]` | Single-shear (`M3 × 14 mm` + nyloc + `0.8 mm` washer) |
| **Knee Lug `K_lug`** | `knee_bellcrank [58.8, 62.3]` → `upper_pushrod [67.4, 70.9]` | `12.1 mm` | **`[5.1]`** | **Cantilevered single-shear across `5.1 mm` air gap** (must use `5.0 mm` M3 spacer sleeve + `M3 × 18 mm` + nyloc!) |
| **Knee Main `K`** | `femur_in [43.0, 46.5]` → `tibia [47.3, 53.7]` → `femur_out [54.5, 58.0]` → `knee_bellcrank [58.8, 62.3]` | `19.3 mm` | `[0.8, 0.8, 0.8]` | Double-shear tibia + outboard single-shear bell-crank (`M3 × 25 mm` + nyloc + washers) |
| **Upper Para `U1` / `U2`** | `bellcrank [58.8, 62.3]` → `upper_para_link [63.1, 66.6]` | `7.8 mm` | `[0.8]` | Single-shear (`M3 × 14 mm` + nyloc + `0.8 mm` washer) |
| **Heel Main `A`** | `metatarsus [41.5, 46.5]` → `tibia [47.3, 53.7]` → `heel_bellcrank [58.8, 62.3]` | `20.8 mm` | `[0.8,` **`5.1`**`]` | **Cantilevered single-shear across `5.1 mm` air gap** (must use `5.0 mm` M3 spacer sleeve + `M3 × 25 mm` + nyloc!) |
| **Lower Para `L1`** | `heel_bellcrank [58.8, 62.3]` → `lower_para_link [63.1, 66.6]` | `7.8 mm` | `[0.8]` | Single-shear (`M3 × 14 mm` + nyloc + `0.8 mm` washer) |
| **Foot Front `F`** | `foot_in [34.2, 38.2]` → `metatarsus [41.5, 46.5]` → `foot_out [49.8, 53.8]` | `19.6 mm` | `[3.3, 3.3]` | Double-shear w/ `3.3 mm`/side roll clearance (`M3 × 25 mm` + nyloc + centering washers) |
| **Foot Rear `F_rear`** | `foot_rear_ear [55.0, 59.0]` → `lower_para_link [63.1, 66.6]` | `11.6 mm` | **`[4.1]`** | **Cantilevered single-shear across `4.1 mm` air gap** (must use `4.0 mm` M3 spacer/bush + `M3 × 18 mm` + nyloc!) |

- **Critical Assembly Note:** Without `4.0–5.0 mm` M3 spacer sleeves (or molded boss standoffs) and **M3 nylon-insert locknuts (nyloc)** at `K_lug`, `Heel A`, and `F_rear`, tightening standard `M3` screws will pull the `3.5 mm` PLA links sideways out of plane and bind the parallelograms.

### 4. BENCH CATCH #3 — `hip_crank` Kinematic Grounding Ambiguity (`4× M3` PCD vs. `theta_level`)
- In `build_v8_posed_parts()` (L582–586), `femur` and `bull_gear` rotate by `hip_ang = ±16°`, while `hip_crank` is held stationary at `theta_level` (`-body_pitch_deg`) so that Stage 1 (`H→K || C→K_lug`) acts as a level-holding parallelogram.
- However, `build_v8_hip_crank()` (L285–290) cuts the **exact same `4× M3` `Ø14.0 mm` PCD** bolt circle as `bull_gear` and `femur` (independently verified OPEN at `45°, 135°, 225°, 315°`). If a builder bolts `hip_crank` to `bull_gear`/`femur` through those 4 holes, `hip_crank` will rotate *with* `femur` instead of holding `theta_level`, locking Stage 1 rigid!
- **Fix for `v8.1`:** Remove the `4× M3` PCD holes from `hip_crank` and add an **anti-rotation anchor tab/pin to `chassis_core` or `gearbox_cheek`** (with a smooth `Ø8.2 mm` free-running bore on the hip axle) so `hip_crank` is unambiguously grounded to the frame.

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all `15` plates + assembled showcase watertight, `0` sealed voids, `0` floating parts, all `≤227.86 mm`, `0` negative/positive collisions, `33/33` OPEN bores, `20/20` STABLE gait, zero IP violations).
- **Active Warnings (Block `SHIP` Until Resolved):**
  - **`DN-06` / `DO-06`:** `6 / 15` plates exceed `12%` `>45°` OH (worst: `07_thighs_pair.stl` at `22.06%` `oh45`/`oh60` — use Tree Auto + White Support PLA interface).
  - **`DO-15` (Fasteners & Joint Stackups):** Single-shear `M3` pins across `4.1–5.1 mm` air gaps (`K_lug`, `Heel A`, `F_rear`) require M3 spacer sleeves + nyloc nuts; `hip_crank` grounding tab needed.
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** Zero physical prints logged in `idea-to-print/07_track/TRACKER.md`. Verdict MUST remain **`REVISE` (`UNTESTED`)**.

---

## Top 5 Concrete Fixes for `v8.1` (Fast Path to `95.5+ / 100` & Bench Print)

1. **Ground `hip_crank` Cleanly (`build_trex_v8_c07arex_leg.py` L269–291):** Remove the `4× M3` rotating bull-gear PCD holes from `hip_crank` and add a stationary anti-rotation pin/tab anchoring `hip_crank` to `chassis_core` or `gearbox_cheek` so it cannot accidentally be bolted to the rotating `bull_gear`/`femur`.
2. **Add Molded Spacer Bosses or Printed Spacer Sleeves on Plate `09`:** Add `6×` printable `M3` spacer sleeves (`4× 5.0 mm` for `K_lug` & `Heel A`, `2× 4.0 mm` for `F_rear`) right onto `trex_v8_09_c07arex_linkages_plate.stl` (zero extra print time!) so every single-shear `M3` pin clamps solidly with **M3 nyloc nuts + washers**.
3. **Restore `≥4.0 mm` RC-Loaded CoM Stability Margin:** Widen the medial plantar pad of `foot_hub_l/r` by `+4.0 mm` (or shift the `90 g` 2S LiPo bay slightly) to lift `min` RC-loaded stability margin from `+1.50 mm` back to `≥+4.0 mm` for confident dynamic walking.
4. **Fix Stale Plate Filename in `trex_v8_metrics.json` & Write Standalone `v8` BOM:** Update `drivetrain_status.outboard_gearbox_cheek_plate.plate_file` to `"trex_v8_14_gearbox_cheeks.stl"` and create `designs/006_trex_v8_c07arex_leg.md` listing exact `M3` screw lengths (`M3×14`, `M3×18`, `M3×25`), `M3` nyloc nut count (`18×`), and `M3` washer/spacer counts.
5. **Print Fast Leg Bench-Test Pack First (`4.0 h` total):** Print `00_coupon` (`1.03 h`), `08_tibia_metatarsus_pair` (`0.71 h`), `09_c07arex_linkages_plate` (`1.22 h`, 5-wall PETG/PLA+), and `13_hip_gears` (`0.79 h`) to physically verify `Ø3.5 mm` `M3` pivot slip-fit and smooth parallelogram articulation before committing to `04_chassis_core` (`13.18 h`).

---

## Mandatory Post-Loop Report

- **What I Need / Wish I Had:** Physical print & caliper feedback from `trex_v8_00_coupon_varABC.stl`, `trex_v8_08_tibia_metatarsus_pair.stl`, and `trex_v8_09_c07arex_linkages_plate.stl` (confirming `Ø3.5 mm` M3 pivot clearance and single-shear stiffness with nyloc nuts + spacers), plus caliper verification of the user's `DS3218MG` spline offset (`10.0 mm` assumed) and `25T`-to-`Ø6 mm` coupler.
- **Anything Running Wrong or Out of Sync:**
  - `trex_v8_metrics.json` L32 still lists `"plate_file": "trex_v7_2_14_gearbox_cheeks.stl"` instead of `"trex_v8_14_gearbox_cheeks.stl"`.
  - `hip_crank` shares the rotating `4× M3` `Ø14.0 mm` PCD bolt circle with `bull_gear`/`femur` while posed as a stationary `theta_level` crank — must clarify/ground before assembly.
  - `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html` still point to `v7.2.1` (outside Critic lane — leave to Producer/Website lanes).
