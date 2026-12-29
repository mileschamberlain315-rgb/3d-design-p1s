# Design #006 Addendum — Motorized Walking T-Rex `v5.0` Build, Wiring & Gait Controller Guide

- **Parent Spec:** [`006_animatronic_trex_dx8.md`](./006_animatronic_trex_dx8.md) *(do NOT edit `build_trex_v4_walker.py`, `build_trex_v4_4_walker.py`, `INDEX.md`, or `BACKLOG.md`)*
- **Target Platform:** Motorized Bipedal Walking T-Rex **`v5.0`** (upgraded from `v4.3`/`v4.4` mechanical chassis)
- **Control Firmware:** [`worker_ralph/firmware/trex_v5_gait_controller.py`](../worker_ralph/firmware/trex_v5_gait_controller.py)
- **Radio System:** **Spektrum DX8** (`2.4 GHz DSMX`) → `Lemon Rx LM0080` *(or `Spektrum AR620`)*
- **Power Architecture:** `2S 1500mAh 25C+ LiPo` → Fuse & Master Switch → **`6V 8A–10A UBEC`** → Star-Ground Servo Rail

> [!IMPORTANT]
> **Brownout Prevention Rule:** Never power `DS3218MG` or `MG996R` servos from the receiver BEC pin, an ESP32/RP2040 `5V` USB pin, or a small linear regulator. Under simultaneous hip + sway stall spikes, current draw briefly exceeds **6–8 A**. Always feed high-current power straight from the **`6V 8A–10A UBEC`** rail to the servos, and route **only `SIG` + shared star `GND`** to the Receiver/MCU!

---

## 1. Exact Bill of Materials (BOM)

Realistic street prices (USD, 2025/2026 hobby retail) for a complete single-unit T-Rex `v5.0` motorized build:

| Category | Part / Specification | Qty | Unit Est. | Subtotal | Role in T-Rex `v5.0` |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **High-Torque Servos** | **DS3218MG** (`20 kg·cm`, digital, waterproof metal gear, `25T` spline, `500–2500 µs`) | 3 | `$18.00` | `$54.00` | Hip Pitch **L**, Hip Pitch **R**, Neck Pitch (high load & CoM cantilever) |
| **Medium-Torque Servos** | **MG996R** (`11 kg·cm`, metal gear, `25T` spline) | 3 | `$8.50` | `$25.50` | Hip Roll Sway, Neck Yaw, Tail Counterbalance Yaw |
| **Micro Servo** | **MG90S** (`2.2 kg·cm`, metal gear micro) | 1 | `$4.00` | `$4.00` | Lower Jaw articulation (`0°–40°` roar) |
| **Bearings (Primary)** | **608ZZ** (`8 × 22 × 7 mm`, shielded steel) | 4 | `$1.00` | `$4.00` | Main hip-pitch & hip-roll double-shear pillow blocks |
| **Bearings (Idler)** | **MR105ZZ** (`5 × 10 × 4 mm`) / **623ZZ** (`3 × 10 × 4 mm`) | 8 | `$0.75` | `$6.00` | Knee, ankle, and `83.0 mm` 4-bar parallel linkage idler pivots |
| **Servo Horns** | **25T CNC Aluminum Round Horns** (M3 tapped, `Ø20–24 mm`) | 6 | `$2.50` | `$15.00` | Zero-slip hub interface for all `DS3218MG` & `MG996R` joints |
| **Fasteners** | **M3 Heat-Set Brass Inserts** (`M3 × 4.0 × 4.6 mm`) | 30 | `$0.10` | `$3.00` | Permanent high-strength threads in P1S PLA/PETG bosses |
| **Fasteners** | **M3 Socket Head Cap Screws (SHCS)** assortment (`6 / 8 / 12 / 16 / 20 mm`, 10.9 black) + M3 nyloc nuts | 1 kit | `$9.00` | `$9.00` | Chassis assembly, clevises, bearing retainers, CNC horn bolts |
| **Battery** | **2S 7.4 V 1500 mAh 25C+ LiPo** (`XT60` or `XT30` plug) | 1 | `$18.00` | `$18.00` | Primary mobile power pack (inside rear torso/ballast bay) |
| **Power Regulator** | **6V 8A–10A Switching UBEC** (Hobbywing / Matek / Castle class, `6.0 V` output) | 1 | `$18.00` | `$18.00` | Dedicated high-current servo rail preventing Rx/MCU brownout |
| **Buffer Capacitor** | **1000–2200 µF 16V Low-ESR Electrolytic Capacitor** | 2 | `$0.75` | `$1.50` | Absorbs regenerative back-EMF & stall transients on servo rail + Rx |
| **Protection** | **10A Mini Blade Fuse Holder** + **SPST Toggle / Slide Switch (10A+)** | 1 set | `$5.00` | `$5.00` | Short-circuit protection & safe instant power cutoff |
| **RC Receiver** | **Lemon Rx LM0080** *(6-ch DSMP/DSMX)* **or** **Spektrum AR620** *(6-ch DSMX)* | 1 | `$20.00` | `$20.00` | Wireless link to **Spektrum DX8** transmitter |
| **MCU (Mode B only)** | **ESP32-DevKitC** *or* **Raspberry Pi Pico (RP2040)** | 1 | `$7.00` | `$7.00` | Reads DX8 commands & executes autonomous 5-phase gait loop |
| **PWM Driver (Mode B)** | **PCA9685 16-Ch 12-bit I2C PWM Servo Driver** | 1 | `$8.00` | `$8.00` | Jitter-free `50 Hz` PWM generation for all 7+ servo channels |
| **IMU (Mode B optional)** | **MPU6050 6-Axis Gyro/Accel Breakout** (`I2C 0x68`) | 1 | `$4.00` | `$4.00` | Closed-loop PD tilt trim stabilization (`±5.0°` clamp) |
| **Wiring & Connectors** | `16 AWG` silicone wire (power), `22 AWG` twisted servo wire, heat-shrink, JST-ZH/DuPont | 1 kit | `$10.00` | `$10.00` | Clean star-ground harness routed through internal spine bore |
| | | | **Total (Mode A)** | **`~$193.00`** | Direct DX8 RC control (no code) |
| | | | **Total (Mode B)** | **`~$212.00`** | Full autonomous walking + IMU stabilization |

*Notes:* Verify servo ear-hole spacing on `trex_v4_00_coupon_varABC.stl` with calipers before final chassis print. Add steel ballast coins/washers inside the hollow tail to fine-tune the center of mass (CoM) over the hip axle.

---

## 2. Star-Ground Power & Wiring Diagram

All heavy return currents from the servos flow **directly** back to the UBEC `GND` bus bar—**never** through the Receiver or MCU PCB traces. A single reference ground wire ties the Star-Ground node to the Receiver/MCU `GND`.

```mermaid
flowchart LR
    BATT["2S 7.4V 1500mAh 25C+ LiPo"] --> FUSE["10A Inline Fuse"]
    FUSE --> SW["Master Power Switch (10A+)"]
    SW --> UBEC["6V 8A-10A Switching UBEC"]

    UBEC -->|"+6.0V (16 AWG)"| RAIL_V["Servo Power Rail (+6V Bus)"]
    UBEC -->|"GND (16 AWG)"| STAR_GND["Star-Ground Bus Node (GND)"]

    CAP["1000-2200 uF 16V Low-ESR Cap"] --- RAIL_V
    CAP --- STAR_GND

    RAIL_V -->|"Power (+6V)"| HIP_SERVOS["DS3218MG x3\n(HipL, HipR, NeckP)"]
    RAIL_V -->|"Power (+6V)"| MED_SERVOS["MG996R x3\n(HipRoll, NeckY, TailY)"]
    RAIL_V -->|"Power (+6V)"| JAW_SERVO["MG90S x1 (Jaw)"]

    STAR_GND -->|"Return (GND)"| HIP_SERVOS
    STAR_GND -->|"Return (GND)"| MED_SERVOS
    STAR_GND -->|"Return (GND)"| JAW_SERVO

    RAIL_V -->|"Diode / Clean 5V Tap"| RX_MCU_PWR["Rx + MCU Logic Supply\n(5V Regulator / BEC Tap)"]
    STAR_GND -->|"Single Ref GND ONLY"| RX["Lemon Rx LM0080 / AR620"]
    STAR_GND -->|"Single Ref GND ONLY"| MCU["ESP32 / RP2040 + PCA9685"]

    RX -->|"SIG + Ref GND ONLY\n(Mode A direct or Mode B Ch1-6)"| MCU
    MCU -->|"I2C (SDA/SCL + 3.3V)"| PCA["PCA9685 16-ch PWM Driver"]
    MCU -.->|"I2C 0x68 (Optional)"| IMU["MPU6050 IMU"]

    PCA -->|"SIG ONLY -> CH0..CH6"| HIP_SERVOS
    PCA -->|"SIG ONLY"| MED_SERVOS
    PCA -->|"SIG ONLY"| JAW_SERVO
```

### Mandatory Wiring Checklist
1. **No Ground Loops:** Connect `Rx GND` and `MCU GND` to the **single Star-Ground bus**; do not daisy-chain servo return wires through the PCA9685 terminal block or MCU headers.
2. **Pull Red (`+V`) Pin from PCA9685 Logic Feed:** Only supply **`6.0 V`** to the PCA9685 `V+` terminal block (servos). Supply **`3.3 V`** separately to PCA9685 `VCC` (logic) from the ESP32/RP2040.
3. **Brownout Buffer Cap Placement:** Solder the **`1000–2200 µF 16V` electrolytic capacitor** directly across the `+6V` / `GND` servo distribution bus as close to the Hip `DS3218MG` taps as physically possible (observe polarity!).
4. **Strain Relief & Cable Routing:** Route all neck and jaw leads through the **Ø18 mm internal hollow spine bore** with a small service loop at the neck-pitch pivot so wires never pinch or snag a stretch cloth sleeve.

---

## 3. Dual Control Modes

### Mode A — Spektrum DX8 Direct (No Code / Immediate Bench & Puppetry Test)

Bind `Lemon Rx LM0080` or `Spektrum AR620` directly to your **Spektrum DX8** (`Acro` or `Heli` blank model named `TREX-V5`). No microcontroller or PCA9685 is required in Mode A.

| DX8 Channel | Stick / Switch | Joint / Servo | Travel Limit (Low / High) | Expo | Dual Rate | Notes |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **CH1 (THR)** | Left Vertical (or Right V) | **Hip Pitch L** (`DS3218MG`) | `68% / 68%` (`-30°..+30°`) | `+25%` | `100% / 65%` | Reverse if leg swings opposite desired |
| **CH2 (AIL)** | Right Horizontal | **Hip Roll Sway** (`MG996R`) | `55% / 55%` (`±18°`) | `+35%` | `100% / 60%` | Gentle center expo prevents tipping |
| **CH3 (ELE)** | Right Vertical | **Neck Pitch** (`DS3218MG`) | `60% / 52%` (`-25°..+22°`) | `+30%` | `100% / 70%` | Mechanical limit check before power-up |
| **CH4 (RUD)** | Left Horizontal | **Neck Yaw** (`MG996R`) | `75% / 75%` (`±40°`) | `+25%` | `100% / 65%` | Smooth head scanning |
| **CH5 (AUX1)** | Flap / Knob / Slider | **Jaw Roar** (`MG90S`) | `0% / 85%` (`0°..40°`) | `0%` | `100%` | Spring-free control for roar poses |
| **CH6 (AUX2)** | 3-Pos Switch (`Sw-B`) | **Tail Sway** (`MG996R`) | `60% / 60%` (`±25°`) | `+20%` | `100%` | Counterbalance trim / manual sway |

#### Recommended DX8 `P-Mix` & Safety Setup (Mode A)
- **`P-Mix 1` (Counterbalance Tail):** Master = **`AIL` (Hip Roll)** → Slave = **`AUX2` (Tail Yaw)**, Rate = **`-65% / -65%`**, Switch = `ON`. Automatically swings the tail opposite torso lean to keep CoM centered.
- **`P-Mix 2` (Optional Dual-Leg Sync):** Master = **`THR` (Hip Pitch L)** → Slave = **`GEAR` / Y-lead (Hip Pitch R)**, Rate = **`-100% / -100%`** for synchronized squat/bow bench testing.
- **`Sw-H` (Throttle-Cut / Pose-Freeze Safety Switch):** Assign `Sw-H` to **Throttle Hold / Override** locking `THR` & `P-Mix` active states to neutral `1500 µs` (`0°`) pose-freeze. Flip `Sw-H` immediately if a foot snags, a horn slips, or before picking up the T-Rex!
- **Bind Failsafe:** Set DX8 preset failsafe to neutral standing pose (`hip_pitch = 0°`, `hip_roll = 0°`, `neck_pitch = 0°`, `jaw = 0°`) so RF loss safely freezes the walker upright.

---

### Mode B — Autonomous Real T-Rex Walk (`DX8 → ESP32/RP2040 + PCA9685`)

In Mode B, the **Spektrum DX8** acts as a high-level command transmitter (Walk Enable/Speed on `THR`, Turn/Look on `RUD`, Jaw Roar on `AUX1`, Pose-Freeze Safety on `Sw-H`), while the **ESP32 / RP2040** executes the smooth, physics-verified **5-phase quasi-static gait** over I2C to the **`PCA9685`**.

#### PCA9685 Channel Map (`50 Hz`, `500–2500 µs`)
| PCA Ch | Logical Name | Servo | Direction | Logical Limits (`deg`) | PWM Span (`µs`) |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **`CH0`** | `hip_pitch_l` | `DS3218MG` | `+1` | `-30° .. +30°` | `1167 .. 1833` |
| **`CH1`** | `hip_pitch_r` | `DS3218MG` | `-1` | `-30° .. +30°` | `1167 .. 1833` |
| **`CH2`** | `hip_roll` | `MG996R` | `+1` | `-18° .. +18°` | `1300 .. 1700` |
| **`CH3`** | `neck_pitch` | `DS3218MG` | `+1` | `-25° .. +22°` | `1222 .. 1744` |
| **`CH4`** | `neck_yaw` | `MG996R` | `+1` | `-40° .. +40°` | `1056 .. 1944` |
| **`CH5`** | `tail_yaw` | `MG996R` | `+1` | `-25° .. +25°` | `1222 .. 1778` |
| **`CH6`** | `jaw` | `MG90S` | `+1` | `0° .. +40°` | `1500 .. 1944` |

#### 5-Phase Quasi-Static Walk Cycle (`DF = 0.62`, `0.75 Hz`)
Each half-stride moves through five sequential quasi-static phases so **at least one foot (and 24% of the full cycle, both feet) is always flat on the ground**:

1. **`SHIFT`** — Double support: torso rolls laterally via the `tanh` curve toward the upcoming stance foot to transfer the vertical CoM projection inside that foot's support polygon.
2. **`LIFT`** — Torso reaches full `-12°` (or `+12°`) roll plateau; the unloaded opposite foot breaks contact cleanly without scuffing the floor.
3. **`SWING`** — Grounded stance leg sweeps back (`+16° → -16°` cosine-eased) while the swing leg advances smoothly forward (`-16° → +16°`).
4. **`PLANT`** — Swing foot descends gently ahead of the hip while torso roll begins unwinding from the plateau.
5. **`CENTER`** — Double support regained; load equalizes across both soles before mirroring into the opposite half-stride.

#### Key Kinematic & Stabilization Equations
- **Duty Factor:** `DF = 0.62` (exceeds minimum stability threshold `DF >= 0.58`; zero airborne frames; `6` double-support frames out of `20`).
- **Cadence:** `f = 0.75 Hz` (`T = 1.333 s` full stride, `dt = 66.67 ms` per keyframe).
- **Lateral Sway (`tanh` plateau):**
  $$\theta_{\text{roll}}(p) = -12.0^\circ \cdot \frac{\tanh\bigl(2.8 \cdot \sin(2\pi p - 54^\circ)\bigr)}{\tanh(2.8)}$$
  The `tanh` shaping concentrates lateral acceleration into double support and holds a steady stance plateau while the swing leg travels.
- **Tail Counterbalance (`180°` out of phase):**
  $$\theta_{\text{tail}}(p) = -10.0^\circ \cdot \frac{\theta_{\text{roll}}(p)}{12.0^\circ}$$
- **Avian Head-Bob Stabilization:**
  $$\theta_{\text{neck,pitch}}(p) = -0.7 \times \theta_{\text{body,pitch}}(p)$$
  Body pitch oscillates at `2×` stride frequency (`±4.5°` at `1.5 Hz`), and neck pitch actively cancels `70%` of that nod so the skull stays menacingly level like a real bipedal theropod/bird.
- **Optional `MPU6050` IMU Balance Loop:** Reads chassis roll & pitch over `I2C (0x68)` and applies a lightweight PD tilt trim (`kp_roll = 0.35`, `kd_roll = 0.05`, `kp_pitch = 0.30`, `kd_pitch = 0.04`) clamped strictly to **`±5.0°`** to reject carpet bumps or floor slope without inducing servo oscillation.

---

## 4. Build, Bench-Test & Pre-Walk Calibration Sequence

1. **Test Coupon First:** Print and caliper-verify `trex_v4_00_coupon_varABC.stl` (`0.20 / 0.30 / 0.40 mm` clearances) before committing full chassis prints.
2. **Heat-Set Inserts & Bearings:** Press all `M3 × 4.0 × 4.6 mm` brass inserts flush with a temperature-controlled iron (`~205–215 °C` PLA / `235 °C` PETG). Seat `608ZZ`, `MR105ZZ`, and `623ZZ` bearings squarely without side-loading races.
3. **Center Every Servo Before Installing CNC Horns:** Run `trex_v5_gait_controller.py` or command `1500 µs` on `CH0..CH6` with **horns detached**. Only then bolt down the `25T` CNC aluminum round horns at exact neutral geometry.
4. **Verify Mechanical Travel & Zero Binding:** Disconnect pushrods and sweep each joint through its logical limits while checking current draw. Confirm **zero** buzzing or stall current at neutral.
5. **Hanging Walk Test (Feet Off Ground):** Suspend the T-Rex by a safety cord from the dorsal spine, engage `Sw-H` off, and run `0.75 Hz` gait cycles for 30 seconds. Check that:
   - `hip_pitch_l` and `hip_pitch_r` move `180°` out of phase with zero leg graze.
   - `hip_roll` leans **over** the grounded stance foot.
   - `tail_yaw` swings **opposite** torso lean.
   - `neck_pitch` stays visually level.
6. **First Floor Walk:** Place on low-pile carpet or rubber mat (not slick tile for first test). Start at `50%` speed (`0.38 Hz`), verify zero brownouts/resets on the Rx/MCU LED, then ramp up to natural **`0.75 Hz`** cadence.

---

## 5. Gait Preview & Verification Script

Run the pure-Python / MicroPython-compatible generator directly to inspect all 20 keyframes, pulse widths (`µs` for `500–2500 µs`), Duty Factor check (`>= 0.58`), and cyclic max jump (`°/step`):

```bash
python3 worker_ralph/firmware/trex_v5_gait_controller.py
```

### Verification Acceptance Gates
- `Configured DF >= 0.58` (**target `0.62`**)
- `Sampled L & R Stance DF >= 0.58`
- `Airborne frames == 0` (**always at least one foot planted**)
- `Max cyclic angle jump <= 8.50°/step` (**zero sudden jerks across `k=19 → k=0` wrap-around**)
- `All PWM pulses inside [500, 2500] µs`
