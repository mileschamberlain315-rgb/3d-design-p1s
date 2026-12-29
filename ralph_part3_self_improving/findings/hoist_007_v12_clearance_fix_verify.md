# SPEC v003 Verification — Design #007 `v1.2`: Pairwise Joint Clearance Fixes

- **Topic / Question:** Fix all 4 pairwise assembly joint interferences caught in Wave 4 (`hoist_007_dfm_check_verify.md`) on `#007` 1/10 RC Scale Articulated Engine Hoist (`worker_ralph/cad/007_rc_engine_hoist.py`), rebuild `outputs/007_rc_engine_hoist/`, verify 100% P1S DFM pass + raycast-OPEN M3 bores + zero pairwise collisions across `0°–32°` boom articulation + positive `ROCK SOLID` 150 g 1/10 RC V8 motor stability margin.
- **Verdict:** `PASS` — **ALL 4/4 interferences eliminated (`1,285.99 mm³` total -> `0.0000 mm³` across all 120 pairs × 5 boom angles)**, **3/3 printable plates 100.0% `[GATE:CAD_DFM_ASSERT]` PASS**, **20/20 unique M3 bores raycast-OPEN**, and **`ROCK SOLID`** unloaded & loaded with a simulated **150 g 1/10 RC V8 motor**.
- **Print Status:** `UNTESTED` *(print `007_hoist_coupon_varABC.stl` first to lock `varA/B/C` telescopic jib clearance)*

---

## 1. Before / After Pairwise `manifold3d` Collision Matrix (All 120 Pairs)

| Joint Pair | `v1.1` Overlap (`mm³`) | `v1.2` Overlap (`mm³`) at `0° / 8° / 16° / 24° / 32°` | Root Cause & CAD Fix Applied (`007_rc_engine_hoist.py`) |
| :--- | ---: | ---: | :--- |
| **`mast <-> boom`** | `898.914` | **`0.0000`** *(all 5 angles)* | Shortened mast post `146.0 -> 136.0 mm` (`yoke_shoulder` `132..142 -> 128..136 mm`), extended double-shear yoke cheeks `132..158 mm` -> `>= 2.69 mm` boom heel clearance through `0°–45°`. |
| **`jib <-> hook`** | `335.324` | **`0.0000`** *(all 5 angles)* | Converted inner jib (`99 mm`) tip into a **print-flat double-shear slotted clevis fork** (`6.2 mm` wide slot opening along `Z_print` for `5.5 mm` J-hook eye = `0.35 mm`/side, `1.9 mm` cheeks, horizontal M3 bore along `Y`), zero overhangs, coaxial hook seating at `p_jib_tip`. |
| **`boom <-> piston`** | `38.521` | **`0.0000`** *(all 5 angles)* | Extended boom ram upper clevis ears (`z_p` bore `21.0 -> 24.5 mm`, `8.5 mm` below boom underside) and rounded piston eye end (`r = 5.5 mm` cylinder) -> `>= 3.00 mm` underside clearance. |
| **`mast <-> ram_cyl`** | `13.229` | **`0.0000`** *(all 5 angles)* | Shifted mast lower ram clevis bore forward (`z_p` `21.0 -> 23.5 mm`, ear height `16.0 mm` at `z_p=20.5`) AND widened lower clevis inner gap `13.6 -> 14.8 mm` (`ram_pad` `21.6 mm`, ears `Y = ±9.1 mm`) to clear the `r = 7.0 mm` cylinder body (`0.40 mm`/side). |
| **Other 116 Pairs** | `0.000` | **`0.0000`** *(all 5 angles)* | No regressions across legs, casters, wheels, or jib/boom channel. |

- **Total Interference:** `1,285.988 mm³` (`v1.1`) → **`0.0000 mm³` (`v1.2`)** at **`0.0°`, `8.0°`, `16.0°`, `24.0°`, and `32.0°`**.
- **Hydraulic Ram Stroke Engagement Check (`56.0 mm` cylinder bore depth):**
  - `0.0°`: pin-to-pin `84.12 mm`, piston overlap in cyl **`44.88 mm`** (`11.1 mm` headroom before bottoming)
  - `8.0°`: pin-to-pin `90.67 mm`, piston overlap **`38.33 mm`**
  - `16.0°` (showcase): pin-to-pin `97.13 mm`, piston overlap **`31.87 mm`**
  - `24.0°`: pin-to-pin `103.40 mm`, piston overlap **`25.60 mm`**
  - `32.0°`: pin-to-pin `109.39 mm`, piston overlap **`19.61 mm`** (stays well engaged)

---

## 2. `[GATE:CAD_DFM_ASSERT]` — Live `product_studio/app/dfm_engine.py` & `physics_engine.py` Audit

| STL File | Role | Watertight / Winding / Voids | Comps (Float) | BBox (mm) (`<=240`) | Bed Contact (Plate / Min Part) | Overhangs (`>45°` / `>60°`) | Mass / Time / Cost (`physics_engine`) | DFM Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `007_hoist_coupon_varABC.stl` | Printable (PLA White) | `True / True / 0` | `2` (`0`) | `78.0 × 51.0 × 18.0` ✓ | `2,541.3 / 100.0 mm²` ✓ | `0.00% / 0.00%` ✓ | `18.99 g` (`1.13 h`, `$0.38`) | **100.0% PASS** |
| `007_hoist_frame_and_legs.stl` | Printable (PLA Orange) | `True / True / 0` | `7` (`0`) | `195.25 × 180.8 × 28.5` ✓ | `9,540.6 / 184.9 mm²` ✓ | `0.89% / 0.51%` ✓ | `79.80 g` (`4.55 h`, `$1.60`) | **100.0% PASS** |
| `007_hoist_boom_and_ram.stl` | Printable (PLA Orange + White) | `True / True / 0` | `9` (`0`) | `178.0 × 69.26 × 30.0` ✓ | `4,710.2 / 166.1 mm²` ✓ | `7.19% / 6.33%` ✓ | `42.38 g` (`2.48 h`, `$0.85`) | **100.0% PASS** |
| `007_hoist_assembled_preview.stl` | Showcase Only (16 parts) | `True / True / 0` | `16` *(rig)* | `172.99 × 127.14 × 222.16` ✓ | `51.2 mm²` *(4 curved tires)* | `15.98% / 14.32%` | `122.18 g` (`7.68 h`, `$2.44`) | **Showcase OK** |

- Printable plate total (`physics_engine`): **`122.18 g`** hoist (`141.17 g` incl. coupon), **`8.16 h`** P1S print time, **`$2.83`** filament.
- Bed stability grades (`physics_engine`): Coupon **`ROCK SOLID`** (`+19.83 mm`, `70.3°`), Frame & Legs **`ROCK SOLID`** (`+65.12 mm`, `83.3°`), Boom & Ram **`ROCK SOLID`** (`+22.95 mm`, `73.6°`).

---

## 3. Raycast Through-Bore Audit (`dfm_engine.raycast_through_bore`)

- **Result: `20 / 20` unique M3/pivot bores OPEN (`hit_count: 0`, `is_open_through_bore: True`)**, including all modified joints:
  - `mast`: boom pivot (`Y`), ram lower pivot at `z_p=23.5` (`Y`), leg bosses L/R (`Y`) — all OPEN.
  - `leg`: folding pivot (`Y`), front caster vent (`Z`) — all OPEN.
  - `yoke`: wheel axle (`Y`) — OPEN.
  - `boom`: rear pivot (`Y`), ram upper pivot at `z_p=24.5` (`Y`), jib locks 1/2/3 (`Y`) — all OPEN.
  - `jib`: locks 1/2/3 (`Y`), **new slotted clevis hook bore at `(92.0, 0.0, 5.0)` (`Y`)** — all OPEN.
  - `ram_cyl`: base lug (`Z`), `piston`: rounded eye (`Z`), `hook`: eye (`Z`), `wheel`: axle (`Z`) — all OPEN.

---

## 4. `[GATE:PHYSICS_STABILITY]` — Unloaded & Loaded **150 g 1/10 RC V8 Motor** Stability (`v1.2`)

- **Support Polygon:** `17,212.5 mm²` (`8` convex hull vertices, front `+X` edge at `Y=0` is `162.66 mm`).
- **Unloaded Hoist (`122.18 g` PLA):** CoM = `[52.51, 0.01, 76.42] mm`, margin **`+51.05 mm`**, tipping angle **`33.8°`**, grade **`ROCK SOLID`**.

| Jib Lock Position & Boom Angle | Hook `X` (mm) | Combined CoM `[X, Y, Z]` (mm) | Tipping Margin (mm) | Front `+X` Clearance (mm) | Min Tipping Angle | Verdict | Max Safe Payload |
| :--- | ---: | :--- | ---: | ---: | ---: | :--- | ---: |
| **`2T` Retracted** (`16°`) | `126.20` | `[93.12, 0.00, 89.97]` | **`+52.04 mm`** | `+69.54 mm` | **`30.0°`** | **`ROCK SOLID`** | Unlimited *(inside hull)* |
| **`1T` Middle — Preview** (`16°`) | `156.96` | `[110.07, 0.00, 89.97]` | **`+50.78 mm`** | `+52.59 mm` | **`29.4°`** | **`ROCK SOLID`** | Unlimited *(inside hull)* |
| **`1T` Horizontal** (`0°`) | `163.00` | `[113.40, 0.00, 89.97]` | **`+49.26 mm`** | `+49.26 mm` | **`28.7°`** | **`ROCK SOLID`** | `>39 kg` *(near edge)* |
| **`0.5T` Max Extended** (`16°`) | `187.72` | `[127.02, 0.00, 89.97]` | **`+35.64 mm`** | `+35.64 mm` | **`21.6°`** | **`ROCK SOLID`** | **`537 g`** (`3.58×` SF) |
| **`0.5T` Max Extended** (`0°`) | `195.00` | `[131.04, 0.00, 89.97]` | **`+31.63 mm`** | `+31.62 mm` | **`19.4°`** | **`ROCK SOLID`** | **`416 g`** (`2.77×` SF) |

---

## 5. Rendered Preview Artifacts Updated
- `outputs/007_rc_engine_hoist/007_hoist_multi_angle_sheet.png` (`43,041 bytes`, visually inspected — crisp clearances & slotted jib clevis fork visible in Front 3/4 view)
- `product_studio/uploads/hoist_007_v1_2_render.png` (`43,041 bytes`)
- `product_studio/uploads/hoist_007_v1_1_render.png` (`43,041 bytes`, updated cleanly)
