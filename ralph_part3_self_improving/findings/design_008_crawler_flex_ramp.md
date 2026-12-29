# Finding — `design_008_crawler_flex_ramp` (Producer Build & Verification)

- **Design:** `#008` — 1/10 RC Crawler Modular Articulation Flex Ramp & Suspension Scale Bridge (`v1.0`)
- **Agent Lane:** Producer (`worker_ralph/`)
- **Status:** CAD Complete, **100.0% DFM**, **0.0000 mm³ Collision**, **`ROCK SOLID` Stability**, Physically **`UNTESTED`**
- **CAD Script:** [008_rc_crawler_flex_ramp.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/008_rc_crawler_flex_ramp.py)
- **Design Spec:** [008_rc_crawler_flex_ramp.md](file:///Users/mileschamberlain/3d-design-p1s/designs/008_rc_crawler_flex_ramp.md)
- **Outputs:** [metrics.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/008_crawler_flex_ramp/metrics.json) and 5 watertight `.stl` files in `outputs/008_crawler_flex_ramp/`

## Engineering Catch & Fix During Build (v1.0 Iteration)
1. **Bridge Arch Overhang Angle (`16.77% -> 0.70%`, DFM `83.3% -> 100.0%`):**
   - Initial draft used `PIER_LEN = 30 mm` (`half_span = 50 mm`) and `ARCH_PEAK_Z = 46 mm`. `atan(46/50) = 42.6°` from horizontal meant **`47.4°` overhang from vertical** (`> 45°` FDM limit), triggering a DFM fail in `product_studio/app/dfm_engine.py`.
   - Fix: Widened piers to `PIER_LEN = 40.0 mm` (`half_span = 40.0 mm`) and raised arch peak to `ARCH_PEAK_Z = 48.0 mm`, yielding a **`39.8°` overhang from vertical** (strictly `< 45°`). Bed contact increased from `4,321.2 mm²` to `5,961.2 mm²`, overhang dropped to `0.70%`, and bridge DFM hit **`100.0%`**.
2. **Assembled Preview Coplanar Seam Welding (`comp=10/6, wt=False -> comp=6/6, wt=True`):**
   - Placing `ramp_wedge_left` (`X = 0..180`) and `bridge_deck_span` (`X = 180..340`) with an exact `0.00 mm` seam caused STL vertex welding along the coplanar boundary upon reload, breaking manifoldness.
   - Fix: Added a realistic **`0.20 mm` physical assembly seam clearance** (`bridge_x = 180.20 mm`, seam keys centered at `X = 180.10 mm`). Post-export reload verified exact **`6/6` watertight manifold shells (`wt=True`)** and **`0.0000 mm³` exact boolean collision volume**.

## Verified Summary Table
- **Printable Plates:** `4` (`008_ramp_coupon_varABC.stl`, `008_ramp_wedge_left.stl`, `008_bridge_deck_span.stl`, `008_dovetail_keys_4x.stl`) + `1` assembled showcase preview (`008_assembled_preview.stl`)
- **Total Printed Mass (3 walls / 15% Gyroid):** **`389.32 g`** including coupon (`19.66 g` coupon + `159.98 g` ramp + `188.43 g` bridge + `21.25 g` keys); **`369.66 g`** assembled kit without coupon.
- **Total Solid Equivalent Mass (PLA `1.24 g/cm³`):** **`1,463.21 g`** including coupon (`1,417.38 g` assembled kit without coupon).
- **DFM Score:** **`100.0%`** across all 5 exported STLs (`0` sealed voids, `0` floating parts, all printable plates `<= 180.0 mm <= 240.0 mm` safe margin, all bed contacts `>= 1,848.0 mm²`, min part bed contact `>= 273.9 mm²`).
- **Physics Stability (1/10 RC Crawler `800 g` corner / `1,500 g` axle):** **`10/10` load cases `ROCK SOLID`**, minimum positive tipping margin **`+27.93 mm`** (`24.2°`) on ramp crest (`800 g` corner) and **`+30.01 mm`** (`23.0°`) under `1,500 g` axle load at ramp crest.
- **Exact Collision Volume:** **`0.0000 mm³`** (`pairwise_intersections_mm3 = {}`).

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical print result of `008_ramp_coupon_varABC.stl` (`0.15 / 0.25 / 0.35 mm`) on the Bambu Lab P1S to lock final dovetail snap-fit clearance before committing `369.7 g` of filament to the full ramp + bridge kit; real caliper measurement of the target 1/10 RC crawler's tire width and axle weight.
- **Anything Running Wrong or Out of Sync:** `product_studio/app/dfm_engine.py` line 107 emits benign NumPy `RuntimeWarning` (`divide by zero` / `overflow` / `invalid value`) during `norms0 @ R.T` on float64 arrays under Accelerate BLAS; did not affect DFM output (all results verified finite and exact). Also, `designs/INDEX.md` and `BACKLOG.md` were intentionally left untouched per Producer lane instructions — Coordinator/Website agent should sync `#008` in the next step.
