# SPEC v010 Museum-Grade Apex Robotics — Build, Wiring & Firmware Architecture Guide

> **Status:** `READY_FOR_TEST_PRINT` · **Physical Print Status:** **`UNTESTED`** *(no design may be marked `SHIP` until real print logs, caliper fit deltas, and bench tests are recorded in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md)).*
> **Target Printer:** **Bambu Lab P1S** (`256³ mm` volume, safe envelope `≤ 240 mm`, stock `0.4 mm` stainless nozzle, AMS: **PLA Orange**, **PLA White**, **White Support PLA**).
> **Target Radio:** **Spektrum DX8** (`DSMX` 8-channel transmitter) paired with **Spektrum AR620** receiver.
> **Scope:** Adult Apex T-Rex (`#006`, `1.24×`, `~915 mm`, `~3.0 kg`), Allosaurus (`#011`, `1.50×`, `~769 mm`, `~1.4 kg`), and Utahraptor (`#010`, `1.36×`, `~739 mm`, `~1.2 kg`).

---

## 1. Verified Actuator & Electronics BOM

All masses, voltage rails, and current budgets match the Critic-verified `SPEC v010` Round 2 physics matrix (`APEX_ROBOTICS` grade, `0` P0 defects, `voltage_bus_ok = True`).

### 1A. Adult Apex T-Rex (`#006` · `1.24×` · `~915 mm` · `2,981 g` Walk / `3,017 g` Sprint)

| Qty | Component & Exact Part | Role | Dimensions (mm) | Unit Mass | Voltage Rail & Bus | Peak Draw | Est. Unit Cost |
| :-: | :--- | :--- | :---: | :---: | :--- | :---: | :---: |
| **2** | **CubeMars AK60-6** (V1.1 / V3.0 QDD, 6:1) | L/R Hip Pitch QDD | `Ø78 × 40` | `368 g` | **24V** (`6S` `18–26V`) · CAN 1 Mbps | `~10–12 A` ea | `~$300` |
| **2** | **Feetech STS3250** (50 kg·cm, 25T) | L/R Knee / Spine Pitch | `40 × 20 × 40.5` | `63 g` | **12.0V** (Buck) · TTL UART 1 Mbps | `~3.2 A` ea | `~$35` |
| **2** | **Feetech STS3215** (12V 30 kg·cm, 25T) | Neck Yaw & Tail Whip | `45.2 × 24.7 × 35` | `55 g` | **12.0V** (Buck) · TTL UART 1 Mbps | `~2.4 A` ea | `~$22` |
| **1** | **Actuonix PQ12-R 63:1** (20 mm stroke) | Linear Jaw Actuator | `36.5 × 21 × 15` | `15 g` | **6.0V** (UBEC) · 50 Hz RC PWM | `~0.55 A` | `~$75` |
| **1** | **KST X08H Plus** (Micro HV Digital) | Blinking Eyelids | `23.5 × 8.0 × 16.8` | `9.5 g` | **6.0V** (UBEC, `3.8–8.4V`) · PWM | `~0.8 A` | `~$62` |
| **1** | **6S 2200mAh 50C LiPo** (Tattu / Ovonic, XT60) | Primary Pack (`110 A` cont.) | `106 × 35 × 45` | `365 g` | **22.2V** nom (`19.8–25.2V`) | `23.7 A` sprint | `~$48` |
| **1** | **12V 10A Synchronous Buck** (24V→12V) | Serial Bus Servo Rail | `45 × 32 × 16` | `35 g` | `18–36V` In → **12.0V 10A** Out | `10 A` rated | `~$24` |
| **1** | **Dual 10A UBEC** (2–6S, `6.0V` + `5.0V`) | Micro-Servo & Logic Isolation | `43 × 25 × 12` | `32 g` | `7.4–25.2V` In → **6.0V / 5.0V** | `10 A` cont. | `~$26` |
| **1** | **PJRC Teensy 4.1** (Cortex-M7, 600 MHz) | Main Gait / ZMP Controller | `61 × 18 × 5` | `8 g` | **5.0V** In (`3.3V` logic) | `~0.15 A` | `~$31` |
| **1** | **TI SN65HVD230** (3.3V CAN Transceiver) | Teensy `CAN1` ↔ AK60-6 | `28 × 12 × 5` | `3 g` | **3.3V** (from Teensy) · `120 Ω` term | `~0.02 A` | `~$5` |
| **1** | **Half-Duplex TTL Buffer** (FE-URT-1 / 74HC126) | Teensy `Serial1` ↔ STS Bus | `30 × 15 × 6` | `5 g` | **3.3V/5V** logic · 1 Mbps | `~0.02 A` | `~$8` |
| **1** | **Adafruit BNO085** (9-DOF IMU, STEMMA QT) | Pitch/Roll/Accel SLIP & ZMP | `25.5 × 20.5 × 3.5` | `3 g` | **3.3V** (from Teensy) · I2C 400 kHz | `~0.01 A` | `~$25` |
| **1** | **Spektrum AR620** (`SPMAR620`, DSMX) | DX8 Radio Link (SRXL2/PWM) | `32.1 × 26.4 × 17.9` | `8 g` | **6.0V** (UBEC, `3.5–9.0V`) | `~0.05 A` | `~$42` |

> **Adult T-Rex Totals:** PLA `1,512.57 g` + Electronics & Hardware `1,468.20 g` = **`2,980.77 g` walk** (`3,016.74 g` sprint) · Peak draw `15.33 A` walk / `23.69 A` sprint vs. `110 A` pack rating · Min Dynamic SF `6.32` walk / `2.90` sprint · Est. electronics BOM **`~$1,020`**.

---

### 1B. Allosaurus (`#011` · `1.50×` · `~769 mm` · `~1.4 kg`) & Utahraptor (`#010` · `1.36×` · `~739 mm` · `~1.2 kg`)

Both medium predators share an identical **3S (`11.1 V` nom / `12.6 V` full)** electronics core — no 12V buck or CAN transceiver required because Feetech STS3250 (`9–12.6 V`) and STS3215 (`6–12.6 V`) run directly off the fused 3S bus.

| Qty | Component & Exact Part | Role | Dimensions (mm) | Unit Mass | Voltage Rail & Bus | Peak Draw | Est. Unit Cost |
| :-: | :--- | :--- | :---: | :---: | :--- | :---: | :---: |
| **2** | **Feetech STS3250** (50 kg·cm, 25T) | L/R Hip Drive | `40 × 20 × 40.5` | `63 g` | **3S Direct** (`11.1–12.6V`) · TTL | `~2.0 A` ea | `~$35` |
| **3** | **Feetech STS3215** (12V 30 kg·cm, 25T) | Neck Pitch/Yaw + Tail Whip | `45.2 × 24.7 × 35` | `55 g` | **3S Direct** (`11.1–12.6V`) · TTL | `~1.2 A` ea | `~$22` |
| **2** | **KST X08H Plus** (Micro HV Digital) | Hatchet/Raptor Jaw + Eyelids | `23.5 × 8.0 × 16.8` | `9.5 g` | **6.0V** (UBEC, `3.8–8.4V`) · PWM | `~0.8 A` ea | `~$62` |
| **1** | **3S 2200mAh 50C LiPo** (Tattu / Ovonic, XT60) | Primary Pack (`110 A` cont.) | `105 × 35 × 24` | `188 g` | **11.1V** nom (`9.9–12.6V`) | `4.6 A` sprint | `~$26` |
| **1** | **Dual 10A UBEC** (2–6S, `6.0V` + `5.0V`) | KST, AR620 & Teensy Isolation | `43 × 25 × 12` | `32 g` | `9.9–12.6V` In → **6.0V / 5.0V** | `10 A` cont. | `~$26` |
| **1** | **PJRC Teensy 4.1** + **TTL Half-Duplex Buffer** | Gait / SLIP Controller | `61 × 18 × 5` | `13 g` | **5.0V** In (`3.3V` logic) | `~0.15 A` | `~$39` |
| **1** | **Adafruit BNO085** (9-DOF IMU) | Aerial-Phase & ZMP Balance | `25.5 × 20.5 × 3.5` | `3 g` | **3.3V** (from Teensy) · I2C | `~0.01 A` | `~$25` |
| **1** | **Spektrum AR620** (`SPMAR620`, DSMX) | DX8 Radio Link (SRXL2/PWM) | `32.1 × 26.4 × 17.9` | `8 g` | **6.0V** (UBEC) | `~0.05 A` | `~$42` |

> **Medium Predator Totals:**
> - **Allosaurus (`#011`):** `~841 g` PLA + `~563 g` RC/HW = **`1,404.61 g` walk / `1,439.22 g` sprint** · Peak `3.51 / 4.57 A` · Walk ZMP `+13.41 mm` · Min Dyn SF `7.56 / 3.44` · Aerial lift `+10.41 mm`.
> - **Utahraptor (`#010`):** `~620 g` PLA + `~563 g` RC/HW = **`1,183.63 g` walk / `1,213.24 g` sprint** · Peak `3.23 / 4.05 A` · Walk ZMP `+16.45 mm` · Min Dyn SF `9.92 / 4.52` · Aerial lift `+13.04 mm`.
> - Est. electronics BOM per predator: **`~$418`**.

---

## 2. Mechanical Hardware BOM (Per Dinosaur)

> **Shop Rule:** Never thread M3 machine screws directly into bare PLA on load-bearing or serviceable joints, and never use plastic servo horns on `30–50 kg·cm` Feetech servos.

| Component | Exact Spec / Size | Qty (T-Rex / Med) | Application & Notes | Est. Cost |
| :--- | :--- | :---: | :--- | :---: |
| **Steel Ball Bearings (`608-2RS`)** | `8 × 22 × 7 mm`, ABEC-5+, double rubber seal | `6 / 4` | Hip outboard support, knee & ankle main load pivots | `~$10 / pack` |
| **Thin-Section Bearings (`6802-2RS`)** | `15 × 24 × 5 mm`, chrome steel, rubber seal | `4 / 4` | Spine/pelvis coaxial gimbals & tail-base torsion rings | `~$14 / pack` |
| **25T CNC Aluminum Servo Horns** | Clamping 25T spline, M3 tapped (`16–24 mm` c-t-c) | `4 / 5` | Fits `STS3250` & `STS3215`; blue Loctite 242 on pinch bolt | `~$3–$4 ea` |
| **M3 Spherical Rod Ends (Heim)** | `M3` bore, `18–22 mm` length + M3 threaded rod | `8 / 6` | Knee/ankle pushrods, neck pitch/yaw, jaw linkage (zero bind) | `~$12 / 10pk` |
| **M3 × 6 mm Brass Heat-Set Inserts** | `M3 × 5.7–6.0 mm` (`4.6 mm` OD, Ruthex/CNC Kitchen) | `60 / 40` | Set with soldering iron at **`210–220 °C`** (PLA) flush to boss | `~$12 / 100pk` |
| **M3 Stainless SHCS + Nylocs** | A2-70 (`M3×6, 8, 10, 12, 16, 20 mm`) + washers | `1 kit` | Structural pelvis, servo cages, bearing retention, skin clips | `~$15 / kit` |
| **Dual-Stage RC Oil Coilovers** | **`45–55 mm`** eye-to-eye, aluminum body, **`30 wt`** silicone oil | `2 / 2` | Parallel femur-to-tibia rebound damping for SLIP sprint landings | `~$22 / pair` |
| **Power & Wire Loom** | `12 AWG` silicone (6S), `16 AWG` (12V), `22 AWG` (6V/data), XT60, `40 A` fuse | `1 set` | Add rounded grommets & zip-tie strain relief at every moving exit | `~$20` |

---

## 3. Power & Control Bus Architecture (Zero Brownout / Zero Over-Volt)

> [!IMPORTANT]
> **Hard Safety Invariants (`voltage_bus_ok`):**
> 1. **Never** run `CubeMars AK60-6` on `< 18.0 V` (triggers UVLO; requires `6S` `22.2 V`).
> 2. **Never** connect `STS3250`/`STS3215` (`≤ 12.6 V`), `KST X08H Plus` (`≤ 8.4 V`), `PQ12-R` (`6.0 V`), or `AR620`/`Teensy` to the raw `6S` bus.
> 3. **Star-Ground (`GND`)** all rails at the main distribution board so CAN/UART/PWM signals share a clean reference without motor-current ground bounce.

```mermaid
flowchart LR
    BAT["6S 22.2V 2200mAh 50C LiPo\n(XT60 · 110A Continuous)"] --> SW["Main Switch + 40A Blade Fuse\n+ 1000uF 35V Low-ESR Cap"]

    SW -->|"22.2V Unregulated (12 AWG)"| CANPWR["24V High-Power Bus\n(Star GND + TVS Clamp)"]
    CANPWR --> AKL["CubeMars AK60-6\nLeft Hip QDD (CAN ID 1)"]
    CANPWR --> AKR["CubeMars AK60-6\nRight Hip QDD (CAN ID 2)"]

    SW -->|"22.2V In (16 AWG)"| BUCK["12V 10A Buck Converter\n(Regulated 12.0V Rail)"]
    BUCK -->|"12.0V Power"| STSBUS["Feetech 12V TTL Bus\n(Daisy-Chain 1 Mbps)"]
    STSBUS --> STS50["2x Feetech STS3250\n(IDs 1-2: Knees/Spine)"]
    STSBUS --> STS15["2x Feetech STS3215\n(IDs 3-4: Neck/Tail)"]

    SW -->|"22.2V In (18 AWG)"| UBEC["Dual 10A UBEC\n(Isolated 6.0V + 5.0V Rails)"]
    UBEC -->|"6.0V Servo Rail"| PQ12["Actuonix PQ12-R 63:1\n(Jaw Linear · PWM)"]
    UBEC -->|"6.0V Servo Rail"| KST["KST X08H Plus\n(Eyelid Blink · PWM)"]
    UBEC -->|"6.0V Rx Rail"| AR620["Spektrum AR620 DSMX Rx\n(Bound to Spektrum DX8)"]

    UBEC -->|"5.0V Clean Logic"| TEENSY["Teensy 4.1 Controller\n(200 Hz ZMP/SLIP Loop)"]
    AR620 -->|"SRXL2 / PWM Ch1-6"| TEENSY
    TEENSY -->|"3.3V + I2C (400 kHz)"| IMU["Adafruit BNO085\n(9-DOF Fused IMU)"]
    TEENSY -->|"CAN1 + 3.3V"| SN65["SN65HVD230 CAN Transceiver\n(120 Ohm Terminated)"]
    SN65 -->|"CAN-H / CAN-L Twisted"| AKL
    SN65 -->|"CAN-H / CAN-L Twisted"| AKR
    TEENSY -->|"Serial1 1 Mbps"| TTLBUF["Half-Duplex TTL Buffer\n(FE-URT-1 / 74HC126)"]
    TTLBUF -->|"Half-Duplex Data"| STSBUS
    TEENSY -->|"50 Hz PWM Pins"| PQ12
    TEENSY -->|"50 Hz PWM Pins"| KST
```

### Spektrum DX8 Channel Map & Firmware Loop Architecture (`Teensy 4.1`)

| DX8 Channel | Stick / Switch | Function | Teensy 4.1 Processing |
| :---: | :--- | :--- | :--- |
| **CH1 (THR)** | Left Vertical | Forward/Reverse Velocity (`-1..+1`) | Scales stride length & SLIP push-off energy |
| **CH2 (AIL)** | Right Horizontal | Turn Yaw / Neck Tracking | Differentials hip phase + counter-swings tail (`STS3215`) |
| **CH3 (ELE)** | Right Vertical | Torso Pitch / Crouch Height | Adjusts hip/knee posture & head stabilization |
| **CH4 (RUD)** | Left Horizontal | Jaw Open (`0..38°` T-Rex / `0..48°` Allo) | Drives `PQ12-R` or `KST X08H Plus` with soft-stop limits |
| **CH5 (GEAR)** | 3-Pos Switch (`F-MODE`) | Gait Mode: `0 = Idle`, `1 = Walk (ZMP)`, `2 = Sprint (SLIP)` | Switches between static ZMP (`+13..+16 mm`) & ballistic SLIP |
| **CH6 (AUX1)** | Momentary / Knob | Roar / Blink / Tail-Whip Macro | Triggers autonomous eyelid blink (`~0.92` peak) & jaw macro |
| **Fail-Safe** | AR620 SmartSafe | Signal Loss / Low Battery (`< 3.5V/cell`) | Smoothly lowers crouch to neutral stance & disables torque |

- **Control Loop (`200 Hz`):** Read `BNO085` quaternion/gyro → compute CoM pitch/roll error → update `AK60-6` MIT-mode (`Kp`, `Kd`, `tau_ff`) over `FlexCAN_T4` (`1 Mbps`) → stream `STS3250/STS3215` goal positions (`1 Mbps` half-duplex) → output `50 Hz` PWM to `PQ12-R` / `KST`.
- **Mandatory Software + Mechanical Hard-Stops:** Enforce firmware angle clamps `2°` inside every printed hard-stop so a command glitch can never stall a `50 kg·cm` servo or `9 N·m` QDD against PLA.

---

## 4. Bambu Lab P1S Multi-Plate Print Settings & First-Print Calibration Checklist

### 4A. Verified Bambu Studio Settings (Stock `0.4 mm` Stainless Nozzle)

| Parameter | Structural Chassis & Legs | Cosmetic Skull / Rib Shells | Notes (`rules/PRINTER_SPECS.md`) |
| :--- | :--- | :--- | :--- |
| **Build Envelope** | **`≤ 240 × 240 × 240 mm`** | **`≤ 240 × 240 × 240 mm`** | All `SPEC v010` plates verified `≤ 232.54 mm` (`100%` DFM) |
| **Layer Height** | **`0.20 mm`** Standard | `0.16–0.20 mm` (variable on skull) | Draft fit coupons first at `0.24 mm` |
| **Wall Loops** | **`4 walls`** (`1.6–2.0 mm`) | `3–4 walls` | Align load paths along XY extrusion lines |
| **Infill Pattern & Density** | **`25–30%` Gyroid** | `15–20%` Gyroid | **NEVER use Grid infill** (nozzle rubs crossings!) |
| **Filaments (AMS)** | `Slot 1` **PLA Orange** / `Slot 2` **PLA White** | `Slot 2` **PLA White** + `Slot 1` accents | **Flush `Orange → White` `450–600 mm³`** to prevent peach tint |
| **Supports** | Tree (Auto), **`≤ 45°` threshold** | Tree (Auto) + **White Support PLA** | **`Slot 3` White Support PLA = Interface ONLY** (`0 mm` top Z, 2–3 layers; **NEVER structural!**) |
| **Temps & Chamber** | `215–220 °C` nozzle / `55 °C` Textured PEI | `215–220 °C` / `55 °C` PEI | **PROP TOP LID OR CRACK DOOR** (`< 35–40 °C` chamber — prevents PLA heat creep!) |
| **Adhesion & Seams** | `5 mm` outer brim on tall parts · Back seam | Mouse-ear brims · Aligned back seam | Export multi-color plates as **`.3MF`** |

### 4B. Multi-Plate Overview (`SPEC v010`)

- **Adult Apex T-Rex (`#006`):** `15` watertight `.stl`/`.3mf` plates · `1,512.57 g` PLA total · max plate `232.54 mm` · `0` trapped supports.
- **Allosaurus (`#011`):** `9` watertight `.stl`/`.3mf` plates · `~841 g` PLA total · `0..48°` hatchet jaw · `100%` DFM.
- **Utahraptor (`#010`):** `9` watertight `.stl`/`.3mf` plates · `~620 g` PLA total · raised Digit II sickle claw (`10.67 mm` clear) · `100%` DFM.

### 4C. First-Print Calibration Checklist (Run Before Any Multi-Hour Hero Plate!)

1. **Bed Prep:** Wash Textured PEI sheet with **warm water and dish soap** (zero fingerprints) and dry thoroughly.
2. **Ventilation Check:** Confirm P1S **top glass lid is propped open or front door is cracked** for PLA; dry `White Support PLA` if stored humid.
3. **Print 3-Variation Coupon Plate FIRST (`varA` / `varB` / `varC`):**
   - Run at `0.24 mm` draft (`~15–20 min`) testing radial clearances (`varA: 0.15–0.20 mm` tight, `varB: 0.25–0.30 mm` nominal, `varC: 0.35–0.45 mm` moving).
   - **Caliper Check:** Verify `608-2RS` (`22.0 mm` OD) & `6802-2RS` (`24.0 mm` OD) press-fit pockets, `M3×6 mm` heat-set insert bosses (`4.0–4.2 mm` pilot bore), and `STS3250`/`AK60-6` bolt patterns.
4. **First-Layer Camera Verification:** Check the P1S chamber camera **5 minutes** into every plate for clean first-layer squish and zero brim lifting.
5. **Dry-Fit & Bench Power Test (No-Load First):**
   - Verify `12.0 V` Buck and `6.0 V` / `5.0 V` UBEC outputs with a multimeter **before** plugging in Teensy 4.1, AR620, or any servo.
   - Center all servos via Teensy diagnostic sketch **before** tightening 25T aluminum horns or attaching Heim linkages.
6. **Mandatory Physical Tracking Gate (`UNTESTED` → Verified):**
   - **Reminder:** All `SPEC v010` designs (`#006`, `#010`, `#011`, and all `SPEC v007` variants) are currently **`UNTESTED`** in physical plastic.
   - Log every real print (date, filament, temps, caliper fit delta in `mm`, print outcome, and failure photos in `reference_inputs/failed_prints/`) in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md) before promoting any build to `SHIP`.
