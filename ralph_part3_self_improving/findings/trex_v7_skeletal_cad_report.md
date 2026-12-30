# T-Rex `v7.0` Cutaway Engineering & Biomechanical Walking CAD Report (`trex_v7_skeletal_cad`)

- **Lane:** Producer (`worker_ralph/`) → Verification Findings (`ralph_part3_self_improving/findings/`)
- **Candidate Script:** [build_trex_v7_skeletal.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_skeletal.py)
- **Baselines Preserved Untouched:** [build_trex_v4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) (`v4.3`), [build_trex_v4_4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_4_walker.py) (`v4.4/v4.5`), [build_trex_v5_motorized.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v5_motorized.py) (`v5.0`), & [build_trex_v6_lifelike.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v6_lifelike.py) (`v6.0`)
- **Output Directory:** [outputs/trex_v7_skeletal/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v7_skeletal) (`14` printable plates + `trex_v7_assembled_walker.stl` + `metrics.json`)
- **Tooling:** `product_studio/.venv/bin/python` (`trimesh` + `manifold3d`, `mech_primitives.make_involute_spur_gear`, `app/dfm_engine.py`, `app/physics_engine.py`)
- **Triple Crown Verdict:** **`PASS (DIGITAL)`** — **`0.0000 mm³`** pairwise collisions across all `37` shells × `7` gait phases (`4,662` pairs, **`0` hits**), **`0.0000 mm³`** across `10/10` spur-gear mesh angles (`12T` vs `24T`, `CD=27.0 mm`), **`0.0000 mm³`** across `-18°..+22°` toe-hinge ROM sweep, **`3/3`** `Ø10.6 mm` neck Dupont wire bores raycast **`OPEN`**, **`20 / 20`** positive bipedal stability (polymer-only AND `+320.4 g` rear-counterweighted real RC/motor/LiPo/UBEC/Rx/bearing/M3 hardware), **`14 / 14`** reloaded STLs watertight (`<= 240 mm`, exact shell counts, `0` floating shells, `0` sealed negative voids).
- **Overall Release Status:** **`DRAFT / READY FOR PHYSICAL PRINT GATE`** (NOT `SHIP` — no physical print logged in `idea-to-print/07_track/TRACKER.md` yet; `8/14` plates flag `oh45 > 12%` for tree supports on organic arches/sockets).

---

## 1. All 4 Cutaway Engineering Upgrades + Exact `"How T. rex walked"` Bone Motion

| # | Upgrade | Part(s) | Exact Implemented Dimensions & Behavior | Verification |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Rear-Stacked Dual Hip-Motor Pelvis + Involute Spur-Gear Reduction** | `trex_v7_04_chassis_core.stl` + **`trex_v7_13_hip_gears.stl`** (`pinion_gear_l/r`, `bull_gear_l/r`) | Shifted dual `DS3218MG` hip servo bays **`27.0 mm` behind** the hip axis (`X = -39.0 mm`, `Z = -6.0 mm`, `41.0 × 21.4 × 41.5 mm` bays, `49.6 × 10.0 mm` ear bores) as a free rear counterweight. Added `rear_motor_boss` (`r=12.6 mm`, `82.0 mm` wide, `Ø6.4 mm` shaft bore). Built true 20° involute **2:1 spur-gear reduction** via `mech_primitives.make_involute_spur_gear()`: `2× 12T` driver pinions (`m=1.5 mm`, `r_pitch=9.0 mm`, `6.0 mm` thick, `Ø5.2 mm` bore) + `2× 24T` driven bull gears (`m=1.5 mm`, `r_pitch=18.0 mm`, `6.0 mm` thick, `Ø6.4 mm` bore), `backlash=0.24 mm`, exact **`27.0 mm` center distance**. Mounted visibly outboard of the 4-bar linkage rods at `Y = ±84.0 mm` (`1.25 mm` axial gap). | **`4/4`** shells, **`100.0%` DFM (`oh45=0.00%`, `oh60=0.00%`)**, **`0.0000 mm³`** across `10/10` mesh angles |
| **2** | **Chest-Mounted `MG90S` Jaw Motor Bay + Skull 4-Bar Lever Crank** | `trex_v7_04_chassis_core.stl`, `trex_v7_01_skull_upper.stl`, `trex_v7_02_jaw_lower.stl` | Recessed compact `MG90S` jaw-motor bay (`26.0 × 13.0 × 24.0 mm` pocket, `27.4 mm` Z-pitch `Ø2.2 mm` ear bores, vertical pushrod slot) into the forward lower chest (`center=(61.0, 0.0, -14.0)`), keeping heavy motor mass out of the skull. Retained lightened skull palate & internal **4-bar jaw lever lug** (`(-11.0, 0.0, -0.5)`, `Ø2.2 mm` pin bore) ready for the forward pushrod. | `chassis_core` **`1/1`** reloaded watertight shell, `0` sealed voids, **`0.0000 mm³`** jaw clearance |
| **3** | **Open Truss-Beam Tapering Tail** | `trex_v7_11_tail_segments.stl` (`tail_0..9`) | Carved crisp lateral through-carved rectangular truss lightening windows (`win_x = max(5.5, seg_len - 7.8)`, `win_z = max(5.2, h_z - 9.4)`) through `tail_0..6`, plus twin oval corner relief cutouts on `tail_0..4` (Y-axis through-hole → vertical Z on bed for zero supports!). | **`10/10`** watertight shells, **`100.0%` DFM**, `oh45` dropped **`7.95% → 5.83%`**, mass `93.1 g → 91.5 g`, **`0.0000 mm³`** joint clearance |
| **4** | **Exact `"How T. rex walked"` Bone-Movement Kinematics** | `assemble_v7_walker`, `build_posed_parts`, `DEFAULT_V7_PARAMS` | Stored exact real *T. rex* constants (`TH:SH:MT:TL = 1.13:1.26:0.70:0.58`, `duty_factor = 0.65`, `com_forward_ratio = 0.196`, `PITCH` & `LEAN` splines). Upgraded tail lateral wag to **`Bishop et al. 2021` `cos(2π * (ph - 0.62))`** (`sway = (3.4 + 2.4*f) * cos(2π*(ph - 0.62) - 0.14*i)`), tail vertical heave to **`cos(4π * ph - 0.6)`**, and neck head-bob to **`cos(4π * ph - 1.2)`**. Preserved articulated curling toes (`trex_v7_10_feet_pair.stl`, `M3` knuckle, `0.4 mm/side` clearance, dorsal micro-band lugs, `100.0%` DFM), `dino_kimchi` neck hoops (`Ø10.6 mm` wire bore `OPEN`), and vented belly tray (`100.0%` DFM). | **`20 / 20` polymer AND `20 / 20` `+320.4 g` RC `STABLE`** (`ph=0.70` margin **more than doubled** from `+1.66` → **`+3.46 mm`**!) |

*Issues caught & fixed during `v7.0` build & verification:*
1. Initial gear plane `Y = ±68.0` intersected the thigh's outer muscle plate (`Y` up to `73.5`); moving `gear_y_abs` cleanly outboard of the 4-bar linkage rod (`74.25..79.75`) to **`Y = ±84.0 mm`** eliminated all gear-to-thigh overlaps (`1.25 mm` axial gap).
2. Initial `Bishop 2021` tail wave + heave touched at `tail_0..1` (`0.0027 mm³` at `ph=0.00`, `0.0335 mm³` at `ph=0.55`); tapering the base amplitude slightly (`sway = 3.4 + 2.4*f`, `heave = 0.35 + 1.0*f`) brought all `7` phases to **`0.0000 mm³`**.
3. Initial `trex_v7_04_chassis_core.stl` had 2 non-manifold tangent edges (`[-27, ±40..±34, 50]`) after STL reload (`wt=False`); adjusting `rear_motor_boss` from `r=12.0, w=80.0, sections=22` to **`r=12.6, w=82.0, sections=24`** fixed reloaded `wt=True` (`14/14` watertight after reload!) and re-verified `0` chassis hits across all `7` phases.

---

## 2. Pairwise `manifold3d` Collision Audit (`37` Shells × `7` Gait Phases)

| Gait Phase | Body Pitch (°) | Body Roll (°) | Body Bob Z (mm) | `toe_curls` L/R (°) | Shells | Non-WT | Pairs | AABB Cands | Hits (`>1e-4 mm³`) | Overlap (`mm³`) |
| :---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| **`0.00`** | `-4.000` | `+11.744` | `+4.500` | `-18.0 / 0.0` | `37` | `0` | `666` | `47` | **`0`** | **`0.0000`** |
| **`0.15`** *(default)* | `-0.671` | `-0.000` | `-1.391` | `0.0 / 0.0` | `37` | `0` | `666` | `35` | **`0`** | **`0.0000`** |
| **`0.35`** | `-7.329` | `-11.955` | `-1.391` | `0.0 / -9.85` | `37` | `0` | `666` | `52` | **`0`** | **`0.0000`** |
| **`0.55`** | `-1.943` | `-10.940` | `+3.641` | `0.0 / -17.87` | `37` | `0` | `666` | `48` | **`0`** | **`0.0000`** |
| **`0.70`** | `-1.943` | `+7.886` | `-3.641` | `+21.86 / 0.0` | `37` | `0` | `666` | `45` | **`0`** | **`0.0000`** |
| **`0.75`** | `-4.000` | `+10.940` | `-4.500` | `+22.0 / 0.0` | `37` | `0` | `666` | `48` | **`0`** | **`0.0000`** |
| **`0.90`** | `-7.329` | `+12.000` | `+1.391` | `-16.04 / 0.0` | `37` | `0` | `666` | `49` | **`0`** | **`0.0000`** |

- **7-Phase Total:** **`4,662`** pairs checked, **`0` hits**, **`0.0000 mm³`** (re-verified `chassis` vs all shells across all `7` phases after `rear_motor_boss` `12.6 mm` fix → **`0` hits**).
- **Spur-Gear Tooth Mesh Sweep (`12T` vs `24T`, `m=1.5 mm`, `CD=27.0 mm`):** `0.0°`, `7.5°`, `15.0°`, `22.5°`, `30.0°`, `45.0°`, `60.0°`, `90.0°`, `120.0°`, `180.0°` → **ALL `0.0000 mm³` (`0` hits)**.
- **Toe-Hinge ROM Sweep (`foot_hub_l` vs `toe_rack_l`):** `-18.0°`, `-10.0°`, `0.0°`, `+10.0°`, `+22.0°` → **ALL `0.0000 mm³`**.
- **Neck Dupont Wire Bore Raycast (`Ø10.6 mm`, `5` rays `r <= 4.6 mm`, `dfm_engine.raycast_through_bore`):** `neck_0` **`OPEN`**, `neck_1` **`OPEN`**, `neck_2` **`OPEN`**.

---

## 3. `physics_engine.py` Bipedal Stability — ALL `20 / 20` Gait Phases

*(Material: Bambu PLA Basic, `3` walls, `20%` infill. Hardware = **`320.4 g`** rear-counterweighted layout: `2× DS3218MG 60 g` at rear `X=-39.0 mm`, `MG996R 55 g` front torso, `MG90S 13.4 g` chest jaw bay, `2S 1500mAh LiPo 90 g` belly tray, `6V 8A UBEC + Lemon Rx 22 g` rear-mid sump, `2× 608ZZ bearings 10 g`, `M3` hardware/horns `10 g`.)*

| Gait Phase | `toe_curls` L/R (°) | Polymer Margin (`mm`) | Polymer Tip (°) | Polymer Stable? | `+320.4 g` RC Margin (`mm`) | RC Tip (°) | RC Stable? | Support Area (`mm²`) |
| :---: | :---: | ---: | ---: | :---: | ---: | ---: | :---: | ---: |
| `0.00` | `-18.0 / +0.0` | `+15.75` | `+5.4°` | **`True`** | `+15.51` | `+5.5°` | **`True`** | `4,161.5` |
| `0.05` | `-17.9 / +0.0` | `+12.97` | `+4.5°` | **`True`** | `+12.95` | `+4.6°` | **`True`** | `4,161.6` |
| `0.10` | `-4.8 / +0.0` | `+4.86` | `+1.7°` | **`True`** | `+5.10` | `+1.9°` | **`True`** | `4,161.5` |
| `0.15` | `0.0 / 0.0` | `+38.10` | `+13.9°` | **`True`** | **`+42.92`** | **`+15.8°`** | **`True`** | `12,504.5` |
| `0.20` | `0.0 / +21.9` | `+3.34` | `+1.2°` | **`True`** | `+3.60` | `+1.3°` | **`True`** | `4,161.5` |
| `0.25` | `0.0 / +22.0` | `+12.63` | `+4.3°` | **`True`** | `+12.77` | `+4.5°` | **`True`** | `4,161.6` |
| `0.30` | `0.0 / -1.0` | `+15.79` | `+5.4°` | **`True`** | `+15.91` | `+5.5°` | **`True`** | `4,161.5` |
| `0.35` | `0.0 / -9.8` | `+17.43` | `+5.9°` | **`True`** | `+17.63` | `+6.1°` | **`True`** | `4,161.5` |
| `0.40` | `0.0 / -16.0` | `+18.19` | `+6.2°` | **`True`** | `+17.43` | `+6.0°` | **`True`** | `4,161.5` |
| `0.45` | `0.0 / -17.9` | `+17.30` | `+5.9°` | **`True`** | `+16.77` | `+5.8°` | **`True`** | `4,161.5` |
| `0.50` | `0.0 / -18.0` | `+15.97` | `+5.5°` | **`True`** | `+15.66` | `+5.5°` | **`True`** | `4,161.5` |
| `0.55` | `0.0 / -17.9` | `+13.18` | `+4.6°` | **`True`** | `+13.10` | `+4.7°` | **`True`** | `4,161.6` |
| `0.60` | `0.0 / -4.8` | `+5.07` | `+1.8°` | **`True`** | `+5.25` | `+1.9°` | **`True`** | `4,161.5` |
| `0.65` | `0.0 / 0.0` | `+38.23` | `+14.0°` | **`True`** | **`+42.83`** | **`+15.8°`** | **`True`** | `12,504.5` |
| `0.70` | `+21.9 / 0.0` | **`+3.13`** | **`+1.1°`** | **`True`** | **`+3.46`** | **`+1.2°`** | **`True`** | `4,161.5` |
| `0.75` | `+22.0 / 0.0` | `+12.42` | `+4.3°` | **`True`** | `+12.62` | `+4.4°` | **`True`** | `4,161.5` |
| `0.80` | `-1.0 / 0.0` | `+15.58` | `+5.3°` | **`True`** | `+15.76` | `+5.5°` | **`True`** | `4,161.5` |
| `0.85` | `-9.8 / 0.0` | `+17.22` | `+5.8°` | **`True`** | `+17.49` | `+6.0°` | **`True`** | `4,161.5` |
| `0.90` | `-16.0 / 0.0` | `+17.98` | `+6.1°` | **`True`** | `+17.28` | `+6.0°` | **`True`** | `4,161.5` |
| `0.95` | `-17.9 / 0.0` | `+17.09` | `+5.8°` | **`True`** | `+16.62` | `+5.8°` | **`True`** | `4,161.5` |

**Stability Total:** Polymer-only **`20 / 20`**, `+320.4 g` rear-counterweighted hardware **`20 / 20`**.
*(Note: Rear-stacking `DS3218MG` motors behind the hip axis + moving `MG90S` into the chest improved tightest single-support margin at `ph=0.70` from **`+1.66 mm (+0.6°)`** in `v6.0` to **`+3.46 mm (+1.2°)`** in `v7.0` — more than **2×** margin!)*

---

## 4. `dfm_engine.py` Audit — All `14 / 14` Printable P1S Plates (Reloaded STLs)

| Plate File | `overall_pass` | Score (%) | Watertight | `<= 240 mm` | Shells | Float / Voids | `min_bed` (`mm²`) | `oh > 45°` (%) | `oh > 60°` (%) | Printed (`g`) |
| :--- | :---: | ---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| `trex_v7_00_coupon_varABC.stl` | **`True`** | `100.0` | `True` | `True` | `1/1` | `0 / 0` | `3,456.0` | `0.76%` | `0.45%` | `17.3` |
| `trex_v7_01_skull_upper.stl` | `False` | `83.3` | `True` | `True` | `1/1` | `0 / 0` | `1,684.3` | `13.13%` | `8.12%` | `48.7` |
| `trex_v7_02_jaw_lower.stl` | `False` | `83.3` | `True` | `True` | `1/1` | `0 / 0` | `216.6` | `20.81%` | `13.60%` | `18.7` |
| `trex_v7_03_neck_pack.stl` | `False` | `83.3` | `True` | `True` | `3/3` | `0 / 0` | `102.1` | `15.48%` | `11.50%` | `42.5` |
| `trex_v7_04_chassis_core.stl` | `False` | `83.3` | **`True`** | `True` | `1/1` | **`0 / 0`** | `1,728.5` | `14.60%` | `13.90%` | `206.1` |
| `trex_v7_05_torso_ribs_L_R.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `329.8` | `14.91%` | `12.87%` | `83.3` |
| `trex_v7_06_forearms_pair.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `73.3` | `14.68%` | `10.93%` | `3.5` |
| `trex_v7_07_thighs_pair.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `1,378.4` | `14.14%` | `14.09%` | `58.4` |
| `trex_v7_08_shins_linkages.stl` | `False` | `83.3` | `True` | `True` | `4/4` | `0 / 0` | `110.8` | `16.46%` | `16.29%` | `29.8` |
| `trex_v7_09_ankles_pair.stl` | **`True`** | `100.0` | `True` | `True` | `2/2` | `0 / 0` | `260.3` | `8.23%` | `6.32%` | `9.7` |
| `trex_v7_10_feet_pair.stl` | **`True`** | `100.0` | `True` | `True` | **`4/4`** | `0 / 0` | `821.0` | `2.60%` | `1.66%` | `40.9` |
| `trex_v7_11_tail_segments.stl` | **`True`** | `100.0` | `True` | `True` | **`10/10`** | `0 / 0` | `176.7` | **`5.83%`** | **`5.40%`** | `91.5` |
| `trex_v7_12_belly_tray.stl` | **`True`** | `100.0` | `True` | `True` | `1/1` | `0 / 0` | `6,339.3` | `0.67%` | `0.67%` | `37.3` |
| `trex_v7_13_hip_gears.stl` | **`True`** | `100.0` | `True` | `True` | **`4/4`** | `0 / 0` | `213.1` | **`0.00%`** | **`0.00%`** | `12.6` |

- **Assembled showcase:** `93,732` tris, bbox `[627.7, 191.1, 235.0] mm`.
- **Total `dfm_engine` printed mass (PLA, 3 walls, 15% infill):** **`700.2 g`** (`solid_g = 1,479.1 g`; quick `metrics.json` estimate: `~562.1 g`).
- **New 14th Plate (`trex_v7_13_hip_gears.stl`):** **`4/4` watertight shells**, **`0.00%` overhang**, **`100.0%` DFM score**, **`12.6 g`**.

---

## 5. Mandatory Post-Loop Report
- **What I Need / Wish I Had:**
  - Physical test-print fit check on Bambu P1S of `trex_v7_13_hip_gears.stl` (`12T` pinion + `24T` bull gear, `0.24 mm` backlash) to verify smooth hand-turn mesh feel and wear resistance in PLA vs PETG/PLA-CF.
  - Physical fit check of the rear-stacked `DS3218MG` bays (`X=-39.0 mm`), chest `MG90S` jaw-motor bay + forward pushrod linkage to the skull 4-bar crank, `trex_v7_10_feet_pair.stl` (`M3` toe knuckle + micro-bands), and `trex_v7_11_tail_segments.stl` open truss-beam windows.
- **Anything Running Wrong or Out of Sync:**
  - Baselines `v4.3` (`build_trex_v4_walker.py`), `v4.4/v4.5` (`build_trex_v4_4_walker.py`), `v5.0` (`build_trex_v5_motorized.py`), and `v6.0` (`build_trex_v6_lifelike.py`) were all left untouched.
  - `designs/INDEX.md`, `BACKLOG.md`, `TRACKER.md`, and `critic_ralph/reviews/*` were intentionally NOT edited per task boundaries.
  - Independent Critic (`critic_ralph/`) and Website/Hub (`website_ralph/`) have not yet audited/synced `v7.0`.
