# Walking T-Rex Mech `v4.2` — Master Hardware BOM, M3 Fastener Schedule, Spektrum DX8 Wiring & 12-Plate P1S Slicing Guide

- **Topic / Question:** Synthesize the complete, buildable **Walking T-Rex Mech `v4.2`** Hardware BOM, joint-by-joint M3 fastener & bearing schedule, brownout-proof power wiring diagram + Spektrum DX8 6/8-channel mix map, and 12-plate Bambu Lab P1S slicing order grounded in live `v4.2` CAD ([`build_trex_v4_walker.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py)), [`metrics.json`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/metrics.json), [`trex_v4_biped_balance_challenge.md`](file:///home/antigravity/3d-design-p1s/ralph_part2_continuous/findings/trex_v4_biped_balance_challenge.md), [`trex_v3_watertight_check_verify.md`](file:///home/antigravity/3d-design-p1s/ralph_part3_self_improving/findings/trex_v3_watertight_check_verify.md), [`TREX_ANATOMY_AND_MOVEMENT_RULES.md`](file:///home/antigravity/3d-design-p1s/rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md), and [`PRINTER_SPECS.md`](file:///home/antigravity/3d-design-p1s/rules/PRINTER_SPECS.md).
- **Verdict:** `NEW`
- **Novelty Score (0–5):** `4` *(First unified, shop-ready `v4.2` BOM + exact joint stack-up M3 schedule + brownout-hardened DX8 6/8-ch mix guide + 12-plate P1S print plan — AND uncovers **3 new live `v4.2` assembly-blocking CAD defects** directly from [`metrics.json`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/metrics.json) and [`build_trex_v4_walker.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) before filament is burned!)*
- **Decision Impact:** **Ready to order electronics/hardware and print Plate 00 (`coupon_varABC`) + Plates `01, 02, 03, 05, 06, 07, 08, 10` immediately**, while **HOLDING Plates `04`, `09`, and `11` for a quick `v4.2.1` CAD micro-patch** that fixes 3 newly discovered physical assembly defects:
  1. **Plate 04 (`trex_v4_04_chassis_core.stl`) — Sealed LiPo Sump Cavity (`actual_components = 2`):** The `74 × 38 × 20 mm` dropped belly LiPo bay (`comp[1]`, `-56.24 cm³`, `Z = 3..23 mm`) is 100% enclosed inside solid PLA with **zero access hatch** — battery cannot be inserted until a bottom/rear door cutout is added!
  2. **Plate 11 (`trex_v4_11_tail_segments.stl`) — Un-Drilled Rear Tail Ears + Tail-Root Yoke Height Clash:** All 9 rear tail clevises (`seg 0..8`) place ears left/right along `±Y` while the `Ø3.3 mm` `axis="z"` bore cutter slices empty air at `Y = 0` (**zero holes in rear ears!**), AND `tail_seg_0` tongue height (`23.1 mm`) exceeds the chassis rear yoke inner gap (`14.5 mm`) by **`8.6 mm`**.
  3. **Plate 09 (`trex_v4_09_ankles_pair.stl`) — Low Bed Contact (`26.8 mm²`):** The new `-10 mm` inward medial ankle jog lifts the proximal hub off the bed when rotated `±90°`; print with an **`8 mm` outer brim + Tree Supports** (or add a flat side land in `v4.2.1`).

---

## 1. Complete Electronics, Mechanical & Filament BOM (`v4.2`)

All dimensions & weights cross-checked against [`MEMORY.md`](file:///home/antigravity/3d-design-p1s/ralph_part2_continuous/MEMORY.md), [`trex_v4_biped_balance_challenge.md`](file:///home/antigravity/3d-design-p1s/ralph_part2_continuous/findings/trex_v4_biped_balance_challenge.md), and [`trex_v3_servo_mounts_discover.md`](file:///home/antigravity/3d-design-p1s/ralph_part2_continuous/findings/trex_v3_servo_mounts_discover.md). Street prices are typical US hobby/Amazon/AliExpress ranges (`[INFERENCE]` — verify live pricing before checkout `[NEEDS HUMAN CHECK]`).

### 1.1 Electronics & Actuators (6-Channel Recommended Static-Balance Walker Build)

| Item | Qty | Exact Specs & Dimensions (`L × W × H`) | Unit Mass | Est. Unit Price | Line Total | Source / Tag |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **DS3218MG 20kg Digital Servo** (Left & Right Hips: `CH1`, `CH2`) | `2` | `40.0 × 20.0 × 40.5 mm`, `25T` metal spline (`Ø5.9 mm`), `19.0 kg·cm @ 5V` / `21.5 kg·cm @ 6.8V`, stall `2.4–3.2 A` | `60.0 g` | `USD 14.50` | `USD 29.00` | `[VERIFIED SOURCE]` |
| **MG996R Metal-Gear Servo** (`CH3` Hip-Roll Sway + `CH4` Neck Yaw + `CH5` Neck Pitch) | `3`* | `40.7 × 19.7 × 42.9 mm`, `25T` spline, `9.4 kg·cm @ 4.8V` / `11.0 kg·cm @ 6V`, stall `~2.5 A` *(Note: drop to `1–2×` if building 4-ch minimal rig)* | `55.0 g` | `USD 6.50` | `USD 19.50` | `[VERIFIED SOURCE]` |
| **MG90S Micro Metal-Gear Servo** (`CH6` Jaw Roar) | `1` | `22.8 × 12.2 × 28.5 mm`, `20T` spline (`Ø4.9 mm`), `1.8 kg·cm @ 4.8V` / `2.2 kg·cm @ 6V`, stall `~0.7 A` | `13.4 g` | `USD 4.00` | `USD 4.00` | `[VERIFIED SOURCE]` |
| **Lemon Rx LM0080** (6-Ch DSMP/DSMX Receiver) | `1` | `42.0 × 23.0 × 10.0 mm`, `3.5–8.5 V` input, DSMX/DSM2 compatible w/ Spektrum DX8 *(Alt: Spektrum AR620 `32.1×26.4×17.9 mm`, `8 g`, `USD 39.99`)* | `2.3 g` | `USD 19.99` | `USD 19.99` | `[VERIFIED SOURCE]` |
| **Hobbywing / Matek `8A`–`10A` Switching UBEC** *(5V/6V selectable)* | `1` | `~45 × 24 × 14 mm`, `6–26V` (`2S–6S`) input → `5.0V/6.0V` `8A` cont / `12A` burst (**prevents Rx brownout under `8.0–9.6 A` stall!**) *(Alt: `5A UBEC` `USD 11` + `3300 µF` cap `USD 2`)* | `22.0 g` | `USD 16.50` | `USD 16.50` | `[INFERENCE]` |
| **Low-ESR Brownout Glitch Capacitor** (`3300 µF 10V` or `4700 µF 10V`) | `1` | Radial electrolytic (`Ø12.5 × 25 mm`), wired to male JR/Dupont plug on Rx `BIND/BATT` port (mandatory even with `8A UBEC` for spike damping!) | `4.5 g` | `USD 2.50` | `USD 2.50` | `[INFERENCE]` |
| **2S `7.4V` `1500 mAh` LiPo Pack** (`30C+`, `XT30` plug) | `1` | Must fit `<= 72 × 36 × 18 mm` inside dropped belly sump (`74 × 38 × 20 mm` cavity; verify with calipers before buying!) | `90.0 g` | `USD 16.00` | `USD 16.00` | `[NEEDS HUMAN CHECK]` |
| **XT30 Male/Female Pigtails + `15A` Mini Rocker Switch + `16 AWG` Silicone Wire** | `1 set` | Inline main power switch (`20 × 15 mm` snap cutout) + `2S` low-voltage LiPo buzzer alarm (`3.5V/cell` cutoff) | `18.0 g` | `USD 9.50` | `USD 9.50` | `[INFERENCE]` |
| **22 AWG Servo Extensions (`150 mm` & `300 mm`) + `6 mm` Braided PET Wire Loom** | `1 pack` | For internal neck-to-skull `MG90S` umbilical (`45–60 mm` service slack loop) + clean torso routing | `14.0 g` | `USD 8.50` | `USD 8.50` | `[VERIFIED SOURCE]` |
| **Spektrum DX8 Transmitter** *(Already on hand)* | `1` | `DSMX/DSM2` 8-Channel Programmable Radio | *(handheld)* | `USD 0.00` *(owned)* | `USD 0.00` | `[VERIFIED SOURCE]` |

> **Electronics Subtotal (6-Ch Static Walker):** **`USD 125.49`** | **On-Robot Electronics Mass:** **`~449 g`** *(full 6-ch w/ `3× MG996R`)* or **`~339 g`** *(lean 4-ch `1× MG996R` base config; original `v4.1` baseline was `295.7 g`)* `[INFERENCE]`.

### 1.2 Mechanical Hardware, Bearings, Fasteners & Filament

| Item | Qty | Exact Specs & Role | Est. Unit Price | Line Total | Source / Tag |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **25T CNC Aluminum Round Servo Disc Horns (`Ø20 mm`)** | `2` | `4× M3` tapped holes (`14 mm` BCD), drops directly into `v4.2` thigh `Ø20.4 × 6.0 mm` hub recess | `USD 3.50` | `USD 7.00` | `[VERIFIED SOURCE]` |
| **25T CNC Aluminum Dual-Arm Servo Horns (`R = 16–20 mm`)** | `3` | For `CH3` hip-roll sway, `CH4` neck yaw, `CH5` neck pitch (`M2/M3` linkage holes) | `USD 2.50` | `USD 7.50` | `[INFERENCE]` |
| **Outboard Hip Support Bearings (`608ZZ` `8×22×7 mm` or `688ZZ` `8×16×5 mm`)** | `2` | Eliminates single-shear hip spline bending (`0.73–2.68 kg·cm` lateral moment caught by `clever_cedar_27`) | `USD 1.50` | `USD 3.00` | `[INFERENCE]` |
| **Flanged Mini Pivot Bearings (`MF63ZZ` `3×6×2.5 mm`, optional smooth-joint pack)** | `12` | Optional low-friction upgrade for knees (`4×`), ankles (`4×`), and 4-bar linkage cranks (`4×`) after `Ø6.0 mm` ream | `USD 0.65` | `USD 7.80` | `[INFERENCE]` |
| **M3 Stainless SHCS + Nyloc Locknut + Washer Assortment Kit** (`M3×8` to `M3×40`) | `1 kit` | Covers all `~64` M3 joints/mounts + spares (exact per-length breakdown in Section 2) | `USD 14.99` | `USD 14.99` | `[VERIFIED SOURCE]` |
| **M3 PTFE / Nylon Thrust Washers (`3.2 × 7 × 0.5 mm`, 100-pack)** | `1 pack` | Zero-galling plastic-on-plastic spacers inside every clevis joint (`~56` used) | `USD 5.99` | `USD 5.99` | `[INFERENCE]` |
| **M3 × `5.7 mm` Knurled Brass Heat-Set Inserts** (`OD 4.6 mm`, 50-pack) | `1 pack` | For torso rib mounts, chassis servo sleds, `link_boss` anchors, and battery hatch (`Ø4.0–4.2 mm` pilot bore) | `USD 8.99` | `USD 8.99` | `[VERIFIED SOURCE]` |
| **M2 Linkage Hardware (`1.2 mm` Steel Pushrod + M2 Clevises + EZ-Connectors + `0.8 mm` Dyneema)** | `1 pack` | Jaw `MG90S` drive crank (`Ø2.2 mm` bore) + neck pitch/yaw dual tendons (`Ø3.0 mm` PTFE liner bushings) | `USD 9.50` | `USD 9.50` | `[VERIFIED SOURCE]` |
| **Non-Slip Silicone / Rubber Sole Grip Tape (`1.0 mm` thick)** + **Blue Threadlocker (Loctite 242)** | `1 set` | Cut to `v4.2` flat foot soles (`5,683 mm²` total) for hardwood/desk traction + lock 25T hip horn center bolts | `USD 10.50` | `USD 10.50` | `[INFERENCE]` |
| **Filament Consumption (`~725–820 g` incl. supports/purge)** *(Already on hand in AMS)* | `~0.8 kg` | `~440 g` **PLA Orange** (chassis, legs, neck, tail) + `~260 g` **PLA White** (skull, jaw, ribs, claws) + `~40 g` **White Support PLA** (interface only!) | `USD 0.00` *(on hand; ~USD 18 value)* | `USD 0.00` | `[VERIFIED SOURCE]` |

> **Mechanical Hardware Subtotal:** **`USD 75.27`**  
> **COMPLETE BUILD TOTAL (Excl. owned DX8 & filament on hand):** **`USD 200.76`** *(or **`~USD 185`** if using `1× MG996R` minimal 4-ch rig + `5A UBEC` + cap; **`~USD 219`** if buying fresh PLA spools)* `[INFERENCE]`.

---

## 2. Exact M3 Fastener, Locknut & Bearing Schedule (Joint-by-Joint)

Every stack thickness and bore diameter below is verified directly against [`build_trex_v4_walker.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) (`v4.2`). Rule: **always use partial-threaded M3 SHCS or smooth shoulder bolts** on moving joints so threads do not chew through `PLA` bores, and torque M3 Nylocs until zero axial rattle while still pivoting freely under gravity.

| # | Joint / Sub-Assembly | CAD Geometry Stack-Up (`v4.2` Verified) | Bore Dia | Exact Fastener & Qty | Locknut / Insert | Washers / Bearings / Spacers | Assembly Note |
| :-: | :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| **1** | **Jaw Hinge** (`skull` ↔ `jaw`, L & R) | `6.0 mm` skull cheek + `4.8 mm` jaw boss = `10.8 mm` / side | `Ø3.4 mm` | **`2×` `M3 × 18 mm`** *(or `M3×20`)* | `2×` M3 Nyloc | `4×` M3 PTFE washers (`2`/side) | Keep free-moving (`0°–40°` arc); zero thread binding. |
| **2** | **Jaw Actuator Horn** (`MG90S` → `jaw`) | `5.0 mm` jaw crank horn at `(-11, 0, 3.5)` + `MG90S` case ears | `Ø2.2 mm` | **`1×` `M2 × 10 mm`** + `2×` M2×8 case screws | `1×` M2 Nyloc / EZ-conn | `1×` `1.2 mm` steel pushrod (`~40 mm`) | Install `MG90S` longitudinally inside skull OR chest Bowden pull-tendon. |
| **3** | **Skull-to-Neck Pivot** (`skull` yoke ↔ `neck_seg_2`) | `29.5 mm` outer yoke (`20.5 mm` inner gap) vs `5.6 mm` tongue | `Ø3.4 mm` | **`1×` `M3 × 35 mm`** SHCS | `1×` M3 Nyloc | `2×` M3 washers + **`2×` `Ø3.2×Ø8×7.2 mm` spacers** | Spacers center the `5.6 mm` tongue inside the `20.5 mm` yoke gap! |
| **4** | **Neck Collar Pivots** (`seg 0↔1`, `seg 1↔2`) | `14.4 mm` outer rear ears (`6.4 mm` gap) + `5.6 mm` tongue | `Ø3.4 mm` | **`2×` `M3 × 22 mm`** *(or `M3×25`)* | `2×` M3 Nyloc | `4×` M3 PTFE washers *(opt: `4× MF63ZZ`)* | `0.4 mm/side` clearance built in; check smooth S-curve flexion. |
| **5** | **Chassis-to-Neck Base** (`chassis` yoke ↔ `neck_seg_0`) | `31.0 mm` outer yoke (`21.0 mm` gap) vs `14.4 mm` rear ears | `Ø3.4–3.5` | **`1×` `M3 × 40 mm`** SHCS | `1×` M3 Nyloc | `2×` M3 washers + **`2×` `3.0 mm` spacers** | Spacers fill `6.6 mm` lateral clearance between yoke & collar ears. |
| **6** | **Torso Rib Armor** (`rib_L/R` → `chassis_core`) | `6.0 mm` inner rib bar (`X=±48, Z=22`) → `4.0+ mm` chassis wall | `Ø3.5 mm` | **`4×` `M3 × 16 mm`** SHCS (`2`/side) | `4×` M3×5.7 brass inserts | `4×` M3 stainless washers | Heat-set inserts into chassis outer wall (`Ø4.0 mm` pilot) for service removal. |
| **7** | **Forearm Shoulders** (`arm_L/R` → `rib_L/R`) | `9.0 mm` rib shoulder boss + `6.5 mm` arm hub = `15.5 mm` | `Ø3.4–3.5` | **`2×` `M3 × 22 mm`** *(or `M3×25`)* | `2×` M3 Nyloc | `4×` M3 washers | Tighten slightly snug so inward "clapping" arms hold pose (`TR-06`). |
| **8** | **Hip Drive Axles** (`2× DS3218MG` → `thigh_L/R`) | `Ø20.4 × 6 mm` thigh recess + `25T` alu disc + `Ø8.4 mm` chassis boss | `Ø8.4` / `M3` | **`2×` `M3 × 8 mm`** (spline center) + **`8×` `M3 × 10 mm`** (disc→thigh) | Blue Loctite 242 on spline screw | **`2×` 25T Alu Discs** + **`2×` `608ZZ`/`688ZZ`** outboard bearings | **Mandatory:** outboard bearing boss takes lateral bending off servo bushing! |
| **9** | **Servo Case Mounts** (`2× DS3218`, `3× MG996R`) | `~2.5 mm` servo ear + rubber grommet + `4.0 mm` chassis/sled boss | `Ø3.2–3.5` | **`20×` `M3 × 12 mm`** SHCS (`4`/servo) | `20×` M3×5.7 inserts / Nylocs | `20×` M3 washers + servo brass eyelets | Caliper-check actual clone ear spacing (`±0.3 mm` batch drift `[NEEDS HUMAN CHECK]`). |
| **10** | **Knee Pivots** (`thigh_L/R` ↔ `shin_L/R`) | `26.5 mm` thigh clevis (`15.5 mm` gap) + `14.8 mm` shin hub | `Ø3.5 mm` | **`2×` `M3 × 35 mm`** SHCS | `2×` M3 Nyloc | `4×` M3 PTFE washers *(opt: `4× MF63ZZ`)* | `0.35 mm/side` built-in clearance; verify smooth 4-bar sweep before locknut. |
| **11** | **Primary 4-Bar Linkage** (`chassis` `link_boss` ↔ `83 mm` rod ↔ `shin`) | Upper: `link_boss` (`Y=±40`) + `5.5 mm` rod. Lower: `6.5 mm` shin lug + `5.5 mm` rod = `12.0 mm` | `Ø3.5 mm` | **`4×` `M3 × 20 mm`** SHCS *(or `1× M3×100` stud upper + `2× M3×20` lower)* | `2×` M3×5.7 inserts (upper) + `2×` M3 Nyloc (lower) | `10×` M3 PTFE washers *(opt: `4× MF63ZZ`)* | Exact `83.0 mm` pin-to-pin span matches `(-28,14)` to shin crank! |
| **12** | **Stage-2 Ankle-Leveling Rod** (`thigh` mid-bore ↔ `ankle` rear lug) | Thigh `52 mm` through-bore (`L_x-16, L_z+16`) ↔ Ankle rear lug (`12 mm` wide) | `Ø3.5 mm` | **`2×` `M3 × 45 mm`** (thigh) + **`2×` `M3 × 25 mm`** (ankle) | `4×` M3 Nyloc | `8×` M3 PTFE washers + `2×` `~60 mm` M3 pushrod/ball-links | **Closes passive ankle chain** per `clever_cedar_27` Showstopper #2 so legs cannot collapse! |
| **13** | **Upper Ankle / Hock** (`shin_L/R` ↔ `ankle_L/R`) | `21.4 mm` shin clevis (`11.4 mm` gap) + `11.2 mm` ankle hub | `Ø3.5 mm` | **`2×` `M3 × 30 mm`** SHCS | `2×` M3 Nyloc | `4×` M3 PTFE washers *(opt: `4× MF63ZZ`)* | Tight `0.10 mm/side` clearance — lightly wet-sand hub faces for zero bind. |
| **14** | **Lower Ankle** (`ankle_L/R` ↔ `foot_L/R`) | `27.9 mm` foot clevis (`16.9 mm` gap) + `16.4 mm` ankle distal hub | `Ø3.5 mm` | **`2×` `M3 × 35 mm`** SHCS | `2×` M3 Nyloc | `4×` M3 PTFE washers | `0.25 mm/side` clearance; keep foot parallel to sole datum. |
| **15** | **Tail Root** (`chassis` rear Z-yoke ↔ `tail_seg_0`) | `25.5 mm` outer yoke (`14.5 mm` inner gap) vs `23.1 mm` `seg 0` tongue *(HOLD!)* | `Ø3.3–3.5` | **`1×` `M3 × 30 mm`** *(or `M3×35` after `v4.2.1` yoke widening)* | `1×` M3 Nyloc | `2×` M3 PTFE washers | **CAD BLOCKER:** `seg 0` tongue (`23.1 mm`) is `8.6 mm` taller than `14.5 mm` yoke gap! Fix in `v4.2.1` (or trim `4.5 mm` top/bottom). |
| **16** | **Tail Inter-Segments** (`seg 0↔1` through `seg 8↔9`, `9` joints) | Tapering Z-axis clevises (`ear_h`: `seg 0–2` `23.1–19.8 mm`; `seg 3–5` `18.0–14.3 mm`; `seg 6–8` `12.3–7.8 mm`) *(HOLD!)* | `Ø3.3 mm` | **`3×` `M3 × 30 mm`** (`seg 0–2`) + **`3×` `M3 × 25 mm`** (`seg 3–5`) + **`3×` `M3 × 18 mm`** (`seg 6–8`) | `9×` M3 Nyloc | `18×` M3 PTFE washers | **CAD BLOCKER:** `v4.2` rear ears sit at `±Y` while Z-bore cuts empty air at `Y=0`! Rotate rear ears to `±Z` (top/bottom) in `v4.2.1` before slicing Plate 11. |

### Consolidated M3 / M2 Shopping Roll-Up (With ~15% Spares)
- **M3 SHCS:** `M3×8` (`4`), `M3×10` (`10`), `M3×12` (`24`), `M3×16` (`6`), `M3×18/20` (`12`), `M3×22/25` (`12`), `M3×30` (`8`), `M3×35` (`8`), `M3×40/45` (`4`) → **~88 screws total** (1 standard 300-pc M3 stainless SHCS kit covers 100%).
- **M3 Nyloc Locknuts:** `40×` | **M3×5.7 Brass Heat-Set Inserts:** `30×` | **M3 PTFE Washers (`0.5 mm`):** `75×` | **Bearings:** `2× 608ZZ` (or `688ZZ`) mandatory + `12× MF63ZZ` optional.
- **M2 Hardware:** `4× M2×8–10` screws, `2× M2` nylocs, `2× M2` clevises, `1.2 mm` steel pushrod (`300 mm`), `0.8 mm` braided Dyneema (`2 m`).

---

## 3. Brownout-Proof Wiring Diagram & Spektrum DX8 6/8-Channel Mix Map

### 3.1 Electrical Architecture (Eliminates `5A UBEC` Stall Brownout!)

Per [`trex_v4_biped_balance_challenge.md`](file:///home/antigravity/3d-design-p1s/ralph_part2_continuous/findings/trex_v4_biped_balance_challenge.md), normal walking draws `~2.4–3.7 A`, but a single stumble stalling `2× DS3218MG` (`2.4–3.2 A` ea) + `MG996R` (`2.5 A`) + `MG90S` (`0.7 A`) spikes to **`8.0–9.6 A`**, browning out a bare `5A UBEC` and rebooting the `Lemon Rx LM0080`. **Mandatory fix:** run an **`8A–10A` UBEC @ `6.0V`** (or `5A UBEC` + `3300–4700 µF 10V` low-ESR brownout cap) and feed the high-current hip/roll servos from a **dedicated power distribution rail** so high amp surges never pass through the tiny PCB traces of the `Lemon Rx`!

```text
                       [ DROPPED BELLY SUMP (X=+1, Z=-39) ]
  +----------------------+      +--------------+      +-----------------------------+
  | 2S 1500mAh LiPo      |      | XT30 Plug +  |      | 8A-10A Switching UBEC       |
  | 7.4V (30C+, 90g)     |=====>| 15A Rocker   |=====>| Output Jumper = 6.0V        |
  | + 2S Low-Volt Buzzer | 16AWG| Main Switch  | 16AWG| (Alt: 5A UBEC + 3300uF Cap) |
  +----------------------+      +--------------+      +--------------+--------------+
                                                                     |
                        +--------------------------------------------+ (6.0V / GND 16AWG Bus)
                        |                                            |
                        v                                            v
     +-------------------------------------+      +--------------------------------------+
     | HIGH-CURRENT SERVO POWER RAIL       |      | LEMON RX LM0080 (6-Ch DSMX, 2.3g)    |
     | (Soldered Bus Bar / Mini PDB)       |      | [BIND/BATT] <-- 3300uF 10V Low-ESR   |
     |                                     |      |                 Glitch Cap (+ 6V/GND)|
     |  6.0V (+) & COMMON GND (-) DIRECT:  |      |                                      |
     |   * CH1 Left Hip   (DS3218MG, 60g)  |<-----| SIG (Yellow/White) ---> CH1 (THRO/AI)|
     |   * CH2 Right Hip  (DS3218MG, 60g)  |<-----| SIG (Yellow/White) ---> CH2 (AILE)   |
     |   * CH3 Hip Roll   (MG996R,   55g)  |<-----| SIG (Yellow/White) ---> CH3 (ELEV)   |
     |   * CH4 Neck Yaw   (MG996R,   55g)  |<-----| SIG (Yellow/White) ---> CH4 (RUDD)   |
     |   * CH5 Neck Pitch (MG996R,   55g)  |<-----| SIG (Yellow/White) ---> CH5 (GEAR)   |
     +-------------------------------------+      |                                      |
                                                  | 3-WIRE DIRECT (Low Current <=0.7A):  |
        [ INTERNAL NECK UMBILICAL ]               |   * CH6 Jaw Roar (MG90S, 13.4g)      |
        6mm PET Braided Sleeve + 50mm S-Slack ===>|     (6.0V + GND + SIG via CH6 AUX1)  |
        Loop behind Collar 0 (zero cable tug!)    +--------------------------------------+

  CRITICAL GROUND RULE: Servo Power Rail (-) and Lemon Rx (-) MUST share a common ground!
  ANTENNA RULE: Keep LM0080 coaxial aerial tip clear of DS3218MG aluminum cases & LiPo pack.
```

> **Chassis Packaging Note (`v4.2`):** The live `v4.2` `chassis_core` cuts exact pockets for `2× DS3218MG` hips (`X = -12, Y = ±19.5, Z = -6`), `1×` front `MG996R` bay (`X = +46, Y = 0, Z = +10`, `22 × 42 × 42 mm` — check `42.9 mm` `MG996R` body height!), and the dropped belly sump (`74 × 38 × 20 mm`). Mount `CH3` Hip-Roll Sway (`MG996R`) and `CH5` Neck Pitch (`MG996R`) on a removable internal twin-servo bracket inside the open **`122 × 56 × 36 mm` upper electronics bay** (`center = (2, 0, 12)`), keeping all wiring inside the torso spine `[INFERENCE]`.

### 3.2 Exact Spektrum DX8 6-Channel Assignment (+ Optional 8-Channel Expansion)

Model Type on Spektrum DX8: **`ACRO` (Airplane, Normal 1-Ail / 1-Ele / 1-Rud)** so all 6 channels stay clean with **zero hidden heli/swash mixing**, giving full access to **6 Programmable Mixes (`P-Mix 1..6`)**, **Servo Speed**, **Sub-Trim**, **Travel Adjust**, and **Dual Rate / Expo** `[VERIFIED SOURCE]`.

| Rx Channel | DX8 Label | Actuator (`v4.2`) | Primary Stick / Control | Mechanical Throw | DX8 Travel / Endpoint | DX8 Expo & Servo Speed | Biomechanical Rule (`TREX_ANATOMY_AND_MOVEMENT_RULES.md`) |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **`CH1`** | `THRO` *(or `AUX1`)* | **Left Hip Pitch** (`DS3218MG`) | **Left Stick Vert** *(Stride Forward/Back — ratchet spring centered OR Aux-mapped to Right Stick Elev)* | `±16°` stride (`±22°` max) | `L: 45% / R: 45%` *(tune on bench!)* | **Expo `+30%`**; Speed **`0.65–0.75 s`** per half-stride | Target **`0.66–0.78 Hz`** (`1.28–1.50 s` full step — `van Bijlert 2021` & `IMG_5560-5563`!); never rapid toy twitching! |
| **`CH2`** | `AILE` | **Right Hip Pitch** (`DS3218MG`) | **Slave to `CH1` via `P-Mix 1`** (`-100%` anti-phase stride!) + Turn differential | `±16°` anti-phase | `L: 45% / R: 45%` *(Reverse servo as needed)* | **Expo `+30%`**; Speed **`0.65–0.75 s`** | Mirrors `CH1` 180° out of phase for alternating bipedal stride (`>=1` foot always grounded, `Sellers 2017`). |
| **`CH3`** | `ELEV` | **Hip Roll / Lateral Sway** (`MG996R`) | **Master Weight-Shift** (auto-coupled via `P-Mix 2` OR manual Right Stick Ail for static 1-leg pause!) | **`±6.0°`** (`±8°` max on `Y=±26 mm` stance) | `L: 35% / R: 35%` *(hard-stop safe!)* | **Expo `+35%`**; Speed **`0.55 s`** *(leads hip lift!)* | Shifts `Y_com` **`+11.5 mm` INSIDE** planted medial sole (`1.38 kg·cm` req → `SF = 6.8×` on `MG996R`!). |
| **`CH4`** | `RUDD` | **Neck Yaw** (`MG996R`) | **Left Stick Horiz** (`RUDD`) + auto counter-sway (`P-Mix 3`) | **`±35°`** (`±40°` max) | `L: 75% / R: 75%` | **Expo `+35%`**; Speed **`1.2 s`** full throw | Heavy damped predator head tracking; synchronized `±35°` counter-sway adds **`+6.23 mm`** lateral balance margin! |
| **`CH5`** | `GEAR` | **Neck Pitch** (`MG996R` / `DS3218MG`) | **Right Stick Vert** *(or Aux Knob `RK`)* + subtle stride bob (`P-Mix 4`) | **`-22°` to `+20°`** | `U: 60% / D: 65%` | **Expo `+40%`**; Speed **`1.4 s`** full throw | Slow, heavy S-curve neck inertia (`1.0–1.5 s` full throw); never snaps! |
| **`CH6`** | `AUX1` | **Jaw Roar** (`MG90S`) | **3-Pos Switch `F` (`F-Mode`)** or **Aux Knob** | **`0°–5°` idle crack; `40°` MAX hard stop** | **`Closed: 0%` / `Boom: +12%` (`~4°`) / `Roar: +85%` (`40°`)** | **Expo `+30%`**; Speed **`0.8 s`** open / `0.5 s` snap | **Closed-mouth booming (`Riede 2016`):** Pos 0 = closed (`0°`), Pos 1 = **`0–5°` idle boom crack**, Pos 2 = **`40°` max roar** (never bind `MG90S`!). |
| *`CH7`* *(opt 8-ch)* | *`AUX2`* | *Active Tail Sway (`MG90S`/`MG996R`)* | *Slave to `CH3` / `CH4` (`P-Mix 5`)* | *`±35°` wave* | *`70% / 70%`* | *Speed `1.0 s`, `+0.3–0.5 rad` lag* | *Adds `+3.72 mm` lateral sway (`+9.95 mm` combined w/ neck) + authentic `0.66 Hz` tail resonance!* |
| *`CH8`* *(opt 8-ch)* | *`AUX3`* | *Throat-Pouch Boom / Audio Trigger* | *Linked to `CH6` Pos 1 (`0–5°` crack)* | *Micro servo / RC sound switch* | *`0% / 100%`* | *Smooth `1.2 s` swell* | *Low-frequency infrasonic booming (`TR-15`) instead of constant Hollywood roaring.* |

### 3.3 Exact Spektrum DX8 Programmable Mixes (`P-Mix 1..5`) & Bench Calibration Sequence
1. **`P-Mix 1` (Alternating Bipedal Stride):** `Master: CH1 (Left Hip)` → `Slave: CH2 (Right Hip)`, Rate **`-100% / -100%`**, Switch **`ON`** *(one stick drives opposing hip swing cleanly)*.
2. **`P-Mix 2` (Auto Weight-Shift Before Lift):** `Master: CH3 (Hip Roll)` → `Slave: CH1 (Left Hip)` at **`±25%`** (or manual two-stick coordination: lean `CH3` onto stance foot FIRST, then advance `CH1/CH2` stride so CoM is guaranteed over the planted medial sole!).
3. **`P-Mix 3` (Dynamic Turning & Balance Counter-Sway):** `Master: CH4 (Neck Yaw)` → `Slave: CH3 (Hip Roll)` at **`+15%`** (and optional `P-Mix 5` → `CH7 Tail` at **`-35%`**) so turning leans into the stance foot with *T. rex*'s `~2×` hip-driven turning agility (`Snively 2019`).
4. **`P-Mix 4` (Subtle `2×` Stride Head Bob):** `Master: CH1` → `Slave: CH5 (Neck Pitch)` at **`±8%`** for subtle predator head stabilization while stepping.
5. **Mandatory First-Power Bench Rule `[NEEDS HUMAN CHECK]`:** **Remove ALL servo horns first!** Bind `Lemon Rx LM0080` to DX8 (`DSMX`), verify `6.0V` UBEC output with a multimeter, center all trims (`Sub-Trim = 0`), install horns at exact neutral, set **Travel Adjust down to `25%` first**, and slowly walk endpoints up while watching for any PLA clash or current spike (`>3 A` idle = mechanical bind!).

---

## 4. 12-Plate Bambu Lab P1S Slicing Order & AMS Material Plan

Verified against [`PRINTER_SPECS.md`](file:///home/antigravity/3d-design-p1s/rules/PRINTER_SPECS.md) (`256³ mm` bed, `<=240 mm` safe margin, stock `0.4 mm` stainless steel nozzle, Textured PEI `55 °C`, PLA nozzle `215–220 °C`, **TOP GLASS PROPPED OR DOOR CRACKED `<35–40 °C`**) and live `v4.2` [`metrics.json`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/metrics.json).

### 4.1 Global Bambu Studio Rules (Apply to ALL 12 Plates)
- **AMS Slot Mapping:** **Slot 1 = `PLA Orange`** (structural/mech), **Slot 2 = `PLA White`** (bone/armor contrast), **Slot 3 = `White Support PLA`** (**Support/raft interface ONLY** — NEVER Support base, NEVER structural!).
- **Support Interface Settings (when supports are `YES`):** Support type = **`Tree (Auto)`**, Style = `Tree Hybrid`, **`Support/raft base` = Same as object PLA**, **`Support/raft interface` = Slot 3 (`White Support PLA`)**, Top Z distance = **`0.0 mm`**, Bottom Z distance = **`0.0 mm`**, Top interface layers = **`2–3`**, Interface spacing = **`0.0 mm`** (concentric/rectilinear), **Flush Volume `Orange → White` = `550 mm³`** (`500–600 mm³` prevents peach tint!).
- **Filament Budget (All 12 `v4.2` Plates):** Nominal `0.38×` model = **`614.5 g`** (`1,304.11 cm³`); realistic `3–4w + 15–20% Gyroid` FDM estimate (`+18%` thin-wall shell penalty per `clever_cedar_27`) = **`~725 g`** model PLA + **`~75–95 g`** tree supports/purge ≈ **`~800–820 g` total** (~1 spool combined).

### 4.2 Ordered 12-Plate P1S Print Queue (`coupon_varABC` FIRST!)

| Print Order | STL File (`outputs/trex_v4_walker/`) | Parts (`Act/Exp`) | BBox `X×Y×Z` (mm) | Flat Bed (`mm²`) | AMS Color | Layer / Walls / Gyroid | Supports + Brim (`White Support PLA` Interface ONLY) | Est. PLA (`0.38×` / Real) | Live `v4.2` Gate & Action |
| :-: | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| **1 (FIRST!)** | [`trex_v4_00_coupon_varABC.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_00_coupon_varABC.stl) | `1/1` | `96.0×36.0×18.0` | `3,456` | **Orange** | `0.20 mm` / `3w` / `15%` | **NONE** (`0` brim, `0` support) | `10.4 g` / `~12 g` | **GO FIRST!** Test M3 bolt + clevis slip in `varA (0.20)` / `varB (0.30)` / `varC (0.40)` before printing legs! |
| **2** | [`trex_v4_10_feet_pair.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_10_feet_pair.stl) | `2/2` | `192.7×52.0×27.1` | `5,683` | **White** *(or Orange)* | `0.20 mm` / `4w` / `20%` | **NONE** (razor-flat `Z=0` medial soles; `1.9%` OH) | `30.0 g` / `~35 g` | **GO!** Validates `v4.2` blunted hallux claws & ankle clevis fit. |
| **3** | [`trex_v4_07_thighs_pair.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_07_thighs_pair.stl) | `2/2` | `144.2×85.5×38.9` | `2,800` | **Orange** | `0.20 mm` / **`4w`** / **`25%`** | **Tree (Build Plate Only)** + White Support interface for inner horn recess; `0` brim | `74.9 g` / `~88 g` | **GO!** Proud flat armor down (`-90°/+90°`), full-through `52 mm` bore verified! |
| **4** | [`trex_v4_08_shins_linkages.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_08_shins_linkages.stl) | `4/4` | `194.0×83.7×23.8` | `1,904` | **Orange** | `0.20 mm` / **`4w`** / **`25%`** | **Tree (Auto)** + White Support interface under shin clevis ears; `5 mm` brim on `83 mm` rods | `33.0 g` / `~39 g` | **GO!** Both shins mirror-flat (`1,904 mm²`) + exact `83.0 mm` rods! |
| **5** | [`trex_v4_01_skull_upper.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_01_skull_upper.stl) | `1/1` | `115.2×68.8×46.9` | `1,465` | **White** | **`0.16 mm`** / `3w` / `15%` | **Tree (Auto)** + White Support interface for fenestrae/cheek arches (teeth print UP!); `5 mm` brim | `52.4 g` / `~62 g` | **GO!** Inverted onto flat dorsal pad (`1,465 mm²`); blunted `r>=0.55 mm` teeth! |
| **6** | [`trex_v4_02_jaw_lower.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_02_jaw_lower.stl) | `1/1` | `98.4×67.4×25.0` | `288` | **White** | **`0.16 mm`** / `3w` / `15%` | **Tree (Auto)** + White Support interface under rear crossbar & horn; **`6 mm` brim** | `20.3 g` / `~24 g` | **GO!** Single monolithic solid (`1/1`); welded `MG90S` horn crossbar! |
| **7** | [`trex_v4_03_neck_pack.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_03_neck_pack.stl) | `3/3` | `203.5×64.0×29.6` | `112` | **Orange** | `0.20 mm` / `3w` / `15%` | **Tree (Auto)** + White Support interface under clevis tongues/ears; **`6 mm` brim** | `31.7 g` / `~38 g` | **GO!** 3/3 spoked single-piece collars laid flat; verify `112 mm²` contact w/ brim. |
| **8** | [`trex_v4_05_torso_ribs_L_R.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_05_torso_ribs_L_R.stl) | `2/2` | `136.1×190.0×63.9` | `1,165` | **White** *(or Orange)* | `0.20 mm` / `3w` / `15%` | **Tree (Auto)** + White Support interface under arched outer ribs; `5 mm` brim | `70.7 g` / `~83 g` | **GO!** Monolithic `2/2` shells (fixed from `19` shattered pieces in `v4.1`!). |
| **9** | [`trex_v4_06_forearms_pair.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_06_forearms_pair.stl) | `2/2` | `88.4×26.7×13.3` | `147` | **White** | **`0.16 mm`** / `3w` / `20%` | **Tree (Build Plate Only)** under curved elbow/claws + **`6 mm` brim** | `1.7 g` / `~3 g` | **GO!** Smallest fast print (`~15 min`); verifies `TR-06` blunted claws. |
| **10 (HOLD `v4.2.1`)** | [`trex_v4_09_ankles_pair.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_09_ankles_pair.stl) | `2/2` | `98.4×48.0×28.6` | **`26.8` (!)** | **Orange** | `0.20 mm` / **`4w`** / **`25%`** | **Tree (Auto)** + White Support interface + **MANDATORY `8 mm` brim** (jogged hub lifts off bed!) | `12.9 g` / `~16 g` | **CAUTION:** Printable now ONLY with `8 mm` brim + heavy tree supports, or wait for `v4.2.1` flat side land. |
| **11 (HOLD `v4.2.1`)** | [`trex_v4_04_chassis_core.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_04_chassis_core.stl) | **`2/1` (!)** | `172.0×80.0×94.0` | `4,032` | **Orange** | `0.20 mm` / **`5w`** / **`25%`** | **Normal/Tree Supports** + White Support interface for `90°` servo ceilings; `0` brim | `190.9 g` / `~225 g` | **BLOCKED — FIX FIRST (`v4.2.1`):** `74×38×20 mm` LiPo sump is sealed shut (`comp[1]=-56.24 cm³`); cut bottom/rear door + widen tail yoke `14.5→25 mm`! |
| **12 (HOLD `v4.2.1`)** | [`trex_v4_11_tail_segments.stl`](file:///home/antigravity/3d-design-p1s/outputs/trex_v4_walker/trex_v4_11_tail_segments.stl) | `10/10` | `187.3×123.1×41.7` | `4,985` | **Orange** | `0.20 mm` / `3w` / `15%` | **Tree (Auto)** + White Support interface under tongues/ears; `5 mm` brim on small tip `seg 7–9` | `85.6 g` / `~101 g` | **BLOCKED — FIX FIRST (`v4.2.1`):** Rotate `seg 0..8` rear clevis ears from `±Y` to `±Z` so `axis="z"` yaw bolts actually pass through the ears! |

---

## 5. Exact Pre-Assembly Checklist (Before First Powered Walk)
1. **Print Plate 00 (`coupon_varABC`) first** in `PLA Orange` (`215–220 °C`, PEI `55 °C`, top glass propped) and test an actual `M3` bolt + `varA/B/C` slot fit.
2. **Apply `v4.2.1` 3-line CAD patch** to [`build_trex_v4_walker.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) before slicing Plates `04`, `09`, and `11`: *(a)* open bottom/rear hatch into the `74 × 38 × 20 mm` LiPo sump (`actual_components: 2 → 1`), *(b)* rotate `tail_seg` rear clevis ears from `±Y` to `±Z` + widen `chassis` rear tail yoke gap `14.5 → 25.0 mm`, *(c)* add flat print land on `ankle` (`bed_flat_mm2: 26.8 → >=150 mm²`).
3. **Verify closed-chain leg stiffness on bench** with Stage-2 knee-to-ankle parallel rods installed and outboard `608ZZ`/`688ZZ` hip bearings seated before powering `DS3218MG` hips.
4. **Verify `6.0V` UBEC + `3300 µF` cap + `DSMX` failsafe** on bench with horns OFF, then dial DX8 endpoints up from `25%` to target **`0.66–0.78 Hz`** stride, **`+30–40%` Expo**, **`±6°` hip-roll**, **`0–5°` idle boom crack**, and **`40°` max jaw**.
