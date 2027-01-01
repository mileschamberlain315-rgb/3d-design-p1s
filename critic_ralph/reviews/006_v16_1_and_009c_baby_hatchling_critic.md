# Independent Critic Audit — `#006 Adult Apex T-Rex v16.1` & `#009C Cute Baby Hatchling T-Rex`

- **Critic Lane:** `critic_ralph/` (Independent Critic — strictly read-only on `worker_ralph/`, `designs/`, `product_studio/`)
- **Audited Editions:**
  1. **`#006 Adult Apex T-Rex v16.1`** — [build_trex_v16_1_adult_4hinge.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v16_1_adult_4hinge.py), [trex_v16_1_manifest.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v16_1_adult_4hinge/trex_v16_1_manifest.json), [trex_v16_1_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v16_1_adult_4hinge/trex_v16_1_preview.png)
  2. **`#009C Cute Baby Hatchling T-Rex`** — [build_trex_baby_hatchling.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_baby_hatchling.py), [metrics.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_baby_hatchling/metrics.json), [trex_baby_hatchling_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_baby_hatchling/trex_baby_hatchling_preview.png)
- **Independent Verification Engine:** Live `manifold3d` (`trimesh.boolean.intersection(..., engine="manifold")`) + 9-corner `±22° Yaw × ±15° Pitch` rigid SVD length & closure audit + swept rotary horn & insertion checks + 20-phase Walk/Run physics stability (`analyze_mesh_physics`) + reloaded `.stl`/`.3mf` DFM audit (`audit_p1s_dfm`)
- **Physical Print Status (Both Editions):** **`UNTESTED — physical print required`** (No `SHIP` awarded; mandatory `-10.0 pts` untested deduction retained on both editions per [CRITIQUE_RULES.md](file:///Users/mileschamberlain/3d-design-p1s/rules/CRITIQUE_RULES.md))

---

## Executive Scoreboard & Verdicts

| Edition | Score | Physical Status | Verdict | P0 | P1 | P2 | Key Takeaway |
| :--- | :---: | :---: | :---: | :-: | :-: | :-: | :--- |
| **`#006 Adult Apex T-Rex v16.1`** | **`89.0 / 100.0`** | `UNTESTED` | **`READY_FOR_TEST_PRINT (UNTESTED)`** | **0** | **0** | **2** | True 4-hinge physical `neck_pushrod_l/r` + `head_tiebar_l/r` (`0.000000 mm` SVD drift, `0.000000 mm³` collision), `15/15` plates `100%` DFM, fierce Adult Apex silhouette. |
| **`#009C Cute Baby Hatchling`** | **`84.0 / 100.0`** | `UNTESTED` | **`REVISE (UNTESTED)`** | **0** | **2** | **0** | Adorable exaggerated baby proportions, `9/9` plates `100%` DFM, rock-solid `20/20` Walk/Run stability — **BUT** lacks physical `head_tiebar_l/r` + 2 head-side hinges (P1-1) and hits `86.61°` near-toggle horn angle with `0.4005 mm` closure clamp under combined walk roll + `Y+22°/P-15°` (P1-2). |

---

## 1. `#006 Adult Apex T-Rex v16.1` — **`89.0 / 100.0`** (`READY_FOR_TEST_PRINT (UNTESTED)`)

### Independent Verification Matrix
| Audit Check | Independent Result | Status |
| :--- | :--- | :---: |
| **Reloaded Plates (`.stl` + `.3mf`)** | **`15/15 PASS`** @ `100.0%` DFM; all watertight, all valid `.3mf` zips (`3 entries`, `.model` verified), exact component counts, `0` floating parts, all `≤ 240 mm`, max `OH45 = 7.92%`, `812.16 g` PLA, `47.65 h` P1S | **PASS** |
| **4-Hinge Neck: Reloaded Plate 09 Linkage Lengths** | `17/17` components; `neck_pushrod_l/r` = **`65.8304 mm`** overall (`59.0304 mm` c2c, 2/2 exact); `head_tiebar_l/r` = **`73.9744 mm`** overall (`67.5744 mm` c2c, 2/2 exact) | **PASS** |
| **4-Hinge Neck: 9-Corner `±22° Yaw × ±15° Pitch` SVD Drift** | `pushrod_l = 0.000000 mm`, `pushrod_r = 0.000000 mm`, `tiebar_l = 0.000000 mm`, `tiebar_r = 0.000000 mm`; max closure error = **`0.000000 mm`** on both pairs; gaze-stabilized head articulation `pitch ∈ [-6.19°, +6.93°]`, `yaw ∈ [-4.14°, +4.14°]` | **PASS** |
| **4-Hinge Neck: 9-Corner `manifold3d` Collisions (34 pairs)** | **`0` hits (`0.000000 mm³`)** across all 9 corners (`pushrods`, `tiebars`, `neck_0..3`, `skull`, `jaw`, `yoke`, `strap`, `chassis_core`, `rib_l/r`) | **PASS** |
| **All 6 Real Servos + Ears (`Gate 2C`)** | `2× DS3218MG` hips + `2× SPT4412LV` bilateral neck + `1× MG996R` tail + `1× MG90S` cranium jaw: **`0.000000 mm³`** (`0` hits) vs `04a`, `04b`, `04c`, `05_rib_l/r`, and scaled `01_skull_upper` | **PASS** |
| **Swept Neck Horns & Lateral Insertion (`Gate 2D`)** | 9-corner max solved horn angle = **`52.54°`**. Swept horn clears **`0.000000 mm³`** up to **`±65.0°`** (see P2-1 for `±75°..±82°` over-travel). Lateral `±Y` insertion (`0..70 mm`, 12 steps): **`0.000000 mm³`**. L/R `SPT4412LV` central spine = **`8.50 mm`** (`≥ 2.0 mm`) | **PASS** |
| **Gate 2B LiPo Fit (`69 × 35 × 18 mm`)** | vs `04a_chassis_core` = **`0.000000 mm³`**, vs `12_belly_tray` = **`0.000000 mm³`** | **PASS** |
| **Gate 3B/4B Arc Slot & Jaw/Tail Extremes** | Arc slot radial error = `0.000000 mm`, solid outer/inner/stop walls (`276.4 / 206.6 / 52.3 mm³`), open channel `0.000000 mm³`; Jaw `0°/38°` & Tail `±20°` `manifold3d` collision = **`0.000000 mm³`** | **PASS** |
| **X-Surge, High-Lift, Toe Curl & `20/20` Stability** | Pelvis X-surge = **`0.000000 mm`** (Walk & Run); Lift = **`43.64 mm`** Walk / **`48.08 mm`** Run (`D=0.54`); Foot pitch `[-12°, +45°]`, Toe curl `[-42°, +42°]` Walk / `[-44°, +44°]` Run; Stability: Walk **`20/20`** bare (`13.97 mm`) & **`20/20`** RC (`13.25 mm`), Run **`20/20`** bare (`7.22 mm`) & **`20/20`** RC (`6.30 mm`) | **PASS** |
| **Visual Proportions (`trex_v16_1_preview.png`)** | `740.1 × 161.4 × 262.6 mm`: unmistakably fierce Adult Apex silhouette — horned Sue/Stan supraorbital brow, deep heavy adult mandible, raised epaxial dorsal crest, massive caudofemoralis tail base, crisp gold pushrods + emerald head tie-bars + cyan Cardan gimbal | **PASS** |

### Findings (`#006 Adult Apex v16.1`)
- **P0 Blockers:** None (`0`).
- **P1 Defects:** None (`0`).
- **P2 Minor Polish (`-1.0 pt`):**
  1. **P2-1 — `SPT4412LV` Horn Over-Travel Margin Past `±72°`:** The 9-corner operating envelope peaks at `|angle| = 52.54°` and clears `0.000000 mm³` all the way to `±65.0°`, so normal operation is 100% collision-free. However, if a servo is accidentally over-driven during bench centering to `±75°` (`1.34 mm³`) or `±82°` (`3.98 mm³`), the outer horn tip grazes the lower front lip of `05_torso_clamshell_l/r`. Lowering `horn_pocket_mask` Z-bottom by `~2.5 mm` in `build_v16_1_torso_clamshell()` would make even `±82°` over-travel `0.000000 mm³`.
  2. **P2-2 — Passive Body-Side Lugs at `(63.0, ±29.0, 9.0)` Documentation:** The 2 body-side hinge lugs sculpted onto `04a_chassis_core` at `BODY_SIDE_HINGE_XYZ_V16_1 = (63.0, ±29.0, 9.0)` have `0.000000 mm³` collision, but no rigid linkage connects to them (the active body-side bilateral actuation is via the L/R `SPT4412LV` servo horns at `(46.0, ±38.5, 26.0)`). Document them explicitly in the assembly guide as optional passive stabilizer/cable tie-downs so builders aren't looking for a missing third rod pair.

### Hard-20 Gate (`#006 v16.1`)
- **20 Don'ts:** `0` critical fails (`DN-01`..`DN-20` clear; `UNTESTED` honestly labeled per `DN-19`).
- **20 Do's:** `19/20` complete in CAD; `DO-09` (`varA`/`varB`/`varC` coupon plate exported as `trex_v16_1_00_coupon_varABC.stl/.3mf`) awaits physical P1S print.

---

## 2. `#009C Cute Baby Hatchling T-Rex` — **`84.0 / 100.0`** (`REVISE (UNTESTED)`)

### Independent Verification Matrix
| Audit Check | Independent Result | Status |
| :--- | :--- | :---: |
| **Reloaded Plates (`.stl` + `.3mf`)** | **`9/9 PASS`** @ `100.0%` DFM; all watertight, all valid `.3mf` zips (`3 entries`, `.model` verified), exact component counts, `0` floating parts, ALL **`≤ 220 mm`**, max `OH45 = 6.98%`, `338.36 g` PLA, `20.30 h` P1S | **PASS** |
| **4-Hinge Neck Architecture & Reloaded Plate 06** | Plate 06 (`15/15` components) has `neck_pushrod_l/r` (**`57.9429 mm`** overall / `52.3429 mm` c2c, 2/2 exact), **but NO `head_tiebar_l/r` and NO bilateral head-side hinge lugs on `01_skull_upper`** (skull is mounted on a single central occipital hinge at fixed `+4.0°` pitch) — **see P1-1** | **P1 FAIL** |
| **9-Corner `±22° Yaw × ±15° Pitch` SVD Drift & Closure** | Static bench test (`body_roll = 0°`): `pushrod_l/r` SVD drift = `0.000000 mm`, closure error = `0.000000 mm`, `manifold3d` collisions (25 pairs) = `0` hits (`0.000000 mm³`). **HOWEVER**, under Walk gait roll (`gait_phase = 0.0`) at `Y+22° / P-15°`, right horn hits **`+86.61°`** and clamps `asin(ratio)` at `1.0`, causing **`0.400474 mm`** rigid closure error (`Y+22°/P+15°` = `-83.97°`, `Y-22°/P+15°` = `-82.01°`) — **see P1-2** | **P1 FAIL** |
| **All 6 Real Servos + Ears + Swept Horns (`Gate 2C`)** | `2× MG92B` hips + `2× MG90S` neck + `1× MG90S` tail + `1× MG90S` jaw + `Rx/UBEC`: **`0.000000 mm³`** (`0` hits) across chassis, yoke, strap, clamshells, and skull. Swept neck horns clear **`0.000000 mm³`** at `±82°`, `±87°`, AND `±90°`! | **PASS** |
| **Insertion Paths & Solid Walls/Spines (`Gate 2D`)** | Both `+Z` top drop-in (`0..50 mm`) AND `±Y` lateral (`0..50 mm`) insertion of L/R `MG90S` neck servos: **`0.000000 mm³`**! Solid walls: L/R neck spine = `3.00 mm` envelope (`2.2 mm` cutters), L/R hip spine = `2.00 mm`, MG92B-to-LiPo floor = `9.65 mm` envelope (`2.0 mm` cutters), skull roof above jaw `MG90S` = `16.59 mm` outer (`13.53 mm` crest) — all `≥ 2.0 mm` | **PASS** |
| **Gate 2B LiPo Fit (`55.0 × 30.0 × 12.5 mm`)** | vs `04a_chassis_core` = **`0.000000 mm³`**, vs `12_belly_tray` = **`0.000000 mm³`** | **PASS** |
| **Gate 3B/4B Arc Slot & Jaw/Tail Extremes** | Arc slot radial error = `0.000000 mm`, solid outer/inner/stop walls (`88.3 / 62.9 / 16.8 mm³`), open channel `0.000000 mm³`; Jaw `0°/38°` & Tail `±20°` `manifold3d` collision = **`0.000000 mm³`** | **PASS** |
| **X-Surge, High-Lift, Toe Curl & `20/20` Stability** | Pelvis X-surge = **`0.000000 mm`** (Walk & Run); Lift = **`32.49 mm`** Walk / **`33.50 mm`** Run (`≥ 28 mm`); Foot pitch `[-12°, +45°]`, Toe curl `[-42°, +42°]` (Walk & Run); Stability: Walk **`20/20`** bare (`15.29 mm`) & **`20/20`** RC (`15.72 mm`), Run **`20/20`** bare (`10.28 mm`) & **`20/20`** RC (`11.31 mm`) | **PASS** |
| **Visual Proportions (`trex_baby_hatchling_preview.png`)** | `421.3 × 118.4 × 191.9 mm`: nailed exaggerated cute baby hatchling look — oversized domed head, huge expressive eye sockets, blunt chubby snout, smiling open baby jaw, plump compact torso, chunky legs, oversized 3-toed feet, perky 8-segment tail | **PASS** |

### Findings (`#009C Cute Baby Hatchling`)
- **P0 Blockers:** None (`0` — static bench geometry is watertight, collision-free, and 100% printable as a 2-pushrod bilateral Cardan neck).
- **P1 Defects (`-6.0 pts`):**
  1. **P1-1 (`-3.5 pts`) — Missing Physical 2 Head-Side Bilateral Hinges & `head_tiebar_l/r`:** Both [build_trex_baby_hatchling.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_baby_hatchling.py#L113-L115) (`2 Body Hinges + Articulated Mid-Neck + 2 Head Hinges`) and the 4-hinge brief specify 2 body + 2 head bilateral hinges, yet `#009C` only implements the 2 bilateral body pushrods (`neck_pushrod_l/r`) driving `neck_1` and mounts the skull on a single fixed-angle central occipital hinge (`R_sk = +4.0°` Y-pitch). Plate 06 has `0` head tie-bars (`15` components total), and `01_skull_upper` has `0` bilateral head-side hinge lugs. Either add physical `head_tiebar_l/r` + bilateral head-side lugs on `01_skull_upper` & `neck_0` (matching `#006 v16.1`), or update the spec/docs so `#009C` honestly claims a 2-pushrod bilateral Cardan neck.
  2. **P1-2 (`-2.5 pts`) — Near-Toggle `86.61°` Horn Angle & `0.4005 mm` Rigid Closure Clamp Under Combined Walk Roll + Extreme `Y+22°/P-15°`:** At `Y+22°/P+15°` (`L = -83.97°`), `Y-22°/P+15°` (`R = -82.01°`), and Walk `gait_phase = 0.0` at `Y+22°/P-15°` (`R = +86.61°`, `err = 0.400474 mm`), the `MG90S` neck servo horns approach mechanical toggle (`90°`) and exceed nominal `±60°` RC servo travel. Adjusting `NECK_SERVO_HORN_R_BABY` (e.g. `18.0 -> 20.5 mm` or reducing `NECK_HORN_EYE_Y_BABY` lever slightly) and removing the `-1.6 mm` manual shortening on `NECK_PUSHROD_LEN_BABY` (`L160`) will bring all 9 corners + gait roll well inside `±60°` with `0.000000 mm` closure error.

### Hard-20 Gate (`#009C Baby Hatchling`)
- **20 Don'ts:** `0` critical fails (`DN-01`..`DN-20` clear; `UNTESTED` honestly labeled).
- **20 Do's:** `19/20` complete in CAD (`trex_baby_hatchling_00_coupon_varABC.stl/.3mf` exported); `DO-09` awaits physical P1S print.

---

## Top 5 Concrete Fixes & Next Round Priority

1. **`#009C` P1-1 (`worker_ralph/cad/build_trex_baby_hatchling.py`):** Add physical `head_tiebar_l/r` (on Plate 06 → `17` components) + 2 bilateral head-side hinge lugs on `01_skull_upper` + middle-neck lugs on `neck_0` + 2-DOF rigid closure solver (mirroring `#006 v16.1`), **OR** re-label `#009C` honestly as a 2-pushrod bilateral Cardan neck.
2. **`#009C` P1-2 (`worker_ralph/cad/build_trex_baby_hatchling.py:L131-L160`):** Re-tune `NECK_SERVO_HORN_R_BABY` / `NECK_HORN_EYE_Y_BABY` / `NECK_PUSHROD_LEN_BABY` (remove `-1.6 mm` offset) so all 9 extreme `±22° × ±15°` corners stay `≤ 60°` servo horn travel and `0.000000 mm` closure error even under active Walk/Run body roll.
3. **`#006 v16.1` P2-1 (`worker_ralph/cad/build_trex_v16_1_adult_4hinge.py:L745`):** Lower `horn_pocket_mask` Z-bottom by `~2.5 mm` in `build_v16_1_torso_clamshell()` so even accidental `±82°` bench over-travel clears `0.000000 mm³`.
4. **`#006 v16.1` P2-2 (Assembly Docs):** Explicitly note that the 2 lugs at `BODY_SIDE_HINGE_XYZ_V16_1 = (63.0, ±29.0, 9.0)` on `04a_chassis_core` are optional passive stabilizer/tie-down lugs, while active body-side bilateral drive is via the L/R `SPT4412LV` horns.
5. **Physical Print Gate (Both Editions):** Print `00_coupon_varABC` (`varA`/`varB`/`varC`) on the Bambu Lab P1S and log caliper fit measurements (`SPT4412LV`, `MG92B`, `MG90S` ears/horns, `MR105ZZ`/`MR83ZZ` bores) in `idea-to-print/07_track/TRACKER.md` before upgrading either edition from `UNTESTED` to `SHIP`.

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical Bambu Lab P1S test print photos + caliper measurements of `00_coupon_varABC` for both `#006 v16.1` and `#009C Baby Hatchling`, plus real `SPT4412LV` and `MG90S` 25T/20T horn bench travel verification (confirming whether the user's `MG90S` horns actually reach `±60°` vs `±85°` on the Spektrum DX8).
- **Anything Running Wrong or Out of Sync:** `#009C Baby Hatchling` docstring/metadata claims `2 Head Hinges` in its 4-hinge bilateral neck, but the exported STLs (`Plate 01` & `Plate 06`) do not include bilateral head-side lugs or `head_tiebar_l/r`, and `#009C`'s built-in `gate3c_6servo_bench_sweep` only tests static `body_roll = 0°`, missing the `0.4005 mm` horn-toggle clamp that appears when `Y+22°/P-15°` is combined with active Walk body roll.
