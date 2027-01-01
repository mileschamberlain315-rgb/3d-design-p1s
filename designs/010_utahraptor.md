# Design #010 — Utahraptor ostrommaysi `v2.0` (`Organic Sculpt` · Bilateral 2-Axis Neck + Raised Sickle-Claw Edition)

- **ID:** `010_utahraptor` *(theropod family alongside [`#006 Adult Apex T-Rex v18.2`](./006_walking_trex_mech.md), [`#009A Compact M1.1 v2.0`](./009a_trex_compact_m1.md), [`#009B Micro M2.1 v2.0`](./009b_trex_micro_m2.md), [`#009C Cute Baby Hatchling v2.0`](./009c_trex_baby_hatchling.md), and [`#011 Allosaurus v2.0`](./011_allosaurus.md))*
- **Version:** `utahraptor_v2_0_organic_sculpt` (`outputs/utahraptor_v1_0/`) | **Spec:** `SPEC v006` | **Stage:** `04_test_print` | **Print Status:** **`UNTESTED`** *(never `SHIP` without physical P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md))*
- **Verified Telemetry Source:** [`outputs/utahraptor_v1_0/metrics.json`](../outputs/utahraptor_v1_0/metrics.json) (`product_studio/app/dfm_engine.py`, PLA, 3 walls, 15% infill, reloaded STLs)
- **Self-Improving Loop Status:** **`v2.0 Organic Sculpt` (`READY_FOR_TEST_PRINT`, `0` P0 / `0` P1 — [`010_utahraptor_v2_0_critic.md`](../critic_ralph/reviews/010_utahraptor_v2_0_critic.md) Wave 3 dynamic `jaw_mg90s` P0 patched & verified `0.000000 mm³` across `0°..40°` in `Gate 2C`; `03_torso` bed `167.4 mm²`, skull roof `2.15 mm`, occipital `2.42 mm`, `9/9` @ `100.0%` DFM, `35/35` OPEN bores, strictly `UNTESTED`)**.

---

## Verified Key Metrics (`outputs/utahraptor_v1_0/metrics.json`)
- **Assembled Envelope:** **`543.2 × 115.7 × 188.0 mm`** (`104,362` tris) — sleek dromaeosaurid predator `Organic Sculpt` proportions: elongated fenestrated skull with jaw cheek-flaps, 5-segment agile S-curved neck, smooth torso tapers, `2.4×` longer muscular 3-fingered raptor arms, muscular shrouded legs, raised hyper-extensible **Digit II sickle killing claw (`10.671 mm >= 8.0 mm` stance clearance)**, and 10-segment flared overlapping-collar counterbalance rod-tail.
- **Mass & Print Time:** **`319.25 g`** PLA (`0.0000 g` drift) + **`131.40 g`** RC hardware (`6` micro servos + LiPo + Rx/UBEC) = **`450.65 g`** RC-loaded · **`19.28 h`** total across **`9 / 9` `.stl` & `.3mf` plates** (`55` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 200.0 mm` / `fits_220mm`).
- **100% Support-Free P1S DFM:** **`9 / 9` plates @ `100.0%` DFM**, **`max_oh45 = 8.65%`** (`08_tail_segments`), `min_component_bed = 75.4 mm²` (`04_neck_and_couplers` — recommend `6 mm` outer brim).
- **Bilateral 2-Axis Differential Neck + Drivetrain (`6` Real Off-The-Shelf Micro Servos):**
  - `2×` Coaxial `MG92B` metal-gear hips (`3.5 kg·cm @ 6V` → **`> 3.4×` torque SF** vs `450.65 g` loaded mass) driving `Ø5.0 mm` D-flat steel hip shafts on `MR105ZZ` (`5×10×4 mm`) bearings.
  - **`2×` Symmetrical Bilateral `MG90S` Neck Servos** (`L-Neck +Y` & `R-Neck -Y`, `R_horn = 18.0 mm`, `52.21 mm` rigid 3D bilateral pushrods on `06_c07arex_linkages_plate`) driving a central **2-DOF Cardan Gimbal** (`yaw X = +51.0 mm`, `±22°`; `pitch [67.5, 6.0] mm`, `±15°`) across the 5-segment agile S-neck with **`0.000000 mm` rigid pushrod length error** (`max_solved_horn = 77.73°`), **Spektrum DX8 V-Tail Differential Mix**, and exact 17-key `X-Trex-Pose-Telemetry` (`0.000°` drift).
  - `1×` Dual-Shear `MG90S` Rod-Tail Counter-Wag (`±20°`, 10 flared overlapping-collar segments) + `1×` Internal Cranium `MG90S` Jaw (`0°..40°`, **`0.000000 mm³`** dynamic `jaw_mg90s` ↔ `02_jaw_lower` sweep).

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

## Verified 12+ Gate Summary (`SPEC v006` — All Gates PASS, Strictly `UNTESTED` Physically)

| Gate | Requirement | Verified Result | Status |
| :--- | :--- | :--- | :---: |
| **Gate 1 (DFM)** | Watertight, `≤ 220 mm`, support-free | **`9 / 9` `.stl` & `.3mf` @ `100.0%` DFM**, `max_oh45 = 8.65%`, `55` shells, `0` voids/floating, all `≤ 200.0 mm` | **PASS** |
| **Gate 2 / 2B (LiPo)** | Negative cutters & `55×30×12.5 mm` LiPo fit | **`0.0000 mm³`** negative cutters; **`0.0000 mm³`** LiPo fit | **PASS** |
| **Gate 2C (6 Servos + Dynamic Jaw)** | Real hardware fit + dynamic `jaw_mg90s` `0..40°` | **`0.000000 mm³`** across `2× MG92B`, `4× MG90S`, Lemon Rx Micro, 5V 3A UBEC & **`0.000000 mm³` dynamic `jaw_mg90s` ↔ `02_jaw_lower` @ `0°/10°/20°/30°/40°`** | **PASS** |
| **Gate 2D (Partition Walls)** | P1S wall thickness `≥ 1.2 mm` PLA | **`2.0 mm`** MG92B↔LiPo floor, **`7.1 mm`** Rx↔neck septum, **`2.2 mm`** L↔R neck spine, **`2.15 mm`** skull roof, **`2.42 mm`** occipital wall (`min = 2.0 mm`) | **PASS** |
| **Gate 3 / 3B / 3C** | Walk/Run, arc slot, 17-pose bench sweep | **`0.0000 mm³`** Walk & Run (flared tail collars + shrouded legs); **`0.0000 mm`** arc-slot err; **`0.0000 mm³`** across **`17`** 6-servo bench poses w/ **`0.000000 mm` pushrod length err** (`max_horn = 77.73°`) | **PASS** |
| **Gate 4 / 4B** | Raycast bores & solid arc-slot walls | **`35 / 35` (`100.0%`) OPEN bores** (incl. both jaw hinge bores); solid outer (`79.35 mm³`), inner (`56.54 mm³`), rear/front stops (`16.78 mm³`), `0.0 mm³` channel | **PASS** |
| **Gate 5 (Gait, COM & Sickle Claw)** | `20/20` Walk & Run, high lift, `0` X-surge, sickle clearance `≥ 8 mm` | Walk **`31.71 mm`** lift / **`-42.0°..+41.0°`** curl / **`+10.50 mm`** RC (`20/20`); Run **`36.37 mm`** lift / **`-42.0°..+39.3°`** curl / **`+4.35 mm`** RC (`20/20`); **`pelvis_x_p2p = 0.000000 mm`**; foot pitch **`-12°..+45°`**; COM-hip offset mean **`11.52 mm`** (max `12.21 mm`); **Digit II sickle claw clearance = `10.671 mm` L/R** | **PASS** |
| **Gate 6 (Mass Sync)** | Reloaded STL mass parity | **`319.25 g`** PLA + **`131.40 g`** RC = **`450.65 g`** (`0.0000 g` drift) | **PASS** |

---

## Bambu Lab P1S Slicer Notes & 9-Plate Print Table (`outputs/utahraptor_v1_0/`)
- **Print First:** `utahraptor_v1_0_00_coupon_varABC.3mf` (`12.01 g`, `0.72 h`) — verify `MG92B`/`MG90S` ear clearances, `Ø5 mm` D-flat coupler fit, and `MR105ZZ` bore before printing `02_chassis_and_belly.3mf`.
- **Slicer Settings:** `0.4 mm` nozzle, `0.20 mm` layer height, `3` walls (`5` walls on `04_neck_and_couplers` & `06_c07arex_linkages_plate`), `15%` Gyroid infill, **ZERO supports** (`max_oh45 = 8.65%`), `6 mm` outer brim recommended on `04_neck_and_couplers.3mf` (`75.4 mm²`), top glass propped / door cracked for PLA.

| Plate File (`.stl` & `.3mf`) | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | DFM |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :---: |
| `utahraptor_v1_0_00_coupon_varABC` | 1 | `74.0 × 26.0 × 12.0` | `12.01` | `0.72` | `0.00%` | `1565.0` | `100.0%` |
| `utahraptor_v1_0_01_skull_and_jaw` | 2 | `133.5 × 49.7 × 101.2` | `32.12` | `2.19` | `3.48%` | `726.1` | `100.0%` |
| `utahraptor_v1_0_02_chassis_and_belly` | 4 | `200.0 × 84.8 × 56.5` | `94.95` | `5.51` | `6.83%` | `249.8` | `100.0%` |
| `utahraptor_v1_0_03_torso_clamshells_and_arms` | 4 | `134.6 × 97.5 × 99.5` | `35.85` | `2.39` | `4.29%` | `167.4` | `100.0%` |
| `utahraptor_v1_0_04_neck_and_couplers` | 9 | `85.0 × 110.8 × 43.3` | `29.73` | `1.83` | `7.99%` | `75.4` | `100.0%` |
| `utahraptor_v1_0_05_legs_femur_tibia_meta` | 6 | `152.0 × 137.3 × 14.3` | `29.58` | `1.70` | `3.27%` | `276.5` | `100.0%` |
| `utahraptor_v1_0_06_c07arex_linkages_plate` | 15 | `183.8 × 95.0 × 3.6` | `10.33` | `0.59` | `0.00%` | `136.0` | `100.0%` |
| `utahraptor_v1_0_07_feet_pair` | 4 | `97.4 × 91.6 × 27.2` | `24.01` | `1.44` | `3.99%` | `447.7` | `100.0%` |
| `utahraptor_v1_0_08_tail_segments` | 10 | `173.1 × 96.4 × 23.7` | `50.67` | `2.91` | `8.65%` | `135.8` | `100.0%` |
| **TOTAL (`9 / 9` Support-Free)** | **55** | **All `≤ 200.0 mm`** | **`319.25 g`** | **`19.28 h`** | **Max `8.65%`** | **Min `75.4`** | **`9/9` ✅** |
