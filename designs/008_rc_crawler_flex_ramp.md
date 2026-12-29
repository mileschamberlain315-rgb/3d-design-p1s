# Design #008 — 1/10 RC Crawler Modular Articulation Flex Ramp & Suspension Scale Bridge (`v1.0`)

- **ID:** `008_rc_crawler_flex_ramp`
- **Category:** RC Car/Crawler Functional Courses & Scale Accessories
- **Version:** `v1.0` | **Stage:** `04_test_print` | **Print Status:** `UNTESTED`
- **Originality:** 100% original parametric CAD (`worker_ralph/cad/008_rc_crawler_flex_ramp.py`) — zero copied STLs, zero brand logos
- **Materials (On Hand):** `PLA Orange` (20° articulated flex ramp wedge + 4× bow-tie locking dovetail keys) + `PLA White` (suspension bridge deck span + `varABC` snap-fit clearance coupon)
- **Target User (`rules/DEMOGRAPHIC.md`):** Adult 1/10 RC crawler builders & tabletop scale course hobbyists (`18–45+`) pairing `#008` with `#002 RC Crawler Garage Kit` and `#007 RC Engine Hoist` for indoor suspension articulation testing and desk photography.

## Key Engineering Dimensions & Bambu Lab P1S Print Plan (`0.4 mm` Stainless Nozzle)
- **Track Width:** `82.0 mm` total (`64.0 mm` clear driving lane between twin `9.0 mm × 8.0 mm` wheel guide curbs — fits 1/10 crawler tires up to `~56 mm` wide).
- **Articulation Ramp Slope:** `2.0 mm` nozzle-safe entry lip rising to `58.0 mm` flat docking plateau over `154.0 mm` run → **`19.98°` (`≈ 20.0°`)** articulation angle, with `5° / 10° / 15° / 20°` side graduation tick notches and 11 pairs of raised chevron tire traction ribs.
- **Suspension Scale Bridge Arch:** `40.0 mm` solid grounded piers on each end (`X = 0..40` and `120..160`), `80.0 mm` pointed gabled arch span rising to `Z = 48.0 mm` (`39.8°` overhang from vertical, strictly `< 45°` → **0 supports**!), `10.0 mm` crown beam under deck.
- **Modular Locking Interface:** Vertical bow-tie dovetail locking keys (`28.0 × 21.0 × 22.0 mm`, `12.0 mm` neck, **`0.25 mm/side`** nominal clearance matching `varB`) + integral male chaining tabs on bridge right seam (`+12.0 mm` → `172.0 mm` total) + right-pier side-link female sockets for parallel dual-track locking.

## Printable Plates & Verified Metrics (`outputs/008_crawler_flex_ramp/`)
| File | Material | Shells | BBox (mm) | Bed Contact | Overhang >45° | Watertight | Printed Mass (3 walls / 15% Gyroid) | Solid Mass (PLA 1.24 g/cm³) | Est. P1S Time | DFM Score |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `008_ramp_coupon_varABC.stl` | `PLA White` | `2/2` | `104.0 × 62.0 × 12.0` | `3,083.5 mm²` | `0.00%` | `True` | `19.66 g` | `45.83 g` | `~1.1 h` | **`100.0%`** |
| `008_ramp_wedge_left.stl` | `PLA Orange` | `1/1` | `180.0 × 82.0 × 66.0` | `14,244.1 mm²` | `0.09%` | `True` | `159.98 g` | `625.34 g` | `~9.2 h` | **`100.0%`** |
| `008_bridge_deck_span.stl` | `PLA White` | `1/1` | `172.0 × 82.0 × 66.0` | `5,961.2 mm²` | `0.70%` | `True` | `188.43 g` | `741.62 g` | `~10.7 h` | **`100.0%`** |
| `008_dovetail_keys_4x.stl` | `PLA Orange` | `4/4` | `66.0 × 52.0 × 22.0` | `1,848.0 mm²` | `0.00%` | `True` | `21.25 g` | `50.42 g` | `~1.3 h` | **`100.0%`** |
| `008_assembled_preview.stl` *(ref only)* | `PLA Orange + White` | `6/6` | `352.2 × 110.0 × 66.0` | `22,053.3 mm²` | `0.38%` | `True` | `369.7 g` | `1,417.4 g` | *preview* | **`100.0%`** |

- **Exact Assembled Collision Volume (`manifold3d`):** **`0.0000 mm³`** (`0` pairwise intersections across all 6 assembled parts).
- **Load-Case Tip Stability (`product_studio/app/physics_engine.py`):**
  - Ramp unloaded: **`+41.00 mm`** margin (`61.5°`, `ROCK SOLID`)
  - Ramp + `800 g` corner wheel load at mid-slope: **`+41.00 mm`** (`53.5°`, `ROCK SOLID`)
  - Ramp + `800 g` corner wheel load at crest: **`+27.93 mm`** (`24.2°`, `ROCK SOLID`)
  - Ramp + `1,500 g` axle load at crest: **`+30.01 mm`** (`23.0°`, `ROCK SOLID`)
  - Bridge + `800 g` corner / `1,500 g` axle mid-span: **`+41.00 mm`** (`33.0°` / `29.9°`, `ROCK SOLID`)
  - Assembled + `800 g` seam / `1,500 g` bridge axle: **`+49.27 mm` / `+52.06 mm`** (`41.0°` / `38.1°`, `ROCK SOLID`)

## Slicer Settings & Honest Status
- **Bambu Studio (`P1S 0.4 mm`):** `0.20 mm` Standard (or `0.16 mm` Optimal), `3 walls`, `15% Gyroid` infill, **0 supports**, PLA door cracked / top glass propped (`<35–40 °C`).
- **Print First:** `008_ramp_coupon_varABC.stl` to select tightest hand-removable dovetail snap fit (`varA 0.15 mm`, `varB 0.25 mm`, `varC 0.35 mm`).
- **Honest Print Cap:** **`UNTESTED`** physically — no real Bambu Lab P1S print has been logged in `idea-to-print/07_track/TRACKER.md` yet.
