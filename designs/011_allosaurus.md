# Design #011 — Allosaurus fragilis `v2.0` (`Organic Sculpt` · Jurassic Horned Predator Edition)

- **ID:** `011_allosaurus` *(theropod family alongside [`#006 Adult Apex T-Rex v18.2`](./006_walking_trex_mech.md), [`#009A Compact M1.1 v2.0`](./009a_trex_compact_m1.md), [`#009B Micro M2.1 v2.0`](./009b_trex_micro_m2.md), [`#009C Cute Baby Hatchling v2.0`](./009c_trex_baby_hatchling.md), and [`#010 Utahraptor v2.0`](./010_utahraptor.md))*
- **Version:** `allosaurus_v2_0_organic_sculpt` (`outputs/allosaurus_v1_0/`) | **Spec:** `SPEC v006` | **Stage:** `04_test_print` | **Print Status:** **`UNTESTED`** *(never `SHIP` without physical P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md))*
- **Verified Telemetry Source:** [`outputs/allosaurus_v1_0/metrics.json`](../outputs/allosaurus_v1_0/metrics.json) (`product_studio/app/dfm_engine.py`, PLA, 3 walls, 15% infill, reloaded STLs)
- **Self-Improving Loop Status:** **`v2.0 Organic Sculpt` (`READY_FOR_TEST_PRINT`, `0` P0 / `0` P1 — [`011_allosaurus_v2_0_critic.md`](../critic_ralph/reviews/011_allosaurus_v2_0_critic.md) Wave 3 dynamic `jaw_mg90s` P0 patched & verified `0.000000 mm³` across `0°..48°` in `Gate 2C`; skull roof `2.77 mm`, occipital `2.72 mm`, `9/9` @ `100.0%` DFM, `35/35` OPEN bores, strictly `UNTESTED`)**.

---

## Verified Key Metrics (`outputs/allosaurus_v1_0/metrics.json`)
- **Assembled Envelope:** **`512.9 × 115.7 × 189.9 mm`** (`120,146` tris) — athletic Jurassic horned predator `Organic Sculpt`: sculpted lacrimal brow horns, jaw cheek-flaps, wide **`0°..48°` hatchet-bite gape**, smooth torso tapers, muscular 3-fingered forelimbs, muscular shrouded legs, 10-segment flared overlapping-collar Jurassic counterbalance tail, and 45° arcuate cam-slot feet.
- **Mass & Print Time:** **`342.54 g`** PLA (`0.0000 g` drift) + **`131.40 g`** RC hardware (`6` micro servos + LiPo + Rx/UBEC) = **`473.94 g`** RC-loaded · **`20.61 h`** total across **`9 / 9` `.stl` & `.3mf` plates** (`54` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 200.0 mm` / `fits_220mm`).
- **100% Support-Free P1S DFM:** **`9 / 9` plates @ `100.0%` DFM**, **`max_oh45 = 7.60%`** (`08_tail_segments`), `min_component_bed = 98.6 mm²` (`04_neck_and_couplers` — recommend `5 mm` outer brim).
- **Bilateral 2-Axis Differential Neck + Drivetrain (`6` Real Off-The-Shelf Micro Servos):**
  - `2×` Coaxial `MG92B` metal-gear hips (`3.5 kg·cm @ 6V` → **`> 3.3×` torque SF** vs `473.94 g` loaded mass) driving `Ø5.0 mm` D-flat steel hip shafts on `MR105ZZ` (`5×10×4 mm`) bearings.
  - **`2×` Symmetrical Bilateral `MG90S` Neck Servos** (`L-Neck +Y` & `R-Neck -Y` at `X = +33.5, |Y| = 15.75, Z = +11.5 mm`, `R_horn = 18.0 mm`, `17.5 mm` lever, `53.62 mm` rigid 3D bilateral pushrods on `06_c07arex_linkages_plate`) driving a central **2-DOF Cardan Gimbal** (`yaw X = +51.0 mm`, `±22°`; `pitch [67.5, 6.0] mm`, `±15°`) with **`0.000000 mm` rigid pushrod length error**, **Spektrum DX8 V-Tail Differential Mix**, and exact 17-key `X-Trex-Pose-Telemetry` (`0.000°` drift).
  - `1×` Dual-Shear `MG90S` Tail Sway (`X = -52.0 mm`, recessed `Z = +20.0 mm` shelf, `±20°` 10-segment flared-collar tail) + `1×` Internal Cranium `MG90S` Wide-Gape Hatchet-Bite Jaw (`0°..48°`, **`0.000000 mm³`** dynamic `jaw_mg90s` ↔ `02_jaw_lower` sweep).

---

## Real Off-The-Shelf RC Hardware BOM & Spektrum DX8 V-Tail Mix Map

| DX8 Channel | Function | Real Hardware | Verified Dims (`mm`) | Mass | Travel / Spec |
| :--- | :--- | :--- | :--- | ---: | :--- |
| **CH1 (Throttle/R-V)** | Left Hip Drive | **TowerPro MG92B** (20T metal gear) | `22.8 × 12.2 × 31.0` *(ears `32.5×12.2×2.5`)* | `13.8 g` | `3.5 kg·cm @ 6V` (`> 3.4×` SF), `Ø5 mm` D-flat shaft + `MR105ZZ` |
| **CH2 (Aileron/R-H)** | Right Hip Drive | **TowerPro MG92B** (20T metal gear) | `22.8 × 12.2 × 31.0` *(ears `32.5×12.2×2.5`)* | `13.8 g` | `3.5 kg·cm @ 6V` (`> 3.4×` SF), `Ø5 mm` D-flat shaft + `MR105ZZ` |
| **CH3 (Elevator/L-V)** | Hatchet-Bite Jaw | **MG90S** (internal cranium bay) | `22.8 × 12.2 × 28.5` | `13.4 g` | **`0° to 48°`** wide-gape zero-collision bite |
| **CH4 (V-Tail Mix A)** | Left Bilateral Neck (`+Y`) | **MG90S** (`l_neck = pitch + yaw`) | `22.8 × 12.2 × 28.5` | `13.4 g` | `53.62 mm` rigid 3D pushrod → Cardan gimbal (`±22°` yaw / `±15°` pitch) |
| **CH6 (V-Tail Mix B)** | Right Bilateral Neck (`-Y`) | **MG90S** (`r_neck = pitch - yaw`) | `22.8 × 12.2 × 28.5` | `13.4 g` | `53.62 mm` rigid 3D pushrod → `0.000000 mm` length err |
| **CH5 (Aux1)** | Jurassic Tail Sway | **MG90S** (dual-shear `X = -52.0`) | `22.8 × 12.2 × 28.5` | `13.4 g` | `±20°` dual-shear 10-segment Jurassic tail |
| **Radio** | 6-Ch DSMX Rx | **Lemon Rx DSMX Micro 6-ch** | `24.0 × 16.0 × 7.0` | `4.0 g` | 100% Spektrum DX8 V-Tail mix compatible |
| **Battery** | 2S LiPo Pack | **2S 500mAh LiPo** (`XT30`) | `55.0 × 30.0 × 12.5` | `30.0 g` | Organic underbelly bay (`Gate 2B = 0.0000 mm³`) |
| **Power Rail** | Regulated 5V | **5V 3A Micro UBEC** | `22.0 × 12.0 × 6.0` | `5.0 g` | Dedicated servo bus |
| **Fasteners/Bearings** | Shafts & Pins | `Ø5 mm` steel shafts, `MR105ZZ`, `MR83ZZ`, M2/M3 | — | `~11.2 g` | **Total RC Hardware = `131.4 g`** |

---

## Verified 12+ Gate Summary (`SPEC v006` — All Gates PASS, Strictly `UNTESTED` Physically)

| Gate | Requirement | Verified Result | Status |
| :--- | :--- | :--- | :---: |
| **Gate 1 (DFM)** | Watertight, `≤ 220 mm`, support-free | **`9 / 9` `.stl` & `.3mf` @ `100.0%` DFM**, `max_oh45 = 7.60%`, `54` shells, `0` voids/floating, all `≤ 200.0 mm` | **PASS** |
| **Gate 2 / 2B (LiPo)** | Negative cutters & `55×30×12.5 mm` LiPo fit | **`0.0000 mm³`** negative cutters; **`0.0000 mm³`** LiPo fit | **PASS** |
| **Gate 2C (6 Servos + Dynamic Jaw)** | Real hardware fit + dynamic `jaw_mg90s` `0..48°` | **`0.000000 mm³`** across `2× MG92B`, `4× MG90S`, Lemon Rx Micro, 5V 3A UBEC & **`0.000000 mm³` dynamic `jaw_mg90s` ↔ `02_jaw_lower` @ `0°/12°/24°/36°/48°`** | **PASS** |
| **Gate 2D (Partition Walls)** | P1S wall thickness `≥ 1.2 mm` PLA | **`2.0 mm`** MG92B↔LiPo floor, **`7.1 mm`** Rx↔neck septum, **`2.2 mm`** L↔R neck spine, **`2.77 mm`** skull roof, **`2.72 mm`** occipital wall (`min = 2.0 mm`) | **PASS** |
| **Gate 3 / 3B / 3C** | Walk/Run, arc slot, 17-pose bench sweep | **`0.0000 mm³`** Walk & Run (flared tail collars + shrouded legs); **`0.0000 mm`** arc-slot err; **`0.0000 mm³`** across **`17`** 6-servo bench poses w/ **`0.000000 mm` pushrod length err** | **PASS** |
| **Gate 4 / 4B** | Raycast bores & solid arc-slot walls | **`35 / 35` (`100.0%`) OPEN bores** (incl. both jaw hinge bores); solid outer (`79.35 mm³`), inner (`56.54 mm³`), rear/front stops (`16.78 mm³`), `0.0 mm³` channel | **PASS** |
| **Gate 5 (Gait & COM Balance)** | `20/20` Walk & Run, high lift, `0` X-surge, COM balance | Walk **`30.94 mm`** lift / **`-42.0°..+42.0°`** curl / **`+7.58 mm`** RC (`20/20`); Run **`33.27 mm`** lift / **`-42.0°..+42.0°`** curl / **`+5.68 mm`** RC (`20/20`); **`pelvis_x_p2p = 0.000000 mm`**; foot pitch **`-12°..+45°`**; COM-hip offset mean **`8.31 mm`** (max `8.89 mm`) PASS | **PASS** |
| **Gate 6 (Mass Sync)** | Reloaded STL mass parity | **`342.54 g`** PLA + **`131.40 g`** RC = **`473.94 g`** (`0.0000 g` drift) | **PASS** |

---

## Bambu Lab P1S Slicer Notes & 9-Plate Print Table (`outputs/allosaurus_v1_0/`)
- **Print First:** `allosaurus_v1_0_00_coupon_varABC.3mf` (`12.01 g`, `0.72 h`) — verify `MG92B`/`MG90S` ear clearances, `Ø5 mm` D-flat coupler fit, and `MR105ZZ` bore before printing `02_chassis_and_belly.3mf`.
- **Slicer Settings:** `0.4 mm` nozzle, `0.20 mm` layer height, `3` walls (`5` walls on `04_neck_and_couplers` & `06_c07arex_linkages_plate`), `15%` Gyroid infill, **ZERO supports** (`max_oh45 = 7.60%`), `5 mm` outer brim recommended on `04_neck_and_couplers.3mf` (`98.6 mm²`), top glass propped / door cracked for PLA.

| Plate File (`.stl` & `.3mf`) | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | DFM |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :---: |
| `allosaurus_v1_0_00_coupon_varABC` | 1 | `74.0 × 26.0 × 12.0` | `12.01` | `0.72` | `0.00%` | `1565.0` | `100.0%` |
| `allosaurus_v1_0_01_skull_and_jaw` | 2 | `140.6 × 51.4 × 96.0` | `36.69` | `2.42` | `4.03%` | `848.0` | `100.0%` |
| `allosaurus_v1_0_02_chassis_and_belly` | 4 | `200.0 × 84.8 × 56.5` | `94.95` | `5.51` | `6.83%` | `249.8` | `100.0%` |
| `allosaurus_v1_0_03_torso_clamshells_and_arms` | 4 | `134.5 × 96.8 × 100.0` | `37.80` | `2.50` | `3.49%` | `156.2` | `100.0%` |
| `allosaurus_v1_0_04_neck_and_couplers` | 8 | `88.6 × 78.2 × 52.7` | `32.08` | `1.99` | `6.34%` | `98.6` | `100.0%` |
| `allosaurus_v1_0_05_legs_femur_tibia_meta` | 6 | `135.7 × 123.2 × 14.5` | `27.51` | `1.59` | `3.41%` | `271.8` | `100.0%` |
| `allosaurus_v1_0_06_c07arex_linkages_plate` | 15 | `177.4 × 94.5 × 3.6` | `9.84` | `0.56` | `0.00%` | `136.0` | `100.0%` |
| `allosaurus_v1_0_07_feet_pair` | 4 | `97.5 × 91.9 × 24.3` | `21.77` | `1.31` | `3.28%` | `546.0` | `100.0%` |
| `allosaurus_v1_0_08_tail_segments` | 10 | `166.2 × 120.8 × 30.0` | `69.89` | `4.01` | `7.60%` | `100.5` | `100.0%` |
| **TOTAL (`9 / 9` Support-Free)** | **54** | **All `≤ 200.0 mm`** | **`342.54 g`** | **`20.61 h`** | **Max `7.60%`** | **Min `98.6`** | **`9/9` ✅** |
