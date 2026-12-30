# Design #006 Complete Bambu Lab P1S Build & Rigging Guide — Skeletal T-Rex `v8.3` ("Museum Fluid")

- **Parent Spec:** [`006_animatronic_trex_dx8.md`](./006_animatronic_trex_dx8.md)
- **Wiring & Star-Ground Electronics Reference:** [`006_trex_v5_wiring_and_build_guide.md`](./006_trex_v5_wiring_and_build_guide.md) *(Star-Ground `6V 8A–10A UBEC`, `2S LiPo`, `1000–2200 µF` low-ESR buffer caps, Mode A DX8 direct & Mode B ESP32 + PCA9685)*
- **CAD Generator:** [`worker_ralph/cad/build_trex_v8_3_museum_fluid.py`](../worker_ralph/cad/build_trex_v8_3_museum_fluid.py)
- **Output Plates & Metrics:** [`outputs/trex_v8_3_museum_fluid/`](../outputs/trex_v8_3_museum_fluid/) (`15` P1S printable STLs + `trex_v8_3_assembled.stl` + `trex_v8_3_metrics.json` + `trex_v8_3_preview.png`)
- **ESP32 / PCA9685 Firmware:** [`worker_ralph/firmware/trex_v8_3_fluid_gait.py`](../worker_ralph/firmware/trex_v8_3_fluid_gait.py) *(`0.65`-duty 2-DOF ground-lock forward gait, `10/24` double-support overlap, `8.5°` lateral roll sway, gaze-stabilized neck, Bishop 2021 traveling-wave tail, `±2.5°` jaw breathing, Spektrum DX8 / Lemon Rx `SBUS/PPM` mixing)*
- **Target Printer & Filaments:** **Bambu Lab P1S** (`256 × 256 × 256 mm` bed, **`0.4 mm` nozzle**, AMS **PLA White** + **PLA Orange** + **White Support PLA**)
- **Total Printed Mass / Time:** **`742.05 g`** · **`43.61 h`** *(reloaded STL audit via `product_studio/app/dfm_engine.py`, `0.0 g` drift, `15/15` watertight, `53/53` shells, `0` sealed voids, `0` floating parts, all `≤ 198.04 mm`, **`13/15` plates @ `100.0%` DFM**)*
- **Total Loaded Robot Mass:** **`1,062.45 g`** (`742.05 g` polymer + `320.40 g` RC/mechanical hardware; `20/20` bipedal gait phases STABLE with `+6.37 mm` min / `+24.20 mm` mean tipping margin)
- **Drivetrain Status:** **`BENCH_READY_WITH_STEEL_SHAFTS`**
- **Print Status:** **`UNTESTED`** *(Zero parts have been physically printed or caliper-verified in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) yet — **DO NOT** claim `SHIP` until a real P1S print & bench walk test are logged!)*

> [!CAUTION]
> **Print Status: `UNTESTED` — First-Print `varA/B/C` Coupon Gate Required:**
> All 15 `v8.3` plates pass every digital `SPEC v004` gate (`15/15` watertight, `13/15` @ `100.0%` DFM, `0.0000 mm³` negative-cutter & 7-phase assembled collisions, `39/39` raycast-open bores, `0.000000 mm` triple-parallelogram linkage closure error, `20/20` RC-loaded bipedal stability), **but no physical P1S print has been completed yet.**
> **Print `trex_v8_3_00_coupon_varABC.stl` (`17.26 g`, `1.03 h`) FIRST** to caliper-verify `varA` (tight), `varB` (nominal), and `varC` (loose) fits with your exact `608ZZ` bearings, `M3` fasteners, and `Ø8 mm`/`Ø6 mm` shafts before committing filament to `04_chassis_core.stl` (`217.44 g`).

---

## 1. Complete 15-Plate Bambu Lab P1S Slicing Table (`742.05 g` · `43.61 h` · `13/15` @ `100%` DFM)

### Baseline P1S Profile (`0.4 mm` Nozzle)
- **Default Structural / Skeletal Plates:** Bambu PLA Basic **White** (or **PLA+**), `0.20 mm` layer height, `3` walls, `15%` gyroid infill, `220 °C` nozzle / `55 °C` Textured PEI bed.
- **High-Torque Drivetrain Plates (`04`, `07`, `09`, `13`, `14`):** Upgrade to **`5` walls / `30–35%` gyroid** (PLA+ or PETG recommended on `13_hip_gears` & `14_gearbox_cheeks` for 2:1 hip-torque stiffness; `0.16 mm` layers + Arachne wall generator on `13_hip_gears`).
- **AMS Accent Color Map:** **PLA White** for skeletal frame/skull/ribs/neck/tail/feet; **PLA Orange** for `@c07arex` parallel linkages (`09`), 2:1 spur gears (`13`), and optional forearms (`06`); **White Support PLA** as support interface layer on the **only two plates requiring supports (`03_neck_pack` & `04_chassis_core`)**.

| Print Order | Plate File (`outputs/trex_v8_3_museum_fluid/`) | Shells | BBox (`mm`) | Mass (`g`) | Time (`h`) | `>45°` OH | DFM | AMS Color & P1S Support / Slicing Instructions |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **`trex_v8_3_00_coupon_varABC.stl`** | `1` | `96.0 × 36.0 × 18.0` | `17.26` | `1.03` | `0.76%` | **`100.0%`** | **GATE 1 (PRINT FIRST) — PLA White · NO supports.** Caliper-test `varA/B/C` bores, `608ZZ` seat, and `M3` hardware before printing any structural plate. |
| **2** | **`trex_v8_3_13_hip_gears.stl`** | `4` | `87.7 × 69.7 × 10.0` | `13.45` | `0.79` | **`0.00%`** | **`100.0%`** | **GATE 1 — PLA Orange (or PETG) · NO supports.** `2× 12T` pinions + `2× 24T` bull gears. `0.16 mm` layers, `5` walls, `100%` infill on teeth, Arachne. |
| **3** | **`trex_v8_3_14_gearbox_cheeks.stl`** | `2` | `170.2 × 33.2 × 59.6` | `31.81` | `2.01` | **`0.00%`** | **`100.0%`** | **GATE 1 — PLA White (or PETG) · NO supports.** `L + R` `5.0 mm` outboard cheeks (`1,875.5 mm²`/cheek). `5` walls, `35%` gyroid. Dry-fit `608ZZ` & `27.0 mm` gear CD! |
| **4** | **`trex_v8_3_09_c07arex_linkages_plate.stl`** | `13` | `182.7 × 138.2 × 5.0` | `24.33` | `1.37` | **`0.00%`** | **`100.0%`** | **GATE 2 — PLA Orange · NO supports.** Complete `@c07arex` triple-parallelogram links + **`6×` breakaway M3 spacer sleeves** (`4× 5.0 mm`, `2× 4.0 mm`). `4` walls, `30%` infill. |
| **5** | **`trex_v8_3_08_tibia_metatarsus_pair.stl`** | `4` | `109.6 × 136.5 × 6.4` | `13.53` | `0.78` | **`0.00%`** | **`100.0%`** | **GATE 2 — PLA White · NO supports.** `L + R` tibia (`72.49 mm`) + metatarsus (`40.33 mm`). `4` walls, `25%` gyroid. |
| **6** | **`trex_v8_3_07_thighs_pair.stl`** | `2` | `117.0 × 84.6 × 15.0` | `29.15` | `1.68` | `3.08%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** Flush-outboard sculpted femurs (`2,073.3 mm²`/thigh) w/ `Ø8.2 mm` axle bore & `4× M3` `Ø14.0 mm` bull-gear PCD. `4–5` walls, `25%` gyroid. |
| **7** | **`trex_v8_3_10_feet_pair.stl`** | `4` | `126.7 × 115.0 × 34.8` | `42.26` | `2.49` | `2.40%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** `2× foot_hub` + `2× toe_rack` (`6,062.1 mm²` bed). Test `M3` toe hinge (`-18°/+14°`) & dorsal micro-band immediately. |
| **8** | **`trex_v8_3_12_belly_tray.stl`** | `1` | `122.0 × 58.0 × 18.2` | `30.53` | `1.77` | `2.14%` | **`100.0%`** | **GATE 2 — PLA White · NO supports.** Tapered `22°` ventral-keel vented LiPo/UBEC cassette (`5,980.9 mm²` bed). Verify `2S 1500mAh LiPo` fit in `102 × 40 mm` bay. |
| **9** | `trex_v8_3_04_chassis_core.stl` | `1` | `170.0 × 84.0 × 88.0` | `217.44` | `12.45` | `15.10%` | `83.3%` | **STAGE 3 — PLA White + White Support PLA interface.** `4–5` walls, `25%` gyroid. **Enable Tree Supports (Auto, Build Plate Only) + Support PLA interface** (`0 mm` top Z-distance) under servo-bay ceilings & sump overhangs. |
| **10** | `trex_v8_3_03_neck_pack.stl` | `4` | `60.0 × 128.3 × 66.2` | `51.57` | `3.13` | `15.74%` | `83.3%` | **STAGE 4 — PLA White + White Support PLA interface.** `4`-collar S-curve neck (`neck_0..3`). **Enable Tree Supports (Auto, Build Plate Only) + Support PLA interface** under dorsal hoods; keep `Ø3.6 mm` Bowden & `Ø10.6 mm` wire bores clear! |
| **11** | **`trex_v8_3_01_skull_upper.stl`** | `1` | `52.4 × 73.9 × 126.6` | `63.16` | `4.02` | `8.19%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `5 mm` outer brim)*. Pre-oriented **upright on bilateral flat occiput pads** (`664.4 mm²` bed, snout pointing `+Z`) for crisp teeth & fenestrae! |
| **12** | **`trex_v8_3_02_jaw_lower.stl`** | `1` | `105.2 × 61.7 × 23.9` | `22.21` | `1.33` | `9.14%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports.** Flat ventral mandible (`1,936.1 mm²` bed) with rear 4-bar Bowden crank lug (`Ø2.2 mm` bore). |
| **13** | **`trex_v8_3_05_torso_ribs_L_R.stl`** | `2` | `139.0 × 183.7 × 53.8` | `73.18` | `4.29` | `6.71%` | **`100.0%`** | **STAGE 4 — PLA White (or Orange accent) · NO supports.** `52°` self-supporting teardrop V-keel ribs (`1,429.1 mm²` bed). Prints clean flat on bed! |
| **14** | **`trex_v8_3_11_tail_segments.stl`** | `11` | `198.0 × 143.9 × 44.3` | `107.90` | `6.18` | `6.91%` | **`100.0%`** | **STAGE 4 — PLA White · NO supports** *(optional `4 mm` brim on small tip segments, min `161.0 mm²` bed)*. `11` open-truss tapering vertebrae (`356.7 mm` total tail). |
| **15** | **`trex_v8_3_06_forearms_pair.stl`** | `2` | `90.8 × 28.4 × 13.5` | `4.27` | `0.29` | `5.28%` | **`100.0%`** | **STAGE 4 — PLA White or Orange · NO supports.** `L + R` pendulum-sway forearms (`258.6 mm²`/arm). |
| **TOTAL** | **`15` Printable Plates** | **`53`** | **All `≤ 198.04 mm`** | **`742.05 g`** | **`43.61 h`** | — | **`13/15` @ `100%`** | **Est. Filament:** `~690 g` PLA White + `~52 g` PLA Orange + `~25 g` Support PLA (`~$15–$18 USD`) |

### Support Strategy Summary (Only 2 of 15 Plates Need Supports!)
- **`03_neck_pack.stl` (`15.74%` OH45) & `04_chassis_core.stl` (`15.10%` OH45):**
  - Enable **Tree (Auto)**, **On Build Plate Only**, threshold angle **`30°`**.
  - Assign **White Support PLA** to **Support/Raft Interface** (`2` top interface layers, `0.0 mm` top Z-distance, `0.0 mm` interface spacing) so servo-bay ceilings and cervical hoods peel cleanly with zero scar tissue.
- **All Other 13 Plates (`00`, `01`, `02`, `05`, `06`, `07`, `08`, `09`, `10`, `11`, `12`, `13`, `14`):**
  - **`100.0%` DFM — Support-Free!** Keep **Supports OFF** in Bambu Studio. Add a `4–5 mm` outer brim only if your PEI sheet needs extra adhesion on tall/small pieces (`01_skull_upper` or `11_tail_segments` tip).

---

## 2. First-Print `varA / varB / varC` Coupon Protocol (`trex_v8_3_00_coupon_varABC.stl`)

Before slicing Stage 2–4, print **`trex_v8_3_00_coupon_varABC.stl`** (`17.26 g`, `1.03 h`, `0.20 mm` layer height, `3` walls) and verify with digital calipers:
1. **`608ZZ` Bearing Press-Fit Seat (`Ø22.25 mm` nominal):** Bearing must press in firmly by thumb pressure with zero radial slop and no outer-race cracking.
2. **`Ø8.2 mm` Hip Axle & `Ø6.2 mm` Pinion Clearances:** `Ø8.0 mm` and `Ø6.0 mm` steel shafts must spin freely with zero bind.
3. **`M3` Linkage & Fastener Bores (`varA` tight / `varB` nominal `Ø3.4–3.5 mm` / `varC` loose):** Select which clearance matches your filament's real XY shrinkage; if `varB` binds on an `M3` bolt, apply **`+0.05 mm` XY Hole Compensation** in Bambu Studio before printing Plates `04`, `07`, `08`, `09`, and `14`.
4. **Log Results:** Record filament brand, nozzle temp, and caliper readings in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md).

---

## 3. Complete RC Electronics & Mechanical Hardware BOM (`320.4 g` Payload)

### A. RC Servos, Power & Radio Electronics
| Qty | Component | Spec / Role in `v8.3` | Est. Mass (`g`) | Mounting Location |
| :---: | :--- | :--- | :---: | :--- |
| **2** | **`DS3218MG`** Digital Servo | `20 kg·cm`, `25T` metal spline (`10.0 mm` spline offset) — Left & Right 2:1 Hip Drive (`CH0`, `CH1`) | `120.0` | Rear-stacked `chassis_core` pockets (`X = -49.0 mm, Y = ±19.7 mm, Z = -6.0 mm`) |
| **1** | **`MG996R`** Metal-Gear Servo | `10 kg·cm` — Neck Yaw / Counter-Sway (`CH2`) | `55.0` | Forward dorsal `chassis_core` bay (`X = +44.0 mm, Y = 0.0 mm, Z = +10.0 mm`) |
| **2** | **`MG90S`** Micro Metal-Gear Servo | `1×` Chest Bowden Jaw Actuator (`CH3`, `13.4 g`) + `1×` Auxiliary Neck Pitch / Optional Active Toe-Curl (`CH4`) | `13.4` *(chest)* | Chest bay (`X = +59.5 mm, Y = 0.0 mm, Z = -21.0 mm`) + optional neck/calf mount |
| **1** | **`2S 1500mAh LiPo`** Battery | `7.4 V`, `≥25C`, `≤75 × 36 × 22 mm`, `XT30/XT60` | `90.0` | Removable vented `12_belly_tray` (`102 × 40 × 16.5 mm` pocket) |
| **1** | **`6V 8A–10A UBEC`** + `10A` Fuse | Dedicated high-current servo bus + `1000–2200 µF 16V` low-ESR buffer cap (Star-Ground!) | `14.0` | Inside `12_belly_tray` behind LiPo (vented over `6×` bottom cooling slots) |
| **1** | **`Lemon Rx` (`LM0080`) + `Spektrum DX8`** | `DSMX` receiver (`SBUS` or `PPM/PWM` out) bound to Spektrum DX8 transmitter | `8.0` | Upper torso electronics bay / `12_belly_tray` front |
| **1** | **`ESP32` (or `RP2040`) + `PCA9685`** *(Mode B)* | Runs [`trex_v8_3_fluid_gait.py`](../worker_ralph/firmware/trex_v8_3_fluid_gait.py) (`50 Hz`, `500–2500 µs` I²C PWM) | — *(optional)* | Upper torso electronics bay (skip for Mode A direct DX8 bench puppetry) |

### B. Drivetrain, Bearings, Shafts & Fasteners
| Qty | Mechanical Hardware | Exact `v8.3` Spec & Usage |
| :---: | :--- | :--- |
| **4** | **`608ZZ` Bearings** (`8 × 22 × 7 mm`) | `2×` inboard in `chassis_core` (`X = -12.0, Z = -6.0`), `2×` outboard in `14_gearbox_cheeks` (`Ø22.25 × 3.2 mm` counterbore) |
| **1** | **`Ø8.0 × 195 mm` Precision Steel Hip Axle** | Spans `chassis_core` → `thigh_l/r` → `24T bull_gear` → `14_gearbox_cheeks` (`Ø8.2 mm` clearance bores) + **`2× M8` shaft collars / E-clips** at `Y = ±94.0 mm` |
| **2** | **`Ø6.0 mm` Steel Pinion Shafts + `25T` Couplers** | Connects `DS3218MG` splines (`X = -39.0, Z = -6.0`) to `12T` pinions & outboard cheek `Ø6.2 mm` bores + **`2× Ø6 mm` collars / E-clips** |
| **2** | **`M3 × 200 mm` Full-Width Threaded Tie-Rods** | Passes straight L-to-R (`Y = -94..+94 mm`) through `14_gearbox_cheeks` & `chassis_core` at `X = -71.5 mm, Z = +6.0 & -18.0 mm` |
| **4** | **`M3` Nyloc Nuts + `4× M3` Flat Washers** | Clamps `14_gearbox_cheeks` externally at `Y = ±94.0 mm` in pure compression on the `2× M3 × 200 mm` tie-rods |
| **6** | **Printed `M3` Spacer Sleeves (on Plate `09`)** | **`4× 5.0 mm` + `2× 4.0 mm`** (`Ø6.2 mm` OD / `Ø3.4 mm` ID) breakaway sprue on `trex_v8_3_09_c07arex_linkages_plate.stl` — bridges single-shear Y-gaps at **`K_lug` (`5.1 mm`), `Heel A` (`5.1 mm`), and `F_rear` (`4.1 mm`)** |
| **8** | **`M3 × 16–20 mm` SHCS + `M3` Nyloc Nuts** | Bolts `24T` bull gears to `thigh_l/r` (`4×` per side on `Ø14.0 mm` PCD) |
| **20+** | **`M3 × 12–25 mm` SHCS + `M3` Nyloc Nuts** | `@c07arex` triple-parallelogram leg pivots, grounded `hip_crank` anchor to `link_boss (-28, +14)`, neck/tail spine hinges, toe hinges (`M3 × 25 mm`), ribs, and `4× M3 × 8 mm` belly-tray bolts |
| **8** | **`M3 × 10 mm` SHCS + `M2 × 8 mm` Screws** | `DS3218MG` & `MG996R` mounting ears (`M3`), `MG90S` chest ears (`M2`) |
| **1** | **Bowden Kit + Micro-Bands** | `Ø3.0–3.2 mm` OD PTFE tube (`2.0 mm` ID) + `Ø0.8–1.0 mm` spring-steel wire for chest-to-jaw drive; `4×` `1.5–2.0 mm` silicone orthodontic bands for dorsal toe return |

*(Hardware mass subtotal verified in `trex_v8_3_metrics.json`: `120.0 + 55.0 + 13.4 + 90.0 + 22.0 + 20.0 = 320.4 g`.)*

---

## 4. Key Mechanical Assembly Steps (`v8.3` Specifics)

1. **Hip 2:1 Spur Gearbox & Outboard Cheek Clamping (`Plates 04, 07, 13, 14`):**
   - Mount both `DS3218MG` servos in `chassis_core` (`X = -49.0 mm, Y = ±19.7 mm, Z = -6.0 mm`); their `10.0 mm` forward spline offset aligns coaxially with the `X = -39.0 mm` pinion bore.
   - Bolt each `24T` bull gear to `thigh_l/r` via the `4× M3` `Ø14.0 mm` PCD. Mount each `12T` pinion with its **`Ø12.4 × 4.0 mm` raised hub boss facing INBOARD (`|Y| = [77, 81] mm`)**.
   - Seat `14_gearbox_cheeks` onto the `Ø8 × 195 mm` hip axle (into outboard `608ZZ`) and `Ø6 mm` pinion shafts (`27.0 mm` exact CD). Thread the **`2× M3 × 200 mm` tie-rods** straight L-to-R through `X = -71.5 mm, Z = +6.0 & -18.0 mm`, fit washers + external `M3` nyloc nuts at `Y = ±94.0 mm`, and lock shafts with `M8` / `Ø6 mm` collars.
2. **`@c07arex` Triple-Parallelogram Legs & Printed `M3` Spacer Sleeves (`Plates 07, 08, 09, 10`):**
   - Snap the **`6×` printed `M3` spacer sleeves** (`4× 5.0 mm`, `2× 4.0 mm`) off the breakaway sprue on Plate `09`.
   - Ground the stationary `hip_crank_l/r` anti-rotation tab directly to `chassis_core`'s `link_boss` (`X = -28.0 mm, Z = +14.0 mm`) with an `M3` bolt so the crank stays locked to chassis pitch while the femur rotates freely around the hip axle.
   - Stack the parallel linkages in exact Y-plane order (`metatarsus` → `tibia` → `femur` → `bellcranks` → `para_links` → `upper_pushrod` → `hip_crank`), inserting the `5.0 mm` sleeves at **`K_lug`** & **`Heel A`** and the `4.0 mm` sleeves at **`F_rear`** so every single-shear M3 pivot is rigidly supported with zero twist.
   - Rig `10_feet_pair` with `M3 × 25 mm` toe-hinge bolts (backed off `1/4` turn) and symmetrical dorsal micro-bands across the `Y = ±8.8 mm` eyelets.
3. **Bowden Jaw Pushrod, 4-Collar Neck & 11-Segment Tail (`Plates 01, 02, 03, 11`):**
   - Route `Ø3.0–3.2 mm` PTFE tube from the chest `MG90S` exit slot (`X = +69.5 mm`) through the **`Ø3.6 mm` dorsal Bowden bore** in `neck_0..3` (`Plate 03`) and anchor to the rear occiput of `skull_upper`; connect the inner steel wire to `jaw_lower`'s rear 4-bar crank lug (`Ø2.2 mm`). Route servo wires separately through the lower `Ø10.6 mm` Dupont bore.
   - Assemble `tail_0..10` (`Plate 11`, `356.7 mm` total) with `M3` vertical hinge pins so the tail swings freely for Bishop 2021 lateral counter-rotation.

---

## 5. Firmware Flashing, Spektrum DX8 Mixing & Pre-Walk Bench Checklist

1. **Verify Firmware on Desktop First:**
   ```bash
   product_studio/.venv/bin/python worker_ralph/firmware/trex_v8_3_fluid_gait.py
   ```
   Confirms `24/24` frames within `500–2500 µs`, `0` NaNs, `10/24` double-support overlap, zero-skate `-3.0 mm/frame` stance lock, `0.36–0.52°` gaze-stabilized skull pitch p2p, and Spektrum `SBUS/PPM` mixing.
2. **Deploy to ESP32 + PCA9685 (MicroPython):**
   - Copy [`worker_ralph/firmware/trex_v8_3_fluid_gait.py`](../worker_ralph/firmware/trex_v8_3_fluid_gait.py) to the ESP32 filesystem.
   - Wire PCA9685 (`50 Hz`, `500–2500 µs`): `CH0` `hip_drive_l` (`DS3218MG`), `CH1` `hip_drive_r` (`DS3218MG`), `CH2` `neck_yaw_sway` (`MG996R`), `CH3` `jaw_bowden` (`MG90S`), `CH4` `neck_pitch_aux` (`MG90S`), plus optional `CH5–CH10` for active knee/toe/tail rigs.
   - **Star-Ground Power Rule:** Power PCA9685 `V+` exclusively from the **`6V 8A–10A UBEC`** (`10A` fuse + `1000–2200 µF` cap), sharing only GND with the ESP32 and Lemon Rx.
3. **Spektrum DX8 / Lemon Rx Control Map:**
   - **Throttle (`CH1`):** Forward/reverse walk cadence (`0.30–0.95 Hz`) & stride scaling.
   - **Steering (`CH2`):** Differential L/R stride turn + neck/tail yaw bias.
   - **Jaw (`CH5`):** Smooth blend from `±2.5°` breathing to `38°` full roar.
   - **Safety Switch (`Sw-H` / `CH6`):** Instant pose-freeze interlock (`1500 µs` neutral stance).
4. **Pre-Walk Bench Checklist:**
   - Center all servos to **`1500 µs`** *before* fastening `12T` pinions or horns.
   - Perform a **30-second suspended hanging walk test** (dorsal cord) to verify `2:1` gear mesh, zero cheek/linkage rub, smooth Bowden jaw stroke, and `Sw-H` instant freeze.
   - Log physical print mass, coupon calipers, and first walk video in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) before promoting status from **`UNTESTED`**.
