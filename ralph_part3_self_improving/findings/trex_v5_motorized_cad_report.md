# T-Rex `v5.0` Motorized Walking CAD Report (`trex_v5_motorized_cad`)

- **Lane:** Producer (`worker_ralph/`) → Verification Findings (`ralph_part3_self_improving/findings/`)
- **Candidate Script:** [build_trex_v5_motorized.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v5_motorized.py)
- **Baselines Preserved Untouched:** [build_trex_v4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) (`v4.3`) & [build_trex_v4_4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_4_walker.py) (`v4.4/v4.5`)
- **Output Directory:** [outputs/trex_v5_motorized/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v5_motorized) (`13` printable plates + `trex_v5_assembled_walker.stl` + `metrics.json`)
- **Tooling:** `product_studio/.venv/bin/python` (`trimesh` + `manifold3d`, `app/dfm_engine.py`, `app/physics_engine.py`)
- **Triple Crown Verdict:** **`PASS (DIGITAL)`** — **`0.0000 mm³`** pairwise collisions across all `31` shells × `5` core gait phases (`2,325` pairs, plus `2` bonus phases `0.70`/`0.90` = `3,255` pairs), **`20 / 20`** positive bipedal stability (polymer-only AND `+320.4 g` real RC/motor/UBEC/LiPo/bearing hardware), **`13 / 13`** watertight P1S plates (`<= 240 mm`, `0` floating shells, `0` sealed negative voids).
- **Overall Release Status:** **`DRAFT / READY FOR PHYSICAL PRINT GATE`** (NOT `SHIP` — no physical print logged in `idea-to-print/07_track/TRACKER.md` yet; `8/13` plates flag `oh45 > 12%` for tree supports on organic arches/sockets).

---

## 1. All 5 Real-Motor CAD Upgrades Implemented

| # | Upgrade | Part(s) Modified | Exact Implemented Dimensions (`mm`) | Wall / Clearance Check |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **True `DS3218MG` Hip Servo Bays** | `chassis_core` | Cavities widened to **`41.0 × 21.4 × 41.5 mm`** at `(-12.0, ±19.7, -6.0)`; **`49.6 × 10.0 mm`** ear bores (`Ø2.8 mm`, `r=1.4`, through to side wall `Y=±34.0` for M3 access & 0 voids); **`8.0 × 6.0 mm`** rear servo wire-exit notch per bay at `(-35.5, ±15.0, -21.0)` | Outer Y wall `3.6 mm` (`>= 2.0 mm`); `+0.45 mm/side` Y & `+0.50 mm/side` X FDM margin over nominal `40.0 × 20.5 mm` |
| **2** | **True `MG996R` Front Neck/Sway Servo Bay** | `chassis_core` | Cavity **`41.6 × 20.6 × 43.0 mm`** at `(44.0, 0.0, 10.0)` (`X: [23.2, 64.8]`, `Y: [-10.3, +10.3]`, `Z: [-11.5, +31.5]`); **`48.8 × 10.0 mm`** ear bores (`Ø2.6 mm`, `r=1.3`, open through top deck & spine rail); coaxial output clearance bore **`Ø13.0 mm`** (`r=6.5`) at `(54.0, 0.0, 35.0)` | Front X wall `7.2 mm` (cavity) / `2.3 mm` (front ear bore edge to `X=72.0`); roof `4.5 mm`; side wall `23.7 mm` |
| **3** | **Removable Vented Belly Cassette** | `chassis_core` + **NEW** `trex_v5_12_belly_tray.stl` | **Open-bottom sump in `chassis_core`:** outer `120.0 × 56.0 × 28.0 mm` (`Z: [-56, -28]`), internal open recess **`108.0 × 46.0 × 25.0 mm`** (NO bottom cap, `0` sealed voids!), `4× M3` bores (`Ø2.8 mm`) at `(±57.0, ±25.5)` + top wire pass-through slots.<br>**Separate 13th plate `belly_tray`:** flange `122.0 × 58.0 × 3.2 mm` (`4× Ø3.4 mm` ears), basket `107.2 × 45.2 × 22.0 mm` (`0.4 mm/side` slide fit), interior **`102.0 × 40.0 × 21.8 mm`**, `6×` bottom cooling vent slots (`4.5 × 26.0 mm`), `2×` Velcro strap slots/side, `16.5 × 9.5 mm` rear XT60/power-switch cutout | Sump side wall `5.0 mm`, end wall `6.0 mm`; inner thigh face at `Y=±42.5` leaves `14.5 mm/side` hip clearance; tray `100.0%` DFM (`oh45=0.67%`, `bed=6,339.3 mm²`) |
| **4** | **Opposing `608ZZ` Idler Bearing Pockets & `25T` CNC Horn Bolt Circle** | `thigh` + `chassis_core` | **`thigh`:** replaced blind `Ø20.4 × 6.0` pocket with **`608ZZ` press-fit pocket (`Ø22.25 × 7.2 mm`)** at `(0, -side*6.9, 0)` + **`25T` CNC round horn bolt circle (`4× Ø3.2 mm` on `Ø14.0 mm` PCD)** + **`Ø6.2 mm`** center spline-screw access bore.<br>**`chassis_core`:** opposing **`608ZZ` idler pocket (`Ø22.25 × 7.2 mm`)** on each `hip_boss` outer face at `(-12.0, ±38.8, -6.0)` | `thigh` rim wall **`8.375 mm`**; `hip_boss` rim wall **`3.875 mm`** (`>= 2.0 mm`); `4.5 mm` bulkhead to `DS3218MG` bay |
| **5** | **`MG90S` Jaw Servo Cradle + Enlarged Neck Wire Bore** | `skull_upper` + `neck_0..2` | **`skull_upper`:** internal cradle (`34.0 × 18.4 × 13.0 mm`) at `(-4.0, 0.0, 28.5)` fused to braincase roof, **`23.4 × 12.8 mm`** pocket, **`27.4 mm`** ear hole pitch (`X = -17.7, +9.7`, **`Ø2.0 mm`** bores), pushrod clearance slot aligned over jaw crank lug `(-11.0, 0, -0.5)`.<br>**`neck_0..2`:** center wire pass-through enlarged from `Ø7.6 mm` to **`Ø10.6 mm` (`r=5.3`)** centered at `(0, 0, -1.0)` | Cradle `Z_min = 22.0` clears `neck_2` tongue (`Z <= 20.43`) by `1.57 mm`; `neck` core retains `2.7 mm` bottom wall & `4.7 mm` top wall for 3-pin Dupont plugs |

*Issues caught & fixed during `v5.0` verification:*
1. First build showed `6` tiny sealed negative-volume bores inside `chassis_core` (4 lower `DS3218MG` ear bores + 2 front `MG996R` ear bores stopping `1 mm` short of exterior faces). Extending them cleanly through the side wall / top deck dropped `chassis_core` to **`1/1` shell, `0` sealed voids**.
2. First collision pass caught a `1.0001 mm³` rub between `neck_2`'s tongue and the bottom-rear edge (`Z=20.0..20.43`) of the new `MG90S` cradle block in `skull_upper`. Raising the cradle `1.5–2.0 mm` (`Z_bot = 22.0 mm`) eliminated it completely → **`0.0000 mm³`**.

---

## 2. Pairwise `manifold3d` Collision Audit (`31` Shells, `465` Pairs/Phase)

| Gait Phase (`gait_phase`) | Body Pitch (°) | Body Roll (°) | Body Bob Z (mm) | Shells | Non-WT | Pairs Checked | AABB Candidates | Hits (`>0.0001 mm³`) | Total Overlap (`mm³`) |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`0.00`** *(core)* | `-4.000` | `+11.744` | `+4.500` | `31` | `0` | `465` | `37` | **`0`** | **`0.0000`** |
| **`0.15`** *(core, default)* | `-0.671` | `-0.000` | `-1.391` | `31` | `0` | `465` | `31` | **`0`** | **`0.0000`** |
| **`0.35`** *(core)* | `-7.329` | `-11.955` | `-1.391` | `31` | `0` | `465` | `42` | **`0`** | **`0.0000`** |
| **`0.55`** *(core)* | `-1.943` | `-10.940` | `+3.641` | `31` | `0` | `465` | `38` | **`0`** | **`0.0000`** |
| **`0.75`** *(core)* | `-4.000` | `+10.940` | `-4.500` | `31` | `0` | `465` | `37` | **`0`** | **`0.0000`** |
| **`0.70`** *(bonus, tightest margin)* | `-1.943` | `+7.886` | `-3.641` | `31` | `0` | `465` | `36` | **`0`** | **`0.0000`** |
| **`0.90`** *(bonus, peak roll)* | `-7.329` | `+12.000` | `+1.391` | `31` | `0` | `465` | `39` | **`0`** | **`0.0000`** |

**Core 5-phase total:** `2,325` pairs checked, **`0` hits**, **`0.0000 mm³`**.
**All 7-phase total:** `3,255` pairs checked, **`0` hits**, **`0.0000 mm³`**.

---

## 3. `physics_engine.py` Bipedal Stability — ALL `20 / 20` Gait Phases

*(Material: Bambu PLA Basic, `3` walls, `20%` infill. Hardware = **`320.4 g`**: `2× DS3218MG 60 g`, `MG996R 55 g`, `MG90S 13.4 g`, `2S 1500mAh LiPo 90 g`, `6V 8A UBEC + Lemon Rx 22 g`, `2× 608ZZ bearings 10 g` transformed via `body_T`/`T_skull` + `bed_shift_mm`.)*

| Gait Phase | Polymer Margin (`mm`) | Polymer Tip (°) | Polymer Stable? | `+320.4 g` RC Margin (`mm`) | RC Tip (°) | RC Stable? | Support Area (`mm²`) |
| :---: | ---: | ---: | :---: | ---: | ---: | :---: | ---: |
| `0.00` | `+15.54` | `+5.3°` | **`True`** | `+15.55` | `+5.4°` | **`True`** | `3,989.2` |
| `0.05` | `+14.07` | `+4.9°` | **`True`** | `+13.85` | `+4.9°` | **`True`** | `3,989.2` |
| `0.10` | `+7.09` | `+2.5°` | **`True`** | `+6.73` | `+2.4°` | **`True`** | `3,989.2` |
| `0.15` | `+39.47` | `+14.2°` | **`True`** | `+41.14` | `+15.0°` | **`True`** | `11,870.4` |
| `0.20` | `+2.61` | `+0.9°` | **`True`** | `+1.78` | `+0.6°` | **`True`** | `3,989.2` |
| `0.25` | `+12.88` | `+4.4°` | **`True`** | `+12.09` | `+4.2°` | **`True`** | `3,989.2` |
| `0.30` | `+14.98` | `+5.1°` | **`True`** | `+15.29` | `+5.2°` | **`True`** | `3,989.1` |
| `0.35` | `+15.40` | `+5.2°` | **`True`** | `+15.74` | `+5.4°` | **`True`** | `3,989.1` |
| `0.40` | `+15.60` | `+5.3°` | **`True`** | `+15.89` | `+5.4°` | **`True`** | `3,989.1` |
| `0.45` | `+15.81` | `+5.4°` | **`True`** | `+15.96` | `+5.5°` | **`True`** | `3,989.2` |
| `0.50` | `+15.76` | `+5.4°` | **`True`** | `+15.70` | `+5.5°` | **`True`** | `3,989.2` |
| `0.55` | `+14.28` | `+5.0°` | **`True`** | `+14.00` | `+4.9°` | **`True`** | `3,989.2` |
| `0.60` | `+7.31` | `+2.6°` | **`True`** | `+6.89` | `+2.5°` | **`True`** | `3,989.2` |
| `0.65` | `+39.34` | `+14.2°` | **`True`** | `+41.18` | `+15.0°` | **`True`** | `11,870.4` |
| `0.70` | **`+2.42`** | **`+0.8°`** | **`True`** | **`+1.64`** | **`+0.6°`** | **`True`** | `3,989.2` |
| `0.75` | `+12.69` | `+4.3°` | **`True`** | `+11.96` | `+4.1°` | **`True`** | `3,989.2` |
| `0.80` | `+14.76` | `+5.0°` | **`True`** | `+15.14` | `+5.2°` | **`True`** | `3,989.2` |
| `0.85` | `+15.18` | `+5.1°` | **`True`** | `+15.59` | `+5.3°` | **`True`** | `3,989.1` |
| `0.90` | `+15.38` | `+5.2°` | **`True`** | `+15.74` | `+5.4°` | **`True`** | `3,989.1` |
| `0.95` | `+15.59` | `+5.3°` | **`True`** | `+15.81` | `+5.4°` | **`True`** | `3,989.2` |

**Stability Total:** Polymer-only **`20 / 20`**, `+320.4 g` real motorized hardware **`20 / 20`**.

---

## 4. `dfm_engine.py` Audit — All `13 / 13` Printable P1S Plates

| Plate File | `overall_pass` | Score (%) | Watertight | `<= 240 mm` | Shells | Float / Voids | `min_bed` (`mm²`) | `oh > 45°` (%) | `oh > 60°` (%) | Mass (`g`) |
| :--- | :---: | ---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| `trex_v5_00_coupon_varABC.stl` | **`True`** | `100.0` | `True` | `True` | `1/1` | `0 / 0` | `3,456.0` | `0.76%` | `0.45%` | `17.3` |
| `trex_v5_01_skull_upper.stl` | `False` | `83.3` | `True` | `True` | `1/1` | `0 / 0` | `1,465.1` | `13.51%` | `8.73%` | `48.2` |
| `trex_v5_02_jaw_lower.stl` | `False` | `83.3` | `True` | `True` | `1/1` | `0 / 0` | `216.6` | `20.81%` | `13.60%` | `18.7` |
| `trex_v5_03_neck_pack.stl` | `False` | `83.3` | `True` | `True` | `3/3` | `0 / 0` | `216.0` | `13.91%` | `11.42%` | `44.8` |
| `trex_v5_04_chassis_core.stl` | `False` | `83.3` | `True` | `True` | `1/1` | **`0 / 0`** | `1,728.5` | `14.37%` | `13.85%` | `203.6` |
| `trex_v5_05_torso_ribs_L_R.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `380.9` | `18.05%` | `10.09%` | `85.2` |
| `trex_v5_06_forearms_pair.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `73.3` | `14.68%` | `10.93%` | `3.5` |
| `trex_v5_07_thighs_pair.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `1,378.4` | `14.14%` | `14.09%` | `58.4` |
| `trex_v5_08_shins_linkages.stl` | `False` | `83.3` | `True` | `True` | `4/4` | `0 / 0` | `110.8` | `16.46%` | `16.29%` | `29.8` |
| `trex_v5_09_ankles_pair.stl` | **`True`** | `100.0` | `True` | `True` | `2/2` | `0 / 0` | `260.3` | `8.23%` | `6.32%` | `9.7` |
| `trex_v5_10_feet_pair.stl` | **`True`** | `100.0` | `True` | `True` | `2/2` | `0 / 0` | `2,997.4` | `1.34%` | `0.74%` | `37.1` |
| `trex_v5_11_tail_segments.stl` | **`True`** | `100.0` | `True` | `True` | `10/10` | `0 / 0` | `176.7` | `7.95%` | `6.72%` | `93.1` |
| `trex_v5_12_belly_tray.stl` | **`True`** | `100.0` | `True` | `True` | `1/1` | `0 / 0` | `6,339.3` | `0.67%` | `0.67%` | `37.3` |

- **Assembled showcase:** `81,580` tris, bbox `[645.9, 159.5, 230.6] mm`.
- **Total `dfm_engine` printed mass (PLA, 3 walls, 15% infill):** **`686.6 g`** (quick `metrics.json` estimate: `~594.2 g`).
- **Sump Verification:** `trex_v5_04_chassis_core.stl` now reports **`sealed_negative_voids = 0`** and **`components = 1/1`**, confirming the belly sump is cleanly open at the bottom.

---

## 5. Mandatory Post-Loop Report
- **What I Need / Wish I Had:**
  - Real test-print fit check on Bambu P1S of `trex_v5_00_coupon_varABC.stl`, `trex_v5_04_chassis_core.stl`, `trex_v5_07_thighs_pair.stl`, and `trex_v5_12_belly_tray.stl` with actual `DS3218MG`, `MG996R`, `MG90S`, `608ZZ`, `25T` CNC aluminum horn, and `2S 1500mAh LiPo` + `6V 8A UBEC` hardware to verify press-fit tolerances.
  - Note: `gp=0.20` / `0.70` transition margins are positive (`+1.78 / +1.64 mm` with RC mass) — adding TPU/rubber grip tape on the feet and tuning the `tanh` sway gain on real floors is recommended before untethered walking.
- **Anything Running Wrong or Out of Sync:**
  - Both `build_trex_v4_walker.py` (`v4.3`) and `build_trex_v4_4_walker.py` (`v4.4/v4.5`) were left untouched as baselines.
  - `designs/INDEX.md`, `BACKLOG.md`, `TRACKER.md`, and `critic_ralph/reviews/*` were intentionally NOT edited per task boundaries.
  - `product_studio/app/generators/product_studio.py` still points to the earlier baseline — syncing the Studio Hub / generator to `v5.0` is a follow-up for the Website/Hub lane.
