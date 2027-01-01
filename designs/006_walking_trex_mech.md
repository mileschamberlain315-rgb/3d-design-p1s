# Design #006 — Adult Apex Walking & Running T-Rex (`v18.2` Organic Sculpt Spine)

- **ID:** `006_walking_trex_mech` *(parent spec: [`006_animatronic_trex_dx8.md`](./006_animatronic_trex_dx8.md); sibling theropods: [`#009A Compact M1.1 (~65%)`](./009a_trex_compact_m1.md), [`#009B Micro M2.1 (~48%)`](./009b_trex_micro_m2.md), [`#009C Cute Baby Hatchling`](./009c_trex_baby_hatchling.md), [`#010 Utahraptor v1.0`](./010_utahraptor.md) & [`#011 Allosaurus v1.0`](./011_allosaurus.md); prior build guide: [`006_trex_v12_0_complete_build_guide.md`](./006_trex_v12_0_complete_build_guide.md))*
- **Version:** `v18.2` (`worker_ralph/cad/build_trex_v18_2_organic_sculpt.py`, `outputs/trex_v18_2_organic_sculpt/`, tendon cutaway [`tendon_routing_cutaway.png`](../outputs/trex_v18_2_organic_sculpt/tendon_routing_cutaway.png)) | **Stage:** `04_test_print` | **Print Status:** **`UNTESTED`** *(never `SHIP` without physical P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md))*
- **Independent Critic Sign-Off #3:** **`93.5 / 100` — `READY_FOR_TEST_PRINT`** (`0` P0, `0` P1; [`critic_ralph/reviews/006_trex_v18_2_organic_sculpt_critic.md`](../critic_ralph/reviews/006_trex_v18_2_organic_sculpt_critic.md))
- **Verified Telemetry Source:** [`outputs/trex_v18_2_organic_sculpt/audit_v18_2.json`](../outputs/trex_v18_2_organic_sculpt/audit_v18_2.json) (`product_studio/app/dfm_engine.py`, PLA, 3 walls, 15% infill, reloaded STLs)
- **Self-Improving Loop History:** `v15.1` ([`93.5/100 PASS`](../critic_ralph/reviews/006_trex_v15_1_all6_servos_verified_critic.md)) → `v15.2` ([`91.5 FAIL` → rebuilt `0` P0/P1/P2](../critic_ralph/reviews/006_trex_v15_2_high_lift_curl_critic.md)) → `v16.0` (`12/12` gates PASS) → `v16.1` ([`006_v16_1_and_009c_baby_hatchling_critic.md`](../critic_ralph/reviews/006_v16_1_and_009c_baby_hatchling_critic.md)) → `v17.0` (`13/13` gates PASS) → `v18.0` ([`84.0/100 REVISE`](../critic_ralph/reviews/006_trex_v18_0_clean_organic_critic.md)) → `v18.1` ([`92.0/100 READY_FOR_TEST_PRINT`](../critic_ralph/reviews/006_trex_v18_1_apex_final_critic.md)) → **`v18.2` Organic Sculpt Spine ([`93.5 / 100 READY_FOR_TEST_PRINT`](../critic_ralph/reviews/006_trex_v18_2_organic_sculpt_critic.md), `0` P0, `0` P1, flared overlapping tail scale collars `+12.35..+13.45 mm`, expanded `03_neck_pack` bed `203.22 mm² >= 185 mm²`, refined 3-toed talons & muscular ankle, `15/15` `.stl`/`.3mf` @ `100.0%` DFM, `0.000000 mm³` collision, `53/53` OPEN bores, Gate 5B `COM_x = +9.451 mm`, strictly `UNTESTED`)**.

---

## `v18.2` Organic Sculpt Spine (Critic #3 `93.5 / 100 READY_FOR_TEST_PRINT`)

### Clean Organic Architecture & Spektrum DX8 6-Channel Map
- **Hinge-Free 6-Segment Overlapping Organic Neck (`03_neck_pack.stl`):** `6` interlocking ball-and-socket cervical segments (`neck_seg_0..5`, `14.0 mm` pitch, `84.0 mm` total spine, **`0` exterior hinges/pushrods/tie-bars**) with flared overlapping dorsal & ventral scale collars (`0.000000 mm³` 4-corner `±22° × ±16°` collision) and **expanded `203.22 mm²` minimum bed contact (`>= 185.0 mm²`, `+26.1%` vs `v18.1`)**.
- **Flared Overlapping Tail Scale Collars (`11_tail_segments.stl`):** All `11` tail segments (`tail_seg_0..10`) upgraded with flared overlapping scale collars (`+12.353 mm` to `+13.450 mm` X-overlap across all 10 junctions — zero visible tail slits, `0.000000 mm³` collision at `±20°` sway & Walk/Run) preserving the exact **`-9.17°/segment`** coherent whip wave (`[96.9° -> 5.2°]`, **ZERO `180°` sign-inversion jump**) and natural dorsal arch (`Z_max = 243.38 -> 196.06 mm`).
- **Refined 3-Toed Feet, Sculpted Talons & Muscular Ankle (`10_feet_pair.stl`):** Anatomically sculpted 3-toed talons & muscular ankle transition (`4/4` watertight shells, `oh45 = 4.17% <= 12.0%`, `min_bed = 1160.6 mm²`, `0.000000 mm³` collision across `45°` lift-off & `±42°` claw curl).
- **Bell-Mouthed Internal Tendon Fairleads (`04b_neck_swivel_yoke`):** Bilateral internal fairleads `(66.0, ±18.0, 24.9) -> (103.5, ±7.2, 15.2) mm` independently raycast-verified at `Ø4.0+ mm` (`0` hits, `0.000 mm` solid PLA obstruction) across **`53 / 53` (`100.0%`) OPEN bores** (see [`tendon_routing_cutaway.png`](../outputs/trex_v18_2_organic_sculpt/tendon_routing_cutaway.png)).
- **Muscular Shrouded Legs, Smooth Torso Tapers & Refined Skull:** Outer leg fairing shrouds cut lateral linkage protrusion by **`-62.2%` average** (neutral **`Y_total = 151.40 mm <= 165.0 mm`**). Smooth shoulder & caudal torso tapers + lower flank skirt + continuous lofted dorsal spine ridge + chiseled premaxilla snout & rear jaw cheek-flap (`17.862 mm` cranial roof wall above `MG90S`, `>= 2.0 mm` PASS).
- **Spektrum DX8 6-Channel Independent Coaxial Servo Map (`v18.2`):**
  - **CH1/CH2 (L/R Hips):** `2×` coaxial `DS3218MG` (`body [-22.0, ±21.8, -6.0]`, splines `[-12.0, ±24.0, -6.0]`, `0.0 mm` fore-aft gap) + `45°` concentric pelvis arcuate cam-slot feet (`R = 25.6125 mm`).
  - **CH3 (Jaw Roar):** `1×` internal cranium `MG90S` (`0.0°..38.0°`, `0.000000 mm³` collision).
  - **CH4 (Neck Yaw):** `1×` upright dual-shear `MG996R` at `X = +66.0 mm` (`±22.0°` bench; `±12.41°` Walk / `±15.885°` Run) with recessed `Z = +32.0 mm` flange shelf + bolt-on `04c_neck_thrust_strap` (`608ZZ`/M4).
  - **CH5 (Neck Pitch):** `1×` central thorax `MG996R` tendon drum at `X = +15.0 mm` (`±16.0°` bench; `±1.432°` Walk / `±1.611°` Run) routed through `04b` bell-mouthed fairleads (`4/4` solid M2.5 bores, `Gate 2D` `+Y` swept = `0.000000 mm³`).
  - **CH6 (Tail Counter-Sway):** `1×` upright dual-shear `MG996R` at `X = -76.0 mm` (`±20.0°` bench; `±12.41°` Walk / `±15.389°` Run).
- **1:1 CAD-to-Viewer Telemetry (`X-Trex-Pose-Telemetry`):** Exact 17-key servo telemetry verified via SVD rigid-transform recovery across 12 Walk + 12 Run phases (`<= 0.004342°` / `<= 0.000302 mm` error; `0.0000°` on extreme bench poses).

### Verified `SPEC v005` Metrics (`outputs/trex_v18_2_organic_sculpt/audit_v18_2.json`)
- **Gate 1 (DFM):** **`15 / 15` `.stl` & `.3mf` plates @ `100.0%` DFM**, `55` watertight shells, `0` degenerate tris, `0` sealed voids, `0` floating parts, all **`≤ 232.54 mm`** (`safe_240_margin`), **`max_oh45 = 10.06% <= 12.0%`** (`08_tibia_metatarsus_pair.stl`), `03_neck_pack` min bed **`203.22 mm² >= 185.0 mm²`** (`min_bed_all = 174.6 mm²` on `09_internal_linkages_plate.stl`); neutral `Y_total = 151.40 mm`, posed envelope `738.3 × 177.1 × 261.8 mm` (`155,720` tris).
- **Gate 2 / 2B / 2C / 2D (Cutters, LiPo, All 6 Servos & Swept Insertion):** **`0.0000 mm³`** across `7` negative cutters, `2S 1500mAh LiPo` (`69×35×18 mm` under `48.4°` gabled roof in `12_belly_tray.stl`), all 6 real servos + ears + horns, extreme yaw (`04b ±22°`, `tail_0 ±20°`), and `12`-step swept insertion (`neck_pitch +Y`, `neck_yaw +Z`, `tail_yaw +Z`).
- **Gate 3 / 3B / 3C (Kinematics & 17-Pose Bench Sweep):** **`0.000000 mm³`** 8-phase Walk & Run collision (`0.000000 mm` linkage & `Gate 3B` arc-slot closure); **`0.000000 mm³`** across all **`17` extreme 6-servo bench poses** including flared tail collars (`±20°`) and 3-toed talons (`45°` lift / `±42°` curl).
- **Gate 4 / 4B (Through-Bores & Arc-Slot Walls):** **`53 / 53` (`100.0%`) OPEN bores** (incl. `04b` bell-mouthed fairleads `0` hits at `r <= 2.0 mm`); solid arc walls (`outer = 276.40 mm³`, `inner = 206.62 mm³`, `stops = 52.30 mm³`, `open_channel = 0.0000 mm³`).
- **Gate 5 & Gate 5B (Gait, Live Sway Stability & Mass-Moment Balance):**
  - **Walk (live sway active):** **`43.48 mm`** swing lift, `±42.0°` toe curl, `-12.0°..+45.0°` foot pitch, **`20 / 20` STABLE (`+13.11 mm` RC)**, `pelvis_x_p2p = 0.000000 mm`.
  - **Run (live sway active):** **`47.89 mm`** swing lift, `±44.0°` toe curl, `-12.0°..+45.0°` foot pitch, **`20 / 20` STABLE (`+6.38 mm` RC)**, `pelvis_x_p2p = 0.000000 mm`.
  - **Gate 5B (Mass-Moment COM Audit):** `hip_shaft_x = -12.0 mm`, anterior `55,881.52 g·mm` vs tail `43,131.10 g·mm` (`0.7718` ratio — improved vs `v18.1`), **`|COM_x - hip_x| = +9.451 mm <= 18.0 mm` PASS**.
- **Gate 6 (Mass Truth):** **`935.93 g`** polymer (`0.00 g` drift) + **`430.40 g`** RC hardware = **`1,366.33 g`** ready-to-walk · **`54.64 h`** total across `15` P1S `.stl` & `.3mf` plates.

### 15-Plate `v18.2` P1S Print Table (`outputs/trex_v18_2_organic_sculpt/`)
| Plate File | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | Slicing Note |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :--- |
| `trex_v18_2_00_coupon_varABC.stl` | 1 | `96.0 × 36.0 × 18.0` | `17.26` | `1.03` | `0.76%` | `3456.0` | Print first (varA/B/C) |
| `trex_v18_2_01_skull_upper.stl` | 1 | `69.2 × 91.9 × 120.5` | `86.97` | `5.32` | `4.79%` | `2315.2` | Support-free |
| `trex_v18_2_02_jaw_lower.stl` | 1 | `105.0 × 60.6 × 26.1` | `23.21` | `1.40` | `7.26%` | `2612.2` | Support-free |
| `trex_v18_2_03_neck_pack.stl` | 6 | `75.9 × 149.8 × 88.9` | `98.80` | `5.85` | `5.21%` | `203.2` | Support-free (`>=185 mm²`) |
| `trex_v18_2_04_chassis_core.stl` *(04a+04b+04c)* | 3 | `232.5 × 122.0 × 83.5` | `221.51` | `12.65` | `6.33%` | `820.6` | Support-free |
| `trex_v18_2_05_torso_clamshells_L_R.stl` | 2 | `232.5 × 49.8 × 144.0` | `94.33` | `5.82` | `3.80%` | `233.0` | Support-free |
| `trex_v18_2_06_forearms_pair.stl` | 2 | `87.5 × 49.2 × 7.0` | `5.80` | `0.35` | `0.00%` | `605.6` | Support-free |
| `trex_v18_2_07_thighs_pair.stl` | 2 | `137.3 × 89.6 × 23.2` | `57.46` | `3.29` | `6.02%` | `3641.8` | Support-free |
| `trex_v18_2_08_tibia_metatarsus_pair.stl` | 4 | `111.4 × 139.6 × 23.0` | `29.58` | `1.74` | `10.06%` | `785.3` | Support-free |
| `trex_v18_2_09_internal_linkages_plate.stl` | 13 | `186.9 × 151.9 × 5.0` | `25.67` | `1.45` | `0.00%` | `174.6` | Support-free |
| `trex_v18_2_10_feet_pair.stl` | 4 | `140.1 × 136.2 × 35.0` | `52.36` | `3.05` | `4.17%` | `1160.6` | Support-free (3-toed talons) |
| `trex_v18_2_11_tail_segments.stl` | 11 | `227.1 × 188.4 × 45.9` | `197.23` | `11.15` | `8.02%` | `188.6` | Support-free (flared collars) |
| `trex_v18_2_12_belly_tray.stl` | 1 | `87.0 × 51.0 × 10.5` | `16.51` | `0.96` | `1.28%` | `2859.1` | Support-free |
| `trex_v18_2_13_hip_drive_couplers.stl` | 2 | `46.8 × 18.4 × 9.0` | `3.48` | `0.23` | `2.69%` | `208.8` | 5 walls PLA+/PETG |
| `trex_v18_2_14_hip_bearing_caps.stl` | 2 | `68.4 × 29.2 × 7.2` | `5.76` | `0.35` | `0.00%` | `410.7` | Support-free |
| **TOTAL (`15 / 15` `.stl` & `.3mf`)** | **55** | **All `≤ 232.54 mm`** | **`935.93 g`** | **`54.64 h`** | **Max `10.06%`** | **Min `174.6`** | **`15/15` @ `100%` DFM** |

---

## Prior Baseline: `v17.0` Seamless Intellisaurus Nested 2-Stage Neck + Museum-Grade Skull + Gate 5B COM Balance

### Intellisaurus Nested 2-Stage Neck, Museum Skull & Spektrum DX8 V-Tail Mix
- **Seamless Nested 2-Stage Muscular Neck:** **Stage 1** (`04b_neck_gimbal_yoke` Muscular Cervical Base Shroud + Cardan Gimbal: `yaw X = +66.0 mm, ±22°` & `pitch [96.5, 9.0] mm, ±16°`) + **Stage 2** (Thick `+22%` Overlapping Muscular Cervical Collars `neck_0..3` at `[5.5, ±38.8, 10.0] mm`) + **`2` Body-Side Hinges** (`[63.0, ±29.0, 9.0] mm`) + **`2` Head-Side Occipital Hinges** (`[-24.0, ±35.5, 32.0] mm` unscaled) + flush bilateral **`neck_pushrod_l/r`** (`58.8174 mm`) & **`head_tiebar_l/r`** (`67.4042 mm`) on `09_c07arex_linkages_plate` (`17` components, `0.00%` OH45) achieving **`0.000000 mm` closure & 9-corner SVD drift** across `±22°` yaw × `±16°` pitch.
- **Museum-Grade Adult *Tyrannosaurus rex* Skull & Mandible:** Deep broad cranium, blunt boxy snout, Sue/Stan lacrimal & postorbital brow horns, binocular eye sockets with eyelids & eyeballs, rugose nasal ridge, deep `pterygoideus` lower jaw & thick D-shaped interlocking fangs (`01_skull_upper`: `71,284` tris, `89.32 g`, `4.87%` OH45; `02_jaw_lower`: `20,882` tris, `23.21 g`, `7.26%` OH45).
- **Symmetrical Anterior Thorax Low-Profile Servos & DX8 V-Tail Mix:** `2×` mirrored **`SPT4412LV / JX PDI-4409MG`** (`40.5 × 20.0 × 28.5 mm`, `12 kg·cm @ 6V`) at `[36.0, ±18.5, 26.0] mm` (`8/8` solid M2.5 bores `368.34–385.09 mm³` PLA, `Gate 2D = 0.000000 mm³`); DX8 V-Tail mix (`L_neck = neck_pitch + neck_yaw`, `R_neck = neck_pitch - neck_yaw`); bench spans **`46.45°` neck yaw**, **`15.44°` head pitch**, **`8.13°` head yaw**.

### Verified 13-Gate Metrics (`outputs/trex_v17_0_intellisaurus_neck/trex_v17_0_manifest.json`)
- **Gate 1 (DFM):** **`15 / 15` `.stl` & `.3mf` plates @ `100.0%` DFM**, `57` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 228.5 mm` (`safe_240_margin`), **`max_oh45 = 7.53%`** (`11_tail_segments`), `min_component_bed = 174.6 mm²`; `04_chassis_core` (`3` comps, `6.49%` OH45, `0 mm²` flat cantilevers); assembled envelope **`747.3 × 161.4 × 262.6 mm`** (`142,904` tris).
- **Gate 2 / 2B (Cutters & LiPo):** **`0.0000 mm³`** negative cutters (`7` bays); **`0.0000 mm³`** `2S 1500mAh LiPo` (`69×35×18 mm`) under `48.4°` gabled roof (`12_belly_tray`, `1.28%` OH45).
- **Gate 2C / 2D (All 6 Servos + Swept Insertion):** **`0.0000 mm³`** across all 6 servos (`2× DS3218MG` coaxial hips, `2× SPT4412LV/JX PDI-4409MG` bilateral neck, `1× MG996R` dual-shear tail sway, `1× MG90S` cranium jaw); **`8/8` solid M2.5 bores (`368.34–385.09 mm³` each)**; **`0.0000 mm³` extreme-yaw ear clearance** (`04b` `±22°` & `tail_0` `±20°`); **`Gate 2D = 0.000000 mm³`** bilateral `+Y`/`-Y` swept insertion (`12` steps `0..70 mm`).
- **Gate 3 / 3B / 3C (Kinematics & 17-Pose Bench Sweep):** **`0.000000 mm³`** 8-phase Walk & Run collision (`0.000000 mm` linkage, `neck_pushrod`, and `head_tiebar` closure); **`Gate 3B = 0.000000 mm`** hip crank arc-slot closure (`R = 25.6125 mm`, `[-14.056°, +44.478°]`); **`Gate 3C = 0.000000 mm³`** across **`17` extreme 6-servo bench poses** with **`0.000000 mm` 9-corner SVD drift**.
- **Gate 4 / 4B (Through-Bores & Arc-Slot Walls):** **`60 / 60` (`100.0%`) OPEN bores**; solid arc walls (`outer = 276.40 mm³`, `inner = 206.62 mm³`, `stops = 52.30 mm³`, `open_channel = 0.0000 mm³`).
- **Gate 5 & Gate 5B (Gait, Stability & Physics Mass-Moment COM Balance):**
  - **Walk:** **`43.64 mm`** swing lift, **`-42.0°..+42.0°`** toe curl, `-12.0°..+45.0°` foot pitch, **`20 / 20` STABLE (`+13.68 mm` RC)**.
  - **Run:** **`48.08 mm`** swing lift, **`-44.0°..+44.0°`** toe curl, `-12.0°..+45.0°` foot pitch, **`20 / 20` STABLE (`+8.23 mm` RC)**.
  - **`pelvis_x_p2p = 0.000000 mm`** (Walk & Run).
  - **Gate 5B (Mass-Moment COM Audit):** `hip_shaft_x = -12.0 mm`, anterior moment `54,081.69 g·mm` vs tail moment `38,952.94 g·mm` (`0.7203` balance ratio), **`|COM_x - hip_x| = 11.889 mm <= 18.0 mm` PASS**.
- **Gate 6 (Mass Truth):** **`859.37 g`** polymer (`0.0000 g` drift) + **`430.40 g`** RC hardware = **`1,289.77 g`** ready-to-walk · **`50.32 h`** total across `15` P1S `.stl` & `.3mf` plates.

---

## Prior Baseline: `v16.1` Adult Apex 4-Hinge Bilateral Neck + Ultra-Fluid C2 Harmonic Gait

### 4-Hinge Bilateral Neck Architecture & Spektrum DX8 V-Tail Mix
- **4-Hinge Bilateral Linkage:** **`2` Body-Side Bilateral Hinges** on `04a_chassis_core` (`[63.0, ±29.0, 9.0] mm`) + **`2` Head-Side Bilateral Hinges** on `01_skull_upper` (`[-24.0, ±32.5, 32.0] mm` unscaled) + **Articulated Middle Neck** (`04b` Cardan Gimbal `yaw X = +66.0 mm, ±22°` & `pitch [96.5, 9.0] mm, ±18°` + `neck_0..3` at `[5.5, ±35.0, 8.0] mm`) + physical 3D **`neck_pushrod_l/r`** (`59.0304 mm`) & **`head_tiebar_l/r`** (`67.5744 mm`) printed on `09_c07arex_linkages_plate` (`17` components, `0.00%` OH45) for gaze-stabilized 2-DOF head articulation with **`0.000000 mm` rigid closure & 9-corner SVD drift**.
- **Symmetrical Anterior Thorax Low-Profile Servos:** `2×` mirrored **`SPT4412LV / JX PDI-4409MG`** Low-Profile Standard 25T Metal-Gear Servos (`40.5 × 20.0 × 28.5 mm`, `12 kg·cm @ 6V`) seated at `X = +36.0, |Y| = 18.5, Z = +26.0 mm` (`8/8` solid M2.5 bores @ `385.09 mm³` PLA each, bilateral `+Y`/`-Y` swept insertion `Gate 2D = 0.000000 mm³`).
- **Spektrum DX8 V-Tail / Elevon Differential Mixing:** `L_neck = neck_pitch + neck_yaw`, `R_neck = neck_pitch - neck_yaw`; bench spans **`46.48°` neck yaw**, **`13.08°` head pitch**, **`8.08°` head yaw** (`17/17` bench poses `0.000000 mm³` collision).

### Verified 12-Gate Metrics (`outputs/trex_v16_1_adult_4hinge/trex_v16_1_manifest.json`)
- **Gate 1 (DFM):** **`15 / 15` `.stl` & `.3mf` plates @ `100.0%` DFM**, `57` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 228.5 mm` (`safe_240_margin`), **`max_oh45 = 7.92%`** (`02_jaw_lower`), `min_component_bed = 174.6 mm²`; `04_chassis_core` (`3` comps, `6.62%` OH45, `0 mm²` flat cantilevers); assembled envelope **`740.1 × 161.4 × 262.6 mm`** (`129,952` tris).
- **Gate 2 / 2B (Cutters & LiPo):** **`0.0000 mm³`** negative cutters (`7` bays); **`0.0000 mm³`** `2S 1500mAh LiPo` (`69×35×18 mm`) under `48.4°` gabled roof (`12_belly_tray`, `1.28%` OH45).
- **Gate 2C / 2D (All 6 Servos + Swept Insertion):** **`0.0000 mm³`** across all 6 servos (`2× DS3218MG` coaxial hips, `2× SPT4412LV/JX PDI-4409MG` bilateral neck, `1× MG996R` dual-shear tail sway, `1× MG90S` cranium jaw); **`8/8` solid M2.5 bores (`385.09 mm³` each)**; **`0.0000 mm³` extreme-yaw ear clearance** (`04b` `±22°` & `tail_0` `±20°`); **`Gate 2D = 0.000000 mm³`** bilateral `+Y`/`-Y` swept insertion (`12` steps `0..70 mm`).
- **Gate 3 / 3B / 3C (Kinematics & 17-Pose Bench Sweep):** **`0.000000 mm³`** 8-phase Walk & Run collision (`0.000000 mm` linkage, `neck_pushrod`, and `head_tiebar` closure); **`Gate 3B = 0.000000 mm`** hip crank arc-slot closure (`R = 25.6125 mm`, `[-14.056°, +44.478°]`); **`Gate 3C = 0.000000 mm³`** across **`17` extreme 6-servo bench poses** with **`0.000000 mm` 9-corner SVD drift**.
- **Gate 4 / 4B (Through-Bores & Arc-Slot Walls):** **`70 / 70` (`100.0%`) OPEN bores**; solid arc walls (`outer = 276.40 mm³`, `inner = 206.62 mm³`, `stops = 52.30 mm³`, `open_channel = 0.0000 mm³`).
- **Gate 5 (Ultra-Fluid C2 Harmonic Gait & Stability):**
  - **Walk:** **`43.64 mm`** swing lift, **`-42.0°..+42.0°`** toe curl, `-12.0°..+45.0°` foot pitch, **`20 / 20` STABLE (`+12.32 mm` RC)**.
  - **Run:** **`48.08 mm`** swing lift, **`-44.0°..+44.0°`** toe curl, `-12.0°..+45.0°` foot pitch, **`20 / 20` STABLE (`+6.06 mm` RC)**.
  - **`pelvis_x_p2p = 0.000000 mm`** (Walk & Run).
- **Gate 6 (Mass Truth):** **`812.16 g`** polymer (`0.0000 g` drift) + **`430.40 g`** RC hardware = **`1,242.56 g`** RC-loaded · **`47.65 h`** total across `15` P1S `.stl` & `.3mf` plates.

---

## Prior Baseline: `v16.0` Bilateral 2-Axis Differential Gimbal Neck + Real 3D Pushrods + Live 3D Cloth Skin

### Bilateral 2-Axis Differential Neck Architecture & Spektrum DX8 V-Tail Mix
- **Symmetrical Anterior Thorax Servos:** `2×` mirrored `MG996R` servos (`L-Neck +Y` & `R-Neck -Y`) seated at `X = +36.0, |Y| = 18.5, Z = +26.0 mm` (splines at `[46.0, ±34.5, 26.0]`, `R_horn = 22.0 mm`, `8/8` solid M2.5 bores @ `385.09 mm³` PLA each, bilateral `+Y`/`-Y` swept insertion `Gate 2D = 0.000000 mm³`).
- **Central 2-DOF Cardan Cross-Pin Universal Joint:** `04b_neck_gimbal_yoke` (yaw axis `X = +66.0 mm`, `±22.0°`) + flat bolt-on `04c_neck_thrust_strap` (`608ZZ`/M4 lower pivot) + `neck_0_swashplate_collar` (pitch axis `X = +96.5, Z = +9.0 mm`, `±18.0°`).
- **Physical 3D Bilateral Pushrods:** `neck_pushrod_l` & `neck_pushrod_r` (`L = 59.0304 mm`) printed on `09_c07arex_linkages_plate` (`15` components, `0.00%` OH45), achieving **`0.000000 mm`** closure error across all 8 Walk/Run phases and all 17 bench poses.
- **Spektrum DX8 V-Tail / Elevon Differential Mixing:**
  - `L_neck_servo_deg = neck_pitch_deg + neck_yaw_deg` (CH4/CH6 V-Tail Mix A)
  - `R_neck_servo_deg = neck_pitch_deg - neck_yaw_deg` (CH4/CH6 V-Tail Mix B)
  - Simultaneous pitch + yaw diagonal sweeps (`±22°` yaw + `±15°` pitch) verified at `0.000000 mm³` collision + Live 3D Cloth Skin drape verification.

### Verified 12-Gate Metrics (`outputs/trex_v16_0_bilateral_2axis/trex_v16_0_manifest.json`)
- **Gate 1 (DFM):** **`15 / 15` `.stl` & `.3mf` plates @ `100.0%` DFM**, `55` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 228.5 mm` (`safe_240_margin`), **`max_oh45 = 8.35%`** (`02_jaw_lower`), `min_component_bed = 174.6 mm²`; `04_chassis_core` (`3` comps, `6.55%` OH45, `0 mm²` flat cantilevers); assembled envelope **`740.7 × 161.4 × 258.6 mm`** (`126,984` tris).
- **Gate 2 / 2B (Cutters & LiPo):** **`0.0000 mm³`** negative cutters (`7` bays); **`0.0000 mm³`** `2S 1500mAh LiPo` (`69×35×18 mm`) under `48.4°` gabled roof (`12_belly_tray`, `1.28%` OH45).
- **Gate 2C (All 6 Servos + 8× M2.5 + Extreme Yaw):** **`0.0000 mm³`** across all 6 servos (`2× DS3218MG` coaxial hips, `2× MG996R` bilateral neck, `1× MG996R` dual-shear tail sway, `1× MG90S` cranium jaw); **`8/8` solid M2.5 bores (`385.09 mm³` each)**; **`0.0000 mm³` extreme-yaw ear clearance** (`04b` `±22°` & `tail_0` `±20°`).
- **Gate 2D (Bilateral Swept Insertion):** **`0.000000 mm³`** across `12` steps (`0..70 mm`) on BOTH `+Y` (L-Neck) and `-Y` (R-Neck) axes.
- **Gate 3 / 3B / 3C (Kinematics & 17-Pose Bench Sweep):** **`0.000000 mm³`** 8-phase Walk & Run collision (`0.000000 mm` linkage & bilateral pushrod closure); **`Gate 3B = 0.000000 mm`** hip crank arc-slot closure (`R = 25.6125 mm`, `[-13.688°, +44.538°]`); **`Gate 3C = 0.000000 mm³`** across **`17` extreme 6-servo bench poses** (incl. 4 diagonal `±22°/±15°` neck combos & `jaw = 0°..38°`).
- **Gate 4 / 4B (Through-Bores & Arc-Slot Walls):** **`62 / 62` (`100.0%`) OPEN bores**; solid arc walls (`outer = 276.40 mm³`, `inner = 206.62 mm³`, `stops = 52.30 mm³`, `open_channel = 0.0000 mm³`).
- **Gate 5 (Dual-Gait Stability & High-Lift/Deep-Curl):**
  - **Walk:** **`40.52 mm`** swing lift, **`-42.0°..+42.0°`** toe curl, `-12.0°..+45.0°` foot pitch, **`20 / 20` STABLE (`+12.34 mm` RC)**.
  - **Run:** **`44.40 mm`** swing lift, **`-44.0°..+44.0°`** toe curl, `-12.0°..+45.0°` foot pitch, **`20 / 20` STABLE (`+5.97 mm` RC)**.
  - **`pelvis_x_p2p = 0.000000 mm`** (Walk & Run); bench neck span **`50.73°`** yaw / **`29.98°`** pitch.
- **Gate 6 (Mass Truth):** **`790.49 g`** polymer (`0.0000 g` drift) + **`430.40 g`** RC hardware = **`1,220.89 g`** RC-loaded · **`46.42 h`** total across `15` P1S `.stl` & `.3mf` plates.

---

## Prior Baseline: `v15.2` High-Lift Stride + Deep Toe Curl (`0` P0/P1/P2)

### Verified Key Metrics (`outputs/trex_v15_2_high_lift_curl/metrics.json`)
- **Mass & Print Time:** **`812.89 g`** polymer (`0.0000 g` drift) + **`430.40 g`** RC hardware (6 servos + LiPo + Rx/UBEC/IMU) = **`1,243.29 g`** RC-loaded · **`47.68 h`** total across **`15 / 15` P1S `.stl` & `.3mf` plates** (`53` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 232.5 mm`).
- **Assembled Envelope:** **`740.7 × 161.4 × 258.6 mm`** (`126,712` tris) — rigid unified muscular torso (`+18.5%` depth, `161.4 mm <= 165 mm` lateral width) + dual-shear neck swivel (`±22°`) w/ telescoping cervical collar.
- **100% Support-Free P1S DFM:** **`15 / 15` `.stl` & `.3mf` plates @ `100.0%` DFM**, **`max_oh45 = 8.35%`** (`02_jaw_lower`), `min_component_bed = 174.6 mm²`; `04_chassis_core` (`04a_chassis_core` + `04b_neck_swivel_yoke` + `04c_neck_thrust_strap`, `6.25%` OH45, `820.6 mm²` min bed, `0.00 mm²` flat cantilevers).
- **Dramatic High-Lift Stride & Deep Raptorial Up/Down Toe Curl:**
  - **Walk:** **`40.52 mm`** swing lift (`≥ 36 mm` target), **`-42.0°..+42.0°`** toe curl, **`-12.0°..+45.0°`** foot pitch, **`20 / 20` STABLE (`+12.26 mm` RC / `+12.54 mm` bare)**.
  - **Run:** **`44.40 mm`** swing lift (`≥ 44 mm` target), **`-44.0°..+44.0°`** toe curl, **`-12.0°..+45.0°`** foot pitch, **`20 / 20` STABLE (`+6.00 mm` RC / `+6.96 mm` bare)**.
- **ALL 6 Servos + Swept Insertion Physically Verified (`0` P0/P1/P2):**
  - **`Gate 2D = 0.000000 mm³`** (`+Y` lateral swept insertion of `Neck Pitch MG996R` across 12 steps `0..70 mm` — P0 ship-in-a-bottle resolved) + **`4 / 4` solid M2.5 bores** (`306.59–309.96 mm³` PLA, P2-1 fixed) + **`0.000000 mm³` extreme-yaw ear clearance** (`04b` `±22°` & `tail_0` `±20°`, P2-2 fixed).
  - **`Gate 2C = 0.0000 mm³`** across all 6 real servos + ears + horns + lateral tendons; **`Gate 3C = 0.000000 mm³`** across all 13 extreme 6-servo bench poses (incl. `jaw = 0°..38°` & `±45°` toe curl).
  - **`Gate 2B = 0.0000 mm³`** (`69×35×18 mm` LiPo under `48.4°` gabled roof), **`Gate 3B = 0.000000 mm`** & **`Gate 4B` solid arc walls**, **`64 / 64` OPEN bores**, **`pelvis_x_p2p = 0.000000 mm`**, **`0.000000 mm³`** 8-phase Walk & Run collision.

---

## Prior Baseline: `v15.1` All-6-Servos Physically Verified (`93.5/100` Critic)

### Verified Key Metrics (`outputs/trex_v15_1_all6_servos_verified/metrics.json`)
- **Mass & Print Time:** **`815.68 g`** polymer (`0.0000 g` drift) + `430.40 g` RC hardware (6 servos + LiPo + Rx/UBEC/IMU) = **`1,246.08 g`** RC-loaded · **`47.83 h`** total across `15` P1S `.stl` & `.3mf` plates (`53` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 232.5 mm`).
- **Assembled Envelope:** **`740.7 × 161.4 × 258.6 mm`** (`126,630` tris) — rigid unified muscular torso (`+18.5%` depth, sleek `161.4 mm <= 165 mm` lateral width) + full dual-shear neck swivel (`±22°`) w/ telescoping cervical collar.
- **100% Support-Free P1S DFM:** **`15 / 15` `.stl` & `.3mf` plates @ `100.0%` DFM**, **`max_oh45 = 8.35%`** (`02_jaw_lower`), `min_component_bed = 174.6 mm²`; `04_chassis_core` (`04a_chassis_core` + `04b_neck_swivel_yoke` + `04c_neck_thrust_strap`, `6.09%` OH45, `820.6 mm²` min bed, `0.00 mm²` flat cantilevers).
- **ALL 6 Servos Physically Verified (`Gate 2C = 0.0000 mm³` & `Gate 3C = 0.000000 mm³`):**
  - `Gate 2C = 0.0000 mm³` across all 6 real servo bodies, mounting ears, horns, and lateral `|Y| = 18 mm` neck tendon channels (L/R coaxial `DS3218MG` hips, dual-shear `MG996R` Neck Yaw w/ recessed `Z = +32 mm` flange shelf, horizontal `MG996R` Neck Pitch w/ open `Ø26×11 mm` `+Y` horn pocket & `4× M2.5` bores, upright dual-shear `MG996R` Tail Counter-Sway at `X = -76 mm`, and internal cranium `MG90S` Jaw servo).
  - `Gate 3C = 0.000000 mm³` across all **13 extreme 6-servo bench poses** (including `jaw = 0°..38°`, `neck_yaw = ±22°`, `neck_pitch = ±15°`, `tail_yaw = ±20°`, L/R hips `-28°/+25°`).
- **Verified LiPo Fit, Solid Arc-Slot & Dual-Gait Stability:**
  - `Gate 2B = 0.0000 mm³` (`69×35×18 mm` `2S 1500mAh LiPo` under `48.4°` gabled roof inside organic belly tray, `1.28%` OH45).
  - `Gate 3B = 0.000000 mm` closure error & **`Gate 4B` solid arc walls** (`outer = 276.40 mm³`, `inner = 206.62 mm³`, `stops = 52.30 mm³`, `open_channel = 0.0000 mm³`) driving physical `foot_pitch = [-12.0°, +45.0°]`.
  - **`64 / 64` (`100.0%`) OPEN bores**, **`pelvis_x_p2p = 0.000000 mm`** (Walk & Run), **`0.000000 mm³`** 7-phase Walk & Run collision, **`20 / 20` STABLE** Walk (**`+12.47 mm` RC**) & Run (**`+6.06 mm` RC**).

---

## Prior Baseline: `v14.1` Real Physical 45° Foot Cam-Slot + Steady Body (`88.5/100` Critic)

### Verified Key Metrics (`outputs/trex_v14_1_real_foot45/metrics.json`)
- **Mass & Print Time:** **`727.80 g`** polymer (`0.0000 g` drift) + `320.40 g` RC hardware = **`1,048.20 g`** RC-loaded · **`42.66 h`** total across `15` P1S `.stl` & `.3mf` plates (`53` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 207.7 mm`).
- **Assembled Envelope:** **`711.3 × 158.9 × 244.1 mm`** (`129,094` tris).
- **100% Support-Free P1S DFM:** **`15 / 15` `.stl` & `.3mf` plates @ `100.0%` DFM**, **`max_oh45 = 9.13%`** (`11_tail_segments`), `min_component_bed = 174.6 mm²`; **`3 / 3` support-free `04_chassis_core` components (`04a_pelvis_core` + `04b_thorax_swivel_core` + `04c_waist_thrust_strap`, `6.61%` OH45, `1,009.6 mm²` min bed, `0.00 mm²` flat 90° cantilevers)**.
- **Real Physical `45°` Foot Pitch & Toe Articulation:**
  - Concentric pelvis arcuate cam slot (`R = 25.6125 mm`, `[-15.0°, +48.0°]`, `3.6 mm` wide) + femur cam drive pin delivers real physical **`foot_pitch = [-12.0°, +45.0°]`** (**`Gate 3B = 0.000000 mm`** radial closure error; observed `[-14.188°, +45.038°]`).
  - Recessed **plantar elastic toe-curl hooks** (`foot_hub` + `toe_rack`) deliver real **`toe_curl = [-26.4°, +39.3°]`** (Walk) / **`[-28.7°, +40.1°]`** (Run) over a `45°` plantar rocker sole (`10_feet_pair`, `4.10%` OH45, `1,146.7 mm²` min bed).
- **Verified `2S 1500mAh LiPo` (`69×35×18 mm`) Organic Boat-Hull Bay:** **`Gate 2B = 0.0000 mm³`** collision inside the sculpted tapered gastralia underbelly (`12_belly_tray`, `16.51 g`, `1.28%` OH45, `Z_min = -52.0 mm` — **`+14.4 mm` higher** than `v13.1`, zero hanging rectangular box).
- **Zero Collisions, Open Bores & Steady Body:** Negative-cutter **`0.0000 mm³`**, 7-phase assembled **Walk & Run `0.000000 mm³`**, **`60 / 60` (`100.0%`) OPEN bores**, **`pelvis_x_p2p_mm = 0.000000 mm`** in BOTH Walk & Run, **`20 / 20` STABLE** Walk (**`+9.34 mm` RC**) & Run (**`+3.93 mm` RC**).

---

## Prior Baseline: `v13.1` True 2-Piece Physical Waist-Swivel (`94.5/100` Critic)

### Verified Key Metrics (`outputs/trex_v13_1_true_swivel/metrics.json`)
- **Mass & Print Time:** **`737.81 g`** polymer (`0.0 g` drift) + `320.40 g` RC hardware = **`1,058.21 g`** RC-loaded · **`43.27 h`** total across `15` P1S plates (`52` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 207.7 mm` safe `240 mm` margin).
- **Assembled Envelope:** **`711.3 × 156.1 × 244.0 mm`** (`127,898` tris).
- **100% Support-Free P1S DFM:** **`15 / 15` plates @ `100.0%` DFM**, **`max_oh45 = 9.13%`** (`11_tail_segments`), `min_component_bed = 174.6 mm²` (`09_c07arex_linkages_plate`).
- **Zero Collisions (Cutters + Assembled Walk & Run):** Negative-cutter overlap **`0.000000 mm³`**, 7-phase assembled **Walk `0.000000 mm³`** (`0` hits) & **Run `0.000000 mm³`** (`0` hits), `max_linkage_closure_err = 0.0 mm`.
- **Through-Bores:** **`48 / 48` (`100.0%`)** raycast-OPEN bores (including arm shoulder `M3` bore).
- **Dual-Gait Bipedal Stability (`20/20` STABLE in BOTH Walk & Run):**
  - **Walk:** `20/20` polymer (`min +6.66 mm`, mean `+23.65 mm`) & **`20/20` RC-loaded (`min +6.54 mm`, mean `+22.65 mm`)**, `72.0 mm` p2p stride (`69.23 mm` stance sweep, `[-4.62, -4.61] mm/f` forward verified), `28.37 mm` swing lift, `10/24` double-support, **`14.92°` p2p waist yaw (`±7.5°`)**, `+2.34°` mean skull pitch (`0.91°` p2p, `3.0 mm` Z-bob).
  - **Run:** `20/20` polymer (`min +6.43 mm`, mean `+23.10 mm`) & **`20/20` RC-loaded (`min +4.54 mm`, mean `+22.47 mm`)**, `75.0 mm` p2p stride (`69.44 mm` stance sweep, `[-5.79, -5.78] mm/f` forward verified, `0.0 mm` stance air), `37.49 mm` swing lift, **`22.88°` p2p waist yaw (`±11.5°`)**, `20.0°` p2p forearm sway, `+2.94°` mean skull pitch.

### Mechanical & Sculpting Upgrades in `v13.1`
1. **True 2-Piece Physical Waist-Swivel Chassis (`trex_v13_1_04_chassis_core.stl` — `2` components, `195.08 g`, `8.24%` OH45, `1,224.5 mm²` min bed):**
   - Physically split into **`04a_pelvis_core`** + **`04b_thorax_swivel_core`** around `X = +18.0 mm`.
   - **Dual-Shear Load Isolation:** Coaxial vertical `MG996R` (`body [8.0, 0.0, 10.0]`) drives upper `25T` horn pocket on `04b` (`Z = +37.5..+43.5 mm`) paired with a coaxial lower `608ZZ` + `M4` thrust pivot (`04a` `Z = -21.5..-14.5` / `04b` `Z = -28.5..-23.0 mm`) so pitch/radial loads bypass servo gears.
   - **Integral Neck Clevis Ears:** Built directly onto `04b_thorax_swivel_core` (`X = +68.0..+84.5 mm`, `M3.5` open bore, `0.0 mm` gap to `neck_0`).
2. **Coaxial Direct-Drive Hips & Single Jaw Servo Bay (Zero Ghost Bays):**
   - L/R `DS3218MG` hip servos (`body [-22.0, ±21.8, -6.0]`) place output splines coaxially at **`X = -12.0, Y = ±24.0, Z = -6.0 mm`** (`0.0 mm` fore-aft gap).
   - **Stepped Coaxial Hip Drive Couplers (`13_hip_drive_couplers.stl`, `3.48 g`, `2.69%` OH45):** `Ø6.2 mm` `25T` spline bore stepping to `Ø8.1 mm` D-flat keyed hip axle + radial `M3` grub-screw bore (`|Y| = 26.25 mm`), paired with flush `608ZZ` bearing retainer caps (`14_hip_bearing_caps.stl`, `5.76 g`, `0.00%` OH45).
   - **Single Direct-Drive `MG90S` Jaw Servo Bay:** Located exclusively inside `01_skull_upper` cranium (`X = -4.0, Z = +28.5` local coords); duplicate chassis ghost bay deleted.
3. **Seamless Sculpted 3D Feet (`10_feet_pair.stl`, `50.85 g`, `2.97%` OH45, `1,246.6 mm²` min bed):** Continuous sloped dorsal metatarsal instep enveloping ankle clevis ears, narrowed knuckle seam, and blended hallux dewclaw.
4. **Beefy Cloth-Ready Lower Legs & Torso Clamshells:**
   - `08_tibia_metatarsus_pair.stl` widened from `6.4 mm` blades to **`15.7 mm` thick** contoured anatomical calf/metatarsus shells (`25.50 g`, `0.00%` OH45, `788.3 mm²` min bed) for snag-free stretch-cloth draping.
   - `05_torso_clamshells_L_R.stl` flanged to **`349.6 mm²` min bed** and **`5.65%` OH45** (`40.56 g`); `06_forearms_pair.stl` re-mounted to clear femur/knee bellcranks at `0.000000 mm³` collision in both Walk & Run (`5.80 g`, `0.00%` OH45).

### 15-Plate P1S Print Table (`outputs/trex_v13_1_true_swivel/`)
| Plate File | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | DFM |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :---: |
| `trex_v13_1_00_coupon_varABC.stl` | 1 | `96.0 × 36.0 × 18.0` | `17.26` | `1.03` | `0.76%` | `3456.0` | `100.0%` |
| `trex_v13_1_01_skull_upper.stl` | 1 | `61.1 × 84.5 × 124.0` | `71.61` | `4.48` | `4.87%` | `1713.0` | `100.0%` |
| `trex_v13_1_02_jaw_lower.stl` | 1 | `113.9 × 61.7 × 24.1` | `28.13` | `1.66` | `8.36%` | `2706.0` | `100.0%` |
| `trex_v13_1_03_neck_pack.stl` | 4 | `56.8 × 143.3 × 78.7` | `65.39` | `3.95` | `8.62%` | `220.9` | `100.0%` |
| `trex_v13_1_04_chassis_core.stl` *(04a+04b)* | 2 | `207.7 × 84.0 × 97.5` | `195.08` | `11.24` | `8.24%` | `1224.5` | `100.0%` |
| `trex_v13_1_05_torso_clamshells_L_R.stl` | 2 | `156.0 × 49.7 × 53.0` | `40.56` | `2.47` | `5.65%` | `349.6` | `100.0%` |
| `trex_v13_1_06_forearms_pair.stl` | 2 | `87.5 × 49.2 × 7.0` | `5.80` | `0.35` | `0.00%` | `605.6` | `100.0%` |
| `trex_v13_1_07_thighs_pair.stl` | 2 | `131.7 × 89.6 × 15.0` | `46.95` | `2.67` | `4.05%` | `3743.9` | `100.0%` |
| `trex_v13_1_08_tibia_metatarsus_pair.stl` | 4 | `111.3 × 139.6 × 15.7` | `25.50` | `1.48` | `0.00%` | `788.3` | `100.0%` |
| `trex_v13_1_09_c07arex_linkages_plate.stl` | 13 | `186.9 × 141.1 × 5.0` | `24.90` | `1.40` | `0.00%` | `174.6` | `100.0%` |
| `trex_v13_1_10_feet_pair.stl` | 4 | `132.7 × 123.6 × 35.0` | `50.85` | `2.97` | `2.97%` | `1246.6` | `100.0%` |
| `trex_v13_1_11_tail_segments.stl` | 11 | `195.0 × 154.8 × 49.8` | `129.75` | `7.42` | `9.13%` | `184.2` | `100.0%` |
| `trex_v13_1_12_belly_tray.stl` | 1 | `76.0 × 58.0 × 20.0` | `26.79` | `1.57` | `0.00%` | `4373.3` | `100.0%` |
| `trex_v13_1_13_hip_drive_couplers.stl` | 2 | `46.8 × 18.4 × 9.0` | `3.48` | `0.23` | `2.69%` | `208.8` | `100.0%` |
| `trex_v13_1_14_hip_bearing_caps.stl` | 2 | `68.4 × 29.2 × 7.2` | `5.76` | `0.35` | `0.00%` | `410.7` | `100.0%` |
| **TOTAL (`15 / 15` Support-Free)** | **52** | **All `≤ 207.7 mm`** | **`737.81 g`** | **`43.27 h`** | **Max `9.13%`** | **Min `174.6`** | **`15/15` ✅** |
