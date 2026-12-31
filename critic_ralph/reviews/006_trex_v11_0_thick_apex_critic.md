# Critic Audit — #006 Walking T-Rex `v11.0` (`Thick Apex Living Edition`: Angled-In Low-Profile Hip Shroud + Longer Natural Walk/Run Stride + Realistic Sculpted *T. rex* Head + Thick Low-Belly Living Silhouette)

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v11_0_thick_apex/*.stl` (`15` printable plates + `trex_v11_0_assembled.stl`) + `outputs/trex_v11_0_thick_apex/metrics.json` + `outputs/trex_v11_0_thick_apex/trex_v11_0_preview.png` + `worker_ralph/cad/build_trex_v11_0_thick_apex.py`
- **Reference Baseline:** `critic_ralph/reviews/006_trex_v10_1_living_sculpted_critic.md` (`v10.1`: `97.0 / 100`)
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` (`audit_p1s_dfm`, `raycast_through_bore`) + `product_studio/app/physics_engine.py` (`analyze_mesh_physics`) + independent `manifold3d` pairwise boolean intersection
- **Rubric & Spec:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`) + `SPEC v004`
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(zero physical print logs in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full independent DFM across all 15 reloaded STLs + assembled showcase, `47/47` `dfm_engine.raycast_through_bore` verification, `manifold3d` 9-cutter negative & 7-phase Walk + Run positive collision audit, 20-phase bare & RC-loaded stability in BOTH Walk and Run, 24-frame loop-seam `23 → 0` continuity audit in BOTH gaits, geometric shroud/belly measurements, stale-string sweep, and high-res side-by-side visual comparison vs `v10.1` complete; awaiting physical P1S bench prints in `TRACKER.md`)*

---

## Overall Verdict & Side-by-Side Comparison (`v11.0` vs. `v10.1`)

| Metric | `v10.1` (`Living Sculpted`) | `v11.0` (`Thick Apex Living`) | Delta (`v11.0` vs. `v10.1`) |
| :--- | :---: | :---: | :--- |
| **200-Rule Critic Score** | `97.0 / 100` | **`96.5 / 100`** | **`-0.5 pt`** *(all mechanical/DFM/kinematics gates remain `10.0/10`; `-0.5 pt` in Sec 2 solely for 2 visible skull close-up CAD artifacts — flat `Z = 42 mm` cranial top shear & exposed rectangular occiput hinge slabs — ready for fast `v11.1` polish!)* |
| **Verdict** | `REVISE` (`UNTESTED`) | **`REVISE` (`UNTESTED`)** | **Never `SHIP` without physical print in `TRACKER.md`** |
| **Printable Plates / Shells** | `15` / `53` | **`15` / `53`** | Assembled showcase (`121,754` tris, `701.00 × 184.56 × 258.43 mm`) `WT=True`, `WC=True`, `0` degenerate tris; **`-6.01 mm` narrower hip width** (`190.57 → 184.56 mm`)! |
| **Watertight / Winding / Voids / Float** | `15/15` · `15/15` · `0/0` | **`15/15` · `15/15` · `0/0`** | Zero regressions (`0` degenerate tris across all 15 plates + assembled) |
| **P1S Safe Envelope (`≤240 mm`)** | `15/15` (max `198.04 mm`) | **`15/15` (max `198.04 mm`)** | `≥57.96 mm` margin inside `256 mm` bed |
| **Plates at `100.0%` DFM** | `15 / 15` (`100.0%`!) | **`15 / 15` (`100.0%`!)** | **ZERO support plates preserved** despite full head resculpt, thicker torso/belly, beefier legs, and angled-in shroud! |
| **`01_skull` / `02_jaw` `>45°` OH** | `6.86%` / `7.88%` | **`7.75%` / `9.29%`** | Both `<10%` OH (`4.52%` / `5.04%` OH60) with boxy snout, horned brows, eyeballs/eyelids, banana fangs & sculpted tongue (`+11.15 g` fuller head) |
| **`05_torso_clamshells` `>45°` OH / Bed** | `4.02%` / `280.2 mm²` | **`6.13%` / `352.4 mm²`** | `+6–8 mm` thicker flanks (`95.02 → 112.38 g`), **`+72.2 mm²` wider bed contact**, `2.21%` OH60 |
| **`12_belly_tray` `>45°` OH / Mass** | `2.14%` / `30.53 g` | **`4.56%` / `40.58 g`** | Deep low-slung gastralia belly keel (`Z_min = 121.25 mm`, **`34.09 mm` below tail base**!) |
| **`14_pelvic_haunch_shrouds` OH / `|Y|`** | `0.00%` / `94.0 mm` | **`0.00%` / `91.00 mm`** | **`-3.0 mm` hub trim**, dorsal rim tucked to **`85.46–86.20 mm`**, **`-5.59 g` lighter** (`51.59 → 46.00 g`), `0.00%` OH! |
| **`08` / `09` / `13` / `14` `>45°` OH** | `0.00%` | **`0.00%` / `0.00%` / `0.00%` / `0.00%`** | All 4 drivetrain/leg plates stay 100% support-free |
| **Total Mass / Time (`dfm_engine.py`)** | `791.94 g` · `46.69 h` | **`834.21 g` · `49.08 h` · `$16.68`** | `+42.27 g` (`+5.3%`) thicker living anatomy · **`0.0000 g` `metrics.json` drift** |
| **Min Component Bed Contact** | `174.6 mm²` (`09_linkages`) | **`174.6 mm²` (`09_linkages`)** | Total bed `47,519.7 mm²`; every component `≥174.6 mm²` |
| **Neg & 7-Phase Pos Collisions** | `0.000000 mm³` (W+R) | **`0.000000 mm³` (Walk + Run)** | Independently verified (`36` neg pairs; `487` Walk & `534` Run AABB pairs); `0.000000 mm` closure error |
| **Raycast Through-Bores (`dfm_engine`)** | `47 / 47` (`100.0%`) | **`47 / 47` (`100.0%` OPEN)** | Independently verified via `dfm_engine.raycast_through_bore` (`0` hits on all 47 bores) |
| **WALK 20-Phase Stability (Bare / RC)** | `20/20` (`+5.18` / `+6.64`) | **`20/20` (`+4.57` / `+6.15 mm`)** | Mean RC `25.11 mm`, `26.45 mm` lift, **`-3.82..-3.81 mm/f` (`+32%` longer stride!)**, smooth `23 → 0` seam |
| **RUN 20-Phase Stability (Bare / RC)** | `20/20` (`+3.73` / `+5.08`) | **`20/20` (`+1.43` / `+2.91 mm`)** | Mean RC `19.15 mm`, **`35.56 mm` lift**, **`-4.90 mm/f` (`+25%` longer stride!)**, `±12°` arms, smooth `23 → 0` seam *(note tighter `+1.43/+2.91 mm` min margin)* |
| **Stale Metadata Strings** | `0` | **`0` stale strings** | `0` hits for `v9_*`, `v10_0`, `v10_1`, `14/15`, `13/15`, `18/20`, `791.94`, `794.37` *(minor `59.5/63.5` vs `57.2/58.8 mm` sweep label mismatch noted)* |

---

## Brutal Visual & Mechanical Critique (`v11.0` vs. `v10.1`)

High-resolution side-by-side inspection of [`trex_v11_0_preview.png`](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v11_0_thick_apex/trex_v11_0_preview.png) against [`trex_v10_1_preview.png`](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v10_1_living_sculpted/trex_v10_1_preview.png), paired with direct mesh measurements in `product_studio/.venv/bin/python`:

### 1. Head Realism (`01_skull_upper.stl` & `02_jaw_lower.stl`) — **HUGE LEAP, WITH 2 EXPOSED CAD ARTIFACTS TO FIX IN `v11.1`**
- **What succeeded brilliantly:** Compared to `v10.1`'s smooth rounded pill-snout, `v11.0` is immediately recognizable as *Tyrannosaurus rex* — boxy arched-bridge snout, rugose paired nasal crest, upturned nostril opening, horned lacrimal/postorbital brows, deep forward-facing binocular eye sockets with sculpted eyeballs & upper/lower eyelids, heterodont recurved banana fangs, and a deeper jaw with a sculpted muscular tongue inside the trough (`01_skull` `7.75%` OH45, `02_jaw` `9.29%` OH45, both `100.0%` DFM).
- **Brutal Close-Up Critique (Visible in Panel 3 of `trex_v11_0_preview.png`):**
  1. **Ruler-flat horizontal "buzz-cut" top shear (`build_trex_v11_0_thick_apex.py:752`):** `mk_box((140, 100, 12), center=(20, 0, 48.0))` slices the dorsal cranium and lacrimal brow ridge dead-flat at `Z = 42.0 mm`, creating an unmistakable flat tabletop across the top of the head right above the eye.
  2. **Exposed rectangular occiput/hinge blocks at the rear of the skull (`lines 708–733`):** `occ_wings` boxes `(-17, ±28, 18)` and `(-12, ±31.2, 13)` plus `mk_box((14, 4.5, 16), center=(-20, ±12.5, 14))` protrude behind the organic SDF cranium as raw boxy CAD slabs (`X = -27..0 mm`), sitting right behind a smooth bulbous `pterygoideus` cheek-ball (`sd_ellipsoid(X, AY, Z, 3.0, 30.0*w_scale, 16.5, ...)`). Raising/rounding the dorsal cut to follow a natural cranial/brow arch, enclosing the occiput hinge tabs inside an organic SDF nuchal crest, and tapering the cheek-ball into an angular suborbital jugal ridge will elevate the head to true museum-sculpt quality.

### 2. Angled-In Low-Profile Hip Shroud (`14_pelvic_haunch_shrouds.stl`) — **PASS (Clean Integration!)**
- Independently measured local bounds: `X = [-78.59, 11.39]`, `Y = [34.40, 91.00]`, `Z = [-26.49, 23.06] mm`.
- Outer hub `|Y|` is trimmed `3.0 mm` inward (`94.0 → 91.00 mm`), and the dorsal iliac rim (`Z ≥ 22.0 mm`) tucks cleanly inward to **`|Y| = 85.46–86.20 mm`** via a slope-clamped (`≤38.7°`) multi-ring loft — achieving **`0.00%` OH45 / `0.00%` OH60 (`100.0%` DFM)** and narrowing overall assembled hip width by **`6.01 mm`** (`190.57 → 184.56 mm`).
- Visually, the shroud no longer reads as a protruding boxy side pod and blends far better into the thickened `|Y| = 61.28 mm` torso flanks.

### 3. Thick Low-Belly Living Silhouette (`05_torso_clamshells`, `12_belly_tray`, `07`/`08`/`10`) — **PASS (Unmistakable Apex Bulk!)**
- Independently measured assembled world `Z` bounds at Walk phase `0.0`:
  - **`belly_tray` bottom:** **`Z = 121.25 mm`**
  - `chassis` bottom: `Z = 133.06 mm`
  - `tail_0` bottom: **`Z = 155.34 mm`**
  - `pelvic_shroud_l` bottom: `Z = 159.34 mm`
- The deep gastralia belly keel hangs **`34.09 mm` below the tail base** and **`11.81 mm` below the chassis floor**, giving `v11.0` a visibly heavier, lower-slung living predator chest/belly than `v10.1`. Paired with the fuller `|Y| = 61.28 mm` flanks (`+17.36 g`, `min_bed` improved `280.2 → 352.4 mm²`), beefier drumstick thighs (`38.86 g`), sculpted calves (`16.64 g`, `0.00%` OH), and broader bird-of-prey feet (`48.79 g`, `5.04%` OH), the full-body proportions look markedly more substantial and lifelike.

### 4. Longer Natural Stride & 24-Frame Loop-Seam (`23 → 0`) Continuity — **PASS (With One Run-Margin Watch Item)**
- **Zero-skate & collision-free:** Independently confirmed `0.000000 mm³` collision across all 7 phases in BOTH Walk (`487` AABB pairs) and Run (`534` AABB pairs), `0.000000 mm` linkage closure error, and `20/20` STABLE in BOTH Walk (bare & RC) and Run (bare & RC).
- **24-frame loop-seam (`23 → 0`) continuity (independently verified):** Every tracked joint/body channel wraps cleanly with `seam_delta < max_inner_step` in BOTH gaits:
  - **Walk:** `foot_L_x` seam `0.640` (max inner `13.830 mm`), `foot_L_air` `5.780` (`9.390 mm`), `body_roll` `1.764°` (`2.134°`), `skull_pitch` `0.015°` (`0.142°`), `skull_yaw` `0.584°` (`0.738°`), `skull_z` `0.611` (`0.835 mm`), `arm_L_pitch` `0.240°` (`1.810°`).
  - **Run:** `foot_L_x` seam `0.310` (max inner `11.430 mm`), `foot_L_air` `5.730` (`9.210 mm`), `body_roll` `2.501°` (`2.652°`), `skull_pitch` `0.022°` (`0.108°`), `skull_yaw` `0.083°` (`0.408°`), `skull_z` `0.743` (`0.944 mm`), `arm_L_pitch` `0.410°` (`3.110°`).
- **Honest Watch Item:** Extending Run stride `+25%` (`-4.90 mm/f`, `35.56 mm` lift) trimmed Run minimum stability margin from `+3.73 / +5.08 mm` (`v10.1`) down to **`+1.43 mm` bare / `+2.91 mm` RC**. Still `20/20` STABLE, but `+1.43/+2.91 mm` leaves less real-world floor-unevenness cushion than Walk (`+4.57/+6.15 mm`). Also, `trex_v11_0_preview.png` & `honest_note` report p2p stride (`59.5 mm` / `63.5 mm`) while `gate5` & `highlights` report discrete stance sweep (`57.21 mm` / `58.8 mm`) — clarify both labels so telemetry is 100% consistent.

---

## 200-Rule Score Breakdown (`96.5 / 100`)

| Section | Score | Delta vs `v10.1` | Key Independently Verified Evidence |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | `0.0` | 100% original parametric `manifold3d` Python build (`build_trex_v11_0_thick_apex.py`); preserves `v10.1` untouched. (`-0.5`: final licensing/listing metadata pending.) |
| 2. Buyer Appeal & Demographic Fit | **9.5 / 10** | **`-0.5`** | Major breakthroughs in angled-in hip shroud, deep low-belly silhouette, thicker legs/feet, and realistic *T. rex* snout/eye/fangs — held back `-0.5` strictly by the visible `Z = 42 mm` flat cranial buzz-cut and exposed rectangular occiput hinge slabs in the head close-up. |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | `0.0` | **`15/15` printable STLs (`53/53` shells) + assembled showcase (`121,754` tris)** independently confirmed `WT=True`, `WC=True`, `0` degenerate tris, `0` voids, `0` floating shells, `0.000000 mm³` neg (`36` pairs) & 7-phase **Walk (`487` pairs) + Run (`534` pairs)** collisions, `0.000000 mm` closure error. |
| 4. Bambu Lab P1S Build Volume & Orientation | **10.0 / 10** | `0.0` | **`15/15` `≤198.04 mm`**, `min_bed = 174.6 mm²`, `tot_bed = 47,519.7 mm²`, **`0.0000 g` mass drift** (`834.21 g`, `49.08 h`). |
| 5. Structural Strength, Walls & Overhangs | **10.0 / 10** | `0.0` | **`15/15` (`100.0%`!) plates @ `100.0%` DFM (ZERO support plates!)** — `01_skull` `7.75%`, `02_jaw` `9.29%`, `03_neck` `8.98%`, `04_chassis` `9.98%`, `05_torso` `6.13%` (`min_bed` up to `352.4 mm²`), `12_belly` `4.56%`, and `08`/`09`/`13`/`14` all **`0.00%` OH**. |
| 6. Tolerances, Joints & Fasteners | **10.0 / 10** | `0.0` | Independently verified **`47/47` (`100.0%` OPEN)** bores via `dfm_engine.raycast_through_bore`, `0.75 mm` axial gear clearance, `6×` M3 spacer sleeves, drop-in `40.0×20.0×40.5 mm` HV brushless servo footprint. |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | `0.0` | `$16.68` PLA (`834.21 g`); 5-wall PETG/PLA+ drivetrain callouts. (`-1.0`: `0` pre-colored Bambu Studio `.3MF` plates exported in `outputs/trex_v11_0_thick_apex/` yet.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **10.0 / 10** | `0.0` | **`20/20` STABLE** in BOTH Walk (`+4.57` bare / `+6.15 mm` RC, `-3.82 mm/f`) AND Run (`+1.43` bare / `+2.91 mm` RC, `35.56 mm` lift, `-4.90 mm/f`, `±12°` arms), with verified glitch-free 24-frame `23 → 0` loop seams in both gaits. |
| 9. Visual Verification, Renders & Documentation | **9.5 / 10** | `0.0` | High-res 3-panel `trex_v11_0_preview.png` (Walk + Run + Head Close-Up), `0.0000 g` drift `metrics.json`, `0` stale version strings. (`-0.5`: `product_studio/app/main.py:2130`, `designs/INDEX.md`, `TRACKER.md`, `dashboard/index.html` still point to `v10.1`; no `006_trex_v11_0_complete_build_guide.md` yet; minor `59.5/63.5` vs `57.2/58.8 mm` sweep label mismatch.) |
| 10. Continuous Improvement, Tracking & Test Evidence | **9.0 / 10** | `0.0` | Strong iteration addressing all 4 Wave 2 user goals with zero regressions. (`-1.0`: **`UNTESTED` physically** — zero printed plates in `idea-to-print/07_track/TRACKER.md`.) |
| **TOTAL** | **`96.5 / 100`** | **`-0.5 pt`** | **Verdict: `REVISE` (`UNTESTED` — Ready for Wave 3 `v11.1` Skull Polish + `.3MF` Export + Studio/Hub Sync + Physical Bench Prints)** |

---

## Independent DFM Audit — All 15 Printable Plates (`dfm_engine.py`)

*Independently executed directly on `outputs/trex_v11_0_thick_apex/*.stl` via `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT / WC | Comps | Voids / Float | Max Dim (`mm`) | Min Comp Bed (`mm²`) | Total Bed (`mm²`) | `>45°` OH | `>60°` OH | DFM | Mass (`g`) | Drift (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v11_0_00_coupon_varABC.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `96.00` | `3,456.0` | `3,456.0` | `0.76%` | `0.45%` | **`100.0%`** | `17.26` | `0.0000` | `1.03` |
| `trex_v11_0_01_skull_upper.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `128.63` | `701.6` | `701.6` | **`7.75%`** | `4.52%` | **`100.0%`** | `75.59` | `0.0000` | `4.72` |
| `trex_v11_0_02_jaw_lower.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `107.55` | `2,518.1` | `2,518.1` | **`9.29%`** | `5.04%` | **`100.0%`** | `28.04` | `0.0000` | `1.66` |
| `trex_v11_0_03_neck_pack.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `129.73` | `213.9` | `1,125.9` | **`8.98%`** | `6.54%` | **`100.0%`** | `57.41` | `0.0000` | `3.48` |
| `trex_v11_0_04_chassis_core.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `170.00` | `1,728.5` | `1,728.5` | **`9.98%`** | `8.01%` | **`100.0%`** | `212.16` | `0.0000` | `12.15` |
| `trex_v11_0_05_torso_clamshells_L_R.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `184.46` | `352.4` | `723.1` | **`6.13%`** | `2.21%` | **`100.0%`** | `112.38` | `0.0000` | `6.77` |
| `trex_v11_0_06_forearms_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `90.78` | `258.6` | `517.3` | `5.28%` | `3.79%` | **`100.0%`** | `4.27` | `0.0000` | `0.29` |
| `trex_v11_0_07_thighs_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `123.76` | `3,000.9` | `6,001.7` | `3.57%` | `3.57%` | **`100.0%`** | `38.86` | `0.0000` | `2.22` |
| `trex_v11_0_08_tibia_metatarsus_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `137.17` | `579.8` | `3,690.3` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `16.64` | `0.0000` | `0.95` |
| `trex_v11_0_09_c07arex_linkages_plate.stl` | ✅ / ✅ | `13/13` | `0 / 0` | `185.26` | `174.6` | `5,434.7` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `23.66` | `0.0000` | `1.34` |
| `trex_v11_0_10_feet_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `137.87` | `978.0` | `5,941.8` | `5.04%` | `3.44%` | **`100.0%`** | `48.79` | `0.0000` | `2.85` |
| `trex_v11_0_11_tail_segments.stl` | ✅ / ✅ | `11/11` | `0 / 0` | `198.04` | `180.8` | `4,750.2` | `10.09%` | `7.72%` | **`100.0%`** | `99.75` | `0.0000` | `5.71` |
| `trex_v11_0_12_belly_tray.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `122.00` | `3,052.3` | `3,052.3` | **`4.56%`** | `4.56%` | **`100.0%`** | `40.58` | `0.0000` | `2.37` |
| `trex_v11_0_13_hip_gears.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `78.56` | `175.3` | `1,695.4` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `12.82` | `0.0000` | `0.76` |
| `trex_v11_0_14_pelvic_haunch_shrouds.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `191.95` | `3,091.4` | `6,182.8` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `46.00` | `0.0000` | `2.78` |
| **TOTAL (15 Plates)** | **15/15** | **53/53** | **`0 / 0`** | **All `≤198.04`** | **All `≥174.6`** | **`47,519.7`** | **0 warns!** | **Support-free!** | **`15 / 15 @ 100%`** | **`834.21 g`** | **`0.0000 g`** | **`49.08 h`** |

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all `15` plates + assembled showcase watertight & winding-consistent, `0` degenerate tris, `0` sealed voids, `0` floating shells, all `≤198.04 mm`, `0.000000 mm³` neg & 7-phase Walk+Run collision, `0.000000 mm` closure error, `47/47` OPEN bores, `20/20` STABLE in BOTH Walk & Run bare/RC, smooth 24-frame `23 → 0` loop seams, zero IP violations).
- **Overhang Gate (`DN-06` / `DO-06`):** **CLEARED — `15 / 15` (`100.0%`) plates pass `100.0%` DFM support-free!**
- **Pre-`SHIP` Blockers:**
  - **`DN-13` / `DO-13` (`.3MF` Pending):** `0` pre-colored Bambu Studio `.3MF` plates in `outputs/trex_v11_0_thick_apex/` yet.
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** Zero physical prints logged in `idea-to-print/07_track/TRACKER.md`. Verdict MUST remain **`REVISE` (`UNTESTED`)**.

---

## Top 3 Wave 3 (`v11.1`) Polish Targets (Concrete File & Parameter Fixes)

1. **Eliminate Skull Top Buzz-Cut & Exposed Rear Occiput Blocks (`worker_ralph/cad/build_trex_v11_0_thick_apex.py`, `build_v11_0_skull_upper`, lines `706–758`):**
   - Raise/remove the `Z = 42.0 mm` flat shear (`mk_box((140, 100, 12), center=(20, 0, 48.0))`) so the horned lacrimal brow and cranial roof taper naturally instead of cutting dead-flat.
   - Blend the rear `occ_wings` (`(-17, ±28, 18)` & `(-12, ±31.2, 13)`) and neck-hinge lugs (`(-20, ±12.5, 14)`) into an organic SDF nuchal crest, and refine the bulbous `pterygoideus` cheek ellipsoid (`3.0, 30.0*w_scale, 16.5`) into a sharper anatomical jugal/quadratojugal ridge while keeping `01_skull_upper` `<10%` OH45 (`100.0%` DFM) and `0.000000 mm³` jaw-swing clearance.
2. **Boost Run-Mode Minimum Stability Margin (`+1.43/+2.91 mm → ≥ +3.5/+4.5 mm`) & Unify Stride Telemetry Labels (`compute_v11_0_leg_angles` & `metrics.json`):**
   - Micro-tune Run forward stance offset / toe-ballast or `+1–2 mm` foot lateral stance so Run bare & RC minimum tipping margins match `v10.1`'s comfortable `+3.5–5.0 mm` real-floor cushion while preserving the `-4.90 mm/f` zero-skate sprint and `35.6 mm` lift.
   - Align `metrics.json` (`honest_note` vs `gate5`/`highlights`) and preview banner labels so both p2p stride (`59.5 / 63.5 mm`) and discrete stance sweep (`57.2 / 58.8 mm`) are explicitly distinguished.
3. **Export `15/15` Pre-Colored `.3MF` Plates + Sync Studio/Hub (`outputs/trex_v11_1_*/`, `product_studio/app/main.py`, `designs/`, `dashboard/`):**
   - Export all `15` Bambu Studio `.3MF` plates (eliminating the `-1.0 pt` Sec 7 deduction) and wire `v11.1` into `product_studio/app/main.py:2130`, `designs/006_trex_v11_1_complete_build_guide.md`, `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html`.

---

## Mandatory Post-Loop Report

- **What I Need / Wish I Had:** Physical P1S bench test-print & caliper logs for the `varA`/`varB`/`varC` fit pack (`00`, `08`, `09`, `13`, `14`) plus a real print of the resculpted `01_skull_upper.stl` and thickened `05_torso_clamshells_L_R.stl` recorded in `idea-to-print/07_track/TRACKER.md`.
- **Anything Running Wrong or Out of Sync:**
  - `outputs/trex_v11_0_thick_apex/` has `0` `.3MF` plates exported yet (Producer lane).
  - `product_studio/app/main.py:2130`, `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html` still point to `v10.1`, and no standalone `v11.0` build guide exists yet (Producer & Website lanes — left strictly untouched per `AGENTS.md`).
  - Minor telemetry label mismatch between `trex_v11_0_preview.png` / `metrics.json` `honest_note` (`59.5 mm` / `63.5 mm` p2p) and `gate5` / `highlights` (`57.21 mm` / `58.8 mm` stance sweep).
