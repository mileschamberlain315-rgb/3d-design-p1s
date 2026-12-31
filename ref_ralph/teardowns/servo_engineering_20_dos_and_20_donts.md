# Robotic & RC Servo Engineering: **20 Do's & 20 Don'ts**

- **Lane:** `1. Reference Research (ref_ralph)`
- **Core Fact (First Principles):** A standard RC/robotic servo is strictly a **1-DOF rotary actuator** — its body is bolted rigidly to the frame, and **ONLY its output spline shaft/horn spins around that single shaft axis**. A servo never moves up and down on its own; turning rotary spin into linear push/pull or remote joint articulation requires a **real mechanical linkage** (coaxial shaft, crank + pushrod, or rotary pulley + antagonistic braided tendons).

---

## 20 Things TO DO (`S-DO-01` – `S-DO-20`)

1. **`S-DO-01` Respect Strict 1-DOF Rotary Kinematics:** Mount every servo housing rigidly to the frame and spin ONLY its output horn around its single spline axis.
2. **`S-DO-02` Isolate Radial & Axial Loads with External Bearings:** Support every heavy joint (hips, knees, shoulders) with independent ball bearings (`608ZZ`) so the servo spline transmits **pure rotational torque only**, never body weight or side bending.
3. **`S-DO-03` Anchor High-Load Linkages in Double Shear:** Sandwich clevis pins and linkage bolts between two structural ears so fasteners experience pure shear instead of cantilever bending.
4. **`S-DO-04` Use 80–90% of Electronic Servo Travel:** Size horn-to-lever arm ratios mechanically so full joint motion uses ~80–90% of the servo's PWM sweep (maximizing torque & positional resolution).
5. **`S-DO-05` Stay Inside the ±45°–±60° Pushrod Sweet Spot:** Keep crank-to-pushrod angles well away from `0°` / `180°` toggle dead-centers where force spikes stall gears.
6. **`S-DO-06` Keep Servo Arm & Driven Lever Coplanar:** Align the servo horn plane parallel to the driven control horn plane so the pushrod never binds laterally.
7. **`S-DO-07` Design Pushrods Primarily for Tension (Pull):** Pull loads never buckle; when compression (push) is required, shorten the span, thicken the rod, or run inside a guided Bowden sleeve.
8. **`S-DO-08` Use Spherical Rod Ends / Clevises with Slight Play for 3D Arcs:** Accommodate subtle out-of-plane arc geometry so linkages glide without binding.
9. **`S-DO-09` Use Pre-Stretched High-Modulus Tendons:** Use Dyneema/Spectra/Kevlar braided line or micro stainless cable (never stretchy nylon) with inline turnbuckle/tensioner access.
10. **`S-DO-10` Pin Tendon Midpoints & Use Flanged Grooved Pulleys:** Lock the cable midpoint to the capstan/pulley with a set screw or pin and enclose it in flanged grooves so it cannot unspool or cross over.
11. **`S-DO-11` Run Antagonistic (Push-Pull) Closed-Loop Tendons or Preload Springs:** Maintain continuous tension in both directions to eliminate reversal slack/hysteresis.
12. **`S-DO-12` Route Tendons Through Smooth PTFE Liners or Bearing Pulleys:** Avoid sharp plastic corners where Capstan friction grows exponentially with bend angle.
13. **`S-DO-13` Respect Minimum Pulley `D/d` Ratio:** Size pulley pitch diameter `D ≥ 15–20×` cable diameter `d` to prevent strand fatigue and snapping.
14. **`S-DO-14` Power Servos from a Dedicated High-Current Switching UBEC (`8–10A`):** Size power rails for simultaneous peak/stall current (`2.5–3.5 A` per heavy hip servo), completely isolated from microcontroller logic.
15. **`S-DO-15` Share a Solid Common Ground + Bulk Low-ESR Capacitance:** Tie UBEC GND, servo GND, and MCU/Rx GND solidly together and place `1000–4700 µF` low-ESR electrolytic capacitors across the servo bus to prevent brownouts.
16. **`S-DO-16` Use Metal-Gear HV Brushless/Coreless Servos for High-Torque Legs:** Brushless motors eliminate brush wear, run cooler, deliver `2×` faster response (`0.08 s/60°`), and resist stripping under walking shock loads.
17. **`S-DO-17` Use Aluminum 25T Clamping Servo Horns on Heavy Axes:** Plastic horns strip their splines under bipedal impact; clamping aluminum horns lock solidly onto the 25T metal spline.
18. **`S-DO-18` Center Every Servo Electronically (`1500 µs`) Before Attaching Horns:** Always power up at neutral before screwing on horns so mechanical neutral matches electronic neutral.
19. **`S-DO-19` Enforce Software Soft-Starts & Endpoint Limits Inside Physical Hard Stops:** Program PWM travel limits slightly inside mechanical hard stops and ramp up slowly on boot (`Sw-H` safety freeze).
20. **`S-DO-20` Keep Heavy Servos Close to the Center of Mass (Pelvis/Torso):** Bury motors in the torso and transmit motion to lightweight limbs via shafts, linkages, or tendons to slash limb inertia.

---

## 20 Things NOT TO DO (`S-DONT-01` – `S-DONT-20`)

1. **`S-DONT-01` NEVER Animate or Design a Servo Moving Up/Down or on 2 Axes:** A servo body does not float or bob independently, and a single servo horn CANNOT rotate on 2 axes at once.
2. **`S-DONT-02` NEVER Cantilever Heavy Robot Weight Directly Onto a Servo Spline:** Off-axis radial loads bend shafts, ovalize bushings, and strip internal gears.
3. **`S-DONT-03` NEVER Drive a Mechanism Into a Mechanical Hard Stop:** Continuous stall burns out the servo motor and triggers brownouts within seconds.
4. **`S-DONT-04` NEVER Power Heavy Servos Through a Microcontroller `5V` Regulator:** Arduino/ESP32 onboard regulators sag immediately, rebooting the controller mid-step.
5. **`S-DONT-05` NEVER Omit Common Ground Between Isolated Power & Signal Rails:** Floating grounds cause erratic PWM jitter and wild full-throw servo spasms.
6. **`S-DONT-06` NEVER Push Long Slender Unconstrained Wire Pushrods:** Thin rods buckle under compression, losing stroke and jamming linkages.
7. **`S-DONT-07` NEVER Route Linkages Through `0°` or `180°` Toggle Dead-Centers:** Linkage lockup stalls the motor and snaps horns or clevis pins.
8. **`S-DONT-08` NEVER Fix Bad Mechanical Geometry with Tiny Software Endpoints (`20%` Throw):** Compressing travel in code wastes torque, multiplies backlash, and causes visible stepping.
9. **`S-DONT-09` NEVER Stack Loose Multi-Joint Chains Without Preload:** Cumulative backlash across 4–5 sloppy pins turns lifelike motion into shaky jitter.
10. **`S-DONT-10` NEVER Use Plastic Gears or Plastic Horns on Primary Bipedal Hip Drives:** First hard step or stall strips the teeth immediately.
11. **`S-DONT-11` NEVER Wrap Bare Tendons Around Unflanged Flat Drums:** Any momentary slack lets the line jump off the drum and tangle permanently.
12. **`S-DONT-12` NEVER Pull Tendons Over Sharp 3D-Printed Layer-Line Edges:** Layer ridges saw through braided line and add massive hysteresis friction.
13. **`S-DONT-13` NEVER Use Stretchy Monofilament Fishing Line as a Precision Tendon:** Creep permanently ruins neck/tail zero-position calibration.
14. **`S-DONT-14` NEVER Over-Tighten Servo Mounting Screws Without Rubber Grommets/Brass Ferrules:** Crushing plastic ears cracks the servo case and transmits shock straight to the PCB.
15. **`S-DONT-15` NEVER Mix `6.0V` Standard Servos on a Direct `7.4V–8.4V` 2S LiPo Rail:** Over-volting non-HV servos (`MG90S`, `MG996R`) fries their internal H-bridge FETs; feed non-HV servos from a regulated `5V–6V` UBEC!
16. **`S-DONT-16` NEVER Mount Heavy Hip Servos Out on Moving Knees or Ankles:** Distal mass quadruples swing inertia and ruins bipedal balance.
17. **`S-DONT-17` NEVER Leave Servo Wires Unsecured Near Pinch Points or Spinning Shafts:** Moving hips and linkages slice unrouted PWM leads in minutes.
18. **`S-DONT-18` NEVER Place Servos Inside Sealed Airtight Cavities With Zero Thermal Path:** Sustained walking generates heat; give aluminum heatsink cases breathing clearance.
19. **`S-DONT-19` NEVER Ignore Servo Reversal / Mirroring Between Left & Right Legs:** Mirrored L/R hip servos mounted opposite each other must spin in **opposite** PWM directions to walk forward!
20. **`S-DONT-20` NEVER Show Disconnected Floating Servos in a Build Visualizer:** Every rendered servo must sit in its exact CAD bay, spin on its exact shaft axis, and visibly connect to the real mechanical link it drives!
