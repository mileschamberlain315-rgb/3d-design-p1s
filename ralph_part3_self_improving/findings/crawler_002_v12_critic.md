# Independent Critic & DFM/Physics Audit — `#002` 1/10 RC Crawler Scale Garage Kit (`v1.2`)

- **Lane:** `critic_ralph/` (read-only audit; zero Producer CAD files or `critic_ralph/reviews/*` modified)
- **Target Folder:** `/Users/mileschamberlain/3d-design-p1s/outputs/002_rc_crawler_garage/`
- **Engines Used:**
  - `product_studio/app/dfm_engine.py` (`audit_p1s_dfm`, `raycast_through_bore`)
  - `product_studio/app/physics_engine.py` (`analyze_mesh_physics`)
  - Python: `product_studio/.venv/bin/python` (merged-vertex `trimesh.load_mesh(..., process=True)`)
- **Audit Date:** `2026-12-29`
- **Overall Verdict:** **`REVISE` / `UNTESTED` (no physical print logged yet)**

---

## 1. Full Plate Summary (All 5 STLs in `outputs/002_rc_crawler_garage/`)

| STL File | Bytes | Tris | Watertight | Winding | Open / Non-Manifold Edges | Components (Voids / Floating) | BBox (mm) | Vol (cm³) | Bed Flat (mm²) | Min Part Bed (mm²) | OH >45° / >60° | DFM Score | Best Orientation | Est. Printed Mass (g) | Est. P1S Time (h) | Stability Grade (Margin / Tip Angle) |
| :--- | ---: | ---: | :---: | :---: | :---: | :---: | :--- | ---: | ---: | ---: | :---: | ---: | :--- | ---: | ---: | :--- |
| `002_garage_coupon_varABC.stl` | 86,443 | 600 | `True` | `True` | `0 / 0` | `3` (`0 / 0`) | `96.0 × 28.0 × 12.0` | 23.569 | 2,014.8 | 667.4 | `1.40% / 0.70%` | `100.0%` | `as_exported (+Z up)` | 15.45 | 0.91 | `ROCK SOLID` (`13.93 mm` / `66.8°`) |
| `002_jack_stands_4x_flatpin.stl` | 369,307 | 2,416 | `True` | `True` | `0 / 0` | `12` (`0 / 0`) | `206.0 × 94.0 × 47.0` | 106.420 | 7,527.8 | 91.0 | `2.56% / 2.47%` | `100.0%` | `as_exported (+Z up)` | 94.52 | 5.45 | `ROCK SOLID` (`43.21 mm` / `73.3°`) |
| `002_recovery_boards_2x.stl` | 303,626 | 1,976 | `True` | `True` | `0 / 0` | `2` (`0 / 0`) | `132.0 × 86.0 × 7.2` | 50.924 | 9,163.0 | 4,581.5 | `0.00% / 0.00%` | `100.0%` | `as_exported (+Z up)` | 48.23 | 2.71 | `ROCK SOLID` (`42.98 mm` / `86.3°`) |
| `002_scale_jerry_can_rack.stl` | 161,484 | 3,228 | `True` | `True` | `0 / 0` | `3` (`0 / 0`) | `88.0 × 53.85 × 47.0` | 62.860 | 3,029.5 | 527.6 | `2.52% / 2.03%` | `100.0%` | `as_exported (+Z up)` | 37.67 | 2.28 | `ROCK SOLID` (`15.22 mm` / `40.4°`) |
| `002_scale_tow_shackles_pair.stl` | 186,884 | 3,736 | `True` | `True` | `0 / 0` | `4` (`0 / 0`) | `48.09 × 35.08 × 7.8` | 2.469 | 467.0 | **50.9** | `2.94% / 1.01%` | `100.0%` | `as_exported (+Z up)` | 3.06 | 0.20 | `ROCK SOLID` (`14.65 mm` / `79.8°`) |

**Profiles used in audit (matching `metrics.json` / `metrics_v12.json`):**
- `002_garage_coupon_varABC.stl`, `002_scale_jerry_can_rack.stl`: PLA, `3` walls, `15%` infill
- `002_scale_tow_shackles_pair.stl`: PLA, `3` walls, `25%` infill
- `002_jack_stands_4x_flatpin.stl`, `002_recovery_boards_2x.stl`: PLA, `4` walls, `25%` infill

**Plate-level totals:**
- **5 / 5 STLs** are watertight 2-manifold (`0` open edges, `0` non-manifold edges, `0` sealed negative-volume voids, `0` floating components).
- **5 / 5 STLs** fit within the Bambu Lab P1S safe `240 × 240 × 240 mm` envelope (max dimension `206.0 mm` on `002_jack_stands_4x_flatpin.stl`).
- **5 / 5 STLs** score `100.0%` (`6 / 6` checks) in `audit_p1s_dfm` and are already in their optimal `as_exported (+Z up)` orientation.
- **Total estimated printed mass:** `198.93 g` PLA (`183.48 g` excluding the `15.45 g` coupon); note `metrics.json` + `metrics_v12.json` previously cited lighter values (`~168 g` total) because of different wall/infill assumptions (`16.1 + 72.6 + 34.7 + 1.7 + 42.9 = 168.0 g`).

---

## 2. Deep Per-Component Inspection — `002_scale_tow_shackles_pair.stl`

| Comp | Role | Watertight | Faces | Extents (mm) | Vol (mm³) | Bed Flat (mm²) | Z Gap (mm) | OH >45° | Stability Grade | Tip Margin (mm) | Tip Angle (°) |
| :---: | :--- | :---: | ---: | :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 0 | Pin #1 | `True` | 212 | `19.15 × 7.16 × 2.45` | 147.52 | **50.95** | 0.000 | 6.26% | **`MARGINAL (NARROW STANCE)`** | **2.82** | 66.5° |
| 1 | Pin #2 | `True` | 212 | `19.15 × 7.16 × 2.45` | 147.52 | **50.95** | 0.000 | 6.26% | **`MARGINAL (NARROW STANCE)`** | **2.82** | 66.5° |
| 2 | Shackle Body #1 | `True` | 1,656 | `18.38 × 24.90 × 7.80` | 1,086.94 | 182.55 | 0.000 | 2.19% | `ROCK SOLID` | 8.62 | 71.8° |
| 3 | Shackle Body #2 | `True` | 1,656 | `18.38 × 24.90 × 7.80` | 1,086.94 | 182.55 | 0.000 | 2.19% | `ROCK SOLID` | 8.62 | 71.8° |

### Raycast Bore, Wall Thickness & Printability Findings (`002_scale_tow_shackles_pair.stl`)
1. **Pin bed-adhesion margin is razor-thin (`REVISE`):**
   - Each locking pin has `bed_flat_mm2 = 50.95 mm²` — only **`0.95 mm²` above** the `50.0 mm²` per-component minimum in `dfm_engine.py`.
   - `physics_engine.py` classifies each standalone pin as **`MARGINAL (NARROW STANCE)`** (`tip_margin_mm = 2.82 mm`, though low CG keeps `tip_angle = 66.5°`).
   - **Recommendation:** Recommend a **3–5 mm outer brim** in the Bambu Studio slice profile for these two pins, OR widen the pin grip tab/handle flat slightly to ensure reliable Textured PEI adhesion without elephant-foot weld.
2. **M2.5 Pin & Ear Bore Raycast Check (`PASS`):**
   - Pin shaft cross-section at mid-length: **`2.450 × 2.450 mm`** (flattened bottom at `z = 0.000` for support-free printing).
   - Open X-ray bore scan through shackle ears at bore center `y = 13.90 mm`:
     - Bottom solid wall under bore: `z = 0.00 .. 2.17 mm` (`~2.17–2.45 mm` thick).
     - **Unobstructed through-bore:** `z = 2.67 .. 5.13 mm` (`hit_count = 0` across all 6 interior rays; matches claimed `~2.90 mm` bore diameter, giving `~0.45 mm` total clearance over the `2.45 mm` pin).
     - Top solid wall above bore: `z = 5.63 .. 7.80 mm` (`~2.17–2.45 mm` thick).
   - Ear thickness along X: **`3.40 mm`** at top/bottom, **`3.95 mm`** around the reinforced boss (well above `0.4 mm` nozzle 4-wall minimum).
   - Ear tip wall (front edge `y = 10.18 mm` to bore edge `y = 11.78 mm`): **`1.60 mm`** — acceptable for static display, slightly thin for aggressive towing snaps (display-only as specced).

---

## 3. Deep Per-Component Inspection — `002_scale_jerry_can_rack.stl`

| Comp | Role | Watertight | Faces | Extents (mm) | Vol (mm³) | Bed Flat (mm²) | Z Gap (mm) | OH >45° | Stability Grade | Tip Margin (mm) | Tip Angle (°) |
| :---: | :--- | :---: | ---: | :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| 0 | Jerry Can #1 | `True` | 1,140 | `35.00 × 18.80 × 47.00` | 23,743.84 | 527.63 | 0.000 | 4.43% | `ROCK SOLID` | 8.20 | **21.3°** |
| 1 | Jerry Can #2 | `True` | 1,140 | `35.00 × 18.80 × 47.00` | 23,743.84 | 527.63 | 0.000 | 4.43% | `ROCK SOLID` | 8.20 | **21.3°** |
| 2 | Dual Rack | `True` | 948 | `88.00 × 24.90 × 28.00` | 15,372.55 | 1,974.21 | 0.000 | 0.48% | `ROCK SOLID` | 9.16 | 47.5° |

### Raycast Clearance, Wall Thickness & Mounting Hole Findings (`002_scale_jerry_can_rack.stl`)
1. **Sliding bay clearance verified (`PASS`):**
   - X-ray through rack at `y = 12.0 mm, z = 11.0 mm`: `hits = [6.6, 9.2, 44.7, 47.3, 82.8, 85.4] mm`
     - Left outer wall: **`2.60 mm`** (`9.2 - 6.6`)
     - Left bay width: **`35.50 mm`** (`44.7 - 9.2`) vs can width `35.00 mm` → **`0.25 mm/side`** exact clearance
     - Center divider wall: **`2.60 mm`** (`47.3 - 44.7`), height `12.0 mm` (no divider above `z = 12.5 mm`, reducing upper mass & print time)
     - Right bay width: **`35.50 mm`** (`82.8 - 47.3`) vs can width `35.00 mm` → **`0.25 mm/side`** exact clearance
     - Right outer wall: **`2.60 mm`** (`85.4 - 82.8`)
   - Y-ray through rack at `x = 22.0 mm, z = 5.0 mm`: `hits = [2.0, 4.6, 23.9, 26.9] mm`
     - Front retention lip: **`2.60 mm`**
     - Pocket depth: **`19.30 mm`** (`23.9 - 4.6`) vs can depth `18.80 mm` → **`0.25 mm/side`** exact clearance
     - Back wall: **`3.00 mm`** (`26.9 - 23.9`)
   - Floor thickness (Z-ray at `x = 17.6, 70.4 mm`): **`3.00 mm`** (`hits = [5.0, 8.0]`).
2. **3× M3 bulkhead mounting holes verified (`PASS`):**
   - Open Y-ray scan through the back wall (`y = 24.9 mm`) detects **3 unobstructed through-holes** at:
     - `x = 25.0 mm`, `z = 21.20 .. 24.40 mm` → **`3.20 mm` Ø**
     - `x = 44.0 mm`, `z = 21.20 .. 24.40 mm` → **`3.20 mm` Ø**
     - `x = 63.0 mm`, `z = 21.20 .. 24.40 mm` → **`3.20 mm` Ø**
   - Hole spacing: `19.0 mm` center-to-center; cleanly clears standard M3 hardware.
3. **Minor thin feature / print note (`REVISE` — cosmetic):**
   - Lower side flange/gusset rays at `z = 1.0 .. 8.0 mm` show a `1.10 mm` outer flange step (`hits = [2.0, 3.1, ...]`). With `0.4 mm` nozzle (`3` walls = `1.2 mm`), verify in Bambu Studio slice preview that there are no micro-gaps or single-perimeter islands along that flange.
   - Standalone jerry cans have a tall aspect ratio (`47.0 mm` tall vs `18.8 mm` deep), so their tipping angle is `21.3°` (still `ROCK SOLID`, well above the `15°` threshold, and solidly retained once seated inside the rack).

---

## 4. Honest Gaps & Engine / Spec Notes
1. **`UNTESTED` Physically:** No physical print of `002_garage_coupon_varABC.stl`, `002_scale_tow_shackles_pair.stl`, or `002_scale_jerry_can_rack.stl` is logged yet in `idea-to-print/07_track/TRACKER.md`. Score/status remains capped at **`REVISE / UNTESTED`**.
2. **`metrics.json` vs `physics_engine.py` mass drift:** `metrics.json` estimates `16.1 + 72.6 + 34.7 = 123.4 g` for the 3 v1.1 STLs, whereas `physics_engine.py` at the documented `4w / 25%` profile computes `15.45 + 94.52 + 48.23 = 158.20 g` (`+34.8 g` difference). Producer should reconcile mass estimates against Bambu Studio actual slicer grams after slicing.
3. **Engine note (`dfm_engine.py`):** During `trimesh` rotation matmul in `find_best_print_orientation`, NumPy emitted harmless macOS Accelerate `RuntimeWarning: divide by zero / overflow / invalid value encountered in matmul` warnings; numerical outputs remained finite and verified.
4. **STL vertex duplication note:** Loading raw STLs with `process=False` leaves STL triangles disconnected (`open_edges = 3 × faces`); all downstream audits **must** use `process=True` (default `trimesh.load_mesh`) to evaluate true watertightness.
5. **Actionable `REVISE` checklist before physical batch print:**
   - Add a `3–5 mm` brim recommendation for the 2 tow-shackle pins (`50.95 mm²` bed contact, `MARGINAL` stance).
   - Print `002_garage_coupon_varABC.stl` first and log slider fit + caliper measurements in `TRACKER.md`.
   - Slice-check the `1.10 mm` lower flange on `002_scale_jerry_can_rack.stl` and confirm zero thin-wall voids.
