- **Topic / Question:** Exact Python `trimesh` + `shapely` layer-by-layer slicing verification (`sec.discrete` + Shapely polygon loop reconstruction, zero `rtree`) of **`#001 DX8 Transmitter Stand v1.3`** (`outputs/001_dx8_stand/001_dx8_stand_body.stl`) — verifying solid volume, connected components (`== 1`), flat bed contact, real overhang angle breakdown (`<=45°` on rear spine arches & gusseted lanyard hook), exact PLA mass at `3w+8%`, `3w+15%`, and `4w+15%` gyroid vs `v1.1`/`v1.2`, and minimum structural web thickness (`>=2.0 mm`) around open accent-rail slots & side windows.
- **Verdict:** UPDATED
- **Novelty Score (0–5):** 4
- **Decision Impact:** **Core `v1.3` topology, arch-window overhang, web-thickness, and filament-savings goals PASS** (`423.32 cm³`, `components = 1`, `0` sealed voids, `181.15 cm²` flat bed, `28.3°` side windows, `31.1°` rear spine arches, `5.60 mm` slot-to-window web, **`142.7 g` @ `3w+8%`** / **`171.8 g` @ `3w+15%`** / **`190.0 g` @ `4w+15%`**). **HOWEVER, hold final print until a fast `v1.3.1` CAD touch-up** fixes **3 real verified catches**: (1) **CRITICAL assembly mismatch** — `001_dx8_accent_rails.stl` (`6.0 × 33.4 × 5.2 mm`) physically **cannot fit** into `v1.3`'s open `6.4 × 34.0 × 4.4 mm` side slots (or `coupon_varABC`'s `6.4 × 4.4 mm` slot) in *any* orientation (`-0.80 mm` Z clash / `-1.60 mm` rotated); (2) **Gusseted lanyard hook underside is `50.71°`**, not `<=45°` (`5.77 cm²`), and the `Z=18` lanyard slot intersects the sloped floor at `Y=122.22 mm`, creating a `1.82 → 0.00 mm` knife-edge feather; (3) Open accent-rail slot ceilings at `Z=24.4 mm` (`4.35 cm²`) create a `34.0 mm` outer-edge `90°` bridge (`>25 mm` clean-bridge limit) that should get a `45°` top bevel. Also replace `metrics.json`'s flat `0.30 × 1.24` (`157.5 g`) estimate with real sliced grams.

---

## 1. Exact Mesh, Component, Bed Contact & Overhang Verification (`v1.3`)

Measured directly from `outputs/001_dx8_stand/001_dx8_stand_body.stl` (`[VERIFIED SOURCE]`, `trimesh 5.2.6` + `shapely 2.2.0`, `sec.discrete` + even-odd `symmetric_difference` polygon reconstruction, zero `rtree`):

| Metric / Gate | Target | `v1.1` (git `b5165d2`) | `v1.2` (prior audit) | **`v1.3` (Current STL)** | Status |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Watertight / Winding Consistent | `True / True` | `True / True` | `True / True` | **`True / True`** (`0` degen tris) | **PASS** |
| Triangles / Vertices | — | `728` | `940` | **`940` / `462`** (min face `0.140 mm²`) | **PASS** |
| Bounding Box (`mm`) | `<= 240³` | `178 × 148 × 92` | `178 × 148 × 92` | **`178.0 × 148.0 × 92.0`** | **PASS** |
| **Exact Solid Volume (`cm³`)** | — | `505.38` | `400.48` | **`423.32`** (`423.3192 cm³`, `0.0000%` slice err) | **PASS** |
| Surface Area (`cm²`) | — | `971.82` | `856.03` | **`861.40`** (`861.3975 cm²`) | **PASS** |
| **Connected Components** | **`== 1`** | `3` *(2 sealed slots)* | `3` *(2× `-0.957 cm³` sealed)* | **`1`** (`0` sealed accent-rail voids!) | **PASS** |
| X-Symmetry (`CoM X`, L vs R slice) | `89.000 mm` | asymmetric | asymmetric (`0.4 mm` shift) | **`89.0000 mm`** (`sym_diff = 0.00007 mm²`) | **PASS** |
| Center of Mass (`mm`) | — | `[89.0, 77.9, 24.5]` | `[89.0, 82.5, 26.4]` | **`[89.000, 83.240, 26.122]`** | **PASS** |
| **Flat Bed Contact (`Z = 0.00 mm`)** | `>= 150 cm²` | `247.70 cm²` | `181.15 cm²` | **`181.15 cm²`** (`18,115.26 mm²`) | **PASS** |
| Base Elephant-Foot Chamfer (`DO-05`) | `>= 0.20 mm` | `0.00 mm` | `0.00 mm` | **`0.00 mm`** (`Z=0.05..1.00` all `181.15 cm²`) | **OPEN (`DO-05`)** |
| **Total `>45°` Overhangs (excl. bed)** | `<=45°` / 0 supp | `13.99 cm²` (`1.44%`) | `31.58 cm²` (`3.69%`) | **`17.62 cm²` (`2.045%`)** *(`-44.2%` vs `v1.2`)* | **PARTIAL FAIL** *(see below)* |

### Real Downward-Facing Surface Breakdown (`001_dx8_stand_body.stl` `v1.3`, excl. `Z=0` bed)

| Overhang Angle (from vertical) | Area (`cm²`) | `%` of Surface | Face Count | Exact STL Bounds (`X / Y / Z mm`) | CAD Feature | Gate Verdict |
| :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| **`28.3°`** | `15.205` | `1.77%` | `8` | `X=[12.0,166.0]`, `Y=[60.0,84.0]`, `Z=[41.4,60.0]` | Side riser windows (`arch_window_x(24,30,24)`) | **PASS** (`<=45°`, even `<=30°`) |
| **`31.1°`** | `13.610` | `1.58%` | `8` | `X=[43.0,135.0]`, `Y=[86.0,102.0]`, `Z=[23.8,42.0]` | **Rear spine arches (`arch_window_y(26,28,22)`)** | **PASS** (fixed from `v1.2`'s `59.7°`!) |
| **`50.7°`** | **`5.771`** | **`0.67%`** | `8` | `X=[75.2,102.8]`, `Y=[111.2,132.0]`, `Z=[9.0,26.0]` | **Gusseted lanyard hook underside** (`lines 57–60`) | **FAIL `<=45°` (+5.7°)** — `hull()` connects rear edges `(Y=110,Z=8) → (Y=132,Z=26)` (`atan2(22,18)=50.71°`), NOT `45°`! *(Printable w/ P1S 100% fan, but exceeds `45°` rule.)* |
| **`90.0°` @ `Z=2.0`** | `4.776` | `0.55%` | `88` | `X=[11.8,166.2]`, `Y=[11.8,136.2]`, `Z=2.0` | 4× `Ø12.4 mm` silicone foot pocket roofs | **PASS (benign)** — `12.4 mm` span (`<=25 mm` Rule `090`) |
| **`90.0°` @ `Z=24.4`** | **`4.352`** | **`0.51%`** | `6` | `X=[12.0,18.4]` & `[159.6,166.0]`, `Y=[36.0,70.0]` | **Open accent-rail slot ceilings** (`lines 85–86`) | **CAUTION (`>25 mm` bridge)** — `6.4 mm` deep × **`34.0 mm` span** open-side ceiling; outer perimeter bridges `34 mm` along `X=12/166` (droop risks pinching rail fit). Add `45°` upper chamfer! |
| **`90.0°` @ `Z=42.0`** | `1.280` | `0.15%` | `4` | `X=[54.0,124.0]`, `Y=[86.0,102.0]`, `Z=42.0` | Rear spine arch `4.0 mm` peak bridge cap | **PASS (benign)** — trivial `4.0 mm` bridge |
| **`90.0°` @ `Z=60.0`** | `1.440` | `0.17%` | `4` | `X=[12.0,166.0]`, `Y=[70.0,74.0]`, `Z=60.0` | Side riser arch `4.0 mm` peak bridge cap | **PASS (benign)** — trivial `4.0 mm` bridge |

- **Summary of Thresholds:** `>30°`: `31.23 cm²` (`3.63%`) · `>35°` / `>40°` / `>45°` / `>50°`: **`17.62 cm²` (`2.045%`)** · `>60°` / `>89°`: `11.85 cm²` (`1.38%`).
- **Key Takeaway:** Rear spine arches (`31.1°`) and side windows (`28.3°`) are **100% verified `<=45°` support-free**. Only the lanyard hook underside (`50.71°`) and the open accent-rail slot ceilings (`90°`, `34 mm` span) remain above `45°` outside benign short bridges.

---

## 2. Exact Layer-Sliced PLA Mass (`v1.3` vs `v1.1` & `v1.2`)

Sliced across all **`460` layers** (`Z = 0.10 → 91.90 mm`, `0.20 mm` layer height, `0.42 mm` wall line width, `5` top / `4` bottom solid layers, `PLA = 1.24 g/cm³`). Reconstructed slice solid volume = **`423.3192 cm³` vs `423.3192 cm³` exact mesh volume (`+0.0000%` error)**. Cross-checked our exact kernel against `git b5165d2` `v1.1` (`241.77 g` @ `4w+20%`, `199.00 g` @ `3w+15%`, `163.78 g` @ `3w+8%` — matching prior audit's exact kernel to `0.05%`).

| Revision & Slicer Profile (`0.20 mm`, `5t/4b`, `0.42 mm` lw) | Solid Vol (`cm³`) | Wall (`g`) | Top/Bot (`g`) | Infill (`g`) | **Body Mass (`g`)** | Solid % | Delta vs `v1.1` (`246.5 g`) | Delta vs `v1.2` (same profile) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `v1.1` (`4w + 20%`, doc baseline ref) | `505.38` | `95.3` | `56.1` | `95.0` | **`246.5 g`** | `39.3%` | baseline | — |
| `v1.1` (`4w + 20%`, exact `5t/4b` kernel) | `505.38` | `95.5` | `50.1` | `96.2` | `241.8 g` | `38.6%` | `-1.9%` | — |
| `v1.2` (`3w + 8% gyroid`) | `400.48` | `68.2` | `39.2` | `31.1` | **`138.5 g`** | `27.9%` | `-43.8%` (`-108.0 g`) | baseline (`v1.2`) |
| `v1.2` (`3w + 15% gyroid`) | `400.48` | `68.2` | `39.2` | `58.4` | **`165.7 g`** | `33.4%` | `-32.8%` (`-80.8 g`) | baseline (`v1.2`) |
| `v1.2` (`4w + 15% gyroid`) | `400.48` | `89.7` | `37.6` | `55.4` | **`182.7 g`** | `36.8%` | `-25.9%` (`-63.8 g`) | baseline (`v1.2`) |
| **`v1.3` (`3w + 8% gyroid`)** | **`423.32`** | **`71.5`** | **`38.0`** | **`33.2`** | **`142.7 g`** | **`27.2%`** | **`-42.1%` (`-103.8 g`)** | **`+4.2 g` (`+3.0%`)** |
| **`v1.3` (`3w + 15% gyroid`)** | **`423.32`** | **`71.5`** | **`38.0`** | **`62.3`** | **`171.8 g`** | **`32.7%`** | **`-30.3%` (`-74.7 g`)** | **`+6.1 g` (`+3.7%`)** |
| **`v1.3` (`4w + 15% gyroid`)** | **`423.32`** | **`94.4`** | **`36.5`** | **`59.1`** | **`190.0 g`** | **`36.2%`** | **`-22.9%` (`-56.5 g`)** | **`+7.3 g` (`+4.0%`)** |
| `v1.3` (`4w + 20% gyroid`, CAD-only delta) | `423.32` | `94.4` | `36.5` | `78.8` | `209.7 g` | `40.0%` | `-14.9%` (`-36.8 g`) | `+8.6 g` (`+4.3%`) |
| `v1.3` (`5w + 15% gyroid`, strict `DO-02` `2.1 mm`) | `423.32` | `116.9` | `35.1` | `55.9` | `207.9 g` | `39.6%` | `-15.7%` (`-38.6 g`) | `+8.7 g` (`+4.4%`) |

- *(Sensitivity check at `0.40 mm` wall line width: `3w+8%` = `139.8 g`, `3w+15%` = `169.1 g`, `4w+15%` = `186.6 g`.)*
- **Why `v1.3` is `+4.2 to +7.3 g` heavier than `v1.2`:** Adding `+22.84 cm³` of solid material to fix `v1.2`'s broken geometry (narrowing rear spine arches `44→26 mm` for `31.1°`, lifting side windows `Z=26→30 mm` for `5.60 mm` web, and adding the full lanyard-hook gusset) costs only `+4.2 g` at `3w+8%` (`142.7 g` body + `1.7 g` accent rails = **`144.4 g`** total — still **`-42.1%`** below `v1.1`'s `246.5 g` and squarely on the `~141–145 g` target!).
- **`metrics.json` Drift Check:** `outputs/001_dx8_stand/metrics.json` currently logs `est_grams = 157.5 g` (`423.32 × 0.30 × 1.24` flat multiplier), which is **`+14.8 g` (`+10.4%`) above `3w+8%` (`142.7 g`)**, **`-14.3 g` (`-8.3%`) below `3w+15%` (`171.8 g`)**, and **`-32.5 g` (`-17.1%`) below `4w+15%` (`190.0 g`)**.

---

## 3. Structural Web Thickness Audit (`>=2.0 mm` Gate) & Critical Fit Catch

### A. Verified Structural Webs Around Open Accent-Rail Slots, Side Windows & Cutouts (`[VERIFIED SOURCE]`)

| Region / Structural Web | Exact Measured Span (`mm`) | Minimum Web (`mm`) | `>=2.0 mm` Gate | Notes |
| :--- | :--- | :---: | :---: | :--- |
| **Vertical web: open accent-rail slot ceiling (`Z=24.4`) → side window floor (`Z=30.0`)** | `Y=[60.0, 70.0]` (`X=[12.0, 18.4]` & `[159.6, 166.0]`) | **`5.60 mm`** | **PASS (`2.8×`)** | Fixed from `v1.2`'s failing `1.60 mm`! |
| **Inner riser wall behind open accent-rail slot** | `X=[18.4, 30.0]` (L) & `[148.0, 159.6]` (R) at `Z=22.2` | **`11.60 mm`** | **PASS** | Exact left/right symmetry (`0.000 mm` drift) |
| **Front riser web ahead of open accent-rail slot** | `Y=[23.06, 36.0]` at `Z=22.2` (`Y=[24.12, 36.0]` at `Z=24.4`) | **`11.88 mm`** | **PASS** | `12.94 mm` at slot midline `Z=22.2` |
| **Rear riser web behind open accent-rail slot** | `Y=[70.0, 117.33]` at `Z=22.2` | **`47.33 mm`** | **PASS** | Bottom web under slot = **`20.00 mm`** (`Z=0..20`) |
| **Side riser window (`Y=[60,84], Z=[30,60]`) front / rear / top / bottom webs** | Front `>=27.89`, Rear `>=27.58`, Top `32.00`, Bot `30.00` (or `5.60` over slot) | **`5.60 mm`** (`27.58` horiz) | **PASS** | Ample structural margin everywhere |
| **Rear spine arch windows (`X=[43,69]` & `[109,135]`, `Z=[14,42]`)** | Top header `6.00`, bottom sill `14.00`, outer pillars `31.00`, center pillar `40.00` | **`6.00 mm`** | **PASS** | Strong `40 mm` central lanyard pillar |
| **U-base flanges & silicone foot pocket rims** | Flanges `38.0 mm` W, rear deck `72.0 mm` D, foot rim `>=11.80 mm` | **`11.80 mm`** | **PASS** | `13.80 mm` inner rim to U-base cutout |
| **Lanyard hook arms & rear bridge** | Arms `6.91 mm` @ `Y=118` (`>=5.0 mm` at `Y=122..132`), rear bridge `4.00 mm` | **`4.00 mm`** | **PASS** | Solid loop walls |
| **Lanyard hook pass-through slot floor (`X=83..95`, `Y=110..122.2`)** | `Z=[9.64→18.0]` at `Y=112` → `Z=[16.18→18.0]` (`1.82 mm`) at `Y=120` → **`0.00 mm` at `Y=122.22`** | **`0.00 mm` (knife-edge!)** | **FAIL (`<2.0 mm` feather)** | `Z=18` slot bottom intersects `50.7°` gusset underside mid-span (`Y=119.8..122.2` is `<2.0 mm` thin wedge) |

### B. CRITICAL ASSEMBLY BLOCKER: `001_dx8_accent_rails.stl` Cannot Fit `v1.3` Open Side Slots (`[VERIFIED SOURCE]`)

Direct cross-section comparison of `001_dx8_accent_rails.stl` vs `001_dx8_stand_body.stl` (and `001_dx8_coupon_varABC.stl`):
- **`001_dx8_accent_rails.stl`** (`watertight = True`, `2` comps, `2.03 cm³`): each rail measures **`6.00 mm (X) × 33.40 mm (Y) × 5.20 mm (Z)`** — XZ cross-section **`30.48 mm²`** (`6.0 × 4.0 mm` rectangular base + `1.2 mm` tapered bumper crown narrowing to `4.8 mm` at `Z = 5.20 mm`).
- **`001_dx8_stand_body.stl` `v1.3` open side slots** (`lines 85–86`): left `X=[12.0, 18.4]` & right `X=[159.6, 166.0]`, `Y=[36.0, 70.0]`, `Z=[20.0, 24.4]` — XZ void **`6.40 mm (X) × 4.40 mm (Z)` (`28.16 mm²`)**. *(Same `6.40 × 4.40 mm` void verified in `001_dx8_coupon_varABC.stl`!)*
- **Physical Interference:** Because **`min(6.00, 5.20) = 5.20 mm > 4.40 mm`** (and rail XZ area `30.48 mm² > 28.16 mm²` void area), **the PLA Orange accent rail cannot enter the side slot in ANY orientation**:
  - Unrotated (`Z → Z`): **`-0.80 mm` interference** (`5.20 mm` rail vs `4.40 mm` slot).
  - Rotated `90°` around Y (`X → Z`, `Z → X`): **`-1.60 mm` interference** (`6.00 mm` rail vs `4.40 mm` slot).
- **Root Cause:** `accent_rail()` was designed with its `1.2 mm` proud bumper crown on `+Z` (as if dropping into a top pocket), whereas `v1.3` opened the `4.4 mm`-tall slot laterally along `±X`.

### C. Residual Minor CAD Hygiene (`001_dx8_transmitter_stand.scad`)
- Dead side-chamfer cylinders (`lines 88–90`, `sx = [-2, stand_w-8]`, `h=14`) still touch `X=12.0` tangentially on the left (`24` extra coplanar vertices, `0.00 cm³` cut) and float `4.0 mm` off the right riser (`X=[170,184]` vs `166`) in empty air.
- File header comment still reads `(v1.2)` and parametric globals `wall_t = 2.8`, `cradle_w = 162.0`, `tilt_deg = 18.0` remain unused in `stand_body()`.

---

## 4. Concrete Action Items for Producer (`v1.3.1` Quick Polish — No CAD Edited Here)

1. **Fix `accent_rail()` ↔ open slot fit (CRITICAL):** Either (a) re-profile `accent_rail()` so the insertable tang is `4.00 mm (Z) × 5.80 mm (X)` (`0.20 mm/side` clearance in `4.40 mm` slot) with a `1.4 mm` proud beveled bumper cap protruding **outward along `±X`** (flush-proud on outer riser wall), OR (b) widen body + coupon slot `Z` to `5.60 mm` (`Z=[20.0, 25.6]`, keeping `4.40 mm` solid web below `Z=30` side window — still `>2.0 mm`!).
2. **True `<=42°` lanyard hook gusset + remove `0.0 mm` feather edge:** Extend lower gusset cube rear edge from `Y=110` to `Y=118` (`translate([stand_w/2 - 14, 100, 8]) cube([28, 18, 26]);`) → `atan2(14, 18) = 37.9°` (`<=45°` PASS!), and cleanly cut the lanyard slot (`Z=14..42`, `Y=114..128`) or drop it straight through so no `<2.0 mm` knife-edge lip forms.
3. **Add `45°` top bevel to open accent-rail slot ceilings (`Z=24.4`):** Eliminates the `34.0 mm` unsupported `90°` bridge along the outer riser wall so rail fit tolerances stay crisp.
4. **Update `outputs/001_dx8_stand/metrics.json` & clean legacy lines:** Replace flat `0.30×` `157.5 g` with exact sliced grams (`142.7 g` @ `3w+8%` draft / `171.8 g` @ `3w+15%` standard / `190.0 g` @ `4w+15%` collector), add a `0.25 mm` base elephant-foot chamfer (`DO-05`), and remove dead side cylinders (`lines 88–90`).
