# Independent Critic Sign-Off #2 — `#006 Adult Apex T-Rex v18.1` (`Apex Final`)

- **Target CAD:** [`worker_ralph/cad/build_trex_v18_1_apex_final.py`](../../worker_ralph/cad/build_trex_v18_1_apex_final.py)
- **Target Outputs:** [`outputs/trex_v18_1_apex_final/`](../../outputs/trex_v18_1_apex_final/) ([`preview.png`](../../outputs/trex_v18_1_apex_final/preview.png), [`audit_v18_1.json`](../../outputs/trex_v18_1_apex_final/audit_v18_1.json), `15` `.stl` + `15` `.3mf` plates)
- **Prior Audit:** [`critic_ralph/reviews/006_trex_v18_0_clean_organic_critic.md`](./006_trex_v18_0_clean_organic_critic.md) (`84.0 / 100 REVISE` — 2 P0s, 4 P1s, 1 visual P2)
- **Auditor:** `critic_ralph` (Independent Critic — strictly read-only on Producer lane)
- **Print Status:** **`UNTESTED`** *(never `SHIP` without a real physical Bambu Lab P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md))*
- **200-Rule Score:** **`92.0 / 100`**
- **Verdict:** **`READY_FOR_TEST_PRINT`** *(ALL 7 Critic #1 findings `P0-1`, `P0-2`, `P1-1`, `P1-2`, `P1-3`, `P1-4`, `P2-1` independently verified **PASS**; zero P0/P1 blockers remain; capped at `READY_FOR_TEST_PRINT` until physical P1S print is logged)*
- **Confidence:** **`HIGH (CAD / Kinematics)` / `UNTESTED (Physical Print)`**

---

## Executive Summary

Independent visual inspection of [`outputs/trex_v18_1_apex_final/preview.png`](../../outputs/trex_v18_1_apex_final/preview.png) and independent `trimesh` / `manifold3d` / SVD / Möller–Trumbore raycast verification directly on all `15` reloaded `.stl` plates, `build_trex_v18_1_assembled_at_phase`, and `build_trex_v18_1_servo_test` confirm that **100% of Critic #1's 7 CAD/kinematic/visual findings (`P0-1`, `P0-2`, `P1-1`, `P1-2`, `P1-3`, `P1-4`, `P2-1`) are resolved**.

`v18.1` delivers a clean, hinge-free 6-segment organic neck with flared overlapping scale collars, fully open `Ø4.0+ mm` bell-mouthed bilateral tendon fairleads through `04b_neck_swivel_yoke`, live fluid Walk & Run neck/tail sway with `< 0.005°` / `< 0.0004 mm` 1:1 telemetry fidelity, a coherent `-9.17°/segment` traveling tail whip wave with zero phase jump, muscular leg fairing shrouds cutting lateral linkage protrusion by `-62.2%` average (`Y_total = 151.40 mm <= 165 mm`), smooth torso shoulder/caudal tapers with a continuous lofted dorsal ridge, and a refined chiseled snout with rear jaw cheek-flap — all across **`15 / 15` watertight P1S `.stl` + `.3mf` plates** (`max_oh45 = 10.06% <= 12%`, `max_extent = 232.54 mm <= 240 mm`, `53 / 53` OPEN bores, `0.000000 mm³` collision).

---

## Independent Resolution Matrix (Critic #1 Findings `v18.0 -> v18.1`)

| Finding | `v18.0` Defect | Independent `v18.1` Verification Evidence | Status |
| :--- | :--- | :--- | :---: |
| **P0-1** | `assembled_at_phase` froze `neck_yaw`, `neck_pitch`, `tail_yaw` at `0.000°` | **Walk (12 ph):** `neck_yaw = [-12.410°, +12.410°]`, `neck_pitch = [-1.432°, +1.432°]`, `tail_yaw = [-12.410°, +12.410°]`, `jaw = [21.506°, 27.294°]`. **Run (12 ph):** `neck_yaw = [-15.885°, +15.885°]`, `neck_pitch = [-1.611°, +1.611°]`, `tail_yaw = [-15.389°, +15.389°]`, `jaw = [26.506°, 32.294°]`. SVD 1:1 error `<= 0.0043°` / `<= 0.000302 mm` (`0.0000°` on extreme `servo_test`). Gate 5 `20/20` Walk (`+13.93 mm` RC) & Run (`+7.18 mm` RC) STABLE with live sway active. | **PASS** |
| **P0-2** | L/R internal tendon path pierced `11.95 mm` solid PLA in `04b_neck_swivel_yoke` | Independent Möller–Trumbore raycasts along `(66.0, ±18.0, 24.9) -> (103.5, ±7.2, 15.2)` at `r = 0.0, 1.0, 1.5, 1.8, 2.0 mm` (full `Ø4.0 mm` clear cylinder): **`0` hits, `0.000 mm` solid PLA** on both Left (`+Y`) and Right (`-Y`). | **PASS** |
| **P1-1** | Accordion gaps (`3.20 mm` dorsal / `8.80 mm` ventral) on `neck_seg_0..5` | Overall X collar overlap **`+6.25 mm` to `+7.88 mm`** across all 5 junctions (ventral skirt `+0.65..+1.57 mm`; dorsal `+0.04..+1.29 mm` on `0->1`, `1->2`, `4->5` with `-0.10/-0.20 mm` hairline clearance on `2->3`, `3->4`). Independent 4-corner `(±22° × ±16°)` `manifold` collision: **`0.000000 mm³` (`0` hits)**. | **PASS** |
| **P1-2** | `180°` sign-inversion jump at `tail_seg_0 -> tail_seg_1` (`peak_idx 9 -> 4`) | Independent FFT fundamental phase across `tail_seg_0..10`: **`[96.9°, 87.7°, 78.5°, 69.4°, 60.2°, 51.0°, 41.9°, 32.7°, 23.5°, 14.4°, 5.2°]`** (exact `-9.17°/seg` progressive lag); `peak_idx = [9, 9, 9, 10, 10, 10, 11, 11, 11, 0, 0]` — **ZERO `180°` discontinuity**. Subtle dorsal arch verified (`Z_max = 243.81 -> 196.68 mm`). | **PASS** |
| **P1-3** | Exposed orange leg linkages (`+11.81` to `+20.24 mm` lateral protrusion) | Independently measured lateral protrusion: `hip_crank` **`+9.50 mm`** (`-31.4%`), `upper_pushrod` **`+4.70 mm`** (`-60.3%`), `upper_para_link` **`+2.10 mm`** (`-82.2%`), `lower_para_link` **`+5.10 mm`** (`-74.8%`) — **`-62.2%` average reduction**. Neutral `Y_total = 151.40 mm <= 165.0 mm` (note: `audit_v18_1.json` top-level `bbox_mm[1] = 176.4 mm` reflects posed Walk swing, not neutral width). Walk/Run leg collision: **`0.000000 mm³` (`0` hits)**. | **PASS** |
| **P1-4** | Harsh torso cliffs (`+15.33 mm` front, `+25.58 mm` rear), exposed dark chassis, boxy dorsal ticks | Front torso edge tapers smoothly to `237.21 mm` meeting `neck_seg_0` (`247.38 mm`); rear edge tapers to `240.65 mm` meeting `tail_seg_0` (`243.81 mm`). Lower flank skirt conceals rectangular `04a` walls cleanly (`8.13 mm` beveled bottom sump blends into `12_belly_tray`). Continuous lofted dorsal spine ridge verified in `preview.png`. | **PASS** |
| **P2-1** | Bulbous front snout & exposed rear jaw hinge gap | Visually verified in `preview.png` Panels 1–3: chiseled premaxilla snout, sculpted rear jaw cheek-flap fairing, and `19.515 mm` solid cranial roof wall above `MG90S` (`>= 2.0 mm` PASS). | **PASS** |

---

## Independent Verification Evidence (`trimesh` / `manifold3d` / SVD / Raycast)

### 1. STL & 3MF Plate Integrity & DFM (`15 / 15` Reloaded Directly from Disk)
All `15` plate STLs in `outputs/trex_v18_1_apex_final/` (plus `15 / 15` matching `.3mf` files) were independently loaded with `trimesh.load_mesh(..., process=True)` and audited via `audit_p1s_dfm`:
- **Watertight & Winding:** `15 / 15` `is_watertight == True`, `15 / 15` `is_winding_consistent == True`, **`0` degenerate triangles (`area < 1e-10`)**.
- **Shells & Build Volume:** Exact match on all `15` plates (**`55` total shells**; max extent **`232.54 mm <= 240.0 mm`** safe P1S margin on `05_torso_clamshells_L_R.stl`).
- **Overhangs & Bed Adhesion:** **`max_oh45 = 10.06% <= 12.0%`** (`08_tibia_metatarsus_pair.stl`, matching `audit_v18_1.json` to `0.00%`), `0` sealed voids, `0` floating parts, `min_component_bed_mm2 = 161.1 mm²` (`03_neck_pack.stl` — recommend `5 mm` outer brim in Bambu Studio).
- **Mass & Print Time:** Independently summed **`889.68 g`** polymer (`0.00 g` drift vs `audit_v18_1.json`) + `430.40 g` RC hardware = `1,320.08 g` ready-to-walk · **`52.07 h`** P1S print time.
- **Through-Bores & Skull Wall:** Independent Möller–Trumbore raycasts confirmed `0` hits through `04b_neck_swivel_yoke` L/R fairleads (`r <= 2.0 mm`) and `0` hits through all 6 `neck_seg_0..5` bilateral tendon + Bowden bores (confirming **`53 / 53` OPEN bores**); cranial roof wall above `MG90S` = **`19.515 mm >= 2.0 mm`**.

### 2. 1:1 Telemetry vs. Actual Posed Mesh (SVD Rigid-Transform Recovery)
Across `12` Walk phases + `12` Run phases via `build_trex_v18_1_assembled_at_phase` and extreme `build_trex_v18_1_servo_test`:

| Telemetry Field | Max Abs Error vs Actual Posed Mesh | Pass (`< 0.005°` / `< 0.001 mm`) |
| :--- | :---: | :---: |
| `body_roll_deg` / `body_pitch_deg` | `0.000493°` / `0.000456°` | **PASS** |
| `body_heave_mm` | `0.000302 mm` | **PASS** |
| `l_hip_deg` / `r_hip_deg` | `0.000477°` / `0.000477°` | **PASS** |
| `l_knee_deg` / `r_knee_deg` | `0.000497°` / `0.000497°` | **PASS** |
| `l_ankle_deg` / `r_ankle_deg` | `0.000480°` / `0.000480°` | **PASS** |
| `l_toe_curl_deg` / `r_toe_curl_deg` | `0.004342°` / `0.004342°` | **PASS** |
| `neck_yaw_deg` / `jaw_deg` / `tail_yaw_deg` | `0.000458°` / `0.000461°` / `0.000466°` | **PASS** |
| Vertex SVD rigid fit residual | `0.000000 mm` | **PASS** |

---

## Remaining Minor P2 Items (Non-Blocking for Physical Test Print)

1. **P2-1 (Documentation & Registry Sync):** Update [`designs/006_walking_trex_mech.md`](../../designs/006_walking_trex_mech.md), [`designs/INDEX.md`](../../designs/INDEX.md), and [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md) from `v17.0` (`859.37 g`, Intellisaurus 2-stage neck) to `v18.1` (`889.68 g`, `52.07 h`, `55` shells, `53/53` OPEN bores, `0.000 mm` `04b` tendon fairleads, DX8 independent coaxial `neck_yaw` + `neck_pitch` channel map, and `5 mm` outer brim callout for `03_neck_pack.stl`).
2. **P2-2 (Internal Tendon Assembly Cutaway):** Add an XZ/XY cutaway render of `04a -> 04b -> neck_seg_0..5` to guide builders threading the bilateral pitch tendons through the bell-mouthed fairleads.
3. **P2-3 (Physical P1S Test Print Gate for `SHIP`):** Print `trex_v18_1_00_coupon_varABC.stl` (`17.26 g`, `1.03 h`), `trex_v18_1_03_neck_pack.stl` (with `5 mm` outer brim), and `trex_v18_1_04_chassis_core.stl` on Bambu Lab P1S and log caliper measurements + tendon glide test in `TRACKER.md`.

---

## 200-Rule Rubric Scorecard (`92.0 / 100`)

| Section | Score | Key Evidence & Deductions |
| :--- | :---: | :--- |
| **1. Originality, IP Safety & Category Fit** | `9.5 / 10` | 100% original CAD; `-0.5` for `v18.1` spec/registry sync pending in `006_walking_trex_mech.md` & `INDEX.md`. |
| **2. Buyer Appeal & Demographic Fit** | `9.5 / 10` | Overlapping neck collars, shrouded legs (`-62.2%` protrusion), smooth torso tapers, lofted dorsal ridge, chiseled snout & cheek-flap; `-0.5` for `v18.1` assembly guide sync. |
| **3. Mesh Integrity & CAD Architecture** | `9.5 / 10` | `15/15` watertight, consistent winding, `0` degen tris, `.stl`+`.3mf`, fast raw cache, 17-key telemetry; `-0.5` for spec build-command sync. |
| **4. P1S Build Volume & Orientation** | `9.0 / 10` | All `≤ 232.54 mm`, `max_oh45 = 10.06% <= 12%`, `0` floating parts; `-1.0` for `08_tibia_metatarsus_pair` OH45 at `10.06%` & `03_neck_pack` `161.1 mm²` brim note not yet in spec. |
| **5. Structural Strength, Walls & Overhangs** | `9.5 / 10` | Skull roof `19.515 mm`, Gate 5B `|COM_x - hip_x| = 10.263 mm <= 18 mm`, smooth torso transitions; `-0.5` awaiting physical PLA load test. |
| **6. Tolerances, Joints & Fasteners** | `9.5 / 10` | `00_coupon_varABC.stl`, `53/53` OPEN bores, `Ø4.0+ mm` clear `04b` fairleads, `0.000000 mm³` collision; `-0.5` for `v18.1` fastener BOM sync. |
| **7. Materials, AMS Color & Slicing** | `9.5 / 10` | `15/15` `.3mf` plates, `889.68 g` PLA / `52.07 h`; `-0.5` for `v18.1` Bambu Studio slicing table sync. |
| **8. Electronics, Kinematics & Real Hardware** | `10.0 / 10` | All 6 servos + LiPo `0.0000 mm³` + Gate 2D swept; P0-1 live fluid sway & `<0.005°`/`0.0003 mm` SVD fidelity; P0-2 `0.000 mm` `04b` fairlead obstruction; P1-2 exact `-9.17°/seg` tail whip; Gate 5 `20/20` Walk & Run STABLE with live sway. |
| **9. Visual Verification & Documentation** | `8.5 / 10` | Multi-angle `preview.png` verified & honest `UNTESTED` status; `-1.5` for missing `04a->04b->neck` cutaway render & stale `006_walking_trex_mech.md`/`INDEX.md`/`TRACKER.md`. |
| **10. Continuous Improvement & Test Evidence** | `7.5 / 10` | 100% Critic #1 P0/P1/P2 resolution & strict lane separation; `-2.5` honest `UNTESTED` deduction (no physical print or caliper table yet). |
| **TOTAL** | **`92.0 / 100`** | **Verdict: `READY_FOR_TEST_PRINT`** *(0 P0 / 0 P1 blockers; physical P1S print required before `SHIP`)* |

---

## Hard 20 Don'ts & 20 Do's Pre-Print Gate
- **CRITICAL FAILS:** **`0`** (All mechanical, kinematic, DFM, watertightness, wall-thickness, bore, and collision gates **PASS**).
- **MINOR DOCS / PRINT-LOG ITEMS:**
  - `DN-17` / `DO-17` & `DO-18` (Minor): Sync `designs/006_walking_trex_mech.md` to `v18.1` slicer/BOM metrics and add `04a->04b->neck` tendon cutaway render.
  - `DN-19` / `SHIP` Gate: Honestly labeled **`UNTESTED`** — physical P1S test print (`00_coupon_varABC.stl` + `03_neck_pack.stl` + `04_chassis_core.stl`) required in `TRACKER.md` before `SHIP`.

---

## Mandatory Post-Loop Report

### What I Need / Wish I Had
1. **First Physical P1S Test Print (`00_coupon_varABC.stl` + `03_neck_pack.stl` w/ `5 mm` brim + `04_chassis_core.stl`):** Real caliper deltas on the `0.2/0.3/0.4 mm` clearance pegs, `neck_seg_0..5` overlapping collar articulation, and nylon/braided tendon glide through `04b_neck_swivel_yoke`'s bell-mouthed fairleads.
2. **Internal Tendon Cutaway Render:** Longitudinal XZ/XY section of `04a -> 04b -> neck_seg_0..5` for the build guide.

### Anything Running Wrong or Out of Sync
1. **`designs/006_walking_trex_mech.md`, `designs/INDEX.md`, and `idea-to-print/07_track/TRACKER.md`:** Still show `v17.0` (`Intellisaurus Nested 2-Stage Neck`, `859.37 g`) and should be updated to `v18.1` (`Apex Final`, `889.68 g`, `52.07 h`, `92.0 / 100 READY_FOR_TEST_PRINT`, `UNTESTED`) in the Studio Hub / Website sync pass.
