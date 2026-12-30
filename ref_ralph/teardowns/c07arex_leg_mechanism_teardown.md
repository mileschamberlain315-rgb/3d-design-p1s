# Reference Tear-Down: `@c07arex` Walking T-Rex Leg Mechanism

- **Lane:** `1. Reference Tear-Down (ref_ralph)`
- **Source Video:** Uploaded `v26044gc0000dch9hcnog65nsc8mprfg.mp4` (`58 s`, inspected at high resolution `2 FPS` across straight walk `00:10.0–00:17.5` and turning / side-profile stride `00:42.0–00:51.5`)
- **Reference Cutaways:** `product_studio/uploads/trex_cutaway_body_ref.jpg`, `product_studio/uploads/trex_cutaway_leg_ref.jpg`
- **Copyright Rule:** 100% original parametric P1S engineering extraction — kinematics, proportions, and linkage topology only.

---

## 1. Frame-by-Frame Mechanical Findings

| Timestamp | Observed Behavior | Mechanical Mechanism |
| :--- | :--- | :--- |
| `00:13.0`, `00:17.0` | Swing foot lifts cleanly `~20–30 mm` off the table with clawed toe tips drooping slightly downward-forward | Hip crank drives thigh forward + upper push-rod folds knee; raised heel rotates cleanly without dragging toes |
| `00:13.5`, `00:17.5` | Foot lands flat and squarely on the table with zero ankle flop or oscillation | **Dual-beam parallel Z-shin** mechanically locks foot orientation to the upper leg/hip |
| `00:14.0`, `00:47.5`, `00:48.5`, `00:51.5` | Two distinct parallel structural struts clearly visible along the lower Z-leg with an open slot/gap between them | **Upper & lower parallelogram linkages** (front structural beam + parallel stabilizing link) joined at a **raised digitigrade heel bell-crank** |
| `00:45.0`, `00:51.0` | Tight, low-wobble stance during both straight walking and differential turning | Legs tucked close to narrow lower torso; broad 3-toed flat feet extend forward under the center of mass |
| `00:46.5`, `00:51.5` | Smooth, high-torque hip drive with zero heavy motors hanging off the moving knees or ankles | **Two stacked drive motors behind the hips** driving **hip reduction gears**, keeping moving leg inertia minimal |

---

## 2. Exact 4-Element Leg Topology to Replicate in `T-Rex v8.0`

1. **Rear-Stacked Hip Drive + Hip Reduction Gears + Upper Hip-to-Knee Push Rod (Orange Link):**
   - Keep the two `DS3218MG` servos stacked behind the hip inside the pelvis/tail root driving the `2:1` spur gear stage (`Z=14` → `Z=28`).
   - Add an **eccentric hip crank + front-upper hip-to-knee push rod** (matching the orange beam in `trex_cutaway_leg_ref.jpg`) running parallel-forward of the femur to a **knee clevis/bell-crank**. As the hip gear rotates, the push rod mechanically bends and extends the knee — **no knee servo needed**.

2. **Upper Parallelogram — Femur/Tibia Stabilizing Link (Upper Yellow Link):**
   - Behind/above the main structural shin (`tibia`), add a **parallel upper stabilizing link** connecting the knee bell-crank to the **raised digitigrade heel bell-crank** (red triangular rocker in `trex_cutaway_leg_ref.jpg`).
   - Equal link lengths + matched pivot offsets form a true 4-bar parallelogram so heel-rocker angle tracks the upper leg smoothly through the entire stride.

3. **Lower Parallelogram — Double-Beam Parallel Z-Shin / Metatarsus (Lower Yellow Link + Grey Beam):**
   - From the **raised digitigrade heel bell-crank** down to the foot, run **two parallel beams with a visible open gap**:
     - Front structural metatarsus beam (load-bearing)
     - Rear parallel stabilizing link (pitch-locking)
   - Both pin into spaced clevis ears on the foot heel block, forming a second 4-bar parallelogram that **holds the broad 3-toed foot flat on stance** and prevents foot flop — **no ankle servo needed**.

4. **Broad, Low-Wobble 3-Toed Clawed Foot with Hinged Curling Toes:**
   - Broad, flat plantar pad extending forward under the center of mass (for rock-solid straight walk & differential turns).
   - 3 sculpted curved claws with hinged curling toe tips (`M3` knuckle + elastic return band) that droop slightly during the `20–30 mm` swing clearance and press flat on stance touchdown.

---

## 3. Delta vs. `T-Rex v7.2.1` Baseline

| Feature | `v7.2.1` Baseline | `v8.0` Target (`@c07arex` Replication) |
| :--- | :--- | :--- |
| Knee drive | Static hip-to-knee angle (single outer link) | **Hip crank + front-upper hip-to-knee push rod** (orange link) |
| Tibia (knee → heel) | Single solid beam | **Dual-beam upper parallelogram** (front tibia + parallel upper stabilizing link) |
| Heel joint | Simple clevis pin | **Raised digitigrade triangular heel bell-crank** (red rocker) coupling upper & lower parallelograms |
| Metatarsus (heel → foot) | Single beam + 1 outer rod | **True double-beam parallel Z-shin** with visible open gap pinning into dual spaced foot heel ears |
| Stance & Footprint | `198.1 mm` wide cheeks | Tighter cheek/linkage tuck while maintaining `0.0000 mm³` collision & `20/20` STABLE CoM margin |
