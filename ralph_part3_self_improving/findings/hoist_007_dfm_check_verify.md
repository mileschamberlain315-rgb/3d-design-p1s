# SPEC v003 Verification — Design #007: 1/10 RC Scale Articulated Engine Hoist (`v1.1`)

- **Topic / Question:** Run full `SPEC v003` verification (`[GATE:CAD_DFM_ASSERT]` + `[GATE:PHYSICS_STABILITY]` + loaded 150 g V8 engine stability + raycast bores + assembly clearance audit) on `outputs/007_rc_engine_hoist/` using `product_studio/app/dfm_engine.py` and `product_studio/app/physics_engine.py`.
- **Verdict:** `UPDATED` (3/3 printable plates **100% PASS** `[GATE:CAD_DFM_ASSERT]`, 36/36 raycast bores **OPEN**, and assembled hoist **ROCK SOLID** under simulated **150 g 1/10 RC V8 motor** across all 3 jib positions — **4 real v1.2 CAD assembly interferences** + `metrics.json` mass underestimate caught and documented!)
- **Usefulness Score:** `5 / 5`
- **Print Status:** `UNTESTED` *(honest cap below `SHIP` until `007_hoist_coupon_varABC.stl` is physically printed and logged in `TRACKER.md`)*

---

## 1. `[GATE:CAD_DFM_ASSERT]` — Live `product_studio/app/dfm_engine.py` Audit (3 walls, 15% Gyroid, Stock 0.4 mm Nozzle)

| STL File | Role | Watertight / Winding / Voids | Comps (Act/Exp, Float) | BBox (mm) (`<=240`) | Bed Contact (Plate / Min Part) | Overhangs (`>45°` / `>60°`) | Realistic Mass (`physics_engine`) vs `metrics.json` | DFM Gate |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `007_hoist_coupon_varABC.stl` | Printable (PLA White) | `True / True / 0` | `2/2`, `0` float | `78.0 × 51.0 × 18.0` ✓ | `2,541.3 / 100.0 mm²` ✓ | `0.0% / 0.0%` ✓ | `18.99 g` (`1.13 h`, `$0.38`) vs `18.7 g` | **PASS (100%)** |
| `007_hoist_frame_and_legs.stl` | Printable (PLA Orange) | `True / True / 0` | `7/7`, `0` float | `195.25 × 180.8 × 26.0` ✓ | `9,662.4 / 184.9 mm²` ✓ | `0.9% / 0.5%` ✓ | `80.04 g` (`4.64 h`, `$1.60`) vs `73.7 g` | **PASS (100%)** |
| `007_hoist_boom_and_ram.stl` | Printable (PLA Orange/White) | `True / True / 0` | `9/9`, `0` float | `178.0 × 69.26 × 26.0` ✓ | `4,780.6 / 166.1 mm²` ✓ | `7.0% / 6.1%` ✓ | `42.24 g` (`2.45 h`, `$0.84`) vs `25.5 g` (`+65.6%`!) | **PASS (100%)** |
| `007_hoist_assembled_preview.stl` | Showcase Only (16 parts) | `True / True / 0` | `16/16` multi-joint rig | `173.0 × 127.1 × 222.4` ✓ | `51.2 mm²` (4 curved tires at `Z=0.076 mm`) | `16.1% / 14.4%` *(showcase)* | `122.28 g` hoist (`141.27 g` incl. coupon) | **Showcase OK** |

- **Nozzle-Safe Tip Audit:** Zero `0.00 mm` cone apices; caster kingpin lead-in chamfer frustum `r_tip = 1.80 mm` (`Ø3.60 mm >> 1.10 mm` minimum), J-hook section `4.4 × 5.5 mm`, clevis walls `3.3–3.7 mm`.
- **Mass Estimator Discrepancy Found:** `outputs/007_rc_engine_hoist/metrics.json` used a flat `0.42×` volume multiplier (`99.2 g` hoist / `117.9 g` w/ coupon). `physics_engine.py`'s exact shell-perimeter + 15% gyroid model computes **`122.28 g` hoist (`141.27 g` w/ coupon, ~`8.22 h` total P1S print time, ~`USD 2.82`)** — Plate 02 alone is `42.24 g` (`69.6%` effective fill on thin walls) vs `25.5 g` in `metrics.json`.

---

## 2. Pure-NumPy Möller–Trumbore Raycast Through-Bore Audit (`dfm_engine.raycast_through_bore`)

- **Result: `36 / 36` through-bores OPEN (`0` ray hits along bore axes)** across all 3 printable plates:
  - **Plate 00 (`007_hoist_coupon_varABC.stl`):** `6 / 6` open (`3×` square slide pockets `varA 0.20 / varB 0.30 / varC 0.40 mm` + `3×` M3 bores).
  - **Plate 01 (`007_hoist_frame_and_legs.stl`):** `14 / 14` open (mast boom pivot, ram lower pivot, `2×` outrigger leg pivots, `2×` rear caster sockets + vents, `2×` leg folding bores, `2×` front caster sockets + vents, `4×` caster yoke M3 axle bores).
  - **Plate 02 (`007_hoist_boom_and_ram.stl`):** `16 / 16` open (boom rear pivot, ram upper pivot, `3×` jib lock holes, `3×` inner jib lock holes, jib hook shackle bore, ram base lug bore, piston eye bore, J-hook eye bore, `4×` caster wheel M3 axle bores).
  - **Blind Telescopic Cavities Confirmed Open to Full Depth:** Outer boom square jib pocket depth = `106.0 mm` clear; hydraulic ram cylinder bore depth = `54.0 mm` clear.

---

## 3. `[GATE:PHYSICS_STABILITY]` — Unloaded & Loaded **150 g 1/10 RC V8 Engine** Stability Test (`physics_engine.py`)

- **Printable Plates (Bed Stability):** All 3 printable plates grade **`ROCK SOLID`**:
  - Coupon: `margin = +19.83 mm`, `angle = 70.3°`, hull `3,468 mm²`
  - Frame & Legs: `margin = +66.17 mm`, `angle = 83.4°`, hull `33,125 mm²`
  - Boom & Ram: `margin = +23.61 mm`, `angle = 74.5°`, hull `11,076 mm²`
- **Assembled Hoist Support Polygon (`007_hoist_assembled_preview.stl`):**
  - 4-caster ground ConvexHull area = **`17,212.5 mm²`** (`8` vertices), X range `[1.24, 162.90] mm` (front hull edge at `Y=0` is **`X = 162.66 mm`**; worst-case rear-trailing caster contact is **`X = 159.30 mm`**), Y range `[-58.55, +59.60] mm`.
  - **Unloaded Hoist (`122.28 g` PLA):** CoM = `[52.55, 0.01, 77.87] mm`, tipping margin = **`+51.09 mm`**, min tipping angle = **`33.3°`**, grade = **`ROCK SOLID`**.

### Simulated **150 g 1/10 Scale RC V8 Motor** Hanging Plumb from Extended Jib Hook (`PLA 122.28 g + 150.0 g = 272.28 g` total)

| Jib Lock Position & Boom Angle | Hook / Motor `X` (mm) | Combined CoM `[X, Y, Z]` (mm) | Tipping Margin (mm) | Front `+X` Clearance (mm) | Min Tipping Angle | Verdict (`physics_engine`) | Max Safe Payload Before Front Tip (Preview / Worst-Case Caster) |
| :--- | ---: | :--- | ---: | ---: | ---: | :--- | :--- |
| **`2T` Retracted** (`16°` lift) | `126.20` | `[93.12, 0.00, 118.53]` | **`+52.04 mm`** | `+69.54 mm` | **`23.7°`** | **`ROCK SOLID`** | **Unlimited** (hook inside hull) |
| **`1T` Middle — Preview** (`16°` lift) | `156.96` | `[110.07, 0.00, 123.39]` | **`+50.79 mm`** | `+52.59 mm` | **`22.4°`** | **`ROCK SOLID`** | **Unlimited** (hook inside hull) |
| **`1T` Horizontal** (`0°` boom) | `163.00` | `[113.40, 0.00, 101.00]` | **`+49.26 mm`** | `+49.26 mm` | **`26.0°`** | **`ROCK SOLID`** | `>3.5 kg` (`3,528 g` worst-case caster) |
| **`0.5T` Max Extended** (`16°` lift) | `187.72` | `[127.01, 0.00, 128.25]` | **`+35.64 mm`** | `+35.64 mm` | **`15.5°`** | **`ROCK SOLID`** | **`537 g`** (`459 g` worst-case caster) |
| **`0.5T` Max Extended** (`0°` boom) | `195.00` | `[131.03, 0.00, 101.00]` | **`+31.63 mm`** | `+31.63 mm` | **`17.4°`** | **`ROCK SOLID`** | **`416 g`** (`366 g` worst-case caster) |

- **With `16 g` M3 Steel Hardware Added (`8× M3×18 SHCS + Nyloc`, `288.28 g` total):** Stability improves even further — `1T` preview margin increases to **`+51.04 mm` (`22.8°`)**, and `0.5T` max extended (`16°`) increases from `+35.64 mm` → **`+40.00 mm` (`17.6°`)** because the rear mast/leg bolts pull CoM rearward by `~4.3 mm`.
- **Conclusion on 150 g V8 Motor Load:** **DOES NOT TIP in ANY jib position or boom angle!** Even at worst-case `0.5T` full horizontal extension (`X = 195 mm`) with rear-trailing casters (`X_front = 159.3 mm`), the hoist retains **`+28.27 mm` front tipping margin** and a **`2.44×` payload safety factor** (`365.6 g` tip limit vs `150 g` RC V8 motor).

---

## 4. Bonus SPEC v003 Catch — Pairwise Assembly Boolean Collision Audit (`007_hoist_assembled_preview.stl`)

Testing all `120` pairwise part combinations in `007_hoist_assembled_preview.stl` via `trimesh.boolean.intersection(..., engine="manifold")` exposed **4 real CAD mating interferences** to fix in `#007 v1.2` before final assembly:
1. **`mast <-> boom` (`898.91 mm³` overlap, `Z = 162.60–168.50 mm`) — P1 CAD Fix Needed:** The mast post ends at `x_p = 146.0` (`Z = 168.5 mm`), only `4.0 mm` below the boom pivot (`x_p = 150.0`, `Z = 172.5 mm`), while the `16 mm` tall boom drops `8.0 mm` below its pivot (`Z = 164.5 mm`, heel `162.6 mm` at `16°`). **Fix:** Shorten mast post top from `146.0 → 139.0 mm` (or raise yoke pivot `150.0 → 157.0 mm`) to guarantee `>= 2.0 mm` full-pitch clearance.
2. **`jib <-> hook` (`335.32 mm³` overlap, `X = 151.84–162.08 mm`) — Hardware/Clevis Note:** Hook eye (`5.5 mm` thick) sits centered inside the solid `10 mm` jib tip in the showcase; real assembly requires either a slotted clevis fork on the jib tip or an M3 shackle/split-ring link between jib bore and hook eye.
3. **`boom <-> piston` (`38.52 mm³` overlap, `Z = 176.04–178.61 mm`):** Rectangular piston eye corner clips the underside of the outer boom at `16°` pitch (`ear` bore `z_p = 21.0`, `5.0 mm` from boom underside). **Fix:** Shift boom ram clevis bore `z_p = 21.0 → 23.5 mm` and fillet/round piston eye end.
4. **`mast <-> ram_cyl` (`13.23 mm³` overlap, `X = 13.25–25.00 mm`):** Lower ram cylinder corner clips the front mast face by `~0.75 mm` at steep angle (`ram_ear` bore `z_p = 21.0`). **Fix:** Shift lower ram clevis bore `z_p = 21.0 → 23.0 mm`.

## Actionable Next Steps
1. Print `007_hoist_coupon_varABC.stl` (`18.99 g`, `0.0%` OH) first to lock `varA/B/C` telescopic jib clearance.
2. Queue `#007 v1.2` quick CAD patch fixing the 4 joint clearances (`mast` top `-7 mm`, `ram_ear` `+2 mm`, `boom_ear` `+2.5 mm`, slotted jib hook clevis) before printing Plates 01–02.
3. Update `TRACKER.md` & `designs/007_rc_scale_engine_hoist.md` (still header `v1.0`!) to `v1.1` and realistic `122.3 g` hoist / `141.3 g` w/ coupon mass.
