# Independent Critic Audit: `#006 Walking T-Rex v15.2` (`trex_v15_2_high_lift_curl`)

- **Lane:** `critic_ralph/` (Independent Critic — strictly read-only on Producer CAD/specs)
- **Audited Artifacts:**
  - [build_trex_v15_2_high_lift_curl.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v15_2_high_lift_curl.py)
  - [metrics.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v15_2_high_lift_curl/metrics.json)
  - [trex_v15_2_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v15_2_high_lift_curl/trex_v15_2_preview.png)
  - Exported plates (`15/15` `.stl` + `15/15` `.3mf`) in `outputs/trex_v15_2_high_lift_curl/`
- **Baseline Comparison:** [006_trex_v15_1_all6_servos_verified_critic.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/reviews/006_trex_v15_1_all6_servos_verified_critic.md) (`93.5 / 100 PASS — CAD VERIFIED`, `0 P0 / 0 P1 / 2 P2`)
- **Reference Standards:** [SERVO_ENGINEERING_GATE.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/SERVO_ENGINEERING_GATE.md) | [RUBRIC_200_RULES.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/RUBRIC_200_RULES.md) | [HARD_20_DONTS_AND_20_DOS.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/HARD_20_DONTS_AND_20_DOS.md) | [TRACKER.md](file:///Users/mileschamberlain/3d-design-p1s/idea-to-print/07_track/TRACKER.md)

---

## Verdict & Score

| Metric | `v15.1` Audit | `v15.2` Independent Audit | Status |
| :--- | :--- | :--- | :--- |
| **Overall 200-Rule Score** | `93.5 / 100` | **`91.5 / 100`** | **`-2.0 pts` (1 P0 Assembly Regression)** |
| **Verdict** | `PASS — CAD VERIFIED` | **`REVISE — FAIL (1 P0)`** | **1 P0 / 0 P1 / 0 P2** |
| **Physical Print Status** | `UNTESTED` | **`UNTESTED`** *(0 real print logs in `TRACKER.md`)* | **Cannot award `SHIP` yet** |
| **High-Lift Stride (`Gate 5`)** | Standard lift | **Walk `40.52 mm` (`41.65` 120-ph) / Run `44.40 mm` (`45.01` 120-ph)** | **VERIFIED PASS** |
| **Deep Toe Curl (`Gate 5 / 3C`)** | `[-28°, +28°]` | **Walk `[-42°, +42°]` / Run `[-44°, +44°]`, `±45°` = `0.000000 mm³`** | **VERIFIED PASS** |
| **P2-2 Extreme-Yaw Ear Clearance** | `0.35 mm³` brush | **`0.000000 mm³`** (`04b` `±22°`, `tail_0` `±20°`, 7 angles each) | **FIXED & VERIFIED** |
| **P2-1 `Neck Pitch` 4× M2.5 Bores** | Upper 2 open (`0.0 mm³`) | **4/4 solid (`306.6–310.0 mm³`) — BUT SERVO IS TRAPPED (P0!)** | **P0 FAIL (SHIP-IN-A-BOTTLE)** |
| **DFM / LiPo / Arc Slot / Stability** | `15/15` `100%` DFM | **`15/15` `100%` DFM (`816.17 g`), LiPo `0.0000`, Walk `+12.40` / Run `+6.11 mm`** | **VERIFIED PASS** |

> **Executive Summary:** `v15.2` nails every kinematic and clearance upgrade — dramatic high-lift stride (`40.52 mm` Walk / `44.40 mm` Run at 24-ph; `41.65 mm` / `45.01 mm` at 120-ph), deep `±42°/±44°` raptorial up/down toe curl with **`0.000000 mm³`** collision even at `±45°` + combined extremes, and complete elimination of the `v15.1` `0.35 mm³` extreme-yaw ear-corner brush (`0.000000 mm³` on both `04b_neck_swivel_yoke` and `tail_0`). **HOWEVER, independent physical insertion-path auditing caught a P0 assembly defect introduced by the P2-1 bridge tab:** the integral `Y = [+4.0, +11.0], Z = [+35.3, +42.0]` retaining-ear bridge traps the `Neck Pitch MG996R` **ship-in-a-bottle** inside `04a_chassis_core` because the `+Y` outer wall (`Y = [+31.0, +34.5]`) is solid PLA (`3,360.0 mm³`) and both top openings (`25.8 mm` rear, `20.0 mm` front) are narrower than the `MG996R`'s minimum `YZ` dimension (`40.7 mm`). Static `Gate 2C` reads `0.000000 mm³` only when the servo is teleported in place; a real builder cannot physically insert the servo without cutting the bridge off. Opening the `+Y` outer wall (`Y = [+21.8, +34.5]`) for lateral `+Y` slide-in (behind `05_torso_clamshell_l`) or making the upper retention bridge a bolt-on strap will cleanly resolve this P0. Design also remains strictly **`UNTESTED`** physically (`0` print logs in `TRACKER.md`).

---

## Independent `manifold3d` & STL Verification Results

### 1. [P0 — FAIL] `Neck Pitch MG996R` Physical Insertion Path ("Ship-in-a-Bottle" Trap)
- **What Passed (Static Fit & Bores):**
  - All `4×` M2.5 mounting bores in `04a_chassis_core` (`Y = [4.0, 11.0]`) engage solid PLA with open bores:
    - `lo_rear (10.0, -9.9)`: **`309.96 mm³`** solid annulus, bore clear = `0.000000 mm³`
    - `lo_front (20.0, -9.9)`: **`309.96 mm³`** solid annulus, bore clear = `0.000000 mm³`
    - `hi_rear (10.0, +38.9)`: **`306.59 mm³`** solid annulus, bore clear = `0.000000 mm³`
    - `hi_front (20.0, +38.9)`: **`306.59 mm³`** solid annulus, bore clear = `0.000000 mm³`
  - Static `Gate 2C` (all 6 servos + ears + horns + oversized `R = 12.5 × 10 mm` pulley + lateral tendons) = **`0.000000 mm³`**.
  - Underside of the bridge tab at `Z = +35.3 mm` is a `144.2 mm²` (`20.6 × 7.0 mm`) flat bridge — printable on P1S.
- **Why It Fails (Physical Assembly Impossibility):**
  - `Neck Pitch MG996R` real body+ears bounds: `X = [5.15, 24.85]` (`19.7 mm`), `Y = [-21.45, +21.45]` (`42.9 mm`), `Z = [-12.75, +41.75]` (`40.7 mm` body / `54.5 mm` across ears).
  - Because the bay `X` width is `20.6 mm` (`0.9 mm` clearance), the servo cannot rotate around `Y` or `Z` — it is constrained strictly to the `YZ` plane.
  - Independent `manifold3d` boundary & swept-path checks on `04a_chassis_core`:
    - **Integral bridge tab (`X=15, Y=[4..11], Z=[35.3..42.0]`):** **`867.02 mm³`** solid PLA, splitting the top `+Z` opening into a `25.8 mm` rear slot (`Y=[-21.8, +4.0]`) and a `20.0 mm` front slot (`Y=[+11.0, +31.0]`). Both are strictly smaller than the servo's minimum `YZ` dimension (`40.7 mm`).
    - **Straight `+Z` drop-in sweep (`dz = +2..+30 mm`):** Collides with `04a_chassis_core` by **`213.74 → 852.95 mm³`**. Tilted `+Z` insertion grid search (`rx = 5°..60°`, `dy = -4..+4`, `dz = 8..25`): **zero collision-free poses**.
    - **`+Y` outer wall (`X=15, Y=[+31.0..+34.5], Z=[-6..+42]`):** **`3,360.0 mm³`** solid PLA (raycast from `Y=+15` along `+Y` hits wall twice at `Z = 0.0, 14.5, 25.0, 38.9`). Straight `+Y` slide-in collides by **`1,758.4 → 6,964.9 mm³`**.
    - **`-Y` outer wall (`Y=[-34.5..-21.8]`):** **`12,192.0 mm³`** solid PLA.
    - **`-Z` floor (`Z=[-30..-7]`):** **`12,977.53 mm³`** solid PLA.
- **Required Fix (for `v15.3`):**
  1. **Option A (Recommended — zero extra parts):** Extend the `neck_pitch_mg996r` bay cutter cleanly through the `+Y` outer wall (`Y = [+21.8, +36.0]`, `X = [4.7, 25.3]`, `Z = [-13.5, +42.0]`) so the `MG996R` slides in laterally from `+Y` underneath the `Z = +35.3` retaining-ear bridge tab before bolting on `05_torso_clamshell_l` (verify `04a` wall continuity & `05_torso_clamshell_l` horn clearance).
  2. **Option B:** Remove the integral bridge tab and add a bolt-on top retention strap so `+Z` drop-in remains unobstructed.
  3. **Add `Gate 2D` Swept Insertion-Path Verification:** Confirm every one of the 6 servos translates from its installed pose to outside the housing with **`0.000000 mm³`** collision.

### 2. High-Lift Stride + Deep `-42°/+42°` Walk & `-44°/+44°` Run Toe Curl (`Gate 5` & `Gate 3C`) — **VERIFIED PASS**
- **Swing Lift Clearance (Independently swept across 24, 40, and 120 phases):**
  - `WALK`: 24-phase = **`40.52 mm`** (`>= 36.0 mm`), true 120-phase peak = **`41.65 mm`** (`ph = 0.2583`).
  - `RUN`: 24-phase = **`44.40 mm`** (`>= 44.0 mm`), true 120-phase peak = **`45.01 mm`** (`ph = 0.1583`).
- **Foot Pitch & Deep Raptorial Toe Curl:**
  - `WALK`: Foot pitch **`[-12.0°, +45.0°]`**, toe curl **`[-42.0°, +42.0°]`**.
  - `RUN`: Foot pitch **`[-12.0°, +45.0°]`**, toe curl **`[-44.0°, +44.0°]`**.
- **Peak Collision Audits (`0.000000 mm³` across all pairs):**
  - `bench_toe_p45 (l_hip=-28°, toe=+45°)` → **`0` hits (`0.000000 mm³`)**
  - `bench_toe_m45 (l_hip=+25°, toe=-45°)` → **`0` hits (`0.000000 mm³`)**
  - `combined_ext_A` (`l_hip=-28°, r_hip=+25°, neck_yaw=+22°, neck_pitch=+15°, jaw=0°, tail_yaw=-20°`) → **`0` hits (`0.000000 mm³`)**
  - `combined_ext_B` (`l_hip=+25°, r_hip=-28°, neck_yaw=-22°, neck_pitch=-15°, jaw=38°, tail_yaw=+20°`) → **`0` hits (`0.000000 mm³`)**
  - Peak high-lift `walk (ph=0.835, lift=34.25 mm, toe=-42°)` & `run (ph=0.775, lift=32.88 mm, toe=-44°)` → **`0` hits (`0.000000 mm³`)**

### 3. P2-2 Extreme-Yaw Ear-Corner Clearance (`04b` & `tail_0`) — **VERIFIED PASS (`0.000000 mm³`)**
- `04b_neck_swivel_yoke` vs `neck_yaw_mg996r` body+ears across `{-22°, -15°, -10°, 0°, +10°, +15°, +22°}`: **`0.000000 mm³`** at all 7 angles *(down from `0.3524 mm³` in `v15.1`)*.
- `tail_0` vs `tail_yaw_mg996r` body+ears across `{-20°, -15°, -10°, 0°, +10°, +15°, +20°}`: **`0.000000 mm³`** at all 7 angles *(down from `0.3564 mm³` in `v15.1`)*.

### 4. Plates, DFM, `Gate 2B`, `Gate 3B/4B`, Stability & Visual Preview — **VERIFIED PASS**
- **Plates (`15/15` `.stl` & `.3mf` reloaded from disk):** All `15/15` exist, watertight, `<= 240 mm`, exact component counts, **`100.0%` DFM**, `max_oh45 = 8.35%`, mass sum **`816.17 g`** (`0.0000 g` drift). `04_chassis_core.stl` splits into 3 components (`475.7 / 20.34 / 4.51 cm³`) matching raw CAD identically.
- **`Gate 2B` LiPo Fit:** `69 × 35 × 18 mm` = **`0.000000 mm³`**; oversized `70 × 36 × 19 mm` = **`0.000000 mm³`**.
- **`Gate 4B` Arc Slot (Independently Verified on BOTH L & R):**
  - Left (`+38.5`) & Right (`-38.5`) identical: `outer = 276.40 mm³`, `inner = 206.62 mm³`, `rear_stop = 52.30 mm³`, `front_stop = 52.30 mm³`, `open_channel = 0.000000 mm³`.
- **Stability & Steady Body (20-phase independent check):**
  - `WALK RC (+430.4 g)`: **`20/20` STABLE**, min = **`+12.40 mm`**, mean = `+22.93 mm`, `pelvis_x_p2p = 0.000000 mm`.
  - `RUN RC (+430.4 g)`: **`20/20` STABLE**, min = **`+6.11 mm`**, mean = `+18.53 mm`, `pelvis_x_p2p = 0.000000 mm`.
- **Visual Audit ([trex_v15_2_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v15_2_high_lift_curl/trex_v15_2_preview.png)):** Panel 1 clearly shows the high-lift mid-swing stride (`+34.2 mm` at `ph=0.835`) with `-42°` curled raptorial claws well clear of the floor; Panel 2 shows `+20°` neck swivel + `-18°` dual-shear tail sway; Panel 3 shows the telescoping cervical collar and `0..38°` overbite jaw; Panel 4 cleanly demonstrates the 3-state foot cycle (Flat → `+45°` Heel-Off Peel → High-Lift `-42°` Claw Curl).

---

## 200-Rule Rubric Breakdown (`91.5 / 100 — REVISE / 1 P0 FAIL`)

| Section | `v15.1` | `v15.2` | Evidence & Deductions |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | `9.6` | **`9.6 / 10`** | 100% original parametric 6-servo rigid-torso + dual-shear swivel CAD |
| 2. Buyer Appeal & Demographic Fit | `9.4` | **`9.6 / 10`** | Dramatic high-lift stride + raptorial claw curl; `-0.4` subtle residual segment stepping |
| 3. Mesh Integrity & CAD Architecture | `9.8` | **`9.9 / 10`** | `15/15` watertight `.stl`+`.3mf`, `0.000000 mm³` yaw ear clearance & `±45°` curl |
| 4. Bambu Lab P1S Build Volume & Orientation | `9.9` | **`9.9 / 10`** | `15/15` `100%` DFM, `max_oh45=8.35%`, `48.4°` gabled roof, `144.2 mm²` bridgeable tab |
| 5. Structural Strength, Walls & Overhangs | `9.5` | **`9.7 / 10`** | `306.6–310.0 mm³` solid PLA around all 4 Neck Pitch bores + dual-shear `tail_0` |
| 6. Tolerances, Joints & Fasteners | `9.3` | **`9.6 / 10`** | `0.000000 mm³` extreme-yaw clearance, 4/4 M2.5 bores, `64/64` OPEN bores |
| 7. Materials, AMS Color & Slicing Strategy | `9.5` | **`9.5 / 10`** | Clean PLA/PETG/TPU split + `15/15` `.3mf` |
| 8. Electronics, Kinematics & Real Hardware Fit | `9.5` | **`6.5 / 10`** | **-3.0 P0 FAIL:** `Neck Pitch MG996R` is ship-in-a-bottle trapped in `04a_chassis_core` (blocked on `+Z` by `852.95 mm³` bridge & on `+Y` by `3,360 mm³` outer wall); static fit & kinematics otherwise exemplary |
| 9. Visual Verification, Renders & Documentation | `9.0` | **`9.1 / 10`** | Crisp 4-panel preview w/ 3-state foot cycle; `-0.9` strictly `UNTESTED` physically |
| 10. Continuous Improvement, Tracking & Test Evidence | `8.0` | **`8.1 / 10`** | `-1.0` `0` physical prints; `-0.9` `TRACKER.md` on `v15.1` & missing `Gate 2D` insertion-path check |
| **TOTAL** | `93.5` | **`91.5 / 100`** | **`REVISE — FAIL (1 P0: Neck Pitch Servo Insertion Trap; Physically UNTESTED)`** |

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:**
  1. **Producer Fix (`v15.3`):** Open the `+Y` outer wall (`Y = [+21.8, +36.0]`) of the `Neck Pitch MG996R` bay in `04a_chassis_core` so the servo slides in laterally from `+Y` underneath the `Z = +35.3` bridge tab (or make the top bridge a bolt-on strap), and add an automated **`Gate 2D` Swept Insertion-Path Check** verifying all 6 servos can physically enter their bays with `0.000000 mm³` collision.
  2. **Physical Print Logs (Required for `SHIP`):** Print `00_coupon_varABC.stl` + `04_chassis_core.stl` on the Bambu P1S and log caliper + servo drop-in results in `idea-to-print/07_track/TRACKER.md`.
- **Anything Running Wrong or Out of Sync:** `Gate 2C` currently tests only static in-place servo fit (which allowed the ship-in-a-bottle bridge tab to pass silently); `idea-to-print/07_track/TRACKER.md` is still on `v15.1` (`815.68 g`) and should be updated once `v15.3` resolves the P0 trap.
