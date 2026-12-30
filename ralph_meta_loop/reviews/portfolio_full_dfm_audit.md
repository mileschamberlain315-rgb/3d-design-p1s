# Portfolio Full DFM Audit (`ralph_meta_loop/reviews/portfolio_full_dfm_audit.md`)

- **Audit Engine:** `product_studio/app/dfm_engine.py` (`audit_p1s_dfm`, Bambu Lab P1S `256×256×256 mm` hard / `240 mm` safe, stock `0.4 mm` stainless nozzle, PLA default: 3 walls, 15% infill)
- **Scope:** All non-T-Rex printable STLs across `outputs/` (`001`, `002`, `003`, `005`, `007`, `008`) — 22 printable plates + 2 non-printable assembled showcase previews
- **Verdict:** **PASS — ZERO REGRESSIONS (`22 / 22` printable plates `100.0%` DFM PASS, `0` sealed voids, `0` floating shells, `0` DFM failures)**

## Per-Design Printable Plate Summary

| Design | Printable Plates | DFM Pass (100%) | Watertight | `<= 240 mm` | Sealed Voids | Floating Shells | Total Mass (g) | Est. P1S Time (h) | Remaining DFM Warnings |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `001_dx8_stand` | 3 | 3 / 3 | 3 / 3 | 3 / 3 | 0 | 0 | 197.97 | 11.46 | None |
| `002_rc_crawler_garage` | 5 | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | 165.32 | 9.68 | None *(advisory: `002_scale_tow_shackles_pair.stl` min part bed = `50.9 mm²`, passes `>= 50 mm²`)* |
| `003_techdeck_obstacles` | 4 | 4 / 4 | 4 / 4 | 4 / 4 | 0 | 0 | 234.78 | 13.48 | None |
| `005_static_heli_rack` | 3 | 3 / 3 | 3 / 3 | 3 / 3 | 0 | 0 | 164.74 | 9.57 | None |
| `007_rc_engine_hoist` | 3 | 3 / 3 | 3 / 3 | 3 / 3 | 0 | 0 | 141.17 | 8.16 | None *(advisory: `007_hoist_boom_and_ram.stl` `>45°` OH = `7.19%`, passes `<= 12%`)* |
| `008_crawler_flex_ramp` | 4 | 4 / 4 | 4 / 4 | 4 / 4 | 0 | 0 | 389.32 | 22.31 | None |
| **TOTAL (Printable)** | **22** | **22 / 22** | **22 / 22** | **22 / 22** | **0** | **0** | **1,293.30** | **74.66** | **0 failures (2 minor advisories)** |

## Per-Plate Audit Breakdown (22 Printable Plates)

| Design | STL File | BBox `X × Y × Z` (mm) | Shells | Watertight | Voids | Floating | Bed / Min Part (`mm²`) | `>45°` / `>60°` OH (%) | Mass (g) | DFM Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `001` | `001_dx8_accent_rails.stl` | 20.0 × 33.4 × 5.2 | 2 | PASS | 0 | 0 | 400.8 / 200.4 | 0.00 / 0.00 | 2.06 | 100.0% |
| `001` | `001_dx8_coupon_varABC.stl` | 108.0 × 46.0 × 11.0 | 3 | PASS | 0 | 0 | 4,416.0 / 1,472.0 | 0.95 / 0.95 | 23.43 | 100.0% |
| `001` | `001_dx8_stand_body.stl` | 178.0 × 148.0 × 92.0 | 1 | PASS | 0 | 0 | 18,115.3 / 18,115.3 | 2.04 / 1.37 | 172.48 | 100.0% |
| `002` | `002_garage_coupon_varABC.stl` | 96.0 × 28.0 × 12.0 | 3 | PASS | 0 | 0 | 2,014.8 / 667.4 | 1.40 / 0.70 | 15.45 | 100.0% |
| `002` | `002_jack_stands_4x_flatpin.stl` | 206.0 × 94.0 × 47.0 | 12 | PASS | 0 | 0 | 7,527.8 / 91.0 | 2.56 / 2.47 | 72.09 | 100.0% |
| `002` | `002_recovery_boards_2x.stl` | 132.0 × 86.0 × 7.2 | 2 | PASS | 0 | 0 | 9,163.0 / 4,581.5 | 0.00 / 0.00 | 37.05 | 100.0% |
| `002` | `002_scale_jerry_can_rack.stl` | 88.0 × 53.85 × 47.0 | 3 | PASS | 0 | 0 | 3,029.5 / 527.6 | 2.52 / 2.03 | 37.67 | 100.0% |
| `002` | `002_scale_tow_shackles_pair.stl` | 48.09 × 35.08 × 7.8 | 4 | PASS | 0 | 0 | 467.0 / 50.9 | 2.94 / 1.01 | 3.06 | 100.0% |
| `003` | `003_dovetail_keys_4x.stl` | 104.0 × 15.6 × 16.0 | 4 | PASS | 0 | 0 | 1,024.0 / 256.0 | 0.00 / 0.00 | 10.35 | 100.0% |
| `003` | `003_kicker_ramp.stl` | 145.0 × 82.0 × 44.0 | 1 | PASS | 0 | 0 | 11,295.4 / 11,295.4 | 3.06 / 1.64 | 90.37 | 100.0% |
| `003` | `003_manual_box_coping.stl` | 165.0 × 70.0 × 34.0 | 1 | PASS | 0 | 0 | 10,820.8 / 10,820.8 | 3.65 / 1.79 | 115.05 | 100.0% |
| `003` | `003_techdeck_coupon_varABC.stl` | 102.0 × 57.8 × 12.0 | 4 | PASS | 0 | 0 | 2,730.4 / 256.0 | 0.00 / 0.00 | 19.01 | 100.0% |
| `005` | `005_heli_coupon_varABC.stl` | 96.0 × 22.0 × 22.0 | 3 | PASS | 0 | 0 | 1,848.0 / 616.0 | 3.35 / 1.85 | 19.49 | 100.0% |
| `005` | `005_heli_cradle_pair.stl` | 132.0 × 70.0 × 56.0 | 2 | PASS | 0 | 0 | 7,392.0 / 3,696.0 | 3.57 / 2.37 | 101.54 | 100.0% |
| `005` | `005_lipo_checker_dock.stl` | 96.0 × 56.0 × 24.0 | 1 | PASS | 0 | 0 | 5,376.0 / 5,376.0 | 0.00 / 0.00 | 43.71 | 100.0% |
| `007` | `007_hoist_boom_and_ram.stl` | 178.0 × 69.26 × 30.0 | 9 | PASS | 0 | 0 | 4,710.2 / 166.1 | 7.19 / 6.33 | 42.38 | 100.0% |
| `007` | `007_hoist_coupon_varABC.stl` | 78.0 × 51.0 × 18.0 | 2 | PASS | 0 | 0 | 2,541.3 / 100.0 | 0.00 / 0.00 | 18.99 | 100.0% |
| `007` | `007_hoist_frame_and_legs.stl` | 195.25 × 180.8 × 28.5 | 7 | PASS | 0 | 0 | 9,540.6 / 184.9 | 0.89 / 0.51 | 79.80 | 100.0% |
| `008` | `008_bridge_deck_span.stl` | 172.0 × 82.0 × 66.0 | 1 | PASS | 0 | 0 | 5,961.2 / 5,961.2 | 0.70 / 0.70 | 188.43 | 100.0% |
| `008` | `008_dovetail_keys_4x.stl` | 66.0 × 52.0 × 22.0 | 4 | PASS | 0 | 0 | 1,848.0 / 462.0 | 0.00 / 0.00 | 21.25 | 100.0% |
| `008` | `008_ramp_coupon_varABC.stl` | 104.0 × 62.0 × 12.0 | 2 | PASS | 0 | 0 | 3,083.5 / 273.9 | 0.00 / 0.00 | 19.66 | 100.0% |
| `008` | `008_ramp_wedge_left.stl` | 180.0 × 82.0 × 66.0 | 1 | PASS | 0 | 0 | 14,244.1 / 14,244.1 | 0.09 / 0.09 | 159.98 | 100.0% |

## Non-Printable Assembled Showcase Previews (Reference Only)

Excluded from printable plate totals; audited with `is_assembled_showcase=True` to verify mesh integrity:

| Design | STL File | BBox `X × Y × Z` (mm) | Shells | Watertight | Voids | Notes |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `007` | `007_hoist_assembled_preview.stl` | 172.99 × 127.14 × 222.16 | 16 | PASS | 0 | Assembled pose (`12` elevated rig parts, `51.2 mm²` caster contact, `15.98%` OH) — print individual `007_hoist_*` plates |
| `008` | `008_assembled_preview.stl` | 352.20 × 110.00 × 66.00 | 6 | PASS | 0 | Full assembled span exceeds `256 mm` P1S bed — print individual `<= 180 mm` plates |
