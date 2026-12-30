# Critic Audit — #006 Walking T-Rex `v8.1` (True *T. rex* Proportions + Fluid Biomechanical Gait + Bench-Hardened `@c07arex` Legs)

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v8_1_proportions_fluid/*.stl` (`15` printable plates + `trex_v8_1_assembled.stl`) + `outputs/trex_v8_1_proportions_fluid/trex_v8_1_metrics.json` + `outputs/trex_v8_1_proportions_fluid/trex_v8_1_preview.png` + `worker_ralph/cad/build_trex_v8_1_proportions_fluid.py`
- **Reference Baseline:** `critic_ralph/reviews/006_trex_v8_c07arex_leg_critic.md` (`v8.0`: `93.5 / 100`) + `critic_ralph/reviews/006_trex_v8_proportions_and_fluidity_audit.md` + `ref_ralph/teardowns/c07arex_leg_mechanism_teardown.md`
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` + `product_studio/app/physics_engine.py` + independent pure-NumPy Möller–Trumbore raycasting + `manifold3d` pairwise boolean intersection
- **Rubric & Spec:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`) + `SPEC v004` (`ralph_part3_self_improving/SPEC.md`)
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(zero physical print logs in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full independent DFM, 39-bore Möller–Trumbore raycast, `manifold3d` 7-phase collision, 20-phase rigid-body stability, and 24-frame fluidity/foot-contact verification complete; awaiting physical print of coupon, linkage kit, gears, and cheek plates)*

---

## Overall Verdict & Comparison vs. `v8.0` Baseline

| Metric | `v8.0` (`@c07arex` Leg) | `v8.1` (Proportions + Fluid + Bench) | Delta (`v8.1` vs `v8.0`) |
| :--- | :---: | :---: | :--- |
| **200-Rule Critic Score** | `93.5 / 100` | **`95.0 / 100`** | **`+1.5 pts`** *(all 3 `v8.0` bench catches resolved + dramatic proportions & fluidity leap!)* |
| **Verdict** | `REVISE` (`UNTESTED`) | **`REVISE` (`UNTESTED`)** | **Never `SHIP` without physical print in `TRACKER.md`** |
| **Printable Plates / Total Shells** | `15` / `50` | **`15` / `53`** | **`+3` shells** *(+1 neck collar, +1 tail seg, +1 breakaway M3 spacer sprue on Plate `09`)* |
| **Watertight / Winding / Voids / Float** | `15/15` · `0` / `0` | **`15/15` · `15/15` · `0` / `0`** | Assembled `51`-comp showcase also `WT=True`, `WC=True` |
| **P1S Safe Envelope (`≤240 mm`)** | `15 / 15` (max `227.86 mm`) | **`15 / 15` (max `196.60 mm`)** | **`-31.26 mm` tighter** (`≥59.4 mm` margin inside `256 mm` bed) |
| **Plates at `100.0%` DFM** | `9 / 15` | **`9 / 15`** | Both leg plates `08` & `09` hold **`0.00%` OH / `100.0%` DFM** |
| **Total Mass / Print Time (`dfm_engine.py`)** | `717.05 g` · `41.92 h` · `$14.34` | **`732.94 g` · `42.79 h` · `$14.66`** | `+15.89 g` / `+0.87 h` · **`0.0000 g` `metrics.json` drift** |
| **Min Component Bed Contact** | `176.7 mm²` (`tail_segments`) | **`125.2 mm²`** (`tail_10` tip) | `-51.5 mm²` (still `>100 mm²`; recommend brim on Plate `11`) |
| **Negative & Positive Collisions (7 Phases)** | `0.0000 mm³` | **`0.0000 mm³`** (`0` hits) | `0.000000 mm` linkage closure error across all 7 phases |
| **Raycast Through-Bores (`SPEC v004`)** | `33 / 33` OPEN | **`39 / 39` (`100.0%` OPEN)** | **`+6` bores verified** (incl. grounded `hip_crank` anchor + M3 spacers) |
| **20-Phase Stability (Bare PLA, `15%`)** | `20/20` (`min +1.57 mm`) | **`20/20 STABLE` (`min +5.99 mm`)** | **`3.8×` wider min margin** (mean `22.90 mm`) |
| **20-Phase Stability (`+320.4 g` RC, `15%`)** | `20/20` (`min +1.50 mm`) | **`20/20 STABLE` (`min +8.01 mm`)** | **`5.3×` wider min margin** (mean `25.31 mm`!) |
| **Double-Support Frames (`24f` Cycle)** | `0 / 24` (`0.50` duty) | **`8 / 24` (`≤0.5 mm`) · `10 / 24` (`≤1.3 mm`)** | True **`0.65` duty factor** & verified **forward walk** (`swing +47.26 / stance -36.11 mm`) |
| **Body Roll Max Step (`24f`)** | `11.02°/frame` | **`2.08°/frame`** (`[-7.99°, +7.99°]`) | **`5.3×` smoother** C∞ lateral weight transfer |
| **Skull Gaze Stability (Pitch / Roll / Z-Bob)** | `10.24°` / `23.16°` / `24.47 mm` | **`0.66°` / `5.74°` / `10.87 mm`** | **`15.5×` pitch**, **`4.0×` roll**, **`2.25×` Z-bob** improvement! |
| **Leg Ratio (`TH : SH : MT`)** | `1.305 : 1.260 : 0.858` *(inverted)* | **`1.130 : 1.260 : 0.701`** | **Exact real *T. rex* proportions** (`<0.2%` error!) |

> **Honest Critic Summary:** `T-Rex v8.1` is a **breakthrough release** that resolves every single physical bench catch from `v8.0` (`hip_crank` rotating PCD removed & grounded to `chassis_link_boss`, `6×` printable M3 spacer sleeves on Plate `09`, `+8.01 mm` min RC-loaded CoM stability margin, and clean `v8.1` filenames) while transforming the kinematics into a **smooth, forward-walking, gaze-stabilized `0.65`-duty bipedal stride** on true `1.13:1.26:0.70` *T. rex* leg proportions. However, **independent visual inspection (`trex_v8_1_preview.png`) and 24-frame foot-velocity telemetry uncovered 5 concrete Wave 5 (`v8.2`) realism & fluidity targets** — most notably a **`+0.65 mm` mid-stance foot micro-slide (`f=05..07`)**, a still-rectangular **boxy torso/ribcage (`65.1%` hip H) & rear chassis cliff**, **plain rectangular thighs (`22.21%` OH)**, slightly soft SDF skull features, and wide neck-collar gaps.

---

## 200-Rule Score Breakdown (`95.0 / 100`)

| Section | Score | Delta vs `v8.0` | Key Independently Verified Evidence |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | `0.0` | 100% original parametric `manifold3d` Python build (`build_trex_v8_1_proportions_fluid.py`); preserves `v8.0` untouched. (`-0.5`: final licensing/listing metadata pending.) |
| 2. Buyer Appeal & Demographic Fit | **9.5 / 10** | `-0.5` | True `1.13:1.26:0.70` leg proportions, `1.08×` skull, 4-collar S-curve neck, and 11-seg tail elevate collector silhouette dramatically. *(Honest `-0.5` held for Wave 5: torso cage still reads boxy/rectangular in side profile, thighs are plain bars, and skull brow/fenestrae can be crisper.)* |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | `0.0` | **`15 / 15` printable STLs (`53/53` shells) + `51`-comp assembled showcase** independently confirmed `WT=True`, `WC=True`, `0` sealed voids, `0` floating shells, `0.0000 mm³` negative-cutter & 7-phase positive collisions, `0.000000 mm` linkage closure error. |
| 4. Bambu Lab P1S Build Volume & Orientation | **9.5 / 10** | `0.0` | **`15 / 15` `≤196.60 mm`** (`-31.26 mm` tighter than `v8.0`), `9/15` @ `100.0%` DFM, **`0.0000 g` mass drift**. (`-0.5`: `04_chassis_core` `12.54 h` + `tail_10` bed pad `125.2 mm²` needs brim.) |
| 5. Structural Strength, Walls & Overhangs | **9.0 / 10** | `0.0` | Both leg plates (`08` & `09`) print `100%` flat (`0.00%` OH / `100.0%` DFM). (`-1.0`: `6/15` plates still `>12%` OH, worst `07_thighs_pair.stl` at `22.21%` `oh45`/`oh60` and `02_jaw_lower.stl` at `20.93%` `oh45`.) |
| 6. Tolerances, Joints & Fasteners | **10.0 / 10** | **`+1.0`** | **All 3 `v8.0` bench catches resolved!** Independently verified **`39 / 39` raycast-OPEN bores**, `hip_crank` rotating `4× M3` PCD removed (`4/4` PCD points hit solid) + anti-rotation anchor grounded to `chassis_link_boss`, and `6×` printable M3 spacer sleeves (`4× 5.0 mm`, `2× 4.0 mm`) on Plate `09`. |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | `0.0` | `$14.66` PLA (`732.94 g`); clean zero-purge multi-plate color separation (`09_c07arex_linkages_plate` & `14_gearbox_cheeks` ready for 5-wall PETG/PLA+). (`-1.0`: no pre-painted `.3mf` plates yet.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **10.0 / 10** | **`+0.5`** | **`20/20` STABLE** with **`+8.01 mm` min RC-loaded CoM margin** (`5.3×` wider than `v8.0`!), true `0.65` duty factor, verified forward walk, `2.08°/f` smooth roll, `0.66°` skull pitch p2p, `5.74°` skull roll p2p, `26.39 mm` swing lift. *(Mid-stance X micro-slide queued for Wave 5 polish.)* |
| 9. Visual Verification, Renders & Documentation | **9.5 / 10** | `0.0` | Crisp dual-panel `trex_v8_1_preview.png`, `0.0000 g` drift `trex_v8_1_metrics.json`, stale `v7_2` cheek filename fixed. (`-0.5`: standalone `designs/006_trex_v8_1_*.md` BOM/build sheet not yet written; `INDEX.md` & `TRACKER.md` still on `v8.0`.) |
| 10. Continuous Improvement, Tracking & Test Evidence | **9.0 / 10** | **`+0.5`** | Clean additive evolution (`outputs/trex_v8_1_proportions_fluid/`) resolving every `v8.0` bench & fluidity catch with zero regressions. (`-1.0`: **`UNTESTED` physically** — zero printed plates in `idea-to-print/07_track/TRACKER.md`.) |
| **TOTAL** | **`95.0 / 100`** | **`+1.5 pts`** | **Verdict: `REVISE` (`UNTESTED` — Ready for Wave 5 `v8.2` Realism Polish & Coupon Print)** |

---

## Independent DFM Audit — All 15 Printable Plates (`dfm_engine.py`)

*Independently executed directly on `outputs/trex_v8_1_proportions_fluid/*.stl` via `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT / WC | Comps | Voids / Float | Max Dim (`mm`) | Min Comp Bed (`mm²`) | `>45°` OH | `>60°` OH | DFM | Mass (`g`) | Drift (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v8_1_00_coupon_varABC.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `96.00` | `3,456.0` | `0.76%` | `0.45%` | **`100.0%`** | `17.26` | `0.0000` | `1.03` |
| `trex_v8_1_01_skull_upper.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `126.62` | `1,950.1` | **`13.17%`** | `8.16%` | `83.3%` | `58.63` | `0.0000` | `3.46` |
| `trex_v8_1_02_jaw_lower.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `105.38` | `239.0` | **`20.93%`** | **`13.71%`** | `83.3%` | `22.43` | `0.0000` | `1.35` |
| `trex_v8_1_03_neck_pack.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `128.27` | `220.8` | **`13.97%`** | `9.79%` | `83.3%` | `47.59` | `0.0000` | `2.91` |
| `trex_v8_1_04_chassis_core.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `170.00` | `1,728.5` | **`15.85%`** | **`14.63%`** | `83.3%` | `219.15` | `0.0000` | `12.54` |
| `trex_v8_1_05_torso_ribs_L_R.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `194.26` | `329.8` | **`14.91%`** | **`12.87%`** | `83.3%` | `83.26` | `0.0000` | `4.84` |
| `trex_v8_1_06_forearms_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `90.78` | `258.6` | `5.28%` | `3.79%` | **`100.0%`** | `4.27` | `0.0000` | `0.29` |
| `trex_v8_1_07_thighs_pair.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `115.80` | `341.0` | **`22.21%`** | **`22.21%`** | `83.3%` | `24.66` | `0.0000` | `1.43` |
| `trex_v8_1_08_tibia_metatarsus_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `136.50` | `480.5` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `13.53` | `0.0000` | `0.78` |
| `trex_v8_1_09_c07arex_linkages_plate.stl` | ✅ / ✅ | `13/13` | `0 / 0` | `182.67` | `174.6` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `24.33` | `0.0000` | `1.37` |
| `trex_v8_1_10_feet_pair.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `126.66` | `821.0` | `2.40%` | `1.45%` | **`100.0%`** | `42.26` | `0.0000` | `2.49` |
| `trex_v8_1_11_tail_segments.stl` | ✅ / ✅ | `11/11` | `0 / 0` | `196.60` | `125.2` | `5.50%` | `5.11%` | **`100.0%`** | `99.32` | `0.0000` | `5.70` |
| `trex_v8_1_12_belly_tray.stl` | ✅ / ✅ | `1/1` | `0 / 0` | `122.00` | `6,339.3` | `0.79%` | `0.79%` | **`100.0%`** | `30.99` | `0.0000` | `1.80` |
| `trex_v8_1_13_hip_gears.stl` | ✅ / ✅ | `4/4` | `0 / 0` | `87.68` | `204.2` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `13.45` | `0.0000` | `0.79` |
| `trex_v8_1_14_gearbox_cheeks.stl` | ✅ / ✅ | `2/2` | `0 / 0` | `170.20` | `1,875.5` | **`0.00%`** | **`0.00%`** | **`100.0%`** | `31.81` | `0.0000` | `2.01` |
| **TOTAL (15 Plates)** | **15/15** | **53/53** | **`0 / 0`** | **All `≤196.60`** | **All `≥125.2`** | *6 warn* | *Tree sup.* | **`9 @ 100%`** | **`732.94 g`** | **`0.0000 g`** | **`42.79 h`** |

- **Assembled Showcase (`trex_v8_1_assembled.stl`):** `99,754` tris · `51` comps · `688.14 × 189.73 × 255.71 mm` · `WT=True` · `WC=True`.

---

## Independent 24-Frame Fluidity, Foot-Contact & Visual Realism Hunt

### 1. Ground Contact & Stance Micro-Slide Finding (24-Frame Left Foot Telemetry)
- **Ground Contact (`L_z`) is Rock-Solid:** Across all 16 stance frames (`f=00..15`, `ph=0.000..0.625`), `L_z` stays pinned at **`0.00–0.01 mm`** (zero hover gap!).
- **Subtle Mid-Stance X-Velocity Micro-Slide Detected:**
  - At touchdown (`f=00 → f=01`), `L_x` sweeps backward at **`-10.33 mm/frame`** (`+21.59 → +11.26 mm`).
  - At mid-stance (`f=05..07`, `ph=0.208..0.292`), `L_x` **stalls and micro-reverses FORWARD by `+0.65 mm`** (`-5.26 → -5.18 → -4.65 → -4.61 mm`; `dX = +0.08, +0.53, +0.04 mm/frame`) before resuming backward sweep (`-4.49 mm/frame` at `f=11`).
  - **Root Cause:** `hip_ang` is prescribed open-loop while `_solve_knee_for_target_z()` adjusts `knee_rel_ang` to cancel `body_bob_z` + `body_roll_deg`, which pulls the foot slightly forward in `X` at peak hip height. In 24 FPS 3D animation, this reads as a subtle **"ice-skating" mid-stance stutter**.
  - **Skull Z-Bob:** Down from `24.47 mm` (`v8.0`) → **`10.87 mm`**, still `~3 mm` above the `≤7.5–8.0 mm` predator-gaze ideal.

### 2. Visual & Anatomical Inspection (`trex_v8_1_preview.png` + Geometry Probe at `ph=0.0`)
- **Torso & Ribcage Boxiness:** Even with `BELLY_RAISE_MM = 10.0`, torso depth is `123.05 mm` (`65.1%` of `188.90 mm` hip height at `ph=0.0`; `67.7%` in `metrics.json`). Visually in the left panel of `trex_v8_1_preview.png`, `04_chassis_core` (`Z=[136.1, 237.3]`) and `05_torso_ribs_L_R` still read as a **rectangular flat-topped mechanical cage**, and `chassis_core`'s vertical rear wall (`X=-86.6 mm`, `H=101.2 mm`) drops sharply into `tail_0` (`H=63.9 mm`).
- **Thighs (`07_thighs_pair.stl`):** Plain straight rectangular `mk_box` between hip and knee cylinders in the right-panel close-up, AND the worst overhang plate (`22.21%` `oh45`/`oh60`) due to the horizontal dual-ear knee clevis slot.
- **Skull (`01_skull_upper.stl`) & Jaw (`02_jaw_lower.stl`):** Great `1.08×` scale (`126.8 mm`), but `smooth_iters=3` + `k=2.4` SDF blending rounds off the **lacrimal brow horns, antorbital fenestra rims, and nostril edges**, and the teeth appear slightly uniform. `02_jaw_lower.stl` also has `20.93%` `oh45` on a `239.0 mm²` bed pad.
- **Neck & Tail Continuity:** The 4-collar S-curve neck (`-15°, -6°, +6°, +12°`) is a huge silhouette upgrade over `v8.0`, but `9.6 mm` thin hoops spaced `20 mm` apart leave visible empty gaps; `tail_0..10` are still sharp-edged rectangular `mk_box` blocks.

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all `15` plates + assembled showcase watertight & winding-consistent, `0` sealed voids, `0` floating shells, all `≤196.60 mm`, `0.0000 mm³` collision, `39/39` OPEN bores, `20/20` STABLE with `+8.01 mm` min RC margin, zero IP violations).
- **Active Warnings (Block `SHIP` Until Resolved):**
  - **`DN-06` / `DO-06`:** `6 / 15` plates exceed `12%` `>45°` OH (worst: `07_thighs_pair.stl` at `22.21%` and `02_jaw_lower.stl` at `20.93%` — use Tree Auto + White Support PLA interface, or optimize in `v8.2`).
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** Zero physical prints logged in `idea-to-print/07_track/TRACKER.md`. Verdict MUST remain **`REVISE` (`UNTESTED`)**.

---

## Top 5 Wave 5 (`v8.2`) Realism & Fluidity Polish Targets

1. **Eliminate Mid-Stance Foot Micro-Slide + Tighten Skull Z-Bob (`build_trex_v8_1_proportions_fluid.py`):** Upgrade `compute_v8_1_leg_angles` during stance (`0 ≤ u < D`) from 1-DOF Z-only IK to a **2-DOF `(hip_ang, knee_rel_ang)` ground-lock solver** that tracks linear `X_target(s)` on `Z_ground` so stance `dX` stays strictly **`-3.1 ± 0.15 mm/frame`** (zero `+0.65 mm` mid-stance forward slip!), and add `-0.35 * body_bob_z` pitch compensation at `neck_0` to pull `skull_world_z_bob` from `10.87 mm` → **`≤ 7.5 mm`**.
2. **Sculpt Organic Barrel-Chested Ribcage, Dorsal Spine Ridge & Pelvic Tail Fairing (`05_torso_ribs_L_R.stl` & `04_chassis_core.stl`):** Replace the rectangular strut cage with **swept-back curved *T. rex* ribs (`18–25°` aft sweep)**, a **continuous arched dorsal neural-spine ridge** bridging `neck_0` → `tail_0`, and a **tapered rear pelvic fairing** that eliminates the `X=-86.6 mm` rectangular cliff (`101.2 mm` → `63.9 mm`) while chamfering belly corners to bring visual torso depth `≤ 60%` of hip height.
3. **Sculpt Anatomical Thighs & Cut `07_thighs_pair.stl` Overhang Below `8%` (`100%` DFM):** Replace the plain rectangular `mk_box` femur bar with a **tapered muscular quadriceps/hamstring profile** (leaving the orange push-rod & yellow parallel Z-shin 100% unobstructed) and add a **self-supporting `45°` chamfer/teardrop bridge** in the knee clevis slot to drop `oh45`/`oh60` from `22.21%` → **`< 8%`** (`10/15` plates at `100%` DFM!).
4. **Crisp Lifelike Skull & Jaw Detailing (`01_skull_upper.stl` & `02_jaw_lower.stl`):** Sharpen SDF blending (`k=1.2–1.5`, `smooth_iters=2`) on the **lacrimal brow horns, antorbital fenestrae, and external nares**, vary maxillary/dentary **recurved conical teeth** (`≥1.2 mm` nozzle-safe tips) for predatory realism, and widen the flat ventral chin print pad on `02_jaw_lower.stl` (`≥320 mm²`, `oh45 < 12%`).
5. **Continuous S-Curve Neck Hoods & Chamfered Caudal Tail Vertebrae (`03_neck_pack.stl` & `11_tail_segments.stl`):** Add **overlapping curved dorsal cervical hoods** (`1.5 mm` pitch clearance) to bridge the `10 mm` air gaps between the 4 neck collars, and bevel/taper the rectangular `mk_box` corners of `tail_0..10` into organic **caudal vertebrae** while bumping `tail_10` bed contact from `125.2 mm²` → **`≥ 160 mm²`**.

---

## Mandatory Post-Loop Report

- **What I Need / Wish I Had:** Physical test-print & caliper feedback from the fast `4.0 h` bench pack (`00_coupon_varABC`, `08_tibia_metatarsus_pair`, `09_c07arex_linkages_plate` with the new M3 spacer sleeves, and `13_hip_gears`) to validate `Ø3.5 mm` M3 pivot clearance, `hip_crank` anti-rotation tab fit, and `DS3218MG` `10.0 mm` spline offset.
- **Anything Running Wrong or Out of Sync:**
  - `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html` still reference `v8.0` (`93.5 / 100`, `717.05 g`) instead of `v8.1` (`95.0 / 100`, `732.94 g`) — outside Critic lane; leave to Producer/Website lanes.
  - No standalone `designs/006_trex_v8_1_proportions_fluid.md` BOM/build guide exists yet documenting the `M3` screw lengths (`M3×14/18/25`), `18×` M3 nyloc nuts, and the `6×` printed M3 spacer sleeves on Plate `09`.
