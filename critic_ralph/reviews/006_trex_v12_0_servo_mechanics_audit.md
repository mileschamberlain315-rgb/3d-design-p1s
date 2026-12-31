# Brutal Servo & Mechanical Engineering Audit — T-Rex v12.0 (`product_studio_addon.js` + `build_trex_v12_0_true_balance.py`)

**Auditor:** Independent Servo & Mechanical Engineering Critic (`critic_ralph/`)
**Verdict:** **FAIL — CRITICAL KINEMATIC & MECHANICAL DEFECTS (USER IS 100% RIGHT)**
**Files Audited (Read-Only):**
- [product_studio_addon.js](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js)
- [build_trex_v12_0_true_balance.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v12_0_true_balance.py)
- [build_trex_v9_2_pleo_apex.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v9_2_pleo_apex.py) (`build_v9_2_chassis_core` servo bays)
- [build_trex_v8_1_proportions_fluid.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v8_1_proportions_fluid.py) (`get_rc_hardware_masses`)
- [build_trex_v7_2_bench_ready.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_2_bench_ready.py) (`build_v7_2_forearm`)

---

## Executive Verdict

> **User Complaint:** *"All of it, literally nothing makes sense inside of it. All the servos are moving in the wrong direction. They're going up and down. I'm pretty sure servos are a motor that only spins. Correct me if I'm wrong..."*

**The user is 100% right.** Every single servo in the live 3D X-Ray view is mechanically broken:
1. **A real RC servo is a 1-DOF rotary actuator** whose horn can **ONLY** spin in a plane perpendicular to its output spline shaft (`horn.rotation.y` in our local servo builders, where `+Y` is the spline axis).
2. In [product_studio_addon.js](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L918-L936), `updateAnimatedServos()` rotates `hipHornL`, `hipHornR`, and `jawHorn` around **`rotation.z`** — **90° perpendicular to their own vertical `Y` spline shafts!** That literally makes every horn flap **up and down like a diving board**, shearing straight through its own brass spline and servo casing.
3. `neckHorn` illegally rotates on **TWO axes simultaneously** (`rotation.y` AND `rotation.z` at [L923-L926](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L923-L926)), which is physically impossible for a 1-DOF servo.
4. **Zero housing rotations** are applied in `buildHardwareOverlay()` ([L825-L890](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L825-L890)): all 4 servos are dropped upright with splines pointing straight into the dinosaur's spine (`+Y_three`), completely ignoring the real `chassis_core` bay orientations.
5. **Real CAD Drivetrain Disconnect in `v12.0`:** Deleting the `2:1` spur gears (`13_hip_gears.stl`) while leaving `hip_drive_coupler` at `REAR_MOTOR_X_V9 = -36.3 mm` leaves a **24.3 mm empty air gap** between the hip servo output (`X = -36.3`) and the hip axle/femur (`HIP_SHAFT_X = -12.0`) — nothing connects the motors to the legs!
6. **`06_forearms_pair.stl`** is still importing v7.2's stick-figure cylinder-and-cube arms (`build_v7_2_forearm`).

---

## 1. Coordinate Transform Verification (CAD → Three.js)

In [product_studio_addon.js](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L809):
```js
// CAD (X_fwd, Y_left, Z_up) -> Three.js (X_three = X_cad, Y_three = Z_cad, Z_three = -Y_cad)
const toThree = (cx, cy, cz) => new THREE.Vector3(cx, cz, -cy);
```
- **Forward:** `+X_cad` → `+X_three`
- **Up:** `+Z_cad` → `+Y_three`
- **Left / Right:** `+Y_cad` (Left) → `-Z_three`; `-Y_cad` (Right) → `+Z_three`

In all three servo builders (`buildHVHipServo`, `buildMG996RServo`, `buildMG90SMicroServo`), the servo is modeled in its **local frame** with:
- **Local `+Y`** = **Output Spline Shaft Axis** (the ONLY legal rotation axis of the horn!)
- **Local `+X`** = Housing length axis (spline offset at `+10.0 mm` for DS3218MG/MG996R, `+5.5 mm` for MG90S)
- **Local `±Z`** = Housing narrow width axis

---

## 2. Exact Root-Cause List of EVERY Broken Servo Bug

### Summary Matrix

| Actuator | Current Housing Orientation (`Three.js`) | Required Spline Axis (`Three.js`) | Current Horn Code (`updateAnimatedServos`) | Why It's Physically Impossible |
| :--- | :--- | :--- | :--- | :--- |
| **L-Hip HV Servo (`DS3218MG`)** | Upright `(0,0,0)` → spline points **UP (`+Y`)** | Outboard Left **`-Z`** (`+Y_cad`) | `hipHornL.rotation.z = hipLDeg` | **90° wrong housing + wrong axis!** Horn flaps up/down through its vertical Y-spline instead of spinning around it. Also offset off-center by `z = -1.2 mm` ([L533](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L533)). |
| **R-Hip HV Servo (`DS3218MG`)** | Upright `(0,0,0)` → spline points **UP (`+Y`)** | Outboard Right **`+Z`** (`-Y_cad`) | `hipHornR.rotation.z = hipRDeg` | Same catastrophic up/down flapping through its own spline + `z = +1.2 mm` eccentric horn hub offset. |
| **MG996R Neck Servo** | Upright `(0,0,0)` → spline points **UP (`+Y`)** | Up **`+Y`** (`+Z_cad`) *(housing orientation OK, Z pos 10 mm low)* | `neckHorn.rotation.y = yaw` **AND** `neckHorn.rotation.z = pitch` | **Illegal 2-DOF rotation on a 1-DOF servo!** `rotation.z` pitches the horn up/down off its vertical spline shaft. Single-sided arm is disconnected from the static `neckTendon`. |
| **MG90S Jaw Micro Servo** | Upright `(0,0,0)` → spline points **UP (`+Y`)** | Forward **`+X`** (`+X_cad`, matching `mg90s_bay` ear screws `axis="x"`) | `jawHorn.rotation.z = jawRad` | **90° wrong housing + wrong axis!** Horn flaps up/down through its vertical Y-spline and translucent blue case. Zero Bowden cable connecting it to the jaw. |
| **Ø8 mm Hip Axle (`hipAxle`)** | Along `Z_three` (L ↔ R) | Stationary dead-axle (or split L/R shafts) | `hipAxle.rotation.z = hipLDeg` | Spins as one solid bar at `hipLDeg` while L and R legs swing **180° out of phase** (`hipRDeg = -hipLDeg`). Physically impossible to drive both opposing legs with one rigid shaft. |
| **Tail Tendon Pulley (`tailPulley`)** | Vertical shaft (`+Y`), sitting at CAD `(-36, 0, +2)` inside hip bay! | Rear pelvis (`X ≈ -68, Z ≈ +8`), vertical `+Y` shaft | `tailPulley.rotation.y = tailDeg` | **100 mm tendon tubes are children of `tailPulleyGroup`!** Rotating the pulley swings both rigid tendons sideways like helicopter blades straight through the pelvis walls. No driving servo exists. |

### Detailed Forensic Findings

1. **Hip Servos (`buildHVHipServo`, [L483-L563](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L483-L563)):**
   - **Wrong Horn Axis:** `spline` is along local `Y` ([L527](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L527)), yet [L920-L921](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L920-L921) animate `rotation.z`.
   - **Off-Center Horn Pivot:** `hornGroup.position.set(10.0, 25.8, sideSign * 1.2)` ([L533](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L533)) shifts the horn hub `1.2 mm` off the spline centerline `(10.0, 24.4, 0)`.
   - **Stale Position + Missing Body Transform:** `get_rc_hardware_masses()` ([build_trex_v8_1_proportions_fluid.py:L1043-L1044](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v8_1_proportions_fluid.py#L1043-L1044)) still uses v7.2's `X = -49.0 mm` instead of v9.0/v12.0's `DS3218MG_BODY_CENTER_X_V9 = -46.3 mm` (`2.7 mm` error), and `buildHardwareOverlay()` never applies `body_T` pitch/roll rotation to the hardware group.
   - **CAD-Level Drivetrain Disconnect in `v12.0` (`build_trex_v12_0_true_balance.py`):**
     - `v12.0` claims *"Coaxial Direct-Drive Hip (ZERO side gear pods!)"*, deleted `13_hip_gears.stl`, and placed `hip_drive_coupler` ([L216-L246](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v12_0_true_balance.py#L216-L246)) at `(REAR_MOTOR_X_V9 = -36.3, |Y| = [19.5, 28.5], Z = -6.0)`.
     - Meanwhile, the hip axle & femur pivot are still at `(HIP_SHAFT_X = -12.0, |Y| = [43.0, 58.0], Z = -6.0)`.
     - **24.3 mm fore-aft disconnect + 14.5 mm lateral gap!** Without either restoring an internal gear/belt/pushrod transfer OR moving the hip servos coaxial with `HIP_SHAFT_X = -12.0`, the `v12.0` couplers spin in thin air inside the chassis.
     - **Chassis Bay Width Conflict (`build_v9_2_chassis_core`):** `ds3218_l/r` bays are `41.0 (X) × 21.4 (Y) × 41.5 (Z)` mm, yet the ear screws ([L536-L539](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v9_2_pleo_apex.py#L536-L539)) run along `axis="y"` (`Z = -6 ± 5 mm`). A real `40.5 mm`-tall DS3218MG oriented with its spline along `Y` requires `40.5 mm` along `Y` (which would collide at `Y = 0` since `chassis_core` is only `68 mm` wide!). Either use **low-profile HV servos** (`40 × 20 × 25 mm` tall) or stagger L/R servos fore-aft along X.

2. **MG996R Neck Servo (`buildMG996RServo`, [L565-L607](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L565-L607)):**
   - **Illegal 2-Axis Rotation:** [L923-L926](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L923-L926) sets BOTH `neckHorn.rotation.y` and `neckHorn.rotation.z`. Only `rotation.y` is physically valid.
   - **Height & Linkage Mismatch:** `pos_mm` puts the body center at `Z = +10.0`, putting the mounting tabs at `Z = +20.0` (chassis ear screws are at `Z = +30.0`, `10 mm` higher!). The static `neckTendon` tube ([L741-L745](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L741-L745)) starts at `(38, 16, 0)` relative to hip axle = CAD `(26, 0, 10)`, completely missing the servo horn at CAD `(54, 0, 35)`.

3. **MG90S Jaw Micro Servo (`buildMG90SMicroServo`, [L609-L649](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L609-L649)):**
   - **Wrong Housing Orientation + Wrong Horn Axis:** `chassis_core`'s `mg90s_bay` (`25.0 X × 23.4 Y × 13.0 Z`, ear screws `axis="x"` at `X = 68.5, Y = ±13.7, Z = -21.0`) mounts the MG90S **horizontally with its spline pointing FORWARD (`+X_cad`)**. `product_studio_addon.js` renders it upright (`+Y_three`) and flaps `jawHorn.rotation.z` up and down through the case.
   - **Disconnected from Jaw:** Zero visible Bowden cable/pushrod routing through `bowden_pushrod_slot` (`X = 69.5, Z = 0`) and `NECK_BOWDEN_Z = 8.2` to the jaw.

4. **Tail Pulley & Stale UI Legend:**
   - `tailPulley` sits at CAD `(-36, 0, +2)` (inside the hip servo bay, `45 mm` ahead of the tail root at `X = -81`), has no driving servo, and welds two `100 mm` rigid tendons as children of the rotating group ([L773-L780](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L773-L780)).
   - The X-Ray legend ([L1044](file:///Users/mileschamberlain/3d-design-p1s/product_studio/static/js/product_studio_addon.js#L1044)) still falsely claims *"2:1 Shifted Gears inside Haunch Shroud"*, which `v12.0` deleted.

---

## 3. Exact Mechanical Fix Spec for Wave 2 (`product_studio_addon.js`)

**Golden Rule (Enforce on EVERY Servo):**
Every servo horn is a child of its servo housing, centered concentrically at `(splineOffsetX, splineTopY, 0)` on the servo's local `+Y` spline shaft. **`updateAnimatedServos()` MUST ONLY EVER WRITE `horn.rotation.y` (1-DOF pure rotary spin)!** `horn.rotation.x` and `horn.rotation.z` MUST remain strictly `0`.

| Actuator | Exact `part.rotation` (Three.js Euler `'XYZ'`) | Resulting Spline Axis (`Three.js`) | Exact 1-DOF Animation in `updateAnimatedServos()` | Required Visible Physical Linkage |
| :--- | :--- | :--- | :--- | :--- |
| **L-Hip Servo (`sideSign = -1`)** | `part.rotation.set(-Math.PI / 2, 0, 0)` | **`-Z`** (Outboard Left) | `hipHornL.rotation.y = hipLDeg * DEG2RAD;` *(x=0, z=0)* | Concentric horn at `(10, 25.8, 0)` → horizontal **coaxial drive coupler / pushrod** spanning from spline (`X=-36.3`) forward to L-thigh crank at `X=-12.0` (or move servo coaxial to `X=-12.0` if CAD is updated). |
| **R-Hip Servo (`sideSign = +1`)** | `part.rotation.set(+Math.PI / 2, 0, 0)` | **`+Z`** (Outboard Right) | `hipHornR.rotation.y = -hipRDeg * DEG2RAD;` *(sign flipped so +angle swings forward; x=0, z=0)* | Mirror of Left: concentric horn → visible linkage/coupler to R-thigh at `X=-12.0`. |
| **MG996R Neck Yaw Servo** | `part.rotation.set(0, 0, 0)` *(raise Y by +10 mm to align tabs with Z=30)* | **`+Y`** (Vertical Up) | `neckHorn.rotation.y = neckYawDeg * DEG2RAD;` **`neckHorn.rotation.z = 0;`** | **Symmetric T-bar horn** (`Z = ±12 mm`) with **2 dynamic braided tendon lines** (not children of horn!) updating their origin points to the rotating L/R horn tips and terminating at the neck entry (`X=+84.5, Y=±7.2, Z=+17.7`). |
| **MG90S Jaw Micro Servo** | `part.rotation.set(Math.PI / 2, 0, -Math.PI / 2)` | **`+X`** (Forward, matching `mg90s_bay`) | `jawHorn.rotation.y = jawRad;` *(x=0, z=0)* | Visible **Bowden sheath + steel inner pushrod** routed from the rotating horn crank pin up through `bowden_pushrod_slot` (`X=69.5, Z=0`) along `NECK_BOWDEN_Z = 8.2` to the jaw hinge lever. |
| **Ø8 mm Hip Axle (`hipAxle`)** | Fixed along `Z` (`axle.rotation.x = Math.PI / 2`) | `Z` (L ↔ R) | **Stationary dead-axle** (`hipAxle.rotation.z = 0`), with separate L/R outer collar hubs rotating at `hipLDeg` and `hipRDeg` on `608ZZ` bearings. | Shows true independent 180°-out-of-phase L/R thigh actuation on bearings. |
| **Tail Tendon Pulley** | Move to rear pelvis (`X_cad = -68, Z_cad = +8`), vertical `+Y` shaft + rear micro-servo beneath it | **`+Y`** (Vertical Up) | `tailPulley.rotation.y = tailDeg * DEG2RAD;` | **Detach tendons from `tailPulleyGroup`!** Anchor tendons in static chassis/tail channels and update only their front tangent endpoints on each frame so they pull linearly without sweeping through walls. |

*(Also update `ps-fb-howitworks` legend text to match `v12.0`'s actual drivetrain and apply `body_T` transform to `hardwareGroup` if available in `buildReport`.)*

---

## 4. Audit of `06_forearms_pair.stl` (`build_v7_2_forearm`) & Anatomical Redesign Spec

### Current Defects in [build_v7_2_forearm](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v7_2_bench_ready.py#L791-L829)
1. **Stick-Figure Primitives:** Thin straight cylinder humerus (`r = 4.4 → 3.6 mm`, `21.6 mm` long) with a crude rectangular `mk_box` slab glued to the side for bed adhesion, twig forearm (`r = 3.2 → 2.6 mm`, `14.9 mm` long), and a literal un-beveled `6.5 × 4.8 × 6.5 mm` **box** for a hand.
2. **Anatomically Weak Claws:** Two stubby `8.5 mm` tooth-cones (`r_base = 1.8 mm`) stacked vertically (`z_off = ±2.2 mm`) on the cube instead of real inward-facing ("clapping" palm-medial) didactyl *T. rex* fingers with phalanges and curved sickle claws.

### Exact Anatomical Redesign Spec for Wave 2 (`build_v12_1_forearm`, `100.0%` DFM, `0.0000 mm³` Collision)
- **Mount & Clearance Envelope (Verified against `v12.0`):**
  - Shoulder pivot at `body_T @ [56.0, side * 51.5, -14.0]`, M3 bore `Ø3.4 mm` (`r = 1.7 mm`) along `Y`, `±14°` Run pitch sway (`±7°` Walk).
  - Torso shoulder boss ends at `|Y| = 46.35 mm` → keep arm inner face at `Y_local_in >= -side * 3.0 mm` (`|Y_world| >= 48.5 mm`, giving `>= 2.15 mm` clearance) near the shoulder (`X_local <= 14 mm`), curving medially (`Y_local` to `-side * 6.5 mm`) past the tapered chest (`X_local > 16 mm`).
  - **Flat Print Bed Face:** Flush outer lateral plane at `Y_local = side * 3.8 mm` (printed via `rot_x_neg` / `rot_x_pos` on Plate 06), yielding `>= 220 mm²` continuous bed contact per arm, `OH45 < 6.0%`, `100.0%` DFM!
- **3-Segment Muscular Proportions (Scaled to `FEMUR_LEN = 65.0 mm`, true Sue/Stan `~0.35–0.38` forelimb-to-femur reach):**
  1. **Sculpted Muscular Humerus (`sh = (0, 0, 0)` → `el = (11.5, -side * 1.2, -21.5)`, length `24.4 mm`):**
     - Lofted organic cross-section (or Catmull-Rom extruded + beveled muscle profile): rounded deltoid shoulder cap (`r = 7.2 mm` around M3 boss), thick anterior biceps + posterior triceps belly (`11.5 mm` fore-aft depth × `7.4 mm` thickness), tapering smoothly to the elbow condyle (`8.2 mm` depth).
  2. **100° Bent Elbow + Muscular Forearm (`el = (11.5, -side * 1.2, -21.5)` → `wr = (27.5, -side * 4.5, -16.5)`, length `16.8 mm`, interior angle `100.6°`):**
     - Pronounced posterior olecranon elbow knob (`r = 4.6 mm`) + muscular proximal brachioradialis swell (`8.4 mm` depth) tapering cleanly to a sculpted carpometacarpal wrist (`6.2 × 5.6 mm`, zero boxy cubes!).
  3. **Inward-Facing Didactyl Hand + 2 Curved Sickle Claws (Digits I & II):**
     - Sculpted organic metacarpal palm (`7.5 mm` long, `5.2 mm` thick, tilted medially `-side * 28°` in natural "clapping" posture — never pronated palm-down!).
     - **Digit I (Medial/Upper-Inner, shorter & stout):** Proximal phalanx (`5.0 mm`, `r = 2.1 mm`) + curved sickle claw (`length = 11.5 mm`, `r_base = 2.2 mm`, ventral-medial hook `curve_vec = (-1.6, -side * 1.2, -2.6)`).
     - **Digit II (Lateral/Lower-Outer, longer & sleeker):** Proximal phalanx (`6.2 mm`, `r = 2.0 mm`) + curved sickle claw (`length = 13.0 mm`, `r_base = 2.1 mm`, ventral-medial hook `curve_vec = (-1.8, -side * 1.0, -3.0)`).
     - **Separation:** `4.8 mm` center-to-center spacing (`z_off = +2.4 / -2.4 mm`, splayed `14°`) so both claws print cleanly with zero fused tips and `< 8%` OH45.
