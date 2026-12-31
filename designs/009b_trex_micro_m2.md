# Design #009B — T-Rex Desktop Micro M2 (`~48%` Scale Real Sub-Micro Servo Edition)

- **ID:** `009b_trex_micro_m2` *(derived from flagship [`#006 Walking T-Rex v15.2`](./006_walking_trex_mech.md) & [`#009A Compact M1`](./009a_trex_compact_m1.md))*
- **Version:** `trex_micro_m2_48pct` (`outputs/trex_micro_m2_48pct/`) | **Stage:** `04_test_print` | **Print Status:** **`UNTESTED`** *(never `SHIP` without physical P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md))*
- **Verified Telemetry Source:** [`outputs/trex_micro_m2_48pct/metrics.json`](../outputs/trex_micro_m2_48pct/metrics.json) (`product_studio/app/dfm_engine.py`, PLA, 3 walls, 15% infill, reloaded STLs)
- **Self-Improving Loop History:** Initial 7-plate build → Independent Critic [`85.0 / 100 REVISE`](../critic_ralph/reviews/009b_trex_micro_m2_48pct_critic.md) (caught 1 P0 dynamic `jaw_es9051` vs `02_jaw_lower` clash + 3 P1s: thin walls `0.60/0.92/0.56 mm` & missing `00_coupon_varABC`) → **rebuilt & verified ALL gates PASS (`8/8` plates incl. `11.25 g` coupon, `0.000000 mm³` dynamic jaw-vs-ES9051 across `0°..38°`, `min_wall = 1.3 mm`)**.

---

## Verified Key Metrics (`outputs/trex_micro_m2_48pct/metrics.json`)
- **Assembled Envelope:** **`373.3 × 108.0 × 142.2 mm`** (`82,178` tris) — ultra-compact ~48% desktop walker.
- **Mass & Print Time:** **`206.95 g`** polymer + **`11.25 g`** `varA/B/C` coupon + **`66.4 g`** RC hardware = **`273.35 g`** RC-loaded (`0.0000 g` drift) · **`13.14 h`** total across **`8 / 8` `.stl` & `.3mf` plates** (`49` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 200 mm`).
- **100% Support-Free P1S DFM:** **`8 / 8` plates @ `100.0%` DFM**, **`max_oh45 = 6.63%`** (`02_chassis_and_belly`), `min_component_bed = 72.0 mm²`.
- **Drivetrain & Torque Safety:** `2×` Coaxial `TowerPro MG90S` metal-gear hips (`2.2 kg·cm @ 6V` → **`4.02×` torque SF** vs `273.35 g` loaded mass) driving `Ø4.0 mm` steel shafts on `MR84ZZ` (`4×8×3 mm`) bearings + stepped `20T → Ø4 mm` D-flat couplers; vertical dual-shear `EMAX ES9051 4.3 g` Neck Yaw (`±22°`) + internal cranium `EMAX ES9051 4.3 g` Jaw (`0°..38°`, zero dynamic collision).

---

## Real Off-The-Shelf RC Hardware BOM & Spektrum DX8 Channel Map

| DX8 Channel | Function | Real Hardware | Verified Dims (`mm`) | Mass | Travel / Spec |
| :--- | :--- | :--- | :--- | ---: | :--- |
| **CH1 (Throttle/R-V)** | Left Hip Drive | **TowerPro MG90S** (20T metal gear) | `22.8 × 12.2 × 28.5` *(ears `32.5×12.2×2.5`)* | `13.4 g` | `2.2 kg·cm @ 6V`, `Ø4 mm` shaft + `MR84ZZ` (`4.02×` SF) |
| **CH2 (Aileron/R-H)** | Right Hip Drive | **TowerPro MG90S** (20T metal gear) | `22.8 × 12.2 × 28.5` *(ears `32.5×12.2×2.5`)* | `13.4 g` | `2.2 kg·cm @ 6V`, `Ø4 mm` shaft + `MR84ZZ` (`4.02×` SF) |
| **CH3 (Elevator/L-V)** | Jaw Bite | **EMAX ES9051** (4.3 g sub-micro, cranium) | `19.6 × 8.0 × 19.6` *(ears `27.8×8.0×2.0`)* | `4.3 g` | `0.8 kg·cm`, `0°..38°` (`0.000000 mm³` dynamic clash) |
| **CH4 (Rudder/L-H)** | Neck Yaw Swivel | **EMAX ES9051** (4.3 g sub-micro, `X = +36`) | `19.6 × 8.0 × 19.6` *(ears `27.8×8.0×2.0`)* | `4.3 g` | `0.8 kg·cm`, `±22°` dual-shear w/ lower M2 thrust strap |
| **Radio** | 6-Ch DSMX Rx | **Lemon Rx DSMX Micro** | `24.0 × 16.0 × 7.0` | `4.0 g` | 100% Spektrum DX8 compatible |
| **Battery** | 2S LiPo Pack | **2S 300mAh LiPo** (`JST/PH2.0`) | `45.0 × 20.0 × 11.5` | `18.0 g` | Organic underbelly hull (`Gate 2B = 0.0000 mm³`) |
| **Power Rail** | Regulated 5V | **Mini 5V 3A BEC** | `18.0 × 11.0 × 5.0` | `4.0 g` | Dedicated servo rail |
| **Fasteners/Bearings** | Shafts & Pins | `Ø4 mm` steel shafts, `MR84ZZ`, M2/M2.5 | — | `~5.0 g` | **Total RC Hardware = `66.4 g`** |

---

## Verified Gate Table (All Gates PASS — Strictly `UNTESTED` Physically)

| Gate | Requirement | Verified Result | Status |
| :--- | :--- | :--- | :---: |
| **Gate 1 (DFM)** | Watertight, `≤ 200 mm`, support-free | **`8 / 8` `.stl` & `.3mf` @ `100.0%` DFM**, `max_oh45 = 6.63%`, `0` voids/floating | **PASS** |
| **Gate 2 / 2B (LiPo)** | Negative cutters & `45×20×11.5 mm` LiPo fit | **`0.0000 mm³`** (`6` bays); **`0.0000 mm³`** `2S 300mAh LiPo` fit | **PASS** |
| **Gate 2C (4 Servos + Dynamic Jaw)** | Real hardware fit + dynamic jaw `0°..38°` | **`0.000000 mm³`** across `2× MG90S`, `2× ES9051`, Lemon Rx, BEC & **`0.000000 mm³` jaw-vs-ES9051 @ `0°/14°/25°/38°`** | **PASS** |
| **Gate 2D (Thin-Wall Audit)** | P1S wall thickness `≥ 1.2 mm` PLA | **`min_wall = 1.3 mm`** (`2.2 mm` MG90S↔LiPo floor, `2.4 mm` turret corners, `1.6 mm` skull clevis, `2.115 mm` skull roof) | **PASS** |
| **Gate 3 / 3B / 3C** | Walk/Run, arc slot, 4-servo bench sweep | **`0.0000 mm³`** Walk & Run; **`0.0000 mm`** arc-slot err; **`0.0000 mm³`** across `9` bench poses | **PASS** |
| **Gate 4 / 4B** | Raycast bores & solid arc-slot walls | **`23 / 23` (`100%`) OPEN bores**; solid outer (`70.61 mm³`), inner (`49.95 mm³`), stops (`11.97/12.78 mm³`), `0.0 mm³` channel | **PASS** |
| **Gate 5 (Gait & Stability)** | `20/20` Walk & Run, lift, curl, `0` X-surge | Walk **`24.66 mm`** lift / **`-40°..+40°`** curl / **`+5.84 mm`** RC (`20/20`); Run **`28.21 mm`** lift / **`-42°..+42°`** curl / **`+3.26 mm`** RC (`20/20`); **`pelvis_x_p2p = 0.0000 mm`**; foot pitch **`-12°..+45°`** | **PASS** |
| **Gate 6 (Mass & Torque)** | Reloaded STL parity & hip torque SF | **`206.95 g`** polymer + **`11.25 g`** coupon + **`66.4 g`** RC = **`273.35 g`** loaded (`0.0000 g` drift), **`4.02×` MG90S torque SF** | **PASS** |

---

## Bambu Lab P1S Slicer Notes & 8-Plate Print Table (`outputs/trex_micro_m2_48pct/`)
- **Print First:** `trex_micro_m2_00_coupon_varABC.3mf` (`11.25 g`, `0.64 h`, `3` coupons) — verify `MG90S`/`ES9051` pockets, `Ø4 mm` D-flat coupler fit, and `MR84ZZ` bearing seat before printing `02_chassis_and_belly.3mf`.
- **Slicer Settings:** `0.4 mm` nozzle, `0.16–0.20 mm` layer height, `3` walls (`5` walls on `05_linkages_and_couplers`), `15%` Gyroid infill, **ZERO supports** (`max_oh45 = 6.63%`), top glass propped / door cracked for PLA.

| Plate File (`.stl` & `.3mf`) | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | DFM |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :---: |
| `trex_micro_m2_00_coupon_varABC` | 3 | `156.0 × 20.0 × 4.6` | `11.25` | `0.64` | `0.00%` | `906.6` | `100.0%` |
| `trex_micro_m2_01_head_and_neck` | 5 | `111.5 × 81.7 × 64.4` | `36.02` | `2.26` | `4.86%` | `151.3` | `100.0%` |
| `trex_micro_m2_02_chassis_and_belly` | 4 | `140.5 × 96.0 × 45.0` | `68.14` | `3.97` | `6.63%` | `348.4` | `100.0%` |
| `trex_micro_m2_03_torso_and_arms` | 4 | `118.2 × 57.0 × 83.0` | `31.38` | `2.08` | `3.26%` | `87.3` | `100.0%` |
| `trex_micro_m2_04_legs_bones` | 6 | `142.5 × 111.6 × 4.8` | `16.40` | `0.93` | `0.62%` | `241.9` | `100.0%` |
| `trex_micro_m2_05_linkages_and_couplers` | 16 | `184.2 × 70.7 × 2.8` | `7.08` | `0.40` | `0.11%` | `72.0` | `100.0%` |
| `trex_micro_m2_06_feet_45deg` | 4 | `80.2 × 80.2 × 22.9` | `16.94` | `1.03` | `3.26%` | `448.6` | `100.0%` |
| `trex_micro_m2_07_tail_segments` | 7 | `136.4 × 78.8 × 26.2` | `30.99` | `1.83` | `4.42%` | `136.0` | `100.0%` |
| **TOTAL (`8 / 8` Support-Free)** | **49** | **All `≤ 184.2 mm`** | **`206.95 g`** *(+`11.25 g` coupon)* | **`13.14 h`** | **Max `6.63%`** | **Min `72.0`** | **`8/8` ✅** |
