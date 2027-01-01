# Design #010 — Utahraptor ostrommaysi (`v1.0` Bilateral 2-Axis Neck + Raised Sickle-Claw Edition)

- **ID:** `010_utahraptor` *(theropod family alongside [`#006 Adult Apex T-Rex v17.0`](./006_walking_trex_mech.md), [`#009A Compact M1.1 (~65%)`](./009a_trex_compact_m1.md), [`#009B Micro M2.1 (~48%)`](./009b_trex_micro_m2.md), [`#009C Cute Baby Hatchling`](./009c_trex_baby_hatchling.md), and [`#011 Allosaurus v1.0`](./011_allosaurus.md))*
- **Version:** `utahraptor_v1_0` (`outputs/utahraptor_v1_0/`) | **Stage:** `04_test_print` | **Print Status:** **`UNTESTED`** *(never `SHIP` without physical P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md))*
- **Verified Telemetry Source:** [`outputs/utahraptor_v1_0/metrics.json`](../outputs/utahraptor_v1_0/metrics.json) (`product_studio/app/dfm_engine.py`, PLA, 3 walls, 15% infill, reloaded STLs)
- **Self-Improving Loop Status:** **Round 14 Brand-New Species — *Utahraptor ostrommaysi* (`12/12` SPEC v004 gates + Sickle-Claw & COM Balance PASS, `9/9` `.stl`/`.3mf` @ `100.0%` DFM, `0.000000 mm` rigid pushrod drift & X-surge, strictly `UNTESTED`)**.

---

## Verified Key Metrics (`outputs/utahraptor_v1_0/metrics.json`)
- **Assembled Envelope:** **`547.0 × 115.7 × 187.0 mm`** (`97,700` tris) — sleek dromaeosaurid predator proportions: elongated fenestrated skull with razor slicing teeth, 5-segment agile S-curved feathered-style neck, `2.4×` longer muscular 3-fingered grasping raptor arms, raised hyper-extensible **Digit II sickle killing claw (`10.671 mm >= 8.0 mm` stance clearance)**, and 10-segment stiffened counterbalance rod-tail.
- **Mass & Print Time:** **`296.29 g`** polymer (`0.0000 g` drift) + **`131.40 g`** RC hardware (`6` micro servos + LiPo + Rx/UBEC) = **`427.69 g`** RC-loaded · **`17.96 h`** total across **`9 / 9` `.stl` & `.3mf` plates** (`55` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 200.0 mm` / `fits_220mm`).
- **100% Support-Free P1S DFM:** **`9 / 9` plates @ `100.0%` DFM**, **`max_oh45 = 7.99%`** (`04_neck_and_couplers`), `min_component_bed = 75.4 mm²` (`04_neck_and_couplers`).
- **Bilateral 2-Axis Differential Neck + Drivetrain (`6` Real Off-The-Shelf Micro Servos):**
  - `2×` Coaxial `MG92B` metal-gear hips (`3.5 kg·cm @ 6V` → **`> 3.5×` torque SF** vs `427.69 g` loaded mass) driving `Ø5.0 mm` D-flat steel hip shafts on `MR105ZZ` (`5×10×4 mm`) bearings.
  - **`2×` Symmetrical Bilateral `MG90S` Neck Servos** (`L-Neck +Y` & `R-Neck -Y`, `R_horn = 18.0 mm`, `52.2132 mm` rigid 3D bilateral pushrods on `06_c07arex_linkages_plate`) driving a central **2-DOF Cardan Gimbal** (`yaw X = +51.0 mm`, `±22°`; `pitch [67.5, 6.0] mm`, `±15°`) across the 5-segment agile S-neck with **`0.000000 mm` rigid pushrod length error** (`max_solved_horn = 77.73°`) and **Spektrum DX8 V-Tail Differential Mix (`l_neck = pitch + yaw`, `r_neck = pitch - yaw`)**.
  - `1×` Dual-Shear `MG90S` Rod-Tail Counter-Wag (`±20°`, 10 tapered segments) + `1×` Internal Cranium `MG90S` Jaw (`0°..40°` zero-collision raptor bite).

---

## Real Off-The-Shelf RC Hardware BOM & Spektrum DX8 V-Tail Mix Map

| DX8 Channel | Function | Real Hardware | Verified Dims (`mm`) | Mass | Travel / Spec |
| :--- | :--- | :--- | :--- | ---: | :--- |
| **CH1 (Throttle/R-V)** | Left Hip Drive | **TowerPro MG92B** (20T metal gear) | `22.8 × 12.2 × 31.0` *(ears `32.5×12.2×2.5`)* | `13.8 g` | `3.5 kg·cm @ 6V` (`> 3.5×` SF), `Ø5 mm` D-flat shaft + `MR105ZZ` |
| **CH2 (Aileron/R-H)** | Right Hip Drive | **TowerPro MG92B** (20T metal gear) | `22.8 × 12.2 × 31.0` *(ears `32.5×12.2×2.5`)* | `13.8 g` | `3.5 kg·cm @ 6V` (`> 3.5×` SF), `Ø5 mm` D-flat shaft + `MR105ZZ` |
| **CH3 (Elevator/L-V)** | Raptor Jaw Bite | **MG90S** (internal cranium bay) | `22.8 × 12.2 × 28.5` | `13.4 g` | `0° to 40°` zero-collision slicing bite |
| **CH4 (V-Tail Mix A)** | Left Bilateral Neck (`+Y`) | **MG90S** (`l_neck = pitch + yaw`) | `22.8 × 12.2 × 28.5` | `13.4 g` | `52.21 mm` rigid 3D pushrod → Cardan S-neck (`±22°` yaw / `±15°` pitch) |
| **CH6 (V-Tail Mix B)** | Right Bilateral Neck (`-Y`) | **MG90S** (`r_neck = pitch - yaw`) | `22.8 × 12.2 × 28.5` | `13.4 g` | `52.21 mm` rigid 3D pushrod → `0.000000 mm` length err |
| **CH5 (Aux1)** | Rod-Tail Counter-Wag | **MG90S** (dual-shear tail root) | `22.8 × 12.2 × 28.5` | `13.4 g` | `±20°` dual-shear 10-segment counterbalance rod-tail |
| **Radio** | 6-Ch DSMX Rx | **Lemon Rx DSMX Micro 6-ch** | `24.0 × 16.0 × 7.0` | `4.0 g` | 100% Spektrum DX8 V-Tail mix compatible |
| **Battery** | 2S LiPo Pack | **2S 500mAh LiPo** (`XT30`) | `55.0 × 30.0 × 12.5` | `30.0 g` | Organic underbelly bay (`Gate 2B = 0.0000 mm³`) |
| **Power Rail** | Regulated 5V | **5V 3A Micro UBEC** | `22.0 × 12.0 × 6.0` | `5.0 g` | Dedicated servo bus |
| **Fasteners/Bearings** | Shafts & Pins | `Ø5 mm` steel shafts, `MR105ZZ`, `MR83ZZ`, M2/M3 | — | `~11.2 g` | **Total RC Hardware = `131.4 g`** |

---

## Verified 12+ Gate Summary (All Gates PASS — Strictly `UNTESTED` Physically)

| Gate | Requirement | Verified Result | Status |
| :--- | :--- | :--- | :---: |
| **Gate 1 (DFM)** | Watertight, `≤ 220 mm`, support-free | **`9 / 9` `.stl` & `.3mf` @ `100.0%` DFM**, `max_oh45 = 7.99%`, `55` shells, `0` voids/floating, all `≤ 200.0 mm` | **PASS** |
| **Gate 2 / 2B (LiPo)** | Negative cutters & `55×30×12.5 mm` LiPo fit | **`0.0000 mm³`** negative cutters; **`0.0000 mm³`** LiPo fit | **PASS** |
| **Gate 2C (6 Servos + Rx)** | Real hardware fit (bodies, ears, horns) | **`0.0000 mm³`** across `2× MG92B`, `4× MG90S`, Lemon Rx Micro, 5V 3A UBEC | **PASS** |
| **Gate 2D (Partition Walls)** | P1S wall thickness `≥ 1.2 mm` PLA | **`2.0 mm`** MG92B↔LiPo floor, **`7.1 mm`** Rx↔neck septum, **`2.2 mm`** L↔R neck spine (`min = 2.0 mm`) | **PASS** |
| **Gate 3 / 3B / 3C** | Walk/Run, arc slot, 17-pose bench sweep | **`0.0000 mm³`** Walk & Run (`0.0 mm` closure); **`0.0000 mm`** arc-slot err (`[-12.76°, +44.21°]`); **`0.0000 mm³`** across **`17`** 6-servo bench poses w/ **`0.000000 mm` pushrod length err** (`max_horn = 77.73°`) | **PASS** |
| **Gate 4 / 4B** | Raycast bores & solid arc-slot walls | **`33 / 33` (`100.0%`) OPEN bores**; solid outer (`79.35 mm³`), inner (`56.54 mm³`), rear/front stops (`16.78 mm³`), `0.0 mm³` channel | **PASS** |
| **Gate 5 (Gait, COM & Sickle Claw)** | `20/20` Walk & Run, high lift, `0` X-surge, sickle clearance `≥ 8 mm` | Walk **`31.71 mm`** lift / **`-42.0°..+41.0°`** curl / **`+9.80 mm`** RC (`20/20`); Run **`36.37 mm`** lift / **`-42.0°..+39.3°`** curl / **`+3.80 mm`** RC (`20/20`); **`pelvis_x_p2p = 0.000000 mm`**; foot pitch **`-12°..+45°`**; COM-hip offset mean **`11.54 mm`** (max `12.03 mm`); **Digit II sickle claw clearance = `10.671 mm` L/R** | **PASS** |
| **Gate 6 (Mass Sync)** | Reloaded STL mass parity | **`296.29 g`** polymer + **`131.40 g`** RC = **`427.69 g`** (`0.0000 g` drift) | **PASS** |

---

## Bambu Lab P1S Slicer Notes & 9-Plate Print Table (`outputs/utahraptor_v1_0/`)
- **Print First:** `utahraptor_v1_0_00_coupon_varABC.3mf` (`12.01 g`, `0.72 h`) — verify `MG92B`/`MG90S` ear clearances, `Ø5 mm` D-flat coupler fit, and `MR105ZZ` bore before printing `02_chassis_and_belly.3mf`.
- **Slicer Settings:** `0.4 mm` nozzle, `0.20 mm` layer height, `3` walls (`5` walls on `04_neck_and_couplers` & `06_c07arex_linkages_plate`), `15%` Gyroid infill, **ZERO supports** (`max_oh45 = 7.99%`), top glass propped / door cracked for PLA.

| Plate File (`.stl` & `.3mf`) | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | DFM |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :---: |
| `utahraptor_v1_0_00_coupon_varABC` | 1 | `74.0 × 26.0 × 12.0` | `12.01` | `0.72` | `0.00%` | `1565.0` | `100.0%` |
| `utahraptor_v1_0_01_skull_and_jaw` | 2 | `134.6 × 49.7 × 100.7` | `30.87` | `2.12` | `4.67%` | `546.0` | `100.0%` |
| `utahraptor_v1_0_02_chassis_and_belly` | 4 | `200.0 × 84.8 × 56.5` | `94.95` | `5.51` | `6.83%` | `249.8` | `100.0%` |
| `utahraptor_v1_0_03_torso_clamshells_and_arms` | 4 | `134.6 × 97.6 × 92.0` | `34.13` | `2.27` | `4.19%` | `167.4` | `100.0%` |
| `utahraptor_v1_0_04_neck_and_couplers` | 9 | `85.0 × 110.8 × 43.3` | `29.73` | `1.83` | `7.99%` | `75.4` | `100.0%` |
| `utahraptor_v1_0_05_legs_femur_tibia_meta` | 6 | `152.0 × 137.3 × 8.4` | `23.48` | `1.34` | `3.86%` | `267.9` | `100.0%` |
| `utahraptor_v1_0_06_c07arex_linkages_plate` | 15 | `183.8 × 95.0 × 3.6` | `10.33` | `0.59` | `0.00%` | `136.0` | `100.0%` |
| `utahraptor_v1_0_07_feet_pair` | 4 | `97.4 × 91.6 × 27.2` | `24.01` | `1.44` | `3.99%` | `447.7` | `100.0%` |
| `utahraptor_v1_0_08_tail_segments` | 10 | `159.9 × 94.5 × 22.4` | `36.78` | `2.14` | `5.78%` | `158.9` | `100.0%` |
| **TOTAL (`9 / 9` Support-Free)** | **55** | **All `≤ 200.0 mm`** | **`296.29 g`** | **`17.96 h`** | **Max `7.99%`** | **Min `75.4`** | **`9/9` ✅** |
