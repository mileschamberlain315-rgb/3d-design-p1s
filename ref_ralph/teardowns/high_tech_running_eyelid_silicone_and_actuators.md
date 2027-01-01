# Reference Tear-Down & Robotics Architecture: Full-Extension Sprint Push-Off, Blinking Eyelids, High-Tech Actuators/Shocks & Silicone Skin (`v009`)

- **Agent Lane:** `ref_ralph/` (Reference Tear-Down + Robotics Electronics Architect + Self-Improving Meta-Ralph Architect)
- **Target Spec:** `ralph_part3_self_improving/SPEC.md` (**`SPEC v009`** — Full-Extension Sprint, Blinking Eyelids & Zero-Limit Silicone/Shell Covers)
- **Copied Reference Archive:** `reference_inputs/user_refs_v9/` (8 user-uploaded reference images archived verbatim, zero copied STLs)
- **Rule Compliance:** 100% original parametric CAD geometry & electronics architecture; zero copyright infringement; `SAFETY_RULES.md` / `.safety.lock` untouched.

---

## 1. Full Re-Evaluation of All User Photos, Videos & Studio Goals

Combining our full visual archive — the original legless animatronic T-Rex head/neck/chest rig (`@dino_kimchi`), the walking T-Rex screen recordings (`@c07arex`), `external_refs/Intellisaurus/`, and the **8 newly uploaded v9 reference images** in `reference_inputs/user_refs_v9/` — clarifies the exact target aesthetic and mechanical bar:

| Source Asset | Local File(s) | Key Visual & Mechanical Findings | Direct Engineering Action for Studio v9+ |
| :--- | :--- | :--- | :--- |
| **BBC *Allosaurus* Sprint GIF Frame** | [`media_1798834676779_0804fc8e.jpg`](file:///Users/mileschamberlain/3d-design-p1s/reference_inputs/user_refs_v9/media_1798834676779_0804fc8e.jpg) | Captures **terminal stance / toe-off** of a true theropod sprint: rear push-off hip drives far rearward (`+38°..+45°`), knee approaches full extension (`155°..165°`), ankle actively plantarflexes onto distal toe tips while torso & tail stay dead-horizontal (`0°..-5°`) and forearms tuck tight. | Replace timid short-stride shuffle with **full-extension sprint push-off kinematics** (`[GATE:FULL_EXTENSION_SPRINT_PUSHOFF]`) + high-speed HV servos + oil-filled RC coil-over Achilles/knee shocks. |
| **Papo Hyper-Realistic *T. rex*** | [`media_1798834676797_322fb0a8.jpg`](file:///Users/mileschamberlain/3d-design-p1s/reference_inputs/user_refs_v9/media_1798834676797_322fb0a8.jpg) | Unbroken muscular caudofemoralis-to-thigh haunch, bulging calf, arched sinewy instep with clear daylight under the ankle, wide-splayed 3-toed tripod feet + elevated Hallux I, fine pebbly scales + **accordion skin pleats concentrated at neck base, groin, posterior knee, and ankle**. | Wrap link-mounted cosmetic shells in **thin (`1.5–2.5 mm`) platinum-cure silicone skin** with molded accordion pleats at flex creases so it looks alive without restricting `curl_ball`, `squat`, or `run`. |
| **User's Real 3D-Printed White *T. rex* Skull (6 Angles)** | [`88803_c813877d.jpg`](file:///Users/mileschamberlain/3d-design-p1s/reference_inputs/user_refs_v9/media_1798834688803_c813877d.jpg) (L-lat), [`88816_dad3d34d.jpg`](file:///Users/mileschamberlain/3d-design-p1s/reference_inputs/user_refs_v9/media_1798834688816_dad3d34d.jpg) (R-lat), [`88830_562e505c.jpg`](file:///Users/mileschamberlain/3d-design-p1s/reference_inputs/user_refs_v9/media_1798834688830_562e505c.jpg) (front-3/4), [`88842_485eec0c.jpg`](file:///Users/mileschamberlain/3d-design-p1s/reference_inputs/user_refs_v9/media_1798834688842_485eec0c.jpg) (occipital rear), [`88860_e16c7948.jpg`](file:///Users/mileschamberlain/3d-design-p1s/reference_inputs/user_refs_v9/media_1798834688860_e16c7948.jpg) (palatal ventral), [`88875_b9e59f3c.jpg`](file:///Users/mileschamberlain/3d-design-p1s/reference_inputs/user_refs_v9/media_1798834688875_b9e59f3c.jpg) (dorsal top) | **Exact pear/V-taper skull geometry**: broad flared posterior temporal box tapering smoothly to a narrow rounded-blunt snout; deep pierced **antorbital, lateral temporal, supratemporal & mandibular fenestrae**; generous **keyhole orbital socket** angled ~25°–30° forward for binocular vision; spacious hollow palatal vault visible from underneath; clean occipital condyle plane at rear. | Match this exact V-taper silhouette & fenestra truss in parametric CAD; exploit the broad rear cranium + deep orbital socket to house an internal **`EMAX ES9051 4.3g`** dual-lid blinking eyelid mechanism while keeping `>= 2.0 mm` cranial roof & occipital walls (`[GATE:ARTICULATED_BLINKING_EYELIDS]`). |
| **Original Legless Animatronic Rig (`@dino_kimchi`) & Walk Video (`@c07arex`)** | `ref_ralph/teardowns/001_trex_drive_videos_teardown.md`, `user_ref_video_swivel_head_teardown.md` | Clean hinge-free continuous muscular neck (zero visible skinny rod or open hinge gap), rhythmic walk-bob (`±4–6 mm`), waist-swivel S-curve yaw (`±12°`), and zero-slab sculpted 3-toed feet. | Keep internal 2-axis bilateral neck pushrods + rounded toroidal cloth/silicone-support neck ribs completely hidden inside a seamless throat/neck sleeve. |
| **`Intellisaurus` Reference Repo** | `external_refs/Intellisaurus/Shell STLs/` (`BL Leg Upper 1/2`, `BL Leg Lower`, `Upper Body Left/Right`, `Tail 1..3`) | Proves the **split bolt-on cosmetic shell** principle: every outer shell fastens strictly to a **single rigid link** (never bridging a joint axis), with circular relief scallops around pivots so mechanical ROM is 100% untouched. | Enforce **`[GATE:ZERO_LIMIT_JOINT_COVERS]`**: bolt-on/snap-on split covers on femur, tibia, torso, and tail segments must verify `0.000000 mm³` collision across full `walk`, `run`, `squat`, `lie_down`, and `curl_ball` sweeps. |

---

## 2. Full-Extension Sprint Push-Off Biomechanics

Standard hobby bipedal walkers shuffle with bent knees (`100°–120°`) and tiny hip sweeps (`±15°`). Real theropod running — exemplified by the BBC *Allosaurus* frame (`media_1798834676779_0804fc8e.jpg`) — relies on **explosive terminal-stance triple extension** (hip + knee + ankle) combined with **elastic tendon rebound**:

### A. Joint Angle & Phase Timing Envelope (1 Gait Cycle = `0%–100%`, Duty Factor $\beta \approx 0.42–0.48$ for fast run / `0.55` for brisk trot)
| Phase (% Cycle) | Biomechanical Event | Hip Angle (`0°` = vertical down, `+` = rearward ext, `-` = forward flex) | Knee Included Angle (`180°` = straight) | Ankle / Mesotarsal Angle (`0°` = neutral, `+` = plantarflex push-off) | Foot / Toe Contact State |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`0%–12%`** | **Touchdown / Impact Absorption** | `-24°` → `-16°` | `135°` → `112°` (eccentric yield) | `-18°` → `-28°` (dorsiflex; **charges Achilles shock!**) | Coplanar tripod pads (Digits II/III/IV) flat at `Z = 0.0 mm` |
| **`12%–32%`** | **Mid-Stance Vault & Weight Transfer** | `-16°` → `+14°` | `112°` → `130°` | `-28°` → `-8°` | Full plantar load; contralateral tail yaw shifts COM toward stance foot |
| **`32%–48%`** | **Terminal Stance / Explosive Push-Off (Toe-Off)** | **`+14°` → `+38°..+45°`** | **`130°` → `155°..165°`** | **`-8°` → `+25°..+32°`** (active plantarflex + **shock spring release!**) | Weight rolls forward onto distal Digit II/III/IV tips (`+12°..+18°` toe dorsiflexion) |
| **`48%–62%`** | **Early Swing / High-Clearance Fold** | `+42°` → `+10°` | `160°` → `88°` (rapid knee tuck) | `+28°` → `-15°` (toe curl clears ground by `>= 18 mm`) | Airborne; cam-slot or active ankle clears floor cleanly |
| **`62%–88%`** | **Mid-Swing Forward Reach** | `+10°` → `-30°` | `88°` → `125°` | `-15°` → `-20°` | Airborne; hip decelerates forward swing |
| **`88%–100%`** | **Pre-Touchdown Retraction (Ground-Speed Matching)** | `-30°` → `-24°` | `125°` → `135°` | `-20°` → `-18°` | Foot retracts rearward at touchdown to eliminate braking impulse |

### B. Kinematic & Structural Requirements for Sprint Push-Off
1. **Required Peak Hip Angular Velocity:** Sweeping `72°` (`-30°` to `+42°`) in `0.22–0.28 s` (at `1.6–2.0 Hz` stride frequency) demands loaded angular speed `>= 320°/s` (`<= 0.18 s/60°` loaded, which requires **`<= 0.10 s/60°` no-load servo rating**!).
2. **Rear Pelvic Clearance:** Rear hip cover and caudofemoralis tail base MUST feature an arched rearward relief pocket so the femur sweeps cleanly to **`+45°` hip extension** with `0.000000 mm³` collision.
3. **Spine & Tail Counterbalance:** During terminal push-off, the **BNO085 9-DOF IMU** commands subtle torso pitch stabilization (`±4°`) and counter-phase tail yaw (`±12°`) to cancel vertical/yaw recoil so the head tracks smoothly forward like a stabilized predator camera.

---

## 3. High-Performance Actuators, Hydraulic Shocks, Blinking Eyelids & Electronics BOM

### A. Hip & Leg Drive Servo Comparison (Stock vs. Sprint-Grade HV Upgrades)
Stock `DS3218MG` (`0.14–0.16 s/60° @ 6.8V`) works for stately walking, but **cannot deliver explosive full-extension sprint push-off** without lagging behind the swing phase. Below is the exact upgrade ladder:

| Servo Model | Type & Voltage | Stall Torque | Speed (`sec/60°`) | Feedback / Interface | Weight / Size | Best Studio Role |
| :--- | :--- | :---: | :---: | :--- | :---: | :--- |
| **`DS3218MG`** *(Stock Baseline)* | Coreless/brushed digital (`6.0–6.8V`) | `20 kg·cm` | `0.14 s` | Open-loop PWM | `60 g` (`40×20×40.5 mm`) | Baseline walk, tail wag, waist-swivel |
| **`DS3235SG`** *(High-Torque HV)* | Coreless stainless-gear (`7.4V` HV) | **`35 kg·cm`** | `0.11 s` | Open-loop PWM | `60 g` (`40×20×38.5 mm`) | Heavy-body Adult *T. rex* hip/knee high-torque carry (`SF >= 4.0×`) |
| **`AGFRC B53BHM`** *(Sprint Champion)* | **Brushless HV** (`7.4–8.4V`), full-CNC Alu case | **`28 kg·cm`** (`@ 8.4V`) | **`0.075 s`** (`@ 8.4V`) | Open-loop PWM (333 Hz) | `55 g` (`40×20×37.5 mm`) | **Primary Sprint Hip & Knee Drive** — `2×` faster than `DS3218MG`, crisp explosive toe-off! |
| **`Savox SC-1258TG`** *(Ultra-Fast Titanium)* | Coreless titanium-gear (`6.0V`) | `12 kg·cm` | **`0.08 s`** | Open-loop PWM | `52 g` (`40.3×20×37.2 mm`) | Fast lightweight *Utahraptor* / *Allosaurus* knee & ankle push-off |
| **`Feetech STS3215`** *(Smart Serial Bus)* | Smart HV serial bus (`7.4V`, `1 Mbps` half-duplex) | **`30 kg·cm`** (`@ 7.4V`) | `0.16 s` (360° magnetic encoder) | **Live Position, Load, Temp, Current & Compliance!** | `55 g` (`45.2×24.7×35 mm`) | **Closed-Loop Compliance & Terrain Adaptation** — senses foot touchdown load without separate FSRs! |

> **Architect's Pick for Full-Extension Sprint Prototype:** **`AGFRC B53BHM`** (or **`DS3235SG`** budget HV) on **Hips & Knees** (`7.4V` dedicated rail) paired with **`Feetech STS3215`** on the research/autonomous variant where live torque-sensing enables soft-landing impedance control.

### B. Oil-Filled RC Coil-Over Shocks (Elastic Tendon) & Micro Linear Actuators
1. **Achilles / Knee Elastic Tendon Damper — 1/10 RC Oil-Filled Coil-Over Shocks:**
   - **Spec:** `55–70 mm` eye-to-eye CNC aluminum threaded-body RC shocks (e.g., **Injora / Yeah Racing / Traxxas GTR 60 mm**), filled with **`35wt` (`~425 cSt`) silicone shock oil** and **soft-medium linear springs (`0.4–0.7 N/mm`)**, mounted via `M3` stainless rod-end spherical pillow balls (`Ø3 mm` bore).
   - **Placement & Kinematics:** Anchored from the **posterior distal femur / upper tibia bracket** down to the **calcaneal heel lever** behind the ankle pivot (true biological *gastrocnemius* / Achilles tendon line of action!).
   - **Dual Physics Benefit:**
     - **Impact Absorption:** Eccentric ankle dorsiflexion (`-18° → -28°`) at touchdown compresses the oil-filled shock, damping impact spikes that otherwise strip servo gears.
     - **Push-Off Energy Return:** Preloaded spring energy releases synchronously with terminal stance (`32%–48%` cycle), assisting ankle plantarflexion (`+25°..+32°`) and slashing peak hip/ankle servo current by ~`20–30%`.
2. **Micro Linear Actuators (`Actuonix PQ12-R` / `L12-R`) — Heavy Jaw & Neck Assist:**
   - **`Actuonix PQ12-R` (`20 mm` stroke, `63:1` or `100:1` gear ratio, `15 g`, `30–50 N` force, RC PWM compatible):** Ideal optional drop-in for **heavy bone-crusher jaw bite** or **neck pitch lift assist** on large/silicone-skinned skulls (`> 250 g`), holding static head pose with **zero idle current** (non-backdrivable leadscrew!).
   - **`Actuonix L12-R` (`30–50 mm` stroke, `50:1`, `34 g`, `22 N` @ `25 mm/s`):** Ideal for **torso waist-pitch / breathing rib expansion** or heavy tail-base elevation.

### C. Articulated Blinking Eyelids (`EMAX ES9051 4.3g` Internal Cranial Mechanism)
Exploiting the generous rear cranial width and deep keyhole orbital socket verified in the 6-angle white skull photos (`media_1798834688803_c813877d.jpg`..`88875_b9e59f3c.jpg`):
- **Actuator:** **`1× EMAX ES9051 4.3g`** digital plastic/micro-gear servo (`19.0 × 8.0 × 18.5 mm`, `0.09 s/60° @ 4.8V`, `0.8 kg·cm`), mounted horizontally inside the **posterior inter-orbital cranial cavity** directly behind the eye sockets (keeping `>= 2.0 mm` solid cranial roof & occipital wall per `[GATE:CRANIAL_ROOF_AND_OCCIPITAL_WALL]`).
- **Dual Opposing Curved Eyelid Shells:**
  - Each orbit houses a fixed glossy acrylic/resin **`Ø14–16 mm` predator eyeball** (painted amber-gold iris + vertical slit pupil) cradled by **two nested spherical-crescent eyelid shells**:
    - **Upper Lid Shell:** `R_inner = R_eye + 0.40 mm`, wall `1.2 mm` (PLA/PETG or cast silicone), sweeps **`0°` (open, tucked under brow ridge) → `48°` downward**.
    - **Lower Lid Shell:** `R_inner = R_eye + 0.40 mm`, wall `1.2 mm`, sweeps **`0°` (open, tucked in jugal rim) → `26°` upward** (anatomically realistic 65/35 upper-to-lower closure!).
  - **Dual-Arm Bell-Crank Linkage:** A single `ES9051` servo horn drives a **central Y-rocker / dual opposing pushrod** (`Ø1.0 mm` music wire in `Ø1.4 mm` clearance guides): pushing the rocker `+35°` closes both upper lids downward and both lower lids upward simultaneously in **`~0.08 s`**!
  - **Expressive Modes:** Full blink (`0.08 s` close, `0.04 s` hold, `0.11 s` open), sleepy/predator squint (`35%` closure), and automatic randomized natural blink every `3.5–7.0 s` in firmware + manual trigger on **Spektrum DX8 Aux switch**.

### D. Controller, 9-DOF IMU, RC Link & Dual-Isolated Power Architecture
```mermaid
flowchart LR
    LIPO["2S/3S 2200mAh 50C LiPo\n(XT60 + 30A Blade Fuse + Master Switch)"] --> UBEC_HV["HV Servo UBEC\n7.4V 10A Continuous (15A Peak)"]
    LIPO --> UBEC_5V["Isolated Logic BEC\n5.0V 3A Low-Noise"]
    UBEC_HV -->|"Power Rail Only + Common GND"| SERVO_BUS["High-Current Servo Bus\n(Hips, Knees, Ankles, Neck, Tail)"]
    UBEC_5V --> MCU["ESP32-S3 or Teensy 4.1\n(100 Hz Balance & Gait Loop)"]
    UBEC_5V --> RX["Spektrum AR620 / Lemon Rx\n(SBUS / SRXL2 from DX8)"]
    UBEC_5V --> MICRO["Micro Servos\n(ES9051 Eyelids + MG90S Jaw)"]
    MCU <-->|"I2C 400kHz / SPI"| IMU["Adafruit BNO085 9-DOF IMU\n(100 Hz Sensor-Fused Quaternions)"]
    RX -->|"UART SBUS/SRXL2"| MCU
    MCU -->|"333Hz PWM (or PCA9685 / Half-Duplex UART)"| SERVO_BUS
    MCU -->|"50Hz PWM"| MICRO
```

| Subsystem | Recommended Part | Key Engineering Justification |
| :--- | :--- | :--- |
| **Main MCU** | **Teensy 4.1** *(or **ESP32-S3-DevKitC**)* | Hardware timers for jitter-free `333 Hz` digital servo PWM, native UART for `SBUS/SRXL2` + `Feetech STS3215` bus, floating-point IK + `100 Hz` closed-loop balance; ESP32-S3 adds Wi-Fi telemetry into `product_studio`. |
| **9-DOF IMU** | **Bosch `BNO085`** *(Hillcrest SH-2 fusion)* | Delivers drift-free `100 Hz` Game Rotation Vector quaternions (pitch/roll/yaw + linear accel) on-chip — powers **active pitch/roll balance** during sprint push-off AND **fall-protection** (auto-tuck/limp if tilt `> 45°` for `> 150 ms`). |
| **RC Receiver** | **Spektrum `AR620`** or **`Lemon Rx DSMP/DSMX` (SRXL2/SBUS)** | Native bind to user's **Spektrum DX8**; single-wire digital `SBUS`/`SRXL2` carries all 8 channels (Throttle=Walk/Sprint speed, Aileron=Turn/Waist-Yaw, Elevator=Neck Pitch, Rudder=Head Yaw, Aux1=Jaw, Aux2=Posture/Squat/Curl, Aux3=Blink/Roar). |
| **Power Isolation** | **Castle Creations `10A` / Hobbywing `10A` HV UBEC (`7.4V`)** + **Pololu `5V 3A` Logic BEC** | **Zero brownout guarantee:** high-current hip sprint spikes (`8–12 A` transient) NEVER dip the `5V` MCU/RX/IMU rail. Add `2200 µF 16V` low-ESR electrolytic cap on the `7.4V` servo rail. |
| **Battery** | **2S `7.4V` (or 3S `11.1V`) `2200 mAh` `50C` LiPo** | Mounted low & hip-centered inside pelvis sump (`|COM_x - hip_x| <= 12 mm`); `50C` rating (`110 A` burst) prevents voltage sag during explosive push-off. |

---

## 4. Realistic Silicone Skin & Intellisaurus-Style Snap-On Joint Covers Guide

To achieve the **Papo *T. rex* unbroken muscular silhouette** (`media_1798834676797_322fb0a8.jpg`) WITHOUT restricting `walk`, full-extension `run`, `squat`, `lie_down`, or `curl_ball`, we use a **2-Layer Hybrid Skin Architecture**:

### Layer 1: Intellisaurus-Style Zero-Limit Split Joint Covers (Rigid PLA/PETG or Semi-Flex TPU 95A)
- **Rule of Single-Link Attachment:** Every rigid cosmetic shell (`Femur_L_Outer/Inner`, `Tibia_L_Shroud`, `Torso_L/R`, `Tail_Seg_1..N`, `Neck_Rib_1..6`) bolts/snaps to **ONE link only** (`M2.5`/`M3` brass heat-set inserts or captive snap clips).
- **Zero-Collision Relief Scallops:** At every joint axis (hip, knee, ankle, waist, neck), adjacent shells maintain `>= 3.0 mm` radial clearance and spherical-arc clearance pockets verified to **`0.000000 mm³` intersection** across ALL extreme postures (`[GATE:ZERO_LIMIT_JOINT_COVERS]`).
- **Surface Texture Under-Form:** Shells are contoured to exact muscular anatomy (Papo thigh drumstick, calf bulge, caudofemoralis taper) inset by **`2.0 mm`** from the final outer silhouette to make room for Layer 2 silicone skin!

### Layer 2: Platinum-Cure Silicone Skin (`Smooth-On Ecoflex 00-30` / `Dragon Skin 10 NV`)
| Parameter | Joint Flex Zones (Neck, Groin/Hip, Knee, Ankle) | Rigid Armor / Flank / Dorsal Scales |
| :--- | :--- | :--- |
| **Silicone Elastomer** | **`Smooth-On Ecoflex 00-30`** (Shore `00-30`, **900% elongation**, ultra-low tensile resistance — zero servo drag!) | **`Smooth-On Dragon Skin 10 NV`** (Shore `10A`, **1000% elongation**, high tear strength `102 pli`, holds crisp Papo scale detail!) |
| **Target Wall Thickness** | **`1.2 – 1.8 mm`** with **molded accordion skin pleats** (2–3 shallow ridges matching Papo crease lines) | **`2.0 – 2.5 mm`** (thicker on dorsal spine/osteoderms) |
| **Internal Reinforcement** | Optional **4-way stretch power-mesh** (`Spandex/Lycra`) embedded ONLY at mechanical snap/screw perimeter anchor tabs (never across the active stretch belly!) | Embedded thin **`TPU 95A` snap-lip ring** (`1.5 mm` thick) at shell seams for tool-free removal & servo maintenance |

### Step-by-Step Bambu P1S Silicone Skin Fabrication Workflow
1. **Print 2-Part Negative Skin Molds on Bambu P1S:** Export inverse outer-scale mold + inner-core offset (`2.0 mm` gap) in **PETG or PLA** (`0.12 mm` layer height for crisp scales; sand/prime or coat with **Smooth-On XTC-3D** to erase FDM layer lines).
   > **CRITICAL PLATINUM-CURE WARNING:** Never use raw SLA resin molds without thorough UV post-cure + heat bake + **`Inhibit X`** barrier — uncured resin sulfur/amines poison platinum silicone! **Bambu P1S FDM PLA/PETG molds are naturally sulfur-free and cure platinum silicone cleanly** after 2 light coats of **`Ease Release 200`**.
2. **Pigment & Mix (`1A:1B` by weight):** Mix **Silc Pig** earth olive/ochre/charcoal base pigments into Part B before combining with Part A. Mix thoroughly for 2 min, degas at `-29 inHg` (or use `Dragon Skin 10 NV` "No Vacuum" pourable formula).
3. **Brush-In / Rotational Cast:**
   - Brush a `0.5 mm` detail coat of `Dragon Skin 10 NV` into the textured scale mold to eliminate air bubbles in scale recesses.
   - Pour or brush `Ecoflex 00-30` across the **neck, groin, knee, and ankle flex zones** (wet-on-wet chemical bond — platinum silicones fuse seamlessly!).
   - Close inner core mold with `M3` alignment bolts and cure `4–5 hours` at `23°C` (`73°F`).
4. **Demold, Paint & Matting:**
   - Wash with isopropyl alcohol, paint mottled Papo striping & dark scale washes using **`Psycho Paint`** (platinum silicone paint base + Silc Pig + `NOVOCS Matte` solvent) — regular acrylics will peel off silicone!
   - Dust lightly with **fumed silica / matte baby powder** or coat with `NOVOCS Matte` to kill shiny plastic glare and give dry reptilian hide texture.
5. **Zero-Limit Attachment & Maintenance:** Snap the cured silicone skin sleeve over the Layer 1 rigid shells using **hidden belly Velcro / magnetic seam or `TPU 95A` snap-lip rails** — the entire skin unzips in `< 30 seconds` for battery swaps and servo access!

---

## 5. `SPEC v009` Meta-Ralph Graduation Summary
Graduated `ralph_part3_self_improving/SPEC.md` from **`SPEC v008` → `SPEC v009`** with 3 new enforceable engineering gates (preserving all 17 prior gates and all 5 locked safety rules):
1. **`[GATE:FULL_EXTENSION_SPRINT_PUSHOFF]`** — Requires true terminal-stance sprint kinematics (`hip_ext = +38°..+45°`, `knee_included = 155°..165°`, active ankle plantarflexion `+25°..+32°` + Achilles elastic shock/tendon return) with `0.000000 mm³` rear pelvic collision.
2. **`[GATE:ARTICULATED_BLINKING_EYELIDS]`** — Requires recessed orbital cavity housing dual opposing curved upper+lower eyelid shells driven by an internal cranial micro-servo (`EMAX ES9051 4.3g`, `<= 0.10 s` blink) while preserving `>= 2.0 mm` cranial roof & occipital wall thickness.
3. **`[GATE:ZERO_LIMIT_JOINT_COVERS]`** — Requires Intellisaurus-style single-link split cosmetic covers (ready for `1.5–2.5 mm` platinum-cure silicone skin) with `0.000000 mm³` shell-to-shell collision across full `walk`, `run`, `squat`, `lie_down`, and `curl_ball` ROM sweeps.
