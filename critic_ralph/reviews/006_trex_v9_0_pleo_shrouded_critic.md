# Critic Audit — #006 Walking T-Rex `v9.0` (`Pleo-Shrouded Edition`: Compact `m=1.35` Concealed Hip Gears + Sculpted Pelvic Haunch Shrouds + Beefy Muscular Thighs + Pleo Tendon Channels)

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v9_0_pleo_shrouded/*.stl` (`15` printable plates + `trex_v9_0_assembled.stl`) + `outputs/trex_v9_0_pleo_shrouded/trex_v9_0_metrics.json` + `outputs/trex_v9_0_pleo_shrouded/trex_v9_0_preview.png` + `worker_ralph/cad/build_trex_v9_0_pleo_shrouded.py`
- **Reference Baseline:** `critic_ralph/reviews/006_trex_v8_3_museum_fluid_critic.md` (`v8.3`: `97.0 / 100`)
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` (`audit_p1s_dfm`, `raycast_through_bore`) + `product_studio/app/physics_engine.py` (`analyze_mesh_physics`) + `manifold3d` pairwise boolean intersection + 2D X-Z silhouette occlusion + Lewis gear-tooth bending analysis
- **Rubric & Spec:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`) + `SPEC v004`
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(zero physical print logs in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full independent DFM, `47`-bore Möller–Trumbore raycast, `manifold3d` negative-cutter & 7-phase positive collision, 20-phase rigid-body stability, 24-frame gait/yaw/sway/toe-off telemetry, Lewis tooth-stress math, and high-res side-by-side visual comparison vs `v8.3` complete; awaiting physical bench prints in `TRACKER.md`)*

---

## Overall Verdict & Comparison vs. `v8.3` Baseline

| Metric | `v8.3` (`Museum Fluid`) | `v9.0` (`Pleo-Shrouded`) | Delta (`v9.0` vs `v8.3`) |
| :--- | :---: | :---: | :--- |
| **200-Rule Critic Score** | `97.0 / 100` | **`97.0 / 100`** | **`0.0 pt`** *(Major visual & Pleo functional leap; honestly capped at `97.0` per Rule 191 until `.3MF` plates, Studio sync & physical prints land)* |
| **Verdict** | `REVISE` (`UNTESTED`) | **`REVISE` (`UNTESTED`)** | **Never `SHIP` without physical print in `TRACKER.md`** |
| **Printable Plates / Total Shells** | `15` / `53` | **`15` / `53`** | Assembled `51`-comp showcase (`108,714` tris, `699.18×190.98×259.69 mm`) `WT=True`, `WC=True` |
| **Watertight / Winding / Voids / Float** | `15/15` · `15/15` · `0` / `0` | **`15/15` · `15/15` · `0` / `0`** | Zero regressions |
| **P1S Safe Envelope (`≤240 mm`)** | `15 / 15` (max `198.04 mm`) | **`15 / 15` (max `200.40 mm`)** | `≥55.60 mm` margin inside `256 mm` bed |
| **Plates at `100.0%` DFM** | `13 / 15` | **`13 / 15`** | Preserved! `14_pelvic_haunch_shrouds` & `13_hip_gears` at **`0.00%` OH**; `07_thighs_pair` at **`2.69%` OH** |
| **Total Mass / Print Time (`dfm_engine.py`)** | `742.05 g` · `43.61 h` · `$14.84` | **`769.77 g` · `45.14 h` · `$15.40`** | `+27.72 g` / `+1.53 h` (`+$0.56`) · **`0.0000 g` `metrics.json` drift** |
| **Min Component Bed Contact** | `161.0 mm²` (`tail_10`) | **`158.9 mm²`** (`pinion_gear`) | `14_shrouds`: **`6,739.0 mm²`** total (`3,369.5 mm²`/ea); `07_thighs`: **`5,538.5 mm²`** (`2,769.3 mm²`/ea) |
| **Negative & Positive Collisions (7 Phases)** | `0.000000 mm³` | **`0.000000 mm³`** (`0` hits) | `0.000000 mm` triple-parallelogram closure error across all 7 phases |
| **Raycast Through-Bores (`SPEC v004`)** | `39 / 39` (`100.0%` OPEN) | **`47 / 47` (`100.0%` OPEN)** | **`+8` new `Ø2.4 mm` Pleo tendon bores** independently verified via `dfm_engine.raycast_through_bore` |
| **20-Phase Stability (Bare PLA, `15%`)** | `20/20` (`min +4.69 mm`) | **`20/20 STABLE` (`min +4.94 mm`)** | **`+0.25 mm` better!** Mean `22.71 mm` |
| **20-Phase Stability (`+320.4 g` RC, `15%`)** | `20/20` (`min +6.37 mm`) | **`20/20 STABLE` (`min +6.50 mm`)** | **`+0.13 mm` better!** Mean `24.16 mm` (`max_lift = 25.45 mm`) |
| **Stance Velocity `dX` (`f=00..15`)** | `-3.0000` to `-3.0000 mm/f` | **`-3.0000` to `-3.0000 mm/f`** | Exact constant linear sweep (`stance_dx = -45.00 mm`, `swing_dx = +46.26 mm`, `0.0000 mm` stance air) |
| **Forearm Sway / Late-Stance Toe-Off** | `±7.00°` / `+7.40°` | **`±7.00°` (`14.00°` p2p) / `+7.40°`** | Preserved cleanly alongside `10/24` double-support frames |
| **Pleo Head-Look Micro-Yaw (24f)** | `0.00°` *(static)* | **`±3.00°` (`6.00°` p2p)** | Smooth inquisitive yaw layered cleanly; skull pitch `0.54°` p2p, roll `5.16°` p2p, Z-bob `3.30 mm` |
| **Side-View Gear Concealment (`+Y`)** | Exposed (`0%` hidden) | **`97.17%` bull / `94.74%` pinion** | **100% of gear teeth & OD concealed** (only `Ø8.2` / `Ø6.2 mm` shaft bores open!) |

---

## Brutal Visual & Mechanical Critique (`v9.0` vs `v8.3`)

### 1. Side-View Gear Concealment — **PASS (Transformative Upgrade)**
Comparing `outputs/trex_v9_0_pleo_shrouded/trex_v9_0_preview.png` side-by-side with `outputs/trex_v8_3_museum_fluid/trex_v8_3_preview.png`, the visual improvement at the hip is unmistakable: the protruding amber gears that dominated `v8.3`'s side profile are **100% concealed** behind `14_pelvic_haunch_shrouds.stl`. Our independent 2D X-Z projection occlusion test confirms **`97.17%`** of `bull_gear_l` vertices and **`94.74%`** of `pinion_gear_l` vertices are occluded from the side view — the remaining `2.83%` / `5.26%` are strictly the open `Ø8.2 mm` hip axle and `Ø6.2 mm` pinion shaft center bores. The dual-panel preview also cleanly fixes `v8.3`'s matplotlib tofu boxes (`□`).

### 2. Pelvic Haunch Shroud Organic Quality — **GOOD, BUT STILL READS AS A FLAT EXTRUDED MULTI-CIRCLE SLAB**
Inspecting both the left panel of `trex_v9_0_preview.png` and `build_v9_0_pelvic_haunch_shroud()` (`worker_ralph/cad/build_trex_v9_0_pleo_shrouded.py:328-402`):
- **Flat outer slab + sharp `90°` perimeter edges:** `outer_shell` is a uniform `5.0 mm` flat extrusion (`|Y| = [89.0, 94.0]`) formed by unioning 5 cylinders (`hip_dome`, `dorsal_crest`, `pinion_belly`, `mid_taper`, `tail_root`) and 3 rotated boxes. In 3/4 and side lighting, the outer face is completely flat with hard `90°` corners and subtle scalloped "peanut" dimples between the circular lobes — rather than Pleo's softly domed, compound-curved organic haunch.
- **Exposed orange upper pushrod below the hip:** While the gears are gone, the bright-orange diagonal `upper_pushrod` and `knee_bellcrank` still cut across the front of the hip/thigh boundary. Contouring the outer shroud with a **`45°` multi-step domed bevel** (still `0.00%` OH when printed flat!) and a smooth spline/convex-hull silhouette will dramatically elevate the collector-grade finish.

### 3. Lower Leg Visual Balance — **NOTICEABLE "STICK-LEG" CONTRAST BELOW THE BEEFY THIGH**
Because `07_thighs_pair.stl` now has a meaty `+10 mm` quadriceps & caudofemoralis drumstick profile and the hip is fully shrouded, the lower leg (`08_tibia_metatarsus_pair.stl` + `09_c07arex_linkages_plate.stl`) now looks **disproportionately thin and mechanical** in the side profile! The narrow straight grey tibia sits parallel to the bright-yellow Z-shin links and red heel rocker, visually splitting the dinosaur into an organic upper body and a wireframe lower leg. Adding a **sculpted gastrocnemius calf-muscle fairing** on the upper/front `tibia` (shaped in the X-Z print plane to keep **`0.00%` OH / `100%` DFM** and `≥0.8 mm` Y-clearance from the `@c07arex` yellow parallel link) will unify the entire leg into a living *T. rex* silhouette.

### 4. `m = 1.35 mm` (`Z=12 / Z=24`) Gear Tooth Root Strength & `24.3 mm` CD Clearance — **SAFE FOR WALKING, BUT STALL-LIMITED (`SF = 0.37×`)**
Independent mechanical verification on `13_hip_gears.stl` (`m = 1.35 mm`, `Z = 12/24`, `CD = 24.30 mm`, face width `b = 6.0 mm`, backlash `0.24 mm`, `0.4 mm` P1S nozzle):
- **Printability & Rim Walls (PASS):** Pitch tooth thickness is **`1.88 mm` (`4.70×` nozzle width)**, printing cleanly with continuous perimeters. Pinion root-to-bore rim is **`3.31 mm`** (plus `Ø11.4 × 4.0 mm` inboard hub); bull root-to-bolt rim is **`5.91 mm`**.
- **Chassis & `DS3218MG` Clearance at `24.3 mm` CD (100% COLLISION-FREE):** `DS3218MG` body spans `X ∈ [-66.80, -25.80]`, leaving **`3.00 mm`** solid wall to the rear tie-rod bore (`X = -71.5`), **`4.80 mm`** wall to `rear_wire_bay` (`X_min = -21.00`), and **`9.70 mm`** wall to the `hip_axle` bore (`X_min = -16.10`). All `9` negative cutters (`36` pairs) have **`0.000000 mm³`** overlap.
- **Lewis Bending Stress (`Z=12` pinion, `Y = 0.245`, `r_pitch = 8.10 mm`, `b = 6.0 mm`):**
  - **Normal Walking Load (`0.30 N·m` at pinion / `0.60 N·m` at hip, `F_t = 37.0 N`):** `σ = 18.7 MPa` → **`SF = 2.41×` in PLA+ (`45 MPa` XY) / `2.04×` in PETG (`38 MPa` XY)** — **plenty strong for smooth walking!**
  - **Locked-Rotor `DS3218MG` Stall (`20 kg·cm @ 6.0V` = `1.96 N·m`, `F_t = 242.1 N`):** `σ = 122.0 MPa` → **`SF = 0.37×` in PLA+ / `0.31×` in PETG** (`0.34× / 0.29×` at `6.8V`). Because `Z=12` is below the `17T` standard `20°` involute undercut threshold and `b = 6.0 mm` is narrow, a hard obstacle stall **will shear a pinion tooth** (acting as a sacrificial mechanical fuse). Widening gear face width `b` from **`6.0 → 7.5 mm`** inside the existing `8.5 mm` shroud skirt cavity (or adding `+0.30` profile shift on the `12T` pinion) + enforcing DX8 travel limits in `v9.1` will add `+35–50%` tooth-root margin!

---

## 200-Rule Score Breakdown (`97.0 / 100`)

| Section | Score | Delta vs `v8.3` | Key Independently Verified Evidence |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | `0.0` | 100% original parametric `manifold3d` Python build (`build_trex_v9_0_pleo_shrouded.py`); preserves `v8.3` untouched. (`-0.5`: final licensing/listing metadata pending.) |
| 2. Buyer Appeal & Demographic Fit | **10.0 / 10** | `0.0` | Concealed side gears (`97.17%` / `94.74%` occluded), beefy muscular drumstick thighs, Pleo tendon spine, and `±3.0°` inquisitive head-look yaw markedly elevate collector realism. |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | `0.0` | **`15/15` printable STLs (`53/53` shells) + `51`-comp assembled showcase (`108,714` tris)** independently confirmed `WT=True`, `WC=True`, `0` voids, `0` floating shells, `0.000000 mm³` neg & 7-phase pos collisions, `0.000000 mm` closure error. |
| 4. Bambu Lab P1S Build Volume & Orientation | **10.0 / 10** | `0.0` | **`15/15` `≤200.40 mm`**, `min_bed = 158.9 mm²`, `tot_bed = 48,121.8 mm²`, `0.0000 g` mass drift (`769.77 g`, `45.14 h`). |
| 5. Structural Strength, Walls & Overhangs | **10.0 / 10** | `0.0` | **`13/15` plates at `100.0%` DFM!** `14_pelvic_haunch_shrouds` & `13_hip_gears` at `0.00%` OH; `07_thighs_pair` at `2.69%` OH; `05_torso_ribs` improved `6.71% → 6.52%`; `04_chassis_core` improved `15.10% → 15.01%`. *(Watch item: `m=1.35` pinion stall SF `0.37×`.)* |
| 6. Tolerances, Joints & Fasteners | **10.0 / 10** | `0.0` | Independently verified **`47/47` raycast-OPEN bores** via `dfm_engine.raycast_through_bore` (all `39` baseline bores + `8` new `Ø2.4 mm` Pleo neck/tail tendon channels). |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | `0.0` | `$15.40` PLA (`769.77 g`); clean multi-plate color separation (`09`, `13`, `14` flagged for 5-wall PETG/PLA+). (`-1.0`: no `v9.0` `.3MF` plates exported yet.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **10.0 / 10** | `0.0` | **`20/20` STABLE** (`+4.94 mm` bare / `+6.50 mm` RC — both improved over `v8.3`!), exact `-3.0000 mm/f` zero-skate, `0.0000 mm` air, `±7.0°` forearm sway, `+7.40°` toe-off, `6.00°` p2p Pleo head-look yaw, `3.30 mm` skull Z-bob. |
| 9. Visual Verification, Renders & Documentation | **9.5 / 10** | `0.0` | Crisp dual-panel `trex_v9_0_preview.png` (tofu boxes fixed!) & `0.0000 g` drift `metrics.json`. (`-0.5`: stale `27.0 mm CD` in `metrics.json` `honest_note` & stale `m=1.25 / 22.5 mm CD` docstrings in `build_trex_v9_0_pleo_shrouded.py`; `main.py`, `INDEX.md`, `TRACKER.md`, and `dashboard/index.html` still at `v8.3`.) |
| 10. Continuous Improvement, Tracking & Test Evidence | **9.0 / 10** | `0.0` | Zero-regression Pleo evolution solving the exposed-gear critique cleanly. (`-1.0`: **`UNTESTED` physically** — zero printed plates in `idea-to-print/07_track/TRACKER.md`.) |
| **TOTAL** | **`97.0 / 100`** | **`0.0 pt`** | **Verdict: `REVISE` (`UNTESTED` — Ready for Wave 4 `v9.1` Polish, `.3MF` Export & Physical Bench Prints)** |

---

## Independent DFM Audit — All 15 Printable Plates (`dfm_engine.py`)

*Independently executed directly on `outputs/trex_v9_0_pleo_shrouded/*.stl` via `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT / WC | Comps | Voids / Float | Max Dim (`mm`) | Min Comp Bed (`mm²`) | Total Bed (`mm²`) | `>45°` OH | `>60°` OH | DFM | Mass (`g`) | Drift (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v9_0_00_coupon_varABC.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `96.00` | `3,456.0` | `3,456.0` | `0.76%` | `0.45%` | **`100.0%`** | `17.26` | `0.0000` | `1.03` |
| `trex_v9_0_01_skull_upper.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `126.62` | `664.4` | `664.4` | `8.19%` | `5.58%` | **`100.0%`** | `63.16` | `0.0000` | `4.02` |
| `trex_v9_0_02_jaw_lower.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `105.18` | `1,936.1` | `1,936.1` | `9.14%` | `5.05%` | **`100.0%`** | `22.21` | `0.0000` | `1.33` |
| `trex_v9_0_03_neck_pack.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `128.27` | `220.8` | `960.0` | `15.98%` | `11.97%` | `83.3%` | `52.13` | `0.0000` | `3.16` |
| `trex_v9_0_04_chassis_core.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `170.00` | `1,728.5` | `1,728.5` | `15.01%` | `13.85%` | `83.3%` | `216.67` | `0.0000` | `12.40` |
| `trex_v9_0_05_torso_ribs_L_R.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `183.74` | `322.7` | `1,429.1` | **`6.52%`** | `6.42%` | **`100.0%`** | `75.29` | `0.0000` | `4.41` |
| `trex_v9_0_06_forearms_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `90.78` | `258.6` | `517.3` | `5.28%` | `3.79%` | **`100.0%`** | `4.27` | `0.0000` | `0.29` |
| `trex_v9_0_07_thighs_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `124.40` | `2,769.3` | `5,538.5` | **`2.69%`** | `2.69%` | **`100.0%`** | `36.75` | `0.0000` | `2.10` |
| `trex_v9_0_08_tibia_metatarsus_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `136.50` | `480.5` | `2,766.0` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `13.53` | `0.0000` | `0.78` |
| `trex_v9_0_09_c07arex_linkages_plate.stl` | ✅ / ✅ | `13/13` | `0 / 0` | `182.67` | `174.6` | `5,702.6` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `24.33` | `0.0000` | `1.37` |
| `trex_v9_0_10_feet_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `126.66` | `821.0` | `6,062.1` | `2.40%` | `1.45%` | **`100.0%`** | `42.26` | `0.0000` | `2.49` |
| `trex_v9_0_11_tail_segments.stl` | ✅ / ✅ | `11/11` | `0 / 0` | `198.04` | `161.0` | `2,905.8` | `8.17%` | `5.45%` | **`100.0%`** | `110.95` | `0.0000` | `6.35` |
| `trex_v9_0_12_belly_tray.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `122.00` | `5,980.9` | `5,980.9` | `2.14%` | `2.14%` | **`100.0%`** | `30.53` | `0.0000` | `1.77` |
| `trex_v9_0_13_hip_gears.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `79.91` | `158.9` | `1,735.5` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `11.42` | `0.0000` | `0.68` |
| `trex_v9_0_14_pelvic_haunch_shrouds.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `200.40` | `3,369.5` | `6,739.0` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `49.01` | `0.0000` | `2.96` |
| **TOTAL (15 Plates)** | **15/15** | **53/53** | **`0 / 0`** | **All `≤200.40`** | **All `≥158.9`** | **`48,121.8`** | *2 warn* | *Tree sup.* | **`13 @ 100%`** | **`769.77 g`** | **`0.0000 g`** | **`45.14 h`** |

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all `15` plates + assembled showcase watertight & winding-consistent, `0` sealed voids, `0` floating shells, all `≤200.40 mm`, `0.000000 mm³` neg & 7-phase pos collision, `0.000000 mm` closure error, `47/47` OPEN bores, `20/20` STABLE with `+6.50 mm` min RC margin, zero IP violations).
- **Active Warnings (Block `SHIP` Until Resolved):**
  - **`DN-06` / `DO-06` (Targeted):** `03_neck_pack.stl` (`15.98%` OH45) and `04_chassis_core.stl` (`15.01%` OH45) require **Tree Auto + White Support PLA interface (`0 mm` top Z)** in Bambu Studio.
  - **`DN-13` / `DO-13` (`.3MF` Pending):** No pre-painted Bambu Studio `.3MF` plates exported for `v9.0` yet.
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** Zero physical prints logged in `idea-to-print/07_track/TRACKER.md`. Verdict MUST remain **`REVISE` (`UNTESTED`)**.

---

## Top 4 Wave 4 (`v9.1`) Pleo Realism & Sleek-Leg Polish Targets

1. **Sculpted Gastrocnemius Calf Muscle Fairing (`08_tibia_metatarsus_pair.stl`):** Add an organic tapered calf-muscle contour along the anterior/posterior upper tibia (profiled cleanly in the X-Z bed plane to hold **`0.00%` OH / `100%` DFM** and `≥0.8 mm` Y-clearance from the `@c07arex` yellow parallel link) so the lower leg matches the beefy muscular thigh instead of reading as a stick-thin strut.
2. **Smooth 3D-Beveled Pleo Pelvic Haunch Contour (`14_pelvic_haunch_shrouds.stl`):** Replace the scalloped 5-cylinder+3-box flat slab with a continuous spline/convex-blended iliac haunch silhouette featuring a **`45°` stepped outer dome bevel** (still `0.00%` OH / `100%` DFM when printed flat) so the hip catches light like a sculpted Pleo haunch from both side and 3/4 views.
3. **Stronger `m=1.35` Hip Gear Face Width (`b = 6.0 → 7.5 mm`) + Profile-Shifted `12T` Pinion (`13_hip_gears.stl`):** Increase gear face width to **`7.5 mm`** inside the `8.5 mm` shroud skirt pocket (keeping `≥1.0 mm` axial clearance) and add positive profile shift (`x = +0.30`) on the `12T` pinion to eliminate involute undercut, raising walking SF to **`>3.0×`** and stall margin by **`+35–50%`** in 5-wall PETG/PLA+.
4. **Metadata Hygiene + `.3MF` Plate Export + Studio Sync:** Fix the stale `27.0 mm CD` (`honest_note`) and `m=1.25 / 22.5 mm CD` docstrings in `build_trex_v9_0_pleo_shrouded.py`, export multi-color Bambu `.3MF` plates, and wire `v9.1` into `product_studio/app/main.py`, `designs/INDEX.md`, `TRACKER.md`, and `dashboard/index.html`.

---

## Mandatory Post-Loop Report

- **What I Need / Wish I Had:** Physical print & caliper feedback from the `4.0 h` bench fit pack (`00_coupon_varABC`, `08_tibia_metatarsus_pair`, `09_c07arex_linkages_plate`, `13_hip_gears`, `14_pelvic_haunch_shrouds`) logged in `idea-to-print/07_track/TRACKER.md` to verify `m=1.35` gear mesh backlash (`0.24 mm`), `608ZZ` press-fit in the new shroud, and `Ø2.4 mm` Pleo tendon channel clearance on real P1S PLA+/PETG.
- **Anything Running Wrong or Out of Sync:**
  - `outputs/trex_v9_0_pleo_shrouded/trex_v9_0_metrics.json` (`drivetrain_status.honest_note`) still says `exact 27.0 mm CD` instead of `24.3 mm CD`, and `pleo_upgrades.expressive_motion` says `±2.0 deg` yaw while actual telemetry is `±3.00 deg` (`6.00 deg` p2p).
  - `worker_ralph/cad/build_trex_v9_0_pleo_shrouded.py` docstrings (lines 191–342) still reference `m=1.25 mm` / `22.5 mm CD` / `Ø32.4 / Ø17.4 mm` even though the active CAD constants and STLs are `m=1.35 mm` / `24.3 mm CD` / `Ø34.97 / Ø18.77 mm`.
  - `product_studio/app/main.py:2128` still imports `build_trex_v8_3_museum_fluid`, and `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html` remain at `v8.3` — left strictly to Producer & Website lanes.
