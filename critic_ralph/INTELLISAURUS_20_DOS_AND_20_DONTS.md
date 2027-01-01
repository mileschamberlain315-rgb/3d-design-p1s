# Intellisaurus & Animatronic Dinosaur 20 Do's & 20 Don'ts (`critic_ralph/INTELLISAURUS_20_DOS_AND_20_DONTS.md`)

> **MANDATORY CRITIC GATE (`[GATE:INTELLISAURUS_20_DOS_DONTS]`):** Every animatronic or articulated dinosaur variant (*Adult T. rex*, *Baby Hatchling T. rex*, *Utahraptor*, *Allosaurus*, and future theropods) MUST be audited line-by-line against ALL **20 Do's** and ALL **20 Don'ts** below. Grounded directly in `external_refs/Intellisaurus/` (`DinoWalk.ino`, `Legs STLs/`, `Shell STLs/`, `Frame DXFs/`) and Bambu Lab P1S (`256³ mm`, `0.4 mm` nozzle) animatronic engineering. Any **CRITICAL FAIL** blocks `BENCH-READY` / `SHIP` verdict.

---

## THE 20 THINGS TO DO (Mandatory Engineering & Realism Checklist)

### A. Digitigrade Foot & Zero-Base-Box Stability
- [ ] **ID-DO-01 (Sculpted 3-Toed Articulated Tripod Foot):** Stand every theropod on **3 large, wide-splayed sculpted toes (Digits II, III, IV)** plus a **raised non-contact Hallux (Digit I dewclaw)**, with coplanar fleshy toe pads + rear MTP knuckle cushion pad (`Z = 0.0 mm`) creating a wide organic ConvexHull support polygon.
- [ ] **ID-DO-02 (Arched Metatarsal Instep Daylight):** Elevate the metatarsus (`45°–65°`) cleanly off the ground so there is visible **arched daylight (`>= 4 mm`)** behind the MTP pad and between toes — zero flat rectangular base slabs.
- [ ] **ID-DO-03 (Species-Accurate Pes Geometry):** Match each species' real foot mechanics — *T. rex* stout mesaxonic tripod (`±20°–26°` splay), *Allosaurus* wide-splayed tripod (`±28°–34°`), *Utahraptor* **hyper-retracted Digit II sickle claw (`>= +8 mm` ground clearance)** with reinforced Digits III & IV + rear MTP pad stability.

### B. Endoskeleton, Joint Architecture & Drivetrain
- [ ] **ID-DO-04 (Separate Structural Endoskeleton + Organic Shell):** Follow Intellisaurus's strongest lesson: mount all servos, shafts, electronics, and battery to a **rigid, serviceable inner chassis**, then bolt/snap lightweight split organic shells (`Left`/`Right`) over it for easy bench repair.
- [ ] **ID-DO-05 (Proximal Heavy-Servo Placement):** Keep heavy high-torque servos (`DS3218MG`, `MG996R`) **inside the pelvis/torso near the hip axis**, driving distal knee/neck/tail joints via nested gears or rigid linkages so distal limb inertia stays minimal.
- [ ] **ID-DO-06 (Double-Supported Bearing Cheeks & Through-Shafts):** Support every load-bearing gear, hip, knee, and ankle axis on **both sides** (`>= 2.0–3.0 mm` cheeks) with steel shafts or M3 bolts + nylon locknuts — zero unsupported cantilevers.
- [ ] **ID-DO-07 (Positive Torque Couplings + Axial Spacer Washers):** Transmit servo torque via `4× M3` bolt circles, D-flats, or spline pockets (never friction press-fits), and include **printed/nylon spacer washers** (`Intellisaurus BL Washer.stl` pattern) between moving links to prevent binding.
- [ ] **ID-DO-08 (9-Corner Rigid Linkage & Dynamic Jaw Sweep Audit):** Verify **`0.000000 mm` length drift** and **`0.000000 mm³` collision** on all 2-axis neck pushrods across all 9 extreme Yaw×Pitch corners AND sweep internal jaw servos across `[0°..max_jaw°]` against moving mandibles.

### C. Center of Gravity, Balance & Kinematics
- [ ] **ID-DO-09 (Hip-Centered Longitudinal COM Balance):** Position battery pack (`2× 18650` / 2S LiPo) and tail counterweight so `|COM_x - hip_x| <= 18.0 mm` (full-size) / `<= 12.0 mm` (compact) with `tipping_margin_mm > 0.0` across all `20/20` gait phases.
- [ ] **ID-DO-10 (Active Tail & Neck Counter-Sway):** Couple lateral tail swing (`±15°–30°`) and subtle neck counter-sway into the gait cycle (as in `Intellisaurus DinoWalk.ino` `TailShiftAngle` / `HeadShiftAngle`) to shift COM smoothly over the stance foot.
- [ ] **ID-DO-11 (Software/Radio Zero-Trim Calibration):** Provide per-servo build-offset trims (`Intellisaurus MotorBuildOffsets[]` / DX8 sub-trim) to compensate for `~7°` gear-tooth or 25T servo-horn indexing quantization.
- [ ] **ID-DO-12 (Servo Torque Safety Factor `>= 2.0×`):** Compute peak gravitational + dynamic torque at every hip, knee, neck, and jaw joint from real `trimesh` + hardware masses and verify `SF >= 2.0×` at operating voltage (`6.0–7.4 V`).

### D. Electronics, Power & Cable/Tendon Routing
- [ ] **ID-DO-13 (Dual Isolated Power Rails):** Separate the **MCU/Receiver/Pi logic `5V` BEC** from the **high-current Servo `5V–6V` BEC** (matching Intellisaurus's dual `5V 3A` regulators) so servo stall spikes never brown-out logic or cause runaway twitching.
- [ ] **ID-DO-14 (Internal Protected Wire & Tendon Channels):** Route all servo leads, I2C wires, and braided tendons **inside the structural spine/rib perimeter** with generous service loops across moving joints — zero external snags or pinched wires.
- [ ] **ID-DO-15 (Tilt Cutoff / Endpoint Safety Limits):** Enforce hard mechanical stops AND firmware/radio endpoint limits (e.g., Intellisaurus `±15°` IMU fall guard, jaw `0°–42°` limit) so stalled servos cannot strip gears or overheat.

### E. Organic Silhouette, Bambu P1S DFM & Honest Gating
- [ ] **ID-DO-16 (Organic Silhouette Continuity & Hollow Light Skull):** Sculpt smooth anatomical transitions (barrel chest, filled crocodilian dorsal neck, muscular caudofemoralis thigh, boxy-to-oval-to-circular tail) with a **hollow thin-walled skull (`2.0–2.4 mm`)** so head mass never overpowers the tail.
- [ ] **ID-DO-17 (P1S Safe Envelope & Coplanar Bed Adhesion):** Keep every printable part **`<= 240.0 mm`** per axis with `>= 50 mm²` (`>= 150 mm²` for shells taller than `80 mm`) coplanar flat bed contact at `Z <= 0.25 mm` and `0.15–0.20 mm` elephant-foot chamfers.
- [ ] **ID-DO-18 (Watertight Manifolds, `>= 2.0 mm` Walls & `>= 0.30 mm` Clearances):** Assert `is_watertight == True`, `0` sealed internal voids, `>= 2.0 mm` structural & cranial-roof/occipital walls, `>= 0.30 mm` moving joint clearances, and `r_tip >= 0.55 mm` blunted claws/teeth.
- [ ] **ID-DO-19 (Zero-Overlap Negative Cutters & Bench Maintenance Access):** Verify `0.0000 mm³` overlap across all negative cavity cutters (servo bays, battery sumps, wire tunnels) and ensure every servo/battery can be removed with standard M2/M3 hex drivers without breaking glued shells.
- [ ] **ID-DO-20 (Honest `UNTESTED` Gating + Fit-Test Coupons First):** Keep every unprinted build strictly labeled **`UNTESTED` / `CAD-VERIFIED`**, ship a `varA`/`varB`/`varC` tolerance coupon plate before full prints, and never claim `SHIP` without a logged physical print in `idea-to-print/07_track/TRACKER.md`.

---

## THE 20 THINGS NOT TO DO (Hard Disqualifiers — Must Be 0 Fails)

### A. Foot & Balance Violations
- [ ] **ID-DN-01 (NEVER Add a Flat Rectangular Base Box / Ski-Slab Foot):** Zero blocky rectangular plates, flat sleds, or toy-figurine pedestals under the dinosaur's feet. Stability MUST come from wide, sculpted 3-toed articulated feet + COM balance.
- [ ] **ID-DN-02 (NEVER Collapse the Digitigrade Instep to Plantigrade):** Never flatten the metatarsals onto `Z = 0` like a human/bear foot; theropods walk strictly on their toes with an elevated ankle arch.
- [ ] **ID-DN-03 (NEVER Ground the Hallux or *Utahraptor* Sickle Claw):** Never let Digit I (dewclaw) touch the ground, and never let *Utahraptor*'s Digit II sickle claw drag on `Z = 0`.
- [ ] **ID-DN-04 (NEVER Copy Intellisaurus's Heavy Front-Loaded Head Ratio onto a Biped):** Intellisaurus's `140.8 cm³` head vs `64.3 cm³` tail only survives because it has front legs; on a biped, a heavy solid skull causes immediate nose-dive instability.

### B. Mechanical & Kinematic Disasters
- [ ] **ID-DN-05 (NEVER Mount Heavy Servos at the Knee/Ankle/Snout Tip):** Placing `55–65 g` standard servos distally destroys leg torque margin, balloons rotational inertia, and breaks organic leg proportions.
- [ ] **ID-DN-06 (NEVER Cantilever a Load-Bearing Gear or Hip Shaft):** Single-sided plastic tabs flex under torque, misalign gear mesh, and skip teeth within minutes.
- [ ] **ID-DN-07 (NEVER Rely on Bare PLA Threads or Glue for High-Wear Joints):** Zero self-tapping screws into PLA on moving leg/neck/jaw pivots; use M3 machine bolts + nylon locknuts or brass heat-set inserts.
- [ ] **ID-DN-08 (NEVER Check Servo Clearance Only Statically):** Static-only checks miss dynamic swing collisions (e.g., jaw servo horn hitting moving mandible or neck pushrod binding at `±22° Yaw × ±15° Pitch`).
- [ ] **ID-DN-09 (NEVER Assume Printed Gears/Horns Index at Exact `90.0°`):** Ignoring tooth-pitch quantization (`~7°` in Intellisaurus) causes asymmetric limp gaits and mechanical end-stop crashes.
- [ ] **ID-DN-10 (NEVER Run Aggressive Un-Damped IMU PID During Active Walking):** As Intellisaurus's firmware explicitly warns, raw standing PID fights deliberate gait weight-shifts and induces violent wobble/tip-over.

### C. Electronics, Wiring & Power Mistakes
- [ ] **ID-DN-11 (NEVER Share One 5V Regulator Between Logic & Servos):** High-current servo spikes crash the Arduino/Pi/Rx and lock servos at full stall.
- [ ] **ID-DN-12 (NEVER Pinch Wires in Hinge Scissor Zones or Stretch Under Cloth Skin):** Zero exposed cables crossing sharp pivot edges or protruding outside neck ribs where a stretch sleeve drapes.
- [ ] **ID-DN-13 (NEVER Glue the Electronics Bay Shut):** Trap-gluing batteries, receivers, or servos turns a 2-minute swap into a ruined 20-hour print.

### D. Anatomy, Silhouette & DFM Failures
- [ ] **ID-DN-14 (NEVER Break Species Silhouette Rules):** No upright kangaroo/Godzilla posture, no pronated "bunny hands," no skinny greyhound *T. rex* ribs, no shrink-wrapped hollow skull cheeks on fleshed builds, and no missing *Allosaurus* brow horns or *Utahraptor* 3-fingered arms.
- [ ] **ID-DN-15 (NEVER Leave Exposed Boxy Servo Bricks Breaking the Outer Silhouette):** Even on mechanical/skeletal builds, integrate servo housings cleanly inside the torso/cranial contours with smooth sculpted fairings.
- [ ] **ID-DN-16 (NEVER Allow Paper-Thin Cranial Roofs or Occipital Slivers `< 2.0 mm`):** Hollowing a skull around an `MG90S`/`ES9051` without a multi-point wall probe creates unprintable `< 1.0 mm` blowouts.
- [ ] **ID-DN-17 (NEVER Ship Floating Shells, Non-Watertight Meshes, or Zero-Clearance PIP Parts):** Zero `0.0 mm` mating clearances, zero fused print-in-place hinges, and zero `0.00 mm` needle-sharp tooth/claw apices that fail on a `0.4 mm` nozzle.
- [ ] **ID-DN-18 (NEVER Print Tall Vertical Shells (`> 80 mm`) on Tiny `< 150 mm²` Footprints):** High-aspect torso shells with tiny bed contact detach mid-print on Textured PEI.
- [ ] **ID-DN-19 (NEVER Copy Third-Party STLs/DXFs Verbatim):** Use `external_refs/Intellisaurus/` strictly for architectural & kinematic learning — 100% of our CAD geometry must be original parametric code.
- [ ] **ID-DN-20 (NEVER Fabricate `SHIP` / `TESTED` Status or Cached Metrics):** Always run live `trimesh` + physics + DFM verification on exported STLs and never mark a design `SHIP` before a real physical P1S print is logged.

---

## Omni-Articulation & Multi-Posture Addendum (`ID-OMNI-01..06` — `SPEC v008`)

> **MANDATORY OMNI-ARTICULATION & SUPER-BALANCE ADDENDUM (`[GATE:OMNI_ARTICULATION_POSTURES]` + `[GATE:SUPER_BALANCE_COM]`):** Extends the 20 Do's & 20 Don'ts for multi-axis omni-articulated theropods across `squat`, `lie_down`, `curl_ball`, and `omni_demo` poses.

- [ ] **ID-OMNI-01 (2-Axis Tail Pitch + Yaw Envelope):** Support simultaneous tail pitch (`tail_pitch_deg` across `-28°..+38°`) and lateral yaw counter-sway without segment-to-segment binding, tendon pinch, or pelvis overhang collisions (`0.000000 mm³` collision or explicitly audited clearance).
- [ ] **ID-OMNI-02 (Hip Abduction / Splay Clearance):** Support outward hip abduction (`hip_splay_deg` across `0°..+18°`) with verified femoral-head/pelvis clearance, zero thigh-to-ribcage interference, and full double-supported hip shaft engagement across the entire splay range.
- [ ] **ID-OMNI-03 (Deep Ambush Crouch — `squat`):** Achieve a low, coiled ambush crouch while preserving digitigrade 3-toe + MTP pad ground contact, visible arched instep daylight, and positive tipping margin inside the tripod ConvexHull.
- [ ] **ID-OMNI-04 (Prone Rest — `lie_down`):** Fold hips, knees, ankles, and tail cleanly into a stable prone resting posture with balanced belly/sternum support and zero unphysical ground penetration or severed joint chains.
- [ ] **ID-OMNI-05 (Sleeping *Mei long* Curl-Ball — `curl_ball`):** Coordinate multi-segment neck tuck and tail wrap into a compact sleeping *Mei long* curl-ball posture with `0.000000 mm³` (or explicitly audited) self-clearance between skull, torso, limbs, and tail tip.
- [ ] **ID-OMNI-06 (Super-Balance CG & 20-Key Telemetry):** Verify tight hip-centered COM balance across `walk`, `run`, and `squat` (`20/20` Walk & Run Bare + RC stable), zero-base-box splayed tripod feet providing `>= 1.30×` wider support area than flat bases, and exact 20-key telemetry coverage including `omni_demo` bench sliders (`tail_pitch_deg`, `hip_splay_deg`).
