# Animatronic 2-Axis Differential Gimbal Neck & Real RC Servo Linkage Engineering Reference

- **Lane:** `ref_ralph/` (Engineering Research Teardown — applied across `#006 T-Rex v16.0`, `#009A Compact M1.1`, `#009B Desktop Micro M2.1`, and `3D Product Studio`)
- **Visual Inspiration:** User-uploaded baby *T. rex* hatchling references (`product_studio/uploads/hatchling_ref_side.jpg`, `hatchling_ref_front.jpg`) + `@c07arex` walking T-Rex video.

## 1. Real 2-Axis Bilateral Differential Gimbal Neck (Both Sides of the Neck)
How professional animatronics (Stan Winston / Disney Imagineering / Jim Henson) achieve fluid 2-axis neck motion without stripping servos:
1. **Central 2-DOF Universal Joint (Cardan Cross-Pin Gimbal):**
   - Anchored solidly to the front thorax spine; carries **100% of axial & gravitational weight** of the neck and head.
   - Cross-pin axes intersect cleanly at the neck root center so pushrods never bind.
2. **Symmetrical Bilateral Servos (`L-Neck` on `+Y` side, `R-Neck` on `-Y` side):**
   - Two identical servos mounted symmetrically on BOTH sides of the anterior thorax with output splines pointing outward (`+Y` and `-Y`) so their horns sweep parallel to the left and right sides of the neck.
3. **Bilateral Pushrods + Ball-Link Rod Ends (BOTH Sides of the Neck):**
   - Rigid threaded rods (`M2` / `M2.5` / `M3`) with **ball-link rod ends** connect the L & R servo horns to symmetrical L & R ball-stud control horns on the neck swashplate/skull collar.
   - Ball links (not rigid pin clevises) prevent binding during combined Pitch + Yaw tilt.
4. **Spektrum DX8 Native V-Tail / Elevon Differential Mixing:**
   - `L_neck_servo_deg = Pitch_deg + Yaw_deg`
   - `R_neck_servo_deg = Pitch_deg - Yaw_deg`
   - **Both move together (`+15° / +15°`):** Neck pitches smoothly **Up / Down** (both servos share 100% of lifting torque!).
   - **Opposite phase (`+20° / -20°`):** Left pulls while right pushes → Entire neck + head **Swivels Left / Right**!

## 2. Textbook RC Servo Mechanical Linkage Rules (Zero Floating / Nonsense Servos)
1. **90-Degree Neutral Rule:** At electronic center (`0°`), every servo horn sits strictly `90°` perpendicular to its pushrod for symmetric linear travel.
2. **Mechanical Advantage (Inner Servo Hole → Outer Control Horn):** Shorter lever arm on servo (`R = 10–14 mm`), longer lever arm on driven bone (`R = 16–22 mm`) multiplies torque and improves angular resolution.
3. **Dead-Axle + Dual-Bearing Load Isolation:** Heavy walking joints (hips, knees, ankles, neck gimbal, tail pivot) ride on stationary **dead axles + ball bearings** (`608ZZ` / `MR105ZZ` / `MR84ZZ`). Servos transmit **pure 1-DOF rotary torque only** — never radial/cantilever weight.
4. **1.5×–2.0× Dynamic Torque Safety Factor & Zero-Binding EPA:** Every servo sized `>= 2.0×` peak dynamic load with a dedicated `5V/6V` high-amp UBEC (`8A` Full-Size, `3A` Compact/Micro) so voltage never sags.
5. **Visual Mechanical Honesty in 3D Product Studio:** Every 3D servo must sit at its exact edition-specific CAD coordinates and show its **complete physical chain**: `Servo Case → 90° Horn → Ball-Link/Clevis + Live Pushrod (or Stepped Coupler + Dead Axle) → Driven Bone`.

## 3. Finished Organic Cloth-Skin Target (`hatchling_ref_side.jpg` & `hatchling_ref_front.jpg`)
- **Palette:** Warm burnt-orange / amber-rust base with mottled charcoal-brown dorsal stripes & osteoderm bumps, creamy pale-ochre ventral belly/throat, glossy dark amber-ringed predator eyes, pinkish-coral inner mouth, ivory curved teeth, and dark curved talons.
- **Live 3D Cloth Mode:** Procedural reptilian/fabric canvas texture + bump/roughness shading applied directly onto the live-moving 3D dinosaur mesh in `3D Product Studio` so the cloth skin moves in lockstep with `Walk 3D`, `Run`, and `🎛️ Servo Test Bench`, and cross-fades cleanly with `🔧 Full Build` X-Ray.
