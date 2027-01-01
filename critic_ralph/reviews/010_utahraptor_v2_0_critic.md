# Independent Critic Audit (`SPEC v006` Final Re-Check) — `#010 Utahraptor ostrommaysi v2.0` (`Organic Sculpt`)

- **Target CAD:** [`worker_ralph/cad/build_utahraptor_v1_0.py`](../../worker_ralph/cad/build_utahraptor_v1_0.py)
- **Target Outputs:** [`outputs/utahraptor_v1_0/`](../../outputs/utahraptor_v1_0/) ([`preview.png`](../../outputs/utahraptor_v1_0/preview.png), [`metrics.json`](../../outputs/utahraptor_v1_0/metrics.json), `9` `.stl` + `9` `.3mf` plates)
- **Design Spec:** [`designs/010_utahraptor.md`](../../designs/010_utahraptor.md) *(stale at `v1.0` — see P2-2)*
- **Auditor:** `critic_ralph` (Independent Critic — strictly read-only on Producer lane)
- **Print Status:** **`UNTESTED`** *(confirmed in [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md); never `SHIP` without a real physical Bambu Lab P1S print)*
- **200-Rule Score:** **`92.5 / 100`** *(+3.0 vs Wave 3 `89.5 / 100` — Wave 3 P0 dynamic jaw-servo collision FIXED & gated)*
- **Verdict:** **`READY_FOR_TEST_PRINT`** *(`0` P0, `0` P1; all geometry, kinematic, wall-thickness, bed-contact, and dynamic servo-clearance gates independently verified PASS; strictly `UNTESTED` until physical P1S print)*
- **Confidence:** **`HIGH (CAD / Kinematics / DFM)` / `UNTESTED (Physical Print)`**

---

## Executive Summary

Independent visual inspection of [`outputs/utahraptor_v1_0/preview.png`](../../outputs/utahraptor_v1_0/preview.png) and independent `trimesh` / `manifold3d` / vectorized Möller–Trumbore raycast verification directly on all `9/9` reloaded `.stl` + `.3mf` plates and raw/posed assemblies confirm that **the Wave 3 P0 dynamic jaw-servo jam is 100% FIXED, with zero regressions**:

1. **Wave 3 P0-1 FIXED (Dynamic `jaw_mg90s` ↔ `02_jaw_lower` Across `0°..40°`):** Relieving the rear crossbar & compact lever horn in `build_utahraptor_jaw_lower` drops the `jaw_mg90s` vs posed `02_jaw_lower` intersection volume from `43.36–355.19 mm³` to **`0.000000 mm³`** across all tested angles (`0°, 10°, 20°, 30°, 38°, 40°`), while `02_jaw_lower` remains a **single-shell (`1` shell), watertight, winding-consistent** solid (`5,770.17 mm³`, `14,254` faces) with **both jaw hinge bores (`M3`) and the rear jaw pushrod bore (`Ø2.1 mm`) OPEN (`0` ray hits)**, and `Gate 2C` now explicitly audits & logs the dynamic sweep in `metrics.json`.
2. **Wave 2 P1-1 PRESERVED (`03_torso_clamshells_and_arms.stl` Bed Contact):** Both `99.5 mm`-tall torso clamshells sit on **`193.58 mm²` (`rib_l`) and `193.72 mm²` (`rib_r`)** flat bed contact, with `arm_l = 173.14 mm²`, `arm_r = 167.51 mm²`, and plate `min_component_bed_mm2 = 167.51 mm²` (`167.4 mm²` in `metrics.json`, **`>= 165 mm²` PASS**).
3. **Wave 2 P1-2 PRESERVED (Skull Occipital Wall & Cranial Roof over `jaw_mg90s`):** Independent deduplicated 65-ray `+Z` raycast across the `jaw_mg90s` footprint measures **`min = max = 2.1500 mm >= 2.15 mm`**, 15-ray `-X` occipital raycast behind the `jaw_mg90s` ear measures **`min = max = 2.4200 mm >= 2.20 mm`**, and static `jaw_mg90s` vs `01_skull_upper` collision is **`0.000000 mm³`**.

---

## Independent Verification Evidence (`trimesh` / `manifold3d` / Möller–Trumbore Raycast)

| Gate / Audit Check | Requirement | Independent Critic Measurement (`SPEC v006`) | Status |
| :--- | :--- | :--- | :---: |
| **Plates (`9/9` `.stl` & `.3mf`)** | `9/9` wt, wind, `0` degen, `<= 220 mm`, `OH45 <= 12%` | **`9/9`** `.stl` & **`9/9`** `.3mf` wt, **`9/9`** winding, **`0`** degen, `55` shells, max **`200.00 mm`**, `max_oh45 = 8.57%` ind (`8.65%` metrics), `319.25 g` (`0.00 g` drift, `19.28 h`), `0` floating | **PASS** |
| **Dynamic `jaw_mg90s` vs `02_jaw_lower`** | `0.000000 mm³` across `0°, 10°, 20°, 30°, 40°` | `0°`: `0.000000`, `10°`: `0.000000`, `20°`: `0.000000`, `30°`: `0.000000`, `38°`: `0.000000`, `40°`: **`0.000000 mm³`** | **PASS (FIXED)** |
| **`02_jaw_lower` Integrity & Bores** | `1` shell, watertight, hinge & pushrod bores OPEN | **`1` shell**, watertight=`True`, winding=`True` (`5,770.17 mm³`); **jaw hinge bore OPEN (`0/5` hits)** & **rear pushrod bore OPEN (`0/5` hits)** (`35/35` OPEN in `Gate 4`) | **PASS** |
| **Printed-Part Jaw Sweep (`0..40°`)** | `0.000000 mm³` col (`01_skull` vs `02_jaw`) | `0°, 10°, 20°, 30°, 38°, 40°` = **`0.000000 mm³`** | **PASS** |
| **Plate `03_torso` Bed Contact** | `min_component_bed_mm2 >= 165 mm²` | **`rib_l = 193.58 mm²`**, **`rib_r = 193.72 mm²`** (`99.5 mm` tall), `arm_l = 173.14 mm²`, `arm_r = 167.51 mm²`; **`min = 167.51 mm² >= 165 mm²`** | **PASS** |
| **Skull Roof & Occipital Wall** | Roof `>= 2.15 mm`, occipital `>= 2.20 mm` | 65-ray roof (`+Z`): **`min = max = 2.1500 mm`**; 15-ray occipital (`-X`): **`min = max = 2.4200 mm`**; static `jaw_mg90s` vs skull = **`0.000000 mm³`** | **PASS** |
| **Honest Print Status** | `UNTESTED` preserved | Confirmed **`UNTESTED`** in `TRACKER.md` | **PASS** |

---

## Remaining Non-Blocking Notes (`0` P0, `0` P1)

1. **P2-1 (`04_neck_and_couplers.stl` Low Bed Contact = `75.4 mm²`):** Widen base landing pads on `neck_2..4` to `>= 100 mm²` in a future revision or enable a `6 mm` brim in Bambu Studio.
2. **P2-2 (Docs & Registry Sync to `v2.0`):** Update [`designs/010_utahraptor.md`](../../designs/010_utahraptor.md), [`designs/INDEX.md`](../../designs/INDEX.md), and [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md) from `v1.0` (`296.29 g`, `17.96 h`) to `v2.0` (`319.25 g`, `19.28 h`, `543.2×115.7×188.0 mm`).
3. **P2-3 (Physical P1S Test Print Gate for `SHIP`):** Strictly `UNTESTED` until `utahraptor_v1_0_00_coupon_varABC.3mf` is physically printed on the Bambu Lab P1S and logged in `TRACKER.md`.

---

## 200-Rule Rubric Scorecard (`92.5 / 100`)

| Section | Score | Key Evidence & Deductions |
| :--- | :---: | :--- |
| **1. Originality, IP Safety & Category Fit** | `9.5 / 10` | 100% original parametric *Utahraptor* CAD; `-0.5` pending `v2.0` spec/registry sync. |
| **2. Buyer Appeal & Demographic Fit** | `10.0 / 10` | Sleek dromaeosaurid silhouette, raised Digit II sickle claw (`10.671 mm` clear), 3-fingered arms, overlapping flared rod-tail collars, shrouded legs, cheek-flapped jaw. |
| **3. Mesh Integrity & CAD Architecture** | `9.5 / 10` | `9/9` watertight `.stl` & `.3mf`, `0` degen tris, `55/55` shells, single-shell `02_jaw_lower`, dynamic `jaw_mg90s` sweep gated in `Gate 2C`; `-0.5` pending `v2.0` spec sync. |
| **4. P1S Build Volume & Orientation** | `9.0 / 10` | All `<= 200.00 mm`, `max_oh45 = 8.65% <= 12%`, `03_torso` bed `193.58 / 193.72 mm²` (`min 167.51 mm² >= 165 mm²`); `-1.0` for `neck_4` at `75.4 mm²`. |
| **5. Structural Strength, Walls & Overhangs** | `9.5 / 10` | Cranial roof `2.1500 mm >= 2.15 mm` & rear occipital wall `2.4200 mm >= 2.20 mm`; `-0.5` awaiting physical PLA load test. |
| **6. Tolerances, Joints & Fasteners** | `9.5 / 10` | `00_coupon_varABC.stl`, `35/35` OPEN bores (incl. both jaw hinge & pushrod bores), `0.000000 mm` pushrod err, `0.000000 mm³` printed-part collisions; `-0.5` awaiting caliper delta. |
| **7. Materials, AMS Color & Slicing** | `9.5 / 10` | `9/9` `.3mf` plates, `319.25 g` (`0.00 g` drift), zero Support PLA; `-0.5` stale `v1.0` slicer table. |
| **8. Electronics, Kinematics & Real Hardware** | `10.0 / 10` | `2× MG92B + 4× MG90S + LiPo + Lemon Rx` (`0.000000 mm³` static AND dynamic `jaw_mg90s` ↔ `02_jaw_lower` across `0°..40°`), 17-key telemetry, `20/20` Walk/Run. |
| **9. Visual Verification & Documentation** | `8.5 / 10` | Clean 4-panel `preview.png` & honest `UNTESTED`; `-1.0` stale `v1.0` spec/`INDEX.md`/`TRACKER.md`, `-0.5` missing skull cutaway render. |
| **10. Continuous Improvement & Test Evidence** | `7.5 / 10` | All Wave 2/3 P0 & P1 blockers cleanly fixed & gated in `Gate 2C/2D`; `-2.5` honest `UNTESTED` deduction until physical P1S print is logged. |
| **TOTAL** | **`92.5 / 100`** | **Verdict: `READY_FOR_TEST_PRINT`** *(`0` P0, `0` P1; strictly `UNTESTED`)* |

---

## Hard 20 Don'ts & 20 Do's Pre-Print Gate
- **ALL CRITICAL / P0 / P1 GATES PASS:** `DN-14`/`DO-14`/`Gate 2C` (dynamic `jaw_mg90s` ↔ `02_jaw_lower` == `0.000000 mm³` across `0°..40°`), `DN-02`/`DO-02` (roof `2.1500 mm >= 2.15 mm`, occipital `2.4200 mm >= 2.20 mm`), `DO-05` (`03_torso` `min_bed = 167.51 mm² >= 165 mm²`), `Gate 4` (`35/35` OPEN bores).
- **PRINT STATUS:** Honestly **`UNTESTED`** (`DN-19` PASS).

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Print `utahraptor_v1_0_00_coupon_varABC.3mf` on the Bambu Lab P1S, measure `varA`/`varB`/`varC` bore/clearance deltas with calipers, and log physical print evidence in `idea-to-print/07_track/TRACKER.md` before `SHIP`.
- **Anything Running Wrong or Out of Sync:** `designs/010_utahraptor.md`, `designs/INDEX.md`, and `idea-to-print/07_track/TRACKER.md` still reflect `v1.0` (`296.29 g`, `17.96 h`) instead of `v2.0` (`319.25 g`, `19.28 h`, `35/35` OPEN bores, `92.5 / 100 READY_FOR_TEST_PRINT`).
