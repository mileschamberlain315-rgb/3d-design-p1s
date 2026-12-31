# Independent Critic Audit: `#009A T-Rex Compact M1` (`~65% Real Micro-Servo Edition`)

- **Lane:** `critic_ralph/` (Independent Critic — strictly read-only on Producer CAD/specs)
- **Audited Artifacts:**
  - [build_trex_compact_m1_65pct.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_compact_m1_65pct.py)
  - [metrics.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_compact_m1_65pct/metrics.json)
  - [trex_compact_m1_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_compact_m1_65pct/trex_compact_m1_preview.png)
  - Exported plates (`9/9` `.stl` + `9/9` `.3mf`) in `outputs/trex_compact_m1_65pct/`
- **Reference Standards:** [CRITIQUE_RULES.md](file:///Users/mileschamberlain/3d-design-p1s/rules/CRITIQUE_RULES.md) | [RUBRIC_200_RULES.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/RUBRIC_200_RULES.md) | [HARD_20_DONTS_AND_20_DOS.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/HARD_20_DONTS_AND_20_DOS.md) | [TRACKER.md](file:///Users/mileschamberlain/3d-design-p1s/idea-to-print/07_track/TRACKER.md)

---

## Verdict & Score

| Metric | Independent Critic Audit Result | Status |
| :--- | :--- | :--- |
| **Overall 200-Rule Score** | **`88.0 / 100`** | **Strong CAD, 2 P1 Thin-Wall Defects** |
| **Verdict** | **`REVISE`** *(2 P1 thin-wall fixes required on `04a_chassis_core` before chassis print)* | **0 P0 / 2 P1 / 2 P2** (`DN-02` FAIL) |
| **Physical Print Status** | **`UNTESTED`** *(0 physical print logs in `idea-to-print/07_track/TRACKER.md`)* | **Cannot award `SHIP` yet** |
| **All 5 Micro Servos & Rx/UBEC (`Gate 2C`)** | **`5/5` VERIFIED `0.000000 mm³`** *(incl. `±22°` neck & `±20°` tail yaw ear clearance!)* | **VERIFIED PASS** |
| **`2S 500mAh LiPo` (`Gate 2B`)** | **`0.000000 mm³`** *(even oversized `56.0 × 31.0 × 13.5 mm` = `0.000000 mm³`)* | **VERIFIED PASS** |
| **Pocket Wall Thickness (`>= 1.2 mm` PLA)** | **`0.40 mm`** (`MG92B`↔`lipo_sump`) & **`0.70 mm`** (`rx_ubec`↔`neck_yaw` ear) | **FAIL (2× P1)** |
| **Arc Slot (`Gate 3B/4B`) & Plantar Hooks** | **`PASS` BOTH L & R** (`0.000000 mm` err; solid walls/stops; open plantar hooks L&R) | **VERIFIED PASS** |
| **5-Servo Extreme Bench Sweep (`Gate 3C`)** | **`14/14` poses = `0.000000 mm³`** *(incl. `jaw=0°/5°/38°` & 2 combined extremes)* | **VERIFIED PASS** |
| **9/9 Compact P1S Plates (`.stl` & `.3mf`)** | **`9/9` @ `100.0%` DFM**, all `<= 220 mm`, `max_oh45 = 5.8%`, `324.01 g`, `19.50 h` | **VERIFIED PASS** |
| **Walk / Run Stability (`+118 g` RC) & Surge** | **Walk `20/20` (`+11.06 mm`)**, **Run `20/20` (`+3.20 mm`)**, **`pelvis_x_p2p = 0.000000 mm`** | **VERIFIED PASS** |

> **Executive Summary:** `#009A T-Rex Compact M1` is an impressively tight, fast-printing (`324.01 g`, `19.50 h`, `473.4 × 115.7 × 176.1 mm`) desktop micro-servo conversion that independently passes **`0.000000 mm³`** fit on all 5 real servos (`2× MG92B` + `3× MG90S`), `2S 500mAh LiPo`, `Lemon Rx Micro`, `5V 3A UBEC`, `14/14` extreme bench poses (zero ear-corner brush even at `±22°`/`±20°`!), `Gate 4B` solid arc walls on BOTH L & R, `9/9` `100.0%` DFM `.stl`/`.3mf` plates, and `20/20` Walk/Run stability with `0.000000 mm` X-surge.
>
> **However, our independent `manifold3d` thin-wall probe caught TWO genuine P1 thin-wall breakouts (`< 1.2 mm` PLA wall for a `0.4 mm` P1S nozzle) inside `04a_chassis_core`:**
> 1. **[P1]** A **`0.40 mm`** (2-layer) paper-thin horizontal floor between the `MG92B` hip pockets (`Z = -10.60 mm`) and the `1,012.0 mm²` flat peak of the `lipo_sump` ceiling (`Z = -11.00 mm`).
> 2. **[P1]** A **`0.70 mm`** (`< 2`-perimeter) vertical septum between `rx_ubec_bay` (`X_max = +21.00 mm`) and the `neck_yaw_mg90s` rear mounting ear slot (`X_min = +21.70 mm`).
>
> Both P1s are trivial 2-line parametric fixes in `get_compact_m1_chassis_named_cutters()` and must be fixed before printing Plate `02_chassis_and_belly.stl`. Design remains strictly **`UNTESTED`** physically until real Bambu P1S print logs exist in `idea-to-print/07_track/TRACKER.md`.

---

## Independent `manifold3d` & Exported STL Verification

### 1. Real Off-The-Shelf Micro Servos (`Gate 2C`), `2S 500mAh LiPo` (`Gate 2B`) & Pocket Wall Audit
- **Exported STL Volume Integrity:** Reloaded `.stl` components from `01_skull_and_jaw.stl` (`56.140 / 9.144 cm³`), `02_chassis_and_belly.stl` (`180.854 / 8.048 / 7.529 / 1.812 cm³`), and `03_torso_clamshells_and_arms.stl` (`19.677 / 19.677 / 0.935 / 0.935 cm³`) match raw CAD meshes to `0.001 cm³`.
- **Hardware Fit (`Gate 2B` & `Gate 2C`):**
  - `2S 500mAh LiPo`: nominal `55.0 × 30.0 × 12.5 mm` = **`0.000000 mm³`**; oversized `+1 mm` (`56.0 × 31.0 × 13.5 mm`) = **`0.000000 mm³`**.
  - `2× MG92B` (`22.8 × 12.2 × 31.0 mm` + `32.5 × 12.2 × 2.5 mm` ears): **`0.000000 mm³`** vs all torso/belly/clamshell meshes.
  - `Neck Yaw MG90S` & `Tail Sway MG90S` (`22.8 × 12.2 × 28.5 mm` + ears + `20T` horns): **`0.000000 mm³`** statically AND **`0.000000 mm³`** against moving `04b_neck_swivel_yoke` (`±22°`), `04c_neck_thrust_strap` (`±22°`), and `tail_0` (`±20°`). Both recessed `Z = +20.0 mm` mounting ear shelves have **`222.2 mm³`** solid plastic support under both front and rear ears.
  - `Jaw MG90S` inside `01_skull_upper`: **`0.000000 mm³`** vs skull AND `0.000000 mm³` vs closed jaw (`0°`).
  - `Lemon Rx Micro` (`24 × 16 × 7 mm`) & `5V 3A UBEC` (`22 × 12 × 6 mm`): **`0.000000 mm³`**.
- **Thin-Wall Breakout Audit (`>= 1.2 mm` PLA wall target for `0.4 mm` P1S nozzle):**
  - **[P1 FAIL] `MG92B` bottom (`Z = -10.60`) ↔ `lipo_sump` ceiling (`Z = -11.00`) in `04a_chassis_core`:**
    - Measured Z-wall thickness at `X = -13.5 mm`: **`0.40 mm`** at `Y = 2.0 mm` & `Y = 5.0 mm`; **`0.51 mm`** at `Y = 8.8 mm` (thickens to `4.07 mm` at `Y = 12.0 mm`).
    - Furthermore, `lipo_sump` leaves a **`1,012.0 mm²`** horizontal flat downward overhang at `Z = -11.0 mm` (`|Y| <= 8.8 mm`, `X = [-41.5, +16.5]`). A `0.40 mm` (2-layer) bridged membrane under the hip drive servos will sag/tear on a P1S.
  - **[P1 FAIL] `rx_ubec_bay` (`X_max = +21.00`) ↔ `neck_yaw_mg90s` rear ear slot (`X_min = +21.70`) in `04a_chassis_core`:**
    - Measured X-wall thickness at `Y = 0, Z = +24.0 mm`: **`0.70 mm`** (`< 2` perimeters at `0.4 mm` nozzle!). Will either be dropped by the slicer or crack when fastening the rear `M2` neck-yaw servo ear.
  - **Passing Walls Verified:**
    - `MG92B` center spine web (`X = -13.5, Z = -4.0`): **`1.60 mm`** (`Y = [-0.80, +0.80]`, passes `>= 1.2 mm`, 4 perimeters; `DO-02` prefers `>= 2.0 mm`).
    - `rx_ubec_bay` ↔ `neck_yaw_mg90s` body (`Z = 12`): **`5.60 mm`**.
    - `mg92b_l` gable ↔ `rx_ubec_bay` (`Y = 10, Z = 10`): **`4.20 mm`**.
    - Neck turret front wall & Tail turret rear wall (`Z = 24`): **`2.20 mm`** each.
    - Belly tray (`12_belly_tray`): **`2.00 mm`** floor, **`3.99 mm`** side walls.
    - Skull (`01_skull_upper`) around `Jaw MG90S`: `+Y` side walls **`4.44–18.30 mm`**, top roof **`3.57 mm`**, front/rear ear roofs **`3.00 mm`** (zero breakout!).

### 2. Real 45° Foot Lift-Off, `-40°/+40°` Toe Curl, CCW Arc Slot (`Gate 3B/4B`) & Bench Sweep (`Gate 3C`)
- **`Gate 4B` Arcuate Cam Slot (Independently Verified on BOTH L & R):**
  - Left (`+27.5 mm`) & Right (`-27.5 mm`) identical: `outer = 79.35 mm³`, `inner = 56.54 mm³`, `rear_stop = 16.78 mm³`, `front_stop = 16.78 mm³`, `open_channel = 0.000000 mm³`.
- **Plantar Toe-Curl Elastic Hooks:** Independently raycast-verified **OPEN** (`0` hits) on BOTH L & R for `foot_hub_l/r` and `toe_rack_l/r`.
- **`Gate 3C` Extreme 5-Servo Bench Sweep (`14/14` Poses — Incl. Combined Extremes):**
  - `neutral`, `l_hip = -28°/+25°`, `r_hip = -28°/+25°`, `neck_yaw = ±22°`, `jaw = 0°/5°/38°`, `tail_yaw = ±20°`, `combined_ext_A` (`l=-28°, r=+25°, ny=+22°, jaw=0°, ty=-20°`), `combined_ext_B` (`l=+25°, r=-28°, ny=-22°, jaw=38°, ty=+20°`):
  - **ALL `14/14` poses = `0.000000 mm³` collision**, `slot_err = 0.000000 mm`, `linkage_closure = 0.000000 mm`!

### 3. 9/9 Compact P1S Plates, Stability (`20/20` Walk & Run), Zero X-Surge & Visual Audit
- **9/9 Plates Reloaded from Disk (`.stl` & `.3mf`):** All `9/9` exist, watertight, `<= 220 mm` (max `201.0 × 99.18 × 56.5 mm` on Plate `02`), exact component counts (`51` shells), `0` voids, `0` floating parts, **`100.0%` DFM**, `max_oh45 = 5.8%`, total polymer **`324.01 g`** (`0.00 g` drift), total P1S print time **`19.50 h`**.
- **20-Phase Independent Stability & Kinematics:**
  - `WALK`: Bare `20/20` (`min = +11.09 mm`), RC `+118 g` `20/20` (`min = +11.06 mm`), `pelvis_x_p2p = 0.000000 mm`, `max_lift = 27.58 mm`, `pitch = [-12.0°, +45.0°]`, `toe = [-40.0°, +40.0°]`.
  - `RUN`: Bare `20/20` (`min = +2.93 mm`), RC `+118 g` `20/20` (`min = +3.20 mm`), `pelvis_x_p2p = 0.000000 mm`, `max_lift = 30.93 mm`, `pitch = [-12.0°, +45.0°]`, `toe = [-42.0°, +41.8°]`.
- **Visual Inspection ([trex_compact_m1_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_compact_m1_65pct/trex_compact_m1_preview.png)):** Crisp 4-panel presentation showing realistic desktop proportions (`473 × 116 × 176 mm`), dramatic mid-swing `-40°` claw curl (Panel 1), clean `+20°` neck swivel & `-18°` tail sway (Panel 2), predator overbite skull + shrouded cervical collar (Panel 3), and flat vs `45°` heel-off foot comparison (Panel 4). Subtle inter-segment neck stepping (`2.3 mm` gap) is visible in Panel 3 but acceptable for an articulated compact rig.

---

## 200-Rule Rubric Breakdown (`88.0 / 100 — REVISE`)

| Section | Score | Evidence & Deductions |
| :--- | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **`9.5 / 10`** | 100% original compact 65% micro-servo CAD; `-0.5` no dedicated `designs/009a_*.md` spec/version doc yet |
| 2. Buyer Appeal & Demographic Fit | **`9.2 / 10`** | Fast `19.5 h` / `324 g` desktop walker; `-0.5` subtle neck segment gap; `-0.3` missing collector pitch/finish doc |
| 3. Mesh Integrity & CAD Architecture | **`9.7 / 10`** | `9/9` watertight `.stl`+`.3mf`, `14/14` poses `0.000000 mm³`, `Gate 4B` L&R; `-0.3` missing automated thin-wall check |
| 4. Bambu Lab P1S Build Volume & Orientation | **`9.3 / 10`** | `9/9` `<= 220 mm` @ `100%` DFM, `max_oh45 = 5.8%`; `-0.7` `1,012.0 mm²` flat ceiling at `Z = -11.0 mm` in `04a` |
| 5. Structural Strength, Walls & Overhangs | **`7.5 / 10`** | **`-1.5` P1 `0.40 mm` floor (`MG92B`↔`lipo_sump`)**; **`-0.8` P1 `0.70 mm` wall (`rx_ubec`↔`neck_yaw` ear)**; `-0.2` `1.60 mm` spine web |
| 6. Tolerances, Joints & Fasteners | **`9.0 / 10`** | `31/31` OPEN bores + L/R plantar hooks, `222.2 mm³` ear shelves, `varA/B/C` coupon; `-0.5` `0.70 mm` ear septum; `-0.5` fastener BOM not in `designs/` |
| 7. Materials, AMS Color & Slicing Strategy | **`9.0 / 10`** | `9/9` `.3mf` plates, fast `324 g` PLA; `-1.0` missing Bambu Studio slicer checklist & BOM in `designs/009a_*.md` |
| 8. Electronics, Kinematics & Real Hardware Fit | **`9.5 / 10`** | `5/5` servos + LiPo + Rx/UBEC = `0.000000 mm³` (incl. `±22°`/`±20°` yaw), `20/20` Walk/Run stability, `0.000000 mm` X-surge; `-0.5` missing DX8 5-ch map doc |
| 9. Visual Verification, Renders & Documentation | **`7.8 / 10`** | Clean 4-panel preview; `-1.0` strictly `UNTESTED` physically; `-1.2` missing `designs/009a_*.md`, `INDEX.md`, and cross-section view |
| 10. Continuous Improvement, Tracking & Test Evidence | **`7.5 / 10`** | Automated 6-gate suite; `-1.0` `0` physical prints; `-1.0` missing `TRACKER.md` & `INDEX.md` rows; `-0.5` no thin-wall gate |
| **TOTAL** | **`88.0 / 100`** | **`REVISE` — Fix 2 P1 Thin Walls (`04a_chassis_core`) Before Printing Chassis (`UNTESTED`)** |

---

## Top Concrete Fixes (Actionable Handoff for `worker_ralph`)
1. **[P1 — `DN-02` FAIL] Thicken `MG92B` ↔ `lipo_sump` Floor (`0.40 mm` → `>= 1.8 mm`) & Eliminate `1,012 mm²` Flat Roof (`build_trex_compact_m1_65pct.py` `get_compact_m1_chassis_named_cutters()`):**
   - Lower the `lipo_sump` gable roof peak from `Z = -11.0 mm` to `Z = -12.4 mm` (or steepen to a true `48°` ridge with `|Y| <= 4.0 mm` at `Z = -12.4 mm`, since `LIPO_CENTER_BODY_M1` top is only `Z = -19.75 mm`, leaving `> 7 mm` vertical headroom!) so the floor beneath `mg92b_l/r` (`Z = -10.60 mm`) is **`>= 1.80 mm`** solid PLA everywhere and the `1,012.0 mm²` flat ceiling disappears.
2. **[P1 — `DN-02` FAIL] Thicken `rx_ubec_bay` ↔ `neck_yaw_mg90s` Rear Ear Wall (`0.70 mm` → `>= 1.8 mm`) (`build_trex_compact_m1_65pct.py` `get_compact_m1_chassis_named_cutters()`):**
   - Shift `rx_ubec_bay` aft from `center=(12.6, 0.0, 20.5)`, `x_len=16.8` (`X = [+4.2, +21.0]`) to `center=(11.6, 0.0, 20.5)`, `x_len=16.4` (`X = [+3.4, +19.8]`), giving **`1.90 mm`** solid wall ahead of `neck_yaw_mg90s` (`X_min = +21.70`) while still holding the `16.0 mm` Lemon Rx Micro cleanly.
3. **[P2 — Documentation & Registry Sync]** Create `designs/009a_trex_compact_m1.md` (BOM with `2× MG92B`, `3× MG90S`, `2S 500mAh LiPo`, `Lemon Rx Micro`, `5V 3A UBEC`, `MR105ZZ`/`MR83ZZ` bearings, Spektrum DX8 5-ch map, Bambu Studio slicer profile, and `varA/B/C` coupon acceptance criteria) and register `#009A` in `designs/INDEX.md` and `idea-to-print/07_track/TRACKER.md` (`UNTESTED`).
4. **[P2 — Automated Gate Upgrade]** Add a `Gate 2D` thin-wall probe (`>= 1.2 mm` minimum partition wall between all adjacent chassis cutters) to `run_compact_m1_verification()` so paper-thin walls can never slip past `all_compact_m1_gates_pass`.
5. **[Process — Required for `SHIP`]** Print `trex_compact_m1_00_coupon_varABC.stl` (`12.0 g`, `0.72 h`) and (after P1 fixes) `trex_compact_m1_02_chassis_and_belly.stl` (`102.2 g`, `5.91 h`) on the Bambu P1S, verify `MG92B`/`MG90S`/`LiPo` drop-in fit with calipers, and log physical results in `idea-to-print/07_track/TRACKER.md`.

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Re-exported `02_chassis_and_belly.stl` with both P1 thin-wall fixes (`>= 1.8 mm` walls), a `designs/009a_trex_compact_m1.md` spec sheet, and a real Bambu P1S test print of `trex_compact_m1_00_coupon_varABC.stl` + `02_chassis_and_belly.stl` with caliper fit logs in `TRACKER.md`.
- **Anything Running Wrong or Out of Sync:** `#009A T-Rex Compact M1` is not yet registered in `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, or `designs/009a_*.md`, and `run_compact_m1_verification()` lacks a thin-wall partition check (missing the `0.40 mm` and `0.70 mm` walls inside `04a_chassis_core`).
