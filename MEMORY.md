# MEMORY.md — Durable Studio Knowledge & Lessons Learned

## Hardware & Material Facts (Verified)
- **Printer:** Bambu Lab P1S (`256×256×256 mm` enclosed CoreXY, stock `0.4 mm` stainless nozzle, max `300 °C` hotend / `100 °C` bed).
- **Active Filaments:** `PLA Orange`, `PLA White`, `White Support PLA` (support interface layer ONLY — never structural).
- **Chamber Rule:** PLA needs top glass propped or door cracked (`<35–40 °C`) to prevent heat creep. ABS/ASA needs closed chamber + preheated bed. TPU goes on external spool, NEVER in AMS.
- **Orange → White AMS Purge:** Always set flush volume `~500–600 mm³` to prevent peach/salmon bleed on white skull/bone parts.

## Verified Electronics Datasheets (Animatronic T-Rex #006)
- **Transmitter on hand:** Spektrum DX8 (`DSMX/DSM2`).
- **Lemon Rx LM0080** (6-ch DSMP/DSMX): `42×23 mm`, `2.3 g`, `3.5–8.5 V`, `~$19.99` *(best value)*.
- **Spektrum AR620** (6-ch DSMX): `32.1×26.4×17.9 mm`, `8 g`, `3.5–9 V`, internal antenna *(alt upgrade)*.
- **DS3218MG** (Neck Pitch): `40.0×20.0×40.5 mm`, `~60 g`, `19 kg·cm @ 5V / 21.5 kg·cm @ 6.8V`, 25T spline (`5.9 mm`).
- **MG996R** (Neck Yaw): `40.7×19.7×42.9 mm`, `55 g`, `9.4 kg·cm @ 4.8V / 11 kg·cm @ 6V`.
- **MG90S** (Jaw + Forearms): `22.8×12.2×28.5 mm`, `13.4 g`, `1.8 kg·cm @ 4.8V / 2.2 kg·cm @ 6V`, 20T spline (`4.9 mm`).
- **Power:** Dedicated **5V/6V 5A UBEC** (Hobbywing style) + 2S LiPo or 6V 5A wall adapter. Never run DS3218 + MG996R off bare receiver regulator.

## Reference Video Lessons (`3d prints photos`)
- Video 1 (`@c07arex`): Walking T-Rex has horizontal crouching stance, heavy tail counterbalance, and subtle rhythmic pitch/bob (`±3–5°`) paired with jaw bounce.
- Video 2 (`@dino_kimchi`): Animatronic T-Rex head/neck uses sculpted skull + hinged jaw (`~40°`) + S-curved tapered ribbed neck (`9–11` oval ribs) + rounded chest shroud + triangulated truss pedestal on flat weighted base.
- **Critical Cloth-Sleeve Rule:** Bare thin metal ribs & external pushrods snag and telegraph through thin stretch fabric! **ALWAYS** widen & fillet outer rib crowns (`≥6–8 mm` width, `R ≥ 3.0 mm` rounded edge) and run ALL wires/pushrods internally.

## Rejected / Cooldown Ideas
- Generic flexi-dragons / Benchy clones (oversaturated — 14-day cooldown).
- PLA car dash clips / exterior ski mounts (heat warp `~55 °C` — requires PETG/ABS/ASA).
- High-RPM flight-critical RC rotors (safety hazard — static racks/stands only).

## Open Physical Verification Gaps (Need User Input)
- Real caliper check on chosen servo brand batch (DS3218/MG996R/MG90S ear hole spacing varies `±0.3 mm` across clones).
- Exact stretch cloth sleeve thickness & unstretched diameter (e.g., 4-way Lycra/spandex sock).
- Failed test-print photos in `reference_inputs/failed_prints/` (none uploaded yet).
- Desired ring-maker template US size & metal vs. PLA test goal.

## Confirmed Facts
- (2026-12-29) T-Rex science rules expanded to TR-01–TR-18 in `rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md`: rear skull ~65% L, dental formula `4` D-premax / `11–12` max / `11–15` dentary (`58–60` total), filled crocodilian dorsal neck, thick jaw cheeks (`m. pterygoideus ventralis`), SUE 2018 gastralia `44 in` wide / `9–10 t`, muscular tail (square base → tall mid → circular tip, caudals 12–14), ~`2×` turning agility, `Boeye 2026` toe-strike gait (`5–11 m/s`) vs `Sellers 2017` (`12–17 mph`) vs `van Bijlert 2021` (`1.28 m/s`, `0.66 Hz`), closed-mouth booming (`Riede 2016`), matte `200–320 GSM` 4-way stretch nylon-spandex sleeve.
- (2026-12-29) T-Rex `v3.2` shipped (`outputs/trex_v3_2_organic/`): `5/5 watertight`, `5/5 <=240 mm`, skull width ratio **`62.4%`**, `n_ribs=8` / `tube=3.5 mm` (`8.05 mm` crown, `+2.49 mm` neutral / `+1.01 mm` @ `+22°` pitch clr), widened `X=-38` hatch, vented Lemon Rx/UBEC base cassette, boolean-unioned `truss_stand` (`1,848 tris`, `239.47 cm³`).
- (2026-12-29) Layer-sliced filament audit (`nimble_acorn_83`): `#001` real `248.5 g` (`4w+20%`) → `~141 g` w/ cutouts + `3w+8%`; `#003` real `293.4 g` (`5w+20%`) → `~140–163 g` slicer-only `3w+5–8%` gyroid (dense `<=20 mm` CAD rib grids *lose* to `15%` gyroid).
- (2026-12-29) Exact `v3.2` cloth-sleeve pattern (`steady_acorn_28`): `207.2→148.3 mm` W × `153.2` dor / `134.5` lat / `116.5` ven mm L (`+2.4%..34.3%` strain across `±40°` yaw & `-25°..+22°` pitch).
- (2026-12-29) **Wave 1–2 Physics & Coordinate-Frame Lesson:** Always transform embedded hardware point-masses (`body_T`/`T_skull` + `bed_shift_mm`) into the exact bed-placed mesh frame before computing CoM/tipping stability — unshifted hardware coordinates on `#006 v4.2.1` silently caused a `-13.76 mm` artificial margin error (`-43.8 mm` X offset on `300.4 g` electronics). Real 3D multi-phase physics also caught an inverted `body_roll_deg` sign and `54°` stance-phase lag that leaned the torso *away* from the grounded foot.
- (2026-12-29) **T-Rex `#006 v4.3` 20/20 Stable Bipedal Gait (`UNTESTED` physically):** Applying ankle `Fx` `22→4 mm`, foot sole X-shift `-10 mm`, medial sole `20 mm` (`7.0 mm` L-R clearance), and hip-roll sway `-11° @ -54°` phase lag achieved **`20/20` stable walking gait phases** (`min = +4.32 mm`, `max = +36.15 mm` / `+13.6°` at default `gait_phase = 0.15`) across `12/12` watertight `<=240 mm` P1S plates (`~608.9 g`, coupon `~10.4 g`).
- (2026-12-29) **Reusable P1S Mechanical CAD & Sidecar Studio:** Built 6-part watertight library `worker_ralph/cad/mech_primitives.py` (`make_involute_spur_gear`, `make_double_shear_clevis`, `make_m3_heatset_boss`, `make_pip_hinge_pair`, `make_snap_ball_socket`, `make_nozzle_safe_claw`) and deployed `product_studio/` as an exact `3d_ring_creator` sidecar replica with live 3D physics + DFM engines (`9/9` pytest pass).
- (2026-12-30) **T-Rex `#006 v8.3` Museum Fluid Engineering Lessons (`97.0/100`, `UNTESTED`):**
  - **2-DOF Ground-Lock Stance IK:** Replacing 1-DOF Z-only stance IK with a 2-DOF `(hip_ang, knee_rel_ang)` ground-lock solver eliminates mid-stance foot ice-skating (`+0.65 mm` micro-slip → exact `-3.0000 mm/frame` linear sweep, `0.0000 mm` stance air, `0.000000 mm` linkage closure error across all 24 frames with zero `23 → 0` loop-seam pop).
  - **True *T. rex* Proportions (`1.13 : 1.26 : 0.70`):** Shortening femur vs tibia to `65.0 : 72.49 : 40.33 mm` (`1.130:1.260:0.701`), pairing with `0.65` duty factor, C∞ body roll (`2.08°/f`), parallelogram neck Z-bob cancellation (`3.20 mm` skull Z-bob, `0.52°` pitch p2p), `±7.0°` forearm counter-sway, and `+7.40°` late-stance toe-off achieves `20/20` STABLE gait (`+6.37 mm` min RC margin).
  - **P1S Overhang Breakthroughs (`13/15` Plates @ `100.0%` DFM):** Orienting `01_skull_upper` upright snout-up on a flat `664.4 mm²` occiput pad drops `>45°` OH from `12.87% → 8.19%` (clean upward-printing teeth; use `5–6 mm` outer brim); sculpting `52°` teardrop rib undersides drops `05_torso_ribs_L_R` `>45°` OH from `15.64% → 6.71%` (`1,429.1 mm²` bed).
  - **24-FPS `Walk 3D` & `.3mf` Parity:** `product_studio/` `Walk 3D` streams seamless `24-FPS` cyclic playback with zero loop-seam pop, and all `15/15` Bambu Studio `.3mf` plates reload watertight with exact STL triangle parity (`0.0000 mm³` drift).
- (2026-12-30) **T-Rex `#006 v9.2` Pleo Apex Edition Engineering Lessons (`97.0/100`, `REVISE` Coupon Ready, `UNTESTED`):**
  - **Self-Supporting Chassis Core (`14/15` Plates @ `100.0%` DFM):** Adding `45°` gabled internal pocket roofs (`ds3218_l/r`, `rear_wire_bay`, `front_wire_bay`), open-top `MG996R` bay, `48–50°` boat-hull lower keel, and Pleo pectoral chest prow slashes `04_chassis_core` `>45°` OH from `15.01% → 9.98%` (`100.0%` DFM, support-free) — leaving ONLY `03_neck_pack` (`15.98%` OH) requiring supports.
  - **Concealed Shifted Drivetrain (`98.7% / 99.1%` Side-View Gear Concealment):** Compact `m=1.35` (`Z=12/24`, `24.3 mm` CD, `b=7.5 mm` face width, `x=+0.25/-0.25` profile shift) hip gears achieve `+57%` higher Lewis walking SF (`3.79×` PLA+ / `3.20×` PETG) while sitting cleanly inside 3D-domed Catmull-Rom Pelvic Haunch Shrouds (`0.00%` OH, `9.0 mm` skirt, `0.75 mm` axial clearance both sides; `100%` of gear teeth & OD concealed).
  - **Full Organic Continuity & Pleo Motion:** Sculpted patella knee-cap bellcranks + tendon-tapered links (`5.8 mm` waist, `0.00%` OH), sculpted gastrocnemius calf (`0.00%` OH), beefy thighs (`2.69%` OH), `8` internal `Ø2.4 mm` Pleo antagonistic tendon channels (`47/47` raycast-OPEN bores), and `±3.00°` (`6.00°` p2p) Pleo inquisitive head-look yaw preserve `0.000000 mm` linkage closure, `[-3.0000, -3.0000] mm/f` zero-skate stance sweep, `20/20` pop-free cyclic channels, `20/20` STABLE gait (`min +6.25 mm` RC), `772.60 g` (`0.0000 g` drift), and `15/15` + `1/1` exact `.3mf` parity.
- (2026-12-30) **T-Rex `#006 v10.1` Living Apex Sculpted Edition Engineering Lessons (`97.0/100`, `REVISE` Coupon Ready, `UNTESTED`):**
  - **Historic `15/15` (`100.0%`!) Support-Free Plates @ `100.0%` DFM:** Redesigning `03_neck_pack` with upright gothic-arch/teardrop internal bore roofs slashes `>45°` OH from `15.98% → 8.98%` (`6.54%` OH60, `min_bed = 213.9 mm²`), eliminating the final supported plate across the entire 15-plate robot (`791.94 g`, `46.69 h`, `0.0000 g` drift, `15/15` + `1/1` exact `.3mf` parity).
  - **True Arched Living Torso & Full-Roar Cheek Closure:** Continuous arched organic dorsal torso clamshells (`05_torso_clamshells_L_R`, `4.02%` OH45, `1.85%` OH60) close `v10.0`'s lower-flank window while eliminating boxy flat roofs, and thickened posterior `pterygoideus` cheeks keep the skull (`6.86%` OH45) fleshed-out at full roar.
  - **Dual-Gait `WALK` + `RUN` Stability & Continuity:** `20/20` STABLE in **BOTH** Walk (`min +6.64 mm` RC, `-3.0000 mm/f` zero-skate, `0.0000 mm` stance air) **AND** Run (`min +5.08 mm` RC — `+5.66 mm` turnaround from `v10.0`, `32.60 mm` lift, `-4.02 mm/f` zero-skate, `2.63°` predator gaze lock), with `0.000000 mm` linkage closure, `0.000000 mm³` cut+pos collisions, `47/47` OPEN bores, and `20/20` pop-free 24-frame loop-seam continuity in BOTH gaits.
