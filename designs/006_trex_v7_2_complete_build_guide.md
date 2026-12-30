# Design #006 Flagship Build & Rigging Guide — Bench-Ready Skeletal T-Rex `v7.2`

- **Parent Spec:** [`006_animatronic_trex_dx8.md`](./006_animatronic_trex_dx8.md)
- **Wiring & Electronics Reference:** [`006_trex_v5_wiring_and_build_guide.md`](./006_trex_v5_wiring_and_build_guide.md) *(Star-Ground `6V 8A–10A UBEC`, `2S LiPo`, `1000–2200 µF` buffer caps, Mode A DX8 direct & Mode B ESP32/RP2040 + PCA9685)*
- **CAD Generator:** [`worker_ralph/cad/build_trex_v7_2_bench_ready.py`](../worker_ralph/cad/build_trex_v7_2_bench_ready.py)
- **Output Plates:** [`outputs/trex_v7_2_bench_ready/`](../outputs/trex_v7_2_bench_ready/) (`15` P1S printable STLs + `trex_v7_2_assembled_walker.stl` + `metrics.json`)
- **Biomechanics Firmware:** [`worker_ralph/firmware/trex_v7_exact_trex_gait.py`](../worker_ralph/firmware/trex_v7_exact_trex_gait.py) *(exact "How T. rex walked" gait, `DUTY = 0.65`, Bishop et al. 2021 tail wag, monotone cubic Hermite toe/MT splines)*
- **Target Printer:** **Bambu Lab P1S** (`256 × 256 × 256 mm` bed, `0.4 mm` nozzle, AMS PLA/PETG + Support PLA)
- **Total Printed Mass / Time:** **`757.73 g`** · **`44.40 h`** *(from `dfm_engine.py`, `0.0 g` drift, `15/15` watertight, `40/40` shells, `0` sealed voids, `0` floating parts, all `≤ 196.07 mm`)*
- **Drivetrain Status:** **`BENCH_READY_WITH_STEEL_SHAFTS`** *(requires physical `Ø8 × 195 mm` steel hip axle + `M8` collars/E-clips, `Ø6 mm` steel pinion shafts + `25T` couplers, `608ZZ` bearings, and `2× M3 × 200 mm` full-width threaded tie-rods + external nyloc nuts)*
- **Print Status:** **`UNTESTED`** *(No physical print or caliper delta has been logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) yet. Print `Plate 00` coupon first before committing full filament!)*

> [!CAUTION]
> **Honest `UNTESTED` Gate:** All 15 plates are digitally verified (`watertight=True`, `0.0000 mm³` negative-cutter overlap, `0.0 g` DFM mass drift, `8/15` plates at `100.0%` DFM), **but zero parts have been physically printed on a Bambu Lab P1S yet.** Always print **Stage 1** (`Plate 00` coupon + `Plate 13` 2:1 gears + `Plate 14` outboard cheeks) first to verify fit with your exact servo batch, `608ZZ` bearings, and `Ø8 mm`/`Ø6 mm` steel shafts before printing the `229.84 g` chassis core.

---

## 1. Exact 15-Plate Bambu Lab P1S Slicing Order (`757.73 g` Total)

Slice in **four gated stages** on Bambu Studio (`0.20 mm` layer height, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle — upgrade `Plate 04`, `Plate 07`, `Plate 13`, and `Plate 14` to **5 walls / 30–35% gyroid PETG or PLA+** for drivetrain stiffness under 2:1 multiplied hip torque).

| Print Order | Plate File (`outputs/trex_v7_2_bench_ready/`) | Shells | BBox (`mm`) | Mass (`g`) | Time (`h`) | DFM | `>45°` OH | Recommended P1S Slicing & Material Notes |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **`trex_v7_2_00_coupon_varABC.stl`** | `1` | `96.0 × 36.0 × 18.0` | `17.26` | `1.03` | **`100.0%`** | `0.76%` | **GATE 1 (PRINT FIRST):** No supports. Caliper-verify `varA/B/C` clearances, `608ZZ` press-fit, and `M3` bores before printing any chassis parts. |
| **2** | **`trex_v7_2_13_hip_gears.stl`** | `4` | `87.7 × 69.7 × 10.0` | `13.45` | `0.79` | **`100.0%`** | **`0.00%`** | **GATE 1:** `2× 12T` pinions + `2× 24T` bull gears. Flat on bed, **0% overhang**, **PETG / PLA+**, `0.16 mm` layers, `5` walls, `100%` infill on teeth, Arachne wall generator. |
| **3** | **`trex_v7_2_14_gearbox_cheeks.stl`** | `2` | `170.2 × 33.2 × 59.6` | `31.81` | `2.01` | **`100.0%`** | **`0.00%`** | **GATE 1:** `L + R` `5.0 mm` outboard gearbox cheeks w/ thickened `9.2 mm` X-web standoff pylon. Flat on bed (`1,875.5 mm²`/cheek), **0% overhang**, **PETG (preferred) or PLA+**, **`5` walls**, `35%` gyroid. Dry-fit `608ZZ` + `27.0 mm` CD mesh with Plate 13! |
| **4** | **`trex_v7_2_10_feet_pair.stl`** | `4` | `131.5 × 107.5 × 30.1` | `40.93` | `2.40` | **`100.0%`** | `2.60%` | **GATE 2:** `2× foot_hub` + `2× toe_rack` (`5,804.1 mm²` bed). No supports needed. Test `M3` toe-hinge swing (`-18°/+22°`) and dorsal micro-band tension immediately. |
| **5** | **`trex_v7_2_12_belly_tray.stl`** | `1` | `122.0 × 58.0 × 25.2` | `37.28` | `2.17` | **`100.0%`** | `0.67%` | **GATE 2:** Removable vented LiPo/UBEC cassette (`6,339.3 mm²` bed). No supports. Verify `2S 1500mAh LiPo` + UBEC fit inside `102.0 × 40.0 mm` basket. |
| **6** | `trex_v7_2_04_chassis_core.stl` | `1` | `170.0 × 84.0 × 98.0` | `229.89` | `13.18` | `83.3%` | `14.95%` | **STAGE 3 (Core):** **PETG / PLA+**, `4–5` walls, `25%` gyroid. Enable **Tree Supports (Auto, Build Plate Only)** + Support PLA interface on servo-bay ceilings. Includes full-width L-to-R `M3` tie-rod through-bores at `X = -71.5 mm`. |
| **7** | `trex_v7_2_07_thighs_pair.stl` | `2` | `144.2 × 85.5 × 33.9` | `58.23` | `3.37` | `83.3%` | `14.05%` | **STAGE 3 (Legs):** **PETG / PLA+**, `4` walls, `25%` gyroid. Tree supports on hip/knee clevises. Contains `Ø8.2 mm` axle bore + `4× M3` `Ø14.0 mm` PCD matching `24T` bull gear. |
| **8** | `trex_v7_2_08_shins_linkages.stl` | `4` | `194.0 × 83.7 × 24.1` | `29.84` | `1.76` | `83.3%` | `16.46%` | **STAGE 3 (Legs):** `2×` digitigrade shins + `2×` `83.0 mm` 4-bar parallel linkage bars. Tree supports + `5 mm` outer brim on slim linkage bars (`110.8 mm²` min bed). |
| **9** | `trex_v7_2_09_ankles_pair.stl` | `2` | `60.0 × 47.8 × 21.4` | `9.74` | `0.63` | **`100.0%`** | `8.23%` | **STAGE 3 (Legs):** `L + R` raised metatarsus/ankle links (`260.3 mm²`/part). No supports required. |
| **10** | `trex_v7_2_03_neck_pack.stl` | `3` | `106.0 × 64.2 × 63.8` | `42.87` | `2.64` | `83.3%` | `14.61%` | **STAGE 4 (Spine):** `neck_0..2` with `v7.2` flat ventral base pads (`273.6 mm²` min bed — up from `102.1 mm²`!). Tree supports for dorsal crests; keep `Ø3.6 mm` Bowden bore clear! |
| **11** | `trex_v7_2_01_skull_upper.stl` | `1` | `117.2 × 68.6 × 46.9` | `48.73` | `2.90` | `83.3%` | `13.13%` | **STAGE 4 (Head):** Sculpted fenestrated cranium. Tree supports (build plate only) + Support PLA interface on tooth tips & orbit arches. |
| **12** | `trex_v7_2_02_jaw_lower.stl` | `1` | `97.6 × 58.9 × 24.5` | `18.69` | `1.14` | `83.3%` | `20.81%` | **STAGE 4 (Head):** Articulated mandible with rear 4-bar crank lug (`X = -11.0 mm`, `Ø2.2 mm` pin bore). Tree supports + `5 mm` brim (`216.6 mm²` bed). |
| **13** | `trex_v7_2_11_tail_segments.stl` | `10` | `196.1 × 123.1 × 41.7` | `91.48` | `5.25` | **`100.0%`** | `5.83%` | **STAGE 4 (Tail):** `10` open truss-beam tail segments (`tail_0..6` windowed, `tail_7..9` solid tip). No supports; optional `4 mm` brim for tip segments (`176.7 mm²` min bed). |
| **14** | `trex_v7_2_05_torso_ribs_L_R.stl` | `2` | `134.9 × 194.3 × 52.7` | `83.26` | `4.84` | `83.3%` | `14.91%` | **STAGE 4 (Armor):** `9`-rib skeletal torso shrouds (`L + R`). Tree supports under rib arches; prints cleanly in contrasting AMS accent color. |
| **15** | `trex_v7_2_06_forearms_pair.stl` | `2` | `90.8 × 28.4 × 13.5` | `4.27` | `0.29` | **`100.0%`** | `5.28%` | **STAGE 4 (Detail):** `v7.2` flush shoulder-to-elbow mounting pads (`258.6 mm²`/arm — up from `73.3 mm²`!). No supports required. |
| **TOTAL** | **`15` Printable Plates** | **`40`** | **All `≤ 196.07 mm`** | **`757.73 g`** | **`44.40 h`** | **`8/15` @ `100%`** | — | **Est. PLA Filament Cost:** `~$15.15 USD` (at `$20/kg`) |

---

## 2. Rear-Stacked `DS3218MG` + `12T:24T` 2:1 Spur Gear + Outboard Cheek Assembly

`v7.2` closes the `27.0 mm` center-distance drivetrain between `chassis_core` (inboard) and the `5.0 mm`-thick outboard gearbox cheek plates (`Plate 14`, reinforced with a **`9.2 mm` X-thick rear standoff tie-web** and clamped in pure compression by full-width L-to-R `M3 × 200 mm` threaded tie-rods).

### Required Drivetrain Hardware (Complete L + R Assembly)
- **2× `DS3218MG`** (`20 kg·cm`, `25T` spline, `10.0 mm` real spline offset from body center)
- **4× `608ZZ` bearings** (`8 × 22 × 7 mm` shielded steel — `2×` inboard in `chassis_core`, `2×` outboard in `gearbox_cheek_l/r`)
- **1× `Ø8.0 × 195 mm` precision steel hip axle shaft** (or `2×` independent `Ø8.0 × 70 mm` stub axles; spans `chassis_core`, `thigh`, `24T bull gear`, and outboard `608ZZ` seat; `Ø8.2 mm` printed clearance bores throughout) + **`2× M8` shaft collars or `8 mm` E-clips** for positive axial shaft retention outside the `Y = ±94.0 mm` cheek faces
- **2× `Ø6.0 mm` steel pinion shafts + `25T`-to-`Ø6 mm` aluminum spline couplers** (`Ø6.2 mm` printed pinion & cheek bores) + **`2× Ø6 mm` shaft collars or E-clips** to prevent axial walk
- **8× `M3 × 16–20 mm` SHCS + locknuts** (`4×`/side — bolts each `24T` bull gear directly to `thigh_l/r` via the matching **`4× M3` on `Ø14.0 mm` PCD** bolt circle)
- **2× `M3 × 200 mm` full-width threaded tie-rods + `4× M3` external nyloc nuts + `4× M3` flat washers** — pass straight L-to-R from `Y = -94.0 mm` to `Y = +94.0 mm` through both `gearbox_cheek` standoffs and `chassis_core`'s full-width through-bores at **`X = -71.5 mm, Z = +6.0 mm & -18.0 mm`**, pre-compressing the thickened `9.2 mm` standoff pylons cleanly without any inboard nut interference
- **8× `M3 × 10 mm` SHCS + brass inserts** (`4×`/side) for the `DS3218MG` mounting ears (`49.6 × 10.0 mm` pitch)

### Step-by-Step Hip Gearbox Assembly
1. **Seat `DS3218MG` Servos at `10 mm` Real Spline Offset:**
   - Slide `DS3218MG` L and R into the rear-stacked `chassis_core` pockets centered at **`X = -49.0 mm, Y = ±19.7 mm, Z = -6.0 mm`**.
   - Because the real `DS3218MG` output spline sits **`10.0 mm` forward** of the servo body center, the spline aligns coaxially with the **`X = -39.0 mm, Z = -6.0 mm`** pinion pass-through bore (`Ø6.4 mm` in `chassis_core`).
   - Fasten the `4×` servo mounting ears (`X = -73.8 mm` & `X = -24.2 mm`, `Z = -1.0 mm` & `Z = -11.0 mm`) and route servo leads forward through the rear wire bay (`X = -20.0 mm`).
2. **Press Inboard & Outboard `608ZZ` Bearings:**
   - Press one `608ZZ` into `chassis_core`'s hip pocket (`X = -12.0 mm, Z = -6.0 mm`, `Ø22.25 × 7.2 mm`).
   - Press the matching outboard `608ZZ` into the **inboard counterbore** of `trex_v7_2_14_gearbox_cheeks.stl` (`Ø22.25 × 3.2 mm`, backed by a `1.8 mm` solid outboard retaining lip).
3. **Bolt `24T` Bull Gear to Thigh (`4× M3` on `Ø14.0 mm` PCD):**
   - Align the `24T` bull gear (`m = 1.5 mm`, `r_pitch = 18.0 mm`, `6.0 mm` face width) against the outer face of `thigh_l/r` on the **`Ø8.2 mm` hip axle** and secure with **`4× M3` bolts** through the `Ø14.0 mm` PCD (`BULL_PCD_RADIUS_MM = 7.0 mm`).
4. **Orient `12T` Pinion Hub Inboard (`|Y| = [77.0, 81.0] mm`):**
   - Mount the `12T` driver pinion (`m = 1.5 mm`, `r_pitch = 9.0 mm`, `GEAR_BACKLASH_MM = 0.24 mm`) on the `Ø6.0 mm` pinion shaft/coupler with its **`Ø12.4 mm × 4.0 mm` raised hub boss facing INBOARD (`|Y| = [77.0, 81.0] mm`)** on **both L and R sides**.
   - Verify both gear outer faces sit flush at **`|Y| = 87.0 mm`** — leaving a clean **`2.0 mm` running clearance** inside the outboard cheek inner wall (`|Y| = 89.0 mm`).
   - Check smooth, bind-free mesh across the exact **`27.0 mm` center distance** (`0.5 × (12 + 24) × 1.5 = 27.0 mm`).
5. **Close, Pre-Compress & Retain the Outboard Gearbox Cheeks (`Plate 14` — `5 walls` PETG/PLA+):**
   - Slide `gearbox_cheek_l` and `gearbox_cheek_r` (`|Y| = [89.0, 94.0] mm`) onto both the `Ø8.0 × 195 mm` hip axle (into the outboard `608ZZ`) and the `Ø6.0 mm` pinion shafts (`Ø6.2 mm` bore).
   - Seat the `2×` thickened (`9.2 mm` X-web) rear standoff pylons (`|Y| = [34.4, 94.0] mm`, `0.4 mm` assembly gap to `chassis_core` outer wall) at **`X = -71.5 mm, Z = +6.0 mm & -18.0 mm`** — cleanly aft of `rod_l/r` (`X = [-33.0, +42.0]`), `rib_l/r` (`X = -63.5`), and the `DS3218MG` rear ear screws (`7.0 mm` vertical clearance).
   - Thread **`2× M3 × 200 mm` continuous threaded rods** straight L-to-R through `gearbox_cheek_r` → `chassis_core` full-width through-bores → `gearbox_cheek_l`, fit `M3` flat washers + **external `M3` nyloc nuts at `Y = ±94.0 mm`**, and tighten evenly so both cheeks are clamped in pure compression with zero axial binding on either shaft.
   - Lock axial shaft position with **`M8` shaft collars / E-clips** on the hip axle and **`Ø6 mm` collars / `25T` coupler set-screws** on the pinion shafts so neither steel shaft can walk axially under gait loads.

---

## 3. Articulated Curling Feet (`Plate 10`) — `M3` Toe-Hinge & Dorsal Micro-Band Tendon Rigging

Each foot on `trex_v7_2_10_feet_pair.stl` consists of `2` watertight parts: **`foot_hub_l/r`** (heel + ankle clevis + dewclaw) and **`toe_rack_l/r`** (3-toe articulated forefoot + claws).

### Geometry & Travel Spec
- **Toe Hinge Axis:** `X = +18.0 mm, Z = +5.5 mm` (`Ø3.4 mm` through-bore across `foot_hub` clevis ears at `Y = ±8.8 mm` and `toe_rack` barrel `Y = [-6.0, +6.0] mm`, `0.40 mm/side` running clearance).
- **Target Articulation Range (`-18° / +22°`):**
  - **`-18°` (Dorsal Curl / Lift-Off):** Toes flex upward smoothly during heel-strike and swing clearance (`compute_auto_toe_curl_deg` peak `-18.0°`).
  - **`0°` (Flat Stance):** All 3 toes + heel pad sit dead-flat on the ground plane (`Z = 0.0 mm`).
  - **`+22°` (Plantar Push-Off):** Toes press down and curl cleanly at terminal stance push-off (`+22.0°` max).

### Step-by-Step Rigging Instructions (Per Foot)
1. **Install `M3` Hinge Pin:**
   - Nest `toe_rack` between the twin `foot_hub` clevis ears at `(X = 18.0, Z = 5.5)`.
   - Pass an **`M3 × 25 mm` SHCS** (or smooth `Ø3.0 mm` dowel pin + E-clip) through the `Ø3.4 mm` bore and secure with an `M3` nyloc nut backed off **`1/4` turn** so `toe_rack` drops freely under its own weight.
2. **Anchor the Dorsal Return Micro-Band Tendons (Dual Symmetrical Loops):**
   - Locate the **two pairs of dorsal tendon eyelets** (`Ø2.4 mm` bores at `Y = ±8.8 mm`):
     - **Rear anchor (on `foot_hub`):** `(X = 11.5 mm, Z = 14.0 mm)`
     - **Front anchor (on `toe_rack`):** `(X = 28.0 mm, Z = 13.0 mm)`
   - Loop a **`1.5–2.0 mm` silicone orthodontic micro-band** (or `Ø1.5 mm` braided elastic shock cord tied with a double overhand knot) between the rear and front eyelets on **both `Y = +8.8 mm` and `Y = -8.8 mm`** sides.
   - *Tuning Check:* Pre-tension the dorsal bands just enough that when the foot lifts off the floor in swing, the toes self-return cleanly toward neutral/`-10°` without lifting the heel during flat stance.
3. **Optional Active Toe-Curl Pull Line (Mode B / `MG90S` Toe-Pitch):**
   - If driving active toe-curl from `toe_pitch_l/r` (`PCA9685 CH6/CH7` in `trex_v7_exact_trex_gait.py`), tie `30–50 lb` braided Dacron/Spectra line to the lateral actuator lug on `toe_rack` (`X = 28.0 mm, Y = ±16.2 mm, Z = 14.5 mm`, `Ø2.2 mm` bore) and route up the shin to the ankle/calf servo horn. Verify full **`-18°` to `+22°`** sweep with zero cord snag before powering on.

---

## 4. `Ø3.6 mm` Bowden-Sheath Jaw Pushrod Routing (`MG90S` → `neck_0..2` → Skull 4-Bar)

In `v7.2`, the jaw actuator (`MG90S`) is recessed horizontally in the **chest** (keeping head inertia low) and drives the lower jaw through a flexible PTFE Bowden pushrod that bends smoothly with neck pitch and yaw.

### Exact Path Coordinates & Clearances
1. **Chest `MG90S` Bay (`chassis_core`):**
   - Mount the `MG90S` horizontally in the chest pocket centered at **`X = +59.5 mm, Y = 0.0 mm, Z = -21.0 mm`** (`25.0 × 23.4 × 13.0 mm` pocket, separated from the `MG996R` neck servo above by a **`3.0 mm` solid septum**). Fasten the `2×` ears (`27.4 mm` Y-pitch) with `M2 × 8 mm` screws.
2. **Front Chest Exit Slot (`chassis_core`):**
   - Feed a **`Ø3.0–3.2 mm` OD PTFE Bowden tube** (`2.0 mm` ID) with **`Ø0.8–1.0 mm` spring-steel music wire** (or `Ø1.2 mm` Sullivan Gold-N-Rod inner cable) upward through the dedicated **`bowden_pushrod_slot`** (`5.0 × 6.0 × 22.0 mm` at `X = +69.5 mm, Y = 0.0 mm, Z = 0.0 mm` — `2.2 mm` clear of the `MG996R` bay and `3.5 mm` above the `MG90S`).
   - Glue or clamp the **rear end of the outer PTFE sheath** at the top of the chest exit slot so the sheath cannot slide when the `MG90S` pushes/pulls.
3. **Dorsal `Ø3.6 mm` Bowden Guides Through `neck_0..2` (`Plate 03`):**
   - Thread the outer PTFE sheath straight through the dedicated **`Ø3.6 mm` dorsal Bowden-sheath clip guide bore** (`Z = +8.2 mm`, `2.1 mm` solid septum above the `Ø10.6 mm` Dupont wire bore) in **`neck_0` → `neck_1` → `neck_2`**.
   - Leave a gentle **`8–12 mm` service arc** across the neck joints so full neck pitch (`-25°..+25°`) and yaw (`±40°`) never kink the PTFE tube.
   - Route the skull/neck servo wires separately through the lower **`Ø10.6 mm` Dupont wire bore** (`Z = -1.0 mm`) so wires never rub the moving pushrod.
4. **Skull 4-Bar Jaw Lug (`Plate 02` `jaw_lower`):**
   - Anchor the **front end of the outer PTFE sheath** to the rear occiput of `skull_upper`.
   - Attach a Z-bend or `M2` EZ-connector on the inner steel pushrod to the **`jaw_lower` rear 4-bar crank lug** (`X = -11.0 mm, Y = 0.0 mm, Z = -0.5 mm`, **`Ø2.2 mm` bore**, offset `13.0 mm` aft of the `X = +2.0 mm, Z = +5.0 mm` jaw pivot).
   - **Calibration:** Center the `MG90S` at `1500 µs` (`0°` closed), tighten the EZ-connector with teeth gently closed (`~1 mm` gap), then sweep `0° → 40°` (`1500 → 1944 µs`) to verify crisp, bind-free roar articulation with zero servo buzz.

---

## 5. Vented Belly Tray (`Plate 12`) & Dual Control Summary

- **Removable Belly Cassette (`trex_v7_2_12_belly_tray.stl`):**
  - Slips into `chassis_core`'s open-bottom sump (`108.0 × 46.0 mm`) with `0.40 mm/side` clearance (`107.2 × 45.2 mm` basket, `102.0 × 40.0 mm` interior bay) and locks flush with **`4× M3 × 8 mm` SHCS** at `(±57.0, ±25.5 mm)`.
  - Six bottom cooling slots (`4.5 × 26.0 mm`) vent the **`6V 8A–10A UBEC`** and **`2S 1500mAh LiPo`**, while the `4×` side strap slots (`14.0 × 3.2 mm`) accept a standard `12 mm` Velcro battery strap and the rear notch (`10.0 × 16.5 × 9.5 mm`) exits the `XT30/XT60` power lead cleanly.
- **Electrical Safety & Power:** Follow the exact **Star-Ground Power Architecture** (`2S LiPo` → `10A Fuse` → `Master Switch` → `6V 8A–10A UBEC` + `1000–2200 µF 16V` low-ESR buffer caps) in [`designs/006_trex_v5_wiring_and_build_guide.md`](./006_trex_v5_wiring_and_build_guide.md). Never power `DS3218MG` servos from a receiver or MCU `5V` pin!
- **Dual Control Modes:**
  - **Mode A — Spektrum DX8 Direct (No Code / Bench Puppetry):** Bind `Lemon Rx LM0080` or `Spektrum AR620` directly to your **Spektrum DX8** using the channel limits, expo, `P-Mix 1` (tail counterbalance), and **`Sw-H` pose-freeze safety switch** documented in [`designs/006_trex_v5_wiring_and_build_guide.md`](./006_trex_v5_wiring_and_build_guide.md#3-dual-control-modes).
  - **Mode B — Autonomous Exact T. rex Gait (`ESP32 / RP2040 + PCA9685`):** Run [`worker_ralph/firmware/trex_v7_exact_trex_gait.py`](../worker_ralph/firmware/trex_v7_exact_trex_gait.py) (`python3 worker_ralph/firmware/trex_v7_exact_trex_gait.py` for desktop 8-frame verification, or import `TrexV7ExactGait` directly in MicroPython):
    - **Bone Ratios:** `TH : SH : MT : TL = 1.13 : 1.26 : 0.70 : 0.58` scaled to `hip_height_mm = 195.0 mm`
    - **Duty Factor:** `DUTY = 0.65` (`65%` stance / `35%` swing, `~30%` double support, `0` airborne frames)
    - **12-Ch PCA9685 Map (`50 Hz`, `500–2500 µs`):** `CH0–1` Hip Pitch L/R (`DS3218MG`), `CH2–3` Knee Pitch L/R (`DS3218MG`), `CH4–5` Ankle Lean L/R (`MG996R`), `CH6–7` Toe Pitch L/R (`MG90S`), `CH8` Tail Yaw (`MG996R`, Bishop et al. 2021 phase peak `0.62`), `CH9` Tail Heave (`MG996R`), `CH10` Neck Pitch (`DS3218MG`), `CH11` Jaw (`MG90S`).
- **Pre-Walk Bench Checklist:**
  1. Center all servos to `1500 µs` **before** bolting on `12T` pinions or CNC horns.
  2. Run a **30-second hanging walk test** (suspended by dorsal spine cord) to verify `2:1` gear mesh, `0` cheek/linkage interference, opposing tail wag, and smooth jaw pushrod stroke.
  3. Log caliper measurements, coupon fit, and first-print photos in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) before any `SHIP` promotion.
