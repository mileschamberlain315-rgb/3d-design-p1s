# Design #009A — T-Rex Compact M1.1 `v2.0` (`~65%` Scale Organic Sculpt · Bilateral 2-Axis Edition)

- **ID:** `009a_trex_compact_m1` *(derived from flagship [`#006 Adult Apex T-Rex v18.2`](./006_walking_trex_mech.md))*
- **Version:** `compact_m1_1_65pct_v2_0_organic_sculpt` (`outputs/trex_compact_m1_65pct/`) | **Spec:** `SPEC v006` | **Stage:** `04_test_print` | **Print Status:** **`UNTESTED`** *(never `SHIP` without physical P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md))*
- **Verified Telemetry Source:** [`outputs/trex_compact_m1_65pct/metrics.json`](../outputs/trex_compact_m1_65pct/metrics.json) (`product_studio/app/dfm_engine.py`, PLA, 3 walls, 15% infill, reloaded STLs)
- **Independent Critic Verdict:** [`009a_trex_compact_m1_v2_0_critic.md`](../critic_ralph/reviews/009a_trex_compact_m1_v2_0_critic.md) — **`92.5 / 100` (`READY_FOR_TEST_PRINT`, `0` P0, `0` P1, strictly `UNTESTED`)** — Wave 3 final re-audit verified **`0.000000 mm³`** dynamic `jaw_mg90s` ↔ `02_jaw_lower` across `0°..38°`, overlapping flared tail scale collars, muscular shrouded legs, smooth torso tapers, jaw cheek-flaps, and exact 17-key telemetry (`< 0.005°` SVD).

---

## Verified Key Metrics (`outputs/trex_compact_m1_65pct/metrics.json`)
- **Assembled Envelope:** **`471.2 × 115.7 × 177.5 mm`** (`108,442` tris) — ~65% desktop-friendly `Organic Sculpt` scale with flared overlapping tail scale collars, muscular shrouded legs, smooth torso tapers, and sculpted jaw cheek-flaps.
- **Mass & Print Time:** **`337.83 g`** PLA (`0.0000 g` drift) + **`131.40 g`** RC hardware (`6` micro servos + LiPo + Rx/UBEC) = **`469.23 g`** RC-loaded · **`20.33 h`** total across **`9 / 9` `.stl` & `.3mf` plates** (`53` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 200.0 mm`).
- **100% Support-Free P1S DFM:** **`9 / 9` plates @ `100.0%` DFM**, **`max_oh45 = 7.29%`** (`08_tail_segments`), `min_component_bed = 91.5 mm²` (`08_tail_segments` — recommend `4 mm` outer brim on tail plate).
- **Bilateral 2-Axis Differential Gimbal Neck + Drivetrain (`6` Servos):**
  - `2×` Coaxial `MG92B` metal-gear hips (`3.5 kg·cm @ 6V` → **`> 3.3×` torque SF** vs `469.23 g` loaded mass) driving `Ø5.0 mm` D-flat steel hip shafts on `MR105ZZ` (`5×10×4 mm`) bearings.
  - **`2×` Symmetrical Bilateral `MG90S` Neck Servos** (`L-Neck +Y` & `R-Neck -Y` at `X = +33.5, |Y| = 15.75, Z = +11.5 mm`, `R_horn = 12.0 mm`, `17.5 mm` control lever, `1.46×` MA) driving a central **2-DOF Cardan Gimbal** (`yaw X = +51.0 mm`, `±22°`; `pitch [67.5, 6.0] mm`, `±15°`) via physical 3D bilateral pushrods (`06_c07arex_linkages_plate`, `15` comps) with **Spektrum DX8 V-Tail Differential Mix (`l_neck = pitch + yaw`, `r_neck = pitch - yaw`)**, Live 3D Cloth Skin, and exact 17-key `X-Trex-Pose-Telemetry` (`< 0.005°` SVD).
  - `1×` Dual-Shear `MG90S` Tail Sway (`X = -52`, `Z = +20` shelf, `±20°`, flared overlapping tail collars) + `1×` Internal Cranium `MG90S` Jaw (`0°..38°`, **`0.000000 mm³`** dynamic `jaw_mg90s` ↔ `02_jaw_lower` sweep).

---

## Real Off-The-Shelf RC Hardware BOM & Spektrum DX8 Channel Map

| DX8 Channel | Function | Real Hardware | Verified Dims (`mm`) | Mass | Travel / Spec |
| :--- | :--- | :--- | :--- | ---: | :--- |
| **CH1 (Throttle/R-V)** | Left Hip Drive | **TowerPro MG92B** (20T metal gear) | `22.8 × 12.2 × 31.0` *(ears `32.5×12.2×2.5`)* | `13.8 g` | `3.5 kg·cm @ 6V`, `Ø5 mm` D-flat shaft + `MR105ZZ` |
| **CH2 (Aileron/R-H)** | Right Hip Drive | **TowerPro MG92B** (20T metal gear) | `22.8 × 12.2 × 31.0` *(ears `32.5×12.2×2.5`)* | `13.8 g` | `3.5 kg·cm @ 6V`, `Ø5 mm` D-flat shaft + `MR105ZZ` |
| **CH3 (Elevator/L-V)** | Jaw Bite | **MG90S / SG90** (internal cranium bay) | `22.8 × 12.2 × 28.5` | `13.4 g` | `0° to 38°` zero-collision bite |
| **CH4 (V-Tail Mix A)** | Left Bilateral Neck (`+Y`) | **MG90S** (`l_neck = pitch + yaw`) | `22.8 × 12.2 × 28.5` | `13.4 g` | Bilateral 3D pushrod → Cardan gimbal (`±22°` yaw / `±15°` pitch) |
| **CH6 (V-Tail Mix B)** | Right Bilateral Neck (`-Y`) | **MG90S** (`r_neck = pitch - yaw`) | `22.8 × 12.2 × 28.5` | `13.4 g` | Bilateral 3D pushrod → Cardan gimbal (`1.46×` MA) |
| **CH5 (Aux1)** | Tail Counter-Sway | **MG90S** (dual-shear `X = -52`, `Z = +20` shelf) | `22.8 × 12.2 × 28.5` | `13.4 g` | `±20°` dual-shear `tail_0` |
| **Radio** | 6-Ch DSMX Rx | **Lemon Rx DSMX Micro 6-ch** | `24.0 × 16.0 × 7.0` | `4.0 g` | 100% Spektrum DX8 V-Tail mix compatible |
| **Battery** | 2S LiPo Pack | **2S 500mAh LiPo** (`XT30`) | `55.0 × 30.0 × 12.5` | `30.0 g` | Organic underbelly bay (`Gate 2B = 0.0000 mm³`) |
| **Power Rail** | Regulated 5V | **5V 3A Micro UBEC** | `22.0 × 12.0 × 6.0` | `5.0 g` | Dedicated servo bus |
| **Fasteners/Bearings** | Shafts & Pins | `Ø5 mm` steel shafts, `MR105ZZ`, `MR83ZZ`, M2/M3 | — | `~11.2 g` | **Total RC Hardware = `131.4 g`** |

---

## Verified 12-Gate Table (`SPEC v006` — All Gates PASS, Strictly `UNTESTED` Physically)

| Gate | Requirement | Verified Result | Status |
| :--- | :--- | :--- | :---: |
| **Gate 1 (DFM)** | Watertight, `≤ 220 mm`, support-free | **`9 / 9` `.stl` & `.3mf` @ `100.0%` DFM**, `max_oh45 = 7.29%`, `53` shells, `0` voids/floating | **PASS** |
| **Gate 2 / 2B (LiPo)** | Negative cutters & `55×30×12.5 mm` LiPo fit | **`0.0000 mm³`** negative cutters; **`0.0000 mm³`** LiPo fit | **PASS** |
| **Gate 2C (6 Servos + Dynamic Jaw)** | Real hardware fit + dynamic `jaw_mg90s` `0..38°` | **`0.000000 mm³`** across `2× MG92B`, `4× MG90S`, Lemon Rx, UBEC & **`0.000000 mm³` dynamic `jaw_mg90s` ↔ `02_jaw_lower` @ `0°/5°/14°/25°/38°`** | **PASS** |
| **Gate 2D (Partition Walls)** | P1S wall thickness `≥ 1.2 mm` PLA | **`2.0 mm`** MG92B↔LiPo floor, **`7.1 mm`** Rx↔neck septum, **`2.2 mm`** L↔R neck spine, **`2.24–3.84 mm`** cranial dome (`min = 2.0 mm`) | **PASS** |
| **Gate 3 / 3B / 3C** | Walk/Run, arc slot, 6-servo bench sweep | **`0.0000 mm³`** Walk & Run; **`0.0000 mm`** arc-slot err (`[-12.56°, +44.61°]`); **`0.0000 mm³`** across **`17`** 6-servo bench poses | **PASS** |
| **Gate 4 / 4B** | Raycast bores & solid arc-slot walls | **`33 / 33` (`100%`) OPEN bores** (incl. both jaw hinge bores); solid outer (`79.35 mm³`), inner (`56.54 mm³`), stops (`16.78 mm³`), `0.0 mm³` channel | **PASS** |
| **Gate 5 (Gait & Stability)** | `20/20` Walk & Run, lift, curl, `0` X-surge | Walk **`27.58 mm`** lift / **`-40.0°..+39.1°`** curl / **`+12.03 mm`** RC (`20/20`); Run **`30.95 mm`** lift / **`-42.0°..+39.3°`** curl / **`+5.41 mm`** RC (`20/20`); **`pelvis_x_p2p = 0.0000 mm`**; foot pitch **`-12°..+45°`** | **PASS** |
| **Gate 6 (Mass Sync)** | Reloaded STL mass parity | **`337.83 g`** PLA + **`131.40 g`** RC = **`469.23 g`** (`0.0000 g` drift) | **PASS** |

---

## Bambu Lab P1S Slicer Notes & 9-Plate Print Table (`outputs/trex_compact_m1_65pct/`)
- **Print First:** `trex_compact_m1_00_coupon_varABC.3mf` (`12.01 g`, `0.72 h`) — verify `MG92B`/`MG90S` ear clearances, `Ø5 mm` D-flat coupler fit, and `MR105ZZ` bore before printing `02_chassis_and_belly.3mf`.
- **Slicer Settings:** `0.4 mm` nozzle, `0.20 mm` layer height, `3` walls (`5` walls on `04_neck_and_couplers` & `06_c07arex_linkages_plate`), `15%` Gyroid infill, **ZERO supports** (`max_oh45 = 7.29%`), `4 mm` outer brim recommended on `08_tail_segments.3mf` (`91.5 mm²` tail tip), top glass propped / door cracked for PLA.

| Plate File (`.stl` & `.3mf`) | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | DFM |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :---: |
| `trex_compact_m1_00_coupon_varABC` | 1 | `74.0 × 26.0 × 12.0` | `12.01` | `0.72` | `0.00%` | `1565.0` | `100.0%` |
| `trex_compact_m1_01_skull_and_jaw` | 2 | `125.0 × 61.0 × 86.9` | `38.71` | `2.50` | `3.72%` | `892.5` | `100.0%` |
| `trex_compact_m1_02_chassis_and_belly` | 4 | `200.0 × 84.8 × 56.5` | `94.95` | `5.51` | `6.83%` | `249.8` | `100.0%` |
| `trex_compact_m1_03_torso_clamshells_and_arms` | 4 | `138.3 × 73.5 × 100.0` | `38.12` | `2.52` | `3.56%` | `124.5` | `100.0%` |
| `trex_compact_m1_04_neck_and_couplers` | 8 | `88.6 × 78.2 × 56.8` | `35.13` | `2.18` | `5.34%` | `106.0` | `100.0%` |
| `trex_compact_m1_05_legs_femur_tibia_meta` | 6 | `134.6 × 120.6 × 14.5` | `26.82` | `1.55` | `3.52%` | `258.7` | `100.0%` |
| `trex_compact_m1_06_c07arex_linkages_plate` | 15 | `177.4 × 94.3 × 3.6` | `9.66` | `0.55` | `0.00%` | `136.0` | `100.0%` |
| `trex_compact_m1_07_feet_pair` | 4 | `94.5 × 92.2 × 24.3` | `21.91` | `1.32` | `3.30%` | `549.8` | `100.0%` |
| `trex_compact_m1_08_tail_segments` | 9 | `160.2 × 114.4 × 29.8` | `60.52` | `3.48` | `7.29%` | `91.5` | `100.0%` |
| **TOTAL (`9 / 9` Support-Free)** | **53** | **All `≤ 200.0 mm`** | **`337.83 g`** | **`20.33 h`** | **Max `7.29%`** | **Min `91.5`** | **`9/9` ✅** |
