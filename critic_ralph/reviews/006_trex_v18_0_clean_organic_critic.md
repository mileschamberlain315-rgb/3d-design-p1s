# Independent Critic Audit — `#006 Adult Apex T-Rex v18.0` (`Clean Organic 6-Segment Spine`)

- **Target CAD:** [`worker_ralph/cad/build_trex_v18_0_clean_organic.py`](../../worker_ralph/cad/build_trex_v18_0_clean_organic.py)
- **Target Outputs:** [`outputs/trex_v18_0_clean_organic/`](../../outputs/trex_v18_0_clean_organic/) ([`preview.png`](../../outputs/trex_v18_0_clean_organic/preview.png), [`audit_v18_0.json`](../../outputs/trex_v18_0_clean_organic/audit_v18_0.json), `15` `.stl` + `15` `.3mf` plates)
- **Auditor:** `critic_ralph` (Independent Critic — strictly read-only on Producer lane)
- **Print Status:** **`UNTESTED`** *(never `SHIP` without a real physical Bambu Lab P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md))*
- **200-Rule Score:** **`84.0 / 100`**
- **Verdict:** **`REVISE`** *(2 P0 defects + major visual-realism P1s queued for Wave 3 Producer `v18.1`)*
- **Confidence:** **`MEDIUM`** *(CAD + independent `trimesh`/`manifold3d`/SVD verification only; zero physical prints yet)*

---

## Executive Summary

`v18.0` achieves a genuine architectural milestone by **completely eliminating the exterior 4-hinge neck yoke, side pushrods, and head tie-bars** (`0` exterior neck linkages), passing all `15/15` P1S DFM plates (`100%` watertight, `0` degenerate triangles, `max_oh45 = 7.63%`, `870.85 g` PLA / `50.93 h`), maintaining `0.000000 mm³` collision at extreme poses, and achieving `< 0.005°` / `< 0.0003 mm` 1:1 telemetry fidelity inside `pose_trex_v18_0` and `build_trex_v18_0_servo_test`.

However, **independent verification and ruthless visual inspection of [`preview.png`](../../outputs/trex_v18_0_clean_organic/preview.png) uncovered two critical P0 defects** and **four high-impact visual/kinematic P1 issues** that MUST be fixed in **`v18.1`**:
1. **P0-1 (Frozen Neck & Tail Servos in `build_trex_v18_0_assembled_at_phase`):** Because `DEFAULT_V18_0_PARAMS` includes `"neck_yaw_deg": 0.0`, `"neck_pitch_deg": 0.0`, and `"tail_yaw_deg": 0.0`, `pose_trex_v18_0`'s `if "neck_yaw_deg" not in (params or {}):` guard is **always False** when called via `build_trex_v18_0_assembled_at_phase`! Every Walk & Run frame in 3D Product Studio (and `audit_v18_0.json`'s `telemetry_sample`) has **`neck_yaw_deg = 0.000°`, `neck_pitch_deg = 0.000°`, and `tail_yaw_deg = 0.000°` frozen solid**.
2. **P0-2 (Internal Neck Tendon Path Blocked by `11.95 mm` of Solid PLA in `04b_neck_swivel_yoke`):** Straight-line tendon routing from `04a_chassis_core` (`X=66.0, Y=±18.0, Z=24.9 mm`) to `neck_seg_0` (`X=103.5, Y=±7.2, Z=15.2 mm`) requires a `16.1°` lateral jog + `14.5°` vertical drop and **pierces `11.95 mm` of solid PLA** inside `04b_neck_swivel_yoke` (`X=83.73 -> 94.87 mm`) with zero chamfered fairlead bores.
3. **P1 Visual & Kinematic Gaps:** Accordion/radiator-fin gaps between `neck_seg_0..5` (`3.20 mm` dorsal / `8.80 mm` ventral open gaps); `180°` sign-inverted phase jump between `tail_seg_0` and `tail_seg_1` (`peak_idx 9 -> 4`); exposed orange leg linkages protruding **`+11.81 mm` to `+20.24 mm`** laterally outside the leg shells; and harsh rectilinear step cliffs at torso-to-neck (`15.33 mm` drop) and torso-to-tail (`25.58 mm` drop) plus exposed rectangular lower `04a_chassis_core`.

---

## Independent Verification Evidence (`trimesh` / `manifold3d` / SVD)

### 1. STL Plate Integrity & DFM (`15 / 15` Reloaded Directly from Disk)
All 15 plates in `outputs/trex_v18_0_clean_organic/*.stl` (plus matching `.3mf` files) were independently loaded with `trimesh.load_mesh(..., process=True)` and audited:
- **Watertight & Outward Winding:** `15 / 15` `is_watertight == True`, `15 / 15` `is_winding_consistent == True`, **`0` degenerate triangles (`area < 1e-10`)** across all 15 plates.
- **Component Counts & Build Volume:** Exact match on all 15 plates (`53` total shells; max extent `232.5 mm <= 240 mm` safe P1S margin).
- **Overhangs & Bed Adhesion:** `max_oh45 = 7.63%` (`11_tail_segments`, `<= 12%` target), `max_oh60 = 5.54%`, `0` sealed voids, `0` floating parts, `min_component_bed_mm2 = 151.1 mm²` (`03_neck_pack`).
- **Mass & Print Time:** Independently summed **`870.85 g`** polymer (`0.00 g` drift vs `audit_v18_0.json`) and **`50.93 h`** P1S print time.
- **Wall Thickness Over Skull `MG90S` Bay:** Independently raycast **`17.862 mm`** solid cranial roof above `Z=35.25` unscaled (`>= 2.0 mm` PASS) and **`2.700 mm`** minimum lateral wall thickness outside the `MG90S` pocket (`>= 2.0 mm` PASS).
- **Through-Bores:** Verified all 6 neck segments (`neck_seg_0..5`) have `0`-hit OPEN wire, Bowden, and bilateral tendon bores (confirming `51/51` OPEN bores).

### 2. Collision Audit at Extreme Poses & Live-Yaw Walk/Run
Independently verified via `trimesh.boolean.intersection(..., engine="manifold")`:
- Bench extreme poses (`neck_yaw=+22/pitch=+16`, `neck_yaw=-22/pitch=-16`, `jaw=38°`, `tail_yaw=+20°`, `l_hip=-28°/r_hip=+25°`): **`0.000000 mm³` (`0` hits)**.
- Live-yaw Walk & Run (`ph = 0.000, 0.250, 0.500, 0.835` via `pose_trex_v18_0`): **`0.000000 mm³` (`0` hits)**.

### 3. 1:1 Telemetry vs. Actual Posed Mesh Verification (SVD Rigid-Transform Recovery)
Across 12 Walk phases, 12 Run phases (via `pose_trex_v18_0`), and extreme `build_trex_v18_0_servo_test` poses, rigid transforms were recovered directly from `raw -> posed` vertices via SVD:

| Telemetry Field | Max Abs Error vs Actual Posed Mesh | Pass (`< 0.01°` / `< 0.01 mm`) |
| :--- | :---: | :---: |
| `body_roll_deg` / `body_pitch_deg` | `0.000493°` / `0.000456°` | **PASS** |
| `body_heave_mm` | `0.000302 mm` | **PASS** |
| `l_hip_deg` / `r_hip_deg` | `0.000477°` / `0.000477°` | **PASS** |
| `l_knee_deg` / `r_knee_deg` | `0.000497°` / `0.000497°` | **PASS** |
| `l_ankle_deg` / `r_ankle_deg` | `0.000480°` / `0.000480°` | **PASS** |
| `l_toe_curl_deg` / `r_toe_curl_deg` | `0.005000°` / `0.005000°` | **PASS** |
| `neck_yaw_deg` / `jaw_deg` / `tail_yaw_deg` | `0.000458°` / `0.000461°` / `0.000466°` | **PASS** |

**HOWEVER — API Comparison (`build_trex_v18_0_assembled_at_phase` vs `pose_trex_v18_0`):**
- `walk` (`12` phases): `assembled_at_phase` outputs `neck_yaw = [0.000, 0.000]`, `neck_pitch = [0.000, 0.000]`, `tail_yaw = [0.000, 0.000]` vs `pose_trex_v18_0` `[-12.410, +12.410]`, `[-1.432, +1.432]`, `[-12.410, +12.410]`.
- `run` (`12` phases): `assembled_at_phase` outputs `neck_yaw = [0.000, 0.000]`, `neck_pitch = [0.000, 0.000]`, `tail_yaw = [0.000, 0.000]` vs `pose_trex_v18_0` `[-15.885, +15.885]`, `[-1.611, +1.611]`, `[-15.389, +15.389]`.

### 4. Phase-Lagged S-Curve Fluidity Audit
- **Neck (`neck_seg_0..5`):** Smooth progressive traveling wave verified (`peak_phase_idx = [3, 3, 4, 4, 5, 6]` across 12 phases; per-segment yaw amplitude `1.03°–1.18°` Walk, `1.35°–1.56°` Run).
- **Tail (`tail_seg_0..10`):** **`180°` sign-inversion bug at `tail_seg_0 -> tail_seg_1`!** `tail_seg_0` peaks at `idx = 9` (`-12.5 * sin(...)`), while `tail_seg_1..10` peak at `[4, 5, 6, 7, 8, 9, 10, 11, 0, 1]` (`+wave_amp * sin(... - 0.52*i)`). That jumps `7/12` of a cycle (`210°`) right at the tail root instead of a smooth `+30°` lag!

---

## Ranked Actionable Findings (P0 / P1 / P2 for Wave 3 Producer `v18.1`)

### P0 — Critical Functional & Mechanical Blockers (MUST FIX)
1. **P0-1: `build_trex_v18_0_assembled_at_phase` Freezes `neck_yaw`, `neck_pitch`, and `tail_yaw` at `0.0°`**
   - **Location:** `worker_ralph/cad/build_trex_v18_0_clean_organic.py` lines `170–172`, `1138–1146`, `1261–1269`.
   - **Root Cause:** `build_trex_v18_0_assembled_at_phase` initializes `p = dict(DEFAULT_V18_0_PARAMS)` (which explicitly contains `"neck_yaw_deg": 0.0`, `"neck_pitch_deg": 0.0`, `"tail_yaw_deg": 0.0`) and passes `p` into `pose_trex_v18_0(params)`. Inside `pose_trex_v18_0`, `if "neck_yaw_deg" not in (params or {}):` evaluates to `False`, permanently overriding gait sway with `0.0°`!
   - **Fix for `v18.1`:** Set `"neck_yaw_deg": None`, `"neck_pitch_deg": None`, `"tail_yaw_deg": None` in `DEFAULT_V18_0_PARAMS`, and check `if p.get("neck_yaw_deg") is None:` (same for `neck_pitch_deg` and `tail_yaw_deg`) in `pose_trex_v18_0`. Re-verify Gate 5 stability with live neck/tail sway active!
2. **P0-2: Internal Neck Pitch Tendon Path Pierces `11.95 mm` of Solid PLA in `04b_neck_swivel_yoke`**
   - **Location:** `04b_neck_swivel_yoke` (`build_v15_2_neck_swivel_yoke` inherited into `v18.0`).
   - **Evidence:** Straight-line ray from `04a_chassis_core` lateral tendon channel (`X=66.0, Y=±18.0, Z=24.9 mm`) to `neck_seg_0` tendon bore (`X=103.5, Y=±7.2, Z=15.2 mm`) hits `04b_neck_swivel_yoke` at `XYZ=(83.73, ±12.90, 20.31)` and exits at `(94.87, ±9.69, 17.43)` — **`11.95 mm` of solid PLA** with a `16.1°` lateral jog and `14.5°` vertical drop.
   - **Fix for `v18.1`:** Build a dedicated `build_v18_1_neck_swivel_yoke()` with smooth, flared/bell-mouthed bilateral internal tendon guide tunnels (`Ø4.0 mm` core flaring to `Ø6.5 mm` cones at both ends) aligned along the actual `04a -> neck_seg_0` tendon path, and add a Gate 4 raycast check verifying `0` hits through `04b` along the tendon line!

### P1 — High-Impact Visual Realism & Kinematic Fluidity Fixes
3. **P1-1: Eliminate "Accordion / Radiator-Fin" Gaps on 6-Segment Neck (`neck_seg_0..5`)**
   - **Evidence (`preview.png` & geometry):** `seg_len = 10.8 mm` on `14.0 mm` pitch leaves a **`3.20 mm` open dorsal gap** and an **`8.80 mm` open ventral gap** between every pair of neck segments. Furthermore, the dorsal hood terminates at `x_hood_tip = 4.9 mm < 5.4 mm`, so it does not overlap the gap at all!
   - **Fix for `v18.1`:** Add **flared, tapered overlapping dorsal & ventral organic scale collars** (nested overlapping shells with `0.8–1.2 mm` radial clearance) extending `+4.5 mm` over the adjacent segment's recessed inner lip so the neck reads as a continuous muscular, scaly arch at neutral and through `±22°` yaw / `±16°` pitch (still `0.000000 mm³` collision).
4. **P1-2: Fix `180°` Sign-Inversion Phase Discontinuity at Tail Root (`tail_seg_0 -> tail_seg_1`)**
   - **Location:** `worker_ralph/cad/build_trex_v18_0_clean_organic.py` line `983` (`sway_i = +wave_amp_y * math.sin(...)` vs `gait_tail_yaw = -12.5 * math.sin(...)`).
   - **Fix for `v18.1`:** Flip the sign of `sway_i` to `-wave_amp_y * math.sin(2.0 * math.pi * ph01 + 0.12 - 0.52 * i)` so `tail_seg_0..10` form a single coherent, phase-lagged S-curve whip (`peak_idx` progressing smoothly `9 -> 10 -> 11 -> 0 -> 1...`).
5. **P1-3: Shroud or Tuck Exposed Lateral Leg Linkages (`+11.8` to `+20.2 mm` Protrusion)**
   - **Evidence (`preview.png` Front/Side/3-4 Views & Y-bounds):** `hip_crank_l` protrudes `+13.84 mm`, `upper_pushrod_l` `+11.83 mm`, `upper_para_link_l` `+11.81 mm`, and `lower_para_link_l` **`+20.24 mm`** laterally outside the thighs/shins/metatarsi, making the legs look like an exposed orange mecha exoskeleton rather than a sculpted organic dinosaur.
   - **Fix for `v18.1`:** Recess the parallel linkage plane inward into sculpted medial/lateral thigh & shin channels (or add snap-on/integrated muscular outer leg fairing cowls) to cut external linkage protrusion by `>= 50%` while keeping `0.000000 mm³` collision and `<= 165 mm` total width.
6. **P1-4: Smooth Torso-to-Neck (`15.33 mm`) & Torso-to-Tail (`25.58 mm`) Vertical Cliffs + Shroud Boxy Lower Chassis**
   - **Evidence (`preview.png` Side & 3/4 Views):** `torso_left` ends in hard vertical walls at `X=+75 mm` and `X=-60 mm` with a `15.33 mm` dorsal drop to `neck_seg_0` and a `25.58 mm` drop to `tail_seg_0`, while the dark rectangular `04a_chassis_core` hangs visibly beneath the clamshell. Also, the dorsal `scute_xs` boxes (`lines 739–747`) create jagged black tick artifacts in the 3/4 view.
   - **Fix for `v18.1`:** Taper the front shoulder cowl smoothly down to meet `neck_seg_0`'s dorsal height (`~+58 mm`), extend a sculpted caudal hip-to-tail fairing over `X=-60..-76 mm`, wrap the lower ribcage skirt lower to conceal `04a_chassis_core`'s flat rectangular side walls, and replace boxy dorsal `mk_box` scutes with smooth lofted vertebral ridges.

### P2 — Polish, Documentation & Studio Sync
7. **P2-1: Refine Skull Front Snout Contour & Jaw Rear Seam**
   - In `preview.png` Panel 3 (Front View), the upper snout/nasal tip has a slightly bulbous vertical bulge; smoothing the premaxilla-to-nasal transition and adding a sculpted rear cheek-flap over the jaw hinge gap will elevate the skull to true museum-grade.
8. **P2-2: Sync Documentation & Studio Registry (`designs/006_walking_trex_mech.md`, `designs/INDEX.md`, `TRACKER.md`)**
   - Update `designs/006_walking_trex_mech.md` (currently still on `v17.0` Intellisaurus 4-hinge neck & `SPT4412LV` servos) and `designs/INDEX.md` to `v18.0`/`v18.1`, including the `v18.x` DX8 channel map (independent coaxial `neck_yaw` + `neck_pitch`), BOM, and explicit brim recommendation for `03_neck_pack` (`151.1 mm²` min bed on `89.3 mm` height).

---

## 200-Rule Rubric Scorecard (`84.0 / 100`)

| Section | Score | Key Evidence & Deductions |
| :--- | :---: | :--- |
| **1. Originality, IP Safety & Category Fit** | `9.0 / 10` | 100% original CAD; `-1.0` for `v18.0` changelog/license not yet synced to `designs/006_walking_trex_mech.md` & `INDEX.md`. |
| **2. Buyer Appeal & Demographic Fit** | `7.5 / 10` | Clean hinge-free neck is a big win; `-2.5` for accordion neck gaps, exposed orange leg linkages (`+11.8–20.2 mm`), boxy lower chassis & torso cliffs, and missing `v18.0` assembly guide. |
| **3. Mesh Integrity & CAD Architecture** | `9.0 / 10` | `15/15` watertight, consistent winding, `0` degenerate tris, `.stl`+`.3mf`; `-1.0` for `v18.0` build command & parameter diff not yet in spec. |
| **4. P1S Build Volume & Orientation** | `9.0 / 10` | All `≤ 232.5 mm`, `max_oh45 = 7.63%`, `0` floating parts; `-1.0` for missing `03_neck_pack` brim callout (`151.1 mm²`) & `v18.0` slicer table in spec. |
| **5. Structural Strength, Walls & Overhangs** | `9.0 / 10` | Skull roof `17.862 mm`, lateral MG90S wall `2.700 mm`, Gate 5B COM `11.592 mm`; `-1.0` for sharp `04b` edges & abrupt torso/neck transitions. |
| **6. Tolerances, Joints & Fasteners** | `9.0 / 10` | `00_coupon_varABC.stl`, `51/51` OPEN bores, `0.000000 mm³` collision; `-1.0` for missing `04b` tendon fairlead & un-updated `v18.0` fastener BOM. |
| **7. Materials, AMS Color & Slicing** | `9.0 / 10` | `15/15` `.3mf` plates; `-1.0` for `v18.0` cost & Bambu Studio slicing table not yet in spec. |
| **8. Electronics, Kinematics & Real Hardware** | `7.0 / 10` | All 6 servos + LiPo fit (`0.000000 mm³`), `<0.005°` telemetry in `pose_trex_v18_0`; **`-3.0`** for **P0-1** frozen `assembled_at_phase` neck/tail, **P0-2** `11.95 mm` solid PLA blocking `04b` tendon path, **P1-2** tail root `180°` phase flip, and stale DX8 map. |
| **9. Visual Verification & Documentation** | `8.0 / 10` | Multi-angle `preview.png` & honest `UNTESTED` status; `-2.0` for no internal tendon cross-section render & stale `006_walking_trex_mech.md`/`INDEX.md`. |
| **10. Continuous Improvement & Test Evidence** | `7.5 / 10` | Strict lane separation & quantitative audit; `-2.5` honest `UNTESTED` deductions (coupon not printed, no caliper delta table, not yet in `TRACKER.md`). |
| **TOTAL** | **`84.0 / 100`** | **Verdict: `REVISE`** *(Wave 3 Producer `v18.1` required before `READY_FOR_TEST_PRINT`)* |

---

## Hard 20 Don'ts & 20 Do's Pre-Print Gate
- **PASS:** `DN-01`–`DN-09`, `DN-11`–`DN-16`, `DN-19`, `DN-20` / `DO-01`–`DO-09`, `DO-12`–`DO-16`, `DO-19`, `DO-20` (all 15 plates watertight, `≥2.0 mm` walls, `≤240 mm`, `≤7.63%` OH45, `0.000000 mm³` collision, coupon included, honest `UNTESTED`).
- **FAIL / BLOCKERS FOR `v18.1`:**
  - **Mechanical/Kinematics Gate (`P0-1` & `P0-2`):** `build_trex_v18_0_assembled_at_phase` freezes neck/tail servos at `0.0°`, and `04b_neck_swivel_yoke` blocks the internal tendon path with `11.95 mm` of solid PLA.
  - **`DN-17` / `DO-17` & `DO-18` (Minor):** `designs/006_walking_trex_mech.md` slicer settings/BOM still reflect `v17.0`, and no internal tendon cross-section render exists yet.
  - **`DN-19` / `SHIP` Gate:** Physical test print of `00_coupon_varABC.stl` + `03_neck_pack.stl` + `04_chassis_core.stl` not yet logged in `TRACKER.md` (`UNTESTED`).

---

## Mandatory Post-Loop Report

### What I Need / Wish I Had
1. **Cross-Section Render of `04a` → `04b` → `neck_seg_0..5`:** A longitudinal XZ and XY cutaway render showing the exact internal tendon routing path from the chest `neck_pitch` servo drum through `04b_neck_swivel_yoke` into `neck_seg_0..5` at `±22°` yaw.
2. **Physical P1S Test Print (`varA`/`varB`/`varC` + 2 Neck Segments):** Real caliper measurements of `neck_seg_0`/`neck_seg_1` ball-and-socket friction, M3 pivot play, and `03_neck_pack` bed adhesion (`151.1 mm²` footprint) on Textured PEI.

### Anything Running Wrong or Out of Sync
1. **`designs/006_walking_trex_mech.md` & `designs/INDEX.md`:** Still list `v17.0` (`Intellisaurus Nested 2-Stage Neck`, `SPT4412LV` servos, `859.37 g`) instead of `v18.0` (`Clean Organic 6-Segment Spine`, `870.85 g`).
2. **`outputs/trex_v18_0_clean_organic/audit_v18_0.json`:** `telemetry_sample` shows `neck_yaw_deg: 0.0`, `neck_pitch_deg: 0.0`, `tail_yaw_deg: 0.0` as a direct symptom of **P0-1**.
3. **Gate 5 Stability Audit:** Ran via `build_trex_v18_0_assembled_at_phase` with frozen `0.0°` neck/tail yaw; once **P0-1** is fixed in `v18.1`, Gate 5 must be re-run to confirm `20/20` Walk & Run stability under live lateral neck/tail sway!
