# Independent Critic Audit: `#006 Walking T-Rex v15.0` (`trex_v15_0_neck_swivel_muscle`)

- **Lane:** `critic_ralph/` (Independent Critic — strictly read-only on Producer CAD/specs)
- **Audited Artifacts:**
  - [build_trex_v15_0_neck_swivel_muscle.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v15_0_neck_swivel_muscle.py)
  - [metrics.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v15_0_neck_swivel_muscle/metrics.json)
  - [trex_v15_0_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v15_0_neck_swivel_muscle/trex_v15_0_preview.png)
  - Exported plates (`15/15` `.stl` + `15/15` `.3mf`) in `outputs/trex_v15_0_neck_swivel_muscle/`
- **Baseline Comparison:** [006_trex_v14_1_real_foot45_critic.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/reviews/006_trex_v14_1_real_foot45_critic.md) (`88.5 / 100 REVISE`)
- **Reference Standards:** [SERVO_ENGINEERING_GATE.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/SERVO_ENGINEERING_GATE.md) | [RUBRIC_200_RULES.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/RUBRIC_200_RULES.md) | [HARD_20_DONTS_AND_20_DOS.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/HARD_20_DONTS_AND_20_DOS.md) | [user_ref_video_swivel_head_teardown.md](file:///Users/mileschamberlain/3d-design-p1s/ref_ralph/teardowns/user_ref_video_swivel_head_teardown.md) | [TRACKER.md](file:///Users/mileschamberlain/3d-design-p1s/idea-to-print/07_track/TRACKER.md)

---

## Verdict & Score

| Metric | `v14.1` Audit | `v15.0` Independent Audit | Status |
| :--- | :--- | :--- | :--- |
| **Overall 200-Rule Score** | `88.5 / 100` | **`84.5 / 100`** | **`-4.0 pts` (3 new P0 servo bugs)** |
| **Verdict** | `REVISE (1 P0)` | **`REVISE — FAIL (3 P0 SERVO GATE SHOWSTOPPERS)`** | **DO NOT PRINT `04` YET** |
| **Physical Print Status** | `UNTESTED` | **`UNTESTED`** *(0 real print logs in `TRACKER.md`)* | Unchanged |
| **Arcuate Cam Slot (`Gate 3B` / `Gate 4B`)** | `0.00 mm³` (CW bug) | **`PASS` BOTH L & R** (`outer=276.4`, `inner=206.6`, `stops=52.3`, `open=0.0000 mm³`) | **FIXED & VERIFIED** |
| **`2S 1500mAh LiPo` (`69×35×18 mm`) Fit** | `0.0000 mm³` | **`0.0000 mm³`** *(even `70×36×19 mm` = `0.0000 mm³`!)* | **VERIFIED PASS** |
| **Rigid Torso + `04b/04c` Neck Swivel** | Waist swivel | **Unified `04a` + `04b` (`2.16%` OH) + `04c` (`0.00%` OH), `±25°` clean** | **VERIFIED PASS** |
| **Walk / Run RC Stability (`+430.4 g`)** | `+9.34` / `+3.93 mm` | **`+12.08 mm` (`20/20`) / `+5.45 mm` (`20/20`)** | **VERIFIED PASS** |
| **Pelvis X-Surge / Lateral Width / `.3mf`** | `0.000` / — / `15/15` | **`0.000000 mm` / `161.4 mm <= 165 mm` / `15/15` `.stl` & `.3mf`** | **VERIFIED PASS** |
| **6-Servo Physical Fit & Torque Path** | 4 servos | **CRITICAL FAIL: 3 of 6 servos (`Tail Yaw`, `Neck Pitch`, `Neck Yaw` flange) fail physical fit/coupling!** | **3 P0 SHOWSTOPPERS** |
| **Extreme 6-Servo Collision Sweep** | Not tested | **FAIL: `skull <-> jaw = 3.55 mm³` at default `14°`, `1,480.33 mm³` at `0°`!** *(all other 5 servos = `0.0000 mm³`)* | **P1 FAIL** |

> **Executive Summary:** `v15.0` nailed the `v14.1` arc-slot fix (`Gate 4B` verified solid on BOTH L & R!), delivered a genuinely rigid unified torso + `04b/04c` dual-shear neck swivel yoke (`0.00 mm²` flat cantilevered arms, `±25°` yaw collision-free), preserved `0.0000 mm³` LiPo fit, `0.000000 mm` pelvis X-surge, sleek `161.4 mm` lateral width, and boosted Walk/Run RC stability to `+12.08 mm` / `+5.45 mm` (`20/20`). **HOWEVER**, expanding from 4 to 6 servos without running physical servo-envelope + horn-clearance + bench-test collision gates introduced **3 lethal P0 `SERVO_ENGINEERING_GATE` failures** inside `04a_chassis_core` (`Tail Sway MG996R` cannot physically fit upright OR inverted and is `28.5 mm` disconnected from `tail_0`; `Neck Pitch MG996R` has its horn buried `1,854.1 mm³` inside a solid wall, zero mounting screws, and its tendon path blocked by `Neck Yaw MG996R`; `Neck Yaw MG996R` has no recessed flange shelf, colliding `359–1,884 mm³`) PLUS a **P1 `skull <-> jaw` collision** at `jaw_deg <= 14°` (`3.55 mm³` at default `14°`, `1,480.33 mm³` at `0°`) and blocky "comb" gaps along the neck/tail in `trex_v15_0_preview.png`. Fix all 3 P0 servo bays + jaw clearance + neck/tail shrouding in `v15.1` to unlock `>= 93/100` (pre-print ceiling) and print readiness.

---

## Ruthless Independent Verification of All 5 Audit Areas

### 1. [P0] ALL 6 SERVOS — Physical Torque Path & Extreme Pose Collision Sweep — **CRITICAL FAIL (3/6 SERVOS FAIL PHYSICAL FIT/COUPLING)**

#### A. Per-Servo Physical Envelope & Torque-Path Audit (Real Hardware Dimensions via `manifold3d`)
| # | Servo & Spec Size | Pocket in CAD | Real Body Collision | Spline / Horn / Coupling Verdict | Status |
| :-: | :--- | :--- | :---: | :--- | :---: |
| **1** | **L-Hip `DS3218MG`** (`40.0×20.0×40.5`) | `ds3218_l` (`41.0×21.0×54.0`) | **`0.0000 mm³`** | Coaxial `(-12, +24, -6)` → `13_hip_drive_coupler_l` (`0.0000 mm³` vs `04a`) → `Ø8` axle + `608ZZ` → `femur_l`. `4×` ear screws present. | **PASS** |
| **2** | **R-Hip `DS3218MG`** (`40.0×20.0×40.5`) | `ds3218_r` (`41.0×21.0×54.0`) | **`0.0000 mm³`** | Mirrored coaxial `(-12, -24, -6)` → `13_hip_drive_coupler_r` → `Ø8` axle + `608ZZ` → `femur_r`. `4×` ear screws present. | **PASS** |
| **3** | **Neck Yaw `MG996R`** (`40.7×19.7×42.9`, `+Z`) | `neck_yaw_mg996r` (`41.6×20.6×61.0`, `Z=[-3,+58]`) | Body: `0.0000 mm³` / **Ears: `359.05 mm³` or `1,884.32 mm³`!** | **P0 FLANGE CLASH:** On a real `MG996R`, mounting ears (`54.5 mm` span) sit `10 mm` below the case top. If seated flush at `Z=+42.0` (spline engaging `04b` at `Z=[+43,+49]`), ears at `Z=+32.0` crash **`359.05 mm³`** into solid `04a` (no recessed flange shelf!). If ears sit ON TOP of `Z=+42.0`, the case rises to `Z=+52.0` and crashes **`1,884.32 mm³`** into `04b_neck_swivel_yoke`! | **P0 FAIL** |
| **4** | **Neck Pitch `MG996R`** (`19.7×42.9×40.7`, `+Y`) | `neck_pitch_mg996r` (`20.6×43.6×65.0`, `Y=[-21.8,+21.8]`) | Body: `0.0000 mm³` / **Horn: `1,854.10 mm³`!** | **P0 PHANTOM SERVO:** (1) `+Y` spline at `(16.5, +22, 24.4)` faces straight into solid `04a` wall (`|Y|=[21.8,34.5]`) — a `R=10 mm` horn/pulley collides **`1,854.10 mm³`**! (2) **ZERO mounting ear screw holes** cut in `build_v15_0_chassis_core()`! (3) Straight tendon path from `(16.5, 0, 24.4)` to `04b` bore `(84.5, 0, 18.0)` collides **`651.20 mm³`** straight through `Neck Yaw MG996R`! | **P0 FAIL** |
| **5** | **Tail Sway `MG996R`** (`40.7×19.7×42.9`, `+Z`) | `tail_yaw_mg996r` (`41.6×20.6×44.0`, **`Z=[+19,+63]`**) | **Upright: `8,509.03 mm³`** / **Inverted: `1,412.39 mm³`!** | **P0 UNMOUNTABLE & DISCONNECTED:** `04a` top is `Z=+42.0`, so `Z=[+19,+42]` is only **`23.0 mm` deep** for a `42.9 mm` servo! **Upright** (`Z=[-0.9,+42.0]`): crashes **`8,509.03 mm³`** into solid `04a` AND its `+Z` spline at `Z=+42.0` is **`28.5 mm` above** `tail_0`'s horn pocket (`Z=+13.5`)! **Inverted** (`Z=[+19.0,+61.9]`): sticks `19.9 mm` out the top of `04a`, crashing **`1,412.39 mm³`** into `05_torso_clamshells` (`rib_l/r`)! Also slices `tail_yoke_top` (`Z=[17,22.5]`) to a fragile **`2.0 mm` wafer** (`611.5 mm³`) with a `557.8 mm²` flat overhang! | **P0 FAIL** |
| **6** | **Jaw `MG90S`** (`22.8×12.2×28.5`, `+Y`) | `01_skull_upper` cranium bay | **`0.0000 mm³`** *(at `z_loc=18–20 mm`)* | Fits upright at `z_loc=18–20 mm` (`0.0000 mm³` collision; note `get_rc_hardware_masses_v15_0` lists `z_loc=28.5`, which is the flange Z rather than body CG). | **PASS** *(minor CG Z note)* |

#### B. Independent Extreme Single-Servo & Combined Pose Collision Sweep (`build_trex_v15_0_servo_test`)
`run_spec_v004_verification()` **never ran pairwise collision checks** on `build_trex_v15_0_servo_test()`. Independently testing all extreme poses via `manifold3d`:
- `neutral` (`jaw=14°`): **`1` hit — `skull <-> jaw = 3.5546 mm³`**
- `neck_yaw = +22° / -22°` (and `±25°` with `jaw=22°`): **`0.0000 mm³`** neck/yoke/torso collisions! *(Only `skull <-> jaw = 3.5546 mm³` when `jaw=14°`)*
- `neck_pitch = +18° / -18°`: **`0.0000 mm³`** neck/yoke/torso collisions! *(Only `skull <-> jaw = 3.5546 mm³` when `jaw=14°`)*
- `tail_yaw = +22° / -22°`: **`0.0000 mm³`** tail/torso collisions! *(Only `skull <-> jaw = 3.5546 mm³` when `jaw=14°`)*
- `l_hip = -28°` (`foot_L = +41.0°`) & `l_hip = +25°` (`foot_L = -7.1°`): **`0.0000 mm³`** leg/arc-slot collisions! (`slot_err = 0.000000 mm`)
- `jaw = 38°` & `combined_ext_pos`: **`0` hits (`0.0000 mm³`)**!
- `combined_ext_neg` (`jaw = 0°`): **`1` hit — `skull <-> jaw = 1,480.3335 mm³`**!
- **Jaw Angle Sweep:** `jaw_deg = 0° → 1,480.33 mm³`, `5° → 438.16 mm³`, `10° → 76.19 mm³`, `14° → 3.55 mm³`, **`16°..38° → 0.0000 mm³`**. The default `jaw_deg = 14.0°` and closed `0°` collide!

---

### 2. Rigid Torso + Full Neck Swivel (`04a` / `04b` / `04c`) — **PASS (with 1 flange-shelf & 1 overhang note)**
- **Unified Rigid Torso:** Confirmed waist swivel completely removed (`04a_chassis_core` spans `X = [-85.0, +79.0]` as 1 watertight component, `498.31 cm³`, `OH45 = 6.75%`, `bed = 1,938.5 mm²`).
- **Dual-Shear Neck Pivot (`04b` + `04c`):**
  - `Comp 1` (`04b_neck_swivel_yoke`, printed upside-down): `15.41 cm³`, `watertight = True`, `bed = 717.2 mm²`, `OH45 = 2.16%`, **`0.00 mm²`** flat cantilevers `>= 80 mm²` (only one tiny `69.9 mm²` rim at `Z=53.0 mm`).
  - `Comp 2` (`04c_neck_thrust_strap`): `4.03 cm³`, `watertight = True`, `bed = 732.6 mm²`, **`OH45 = 0.00%`**, **`0.00 mm²`** flat overhangs.
  - Full `neck_0..3` + `skull` + `jaw` swivel cleanly to **`±25.0°`** without hitting `04a_chassis_core` or `05_torso_clamshells` (`0.0000 mm³`).
- **Printability Note on `04a_chassis_core`:** Independent face-normal check found two large horizontal ceilings on `04a`: `2,246.4 mm²` at `Z_body = -27.2 mm` (flat `31.2 mm`-wide LiPo bay roof — beveling to a full 48° gable prevents bridge sag onto the LiPo!) and `557.8 mm²` at `Z_body = +17.0 mm` (underside of the sliced `2.0 mm` `tail_yoke_top` wafer — fixed automatically when `Tail Sway` is reworked!).

---

### 3. Deep Muscular Proportions + Lowered Head/Neck/Tail (Visual Audit of [trex_v15_0_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v15_0_neck_swivel_muscle/trex_v15_0_preview.png)) — **MIXED (Good Depth/Posture, Blocky Gaps Remain)**
- **What Looks Great:**
  - **Sleek Lateral Width:** `161.4 mm <= 165.0 mm` — genuinely taller in Z (`+18–25%` dorsal arch, neck, caudofemoralis tail root `85.5 mm`, beefier femur/calf) without turning into a bloated pancake.
  - **Lowered Predatory Posture:** Neutral `skull_world_pitch = +5.5°` (nose slightly down, predatory gaze — no longer sticking up!) and `tail_drop = -21.49 mm` neutral (`-33.81 mm` Walk mean).
  - **Upgraded Sculpted 45° Feet (Panel 4):** Phalangeal knuckle swells, curved talons, and slimmer arched instep look dramatically more lifelike than `v14.1`.
- **Visual Flaws vs `@c07arex` Reference (`user_ref_video_swivel_head_teardown.md`):**
  1. **Glaring `22.65 mm` Exposed Cyan Neck Gap (Panels 1 & 3):** `rib_l/r` ends at `X = +68.0`, while `neck_0` starts at `X = +90.65`, leaving the bright cyan `04b_neck_swivel_yoke` U-bracket completely bare in side profile!
  2. **Blocky "Comb / Accordion" Gaps on `neck_0..3` & `tail_0..10` (Panels 1 & 3):** `neck_0..3` (`13.0 mm` body on `20.0 mm` pitch = `7.0 mm` air gap per joint) and `tail_0..10` (`22.0 mm` body on `35.6 mm` pitch = `13.6 mm` air gap per joint, plus a wide gap between `rib_l/r` `X=-60` and `tail_0` body `X=-101`) read like separated vertical dominoes rather than `@c07arex`'s continuous tapering muscular neck & tail!

---

### 4. Upgraded 45° Feet + Zero Body Surge + LiPo Fit + Arcuate Cam Slot — **VERIFIED PASS**
- **`Gate 2B` LiPo (`69×35×18 mm`):** Independently verified **`0.0000 mm³`** (even `70×36×19 mm` = **`0.0000 mm³`**).
- **`Gate 3B` Arc Slot Closure:** **`0.000000 mm`** radial error across Walk, Run, and bench tests.
- **`Gate 4B` Solid Arc Walls & Stops (Independently Verified on BOTH L & R!):**
  - Left (`Y = +38.5`): `outer = 276.40 mm³`, `inner = 206.62 mm³`, `rear_stop = 52.30 mm³`, `front_stop = 52.30 mm³`, `open_channel = 0.0000 mm³`.
  - Right (`Y = -38.5`): `outer = 276.40 mm³`, `inner = 206.62 mm³`, `rear_stop = 52.30 mm³`, `front_stop = 52.30 mm³`, `open_channel = 0.0000 mm³`.
- **Steady Body:** `pelvis_x_p2p_mm = 0.000000 mm` (Walk & Run).
- **Plates & Stability:** `15/15` `.stl` + `15/15` `.3mf` on disk @ `100.0%` DFM (`max_oh45 = 9.27%`), `20/20` Walk RC (`+12.08 mm` min) & `20/20` Run RC (`+5.45 mm` min).

---

## 200-Rule Rubric Breakdown (`84.5 / 100 — REVISE / FAIL`)

| Section | Score | Evidence & Deductions |
| :--- | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | `9.5 / 10` | 100% original parametric CAD; rigid torso + neck swivel architecture |
| 2. Buyer Appeal & Demographic Fit | `8.8 / 10` | Deeper muscular profile & upgraded 45° feet; `-1.2` exposed cyan neck yoke (`22.65 mm` gap) & accordion comb gaps on neck/tail |
| 3. Mesh Integrity & CAD Architecture | `9.4 / 10` | `v14.1` CCW arc-slot bug FIXED (`Gate 4B` solid on L & R), `15/15` watertight `.stl`+`.3mf`; `-0.6` `2.0 mm` `tail_yoke_top` wafer & `jaw <= 14°` overlap |
| 4. Bambu Lab P1S Build Volume & Orientation | `9.6 / 10` | `15/15` `100%` DFM, `04b` `2.16%` OH, `04c` `0.00%` OH, `<= 216 mm`; `-0.4` `557.8 mm²` flat overhang under `tail_yoke_top` & `31.2 mm` LiPo bridge |
| 5. Structural Strength, Walls & Overhangs | `8.5 / 10` | `-1.5` `tail_yaw_mg996r` cuts `tail_yoke_top` to a fragile `2.0 mm` wafer (`611.5 mm³`) |
| 6. Tolerances, Joints & Fasteners | `7.8 / 10` | Arc slot, plantar hooks, `04c` bolts, hip couplers clean; `-2.2` zero `neck_pitch` mounting screws, missing `neck_yaw` flange shelf, `jaw <= 14°` clash |
| 7. Materials, AMS Color & Slicing Strategy | `9.5 / 10` | Clean PLA/PETG/TPU split + `15/15` `.3mf` |
| 8. Electronics, Kinematics & Real Hardware Fit | `5.5 / 10` | L/R Hip `DS3218MG`, Jaw `MG90S`, & `2S LiPo` = `0.0000 mm³`; **`-4.5` P0 SERVO GATE FAIL:** `Tail Yaw` unmountable (`8,509`/`1,412 mm³`) & `28.5 mm` disconnected, `Neck Pitch` horn buried `1,854 mm³` & tendon blocked `651 mm³`, `Neck Yaw` flange clash (`359`/`1,884 mm³`) |
| 9. Visual Verification, Renders & Documentation | `8.2 / 10` | Clean ASCII 4-panel preview; `-0.8` Gate 3 skipped `build_trex_v15_0_servo_test()` collisions; `-1.0` `UNTESTED` |
| 10. Continuous Improvement, Tracking & Test Evidence | `7.7 / 10` | `-1.3` `TRACKER.md` still on `v14.1` + `0` physical prints; `-1.0` `UNTESTED` |
| **TOTAL** | **`84.5 / 100`** | **`REVISE — FIX 3 P0 SERVO BAYS + JAW + SHROUDS IN v15.1`** |

---

## Prioritized Fix List for `T-Rex v15.1`

1. **[P0 — SERVO GATE] Fix `Tail Counter-Sway MG996R` (`tail_yaw_mg996r`) Pocket & Physical Coupling:**
   - Mirror the proven `Neck Yaw` dual-shear layout at `TAIL_YAW_X = -76.0 mm`: drop `tail_yaw_mg996r` upright into `Z = [-3.0, +42.0]` (with recessed `56.0 × 20.6 mm` flange shelf at `Z = +32.0`), add a lower `M4/608ZZ` thrust pivot, and extend `tail_0`'s coaxial `25T` spline drive arm up to `Z = [+43.0, +49.0]` (eliminating the `8,509/1,412 mm³` clash, `28.5 mm` disconnect, `2.0 mm` wafer, AND `557.8 mm²` flat overhang in one move!).
2. **[P0 — SERVO GATE] Fix `Neck Pitch MG996R` (`neck_pitch_mg996r`) Horn Clearance, Ear Screws & Tendon Channel:**
   - Cut a `Ø24 mm × 8 mm` horn/pulley clearance pocket on the `+Y` wall (`Y = [21.5, 30.0]`, eliminating the `1,854.1 mm³` solid-wall block), add `4×` M2.5 mounting ear bores, and cut lateral tendon-routing channels (`|Y| = 14–22 mm`) cleanly around `neck_yaw_mg996r` (eliminating the `651.2 mm³` tendon collision!).
3. **[P0 — SERVO GATE] Add Recessed Flange Shelf for `Neck Yaw MG996R` (`neck_yaw_mg996r`) + Add `Gate 2C` Real 6-Servo Envelope & Horn Check:**
   - Cut a `56.0 × 20.6 mm` recessed mounting-ear shelf at `Z = +32.0 mm` so the `MG996R` drops in with its case top at `Z = +42.0` (`0.0000 mm³` against both `04a` and `04b`). Add an automated **`Gate 2C`** in `run_spec_v004_verification()` that intersects all 6 real servo boxes + mounting ears + horns against `torso_env` & `skull` (`== 0.0000 mm³`).
4. **[P1 — BENCH COLLISION] Fix `skull <-> jaw` Collision at `jaw_deg ∈ [0°, 14°]` & Gate `build_trex_v15_0_servo_test()`:**
   - Clear the mandibular-maxillary interference so `jaw_deg` closes cleanly (`0.0000 mm³` across the entire clamped bench range), and run full pairwise collision checks on `build_trex_v15_0_servo_test()` at all 6 extreme single-servo poses inside `run_spec_v004_verification()`.
5. **[P1 — VISUAL & PRINT POLISH] Shroud the `22.65 mm` Neck-Yoke Gap, Close Neck/Tail Accordion Gaps & Gable the LiPo Roof:**
   - Add a sculpted telescoping cervical collar fairing over `04b_neck_swivel_yoke`, lengthen/bevel `neck_0..3` & `tail_0..10` shrouds to cut inter-segment gaps by ~50–60% (preserving `0.0000 mm³` at `±22°` yaw / `±18°` pitch), taper `lipo_sump_cavity` roof to a full `48°` gable, and sync `idea-to-print/07_track/TRACKER.md` (keeping status strictly **`UNTESTED`**).

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** `v15.1` fixing all 3 P0 servo bays (`Gate 2C == 0.0000 mm³` for all 6 real servos + ears + horns) and extreme single-servo collision sweeps (`0.0000 mm³` including `jaw_deg`), followed by real P1S test prints (`00_coupon_varABC` + `04_chassis_core`) logged in `TRACKER.md`.
- **Anything Running Wrong or Out of Sync:** (1) `run_spec_v004_verification()` only checks negative-cutter-vs-negative-cutter overlap (`Gate 2`), never real servo-body/ear/horn fit (`Gate 2C`) or `build_trex_v15_0_servo_test()` collisions — allowing 3 unmountable/disconnected servos and a `1,480 mm³` jaw collision to slip past `PASS`; (2) `idea-to-print/07_track/TRACKER.md` is still on `v14.1` (`727.80 g`).
