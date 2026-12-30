# Brutal Independent Robotics & Mechanical Critique — Walking T-Rex `v7.0`

- **Auditor Role:** Independent Robotics & Mechanical Engineering Critic (read-only audit; **zero** `.py` CAD files edited)
- **Target Audited:** [build_trex_v7_skeletal.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_skeletal.py) & [outputs/trex_v7_skeletal/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v7_skeletal) (`14` printable STLs + `metrics.json` + `trex_v7_assembled_walker.stl`)
- **Cross-Referenced:** [mech_primitives.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/mech_primitives.py), [006_trex_v7_skeletal_critic.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/reviews/006_trex_v7_skeletal_critic.md), [trex_v7_skeletal_cad_report.md](file:///Users/mileschamberlain/3d-design-p1s/ralph_part3_self_improving/findings/trex_v7_skeletal_cad_report.md)
- **Bottom-Line Verdict:** **DO NOT PRINT `chassis_core` (`206.1 g`, `11.85 h`) OR `hip_gears` AS-IS.** While `v7.0` passes *digital* watertightness (`14/14` WT), DFM checks, and pairwise shell collision (`0.0000 mm³`), it **cannot be physically built into a working walking robot** due to **four P0 mechanical/packaging failures** that only show up when you try to actually put metal shafts, real servos, and torque into it.

---

## Priority Matrix Summary

| Priority | ID | Finding | Location / Coordinates | Impact |
| :---: | :---: | :--- | :--- | :--- |
| **P0** | **F1** | **Floating 2:1 spur-gear load path** (`50.6 mm` cantilever gap, `rod_l` blocking thigh, zero gearbox/bearing support) | `pinion_gear`/`bull_gear` at `Y=[81.0, 87.0]`, `DS3218MG` bay at `Y=[9.0, 30.4]`, `rod_l` at `Y=[74.25, 79.75]` | **Unbuildable drivetrain** — gears spin in mid-air with zero torque path into `thigh` |
| **P0** | **F2** | **Impossible servo-to-pinion & bull-to-thigh coupling + 3-way hip bore mismatch** | `12T` bore `Ø5.2 mm` (no `25T` spline/D-flat); `24T` bore `Ø6.4 mm` (no bolt circle); `chassis` `Ø8.4` vs `thigh` `Ø6.2` vs `bull` `Ø6.4` | **Cannot couple torque** — smooth round PLA bores slip immediately; `8 mm` shaft won't fit thigh/gear |
| **P0** | **F3** | **Internal servo-bay collision (`2,074.8 mm³`)** between `MG996R` and chest `MG90S` + pushrod slot cuts `MG996R` | `MG996R`: `X=[23.2, 64.8], Z=[-11.5, 31.5]`; `MG90S`: `X=[48.0, 74.0], Z=[-26.0, -2.0]` | **Unbuildable chest** — both servos occupy the same physical volume |
| **P0** | **F4** | **103.6 mm unguided jaw pushrod through 3-joint articulating neck** + `DS3218MG` spline offset error | `MG90S` `[61.2, 0.0, 123.3]` → jaw lug `[162.6, 0.0, 144.4]`; `DS3218MG` ears symmetric on `X=-39.0` | Jaw binds/flaps with neck pitch; real `DS3218MG` output shaft is offset ~`10 mm` from body center |
| **P1** | **F5** | **Fragile/unstable print beds (`neck_pack` `102.1 mm²`, `forearms_pair` `73.3 mm²`) + tail bed drop (`-39.4%`)** | `neck_0` `H/W=2.09` (`102.1 mm²`); `arm_l/r` (`73.3 mm²`); `tail` `5,163 → 3,127.8 mm²` | High CoreXY knock-over risk & fragile cosmetic forearms |
| **P2** | **F6** | **`metrics.json` mass drift (`-138.1 g`) + docstring coordinate drift (`X=54.0` vs `X=61.0`)** | Line `1264` (`vol*1.24*0.38` = `562.1 g` vs `700.2 g`); line `21` vs line `489` | Understates filament cost/weight by `19.7%` and misdocuments chest bay by `7.0 mm` |

---

## P0 Findings — Showstoppers (Cannot Be Assembled or Driven)

### F1 — Floating `2:1` Spur-Gear Load Path (`trex_v7_13_hip_gears.stl` at `Y = ±84.0 mm`)
- **What the code actually does ([build_trex_v7_skeletal.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_skeletal.py#L1035-L1068)):**
  - Because `thigh_l` (`Y=[39.25, 73.50]`) and the 4-bar linkage rod `rod_l` (`Y=[74.25, 79.75]`) occupy everything from the chassis cheek (`Y=42.0`) to `Y=79.75`, the `v7.0` author simply shoved BOTH gears outboard to **`gear_y_abs = 84.0` (`Y=[81.00, 87.00] mm`)** so the collision checker would report `0.0000 mm³`.
- **Exact lateral (`+Y`, left side) stackup in body frame:**
  ```
  Rear DS3218MG pocket : X=-39.0, Z=-6.0 | Y=[ 9.00, 30.40]  (width 21.4 mm)
  chassis_core cheek   : X=[-85, +85]    | Y=[-42.00, 42.00] (608ZZ pocket Y=[35.20, 42.40])
  thigh_l hip hub      : X=[-31.5, 26.1] | Y=[39.25, 73.50]  (core hub Y=[42.5, 62.5], muscle to 73.5)
  rod_l (4-bar link)   : X=[-33.0, 14.7] | Y=[74.25, 79.75]  (sweeps Z=[-64.9, +19.0] RIGHT across X=-12 & X=-39!)
  12T pinion_gear_l    : X=[-49.4, -28.6]| Y=[81.00, 87.00]  (6.0 mm thick, 1.25 mm gap past rod_l)
  24T bull_gear_l      : X=[-31.4,   7.4]| Y=[81.00, 87.00]  (6.0 mm thick, 1.25 mm gap past rod_l)
  ```
- **Why this fails physically:**
  1. **`50.6 mm` unsupported cantilever:** Distance from the outer wall of the `DS3218MG` servo pocket (`Y=30.40`) to the inner face of the `12T` pinion (`Y=81.00`) is **`50.6 mm`** (`39.0 mm` outside the chassis cheek). There is **no outer gearbox sideplate**, **no outboard bearing**, and **no shaft** bridging that span. Under `DS3218MG` torque (`~1.96 N·m`, ×2 = `3.92 N·m` at the bull gear), a cantilevered `Ø5–6 mm` shaft will bend/whip, destroy gear tooth center distance (`27.0 mm`), and strip the PLA teeth immediately.
  2. **The 4-bar linkage rod blocks the bull gear from driving the thigh:** `rod_l` sits at `Y=[74.25, 79.75]`, directly **between** `bull_gear_l` (`Y=[81.0, 87.0]`) and `thigh_l` (`Y=[39.25, 73.50]`). Even if you ran a steel shaft at `X=-12.0` from `bull_gear_l` into `thigh_l`, **`rod_l` sweeps straight across `X=-12.0, Z=-6.0`** (`X=[-32.98, 14.66], Z=[-64.94, 18.98]`), so you literally cannot pass a coaxial drive shaft or spacer through `rod_l`!
- **Required Fix:** Put the `2:1` gear stage **inboard or directly on the chassis cheek** (`Y=42–49 mm`) inside a proper double-shear bearing plate/gearbox housing, and move the thigh + 4-bar rod outboard of the gear pair (with the `24T` bull gear bolted directly to the thigh hub face) — OR drop the external spur gears entirely if driving the hip direct with `DS3218MG` + `608ZZ` opposing bearing.

### F2 — Impossible Shaft/Horn Couplings & 3-Way Hip Bore Mismatch
- **`12T` pinion (`build_v7_hip_gears`, lines 529–540):**
  - `m=1.5 mm`, `r_pitch=9.0 mm`, `r_ded ≈ 7.17 mm` (`Ø14.3 mm` root diameter), `thickness=6.0 mm`, `hub_extra_height_mm=0.0`, smooth round **`bore_diameter_mm = 5.2 mm`**.
  - A real `DS3218MG` has a **`25T` output spline (~`Ø5.9–6.0 mm` OD)**. A smooth `Ø5.2 mm` PLA hole is `0.7–0.8 mm` too small, has **zero splines, zero D-flat, zero keyway, and zero pinch clamp**.
  - A standard `25T` CNC round aluminum servo horn has `OD ≈ Ø20–21 mm` and `4× M3` bolts on a **`Ø14.0 mm` bolt circle (`r=7.0 mm`)** — **literally wider than the `12T` pinion's tooth root (`r_ded = 7.17 mm`)**, leaving only **`0.17 mm` edge distance** (unprintable and zero shear strength).
- **`24T` bull gear (`build_v7_hip_gears`, lines 541–549):**
  - Smooth round **`bore_diameter_mm = 6.4 mm`**, `hub_extra_height_mm=0.0`, **zero `4× M3` bolt circle** to match `thigh_l`'s `r=7.0 mm` horn holes (`45°, 135°, 225°, 315°`, lines 663–667), and **zero D-flat / hex / keyway / set-screw boss** to lock onto any shaft. It will free-spin with zero torque transfer.
- **3-Way Mismatched Hip Axle Bores at `(X=-12.0, Z=-6.0)`:**
  - `chassis_core` hip pass-through: **`Ø8.4 mm`** (`r=4.2`, line 485) + `608ZZ` (`8×22×7 mm`) pocket at `Y=[35.2, 42.4]` (only `0.4 mm` overlap with `thigh_l`'s `608ZZ` pocket at `Y=[42.0, 49.2]`).
  - `thigh_l` center bore: **`Ø6.2 mm`** (`r=3.1`, line 654).
  - `bull_gear` center bore: **`Ø6.4 mm`** (`r=3.2`, line 545).
  - **You cannot put a single continuous shaft through an `Ø8.4 mm` bearing bore, a `Ø6.2 mm` thigh bore, and a `Ø6.4 mm` bull gear bore.**

### F3 — Internal `2,074.8 mm³` Servo-Bay Collision Inside `chassis_core`
Because `manifold3d` shell collision only tests *solid parts against each other*, nobody caught that **two negative boolean pockets inside `chassis_core` physically intersect each other**:
- **Front `MG996R` neck/sway bay (line 488):** `mk_box((41.6, 20.6, 43.0), center=(44.0, 0.0, 10.0))`
  → **`X=[23.2, 64.8], Y=[-10.3, 10.3], Z=[-11.5, 31.5]`**
- **Chest `MG90S` jaw-motor bay (line 489):** `mk_box((26.0, 13.0, 24.0), center=(61.0, 0.0, -14.0))`
  → **`X=[48.0, 74.0], Y=[-6.5, 6.5], Z=[-26.0, -2.0]`**
- **Overlap:** **`dX=16.8 mm × dY=13.0 mm × dZ=9.5 mm = 2,074.8 mm³`**! Both servos physically occupy the same cavity.
- **Pushrod slot (line 491):** `mk_box((10.0, 6.0, 14.0), center=(66.0, 0.0, 0.0))` → `X=[61.0, 71.0], Y=[-3.0, 3.0], Z=[-7.0, 7.0]` also cuts `3.8 × 6.0 × 14.0 mm` straight into the front wall of the `MG996R` bay.
- **Required Fix:** Move the `MG90S` forward or lower (below `Z=-15.0` max, or side-mounted outside the `MG996R` width `|Y|>11.0`), and verify **positive keep-out mock-up boxes** for every servo + LiPo + UBEC during the collision sweep.

### F4 — Jaw Pushrod Routing (`103.6 mm` Through Articulating Neck) + `DS3218MG` Spline Offset
1. **Chest `MG90S` to Skull Jaw Lug (`build_v7_chassis_core` & `build_v7_jaw_lower`):**
   - Straight-line distance at default pose (`gait_phase=0.15`): from `MG90S` center `[61.2, 0.0, 123.3] mm` to jaw 4-bar crank lug `(-11.0, 0.0, -0.5)` at `[162.6, 0.0, 144.4] mm` = **`103.6 mm`**.
   - Between them sit **3 articulating neck collar joints** (`neck_0..2`) sharing a single `Ø10.6 mm` wire bore (`Z=-1.0`) that must also carry servo leads. There is **no Bowden cable housing/anchor**, **no guide ferrule**, and **no exit channel** past the `MG996R` bay. Any rigid pushrod will bind on the bore walls or involuntarily snap the jaw open/closed every time the neck pitches or yaws.
2. **Real `DS3218MG` output shaft is NOT centered on its 40 mm body:**
   - The rear servo bays (`X=-39.0, Z=-6.0`, lines 480–481, 507–510) place mounting ears symmetrically at `X=-39.0 ± 24.8` (`49.6 × 10.0 mm` pitch). On a real `DS3218MG` (standard 40.5 × 20 × 40 mm servo), the **output spline is offset ~`10 mm` from the geometric center toward one end** of the body! Mounting a real `DS3218MG` in this bay puts its output shaft around `X ≈ -29 mm` or `-49 mm`, **missing the `X=-39.0 mm` pinion bore by ~`10 mm`**.

---

## P1 Findings — Printability, Strength & Assembly Risks

### F5 — Small Bed Footprints, Tall Aspect Ratios & Fragile Parts
Per-component STL audit of key plates:
- **`trex_v7_03_neck_pack.stl` (`3` parts, `15.5%` `>45°` OH):**
  - `neck_0`: `30.0 × 65.6 × 62.8 mm`, **`bed = 102.1 mm²`**, height/min-width ratio **`H/W = 2.09`** (tall curved hoop on a tiny footprint — high knock-over risk on P1S CoreXY).
  - `neck_1`: `30.0 × 61.6 × 58.0 mm`, `bed = 127.3 mm²`, `H/W = 1.93`.
  - `neck_2`: `30.0 × 57.6 × 53.2 mm`, `bed = 122.7 mm²`, `H/W = 1.77`.
  - *Fix:* Add flat sacrificial landing tabs or enforce `5–8 mm` outer brim + tree supports; better yet, redesign neck hoops with an integrated flat spine base.
- **`trex_v7_06_forearms_pair.stl` (`2` parts, `14.7%` `>45°` OH):**
  - Each arm is `39.2 × 26.7 × 13.3 mm`, `1.81 cm³`, **`bed = 73.3 mm²`** (smallest footprint in the entire kit). Very easy to knock loose on first layer and brittle under handling. Could easily be socketed into `rib_l/r` or printed flat in two halves / with a wider flat mounting pad.
- **`trex_v7_11_tail_segments.stl` (`10` parts, `5.8%` `>45°` OH):**
  - Open-truss cutouts (`tail_0..6`) dropped total plate bed contact by **`-39.4%`** vs `v6.0` (`5,163.0 → 3,127.8 mm²`), with individual segments ranging from `443.6 mm²` (`tail_0`) down to **`176.7 mm²`** (`tail_9`).
  - Frame rails on `tail_0..6` are **`rail_x = 3.90 mm`** and **`rail_z = 4.70 mm`** — actually stiff enough for 3 walls (`~1.26 mm × 2 = 2.52 mm` perimeters + infill), so **truss strength is reasonable** for unloaded tail counterbalance, though the `tail_0` base segment carries the entire cantilever bending moment of `tail_1..9` (`~91.5 g` printed mass).
  - `tail_9` tip is a tiny `25.6 × 14.9 × 7.7 mm` block (`176.7 mm²` bed).
- **Assembly / Blind Fastener Friction:**
  - `trex_v7_04_chassis_core.stl` prints at **`206.1 g` / `11.85 h`** as a single monolithic box (`170 × 84 × 98 mm`) with **`14.6%` `>45°` OH** (flipping `-Z up` gives `2,576.7 mm²` bed and `13.8%` OH). Splitting pelvis/chassis into L/R bolted clamshells would make servo/wiring access 10× easier and slash internal tree supports.

---

## P2 Findings — Documentation & Data Hygiene

### F6 — `metrics.json` Mass Drift & Docstring Coordinate Drift
- **`metrics.json` mass drift (`-138.1 g` / `-19.7%` under-reporting):**
  - [build_trex_v7_skeletal.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_skeletal.py#L1264) uses a hardcoded flat density multiplier: `est_g = round(vol * 1.24 * 0.38, 1)`.
  - Sum of `metrics.json` `volume_cm3` = `1,192.85 cm³` → `est_grams` = **`562.1 g`**.
  - Actual `dfm_engine.py` 3-wall / 15%-infill mass = **`700.2 g`** (a **`+138.1 g` / `+24.6%` error** because thin ribbed/truss parts are mostly solid 3-wall perimeters, not 38% average fill).
- **Docstring coordinate drift (`7.0 mm` error):**
  - Line 21 docstring states chest `MG90S` jaw-motor bay is at **`center=(54.0, 0.0, -14.0)`**.
  - Actual boolean cutter on line 489 places it at **`center=(61.0, 0.0, -14.0)`**.

---

## Concrete Action Plan to Make `v7.1` Physically Buildable
1. **Fix F1 + F2 (Drivetrain):** Either **(a)** build a real double-shear outboard bearing plate with a coaxial `6 mm` steel/hex shaft (`D-flat` / `M3` set-screw hub) inside the chassis-cheek plane (`Y=42–49 mm`), moving `thigh` + `rod` outboard and giving the `24T` bull gear the matching `4× M3` bolt circle (`r=7.0 mm`); OR **(b)** keep the direct-drive `DS3218MG` → `25T` CNC horn → `thigh` (`608ZZ` opposing bearing) for walking reliability and reserve the `2:1` gear stage for a dedicated test rig. Unify the hip shaft bore (`Ø8.0 mm` steel axle + `608ZZ` everywhere, or `Ø6.0 mm` + `686ZZ`).
2. **Fix F3 (Chest Servo Bay):** Separate `MG996R` and `MG90S` keep-out volumes with `≥2.0 mm` wall between them, and add **solid servo/LiPo keep-out mock-up meshes** to the `manifold3d` collision audit!
3. **Fix F4 (Jaw Pushrod + `DS3218MG` Offset):** Model the real `~10 mm` spline offset of a `DS3218MG`, and replace the bare pushrod with a **Bowden cable sheath** anchored at both the chest `MG90S` and skull palate so neck pitch/yaw does not couple into jaw open/close.
4. **Fix F5 + F6 (DFM & Sync):** Add a `5–8 mm` brim + flat base tabs to `neck_pack`, reinforce/flatten `forearms_pair`, update line 21 docstring (`X=61.0`), and pull `dfm_engine.py` mass directly into `metrics.json`.
