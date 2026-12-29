- **Topic / Question:** Can `#006 v4.1 Walking T-Rex Mech` ([`build_trex_v4_walker.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py)) physically stand AND take a single-foot bipedal step without tipping nose-first, tipping sideways, collapsing at passive leg joints, or stalling its `DS3218MG` hip servos under real printed PLA + electronics mass?
- **Verdict:** NEW
- **Novelty Score (0–5):** 5
- **Decision Impact:** **BLOCK printing `v4.1` as a working walker (`v4.1` is a display statue only — it CANNOT take a single step).** Exact `v4.2` CAD changes required before printing:
  1. **Fix lateral tipping (Showstopper #1):** Narrow foot centerline from `Y = ±42 mm` to **`Y = ±26 mm`** (via stepped inward thigh/shin clevis offset) + asymmetric medial sole flange extending to **`Y_inner = ±2.5 mm`** (`5.0 mm` L–R inter-sole gap) **AND** add either **(a)** a `1× MG996R`/`DS3218MG` parallelogram hip-roll sway servo (`6.0°` roll, `1.38 kg·cm` required, `SF = 6.8×` on `MG996R`) for true static single-leg stance, **(b)** synchronized `±35°` neck + tail sway (`ΔY_com = +9.95 mm`, landing `+7.45 mm` inside the narrowed sole), or **(c)** a coupled mechanical rocker-cam / dual-contact sliding sole pad (zero airborne tipping phase).
  2. **Fix passive leg collapse & broken 4-bar linkage (Showstopper #2):** Replace the unconnectable `64.0 mm` rod (actual chassis-to-shin span is `83.02 mm`, `-19.02 mm` short) with a closed kinematic chain through **both** knee AND ankle (dual parallelogram linkage keeping the foot parallel to the chassis, OR active knee/ankle servos, OR LEGO-style single-DOF cam-crank leg mechanism).
  3. **Fix chassis packaging collision & LiPo placement (Showstopper #3):** The belly LiPo bay (`X = [-21, +53]`) physically intersects BOTH `DS3218MG` hip pockets (`X = [-32.5, +8.5]`) AND the `MG996R` neck pocket (`X = [+37.5, +58.5]`), leaving only `29.0 mm` clear X-length! Relocate the `90 g` 2S LiPo either to a **dropped under-belly sump** (`X = +1 mm`, `Z = -36 mm` → zeroes `X_com` dead-center on the ankle pivot `+8.0 mm` with `0 g` ballast) OR to a **rear pelvis bay behind the hip servos** (`X = -55 mm` → `X_com = +1.82 mm`, cutting neutral hip torque by `36%`, paired with `+12 mm` longer rear heel pads `X_heel = -38 mm`).
  4. **Fix 4 direct CAD geometry bugs:** (a) Offset `DS3218MG` pocket `10 mm` for real eccentric 25T spline alignment + thicken outer chassis wall from `1.0 mm` to `>=3.0 mm` + add outboard `M3/608ZZ` double-shear hip bearing; (b) align `assemble_v4_walker` `T_hip` `(-14, ±42, -8)` to chassis hip bore `(-12, ±39, -6)` (`2.83 mm` offset); (c) rotate `chassis` rear tail-yoke bore (`L410`) from `axis="y"` to `axis="z"` to match `tail_seg_0` yaw pin (`L652`); (d) change `body_pitch_deg` from `1× phase` to `2× phase` to eliminate the `19.1 mm` vs `9.5 mm` asymmetric limp.

---

## 1. Verified 3D Mass & Center-of-Mass (CoM) Budget (`trimesh` on Exact `v4.1` Meshes)

Computed directly from [`build_trex_v4_walker.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) and cross-checked against all 12 on-disk watertight STLs in `/home/antigravity/3d-design-p1s/outputs/trex_v4_walker/` (`0.00 cm³` discrepancy vs `metrics.json`) `[VERIFIED SOURCE]`.

- **Printed PLA (excluding `10.4 g` test coupon `trex_v4_00_coupon_varABC.stl`):** `1101.41 cm³` solid → **`518.98 g`** at nominal `0.38 × 1.24 = 0.4712 g/cm³` (sensitivity check with real `3w @ 0.42 mm + 15% gyroid` shell+infill model: **`611.12 g`** because thin ribs/neck/forearms print at `58–81%` solid `[INFERENCE]`).
- **Real Electronics Hardware (`295.70 g`):** `2× DS3218MG` (`120.0 g`), `1× MG996R` (`55.0 g`), `1× MG90S` (`13.4 g`), `Lemon Rx LM0080` (`2.3 g`), `5A UBEC` (`15.0 g`), `2S 1500mAh LiPo` (`90.0 g`) `[VERIFIED SOURCE]`.
- **Combined Robot Mass (Neutral Standing, `Z = 0` at planted sole):** **`814.68 g`** (`0.38×` model) / **`906.82 g`** (shell+15% model).

### Subsystem Mass & Grounded CoM Table (Neutral Standing: `body_pitch = 0°`, `leg_angles = 0°`)

| Subsystem / Component | Solid Vol (cm³) | Mass @ `0.38×1.24` (g) | Shell+15% Est (g) | CoM `X` (mm) | CoM `Y` (mm) | CoM `Z` (mm) |
|---|---:|---:|---:|---:|---:|---:|
| Torso (`chassis_core` + `ribs L/R`) | 412.54 | 194.39 | 262.73 | -2.67 | 0.00 | 169.28 |
| Forearms (`L + R`) | 3.55 | 1.67 | 3.55 | +67.82 | 0.00 | 135.30 |
| Neck (`3×` collars) | 57.49 | 27.09 | 41.72 | +91.54 | 0.00 | 179.38 |
| Head (`skull_upper` + `jaw_lower`) | 152.53 | 71.87 | 69.54 | +154.23 | 0.00 | 190.05 |
| Tail (`10×` segments) | 158.76 | 74.81 | 85.24 | -140.65 | 0.00 | 184.09 |
| Left Leg (`thigh+shin+rod+ankle+foot`) | 158.27 | 74.58 | 74.17 | +3.14 | +43.35 | 92.76 |
| Right Leg (`thigh+shin+rod+ankle+foot`) | 158.27 | 74.58 | 74.17 | +3.14 | -43.34 | 92.76 |
| **Subtotal — Printed PLA** | **1101.41** | **518.98** | **611.12** | **+5.98** | **0.00** | **152.72** |
| `2× DS3218MG` Hip Servos (`(-12, ±22, -6)`) | — | 120.00 | 120.00 | -12.00 | 0.00 | 155.00 |
| `1× MG996R` Neck Yaw (`(48, 0, 8)`) | — | 55.00 | 55.00 | +48.00 | 0.00 | 169.00 |
| `1× MG90S` Jaw Servo (skull cavity `(12, 0, 14)`) | — | 13.40 | 13.40 | +138.34 | 0.00 | 191.80 |
| `2S 1500mAh LiPo` + `5A UBEC` + `Lemon Rx` (`(16, 0, -18)`) | — | 107.30 | 107.30 | +16.00 | 0.00 | 143.00 |
| **Subtotal — Electronics** | — | **295.70** | **295.70** | **+16.13** | **0.00** | **154.92** |
| **COMBINED ROBOT (`v4.1` Neutral)** | **1101.41** | **814.68** | **906.82** | **+9.67** *(+7.39 sh)* | **0.00** | **153.52** |
| **COMBINED ROBOT (`v4.1` Default `phase=0.12`)** | **1101.41** | **814.68** | **906.82** | **+10.22** *(+7.96 sh)* | **-0.26** | **154.33** |

*Sensitivity check:* Sweeping `neck_pitch_deg` across its full `-22°..+20°` range and `jaw_open_deg` across `0°..42°` moves `X_com` by only `0.70 mm` (`+8.97..+9.67 mm`); shifting `MG90S` inside the skull from `X_local = 0` to `35 mm` moves `X_com` by `±0.38 mm` `[VERIFIED SOURCE]`.

---

## 2. Check #1 — Fore-Aft Static Balance (`X_com`), Tail Counterweight & LiPo Relocation

### Verdict: **PASSES Neutral Fore-Aft Balance — SURPRISINGLY NOT Nose-Heavy! (Real risk is REARWARD heel-tipping if over-ballasted, PLUS physical LiPo bay collision!)**

Contrary to naive intuition, `v4.1` is **NOT nose-heavy** in neutral standing `[VERIFIED SOURCE]`:
- **Planted Foot Contact X-Span (`Z <= 0.5 mm`, neutral standing):** **`X = [-18.00, +71.76] mm`** (total span `89.76 mm`, mid-sole `+26.88 mm`, foot-ankle pivot **`X_ankle = +8.00 mm`**, hip pivot `X_hip = -14.00 mm`).
- **Neutral `X_com = +9.67 mm`:** Lands only **`+1.67 mm` forward of the ankle pivot** (`+27.67 mm` ahead of the heel edge, `+62.09 mm` behind the middle toe tip!). Under the realistic shell+15% FDM model (`906.82 g`), `X_com = +7.39 mm` (`-0.61 mm` behind the ankle!).
- **Why:** The `74.81 g` 10-segment tail at `X = -140.65 mm` (`-10,522 g·mm`) nearly cancels the `71.87 g` head at `+154.23 mm` (`+11,085 g·mm`) + `27.09 g` neck (`+2,480 g·mm`)!

### Exact Tail Counterweight Table (to Zero `X_com` onto Ankle `+8.00 mm` or Hip `-14.00 mm`)

| Target `X_com` | Tail Base `seg 0` (`X = -85 mm`) | Tail Base `seg 1` (`X = -112 mm`) | Mid-Tail `seg 4` (`X = -187 mm`) | Rear-Tail `seg 7` (`X = -252 mm`) | Tail Tip `seg 9` (`X = -291 mm`) |
|---|---:|---:|---:|---:|---:|
| **Ankle Pivot (`+8.00 mm`)** | **+14.6 g** (`829.3 g`) | **+11.5 g** (`826.2 g`) | **+7.2 g** (`821.9 g`) | **+5.5 g** (`820.2 g`) | **+4.8 g** (`819.5 g`) |
| **Hip Pivot (`-14.00 mm`)** | +271.6 g (`1086.3 g`) | +200.9 g (`1015.5 g`) | +116.2 g (`930.8 g`) | +85.3 g (`900.0 g`) | +74.2 g (`888.8 g`) |

### Zero-Added-Weight Fix: Relocating the `90 g` 2S LiPo (AND the Gait-Cycle Heel Trap!)

Shifting the existing `90 g` 2S LiPo rearward from its nominal belly bay (`X = +16 mm`) changes `X_com` by `ΔX_com = 90 × (X_new - 16) / 814.68`:

| `90 g` 2S LiPo Location (`body` frame) | Neutral `X_com` (mm) | vs Ankle `+8.0 mm` | Gait Worst-Case Heel Margin (`phase=0.55`) | Gait Worst-Case Toe Margin | Packaging Verdict |
|---|---:|---:|---:|---:|---|
| Current Belly Bay (`X = +16.0 mm`) | +9.67 | +1.67 | **-7.45 mm** *(double-support `R_z=0.7 mm`)* | +38.20 mm | **COLLIDES with DS3218 + MG996R!** |
| **Dropped Belly Sump (`X = +0.9 mm, Z = -36 mm`)** | **+8.00** | **0.00** | -9.12 mm *(+4.1 mm @ `ph=0.50`)* | +39.87 mm | **CLEAR & LOW-CG (Best 0g fix!)** |
| Rear Pelvis Bay (`X = -55.0 mm`) | +1.82 | -6.18 | **-15.30 mm** *(-2.1 mm @ `ph=0.50`!)* | +46.05 mm | Clear behind hips — **MUST extend heel `+12 mm`** |
| Tail-Root Pod (`X = -75.0 mm`) | -0.38 | -8.38 | **-17.51 mm** *(-4.3 mm @ `ph=0.50`!)* | +48.25 mm | Clear — **tips BACKWARD on step unless heel extended!** |
| Tail Base Cassette (`X = -95.0 mm`) | -2.59 | -10.59 | **-19.72 mm** *(-6.5 mm @ `ph=0.50`!)* | +50.46 mm | Over-counterbalanced for current foot heel! |

> [!WARNING]
> **Gait-Cycle Heel-Tipping Trap `[VERIFIED SOURCE]`:** At `gait_phase = 0.50` (Right foot lifted `5.1 mm`, Left foot planted forward at `X = [+4.8, +94.6] mm`), stock `v4.1` (`X_com = +10.55 mm`) has ONLY **`+5.75 mm` heel margin**! Adding `>50 g` tail ballast OR moving the `90 g` LiPo aft of `X = -35 mm` without extending the foot's rear heel stabilizer pad (`X_heel = -26 → -38 mm`) causes **rearward tail-tipping during forward-foot plant**, NOT improved balance!

---

## 3. Check #2 — CRITICAL LATERAL TIPPING AUDIT (`Y_com`) — **SHOWSTOPPER FAILURE!**

### Verdict: **CATASTROPHIC FAIL ON SINGLE-LEG STANCE (`-20.28 mm` to `-45.29 mm` OUTSIDE planted foot across 100% of gait cycle!)**

Brutal physical truth computed directly from `build_v4_foot` (`Z <= 0.5 mm` contact convex hull, area `3281.0 mm²`) placed at `Y_hip = ±42.0 mm` `[VERIFIED SOURCE]`:

- **Left Foot Contact Y-Span:** Full contact (including thin inner toe claw tip) = **`Y = [+18.11, +65.89] mm`**; solid flat sole hub = **`Y = [+25.00, +59.00] mm`**; heel pad = **`Y = [+30.00, +54.00] mm`**.
- **Right Foot Contact Y-Span:** Mirror symmetric, **`Y = [-65.89, -18.11] mm`** (flat sole hub `[-59.00, -25.00] mm`).
- **Inter-Foot Dead Zone:** There is a **`36.22 mm`-wide empty gap** (`Y = -18.11..+18.11 mm`, or **`50.00 mm` between flat sole hubs**) straight down the robot's centerline!
- **Exact Signed Support-Polygon Margins (`< 0` = OUTSIDE / IMMEDIATE TIPPING):**
  - **Double-foot standing (neutral):** **`+27.67 mm` (STABLE)** — stands nicely as a shelf statue if joints are locked.
  - **Single-foot standing (Left or Right ONLY, neutral):** **`-23.09 mm` (TIPS SIDEWAYS IMMEDIATELY!)**
  - **Full Gait Cycle Sweep (`phase = 0.00..0.95`, 20 steps):**
    - Double-foot polygon: `+3.58 mm` to `+22.53 mm` (only stable when BOTH feet are on the floor).
    - Planted single-foot polygon: **`-20.28 mm` (best case, `phase = 0.20`) to `-27.81 mm` (planted) / `-45.29 mm` (swing)** — **`0 / 20` gait phases are statically stable on 1 foot!**
- **Lateral Tipping Torque & Lean Required (`M = 814.68 g`, `Z_com = 153.52 mm`):**
  - About inner toe claw tip (`Y = +18.11 mm`): tipping torque = **`0.145 N·m` (`1.48 kg·cm`)**; requires **`6.77°` body roll** just to reach the knife-edge of balance.
  - About flat sole hub edge (`Y = +25.00 mm`): tipping torque = **`0.200 N·m` (`2.04 kg·cm`)**; requires **`9.37°` body roll** just to reach the edge (and **`14.3°` roll** for `+8 mm` stability margin!).
- **Why Passive Tail Sway + Head Yaw CANNOT Save Stock `v4.1`:**
  - Maximum `35°` tail sway (`74.81 g`, CoM arm `70.7 mm` from `-70 mm` root): shifts `Y_com` by only **`+3.72 mm`**.
  - Maximum `35°` neck/head yaw (`85.27 g` incl. `MG90S`, CoM arm `103.7 mm` from `X = +48 mm` yaw axis): shifts `Y_com` by only **`+6.23 mm`**.
  - **Combined max sway = `+9.95 mm`** vs required **`+18.11..+25.00 mm`** → **STILL FAILS BY `8.16–15.05 mm`!**

### Exact Mechanical Fixes Used in Real Walking T-Rexes (`v4.2` Trade Study)

| Fix Architecture (How Real Walkers Solve It) | Exact `v4.2` Geometry / Actuation | `Y_com` Margin on 1 Foot | Extra Servos | Pros / Cons |
|---|---|---:|---:|---|
| **Option A (Recommended 0-Extra-Leg-Servo Fix): Narrowed Foot Track + Asymmetric Medial Sole Flange + Synced Neck/Tail Sway** | Step thigh/shin clevis `16 mm` inward → foot center **`Y = ±26.0 mm`**; asymmetric sole **`Y = [+2.5, +44.5] mm`** (`5.0 mm` L–R gap, zero foot-clash). Sync `MG996R` neck + tail sway `±35°` (`+9.95 mm`, or `+11.85 mm` if `90 g` LiPo rides swinging tail base at `X = -100 mm`) | **`+7.45 mm` to `+9.35 mm` INSIDE sole!** | **0** *(+1 tiny tail-yaw servo if tail driven)* | Keeps 2-servo hip simplicity; mimics real LEGO/Technic & biomech counter-sway! Needs smooth floor & `±35°` synchronized sway. |
| **Option B (Recommended True Static Biped): Option A Narrowed Stance + `1×` Parallelogram Hip-Roll / Ankle-Roll Weight-Shift Servo** | Narrowed foot **`Y = ±26.0 mm`** (`Y_inner = +2.5 mm`) + `1× MG996R` driving parallel lateral-shift linkage to lean `6.0°` (`Y_com = +14.0 mm`). Required roll torque = `1.04` static + `0.34` dyn = **`1.38 kg·cm`** (`MG996R` `SF = 6.8×`! On wide `v4.1` track: `14.3°`, `3.24 kg·cm`, `SF = 2.9×`) | **`+11.50 mm` INSIDE sole!** | **+1** (`MG996R`, `+55 g`) | **100% static 1-foot hold at any speed** (can pause mid-step without falling!). Best RC walk realism with DX8 6-ch (`Lemon Rx LM0080` has 2 spare channels!). |
| **Option C (Bulletproof Mechanical Toy / LEGO Technic T-Rex): Rocker-Cam / Dual-Contact Sliding Pad** | Narrowed sole (`Y_inner = +3 mm`) with `3–4°` medial bevel/rocker edge + eccentric hip-crank cam (tilts chassis naturally onto stance foot as swing foot lifts) **OR** low-friction PTFE/PLA dual-contact sliding toe pad (never fully airborne on 1 narrow foot) | Passive dynamic equilibrium | **0** | Zero fall risk on tabletops; matches `IMG_5560-5563` mechanical walker kinematics; looks slightly more "shuffling/rocking" than high-stepping. |

---

## 4. Check #3 — Hip `DS3218MG` Stall Torque, Spline Bending & `5A UBEC` Budget

`DS3218MG` rated specs: **`19.0 kg·cm @ 5V` (`1.86 N·m`)** stall / **`21.5 kg·cm @ 6.8V` (`2.11 N·m`)** stall; safe continuous thermal duty (`30%` stall) = **`5.70 kg·cm @ 5V`** `[VERIFIED SOURCE]`.

### Single-Leg Hip Pitch Torque Audit (`M_total = 814.68 g`, `M_upper = 740.10 g` above stance hip)

| Load Case | Lever Arm (mm) | Torque (`kg·cm`) | Torque (`N·m`) | `%` of 5V Stall (`19 kg·cm`) | Safety Factor (vs 5V Stall) | Verdict |
|---|---:|---:|---:|---:|---:|---|
| Neutral stance pitch hold (`v4.1` unbalanced, `X_hip = -14`) | 24.33 | **1.80** | 0.177 | 9.5% | **10.6×** | PASS (well below 30% thermal) |
| Balanced stance (`LiPo @ X = +0.9` → `X_com = +8.0`) | 22.00 | **1.63** | 0.160 | 8.6% | **11.7×** | PASS |
| Rear-pelvis LiPo (`X = -55` → `X_com = +1.82`) | 15.82 | **1.16** | 0.114 | 6.1% | **16.4×** | PASS (lowest thermal load!) |
| Worst-case gait phase (`phase = 0.25`, upper CoM arm) | 26.41 | **1.95** | 0.192 | 10.3% | **9.7×** | PASS |
| Worst-case ankle-to-hip GRF pushoff (`phase = 0.75`) | 84.80 | **6.91** | 0.678 | 36.4% | **2.7×** | CAUTION (>30% cont. thermal) |
| Worst-case toe-tip pushoff (`static` / `1.8× dynamic` impact) | 85.76 | **6.99 / 12.58** | 0.685 / 1.234 | **36.8% / 66.2%** | **2.7× / 1.5×** | PASS peak, **DO NOT stall/hold** |

- **Hidden Failure Mode A — Single-Shear Servo Spline Bending:** The thigh mounts cantilevered on the `DS3218MG` 25T spline with **zero outboard bearing support**. At `814.7 g` (`7.99 N`), lateral bending moment on the servo output bearing is **`0.73 kg·cm` (`0.072 N·m`)** at thigh centerline (`9 mm` overhang) and up to **`2.68 kg·cm` (`0.263 N·m`)** on outer-edge foot contact (`32.9 mm` overhang), rapidly wearing servo bushings and twisting the `1.0 mm` PLA pocket wall `[INFERENCE]`. **Fix:** Add an outboard coaxial `M3`/`608ZZ` double-shear hip bearing boss on the outer torso flank!
- **Hidden Failure Mode B — `5A UBEC` Brownout Under Simultaneous Stall:** Normal walking draws `~2.4–3.7 A` (OK for `5A UBEC`), but a stumble stalling `2× DS3218MG` (`2.4–3.2 A` each) + `MG996R` (`2.5 A`) + `MG90S` (`0.7 A`) peaks at **`8.0–9.6 A`**, browning out the `Lemon Rx LM0080` `[INFERENCE]`. **Fix:** Add a `2200–4700 µF 10V` low-ESR brownout capacitor on the Rx bus or upgrade to an `8A–10A` UBEC (or dual `5A` UBECs separating hips from Rx/head) `[NEEDS HUMAN CHECK]`.

---

## 5. Additional Fatal `v4.1` CAD & Kinematic Bugs Found Directly in `build_trex_v4_walker.py`

1. **Physical Chassis Bay Collisions (`L398–407`) `[VERIFIED SOURCE]`:**
   - `DS3218MG` pockets span `X = [-32.5, +8.5]`, `Y = ±[11.0, 33.0]`, `Z = [-26.75, +14.75]`.
   - `MG996R` neck pocket spans `X = [+37.5, +58.5]`, `Y = [-20.75, +20.75]`, `Z = [-13.5, +29.5]`.
   - Belly LiPo bay spans `X = [-21.0, +53.0]`, `Y = [-22.0, +22.0]`, `Z = [-30.0, -6.0]`.
   - **Result:** Belly bay overlaps **both** hip servos by **`29.5 × 11.0 × 20.75 mm`** AND the neck yaw servo by **`15.5 × 41.5 × 7.5 mm`**, leaving only **`29.0 mm` clear X-length** (`X = +8.5..+37.5`) — a `70–75 mm` `2S 1500mAh LiPo` **cannot physically fit**!
2. **Broken 4-Bar Linkage + Collapsing Passive Legs (`L387, L535, L788–799`) `[VERIFIED SOURCE]`:**
   - Chassis linkage boss `(-28, ±41, 14)` to shin lug `(22, ±52, -52)` measures **`83.02 mm`** at neutral, but `build_v4_linkage_rod()` prints a **`64.0 mm`** rod (**`19.02 mm` too short** — cannot even bolt on!).
   - Worse, the knee-to-ankle and ankle-to-foot joints have **zero actuators and zero secondary linkage rods** — free-spinning `M3` pins will immediately fold/collapse to the floor under `815 g`!
3. **`DS3218MG` Eccentric Shaft Offset & `1.0 mm` Paper-Thin Wall (`L378, L396–401`) `[VERIFIED SOURCE]`:**
   - Real `DS3218MG` output splines sit **`~10 mm` off-center** along the `40 mm` case, so centering the pocket on `(-12, -6)` causes the physical spline to miss the `Ø8.4 mm` hip bore by `~10 mm`.
   - Pocket `Y = ±[11, 33]` inside main frame `Y = ±34` leaves a **`1.0 mm` outer wall**, and the `54 mm`-wide internal hollow (`Y = ±27`) completely deletes the servo pocket's inner wall!
4. **Hip Assembly Misalignment (`L385` vs `L778`) `[VERIFIED SOURCE]`:** Chassis hip bore sits at `(-12, ±39, -6)`, while `assemble_v4_walker` mounts thighs at `(-14, ±42, -8)` (**`2.83 mm` radial offset**).
5. **90° Tail-Root Hinge Axis Mismatch (`L410` vs `L652`) `[VERIFIED SOURCE]`:** Chassis rear yoke bore is `axis="y"` (pitch pin), while `tail_seg_0` front tongue bore is `axis="z"` (yaw pin) — perpendicular, bolt physically cannot pass through!
6. **Asymmetric `1×` Stride Limp (`L714`) `[VERIFIED SOURCE]`:** `body_pitch_deg = -4.0 + 4.5*sin(phase)` oscillates at `1×` instead of `2×` gait frequency, giving `19.1 mm` left-foot lift vs `9.5 mm` right-foot lift.

---

## 6. Exact `v4.2` CAD Checklist for Producer (`worker_ralph`)

1. **Narrow Stance + Asymmetric Medial Sole:** Offset thigh/shin clevis inward `16 mm` (`Y_foot_center = ±26 mm`); reshape foot sole to `Y_local = [-23.5, +18.5]` (L) / `[-18.5, +23.5]` (R) so `Y_inner = ±2.5 mm` (`5.0 mm` L–R gap), and extend rear heel stabilizer `-26 → -38 mm`.
2. **Add Lateral Weight-Shift Mechanism (Choose 1):**
   - **Best RC Walker (Option B):** Add `1× MG996R` parallelogram hip-roll sway servo (`±6°`, `1.38 kg·cm` required, `SF = 6.8×`) using spare Ch5 on `Lemon Rx LM0080`.
   - **Best 2-Hip-Servo Walker (Option A/C):** Pair narrowed medial soles (`Y_inner = ±2.5 mm`) with synchronized `±35°` neck + tail sway (`+9.95 mm` CoM shift) or `3.5°` rocker-cam inner sole bevel.
3. **Close the Leg Kinematic Chain:** Replace passive free-spinning knee/ankle joints with either a true verified 2-stage parallel 4-bar linkage (exact pin-to-pin rod lengths matched to CAD!) keeping the foot permanently parallel to the floor, OR a coupled single-DOF Klann/cam-crank walking linkage, OR active knee/ankle servos.
4. **Redesign Chassis Core (`build_v4_chassis_core`):**
   - Shift `DS3218MG` pockets `10 mm` along X so the real 25T spline centers exactly on `(-12, -6)`; widen main chassis to `Y = ±37 mm` (`>=3.5 mm` outer wall) + add inner `3.0 mm` servo mounting ribs + outboard `M3/608ZZ` double-shear hip bearing support.
   - Move `2S 1500mAh LiPo` into either a **dropped belly sump (`X = +1 mm, Z = -36 mm`)** (`X_com = +8.0 mm`, `0 g` ballast!) OR a **rear pelvis cassette (`X = -55 mm`)** clear of all 3 torso servos.
   - Fix `assemble_v4_walker` `T_hip` to `(-12, ±Y_hip, -6)`, rotate rear tail yoke bore (`L410`) to `axis="z"`, and change `body_pitch_deg` to `cos(2*phase)`.
5. **Hardware Check `[NEEDS HUMAN CHECK]`:** Caliper-verify actual `DS3218MG` spline offset (`~10 mm`), `2S 1500mAh LiPo` dimensions, and add a `2200–4700 µF 10V` brownout cap (or `8A` UBEC) on the Rx rail before first powered walk test.
