# Design #006 Complete Bambu Lab P1S Build & Rigging Guide — T-Rex `v9.2` ("Pleo Apex Edition")

- **Parent Spec:** [`006_animatronic_trex_dx8.md`](./006_animatronic_trex_dx8.md)
- **Wiring & Star-Ground Electronics Reference:** [`006_trex_v5_wiring_and_build_guide.md`](./006_trex_v5_wiring_and_build_guide.md) *(Star-Ground `6V 8A–10A UBEC`, `2S LiPo`, `1000–2200 µF` low-ESR buffer caps, Mode A DX8 direct & Mode B ESP32 + PCA9685)*
- **CAD Generator:** [`worker_ralph/cad/build_trex_v9_2_pleo_apex.py`](../worker_ralph/cad/build_trex_v9_2_pleo_apex.py)
- **Output Plates & Metrics:** [`outputs/trex_v9_2_pleo_apex/`](../outputs/trex_v9_2_pleo_apex/) (`15` P1S printable `.3mf` & `.stl` plates + `trex_v9_2_assembled.stl` + `trex_v9_2_metrics.json` + `trex_v9_2_preview.png`)
- **ESP32 / PCA9685 Firmware:** [`worker_ralph/firmware/trex_v9_2_pleo_fluid_gait.py`](../worker_ralph/firmware/trex_v9_2_pleo_fluid_gait.py) *(`0.65`-duty 2-DOF zero-skate `-3.000 mm/f` forward gait, `10/24` double-support overlap, `8.5°` lateral roll sway, Pleo inquisitive head-look micro-yaw `±3.0°`, dual-harmonic organic jaw breathing, internal `Ø2.4 mm` cable-tendon neck/tail pulley mapping, `±7.0°` forearm sway, `+7.40°` late-stance toe-off peel, and Spektrum DX8 / Lemon Rx `SBUS/PPM` mixing + `Sw-H` safety interlock)*
- **Target Printer & Filaments:** **Bambu Lab P1S** (`256 × 256 × 256 mm` bed, **`0.4 mm` nozzle**, AMS **PLA White** + **PLA Orange** + **White Support PLA**)
- **Total Printed Mass / Time:** **`772.60 g`** · **`45.31 h`** *(reloaded STL audit via `product_studio/app/dfm_engine.py`, `0.0 g` drift, `15/15` watertight, `53/53` shells, `0` sealed voids, `0` floating parts, all `≤ 198.04 mm`, **`14 / 15` plates @ `100.0%` DFM**)*
- **Total Loaded Robot Mass:** **`1,093.00 g`** (`772.60 g` polymer + `320.40 g` RC/mechanical hardware; `20/20` bipedal gait phases STABLE with `+6.25 mm` min / `+24.06 mm` mean tipping margin)
- **Drivetrain Status:** **`BENCH_READY_WITH_STEEL_SHAFTS`**
- **Print Status:** **`UNTESTED`** *(Zero parts have been physically printed or caliper-verified in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) yet — **DO NOT** claim `SHIP` until a real P1S print & bench walk test are logged!)*

> [!CAUTION]
> **Print Status: `UNTESTED` — First-Print `varA/B/C` Coupon Gate Required:**
> All 15 `v9.2` ("Pleo Apex Edition") plates pass every digital `SPEC v004` gate (`15/15` watertight, **`14 / 15` @ `100.0%` DFM**, `0.0000 mm³` negative-cutter & 7-phase assembled collisions, **`47/47`** raycast-open bores including internal `Ø2.4 mm` Pleo tendon channels, `0.000000 mm` triple-parallelogram linkage closure error, `20/20` RC-loaded bipedal stability), **but no physical P1S print has been completed yet.**
> **Print [`trex_v9_2_00_coupon_varABC.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_00_coupon_varABC.3mf) (`17.26 g`, `1.03 h`) FIRST** to caliper-verify `varA` (tight), `varB` (nominal), and `varC` (loose) fits with your exact `608ZZ` bearings, `M3` fasteners, and `Ø8 mm`/`Ø6 mm` shafts before committing filament to `04_chassis_core` (`212.16 g`).

---

## 1. Complete 15-Plate Bambu Lab P1S Slicing Table (`772.60 g` · `45.31 h` · `14 / 15` @ `100.0%` DFM)

### What Changed in `v9.2` ("Pleo Apex Edition")
- **Chassis Core Now Support-Free (`9.98%` OH45 / `100.0%` DFM!):** `45°` self-supporting gabled internal pocket roofs (`ds3218_l/r`, `rear_wire_bay`, `front_wire_bay` wings) + open-top `MG996R` bay + `48–50°` boat-hull lower keel + Pleo pectoral chest prow dropped `04_chassis_core` overhang from `15.01%` → **`9.98%`**, making **`14 / 15` plates `100.0%` DFM**! **ONLY `03_neck_pack` requires supports.**
- **3D-Domed Pelvic Haunch Shrouds (`Plate 14`, `0.00%` OH / `100.0%` DFM):** Continuous Catmull-Rom iliac teardrop with smooth `≤40°` convex-domed outer bevel + `9.0 mm` gear skirt (`0.75 mm` axial clearance on both sides of the gears) concealing the reinforced `2:1` hip gears.
- **Reinforced Compact `m=1.35` Hip Gears (`Plate 13`, `0.00%` OH / `100.0%` DFM):** `Z=12 → Z=24` (`2:1`), **`b=7.5 mm` face width (`+25%`)**, **`x=+0.25 / -0.25`** zero-sum profile shift with root fillets, `OD 19.04 / 34.29 mm`, exact **`24.3 mm` center distance**.
- **Anatomical Patella & Tendon-Tapered Linkages (`Plate 09`, `0.00%` OH / `100.0%` DFM):** Knee-cap patella fairing on `knee_bellcrank` + smoothly tapered sinew contours (`r=4.8 mm` M3 bosses, `5.8 mm` waist) preserving exact `0.000000 mm` closure + **`6×` printed M3 spacer sleeves**.
- **Sculpted Gastrocnemius Calf & Beefy Thighs (`Plates 07 & 08`):** Fuller `+10 mm` quadriceps/caudofemoralis drumstick thighs (`2.69%` OH) and sculpted gastrocnemius calf fairings (`0.00%` OH).
- **Internal `Ø2.4 mm` Pleo Antagonistic Tendon Channels (`Plates 03 & 11`):** `100%` raycast-OPEN (`47/47` total bores) braided-line channels through all `4` neck collars and `11` tail vertebrae.

### Baseline P1S Profile (`0.4 mm` Nozzle)
- **Default Structural / Skeletal Plates:** Bambu PLA Basic **White** (or **PLA+**), `0.20 mm` layer height, `3` walls, `15%` gyroid infill, `220 °C` nozzle / `55 °C` Textured PEI bed.
- **High-Torque Drivetrain Plates (`04`, `07`, `09`, `13`, `14`):** Upgrade to **`5` walls / `30–35%` gyroid** (PLA+ or PETG strongly recommended on `09_c07arex_linkages_plate`, `13_hip_gears`, and `14_pelvic_haunch_shrouds`; `0.16 mm` layers + Arachne wall generator on `13_hip_gears`).
- **AMS Accent Color Map:** **PLA White** for skeletal frame/skull/ribs/neck/tail/feet/haunch shrouds; **PLA Orange** for `@c07arex` tendon linkages (`09`), `m=1.35` 2:1 spur gears (`13`), and optional forearms (`06`); **White Support PLA** as support interface layer on the **ONLY plate requiring supports (`03_neck_pack`)**.

| Print Order | Plate File (`.3mf` / `.stl` in `outputs/trex_v9_2_pleo_apex/`) | Shells | BBox (`mm`) | Mass (`g`) | Time (`h`) | `>45°` OH | DFM | AMS Color & P1S Support / Slicing Instructions |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **[`trex_v9_2_00_coupon_varABC.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_00_coupon_varABC.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_00_coupon_varABC.stl)) | `1` | `96.0 × 36.0 × 18.0` | `17.26` | `1.03` | `0.76%` | **`100.0%`** | **GATE 1 (PRINT FIRST) — PLA White · NO supports.** Caliper-test `varA/B/C` bores, `608ZZ` seat, and `M3` hardware before printing any structural plate. |
| **2** | **[`trex_v9_2_13_hip_gears.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_13_hip_gears.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_13_hip_gears.stl)) | `4` | `78.6 × 63.3 × 11.0` | `12.89` | `0.76` | **`0.00%`** | **`100.0%`** | **GATE 1 — PLA Orange (or PETG) · NO supports.** `m=1.35`, `b=7.5 mm`, `x=±0.25`, `2× 12T` pinions + `2× 24T` bull gears. `0.16 mm` layers, `5` walls, `100%` teeth infill, Arachne. |
| **3** | **[`trex_v9_2_14_pelvic_haunch_shrouds.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_14_pelvic_haunch_shrouds.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_14_pelvic_haunch_shrouds.stl)) | `2` | `194.0 × 52.0 × 59.6` | `51.59` | `3.11` | **`0.00%`** | **`100.0%`** | **GATE 1 — PLA White (or PETG) · NO supports.** `L + R` 3D-domed Pleo Pelvic Haunch Shrouds (`6,315.4 mm²` bed). `5` walls, `35%` gyroid. Dry-fit `608ZZ` & exact `24.3 mm` gear CD! |
| **4** | **[`trex_v9_2_09_c07arex_linkages_plate.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_09_c07arex_linkages_plate.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_09_c07arex_linkages_plate.stl)) | `13` | `185.3 × 141.1 × 5.0` | `23.66` | `1.34` | **`0.00%`** | **`100.0%`** | **GATE 2 — PLA Orange (or PETG) · NO supports.** Patella bellcranks + tendon-tapered `@c07arex` links + **`6×` printed M3 spacer sleeves** (`4× 5.0 mm`, `2× 4.0 mm`). `5` walls, `30%` infill. |
| **5** | **[`trex_v9_2_08_tibia_metatarsus_pair.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_08_tibia_metatarsus_pair.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_08_tibia_metatarsus_pair.stl)) | `4` | `109.2 × 136.2 × 6.4` | `14.92` | `0.86` | **`0.00%`** | **`100.0%`** | **GATE 2 — PLA White · NO supports.** `L + R` sculpted gastrocnemius calf tibia (`72.49 mm`) + tapered metatarsus (`40.33 mm`, `3,182.5 mm²` bed). `4` walls, `25%` gyroid. |
| **6** | **[`trex_v9_2_07_thighs_pair.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_07_thighs_pair.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_07_thighs_pair.stl)) | `2` | `124.4 × 88.3 × 15.0` | `36.75` | `2.10` | `2.69%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** Beefy sculpted thighs (`5,538.5 mm²` bed) w/ `Ø8.2 mm` axle bore & `4× M3` `Ø14.0 mm` bull-gear PCD. `4–5` walls, `25%` gyroid. |
| **7** | **[`trex_v9_2_10_feet_pair.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_10_feet_pair.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_10_feet_pair.stl)) | `4` | `126.7 × 115.0 × 34.8` | `42.26` | `2.49` | `2.40%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** `2× foot_hub` + `2× toe_rack` (`6,062.1 mm²` bed). Test `M3` toe hinge (`-18°/+14°`, `+7.40°` toe-off peel) & dorsal micro-band. |
| **8** | **[`trex_v9_2_12_belly_tray.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_12_belly_tray.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_12_belly_tray.stl)) | `1` | `122.0 × 58.0 × 18.2` | `30.53` | `1.77` | `2.14%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** Tapered ventral-keel vented LiPo/UBEC cassette (`5,980.9 mm²` bed). Verify `2S 1500mAh LiPo` fit in `102 × 40 mm` bay. |
| **9** | **[`trex_v9_2_04_chassis_core.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_04_chassis_core.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_04_chassis_core.stl)) | `1` | `170.0 × 84.0 × 88.0` | `212.16` | `12.15` | **`9.98%`** | **`100.0%`** | **STAGE 3 — PLA White · NO supports!** `45°` gabled internal pocket roofs + open-top `MG996R` bay + Pleo pectoral prow drop OH45 to **`9.98%`**. `4–5` walls, `25%` gyroid. |
| **10** | [`trex_v9_2_03_neck_pack.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_03_neck_pack.3mf) ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_03_neck_pack.stl)) | `4` | `60.0 × 128.3 × 66.2` | `52.13` | `3.16` | `15.98%` | `83.3%` | **STAGE 4 (ONLY SUPPORTED PLATE) — PLA White + White Support PLA interface.** **Tree (Auto, Build Plate Only) + Support PLA interface** (`0 mm` top Z-distance). Keep `Ø2.4 mm` tendon, `Ø3.6 mm` Bowden & `Ø10.6 mm` wire bores clear! |
| **11** | **[`trex_v9_2_01_skull_upper.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_01_skull_upper.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_01_skull_upper.stl)) | `1` | `52.4 × 73.9 × 126.6` | `63.16` | `4.02` | `8.19%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `5 mm` outer brim)*. Pre-oriented **upright on bilateral flat occiput pads** (`664.4 mm²` bed, snout pointing `+Z`). |
| **12** | **[`trex_v9_2_02_jaw_lower.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_02_jaw_lower.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_02_jaw_lower.stl)) | `1` | `105.2 × 61.7 × 23.9` | `22.21` | `1.33` | `9.14%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports.** Flat ventral mandible (`1,936.1 mm²` bed) with rear 4-bar Bowden crank lug (`Ø2.2 mm` bore). |
| **13** | **[`trex_v9_2_05_torso_ribs_L_R.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_05_torso_ribs_L_R.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_05_torso_ribs_L_R.stl)) | `2` | `145.5 × 183.7 × 55.1` | `77.86` | `4.55` | `6.29%` | **`100.0%`** | **STAGE 4 — PLA White (or Orange accent) · NO supports.** Self-supporting teardrop V-keel ribs with Pleo pectoral chest transition (`1,429.1 mm²` bed). |
| **14** | **[`trex_v9_2_11_tail_segments.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_11_tail_segments.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_11_tail_segments.stl)) | `11` | `198.0 × 143.9 × 44.3` | `110.95` | `6.35` | `8.17%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `4 mm` brim on tip segments, min `161.0 mm²` bed)*. `11` tapering vertebrae (`356.7 mm` total) w/ dorsal/ventral `Ø2.4 mm` tendon channels. |
| **15** | **[`trex_v9_2_06_forearms_pair.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_06_forearms_pair.3mf)** ([`.stl`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_06_forearms_pair.stl)) | `2` | `90.8 × 28.4 × 13.5` | `4.27` | `0.29` | `5.28%` | **`100.0%`** | **STAGE 4 — PLA White or Orange · NO supports.** `L + R` `±7.0°` pendulum-sway forearms (`258.6 mm²`/arm). |
| **TOTAL** | **`15` Printable Plates** | **`53`** | **All `≤ 198.04 mm`** | **`772.60 g`** | **`45.31 h`** | — | **`14 / 15` @ `100.0%`** | **Est. Filament:** `~732 g` PLA White + `~41 g` PLA Orange + `~12 g` Support PLA (`~$16–$19 USD`) |

### Support Strategy Summary (ONLY 1 of 15 Plates Needs Supports!)
- **ONLY `03_neck_pack` (`15.98%` OH45, `83.3%` DFM):**
  - Enable **Tree (Auto)**, **On Build Plate Only**, threshold angle **`30°`**.
  - Assign **White Support PLA** to **Support/Raft Interface** (`2` top interface layers, `0.0 mm` top Z-distance, `0.0 mm` interface spacing) so cervical hoods peel cleanly with zero residue inside the `Ø2.4 mm` tendon or `Ø3.6 mm` Bowden bores.
- **All Other 14 Plates — Including `04_chassis_core` (`9.98%` OH45 / `100.0%` DFM) — Are 100% Support-Free:**
  - Keep **Supports OFF** in Bambu Studio on Plates `00`, `01`, `02`, `04`, `05`, `06`, `07`, `08`, `09`, `10`, `11`, `12`, `13`, and `14`. Add a `4–5 mm` outer brim only if your PEI sheet needs extra adhesion on tall/small pieces (`01_skull_upper` or `11_tail_segments` tips).

---

## 2. First-Print `varA / varB / varC` Coupon Protocol (`trex_v9_2_00_coupon_varABC.3mf`)

Before slicing Plates `01–14`, print **[`trex_v9_2_00_coupon_varABC.3mf`](../outputs/trex_v9_2_pleo_apex/trex_v9_2_00_coupon_varABC.3mf)** (`17.26 g`, `1.03 h`, `0.20 mm` layer height, `3` walls) and verify with digital calipers:
1. **`608ZZ` Bearing Press-Fit Seat (`Ø22.25 mm` nominal):** Bearing must press in firmly by thumb pressure with zero radial slop and no outer-race cracking.
2. **`Ø8.2 mm` Hip Axle & `Ø6.2 mm` Pinion Clearances:** `Ø8.0 mm` and `Ø6.0 mm` steel shafts must spin freely with zero bind.
3. **`M3` Linkage & Fastener Bores (`varA` tight / `varB` nominal `Ø3.4–3.5 mm` / `varC` loose):** Select which clearance matches your filament's real XY shrinkage; if `varB` binds on an `M3` bolt, apply **`+0.05 mm` XY Hole Compensation** in Bambu Studio before printing Plates `04`, `07`, `08`, `09`, `13`, and `14`.
4. **Log Results:** Record filament brand, nozzle temp, and caliper readings in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md).

---

## 3. Complete RC Electronics & Mechanical Hardware BOM (`320.4 g` Payload)

### A. RC Servos, Power & Radio Electronics
| Qty | Component | Spec / Role in `v9.2` | Est. Mass (`g`) | Mounting Location |
| :---: | :--- | :--- | :---: | :--- |
| **2** | **`DS3218MG`** Digital Servo | `20 kg·cm`, `25T` metal spline (`10.0 mm` spline offset) — Left & Right `2:1` Hip Drive (`CH0`, `CH1`) | `120.0` | Rear-stacked `chassis_core` pockets (`X = -46.3 mm, Y = ±19.7 mm, Z = -6.0 mm`) |
| **1** | **`MG996R`** Metal-Gear Servo | `10 kg·cm` — Neck Tendon Yaw / Pleo Inquisitive Head-Look (`CH2`) | `55.0` | Open-top forward dorsal `chassis_core` bay (`X = +44.0 mm, Y = 0.0 mm, Z = +10.0 mm`) |
| **2** | **`MG90S`** Micro Metal-Gear Servo | `1×` Chest Bowden Jaw Actuator (`CH3`, `13.4 g`) + `1×` Neck Tendon Pitch / Auxiliary (`CH4`) | `13.4` *(chest)* | Chest bay (`X = +59.5 mm, Y = 0.0 mm, Z = -21.0 mm`) + optional neck/tail pulley mount |
| **1** | **`2S 1500mAh LiPo`** Battery | `7.4 V`, `≥25C`, `≤75 × 36 × 22 mm`, `XT30/XT60` | `90.0` | Removable vented `12_belly_tray` (`102 × 40 × 16.5 mm` pocket) |
| **1** | **`6V 8A–10A UBEC`** + `10A` Fuse | Dedicated high-current servo bus + `1000–2200 µF 16V` low-ESR buffer cap (Star-Ground!) | `14.0` | Inside `12_belly_tray` behind LiPo (vented over `6×` bottom cooling slots) |
| **1** | **`Lemon Rx` (`LM0080`) + `Spektrum DX8`** | `DSMX` receiver (`SBUS` or `PPM/PWM` out) bound to Spektrum DX8 transmitter | `8.0` | Upper torso electronics bay / `12_belly_tray` front |
| **1** | **`ESP32` (or `RP2040`) + `PCA9685`** *(Mode B)* | Runs [`trex_v9_2_pleo_fluid_gait.py`](../worker_ralph/firmware/trex_v9_2_pleo_fluid_gait.py) (`50 Hz`, `500–2500 µs` I²C PWM) | — *(optional)* | Upper torso electronics bay (skip for Mode A direct DX8 bench puppetry) |

### B. Drivetrain, Bearings, Shafts, Tendons & Fasteners
| Qty | Mechanical Hardware | Exact `v9.2` Spec & Usage |
| :---: | :--- | :--- |
| **4** | **`608ZZ` Bearings** (`8 × 22 × 7 mm`) | `2×` inboard in `chassis_core` (`X = -12.0, Z = -6.0`), `2×` outboard in `14_pelvic_haunch_shrouds` (`Ø22.25 × 3.2 mm` inboard counterbore) |
| **1** | **`Ø8.0 × 195 mm` Precision Steel Hip Axle** | Spans `chassis_core` → `thigh_l/r` → `24T bull_gear` → `14_pelvic_haunch_shrouds` (`Ø8.2 mm` clearance bores) + **`2× M8` shaft collars / E-clips** at `Y = ±94.0 mm` |
| **2** | **`Ø6.0 mm` Steel Pinion Shafts + `25T` Couplers** | Connects `DS3218MG` splines (`X = -36.3, Z = -6.0`) to `12T` pinions & shroud `Ø6.2 mm` bores (`24.3 mm` exact CD) + **`2× Ø6 mm` collars / E-clips** |
| **2** | **`M3 × 200 mm` Full-Width Threaded Tie-Rods** | Passes straight L-to-R (`Y = -94..+94 mm`) through `14_pelvic_haunch_shrouds` & `chassis_core` at `X = -71.5 mm, Z = +6.0 & -18.0 mm` |
| **4** | **`M3` Nyloc Nuts + `4× M3` Flat Washers** | Clamps `14_pelvic_haunch_shrouds` externally at `Y = ±94.0 mm` in pure compression on the `2× M3 × 200 mm` tie-rods |
| **6** | **Printed `M3` Spacer Sleeves (on Plate `09`)** | **`4× 5.0 mm` + `2× 4.0 mm`** (`Ø6.2 mm` OD / `Ø3.4 mm` ID) breakaway sprue on `trex_v9_2_09_c07arex_linkages_plate` — bridges single-shear Y-gaps at **`K_lug` (`5.1 mm`), `Heel A` (`5.1 mm`), and `F_rear` (`4.1 mm`)** |
| **8** | **`M3 × 16–20 mm` SHCS + `M3` Nyloc Nuts** | Bolts `24T` bull gears to `thigh_l/r` (`4×` per side on `Ø14.0 mm` PCD) |
| **20+** | **`M3 × 12–25 mm` SHCS + `M3` Nyloc Nuts** | `@c07arex` triple-parallelogram leg pivots, grounded `hip_crank` anchor to `link_boss (-28, +14)`, neck/tail spine hinges, toe hinges (`M3 × 25 mm`), ribs, and `4× M3 × 8 mm` belly-tray bolts |
| **8** | **`M3 × 10 mm` SHCS + `M2 × 8 mm` Screws** | `DS3218MG` & `MG996R` mounting ears (`M3`), `MG90S` chest ears (`M2`) |
| **1** | **Braided Tendon Line + Bowden Kit + Micro-Bands** | `Ø0.8–1.2 mm` braided Dyneema / Dacron tendon cord (`~2 m`, routed inside `Ø2.4 mm` internal neck & tail channels) + `Ø3.0–3.2 mm` OD PTFE jaw Bowden tube (`Ø0.8–1.0 mm` steel inner wire) + `4×` `1.5–2.0 mm` silicone orthodontic bands for dorsal toe return |

*(Hardware mass subtotal verified in `trex_v9_2_metrics.json`: `320.4 g` -> Total loaded mass `1,093.0 g`.)*

---

## 4. Key Mechanical Assembly Steps (`v9.2` Specifics)

1. **`b=7.5 mm` `m=1.35` Hip Gearbox & Pleo Pelvic Haunch Shroud Assembly (`Plates 04, 07, 13, 14`):**
   - Mount both `DS3218MG` servos in `chassis_core` (`X = -46.3 mm, Y = ±19.7 mm, Z = -6.0 mm`); their `10.0 mm` forward spline offset aligns coaxially with the `X = -36.3 mm` pinion shaft (`24.3 mm` exact CD to the `X = -12.0 mm` hip axle).
   - Bolt each `24T` bull gear (`OD 34.29 mm`, `b=7.5 mm`, `x=-0.25`) to `thigh_l/r` via the `4× M3` `Ø14.0 mm` PCD.
   - Mount each `12T` pinion (`OD 19.04 mm`, `b=7.5 mm`, `x=+0.25`) with its **`Ø11.4 × 3.5 mm` raised hub boss facing INBOARD (`|Y| = [77.25, 80.75] mm`)**.
   - Press one `608ZZ` bearing into each `14_pelvic_haunch_shrouds` inboard counterbore (`Ø22.25 × 3.2 mm`). Slide the shrouds (`inner_y = 89.0 mm`, `outer_y = 94.0 mm`, `5.0 mm` wall) over the `Ø8 × 195 mm` hip axle and `Ø6 mm` pinion shafts — the `9.0 mm` integral gear skirt (`skirt_inner_y = 80.0 mm`) encloses the `7.5 mm` gears cleanly with **`0.75 mm` axial clearance on both sides**.
   - Thread the **`2× M3 × 200 mm` tie-rods** straight L-to-R through `X = -71.5 mm, Z = +6.0 & -18.0 mm`, fit washers + external `M3` nyloc nuts at `Y = ±94.0 mm`, and retain shafts with `M8` / `Ø6 mm` collars.
2. **`@c07arex` Patella Linkages & `6×` Printed `M3` Spacer Sleeves (`Plates 07, 08, 09, 10`):**
   - Snap the **`6×` printed `M3` spacer sleeves** (`4× 5.0 mm`, `2× 4.0 mm`, `Ø6.2 mm` OD / `Ø3.4 mm` ID) off the breakaway sprue on Plate `09`.
   - Ground the stationary `hip_crank_l/r` anti-rotation tab directly to `chassis_core`'s `link_boss` (`X = -28.0 mm, Z = +14.0 mm`) with an `M3` bolt so the crank stays locked to chassis pitch while the femur rotates freely.
   - Stack the patella bellcranks and tendon-tapered linkages in exact Y-plane order (`metatarsus` → `tibia` → `femur` → `bellcranks` → `para_links` → `upper_pushrod` → `hip_crank`), inserting the `5.0 mm` sleeves at **`K_lug`** & **`Heel A`** and the `4.0 mm` sleeves at **`F_rear`** so every single-shear M3 pivot is rigidly bridged with zero twist.
   - Rig `10_feet_pair` with `M3 × 25 mm` toe-hinge bolts (backed off `1/4` turn) and symmetrical dorsal micro-bands across the `Y = ±8.8 mm` eyelets.
3. **`Ø2.4 mm` Braided Tendon Routing, Bowden Jaw, 4-Collar Neck & 11-Segment Tail (`Plates 01, 02, 03, 11`):**
   - **Neck Antagonistic Tendons (`Ø2.4 mm` bilateral bores at `Y = ±7.2 mm, Z = +6.2 mm`):** Thread two `Ø0.8–1.2 mm` braided Dyneema/Dacron lines through the left and right `Ø2.4 mm` internal tendon channels of `neck_0..3` (`Plate 03`), tie off at `neck_3` / skull occiput, and terminate on the `MG996R` neck-yaw pulley (`R = 12.0 mm` spool) in `chassis_core`. Keep servo wires routed cleanly through the lower `Ø10.6 mm` Dupont bore.
   - **Bowden Jaw Pushrod:** Route `Ø3.0–3.2 mm` PTFE tube from the chest `MG90S` exit slot (`X = +69.5 mm`) through the **`Ø3.6 mm` dorsal Bowden bore** in `neck_0..3` and anchor to `skull_upper`; connect the inner steel wire to `jaw_lower`'s rear 4-bar crank lug (`Ø2.2 mm`).
   - **Tail Antagonistic Tendons (`Ø2.4 mm` dorsal & ventral bores):** Assemble `tail_0..10` (`Plate 11`, `356.7 mm` total) with `M3` vertical hinge pins. Thread dorsal & ventral braided lines through the `Ø2.4 mm` internal tail channels, anchor at `tail_10`, and tension lightly at the root (or terminate on optional `CH9/CH10` tail pulley servos) for Bishop 2021 traveling-wave dynamics.

---

## 5. Firmware Flashing, Spektrum DX8 Mixing & Pre-Walk Bench Checklist

1. **Verify Firmware on Desktop First:**
   ```bash
   product_studio/.venv/bin/python worker_ralph/firmware/trex_v9_2_pleo_fluid_gait.py
   ```
   Confirms `24/24` finite frames strictly within `500–2500 µs`, `10/24` double-support overlap, zero-skate `-3.000 mm/frame` stance lock, `+7.40°` late-stance toe-off peel, `±7.0°` forearm sway, `±3.0°` Pleo inquisitive head-look micro-yaw, dual-harmonic jaw breathing, `Ø2.4 mm` tendon pulley mapping, and Spektrum `SBUS/PPM` mixing + `Sw-H` freeze.
2. **Deploy to ESP32 + PCA9685 (MicroPython):**
   - Copy [`worker_ralph/firmware/trex_v9_2_pleo_fluid_gait.py`](../worker_ralph/firmware/trex_v9_2_pleo_fluid_gait.py) to the ESP32 filesystem.
   - Wire PCA9685 (`50 Hz`, `500–2500 µs`): `CH0` `hip_drive_l` (`DS3218MG`), `CH1` `hip_drive_r` (`DS3218MG`), `CH2` `neck_tendon_yaw` (`MG996R`), `CH3` `jaw_bowden` (`MG90S`), `CH4` `neck_tendon_pitch` (`MG90S`), plus optional `CH5–CH10` (`knee_rel_l/r`, `toe_curl_l/r`, `tail_tendon_yaw/heave`).
   - **Star-Ground Power Rule:** Power PCA9685 `V+` exclusively from the **`6V 8A–10A UBEC`** (`10A` fuse + `1000–2200 µF` cap), sharing only GND with the ESP32 and Lemon Rx.
3. **Spektrum DX8 / Lemon Rx Control Map:**
   - **Throttle (`CH1`):** Forward/reverse walk cadence (`0.30–0.95 Hz`) & stride scaling.
   - **Steering (`CH2`):** Differential L/R stride turn + neck/tail tendon yaw bias.
   - **Jaw (`CH5`):** Smooth blend from dual-harmonic organic breathing to `38°` full roar.
   - **Safety Switch (`Sw-H` / `CH6`):** Instant pose-freeze interlock (`1500 µs` neutral stance, zeros head-look & roll).
4. **Pre-Walk Bench Checklist:**
   - Center all servos to **`1500 µs`** *before* fastening `12T` pinions, horns, or braided tendon lines.
   - Perform a **30-second suspended hanging walk test** (dorsal cord) to verify `m=1.35` (`24.3 mm` CD) gear mesh inside the Pelvic Haunch Shrouds, zero linkage rub, smooth `Ø2.4 mm` tendon tracking, Bowden jaw stroke, and `Sw-H` instant freeze.
   - Log physical print mass, `varA/B/C` coupon calipers, and first walk video in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) before promoting status from **`UNTESTED`**.
