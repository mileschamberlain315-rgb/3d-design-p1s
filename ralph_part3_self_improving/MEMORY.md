# Memory: 3D P1S Studio Self-Improving Ralph

## Confirmed Facts
- **2026-12-29 (`trimesh_dfm`, `trex_v3_watertight_check`):** `trimesh.is_watertight == True` + `bbox <= 240 mm` is a false-green print check — all `17/17` printable STLs across `trex_v3_2_organic` (5) and `trex_v4_walker` (12) pass watertightness/bbox, yet real multi-shell + bed-contact + slice audits caught 4 print-breaking `v4.1` CAD bugs (`v4_02` floating MG90S horn `11.6 mm` gap; `v4_03` 3 floating neck cores `6.6–10.5 mm` gaps; `v4_05` shattered into 19 shells with Left rib cage floating `24.65 mm`; `v4_07` sealed blind thigh linkage bore inverted by `fix_normals()` + `0 mm²` bed contact), 3 un-unioned `v3.2` `concatenate` meshes, 8 plates with `<=40 mm²` bed contact (skulls resting on `0.5 mm²` tooth tips), and `0.00 mm` cone-apex teeth/claws (`r=0.35 mm` ring + sharp tip); every STL gate MUST assert exact component count, `z_min_offset <= 0.25 mm`, `flat_bed_area >= 50 mm²`, overhang `%`, and `>= 0.90 mm` blunted tip width for a stock `0.4 mm` nozzle.
- **2026-12-29 (`critic_200_rules`, `waste_reduction_001_003`):** `#001 DX8 Stand v1.2` hits its mass & bed targets (`400.48 cm³`, **`138.5 g`** @ `3w+8%` / **`165.7 g`** @ `3w+15%` vs `v1.1`'s `246.5 g`; **`181.15 cm²`** flat bed contact), **but fails `components == 1` and 0-support gates**: `split()` exposes `3` components (`2× -0.957 cm³` sealed unreachable accent-rail voids buried inside risers + `1.60 mm` `<2.0 mm` web under side window), `arch_window_y` is **`59.7°`** (`15.11 cm²`, NOT `<=42°`), and the `28 mm` rear lanyard hook cantilevers at `90°/76°` (`4.63 cm²`), capping `#001 v1.2` at **`66.5/100` `REVISE`**; meanwhile `#003` Tech Deck obstacles must NOT ship collector finals at `3w+5%` (`63.7/69.8 g`, `85%` air — hollow ping + desk slide; use `5w+10%` `93/105 g` or hidden ballast) and need `v1.2` fixes for the `4.0 mm` wheel-stopping kicker nose, `90°` cantilevered reveals, and non-locking `0°` "dovetail" keys.

## Rejected / Dead Ends

## Watchlist

## Owner Preferences
