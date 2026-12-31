# Design #009C — Cute Baby Hatchling T-Rex (Exaggerated Cute Bilateral 4-Hinge Neck Edition)

- **ID:** `009c_trex_baby_hatchling` *(sibling of flagship [`#006 Adult Apex T-Rex v16.1`](./006_walking_trex_mech.md), [`#009A Compact M1.1 (~65%)`](./009a_trex_compact_m1.md), and [`#009B Micro M2.1 (~48%)`](./009b_trex_micro_m2.md))*
- **Version:** `baby_hatchling_009c` (`outputs/trex_baby_hatchling/`) | **Stage:** `04_test_print` | **Print Status:** **`UNTESTED`** *(never `SHIP` without physical P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md))*
- **Verified Telemetry Source:** [`outputs/trex_baby_hatchling/metrics.json`](../outputs/trex_baby_hatchling/metrics.json) (`product_studio/app/dfm_engine.py`, PLA, 3 walls, 15% infill, reloaded STLs)
- **Self-Improving Loop Status:** **Round 13 Brand-New Edition — Exaggerated Cute Baby Hatchling (`12/12` SPEC v004 gates PASS, `9/9` `.stl`/`.3mf` @ `100.0%` DFM, `0.000000 mm` rigid pushrod drift & X-surge, strictly `UNTESTED`)**.

---

## Verified Key Metrics (`outputs/trex_baby_hatchling/metrics.json`)
- **Assembled Envelope:** **`421.3 × 118.4 × 191.9 mm`** (`96,962` tris) — exaggerated cute baby proportions (oversized expressive head & big eyes, chunky perky 7-segment tail, oversized 3-toed feet, bouncy stride).
- **Mass & Print Time:** **`338.36 g`** polymer (`0.0000 g` drift) + **`131.4 g`** RC hardware (`6` micro servos + LiPo + Rx/UBEC) = **`469.76 g`** RC-loaded · **`20.30 h`** total across **`9 / 9` `.stl` & `.3mf` plates** (`51` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 200.0 mm` / `fits_220mm`).
- **100% Support-Free P1S DFM:** **`9 / 9` plates @ `100.0%` DFM**, **`max_oh45 = 6.98%`** (`01_skull_and_jaw`), `min_component_bed = 116.8 mm²` (`04_neck_and_couplers`).
- **Bilateral 4-Hinge Neck + Drivetrain (`6` Real Off-The-Shelf Micro Servos):**
  - `2×` Coaxial `MG92B` metal-gear hips (`3.5 kg·cm @ 6V` → **`> 3.4×` torque SF** vs `469.76 g` loaded mass) driving `Ø5.0 mm` D-flat steel hip shafts on `MR105ZZ` (`5×10×4 mm`) bearings.
  - **`2×` Symmetrical Bilateral `MG90S` Neck Servos** (`L-Neck +Y` & `R-Neck -Y` at `X = +33.5, |Y| = 15.75, Z = +11.5 mm`, `R_horn = 18.0 mm`, `17.5 mm` control lever, `52.3429 mm` rigid 3D bilateral pushrods on `06_c07arex_linkages_plate`) driving a central **4-Hinge Articulated Neck** (`yaw X = +51.0 mm`, `±22°`; `pitch [67.5, 6.0] mm`, `±15°`) with **`0.000000 mm` rigid pushrod length error & SVD drift** and **Spektrum DX8 V-Tail Differential Mix (`l_neck = pitch + yaw`, `r_neck = pitch - yaw`)**.
  - `1×` Dual-Shear `MG90S` Tail Wag (`X = -52.0 mm`, `±20°` perky 7-segment baby tail) + `1×` Internal Cranium `MG90S` Jaw (`0°..38°` cute smiling/roaring baby jaw inside oversized skull).

---

## Real Off-The-Shelf RC Hardware BOM & Spektrum DX8 V-Tail Mix Map

| DX8 Channel | Function | Real Hardware | Verified Dims (`mm`) | Mass | Travel / Spec |
| :--- | :--- | :--- | :--- | ---: | :--- |
| **CH1 (Throttle/R-V)** | Left Hip Drive | **TowerPro MG92B** (20T metal gear) | `22.8 × 12.2 × 31.0` *(ears `32.5×12.2×2.5`)* | `13.8 g` | `3.5 kg·cm @ 6V` (`> 3.4×` SF), `Ø5 mm` D-flat shaft + `MR105ZZ` |
| **CH2 (Aileron/R-H)** | Right Hip Drive | **TowerPro MG92B** (20T metal gear) | `22.8 × 12.2 × 31.0` *(ears `32.5×12.2×2.5`)* | `13.8 g` | `3.5 kg·cm @ 6V` (`> 3.4×` SF), `Ø5 mm` D-flat shaft + `MR105ZZ` |
| **CH3 (Elevator/L-V)** | Jaw Smile / Roar | **MG90S** (internal cranium bay) | `22.8 × 12.2 × 28.5` | `13.4 g` | `0° to 38°` zero-collision baby jaw |
| **CH4 (V-Tail Mix A)** | Left Bilateral Neck (`+Y`) | **MG90S** (`l_neck = pitch + yaw`) | `22.8 × 12.2 × 28.5` | `13.4 g` | `52.34 mm` rigid 3D pushrod → 4-hinge neck (`±22°` yaw / `±15°` pitch) |
| **CH6 (V-Tail Mix B)** | Right Bilateral Neck (`-Y`) | **MG90S** (`r_neck = pitch - yaw`) | `22.8 × 12.2 × 28.5` | `13.4 g` | `52.34 mm` rigid 3D pushrod → `0.000000 mm` SVD drift |
| **CH5 (Aux1)** | Perky Tail Wag | **MG90S** (dual-shear `X = -52.0`) | `22.8 × 12.2 × 28.5` | `13.4 g` | `±20°` dual-shear 7-segment baby tail |
| **Radio** | 6-Ch DSMX Rx | **Lemon Rx DSMX Micro 6-ch** | `24.0 × 16.0 × 7.0` | `4.0 g` | 100% Spektrum DX8 V-Tail mix compatible |
| **Battery** | 2S LiPo Pack | **2S 500mAh LiPo** (`XT30`) | `55.0 × 30.0 × 12.5` | `30.0 g` | Organic underbelly bay (`Gate 2B = 0.0000 mm³`) |
| **Power Rail** | Regulated 5V | **5V 3A Micro UBEC** | `22.0 × 12.0 × 6.0` | `5.0 g` | Dedicated servo bus |
| **Fasteners/Bearings** | Shafts & Pins | `Ø5 mm` steel shafts, `MR105ZZ`, `MR83ZZ`, M2/M3 | — | `~11.2 g` | **Total RC Hardware = `131.4 g`** |

---

## Verified 12-Gate Summary (All Gates PASS — Strictly `UNTESTED` Physically)

| Gate | Requirement | Verified Result | Status |
| :--- | :--- | :--- | :---: |
| **Gate 1 (DFM)** | Watertight, `≤ 220 mm`, support-free | **`9 / 9` `.stl` & `.3mf` @ `100.0%` DFM**, `max_oh45 = 6.98%`, `51` shells, `0` voids/floating | **PASS** |
| **Gate 2 / 2B (LiPo)** | Negative cutters & `55×30×12.5 mm` LiPo fit | **`0.0000 mm³`** negative cutters; **`0.0000 mm³`** LiPo fit | **PASS** |
| **Gate 2C (6 Servos + Rx)** | Real hardware fit (bodies, ears, horns) | **`0.0000 mm³`** across `2× MG92B`, `4× MG90S`, Lemon Rx Micro, 5V 3A UBEC | **PASS** |
| **Gate 2D (Partition Walls)** | P1S wall thickness `≥ 1.2 mm` PLA | **`2.0 mm`** MG92B↔LiPo floor, **`7.1 mm`** Rx↔neck septum, **`2.2 mm`** L↔R neck spine, **`13.53 mm`** skull roof (`min = 2.0 mm`) | **PASS** |
| **Gate 3 / 3B / 3C** | Walk/Run, arc slot, 17-pose bench sweep | **`0.0000 mm³`** Walk & Run (`0.0 mm` closure); **`0.0000 mm`** arc-slot err (`R = 17.3349 mm`, `[-7.66°, +49.31°]`); **`0.0000 mm³`** across **`17`** 6-servo bench poses w/ **`0.000000 mm` pushrod length err & SVD drift** | **PASS** |
| **Gate 4 / 4B** | Raycast bores & solid arc-slot walls | **`33 / 33` (`100.0%`) OPEN bores**; solid outer (`88.32 mm³`), inner (`62.94 mm³`), rear/front stops (`16.78 mm³`), `0.0 mm³` channel | **PASS** |
| **Gate 5 (Gait & Stability)** | `20/20` Walk & Run, bouncy lift, curl, `0` X-surge | Walk **`32.49 mm`** bouncy lift / **`-42.0°..+42.0°`** curl / **`+14.37 mm`** RC (`20/20`); Run **`33.50 mm`** lift / **`-42.0°..+42.0°`** curl / **`+7.58 mm`** RC (`20/20`); **`pelvis_x_p2p = 0.000000 mm`**; foot pitch **`-12°..+45°`** | **PASS** |
| **Gate 6 (Mass Sync)** | Reloaded STL mass parity | **`338.36 g`** polymer + **`131.4 g`** RC = **`469.76 g`** (`0.0000 g` drift) | **PASS** |

---

## Bambu Lab P1S Slicer Notes & 9-Plate Print Table (`outputs/trex_baby_hatchling/`)
- **Print First:** `trex_baby_hatchling_00_coupon_varABC.3mf` (`12.01 g`, `0.72 h`) — verify `MG92B`/`MG90S` ear clearances, `Ø5 mm` D-flat coupler fit, and `MR105ZZ` bore before printing `02_chassis_and_belly.3mf`.
- **Slicer Settings:** `0.4 mm` nozzle, `0.20 mm` layer height, `3` walls (`5` walls on `04_neck_and_couplers` & `06_c07arex_linkages_plate`), `15%` Gyroid infill, **ZERO supports** (`max_oh45 = 6.98%`), top glass propped / door cracked for PLA.

| Plate File (`.stl` & `.3mf`) | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | DFM |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :---: |
| `trex_baby_hatchling_00_coupon_varABC` | 1 | `74.0 × 26.0 × 12.0` | `12.01` | `0.72` | `0.00%` | `1565.0` | `100.0%` |
| `trex_baby_hatchling_01_skull_and_jaw` | 2 | `137.7 × 82.5 × 89.0` | `64.98` | `3.97` | `6.98%` | `1011.8` | `100.0%` |
| `trex_baby_hatchling_02_chassis_and_belly` | 4 | `200.0 × 84.8 × 56.5` | `95.07` | `5.51` | `6.84%` | `249.8` | `100.0%` |
| `trex_baby_hatchling_03_torso_clamshells_and_arms` | 4 | `139.0 × 73.5 × 92.0` | `38.60` | `2.51` | `3.81%` | `144.6` | `100.0%` |
| `trex_baby_hatchling_04_neck_and_couplers` | 7 | `85.3 × 78.2 × 55.2` | `27.87` | `1.77` | `5.09%` | `116.8` | `100.0%` |
| `trex_baby_hatchling_05_legs_femur_tibia_meta` | 6 | `154.6 × 134.8 × 8.4` | `24.94` | `1.42` | `4.03%` | `278.4` | `100.0%` |
| `trex_baby_hatchling_06_c07arex_linkages_plate` | 15 | `176.5 × 94.7 × 3.6` | `9.98` | `0.57` | `0.00%` | `136.0` | `100.0%` |
| `trex_baby_hatchling_07_feet_pair` | 4 | `104.5 × 106.9 × 24.7` | `26.66` | `1.58` | `3.13%` | `765.2` | `100.0%` |
| `trex_baby_hatchling_08_tail_segments` | 8 | `142.9 × 90.2 × 29.8` | `38.25` | `2.25` | `5.12%` | `126.8` | `100.0%` |
| **TOTAL (`9 / 9` Support-Free)** | **51** | **All `≤ 200.0 mm`** | **`338.36 g`** | **`20.30 h`** | **Max `6.98%`** | **Min `116.8`** | **`9/9` ✅** |
