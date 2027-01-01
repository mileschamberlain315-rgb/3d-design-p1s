# SPEC v010 Round 1 Independent Critic Audit (`critic_ralph`)

- **Audit Scope:** SPEC v010 Apex Robotics Upgrade across Adult T-Rex (`1.24×`), Allosaurus (`1.50×`), and Utahraptor (`1.36×`)
- **Auditor:** Independent Critic (`critic_ralph` Lane — Read-Only Verification, Zero Producer Edits)
- **Overall Verdict:** **FAIL — BLOCKED ON 5× P0 CRITICAL DEFECTS** (Composite Score: **45.7 / 100**)

---

## Executive Gate Scorecard

| Gate | Status | Score | Blocking Defects |
| :--- | :--- | :---: | :--- |
| **`[GATE:REAL_ACTUATOR_PHYSICS]`** | **FAIL** | **45 / 100** | **P0-1** (24V QDD on 11.1V 3S LiPo), **P0-2** (T-Rex Sprint `dynSF=1.11` + `SPEED_FAIL` + silent `sprint→walk` clamp), **P0-3** (Allosaurus/Utahraptor Walk ZMP `<8.0 mm`, Sprint ZMP `-30..-37 mm`, grade check bypasses ZMP) |
| **`[GATE:BIOMECHANICAL_GAIT_FLUIDITY]`** | **FAIL** | **50 / 100** | **P0-4** (Unconditional `bed_shift_z` erases aerial flight phase & inverts vertical heave with `+34.4 mm` jumps), **P1-1** (`/api/trex_pose_stl` hard-zeros `eye_blink_01=0.0`) |
| **`[GATE:REAL_HARDWARE_VISUALS]`** | **FAIL** | **42 / 100** | **P0-5** (JS `partScale` omits museum scales; knee/ankle linkages off by `31–101 mm`, coilovers buried inboard), **P1-2** (`39.5 mm` vertical hardware-to-mesh desync during Sprint), **P1-3** (`eyelidHorn` frozen at `0°` during `stepWalk3D`) |

---

## P0 — Critical Defects (Immediate Fix Required)

### P0-1: Illegal 24V QDD Actuator on 11.1V 3S LiPo Power Bus (Instant UVLO — Dead on Arrival)
- **Files:**
  - `worker_ralph/cad/real_actuator_catalog.py:45-64` (`MyActuator_RMD_X4_3`: `"voltage_v": 24.0`)
  - `worker_ralph/cad/real_actuator_catalog.py:189-248` (No `6S 22.2V LiPo`, no `12V 10A Buck` in `REAL_ACTUATOR_CATALOG`)
  - `product_studio/app/generators/product_studio.py:463-478` (`_build_adult_trex_apex_hardware`)
  - `product_studio/app/physics_engine.py:478-525` (`analyze_mesh_physics` only checks battery C-rate, never voltage bus compatibility)
- **Quantitative Evidence:**
  - Adult T-Rex (`1.24×`, `2632.77 g`) pairs `2× MyActuator_RMD_X4_3` (`24.0 V` nominal, `~14–16 V` hardware UVLO cutoff) directly with `LiPo_3S_2200mAh_50C` (`11.1 V` nominal, `12.6 V` fully charged).
  - Even at 100% charge (`12.6 V`), both hip QDDs sit below UVLO and will never power on.
  - `physics_engine.py` has **zero voltage-bus audit**, so it silently awards `grade = "APEX_ROBOTICS"` to an electrically non-functional rig.
- **Required Fix:**
  - Add a verified **`LiPo_6S_...` (`22.2 V`)** pack + **`Buck_12V_10A`** (for `Feetech_STS3250` / `STS3215`) + **`UBEC_6V_8A` / `Dual_UBEC_10A`** (for `Actuonix_PQ12_R_63`, `KST_X08H_Plus`, `Spektrum_AR620`) to `REAL_ACTUATOR_CATALOG` and `_build_adult_trex_apex_hardware`.
  - Add an explicit **voltage-bus compatibility check** in `analyze_mesh_physics` that fails the build (`UNDERPOWERED` / `bus_voltage_ok: False`) if any actuator's required voltage exceeds the battery rail (or lacks a regulated buck/UBEC rail when battery voltage exceeds actuator max voltage).

### P0-2: Adult T-Rex (`1.24×`) Fails Sprint (`GRF = 2.8×`) Dynamic Torque & Speed — Masked by Silent `sprint → walk` Clamping
- **Files:**
  - `product_studio/app/generators/product_studio.py:957, 3175, 3266, 3356, 3448, 3539, 3629` (`t_params["gait_mode"] = "run" if ... == "run" else "walk"`)
  - `product_studio/app/generators/product_studio.py:483-499` (`_build_adult_trex_apex_servo_specs`)
  - `product_studio/app/physics_engine.py:415-525` (`analyze_mesh_physics`)
- **Quantitative Evidence:**
  - **Bug A (Silent Masking):** Calling `generate_product_model("trex_walking_mech", {"gait_mode": "sprint"})` overwrites `p["gait_mode"]` to `"walk"` at line 957/1040 before `analyze_mesh_physics` runs at line 3879. All 3 museum predators report `gait_mode="walk"` even when `"sprint"` is requested!
  - **Bug B (True Sprint Physics Failure on Adult T-Rex `1.24×`, `2632.77 g`):** When `analyze_mesh_physics(..., gait_mode="sprint")` (`GRF = 2.8×`, `α = 40 rad/s²`, `ω_req = 260 deg/s`) is actually executed:
    - **Coaxial L/R-Hip QDD (`MyActuator_RMD_X4_3`):** `required = 27.56 kg-cm` vs `rated = 30.60 kg-cm` → **`dynamic_safety_factor = 1.11`** (FAIL: `< 1.5` thermal/stall floor) and **`loaded_speed_deg_s = 119.1 deg/s < 260.0 deg/s` (`SPEED_FAIL`)**!
    - **Resulting Grade:** Demoted to **`HOBBY`** (Peak current `17.82 A`, `7.30 A` per hip QDD).
  - By contrast, Allosaurus (`1.50×`, `1404.61 g`, `STS3250` hips) achieves `dynSF = 3.52`, `ω_avail = 323.0 >= 260.0 deg/s`, `PeakI = 4.53 A`, and Utahraptor (`1.36×`, `1183.63 g`, `STS3250` hips) achieves `dynSF = 4.63`, `ω_avail = 353.8 >= 260.0 deg/s`, `PeakI = 4.01 A`.
- **Required Fix:**
  - Stop clamping `"sprint"` to `"walk"` in `product_studio.py` (`valid_modes = {"static", "walk", "run", "sprint"}`).
  - Upgrade Adult T-Rex hip actuation (e.g., higher-torque QDD such as `MyActuator_RMD_X6_8` / `RMD_X4_10` or dual-stage planetary reduction / shortened effective hip lever arm) so true `sprint` (`GRF = 2.8×`) clears `dynamic_safety_factor >= 2.0` AND `loaded_speed_deg_s >= 260.0 deg/s`.

### P0-3: Thin Walk ZMP Margin (`< 8.0 mm`) on Allosaurus & Utahraptor + Unchecked Negative Sprint ZMP
- **Files:**
  - `product_studio/app/physics_engine.py:482-525` (`zmp_margin_mm` calculation & `loco_grade` logic)
  - `worker_ralph/cad/build_allosaurus_v1_0.py` & `worker_ralph/cad/build_utahraptor_v1_0.py` (CoM vs support polygon)
- **Quantitative Evidence:**
  - **Allosaurus (`1.50×`):** Static `TipMargin = +14.10 mm` → **Walk `ZMP = +3.22 mm`** (`< 8.0 mm` FAIL! Only `3.22 mm` from tipping at slow walk); Sprint `ZMP = -36.78 mm` (`shift = 50.88 mm`).
  - **Utahraptor (`1.36×`):** Static `TipMargin = +16.88 mm` → **Walk `ZMP = +6.86 mm`** (`< 8.0 mm` FAIL!); Sprint `ZMP = -30.02 mm` (`shift = 46.90 mm`).
  - **Adult T-Rex (`1.24×`):** Static `TipMargin = +26.63 mm` → Walk `ZMP = +14.16 mm` (PASS), Sprint `ZMP = -31.68 mm` (`shift = 58.31 mm`).
  - **Grading Loophole (`physics_engine.py:515`):** `elif eff_min_dyn_sf >= 2.0 and all_speeds_ok and (has_industrial_actuator or ...): loco_grade = "APEX_ROBOTICS"` completely **ignores `zmp_margin_mm`** whenever `has_industrial_actuator` is `True`, awarding `APEX_ROBOTICS` even at `ZMP = +3.22 mm` (walk) or `ZMP = -36.78 mm` (sprint)!
- **Required Fix:**
  - Tune battery/hardware CoM placement and/or foot-pad stance envelope on Allosaurus and Utahraptor so Walk `ZMP >= 8.0 mm` (ideally `>= 10.0 mm`).
  - Enforce a minimum `zmp_margin_mm` gate in `physics_engine.py` for `APEX_ROBOTICS` / `INDUSTRIAL` grades (and distinguish dynamic flight-phase capture-point stability from quasi-static ZMP if sprinting).

### P0-4: Unconditional `bed_shift_z = -bounds[0][2]` Erases Aerial Flight Phase & Causes Violent Inverted Vertical Stutter in Generated Sprint STLs
- **Files:**
  - `worker_ralph/cad/build_trex_v18_2_organic_sculpt.py:2213-2214, 2453-2454`
  - `worker_ralph/cad/build_allosaurus_v1_0.py:2835-2836, 3082-3083`
  - `worker_ralph/cad/build_utahraptor_v1_0.py` (matching unconditional `bed_shift_mm[2] = -float(full.bounds[0][2])`)
- **Quantitative Evidence (Measured Directly on Generated 3D Sprint STLs Across Phases `0.00..0.90`):**
  - **Utahraptor (`1.36×`) Sprint — Aerial Flight Erased:**
    - At phases `0.40` & `0.90`, BOTH feet are cleanly airborne pre-shift (`preL_Z = +13.43 mm`, `preR_Z = +13.31 mm`, `body_heave_mm = +5.59 mm`).
    - Unconditional `bed_shift_z = -18.11 mm` slams the entire mesh down to **`stl_min_z = 0.000 mm`**, causing `stl_max_z` to *drop* to **`243.6 mm`** during the aerial apex while peaking at **`258.9 mm`** during stance (`ph=0.10, 0.60`, where `heave = -5.16 mm`)!
  - **Allosaurus (`1.50×`) Sprint — Aerial Flight Erased & Heave Inverted:**
    - At phases `0.00, 0.40, 0.50, 0.90`, both feet are above `Z=0` (`+1.96..+6.25 mm`), yet clamped to `stl_min_z = 0.000 mm`.
    - At phases `0.10, 0.30, 0.60, 0.80`, the trailing foot dips to `-8.92..-11.22 mm` pre-shift, triggering `bed_shift_z = +13.38..+16.83 mm` and vaulting `stl_max_z` UP to `276.9 mm` during deepest crouch (`heave = -3.63 mm`).
  - **Adult T-Rex (`1.24×`) Sprint — Violent `+34.37 mm` Vertical Jump:**
    - At phases `0.20, 0.30, 0.70, 0.80`, the trailing foot plunges to **`-19.61..-27.72 mm`** pre-shift below the stance foot (`+0.38 mm`), causing `bed_shift_z` to spike from `-0.26 mm` (`ph=0.10`) to **`+34.37 mm`** (`ph=0.20`).
    - `stl_max_z` jumps **`+28.1 mm` in a single `0.10` phase step** (`318.1 mm → 346.2 mm`) right when `body_heave_mm = -5.17 mm` (deepest crouch)!
- **Required Fix:**
  - Fix sprint trailing-foot ankle plantarflexion geometry so the trailing toe does not plunge `-11..-28 mm` below the stance foot during mid-stance.
  - For dynamic playback (`gait_mode in ("run", "sprint")`), **do NOT clamp `min_z` back to `0` when both feet are airborne (`pre_min_foot_z > 0`)**: preserve positive aerial flight clearance (`Z > 0`) while using a fixed reference ground plane `Z_ground_ref` so stance feet lock to `Z ≈ 0` and aerial phases visibly lift off the floor.

### P0-5: 3D Studio Hardware Overlay Ignores Museum Scales — Knee Bell-Cranks, Shin Rods, & Coilovers Misaligned by `31–101 mm`
- **Files:**
  - `product_studio/static/js/product_studio_addon.js:3203-3211` (`editionVisualScale` & `partScale`)
  - `product_studio/static/js/product_studio_addon.js:3387-3444` (`legCrank`, `shinAnkleAnchor`, `rcCoilover` hardcoded offsets)
- **Quantitative Evidence (Actual Scaled STL Geometry vs JS `buildHardwareOverlay` Placement):**
  - JS sets `editionVisualScale = 1.0` for `v18.2` (ignores `1.24×`) and `0.65` for `allosaurus`/`utahraptor` (ignores `1.50×` and `1.36×`), then places knee bell-cranks at `y - 46 * partScale` and shin ankle anchors at `y - 96 * partScale`:

| Species | Museum Scale | JS `partScale` | JS Knee Z vs Actual Knee Z | JS Ankle Z vs Actual Ankle Z | JS Coilover Y vs Outer Thigh Y |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Adult T-Rex** | `1.24×` | `1.00` | `186.9` vs `154.0` (**`+32.9 mm` too high**) | `136.9` vs `43.4` (**`+93.5 mm` too high — mid-calf!**) | `80.3` vs `83.5` (`-3.2 mm` inboard) |
| **Allosaurus** | `1.50×` | `0.65` | `169.8` vs `129.5` (**`+40.3 mm` too high**) | `137.3` vs `36.6` (**`+100.7 mm` too high!**) | `56.4` vs `73.5` (**`-17.2 mm` buried inside!**) |
| **Utahraptor** | `1.36×` | `0.65` | `153.7` vs `122.6` (**`+31.1 mm` too high**) | `121.2` vs `34.4` (**`+86.8 mm` too high!**) | `56.4` vs `69.3` (**`-12.9 mm` buried inside!**) |

- **Required Fix:**
  - Multiply `editionVisualScale` by the species museum scale (`1.24` / `1.50` / `1.36`) — or better yet, emit exact CAD `knee_pos_mm`, `ankle_pos_mm`, and `thigh_outer_y_mm` anchors in `physics.mass.hardware_breakdown` so JS never guesses leg linkage geometry with hardcoded offsets!

---

## P1 — Major Defects

### P1-1: `/api/trex_pose_stl` Default `eye_blink: float = 0.0` Overrides Natural Sprint Blink Curve to Zero
- **Files:**
  - `product_studio/app/main.py:2322, 2426-2427`
  - `worker_ralph/cad/build_trex_v18_2_organic_sculpt.py:2248-2255` (and Allosaurus/Utahraptor equivalents)
- **Quantitative Evidence:**
  - Calling `build_trex_v18_2_assembled_at_phase(..., gait_mode="sprint")` without `eye_blink_01` produces natural sprint blinks (`eye_blink_01 = 0.03, 0.13, 0.15, 0.05` at phases `0.40..0.70`).
  - However, `/api/trex_pose_stl` declares `eye_blink: float = 0.0` and unconditionally passes `_kwargs["eye_blink_01"] = 0.0`, which triggers `if eye_blink_01 is not None:` and forces `eye_blink_01 = 0.00` on **every single frame** during `stepWalk3D` playback!
- **Required Fix:** Change `/api/trex_pose_stl` parameter to `eye_blink: Optional[float] = None` and only pass `eye_blink_01` when explicitly provided by the caller.

### P1-2: `39.5 mm` Vertical Desync Between Hardware Pivot and STL Mesh During Sprint Playback
- **File:** `product_studio/static/js/product_studio_addon.js:4085-4097` (`updateAnimatedServos`)
- **Evidence:**
  - `pivot.position.set(basePos.x, basePos.y + heaveMm * hwScale, basePos.z)` scales `heaveMm` by `hwScale = 1.0` (ignoring museum scale) and ignores `bed_shift_mm[2]`.
  - On Adult T-Rex sprint phase `0.20`, `bed_shift_mm[2]` shifts the STL mesh UP `+34.37 mm` while `heaveMm = -5.17 mm` moves the hardware pivot DOWN `-5.17 mm` — a **`39.5 mm` vertical separation** where internal servos visibly detach from the chassis!

### P1-3: Telemetry Wiring Audit (`eyelidHorn`, `linearJawPiston`, `qddRotor`, `shockPiston`)
- **Files:** `product_studio/static/js/product_studio_addon.js:2482, 3893-3941, 4125-4134`
- **Status:**
  - **`eyelidHorn`:** **FAIL** during `stepWalk3D` — wired correctly in JS (`lines 3936-3941`), but receives `0.00` on every frame due to **P1-1**.
  - **`linearJawPiston`:** **PASS** — receives real non-zero `jaw_deg` telemetry during `stepWalk3D` and translates along local X (`lines 3918-3922`), though stroke scaling uses buggy `pScale` (P0-5).
  - **`shockPistonL/R` & `shockSpringL/R`:** **PASS** — receives real non-zero `shock_compression_mm` (`1.88..7.12 mm`) during `stepWalk3D` (`lines 3893-3907`), though positioned inboard/too high due to P0-5.
  - **`qddRotor`:** **PARTIAL** — `buildQddBrushlessActuatorMesh` creates `qddCarrierHorn` (`line 2482`) wired to `hipHornL/R` (which rotates with `l_hip_deg`/`r_hip_deg`), so QDD actuation IS animated, though there is no separate named `qddRotor` mesh.

---

## P2 — Polish & Sync Defects

### P2-1: Stale Legacy Hobby Servo Descriptions in `SPEC_V007_VARIANTS` JS Metadata
- **File:** `product_studio/static/js/product_studio_addon.js:18-120`
- **Issue:** `howItWorks` strings for Adult T-Rex, Allosaurus, and Utahraptor variants still list `"2× DS3218MG ... MG996R ... MG90S"` and `"2× MG92B ... MG90S"`, contradicting the SPEC v010 Apex Robotics hardware (`MyActuator_RMD_X4_3`, `Feetech_STS3250`, `Feetech_STS3215`, `Actuonix_PQ12_R_63`, `KST_X08H_Plus`) in `product_studio.py`.

### P2-2: Stale Pre-Museum-Scale Masses in `PRODUCT_PLATE_CATALOG` Labels
- **File:** `product_studio/app/generators/product_studio.py:296, 309`
- **Issue:** `utahraptor_v1_0` and `allosaurus_v1_0` assembled labels still advertise `319.25 g PLA + 131.4 g RC` and `342.54 g PLA + 131.4 g RC`, whereas actual museum-scale generated masses are **`620.43 g PLA + 563.2 g RC` (`1183.63 g` total)** and **`841.41 g PLA + 563.2 g RC` (`1404.61 g` total)**.

---

## Verified Passes (Credit Where Earned)
- **Bilateral Self-Collision at Peak Sprint Swing (`phase = 0.20`):** `0.0000 mm³` collision across `foot_hub_l/r`, `thigh_l/r`, and `shin_l/r` on Adult T-Rex, Allosaurus, and Utahraptor.
- **Head Pitch Stabilization:** Net head pitch (`body_pitch_deg + neck_pitch_deg`) holds tightly within `+0.2°..+1.6°` across all 10 sprint phases on all 3 species.
- **Allosaurus & Utahraptor Sprint Hip Actuation:** `Feetech_STS3250` clears `GRF = 2.8×` sprint with `dynSF = 3.52` / `4.63` and `ω_avail = 323.0` / `353.8 deg/s >= 260.0 deg/s`.
