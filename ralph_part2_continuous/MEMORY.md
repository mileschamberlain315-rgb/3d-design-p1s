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
- (2026-12-29) Wave 4 (#007 v1.1 SPEC v003): 3/3 DFM PASS, 36/36 open bores, ROCK SOLID w/ 150g RC V8 load (+35.64 to +52.04 mm across 2T/1T/0.5T); 4 assembly joint overlaps logged for v1.2; dashboard/index.html synced to T-Rex v4.3 (20/20 gait) & product_studio_replica_live.html
- (2026-12-29) product_studio/ is a 1:1 replica of 3d_ring_creator with 40/40 automated pytest pass (9 physics+DFM, 6 mech_primitives, 25 FastAPI fuzz) and 30/30 active production STLs 100% watertight <=240 mm
- (2026-12-29) T-Rex v4.3 achieves 20/20 stable bipedal gait (+4.32 to +36.15 mm) with ankle Fx=4 mm, sole X-shift -10 mm, medial flange 20 mm (7 mm L-R gap), hip-roll -11 deg @ -54 deg lag, and hardware masses transformed via body_T/bed_shift_mm
- (2026-12-29) #001 DX8 Stand v1.3 STL verify (sec.discrete+Shapely, 0.0000% vol err): 423.32 cm3, 1 comp (0 sealed voids), exact X-sym (CoM X=89.0mm), 181.15 cm2 flat bed, 28.3deg side & 31.1deg rear spine arches, 5.60mm slot-to-window web, sliced PLA (0.20mm/5t/4b/1.24g/cm3)=142.7g @3w+8% (-42.1% vs v1.1 246.5g, +4.2g vs v1.2 138.5g) / 171.8g @3w+15% / 190.0g @4w+15% (vs metrics.json flat 157.5g); v1.3.1 HOLD catches: accent_rails.stl (6.0x33.4x5.2mm) clashes -0.80/-1.60mm w/ open 6.4x34.0x4.4mm body+coupon slots, lanyard hook gusset is 50.7deg (5.77cm2) w/ 0.0mm slot-floor feather at Y=122.2mm, and open slot ceiling has 34mm 90deg bridge (4.35cm2 @Z=24.4).
- (2026-12-29) Design #007 RC Engine Hoist upgraded to v1.1: Plate 02 packed to 178.0x69.26mm (<=215mm), 4x swivel caster fork yokes (M3 axle + 2.2mm trail swivel pin) added to Plate 01 (195.25x180.8mm, 7/7 comp), 3/3 STLs watertight/low-overhang, plus 16-part assembled showcase STL & 4-angle shaded PNG verified.
- (2026-12-29) T-Rex v4.2 BOM & assembly synthesis (USD 200.76 6-ch build: 2x DS3218MG hips, 3x MG996R roll/neck, MG90S jaw, Lemon LM0080, 8A UBEC+3300uF cap, 2S 1500mAh LiPo, 2x 608ZZ outboard hip bearings, ~88 M3 SHCS/40 Nylocs; ~800-820g total PLA across 12 P1S plates starting w/ coupon_varABC, White Support PLA interface ONLY, 550 mm3 Orange->White flush); LIVE v4.2 HOLD on 3 plates before slicing: v4_04_chassis_core has sealed 74x38x20mm LiPo sump (actual_components=2, -56.24cm3 enclosed void, needs door cut) + 14.5mm tail yoke clashes w/ 23.1mm seg0 tongue, v4_11_tail_segments rear ears at +-Y miss axis=z bore completely, v4_09_ankles_pair has 26.8 mm2 bed contact (needs 8mm brim or flat land).
- (2026-12-29) T-Rex v4.1 biped physics audit (814.7g: 519.0g PLA@0.38x + 295.7g elec; 906.8g shell+15%): fore-aft CoM X=+9.67mm is already balanced (+1.67mm ahead of ankle +8mm, 0g fix=LiPo @ X=+0.9mm), DS3218MG hip pitch torque passes (1.80 kg*cm static / 12.58 kg*cm 1.8x toe-pushoff vs 19 kg*cm @5V), BUT v4.1 CANNOT walk: single-foot lateral margin is -23.09mm (-20.3..-45.3mm across 20/20 gait phases; sole Y=[+18.1,+65.9]mm, max tail+neck sway only +9.95mm), 64mm linkage rod is 19.0mm short of 83.0mm span w/ collapsing passive ankles, belly LiPo bay collides w/ DS3218+MG996R (29mm clear), and tail-root pin is 90deg mismatched; v4.2 needs Y_foot=+-26mm w/ medial sole Y_inner=+-2.5mm + 1x MG996R hip-roll sway (6deg, 1.38 kg*cm) or synced sway + closed dual-4-bar legs + dropped belly/rear-pelvis LiPo bay.
- (2026-12-29) ring_studio Linux verify (manifold3d 4.0.0): unmodified #004 ring crashes on 68 circular_segments= callsites (renamed to quality= in 4.0.0); with test shim US4 bore=14.88mm (wt=True, 5/5 formats valid) while US11 bore=20.57mm (-0.11mm vs 20.68mm GIA) & reloads wt=False from a 2-face float32 sliver; trex_walking_mech live-edit passes unmodified (wt=True, 53/53 comps, skull 68.75->71.16mm, +19.8cm3, 5/5 formats valid).
- (2026-12-29) IMG_5560-5563 walking T-Rex teardown: full-body free-standing (no truss stand), short thick neck close to shoulders, vertical rib-armor barrel torso, massive flat 3-toed feet, measured gait 2.56s full cycle (1.28s/step = 0.78 Hz, matching 0.66 Hz science target)
- (2026-12-29) #002 RC Crawler Garage v1.2 (worker_ralph/cad/002_crawler_v12_accessories.py): 002_scale_tow_shackles_pair.stl (4 bodies, 48.09x35.08x7.80 mm, 2.47 cm3, 3.06 g solid, M2.5/2.90 mm bore, 2.45 mm wall, support-free flat pins) + 002_scale_jerry_can_rack.stl (3 bodies, 88.00x53.85x47.00 mm, 62.86 cm3, 77.95 g solid / ~42.9 g @55%, 0.25 mm/side exact rack clearance, 2.6-3.0 mm walls, M3 mounts, support-free); both watertight=True, 0 non-manifold edges, PLA Orange 0.16 mm.
- (2026-12-29) T-Rex v3.2 cloth sleeve (10 ribs, ry_o=39->27, rz_o=34->24, P_out=229.6->160.4 mm, S-curve dor=140.0/ctr=118.1/ven=98.3 mm): dorsal is +42.4% longer than ventral; use contoured 15% circ/12% axial neg-ease sleeve (cut w/6 mm side SA+15 mm collar cuffs: 207.2->148.3 mm W, 153.2 dor/134.5 lat/116.5 ven mm L, peak +34.3% strain @+-40° yaw/-25..+22° pitch) w/ ventral seam + snap-fit skull collar ring; ribs #4-7 overlap -0.98 mm neutral (-2.14 mm @+22° pitch) at crown=9.2 mm.
- (2026-12-29) #001/#003 filament audit: metrics.json uses flat 0.55x1.24 g/cm3 while design docs understate by 1.7-2.5x (001 body+rails=248.5g @4w+20% / 205.9g @3w+15% vs ~145g; 003 pack=293.4g @5w+20% / 228.8g @3w+15% vs ~120g); dense <=20mm CAD rib grids (27.6% area) lose to 15% gyroid—use U-base through-cutout (~22.4g) on #001 + 3w/5-8% gyroid on #003 (-42 to -50% vs doc spec).
- (2026-12-29) T-Rex v3.0 STL verify: all 5 part STLs fit P1S 240³ mm (317–338 g @ 3w+15–20% gyroid); assembled_showcase (358.6 mm) is ref-only; truss_stand has 8 non-manifold overlap edges, chest -X down cuts OH>45% 3x (18.9→6.4%) w/ 659 mm² base, skull/jaw +X down cut OH>45% 5.6–10.2x but need 8–10 mm brim or Y=0 split; keep teeth grouped (16+12 separate solids).
- (2026-12-29) T-Rex science rules expanded to TR-01–TR-18 in rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md: rear skull ~65% L, dental formula 4 D-premax/11-12 max/11-15 dentary (58-60 total), filled crocodilian dorsal neck, thick jaw cheeks (m. pterygoideus ventralis), SUE 2018 gastralia 44 in wide / 9-10 t, muscular tail (square base→tall mid→circular tip, caudals 12-14), ~2x turning agility, Boeye 2026 toe-strike gait (5-11 m/s) vs Sellers 2017 (12-17 mph) vs van Bijlert 2021 (1.28 m/s, 0.66 Hz), closed-mouth booming (Riede 2016), matte 200-320 GSM 4-way stretch nylon-spandex sleeve.
- (2026-12-29) T-Rex v3.0 SDF audit: widen chest rear hatch X=-50->-38, put Lemon Rx + 5A UBEC in vented base cassette, coaxial jaw clevis at X=2 Z=6.

## Watchlist
- (2026-12-29) 4-lane audit (2026-12-29): .safety.lock SHA-256 OK, 0 stolen STLs, 0 false SHIP claims, 49/49 active printable STLs watertight, BUT widespread version/weight drift across INDEX/TRACKER/Critic/DIGEST/dashboard/ring_studio (#006 v4.2.1 611.3g vs v4.1 529.4g & v3.2 414.8g; #001 v1.3 157.5g vs 248.5g; #003 v1.2 223.8g vs 293.4g; #007 94.5g missing from 0/6 surfaces), ralph_part3/SPEC.md still holds social_media_researcher boilerplate, and ring_studio has 91 broken HEART_ANTHOLOGY.md links + 4 macOS paths + 9/13 non-watertight STLs.
- (2026-12-29) Drift audit (2026-12-29): TRACKER.md:L10 lags at #006 v2.1 (87.5/100) vs v3.2 (89.0/100); TRACKER/dashboard/DIGEST still carry flat 0.55x1.24 weights for #001 (366.2/344.7g) & #003 (513.6/484.6g); dashboard History tab frozen at v1.1; root MEMORY.md missing 4 confirmed facts from continuous MEMORY.md; 12/12 INDEX.md links & 0 '27/27' hits.
