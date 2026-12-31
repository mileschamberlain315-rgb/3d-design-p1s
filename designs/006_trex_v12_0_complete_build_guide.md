# Design #006 Complete Bambu Lab P1S Build & Rigging Guide — T-Rex `v12.0` ("True Horizontal Balance + Direct-Drive")

- **Parent Spec:** [`006_animatronic_trex_dx8.md`](./006_animatronic_trex_dx8.md)
- **Wiring & Star-Ground Electronics Reference:** [`006_trex_v5_wiring_and_build_guide.md`](./006_trex_v5_wiring_and_build_guide.md) *(Star-Ground `UBEC`, `2S LiPo`, `1000–2200 µF` low-ESR buffer caps, Mode A DX8 direct & Mode B ESP32 + PCA9685 + 6-Axis IMU)*
- **CAD Generator:** [`worker_ralph/cad/build_trex_v12_0_true_balance.py`](../worker_ralph/cad/build_trex_v12_0_true_balance.py)
- **Output Plates & Metrics:** [`outputs/trex_v12_0_true_balance/`](../outputs/trex_v12_0_true_balance/) (`15` support-free P1S printable `.3mf` & `.stl` plates + `trex_v12_0_assembled.stl` + `metrics.json` + `trex_v12_0_preview.png`)
- **ESP32 / PCA9685 Direct-Drive + IMU Firmware:** [`worker_ralph/firmware/trex_v12_0_direct_drive_imu.py`](../worker_ralph/firmware/trex_v12_0_direct_drive_imu.py) *(Coaxial Direct-Drive `1:1` HV Brushless `35 kg·cm` hip servos — ZERO external gear reduction! — Dual-Gait `walk` `1.5 Hz` `duty=0.65` `72.0 mm` p2p / `-4.62 mm/f` zero-skate `28.37 mm` lift AND `run` `2.4 Hz` `duty=0.54` `77.0 mm` p2p / `-5.95 mm/f` zero-skate `37.49 mm` lift `±14°` forearm sway + level-forward `+2.08°` Walk / `+2.07°` Run head + horizontal straight-back tail + `BNO085`/`MPU6050` IMU PD stabilizer + Spektrum DX8 `Sw-G` Walk/Run & `Sw-H` safety freeze)*
- **Target Printer & Filaments:** **Bambu Lab P1S** (`256 × 256 × 256 mm` bed, **`0.4 mm` nozzle**, AMS **PLA White** + **PLA Orange** + optional **95A TPU** grip sole pads — **ZERO Support PLA Needed!**)
- **Total Printed Mass / Time:** **`794.40 g`** · **`46.69 h`** *(reloaded STL audit via `product_studio/app/dfm_engine.py`, `0.0 g` drift, `15/15` watertight, `51/51` shells, `0` sealed voids, `0` floating parts, all `≤ 195.04 mm`, **`15 / 15` PLATES @ `100.0%` DFM — ZERO SUPPORT PLATES NEEDED!!**)*
- **Assembled Envelope & Sleek Width:** **`710.1 × 155.0 × 247.1 mm`** (`116,780` tris; width slashed from `184.6 mm` → **`155.0 mm`** by eliminating outboard side gear pods!)
- **Total Loaded Robot Mass:** **`1,114.80 g`** (`794.40 g` polymer + `320.40 g` RC/mechanical hardware; **`20/20` STABLE in BOTH Walk** [`+7.79 mm` bare / `+8.67 mm` RC min, `+24.83 mm` RC mean] **AND Run RC-loaded** [`+0.37 mm` RC min, `+20.30 mm` RC mean])
- **Drivetrain Status:** **`COAXIAL_DIRECT_DRIVE_1TO1`** *(ZERO outboard side gear pods! Internal coaxial couplers `Plate 13` + flush `608ZZ` retainer caps `Plate 14`, both `0.00%` OH)*
- **Print Status:** **`UNTESTED`** *(Zero parts have been physically printed or caliper-verified in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) yet — **DO NOT** claim `SHIP` until a real P1S print & bench walk/run test are logged!)*

> [!CAUTION]
> **Print Status: `UNTESTED` — First-Print `varA/B/C` Coupon Gate Required:**
> All 15 `v12.0` ("True Horizontal Balance + Direct-Drive") plates pass every digital `SPEC v004` gate (`15/15` watertight, **`15 / 15` @ `100.0%` DFM with ZERO support plates**, `0.0000 mm³` negative-cutter & 7-phase assembled collisions in BOTH Walk & Run, **`45/45`** raycast-open bores, `0.000000 mm` triple-parallelogram linkage closure error, `0.0000 g` mass drift, and `20/20` RC-loaded bipedal stability in BOTH Walk [`+8.67 mm` min] & Run [`+0.37 mm` min]), **but no physical P1S print has been completed yet.**
> **Print [`trex_v12_0_00_coupon_varABC.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_00_coupon_varABC.3mf) ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_00_coupon_varABC.stl), `17.26 g`, `1.03 h`) FIRST** to caliper-verify `varA` (tight), `varB` (nominal), and `varC` (loose) fits with your exact `608ZZ` bearings, `M3` fasteners, and `Ø8 mm`/`Ø6 mm` shafts before committing filament to `04_chassis_core` (`212.16 g`).

---

## 1. Complete Support-Free 15-Plate Bambu Lab P1S Slicing Table (`794.40 g` · `46.69 h` · `15 / 15` @ `100.0%` DFM)

### What Changed in `v12.0` ("True Horizontal Balance + Direct-Drive")
- **ZERO Outboard Side Gear Pods (`184.6 mm → 155.0 mm` Sleek Width):** Eliminates external spur gears and bulky side pods completely! `7.4V` HV Brushless `35 kg·cm` hip servos drive the hip coaxially (`1:1` direct-drive) via **internal coaxial servo drive couplers (`Plate 13`, `3.02 g`, `0.00%` OH)** tucked inside `chassis_core` (`|Y| = [19.5, 28.5] mm`) and **flush `608ZZ` hip bearing retainer caps (`Plate 14`, `5.76 g`, `0.00%` OH)** tucked inboard of `hip_crank` (`|Y| = [58.8, 66.0] mm < 75.7 mm`).
- **True Horizontal Predator Balance (Zero Upward-Pointing Head or Squirrel Tail!):**
  - **Level-Forward Sue/Stan Skull (`01_skull_upper`, `4.88%` OH45, `1,640.7 mm²` bed, `50,560` tris):** Locked at **`+2.08°` mean pitch (`0.41°` p2p)** in Walk and **`+2.07°` mean pitch** in Run.
  - **Horizontal Straight-Back Tail (`11_tail_segments`, `+25–30%` thicker caudofemoralis mass, `129.75 g`, `9.13%` OH45):** Extends straight back horizontally (`-16.29 mm` Walk / `-11.98 mm` Run mean drop) as a true predator counterbalance.
  - **Slimmed Torso (`05_torso_clamshells_L_R`, `90.26 g`, `3.47%` OH45) + Thicker Neck & Legs (`03`, `07`, `08`).**
- **Bigger Zero-Skate Dual-Gait Strides & Stability:**
  - **`WALK (1.5 Hz)`:** **`72.0 mm` p2p stride** (`69.23 mm` stance sweep, `[-4.62, -4.61] mm/f` zero-skate), `28.37 mm` peak swing lift, `10/24` double-support, `±7°` arms, **`20/20` STABLE (`+7.79 mm` bare / `+8.67 mm` RC min, `+24.83 mm` RC mean)**.
  - **`RUN (2.4 Hz)`:** **`77.0 mm` p2p stride** (`71.30 mm` stance sweep, `[-5.95, -5.94] mm/f` zero-skate), **`37.49 mm` dynamic lift**, **`±14°` (`28.0°` p2p) forearm sway**, `3.07°` skull yaw p2p, **`20/20` STABLE RC-loaded (`+0.37 mm` RC min, `+20.30 mm` RC mean)**.
- **100% Support-Free Across ALL 15 Plates (`15 / 15` @ `100.0%` DFM — ZERO Support Plates!):** Keep **Supports OFF** in Bambu Studio on every single plate (`00` through `14`).

### Baseline P1S Profile (`0.4 mm` Nozzle — Supports OFF on ALL 15 Plates!)
- **Default Structural / Living-Sculpted Plates:** Bambu PLA Basic **White** (or **PLA+**), `0.20 mm` layer height, `3` walls, `15%` gyroid infill, `220 °C` nozzle / `55 °C` Textured PEI bed, **Supports: DISABLED**.
- **High-Torque Direct-Drive Drivetrain Plates (`04`, `07`, `09`, `13`, `14`):** Upgrade to **`5` walls / `35%` gyroid** (PLA+ or PETG strongly recommended on `13_hip_drive_couplers`, `14_hip_bearing_caps`, and `09_c07arex_linkages_plate` for `35 kg·cm` `1:1` direct-drive torque; `0.16 mm` layers + `100%` infill on `13_hip_drive_couplers`).
- **AMS Accent Color Map:** **PLA White** for living-sculpted torso clamshells, skull, jaw, neck, tail, feet, thighs, and flush bearing caps; **PLA Orange** for `@c07arex` tendon linkages (`09`), internal coaxial couplers (`13`), and optional forearms (`06`); optional **95A TPU** sole grip pads bonded under `10_feet_pair` for high-traction `2.4 Hz` `-5.95 mm/f` sprinting.

| Print Order | Plate File (`.3mf` / `.stl` in `outputs/trex_v12_0_true_balance/`) | Shells | BBox (`mm`) | Mass (`g`) | Time (`h`) | `>45°` OH | DFM | AMS Color & Support-Free P1S Slicing Instructions |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **[`trex_v12_0_00_coupon_varABC.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_00_coupon_varABC.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_00_coupon_varABC.stl)) | `1` | `96.0 × 36.0 × 18.0` | `17.26` | `1.03` | `0.76%` | **`100.0%`** | **GATE 1 (PRINT FIRST) — PLA White · NO supports.** Caliper-test `varA/B/C` bores, `608ZZ` seat, and `M3` hardware before printing any structural plate. |
| **2** | **[`trex_v12_0_13_hip_drive_couplers.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_13_hip_drive_couplers.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_13_hip_drive_couplers.stl)) | `2` | `46.0 × 18.0 × 9.0` | `3.02` | `0.20` | **`0.00%`** | **`100.0%`** | **GATE 1 — PLA Orange (or PETG) · NO supports.** Internal coaxial `1:1` servo drive couplers (`|Y| = [19.5, 28.5] mm`, `Ø6.2 mm` bore, `Ø18.0 mm` OD). `0.16 mm` layers, `5` walls, `100%` infill! |
| **3** | **[`trex_v12_0_14_hip_bearing_caps.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_14_hip_bearing_caps.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_14_hip_bearing_caps.stl)) | `2` | `68.4 × 29.2 × 7.2` | `5.76` | `0.35` | **`0.00%`** | **`100.0%`** | **GATE 1 — PLA White (or PETG) · NO supports.** Flush `608ZZ` hip bearing retainer caps (`|Y| = [58.8, 66.0] mm`, `22.25 × 4.0 mm` seat + `Ø8.2 mm` axle bore + `4× M3` femur PCD). `5` walls, `35%` gyroid. |
| **4** | **[`trex_v12_0_09_c07arex_linkages_plate.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_09_c07arex_linkages_plate.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_09_c07arex_linkages_plate.stl)) | `13` | `185.3 × 141.1 × 5.0` | `23.66` | `1.34` | **`0.00%`** | **`100.0%`** | **GATE 2 — PLA Orange (or PETG) · NO supports.** Patella bellcranks + tendon-tapered `@c07arex` links + **`6×` printed M3 spacer sleeves** (`4× 5.0 mm`, `2× 4.0 mm`). `5` walls, `30%` infill. |
| **5** | **[`trex_v12_0_08_tibia_metatarsus_pair.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_08_tibia_metatarsus_pair.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_08_tibia_metatarsus_pair.stl)) | `4` | `109.6 × 137.6 × 6.4` | `17.86` | `1.02` | **`0.00%`** | **`100.0%`** | **GATE 2 — PLA White · NO supports.** `L + R` thickened gastrocnemius calf tibia (`72.49 mm`) + tapered metatarsus (`40.33 mm`, `4,052.3 mm²` bed). `4` walls, `25%` gyroid. |
| **6** | **[`trex_v12_0_07_thighs_pair.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_07_thighs_pair.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_07_thighs_pair.stl)) | `2` | `126.4 × 88.5 × 15.0` | `42.06` | `2.40` | `3.76%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** Thickened muscular thighs (`6,595.4 mm²` bed) w/ `Ø8.2 mm` axle bore & `4× M3` femur PCD for flush `14_hip_bearing_caps`. `4–5` walls, `25%` gyroid. |
| **7** | **[`trex_v12_0_10_feet_pair.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_10_feet_pair.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_10_feet_pair.stl)) | `4` | `137.9 × 119.3 × 35.0` | `48.79` | `2.85` | `5.04%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** `2× foot_hub` + `2× toe_rack` (`5,941.8 mm²` bed). Bond `95A TPU` grip sole pads for `2.4 Hz` `-5.95 mm/f` Run traction; test `M3` toe hinge (`-18°/+14°`). |
| **8** | **[`trex_v12_0_12_belly_tray.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_12_belly_tray.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_12_belly_tray.stl)) | `1` | `122.0 × 58.0 × 29.2` | `40.58` | `2.37` | `4.56%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** Deepened ventral-keel vented LiPo/UBEC cassette (`3,052.3 mm²` bed). Verify `2S 1500mAh LiPo` fit in `102 × 40 mm` bay. |
| **9** | **[`trex_v12_0_04_chassis_core.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_04_chassis_core.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_04_chassis_core.stl)) | `1` | `170.0 × 84.0 × 88.0` | `212.16` | `12.15` | `9.98%` | **`100.0%`** | **STAGE 3 — PLA White · NO supports!** `45°` gabled internal pocket roofs + coaxial `40×20×40.5 mm` HV Brushless hip bays + front IMU wire bay (`1,728.5 mm²` bed). `4–5` walls, `25%` gyroid. |
| **10** | **[`trex_v12_0_03_neck_pack.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_03_neck_pack.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_03_neck_pack.stl)) | `4` | `56.8 × 143.3 × 78.7` | `65.39` | `3.95` | **`8.62%`** | **`100.0%`** | **STAGE 4 — PLA White · NO supports!!** Thickened horizontal-balance cervical pack (`6.46%` OH60, `220.9 mm²` min bed). Optional `4 mm` outer brim; keep `Ø2.4 mm` tendon & `Ø3.6 mm` Bowden bores clear. |
| **11** | **[`trex_v12_0_01_skull_upper.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_01_skull_upper.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_01_skull_upper.stl)) | `1` | `58.4 × 79.7 × 122.3` | `66.80` | `4.20` | **`4.88%`** | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `5 mm` outer brim)*. Pre-oriented **upright on `1,640.7 mm²` flat occiput pad** (`50,560` tris, sharper Sue/Stan T. rex brow & snout, `3.90%` OH60). |
| **12** | **[`trex_v12_0_02_jaw_lower.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_02_jaw_lower.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_02_jaw_lower.stl)) | `1` | `111.9 × 60.4 × 23.5` | `26.78` | `1.58` | `8.55%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports.** Flat ventral mandible (`2,532.5 mm²` bed, `23,746` tris) with rear 4-bar Bowden crank lug (`Ø2.2 mm` bore). |
| **13** | **[`trex_v12_0_05_torso_clamshells_L_R.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_05_torso_clamshells_L_R.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_05_torso_clamshells_L_R.stl)) | `2` | `176.5 × 52.0 × 131.0` | `90.26` | `5.54` | **`3.47%`** | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `5 mm` brim, `272.3 mm²` min bed)*. Slimmed athletic torso clamshells (`|Y| ~ 53 mm`, `1.74%` OH60!). |
| **14** | **[`trex_v12_0_11_tail_segments.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_11_tail_segments.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_11_tail_segments.stl)) | `11` | `195.0 × 154.8 × 49.8` | `129.75` | `7.42` | `9.13%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `4 mm` brim on tip segments, `184.2 mm²` min bed)*. `11` `+25–30%` thicker horizontal caudofemoralis vertebrae w/ `Ø2.4 mm` tendon channels. |
| **15** | **[`trex_v12_0_06_forearms_pair.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_06_forearms_pair.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_06_forearms_pair.stl)) | `2` | `90.8 × 28.4 × 13.5` | `4.27` | `0.29` | `5.28%` | **`100.0%`** | **STAGE 4 — PLA White or Orange · NO supports.** `L + R` `±7°` Walk / `±14°` Run pendulum-sway forearms (`258.6 mm²`/arm). |
| **TOTAL** | **`15` Support-Free Plates** | **`51`** | **All `≤ 195.04 mm`** | **`794.40 g`** | **`46.69 h`** | — | **`15 / 15` @ `100.0%`** | **ZERO Support PLA! Est. Filament:** `~764 g` PLA White + `~31 g` PLA Orange (`~$16–$19 USD`) |

> [!TIP]
> **Zero-Support Achievement (`15 / 15` @ `100.0%` DFM):** Every single plate prints with **Supports OFF** on a stock Bambu Lab P1S Textured PEI plate (`36.23 g` lighter and `2.19 h` faster than `v11.1`, with zero side gear pods!). Use only an optional `4–5 mm` outer brim on tall/slender prints (`01_skull_upper`, `03_neck_pack`, `05_torso_clamshells_L_R`, and `11_tail_segments` tips).

---

## 2. First-Print `varA / varB / varC` Coupon Protocol (`trex_v12_0_00_coupon_varABC.3mf`)

Before slicing Plates `01–14`, print **[`trex_v12_0_00_coupon_varABC.3mf`](../outputs/trex_v12_0_true_balance/3mf_plates/trex_v12_0_00_coupon_varABC.3mf)** ([`.stl`](../outputs/trex_v12_0_true_balance/trex_v12_0_00_coupon_varABC.stl), `17.26 g`, `1.03 h`, `0.20 mm` layer height, `3` walls, **Supports OFF**) and verify with digital calipers:
1. **`608ZZ` Bearing Press-Fit Seat (`Ø22.25 mm` nominal):** Bearing must press in firmly by thumb pressure with zero radial slop and no outer-race cracking (validates `14_hip_bearing_caps` and `04_chassis_core` bearing seats).
2. **`Ø8.2 mm` Hip Axle & `Ø6.2 mm` Coupler Bore Clearances:** `Ø8.0 mm` steel hip shaft and `Ø6.0 mm` servo drive shafts must seat cleanly with zero bind.
3. **`M3` Linkage & Fastener Bores (`varA` tight / `varB` nominal `Ø3.4–3.5 mm` / `varC` loose):** Select which clearance matches your filament's real XY shrinkage; if `varB` binds on an `M3` bolt, apply **`+0.05 mm` XY Hole Compensation** in Bambu Studio before printing Plates `04`, `07`, `08`, `09`, `13`, and `14`.
4. **Log Results:** Record filament brand, nozzle temp, and caliper readings in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md).

---

## 3. Complete Direct-Drive HV Brushless, IMU & TPU Pads BOM (`320.4 g` Payload)

Because `v12.0` eliminates external side spur gears completely (`1:1` coaxial direct-drive), **`7.4V` HV Brushless `35 kg·cm` hip servos** are the primary recommended actuator tier for full `72 mm` Walk and `77 mm` `2.4 Hz` Run torque. Standard `DS3218MG` (`20 kg·cm`) fits the exact same `40.0 × 20.0 × 40.5 mm` bay for budget bench-walk testing (`≤ 1.5 Hz` software-capped).

### A. Actuators, IMU, Power Bus & Traction Pads
| Subsystem | **Primary Direct-Drive `1:1` Spec (`2.4 Hz` Run + `1.5 Hz` Walk)** | **Budget Bench-Walk Option (`≤ 1.5 Hz` Walk Only)** | Mounting Location |
| :--- | :--- | :--- | :--- |
| **2× Coaxial Direct-Drive Hip Servos (`CH0`, `CH1`)** | **`AGFRC B53BHM`** or **`JX BLS-HV7032MG`** — `7.4V` HV Brushless, **`35 kg·cm @ 0.08 s/60°`**, `25T` metal spline (`40×20×40.5 mm`) | **`DS3218MG`** — `6.0V` Digital, **`20 kg·cm @ 0.14 s/60°`**, `25T` metal spline (`40×20×40.5 mm` drop-in, Walk only) | Internal coaxial `chassis_core` servo bays (`13_hip_drive_couplers` at `|Y| = [19.5, 28.5] mm`) |
| **6-Axis IMU (`I²C`)** | **`BNO085`** (`0x4A`, onboard quaternion fusion, strongly recommended for `2.4 Hz` Run) or **`MPU6050`** (`0x68`, complementary filter in firmware) | Optional (recommended for active pitch/roll trim) | Front wire bay of `chassis_core` (flat horizontal mount, `+X` forward, foam tape) |
| **Foot Traction Pads** | **`95A TPU` Grip Sole Pads** (`1.5–2.0 mm` bonded to `10_feet_pair` plantar sole) — essential for `-5.95 mm/f` `77 mm` Run zero-skate grip! | Recommended on smooth hardwood/tile | Underside of `10_feet_pair` (`foot_hub` & `toe_rack`) |
| **Power Bus (`UBEC` + LiPo)** | **`2S 1500mAh LiPo`** (`7.4V`, `≥25C`) → **`7.4V` Direct HV Bus** (or **`7.4V 10A+ HV UBEC`**) for hips + **`6V` rail** for `MG90S`/`MG996R`, `10A` fuse + `1000–2200 µF` low-ESR cap | **`2S 1500mAh LiPo`** (`7.4V`, `≥25C`) → **`6V 8A–10A UBEC`** (`10A` fuse + `1000–2200 µF` low-ESR cap, Star-Ground!) | Removable vented `12_belly_tray` (`102 × 40 × 16.5 mm` pocket) |
| **Neck, Jaw & Radio (`CH2–CH4`)** | `1× MG996R` (or HV `15 kg`) Neck Yaw (`CH2`), `2× MG90S` Jaw Bowden (`CH3`) & Neck Pitch (`CH4`), **`Lemon Rx` (`LM0080`) + `Spektrum DX8`**, **`ESP32` + `PCA9685`** | Same (`1× MG996R`, `2× MG90S`, `Lemon Rx` + `Spektrum DX8`, `ESP32` + `PCA9685`) | Dorsal `chassis_core` bay (`X=+44`), chest bay (`X=+59.5`), upper torso bay |

### B. Direct-Drive Bearings, Shafts, Tendons & Fasteners
| Qty | Mechanical Hardware | Exact `v12.0` Spec & Usage |
| :---: | :--- | :--- |
| **4** | **`608ZZ` Bearings** (`8 × 22 × 7 mm`) | `2×` inboard in `chassis_core` (`X = -12.0, Z = -6.0`), `2×` flush outboard in **`14_hip_bearing_caps`** (`Ø22.25 × 4.0 mm` seat, `|Y| = [58.8, 66.0] mm`) |
| **1** | **`Ø8.0 × 140 mm` Precision Steel Hip Axle** | Spans `chassis_core` → `thigh_l/r` → flush `14_hip_bearing_caps` (`Ø8.2 mm` clearance bores) + **`2× M8` shaft collars / E-clips** (tucked cleanly inside `155.0 mm` width!) |
| **2** | **`25T` Metal Servo Horns / Coaxial Drive Hubs** | Couples `7.4V` HV Brushless hip servo `25T` splines directly into **`13_hip_drive_couplers`** (`|Y| = [19.5, 28.5] mm`, `Ø6.2 mm` bore, `Ø18.0 mm` OD) |
| **6** | **Printed `M3` Spacer Sleeves (on Plate `09`)** | **`4× 5.0 mm` + `2× 4.0 mm`** (`Ø6.2 mm` OD / `Ø3.4 mm` ID) breakaway sprue on `trex_v12_0_09_c07arex_linkages_plate` — bridges single-shear Y-gaps at **`K_lug` (`5.1 mm`), `Heel A` (`5.1 mm`), and `F_rear` (`4.1 mm`)** |
| **8** | **`M3 × 16–20 mm` SHCS + `M3` Nyloc Nuts** | Bolts flush **`14_hip_bearing_caps`** to `thigh_l/r` (`4×` per side on `Ø14.0 mm` femur PCD) |
| **20+** | **`M3 × 12–25 mm` SHCS + `M3` Nyloc Nuts** | `@c07arex` triple-parallelogram leg pivots, grounded `hip_crank` anchor to `link_boss (-28, +14)`, neck/tail spine hinges, toe hinges (`M3 × 25 mm`), clamshells, and `4× M3 × 8 mm` belly-tray bolts |
| **8** | **`M3 × 10 mm` SHCS + `M2 × 8 mm` Screws** | Hip & neck servo mounting ears (`M3`), `MG90S` chest ears (`M2`) |
| **1** | **Braided Tendon Line + Bowden Kit + Micro-Bands** | `Ø0.8–1.2 mm` braided Dyneema / Dacron tendon cord (`~2 m`, routed inside `Ø2.4 mm` internal neck & tail channels) + `Ø3.0–3.2 mm` OD PTFE jaw Bowden tube (`Ø0.8–1.0 mm` steel inner wire) + `4×` `1.5–2.0 mm` silicone orthodontic bands for dorsal toe return |

*(Hardware mass subtotal verified in `outputs/trex_v12_0_true_balance/metrics.json`: `320.4 g` → Total loaded mass **`1,114.80 g`**.)*

---

## 4. Key Mechanical Assembly Steps (`v12.0` Direct-Drive Specifics)

1. **Coaxial `1:1` Direct-Drive Hip Couplers & Flush `608ZZ` Retainer Caps (`Plates 04, 07, 13, 14`):**
   - Center both `7.4V` HV Brushless (`35 kg·cm`) hip servos to **`1500 µs`** *before* installation, then drop them into `chassis_core`'s internal servo bays.
   - Mate the **`13_hip_drive_couplers`** (`|Y| = [19.5, 28.5] mm`, `0.00%` OH, `100%` infill) coaxially inside the chassis bays onto the `25T` metal servo splines/hubs.
   - Press `608ZZ` bearings into `chassis_core` and into the flush **`14_hip_bearing_caps`** (`Ø22.25 × 4.0 mm` seat, `|Y| = [58.8, 66.0] mm`), slide the `Ø8.0 × 140 mm` hip axle through `chassis_core` → `thigh_l/r` → `14_hip_bearing_caps`, bolt the caps to `thigh_l/r` via the `4× M3` femur PCD, and lock with `M8` collars. Verify total width stays sleek (`≤ 155.0 mm`, **zero side gear pods**!).
2. **`@c07arex` Patella Linkages, `6×` Printed `M3` Spacer Sleeves & `95A TPU` Sole Pads (`Plates 07, 08, 09, 10`):**
   - Snap the **`6×` printed `M3` spacer sleeves** (`4× 5.0 mm`, `2× 4.0 mm`) off Plate `09` and insert them at **`K_lug` (`5.0 mm`), `Heel A` (`5.0 mm`), and `F_rear` (`4.0 mm`)**.
   - Ground the stationary `hip_crank_l/r` anti-rotation tab directly to `chassis_core`'s `link_boss` (`X = -28.0 mm, Z = +14.0 mm`) with an `M3` bolt.
   - Rig `10_feet_pair` with `M3 × 25 mm` toe-hinge bolts (backed off `1/4` turn), dorsal silicone micro-bands, and bond `1.5–2.0 mm` **`95A TPU` grip sole pads** to the plantar pads before running `72 mm` Walk or `77 mm` Run trials.
3. **6-Axis IMU (`BNO085`/`MPU6050`), `Ø2.4 mm` Pleo Tendons & Slimmed Horizontal Torso (`Plates 01, 02, 03, 05, 11`):**
   - Mount the `BNO085` (`0x4A`) or `MPU6050` (`0x68`) flat on foam vibration-isolation tape inside `chassis_core`'s front wire bay (`+X` forward, `+Z` up) wired to the ESP32 `I²C` bus (`SDA/SCL`, shared with `PCA9685` at `0x40`).
   - Thread `Ø0.8–1.2 mm` braided Dyneema/Dacron tendons through the `45/45` raycast-OPEN internal channels in `03_neck_pack` and the `+25–30%` thicker horizontal `11_tail_segments`, and route the PTFE jaw Bowden tube through the `Ø3.6 mm` dorsal neck bore to `jaw_lower`'s rear 4-bar crank lug.
   - Bolt the slimmed **`05_torso_clamshells_L_R`** (`|Y| ~ 53 mm`, `3.47%` OH45) over `chassis_core` after completing wiring and bench centering.

---

## 5. Direct-Drive Firmware Verification, `Sw-G`/`Sw-H` Spektrum Mixing & Pre-Sprint Checklist

1. **Verify Direct-Drive Firmware on Desktop First:**
   ```bash
   product_studio/.venv/bin/python worker_ralph/firmware/trex_v12_0_direct_drive_imu.py
   ```
   Verifies `1:1` direct-drive hip servo mapping (zero gear reduction), BOTH the 24-frame **`WALK` (`1.5 Hz`, `72.0 mm` p2p / `-4.62 mm/f` zero-skate, `28.37 mm` lift, `+2.08°` level skull)** AND 24-frame **`RUN` (`2.4 Hz`, `77.0 mm` p2p / `-5.95 mm/f` zero-skate, `37.49 mm` lift, `±14°` forearm sway, `+2.07°` level skull)** tables (`500–2500 µs`, zero NaNs), `IMUStabilizer` PD pitch/roll response, `hv_brushless` ↔ `ds3218mg_budget` toggle, and Spektrum `Sw-G` / `Sw-H` switches!
2. **Deploy to ESP32 + PCA9685 + IMU (MicroPython):**
   - Copy [`worker_ralph/firmware/trex_v12_0_direct_drive_imu.py`](../worker_ralph/firmware/trex_v12_0_direct_drive_imu.py) to the ESP32 filesystem.
   - Initialize `TrexV120DirectDriveGait(mode="walk", servo_profile="hv_brushless")` (or `"ds3218mg_budget"` for `≤ 1.5 Hz` bench walk testing).
   - **Star-Ground Power Rule:** Power the `35 kg·cm` HV Brushless hip servos from the dedicated `7.4V` HV bus (`10A` fuse + `1000–2200 µF` low-ESR cap), sharing ONLY GND with the ESP32, `BNO085`/`MPU6050`, and Lemon Rx.
3. **Spektrum DX8 / Lemon Rx Control Map:**
   - **Throttle (`CH1`):** Forward/reverse speed & stride scaling (`0.45–1.50 Hz` in Walk; `1.60–2.40 Hz` in Run).
   - **Steering (`CH2`):** Differential L/R stride turn + neck/tail tendon yaw bias.
   - **Jaw (`CH5`):** Smooth blend from dual-harmonic organic breathing to `38°` full roar.
   - **Safety Freeze (`Sw-H` / `CH6`):** Instant pose-freeze interlock (`> 1700 µs` PPM / `> 1300` SBUS → neutral stance, zeros roll, gaze yaw, and IMU trims).
   - **Walk / Run Mode Switch (`Sw-G` / `CH7`):** Toggle `≤ 1650 µs` = **`WALK` (`1.5 Hz`, `72 mm` stride)** ↔ `> 1650 µs` = **`RUN` (`2.4 Hz`, `77 mm` Predator Sprint-Trot)**.
4. **Pre-Walk & Pre-Run Bench Checklist:**
   - Center all servos to **`1500 µs`** *before* fastening `13_hip_drive_couplers`, horns, or braided tendon lines.
   - Perform a **30-second suspended hanging test** in **`WALK` (`Sw-G` low)** first, then flip **`Sw-G` high (`RUN`)** while suspended to verify `1:1` direct-drive stroke clearance, IMU pitch/roll trim direction, and instant **`Sw-H`** freeze.
   - Log physical print mass, `varA/B/C` coupon calipers, and first ground walk/run video in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) before promoting status from **`UNTESTED`**.
