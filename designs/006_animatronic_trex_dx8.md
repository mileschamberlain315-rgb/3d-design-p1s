# Design #006 — Hyper-Realistic Articulated Animatronic T-Rex (Spektrum DX8 Rig)

- **ID:** `006_animatronic_trex_dx8`
- **Category:** Articulated Animatronic Scale Models & Mechanical Desk Busts (`SHOULD #6`)
- **Version:** `v4.3` *(walker; supersedes v1.0–v4.2.1)* | **Stage:** `04_test_print` *(CAD & STLs Ready — physical coupon pending)* | **Print Status:** `UNTESTED`
- **Originality:** **`Copy Skeleton` + `Learn CAD Technique`** from Google Drive `3d prints photos` (`ref_ralph/teardowns/001_trex_drive_videos_teardown.md`) — **100% original parametric CAD geometry** (zero stolen STLs, zero movie logos).
- **CAD Source:** [`worker_ralph/cad/build_trex_v4_walker.py`](../worker_ralph/cad/build_trex_v4_walker.py) *(v4.3)* · legacy [`trex_animatronic_dx8.scad`](../worker_ralph/cad/trex_animatronic_dx8.scad)
- **Exported STLs:** `outputs/trex_v4_walker/trex_v4_00_coupon_varABC.stl` through `trex_v4_11_tail_segments.stl` + `trex_v4_assembled_walker.stl` + `metrics.json`

## Buyer Hook (`rules/DEMOGRAPHIC.md`)
Adults & collectors (18–45+) get a **museum-grade, Spektrum DX8-controlled animatronic T-Rex bust/neck rig** with an **S-curved smooth ribbed neck** engineered specifically so a **small 4-way stretch cloth sleeve** drapes seamlessly over it like living reptile musculature — no sharp exposed hardware, no snagging wires, printable cleanly on a **Bambu Lab P1S**.

## Electronics & Spektrum DX8 Channel Map (Verified Datasheets)
| DX8 Channel | Function | Servo / Hardware | Verified Dims (`mm`) | Torque / Spec | Travel Limit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CH1 (Throttle/R-V)** | Neck Pitch | **DS3218MG** (25T metal horn) | `40.0 × 20.0 × 40.5` | `19 kg·cm @ 5V` / `21.5 @ 6.8V` | `-25° to +22°` |
| **CH2 (Aileron/R-H)** | Neck Yaw | **MG996R** (metal gear) | `40.7 × 19.7 × 42.9` | `9.4 @ 4.8V` / `11 kg·cm @ 6V` | `±40°` |
| **CH3 (Elevator/L-V)** | Jaw Roar | **MG90S** (20T metal gear) | `22.8 × 12.2 × 28.5` | `1.8 @ 4.8V` / `2.2 kg·cm @ 6V` | `0° to 40°` |
| **CH4 (Rudder)** | Left Forearm | **MG90S** | `22.8 × 12.2 × 28.5` | `1.8–2.2 kg·cm` | `±20°` |
| **CH5 (Aux1)** | Right Forearm | **MG90S** | `22.8 × 12.2 × 28.5` | `1.8–2.2 kg·cm` | `±20°` |
| **Receiver** | 6-Ch RF Link | **Lemon Rx LM0080** *(alt: AR620)* | `42.0 × 23.0` (`2.3 g`) | DSMP/DSMX/DSM2, `3.5–8.5 V` | Bind to DX8 |
| **Power** | Regulated Rail | **Hobbywing 5A UBEC** + 2S LiPo / 6V 5A PSU | `~44 × 24` bay | `5A continuous` switching | Never stall off bare Rx! |

## Key Mechanical Upgrade: Smooth Cloth-Drape Neck Ribs
- **9 tapered elliptical-toroidal ribs** (`86×72 mm` chest → `54×42 mm` skull collar)
- **Crown width:** `10.5 mm` height, **`R = 3.0 mm` continuous rounded outer radius** — zero sharp corners to snag or telegraph ridges through stretch Lycra/spandex fabric!
- **Internal Hollow Spine Bore:** `Ø18.0 mm + 2×clearance` with **4 radial internal cable-relief slots** so every servo wire & jaw pushrod stays safely inside away from the cloth sleeve.
- **Skull Cloth-Retention Collar:** Rolled torus lip (`R = 3.2 mm`) lets the fabric sleeve tuck cleanly behind the skull crest and zip/elastic-lock in place.

## Bambu Lab P1S Multi-Plate Print Plan (`256×256×256 mm`)
1. **Plate 1 — `trex_01_coupon_varABC.stl` (PRINT FIRST!):** `PLA Orange`, `0.20 mm` Draft, `~35 min`, `~18 g` — tests `varA (0.20)` / `varB (0.30)` / `varC (0.40 mm)` for MG90S pocket, spine bore & M3 hole!
2. **Plate 2 — `trex_02_neck_rib_pack.stl`:** `PLA Orange`, `0.20 mm` Standard, 5 walls (`≥2.0 mm`), `25% Gyroid`, **0 supports**, door cracked.
3. **Plate 3 — `trex_03_skull_collar.stl` + `trex_04_jaw_lower.stl`:** `PLA White`, `0.16 mm` Optimal, `White Support PLA` interface only (`0 mm` top Z), **Orange→White flush `550 mm³`** if combined.
4. **Plate 4 — `trex_05_servo_tray_dx8.stl`:** `PLA Orange`, `0.20 mm` Strength, 5 walls, `30% Gyroid`, M3/M4 metal fasteners.
5. **Plate 5 — `trex_06_pedestal_base.stl`:** `PLA White`, `210×170×10 mm`, rear ballast pocket for steel plate/coins to prevent forward tip!

## Honest Open Risks & Needed Caliper Checks
- Upper sculpted cranium shell (`skull_upper`) is currently stylized via `skull_collar` + `jaw_lower` in OpenSCAD v1.0; next revision (`v1.1` / Blender/CadQuery loft) will add a full hollow sculpted upper cranium STL with brow ridges and orbital sockets.
- Servo clone ear-hole spacing varies `±0.3 mm` across vendors — **print `trex_01_coupon_varABC.stl` and verify with calipers before printing full tray!**
- Stretch cloth sleeve material thickness & recovery tension untested until physical drape test.


---

## v2.0 Upgrade — Full Bipedal Anatomically Accurate T-Rex (1:24 Desk Scale, ~515 mm)
- **CAD Source:** [`worker_ralph/cad/trex_full_bipedal_v2.scad`](../worker_ralph/cad/trex_full_bipedal_v2.scad)
- **Plates Dir:** `outputs/trex_v2_full_plates/` (**7 / 7 `watertight=True` · 7 / 7 `safe240=True`!**)
- **Total Est. Filament:** **`~468.8 g`** *(less than half a spool!)* · First test coupon: **`~40.6 g`**
- **3-View Studio Viewer:** [`dashboard/trex_viewer.html`](../dashboard/trex_viewer.html) (**1. Exploded Parts · 2. Walk & Physics · 3. Still Anatomy**)

| Plate STL | Contents | BBox (`mm`) | Safe `≤240` | Est. g | Watertight |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `trex_v2_00_coupon_varABC.stl` | `varA/B/C` (`0.20/0.30/0.40 mm`) MG90S, DS3218, spine & M3 test | `180.0 × 62.0 × 9.0` | ✅ | `40.6 g` | ✅ |
| `trex_v2_01_skull_jaw.stl` | Hollow skull (brow crests, orbits, antorbital & nasal fenestrae) + hinged jaw + teeth | `107.0 × 101.5 × 41.0` | ✅ | `55.8 g` | ✅ |
| `trex_v2_02_pelvis_torso.stl` | Pelvis/torso housing 2× DS3218 hip pitch + MG996R neck yaw + Lemon Rx + 5A UBEC | `118.0 × 68.0 × 48.0` | ✅ | `140.9 g` | ✅ |
| `trex_v2_03_neck_ribs.stl` | 7× smooth filleted toroidal-oval cloth-drape neck ribs (`R=3.0 mm`, `Ø16 mm` bore) | `219.28 × 182.33 × 9.7` | ✅ | `84.9 g` | ✅ |
| `trex_v2_04_leg_pair.stl` | 2× Femur, Tibia, Metatarsus & wide 3-toed foot + hallux | `186.25 × 132.51 × 14.0` | ✅ | `59.6 g` | ✅ |
| `trex_v2_05_tail_pack.stl` | 6× hollow counterbalance tail segments (`~210 mm` assembled) | `185.0 × 94.0 × 46.0` | ✅ | `84.4 g` | ✅ |
| `trex_v2_06_forearms.stl` | 2× iconic two-clawed forelimbs | `57.5 × 50.45 × 6.0` | ✅ | `2.6 g` | ✅ |

### Recommended Full Walking + Animatronic Electronics BOM
- **Tx:** Spektrum DX8 (on hand) or any 6–8 ch DSMX/EdgeTX radio
- **Rx:** **Lemon Rx LM0080** (`~$19.99`, 6-ch DSMP/DSMX) *or* **Spektrum AR620**
- **Hips (×2) + Neck Pitch (×1):** **DS3218MG** (`20 kg·cm`, 25T metal horn)
- **Neck Yaw (×1):** **MG996R** (`11 kg·cm`, metal gear)
- **Jaw + Forearms + Tail Sway (×4):** **MG90S** (metal gear micro)
- **Power:** **Hobbywing 5V/6V 5A UBEC** + 2S LiPo (add ballast coins inside hollow tail for ideal CoM balance!)

---

## v4.3 Upgrade — Full Bipedal Mechanical Walking T-Rex (`20/20` Stable Gait, `12/12` P1S DFM PASS)
- **Status:** `04_test_print` · **`REVISE` (Coupon Ready)** · **`UNTESTED`** *(zero physical prints logged yet — print `trex_v4_00_coupon_varABC.stl` first!)*
- **CAD Source:** [`worker_ralph/cad/build_trex_v4_walker.py`](../worker_ralph/cad/build_trex_v4_walker.py)
- **Plates Dir:** `outputs/trex_v4_walker/` (**12 / 12 `watertight=True` · 12 / 12 `safe_240_margin=True`**)
- **Assembled Envelope:** `521.4 × 118.0 × 220.1 mm` (`trex_v4_assembled_walker.stl`)
- **Total Est. Filament:** **`~608.9 g`** (`1,291.96 cm³`) · First test coupon: **`~10.4 g`**
- **4-Angle Verification Render:** [`product_studio/uploads/trex_v4_render.png`](../product_studio/uploads/trex_v4_render.png) *(Front-3/4, Side, Rear-3/4, Top)*

### v4.3 Physics & Kinematic Changelog (Wave 1–2 Upgrades)
- **20 / 20 Stable Bipedal Walking Gait (`gait_phase = 0.00..0.95`):** Verified across all 20 gait phases in `product_studio/app/physics_engine.py` with hardware-mass coordinate-frame sync (`body_T`/`T_skull` + `bed_shift_mm`) — **`min = +4.32 mm`**, **`max = +36.15 mm` / `+13.6°`** tipping stability at default `gait_phase = 0.15` (double support).
- **Ankle Fore-Aft Recentering:** Shifted ankle `Fx` **`22 → 4 mm`** (`-18 mm`) to center grounded foot soles under the true combined CoM while preserving the exact **`83.0 mm` 4-bar parallel linkage**.
- **Foot Sole Recenter & Inter-Foot Clearance:** Applied **`-10 mm` foot sole X-shift** under the ankle pin and trimmed the **medial sole flange to `20 mm`** (`Y = -side × 14.5 mm`), delivering **`7.0 mm` neutral L–R clearance** with zero foot graze during roll sway.
- **Hip-Roll Sway Sign & Phase Fix:** Corrected inverted roll sign and stance lag to **`-11°` roll at `-54°` phase lag** (`-11.0 * sin(phase - 54°)`), leaning torso mass cleanly *over* the grounded stance foot across single-support phases.
- **DFM Hardening (`12/12` P1S Bed-Ready):** Every plate is watertight, `<= 240 mm` safe margin, flat-oriented (`BedFlat` verified), single/expected shell count (`0` floating parts), with blunted nozzle-safe claws/teeth and `0.20 / 0.30 / 0.40 mm` `varA/B/C` tolerance coupon.

| Plate STL | Shells | BBox (`mm`) | Safe `≤240` | Est. g | Watertight |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `trex_v4_00_coupon_varABC.stl` | 1 | `96.0 × 36.0 × 18.0` | ✅ | `10.4 g` | ✅ |
| `trex_v4_01_skull_upper.stl` | 1 | `115.2 × 68.8 × 46.9` | ✅ | `52.4 g` | ✅ |
| `trex_v4_02_jaw_lower.stl` | 1 | `98.4 × 67.4 × 25.0` | ✅ | `20.3 g` | ✅ |
| `trex_v4_03_neck_pack.stl` | 3 | `106.0 × 66.0 × 62.6` | ✅ | `31.3 g` | ✅ |
| `trex_v4_04_chassis_core.stl` | 1 | `172.0 × 80.0 × 94.0` | ✅ | `189.1 g` | ✅ |
| `trex_v4_05_torso_ribs_L_R.stl` | 2 | `136.1 × 190.0 × 63.9` | ✅ | `70.7 g` | ✅ |
| `trex_v4_06_forearms_pair.stl` | 2 | `88.4 × 26.7 × 13.3` | ✅ | `1.7 g` | ✅ |
| `trex_v4_07_thighs_pair.stl` | 2 | `144.2 × 85.5 × 38.9` | ✅ | `74.9 g` | ✅ |
| `trex_v4_08_shins_linkages.stl` | 4 | `194.0 × 83.7 × 23.8` | ✅ | `33.0 g` | ✅ |
| `trex_v4_09_ankles_pair.stl` | 2 | `64.9 × 48.0 × 26.9` | ✅ | `11.2 g` | ✅ |
| `trex_v4_10_feet_pair.stl` | 2 | `192.7 × 51.0 × 27.1` | ✅ | `29.6 g` | ✅ |
| `trex_v4_11_tail_segments.stl` | 10 | `187.3 × 123.1 × 41.7` | ✅ | `84.3 g` | ✅ |
| **Total (`12 / 12` Plates)** | **32** | **All `≤ 194.0 mm` max dim** | **12/12 ✅** | **`608.9 g`** | **12/12 ✅** |


---

## v13.1 Upgrade — True 2-Piece Physical Waist-Swivel + Coaxial Servos + Sculpted 3D Feet + Cloth-Ready Legs
- **Full Spec:** [`006_walking_trex_mech.md`](./006_walking_trex_mech.md) | **Output & Metrics:** [`outputs/trex_v13_1_true_swivel/metrics.json`](../outputs/trex_v13_1_true_swivel/metrics.json) | **Print Status:** **`UNTESTED`**
- **Verified Summary:** **`737.81 g`** polymer (`1,058.21 g` RC-loaded, `0.0 g` drift, `43.27 h`), **`15/15` @ `100.0%` DFM** (`max_oh45 = 9.13%`, `min_bed = 174.6 mm²`, `52` watertight shells, `0` voids/floating), **`0.000000 mm³`** Walk & Run collision (`7` phases), **`48/48` OPEN bores**, **`20/20` STABLE** Walk (`+6.54 mm` RC, `72.0 mm` p2p, `14.92°` waist yaw) & Run (`+4.54 mm` RC, `75.0 mm` p2p, `22.88°` waist yaw).
- **Key Physical Fixes (`v13.0` Critic `68.5 FAIL` → `v13.1` SPEC v004 PASS):** Split `04_chassis_core` into true 2-piece physical waist-swivel chassis (`04a_pelvis_core` + `04b_thorax_swivel_core`, dual-shear upper `25T` MG996R horn + lower `M4`/`608ZZ` thrust pivot + integral neck clevis), coaxial L/R `DS3218MG` hips (`0.0 mm` fore-aft gap) with stepped `Ø6.2→Ø8.1 mm` D-flat couplers (`13_hip_drive_couplers`), single skull-only `MG90S` jaw bay, seamless sculpted 3D feet (`10_feet_pair`, `2.97%` OH45), and beefy `15.7 mm` cloth-ready lower legs (`08_tibia_metatarsus_pair`, `0.00%` OH45).

---

## v14.1 Upgrade — Real Physical 45° Foot Cam-Slot + Plantar Toe Hooks + 3-Piece 0-Cantilever Chassis + Organic LiPo Hull
- **Full Spec:** [`006_walking_trex_mech.md`](./006_walking_trex_mech.md) | **Output & Metrics:** [`outputs/trex_v14_1_real_foot45/metrics.json`](../outputs/trex_v14_1_real_foot45/metrics.json) | **Print Status:** **`UNTESTED`**
- **Verified Summary:** **`727.80 g`** polymer (`1,048.20 g` RC-loaded, `0.0000 g` drift, `42.66 h`), **`15/15` `.stl` & `.3mf` plates @ `100.0%` DFM** (`max_oh45 = 9.13%`, `53` watertight shells, `3/3` support-free `04_chassis_core` components w/ `0.00 mm²` flat cantilevers), **`0.000000 mm³`** Walk & Run collision, **`60/60` OPEN bores**, **`pelvis_x_p2p_mm = 0.000000 mm`** (Walk & Run), **`20/20` STABLE** Walk (`+9.34 mm` RC) & Run (`+3.93 mm` RC).
- **Key Physical Fixes (`v14.0` Critic `82.5 FAIL` → `v14.1` SPEC v004 + Gate 2B + Gate 3B PASS):** Real physical concentric pelvis cam slot + femur drive pin for **`foot_pitch = [-12.0°, +45.0°]`** (`Gate 3B = 0.000000 mm`), recessed plantar elastic toe-curl hooks for **`toe_curl = [-26.4°, +39.3°]`** Walk / **`[-28.7°, +40.1°]`** Run, verified `2S 1500mAh LiPo` (`69×35×18 mm`) fit **`Gate 2B = 0.0000 mm³`** inside sleek organic boat-hull underbelly (`+14.4 mm` higher, zero hanging box), and bolt-on `04c_waist_thrust_strap` eliminating all `04b` flat 90° cantilevers (`0.00 mm²`).

---

## v15.1 Upgrade — All-6-Servos Physically Verified (`Gate 2C`/`3C`) + Rigid Muscular Torso + Dual-Shear Neck Swivel
- **Full Spec:** [`006_walking_trex_mech.md`](./006_walking_trex_mech.md) | **Output & Metrics:** [`outputs/trex_v15_1_all6_servos_verified/metrics.json`](../outputs/trex_v15_1_all6_servos_verified/metrics.json) | **Print Status:** **`UNTESTED`**
- **Verified Summary:** **`815.68 g`** polymer (`1,246.08 g` RC-loaded w/ 6 servos + LiPo + Rx/UBEC/IMU, `0.0000 g` drift, `47.83 h`), **`15/15` `.stl` & `.3mf` @ `100.0%` DFM** (`max_oh45 = 8.35%`, `53` watertight shells), rigid unified muscular torso (`+18.5%` depth, `161.4 mm <= 165 mm` width) + full dual-shear neck swivel (`±22°`) w/ telescoping cervical collar, **`Gate 2C = 0.0000 mm³`** (all 6 real servos + ears + horns + lateral neck tendons), **`Gate 3C = 0.000000 mm³`** (13 extreme 6-servo bench poses incl. `jaw = 0°..38°`), **`Gate 2B = 0.0000 mm³`** (`69×35×18 mm` LiPo under `48.4°` gabled roof), **`Gate 3B = 0.000000 mm`** & **`Gate 4B` solid arc walls**, **`64/64` OPEN bores**, **`pelvis_x_p2p = 0.000000 mm`**, **`20/20` STABLE** Walk (`+12.47 mm` RC) & Run (`+6.06 mm` RC).
- **Key Physical Fixes (`v15.0` Critic `84.5 FAIL` → `v15.1` Critic `93.5 PASS — CAD VERIFIED`):** Added recessed `Z = +32 mm` flange shelves for upright dual-shear `Neck Yaw` & `Tail Sway` `MG996R` servos (`tail_0` coaxial upper `25T` arm + lower `M4/608ZZ` pivot), opened `Ø26×11 mm` `+Y` horn pocket + `4× M2.5` bores + lateral `|Y| = 18 mm` tendon channels for `Neck Pitch MG996R`, and cleared `skull <-> jaw` across full `0°..38°` bite sweep.

---

## v15.2 Upgrade — High-Lift Stride + Deep Toe Curl + Swept-Insertion Verified (`0` P0/P1/P2) + Compact Sibling Sizes (`#009A` / `#009B`)
- **Full Spec:** [`006_walking_trex_mech.md`](./006_walking_trex_mech.md) | **Output & Metrics:** [`outputs/trex_v15_2_high_lift_curl/metrics.json`](../outputs/trex_v15_2_high_lift_curl/metrics.json) | **Print Status:** **`UNTESTED`**
- **Verified Summary:** **`812.89 g`** polymer + **`430.40 g`** RC = **`1,243.29 g`** RC-loaded (`0.0000 g` drift, `47.68 h`), **`15/15` `.stl` & `.3mf` @ `100.0%` DFM** (`max_oh45 = 8.35%`, `53` watertight shells), **Walk `40.52 mm` lift / `-42°..+42°` curl / `+12.26 mm` RC (`20/20`)** & **Run `44.40 mm` lift / `-44°..+44°` curl / `+6.00 mm` RC (`20/20`)**, **`Gate 2D` `+Y` swept insertion = `0.000000 mm³`** (resolving `v15.2` initial Critic `91.5 FAIL` P0 ship-in-a-bottle), `4/4` solid M2.5 bores (`306.6+ mm³`), `0.000000 mm³` extreme-yaw ear clearance (`04b` `±22°` & `tail_0` `±20°`), `Gate 2B/2C/3B/3C/4B` ALL PASS, `64/64` OPEN bores, `pelvis_x_p2p = 0.000000 mm`, **`0` P0/P1/P2**.
- **Verified Compact DX8 Editions (All Strictly `UNTESTED`):**
  - **[`#009A T-Rex Compact M1 (~65%)`](./009a_trex_compact_m1.md):** `473.4×115.7×176.1 mm`, `324.30 g` polymer + `118.0 g` RC (`2× MG92B + 3× MG90S + 2S 500mAh LiPo + Lemon Rx Micro`), `9/9` `.stl` & `.3mf` @ `100.0%` DFM (`max_oh45 = 6.01%`), `Gate 2B/2C/2D/3B/3C/4B` ALL PASS, Walk `27.58 mm` lift / `-40°..+39.1°` curl / `+11.07 mm` RC, Run `30.93 mm` lift / `-42°..+39.3°` curl / `+3.17 mm` RC.
  - **[`#009B T-Rex Desktop Micro M2 (~48%)`](./009b_trex_micro_m2.md):** `373.3×108.0×142.2 mm`, `206.95 g` polymer + `11.25 g` coupon + `66.4 g` RC (`2× MG90S + 2× EMAX ES9051 4.3g + 2S 300mAh LiPo + Lemon Rx Micro`), `8/8` `.stl` & `.3mf` @ `100.0%` DFM (`max_oh45 = 6.63%`), `Gate 2B/2C/2D/3B/3C/4B` ALL PASS incl. `0.000000 mm³` dynamic jaw-vs-ES9051 `0°..38°`, Walk `24.66 mm` lift / `-40°..+40°` curl / `+5.84 mm` RC, Run `28.21 mm` lift / `-42°..+42°` curl / `+3.26 mm` RC, `4.02×` MG90S torque SF.
