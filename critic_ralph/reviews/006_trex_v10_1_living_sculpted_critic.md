# Critic Audit — #006 Walking T-Rex `v10.1` (`Living Apex Sculpted Edition`: `15/15` @ `100.0%` DFM Support-Free + `20/20` STABLE in BOTH Walk & Run + Arched Living Torso + Seamless Shingled Spine + Full-Roar Cheek Closure)

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v10_1_living_sculpted/*.stl` (`15` printable plates + `trex_v10_1_assembled.stl`) + `outputs/trex_v10_1_living_sculpted/metrics.json` + `outputs/trex_v10_1_living_sculpted/trex_v10_1_preview.png` + `worker_ralph/cad/build_trex_v10_1_living_sculpted.py`
- **Reference Baselines:** `critic_ralph/reviews/006_trex_v10_0_living_apex_critic.md` (`v10.0`: `95.5 / 100`) & `critic_ralph/reviews/006_trex_v9_2_pleo_apex_critic.md` (`v9.2`: `97.0 / 100`)
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` (`audit_p1s_dfm`, `raycast_through_bore`) + `product_studio/app/physics_engine.py` (`analyze_mesh_physics`) + independent `manifold3d` pairwise boolean intersection
- **Rubric & Spec:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`) + `SPEC v004`
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(zero physical print logs in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full independent DFM across all 15 reloaded STLs + assembled showcase, `47/47` `dfm_engine.raycast_through_bore` verification, `manifold3d` 9-cutter negative & 7-phase Walk + Run positive collision audit, 20-phase bare & RC-loaded stability in BOTH Walk and Run, 24-frame zero-skate telemetry, stale-string sweep, and high-res 3-way visual comparison vs `v10.0` & `v9.2` complete; awaiting physical P1S bench prints in `TRACKER.md`)*

---

## Overall Verdict & 3-Way Comparison (`v10.1` vs. `v10.0` & `v9.2`)

| Metric | `v9.2` (`Pleo Apex`) | `v10.0` (`Living Apex`) | `v10.1` (`Living Sculpted`) | Delta (`v10.1` vs `v10.0` / `v9.2`) |
| :--- | :---: | :---: | :---: | :--- |
| **200-Rule Critic Score** | `97.0 / 100` | `95.5 / 100` | **`97.0 / 100`** | **`+1.5 pt` vs `v10.0`** *(CAD Apex ceiling regained! All 6 geometry/DFM/kinematics/appeal sections at `10.0/10`; capped strictly by `.3MF` export, Studio/INDEX sync & `UNTESTED` status)* |
| **Verdict** | `REVISE` (`UNTESTED`) | `REVISE` (`UNTESTED`) | **`REVISE` (`UNTESTED`)** | **Never `SHIP` without physical print in `TRACKER.md`** |
| **Printable Plates / Shells** | `15` / `53` | `15` / `53` | **`15` / `53`** | Assembled showcase (`110,332` tris, `699.07×190.57×259.96 mm`) `WT=True`, `WC=True`, `0` degenerate tris |
| **Watertight / Winding / Voids / Float** | `15/15` · `15/15` · `0/0` | `15/15` · `15/15` · `0/0` | **`15/15` · `15/15` · `0/0`** | Zero regressions (`0` degenerate tris across all 15 plates + assembled) |
| **P1S Safe Envelope (`≤240 mm`)** | `15/15` (max `198.04`) | `15/15` (max `198.04`) | **`15/15` (max `198.04 mm`)** | `≥57.96 mm` margin inside `256 mm` bed |
| **Plates at `100.0%` DFM** | `14 / 15` | `14 / 15` | **`15 / 15` (`100.0%`!)** | **HISTORIC FIRST! ZERO support plates** — `03_neck_pack` promoted to `100.0%` DFM! |
| **`01_skull` / `02_jaw` `>45°` OH** | `8.19%` / `9.14%` | `7.41%` / `7.76%` | **`6.86%` / `7.88%`** | Best-ever skull OH (`-0.55%` vs `v10.0`, `-1.33%` vs `v9.2`) with full-roar cheek closure |
| **`03_neck_pack` `>45°` / `>60°` OH** | `15.98%` / `11.97%` | `19.15%` / `15.26%` | **`8.98%` / `6.54%`** | **`-10.17%` OH45 / `-8.72%` OH60** vs `v10.0`! Upright gothic-arch + teardrop bores (`min_bed = 213.9 mm²`) |
| **`04_chassis_core` `>45°` / `>60°` OH** | `9.98%` / `8.01%` | `9.98%` / `8.01%` | **`9.98%` / `8.01%`** | Preserved `100.0%` DFM (`212.16 g`, `12.15 h`) |
| **`05_torso_clamshells` `>45°` OH** | `6.29%` | `6.09%` | **`4.02%` (`1.85%` OH60)** | **`-2.07%` OH45** vs `v10.0` while delivering true arched dorsal spine + closed lower flank (`min_bed = 280.2 mm²`) |
| **`08` / `09` / `13` / `14` `>45°` OH** | `0.00%` | `0.00%` | **`0.00%` / `0.00%` / `0.00%` / `0.00%`** | All 4 drivetrain/leg plates stay 100% support-free |
| **Total Mass / Time (`dfm_engine.py`)** | `772.60 g` · `45.31 h` | `794.37 g` · `46.59 h` | **`791.94 g` · `46.69 h` · `$15.83`** | **`-2.43 g` lighter** than `v10.0` · **`0.0000 g` `metrics.json` drift** |
| **Min Component Bed Contact** | `161.0 mm²` (`tail_10`) | `174.6 mm²` (`09_linkages`) | **`174.6 mm²` (`09_linkages`)** | `tail_10` further improved to `180.8 mm²`; total bed `48,672.8 mm²` |
| **Neg & 7-Phase Pos Collisions** | `0.000000 mm³` (Walk) | `0.000000 mm³` (W+R) | **`0.000000 mm³` (Walk + Run)** | Independently verified (`36` neg pairs; `472` Walk & `515` Run AABB-overlapping pairs); `0.000000 mm` closure error |
| **Raycast Through-Bores (`dfm_engine`)** | `47 / 47` (`100.0%`) | `47 / 47` (`100.0%`) | **`47 / 47` (`100.0%` OPEN)** | Independently verified via `raycast_through_bore` (`0` hits on all 47 bores) |
| **WALK 20-Phase Stability (Bare / RC)** | `20/20` (`+4.60` / `+6.25`) | `20/20` (`+4.93` / `+6.46`) | **`20/20` (`+5.18` / `+6.64 mm`)** | **Best-ever Walk stability!** Mean RC `24.90 mm`, `25.46 mm` lift, exact `-3.0000 mm/f` zero-skate (`0.0000 mm` air) |
| **RUN 20-Phase Stability (Bare / RC)** | *N/A* | `18/20` (`min -0.58 mm`) | **`20/20` (`+3.73` / `+5.08 mm`)** | **`+5.66 mm` min RC turnaround!** Mean RC `19.68 mm`, `32.60 mm` lift, `-4.02..-4.01 mm/f` zero-skate (`0.0100 mm` air) |
| **Stale Metadata Strings** | `0` | `0` | **`0` stale strings** | Verified `0` hits for `v9_*`, `v10_0`, `14/15`, `13/15`, `18/20`, `m=1.25`, `27.0 mm` in `metrics.json` |

---

## Independent Visual & Biomechanical Critique (`v10.1` vs. `v10.0` & `v9.2`)

High-resolution side-by-side inspection of [`trex_v10_1_preview.png`](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v10_1_living_sculpted/trex_v10_1_preview.png) against [`trex_v10_0_preview.png`](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v10_0_living_apex/trex_v10_0_preview.png) and [`trex_v9_2_preview.png`](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v9_2_pleo_apex/trex_v9_2_preview.png) confirms every Wave 4 aesthetic and geometric target landed cleanly:

### 1. Arched Organic Living Torso & Closed Lower-Flank Skirt (`05_torso_clamshells_L_R.stl`) — **MAJOR BREAKTHROUGH (PASS)**
- **Eliminates `v10.0`'s boxy shoebox:** The ruler-flat horizontal roof (`z_top = 57.0`) and stark 90° chest/pelvis drop-offs from `v10.0` are completely gone. `v10.1` presents a **true arched barrel-chest dorsal spine** with raised dermal scutes curving smoothly down forward into the pectoral/neck collar and sloping organically aft over the ilium into the tail base.
- **Closes the lower-flank window:** The glaring dark rectangular cavity beneath the flank behind the pelvic haunch shroud in `v10.0` is now cleanly enclosed by the lower-flank skirt, while *reducing* overhangs (`6.09% → 4.02%` OH45, `1.85%` OH60, `100.0%` DFM).
- **Print-adhesion note:** Switching Plate 05 from inverted flat-top (`4,802.2 mm²` in `v10.0`) to upright/side arched clamshell drops `min_component_bed` to `280.2 mm²` (`175.45 × 53.94 × 131.00 mm`). That easily passes the `150 mm²` gate, and a **`5–6 mm` outer brim** on clean Textured PEI is flagged in the bench checklist below.

### 2. Seamless Shingled Neck & `Caudofemoralis` Tail (`03_neck_pack.stl`, `11_tail_segments.stl`) — **PASS (`15/15` DFM Unlocked!)**
- **Dorsal continuity:** The arched dorsal spine now flows naturally into the shingled neck collars and down the `caudofemoralis` tail root without `v10.0`'s abrupt step-down cliff.
- **Support-free engineering win:** Redesigning `03_neck_pack.stl` with upright gothic-arch/teardrop internal roofs slashes overhang area by more than half (`19.15% → 8.98%` OH45, `15.26% → 6.54%` OH60, `min_bed = 213.9 mm²`), making `v10.1` the **first 15/15 (`100.0%`) DFM support-free T-Rex in studio history**.
- **Residual articulation gaps (honest note):** Narrow shadow lines remain between moving neck and tail vertebrae — these are physically required to preserve `0.000000 mm³` clearance during full Walk/Run pitch & yaw sweep.

### 3. Full-Roar Posterior `Pterygoideus` Cheek Closure (`01_skull_upper.stl` & `02_jaw_lower.stl`) — **PASS**
- In the right-hand RUN lunge panel, the open-jaw roar no longer exposes a hollow gap behind the rear teeth — the thickened posterior `pterygoideus` cheek musculature and deeper mandibular ramus keep the head looking genuinely fleshed-out at full gape, while simultaneously dropping skull overhangs to a record-low **`6.86%` OH45 / `4.77%` OH60**.

### 4. Dynamic `RUN` Lunge Pose (`20/20` STABLE!) & Dewclaw Feet (`10`) — **PASS**
- Pitching the **arched** living torso `-10°` forward in RUN mode with `32.60 mm` stride lift, `-4.02 mm/f` zero-skate stance, open-jaw roar, and low-swept counterbalance tail looks genuinely predatory and alive (unlike `v10.0`'s tilted rectangular crate).
- `10_feet_pair.stl` retains the crisp 3 forward toes + anatomical rear dewclaw (`5.04%` OH45, `100.0%` DFM), and the orange/red C07AREX leg linkages remain clean and collision-free (`0.00%` OH45) — collectors wanting maximum living-skin realism can simply print Plate 09 in matching dark-olive/matte filament.

---

## 200-Rule Score Breakdown (`97.0 / 100`)

| Section | Score | Delta vs `v10.0` | Key Independently Verified Evidence |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | `0.0` | 100% original parametric `manifold3d` Python build (`build_trex_v10_1_living_sculpted.py`); preserves `v10.0` & `v9.2` untouched. (`-0.5`: final licensing/listing metadata pending.) |
| 2. Buyer Appeal & Demographic Fit | **10.0 / 10** | **`+0.5`** | Arched organic dorsal torso + closed lower-flank skirt + full-roar posterior cheek closure + seamless shingled neck & `caudofemoralis` tail + dewclaw feet + dynamic Walk/Run silhouette achieve museum-grade living predator appeal. |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | `0.0` | **`15/15` printable STLs (`53/53` shells) + assembled showcase (`110,332` tris)** independently confirmed `WT=True`, `WC=True`, `0` degenerate tris, `0` voids, `0` floating shells, `0.000000 mm³` neg (`36` pairs) & 7-phase **Walk (`472` pairs) + Run (`515` pairs)** collisions, `0.000000 mm` closure error. |
| 4. Bambu Lab P1S Build Volume & Orientation | **10.0 / 10** | `0.0` | **`15/15` `≤198.04 mm`**, `min_bed = 174.6 mm²`, `tot_bed = 48,672.8 mm²`, **`0.0000 g` mass drift** (`791.94 g`, `46.69 h`). |
| 5. Structural Strength, Walls & Overhangs | **10.0 / 10** | **`+0.5`** | **Historic `15/15` (`100.0%`!) plates @ `100.0%` DFM (ZERO support plates!)** — `03_neck_pack` dropped `19.15% → 8.98%` OH45 (`6.54%` OH60); `05_torso_clamshells` `4.02%` OH45; `01_skull` `6.86%`; `02_jaw` `7.88%`; `04_chassis` `9.98%`; `08`/`09`/`13`/`14` **`0.00%` OH**. |
| 6. Tolerances, Joints & Fasteners | **10.0 / 10** | `0.0` | Independently verified **`47/47` (`100.0%` OPEN)** bores via `dfm_engine.raycast_through_bore`, `0.75 mm` axial gear clearance, `6×` M3 spacer sleeves, drop-in `40.0×20.0×40.5 mm` HV brushless servo footprint. |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | `0.0` | `$15.83` PLA (`791.94 g`); 5-wall PETG/PLA+ drivetrain callouts. (`-1.0`: `0` pre-colored Bambu Studio `.3MF` plates exported in `outputs/trex_v10_1_living_sculpted/` yet.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **10.0 / 10** | **`+0.5`** | **`20/20` STABLE in BOTH Walk (`+5.18` bare / `+6.64 mm` RC, `25.46 mm` lift, `-3.0000 mm/f` zero-skate) AND Run (`+3.73` bare / `+5.08 mm` RC, `32.60 mm` lift, `-4.02..-4.01 mm/f` zero-skate, `0.0100 mm` air)**. |
| 9. Visual Verification, Renders & Documentation | **9.5 / 10** | `0.0` | Crisp dual-mode `trex_v10_1_preview.png`, `0.0000 g` drift `metrics.json`, zero stale metadata strings. (`-0.5`: `product_studio/app/main.py:2130` still imports `v10_0`; no standalone `v10.1` build guide yet; `INDEX.md`, `TRACKER.md`, `dashboard/index.html` still at `v9.2`.) |
| 10. Continuous Improvement, Tracking & Test Evidence | **9.0 / 10** | `0.0` | Flawless clean-sheet Wave 4 execution resolving all 3 `v10.0` gaps simultaneously with zero regressions. (`-1.0`: **`UNTESTED` physically** — zero printed plates in `idea-to-print/07_track/TRACKER.md`.) |
| **TOTAL** | **`97.0 / 100`** | **`+1.5 pt`** | **Verdict: `REVISE` (`UNTESTED` — CAD Apex Achieved; Ready for `.3MF` Export, Studio/Hub Sync & Physical Bench Prints)** |

---

## Independent DFM Audit — All 15 Printable Plates (`dfm_engine.py`)

*Independently executed directly on `outputs/trex_v10_1_living_sculpted/*.stl` via `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT / WC | Comps | Voids / Float | Max Dim (`mm`) | Min Comp Bed (`mm²`) | Total Bed (`mm²`) | `>45°` OH | `>60°` OH | DFM | Mass (`g`) | Drift (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v10_1_00_coupon_varABC.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `96.00` | `3,456.0` | `3,456.0` | `0.76%` | `0.45%` | **`100.0%`** | `17.26` | `0.0000` | `1.03` |
| `trex_v10_1_01_skull_upper.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `126.66` | `681.4` | `681.4` | **`6.86%`** | `4.77%` | **`100.0%`** | `68.44` | `0.0000` | `4.31` |
| `trex_v10_1_02_jaw_lower.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `105.59` | `2,314.0` | `2,314.0` | **`7.88%`** | `4.27%` | **`100.0%`** | `24.04` | `0.0000` | `1.43` |
| `trex_v10_1_03_neck_pack.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `129.73` | `213.9` | `1,125.9` | **`8.98%`** | **`6.54%`** | **`100.0%`** | `57.41` | `0.0000` | `3.48` |
| `trex_v10_1_04_chassis_core.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `170.00` | `1,728.5` | `1,728.5` | **`9.98%`** | `8.01%` | **`100.0%`** | `212.16` | `0.0000` | `12.15` |
| `trex_v10_1_05_torso_clamshells_L_R.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `175.45` | `280.2` | `571.7` | **`4.02%`** | **`1.85%`** | **`100.0%`** | `95.02` | `0.0000` | `5.81` |
| `trex_v10_1_06_forearms_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `90.78` | `258.6` | `517.3` | `5.28%` | `3.79%` | **`100.0%`** | `4.27` | `0.0000` | `0.29` |
| `trex_v10_1_07_thighs_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `124.40` | `2,769.3` | `5,538.5` | `2.69%` | `2.69%` | **`100.0%`** | `36.75` | `0.0000` | `2.10` |
| `trex_v10_1_08_tibia_metatarsus_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `136.18` | `485.0` | `3,182.5` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `14.92` | `0.0000` | `0.86` |
| `trex_v10_1_09_c07arex_linkages_plate.stl` | ✅ / ✅ | `13/13` | `0 / 0` | `185.26` | `174.6` | `5,434.7` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `23.66` | `0.0000` | `1.34` |
| `trex_v10_1_10_feet_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `134.35` | `821.0` | `5,380.4` | `5.04%` | `3.98%` | **`100.0%`** | `43.25` | `0.0000` | `2.54` |
| `trex_v10_1_11_tail_segments.stl` | ✅ / ✅ | `11/11` | `0 / 0` | `198.04` | `180.8` | `4,750.2` | `10.09%` | `7.72%` | **`100.0%`** | `99.75` | `0.0000` | `5.71` |
| `trex_v10_1_12_belly_tray.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `122.00` | `5,980.9` | `5,980.9` | `2.14%` | `2.14%` | **`100.0%`** | `30.53` | `0.0000` | `1.77` |
| `trex_v10_1_13_hip_gears.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `78.56` | `175.3` | `1,695.4` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `12.89` | `0.0000` | `0.76` |
| `trex_v10_1_14_pelvic_haunch_shrouds.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `194.04` | `3,157.7` | `6,315.4` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `51.59` | `0.0000` | `3.11` |
| **TOTAL (15 Plates)** | **15/15** | **53/53** | **`0 / 0`** | **All `≤198.04`** | **All `≥174.6`** | **`48,672.8`** | **0 warns!** | **Support-free!** | **`15 / 15 @ 100%`** | **`791.94 g`** | **`0.0000 g`** | **`46.69 h`** |

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all `15` plates + assembled showcase watertight & winding-consistent, `0` degenerate tris, `0` sealed voids, `0` floating shells, all `≤198.04 mm`, `0.000000 mm³` neg & 7-phase Walk+Run collision, `0.000000 mm` closure error, `47/47` OPEN bores, `20/20` STABLE in BOTH Walk & Run, zero IP violations).
- **Overhang Gate (`DN-06` / `DO-06`):** **CLEARED — ZERO OVERHANG WARNINGS!** All **`15 / 15` (`100.0%`)** plates pass `100.0%` DFM support-free (`max OH45 = 10.09%` on `11_tail_segments`, `max OH60 = 8.01%` on `04_chassis_core`).
- **Remaining Pre-`SHIP` Items (Block `SHIP` Until Resolved):**
  - **`DN-13` / `DO-13` (`.3MF` Pending):** `0` pre-colored Bambu Studio `.3MF` plates exported in `outputs/trex_v10_1_living_sculpted/` yet.
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** Zero physical prints logged in `idea-to-print/07_track/TRACKER.md`. Verdict MUST remain **`REVISE` (`UNTESTED`)**.

---

## Physical-Bench First-Print & Assembly Checklist (`v10.1`)

1. **First-Print Bench Fit Pack (`~7.1 h` / `~120.3 g` total — print BEFORE the `12.15 h` chassis):**
   - `trex_v10_1_00_coupon_varABC.stl` (`17.26 g`, `1.03 h`, PLA) — measure `varA`/`varB`/`varC` `608ZZ` bearing, M3 bore, and DS3218 servo-pocket clearances with calipers.
   - `trex_v10_1_08_tibia_metatarsus_pair.stl` (`14.92 g`, `0.86 h`, PLA, `0.00%` OH) — verify M3 pivot smoothness.
   - `trex_v10_1_09_c07arex_linkages_plate.stl` (`23.66 g`, `1.34 h`, **5-wall PETG/PLA+**, `0.00%` OH, **`4 mm` outer brim** for the `6×` M3 spacer sleeves) — verify patella knee-cap clearance and tendon-link stiffness.
   - `trex_v10_1_13_hip_gears.stl` (`12.89 g`, `0.76 h`, **5-wall PETG/PLA+**, `0.00%` OH) — verify smooth `24.3 mm` CD meshing of `b=7.5 mm` profile-shifted `12T/24T` gears.
   - `trex_v10_1_14_pelvic_haunch_shrouds.stl` (`51.59 g`, `3.11 h`, **5-wall PETG/PLA+**, `0.00%` OH) — verify `608ZZ` press-fit (`Ø22.25 × 3.2 mm`) and `0.75 mm` axial gear clearance inside the `9.0 mm` skirt.
2. **Slicing & Bed-Adhesion Callouts for Full Support-Free Kit (`0` Support Plates Needed!):**
   - `01_skull_upper.stl` (`126.66 mm` tall on `681.4 mm²` occiput pad, `6.86%` OH45): clean Textured PEI + **`5–6 mm` outer brim**.
   - `03_neck_pack.stl` (`8.98%` OH45 / `6.54%` OH60, `min_bed = 213.9 mm²`): **support-free!** Add **`4 mm` outer brim** and floss `Ø2.4 mm` Pleo tendon channels before stringing.
   - `04_chassis_core.stl` (`9.98%` OH45, `12.15 h`): self-supporting `45°` gabled internal roofs — inspect clean bridging on `ds3218_l/r` pockets with zero trapped supports.
   - `05_torso_clamshells_L_R.stl` (`4.02%` OH45, `131.0 mm` tall on `280.2 mm²` per-half base): **support-free!** Add **`5–6 mm` outer brim** on clean Textured PEI for tall-part stability.
   - `11_tail_segments.stl` (`10.09%` OH45, `tail_10` at `180.8 mm²`): clean dish-soap PEI + **`4 mm` outer brim**.
3. **Hardware, Dual-Gait & DX8 Bench Verification:**
   - Assemble with `Ø8 × 195 mm` steel hip axle + M8 collars/E-clips, `608ZZ` bearings, `Ø6 mm` pinion shafts + 25T couplers, `2× M3 × 200 mm` threaded tie-rods + nyloc nuts, and `DS3218MG` (or drop-in `7.4V HV Brushless 35 kg·cm` for `2.4 Hz` Run mode + `BNO085/MPU6050` IMU in front wire bay) powered via **5V/6V 5A UBEC** with DX8 travel limits set before full-torque testing.
   - Log caliper deltas & pass/fail bench results in `idea-to-print/07_track/TRACKER.md` to unlock `SHIP` eligibility.

---

## Mandatory Post-Loop Report

- **What I Need / Wish I Had:** Physical print & caliper logs from the `7.1 h` bench fit pack (`00`, `08`, `09`, `13`, `14`) plus a real P1S test print of the newly support-free `03_neck_pack.stl` (`8.98%` OH45) and arched `05_torso_clamshells_L_R.stl` (`4.02%` OH45) recorded in `idea-to-print/07_track/TRACKER.md`.
- **Anything Running Wrong or Out of Sync:**
  - `outputs/trex_v10_1_living_sculpted/` has `0` pre-colored Bambu Studio `.3MF` plates exported yet (Producer lane).
  - `product_studio/app/main.py:2130` still imports `build_trex_v10_0_living_apex` instead of `build_trex_v10_1_living_sculpted`.
  - `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html` still list `v9.2` as the active `#006` flagship, and no standalone `006_trex_v10_1_complete_build_guide.md` exists yet (Producer & Website lanes — left strictly untouched per `AGENTS.md`).
