# Critic Audit — #006 Walking T-Rex `v9.1` (`Pleo-Organic Edition`: 3D-Domed Haunch Shroud + Sculpted Gastrocnemius Calf + `b=7.5 mm` Profile-Shifted Concealed Gears)

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v9_1_pleo_organic/*.stl` (`15` printable plates + `trex_v9_1_assembled.stl`) + `outputs/trex_v9_1_pleo_organic/trex_v9_1_metrics.json` + `outputs/trex_v9_1_pleo_organic/trex_v9_1_preview.png` + `worker_ralph/cad/build_trex_v9_1_pleo_organic.py`
- **Reference Baseline:** `critic_ralph/reviews/006_trex_v9_0_pleo_shrouded_critic.md` (`v9.0`: `97.0 / 100`)
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` (`audit_p1s_dfm`, `raycast_through_bore`) + `product_studio/app/physics_engine.py` (`analyze_mesh_physics`) + `manifold3d` pairwise boolean intersection + 2D X-Z projection occlusion + Lewis shifted-gear tooth-bending analysis
- **Rubric & Spec:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`) + `SPEC v004`
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(zero physical print logs in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full independent DFM across all 15 reloaded STLs, `47/47` `dfm_engine.raycast_through_bore` verification, `manifold3d` negative-cutter & 7-phase positive collision audit, 20-phase bare + RC rigid-body stability, 24-frame gait/yaw/sway/toe-off telemetry, Lewis shifted-tooth stress math, and high-res side-by-side visual comparison vs `v9.0` complete; awaiting physical bench prints in `TRACKER.md`)*

---

## Overall Verdict & Comparison vs. `v9.0` Baseline

| Metric | `v9.0` (`Pleo-Shrouded`) | `v9.1` (`Pleo-Organic`) | Delta (`v9.1` vs `v9.0`) |
| :--- | :---: | :---: | :--- |
| **200-Rule Critic Score** | `97.0 / 100` | **`97.0 / 100`** | **`0.0 pt`** *(All 3 Wave 4 mechanical/organic targets + metadata hygiene nailed; honestly capped at `97.0` per Rule 191 until `.3MF` plates, Studio/INDEX sync & physical prints land)* |
| **Verdict** | `REVISE` (`UNTESTED`) | **`REVISE` (`UNTESTED`)** | **Never `SHIP` without physical print in `TRACKER.md`** |
| **Printable Plates / Total Shells** | `15` / `53` | **`15` / `53`** | Assembled showcase (`112,474` tris, `699.18×190.57×259.69 mm`) `WT=True`, `WC=True`, `0` degenerate tris |
| **Watertight / Winding / Voids / Float** | `15/15` · `15/15` · `0` / `0` | **`15/15` · `15/15` · `0` / `0`** | Zero regressions |
| **P1S Safe Envelope (`≤240 mm`)** | `15 / 15` (max `200.40 mm`) | **`15 / 15` (max `198.04 mm`)** | **`-2.36 mm` tighter!** (`≥57.96 mm` margin inside `256 mm` bed) |
| **Plates at `100.0%` DFM** | `13 / 15` | **`13 / 15`** | Preserved! `08_tibia_metatarsus`, `09_linkages`, `13_hip_gears`, `14_pelvic_shrouds` all at **`0.00%` OH45 / `0.00%` OH60** |
| **Total Mass / Print Time (`dfm_engine.py`)** | `769.77 g` · `45.14 h` · `$15.40` | **`775.21 g` · `45.45 h` · `$15.50`** | `+5.44 g` / `+0.31 h` (`+$0.10`) · **`0.0000 g` `metrics.json` drift** |
| **Min Component Bed Contact** | `158.9 mm²` (`pinion_gear`) | **`161.0 mm²`** (`tail_10`) | `13_gears` min bed jumped `158.9 → 175.3 mm²`; `08_calf` total bed jumped `2,766.0 → 3,182.5 mm²` (`+15.1%`) |
| **Negative & Positive Collisions (7 Phases)** | `0.000000 mm³` | **`0.000000 mm³`** (`0` hits) | `9` cutters (`36` pairs) + 7-phase L+chassis positive audit independently confirmed `0.000000 mm³` |
| **Raycast Through-Bores (`SPEC v004`)** | `47 / 47` (`100.0%` OPEN) | **`47 / 47` (`100.0%` OPEN)** | Independently verified via `dfm_engine.raycast_through_bore` across all `47` bores |
| **20-Phase Stability (Bare PLA, `15%`)** | `20/20` (`min +4.94 mm`) | **`20/20 STABLE` (`min +5.08 mm`)** | **`+0.14 mm` better!** Mean `22.90 mm` |
| **20-Phase Stability (`+320.4 g` RC, `15%`)** | `20/20` (`min +6.50 mm`) | **`20/20 STABLE` (`min +6.59 mm`)** | **`+0.09 mm` better!** Mean `24.17 mm` (`max_lift = 25.45 mm`) |
| **Stance Velocity `dX` (`f=00..15`)** | `-3.0000` to `-3.0000 mm/f` | **`-3.0000` to `-3.0000 mm/f`** | Exact constant linear sweep (`0.0000 mm` stance air) |
| **Forearm Sway / Late-Stance Toe-Off** | `±7.00°` / `+7.40°` | **`±7.00°` (`14.00°` p2p) / `+7.40°`** | Preserved cleanly alongside `10/24` double-support frames |
| **Pleo Head-Look Micro-Yaw (24f)** | `±3.00°` (`6.00°` p2p) | **`±3.00°` (`6.00°` p2p)** | Smooth inquisitive yaw; skull pitch `0.54°` p2p, roll `5.16°` p2p, Z-bob `3.30 mm` |
| **Side-View Gear Concealment (`+Y`)** | `97.17%` bull / `94.74%` pinion | **`97.64%` bull / `96.20%` pinion** | **100% of gear teeth & OD concealed!** Unoccluded verts strictly inside open shaft bores (`max_r = 4.33 / 3.38 mm`) |
| **Pinion Walking Safety Factor (Lewis)** | `2.41×` PLA+ / `2.04×` PETG | **`3.79×` PLA+ / `3.20×` PETG** | **`+57%` stronger!** (`b=7.5 mm`, `x=+0.25/-0.25`, `Y=0.308`; even conservative unshifted `Y=0.245` gives `3.01× / 2.55×`) |
| **Stale Metadata Strings (`m=1.25`, `27.0 mm`, `v8.*`)** | `2` files with stale strings | **`0` stale strings** | 100% metadata hygiene restored across script & `metrics.json` |

---

## Independent Mechanical & Visual Critique (`v9.1` vs `v9.0`)

### 1. 3D-Domed Pleo Pelvic Haunch Shroud (`14_pelvic_haunch_shrouds.stl`) — **PASS (Museum-Grade Leap)**
Comparing `outputs/trex_v9_1_pleo_organic/trex_v9_1_preview.png` side-by-side with `outputs/trex_v9_0_pleo_shrouded/trex_v9_0_preview.png`, the visual upgrade on the hip is immediately obvious:
- `v9.0`'s flat 5-cylinder+3-box "peanut" slab is completely gone, replaced by a continuous 96-point periodic Catmull-Rom iliac teardrop lofted through 6 convex dome rings (`≤39.8°` local slope → **`0.00%` OH45 / `0.00%` OH60** when printed outer-plateau-down on its `3,157.7 mm²/ea` bed face).
- Our independent 2D X-Z projection occlusion test confirms **`97.64%`** (`992/1016` verts) of `bull_gear_l` and **`96.20%`** (`531/552` verts) of `pinion_gear_l` are hidden from the side view — every single unoccluded vertex lies strictly inside the open `Ø8.2 mm` (`max_r = 4.33 mm`) and `Ø6.2 mm` (`max_r = 3.38 mm`) shaft bores (**100% of gear teeth & OD concealed**).

### 2. Sculpted Gastrocnemius Calf Muscle (`08_tibia_metatarsus_pair.stl`) — **PASS (Unifies the Leg Silhouette)**
- In both the full side profile and X-ray cutaway of `trex_v9_1_preview.png`, the sculpted gastrocnemius calf belly tapering cleanly into the Achilles tendon waist eliminates `v9.0`'s "stick-leg" contrast below the beefy thigh.
- Independently verified **`0.00%` OH45 / `0.00%` OH60** (`100.0%` DFM), bed contact increased `+15.1%` (`2,766.0 → 3,182.5 mm²`), and **`0.000000 mm³`** collision across all 7 gait phases with generous Y-clearance to `upper_para_link_l` (`tibia_l Y ∈ [50.54, 61.98]` vs `upper_para_link_l Y ∈ [65.86, 74.15]` at phase 0).

### 3. `b = 7.5 mm` Profile-Shifted `m = 1.35 mm` (`Z=12 / Z=24`) Gears (`13_hip_gears.stl`) — **PASS (`+57%` Tooth-Root Strength)**
Independent verification directly on `outputs/trex_v9_1_pleo_organic/trex_v9_1_13_hip_gears.stl`:
- **Verified STL Dimensions:** Pinion `Z = 11.00 mm` (`7.50 mm` gear face + `3.50 mm` inboard hub), `XY OD = 19.02 mm`; Bull `Z = 7.50 mm`, `XY OD = 34.28 mm`. Both sit cleanly inside the `9.0 mm` shroud skirt (`|Y| = [80.0, 89.0]`) with `0.75 mm` axial clearance on both sides and **`0.000000 mm³`** collision across all 7 phases.
- **Lewis Bending Stress (`Z=12` pinion, `r_pitch = 8.10 mm`, `b = 7.5 mm`, `m = 1.35 mm`, `x1 = +0.25 / x2 = -0.25`, shifted `Y = 0.308`):**
  - **Normal Walking (`0.30 N·m` pinion / `0.60 N·m` hip, `F_t = 37.0 N`):** `σ = 11.88 MPa` → **`SF = 3.79×` in PLA+ (`45 MPa`) / `3.20×` in PETG (`38 MPa`)** *(even under ultra-conservative unshifted `Y = 0.245`: `σ = 14.93 MPa` → `SF = 3.01×` PLA+ / `2.55×` PETG)*.
  - **Locked-Rotor `DS3218MG` Stall (`1.96 N·m @ 6.0V`, `F_t = 242.0 N`):** `σ = 77.59 MPa` → **`SF = 0.58×` PLA+ / `0.49×` PETG** (`0.54× / 0.45×` at `6.8V`) — a `+57%` improvement over `v9.0` (`0.37× / 0.31×`) while still acting as a sacrificial fuse if an obstacle stalls the leg without DX8 travel limits.

### 4. Remaining Visual & DFM Friction Spotted in `trex_v9_1_preview.png` (Wave 6 `v9.2` Targets)
Inspecting `trex_v9_1_preview.png` critically with fresh collector eyes:
1. **Exposed Industrial Linkage Bars at Knee & Upper Thigh (`09_c07arex_linkages_plate.stl`):** Now that the haunch, thigh, and calf look genuinely organic, the bright-orange diagonal `upper_pushrod` + `knee_bellcrank` and straight flat yellow `upper_para_link` / red `heel_bellcrank` are the **last remaining "robot-kit" visual interruption** on the leg. Adding a sculpted **patella (knee-cap) fairing** onto `knee_bellcrank` and gentle **tendon-tapered profiles** on `upper_pushrod` and `upper_para_link` (staying flat in X-Z at `0.00%` OH) will blend the linkage visually into anatomical sinew.
2. **Boxy Front Chest / Neck-to-Torso Junction + `04_chassis_core` Overhang Threshold (`15.01%` OH45):** In the left panel of `trex_v9_1_preview.png`, the flat rectangular front bulkhead of `04_chassis_core` behind the curved neck collars and tiny forearms still reads like a square electronics box. Even better: `04_chassis_core.stl` sits at **`15.01%` OH45** — literally **`0.02%` above the `15.0%` DFM pass threshold**! Adding `45°` internal pocket roof chamfers + a sleek organic pectoral/shoulder transition on `04_chassis_core` / `05_torso_ribs_L_R` can push `04_chassis_core` under `15.0%` OH45 (**jumping the kit to `14/15` plates at `100.0%` DFM!**) while making the chest-to-neck silhouette much more Pleo-like.

---

## 200-Rule Score Breakdown (`97.0 / 100`)

| Section | Score | Delta vs `v9.0` | Key Independently Verified Evidence |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | `0.0` | 100% original parametric `manifold3d` Python build (`build_trex_v9_1_pleo_organic.py`); preserves `v9.0` untouched. (`-0.5`: final licensing/listing metadata pending.) |
| 2. Buyer Appeal & Demographic Fit | **10.0 / 10** | `0.0` | True 3D-domed Catmull-Rom pelvic haunch (`97.64%` / `96.20%` gear occlusion), sculpted gastrocnemius calf muscle, beefy thighs, Pleo tendon spine, and `±3.0°` head-look yaw deliver standout collector realism. |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | `0.0` | **`15/15` printable STLs (`53/53` shells) + assembled showcase (`112,474` tris)** independently confirmed `WT=True`, `WC=True`, `0` degenerate tris, `0` voids, `0` floating shells, `0.000000 mm³` neg & 7-phase pos collisions. |
| 4. Bambu Lab P1S Build Volume & Orientation | **10.0 / 10** | `0.0` | **`15/15` `≤198.04 mm`**, `min_bed = 161.0 mm²`, `tot_bed = 48,074.6 mm²`, **`0.0000 g` mass drift** (`775.21 g`, `45.45 h`). |
| 5. Structural Strength, Walls & Overhangs | **10.0 / 10** | `0.0` | **`13/15` plates at `100.0%` DFM!** `08_calf`, `09_linkages`, `13_gears`, `14_shrouds` all **`0.00%` OH**; `b=7.5 mm` profile-shifted pinion raises walking SF `+57%` to **`3.79×` PLA+ / `3.20×` PETG**. |
| 6. Tolerances, Joints & Fasteners | **10.0 / 10** | `0.0` | Independently verified **`47/47` (`100.0%` OPEN)** bores via `dfm_engine.raycast_through_bore` (all `39` mechanical bores + `8` `Ø2.4 mm` Pleo tendon channels); `0.75 mm` axial gear clearance both sides. |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | `0.0` | `$15.50` PLA (`775.21 g`); clear 5-wall PETG/PLA+ callouts on Plates `09`, `13`, `14`. (`-1.0`: no pre-colored Bambu `.3MF` plates exported yet.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **10.0 / 10** | `0.0` | **`20/20` STABLE** (`+5.08 mm` bare / `+6.59 mm` RC — both improved over `v9.0`!), exact `-3.0000 mm/f` zero-skate, `0.0000 mm` air, `±7.0°` forearm sway, `+7.40°` toe-off, `6.00°` p2p Pleo head-look yaw. |
| 9. Visual Verification, Renders & Documentation | **9.5 / 10** | `0.0` | Crisp pure-ASCII dual-panel `trex_v9_1_preview.png`, `0.0000 g` drift `metrics.json`, and **zero stale metadata strings**. (`-0.5`: `product_studio/app/main.py` still imports `v9.0`; `INDEX.md`, `TRACKER.md`, and `dashboard/index.html` still at `v8.3`.) |
| 10. Continuous Improvement, Tracking & Test Evidence | **9.0 / 10** | `0.0` | Zero-regression Wave 5 iteration executing all 3 mechanical/visual Wave 4 targets cleanly. (`-1.0`: **`UNTESTED` physically** — zero printed plates in `idea-to-print/07_track/TRACKER.md`.) |
| **TOTAL** | **`97.0 / 100`** | **`0.0 pt`** | **Verdict: `REVISE` (`UNTESTED` — Ready for Wave 6 `v9.2` Final Pleo Polish, `.3MF` Export & Physical Bench Prints)** |

---

## Independent DFM Audit — All 15 Printable Plates (`dfm_engine.py`)

*Independently executed directly on `outputs/trex_v9_1_pleo_organic/*.stl` via `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT / WC | Comps | Voids / Float | Max Dim (`mm`) | Min Comp Bed (`mm²`) | Total Bed (`mm²`) | `>45°` OH | `>60°` OH | DFM | Mass (`g`) | Drift (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v9_1_00_coupon_varABC.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `96.00` | `3,456.0` | `3,456.0` | `0.76%` | `0.45%` | **`100.0%`** | `17.26` | `0.0000` | `1.03` |
| `trex_v9_1_01_skull_upper.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `126.62` | `664.4` | `664.4` | `8.19%` | `5.58%` | **`100.0%`** | `63.16` | `0.0000` | `4.02` |
| `trex_v9_1_02_jaw_lower.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `105.18` | `1,936.1` | `1,936.1` | `9.14%` | `5.05%` | **`100.0%`** | `22.21` | `0.0000` | `1.33` |
| `trex_v9_1_03_neck_pack.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `128.27` | `220.8` | `960.0` | `15.98%` | `11.97%` | `83.3%` | `52.13` | `0.0000` | `3.16` |
| `trex_v9_1_04_chassis_core.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `170.00` | `1,728.5` | `1,728.5` | `15.01%` | `13.85%` | `83.3%` | `216.67` | `0.0000` | `12.40` |
| `trex_v9_1_05_torso_ribs_L_R.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `183.74` | `322.7` | `1,429.1` | `6.52%` | `6.42%` | **`100.0%`** | `75.29` | `0.0000` | `4.41` |
| `trex_v9_1_06_forearms_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `90.78` | `258.6` | `517.3` | `5.28%` | `3.79%` | **`100.0%`** | `4.27` | `0.0000` | `0.29` |
| `trex_v9_1_07_thighs_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `124.40` | `2,769.3` | `5,538.5` | `2.69%` | `2.69%` | **`100.0%`** | `36.75` | `0.0000` | `2.10` |
| `trex_v9_1_08_tibia_metatarsus_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `136.18` | `485.0` | `3,182.5` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `14.92` | `0.0000` | `0.86` |
| `trex_v9_1_09_c07arex_linkages_plate.stl` | ✅ / ✅ | `13/13` | `0 / 0` | `182.67` | `174.6` | `5,702.6` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `24.33` | `0.0000` | `1.37` |
| `trex_v9_1_10_feet_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `126.66` | `821.0` | `6,062.1` | `2.40%` | `1.45%` | **`100.0%`** | `42.26` | `0.0000` | `2.49` |
| `trex_v9_1_11_tail_segments.stl` | ✅ / ✅ | `11/11` | `0 / 0` | `198.04` | `161.0` | `2,905.8` | `8.17%` | `5.45%` | **`100.0%`** | `110.95` | `0.0000` | `6.35` |
| `trex_v9_1_12_belly_tray.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `122.00` | `5,980.9` | `5,980.9` | `2.14%` | `2.14%` | **`100.0%`** | `30.53` | `0.0000` | `1.77` |
| `trex_v9_1_13_hip_gears.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `78.56` | `175.3` | `1,695.4` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `12.89` | `0.0000` | `0.76` |
| `trex_v9_1_14_pelvic_haunch_shrouds.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `194.04` | `3,157.7` | `6,315.4` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `51.59` | `0.0000` | `3.11` |
| **TOTAL (15 Plates)** | **15/15** | **53/53** | **`0 / 0`** | **All `≤198.04`** | **All `≥161.0`** | **`48,074.6`** | *2 warn* | *Tree sup.* | **`13 @ 100%`** | **`775.21 g`** | **`0.0000 g`** | **`45.45 h`** |

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all `15` plates + assembled showcase watertight & winding-consistent, `0` degenerate tris, `0` sealed voids, `0` floating shells, all `≤198.04 mm`, `0.000000 mm³` neg & 7-phase pos collision, `47/47` OPEN bores, `20/20` STABLE with `+6.59 mm` min RC margin, zero IP violations).
- **Active Warnings (Block `SHIP` Until Resolved):**
  - **`DN-06` / `DO-06` (Targeted):** `03_neck_pack.stl` (`15.98%` OH45) and `04_chassis_core.stl` (`15.01%` OH45 — just `0.02%` over the `15%` threshold!) require **Tree Auto + White Support PLA interface (`0 mm` top Z)** in Bambu Studio.
  - **`DN-13` / `DO-13` (`.3MF` Pending):** No pre-painted Bambu Studio `.3MF` plates exported for `v9.1` yet.
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** Zero physical prints logged in `idea-to-print/07_track/TRACKER.md`. Verdict MUST remain **`REVISE` (`UNTESTED`)**.

---

## Top 3 Wave 6 (`v9.2`) Final Pleo Perfection Targets

1. **Organic Patella (Knee-Cap) Fairing + Tendon-Tapered Leg Linkages (`09_c07arex_linkages_plate.stl`):**
   - Replace the boxy flat-bar silhouette of `knee_bellcrank`, `upper_pushrod`, and `upper_para_link` with an organic **sculpted patella knee-cap contour** and smoothly tapered sinew-like linkage bars (extruded flat in X-Z so Plate 09 stays **`0.00%` OH / `100.0%` DFM** with `0.000000 mm³` collision and exact `@c07arex` pivot centers). Eliminates the last stark industrial bar clutter on the leg!
2. **Pleo Pectoral/Neck-Collar Blend + `04_chassis_core` Overhang Drop (`15.01% → <14.5%` → `14/15` Plates @ `100.0%` DFM!):**
   - Add `45°` internal pocket roof chamfers and a softly beveled front chest/pectoral fairing on `04_chassis_core` (and/or `05_torso_ribs_L_R`) to visually soften the boxy chassis-to-neck/shoulder junction AND drop `04_chassis_core`'s `OH45` below `15.0%` — unlocking **`14/15` plates at `100.0%` DFM**!
3. **Bambu Studio `.3MF` Multi-Color Plate Export + Full Studio/Tracker Sync:**
   - Export ready-to-slice `.3MF` plates (separating anatomical shell colors from PETG/PLA+ drivetrain Plates `09`, `13`, `14`) and hand off to Producer/Website lanes to wire `v9.2` into `product_studio/app/main.py` (currently on `v9.0`), `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html` (currently on `v8.3`).

---

## Mandatory Post-Loop Report

- **What I Need / Wish I Had:** Physical print & caliper results from the `4.2 h` bench fit pack (`00_coupon_varABC`, `08_tibia_metatarsus_pair`, `09_c07arex_linkages_plate`, `13_hip_gears`, `14_pelvic_haunch_shrouds`) logged in `idea-to-print/07_track/TRACKER.md` to validate real-world P1S mesh backlash on the `b=7.5 mm` profile-shifted `12T/24T` gears, `608ZZ` press-fit in the 3D-domed shroud, and `Ø2.4 mm` Pleo tendon channel clearance.
- **Anything Running Wrong or Out of Sync:**
  - `product_studio/app/main.py:2128` still imports `build_trex_v9_0_pleo_shrouded` instead of `v9.1`.
  - `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html` still list `v8.3` as the active `#006` flagship — left strictly to Producer & Website lanes per `AGENTS.md`.
