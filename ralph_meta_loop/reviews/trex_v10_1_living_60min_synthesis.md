# 60-Minute First-Principles Living T-Rex Ralph Campaign Synthesis — Walking & Running T-Rex `#006` (`v9.2 → v10.0 → v10.1 Living Apex Sculpted Edition`)

- **Agent Lane:** `ralph_meta_loop/` (Meta-Critic, Dual-Gait Motion-Continuity & Studio Sync — Final Wave 5)
- **Date:** `2026-12-30 UTC`
- **Target Release:** `outputs/trex_v10_1_living_sculpted/` (`15` support-free printable `.stl` plates + `15` pre-colored `.3mf` plates + `trex_v10_1_assembled.stl/.3mf`)
- **Complete Build Guide:** [`designs/006_trex_v10_1_complete_build_guide.md`](../../designs/006_trex_v10_1_complete_build_guide.md)
- **Independent Critic Review:** [`critic_ralph/reviews/006_trex_v10_1_living_sculpted_critic.md`](../../critic_ralph/reviews/006_trex_v10_1_living_sculpted_critic.md) (**`97.0 / 100`**, `REVISE` Coupon Ready)
- **Print Status:** **`UNTESTED`** *(zero physical prints logged in `idea-to-print/07_track/TRACKER.md` — **`SHIP` remains strictly blocked**)*

---

## 1. Quantitative Clean-Sheet Living Campaign Progression (`v9.2 → v10.0 → v10.1`)

| Metric | `v9.2` (`Pleo Apex`) | `v10.0` (`Living Apex`) | `v10.1` (`Living Apex Sculpted`) | Net Gain (`v9.2 → v10.1`) |
| :--- | :---: | :---: | :---: | :--- |
| **200-Rule Critic Score** | `97.0 / 100` | `95.5 / 100` | **`97.0 / 100`** | CAD ceiling regained (`+1.5 pt` vs `v10.0`; `6/6` geometry/DFM/kinematics/appeal sections @ `10.0/10`) |
| **Verdict & Print Status** | `REVISE` / `UNTESTED` | `REVISE` / `UNTESTED` | **`REVISE` (`Coupon Ready`) / `UNTESTED`** | Honest `UNTESTED` cap preserved across all `8/8` designs |
| **Printable Plates / Shells** | `15` / `53` | `15` / `53` | **`15` / `53`** | Assembled showcase `110,332` tris (`WT=True`, `WC=True`, `0` degenerate) |
| **`.3mf` Plate Parity** | `15/15` + `1/1` | *Pending* | **`15/15` + `1/1` EXACT** | All `16/16` `.3mf` files reload `WT=True`, `WC=True`, `0.0000 mm³` drift |
| **P1S Max Plate Dim (`≤240 mm`)** | `198.04 mm` | `198.04 mm` | **`198.04 mm`** | `≥57.96 mm` margin inside `256 mm` P1S bed |
| **Plates at `100.0%` DFM** | `14 / 15` | `14 / 15` | **`15 / 15` (`100.0%`!)** | **HISTORIC FIRST! ZERO support plates** — `03_neck_pack` promoted to `100.0%` DFM! |
| **Plate `01` Skull `>45°` OH** | `8.19%` | `7.41%` | **`6.86%`** | Best-ever skull OH (`-1.33%` vs `v9.2`) + full-roar posterior `pterygoideus` cheek closure |
| **Plate `03` Neck Pack `>45°` / `>60°` OH** | `15.98%` / `11.97%` | `19.15%` / `15.26%` | **`8.98%` / `6.54%`** | **`-7.00%` vs `v9.2` / `-10.17%` vs `v10.0`** — upright gothic-arch + teardrop bores (`min_bed = 213.9 mm²`) |
| **Plate `04` Chassis `>45°` OH** | `9.98%` | `9.98%` | **`9.98%`** | Preserved `100.0%` DFM support-free (`45°` gabled roofs) |
| **Plate `05` Torso Clamshells `>45°` OH** | `6.29%` *(ribs)* | `6.09%` *(boxy)* | **`4.02%` (`1.85%` OH60)** | **True arched dorsal spine + closed lower-flank skirt** (`-2.27%` vs `v9.2`) |
| **Plates `08`/`09`/`13`/`14` `>45°` OH** | `0.00%` | `0.00%` | **`0.00%` / `0.00%` / `0.00%` / `0.00%`** | All 4 drivetrain/leg plates stay `100%` support-free |
| **Total Mass / Print Time (`dfm_engine`)** | `772.60 g` · `45.31 h` | `794.37 g` · `46.59 h` | **`791.94 g` · `46.69 h` · `$15.83`** | `-2.43 g` lighter than `v10.0` · **`0.0000 g` `metrics.json` drift** |
| **Raycast Through-Bores (`SPEC v004`)** | `47 / 47` (`100.0%`) | `47 / 47` (`100.0%`) | **`47 / 47` (`100.0%` OPEN)** | Includes all `8` internal `Ø2.4 mm` Pleo tendon channels + `Ø3.6 mm` jaw Bowden bore |
| **Neg & 7-Phase Pos Collisions** | `0.000000 mm³` (Walk) | `0.000000 mm³` (W+R) | **`0.000000 mm³` (Walk + Run)** | `0.000000 mm` triple-parallelogram closure error across all `24/24` frames in BOTH gaits |
| **WALK 20-Phase Stability (Bare / RC)** | `20/20` (`+4.60` / `+6.25`) | `20/20` (`+4.93` / `+6.46`) | **`20/20` (`+5.18` / `+6.64 mm`)** | **Best-ever Walk stability!** Mean RC `+24.90 mm`, `-3.0000 mm/f` zero-skate, `0.0000 mm` stance air |
| **RUN 20-Phase Stability (Bare / RC)** | *N/A* | `18/20` (`min -0.58 mm`) | **`20/20` (`+3.73` / `+5.08 mm`)** | **`+5.66 mm` min RC turnaround!** Mean RC `+19.68 mm`, `32.60 mm` lift, `-4.02 mm/f` zero-skate, `2.63°` predator gaze lock |

---

## 2. Independent 24-Frame Dual-Gait Loop-Seam Continuity Proof (`v10.1`, `k = 0..23`, Wrapping `23 → 0`)

*Executed directly on `worker_ralph.cad.build_trex_v10_1_living_sculpted.build_v10_1_posed_parts({"gait_phase": k / 24.0, "gait_mode": gait})` across all `24` frames (`k = 0..23`) for BOTH `"walk"` AND `"run"` via `product_studio/.venv/bin/python`.*

### A. `WALK` Mode (`1.5 Hz`, `duty = 0.65`, `-4°` Torso Pitch)
- **Triple-Parallelogram Linkage Closure Error (`24 / 24` frames):** **`0.000000 mm`**
- **Stance Sweep Velocity (`f = 00..15`, Left foot, `16` frames):** **`[-3.0000, -3.0000] mm/f`** (`max stance air = 0.0000 mm`)
- **Loop-Seam (`23 → 0`) Pop-Free Verdict:** **`20 / 20` kinematic channels PASS (`pop_free = True`)**

| Channel | Unit | Peak-to-Peak (`p2p`) | Max `\|Δ\|` (`trans`) | Seam `23 → 0` `Δ` | Max `\|Δ²\|` | Seam `23 → 0` `Δ²` | Pop-Free |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`foot_l_x`** | `mm` | `46.770` | `10.870` (`19→20`) | `+0.510` | `3.960` | `-3.510` | **`PASS`** |
| **`foot_l_air_Z`** | `mm` | `26.390` | `9.140` (`17→18`) | `-5.300` | `6.220` | `+5.300` | **`PASS`** |
| **`foot_r_x`** | `mm` | `46.770` | `10.870` (`07→08`) | `-3.000` | `3.960` | `+0.000` | **`PASS`** |
| **`foot_r_air_Z`** | `mm` | `26.390` | `9.140` (`05→06`) | `+0.000` | `6.220` | `+0.000` | **`PASS`** |
| **`foot_l_centroid_X`** | `mm` | `46.781` | `10.889` (`19→20`) | `+0.488` | `3.974` | `-3.505` | **`PASS`** |
| **`foot_l_centroid_Z`** | `mm` | `26.388` | `9.132` (`17→18`) | `-5.291` | `6.221` | `+5.291` | **`PASS`** |
| **`foot_r_centroid_X`** | `mm` | `46.781` | `10.889` (`07→08`) | `-2.978` | `3.974` | `-0.002` | **`PASS`** |
| **`foot_r_centroid_Z`** | `mm` | `26.388` | `9.132` (`05→06`) | `+0.003` | `6.221` | `-0.001` | **`PASS`** |
| **`skull_world_Z`** | `mm` | `3.297` | `0.836` (`00→01`) | `-0.612` | `0.441` | `-0.224` | **`PASS`** |
| **`skull_world_pitch`** | `deg` | `0.536` | `0.140` (`02→03`) | `+0.017` | `0.082` | `+0.058` | **`PASS`** |
| **`skull_world_roll`** | `deg` | `5.155` | `0.757` (`13→14`) | `-0.612` | `0.182` | `-0.104` | **`PASS`** |
| **`skull_world_yaw`** | `deg` | `6.003` | `0.728` (`13→14`) | `+0.581` | `0.324` | `+0.085` | **`PASS`** |
| **`body_roll`** | `deg` | `15.978` | `2.082` (`13→14`) | `-1.721` | `0.544` | `-0.248` | **`PASS`** |
| **`body_pitch`** | `deg` | `3.580` | `0.920` (`19→20`) | `+0.586` | `0.480` | `+0.283` | **`PASS`** |
| **`arm_l_pitch`** | `deg` | `14.000` | `1.810` (`05→06`) | `+0.240` | `0.480` | `-0.480` | **`PASS`** |
| **`arm_r_pitch`** | `deg` | `14.000` | `1.810` (`05→06`) | `-0.240` | `0.480` | `+0.480` | **`PASS`** |
| **`toe_l_curl`** | `deg` | `24.200` | `13.900` (`17→18`) | `+0.000` | `10.000` | `+0.000` | **`PASS`** |
| **`toe_r_curl`** | `deg` | `24.200` | `13.900` (`05→06`) | `+0.000` | `10.000` | `+0.000` | **`PASS`** |
| **`tail_10_lateral_Y`** | `mm` | `208.950` | `27.718` (`00→01`) | `+26.265` | `7.482` | `+1.452` | **`PASS`** |
| **`tail_10_vertical_Z`** | `mm` | `66.304` | `17.218` (`12→13`) | `+16.455` | `8.980` | `+0.757` | **`PASS`** |

### B. `RUN` Mode (`2.4 Hz`, `duty = 0.54`, `-10°` Forward Predator Lunge)
- **Triple-Parallelogram Linkage Closure Error (`24 / 24` frames):** **`0.000000 mm`**
- **Stance Sweep Velocity (`f = 00..12` flat stance / `f = 00..13` incl. `0.05 mm` toe-off threshold):** **`[-4.0200, -4.0100] mm/f`** (`[-4.0200, -3.8500] mm/f` across `f = 00..13`; `0.0100 mm` flat stance air, `0.0500 mm` at liftoff transition)
- **Swing Lift / Predator Gaze Lock:** **`32.600 mm`** foot lift, **`2.631°`** tight predator yaw gaze lock, **`0.391°`** skull pitch p2p, **`22.000°`** (`±11°`) forearm counter-sway, **`254.088 mm`** tail lateral counterbalance whip
- **Loop-Seam (`23 → 0`) Pop-Free Verdict:** **`20 / 20` kinematic channels PASS (`pop_free = True`)**

| Channel | Unit | Peak-to-Peak (`p2p`) | Max `\|Δ\|` (`trans`) | Seam `23 → 0` `Δ` | Max `\|Δ²\|` | Seam `23 → 0` `Δ²` | Pop-Free |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`foot_l_x`** | `mm` | `52.000` | `9.350` (`18→19`) | `+0.250` | `4.260` | `-4.260` | **`PASS`** |
| **`foot_l_air_Z`** | `mm` | `32.600` | `8.440` (`21→22`) | `-5.260` | `5.440` | `+5.250` | **`PASS`** |
| **`foot_r_x`** | `mm` | `52.000` | `9.350` (`06→07`) | `-4.010` | `4.260` | `+0.160` | **`PASS`** |
| **`foot_r_air_Z`** | `mm` | `32.600` | `8.440` (`09→10`) | `+0.000` | `5.440` | `+0.050` | **`PASS`** |
| **`foot_l_centroid_X`** | `mm` | `52.033` | `9.373` (`18→19`) | `+0.204` | `4.263` | `-4.263` | **`PASS`** |
| **`foot_l_centroid_Z`** | `mm` | `32.585` | `8.434` (`21→22`) | `-5.233` | `5.424` | `+5.229` | **`PASS`** |
| **`foot_r_centroid_X`** | `mm` | `52.033` | `9.373` (`06→07`) | `-3.957` | `4.263` | `+0.154` | **`PASS`** |
| **`foot_r_centroid_Z`** | `mm` | `32.585` | `8.434` (`09→10`) | `+0.009` | `5.424` | `+0.047` | **`PASS`** |
| **`skull_world_Z`** | `mm` | `3.615` | `0.943` (`06→07`) | `-0.742` | `0.503` | `-0.195` | **`PASS`** |
| **`skull_world_pitch`** | `deg` | `0.391` | `0.108` (`07→08`) | `+0.022` | `0.073` | `+0.034` | **`PASS`** |
| **`skull_world_roll`** | `deg` | `4.752` | `0.692` (`13→14`) | `-0.558` | `0.198` | `-0.095` | **`PASS`** |
| **`skull_world_yaw`** | `deg` | `2.631` | `0.408` (`02→03`) | `+0.083` | `0.257` | `+0.169` | **`PASS`** |
| **`body_roll`** | `deg` | `20.382` | `2.652` (`00→01`) | `-2.501` | `0.695` | `-0.152` | **`PASS`** |
| **`body_pitch`** | `deg` | `3.978` | `1.023` (`19→20`) | `+0.652` | `0.533` | `+0.315` | **`PASS`** |
| **`arm_l_pitch`** | `deg` | `22.000` | `2.850` (`05→06`) | `+0.370` | `0.740` | `-0.740` | **`PASS`** |
| **`arm_r_pitch`** | `deg` | `22.000` | `2.850` (`05→06`) | `-0.370` | `0.740` | `+0.740` | **`PASS`** |
| **`toe_l_curl`** | `deg` | `26.050` | `8.250` (`15→16`) | `+0.000` | `7.850` | `+0.000` | **`PASS`** |
| **`toe_r_curl`** | `deg` | `26.050` | `8.250` (`03→04`) | `+4.790` | `7.850` | `-1.900` | **`PASS`** |
| **`tail_10_lateral_Y`** | `mm` | `254.088` | `35.027` (`00→01`) | `+32.989` | `9.266` | `+2.038` | **`PASS`** |
| **`tail_10_vertical_Z`** | `mm` | `61.408` | `16.133` (`00→01`) | `+15.326` | `8.715` | `+0.807` | **`PASS`** |

---

## 3. Independent `.3mf` Watertight & Triangle-Parity Audit (`15 / 15` Plates + Assembled)

*Reloaded via `trimesh.load(..., force="mesh")` from `outputs/trex_v10_1_living_sculpted/3mf_plates/` and cross-checked against `outputs/trex_v10_1_living_sculpted/*.stl`.*

| Plate File (`.3mf`) | `WT` | `WC` | `.3mf` Tris | `.stl` Tris | Parity | `\|ΔV\|` (`mm³`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v10_1_00_coupon_varABC.3mf` | ✅ | ✅ | `692` | `692` | **EXACT** | `0.0000` |
| `trex_v10_1_01_skull_upper.3mf` | ✅ | ✅ | `42,398` | `42,398` | **EXACT** | `0.0000` |
| `trex_v10_1_02_jaw_lower.3mf` | ✅ | ✅ | `19,172` | `19,172` | **EXACT** | `0.0000` |
| `trex_v10_1_03_neck_pack.3mf` | ✅ | ✅ | `6,450` | `6,450` | **EXACT** | `0.0000` |
| `trex_v10_1_04_chassis_core.3mf` | ✅ | ✅ | `3,112` | `3,112` | **EXACT** | `0.0000` |
| `trex_v10_1_05_torso_clamshells_L_R.3mf` | ✅ | ✅ | `4,026` | `4,026` | **EXACT** | `0.0000` |
| `trex_v10_1_06_forearms_pair.3mf` | ✅ | ✅ | `1,590` | `1,590` | **EXACT** | `0.0000` |
| `trex_v10_1_07_thighs_pair.3mf` | ✅ | ✅ | `1,960` | `1,960` | **EXACT** | `0.0000` |
| `trex_v10_1_08_tibia_metatarsus_pair.3mf` | ✅ | ✅ | `1,820` | `1,820` | **EXACT** | `0.0000` |
| `trex_v10_1_09_c07arex_linkages_plate.3mf` | ✅ | ✅ | `7,036` | `7,036` | **EXACT** | `0.0000` |
| `trex_v10_1_10_feet_pair.3mf` | ✅ | ✅ | `5,872` | `5,872` | **EXACT** | `0.0000` |
| `trex_v10_1_11_tail_segments.3mf` | ✅ | ✅ | `7,552` | `7,552` | **EXACT** | `0.0000` |
| `trex_v10_1_12_belly_tray.3mf` | ✅ | ✅ | `460` | `460` | **EXACT** | `0.0000` |
| `trex_v10_1_13_hip_gears.3mf` | ✅ | ✅ | `6,304` | `6,304` | **EXACT** | `0.0000` |
| `trex_v10_1_14_pelvic_haunch_shrouds.3mf` | ✅ | ✅ | `3,738` | `3,738` | **EXACT** | `0.0000` |
| **`trex_v10_1_assembled.3mf`** | ✅ | ✅ | `110,332` | `110,332` | **EXACT** | `0.0000` |

**Result:** **`15 / 15` printable `.3mf` plates + `1 / 1` assembled `.3mf`** reload watertight, winding-consistent, with exact triangle parity and `0.0000 mm³` volume drift.

---

## 4. Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical print & caliper verification of the `7.1 h` `v10.1` starter bench pack (`00_coupon_varABC`, `13_hip_gears`, `14_pelvic_haunch_shrouds`, `09_c07arex_linkages_plate`, `08_tibia_metatarsus_pair`) plus a real P1S print of the newly support-free `03_neck_pack` (`8.98%` OH45) and arched `05_torso_clamshells_L_R` (`4.02%` OH45) logged in [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md) to unlock `SHIP`.
- **Anything Running Wrong or Out of Sync:** All **`8 / 8` designs** remain honestly **`UNTESTED`** physically until real Bambu Lab P1S prints are recorded in `TRACKER.md`.
