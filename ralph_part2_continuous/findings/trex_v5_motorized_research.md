# Walking Motorized T-Rex (`v5.0`) — Deep Robotics & Biomechanics Research

**Date:** 2026-12-29  
**Goal:** Make `#006` ready to accept real hobby servos, bearings, battery, UBEC, and receiver so it can **genuinely walk like a real *Tyrannosaurus rex***.

---

## 1. Real *T. rex* Walking Biomechanics (Target Motion Spec)

| Parameter | Real *T. rex* (Peer-Reviewed Research) | Desktop Mechanical `v5.0` Target (`~0.65 m` long) |
| :--- | :--- | :--- |
| **Gait Type** | **Walk only** (bone-load limit prevents running) | **Quasi-static / slow dynamic walk** — **NO aerial phase** |
| **Duty Factor (`DF`)** | **`> 0.50`** (overlapping double support) | **`0.62`** (`62%` stance, `38%` swing, `24%` double-support overlap per cycle) |
| **Natural Cadence** | `~0.66 Hz` (tail-suspension resonance, van Bijlert et al.) | **`0.65–0.85 Hz`** (`1.18–1.54 s` per full L+R stride — heavy, predatory) |
| **Foot Strike** | **Mesaxonic digitigrade** (metatarsal-phalangeal toe pads, shock absorbing) | Wide flat toe-pad contact with `+6.0 mm` medial balance flange & TPU/rubber grip pads |
| **Tail Function** | **Suspension-bridge counterweight** (heaves vertically + counter-sways laterally to cancel yaw/roll angular momentum) | Heavy tail base (LiPo/UBEC optional aft ballast) + **180° out-of-phase lateral sway** + gentle vertical bounce |
| **Head Stabilization** | Avian-style **hold-and-thrust head stabilization** (keeps gaze level while hips bob) | Neck-pitch **counter-compensation** (`-0.7 × body_pitch`) + slow jaw breath cycle |

---

## 2. Exact Servo Hardware Specs (Verified for Real CAD Pockets)

> **FDM Clearance Rule (Bambu Lab P1S, `0.4 mm` nozzle):** Add **`+0.30 mm` per side (`+0.60 mm` total width/length)** to nominal servo body dimensions so real servos slide in snugly without cracking PLA walls.

| Servo Model | Role in T-Rex `v5.0` | Nominal Body (`L×W×H`, mm) | CAD Pocket (`+0.3 mm/side`) | Mounting Ear Hole Pitch (mm) | Spline / Horn | Torque (5V / 6V–6.8V) | Stall Current (A) | Weight (g) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | ---: |
| **`DS3218MG`** | **Hip Pitch L/R**, **Neck Pitch** | `40.0 × 20.5 × 40.5` | `40.6 × 21.1` | `49.5–50.0 × 10.0` (M3 / M2.5) | **`25T`, `5.9 mm` Ø** CNC alu round horn | `18–19` / **`21.5 kg·cm`** | **`1.8–2.2 A`** (up to `2.6 A` @ 6.8V) | `~58–60 g` |
| **`MG996R`** | **Hip Roll / Sway**, **Neck Yaw**, **Tail Sway** | `40.7 × 19.7 × 42.9` (`54.0` w/ tabs) | `41.3 × 20.3` | `48.5–49.0 × 10.0` (`2.5–2.6 mm` Ø) | **`25T` Futaba** | `9.4` / **`11.0 kg·cm`** | **`2.5 A` peak** | `~55 g` |
| **`MG90S`** | **Lower Jaw**, **Forearms** (optional) | `22.8 × 12.2 × 28.5` (`32.0` w/ tabs) | `23.4 × 12.8` | `27.3–27.5` (`2.0 mm` Ø) | **`20T` TowerPro micro** | `1.8` / **`2.2 kg·cm`** | **`0.7–0.9 A`** | `~13.4 g` |

### Critical Power System Lesson (Prevents Brownouts & Glitching!)
- **Do NOT power multiple `DS3218MG`/`MG996R` servos through the receiver's 3A BEC or USB!**
- Under simultaneous hip-push + sway + neck load, peak current draw can hit **`6–10 A`**.
- **Recommended power stack:** **`2S 1500mAh 25C+ LiPo`** → **`6V 8A–10A UBEC`** → common star-ground power bus (feed servos directly from UBEC rail; only `SIG` + shared `GND` to Rx/MCU; add a `1000–2200 µF 16V` low-ESR electrolytic cap across the `6V` rail!).

---

## 3. Bearing-Supported Joint Rule (Essential for Real Motors!)

> **Never hang radial or bending load directly on a servo spline!**

For every load-bearing joint (`Hip Pitch L/R`, `Knee L/R`, `Neck Pitch`):
- **Servo side:** **`25T` CNC aluminum round flange horn** bolted to the printed limb with **4× M3 bolts**.
- **Opposing side (Idler Pivot):** Press-fit ball bearing seated in the printed yoke carrying the radial load:
  - **Heavy Hip / Neck joints:** **`608ZZ`** (`22.0 mm` OD × `8.0 mm` ID × `7.0 mm` W; CAD pocket `22.25 mm` Ø × `7.2 mm` D) — dirt-cheap skate bearing.
  - **Compact Knee / Ankle / 4-Bar Linkage:** **`MR105ZZ`** (`10.0 mm` OD × `5.0 mm` ID × `4.0 mm` W; CAD pocket `10.2 mm` Ø) or **`623ZZ`** (`10.0 mm` OD × `3.0 mm` ID × `4.0 mm` W).
- **Result:** Servo transmits **pure rotational torque**; the chassis + bearing absorb side-loads, bumps, and single-leg stance bending.

---

## 4. P1S Material & Slicing Strategy for a Real Walker

| Part Group | Walls / Infill | Recommended Material | Why |
| :--- | :--- | :--- | :--- |
| **Chassis core, hip/knee/ankle yokes, 4-bar rods, feet** | **`4–5 walls / 30–40% Gyroid`** | `PLA Orange` for fit/prototype; **upgrade to PETG/ABS** if walking/falling on hard floors | High torsional rigidity & layer-bond impact resistance |
| **Skull, lower jaw, torso ribs, tail segments** | **`2–3 walls / 10–15% Gyroid`** | `PLA White` | Minimizes top-heavy inertia so CoM stays low & near hips |
| **Support interface (only organic overhangs)** | Standard tree supports | `White Support PLA` (AMS interface layer) | Clean socket ceilings & tooth arches |
| **Foot grip pads** | Peel-and-stick rubber/silicone tape (or TPU later) | Non-slip pads | Stops feet from skating during lateral weight transfer |

---

## 5. Sources
- van Bijlert et al. — *Natural Frequency Method: preferred walking speed & ligament-suspended tail resonance in T. rex* (`~1.2–1.3 m/s`, `~0.66 Hz`).
- DS3218MG / MG996R / MG90S manufacturer dimensional & stall-current datasheets.
- Open-source bipedal robot best practices (quasi-static `Shift → Lift → Swing → Plant → Center` cycle, dual-supported bearing pivots, `PCA9685` / `ESP32` + `MPU6050` IMU upgrade path).
