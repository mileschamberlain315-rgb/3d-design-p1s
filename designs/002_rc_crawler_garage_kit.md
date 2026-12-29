# Design #002 — 1/10 RC Crawler Scale Garage Kit

- **ID:** `002_rc_crawler_garage_kit`
- **Category:** RC Car/Crawler Scale Garage Accessories (`SHOULD #2`)
- **Version:** `v1.3` | **Stage:** `04_test_print` | **Print Status:** `UNTESTED` (`REVISE` pending physical print & caliper log)
- **Originality:** 100% original unbranded tread, ratchet stand, shackle & jerry-can geometry (`Build From My Idea`)
- **Materials:** `PLA Orange` (Bambu PLA Basic, `1.24 g/cm³`, high-contrast scale safety look)
- **Kit Contents (5 STLs, all watertight 2-manifold & `100.0%` DFM score):**
  1. `002_garage_coupon_varABC.stl` — 3-variation sliding clearance coupon (`0.20 / 0.30 / 0.40 mm`)
  2. `002_jack_stands_4x_flatpin.stl` — 4× Ratchet Display Jack Stands (`206.0 × 94.0 × 47.0 mm` plate)
  3. `002_recovery_boards_2x.stl` — 2× Recovery Boards (`132.0 × 86.0 × 7.2 mm` plate)
  4. `002_scale_jerry_can_rack.stl` — Dual Jerry-Can Rack + 2× Jerry Cans (`88.0 × 53.85 × 47.0 mm` plate)
  5. `002_scale_tow_shackles_pair.stl` — 2× Tow Shackles + 2× Locking Pins (`48.09 × 35.08 × 7.8 mm` plate)

## Verified Mass & Print Matrix (`dfm_engine.py`, PLA `1.24 g/cm³`)

Re-measured via `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` (shell-perimeter + gyroid infill model, reconciling the previous `+30.93 g` flat-`55%` estimate drift from `168.0 g` → `198.93 g`):

| STL File | Profile (P1S `0.4 mm`) | Solid Vol (`cm³`) | Eff. Fill | Est. Mass (`g`) | Legacy `55%` (`g`) | Delta (`g`) | Est. Time (`h`) | Bed Flat (`mm²`) | Min Part Bed (`mm²`) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `002_garage_coupon_varABC.stl` | `0.20 mm` Draft, `3w / 15%` | `23.57` | `52.9%` | **`15.45`** | `16.10` | `-0.65` | `0.91` | `2,014.8` | `667.4` |
| `002_jack_stands_4x_flatpin.stl` | `0.16 mm` Optimal, `4w / 25%` | `106.42` | `71.6%` | **`94.52`** | `72.60` | `+21.92` | `5.45` | `7,527.8` | `91.0` |
| `002_recovery_boards_2x.stl` | `0.16 mm` Optimal, `4w / 25%` | `50.92` | `76.4%` | **`48.23`** | `34.70` | `+13.53` | `2.71` | `9,163.0` | `4,581.5` |
| `002_scale_jerry_can_rack.stl` | `0.16 mm` Optimal, `3w / 15%` | `62.86` | `48.3%` | **`37.67`** | `42.90` | `-5.23` | `2.28` | `3,029.5` | `527.6` |
| `002_scale_tow_shackles_pair.stl` | `0.16 mm` Optimal, `3w / 25%` | `2.47` | `100.0%` | **`3.06`** | `1.70` | `+1.36` | `0.20` | `467.0` | **`50.95`** |
| **Total (All 5 STLs)** | Support-free, `+Z up` | **`246.24`** | — | **`198.93`** | `168.00` | **`+30.93`** | **`11.55`** | — | — |
| **Kit Excl. Coupon (4 STLs)** | Support-free, `+Z up` | **`222.67`** | — | **`183.48`** | `151.90` | **`+31.58`** | **`10.64`** | — | — |

> **Slicer Check Note:** Actual Bambu Studio grams/time will vary slightly with seam/travel/brim settings. Log actual sliced and weighed grams in `idea-to-print/07_track/TRACKER.md` after printing.

## P1S Print Plan & Critical Slicing Guidance
- **Printer:** Bambu Lab P1S (`0.4 mm` stainless nozzle, Textured PEI plate, door/top glass cracked open for PLA)
- **Supports:** None (`as_exported (+Z up)` verified optimal across all 5 STLs)
- **Tow-Shackle Locking Pins (`002_scale_tow_shackles_pair.stl`):**
  - Each standalone locking pin has **`50.95 mm²` flat bed contact** (only `0.95 mm²` above the `50.0 mm²` DFM threshold; `MARGINAL (NARROW STANCE)` in `physics_engine.py`).
  - **Recommended:** Enable a **`3–5 mm` outer brim** on the two locking pins in Bambu Studio (with `0.10–0.15 mm` brim-object gap to prevent elephant-foot weld on the `2.45 mm` shaft) for reliable Textured PEI adhesion.
- **Jerry-Can Lower Outer Flange (`002_scale_jerry_can_rack.stl`):**
  - The lower outer flange/gusset step measures **`1.10 mm`**, slightly narrower than `3` standard walls (`~1.2 mm` with a `0.4 mm` nozzle).
  - **Recommended:** Inspect the **Bambu Studio slice preview** along `z = 1.0–8.0 mm` for single-perimeter gaps, voids, or isolated islands. Enable **Arachne wall generator** if any gap appears (or confirm solid fill before printing).
- **3-Variation Coupon First (`varA`/`varB`/`varC`):** Print `002_garage_coupon_varABC.stl` (`15.45 g`, `~0.91 h`) first and verify sliding post clearance (`0.20 / 0.30 / 0.40 mm`) with calipers before printing the full plate.

## Risks
- Intended for **static garage display / shelf rigs only** — not heavy bashing or 1:1 vehicle loads.
- Remains **`UNTESTED` / `REVISE`** until physical test prints and caliper measurements are logged in `idea-to-print/07_track/TRACKER.md`.
