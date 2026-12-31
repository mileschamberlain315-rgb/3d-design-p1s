# Design #009B — T-Rex Desktop Micro M2.1 (`~48%` Scale Bilateral 2-Axis Differential Gimbal Neck Edition)

- **ID:** `009b_trex_micro_m2` *(derived from flagship [`#006 Walking T-Rex v16.0`](./006_walking_trex_mech.md) & [`#009A Compact M1.1`](./009a_trex_compact_m1.md))*
- **Version:** `trex_micro_m2_1_48pct` (`outputs/trex_micro_m2_48pct/`) | **Stage:** `04_test_print` | **Print Status:** **`UNTESTED`** *(never `SHIP` without physical P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md))*
- **Verified Telemetry Source:** [`outputs/trex_micro_m2_48pct/metrics.json`](../outputs/trex_micro_m2_48pct/metrics.json) (`product_studio/app/dfm_engine.py`, PLA, 3 walls, 15% infill, reloaded STLs)
- **Self-Improving Loop History:** M2.0 initial → Independent Critic [`85.0 / 100 REVISE`](../critic_ralph/reviews/009b_trex_micro_m2_48pct_critic.md) (P0 dynamic jaw clash + 3 P1s fixed) → **M2.1 upgraded to Bilateral 2-Axis Differential Gimbal Neck + Real 3D Pushrods + Live 3D Cloth Skin (`5` real micro/sub-micro servos, `12/12` gates PASS, `min_wall = 1.6 mm`, `4.07×` MG90S torque SF, strictly `UNTESTED`)**.

---

## Verified Key Metrics (`outputs/trex_micro_m2_48pct/metrics.json`)
- **Assembled Envelope:** **`374.8 × 108.0 × 142.2 mm`** (`83,854` tris) — ultra-compact ~48% desktop walker.
- **Mass & Print Time:** **`199.40 g`** polymer + **`11.25 g`** `varA/B/C` coupon (`210.65 g` total printed) + **`70.7 g`** RC hardware (`5` servos + LiPo + Rx/BEC) = **`270.10 g`** RC-loaded (`0.0000 g` drift) · **`12.70 h`** total across **`8 / 8` `.stl` & `.3mf` plates** (`52` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 184.2 mm`).
- **100% Support-Free P1S DFM:** **`8 / 8` plates @ `100.0%` DFM**, **`max_oh45 = 6.06%`** (`02_chassis_and_belly`), `min_component_bed = 72.0 mm²`.
- **Bilateral 2-Axis Differential Gimbal Neck + Drivetrain (`5` Servos):**
  - `2×` Coaxial `TowerPro MG90S` metal-gear hips (`2.2 kg·cm @ 6V` → **`4.07×` torque SF** vs `270.10 g` loaded mass) driving `Ø4.0 mm` steel shafts on `MR84ZZ` (`4×8×3 mm`) bearings + stepped `20T → Ø4 mm` D-flat couplers.
  - **`2×` Symmetrical Bilateral `EMAX ES9051 4.3 g` Sub-Micro Neck Servos** (`+Y/-Y` anterior thorax) driving a central **2-DOF Cardan Universal Joint** (`yaw X = +41.5 mm`, `pitch X = +47.5, Z = +9.5 mm`) via physical **`29.0 mm` 3D bilateral pushrods** (`05_linkages_and_couplers`, `18` comps) for **`±22°` yaw & `±15°` pitch** with **Spektrum DX8 V-Tail / Elevon Differential Mix (`l_neck = pitch + yaw`, `r_neck = pitch - yaw`)** + Live 3D Cloth Skin.
  - `1×` Internal Cranium `EMAX ES9051 4.3 g` Jaw (`0°..38°`, `0.000000 mm³` dynamic collision).

---

## Real Off-The-Shelf RC Hardware BOM & Spektrum DX8 Channel Map

| DX8 Channel | Function | Real Hardware | Verified Dims (`mm`) | Mass | Travel / Spec |
| :--- | :--- | :--- | :--- | ---: | :--- |
| **CH1 (Throttle/R-V)** | Left Hip Drive | **TowerPro MG90S** (20T metal gear) | `22.8 × 12.2 × 28.5` *(ears `32.5×12.2×2.5`)* | `13.4 g` | `2.2 kg·cm @ 6V`, `Ø4 mm` shaft + `MR84ZZ` (`4.07×` SF) |
| **CH2 (Aileron/R-H)** | Right Hip Drive | **TowerPro MG90S** (20T metal gear) | `22.8 × 12.2 × 28.5` *(ears `32.5×12.2×2.5`)* | `13.4 g` | `2.2 kg·cm @ 6V`, `Ø4 mm` shaft + `MR84ZZ` (`4.07×` SF) |
| **CH3 (Elevator/L-V)** | Jaw Bite | **EMAX ES9051** (4.3 g sub-micro, cranium) | `19.6 × 8.0 × 19.6` *(ears `27.8×8.0×2.0`)* | `4.3 g` | `0.8 kg·cm`, `0°..38°` (`0.000000 mm³` dynamic clash) |
| **CH4 (V-Tail Mix A)** | Left Bilateral Neck (`+Y`) | **EMAX ES9051** (`l_neck = pitch + yaw`) | `19.6 × 19.6 × 8.0` *(ears `27.8×2.0×8.0`)* | `4.3 g` | `29.0 mm` 3D pushrod → Cardan U-joint (`±22°` yaw / `±15°` pitch) |
| **CH5 (V-Tail Mix B)** | Right Bilateral Neck (`-Y`) | **EMAX ES9051** (`r_neck = pitch - yaw`) | `19.6 × 19.6 × 8.0` *(ears `27.8×2.0×8.0`)* | `4.3 g` | `29.0 mm` 3D pushrod → Cardan U-joint (`0.0000 mm` err) |
| **Radio** | 6-Ch DSMX Rx | **Lemon Rx DSMX Micro** | `24.0 × 16.0 × 7.0` | `4.0 g` | 100% Spektrum DX8 V-Tail mix compatible |
| **Battery** | 2S LiPo Pack | **2S 300mAh LiPo** (`JST/PH2.0`) | `45.0 × 20.0 × 11.5` | `18.0 g` | Organic underbelly hull (`Gate 2B = 0.0000 mm³`) |
| **Power Rail** | Regulated 5V | **Mini 5V 3A BEC** | `18.0 × 11.0 × 5.0` | `4.0 g` | Dedicated servo rail |
| **Fasteners/Bearings** | Shafts & Pins | `Ø4 mm` steel shafts, `MR84ZZ`, M2 gimbal/pushrod | — | `~5.0 g` | **Total RC Hardware = `70.7 g`** |

---

## Verified 12-Gate Table (All Gates PASS — Strictly `UNTESTED` Physically)

| Gate | Requirement | Verified Result | Status |
| :--- | :--- | :--- | :---: |
| **Gate 1 (DFM)** | Watertight, `≤ 200 mm`, support-free | **`8 / 8` `.stl` & `.3mf` @ `100.0%` DFM**, `max_oh45 = 6.06%`, `52` shells, `0` voids/floating | **PASS** |
| **Gate 2 / 2B (LiPo)** | Negative cutters & `45×20×11.5 mm` LiPo fit | **`0.0000 mm³`** (`7` bays); **`0.0000 mm³`** `2S 300mAh LiPo` fit | **PASS** |
| **Gate 2C (5 Servos + Dynamic Jaw)** | Real hardware fit + dynamic jaw `0°..38°` | **`0.000000 mm³`** across `2× MG90S`, `3× ES9051`, Lemon Rx, BEC & **`0.000000 mm³` jaw-vs-ES9051 @ `0°/14°/25°/38°`** | **PASS** |
| **Gate 2D (Thin-Wall Audit)** | P1S wall thickness `≥ 1.2 mm` PLA | **`min_wall = 1.6 mm`** (`2.2 mm` MG90S↔LiPo floor, `2.4 mm` bilateral spine, `2.0 mm` neck webs, `1.6 mm` skull clevis, `2.115 mm` skull roof) | **PASS** |
| **Gate 3 / 3B / 3C** | Walk/Run, arc slot, 5-servo bench sweep | **`0.0000 mm³`** Walk & Run; **`0.0000 mm`** arc-slot err (`[-13.657°, +44.812°]`); **`0.0000 mm³`** across **`13`** 5-servo bench poses (incl. diagonal combos, `0.0000 mm` pushrod err) | **PASS** |
| **Gate 4 / 4B** | Raycast bores & solid arc-slot walls | **`29 / 29` (`100%`) OPEN bores**; solid outer (`70.61 mm³`), inner (`49.95 mm³`), stops (`11.97/12.78 mm³`), `0.0 mm³` channel | **PASS** |
| **Gate 5 (Gait & Stability)** | `20/20` Walk & Run, lift, curl, `0` X-surge | Walk **`24.66 mm`** lift / **`-40°..+40°`** curl / **`+5.97 mm`** RC (`20/20`); Run **`28.21 mm`** lift / **`-42°..+42°`** curl / **`+3.20 mm`** RC (`20/20`); **`pelvis_x_p2p = 0.0000 mm`**; foot pitch **`-12°..+45°`** | **PASS** |
| **Gate 6 (Mass & Torque)** | Reloaded STL parity & hip torque SF | **`199.40 g`** polymer + **`11.25 g`** coupon + **`70.7 g`** RC = **`270.10 g`** loaded (`0.0000 g` drift), **`4.07×` MG90S torque SF** | **PASS** |

---

## Bambu Lab P1S Slicer Notes & 8-Plate Print Table (`outputs/trex_micro_m2_48pct/`)
- **Print First:** `trex_micro_m2_00_coupon_varABC.3mf` (`11.25 g`, `0.64 h`, `3` coupons) — verify `MG90S`/`ES9051` pockets, `Ø4 mm` D-flat coupler fit, and `MR84ZZ` bearing seat before printing `02_chassis_and_belly.3mf`.
- **Slicer Settings:** `0.4 mm` nozzle, `0.16–0.20 mm` layer height, `3` walls (`5` walls on `05_linkages_and_couplers`), `15%` Gyroid infill, **ZERO supports** (`max_oh45 = 6.06%`), top glass propped / door cracked for PLA.

| Plate File (`.stl` & `.3mf`) | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | DFM |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :---: |
| `trex_micro_m2_00_coupon_varABC` | 3 | `156.0 × 20.0 × 4.6` | `11.25` | `0.64` | `0.00%` | `906.6` | `100.0%` |
| `trex_micro_m2_01_head_and_neck` | 5 | `111.5 × 81.7 × 64.4` | `36.02` | `2.26` | `4.86%` | `151.3` | `100.0%` |
| `trex_micro_m2_02_chassis_and_belly` | 5 | `144.6 × 109.0 × 45.0` | `63.37` | `3.70` | `6.06%` | `101.4` | `100.0%` |
| `trex_micro_m2_03_torso_and_arms` | 4 | `118.2 × 57.0 × 77.0` | `28.03` | `1.87` | `2.99%` | `87.3` | `100.0%` |
| `trex_micro_m2_04_legs_bones` | 6 | `142.5 × 111.6 × 4.8` | `16.40` | `0.93` | `0.62%` | `241.9` | `100.0%` |
| `trex_micro_m2_05_linkages_and_couplers` | 18 | `184.2 × 81.5 × 2.8` | `7.65` | `0.44` | `0.10%` | `72.0` | `100.0%` |
| `trex_micro_m2_06_feet_45deg` | 4 | `80.2 × 80.2 × 22.9` | `16.94` | `1.03` | `3.26%` | `448.6` | `100.0%` |
| `trex_micro_m2_07_tail_segments` | 7 | `136.4 × 78.8 × 26.2` | `30.99` | `1.83` | `4.42%` | `136.0` | `100.0%` |
| **TOTAL (`8 / 8` Support-Free)** | **52** | **All `≤ 184.2 mm`** | **`199.40 g`** *(+`11.25 g` coupon)* | **`12.70 h`** | **Max `6.06%`** | **Min `72.0`** | **`8/8` ✅** |
