- **Topic / Question:** Can `#001 DX8 Transmitter Stand` and `#003 Tech Deck Obstacles` safely hit ~50% filament savings via hollow/ribbed OpenSCAD lightening cuts while keeping stiffness, flat bed adhesion, and `>=2.0 mm` walls on Bambu Lab P1S (`0.4 mm` nozzle, PLA)?
- **Verdict:** NEW
- **Novelty Score (0–5):** 4
- **Decision Impact:** Fix the filament estimator in `metrics.json` (currently hard-coded to `0.55 × 1.24 = 0.682 g/cm³`) and correct `designs/001_*.md` (`~145 g` → actual `248.5 g` doc spec / `205.9 g` @ `3w+15%`) and `designs/003_*.md` (`~120 g` → actual `293.4 g` doc spec / `228.8 g` @ `3w+15%`). Apply **U-base + spine/riser through-cutouts** on `#001` and **8–10% gyroid + underside open bays (`<=20 mm` bridge)** on `#003` — **do NOT** add dense `<=20 mm` CAD rib grids to parts already at `15%` infill (adds wall perimeter mass and *loses* filament).

---

## 1. Real STL Measurements vs. `metrics.json` vs. `designs/*.md`

Measured directly from STLs via `trimesh` 5.2.6 + layer-by-layer Shapely polygon slicing (`PLA = 1.24 g/cm³`; slice volume verification error `0.00%–0.07%` on all primary parts, `-0.71%` on `#001` coupon).

| Design / STL | BBox (mm) | Solid Vol (cm³) | Area (cm²) | Bed Contact (cm²) | `metrics.json` est_g | Design Doc est_g | **3w@0.42 + 15% gyroid** (`0.20 mm`, 5t/4b) | **Doc Spec** (`#001`: 4w+20%; `#003`: 5w+20%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `#001 stand_body` | 178×148×92 | 505.38 | 971.82 | 247.7 | 344.7 g (55.0%) | ~145 g* | **204.2 g** (72.1w + 57.5tb + 74.6inf, 32.6% solid) | **246.5 g** (95.3w + 56.1tb + 95.0inf, 39.3% solid) |
| `#001 accent_rails` | 20×33.4×5.2 | 2.03 | 15.43 | 4.0 | 1.4 g (55.7%) | (incl.*) | **1.7 g** (69.4% solid) | **2.0 g** (78.8% solid) |
| `#001 coupon_varABC` | 108×46×10 | 29.47 | 154.04 | 44.2 | 20.1 g (55.0%) | — | **20.6 g** (56.3% solid) | **23.4 g** (64.0% solid) |
| `#003 kicker_ramp` | 145×82×44 | 332.74 | 384.22 | 112.9 | 226.9 g (55.0%) | ~120 g† | **103.3 g** (25.3w + 23.4tb + 54.6inf, 25.0% solid) | **131.1 g** (41.8w + 18.9tb + 70.4inf, 31.8% solid) |
| `#003 manual_box` | 165×70×34 | 377.90 | 400.51 | 102.8 | 257.7 g (55.0%) | (incl.†) | **114.6 g** (26.2w + 25.8tb + 62.5inf, 24.5% solid) | **147.9 g** (43.5w + 24.2tb + 80.3inf, 31.6% solid) |
| `#003 dovetail_keys_4x` | 103.6×15.6×16 | 19.57 | 69.52 | 12.2 | 13.3 g (54.8%) | (incl.†) | **10.9 g** (44.9% solid) | **14.4 g** (59.2% solid) |
| `#003 coupon_varABC` | 102×30×12 | 23.02 | 106.06 | 19.3 | 15.7 g (55.0%) | — | **15.5 g** (54.2% solid) | **20.9 g** (73.2% solid) |

- `*` `#001` total (body + rails) is **248.5 g** at doc spec (`+71%` over `~145 g`) and **205.9 g** at `3w+15%` (`+42%` over `~145 g`).
- `†` `#003` total (ramp + box + keys) is **293.4 g** at doc spec (`2.45×` over `~120 g`) and **228.8 g** at `3w+15%` (`1.91×` over `~120 g`).
- **Root Cause of Confusion:** `metrics.json` ignores real wall/infill math and multiplies solid volume by a flat `0.55 × 1.24 = 0.682 g/cm³`. Meanwhile, `designs/*.md` hand-estimates are wildly optimistic (`145 g` and `120 g`). Both `#001` and `#003` are **already 68–75% hollow** at `3w + 15% gyroid` relative to solid PLA!

---

## 2. Highest-Waste Solid Blocks (Z-Band Solid Volume Audit)

- **`#001 stand_body` (`505.38 cm³` solid):**
  - `z = 0.0–9.0 mm` (base slab): **`218.03 cm³` (43.1%)** — huge flat slab directly under the empty central gimbal bay (`x=34..144, y=0..84 mm`).
  - `z = 9.0–48.0 mm` (lower risers + rear spine `146×16×40 mm`): **`201.25 cm³` (39.8%)**.
  - `z = 48.0–92.0 mm` (upper cradle risers): **`86.06 cm³` (17.0%)**.
- **`#003 kicker_ramp` (`332.74 cm³` solid):**
  - `z = 0.0–4.0 mm` (base): `46.06 cm³` (13.8%).
  - `z = 4.0–26.0 mm` (solid interior wedge core): **`196.20 cm³` (59.0%)**.
  - `z = 26.0–44.0 mm` (upper wedge heel): `90.48 cm³` (27.2%).
- **`#003 manual_box` (`377.90 cm³` solid):**
  - `z = 0.0–4.0 mm` (base): `42.02 cm³` (11.1%).
  - `z = 4.0–29.8 mm` (monolithic rectangular block): **`295.50 cm³` (78.2%)**.
  - `z = 29.8–34.0 mm` (coping deck): `40.66 cm³` (10.8%).

---

## 3. Devil's-Advocate Finding: Why CAD Rib Grids *Backfire* Against 15% Gyroid

The intuition *"hollow the block and add ribs for 50% savings"* **fails** when you compare against `3w + 15% gyroid` instead of `100% solid`:
- A dense `<=20 mm` support-free rib grid (`16 mm` bay + `2.8 mm` rib = `18.8 mm` pitch) has a solid area fraction of `1 - (16/18.8)² = 27.6%` — **nearly 2× heavier than `15%` gyroid!**
- Raising the top skin to `2.4 mm` for fingerboard impact stiffness (`115.5 cm² × 0.24 cm × 1.24 = 34.4 g`) is **heavier** than `5t/4b` skins (`25.8 g`).
- Replacing `15%` gyroid with a `2.4 mm` outer shell doubles perimeter mass compared to `3 walls @ 0.42 mm` (`1.26 mm`).

**Honest Verdict on the ~50% Target:**
- **Relative to `doc spec` (`4w–5w + 20%`):** **YES, ~47–57% is achievable** on `#003` (down to ~64–73 g/part) and **~35–42%** on `#001` (down to ~143–160 g) without hurting stiffness or bed adhesion.
- **Relative to `3w + 15% gyroid`:** **50% is NOT realistic without sacrificing stiffness or going to `2 walls`.** Realistic stiffness-safe savings are **~25–36%** on `#003` and **~20–30%** on `#001` (true through-cutouts + lower infill, *not* ribbed shells).

---

## 4. Concrete Parametric OpenSCAD Lightening Cuts (Zero-Support, `>=2.0 mm` Walls)

### A. `#001 DX8 Stand` (`001_dx8_transmitter_stand.scad`)
1. **U-Base Through-Cutout (biggest win — removes dead slab under gimbal bay):**
   - Cut `translate([38, 0, -1]) cube([102, 74, 12])` (keep `2.8 mm`–`4.0 mm` rim around rear charge-port notch or relocate notch into rear bar).
   - Removes `~75 cm²` of `9 mm` slab. Region mass drops from **`~27.5 g` → `~5.1 g`** (net save **`~22.4 g`**, 82% of region). Retains `~170 cm²` flat bed contact under risers, corners & silicone feet.
2. **Rear Spine Through-Windows (`cube([146, 16, 40])`):**
   - Cut 2× arched/chamfered windows (`50×22 mm` each, leaving `>=6 mm` top/bottom/center struts, `<=42°` roof taper so bridge span = `0 mm`, `2.8 mm` min wall).
   - Net save **`~4.0 g`** (removes `11.2 g` slab/infill, adds `~7.2 g` window rim). Keep center vertical pillar for DX8 lanyard hook load.
3. **Side Riser Weight-Relief Windows (`sx = [12, 148]`):**
   - Cut 1× triangular/truss window per riser (`~32×24 mm`, `<=42°` self-supporting roof, `>=4 mm` outer flange around `accent_rail` slot).
   - Net save **`~2.1 g`**.
4. **Slicer Tuning (replaces wasteful extra infill):**
   - Switch from `4w + 20%` (`246.5 g`) to **`3w + 8% gyroid`** (`169.4 g`). Combined with the ~28.5 g CAD cuts → **`~141 g` total (`-43%` vs doc spec, `-31%` vs `3w+15%`)** while keeping `>=1.26 mm` shell + `2.8 mm` structural feature width and full stiffness. *(Note: `141 g` also magically lands right on the original `~145 g` catalog target!)*

### B. `#003 Tech Deck Obstacles` (`003_techdeck_obstacle_pack.scad`)
1. **Do NOT replace infill with dense CAD ribs.** Keep closed flat-bottom geometry (`102.8–112.9 cm²` bed contact!) so edges never warp during rapid fingerboard printing and silicon pad pockets remain solid.
2. **Slicer-First Win (biggest leverage):**
   - Drop from `5w + 20% gyroid` (`131.1 g` ramp / `147.9 g` box) to **`3w + 5–8% gyroid` (or `5%` Adaptive Cubic)** + **`1.0 mm` (5–6 layers) top skin** for pop stiffness:
     - `kicker_ramp`: `131.1 g` → **`66.9–77.8 g`** (`-41% to -49%` vs doc spec; `-25% to -35%` vs `3w+15%`).
     - `manual_box`: `147.9 g` → **`72.8–85.3 g`** (`-42% to -51%` vs doc spec; `-26% to -36%` vs `3w+15%`).
3. **Optional Underside Weight-Relief Cutout (only if removing bottom skin is acceptable):**
   - Parametric pocket: `wall_t = 2.4 mm`, `rim_w = 10 mm` (keeps `Ø12.2 mm` silicone pad bosses & `11×16 mm` dovetail sockets fully solid!), max bridge span `<=20 mm` via 2 longitudinal ribs (`t_rib = 2.0 mm`) on `manual_box` (`70 - 2×10 - 2×2 = 46 mm` clear → 3 bays of `~15.3 mm`, **support-free bridge**). Note: leaves `~60 cm²` open floor, so **only** saves net filament when paired with **`<=5%` infill** and thin `1.2 mm` walls (`3w`), saving **~8–14 g** over `3w+8%` gyroid at the cost of reduced tabletop grip/acoustic "concrete thud" feel.
   - **Recommendation:** For Tech Deck obstacles, **keep closed bottom + `3w + 5–8%` adaptive cubic/gyroid** (`~140–163 g` combined ramp+box, `-42% to -50%` vs doc spec), because solid bottom gives better desk sound, adhesion, and zero stringing.

---

## 5. Action Items for Producer (`worker_ralph`)
1. **Fix `metrics.json` estimator** to use real layer-sliced wall + top/bottom + infill grams instead of flat `0.55 × 1.24 g/cm³`.
2. **Update `designs/001_dx8_transmitter_stand.md`** with realistic grams (`248.5 g` @ `4w+20%`, or `~141 g` after cuts + `3w+8%`).
3. **Update `designs/003_techdeck_obstacle_pack.md`** (`~120 g` is off by `2.45×` at `5w+20%`; update to `~154–177 g` @ `3w+5–8%`, or `293.4 g` @ `5w+20%`).
4. **Apply U-base through-cutout + spine/riser windows** in `001_dx8_transmitter_stand.scad` (`v1.2`) and standardize `wall_t` / `<=42°` window roofs.
5. **Do NOT add dense CAD rib grids to `#003`** — switch slicer profile from `5w+20%` to `3w+8% gyroid` (or `5%` adaptive cubic) + keep flat bottom for bed adhesion and concrete-like acoustic feel.
