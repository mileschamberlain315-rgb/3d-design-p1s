# MakerWorld / Printables Collector Listing Kit (`#001`–`#007`)

> **HONEST DRAFT STATUS:** Every design below is currently **`UNTESTED`** physically (`idea-to-print/07_track/TRACKER.md` has zero completed physical print logs). **Do NOT publish any listing as print-verified or `SHIP` until real P1S test prints, caliper measurements, and photos are logged.**

## Shared Printer & Filament Profile (Bambu Lab P1S)
- **Printer:** Bambu Lab P1S (`256×256×256 mm` enclosed CoreXY)
- **Nozzle:** Stock `0.4 mm` stainless steel
- **Filaments On Hand:** `PLA Orange` (primary accent/mechanism), `PLA White` (primary shell/clean contrast), `White Support PLA` (AMS support-interface layer only)
- **Layer Height:** `0.20 mm` standard (`0.16 mm` for fine snap/gear/tooth faces)
- **Bed Plate:** Textured PEI, `55 °C` (`220 °C` nozzle for PLA)
- **Universal First Print:** Print each design's `varA/B/C` clearance coupon **before** committing to full plates.

## Portfolio Table (`#001`–`#007`)

| ID | Working Listing Title | Plates | Est. Mass (g) | Recommended Walls / Infill | Key Hardware / Notes | Critic Score | Status |
| :--- | :--- | ---: | ---: | :--- | :--- | ---: | :--- |
| **`001`** | Spektrum DX8 Cradle Stand (`v1.3.1`) | 3 | `~142.7 g` (`~157.5 g` w/ rails) | `3 walls / 8–10%` gyroid | 0 supports, PLA White + Orange rails | `82.0/100` | **`UNTESTED`** |
| **`002`** | 1/10 RC Crawler Scale Garage Kit (`v1.2`) | 5 | `~168.0 g` | `3 walls / 15%` gyroid | Includes tow shackles & jerry-can rack | `82.5/100` | **`UNTESTED`** |
| **`003`** | Tech Deck Modular Obstacle Pack (`v1.2`) | 4 | `~223.8 g` | `5 walls / 10%` gyroid | Collector heft, angled locking dovetail keys | `83.0/100` | **`UNTESTED`** |
| **`004`** | Parametric Sculpted Sandworm Ring | 1 | `~4.0 g` (fit test) | `0.12–0.16 mm`, 100% / fit test | `ring_studio/` ASTM US size generator | `72.5/100` | **`UNTESTED`** |
| **`005`** | Static RC Heli Maintenance Cradle | 3 | `~280.9 g` | `4 walls / 15%` gyroid | Flat bench contact, PLA White + Orange | `76.0/100` | **`UNTESTED`** |
| **`006`** | **Walking Mechanical T-Rex (`v4.3`, DX8)** | 12 | `~608.9 g` (`953.9 g` w/ RC) | `3–4 walls / 15%` gyroid | Spektrum DX8 + Lemon Rx + DS3218MG/MG996R/MG90S + 5A UBEC + 2S LiPo | `92.5/100` | **`UNTESTED`** |
| **`007`** | **1/10 RC Articulated Engine Hoist (`v1.2`)** | 3 | `~122.2 g` (`141.2 g` w/ coupon) | `4 walls / 20%` gyroid | `0.0000 mm³` collision, holds `150 g` RC V8 motor | `88.5/100` | **`UNTESTED`** |

## Ready-to-Use Draft Listing Copy (Flagship `#006` & `#007`)

### `#006` — Walking Mechanical T-Rex (`v4.3`, DX8 Animatronic)
- **Hook:** A 12-plate, Bambu Lab P1S-friendly (`<= 194 mm`) articulated walking T-Rex built for adults `18–45+` who love scale mechanical creatures and RC desk rigs.
- **What's Included:** 12 watertight STL plates + `trex_v4_00_coupon_varABC.stl` (`~10.4 g`) + Spektrum DX8 mix/expo guide.
- **Honest Print Note:** Currently CAD/physics/DFM audited (`20/20` stable bipedal gait phases, `min +4.32 mm` stability margin), **awaiting first physical P1S test print**.

### `#007` — 1/10 RC Scale Articulated Engine Hoist (`v1.2`)
- **Hook:** Clean garage diorama centerpiece that actually lifts a `150 g` scale RC V8 motor with `+31.6 to +52.0 mm` tip-stability margin across all boom angles.
- **What's Included:** 3 watertight plates (`100%` DFM pass, `0.0000 mm³` pairwise joint collision across 120 pairs × 5 angles) + clearance coupon with male pin plug.
- **Honest Print Note:** Print `007_hoist_coupon_varABC.stl` first to dial in your P1S pin-fit tolerance before printing the frame and boom.

## Pre-Publish Gate Checklist
1. [ ] Physical test print completed on Bambu Lab P1S (`0.4 mm` nozzle)
2. [ ] Caliper check logged in `idea-to-print/07_track/TRACKER.md`
3. [ ] Real photos taken of assembled part in `PLA Orange` + `PLA White`
4. [ ] Bambu Studio `.3mf` plate time & filament weight exported and pasted into listing table
5. [ ] Remove `UNTESTED` badge only after Critic promotes design to `SHIP`
