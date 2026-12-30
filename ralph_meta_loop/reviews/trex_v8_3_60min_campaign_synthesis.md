# 60-Minute Ralph Campaign Synthesis — Walking T-Rex `#006` (`v8.0 → v8.3 Museum Fluid`)

- **Agent Lane:** `ralph_meta_loop/` (Meta-Critic & Motion-Continuity Auditor — Wave 8)
- **Date:** `2026-12-30 UTC`
- **Target Release:** `outputs/trex_v8_3_museum_fluid/` (`15` printable STLs + `15` pre-colored `.3mf` plates + `trex_v8_3_assembled.stl/.3mf`)
- **Independent Critic Peak Score:** **`97.0 / 100`** (`critic_ralph/reviews/006_trex_v8_3_museum_fluid_critic.md`)
- **Print Status:** **`UNTESTED`** *(zero physical prints logged in `idea-to-print/07_track/TRACKER.md` — **`SHIP` remains strictly blocked**)*

---

## 1. Quantitative Campaign Progression (`v8.0 → v8.1 → v8.2 → v8.3`)

| Metric | `v8.0` (`@c07arex` Leg) | `v8.1` (Proportions + Fluid) | `v8.2` (Sculpted + 2-DOF) | `v8.3` (`Museum Fluid`) | Net Campaign Gain (`v8.0 → v8.3`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **200-Rule Critic Score** | `93.5 / 100` | `95.0 / 100` | `96.0 / 100` | **`97.0 / 100`** | **`+3.5 pts`** |
| **Printable Plates / Shells** | `15` / `50` | `15` / `53` | `15` / `53` | **`15` / `53`** | `+3` shells (neck, tail, M3 spacers) |
| **Watertight / Winding / Voids / Float** | `15/15` · `0/0` | `15/15` · `0/0` | `15/15` · `0/0` | **`15/15` · `0/0`** | Zero regressions (`15/15` `.3mf` parity) |
| **P1S Max Plate Dim (`≤240 mm`)** | `227.86 mm` | `196.60 mm` | `198.04 mm` | **`198.04 mm`** | **`-29.82 mm`** (`≥57.96 mm` margin) |
| **Plates at `100.0%` DFM** | `9 / 15` | `9 / 15` | `11 / 15` | **`13 / 15`** | **`+4` plates promoted!** |
| **Plate `01` Skull `>45°` OH** | `13.13%` | `13.17%` | `12.87%` | **`8.19%`** *(snout-up)* | **`-4.94%`** → `100.0%` DFM |
| **Plate `02` Jaw `>45°` OH** | `20.81%` | `20.93%` | `9.14%` | **`9.14%`** | **`-11.67%`** → `100.0%` DFM |
| **Plate `05` Torso Ribs `>45°` OH** | `14.91%` | `14.91%` | `15.64%` | **`6.71%`** *(`52°` teardrop)* | **`-8.20%`** → `100.0%` DFM |
| **Plate `07` Thighs `>45°` OH** | `22.06%` | `22.21%` | `3.08%` | **`3.08%`** | **`-18.98%`** → `100.0%` DFM |
| **Total Mass / Print Time (`dfm_engine`)** | `717.05 g` · `41.92 h` | `732.94 g` · `42.79 h` | `740.03 g` · `43.19 h` | **`742.05 g` · `43.61 h`** | `0.0000 g` `metrics.json` drift |
| **Raycast Through-Bores (`SPEC v004`)** | `33 / 33` (`100%`) | `39 / 39` (`100%`) | `39 / 39` (`100%`) | **`39 / 39` (`100%`)** | `+6` bores (grounded crank + spacers) |
| **Neg & 7-Phase Pos Collisions** | `0.0000 mm³` | `0.0000 mm³` | `0.0000 mm³` | **`0.000000 mm³`** | `0.000000 mm` closure error (`24/24f`) |
| **Leg Ratio (`TH : SH : MT`)** | `1.305:1.260:0.858` | `1.130:1.260:0.701` | `1.130:1.260:0.701` | **`1.130:1.260:0.701`** | Exact *T. rex* proportions (`<0.2%`) |
| **20-Phase Stability (`+320.4 g` RC)** | `20/20` (`+1.50 mm`) | `20/20` (`+8.01 mm`) | `20/20` (`+6.62 mm`) | **`20/20` (`+6.37 mm`)** | **`4.25×` wider min margin** |
| **Stance Velocity `dX` (`f=00..15`)** | Non-linear | `-10.33` to `+0.53` *(slip)* | `-3.0000 mm/f` | **`-3.0000 mm/f`** | **Zero-skate 2-DOF ground lock** |
| **Body Roll Max Step (`24f`)** | `11.02°/f` | `2.08°/f` | `2.08°/f` | **`2.08°/f`** | **`5.3×` smoother weight transfer** |
| **Skull Gaze (Pitch / Roll / Z-Bob)** | `10.24° / 23.16° / 24.47 mm` | `0.66° / 5.74° / 10.87 mm` | `0.52° / 5.49° / 3.20 mm` | **`0.52° / 5.49° / 3.20 mm`** | **`19.7×` pitch, `4.2×` roll, `7.6×` Z-bob** |
| **Forearm Sway / Late-Stance Toe-Off** | `0°` / `0°` | `0°` / `0°` | `0°` / `0°` | **`±7.0°` / `+7.40°`** | Full-body organic counter-motion |

---

## 2. Independent 24-Frame Motion-Continuity & Loop-Seam Proof (`k = 0..23`, Wrapping `23 → 0`)

*Executed directly on `worker_ralph.cad.build_trex_v8_3_museum_fluid.build_v8_3_posed_parts({"gait_phase": k / 24.0})` across all `24` frames (`k = 0..23`) via `product_studio/.venv/bin/python`.*

- **Triple-Parallelogram Linkage Closure Error (`24 / 24` frames):** **`0.000000 mm`**
- **Loop-Seam (`23 → 0`) Pop-Free Verdict:** **`21 / 21` kinematic channels PASS (`pop_free = True`)** — every cyclic `23 → 0` transition delta lies strictly at or below the interior non-seam maximum delta!

| Channel | Unit | Peak-to-Peak (`p2p`) | Max `\|Δ\|` (`trans`) | Seam `23 → 0` `Δ` | Max `\|Δ²\|` | Seam `23 → 0` `Δ²` | Pop-Free |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`foot_l_centroid_X`** | `mm` | `46.780` | `10.888` (`19→20`) | `+0.489` | `3.974` | `-3.506` | **`PASS`** |
| **`foot_l_centroid_Z`** | `mm` | `26.418` | `9.139` (`17→18`) | `-5.305` | `6.222` | `+5.295` | **`PASS`** |
| **`foot_r_centroid_X`** | `mm` | `46.780` | `10.888` (`07→08`) | `-2.979` | `3.974` | `-0.002` | **`PASS`** |
| **`foot_r_centroid_Z`** | `mm` | `26.418` | `9.139` (`05→06`) | `-0.012` | `6.222` | `+0.003` | **`PASS`** |
| **`skull_world_Z`** | `mm` | `3.203` | `0.812` (`01→02`) | `-0.580` | `0.428` | `-0.227` | **`PASS`** |
| **`skull_world_pitch`** | `deg` | `0.520` | `0.139` (`02→03`) | `-0.007` | `0.079` | `+0.061` | **`PASS`** |
| **`skull_world_roll`** | `deg` | `5.489` | `0.817` (`13→14`) | `-0.628` | `0.198` | `-0.128` | **`PASS`** |
| **`body_roll`** | `deg` | `15.978` | `2.082` (`13→14`) | `-1.721` | `0.544` | `-0.247` | **`PASS`** |
| **`body_pitch`** | `deg` | `3.580` | `0.920` (`19→20`) | `+0.586` | `0.480` | `+0.283` | **`PASS`** |
| **`arm_l_pitch`** | `deg` | `14.000` | `1.810` (`05→06`) | `+0.240` | `0.480` | `-0.480` | **`PASS`** |
| **`arm_r_pitch`** | `deg` | `14.000` | `1.810` (`05→06`) | `-0.240` | `0.480` | `+0.480` | **`PASS`** |
| **`toe_l_curl`** | `deg` | `24.200` | `13.900` (`17→18`) | `+0.000` | `10.000` | `+0.000` | **`PASS`** |
| **`toe_r_curl`** | `deg` | `24.200` | `13.900` (`05→06`) | `+0.000` | `10.000` | `+0.000` | **`PASS`** |
| **`neck_collar_roll`** | `deg` | `2.996` | `0.390` (`13→14`) | `+0.323` | `0.102` | `+0.046` | **`PASS`** |
| **`neck_0_pitch` / `neck_1_pitch`** | `deg` | `7.441` | `1.880` (`05→06`) | `-1.875` | `0.998` | `+0.034` | **`PASS`** |
| **`neck_2_pitch` / `neck_3_pitch`** | `deg` | `6.130` | `1.617` (`05→06`) | `+1.611` | `0.822` | `-0.162` | **`PASS`** |
| **`neck_collar_yaw`** | `deg` | `1.200` | `0.155` (`11→12`) | `+0.155` | `0.041` | `+0.000` | **`PASS`** |
| **`tail_10_lateral_Y`** | `mm` | `208.334` | `27.618` (`00→01`) | `+26.182` | `7.466` | `+1.437` | **`PASS`** |
| **`tail_10_vertical_Z`** | `mm` | `66.023` | `17.144` (`00→01`) | `+16.388` | `8.951` | `+0.755` | **`PASS`** |

- **Symmetry & Seam Notes:**
  - Left & Right feet are exact `180°` phase mirrors (`p2p = 46.780 mm` X, `26.418 mm` Z). At `f=23 → f=00`, Left foot finishes its swing descent (`L_air: 5.30 → 0.00 mm`, `dX = +0.489 mm`) while Right foot sweeps cleanly through grounded mid-stance (`R_air: 0.00 → 0.00 mm`, `dX = -2.979 mm`).
  - `tail_10` traveling wave shows smooth sinusoidal velocity across the seam (`+26.182 mm/f` Y vs `+27.618 mm/f` peak; seam acceleration `+1.437 mm/f²` vs `7.466 mm/f²` max).

---

## 3. Independent `.3mf` Watertight & Triangle-Parity Audit (`15 / 15` Plates + Assembled)

*Reloaded via `trimesh.load(..., force="mesh")` from `outputs/trex_v8_3_museum_fluid/3mf_plates/` and cross-checked against `outputs/trex_v8_3_museum_fluid/*.stl`.*

| Plate File (`.3mf`) | `WT` | `WC` | `.3mf` Tris | `.stl` Tris | Parity | `\|ΔV\|` (`mm³`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v8_3_00_coupon_varABC.3mf` | ✅ | ✅ | `692` | `692` | **EXACT** | `0.0000` |
| `trex_v8_3_01_skull_upper.3mf` | ✅ | ✅ | `41,276` | `41,276` | **EXACT** | `0.0000` |
| `trex_v8_3_02_jaw_lower.3mf` | ✅ | ✅ | `18,604` | `18,604` | **EXACT** | `0.0000` |
| `trex_v8_3_03_neck_pack.3mf` | ✅ | ✅ | `5,640` | `5,640` | **EXACT** | `0.0000` |
| `trex_v8_3_04_chassis_core.3mf` | ✅ | ✅ | `3,712` | `3,712` | **EXACT** | `0.0000` |
| `trex_v8_3_05_torso_ribs_L_R.3mf` | ✅ | ✅ | `10,066` | `10,066` | **EXACT** | `0.0000` |
| `trex_v8_3_06_forearms_pair.3mf` | ✅ | ✅ | `1,590` | `1,590` | **EXACT** | `0.0000` |
| `trex_v8_3_07_thighs_pair.3mf` | ✅ | ✅ | `1,836` | `1,836` | **EXACT** | `0.0000` |
| `trex_v8_3_08_tibia_metatarsus_pair.3mf` | ✅ | ✅ | `1,036` | `1,036` | **EXACT** | `0.0000` |
| `trex_v8_3_09_c07arex_linkages_plate.3mf` | ✅ | ✅ | `5,000` | `5,000` | **EXACT** | `0.0000` |
| `trex_v8_3_10_feet_pair.3mf` | ✅ | ✅ | `5,406` | `5,406` | **EXACT** | `0.0000` |
| `trex_v8_3_11_tail_segments.3mf` | ✅ | ✅ | `4,764` | `4,764` | **EXACT** | `0.0000` |
| `trex_v8_3_12_belly_tray.3mf` | ✅ | ✅ | `460` | `460` | **EXACT** | `0.0000` |
| `trex_v8_3_13_hip_gears.3mf` | ✅ | ✅ | `5,152` | `5,152` | **EXACT** | `0.0000` |
| `trex_v8_3_14_gearbox_cheeks.3mf` | ✅ | ✅ | `1,346` | `1,346` | **EXACT** | `0.0000` |
| **`trex_v8_3_assembled.3mf`** | ✅ | ✅ | `104,802` | `104,802` | **EXACT** | `0.0000` |

**Result:** **`15 / 15` printable `.3mf` plates + `1 / 1` assembled `.3mf`** reload watertight, winding-consistent, with exact triangle parity and `0.0000 mm³` volume drift.

---

## 4. Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical print & caliper verification of the `4.0 h` starter bench pack (`00_coupon_varABC`, `08_tibia_metatarsus_pair`, `09_c07arex_linkages_plate`, `13_hip_gears`) logged in [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md) to unlock `SHIP`.
- **Anything Running Wrong or Out of Sync:** All **`8 / 8` designs** remain honestly **`UNTESTED`** physically until real Bambu Lab P1S prints are recorded in `TRACKER.md`.
