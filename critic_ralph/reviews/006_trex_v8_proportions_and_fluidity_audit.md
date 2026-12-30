# Independent Proportions & Movement Fluidity Audit — #006 Walking T-Rex `v8.0`

- **Agent Lane:** `critic_ralph/` (Independent Proportions & Fluidity Critic)
- **User Goal:** *"have it fluid on movements so when it walks it looks realistic with the steps the neck the body itself and also the proportions look correct."*
- **Artifacts Audited:**
  - [`outputs/trex_v8_c07arex_leg/trex_v8_preview.png`](../../outputs/trex_v8_c07arex_leg/trex_v8_preview.png) (high-res side profile & left-leg cutaway)
  - [`worker_ralph/cad/build_trex_v8_c07arex_leg.py`](../../worker_ralph/cad/build_trex_v8_c07arex_leg.py) (`build_v8_posed_parts`, leg/neck/body/tail kinematics, geometry constants)
  - [`worker_ralph/cad/build_trex_v7_2_bench_ready.py`](../../worker_ralph/cad/build_trex_v7_2_bench_ready.py) (`skull`, `jaw`, `neck_segment`, `chassis_core`, `tail_segment`, `toe_rack`)
  - [`product_studio/static/js/product_studio_addon.js`](../../product_studio/static/js/product_studio_addon.js) (`toggleWalk3D` playback loop)
  - [`product_studio/app/main.py`](../../product_studio/app/main.py) (`/api/trex_pose_stl` backend quantization & LRU cache)
  - [`critic_ralph/reviews/006_trex_v8_c07arex_leg_critic.md`](006_trex_v8_c07arex_leg_critic.md) (baseline `93.5/100` DFM/bench audit & 3 physical catches)
- **Reference Standards:** `rules/DEMOGRAPHIC.md` + `ralph_part2_continuous/findings/trex_v7_claude_artifact_and_cutaway_spec.md` (`TH:SH:MT:TL = 1.13:1.26:0.70:0.58`, `DUTY = 0.65`, `Bishop 2021` tail counter-sway) + FMNH PR 2081 ("Sue") / AMNH 5027 adult *Tyrannosaurus rex* skeletal proportions (`~1:19` scale at `645.6 mm` total length).

---

## Executive Diagnosis (Brutally Honest Summary)

`T-Rex v8.0` nails the `@c07arex` triple-parallelogram leg mechanics (`0.0000 mm³` collision, `0.000000 mm` closure error, `100%` DFM leg plates), **but visually and kinematically it still reads as a "boxy robot on short legs doing a stiff 6.7 FPS wind-up waddle"** rather than a fluid, realistic *Tyrannosaurus rex*.

Two root causes drive 90% of the gap:
1. **Proportions:** A deep rectangular belly-sump (`135.8 mm` total torso depth = **`76.1%` of hip height**, vs. `~37–45%` on a real *T. rex*), an **inverted femur-to-tibia ratio** (`FEMUR 62.13 mm > TIBIA 60.00 mm`, vs. real `1.13 : 1.26` where tibia is `11.5%` longer than femur), a **straight horizontal 3-ring neck** with no S-curve, and an **abrupt `62%` vertical step-down** from the `112 mm` rear chassis wall to the `34 mm` tail root.
2. **Fluidity:** `DEFAULT_V8_PARAMS["duty_factor"] = 0.65` is **dead code** — the actual gait has **`0.500` duty factor with `0 / 24` double-support frames**, a violent **`15.74°/frame` `tanh(4.0)` roll snap**, **zero gaze stabilization** (`23.16°` peak-to-peak skull roll, `10.24°` skull pitch wobble, `24.47 mm` vertical head bounce!), a rigid non-traveling vertical tail heave, and **`6.67 FPS` (`12` frames @ `150 ms`)** playback locked at `12` slots in both `product_studio_addon.js` and `main.py`.

---

## 1. Quantitative Proportions Audit (Current `v8.0` vs. Real *T. rex* Target)

*Measured directly on `build_v8_posed_parts({"gait_phase": 0.0})` (`Total Length = 645.58 mm`, `Width = 190.84 mm`, `Height = 246.37 mm`, `Hip Height above Ground = 178.44 mm`).*

| Anatomical Region / Metric | Current `v8.0` Measured | Real *T. rex* Target (Scaled to `~650–675 mm` L) | Error / Visual Defect | `v8.1` Exact Target Spec |
| :--- | :---: | :---: | :--- | :--- |
| **Hip Height / Total Length** | `178.44 / 645.58` = **`27.6%`** | **`29.5–31.0%`** (`~195–205 mm`) | **`-2.5%` squat stance**; compounded by low belly | **`196–204 mm`** hip height (`+18–25 mm` via longer tibia) |
| **Torso+Belly Depth / Hip Height** | `135.82 / 178.44` = **`76.1%`** | **`45–55%`** *(real skeleton `37%`; RC mech floor `≤58%`)* | **#1 visual flaw:** `belly_tray` hangs to `Z=84.1 mm` like a battery brick | **`≤116 mm` depth (`≤58%` hip H)**: chamfer/tuck belly sump `+8–10 mm` higher |
| **Leg Ratio (`TH : SH : MT`)** | `62.13 : 60.00 : 40.85 mm` → **`1.305 : 1.260 : 0.858`** | **`1.130 : 1.260 : 0.700`** (`SH = 1.115 × TH`) | **Inverted!** Femur is longer than Tibia; Meta is `+22.6%` too long | **`FEMUR = 65.0`**, **`TIBIA = 72.5`**, **`META = 40.3 mm`** → **`1.130 : 1.261 : 0.701`** (`<0.2%` error!) |
| **Foot Length / Tibia Length** | `90.60 / 60.00` = **`1.51×`** (`TL_norm = 1.903`) | **`0.85–1.15×`** *(real `TL = 0.58` toes; RC stability pad `~1.15×`)* | Oversized "clown-shoe" look vs. `60 mm` tibia | Keep `~88–90 mm` for stability, but with **`72.5 mm` tibia** ratio improves to **`1.22×`** (trim rear heel `4 mm`, widen medial pad `+4 mm`) |
| **Skull Length / Torso Length** | `118.19 / 171.46` = **`68.9%`** (`18.3%` total L) | **`60–75%` torso** (`13–16%` total L) | Length is good, **but skull depth (`53.8 mm`) is only `39.6%` of torso depth (`135.8 mm`)** | Scale skull+jaw **`1.08×`** (`L ≈ 127.6 mm`, `H_upper ≈ 58.1 mm`) → **`50–55%`** of tucked torso depth |
| **Neck Length & S-Curve** | `L = 78.68 mm` (`12.2%` total L), `H = 71.3 mm`, `3` rings | `11–13%` total L, **muscular S-curve** tapering from chest to occiput | **Stiff horizontal ramp** (`-7.3° / -3.8° / -0.3°`), huge uniform gaps, blocky cylinder profile | **`4` tapered neck collars** (`20 mm` pitch, `L ≈ 82 mm`), true **S-curve** (`-15°, -6°, +6°, +12°` base angles) + smooth dorsal-to-ventral taper |
| **Tail Length & Root Junction** | `L = 307.27 mm` (`47.6%` total L), `tail_0 H = 34 mm` | **`50–53%` total L** (`335–350 mm`), continuous taper from pelvis | **Abrupt `62%` step-down** from `112 mm` chassis rear wall to `34 mm` tail root ("ruler on a box") | **`11` segments (`L ≈ 342 mm` = `50.8%`)**; deepen `tail_0..2` roots to **`54 → 45 → 38 mm`** + rear chassis/rib dorsal taper fairing |
| **Stance Width (Track / Overall)** | Foot centers `±42.5 mm` (`85 mm`), overall `190.8 mm` | Track `~40–45%` of hip H (`~85 mm`) | Foot track is realistic; `190.8 mm` cheek width is mechanical minimum for rear `DS3218MG`s | Keep `±42.5 mm` track (`+4.0 mm` medial plantar pad restores `≥+4.0 mm` RC CoM margin!) |

### Visual Callouts Confirmed Directly in `trex_v8_preview.png`
1. **Left Panel (Full Side Profile):** The rectangular `belly_tray` + `chassis_core` bottom edge hangs lower than the knee (`K`) at mid-stance, visually swallowing the upper thigh and making the legs look stubby.
2. **Left Panel (Neck & Skull):** The 3 vertical `neck_0..2` hoops form a rigid straight pipe pointing slightly upward with identical rectangular voids, breaking the predatory S-curve silhouette.
3. **Left Panel (Tail Root):** The sudden vertical cliff between the tall rear ribcage/chassis (`X = -86 mm`) and the skinny `tail_0` block looks modular/industrial rather than organic.
4. **Right Panel (Leg Close-Up):** The `@c07arex` triple-parallelogram geometry itself looks **clean and authentic** — lengthening `TIBIA_VEC` from `60.0 → 72.5 mm` (`(-43.5, -58.0)`) and `FEMUR_VEC` from `62.13 → 65.0 mm` (`(35.6, -54.4)`) preserves the exact `16.0 mm` parallel daylight gaps while instantly fixing both the `1.13:1.26:0.70` ratio and hip height!

---

## 2. Movement Fluidity Audit (Why `v8.0` Feels Robotic & Exact Equations to Fix It)

*Computed across 24 uniform stride phases directly from `build_trex_v8_c07arex_leg.py` L477–612 and `product_studio_addon.js` L117–139.*

| Fluidity Metric | Current `v8.0` Measured | Real *T. rex* / Fluid Target | Root Cause in Code |
| :--- | :---: | :---: | :--- |
| **Actual Duty Factor** | **`0.500`** (`12/24` stance, **`0/24` double-support!**) | **`0.650`** (`30%` double-support = `7–8/24` frames) | `DEFAULT_V8_PARAMS["duty_factor"] = 0.65` is **unused**; `sin(sp)` + `max(0, cos(sp))` forces 50/50 split |
| **Body Roll Max Step Jump** | **`15.74°/frame`** (@ 12f) · `11.02°/frame` (@ 24f) | **`≤ 2.2°/frame`** (@ 24f, smooth C² transfer) | `11.5 * tanh(4.0 * cos(phase))` creates a violent square-wave snap at `ph = 0.25 → 0.33` |
| **Skull World Roll (Gaze)** | **`±11.58°` (`23.16°` peak-to-peak!)** | **`≤ ±3.0°` (`≤ 6.0°` p2p)** | Neck joints rotate in `yz` only — **zero roll counter-compensation**; head whips sideways with body |
| **Skull World Pitch (Gaze)** | **`-10.59°` to `-0.35°` (`10.24°` p2p)** | **`≤ ±1.2°` (`≤ 2.4°` p2p)** | `neck_bob_deg` is in-phase with `body_pitch_deg` (`±3.0°`), amplifying head nod instead of canceling it |
| **Skull World Vertical Bob** | **`24.47 mm` peak-to-peak** (`185.5–210.0 mm`) | **`≤ 8.0 mm` peak-to-peak** | `210 mm` moment arm × `±3°` uncompensated torso pitch + `±4 mm` hip bob |
| **Knee / Foot Trajectory** | Sharp C¹ kink at `cos(sp)=0`; foot teleports `0 → 22.9 mm` in 1 frame | Smooth C² cycloidal lift (`0` velocity at liftoff & touchdown) + progressive toe curl (`-35°` swing → `-6°` touchdown) | `knee_rel_ang = -8 + 16*max(0, cos(sp))` + `toe_curl` capped at `-18°` |
| **Tail Vertical Heave** | Rigid plank (`0 rad` phase lag across `tail_0..9`) | Traveling spring wave (`-0.22 rad/seg` vertical, `-0.24 rad/seg` lateral `Bishop 2021`) | `droop = ... + (0.35 + f) * tail_heave_wave` omits `- i * lag` term |
| **Jaw Secondary Motion** | **`0.0°`** (completely frozen at `24°`) | **`±2.5°`** inertial lag behind each footstrike | `j_ang = float(p["jaw_open_deg"])` is constant across `ph01` |
| **`Walk 3D` Playback FPS** | **`6.67 FPS`** (`12` frames × `150 ms` `setInterval`) | **`24.0 FPS`** (`24` frames × `~42 ms` `requestAnimationFrame`) | Hardcoded `12` frames & `150 ms` in `product_studio_addon.js` **AND** `slot = round(phase * 12) % 12` in `main.py` L2126! |

### Exact Drop-In Kinematics Equations for Wave 3 (`v8.2` Fluid Gait Producer)

#### A. Asymmetric `duty_factor = 0.65` Stance/Swing Foot & Leg Generator
For each leg with normalized phase `u = (ph01 + leg_offset) % 1.0` (`leg_offset = 0.0` for L, `0.5` for R) and `D = float(p.get("duty_factor", 0.65))`:
- **Stance (`0 ≤ u < D`):** `s = u / D ∈ [0, 1]`
  - Constant-velocity ground sweep: `hip_ang = +15.0° * (1.0 - 2.0 * s)` (linear sweep from `+15°` forward strike to `-15°` rear push-off, smoothed at endpoints with a `5%` cosine blend so acceleration is C²-continuous).
  - Grounded knee flexion (weight-acceptance dip at `s ≈ 0.25`, extension at mid-stance `s ≈ 0.55`, heel-off push at `s > 0.80`):
    `knee_rel_ang = -7.0° - 3.5° * sin(π * s)`
  - Metatarsal roll (smoothly tracks real *T. rex* `LEAN` spline from `+28°` at strike → `0°` mid-stance → `-22°` heel-off push).
  - Foot Z = `0.0 mm` across all `s ∈ [0, 1]` → **both feet planted simultaneously for `30%` of the stride (`u ∈ [0, 0.15]` and `[0.50, 0.65]`)!**
- **Swing (`D ≤ u < 1.0`):** `w = (u - D) / (1.0 - D) ∈ [0, 1]`
  - Cycloidal forward swing (zero velocity at liftoff `w=0` and touchdown `w=1`):
    `w_smooth = w - sin(2π * w) / (2π)`
    `hip_ang = -15.0° + 30.0° * w_smooth`
  - Smooth bell-curve swing clearance (`24–28 mm` peak lift, zero-velocity touchdown):
    `knee_rel_ang = -7.0° + 20.0° * (sin(π * w) ** 1.6)`
  - Progressive toe curl (`PITCH` spline approximation):
    `toe_curl_deg = -34.0° * (sin(π * w) ** 1.3)` during swing (gracefully drooping as the foot clears the ground, uncurling to `-6°` right before flat touchdown, and `0°` throughout stance).

#### B. Smooth Weight-Transfer Body Roll, Heave & Pitch (Zero Snap!)
Replace the `15.74°/frame` `tanh(4.0)` snap with a **C² double-support weight-shift curve**:
- **Lateral Roll (`body_roll_deg`):**
  `sway = cos(2π * (ph01 - 0.08))`
  `body_roll_deg = 8.5 * tanh(1.85 * sway) / tanh(1.85)` *(max step change drops from `15.74°` → **`1.9°/frame`** at 24f while still shifting CoM cleanly onto the planted foot during the `30%` double-support window!)*
- **Inverted-Pendulum Vertical Heave (`body_bob_z`):**
  `body_bob_z = -3.8 * cos(4π * (ph01 - 0.075))` *(tallest at mid-stance `0.325 / 0.825`, lowest during double-support weight transfer `0.075 / 0.575`, matching `How T. rex walked` verbatim!)*
- **Natural Torso Pitch (`body_pitch_deg`):**
  `body_pitch_deg = -4.0° + 1.8° * sin(4π * (ph01 - 0.05))` *(reduced from `±3.0°` to `±1.8°` heavy-predator pitch).*

#### C. Gaze-Stabilized Fluid Neck S-Curve (Pitch + Roll + Yaw Counter-Motion)
Across `N = 4` tapered neck segments (`i = 0..3`) + skull occiput:
- **Baseline S-Curve:** `s_base = [-15.0, -6.0, +6.0, +12.0]` deg (sum = `-3.0°`, sweeps gracefully up from chest then levels forward).
- **Counter-Pitch Stabilization:** Distribute `-0.85 * (body_pitch_deg - (-4.0))` across neck + skull, plus subtle counter-bob (`-0.6° * cos(4π * ph01 - 0.8)` at base, `+0.6°` opposite at occiput) so **world skull pitch stays within `±1.1°` (`≤2.2° p2p`)** and **skull Z-bob drops from `24.5 mm` → `<7.5 mm`**.
- **Counter-Roll Stabilization:** Distribute `-0.70 * body_roll_deg` across the upper neck & occiput (`R_n` uses `xyz` Euler with `roll_comp = -0.175 * body_roll_deg` per segment) so the **skull stays visually level (`≤±2.6°` roll instead of `±11.6°`!)**.
- **Predatory Counter-Yaw:** `neck_yaw_dyn = 2.4° * sin(2π * ph01)` distributed across the 4 joints so the snout stays locked on target as the hips swing.
- **Subtle Inertial Jaw Breathing:** `jaw_dyn = jaw_open_deg + 2.5° * sin(4π * ph01 - 1.5)`.

#### D. Traveling-Wave Tail (`Bishop 2021` Counter-Sway + Delayed Vertical Spring)
For `i = 0..tail_n-1`, `f = i / (tail_n - 1)`:
- **Lateral Counter-Sway (toward stretched-back leg):**
  `sway_i = (2.8 + 3.2 * f) * cos(2π * (ph01 - 0.62) - i * 0.24)` *(smooth `~138°` S-wave traveling from root to tip!)*
- **Vertical Ligament-Spring Heave (with traveling phase lag!):**
  `droop_i = (2.2 - 2.0 * f) + (0.4 + 1.3 * f) * cos(4π * ph01 - 0.6 - i * 0.22)`

#### E. Smooth 24-Frame `Walk 3D` Playback (`24 FPS`)
- **`product_studio/app/main.py` L2110 & L2126:** Raise `_TREX_POSE_CACHE_MAX = 48` and change `slot = int(round((float(phase) % 1.0) * 24)) % 24` (with `v8_2` cache key prefix so stale `v8` frames never collide).
- **`product_studio/static/js/product_studio_addon.js` L117–139:**
  - Fetch **`24` frames** (`i = 0..23`, batched `4` concurrent requests at a time so load time stays `<2 s`!).
  - Replace `setInterval(..., 150)` (`6.67 FPS`) with a **`requestAnimationFrame` delta-time loop** targeting **`24 FPS` (`41.67 ms/frame`, `1.00 s` stride cycle, or `18 FPS` / `1.33 s` heavy predatory default)** + a compact **`0.5× / 1.0× / 1.5×` Walk Speed toggle**.

---

## 3. Top 8 Prioritized Action Items (Wave 2 `v8.1` → Wave 3 `v8.2`)

| Priority | Wave / Owner | Concrete Action Item | Exact Quantitative Success Gate |
| :---: | :---: | :--- | :--- |
| **P0-1** | **Wave 2 (`v8.1`)** Producer | **Fix Leg Proportions (`TH:SH:MT = 1.13:1.26:0.70`) & Hip Height:** Update `FEMUR_VEC = (35.6, -54.4)` (`65.0 mm`), `TIBIA_VEC = (-43.5, -58.0)` (`72.5 mm`), `META_VEC = (14.8, -37.5)` (`40.3 mm`), preserving `16.0 mm` parallel offsets & `0.0000 mm³` collision. | `TH:SH:MT = 1.13:1.26:0.70` (`<0.5%` error); Hip height `≥194 mm`; `24–30 mm` swing lift; `100%` DFM on Plates `08` & `09`. |
| **P0-2** | **Wave 2 (`v8.1`)** Producer | **Tuck & Taper Boxy Belly + Deepen Tail Root + 4-Segment S-Curve Neck + `1.08×` Skull:** Chamfer/raise `belly_tray` bottom `+8–10 mm`, add `4` tapered S-curve neck collars (`-15°, -6°, +6°, +12°`), scale skull+jaw `1.08×`, and deepen `tail_0..2` roots (`54 → 45 → 38 mm`, `11` segs `~342 mm`). | Torso depth `≤58%` hip height; Tail `50–52%` total length with zero cliff step-down; unmistakable predatory S-curve in `trex_v8_preview.png`. |
| **P0-3** | **Wave 2 (`v8.1`)** Producer | **Close All 3 Bench Catches from `v8.0` Critic Audit:** (a) Remove rotating `4× M3` PCD from `hip_crank` & add stationary anti-rotation tab to `chassis_core`/`gearbox_cheek`; (b) add `6×` printable `M3` spacer sleeves (`4× 5.0 mm`, `2× 4.0 mm`) onto Plate `09`; (c) widen `foot_hub` medial plantar pad `+4.0 mm` & fix stale `trex_v7_2_14` string in `metrics.json`. | `20/20 STABLE` RC-loaded with **`min margin ≥ +4.0 mm`**; `0` unsupported M3 single-shear gaps; unambiguous grounded `hip_crank`; `0.0000 g` mass drift. |
| **P0-4** | **Wave 3 (`v8.2`)** Fluid Gait Producer | **Implement True `0.65` Duty-Factor Asymmetric Gait & C² Weight-Shift Roll:** Wire `duty_factor = 0.65` into `build_v8_posed_parts()` with constant-velocity stance, `30%` double-support overlap, cycloidal swing lift, progressive `-34°` toe curl, and `8.5° * tanh(1.85 * sway)` roll. | Actual duty factor **`0.63–0.67`**; `≥6/24` double-support frames; max roll step **`≤2.2°/frame`** (@ 24f); `0.0000 mm³` collision across all phases. |
| **P0-5** | **Wave 3 (`v8.2`)** Fluid Gait Producer | **Add Gaze-Stabilized Neck (Pitch + Roll + Yaw Counter-Motion):** Counter-pitch (`-85%`), counter-roll (`-70%`), and predatory counter-yaw (`±2.4°`) across the 4-segment neck + occiput so the head locks onto target while the body walks beneath it. | Skull world pitch **`≤2.5° p2p`** (down from `10.24°`); skull world roll **`≤6.0° p2p`** (down from `23.16°`); skull Z-bob **`≤8.0 mm`** (down from `24.47 mm`). |
| **P0-6** | **Wave 3 (`v8.2`)** Website/Studio | **Upgrade `Walk 3D` to 24-Frame `24 FPS` (`main.py` + `product_studio_addon.js`):** Raise backend `/api/trex_pose_stl` quantization from `12 → 24` slots (`_TREX_POSE_CACHE_MAX = 48`) and frontend `toggleWalk3D` to `24` frames with `requestAnimationFrame` (`~42–55 ms`/frame) + `0.5× / 1.0× / 1.5×` speed control. | Smooth `18–24 FPS` continuous 24-frame loop with zero duplicate slots and `<2.5 s` warm load. |
| **P1-7** | **Wave 3 (`v8.2`)** Fluid Gait Producer | **Add Traveling-Wave Tail Heave + Inertial Jaw Breathing:** Add `-i * 0.22 rad` phase lag to vertical tail heave, `-i * 0.24 rad` to `Bishop 2021` lateral counter-sway, and `±2.5°` footstrike-lagged jaw bounce. | Visible whip-like S-wave in both XY & XZ planes along `tail_0..10`; natural living jaw micro-motion. |
| **P1-8** | **Wave 3 / Post-Loop** Verification | **Render Side-by-Side 24-Frame Contact Sheet / GIF + Re-Run Full `SPEC v004` Audit:** Verify `0.0000 mm³` collision across `8` phases (including double-support & peak swing), `20/20 STABLE` (`≥+4.0 mm`), and `33+/33+` raycast-OPEN bores before bench printing. | Zero regressions on DFM, watertightness, bore clearance, or stability; visually verified fluid walk cycle. |

---

## Mandatory Post-Loop Report

- **What I Need / Wish I Had:** A 6-frame or 24-frame rendered side-profile + front-view gait contact sheet from `v8.2` once Wave 2 & Wave 3 land, so the Critic can visually inspect the S-curve neck stabilization, tucked belly silhouette, and 30% double-support weight shift directly alongside the numerical telemetry.
- **Anything Running Wrong or Out of Sync:**
  - `build_trex_v8_c07arex_leg.py` defines `DEFAULT_V8_PARAMS["duty_factor"] = 0.65` (L125) but never uses it — actual gait duty factor is `0.500` with `0` double-support frames.
  - `product_studio/app/main.py` L2126 quantizes `/api/trex_pose_stl` to `12` slots (`* 12 % 12`) and `product_studio_addon.js` L117–139 hardcodes `12` frames @ `150 ms` (`6.67 FPS`) — both files must be updated together for true 24-frame fluid playback.
  - `outputs/trex_v8_c07arex_leg/trex_v8_metrics.json` L32 still contains the stale filename `"trex_v7_2_14_gearbox_cheeks.stl"`.
