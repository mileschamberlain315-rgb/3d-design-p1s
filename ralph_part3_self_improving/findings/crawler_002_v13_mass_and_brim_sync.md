# Verification Note — `crawler_002_v13_mass_and_brim_sync`

- **Lane:** `worker_ralph/` (Producer)
- **Date:** `2026-12-29`
- **Source Audit:** `ralph_part3_self_improving/findings/crawler_002_v12_critic.md`
- **Status:** **`UNTESTED`** / **`REVISE`** (no physical print logged yet)
- **Engine Used:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` (`audit_p1s_dfm`, PLA `1.24 g/cm³`, `trimesh.load_mesh(..., process=True)`)

## 1. Re-Measured STL Weights & DFM Summary

| STL File | Profile (`0.4 mm` nozzle) | Solid Vol (`cm³`) | Solid `100%` (`g`) | Eff. Fill | Printed Mass (`g`) | Legacy `55%` (`g`) | Drift Reconciled (`g`) | Est. P1S Time (`h`) | Bed Flat / Min Part (`mm²`) | DFM |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `002_garage_coupon_varABC.stl` | PLA, `3w / 15%` | `23.57` | `29.23` | `52.9%` | **`15.45`** | `16.10` | `-0.65` | `0.91` | `2,014.8 / 667.4` | `100.0%` |
| `002_jack_stands_4x_flatpin.stl` | PLA, `4w / 25%` | `106.42` | `131.96` | `71.6%` | **`94.52`** | `72.60` | `+21.92` | `5.45` | `7,527.8 / 91.0` | `100.0%` |
| `002_recovery_boards_2x.stl` | PLA, `4w / 25%` | `50.92` | `63.15` | `76.4%` | **`48.23`** | `34.70` | `+13.53` | `2.71` | `9,163.0 / 4,581.5` | `100.0%` |
| `002_scale_jerry_can_rack.stl` | PLA, `3w / 15%` | `62.86` | `77.95` | `48.3%` | **`37.67`** | `42.90` | `-5.23` | `2.28` | `3,029.5 / 527.6` | `100.0%` |
| `002_scale_tow_shackles_pair.stl` | PLA, `3w / 25%` | `2.47` | `3.06` | `100.0%` | **`3.06`** | `1.70` | `+1.36` | `0.20` | `467.0 / 50.9` | `100.0%` |
| **Total (5 STLs)** | Support-free `+Z up` | **`246.24`** | **`305.35`** | — | **`198.93`** | **`168.00`** | **`+30.93`** | **`11.55`** | — | **`5/5`** |
| **Kit Excl. Coupon (4 STLs)** | Support-free `+Z up` | **`222.67`** | **`276.12`** | — | **`183.48`** | **`151.90`** | **`+31.58`** | **`10.64`** | — | **`4/4`** |

**Root Cause of `+30.93 g` Drift:** Prior `metrics.json` and `metrics_v12.json` used a flat `~55%` fill factor heuristic (`vol × 1.24 × 0.55 = 168.0 g`), whereas `dfm_engine.py` partitions solid perimeter shells (`walls × 0.42 mm × 0.82`) plus interior gyroid infill—yielding `71.6%` / `76.4%` / `100.0%` effective fill on thin/ribbed parts (jack stands, recovery boards, tow shackles) and `52.9%` / `48.3%` on thicker parts (coupon, jerry-can rack).

## 2. Files Updated (Strict Lane Boundaries Respected)
- `outputs/002_rc_crawler_garage/metrics.json` — updated `est_grams`, `effective_fill_pct`, `solid_g_100pct`, `est_print_hours_p1s`, `est_filament_cost_usd`, `bed_flat_mm2`, `min_component_bed_mm2`, `dfm_score_pct` (kept `est_grams_legacy_flat55` for audit trail).
- `outputs/002_rc_crawler_garage/metrics_v12.json` — updated `est_grams`, `effective_fill_pct`, `est_print_hours_p1s`, `est_filament_cost_usd`, `slicing_note` for both v1.2 STLs (kept `est_grams_slicer_55pct_note` for audit trail).
- `designs/002_rc_crawler_garage_kit.md` — bumped to `v1.3` (`04_test_print` / `UNTESTED` / `REVISE`), replaced legacy `~78 g` estimate with full verified 5-STL matrix (`198.93 g` total / `183.48 g` kit excl. coupon), added explicit P1S slicing guidance for:
  - Tow-shackle locking pins (`50.95 mm²` flat bed contact → `3–5 mm` outer brim recommended with `0.10–0.15 mm` gap)
  - Jerry-can lower outer flange (`1.10 mm` step → inspect Bambu Studio slice preview at `z = 1.0–8.0 mm` for single-perimeter gaps/islands; Arachne recommended if needed)
- `idea-to-print/07_track/TRACKER.md` — reconciled row `002` to `v1.3`, `198.93 g` total (`183.48 g` excl. coupon), keeping `UNTESTED`.
- **Untouched as instructed:** `critic_ralph/reviews/*`, `designs/INDEX.md`, `BACKLOG.md`.

## 3. Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Actual Bambu Studio sliced grams & print time for all 5 plates, plus physical print of `002_garage_coupon_varABC.stl` with caliper readings (`0.20 / 0.30 / 0.40 mm` slider fit) to exit `UNTESTED`.
- **Anything Running Wrong or Out of Sync:** `designs/INDEX.md` was intentionally not edited per task rules, so it may still reflect the prior `002` version/mass until the next authorized sync pass.
