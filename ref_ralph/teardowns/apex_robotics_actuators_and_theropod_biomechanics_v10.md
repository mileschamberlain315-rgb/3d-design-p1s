# Reference Tear-Down & Robotics Architecture: Apex Robotics Actuators, Theropod Biomechanics & Museum-Scale P1S Architecture (`v010`)

- **Agent Lane:** `ref_ralph/` (Apex Robotics Architect & Biomechanics Researcher)
- **Target Spec:** `ralph_part3_self_improving/SPEC.md` (**`SPEC v010`** — Real Actuator Physics, Biomechanical Gait Fluidity & Real Hardware Visuals)
- **Rule Compliance:** 100% original parametric CAD & physics engineering; verified datasheet specifications only; zero copied STLs; `SAFETY_RULES.md` and `.safety.lock` untouched.

---

## 1. Verified Robotics Actuator Lineup & Support Electronics BOM

All mechanical, dynamic, and CAD clearance audits under **`[GATE:REAL_ACTUATOR_PHYSICS]`** and **`[GATE:REAL_HARDWARE_VISUALS]`** MUST reference these exact datasheet dimensions, masses, torque-speed curves, and electrical limits — never generic placeholder cubes or unverified hobby ratings.

### A. Primary & Secondary Actuators (Datasheet-Verified)

| Actuator Model | Class & Drive Topology | Dimensions (`L × W × H` or `Ø × L`) | Mass | Torque / Force Rating | No-Load Speed | Feedback & Control Bus | Nominal Voltage | Primary Studio Role |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **MyActuator RMD-X4-3** | Brushless QDD (6:1 planetary reducer) | `Ø54.0 × 44.0 mm` | `300 g` | `1.5 N·m` rated / `3.0 N·m` peak | `200 RPM` (`1200°/s`) | `16-bit` magnetic encoder, **CAN bus** (`1 Mbps`) | `24V` (or `12–24V` derated bench; `11.1–24V` bus) | Apex museum-scale Adult *T. rex* / *Utahraptor* dynamic hip flexion/extension (compliant backdrivable QDD) |
| **Feetech STS3250** | High-torque 12V serial bus smart servo | `45.22 × 24.72 × 35.0 mm` | `74.5 g` | `50 kg·cm` (`4.90 N·m`) stall | `75.2 RPM` (`0.133 s/60°`) | `360°` (`12-bit`) magnetic encoder, half-duplex UART (`1 Mbps`) | `12.0 V` (`3S LiPo`) | Primary 12V bipedal hip, knee & heavy tail-base drive; live position/load/current telemetry |
| **Feetech STS3215** | Mid-heavy 12V serial bus smart servo | `45.2 × 24.7 × 35.0 mm` | `55.0 g` | `30 kg·cm` (`2.94 N·m`) stall | `45 RPM` (`0.222 s/60°`) | `360°` (`12-bit`) magnetic encoder, half-duplex UART (`1 Mbps`) | `12.0 V` (`3S LiPo`) | Knee, ankle plantarflexion, hip abduction/splay, waist-yaw & proximal tail yaw/pitch |
| **Actuonix PQ12-R** | Micro linear servo (leadscrew, non-backdrivable) | `42.0 mm` closed length (`20.0 mm` stroke) | `21.0 g` | `18–45 N` (gear-ratio dependent: `30:1`–`100:1`) | `15–28 mm/s` | Internal potentiometer, RC PWM | `6.0 V` | Heavy jaw bite-force assist, static neck-pitch hold (zero idle current), breathing ribcage / Achilles preload |
| **KST X08H Plus V6.0** | Full CNC aluminum micro coreless servo | `23.5 × 8.0 × 16.8 mm` | `9.0 g` | `5.3 kg·cm` (`0.52 N·m`) `@ 8.4V` | `0.09 s/60°` (`667°/s`) | Digital coreless PWM | `3.8–8.4 V` (`6.0V`–`8.4V`) | Slim-profile cranial jaw, distal tail rudder yaw, articulated forearm/wrist & Digit II sickle-claw flick |
| **EMAX ES08MD II** | Metal-gear digital micro servo | `23.0 × 11.5 × 24.0 mm` | `12.0 g` | `2.0 kg·cm` (`0.20 N·m`) `@ 6.0V` | `0.10 s/60°` (`600°/s`) | Digital metal-gear PWM | `4.8–6.0 V` | Articulated blinking eyelids (`~0.08 s` snap), secondary neck pitch/roll pushrods, compact jaw |

### B. Power, Compute, Sensing & Structural Hardware BOM

| Subsystem | Exact Part Specification | Key Electrical / Mechanical Parameters | Role in Studio Rig |
| :--- | :--- | :--- | :--- |
| **Main Battery** | **`3S 11.1V 2200mAh 50C LiPo`** | `11.1 V` nom (`12.6 V` charged, `9.9 V` cutoff), **`110 A`** continuous discharge rating, XT60 connector, `~185 g` | Powers 12V smart servo bus & dual UBEC; mounted low/aft in pelvic sump to tune longitudinal COM |
| **Flight/Motion MCU** | **`Teensy 4.1 + CAN`** | ARM Cortex-M7 `@ 600 MHz`, hardware CAN 2.0B/CAN-FD (via `TJA1051`/`MCP2562`), `8×` hardware UARTs (`1 Mbps` Feetech bus), FlexPWM | Runs `500–1000 Hz` closed-loop IK, ZMP/SLIP controller, VOR head stabilization & telemetry |
| **Inertial Sensor** | **`BNO085 9-DOF IMU`** | On-chip ARM Cortex-M0+ SH-2 fusion, `400 Hz` Game Rotation Vector (`< 1.5°` dynamic error), SPI/I²C | Real-time torso pitch/roll feedback (`roll <= 6°`), fall-recovery trigger & VOR neck counter-rotation |
| **RC Telemetry Link** | **`Spektrum AR620 DSMX Rx`** | `6-channel` internal-antenna `2.4 GHz` DSMX receiver, bind-button, telemetry | Manual gait throttle, turn yaw, posture mode (`walk`/`run`/`sprint`/`squat`/`curl_ball`) & blink/roar aux |
| **Power Regulation** | **`10A Dual 12V/6V UBEC`** | Isolated dual rails: regulated **`12.0 V`** (`STS3250`/`STS3215`) + regulated **`6.0 V`** (`PQ12-R`, `ES08MD II`, `KST`, MCU/Rx), `10 A` continuous / `15 A` burst | Prevents brownouts on Teensy 4.1 & AR620 during simultaneous push-off current spikes |
| **Joint Bearings** | **`608-2RS` & `6802-2RS`** | `608-2RS` (`Ø8 × Ø22 × 7 mm`, radial load `3.3 kN`); `6802-2RS` (`Ø15 × Ø24 × 5 mm`, thin-section high-stiffness) | Double-supported hip, knee & ankle clevis cheeks — eliminates radial load on servo output shafts |
| **Output Couplings** | **`25T CNC Aluminum Servo Horns`** | Standard `25T` spline clamping hub (`M2.5` pinch bolt), `M3` tapped multi-hole pitch radius (`16 / 20 / 24 mm`) | Zero-slip torque transfer from `STS3250`/`STS3215` to pushrods & leg linkages |
| **Linkage Pivots** | **`M3 Heim Joints`** | Stainless spherical rod-end bearings (`Ø3.0 mm` bore, `±13°` misalignment angle), threaded `M3` steel pushrods | Zero-backlash 2-axis neck pushrods, knee 4-bar tie-rods, and Achilles shock mounts |

### C. Mandatory Inverse-Dynamics, Droop & Power Equations (`[GATE:REAL_ACTUATOR_PHYSICS]`)

Every motorized joint `j` evaluated across a full gait cycle `t ∈ [0, T]` MUST satisfy:

1. **Full Inverse-Dynamics Joint Torque:**
   $$\tau_{\text{req},j}(t) = \tau_{\text{static},j}(t) \cdot \text{GRF\_factor}(t) + I_{\text{eff},j}(t)\,\alpha_j(t) + b_j\,\omega_j(t)$$
   where $\text{GRF\_factor}(t) \in [1.0, 2.4]$ captures peak dynamic vertical ground-reaction loading (walk `~1.15–1.30× BW`, run `~1.6–2.0× BW`, sprint/leap `~2.1–2.4× BW`), $I_{\text{eff},j}$ is the reflected downstream link inertia about joint $j$, $\alpha_j = \ddot{\theta}_j$ is peak angular acceleration, and $b_j\,\omega_j$ is viscous/bearing/silicone-skin damping.
2. **Actuator Torque-Speed Droop Envelope:**
   $$\omega_{\text{avail},j}(\tau) = \omega_{\text{no-load},j} \cdot \left(1 - \frac{|\tau_{\text{req},j}|}{\tau_{\text{stall},j}}\right)$$
   At every phase sample $t$, the required joint angular velocity must stay strictly inside the linear droop line: $|\omega_{\text{req},j}(t)| \le 0.85\,\omega_{\text{avail},j}(\tau_{\text{req},j}(t))$, with continuous RMS torque $\tau_{\text{RMS},j} \le 0.35\,\tau_{\text{stall},j}$ (for brushed/coreless servos) or $\le \tau_{\text{rated},j}$ (`1.5 N·m` for `RMD-X4-3`).
3. **Battery & UBEC Peak-Current Verification:**
   $$I_{\text{peak}}(t) = \sum_{j} \left(I_{0,j} + \frac{|\tau_{\text{req},j}(t)|}{K_{t,j}}\right) + I_{\text{logic}} \le \min\left(I_{\text{LiPo,cont}},\, I_{\text{rail,max}}\right)$$
   For `3S 2200mAh 50C` (`110 A` pack limit) and `10A Dual UBEC`, verify 6V rail peak `< 10 A` and direct 3S/12V high-current bus stays within connector/wire thermal limits with `< 0.6 V` sag.
4. **Dynamic Zero Moment Point (ZMP) & SLIP Compliance:**
   $$x_{\text{ZMP}} = x_{\text{COM}} - \frac{z_{\text{COM}}\,\ddot{x}_{\text{COM}}}{\ddot{z}_{\text{COM}} + g}, \qquad y_{\text{ZMP}} = y_{\text{COM}} - \frac{z_{\text{COM}}\,\ddot{y}_{\text{COM}}}{\ddot{z}_{\text{COM}} + g}$$
   During walking ($\beta > 0.50$), $(x_{\text{ZMP}}, y_{\text{ZMP}})$ MUST remain strictly inside the ground-contact support polygon with positive margin $d_{\text{ZMP}} > 0$. During low-duty running/sprinting ($\beta \le 0.50$), single-stance ZMP must track smoothly along the stance foot center-of-pressure (heel/MTP → distal Digit III tip) while the Spring-Loaded Inverted Pendulum (SLIP) radial leg stiffness $k_{\text{leg}}$ governs touchdown-to-liftoff vertical impulse.

---

## 2. Peer-Reviewed Theropod Locomotion Comparison

Our three flagship studio species represent three distinct biomechanical niches in theropod paleobiology. Every gait generator in `worker_ralph/` and `product_studio/` MUST enforce species-specific kinematic & dynamic envelopes rather than applying one generic biped cycle to all three.

### A. Paleontological Foundations
1. ***Tyrannosaurus rex* — Heavy Tail-Resonant Brisk Strider (Non-Aerial Adult):**
   - **van Bijlert, van Soest & Schulp (2021), *Royal Society Open Science*:** Modeled the elastic suspension of the massive *T. rex* tail via the interspinous ligaments (`~1000 kg` tail in a `~6–8 ton` adult) and found a natural vertical tail-oscillation frequency of **`~0.66 Hz`**, matching a preferred energy-minimizing walking speed of **`~4.6 km/h` (`1.28 m/s`)**.
   - **Hutchinson & Garcia (2002), *Nature*:** Inverse-dynamics limb-muscle scaling proved an adult *T. rex* could not carry the `>80%` body-mass leg musculature required for high-speed `20 m/s` galloping; fast locomotion was constrained to a grounded fast walk / brisk compliant stride (`~5–11 m/s` upper bound).
   - **Sellers et al. (2017), *PeerJ*:** Multibody dynamic simulation + skeletal bone-stress analysis capped adult *T. rex* top speed at **`~19.8 km/h` (`5.5 m/s` / `~12 mph`)** due to femoral/tibial bending loads — **no true aerial flight phase** at full adult mass, relying instead on long-stride compliant grounding (`β >= 0.50`) and massive caudofemoralis hip-retraction torque.
2. ***Allosaurus fragilis* — Cursorial Pursuit Runner:**
   - Lighter, narrower-bodied Jurassic apex predator (`~1.5–2.3 ton` adult) with higher tibia-to-femur ratio (`T/F ≈ 0.88–0.92`) and longer relative stride length than *T. rex*.
   - Capable of sustained **cursorial pursuit running** with a brief aerial phase at peak sprint (`β ≈ 0.40–0.46`), pronounced terminal-stance triple extension (hip `+38°..+45°`, knee `155°..165°`, ankle plantarflexion `+25°..+32°`), and active tail yaw/pitch damping to keep its hatchet-bite skull level during pursuit.
3. ***Utahraptor ostrommaysi* — Dromaeosaurid Sickle-Claw Sprinter & Leaper:**
   - Heavy-built dromaeosaurid (`~300–500 kg`) combining explosive sprint acceleration with predatory leaping and prey-pinning.
   - **Functionally Didactyl Stance:** Digit II carries the hypertrophied raptorial **sickle claw held hyperextended `>= +8 mm` clear of the ground** during locomotion; weight-bearing occurs strictly on **Digits III and IV** (plus wide sculpted MTP cushion pads for robotic stability without breaking anatomical accuracy).
   - **Stiffened Inertial-Rudder Tail:** Elongated bony prezygapophyses and chevrons lock the distal `~70%` of the tail into a **semi-rigid dynamic stabilizer rod**, while the proximal `2–3` caudal joints remain highly flexible (`±28°` pitch, `±35°` yaw) — allowing instantaneous angular-momentum compensation during high-speed banking turns and aerial leaps.

### B. Quantitative Species Biomechanics Matrix (`[GATE:BIOMECHANICAL_GAIT_FLUIDITY]`)

| Biomechanical Parameter | *Tyrannosaurus rex* (Adult) | *Allosaurus fragilis* (Pursuit) | *Utahraptor ostrommaysi* (Dromaeosaurid) |
| :--- | :---: | :---: | :---: |
| **Walk Duty Factor ($\beta_{\text{walk}}$)** | `0.62 – 0.68` (heavy double-support) | `0.58 – 0.63` | `0.55 – 0.60` |
| **Run / Fast Stride Duty Factor ($\beta_{\text{run}}$)** | `0.50 – 0.54` (grounded fast stride, no true aerial phase) | `0.45 – 0.50` (borderline / brief aerial) | `0.42 – 0.47` |
| **Sprint Duty Factor ($\beta_{\text{sprint}}$)** | `0.48 – 0.51` (maximum compliant push-off, zero jump-drop) | `0.40 – 0.45` (true pursuit aerial phase) | **`0.36 – 0.42`** (explosive sprint / leap) |
| **Stride Ratio ($L_s / H_{\text{hip}}$)** | Walk `0.95–1.15` / Fast `1.45–1.70` | Walk `1.05–1.25` / Sprint `1.85–2.20` | Walk `1.10–1.30` / Sprint `2.05–2.50` |
| **Target Scale Froude Number ($Fr = v^2 / g H_{\text{hip}}$)** | `0.25 – 0.65` (grounded resonant) | `0.50 – 1.40` (cursorial pursuit) | `0.70 – 1.90` (high-impulse sprint) |
| **SLIP Dimensionless Leg Stiffness ($k_{\text{leg}} = k L_0 / m g$)** | `14 – 18` (stiff, low vertical excursion `±8–12 mm`) | `10 – 14` (elastic spring-mass vault `±14–18 mm`) | `8 – 12` (deep crouch & explosive Achilles return `±16–22 mm`) |
| **Stance Ground-Lock Z Error** | `< 1.5 mm` across `100%` of stance | `< 1.5 mm` across `100%` of stance | `< 1.5 mm` across `100%` of stance |
| **Stance Velocity Smoothness** | `C²` continuous (zero acceleration spikes at TD/LO) | `C²` continuous (retraction speed-matched at TD) | `C²` continuous (retraction speed-matched at TD) |
| **ZMP Dynamic Envelope** | Strictly interior (`d_ZMP >= +12 mm` walk / `>= +4 mm` fast) | Interior walk (`>= +8 mm`); CoP sweep along Digit III in sprint | Interior walk (`>= +6 mm`); CoP sweep on Digits III+IV in sprint |
| **Tail Traveling-Wave Phase Lag ($\Delta\phi$)** | `35°–45°` per segment (`T1→T5`), resonant vertical pitch tuned to `2×` stride freq (van Bijlert 2021) | `25°–35°` per segment, brisk anti-phase yaw counter-torque | Proximal `T1–T2` active whip (`15°–20°` lag), distal `T3–T5` **rigid inertial rudder** (`< 5°` flex) |
| **Vestibulo-Ocular (VOR) Head Stabilization** | Gaze pitch/yaw drift `<= ±2.5°` via BNO085 counter-neck IK | Gaze pitch/yaw drift `<= ±2.0°` (predator target-lock) | Gaze pitch/yaw drift `<= ±2.0°` even during `±18°` banking |
| **Peak Body Roll Limit** | `<= 5.0°` (heavy mass stability) | `<= 6.0°` | `<= 6.0°` (active tail rudder roll-damping) |

---

## 3. Museum-Grade Multi-Plate Bambu Lab P1S Scale Architecture

To house real `RMD-X4-3` / `STS3250` / `STS3215` actuators, `6802-2RS` / `608-2RS` double-supported bearing blocks, `3S 2200mAh LiPo`, `Teensy 4.1`, and `M3` Heim-joint pushrods while maintaining anatomical museum fidelity, the studio adopts a **Multi-Plate P1S Scale Architecture**.

### A. Non-Negotiable Bambu Lab P1S Print-Bed Rule
- **Bed Envelope:** Bambu Lab P1S `256 × 256 × 256 mm` (stock `0.4 mm` stainless nozzle).
- **Hard Plate Limit:** Every individual printable `.stl` / `.3mf` plate component MUST fit strictly within **`<= 240.0 mm`** on X, Y, and Z (leaving `16 mm` safety margin for brim, purge line, and exclusion zone).
- **Interlocking Spine & Frame Joinery:** Adjacent chassis sections mate via **keyed dovetail / alignment boss flanges + `M3` brass heat-set inserts** (`Ø4.6 × 5.7 mm` pockets) reinforced by continuous internal `Ø8 mm` carbon-fiber tubes or `3 mm` CNC aluminum spine plates across long spans.

### B. Target Museum-Scale Assembled Envelopes

| Species Platform | Assembled Length (Nose-to-Tail) | Assembled Height (Hip / Crown) | Target Total Mass (w/ Hardware) | Primary Hip / Knee / Ankle Actuators | Multi-Plate P1S Partitioning (`All <= 240 mm`) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Adult *Tyrannosaurus rex*** | **`~900 – 940 mm`** | **`~340 mm`** | `2.6 – 3.4 kg` | Hips: `2× MyActuator RMD-X4-3` (or `STS3250`)<br>Knees: `2× STS3250`<br>Ankles/Waist/Tail: `STS3215`<br>Jaw/Neck/Eyelids: `PQ12-R` + `ES08MD II` / `KST X08H` | **7–8 Plates:** (1) Skull + Jaw (`~195 mm`), (2) Neck Core + Ribs (`~150 mm`), (3) Anterior Torso + Electronics Bay (`~220 mm`), (4) Pelvic Hub + Bearing Cheeks (`~190 mm`), (5) L/R Femora + Tibiae (`<= 210 mm`), (6) L/R Metatarsals + Sculpted 3-Toed Tripod Feet (`<= 180 mm`), (7–8) Proximal & Distal Tail Segments `T1–T5` (`<= 225 mm` each) |
| ***Allosaurus fragilis*** | **`~760 – 800 mm`** | **`~290 mm`** | `1.8 – 2.4 kg` | Hips: `2× STS3250`<br>Knees: `2× STS3215`<br>Ankles/Tail: `STS3215`<br>Jaw/Eyelids/Arms: `KST X08H` + `ES08MD II` | **6–7 Plates:** (1) Horned Lacrimal Skull + `48°` Hatchet Jaw (`~165 mm`), (2) S-Curve Neck (`~135 mm`), (3) Slender Torso + Pelvis (`~215 mm`), (4) Long Cursorial L/R Legs (`<= 195 mm`), (5) Sculpted Tripod Feet (`<= 160 mm`), (6–7) Pursuit Tail `T1–T5` (`<= 210 mm` each) |
| ***Utahraptor ostrommaysi*** | **`~720 – 760 mm`** | **`~280 mm`** | `1.5 – 2.1 kg` | Hips: `2× STS3250` (or `RMD-X4-3` apex)<br>Knees/Ankles: `STS3215`<br>Proximal Tail Rudder: `2× STS3215`<br>Sickle Claw / Jaw / Eyelids: `KST X08H` + `ES08MD II` | **6–7 Plates:** (1) Dromaeosaurid Skull + Jaw (`~150 mm`), (2) Agile Neck (`~130 mm`), (3) Compact Torso + Pelvis (`~200 mm`), (4) High-Impulse Legs + 3-Fingered Arms (`<= 190 mm`), (5) Didactyl Feet + Raised Digit II Sickle Claw (`<= 155 mm`), (6–7) Flexible Base `T1–T2` + Stiffened Inertial-Rudder Rod `T3–T5` (`<= 220 mm` each) |

### C. Real Hardware Visual Fidelity Standard (`[GATE:REAL_HARDWARE_VISUALS]`)
In both parametric CAD exports (`worker_ralph/cad/`) and the live `product_studio/` 3D viewer, internal & exposed robotics hardware MUST be modeled to real datasheet geometry — zero featureless primitive boxes:
1. **QDD Planetary Drums (`MyActuator RMD-X4-3`):** Accurate `Ø54 × 44 mm` anodized aluminum stepped drum housing, rear CAN connector shroud, front output flange with `M3`/`M4` bolt circle, and radial mounting ears.
2. **CNC & Smart Servo Housings (`STS3250`, `STS3215`, `KST X08H Plus V6.0`, `ES08MD II`):** Exact datasheet body envelope, dual mounting ears with `Ø2.5 / Ø3.2 mm` fastener holes, socket-head cap bolts, output gear boss at exact datasheet spline offset, and **25T CNC aluminum multi-hole clamping horns**.
3. **Live Mechanical Linkages & Shocks:** Animated `M3` Heim-joint spherical rod ends, threaded pushrods, `608-2RS`/`6802-2RS` bearing races in double-supported clevis cheeks, `PQ12-R` telescoping linear rod, and oil-filled coil-over Achilles shocks — all verified at **`0.000000 mm³`** boolean overlap across full ROM.
