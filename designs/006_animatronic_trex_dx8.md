# Design #006 — Hyper-Realistic Articulated Animatronic T-Rex (Spektrum DX8 Rig)

- **ID:** `006_animatronic_trex_dx8`
- **Category:** Articulated Animatronic Scale Models & Mechanical Desk Busts (`SHOULD #6`)
- **Version:** `v1.0` | **Stage:** `04_test_print` *(CAD & STLs Ready — physical coupon pending)* | **Print Status:** `UNTESTED`
- **Originality:** **`Copy Skeleton` + `Learn CAD Technique`** from Google Drive `3d prints photos` (`ref_ralph/teardowns/001_trex_drive_videos_teardown.md`) — **100% original parametric OpenSCAD geometry** (zero stolen STLs, zero movie logos).
- **CAD Source:** [`worker_ralph/cad/trex_animatronic_dx8.scad`](../worker_ralph/cad/trex_animatronic_dx8.scad)
- **Exported STLs:** `outputs/trex_plates/trex_01_coupon_varABC.stl` through `trex_06_pedestal_base.stl` + `metrics.json`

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
