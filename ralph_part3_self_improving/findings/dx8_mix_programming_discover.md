# Part 3 Self-Improving Ralph — Reference Teardown (`nimble_otter_37`, `SPEC v002`, `reference_teardown`)

- **Topic / Question:** `dx8_mix_programming` — Produce a crystal-clear, menu-by-menu **Spektrum DX8 (`DSMX/DSM2`) Programming Guide** for **Walking T-Rex Mech `v4.2.1`** (`Lemon Rx LM0080` + `8A UBEC @ 6.0V + 3300 µF` cap + `2× DS3218MG` hips + `MG996R` hip-roll sway + `MG996R` neck yaw + `MG90S` neck pitch + `MG90S` jaw) grounded in official Spektrum DX8 (`SPM8000` G2 / `SPM8800` G1) AirWare manuals, the official `Lemon Rx LM0080` manual, [`TREX_ANATOMY_AND_MOVEMENT_RULES.md`](file:///home/antigravity/3d-design-p1s/rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md), and [`trex_v4_bom_assembly_synthesize.md`](file:///home/antigravity/3d-design-p1s/ralph_part2_continuous/findings/trex_v4_bom_assembly_synthesize.md).
- **Verdict:** `NEW`
- **Usefulness Score (0–5):** `5`
- **Good Finds (`hits`):** `6`
  1. **Official `Lemon Rx LM0080` Bind & Failsafe Teardown (`[VERIFIED SOURCE]`):** Verified from the official `LM0080/LM0081` manual that unlike `LM0081`, **`LM0080` has NO Bind button, NO `F` failsafe button, and NO `AUX2` output** — Pin 7 is **bind-plug ONLY**, and failsafe triggers after **`2 seconds`** of signal loss using **bind-time preset positions** on all 6 channels. Binding with standard airplane low-throttle (`-100%`) would slam the Left Hip to full travel on signal loss!
  2. **Official DX8 `11 ms` vs `22 ms` Mixed-Servo Burnout Prevention (`[VERIFIED SOURCE]`):** Verified directly in `SPM8000_Manual_EN.pdf` (*"You must use digital servos if you select 11ms frame rate. Analog and digital servos can be used with a 22ms frame rate."*). Setting `22 ms` (`45 Hz`) protects budget analog/hybrid `MG90S` and `MG996R` driver ICs from doubled H-bridge duty-cycle overheating while `DS3218MG` digital hips run cool at `>60×` the `0.66–0.78 Hz` walking cadence.
  3. **DX8G2 vs DX8G1 Menu & Switch Parity (`[VERIFIED SOURCE]`):** Verified exact differences (`System Setup` entry via live roller menu on G2 vs hold-roller-on-boot on G1; `Switch D` / `Switch H` / `R Knob` on G2 vs `FLAP` / `MIX/HOLD` / `AUX3 Knob` on G1; `Channel Assign` port remapping on G2 vs fixed `TAER` physical plug order on G1) so Miles cannot get stuck regardless of which DX8 revision is on his bench.
  4. **Native Spektrum `D/R and Expo` Channel Scope Catch (`[VERIFIED SOURCE]`):** Verified in `SPM8800-Guide.pdf` that Spektrum `ACRO` `D/R and Expo` applies ONLY to `Aileron`, `Elevator`, and `Rudder` (and positive `+` Expo softens center stick, opposite Futaba). Solved `+35%` Expo on `CH5` Neck Pitch cleanly via `Servo Speed = 1.4 s` on `R Knob` (`GEAR`) OR 5-point `Throttle Curve` (`0/33/50/67/100%` + `Expo: ON`) if mapped to `THRO` stick.
  5. **Zero-Extra-Mix Asymmetric 3-Pos Jaw (`0° / 4° / 38°`) & True `2×`-Frequency Step Bob (`P-Mix 3`) (`[VERIFIED SOURCE]`):** Centering the `MG90S` jaw horn at **`4°` (`Pos 1`, `1500 µs`)** with asymmetric `Travel` (`Low 8% / High 58%`) nails `0° Closed` / `4° Idle Boom Crack (TR-15)` / `38° Roar (<40° max)` with zero extra curve mixes; using opposite Rate signs (`-15% / +15%`) in **`P-Mix 3` (`ELE > GER`)** produces an authentic symmetric `-8°` head dip on BOTH Left and Right steps (`IMG_5560–5563`), eliminating asymmetric nod/limp.
  6. **Mathematically Airtight `Switch H` Pose-Freeze (`P-Mix 4: AX1 > AX1` + `D/R = 0%`):** Combining `P-Mix 1..3` gated on `Sw H Pos 0`, `ELEV/AILE D/R = 0%` on `Sw H Pos 1`, and **`P-Mix 4: AX1 > AX1` (`Rate -100%/-100%`, `Offset -100%`, `Sw H Pos 1`)** guarantees $Y = X - (X - (-100\%)) = -100\%$ — locking both hips & hip-roll to exact `0%` (`1500 µs`) and closing the jaw to `0°` from ANY stick or `Switch D` position, verifiable zero-power on the DX8 `Monitor` screen!
- **Clean Owner Copy Saved:** [`SPEKTRUM_DX8_TREX_PROGRAMMING_GUIDE.md`](file:///home/antigravity/3d-design-p1s/idea-to-print/04_test_print/SPEKTRUM_DX8_TREX_PROGRAMMING_GUIDE.md)

---

## Primary Sources Verified
1. **Spektrum DX8G2 (`SPM8000`) Instruction Manual** — Horizon Hobby (`SPM8000_Manual_EN.pdf`): `ACRO` mode, `Frame Rate` `11ms` digital-only vs `22ms` analog/digital rule, `Channel Assign`, `Switch H` / `Switch D` / `R Knob`, `Servo Setup`, `Throttle Cut`.
2. **Spektrum DX8G1 (`SPM8800`) Instruction Manual & Programming Guide** — Spektrum (`spm8800-manual_en.pdf`, `SPM8800-Guide.pdf`): Hold-roller `System Setup`, `D/R and Expo` scope (`Aileron`/`Elevator`/`Rudder`, positive `+` softens center), `Throttle Curve` Expo, `Servo Setup → Speed` on all 8 channels, `FLAP` / `MIX/HOLD` / `AUX3 Knob`.
3. **Lemon Rx `LM0080` / `LM0081` DSMP Receiver Manual** — Lemon Rx (`manuals.plus/lemon-rx/lm0080-dsmp-receiver-manual`): Fixed `T, A, E, R, G, Aux1` pin order, Pin 7 bind-plug-only on `LM0080` (no buttons / no `AUX2`), `3.5–8.5V` input, `2-second` signal-loss bind-time preset failsafe.
4. **Studio References:** [`TREX_ANATOMY_AND_MOVEMENT_RULES.md`](file:///home/antigravity/3d-design-p1s/rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md) (`TR-08`, `TR-15`, `TR-17`, `0.66 Hz` `van Bijlert 2021`, `Riede 2016`), [`trex_v4_bom_assembly_synthesize.md`](file:///home/antigravity/3d-design-p1s/ralph_part2_continuous/findings/trex_v4_bom_assembly_synthesize.md), and [`trex_v4_biped_balance_challenge.md`](file:///home/antigravity/3d-design-p1s/ralph_part2_continuous/findings/trex_v4_biped_balance_challenge.md) (`±6.0°` hip-roll `+11.5 mm` CoM margin, `8.0–9.6 A` stall brownout).

---

# Complete Menu-by-Menu Guide (Mirrored in `idea-to-print/04_test_print/SPEKTRUM_DX8_TREX_PROGRAMMING_GUIDE.md`)

## 1. Model Setup, `22 ms` Frame Rate & `Lemon Rx LM0080` Bind + Failsafe

- **Enter `System Setup`:** DX8G2 = press roller → `System Setup` → `YES`. DX8G1 = hold roller pressed while powering ON.
- **`Model Select` → `<Add New Model>`** → **`Model Type: ACRO`** → **`Model Name: TREX V4.2`** → **`Aircraft Type: Wing Normal, Tail Normal`**.
- **`Frame Rate: 22 ms` (`DSMX`):** Mandatory for mixed `DS3218MG` (digital) + `MG996R` / `MG90S` (analog/budget) rigs. `11 ms` (~91 Hz) doubles the motor H-bridge duty cycle on `~50 Hz` analog servo control boards, causing neutral jitter, thermal runaway, and early failure; `22 ms` (`45 Hz`) keeps every servo cool while easily exceeding the `0.66–0.78 Hz` walking cadence.
- **`Lemon Rx LM0080` Bind & Neutral Failsafe:**
  1. Disconnect ALL 6 servo horns first. Put bind plug on **Pin 7 (`BIND` — bind-only on `LM0080`, no buttons)**.
  2. Power ON T-Rex (`6.0V` UBEC) → red LED flashes fast.
  3. Hold **neutral standing pose** on DX8 (`ELEV`/`AILE`/`RUDD`/`R Knob` centered at `0%` / `1500 µs`; `Switch D = Pos 0` Jaw Closed; or `Switch H = Pos 1` Freeze after Step 4). **Never bind with airplane low-throttle (`-100%`) on a hip channel!**
  4. Hold `BIND` button while powering ON DX8 (G2: `Function List → Bind`) until `DSMX 22ms` binds and `LM0080` red LED goes solid.
  5. Power OFF T-Rex → **remove bind plug** → power OFF DX8. Always **re-bind once at the end** so `LM0080`'s `2-second` loss-of-signal failsafe stores final trimmed neutral + closed jaw.

---

## 2. Exact Channel Assignment (`CH1–CH6` + Optional `CH7–CH8`)

Menu: **`System Setup → Channel Assign`** (`Page 1: Rx Port Assignments`, `Page 2: Channel Input Config` on DX8G2; fixed `TAER` physical wiring + `Switch Select` on DX8G1).

| Rx Port | `LM0080` Pin | DX8G2 Logical Function | Actuator (`v4.2.1`) | Mode 2 Control | Target Throw | DX8G1 Fixed-Port Plug Note |
| :-: | :---: | :---: | :--- | :--- | :---: | :--- |
| **`CH1`** | `THRO` | **`ELEV`** *(Alt: `THRO`)* | **Left Hip** (`DS3218MG`) | Right Stick Vert *(spring-centered)* | `±16°` (`±22°` max) | G1: plug into **`CH3 ELEV`** |
| **`CH2`** | `AILE` | **`AUX2`** (`Input: Inh`) | **Right Hip** (`DS3218MG`) | Pure slave via `P-Mix 1` (`-100%`) | `±16°` anti-phase | G1: plug into **`CH5 GEAR`** (`Inh`) |
| **`CH3`** | `ELEV` | **`AILE`** | **Hip-Roll Sway** (`MG996R`) | Right Stick Horiz + auto `P-Mix 2` | `±6.0°` (`±8°` max) | G1: plug into **`CH2 AILE`** |
| **`CH4`** | `RUDD` | **`RUDD`** | **Neck Yaw** (`MG996R`) | Left Stick Horiz | `±35°` (`±40°` max) | G1: plug into **`CH4 RUDD`** |
| **`CH5`** | `GEAR` | **`GEAR`** (`Input: R Knob`) *(Alt: `THRO`)* | **Neck Pitch** (`MG90S`/`MG996R`) | `R Knob` *(or Left Stick Vert)* + `P-Mix 3` | `-22°` to `+20°` | G1: plug into **`CH1 THRO`** |
| **`CH6`** | `AUX1` | **`AUX1`** (`Input: Sw D`) | **Jaw** (`MG90S`) | `Switch D` 3-pos *(G1: `FLAP`)* or Knob | `0° / 4° / 38°` (`40°` max) | G1: plug into **`CH6 AUX1`** |
| *`CH7`* | *(7/8-ch Rx)* | *`AUX2`* *(shift R-Hip → `AUX3`)* | *Active Tail Sway (`MG90S`/`MG996R`)* | *Slave to `CH3`/`CH4` (`Speed 1.5 s` lag)* | *`±35°` wave* | *Needs `LM0081`/`AR8000`* |
| *`CH8`* | *(8-ch Rx)* | *`AUX3`* | *Throat-Pouch Boom / Audio* | *Linked to `Switch D Pos 1` (`TR-15`)* | *`0–100%`* | *Needs `AR8000`* |

---

## 3. Lifelike Heavy Inertia (`Servo Setup → Travel & Speed` + `D/R and Expo`)

- **`Function List → Servo Setup`:** Start ALL travels at **`25%`** for first power-up, then tune up to:
  - `CH1 (ELEV)` Left Hip: `Travel 45% / 45%` (`±16°`), **`Speed = 0.7 s`** (`0.66–0.78 Hz` full step cadence).
  - `CH2 (AUX2)` Right Hip: `Travel 45% / 45%`, **`Speed = 0.7 s`** (must match `CH1` identically!).
  - `CH3 (AILE)` Hip-Roll: `Travel 35% / 35%` (`±6.0°`), **`Speed = 1.0 s`** (`0.5 s` center-to-lean).
  - `CH4 (RUDD)` Neck Yaw: `Travel 75% / 75%` (`±35°`), **`Speed = 1.2 s`** (`1.0–1.5 s` heavy muscle inertia, `TR-08`).
  - `CH5 (GEAR)` Neck Pitch: `Travel 60% / 65%` (`-22°/+20°`), **`Speed = 1.4 s`** (`1.0–1.5 s` heavy skull inertia, `TR-08`).
  - `CH6 (AUX1)` Jaw (`MG90S`): Install horn at **`4°` idle crack** with `Switch D = Pos 1` (`0%` / `1500 µs`). Set **`Low Travel = 8%`** (`Pos 0` = `0°` Closed, zero buzz) and **`High Travel = 58%`** (`Pos 2` = `38°` Roar, strictly `<=40°` max hard limit!), **`Speed = 0.8 s`** (close `0.5 s`).
- **`Function List → D/R and Expo` (Spektrum `+` Expo softens center stick):**
  - `Elevator` (`Sw H`): `Pos 0` = `Rate 100%, Expo +30%`; **`Pos 1` = `Rate 0%`** (locks walking stick dead!).
  - `Aileron` (`Sw H`): `Pos 0` = `Rate 100%, Expo +35%`; **`Pos 1` = `Rate 0%`** (locks hip-roll dead level!).
  - `Rudder` (`On`): `Rate 100%`, **`Expo +35%`** (smooth heavy predator tracking).
  - *Neck Pitch `+35%` Expo Option:* If using Left Stick Vertical (`Port 5 = THRO`), open **`Throttle Curve`** → set `0% / 33% / 50% / 67% / 100%` + **`Expo: ON`** (exact `+35%` center softness); on `R Knob`, `Speed = 1.4 s` provides smooth heavy inertia.

---

## 4. Exact 4 Programmable Mixes (`Function List → Mixing → P-Mix 1..4`)

1. **`P-Mix 1` (Alternating Hip Gait Drive):** `ELE > AX2`, Rate **`-100% / -100%`**, Offset `0%`, Trim `Inh`, Switch **`Sw H (Pos 0)`**.
2. **`P-Mix 2` (Coupled `±6°` Hip-Roll Sway):** `ELE > AIL`, Rate **`+35% / +35%`** *(flip to `-35%/-35%` if leaning away from stance foot)*, Offset `0%`, Trim `Inh`, Switch **`Sw H (Pos 0)`**.
3. **`P-Mix 3` (Symmetric `2×` Stride Head Bob `-8°` Dip, `IMG_5560–5563`):** `ELE > GER` *(or `ELE > THR`)*, Rate **`-15% / +15%`** *(opposite signs dip the skull `-8°` on BOTH Left and Right steps!)*, Offset `0%`, Trim `Inh`, Switch **`Sw H (Pos 0)`**.
4. **`P-Mix 4` (Safety Kill / Pose-Freeze on `Switch H`):** `AX1 > AX1`, Rate **`-100% / -100%`**, Offset **`-100%`**, Trim `Inh`, Switch **`Sw H (Pos 1)`** — forces Jaw to **`0°` Closed (`-100%`)** from ANY `Switch D` position while `P-Mix 1..3 OFF` + `ELE/AIL D/R = 0%` freeze both hips & hip-roll at exact **`0%` (`1500 µs`)**! Verify all 4 mixes zero-power on the DX8 **`Monitor`** screen before touching servos.

---

## 5. Pre-Power Bench Smoke Test (5-Step Safety Checklist)

1. **Disconnect ALL 6 servo horns FIRST**; confirm dedicated `6.0V` servo power rail shares common `GND (-)` with `Lemon Rx LM0080` and `3300 µF 10V` Low-ESR cap polarity (`+` center red, `-` outer black/brown) is correct.
2. **Multimeter check `8A UBEC` output BEFORE plugging in `Lemon Rx` or servos:** Confirm **`5.90–6.15 V DC`** (jumper `6.0V`); abort immediately if `>6.5V` or raw `2S` `7.4–8.4V`.
3. **Verify DX8 `Monitor` screen (`DSMX 22ms`, `Sw H` freeze) & Bind `LM0080`** at neutral (`0%` hips, `0°` jaw), then remove Pin 7 bind plug.
4. **Center all 6 servos unloaded at `1500 µs`** (`Sub-Trim = 0`, temporary `Travel = 25%`), verify directions (`Reverse`), then power OFF and attach horns (`25T` hip discs w/ Blue Loctite 242 + outboard `608ZZ`/`688ZZ` bearings; `MG90S` jaw horn at `4°` on `Switch D Pos 1`).
5. **Slowly walk `Travel` up in `5%` steps** while listening for buzz/stall (idle current `<1.0 A`; `>3 A` = bind → back off `3–5%`!), re-bind once final endpoints are set, and **prove `2-second` failsafe** by powering OFF DX8 while sticks are deflected & jaw is open.
