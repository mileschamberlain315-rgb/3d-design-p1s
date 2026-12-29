# #002 RC Crawler Garage Kit v1.2 — Tow Shackles & Dual Jerry-Can Rack (`discover`)

- **Topic / Question:** Expand `#002 RC Crawler Garage Kit` (v1.1 → v1.2) with 2 new 100% original, unbranded 1/10 RC crawler scale accessories in **PLA Orange** sized for Bambu Lab P1S (`0.4 mm` stainless nozzle, `>=2.0 mm` walls, zero stolen STLs/logos, real mm dims).
- **Verdict:** NEW
- **Novelty Score (0–5):** 3 — Adds two verified, watertight, support-free collector-grade accessories to `#002` that complement the existing jack stands and recovery boards without changing printer constraints or reopening cooldowns.
- **Decision Impact:** Both STLs pass `watertight=True`, `is_volume=True`, `is_winding_consistent=True`, `non_manifold_edges=0`, and sit far inside the P1S `240×240×240 mm` safe margin. Print in **PLA Orange** with **0.16 mm Optimal**, **3 walls**, **support-free** (top glass propped / door cracked `<35–40 °C`). **Next Critic step:** visually inspect shackle collar-to-ear seam and jerry-can handle underside bridges in a slicer preview, then run a single-can + single-rack test fit coupon (`0.20 / 0.25 / 0.30 mm` clearance) on real P1S filament before bundling v1.2 for catalog listing.

---

## Deliverables Generated

- **CAD Generator:** [002_crawler_v12_accessories.py](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/002_crawler_v12_accessories.py) (Python + `manifold3d` + `trimesh`, reproducible, unbranded)
- **Output STLs:** `/home/antigravity/3d-design-p1s/outputs/002_rc_crawler_garage/`
- **Metrics Sidecar:** [metrics_v12.json](file:///home/antigravity/3d-design-p1s/outputs/002_rc_crawler_garage/metrics_v12.json) *(preserves existing v1.1 `metrics.json` untouched)*

## Verified STL Metrics (`trimesh` Post-Export Reload)

| Part / File | Components | BBox (`mm`) | Watertight / Winding / Non-Manifold | Volume (`cm³`) | Honest PLA Mass (`1.24 g/cm³`) | Slicer Profile |
|---|---:|---|---|---:|---|---|
| [002_scale_tow_shackles_pair.stl](file:///home/antigravity/3d-design-p1s/outputs/002_rc_crawler_garage/002_scale_tow_shackles_pair.stl) | 4 (`2` shackles + `2` flat pins, all `min_z=0.000`) | `48.09 × 35.08 × 7.80` | `True` / `True` / `0` | `2.47` (`1.09`×2 + `0.15`×2) | `3.06 g` solid *(prints ~`2.5–3.1 g` near-solid @ 3w+25% gyroid)* | `0.16 mm Optimal`, `3 walls`, `25% gyroid`, **no supports** |
| [002_scale_jerry_can_rack.stl](file:///home/antigravity/3d-design-p1s/outputs/002_rc_crawler_garage/002_scale_jerry_can_rack.stl) | 3 (`2` cans + `1` dual rack, all `min_z=0.000`) | `88.00 × 53.85 × 47.00` | `True` / `True` / `0` | `62.86` (`23.74`×2 + `15.37`) | `77.95 g` solid *(`~42.9 g` est. @ `0.55×1.24` / 3w+15% gyroid)* | `0.16 mm Optimal`, `3 walls`, `15% gyroid`, **no supports** |

> `[VERIFIED SOURCE]` — All bbox, volume, watertight, winding, component, and non-manifold edge checks were computed directly by reloading the exported `.stl` binaries in Python `trimesh`.
> `[INFERENCE]` — Estimated real filament mass uses Bambu/Orca convention `1.24 g/cm³` for PLA; thin parts like tow shackles/pins are perimeter-dominated and approach solid mass (`~2.5–3.1 g`), while bulky jerry cans drop toward `~42.9 g` with `3 walls + 15% gyroid`.

## Engineering & Printability Specs

### 1. `002_scale_tow_shackles_pair.stl` (1/10 D-Ring Bow Shackles + Removable Pins)
- **Single shackle bbox:** `18.38 × 24.90 × 7.80 mm` (`1.09 cm³`), printed **flat on PEI bed (`Z=0`)** for continuous XY loop strength (no vertical Z-layer tension risk).
- **Bow cross-section:** `4.0 mm` wide × `5.0 mm` tall with `0.25 mm` elephant-foot bottom chamfer and rounded top crown.
- **Clevis ear bosses:** `3.4 mm` thick each (`>=2.0 mm`), `6.0 mm` inner tab gap (fits typical 1/10 crawler bumper clevis tabs), `7.8 mm` outer height.
- **Pin hole & hardware compatibility:** `2.90 mm` horizontal bore (`M2.5` nominal + `0.20 mm` radial clearance). Min wall around bore = `(7.8 - 2.90) / 2 = 2.45 mm` (`>=2.0 mm`).
- **Included removable flat-printed pins:** `19.15 × 7.16 × 2.45 mm` (`0.15 cm³` each), chamfered octagonal `2.45 mm` flat-to-flat shank with tapered lead-in tip and lanyard-eye thumb tab. Can be swapped directly for a real `M2.5 × 16 mm` stainless button-head bolt + nyloc nut.

### 2. `002_scale_jerry_can_rack.stl` (Dual 1/10 NATO-Style Cans + Wall/Bed Cradle)
- **Single fuel can bbox:** `35.00 × 18.80 × 47.00 mm` (`23.74 cm³`), scaled from real 20L NATO proportions (`345×165×470 mm`).
- **Original unbranded details:** chamfered embossed `X`-ribs inside framed rectangular panels on **both** broad faces (`1.15 mm` proud relief with `45°` edges), perimeter weld-seam lip (`0.5 mm`/side), angled pouring spout with ribbed cap + latch ear, and classic **3-bar top carry handle** built with 3 short vertical pillars + `45°` underside gussets (short `<=6 mm` clear bridge spans, zero supports).
- **Dual wall/bed rack cradle bbox:** `88.00 × 24.90 × 28.00 mm` (`15.37 cm³`).
  - **Sliding clearance:** `0.25 mm` per side exact around the measured can envelope (`bay_w = 35.50 mm` for `35.00 mm` can; `bay_d = 19.30 mm` for `18.80 mm` can).
  - **Wall & floor thickness:** `2.6 mm` outer/divider walls, `3.0 mm` floor and rear bulkhead plate (all `>=2.0 mm`).
  - **Mounting & retention:** 3× rear bulkhead `M3` clearance holes (`3.4 mm` dia), 2× floor drainage/`M3` bed-bolt holes (`3.4 mm` dia), front grab windows to showcase the embossed `X`-ribs, and dual side tie-down bungee/zip-tie strap loops.
  - **Bottom flatness:** explicit `0.25 mm` elephant-foot chamfer at `Z=0`.

## Recommended Slicer Settings (Bambu Studio / OrcaSlicer, P1S `0.4 mm`)
- **Filament:** PLA Orange (`220 °C` nozzle / `55 °C` textured PEI plate, top glass propped or door cracked).
- **Layer height:** `0.16 mm` Optimal (preserves crisp `X`-rib bevels and horizontal `2.90 mm` clevis bore).
- **Wall loops:** `3` (`~1.2 mm` shell; solidifies thin ribs/ears/pins automatically).
- **Infill:** `25% gyroid` for shackles/pins; `15% gyroid` for jerry cans + rack.
- **Supports:** **None** (both plates are fully support-free with flat `Z=0` contact).
- **Elephant foot compensation:** `0.10–0.15 mm` (works cleanly with built-in `0.25 mm` CAD bottom chamfers).
- **Brim:** None required for rack/cans; optional outer brim `3 mm` only if PEI plate is dusty for the small flat pins.

## Next Critic Step & Verification Gaps
- `[NEEDS HUMAN CHECK]` **Actual slicer preview:** confirm bridge quality on the jerry-can 3-bar handle slots and the `2.90 mm` horizontal shackle bores in Bambu Studio / OrcaSlicer.
- `[NEEDS HUMAN CHECK]` **Physical print tolerance check:** verify `0.25 mm`/side sliding clearance holds on real `PLA Orange` flow rate and that flat-printed pins slide smoothly without forcing the shackle ears.
- `[NEEDS HUMAN CHECK]` **Catalog update:** once physical test print passes, merge `metrics_v12.json` into the `#002` catalog summary and replace the `0.55×1.24` placeholder note with exact sliced grams from Bambu Studio.
