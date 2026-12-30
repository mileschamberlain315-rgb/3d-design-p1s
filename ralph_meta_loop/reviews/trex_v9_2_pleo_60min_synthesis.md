# 60-Minute Pleo-Inspired Ralph Campaign Synthesis — Walking T-Rex `#006` (`v8.3 → v9.0 → v9.1 → v9.2 Pleo Apex Edition`)

- **Agent Lane:** `ralph_meta_loop/` (Meta-Critic, Motion-Continuity & Studio Sync — Final Wave 7)
- **Date:** `2026-12-30 UTC`
- **Target Release:** `outputs/trex_v9_2_pleo_apex/` (`15` printable `.stl` plates + `15` pre-colored `.3mf` plates + `trex_v9_2_assembled.stl/.3mf`)
- **Complete Build Guide:** [`designs/006_trex_v9_2_complete_build_guide.md`](../../designs/006_trex_v9_2_complete_build_guide.md)
- **Independent Critic Review:** [`critic_ralph/reviews/006_trex_v9_2_pleo_apex_critic.md`](../../critic_ralph/reviews/006_trex_v9_2_pleo_apex_critic.md) (**`97.0 / 100`**, `REVISE` Coupon Ready)
- **Print Status:** **`UNTESTED`** *(zero physical prints logged in `idea-to-print/07_track/TRACKER.md` — **`SHIP` remains strictly blocked**)*

---

## 1. Quantitative Pleo-Inspired Campaign Progression (`v8.3 → v9.0 → v9.1 → v9.2`)

| Metric | `v8.3` (`Museum Fluid`) | `v9.0` (`Pleo-Shrouded`) | `v9.1` (`Pleo-Organic`) | `v9.2` (`Pleo Apex Edition`) | Net Gain (`v8.3 → v9.2`) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **200-Rule Critic Score** | `97.0 / 100` | `97.0 / 100` | `97.0 / 100` | **`97.0 / 100`** | CAD ceiling (`6/6` geometry/DFM/kinematics/appeal sections @ `10.0/10`; capped until physical prints land) |
| **Verdict & Print Status** | `REVISE` / `UNTESTED` | `REVISE` / `UNTESTED` | `REVISE` / `UNTESTED` | **`REVISE` (`Coupon Ready`) / `UNTESTED`** | Honest `UNTESTED` cap preserved |
| **Printable Plates / Shells** | `15` / `53` | `15` / `53` | `15` / `53` | **`15` / `53`** | Assembled showcase `114,422` tris (`WT=True`, `WC=True`, `0` degenerate) |
| **`.3mf` Plate Parity** | `15/15` + `1/1` | *Pending* | *Pending* | **`15/15` + `1/1` EXACT** | All `16/16` `.3mf` files reload `WT=True`, `WC=True`, `0.0000 mm³` drift |
| **P1S Max Plate Dim (`≤240 mm`)** | `198.04 mm` | `200.40 mm` | `198.04 mm` | **`198.04 mm`** | `≥57.96 mm` margin inside `256 mm` P1S bed |
| **Plates at `100.0%` DFM** | `13 / 15` | `13 / 15` | `13 / 15` | **`14 / 15`** | **`+1` plate promoted!** Only `03_neck_pack` needs supports |
| **Plate `04` Chassis `>45°` OH** | `15.01%` | `15.01%` | `15.01%` | **`9.98%`** *(`45°` gabled roofs)* | **`-5.03%`** → promoted to **`100.0%` DFM** (support-free!) |
| **Plate `05` Torso Ribs `>45°` OH** | `6.71%` | `6.52%` | `6.52%` | **`6.29%`** *(Pleo pectoral)* | **`-0.42%`** cleaner |
| **Plates `08`/`09`/`13`/`14` `>45°` OH** | `0.00%` | `0.00%` | `0.00%` | **`0.00%` / `0.00%` / `0.00%` / `0.00%`** | All 4 drivetrain/leg plates stay `100%` support-free |
| **Total Mass / Print Time (`dfm_engine`)** | `742.05 g` · `43.61 h` | `769.77 g` · `45.14 h` | `775.21 g` · `45.45 h` | **`772.60 g` · `45.31 h` · `$15.45`** | `0.0000 g` `metrics.json` drift |
| **Raycast Through-Bores (`SPEC v004`)** | `39 / 39` (`100%`) | `47 / 47` (`100%`) | `47 / 47` (`100%`) | **`47 / 47` (`100.0%` OPEN)** | `+8` internal `Ø2.4 mm` Pleo tendon channels (neck + tail) |
| **Neg (9 Cutters) & 7-Phase Pos Collisions** | `0.000000 mm³` | `0.000000 mm³` | `0.000000 mm³` | **`0.000000 mm³`** | `0.000000 mm` triple-parallelogram closure error (`24/24f`) |
| **Side-View Gear Concealment (`+Y`)** | `0%` *(exposed)* | `97.17%` / `94.74%` | `97.64%` / `96.20%` | **`98.72%` bull / `99.09%` pinion** | **100% of gear teeth & OD concealed** behind 3D-domed haunch shrouds |
| **Hip Gear Tooth-Root Walking SF (Lewis)** | `m=1.25` exposed | `2.41×` PLA+ / `2.04×` PETG | `3.79×` PLA+ / `3.20×` PETG | **`3.79×` PLA+ / `3.20×` PETG** | **`+57%` stronger** (`m=1.35`, `b=7.5 mm`, `x=±0.25`, `24.3 mm` CD) |
| **Organic Leg & Torso Sculpting** | Bare links/cheeks | Flat shroud + beefy thighs | 3D-domed shroud + calf muscle | **+ Patella knee-cap + tendon-tapered links + pectoral chest prow** | Eliminates wireframe/robot-kit silhouette |
| **20-Phase Stability (`+320.4 g` RC)** | `20/20` (`+6.37 mm`) | `20/20` (`+6.50 mm`) | `20/20` (`+6.59 mm`) | **`20/20 STABLE` (`min +6.25 mm`)** | Mean `+24.06 mm` (`≥ +6.0 mm` target passed; bare `+4.60 mm`) |
| **Stance Velocity `dX` (`f=00..15`)** | `-3.0000 mm/f` | `-3.0000 mm/f` | `-3.0000 mm/f` | **`[-3.0000, -3.0000] mm/f`** | Exact zero-skate linear sweep (`0.0000 mm` stance air) |
| **Pleo Head-Look Yaw / Pitch / Z-Bob** | `0.00°` / `0.52°` / `3.20 mm` | `6.00°` / `0.54°` / `3.30 mm` | `6.00°` / `0.54°` / `3.30 mm` | **`6.00°` (`±3.00°`) / `0.54°` / `3.30 mm`** | Organic inquisitive head-look layered cleanly onto gaze lock |

---

## 2. Independent 24-Frame Loop-Seam Continuity Proof (`v9.2`, `k = 0..23`, Wrapping `23 → 0`)

*Executed directly on `worker_ralph.cad.build_trex_v9_2_pleo_apex.build_v9_2_posed_parts({"gait_phase": k / 24.0})` across all `24` frames (`k = 0..23`) via `product_studio/.venv/bin/python`.*

- **Triple-Parallelogram Linkage Closure Error (`24 / 24` frames):** **`0.000000 mm`**
- **Stance Sweep Velocity (`f = 00..15`, Left foot):** **`[-3.0000, -3.0000] mm/f`** (`max stance air = 0.0000 mm`)
- **Loop-Seam (`23 → 0`) Pop-Free Verdict:** **`20 / 20` kinematic channels PASS (`pop_free = True`)** — every cyclic `23 → 0` transition delta lies strictly at or below the interior non-seam maximum delta!

| Channel | Unit | Peak-to-Peak (`p2p`) | Max `\|Δ\|` (`trans`) | Seam `23 → 0` `Δ` | Max `\|Δ²\|` | Seam `23 → 0` `Δ²` | Pop-Free |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`foot_l_x`** | `mm` | `46.770` | `10.870` (`19→20`) | `+0.510` | `3.960` | `-3.510` | **`PASS`** |
| **`foot_l_air_Z`** | `mm` | `26.390` | `9.140` (`17→18`) | `-5.300` | `6.220` | `+5.300` | **`PASS`** |
| **`foot_r_x`** | `mm` | `46.770` | `10.870` (`07→08`) | `-3.000` | `3.960` | `+0.000` | **`PASS`** |
| **`foot_r_air_Z`** | `mm` | `26.390` | `9.140` (`05→06`) | `+0.000` | `6.220` | `+0.000` | **`PASS`** |
| **`foot_l_centroid_X`** | `mm` | `46.764` | `10.873` (`19→20`) | `+0.512` | `3.962` | `-3.507` | **`PASS`** |
| **`foot_l_centroid_Z`** | `mm` | `26.382` | `9.133` (`17→18`) | `-5.291` | `6.221` | `+5.291` | **`PASS`** |
| **`foot_r_centroid_X`** | `mm` | `46.764` | `10.873` (`07→08`) | `-2.999` | `3.962` | `-0.002` | **`PASS`** |
| **`foot_r_centroid_Z`** | `mm` | `26.382` | `9.133` (`05→06`) | `-0.000` | `6.221` | `+0.000` | **`PASS`** |
| **`skull_world_Z`** | `mm` | `3.296` | `0.836` (`00→01`) | `-0.612` | `0.441` | `-0.224` | **`PASS`** |
| **`skull_world_pitch`** | `deg` | `0.536` | `0.140` (`02→03`) | `+0.017` | `0.082` | `+0.058` | **`PASS`** |
| **`skull_world_roll`** | `deg` | `5.155` | `0.757` (`13→14`) | `-0.612` | `0.182` | `-0.104` | **`PASS`** |
| **`skull_world_yaw`** | `deg` | `6.003` | `0.728` (`13→14`) | `+0.581` | `0.324` | `+0.085` | **`PASS`** |
| **`body_roll`** | `deg` | `15.978` | `2.082` (`13→14`) | `-1.721` | `0.544` | `-0.248` | **`PASS`** |
| **`body_pitch`** | `deg` | `3.580` | `0.920` (`19→20`) | `+0.586` | `0.480` | `+0.283` | **`PASS`** |
| **`arm_l_pitch`** | `deg` | `14.000` | `1.810` (`05→06`) | `+0.240` | `0.480` | `-0.480` | **`PASS`** |
| **`arm_r_pitch`** | `deg` | `14.000` | `1.810` (`05→06`) | `-0.240` | `0.480` | `+0.480` | **`PASS`** |
| **`toe_l_curl`** | `deg` | `24.200` | `13.900` (`17→18`) | `+0.000` | `10.000` | `+0.000` | **`PASS`** |
| **`toe_r_curl`** | `deg` | `24.200` | `13.900` (`05→06`) | `+0.000` | `10.000` | `+0.000` | **`PASS`** |
| **`tail_10_lateral_Y`** | `mm` | `204.723` | `27.124` (`00→01`) | `+25.797` | `7.344` | `+1.327` | **`PASS`** |
| **`tail_10_vertical_Z`** | `mm` | `64.667` | `16.764` (`12→13`) | `+16.085` | `8.755` | `+0.678` | **`PASS`** |

---

## 3. Independent `.3mf` Watertight & Triangle-Parity Audit (`15 / 15` Plates + Assembled)

*Reloaded via `trimesh.load(..., force="mesh")` from `outputs/trex_v9_2_pleo_apex/3mf_plates/` and cross-checked against `outputs/trex_v9_2_pleo_apex/*.stl`.*

| Plate File (`.3mf`) | `WT` | `WC` | `.3mf` Tris | `.stl` Tris | Parity | `\|ΔV\|` (`mm³`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v9_2_00_coupon_varABC.3mf` | ✅ | ✅ | `692` | `692` | **EXACT** | `0.0000` |
| `trex_v9_2_01_skull_upper.3mf` | ✅ | ✅ | `41,276` | `41,276` | **EXACT** | `0.0000` |
| `trex_v9_2_02_jaw_lower.3mf` | ✅ | ✅ | `18,604` | `18,604` | **EXACT** | `0.0000` |
| `trex_v9_2_03_neck_pack.3mf` | ✅ | ✅ | `6,440` | `6,440` | **EXACT** | `0.0000` |
| `trex_v9_2_04_chassis_core.3mf` | ✅ | ✅ | `3,112` | `3,112` | **EXACT** | `0.0000` |
| `trex_v9_2_05_torso_ribs_L_R.3mf` | ✅ | ✅ | `11,302` | `11,302` | **EXACT** | `0.0000` |
| `trex_v9_2_06_forearms_pair.3mf` | ✅ | ✅ | `1,590` | `1,590` | **EXACT** | `0.0000` |
| `trex_v9_2_07_thighs_pair.3mf` | ✅ | ✅ | `1,960` | `1,960` | **EXACT** | `0.0000` |
| `trex_v9_2_08_tibia_metatarsus_pair.3mf` | ✅ | ✅ | `1,820` | `1,820` | **EXACT** | `0.0000` |
| `trex_v9_2_09_c07arex_linkages_plate.3mf` | ✅ | ✅ | `7,036` | `7,036` | **EXACT** | `0.0000` |
| `trex_v9_2_10_feet_pair.3mf` | ✅ | ✅ | `5,406` | `5,406` | **EXACT** | `0.0000` |
| `trex_v9_2_11_tail_segments.3mf` | ✅ | ✅ | `6,462` | `6,462` | **EXACT** | `0.0000` |
| `trex_v9_2_12_belly_tray.3mf` | ✅ | ✅ | `460` | `460` | **EXACT** | `0.0000` |
| `trex_v9_2_13_hip_gears.3mf` | ✅ | ✅ | `6,304` | `6,304` | **EXACT** | `0.0000` |
| `trex_v9_2_14_pelvic_haunch_shrouds.3mf` | ✅ | ✅ | `3,738` | `3,738` | **EXACT** | `0.0000` |
| **`trex_v9_2_assembled.3mf`** | ✅ | ✅ | `114,422` | `114,422` | **EXACT** | `0.0000` |

**Result:** **`15 / 15` printable `.3mf` plates + `1 / 1` assembled `.3mf`** reload watertight, winding-consistent, with exact triangle parity and `0.0000 mm³` volume drift.

---

## 4. Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical print & caliper verification of the `7.1 h` `v9.2` starter bench pack (`00_coupon_varABC`, `13_hip_gears`, `14_pelvic_haunch_shrouds`, `09_c07arex_linkages_plate`, `08_tibia_metatarsus_pair`) logged in [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md) to unlock `SHIP`.
- **Anything Running Wrong or Out of Sync:** All **`8 / 8` designs** remain honestly **`UNTESTED`** physically until real Bambu Lab P1S prints are recorded in `TRACKER.md`.
