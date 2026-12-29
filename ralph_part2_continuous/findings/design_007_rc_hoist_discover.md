# #007 1/10 RC Scale Articulated Engine Hoist v1.1 Upgrade (`discover`)

- **Topic / Question:** Upgrade Design `#007` 1/10 RC Scale Articulated Engine Hoist / Workshop Crane (`worker_ralph/cad/007_rc_engine_hoist.py`) from `v1.0` → **`v1.1`**, resolving all Critic Round 1 fixes: tighten `007_hoist_boom_and_ram.stl` X-packing to `<=215 mm`, add 4× scale swivel caster wheel fork yokes (`M3` axle + top swivel pin), generate an assembled 3D showcase STL + 4-angle shaded PNG render, and verify all 3 printable STLs pass strict Bambu Lab P1S DFM gates.
- **Verdict:** NEW
- **Novelty Score (0–5):** 4 — Resolves all 3 Critic Round 1 fixes AND uncovered + corrected latent `v1.0` 3D kinematic joint-axis mismatches (Y-axis boom pitch yoke, Y-axis folding outrigger clevises, coaxial hydraulic ram clevises, symmetric twin 45° mast gussets, and offset-trail swivel caster sockets) confirmed via a full 16-component assembled 3D showcase STL and studio 4-angle PNG inspection.
- **Decision Impact:** Ready for Critic Round 2 re-score (`>=90/100` pre-print cap) and immediate physical test print of [007_hoist_coupon_varABC.stl](file:///home/antigravity/3d-design-p1s/outputs/007_rc_engine_hoist/007_hoist_coupon_varABC.stl) (`~18.7 g` PLA White) to lock `varA`/`varB`/`varC` telescopic jib clearance before printing Plates 01–02 (`~99.2 g` PLA Orange + White total). **Print status remains `UNTESTED`** until physical coupon measurement is logged in `TRACKER.md`.

---

## Deliverables Updated / Created

- **CAD Generator (`v1.1`):** [007_rc_engine_hoist.py](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/007_rc_engine_hoist.py) (`manifold3d` + `trimesh` + `PIL`)
- **Printable P1S Plates (`3/3` watertight, `<=195.25 mm`, support-free):**
  1. [007_hoist_coupon_varABC.stl](file:///home/antigravity/3d-design-p1s/outputs/007_rc_engine_hoist/007_hoist_coupon_varABC.stl) (`PLA White`, 2 components)
  2. [007_hoist_frame_and_legs.stl](file:///home/antigravity/3d-design-p1s/outputs/007_rc_engine_hoist/007_hoist_frame_and_legs.stl) (`PLA Orange`, 7 components: mast + 2 folding outrigger legs + 4 swivel caster yokes)
  3. [007_hoist_boom_and_ram.stl](file:///home/antigravity/3d-design-p1s/outputs/007_rc_engine_hoist/007_hoist_boom_and_ram.stl) (`PLA Orange + White`, 9 components: outer boom + inner jib + hydraulic ram cyl + piston + J-hook + 4 rolling wheels)
- **Assembled 3D Showcase STL:** [007_hoist_assembled_preview.stl](file:///home/antigravity/3d-design-p1s/outputs/007_rc_engine_hoist/007_hoist_assembled_preview.stl) (`16/16` watertight components, `172.99 × 127.14 × 222.38 mm`, floor `min_z = 0.076 mm`)
- **4-Angle Shaded Studio Render:** [007_hoist_multi_angle_sheet.png](file:///home/antigravity/3d-design-p1s/outputs/007_rc_engine_hoist/007_hoist_multi_angle_sheet.png) (`1280 × 880 px`, gap-free painter-sorted shaded polygons in PLA Orange + PLA White, visually inspected)
- **Updated Metrics Sidecar:** [metrics.json](file:///home/antigravity/3d-design-p1s/outputs/007_rc_engine_hoist/metrics.json)

---

## Verified Post-Export STL Audit (`trimesh` Reload Assertions)

| File | Material | Components | BBox (`mm`) | `<=215 mm` | Watertight / Vol / Wind | Bed Flat (`mm²`) | Overhang `>45°` | Est. Mass |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `007_hoist_coupon_varABC.stl` | PLA White | **2 / 2** | `78.0 × 51.0 × 18.0` | PASS | `True / True / True` | `2,541.3` | `0.00%` (`0.0 mm²`) | `~18.7 g` |
| `007_hoist_frame_and_legs.stl` | PLA Orange | **7 / 7** | `195.25 × 180.8 × 26.0` | PASS | `True / True / True` | `9,662.4` | `0.79%` (`387.9 mm²`) | `~73.7 g` |
| `007_hoist_boom_and_ram.stl` | PLA Orange + White | **9 / 9** | `178.0 × 69.26 × 26.0` | PASS (`-61.0 mm` vs v1.0!) | `True / True / True` | `4,780.6` | `5.82%` (`1,770.2 mm²`) | `~25.5 g` |
| `007_hoist_assembled_preview.stl` | Preview Only | **16 / 16** | `172.99 × 127.14 × 222.38` | N/A (showcase) | `True / True / True` | N/A | N/A | N/A |

> `[VERIFIED SOURCE]` Every metric above was verified directly by reloading the exported `.stl` binaries in Python `trimesh` with strict assertions (`is_watertight`, `is_volume`, `is_winding_consistent`, `min_z == 0.0`, exact component counts, `bbox <= 215 mm`, `bed_flat_mm2 >= 500 mm²`, `overhang_gt45_pct <= 10%`).

---

## Key Engineering Upgrades (`v1.0` → `v1.1`)

1. **Compact P1S Brim-Safe Packing (`239.0 mm` → `178.0 mm` on Plate 02):**
   - Replaced naive 2-column grid packing with explicit compact row packing (`pack_rows` / `pack_plate_01` / `pack_plate_02`, `>=8.0 mm` inter-part gap).
   - `007_hoist_boom_and_ram.stl` dropped from `239.0 × 121.45 mm` down to **`178.0 × 69.26 mm`** (`37 mm` inside the `<=215 mm` target and `78 mm` inside the P1S `256 mm` bed).
   - `007_hoist_frame_and_legs.stl` (now carrying 7 parts including all 4 caster yokes) stays tightly packed at **`195.25 × 180.8 × 26.0 mm`**.
2. **4× Scale Swivel Caster Wheel Fork Yokes (`M3` Axle + Offset Top Swivel Kingpin):**
   - Each yoke (`29.4 × 14.8 × 9.0 mm`) prints **flat on its side (`Z=0`)** so continuous XY filament layers carry bending load from kingpin → crown → twin `3.4 mm` fork arms (`8.0 mm` inner gap for `7.2 mm` wheel+hub = `0.40 mm`/side clearance).
   - Horizontal `M3` axle bore (`Ø3.5 mm`, `>=2.75 mm` radial wall) + integral flat-bottomed `Ø5.0 × 9.5 mm` swivel kingpin with `1.2 mm` chamfered lead-in tip and **`2.2 mm` realistic scale caster trail** (`Z_pin = 2.3 mm` vs `Z_axle = 4.5 mm`) — zero floating pin overhang (`2.32%` overhang per yoke).
   - Matching `Ø5.6 mm × 11.0 mm` vertical swivel sockets (`0.30 mm` radial glide clearance) added to both rear crossbeam ends (`Y = ±56 mm`) and both front outrigger leg bosses (`X = 136 mm`, with `45°` conical inner cap + `Ø3.4 mm` top vent). All 4 wheels rest dead level (`min_z = 0.076 mm` due to 22-gon chord).
3. **Full 3D Kinematic Joint Alignment (Revealed & Proven by Assembled Showcase):**
   - Fixed `v1.0` joint axis mismatches uncovered while assembling the 3D showcase: mast top boom yoke (`16.6 mm` inner gap for `16.0 mm` boom, Y-axis pitch pivot), symmetric twin `45°` lateral mast gussets, vertical-growth forward ram lower clevis (`13.6 mm` gap for coaxial `13.0 mm` ram base lug, zero overhangs), upside-down `outer_boom` vertical-growth upper ram clevis (`8.2 mm` gap for coaxial `7.2 mm` piston eye, zero overhangs), and solid `rear_shoulder` on both folding outrigger legs (`12.6 mm` gap over `12.0 mm` crossbeam bosses with `2.0 mm` 90° fold clearance).
   - Verified pin-to-pin hydraulic ram travel (`76.3 mm` at `-15°` lowered → `100.0 mm` at `+16°` showcase pose → `111.0 mm` at `+30°` max lift; `62 mm` cylinder + `67 mm` piston retains `>=15 mm` rod engagement throughout full stroke) + evenly spaced `16 mm` 3-position telescopic jib pin holes (`90 / 106 / 122 mm` matching `18 / 34 / 50 mm`).
4. **Visual Inspection Verification:**
   - Visually inspected [007_hoist_multi_angle_sheet.png](file:///home/antigravity/3d-design-p1s/outputs/007_rc_engine_hoist/007_hoist_multi_angle_sheet.png) across Side Profile, 3/4 Hero Iso, Front 3/4, and Rear 3/4 panels: confirmed zero floating shells, clean PLA Orange / PLA White contrast, aligned ram/boom/jib/hook kinematics, and all 4 swivel caster yokes cradling their wheels cleanly on the floor line.

---

## Remaining Human / Physical Verification
- `[NEEDS HUMAN CHECK]` Print [007_hoist_coupon_varABC.stl](file:///home/antigravity/3d-design-p1s/outputs/007_rc_engine_hoist/007_hoist_coupon_varABC.stl) (`0.16 mm` Optimal, `3 walls`, `15% gyroid`, 0 supports) on the Bambu Lab P1S and record winning `varA (0.20)` / `varB (0.30)` / `varC (0.40 mm)` slide clearance in `TRACKER.md`.
- `[NEEDS HUMAN CHECK]` Verify the `10.6 mm` internal square channel bridge inside `007_hoist_boom_and_ram.stl` (`5.82%` total plate `>45°` overhang, driven by the `10.6 mm` channel ceiling + `Ø8.6 mm` cylinder bore arch) slices cleanly support-free in Bambu Studio.
