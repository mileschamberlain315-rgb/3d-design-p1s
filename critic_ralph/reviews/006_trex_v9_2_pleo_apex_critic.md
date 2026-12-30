# Critic Audit — #006 Walking T-Rex `v9.2` (`Pleo Apex Edition`: `14/15` @ `100.0%` DFM + Organic Patella & Tendon-Tapered Linkages + Pleo Pectoral/Neck Blend + 3D-Domed Haunch)

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v9_2_pleo_apex/*.stl` (`15` printable plates + `trex_v9_2_assembled.stl`) + `outputs/trex_v9_2_pleo_apex/trex_v9_2_metrics.json` + `outputs/trex_v9_2_pleo_apex/trex_v9_2_preview.png` + `worker_ralph/cad/build_trex_v9_2_pleo_apex.py`
- **Reference Baselines:** `critic_ralph/reviews/006_trex_v9_1_pleo_organic_critic.md` (`v9.1`: `97.0 / 100`) & `critic_ralph/reviews/006_trex_v8_3_museum_fluid_critic.md` (`v8.3`: `97.0 / 100`)
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` (`audit_p1s_dfm`, `raycast_through_bore`) + `product_studio/app/physics_engine.py` (`analyze_mesh_physics`) + `manifold3d` pairwise boolean intersection + 2D X-Z projection occlusion
- **Rubric & Spec:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`) + `SPEC v004`
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(zero physical print logs in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full independent DFM across all 15 reloaded STLs + assembled showcase, `47/47` `dfm_engine.raycast_through_bore` verification, `manifold3d` 9-cutter negative & 7-phase positive collision audit, 2D X-Z gear occlusion check, 20-phase bare + RC rigid-body stability, 24-frame gait/yaw/sway/toe-off telemetry, tendon waist/gear geometry checks, and high-res visual comparison vs `v9.1` & `v8.3` complete; awaiting physical bench prints in `TRACKER.md`)*

---

## Overall Verdict & Comparison vs. `v9.1` & `v8.3` Baselines

| Metric | `v8.3` (`Museum Fluid`) | `v9.1` (`Pleo-Organic`) | `v9.2` (`Pleo Apex`) | Delta (`v9.2` vs `v9.1`) |
| :--- | :---: | :---: | :---: | :--- |
| **200-Rule Critic Score** | `97.0 / 100` | `97.0 / 100` | **`97.0 / 100`** | **`0.0 pt`** *(CAD ceiling — all 6 geometry/DFM/kinematics/appeal sections at `10.0/10`; honestly capped per Rule 191 until `.3MF` export, Studio/INDEX sync & physical prints land)* |
| **Verdict** | `REVISE` (`UNTESTED`) | `REVISE` (`UNTESTED`) | **`REVISE` (`UNTESTED`)** | **Never `SHIP` without physical print in `TRACKER.md`** |
| **Printable Plates / Shells** | `15` / `53` | `15` / `53` | **`15` / `53`** | Assembled showcase (`114,422` tris, `699.18×190.57×259.69 mm`) `WT=True`, `WC=True`, `0` degenerate tris |
| **Watertight / Winding / Voids / Float** | `15/15` · `15/15` · `0/0` | `15/15` · `15/15` · `0/0` | **`15/15` · `15/15` · `0/0`** | Zero regressions (`0` degenerate tris across all 15 plates) |
| **P1S Safe Envelope (`≤240 mm`)** | `15/15` (max `198.04`) | `15/15` (max `198.04`) | **`15/15` (max `198.04 mm`)** | `≥57.96 mm` margin inside `256 mm` bed |
| **Plates at `100.0%` DFM** | `13 / 15` | `13 / 15` | **`14 / 15`** | **`+1` plate promoted!** `04_chassis_core` dropped **`15.01% → 9.98%` OH45** (`8.01%` OH60) |
| **`05_torso_ribs_L_R` `>45°` OH** | `6.71%` | `6.52%` | **`6.29%`** (`6.20%` OH60) | `-0.23%` cleaner via Pleo pectoral rib transitions |
| **`08` / `09` / `13` / `14` `>45°` OH** | `0.00%` | `0.00%` | **`0.00%` / `0.00%` / `0.00%` / `0.00%`** | All 4 drivetrain/leg plates stay completely support-free! |
| **Total Mass / Print Time (`dfm_engine.py`)** | `742.05 g` · `43.61 h` | `775.21 g` · `45.45 h` | **`772.60 g` · `45.31 h` · `$15.45`** | **`-2.61 g` / `-0.14 h`** · **`0.0000 g` `metrics.json` drift** |
| **Min Component Bed Contact** | `161.0 mm²` (`tail_10`) | `161.0 mm²` (`tail_10`) | **`161.0 mm²`** (`tail_10`) | Total bed `47,806.7 mm²`; `09_linkages` `5,434.7 mm²` |
| **Neg (9 Cutters) & 7-Phase Pos Collisions** | `0.000000 mm³` | `0.000000 mm³` | **`0.000000 mm³`** (`0` hits) | `0.000000 mm` triple-parallelogram closure error across all 7 phases |
| **Raycast Through-Bores (`dfm_engine`)** | `39 / 39` (`100.0%`) | `47 / 47` (`100.0%`) | **`47 / 47` (`100.0%` OPEN)** | Independently verified via `raycast_through_bore` (`0` blocked) |
| **Side-View Gear Concealment (`+Y`)** | *Exposed* | `97.64%` / `96.20%` | **`98.72%` bull / `99.09%` pinion** | **100% of gear teeth & OD concealed!** Unoccluded verts strictly inside open shaft bores (`max_r = 4.33 / 3.38 mm`) |
| **20-Phase Stability (Bare PLA, `15%`)** | `20/20` (`+4.69 mm`) | `20/20` (`+5.08 mm`) | **`20/20 STABLE` (`min +4.60 mm`)** | Mean `22.30 mm` (healthy positive margin all 20 phases) |
| **20-Phase Stability (`+320.4 g` RC, `15%`)** | `20/20` (`+6.37 mm`) | `20/20` (`+6.59 mm`) | **`20/20 STABLE` (`min +6.25 mm`)** | Mean `24.06 mm` (`≥ +6.0 mm` target passed; `max_lift = 25.45 mm`) |
| **Stance Velocity `dX` (`f=00..15`)** | `-3.0000 mm/f` | `-3.0000 mm/f` | **`-3.0000` to `-3.0000 mm/f`** | Exact zero-skate linear sweep (`0.0000 mm` stance air; `10/24` double-support) |
| **Forearm Sway / Late-Stance Toe-Off** | `14.00°` / `+7.40°` | `14.00°` / `+7.40°` | **`14.00°` p2p / `+7.40°`** | Preserved cleanly alongside `2.08°/f` max body roll step |
| **Pleo Head-Look Yaw / Pitch / Z-Bob** | `0.00°` / `0.52°` / `3.20 mm` | `6.00°` / `0.54°` / `3.30 mm` | **`6.00°` p2p / `0.54°` / `3.30 mm`** | Skull roll `5.16°` p2p preserved |
| **Stale Metadata Strings** | `0` | `0` | **`0` stale strings** | Verified `0` hits for `m=1.25`, `27.0 mm`, `v8.*`, `v9.0`, `v9.1`, `13/15` in `metrics.json` & script non-imports |

---

## Independent Visual & Mechanical Critique (`v9.2` vs `v9.1` & `v8.3`)

### 1. Organic Patella (Knee-Cap) Fairing & Tendon-Tapered Leg Linkages (`09_c07arex_linkages_plate.stl`) — **PASS**
High-res side-by-side inspection of `trex_v9_2_preview.png` against `v9.1` and `v8.3` confirms this cleanly removes the last stark "robot-kit" bar clutter on the leg:
- In the X-ray cutaway, `knee_bellcrank` (orange) now wraps the front of the knee joint with a smooth anatomical **patella (knee-cap)** silhouette instead of a sharp industrial V-bracket.
- `upper_pushrod`, `upper_para_link`, and `lower_para_link` feature smoothly tapered sinew-like waists (`5.81 mm`, `5.80 mm`, `5.81 mm` mid-span waist × `3.50 mm` Y-thickness, `Ø9.6 mm` M3 end bosses — maintaining `≥20.3 mm²` solid cross-section while reading as organic tendons).
- Independently verified **`0.00%` OH45 / `0.00%` OH60** (`100.0%` DFM), **`0.000000 mm³`** collision across all 7 gait phases, and **`0.000000 mm`** triple-parallelogram closure error.

### 2. Pleo Pectoral/Neck-Collar Blend & Self-Supporting Chassis (`04_chassis_core.stl` → `14/15` @ `100.0%` DFM!) — **PASS**
- In `trex_v9_2_preview.png`, the front of `04_chassis_core` behind the curved neck collars and forearms transitions from `v9.1`'s flat rectangular electronics box into an angled **Pleo pectoral chest prow** blended into the swept rib armor (`05_torso_ribs_L_R.stl` OH45 improved `6.52% → 6.29%`).
- Adding `45°` self-supporting gabled internal pocket roofs (`ds3218_l/r`, `rear_wire_bay`, `front_wire_bay`) and a `48–50°` boat-hull lower keel slashes `04_chassis_core.stl` `>45°` overhangs from **`15.01% → 9.98%`** (`8.01%` OH60) and trims `-4.51 g` (`216.67 → 212.16 g`), promoting **`04_chassis_core.stl` to `100.0%` DFM** and lifting the entire 15-plate kit to **`14 / 15` plates at `100.0%` DFM**!
- All `9` negative cutters (`36` pairs) inside `04_chassis_core` independently verified at **`0.000000 mm³`** collision, and all `5` chassis through-bores remain raycast-OPEN.

### 3. 3D-Domed Pelvic Haunch Shroud & `b=7.5 mm` Profile-Shifted Gears (`13_hip_gears.stl` & `14_pelvic_haunch_shrouds.stl`) — **PASS (Zero Regressions)**
- Independent STL check confirms Pinion `19.02 × 19.02 × 11.00 mm` (`7.5 mm` face + `3.5 mm` inboard hub) and Bull `34.28 × 34.28 × 7.50 mm` (`WT=True`, `0.00%` OH), retaining `+57%` Lewis walking safety factor (`3.79×` PLA+ / `3.20×` PETG).
- Independent 2D X-Z projection occlusion confirms **`98.72%`** (`1003/1016` verts) of `bull_gear_l` and **`99.09%`** (`547/552` verts) of `pinion_gear_l` are concealed from the side view, with every unoccluded vertex lying strictly inside the open `Ø8.2 mm` (`max_r = 4.33 mm`) and `Ø6.2 mm` (`max_r = 3.38 mm`) shaft bores (**100% of gear teeth & OD hidden**).

---

## 200-Rule Score Breakdown (`97.0 / 100`)

| Section | Score | Delta vs `v9.1` | Key Independently Verified Evidence |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | `0.0` | 100% original parametric `manifold3d` Python build (`build_trex_v9_2_pleo_apex.py`); preserves `v9.1` untouched. (`-0.5`: final licensing/listing metadata pending.) |
| 2. Buyer Appeal & Demographic Fit | **10.0 / 10** | `0.0` | Sculpted patella knee-caps, tendon-tapered links, Pleo pectoral chest prow, 3D-domed haunch shrouds (`98.72%`/`99.09%` gear occlusion), gastrocnemius calf, beefy thighs, and `±3.00°` head-look yaw deliver museum-grade collector realism. |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | `0.0` | **`15/15` printable STLs (`53/53` shells) + assembled showcase (`114,422` tris)** independently confirmed `WT=True`, `WC=True`, `0` degenerate tris, `0` voids, `0` floating shells, `0.000000 mm³` neg (9 cutters) & 7-phase pos collisions, `0.000000 mm` closure error. |
| 4. Bambu Lab P1S Build Volume & Orientation | **10.0 / 10** | `0.0` | **`15/15` `≤198.04 mm`**, `min_bed = 161.0 mm²`, `tot_bed = 47,806.7 mm²`, **`0.0000 g` mass drift** (`772.60 g`, `45.31 h`). |
| 5. Structural Strength, Walls & Overhangs | **10.0 / 10** | `0.0` | **`14/15` plates at `100.0%` DFM!** `04_chassis_core` dropped `15.01% → 9.98%` OH45; `05_torso_ribs_L_R` `6.29%` OH45; `08`/`09`/`13`/`14` all **`0.00%` OH**; tendon link waists `5.80–5.81 × 3.50 mm`; `b=7.5 mm` shifted gears `3.79×` PLA+ / `3.20×` PETG walking SF. |
| 6. Tolerances, Joints & Fasteners | **10.0 / 10** | `0.0` | Independently verified **`47/47` (`100.0%` OPEN)** bores via `dfm_engine.raycast_through_bore` (`39` mechanical + `8` `Ø2.4 mm` Pleo tendon channels); `0.75 mm` axial gear clearance both sides; `6×` M3 spacer sleeves on Plate 09. |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | `0.0` | `$15.45` PLA (`772.60 g`); clear 5-wall PETG/PLA+ callouts on Plates `09`, `13`, `14`. (`-1.0`: no pre-colored Bambu Studio `.3MF` plates exported in `outputs/trex_v9_2_pleo_apex/` yet.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **10.0 / 10** | `0.0` | **`20/20` STABLE** (`+4.60 mm` bare / `+6.25 mm` RC, `max_lift = 25.45 mm`), exact `-3.0000 mm/f` zero-skate, `0.0000 mm` stance air, `10/24` double-support, `14.00°` p2p forearm sway, `+7.40°` toe-off, `6.00°` p2p Pleo head-look yaw, `0.54°` skull pitch, `3.30 mm` Z-bob. |
| 9. Visual Verification, Renders & Documentation | **9.5 / 10** | `0.0` | Crisp pure-ASCII dual-panel `trex_v9_2_preview.png`, `0.0000 g` drift `metrics.json`, and **zero stale metadata strings**. (`-0.5`: `product_studio/app/main.py:2128` still imports `v9_1`; `INDEX.md`, `TRACKER.md`, `dashboard/index.html` still at `v8.3`; no standalone `v9.2` build guide yet.) |
| 10. Continuous Improvement, Tracking & Test Evidence | **9.0 / 10** | `0.0` | Zero-regression Wave 6 culmination achieving `14/15` @ `100.0%` DFM + full Pleo organic continuity. (`-1.0`: **`UNTESTED` physically** — zero printed plates in `idea-to-print/07_track/TRACKER.md`.) |
| **TOTAL** | **`97.0 / 100`** | **`0.0 pt`** | **Verdict: `REVISE` (`UNTESTED` — CAD Apex Reached; Ready for `.3MF` Export, Studio Sync & Physical Bench Prints)** |

---

## Independent DFM Audit — All 15 Printable Plates (`dfm_engine.py`)

*Independently executed directly on `outputs/trex_v9_2_pleo_apex/*.stl` via `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT / WC | Comps | Voids / Float | Max Dim (`mm`) | Min Comp Bed (`mm²`) | Total Bed (`mm²`) | `>45°` OH | `>60°` OH | DFM | Mass (`g`) | Drift (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v9_2_00_coupon_varABC.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `96.00` | `3,456.0` | `3,456.0` | `0.76%` | `0.45%` | **`100.0%`** | `17.26` | `0.0000` | `1.03` |
| `trex_v9_2_01_skull_upper.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `126.62` | `664.4` | `664.4` | `8.19%` | `5.58%` | **`100.0%`** | `63.16` | `0.0000` | `4.02` |
| `trex_v9_2_02_jaw_lower.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `105.18` | `1,936.1` | `1,936.1` | `9.14%` | `5.05%` | **`100.0%`** | `22.21` | `0.0000` | `1.33` |
| `trex_v9_2_03_neck_pack.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `128.27` | `220.8` | `960.0` | `15.98%` | `11.97%` | `83.3%` | `52.13` | `0.0000` | `3.16` |
| `trex_v9_2_04_chassis_core.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `170.00` | `1,728.5` | `1,728.5` | **`9.98%`** | `8.01%` | **`100.0%`** | `212.16` | `0.0000` | `12.15` |
| `trex_v9_2_05_torso_ribs_L_R.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `183.74` | `322.7` | `1,429.1` | **`6.29%`** | `6.20%` | **`100.0%`** | `77.86` | `0.0000` | `4.55` |
| `trex_v9_2_06_forearms_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `90.78` | `258.6` | `517.3` | `5.28%` | `3.79%` | **`100.0%`** | `4.27` | `0.0000` | `0.29` |
| `trex_v9_2_07_thighs_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `124.40` | `2,769.3` | `5,538.5` | `2.69%` | `2.69%` | **`100.0%`** | `36.75` | `0.0000` | `2.10` |
| `trex_v9_2_08_tibia_metatarsus_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `136.18` | `485.0` | `3,182.5` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `14.92` | `0.0000` | `0.86` |
| `trex_v9_2_09_c07arex_linkages_plate.stl` | ✅ / ✅ | `13/13` | `0 / 0` | `185.26` | `174.6` | `5,434.7` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `23.66` | `0.0000` | `1.34` |
| `trex_v9_2_10_feet_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `126.66` | `821.0` | `6,062.1` | `2.40%` | `1.45%` | **`100.0%`** | `42.26` | `0.0000` | `2.49` |
| `trex_v9_2_11_tail_segments.stl` | ✅ / ✅ | `11/11` | `0 / 0` | `198.04` | `161.0` | `2,905.8` | `8.17%` | `5.45%` | **`100.0%`** | `110.95` | `0.0000` | `6.35` |
| `trex_v9_2_12_belly_tray.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `122.00` | `5,980.9` | `5,980.9` | `2.14%` | `2.14%` | **`100.0%`** | `30.53` | `0.0000` | `1.77` |
| `trex_v9_2_13_hip_gears.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `78.56` | `175.3` | `1,695.4` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `12.89` | `0.0000` | `0.76` |
| `trex_v9_2_14_pelvic_haunch_shrouds.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `194.04` | `3,157.7` | `6,315.4` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `51.59` | `0.0000` | `3.11` |
| **TOTAL (15 Plates)** | **15/15** | **53/53** | **`0 / 0`** | **All `≤198.04`** | **All `≥161.0`** | **`47,806.7`** | *1 warn* | *Tree sup.* | **`14 @ 100%`** | **`772.60 g`** | **`0.0000 g`** | **`45.31 h`** |

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all `15` plates + assembled showcase watertight & winding-consistent, `0` degenerate tris, `0` sealed voids, `0` floating shells, all `≤198.04 mm`, `0.000000 mm³` neg & 7-phase pos collision, `0.000000 mm` closure error, `47/47` OPEN bores, `20/20` STABLE with `+6.25 mm` min RC margin, zero IP violations).
- **Active Warnings (Block `SHIP` Until Resolved):**
  - **`DN-06` / `DO-06` (Single Plate Targeted):** Only **`1 / 15`** plate — `03_neck_pack.stl` (`15.98%` OH45 / `11.97%` OH60) — remains above the `12%`/`15%` overhang threshold due to internal spherical/tendon bores; slice with **Tree Auto + White Support PLA interface (`0 mm` top Z)** in Bambu Studio.
  - **`DN-13` / `DO-13` (`.3MF` Pending):** No pre-painted Bambu Studio `.3MF` plates exported in `outputs/trex_v9_2_pleo_apex/` yet.
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** Zero physical prints logged in `idea-to-print/07_track/TRACKER.md`. Verdict MUST remain **`REVISE` (`UNTESTED`)**.

---

## Physical-Bench First-Print & Assembly Checklist

1. **First-Print Bench Pack (`~7.1 h` / `~120.3 g` total — print before the `12.15 h` chassis):**
   - `trex_v9_2_00_coupon_varABC.stl` (`17.26 g`, `1.03 h`, PLA) — verify `varA`/`varB`/`varC` bearing, M3, and servo-pocket clearances with calipers.
   - `trex_v9_2_08_tibia_metatarsus_pair.stl` (`14.92 g`, `0.86 h`, PLA) — verify sculpted gastrocnemius calf + M3 pivot smoothness.
   - `trex_v9_2_09_c07arex_linkages_plate.stl` (`23.66 g`, `1.34 h`, **5-wall PETG/PLA+**, `4 mm` outer brim for the `6×` M3 spacer sleeves) — verify patella knee-cap clearance and tendon-tapered link stiffness (`5.8 mm` waist).
   - `trex_v9_2_13_hip_gears.stl` (`12.89 g`, `0.76 h`, **5-wall PETG/PLA+**) — verify smooth `24.3 mm` CD meshing of `b=7.5 mm` profile-shifted `12T/24T` gears with zero binding.
   - `trex_v9_2_14_pelvic_haunch_shrouds.stl` (`51.59 g`, `3.11 h`, **5-wall PETG/PLA+**) — verify `608ZZ` bearing press-fit (`Ø22.25 × 3.2 mm`), `0.75 mm` axial gear clearance inside the `9.0 mm` skirt, and full gear concealment.
2. **Slicing & Bed-Adhesion Callouts for Full Kit:**
   - `01_skull_upper.stl` (`126.62 mm` tall on `664.4 mm²` occiput pad): add **`5–6 mm` outer brim** on clean Textured PEI.
   - `03_neck_pack.stl` (`15.98%` OH45): **Tree Auto + White Support PLA interface (`0 mm` top Z)**; floss `Ø2.4 mm` Pleo tendon channels after support removal.
   - `04_chassis_core.stl` (`9.98%` OH45, `12.15 h`): self-supporting `45°` gabled internal roofs — verify clean bridging on `ds3218_l/r` pockets without internal trapped supports.
   - `11_tail_segments.stl` (`tail_10` at `161.0 mm²`): clean dish-soap PEI + **`4 mm` outer brim**.
3. **Hardware & DX8 Bench Verification:**
   - Assemble with `Ø8 × 195 mm` steel hip axle + M8 shaft collars/E-clips, `608ZZ` bearings, `Ø6 mm` pinion shafts + 25T couplers, `2× M3 × 200 mm` threaded tie-rods + external nyloc nuts, and `DS3218MG` servos powered via **5V/6V 5A UBEC** with DX8 travel limits set before full-torque testing (protects printed `12T` pinion from `0.58×` locked-rotor stall).
   - Log caliper deltas & pass/fail results in `idea-to-print/07_track/TRACKER.md` to unlock `SHIP` eligibility.

---

## Mandatory Post-Loop Report

- **What I Need / Wish I Had:** Physical print & caliper logs from the `7.1 h` bench fit pack (`00`, `08`, `09`, `13`, `14`) recorded in `idea-to-print/07_track/TRACKER.md` to validate real-world P1S `12T/24T` gear backlash, `608ZZ` press-fit in the 3D-domed shroud, patella/tendon link clearance, and `Ø2.4 mm` Pleo tendon channel pull-through.
- **Anything Running Wrong or Out of Sync:**
  - `outputs/trex_v9_2_pleo_apex/` has no pre-colored Bambu Studio `.3MF` plates yet (`export_trex_v9_2_3mf_plates.py` pending in Producer lane).
  - `product_studio/app/main.py:2128` still imports `build_trex_v9_1_pleo_organic` instead of `build_trex_v9_2_pleo_apex`.
  - `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html` still list `v8.3` as the active `#006` flagship — left strictly to Producer & Website lanes per `AGENTS.md`.
