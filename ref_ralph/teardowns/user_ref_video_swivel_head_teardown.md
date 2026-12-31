# Reference Tear-Down: User Uploaded Walking T-Rex Video (`@c07arex` — `media_1798683724780_8b1b35c0.mov`)

- **Lane:** `ref_ralph/` (Reference Tear-Down — original kinematics, proportions & sculptural anatomy extraction; zero copied STLs)
- **Source:** User-uploaded 8.41 s screen recording (`media_1798683724780_8b1b35c0.mov`, 12 extracted frames `frame_00.jpg`–`frame_11.jpg`)
- **Target Design:** `#006 Walking T-Rex` (`v13.0` → `v13.1`)

## 1. Key Visual & Mechanical Observations (Frame-by-Frame)

### A. Waist-Swivel / Ribbed Flexible Torso (`frame_00`, `frame_02`, `frame_04`, `frame_06`, `frame_08`, `frame_10`)
- Between the massive rounded **pelvic/hip block** and the **front chest/neck assembly**, there is an articulated **waist-swivel hinge** wrapped in **5–6 arched vertical rib-cage segments** (`frame_06`, `frame_08`, `frame_10`).
- **Walking Kinematics:** On every step, the upper torso + neck + head **swivels laterally (yaw ±10°–14°)** and rolls slightly over the stance leg while the tail counter-swings in opposite phase (`frame_02` vs `frame_04` vs `frame_08`). This creates a fluid predatory **S-curve spinal undulation** instead of a stiff brick walking forward.
- **3D-Printable Mechanical Translation:**
  - Vertical **pelvis-to-thorax waist-swivel pivot** (608ZZ / M4 clevis vertical hinge axis `Z` at `X ≈ +16..+24 mm` ahead of the hip shaft) driven by a dedicated **Waist-Swivel Rotary Servo** (`MG996R` mounted vertically with its spline coaxial to the waist hinge — pure 1-DOF rotary yaw, zero sliding or side-load!).
  - **Segmented Rib-Cage Cloth-Support Shells** around the mid-torso that overlap/telescope cleanly during ±12° yaw without pinching cloth or colliding (`0.0000 mm³`).

### B. Realistic Sculpted *T. rex* Head & Muscular Neck (`frame_00`, `frame_04`, `frame_06`, `frame_08`)
- **Snout & Nasal Bridge:** Deep, tall, rounded-boxy snout with an arched **nasal ridge** curving smoothly down to a **broad, blunt rounded nose tip** (never a flat wedge or pointy needle).
- **Brow Ridge & Eye:** Strong overhanging **lacrimal/postorbital brow ridge** framing a recessed, forward-angled circular predator eye (`amber/gold` contrast in render).
- **Jaw & Teeth:** Deep, heavy **mandible (lower jaw)** with a defined chin curve and muscular posterior jaw/cheek bulge (`masseter` region). **Interlocking conical teeth** (8–9 upper maxillary teeth, 6–7 lower dentary teeth) clearly visible along the bite line.
- **Muscular Neck Transition:** Thick, deep neck nearly as tall as the rear skull, seamlessly connecting skull to ribbed thorax with **subtle dorsal neck crest / osteoderm ridges** along the top (`frame_00`, `frame_04`, `frame_06`).

### C. Sculpted 3-Toed Dinosaur Feet — ZERO Flat Slab (`frame_00`, `frame_04`, `frame_06`)
- **No oversized flat snowshoe / ski plate underneath!**
- Each foot is a compact, sculpted **3-toed digitigrade theropod foot**:
  - **3 thick, fleshed-out forward toes** (central digit III longest, digits II & IV splayed ~±22°–26° outward) terminating in **curved talons/claws**.
  - **Thick, rounded metatarsal/ankle column** descending steeply into the toe pad arch.
  - **Inner rear dewclaw (hallux)** tucked cleanly above the rear heel pad.
  - **Footprint Stability:** Achieve 20/20 bipedal static/quasi-static COM stability through **wide, sculpted fleshy toe-pads + heel pad geometry** rather than a flat rectangular board.

### D. Beefy Cloth-Ready Moving Legs (`frame_00`, `frame_04`, `frame_06`)
- **Massive Muscular Thigh (Femur):** Wide, domed drumstick haunch concealing the hip mechanism and blending smoothly into the pelvis.
- **Sculpted Knee, Calf (Tibia) & Metatarsus:** Every moving leg link is enclosed in or shaped as a **thick, contoured anatomical limb volume** — NOT exposed skinny rods. When the legs cycle through walk/run, the moving parts themselves maintain a continuous *T. rex* leg profile so an outer cloth skin drapes cleanly without collapsing or snagging.

### E. Overall Silhouette & Posture (`frame_00`, `frame_02`)
- **Predatory Arched Spine:** Smooth arch over the pelvis, flowing backward into a **thick, continuously tapering muscular tail** (with dorsal spine ridges) and forward into the **ribbed chest, tucked 2-clawed forelimbs, thick neck, and horizontal/slightly forward-pitched skull**.

## 2. Actionable Engineering Targets for `T-Rex v13.1`
1. **Waist-Swivel Hinge:** True mechanical vertical yaw hinge (`±12°`) between pelvis and thorax, driven by a coaxial vertical `MG996R` servo (1-DOF rotary spin) with telescoping/overlapping rib-cage cloth ribs.
2. **Coaxial Direct-Drive Hip Servos:** `0.0 mm` disconnect between hip servo splines and hip shaft (`X = -12.0 mm`), verified mechanically connected in CAD & BOM.
3. **Video-Matched Skull & Thick Neck:** Deep rounded-boxy snout, overhanging brow ridge, recessed eye sockets, heavy mandible, distinct interlocking teeth, dorsal neck osteoderm ridge, zero skinny-stick neck gap.
4. **Zero-Slab Real 3-Toed Feet:** Sculpted 3 forward toes with curved talons + fleshed-out heel pad + inner dewclaw; `20/20` Walk & Run stability without any flat rectangular baseplate.
5. **Beefy Cloth-Ready Moving Leg Shrouds:** Thick muscular femur, calf, and ankle profiles moving cleanly with `0.0000 mm³` collision across all gait phases.
6. **100% P1S Support-Free DFM:** All plates `<= 256 mm`, `100.0%` DFM (`<= 10%` overhang), watertight, packaged as `.3mf`.
