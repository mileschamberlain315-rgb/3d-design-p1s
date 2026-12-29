# Bambu Lab P1S Hardware & Process Specs (`rules/PRINTER_SPECS.md`)

> Single source of truth for **build volume, nozzle, enclosure, filaments on hand, AMS rules, and parametric ring-maker ranges**.

## Machine Profile
- **Printer:** **Bambu Lab P1S** (Enclosed CoreXY)
- **Build Volume (W × D × H):** **256 × 256 × 256 mm** *(Hard single-part ceiling — split larger parts with keyed pegs/dowels & hidden seams)*
- **Recommended Safe Design Envelope:** `240 × 240 × 240 mm` (leaves margin for brim, purge tower, and calibration lines)
- **Stock Nozzle:** **`0.4 mm` stainless steel** (all-metal hotend, max `300 °C` — abrasive CF/GF/glow filaments require hardened steel nozzle upgrade before printing!)
- **Optional Nozzle Sizes:** `0.2 mm` (fine ring/miniature detail), `0.6 mm` (strong fast structural), `0.8 mm` (draft/vase)
- **Max Heatbed Temp:** `100 °C` (Textured PEI default)
- **Motion:** Up to `500 mm/s` speed, `20,000 mm/s²` acceleration; direct-drive extruder; automatic bed leveling & input shaping
- **Chamber:** Fully enclosed with passive heating, auxiliary part-cooling fan, carbon filter & chamber fan
- **Physical Footprint:** `389 × 389 × 458 mm` (`12.95 kg` net); camera `1280×720 / 0.5 fps` (timelapse/monitoring)
- **Slicer:** **Bambu Studio** (export multi-color / multi-part plates as **`.3MF`**)

## Filaments On Hand (Active Inventory)
| Slot / Spool | Material | Role in Studio | Nozzle / Bed Target | Door / Top Glass |
| :--- | :--- | :--- | :--- | :--- |
| **AMS Slot 1** | **PLA Orange** | Hero accent, RC recovery gear, T-Rex neck rib skeleton / linkage visibility, fit-test contrast | `215–220 °C` / `55 °C` (PEI) | **OPEN top or crack door** (prevent heat creep!) |
| **AMS Slot 2** | **PLA White** | T-Rex skull/bone plates, diorama walls, clean paintable prototype shells, ring fit tests | `215–220 °C` / `55 °C` (PEI) | **OPEN top or crack door** (prevent heat creep!) |
| **AMS Slot 3** | **White Support PLA** | **Support-interface layer ONLY** (top/bottom Z-distance `0 mm`, 2–3 interface layers for clean overhangs on PLA). **NEVER structural!** | `210–220 °C` / `55 °C` (PEI) | **OPEN top or crack door** |
| **AMS Slot 4** | *(Open / Future)* | Reserve for Matte Black / Charcoal PLA or PETG (once dried) | — | — |

## Enclosure & Chamber Rules by Filament
| Material | Chamber State | Recommended Use | Avoid |
| :--- | :--- | :--- | :--- |
| **PLA / PLA+** | **Door cracked or top lid vented** (keep chamber `<35–40 °C` to prevent extruder heat creep & clogs) | Prototypes, T-Rex skeleton/skull, Tech Deck indoor obstacles, desk collectibles, ring fit tests | Hot car interiors (`>55 °C`), direct sun outdoor mounts, high-load structural brackets |
| **PETG** | Semi-closed (low aux fan, `70–80 °C` bed) | Moderate-heat car clips, functional brackets, servo mounts (high torque), ski/snowboard interior holders | High-heat dash mounts (`>75 °C`) without checking creep |
| **ABS / ASA** | **Fully CLOSED chamber** (preheat bed `90–100 °C` for 10–15 min; aux fan off; run carbon filter & vent fumes!) | UV/outdoor mounts, car interior & dash clips, ski/snowboard exterior mounts, vapor-smoothed housings | Unventilated rooms, thin unbrimmed tall prints (warping!) |
| **TPU (95A)** | **External spool ONLY (DO NOT feed through AMS!)**, lid vented, dry thoroughly | Scale tires, bumpers, shock boots, flexible cloth-interface collars, grip pads | High-speed retractions, AMS PTFE paths |

## AMS 4-Color `.3MF` Rules
1. Max **4 colors/materials per single AMS unit**; keep color changes in **large vertical/horizontal zones** to minimize purge waste ("poop").
2. **White Support PLA** is configured **only** under Support → *Support/raft interface* (NOT *Support/raft base* — keeps waste low and avoids brittle full-tower prints).
3. Export multi-material assemblies as **`.3MF`** (preserves color painting, per-object layer heights, modifiers, and orientation).
4. Flush volumes must be tuned when switching **Orange → White** (`~450–600 mm³` minimum) so white bone/skull surfaces don't turn peach.

## Parametric Ring-Maker Ranges (`3d_ring_creator` Template)
- **Standard ASTM US Sizes:** Women's **3–9** (`14.07–18.89 mm` ID), Men's **8–16** (`18.14–24.64 mm` ID)
- **FDM PLA Fit-Test Ring (P1S `0.4 mm` nozzle):** Layer height `0.12 mm` (0.08 mm optional for fine relief), min wall `≥1.6 mm` (target `≥2.0 mm`), minimum embossed feature width `≥0.8 mm` (2× nozzle), inner comfort chamfer `0.4–0.6 mm`.
- **Lost-Wax Metal Casting (Craftcloud / Shapeways / i.materialise):** Min shank thickness `≥1.5 mm` (`≥1.8 mm` recommended), min filigree/lattice strut `≥0.9–1.15 mm`, comfort-fit inner bore radius, watertight 2-manifold verified via `trimesh`/`manifold3d`.
