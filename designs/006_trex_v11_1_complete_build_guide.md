# Design #006 Complete Bambu Lab P1S Build & Rigging Guide — T-Rex `v11.1` ("Thick Apex Final")

- **Parent Spec:** [`006_animatronic_trex_dx8.md`](./006_animatronic_trex_dx8.md)
- **Wiring & Star-Ground Electronics Reference:** [`006_trex_v5_wiring_and_build_guide.md`](./006_trex_v5_wiring_and_build_guide.md) *(Star-Ground `UBEC`, `2S LiPo`, `1000–2200 µF` low-ESR buffer caps, Mode A DX8 direct & Mode B ESP32 + PCA9685 + 6-Axis IMU)*
- **CAD Generator:** [`worker_ralph/cad/build_trex_v11_1_thick_final.py`](../worker_ralph/cad/build_trex_v11_1_thick_final.py)
- **Output Plates & Metrics:** [`outputs/trex_v11_1_thick_final/`](../outputs/trex_v11_1_thick_final/) (`15` support-free P1S printable `.3mf` & `.stl` plates + `trex_v11_1_assembled.stl` + `metrics.json` + `trex_v11_1_preview.png`)
- **ESP32 / PCA9685 Dual-Gait + IMU Firmware:** [`worker_ralph/firmware/trex_v11_1_thick_walk_run_imu.py`](../worker_ralph/firmware/trex_v11_1_thick_walk_run_imu.py) *(Dual-Gait `walk` `1.5 Hz` `duty=0.65` `roll=9.0°` `59.5 mm` p2p / `-3.81 mm/f` zero-skate AND `run` `2.4 Hz` `duty=0.54` `roll=11.5°` `-10°` forward predator lunge `63.5 mm` p2p / `-4.90 mm/f` zero-skate `35.56 mm` lift `±12°` forearm sway tight `2.80°` predator gaze lock + `IMUStabilizer` `MPU6050`/`BNO085` PD pitch/roll stabilization + `7.4V` HV Brushless / `DS3218MG` budget profile toggle + Spektrum DX8 / Lemon Rx `SBUS/PPM` mixer with `Sw-G` Walk/Run & `Sw-H` safety freeze)*
- **Target Printer & Filaments:** **Bambu Lab P1S** (`256 × 256 × 256 mm` bed, **`0.4 mm` nozzle**, AMS **PLA White** + **PLA Orange** + optional **95A TPU** grip sole pads — **ZERO Support PLA Needed!**)
- **Total Printed Mass / Time:** **`830.63 g`** · **`48.88 h`** *(reloaded STL audit via `product_studio/app/dfm_engine.py`, `0.0 g` drift, `15/15` watertight, `53/53` shells, `0` sealed voids, `0` floating parts, all `≤ 198.04 mm`, **`15 / 15` PLATES @ `100.0%` DFM — ZERO SUPPORT PLATES NEEDED!!**)*
- **Total Loaded Robot Mass:** **`1,151.03 g`** (`830.63 g` polymer + `320.40 g` RC/mechanical hardware; **`20/20` STABLE in BOTH Walk** [`+7.91 mm` bare / `+9.31 mm` RC min, `+26.09 mm` RC mean] **AND Run** [`+4.32 mm` bare / `+5.29 mm` RC min, `+20.48 mm` RC mean])
- **Drivetrain Status:** **`BENCH_READY_WITH_STEEL_SHAFTS`**
- **Print Status:** **`UNTESTED`** *(Zero parts have been physically printed or caliper-verified in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) yet — **DO NOT** claim `SHIP` until a real P1S print & bench walk/run test are logged!)*

> [!CAUTION]
> **Print Status: `UNTESTED` — First-Print `varA/B/C` Coupon Gate Required:**
> All 15 `v11.1` ("Thick Apex Final") plates pass every digital `SPEC v004` gate (`15/15` watertight, **`15 / 15` @ `100.0%` DFM with ZERO support plates**, `0.0000 mm³` negative-cutter & 7-phase assembled collisions in BOTH Walk & Run, **`47/47`** raycast-open bores including internal `Ø2.4 mm` Pleo tendon channels, `0.000000 mm` triple-parallelogram linkage closure error, and `20/20` RC-loaded bipedal stability in BOTH Walk [`+9.31 mm` min] & Run [`+5.29 mm` min]), **but no physical P1S print has been completed yet.**
> **Print [`trex_v11_1_00_coupon_varABC.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_00_coupon_varABC.3mf) ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_00_coupon_varABC.stl), `17.26 g`, `1.03 h`) FIRST** to caliper-verify `varA` (tight), `varB` (nominal), and `varC` (loose) fits with your exact `608ZZ` bearings, `M3` fasteners, and `Ø8 mm`/`Ø6 mm` shafts before committing filament to `04_chassis_core` (`212.16 g`).

---

## 1. Complete Support-Free 15-Plate Bambu Lab P1S Slicing Table (`830.63 g` · `48.88 h` · `15 / 15` @ `100.0%` DFM)

### What Changed in `v11.1` ("Thick Apex Final")
- **Sculpted Organic T. rex Skull (`01_skull_upper`, `4.85%` OH45 / `1,700.4 mm²` bed / `51,360` tris):** Organic cranial arch & horned lacrimal/postorbital brows (eliminating the `Z=42` flat buzz-cut), continuous organic SDF nuchal crest enclosing the rear neck-hinge tabs (zero exposed rectangular occiput slabs), and sharpened angular jugal cheek ridge while cutting `>45°` overhang from `6.86%` → **`4.85%`** and increasing bed contact `2.5×` to **`1,700.4 mm²`**!
- **Thick Organic Living Body & Sleek Angled-In Hip Shrouds (`Plates 05, 07, 10, 12, 14`):** Fuller, muscular `v11.1` torso clamshells (`112.38 g`, `6.13%` OH45), thicker femur/tibia/feet (`38.86 g` / `16.64 g` / `48.79 g`), deeper belly tray (`40.58 g`), and sleek angled-in (`18–20°`) low-profile iliac muscle haunch shrouds (`46.00 g`, **`0.00%` OH45**, `6,182.8 mm²` bed).
- **Boosted Longer Natural Dual-Gait Strides & Stability:**
  - **`WALK (1.5 Hz)`:** `59.5 mm` p2p stride (`57.21 mm` stance sweep, `[-3.82, -3.81] mm/f` zero-skate), `roll = 9.0°`, `26.45 mm` swing lift, `10/24` double-support, **`20/20` STABLE (`+7.91 mm` bare / `+9.31 mm` RC min margin!)**.
  - **`RUN (2.4 Hz)`:** `63.5 mm` p2p stride (`58.80 mm` stance sweep, `[-4.90, -4.90] mm/f` zero-skate), `roll = 11.5°`, **`35.56 mm` dynamic lift**, **`±12°` (`24.0°` p2p) forearm counter-sway**, `2.80°` predator gaze lock, **`20/20` STABLE (`+4.32 mm` bare / `+5.29 mm` RC min margin!)**.
- **100% Support-Free Across ALL 15 Plates (`15 / 15` @ `100.0%` DFM — ZERO Support Plates!):** Keep **Supports OFF** in Bambu Studio on every single plate (`00` through `14`).

### Baseline P1S Profile (`0.4 mm` Nozzle — Supports OFF on ALL 15 Plates!)
- **Default Structural / Living-Sculpted Plates:** Bambu PLA Basic **White** (or **PLA+**), `0.20 mm` layer height, `3` walls, `15%` gyroid infill, `220 °C` nozzle / `55 °C` Textured PEI bed, **Supports: DISABLED**.
- **High-Torque Drivetrain Plates (`04`, `07`, `09`, `13`, `14`):** Upgrade to **`5` walls / `30–35%` gyroid** (PLA+ or PETG strongly recommended on `09_c07arex_linkages_plate`, `13_hip_gears`, and `14_pelvic_haunch_shrouds` for `2.4 Hz` Run torque; `0.16 mm` layers + Arachne wall generator on `13_hip_gears`).
- **AMS Accent Color Map:** **PLA White** for living-sculpted torso clamshells, skull, jaw, neck, tail, feet, thighs, and pelvic haunch shrouds; **PLA Orange** for `@c07arex` tendon linkages (`09`), `m=1.35` 2:1 spur gears (`13`), and optional forearms (`06`); optional **95A TPU** sole grip pads bonded under `10_feet_pair` for high-traction `2.4 Hz` sprinting.

| Print Order | Plate File (`.3mf` / `.stl` in `outputs/trex_v11_1_thick_final/`) | Shells | BBox (`mm`) | Mass (`g`) | Time (`h`) | `>45°` OH | DFM | AMS Color & Support-Free P1S Slicing Instructions |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **[`trex_v11_1_00_coupon_varABC.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_00_coupon_varABC.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_00_coupon_varABC.stl)) | `1` | `96.0 × 36.0 × 18.0` | `17.26` | `1.03` | `0.76%` | **`100.0%`** | **GATE 1 (PRINT FIRST) — PLA White · NO supports.** Caliper-test `varA/B/C` bores, `608ZZ` seat, and `M3` hardware before printing any structural plate. |
| **2** | **[`trex_v11_1_13_hip_gears.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_13_hip_gears.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_13_hip_gears.stl)) | `4` | `78.6 × 63.3 × 10.5` | `12.82` | `0.76` | **`0.00%`** | **`100.0%`** | **GATE 1 — PLA Orange (or PETG) · NO supports.** `m=1.35`, `b=7.5 mm`, `x=±0.25`, `2× 12T` pinions + `2× 24T` bull gears. `0.16 mm` layers, `5` walls, `100%` teeth infill, Arachne. |
| **3** | **[`trex_v11_1_14_pelvic_haunch_shrouds.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_14_pelvic_haunch_shrouds.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_14_pelvic_haunch_shrouds.stl)) | `2` | `192.0 × 49.6 × 56.6` | `46.00` | `2.78` | **`0.00%`** | **`100.0%`** | **GATE 1 — PLA White (or PETG) · NO supports.** `L + R` sleek angled-in (`18–20°`) Pelvic Haunch Shrouds (`6,182.8 mm²` bed). `5` walls, `35%` gyroid. Dry-fit `608ZZ` & exact `24.3 mm` gear CD! |
| **4** | **[`trex_v11_1_09_c07arex_linkages_plate.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_09_c07arex_linkages_plate.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_09_c07arex_linkages_plate.stl)) | `13` | `185.3 × 141.1 × 5.0` | `23.66` | `1.34` | **`0.00%`** | **`100.0%`** | **GATE 2 — PLA Orange (or PETG) · NO supports.** Patella bellcranks + tendon-tapered `@c07arex` links + **`6×` printed M3 spacer sleeves** (`4× 5.0 mm`, `2× 4.0 mm`). `5` walls, `30%` infill. |
| **5** | **[`trex_v11_1_08_tibia_metatarsus_pair.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_08_tibia_metatarsus_pair.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_08_tibia_metatarsus_pair.stl)) | `4` | `109.6 × 137.2 × 6.4` | `16.64` | `0.95` | **`0.00%`** | **`100.0%`** | **GATE 2 — PLA White · NO supports.** `L + R` thick gastrocnemius calf tibia (`72.49 mm`) + tapered metatarsus (`40.33 mm`, `3,690.3 mm²` bed). `4` walls, `25%` gyroid. |
| **6** | **[`trex_v11_1_07_thighs_pair.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_07_thighs_pair.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_07_thighs_pair.stl)) | `2` | `123.8 × 88.0 × 15.0` | `38.86` | `2.22` | `3.57%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** Thick sculpted thighs (`6,001.7 mm²` bed) w/ `Ø8.2 mm` axle bore & `4× M3` `Ø14.0 mm` bull-gear PCD. `4–5` walls, `25%` gyroid. |
| **7** | **[`trex_v11_1_10_feet_pair.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_10_feet_pair.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_10_feet_pair.stl)) | `4` | `137.9 × 119.3 × 35.0` | `48.79` | `2.85` | `5.04%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** `2× foot_hub` + `2× toe_rack` (`5,941.8 mm²` bed). Add `95A TPU` sole grip pads for `2.4 Hz` `-4.90 mm/f` Run traction; test `M3` toe hinge (`-18°/+14°`). |
| **8** | **[`trex_v11_1_12_belly_tray.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_12_belly_tray.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_12_belly_tray.stl)) | `1` | `122.0 × 58.0 × 29.2` | `40.58` | `2.37` | `4.56%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** Deepened ventral-keel vented LiPo/UBEC cassette (`3,052.3 mm²` bed). Verify `2S 1500mAh LiPo` fit in `102 × 40 mm` bay. |
| **9** | **[`trex_v11_1_04_chassis_core.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_04_chassis_core.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_04_chassis_core.stl)) | `1` | `170.0 × 84.0 × 88.0` | `212.16` | `12.15` | `9.98%` | **`100.0%`** | **STAGE 3 — PLA White · NO supports!** `45°` gabled internal pocket roofs + `40×20×40.5 mm` drop-in HV/DS3218MG bays + front IMU wire bay (`1,728.5 mm²` bed). `4–5` walls, `25%` gyroid. |
| **10** | **[`trex_v11_1_03_neck_pack.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_03_neck_pack.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_03_neck_pack.stl)) | `4` | `56.8 × 129.7 × 71.7` | `57.41` | `3.48` | **`8.98%`** | **`100.0%`** | **STAGE 4 — PLA White · NO supports!!** Upright gothic-arch/teardrop shingled cervical pack (`6.54%` OH60, `213.9 mm²` min bed). Optional `4 mm` outer brim; keep `Ø2.4 mm` tendon & `Ø3.6 mm` Bowden bores clear. |
| **11** | **[`trex_v11_1_01_skull_upper.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_01_skull_upper.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_01_skull_upper.stl)) | `1` | `59.1 × 81.5 × 128.6` | `72.01` | `4.52` | **`4.85%`** | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `5 mm` outer brim)*. Pre-oriented **upright on `1,700.4 mm²` flat occiput pad** (`51,360` tris, organic cranial arch & horned brows, SDF nuchal crest, angular jugal cheek). |
| **12** | **[`trex_v11_1_02_jaw_lower.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_02_jaw_lower.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_02_jaw_lower.stl)) | `1` | `107.6 × 63.0 × 24.1` | `28.04` | `1.66` | `9.29%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports.** Flat ventral mandible (`2,518.1 mm²` bed, `23,708` tris) with rear 4-bar Bowden crank lug (`Ø2.2 mm` bore). |
| **13** | **[`trex_v11_1_05_torso_clamshells_L_R.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_05_torso_clamshells_L_R.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_05_torso_clamshells_L_R.stl)) | `2` | `184.5 × 62.2 × 131.0` | `112.38` | `6.77` | **`6.13%`** | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `5 mm` brim, `352.4 mm²` min bed)*. Thick arched organic living-flesh torso clamshells (`2.21%` OH60) closing the lower-flank window! |
| **14** | **[`trex_v11_1_11_tail_segments.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_11_tail_segments.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_11_tail_segments.stl)) | `11` | `198.0 × 137.5 × 39.9` | `99.75` | `5.71` | `10.09%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `4 mm` brim on tip segments, `180.8 mm²` min bed)*. `11` caudofemoralis-sculpted vertebrae w/ `Ø2.4 mm` dorsal/ventral tendon channels. |
| **15** | **[`trex_v11_1_06_forearms_pair.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_06_forearms_pair.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_06_forearms_pair.stl)) | `2` | `90.8 × 28.4 × 13.5` | `4.27` | `0.29` | `5.28%` | **`100.0%`** | **STAGE 4 — PLA White or Orange · NO supports.** `L + R` `±7°` Walk / `±12°` Run pendulum-sway forearms (`258.6 mm²`/arm). |
| **TOTAL** | **`15` Support-Free Plates** | **`53`** | **All `≤ 198.04 mm`** | **`830.63 g`** | **`48.88 h`** | — | **`15 / 15` @ `100.0%`** | **ZERO Support PLA! Est. Filament:** `~790 g` PLA White + `~41 g` PLA Orange (`~$17–$20 USD`) |

> [!TIP]
> **Zero-Support Achievement (`15 / 15` @ `100.0%` DFM):** Every single plate prints with **Supports OFF** on a stock Bambu Lab P1S Textured PEI plate. Use only an optional `4–5 mm` outer brim on tall/slender prints (`01_skull_upper`, `03_neck_pack`, `05_torso_clamshells_L_R`, and `11_tail_segments` tips) for rock-solid bed adhesion.

---

## 2. First-Print `varA / varB / varC` Coupon Protocol (`trex_v11_1_00_coupon_varABC.3mf`)

Before slicing Plates `01–14`, print **[`trex_v11_1_00_coupon_varABC.3mf`](../outputs/trex_v11_1_thick_final/3mf_plates/trex_v11_1_00_coupon_varABC.3mf)** ([`.stl`](../outputs/trex_v11_1_thick_final/trex_v11_1_00_coupon_varABC.stl), `17.26 g`, `1.03 h`, `0.20 mm` layer height, `3` walls, **Supports OFF**) and verify with digital calipers:
1. **`608ZZ` Bearing Press-Fit Seat (`Ø22.25 mm` nominal):** Bearing must press in firmly by thumb pressure with zero radial slop and no outer-race cracking.
2. **`Ø8.2 mm` Hip Axle & `Ø6.2 mm` Pinion Clearances:** `Ø8.0 mm` and `Ø6.0 mm` steel shafts must spin freely with zero bind.
3. **`M3` Linkage & Fastener Bores (`varA` tight / `varB` nominal `Ø3.4–3.5 mm` / `varC` loose):** Select which clearance matches your filament's real XY shrinkage; if `varB` binds on an `M3` bolt, apply **`+0.05 mm` XY Hole Compensation** in Bambu Studio before printing Plates `04`, `07`, `08`, `09`, `13`, and `14`.
4. **Log Results:** Record filament brand, nozzle temp, and caliper readings in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md).

---

## 3. Complete Dual-Tier Actuator & Mechanical Hardware BOM (`320.4 g` Payload)

Both actuator tiers share the **exact same `40.0 × 20.0 × 40.5 mm` drop-in hip servo bay** in `04_chassis_core` (`X = -46.3 mm, Y = ±19.7 mm, Z = -6.0 mm`, `25T` metal spline at `10.0 mm` offset) and the **exact same `m=1.35`, `b=7.5 mm`, `x=±0.25` 2:1 spur gearbox**. Switch tiers in firmware with a single toggle (`servo_profile="hv_brushless"` vs `"ds3218mg_budget"`).

### A. Dual-Tier Actuator & Electronics Comparison
| Subsystem | **Performance Sprint Tier (`2.4 Hz` Run + `1.5 Hz` Walk)** | **Budget Walk Tier (`1.5 Hz` Walk Drop-In)** | Mounting Location |
| :--- | :--- | :--- | :--- |
| **2× Hip Drive Servos (`CH0`, `CH1`)** | **`AGFRC B53BHM`** or **`JX BLS-HV7032MG`** — `7.4V` HV Brushless, **`30–35 kg·cm @ 0.08 s/60°`**, `25T` metal spline (`40×20×40.5 mm`) | **`DS3218MG`** — `6.0V` Digital, **`20 kg·cm @ 0.14 s/60°`**, `25T` metal spline (`40×20×40.5 mm` exact drop-in!) | Rear-stacked `chassis_core` pockets (`X = -46.3 mm, Y = ±19.7 mm, Z = -6.0 mm`) |
| **6-Axis IMU (`I²C`)** | **`BNO085`** (`0x4A`, onboard quaternion fusion, recommended) or **`MPU6050`** (`0x68`, complementary filter in firmware) | Optional (recommended if upgrading to `Run` later) | Front wire bay of `chassis_core` (flat horizontal mount, `+X` forward) |
| **Foot Traction Pads** | **`95A TPU` Grip Sole Pads** (`1.5–2.0 mm` bonded to `10_feet_pair` sole) — prevents skate at `2.4 Hz` `-4.90 mm/f` sprint! | Optional (bare PLA works on carpet; TPU recommended on hardwood/tile) | Underside of `10_feet_pair` (`foot_hub` & `toe_rack`) |
| **Power Bus (`UBEC` + LiPo)** | **`2S 1500mAh LiPo`** (`7.4V`, `≥25C`) -> **`7.4V` Direct HV Bus** (or **`7.4V 10A+ HV UBEC`**) for hips + **`6V` rail** for `MG90S`/`MG996R`, `10A` fuse + `1000–2200 µF` low-ESR cap | **`2S 1500mAh LiPo`** (`7.4V`, `≥25C`) -> **`6V 8A–10A UBEC`** (`10A` fuse + `1000–2200 µF` low-ESR cap, Star-Ground!) | Removable vented `12_belly_tray` (`102 × 40 × 16.5 mm` pocket) |
| **Neck, Jaw & Radio (`CH2–CH4`)** | `1× MG996R` (or HV `15 kg`) Neck Yaw (`CH2`), `2× MG90S` Jaw Bowden (`CH3`) & Neck Pitch (`CH4`), **`Lemon Rx` (`LM0080`) + `Spektrum DX8`**, **`ESP32` + `PCA9685`** | Same (`1× MG996R`, `2× MG90S`, `Lemon Rx` + `Spektrum DX8`, `ESP32` + `PCA9685` or Mode A direct DX8) | Dorsal `chassis_core` bay (`X=+44`), chest bay (`X=+59.5`), upper torso bay |

### B. Drivetrain, Bearings, Shafts, Tendons & Fasteners (Shared Across Both Tiers)
| Qty | Mechanical Hardware | Exact `v11.1` Spec & Usage |
| :---: | :--- | :--- |
| **4** | **`608ZZ` Bearings** (`8 × 22 × 7 mm`) | `2×` inboard in `chassis_core` (`X = -12.0, Z = -6.0`), `2×` outboard in `14_pelvic_haunch_shrouds` (`Ø22.25 × 3.2 mm` inboard counterbore) |
| **1** | **`Ø8.0 × 195 mm` Precision Steel Hip Axle** | Spans `chassis_core` → `thigh_l/r` → `24T bull_gear` → `14_pelvic_haunch_shrouds` (`Ø8.2 mm` clearance bores) + **`2× M8` shaft collars / E-clips** at `Y = ±94.0 mm` |
| **2** | **`Ø6.0 mm` Steel Pinion Shafts + `25T` Couplers** | Connects hip servo `25T` splines (`X = -36.3, Z = -6.0`) to `12T` pinions (`b=7.5 mm`, `x=+0.25`) & shroud `Ø6.2 mm` bores (`24.3 mm` exact CD) + **`2× Ø6 mm` collars** |
| **2** | **`M3 × 200 mm` Full-Width Threaded Tie-Rods** | Passes straight L-to-R (`Y = -94..+94 mm`) through `14_pelvic_haunch_shrouds` & `chassis_core` at `X = -71.5 mm, Z = +6.0 & -18.0 mm` |
| **4** | **`M3` Nyloc Nuts + `4× M3` Flat Washers** | Clamps `14_pelvic_haunch_shrouds` externally at `Y = ±94.0 mm` in pure compression on the `2× M3 × 200 mm` tie-rods |
| **6** | **Printed `M3` Spacer Sleeves (on Plate `09`)** | **`4× 5.0 mm` + `2× 4.0 mm`** (`Ø6.2 mm` OD / `Ø3.4 mm` ID) breakaway sprue on `trex_v11_1_09_c07arex_linkages_plate` — bridges single-shear Y-gaps at **`K_lug` (`5.1 mm`), `Heel A` (`5.1 mm`), and `F_rear` (`4.1 mm`)** |
| **8** | **`M3 × 16–20 mm` SHCS + `M3` Nyloc Nuts** | Bolts `24T` bull gears (`b=7.5 mm`, `x=-0.25`, `OD 34.29 mm`) to `thigh_l/r` (`4×` per side on `Ø14.0 mm` PCD) |
| **20+** | **`M3 × 12–25 mm` SHCS + `M3` Nyloc Nuts** | `@c07arex` triple-parallelogram leg pivots, grounded `hip_crank` anchor to `link_boss (-28, +14)`, neck/tail spine hinges, toe hinges (`M3 × 25 mm`), clamshells, and `4× M3 × 8 mm` belly-tray bolts |
| **8** | **`M3 × 10 mm` SHCS + `M2 × 8 mm` Screws** | Hip & neck servo mounting ears (`M3`), `MG90S` chest ears (`M2`) |
| **1** | **Braided Tendon Line + Bowden Kit + Micro-Bands** | `Ø0.8–1.2 mm` braided Dyneema / Dacron tendon cord (`~2 m`, routed inside `Ø2.4 mm` internal neck & tail channels) + `Ø3.0–3.2 mm` OD PTFE jaw Bowden tube (`Ø0.8–1.0 mm` steel inner wire) + `4×` `1.5–2.0 mm` silicone orthodontic bands for dorsal toe return |

*(Hardware mass subtotal verified in `outputs/trex_v11_1_thick_final/metrics.json`: `320.4 g` → Total loaded mass **`1,151.03 g`**.)*

---

## 4. Key Mechanical Assembly Steps (`v11.1` Specifics)

1. **`b=7.5 mm` Shifted `m=1.35` Hip Gearbox & Angled-In Pelvic Haunch Shrouds (`Plates 04, 07, 13, 14`):**
   - Mount both hip servos (either `7.4V` HV Brushless or drop-in `DS3218MG`) in `chassis_core` (`X = -46.3 mm, Y = ±19.7 mm, Z = -6.0 mm`); the `10.0 mm` forward spline offset aligns coaxially with `X = -36.3 mm` (`24.3 mm` exact CD to the `X = -12.0 mm` hip axle).
   - Bolt each `24T` bull gear (`OD 34.29 mm`, `b=7.5 mm`, `x=-0.25`) to `thigh_l/r` via the `4× M3` `Ø14.0 mm` PCD.
   - Mount each `12T` pinion (`OD 19.04 mm`, `b=7.5 mm`, `x=+0.25`) with its **`Ø11.4 × 3.0 mm` raised hub boss facing INBOARD (`|Y| = [76.45, 79.45] mm`)**.
   - Press `608ZZ` bearings into `14_pelvic_haunch_shrouds` (`Ø22.25 × 3.2 mm` counterbore), slide over the `Ø8 × 195 mm` hip axle and `Ø6 mm` pinion shafts (`skirt_inner_y = 78.8 mm`, `18–20°` angled-in sleek iliac profile), clamp with the **`2× M3 × 200 mm` tie-rods** + washers + nyloc nuts at `Y = ±94.0 mm`, and lock shafts with `M8` / `Ø6 mm` collars.
2. **`@c07arex` Patella Linkages, `6×` Printed `M3` Spacer Sleeves & `95A TPU` Sole Pads (`Plates 07, 08, 09, 10`):**
   - Snap the **`6×` printed `M3` spacer sleeves** (`4× 5.0 mm`, `2× 4.0 mm`) off Plate `09` and insert them at **`K_lug` (`5.0 mm`), `Heel A` (`5.0 mm`), and `F_rear` (`4.0 mm`)**.
   - Ground the stationary `hip_crank_l/r` anti-rotation tab directly to `chassis_core`'s `link_boss` (`X = -28.0 mm, Z = +14.0 mm`) with an `M3` bolt.
   - Rig `10_feet_pair` with `M3 × 25 mm` toe-hinge bolts (backed off `1/4` turn), dorsal silicone micro-bands, and bond `1.5–2.0 mm` **`95A TPU` grip sole pads** to the plantar pads before running `2.4 Hz` sprint trials.
3. **6-Axis IMU (`BNO085`/`MPU6050`), `Ø2.4 mm` Pleo Tendons & Thick Living Torso Clamshells (`Plates 01, 02, 03, 05, 11`):**
   - Mount the `BNO085` (`0x4A`) or `MPU6050` (`0x68`) flat on foam vibration-isolation tape inside `chassis_core`'s front wire bay (`+X` forward, `+Z` up) wired to the ESP32 `I²C` bus (`SDA/SCL`, shared with `PCA9685` at `0x40`).
   - Thread `Ø0.8–1.2 mm` braided Dyneema/Dacron tendons through the `47/47` raycast-OPEN `Ø2.4 mm` internal channels in `03_neck_pack` (bilateral `Y = ±7.2 mm, Z = +6.2 mm`) and `11_tail_segments` (dorsal/ventral `Z = ±9.0 mm`), and route the PTFE jaw Bowden tube through the `Ø3.6 mm` dorsal neck bore to `jaw_lower`'s rear 4-bar crank lug.
   - Bolt the thick arched living-flesh **`05_torso_clamshells_L_R`** over `chassis_core` after completing wiring and bench centering.

---

## 5. Dual-Gait Firmware Flashing, `Sw-G`/`Sw-H` Spektrum Mixing & Pre-Sprint Checklist

1. **Verify Dual-Mode Firmware on Desktop First:**
   ```bash
   product_studio/.venv/bin/python worker_ralph/firmware/trex_v11_1_thick_walk_run_imu.py
   ```
   Verifies BOTH the 24-frame **`WALK` (`1.5 Hz`, `duty=0.65`, `roll=9.0°`, `59.5 mm` p2p / `-3.81 mm/f` zero-skate, `10/24` DS)** AND 24-frame **`RUN` (`2.4 Hz`, `duty=0.54`, `roll=11.5°`, `-10.0°` lunge, `63.5 mm` p2p / `-4.90 mm/f` zero-skate, `35.56 mm` lift, `±12°` forearm sway)** tables (`500–2500 µs`, zero NaNs), `IMUStabilizer` PD pitch/roll response, `hv_brushless` ↔ `ds3218mg_budget` toggle, and Spektrum `Sw-G` / `Sw-H` switches!
2. **Deploy to ESP32 + PCA9685 + IMU (MicroPython):**
   - Copy [`worker_ralph/firmware/trex_v11_1_thick_walk_run_imu.py`](../worker_ralph/firmware/trex_v11_1_thick_walk_run_imu.py) to the ESP32 filesystem.
   - Select actuator tier on initialization: `TrexV111ThickWalkRunGait(mode="walk", servo_profile="hv_brushless")` (or `"ds3218mg_budget"`, which automatically caps cadence `≤ 1.5 Hz` for `DS3218MG` speed headroom).
   - **Star-Ground Power Rule:** Power high-torque hip servos from the dedicated `7.4V` HV bus (`hv_brushless`) or `6V 8A–10A UBEC` (`ds3218mg_budget`), with `10A` fuse + `1000–2200 µF` low-ESR cap, sharing ONLY GND with the ESP32, IMU, and Lemon Rx.
3. **Spektrum DX8 / Lemon Rx Control Map:**
   - **Throttle (`CH1`):** Forward/reverse speed & stride scaling (`0.45–1.50 Hz` in Walk; `1.60–2.40 Hz` in Run).
   - **Steering (`CH2`):** Differential L/R stride turn + neck/tail tendon yaw bias.
   - **Jaw (`CH5`):** Smooth blend from dual-harmonic organic breathing to `38°` full roar.
   - **Safety Freeze (`Sw-H` / `CH6`):** Instant pose-freeze interlock (`> 1700 µs` PPM / `> 1300` SBUS → neutral stance, zeros roll, gaze yaw, and IMU trims).
   - **Walk / Run Mode Switch (`Sw-G` / `CH7`):** Toggle `≤ 1650 µs` = **`WALK` (`1.5 Hz`)** ↔ `> 1650 µs` = **`RUN` (`2.4 Hz` Predator Sprint-Trot)**.
4. **Pre-Walk & Pre-Run Bench Checklist:**
   - Center all servos to **`1500 µs`** *before* fastening `12T` pinions, horns, or braided tendon lines.
   - Perform a **30-second suspended hanging test** in **`WALK` (`Sw-G` low)** first, then flip **`Sw-G` high (`RUN`)** while suspended to verify `m=1.35` gear mesh, IMU pitch/roll trim direction (tilt nose down → hips trim positive, neck counter-pitches), and instant **`Sw-H`** freeze.
   - Log physical print mass, `varA/B/C` coupon calipers, and first ground walk/run video in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) before promoting status from **`UNTESTED`**.
