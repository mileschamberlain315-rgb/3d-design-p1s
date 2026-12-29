# Spektrum DX8 (`DSMX/DSM2`) Programming Guide — Walking T-Rex Mech `v4.2.1`

> **Target Build:** `#006 Walking T-Rex Mech v4.2.1` · **Radio:** Spektrum DX8 (`Gen 2 SPM8000` & `Gen 1 SPM8800`, Mode 2) · **Receiver:** `Lemon Rx LM0080` (6-Ch DSMP/DSMX) · **Power:** `2S 7.4V LiPo` → `8A UBEC @ 6.0V` + `3300 µF 10V` Low-ESR Glitch Cap
> **Actuators:** `2× DS3218MG` (Hips) · `1× MG996R` (Hip-Roll Sway) · `1× MG996R` (Neck Yaw) · `1× MG90S` (Neck Pitch*) · `1× MG90S` (Jaw) · *Setup time: ~5 minutes*
> *(\*If your build uses an `MG996R` on `CH5` Neck Pitch instead of `MG90S`, every setting below is identical — only double-check horn spline `25T` vs `20T`.)*

---

## Quick Controls Cheat Sheet (Mode 2 — Once Programmed)

```text
          [ Switch D (G1: FLAP) ]                   [ Switch H (G1: MIX/HOLD) ]
          3-Pos Jaw Control                         2-Pos Safety Kill / Pose-Freeze
          Pos 0 = Closed (0 deg)                    Pos 0 = LIVE WALK
          Pos 1 = Idle Boom Crack (4 deg)           Pos 1 = FREEZE (Hips 0%, Jaw Closed)
          Pos 2 = Full Roar (38 deg, <40 max)

                  [ R Knob (G1: AUX3) ]  --> Neck Pitch (hands-free tilt, -22 to +20 deg)

            LEFT STICK                                        RIGHT STICK
               (Opt: Neck Pitch)                            ^  Walking Stride (CH1 + CH2)
                     ^                                      |  + Auto Hip-Roll (P-Mix 2)
                     |                                      |  + Auto -8 deg Step Bob (P-Mix 3)
       Neck Yaw  <---+--->  Neck Yaw          Hip-Roll L <--+--> Hip-Roll R (CH3 +/-6 deg)
        (-35 deg)    |      (+35 deg)                       |
                     v                                      v  Reverse Stride
```

---

## Step 1 — System Setup, Frame Rate (`22 ms`) & `Lemon Rx LM0080` Bind + Failsafe

> **How to enter `System Setup`:**
> - **DX8 Gen 2 (Black):** From Main Screen, press scroll roller → **`System Setup`** → confirm **`YES`** (RF turns off safely).
> - **DX8 Gen 1 (Silver):** Power **OFF** transmitter → **hold scroll roller pressed IN while powering ON** → releases into **`System Setup`**.

### 1.1 Create Clean Model (`ACRO`) & Lock Frame Rate to `22 ms`

1. **`System Setup → Model Select → <Add New Model>`** → `Create`.
2. **`System Setup → Model Type`** → select **`ACRO` (Airplane)** → confirm **`YES`**.
   - *Why `ACRO`?* Zero hidden helicopter swashplate or multi-rotor mixing; clean access to 6 Programmable Mixes (`P-Mix 1..6`), per-channel `Servo Setup → Speed`, and `D/R and Expo`.
3. **`System Setup → Model Name`** → name it **`TREX V4.2`** (or `TREX WALK`).
4. **`System Setup → Aircraft Type`** → **`Wing: Normal`**, **`Tail: Normal`** (standard 1-Ail / 1-Ele / 1-Rud).
5. **`System Setup → Frame Rate`** → set **`22 ms`** and **`DSMX`** *(or `Auto DSMX`)*!
   - **CRITICAL HARDWARE WARNING — NEVER USE `11 ms` ON THIS BUILD:**
     - Per the official Spektrum DX8 manual, **`11 ms` (~91 Hz) is strictly for 100% digital-servo rigs**.
     - Standard analog servos and budget analog/hybrid clones (`MG90S` jaw/neck pitch and `MG996R` hip-roll/neck yaw) use internal pulse-stretcher driver ICs designed for `~50 Hz` (`20–22 ms`). Feeding them **`11 ms` (~91 Hz)** doubles their H-bridge switching duty cycle even while holding still — causing jitter, humming, runaway MOSFET/motor heat, and rapid servo burnout!
     - Your `DS3218MG` digital hip servos run cool and rock-solid at **`22 ms` (`45 Hz`)**, which is `>60×` faster than the T-Rex's `0.66–0.78 Hz` walking cadence.
6. **`System Setup → Warnings`** *(optional convenience)*: If you keep `THRO` unused or centered, set **`Throttle Warning: Inh`** so the DX8 never alarms on power-up when sticks are centered.

### 1.2 Exact `Lemon Rx LM0080` Bind & Neutral Failsafe Sequence

> **Critical `LM0080` Hardware Facts (Official Manual Verified):**
> - The 6-channel `Lemon Rx LM0080` has **NO Bind button**, **NO `F` Failsafe button**, and **NO `AUX2` output** (unlike the 7-ch `LM0081`).
> - Its **7th pin row (`BIND`)** is **bind-plug ONLY**.
> - `LM0080` records **Bind-Time Preset Failsafe** on ALL 6 channels: if signal is lost for **`2 seconds`**, all 6 servos move to the **exact positions transmitted during the bind**.
> - **DO NOT bind with Left Stick down (`-100%`) like an airplane!** Bind at exact **Neutral Standing + Jaw Closed** — and always **RE-BIND once at the end** after finishing Steps 2–4!

**Bind Steps (Perform with ALL servo horns DISCONNECTED first!):**
1. Power **OFF** both the T-Rex (`15A` switch OFF) and the DX8.
2. Insert the **bind plug** onto **Pin 7 (`BIND`)** of the `Lemon Rx LM0080`.
3. Power **ON** the T-Rex (`6.0V` UBEC) — the **red LED on the `LM0080` flashes rapidly**.
4. Position DX8 controls for **Safe Failsafe Freeze**:
   - **Right Stick (`ELEV` / `AILE`):** Centered (`0%` = `1500 µs` neutral hips & level hip-roll).
   - **Left Stick (`RUDD`):** Centered (`0%` = head straight ahead).
   - **Neck Pitch (`R Knob` or `THRO`):** Centered (`0%` = horizontal head).
   - **`Switch D` *(G1: `FLAP`)*:** **`Pos 0`** (Jaw **Closed `0°`**).
   - **`Switch H` *(G1: `MIX/HOLD`)*:** **`Pos 0`** (Normal) — or **`Pos 1`** (Hold) once programmed in Step 4 so failsafe guarantees `0%` hips + `0°` jaw!
5. Hold the DX8 **`BIND / Trainer`** button while powering **ON** the DX8 (or on DX8G2: **`Function List → Bind`**) until the screen says **`Binding... DSMX 22ms`** and the **`LM0080` red LED turns SOLID**.
6. Release `BIND`. Power **OFF** the T-Rex FIRST, **REMOVE the bind plug from Pin 7**, then power **OFF** the DX8.
7. *(Remember: perform one final **Re-Bind** after Step 4 so the `LM0080` locks in your final trimmed endpoints & neutral failsafe!)*

---

## Step 2 — Exact Channel Assignment (`CH1–CH6` + Optional `CH7–CH8`)

The `Lemon Rx LM0080` physical pin header is fixed in Spektrum `TAER` order (`1:THRO, 2:AILE, 3:ELEV, 4:RUDD, 5:GEAR, 6:AUX1`).

### 2.1 Menu Path: `System Setup → Channel Assign`

- **DX8 Gen 2 (Black):** Open **`System Setup → Channel Assign`**:
  - **Page 1 (`Rx Port Assignments`):** Set ports 1–6 to match the **Logical Function** column below.
  - Press **`NEXT`** → **Page 2 (`Channel Input Config`):** Set **`GEAR = R Knob` (`RK`)**, **`AUX1 = Switch D`**, **`AUX2 = Inh`** *(critical: `AUX2 = Inh` prevents any switch from accidentally moving the Right Hip!)*.
- **DX8 Gen 1 (Silver):** Gen 1 uses fixed `TAER` ports (`System Setup → Switch Select` only). Simply plug each servo directly into the matching `TAER` pin listed in the **G1 Physical Pin** note below, set **`AUX2 = Inh`**, **`FLAP = AUX1`** (Jaw), and **`AUX3 Knob = GEAR`** (or move Neck Pitch to `THRO` Port 1)!

| Rx Port | `LM0080` Pin Label | DX8G2 Logical Function | Actuator (`v4.2.1`) | Primary Control (Mode 2) | Target Throw | G1 Fixed-Port Wiring Note |
| :-: | :---: | :---: | :--- | :--- | :---: | :--- |
| **`CH1`** | `THRO` | **`ELEV`** *(Alt: `THRO`)* | **Left Hip Pitch** (`DS3218MG`) | **Right Stick Up/Down** *(spring-centered auto-neutral!)* | `±16°` (`±22°` max) | G1: plug Left Hip into **`CH3 ELEV`** |
| **`CH2`** | `AILE` | **`AUX2`** (`Input: Inh`) | **Right Hip Pitch** (`DS3218MG`) | **Pure Slave to `CH1`** via `P-Mix 1` (`-100%` opposite!) | `±16°` anti-phase | G1: plug Right Hip into **`CH5 GEAR`** (`Inh` in `Switch Select`) |
| **`CH3`** | `ELEV` | **`AILE`** | **Hip-Roll Sway** (`MG996R`) | **Right Stick Left/Right** + auto `P-Mix 2` weight shift | **`±6.0°`** (`±8°` max) | G1: plug Hip-Roll into **`CH2 AILE`** |
| **`CH4`** | `RUDD` | **`RUDD`** | **Neck Yaw** (`MG996R`) | **Left Stick Left/Right** | **`±35°`** (`±40°` max) | G1: plug Neck Yaw into **`CH4 RUDD`** *(same!)* |
| **`CH5`** | `GEAR` | **`GEAR`** (`Input: R Knob`) *(Alt: `THRO`)* | **Neck Pitch** (`MG90S` / `MG996R`) | **`R Knob` (`RK`)** *(holds angle hands-free)* + auto `P-Mix 3` dip | **`-22°` to `+20°`** | G1: plug Neck Pitch into **`CH1 THRO`** (Left Stick Vert) |
| **`CH6`** | `AUX1` | **`AUX1`** (`Input: Sw D`) | **Jaw Roar** (`MG90S`) | **`Switch D` 3-Pos** *(G1: `FLAP`)* — or `R Knob` | **`0°` / `4°` / `38°`** (`40°` max) | G1: plug Jaw into **`CH6 AUX1`** (`FLAP → AUX1`) |
| *`CH7`* | *(Opt 7/8-ch Rx)* | *`AUX2`* *(move R-Hip to `AUX3`)* | *Active Tail Sway (`MG90S`/`MG996R`)* | *Slave to `CH3`/`CH4` (`-35%`, `Speed 1.5 s` for `+0.4 rad` lag)* | *`±35°` wave* | *Requires `LM0081` (7-ch) or `AR8000` (8-ch)* |
| *`CH8`* | *(Opt 8-ch Rx)* | *`AUX3`* | *Throat-Pouch Boom / RC Audio* | *Linked to `Switch D` Pos `1` (`4°` idle boom crack, `TR-15`)* | *`0% → 100%`* | *Requires 8-ch Rx (`AR8000`)* |

> **Why Right Stick (`ELEV`) for Walking Instead of Left Stick (`THRO`)?**
> `ELEV` is **spring-centered**, has native **`D/R and Expo`**, triggers **zero High-Throttle alarms**, and **auto-centers both hips to `1500 µs` the instant you let go** (including during bind-time failsafe!). If you prefer Left Stick Vertical walking, assign `CH1 = THRO` instead and use **`Function List → Throttle Cut` (`Sw H`, `0%`)** for hip freeze.

---

## Step 3 — Lifelike Heavy Inertia (`Servo Setup` + `D/R and Expo`)

Exit `System Setup` back to Main Screen, then press the scroll roller once to enter **`Function List`**.

### 3.1 `Function List → Servo Setup` (`Travel`, `Sub-Trim`, `Reverse`, `Speed`)

> **Bench Safety Rule:** Start every channel's **`Travel` at `25%`** during first power-up (Step 5), then walk each channel up to the target values below once directions and clearances are verified.

| Channel (Logical) | Actuator | Target `Travel` (Start `25%`!) | `Speed` (Full Throw) | Biomechanical Purpose (`TREX_ANATOMY_AND_MOVEMENT_RULES.md`) |
| :--- | :--- | :---: | :---: | :--- |
| **`CH1` (`ELEV`)** | Left Hip (`DS3218MG`) | **`45% / 45%`** *(tune for `±16°`)* | **`0.7 s`** | Locks walking cadence to **`0.66–0.78 Hz`** (`1.3–1.5 s` full L+R step; `van Bijlert 2021` & `TR-08`) |
| **`CH2` (`AUX2`)** | Right Hip (`DS3218MG`) | **`45% / 45%`** *(match `CH1`!)* | **`0.7 s`** | **MUST match `CH1` speed identically** so both legs stay 180° synchronized |
| **`CH3` (`AILE`)** | Hip-Roll (`MG996R`) | **`35% / 35%`** *(tune for `±6.0°`)* | **`1.0 s`** | Smooth `0.5 s` center-to-lean weight shift (`+11.5 mm` CoM margin inside planted medial sole) |
| **`CH4` (`RUDD`)** | Neck Yaw (`MG996R`) | **`75% / 75%`** *(tune for `±35°`)* | **`1.2 s`** | Heavy damped predator head sweep (`1.0–1.5 s` full throw; zero jittery toy snaps, `TR-08`/`TR-17`) |
| **`CH5` (`GEAR`)** | Neck Pitch (`MG90S`) | **`60% / 65%`** *(`-22°` to `+20°`)* | **`1.4 s`** | Slow, heavy S-curve skull elevation inertia (`1.0–1.5 s` full throw, `TR-08`) |
| **`CH6` (`AUX1`)** | Jaw (`MG90S`) | **Low `8%` / High `58%`** *(see below!)* | **`0.8 s`** *(Close `0.5 s`)* | **Hard-caps jaw at `0° → 38°` (`<=40°` MAX)** so `MG90S` never stalls against skull gums! |

#### Exact 3-Position Jaw Calibration (`0°` Closed / `4°` Idle Boom / `38°` Roar — Zero Stall!)
1. Put **`Switch D` *(G1: `FLAP`)* in `Pos 1` (Middle = `0%` / `1500 µs`)**.
2. Attach the `MG90S` jaw horn so the jaw rests **barely parted at `4°` (`~4–5 mm` snout-tip gap)** — this is your scientifically accurate **Closed-Mouth Infrasonic Booming crack (`Riede et al. 2016` / `TR-15`)**.
3. Flip `Switch D` to **`Pos 0` (`-100%`)**: adjust **`AUX1` Low Travel** slowly from `0%` up to **`~8%`** until the teeth just seat cleanly closed (`0°`) with **zero servo buzz/hum**. *(If it opens instead of closing, toggle `Servo Setup → Reverse → AUX1` first!)*
4. Flip `Switch D` to **`Pos 2` (`+100%`)**: adjust **`AUX1` High Travel** slowly up to **`~55–60%`** until the jaw reaches **`38°`** (`<=40°` absolute ceiling — STOP immediately if the horn approaches the skull stop or draws current!).

### 3.2 `Function List → D/R and Expo` (Positive `+` Expo Softens Center Stick on Spektrum!)

> **Spektrum Sign Check:** On Spektrum/JR radios, **POSITIVE (`+`) Expo softens movement near center stick** (Futaba is opposite). Always verify the curve graph on-screen flattens gently across the middle!

| Channel | Switch Assigned | `Pos 0` (LIVE WALK) Rate / Expo | `Pos 1` (FREEZE — `Sw H`) Rate / Expo | Why |
| :--- | :---: | :---: | :---: | :--- |
| **`Elevator`** (`CH1` Stride) | **`Sw H`** *(G1: `MIX/HOLD`)* | Rate **`100%`** · Expo **`+30%`** | Rate **`0%`** · Expo `0%` | Smooth step initiation + **`Sw H = 1` kills walking stick dead at `0%` (`1500 µs`)!** |
| **`Aileron`** (`CH3` Hip-Roll) | **`Sw H`** *(G1: `MIX/HOLD`)* | Rate **`100%`** · Expo **`+35%`** | Rate **`0%`** · Expo `0%` | Butter-smooth balance lean + **`Sw H = 1` locks hip-roll dead level at `0%`!** |
| **`Rudder`** (`CH4` Neck Yaw) | **`On`** *(always active)* | Rate **`100%`** · Expo **`+35%`** | *(same)* | Small thumb nudges turn the heavy skull smoothly like living muscle (`TR-08`) |

> **Getting Exact `+35%` Expo on `CH5` Neck Pitch:** Spektrum `ACRO` only shows `Aileron`, `Elevator`, and `Rudder` inside `D/R and Expo`.
> - **Option A (`R Knob` on `CH5 GEAR` — Default):** `Servo Setup → Speed = 1.4 s` softens every knob twist into heavy living muscle inertia.
> - **Option B (Thumb-Stick `+35%` Expo on Neck Pitch):** In `Channel Assign`, set **`Port 5 = THRO`** (Left Stick Up/Down, ratcheted so the head holds any tilt hands-free!), then open **`Function List → Throttle Curve`** → set the 5 points to **`0% / 33% / 50% / 67% / 100%`** and set **`Expo: ON`**! That gives an exact `+35%` softened S-curve around level head (`50%`)!

---

## Step 4 — Exact 4 Programmable Mixes (`Function List → Mixing → P-Mix 1..4`)

Open **`Function List → Mixing`**, select **`P-Mix 1`** through **`P-Mix 4`** (type: **`Normal`**), and enter these exact values.

> **Important `Switch H` Architecture:** Putting **`P-Mix 1`, `P-Mix 2`, and `P-Mix 3`** on **`Sw H (Pos 0 = ACTIVE)`** means flipping **`Switch H` to `Pos 1` (FREEZE)** simultaneously disables all walking mixes, zeroes `ELEV` & `AILE` via `D/R = 0%`, and triggers **`P-Mix 4`** to snap the jaw closed (`0°`)!

| Mix Slot | Master → Slave | Rate 1 (`+` Stick) | Rate 2 (`-` Stick) | Offset | Trim | Active Switch | What It Does Physically |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`P-Mix 1`** | **`ELE > AX2`** | **`-100%`** | **`-100%`** | `0%` | `Inh` | **`Sw H` (`Pos 0`)** | **Coupled Alternating Hip Gait:** Drives `CH2` Right Hip strictly opposite (`-100%`) to `CH1` Left Hip (`+100%`). *(If both legs swing together instead of alternating, change Rate to `+100% / +100%` or reverse `CH2`!)* |
| **`P-Mix 2`** | **`ELE > AIL`** | **`+35%`** | **`+35%`** | `0%` | `Inh` | **`Sw H` (`Pos 0`)** | **Auto CoM Hip-Roll Sway (`±6°`):** Leans torso onto the planted stance foot as the opposite leg swings, shifting `Y_com` `+11.5 mm` inside the medial sole! *(Flip both to `-35% / -35%` if torso leans the wrong way!)* |
| **`P-Mix 3`** | **`ELE > GER`** *(or `ELE > THR`)* | **`-15%`** | **`+15%`** | `0%` | `Inh` | **`Sw H` (`Pos 0`)** | **Authentic `2×` Stride Head Bob (`-8°` dip, `IMG_5560–5563`):** Opposite Rate signs make the skull dip **`-8°`** on **BOTH** Left steps (`+` stick) and Right steps (`-` stick) instead of nodding up on one side! *(Flip to `+15% / -15%` if head pitches UP instead of DOWN!)* |
| **`P-Mix 4`** | **`AX1 > AX1`** | **`-100%`** | **`-100%`** | **`-100%`** | `Inh` | **`Sw H` (`Pos 1`)** | **Safety Kill / Pose-Freeze Switch (`Switch H`):** Self-cancels `AX1` (`X - (X - (-100%)) = -100%`) so flipping **`Sw H = 1`** forces Jaw **`0°` Closed** from ANY `Switch D` position (`0`, `1`, or `2`), while `D/R = 0%` + `P-Mix 1..3 OFF` lock both hips & hip-roll at exact **`0%` (`1500 µs`)**! |

### Instant Zero-Power Verification on the DX8 `Monitor` Screen (Do This Before Touching Servos!)
1. Return to the **Main Screen** and **roll the scroll wheel 1 click RIGHT** to open the live 8-bar **`Monitor`** screen.
2. **Test `Sw H = Pos 0` (LIVE):**
   - Push Right Stick **UP**: `ELE` goes `+45%`, `AX2` goes **`-45%`** (opposite!), `AIL` leans **`+12%`–`+35%`**, and `GER` dips **`-15%`**.
   - Pull Right Stick **DOWN**: `ELE` goes `-45%`, `AX2` goes **`+45%`**, `AIL` leans opposite, and `GER` **STILL dips `-15%`** (authentic `2×` step bob!).
   - Flip `Switch D` (`0 / 1 / 2`): `AX1` steps smoothly (`-8%` → `0%` → `+58%`).
3. **Test `Sw H = Pos 1` (POSE-FREEZE / SAFETY KILL):**
   - Flip **`Switch H` to `Pos 1`** → wiggle **Right Stick** full up/down/left/right AND flip **`Switch D` across `0 / 1 / 2`**.
   - **PASS CRITERIA:** `ELE`, `AX2`, and `AIL` MUST stay rock-solid at **`0%`**, and `AX1` MUST stay locked at its **Closed Jaw (`-8%` / `-100%` pre-travel)** bar!

---

## Step 5 — Pre-Power Bench Smoke Test (Mandatory 5-Step Safety Checklist)

**NEVER skip a step — one reversed channel or `7.4V` wiring slip will strip PLA gears or smoke an `MG90S` in under 2 seconds.**

- [ ] **Step 1 — Disconnect ALL 6 Servo Horns & Check Common Ground FIRST:**
  - Remove every `25T` aluminum disc, dual-arm horn, and `20T` `MG90S` jaw horn so every servo spline spins freely in open air.
  - Visually verify power wiring: `CH1–CH5` high-current servos draw `+6.0V` and `GND` from the **dedicated servo power rail** (NOT through the tiny `LM0080` PCB pins!), **Servo Rail `GND (-)` and `LM0080 GND (-)` are tied together**, and the **`3300 µF 10V` Low-ESR cap** is plugged into `LM0080` with **correct polarity (`+` center red, `-` outer black/brown)**.
- [ ] **Step 2 — Multimeter Check `6.0V` UBEC Output BEFORE Plugging In `Lemon Rx`:**
  - Leave `Lemon Rx` and all servos **UNPLUGGED**.
  - Confirm UBEC jumper is set to **`6.0V`** (NOT `5.0V` low-torque, NOT `7.4V` HV!).
  - Connect the `2S 7.4V` LiPo (with `2S` low-voltage buzzer attached), flip the `15A` main switch **ON**, and probe the UBEC output rail with a DC voltmeter.
  - **PASS CRITERIA:** **`5.90 V – 6.15 V DC`**. *(If reading `>6.5V` or raw `~7.4–8.4V` LiPo voltage, power OFF immediately — `MG90S`/`MG996R` max out at `6.0V`!)*
- [ ] **Step 3 — Bind `LM0080` at Neutral & Verify `22 ms` DSMX Link:**
  - Power OFF, plug the `6.0V` feed + `3300 µF` cap into `LM0080`, verify DX8 shows **`DSMX 22ms`**, and bind using **Step 1.2** with **`Switch H = Pos 1` (FREEZE)** or all sticks centered + `Switch D = Pos 0`. Remove the bind plug!
- [ ] **Step 4 — Center All 6 Servos at `1500 µs`, Cap Travel at `25%`, Attach Horns:**
  - Set temporary `Travel = 25%` on `CH1–CH6` and `Sub-Trim = 0`.
  - Power ON DX8 FIRST (always!), then power ON T-Rex. Let all 6 unloaded splines snap cleanly to **`1500 µs` neutral**.
  - Check rotation direction on each servo (`Servo Setup → Reverse` if needed).
  - Power OFF, install all 6 horns at exact mechanical neutral (`25T` hip discs with **Blue Loctite 242** on spline center screws + outboard `608ZZ`/`688ZZ` bearings seated; `MG90S` jaw horn positioned at **`4°` idle crack** with `Switch D = Pos 1`), leaving linkages finger-checked for smooth motion.
- [ ] **Step 5 — Slow Endpoint Walk-Up, Stall-Current Check & 2-Second Failsafe Drop Test:**
  - Hold the T-Rex elevated on a bench stand (feet clear of the table). Power ON DX8 (`Sw H = Pos 0`), then T-Rex.
  - Walk each channel's `Travel` up in **`5%` steps** from `25%` to target angles (`±16°` hips, `±6°` hip-roll, `±35°` neck yaw, `-22°/+20°` neck pitch, `0°/4°/38°` jaw **`<40°` max**).
  - **Listen & Feel Every Servo:** Any continuous buzz, whine, or warm case at an endpoint = **mechanical bind/stall** → immediately reduce that endpoint by `3–5%`! Idle bench current should sit **`<1.0 A`** (`>3 A` at rest = bind!).
  - **Final Re-Bind & 2-Second Failsafe Proof:** Perform one final re-bind (`Step 1.2`) with all final trims/endpoints saved. Then hold the T-Rex safely, push sticks off-center + open jaw (`Switch D = Pos 2`), and **power OFF the DX8** — verify that after **2 seconds**, `LM0080` smoothly returns both hips & hip-roll to neutral (`0%`) and closes the jaw (`0°`)!

---

## Quick Troubleshooting Table

| Symptom on Bench | Root Cause | 10-Second Fix |
| :--- | :--- | :--- |
| `MG90S` or `MG996R` jitters, buzzes, or gets hot at rest | Frame rate accidentally set to `11 ms` OR endpoint stalling against PLA stop | Verify **`System Setup → Frame Rate = 22 ms`**; back `Travel` off `5%` until silent |
| Both legs swing forward/back TOGETHER instead of walking | `P-Mix 1` sign matches servo mirror orientation | Flip **`P-Mix 1` Rate** from `-100% / -100%` to **`+100% / +100%`** (or reverse `CH2`) |
| T-Rex tips away from planted foot during stride | `P-Mix 2` Hip-Roll leaning onto lifted swing foot instead of stance foot | Flip **`P-Mix 2` (`ELE > AIL`)** from `+35% / +35%` to **`-35% / -35%`** |
| Head nods DOWN on Left step and UP on Right step | `P-Mix 3` has matching signs (`-15% / -15%`) instead of opposite signs | Set **`P-Mix 3` (`ELE > GER`)** to **opposite signs (`-15%` / `+15%`)** for `2×` step bob! |
| Receiver reboots (flashing red LED) when hips load up | Voltage sag under `8.0–9.6 A` stall spike | Confirm **`8A UBEC`** (not `5A` alone), **`3300 µF` cap** plugged in, and high-current hip servos fed from **dedicated power rail** (not via Rx PCB!) |
| Lost signal slams Left Hip to full travel | Bound with Airplane low-throttle habit (`-100%`) | Re-bind `LM0080` with **all sticks centered (`0%`)** + `Switch D = Pos 0` (or `Sw H = Pos 1`) |
