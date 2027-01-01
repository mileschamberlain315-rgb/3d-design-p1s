# Independent Critic Audit (`SPEC v006` Final Re-Check) — `#011 Allosaurus fragilis v2.0` (`Organic Sculpt`)

- **Target CAD:** [`worker_ralph/cad/build_allosaurus_v1_0.py`](../../worker_ralph/cad/build_allosaurus_v1_0.py)
- **Target Outputs:** [`outputs/allosaurus_v1_0/`](../../outputs/allosaurus_v1_0/) ([`preview.png`](../../outputs/allosaurus_v1_0/preview.png), [`metrics.json`](../../outputs/allosaurus_v1_0/metrics.json), `9` `.stl` + `9` `.3mf` plates)
- **Design Spec:** [`designs/011_allosaurus.md`](../../designs/011_allosaurus.md) *(stale at `v1.0` — see P2-2)*
- **Auditor:** `critic_ralph` (Independent Critic — strictly read-only on Producer lane)
- **Print Status:** **`UNTESTED`** *(confirmed in [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md); never `SHIP` without a real physical Bambu Lab P1S print)*
- **200-Rule Score:** **`92.5 / 100`** *(+3.0 vs Wave 3 `89.5 / 100` — Wave 3 P0 dynamic jaw-servo collision FIXED & gated)*
- **Verdict:** **`READY_FOR_TEST_PRINT`** *(`0` P0, `0` P1; all geometry, kinematic, wall-thickness, and dynamic servo-clearance gates independently verified PASS; strictly `UNTESTED` until physical P1S print)*
- **Confidence:** **`HIGH (CAD / Kinematics / DFM)` / `UNTESTED (Physical Print)`**

---

## Executive Summary

Independent visual inspection of [`outputs/allosaurus_v1_0/preview.png`](../../outputs/allosaurus_v1_0/preview.png) and independent `trimesh` / `manifold3d` / vectorized Möller–Trumbore raycast verification directly on all `9/9` reloaded `.stl` + `.3mf` plates and raw/posed assemblies confirm that **the Wave 3 P0 dynamic jaw-servo jam is 100% FIXED, with zero regressions**:

1. **Wave 3 P0-1 FIXED (Dynamic `jaw_mg90s` ↔ `02_jaw_lower` Across `0°..48°`):** Relieving the rear crossbar & compact lever horn in `build_allosaurus_jaw_lower` drops the `jaw_mg90s` vs posed `02_jaw_lower` intersection volume from `54.95–448.24 mm³` to **`0.000000 mm³`** across all tested hatchet-bite angles (`0°, 12°, 24°, 36°, 48°`), while `02_jaw_lower` remains a **single-shell (`1` shell), watertight, winding-consistent** solid (`7,086.81 mm³`, `15,796` faces) with **both jaw hinge bores (`M3`) and the rear jaw pushrod bore (`Ø2.1 mm`, local horn `y ∈ [-5, +5]`) OPEN (`0` ray hits)**, and `Gate 2C` now explicitly audits & logs the dynamic sweep in `metrics.json`.
2. **Wave 2 P0-1 PRESERVED (Cranial Roof Over `jaw_mg90s`):** Independent deduplicated 75-ray `+Z` footprint across `jaw_mg90s` (`x ∈ [-10.40, +12.40], y ∈ [-5.50, +5.50]`) measures **`min = 2.7719 mm >= 2.20 mm`** (`max = 4.5019 mm`), matching `metrics.json` (`2.7719 mm`).
3. **Wave 2 P1-1 PRESERVED (Rear Occipital Wall Behind `jaw_mg90s` Ear):** Independent deduplicated 15-ray `-X` raycast measures **`min = max = 2.7200 mm >= 2.20 mm`**, matching `metrics.json` (`2.72 mm`), with static `jaw_mg90s` vs `01_skull_upper` collision = **`0.000000 mm³`**.

---

## Independent Verification Evidence (`trimesh` / `manifold3d` / Möller–Trumbore Raycast)

| Gate / Audit Check | Requirement | Independent Critic Measurement (`SPEC v006`) | Status |
| :--- | :--- | :--- | :---: |
| **Plates (`9/9` `.stl` & `.3mf`)** | `9/9` wt, wind, `0` degen, `<= 220 mm`, `OH45 <= 12%` | **`9/9`** `.stl` & **`9/9`** `.3mf` wt, **`9/9`** winding, **`0`** degen, `54` shells, max **`200.00 mm`**, `max_oh45 = 7.52%` ind (`7.60%` metrics), `342.54 g` (`0.00 g` drift, `20.61 h`), `0` floating | **PASS** |
| **Dynamic `jaw_mg90s` vs `02_jaw_lower`** | `0.000000 mm³` across `0°, 12°, 24°, 36°, 48°` | `0°`: `0.000000`, `12°`: `0.000000`, `24°`: `0.000000`, `36°`: `0.000000`, `48°`: **`0.000000 mm³`** | **PASS (FIXED)** |
| **`02_jaw_lower` Integrity & Bores** | `1` shell, watertight, hinge & pushrod bores OPEN | **`1` shell**, watertight=`True`, winding=`True` (`7,086.81 mm³`); **jaw hinge bore OPEN (`0/5` hits)** & **rear pushrod bore OPEN (`0/5` local hits)** (`35/35` OPEN in `Gate 4`) | **PASS** |
| **Printed-Part Hatchet-Bite (`0..48°`)** | `0.000000 mm³` col (`01_skull` vs `02_jaw`) | `0°, 12°, 24°, 36°, 48°` = **`0.000000 mm³`** | **PASS** |
| **Solid Skull Roof Over `jaw_mg90s`** | `>= 2.20 mm` across full footprint | 75-ray full footprint (`+Z`): **`min = 2.7719 mm`**, `max = 4.5019 mm` (`>= 2.20 mm`) | **PASS** |
| **Rear Occipital Wall Behind `jaw_mg90s`** | `>= 2.20 mm` solid rear wall | 15-ray `-X` behind ear: **`min = max = 2.7200 mm`** (`>= 2.20 mm`); static `jaw_mg90s` vs skull = **`0.000000 mm³`** | **PASS** |
| **Honest Print Status** | `UNTESTED` preserved | Confirmed **`UNTESTED`** in `TRACKER.md` | **PASS** |

---

## Remaining Non-Blocking Notes (`0` P0, `0` P1)

1. **P2-1 (`04_neck_and_couplers.stl` `neck_3` Bed Contact = `98.6 mm²`):** Widen base landing pad to `>= 120 mm²` in a future revision or enable a `5 mm` brim in Bambu Studio.
2. **P2-2 (Docs & Registry Sync to `v2.0`):** Update [`designs/011_allosaurus.md`](../../designs/011_allosaurus.md), [`designs/INDEX.md`](../../designs/INDEX.md), and [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md) from `v1.0` (`315.75 g`, `19.06 h`) to `v2.0` (`342.54 g`, `20.61 h`, `512.9×115.7×189.9 mm`).
3. **P2-3 (Physical P1S Test Print Gate for `SHIP`):** Strictly `UNTESTED` until `allosaurus_v1_0_00_coupon_varABC.3mf` is physically printed on the Bambu Lab P1S and logged in `TRACKER.md`.

---

## 200-Rule Rubric Scorecard (`92.5 / 100`)

| Section | Score | Key Evidence & Deductions |
| :--- | :---: | :--- |
| **1. Originality, IP Safety & Category Fit** | `9.5 / 10` | 100% original parametric *Allosaurus fragilis* CAD; `-0.5` pending `v2.0` spec/registry sync. |
| **2. Buyer Appeal & Demographic Fit** | `10.0 / 10` | Iconic lacrimal brow horns, wide `0..48°` hatchet-bite gape, 3-fingered arms, overlapping flared tail collars, shrouded legs, smooth cheek-flap. |
| **3. Mesh Integrity & CAD Architecture** | `9.5 / 10` | `9/9` watertight `.stl` & `.3mf`, `0` degen tris, `54/54` shells, single-shell `02_jaw_lower`, dynamic `jaw_mg90s` sweep & skull walls gated in `Gate 2C/2D`; `-0.5` pending spec sync. |
| **4. P1S Build Volume & Orientation** | `9.0 / 10` | All `<= 200.00 mm`, `max_oh45 = 7.60% <= 12%`, `0` floating, `03_torso` bed `156.16 / 162.62 mm²`; `-1.0` for `neck_3` (`40.9 mm` tall) at `98.6 mm²`. |
| **5. Structural Strength, Walls & Overhangs** | `9.5 / 10` | Cranial roof **`2.7719–4.5019 mm >= 2.20 mm`** & rear occipital **`2.7200 mm >= 2.20 mm`**; `-0.5` awaiting physical PLA load test. |
| **6. Tolerances, Joints & Fasteners** | `9.5 / 10` | `00_coupon_varABC.stl`, `35/35` OPEN bores (incl. both jaw hinge & pushrod bores), `0.000000 mm` pushrod err, `0.000000 mm³` printed-part collisions; `-0.5` awaiting caliper delta. |
| **7. Materials, AMS Color & Slicing** | `9.5 / 10` | `9/9` `.3mf` plates, `342.54 g` (`0.00 g` drift), zero Support PLA; `-0.5` stale `v1.0` slicer table. |
| **8. Electronics, Kinematics & Real Hardware** | `10.0 / 10` | `2× MG92B + 4× MG90S + LiPo + Lemon Rx` (`0.000000 mm³` static AND dynamic `jaw_mg90s` ↔ `02_jaw_lower` across `0°..48°`), 17-key telemetry, `20/20` Walk/Run. |
| **9. Visual Verification & Documentation** | `8.5 / 10` | Clean 4-panel `preview.png` & honest `UNTESTED`; `-1.0` stale `v1.0` spec/`INDEX.md`/`TRACKER.md`, `-0.5` missing skull cutaway render. |
| **10. Continuous Improvement & Test Evidence** | `7.5 / 10` | All Wave 2/3 P0 & P1 blockers cleanly fixed & gated in `Gate 2C/2D`; `-2.5` honest `UNTESTED` deduction until physical P1S print is logged. |
| **TOTAL** | **`92.5 / 100`** | **Verdict: `READY_FOR_TEST_PRINT`** *(`0` P0, `0` P1; strictly `UNTESTED`)* |

---

## Hard 20 Don'ts & 20 Do's Pre-Print Gate
- **ALL CRITICAL / P0 / P1 GATES PASS:** `DN-14`/`DO-14`/`Gate 2C` (dynamic `jaw_mg90s` ↔ `02_jaw_lower` == `0.000000 mm³` across `0°..48°`), `DN-02`/`DO-02` (cranial roof `2.7719–4.5019 mm >= 2.20 mm`, occipital `2.7200 mm >= 2.20 mm`), `Gate 4` (`35/35` OPEN bores).
- **PRINT STATUS:** Honestly **`UNTESTED`** (`DN-19` PASS).

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Print `allosaurus_v1_0_00_coupon_varABC.3mf` on the Bambu Lab P1S, measure `varA`/`varB`/`varC` bore/clearance deltas with calipers, and log physical print evidence in `idea-to-print/07_track/TRACKER.md` before `SHIP`.
- **Anything Running Wrong or Out of Sync:** `designs/011_allosaurus.md`, `designs/INDEX.md`, and `idea-to-print/07_track/TRACKER.md` still reflect `v1.0` (`315.75 g`, `19.06 h`) instead of `v2.0` (`342.54 g`, `20.61 h`, `35/35` OPEN bores, `92.5 / 100 READY_FOR_TEST_PRINT`).
