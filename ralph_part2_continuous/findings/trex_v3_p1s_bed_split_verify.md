# T-Rex v3.1 P1S Bed-Fit, Split-Plane, Brim & Support-Interface Verification

- **Topic / Question:** Verify split-plane orientation, brim width, and White Support PLA interface plan so every T-Rex v3.1 STL in `outputs/trex_v3_organic/` prints cleanly on Bambu Lab P1S (`256×256×256 mm`, stock `0.4 mm` stainless nozzle, PLA Orange / PLA White / White Support PLA interface ONLY).
- **Verdict:** UPDATED
- **Novelty Score (0–5):** 4 *(Real `trimesh` audit caught 2 non-manifold STLs including `trex_v3_truss_stand.stl`, quantified exact overhang reductions of `3×–10×` from cardinal rotation, exposed 16+12 detached floating tooth solids, and identified a `0.0 mm²` bed-contact flaw on the rounded `neck_rib_sample` and `skull_upper`.)*
- **Decision Impact:**
  - **Envelope & Split Planes:** All **5 printable component STLs** fit individually inside the **`240×240×240 mm` safe bed margin** (`max dim = 180.0 mm` on `truss_stand`); **NO X/Y/Z split is required** for bed fit. **`trex_v3_assembled_showcase.stl`** (`358.6 × 130.0 × 206.8 mm`) exceeds even the `256 mm` hard ceiling by `102.6 mm` — showcase/reference only, **do NOT slice**.
  - **Optional Quality Split:** For `skull_upper` and `jaw_lower`, a **mid-sagittal (`Y = 0`) split plane** is recommended *only* if you want zero exterior support scarring; otherwise print rotated **snout/chin-down (`+X down`, `+90° Y`)** with an **`8–10 mm` outer brim** + **Tree (Slim)** supports.
  - **Brim Plan:** `truss_stand` = **none** (`23,400 mm²` flat base, optional `3 mm` anti-warp mouse-ears on corners); `chest_shroud` (`-X down`) = **`5 mm` outer brim**; `neck_rib_sample` (`+X down`, Z-sunk `0.5 mm` or flat-bottomed) = **`5 mm` outer brim**; `skull_upper` & `jaw_lower` (`+X down` unsplit) = **`8–10 mm` outer brim** (tiny `14–15 mm²` nose/chin contact + tall aspect ratio).
  - **White Support PLA Interface (AMS Slot 3 — interface ONLY, never structural):** Top/bottom Z-distance **`0 mm`**, **`2–3` interface layers**, **`0.2 mm` X/Y object-to-support gap**, Support/raft *base* = same structural PLA (Orange or White) to cut waste.
  - **AMS Flush Volume (Orange → White):** Set **`500–600 mm³`** minimum (`PRINTER_SPECS.md` / `PRINTING_RULES.md`) so white skull/bone surfaces do not bleed peach/salmon. Keep **top glass propped or door cracked** (`<35–40 °C`).

---

## 1. Real `trimesh` Audit of `outputs/trex_v3_organic/*.stl`

Density basis: **PLA `1.24 g/cm³`** (`3` perimeter walls × `0.42 mm = 1.26 mm` effective shell + `15%` or `20%` gyroid infill on remaining interior volume; solid mass shown for reference).

| STL File | Tris | Comps (WT) | Watertight / Non-Manifold | As-Exported BBox (`X×Y×Z mm`) | Fits `240³`? | Vol (`cm³`) | Area (`cm²`) | Solid PLA (`g`) | Est. 3w+15% / 20% (`g`) |
| :--- | ---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | :---: |
| `trex_v3_skull_upper.stl` | 51,348 | 17 (17) | **Yes** / 0 | `137.5 × 68.3 × 59.9` | Yes | 150.67 | 308.78 | 186.8 | **69.0 / 76.0** |
| `trex_v3_jaw_lower.stl` | 26,424 | 13 (13) | **Yes** / 0 | `123.3 × 71.3 × 29.1` | Yes | 62.27 | 150.10 | 77.2 | **31.5 / 34.2** |
| `trex_v3_chest_shroud.stl` | 47,404 | 1 (1) | **Yes** / 0 | `82.7 × 87.9 × 83.9` | Yes | 110.16 | 391.85 | 136.6 | **72.5 / 76.3** |
| `trex_v3_neck_rib_sample.stl` | 1,528 | 4 (4) | **Yes** / 0 | `7.8 × 74.8 × 64.8` | Yes | 12.02 | 75.90 | 14.9 | **12.3 / 12.5** |
| `trex_v3_truss_stand.stl` | 876 | 21 (21) | **No** / 8* | `180.0 × 130.0 × 95.0` | Yes | 206.97 | 703.84 | 256.6 | **132.0 / 139.3** |
| `trex_v3_assembled_showcase.stl` | 143,588 | 136 | **No** / 40 | `358.6 × 130.0 × 206.8` | **No** (`>256`) | 637.37 | 2256.27 | 790.3 | *N/A (ref only)* |

*\*All 21 sub-solids in `trex_v3_truss_stand.stl` are individually watertight (`0` open edges), but un-booleaned overlaps share `8` non-manifold pinch edges (max incidence `4`). Boolean-union before final v3.1 release (Bambu Studio's auto-repair handles simple overlaps, though explicit manifold union is required by `PRINTING_RULES.md` #1 & #23).*

**Total printable assembly mass estimate (5 STLs, excluding AMS purge/supports):** **`317.3 g` (15% gyroid) – `338.3 g` (20% gyroid)** before adding the remaining `8–10` neck ribs (`~98–125 g` extra at `~12.3 g`/rib).

---

## 2. Orientation, Bed-Contact & Overhang (`>45°` from Vertical) Comparison

Overhang `%` is area-weighted excluding faces lying on the build plate (`Z ≤ 0.20 mm`, `n_z < -0.95`).

| STL File | As-Exported Base (`≤0.2 mm`) | As-Exported OH `>45°` (Area / Face) | Optimal Cardinal Rotation | Rotated BBox (`X×Y×Z mm`) | Rotated Base (`≤0.2 mm`) | Rotated OH `>45°` (Area / `cm²`) | OH Reduction |
| :--- | ---: | :---: | :--- | :---: | ---: | :---: | :---: |
| `trex_v3_skull_upper.stl` | `0.0 mm²` | `24.68%` (`76.19 cm²`) / `22.35%` | **`+X down` (`+90° Y`)** | `59.9 × 68.3 × 137.5` | `15.0 mm²` | **`4.39%` (`13.57 cm²`)** | **5.6× less** |
| `trex_v3_jaw_lower.stl` | `23.9 mm²` | `23.18%` (`34.80 cm²`) / `21.90%` | **`+X down` (`+90° Y`)** | `29.1 × 71.3 × 123.3` | `13.9 mm²` | **`2.26%` (`3.39 cm²`)** | **10.2× less** |
| `trex_v3_chest_shroud.stl` | `37.6 mm²` | `18.88%` (`73.98 cm²`) / `18.35%` | **`-X down` (`-90° Y`)** | `83.9 × 87.9 × 82.7` | **`659.4 mm²`** | **`6.36%` (`24.91 cm²`)** | **3.0× less** |
| `trex_v3_neck_rib_sample.stl` | `0.0 mm²` | `13.89%` (`10.54 cm²`) / `12.57%` | **`+Y down` (`-90° X`)** *(or `+X down` flat w/ `-0.5 mm` sink)* | `7.8 × 64.8 × 74.8` *(flat: `64.8×74.8×7.8`)* | `0.0 mm²` *(flat `-0.5 mm`: `526.7 mm²`)* | `11.08%` (`8.41 cm²`) *(flat: `23.66%`)* | Best flat w/ chamfer |
| `trex_v3_truss_stand.stl` | **`23,400.0 mm²`** | **`1.17%` (`8.20 cm²`)** / `17.35%` | **As-exported (`-Z down`)** | `180.0 × 130.0 × 95.0` | **`23,400.0 mm²`** | **`1.17%` (`8.20 cm²`)** | Already optimal |

---

## 3. Specific Geometry & Slicer Traps Found

1. **Detached Tooth Components (Do NOT auto-split to objects):**
   - `trex_v3_skull_upper.stl`: `1` main skull (`149.68 cm³`) + **`16` separate watertight tooth solids** (`0.99 cm³` total).
   - `trex_v3_jaw_lower.stl`: `1` main jaw (`61.91 cm³`) + **`12` separate watertight tooth solids** (`0.36 cm³` total).
   - Boolean-merge teeth into skull/jaw in v3.1 (or keep them grouped inside `.3MF` as a single part) so Bambu Studio does not drop or rearrange teeth onto the build plate.
2. **Zero Flat-Bed Contact on Rounded `neck_rib_sample.stl`:**
   - The rib's filleted oval ring (`7.8 mm` thick) touches the bed at a single knife-edge (`0.0 mm²` within `0.2 mm`). Either add a **`0.5–1.0 mm` flat bottom land** in v3.1 CAD (instant **`526.7–807.0 mm²`** contact area when laid flat `+X down`) or sink `-0.5 mm` in Bambu Studio.
   - Internal cross-spokes are `4.8 mm` thick vs `7.8 mm` outer ring, leaving a `1.5 mm` underside step — use **White Support PLA interface** or center them flush with the flat bottom face for zero-support printing.
3. **High Aspect Ratio on Unsplit `+X down` Skull & Jaw:**
   - Rotating `skull_upper` / `jaw_lower` snout/chin-down drops `>45°` overhang area drastically (`4.39%` / `2.26%`), but leaves only **`13.9–15.0 mm²`** bed contact supporting a `123–138 mm` tall print. Always use an **`8–10 mm` outer brim** + **Tree (Slim)** supports touching build plate only — **or** apply a **mid-sagittal (`Y = 0`) split** with `2×` keyed dowel pegs (`0.20 mm` clearance) so both halves lie flat on the textured PEI sheet.
4. **Chest Shroud Orientation Win:**
   - Flipping `chest_shroud` **`-X down` (`-90° Y`)** boosts bed contact **`17.5×`** (`37.6 → 659.4 mm²`) and cuts `>45°` overhangs **`3×`** (`18.88% → 6.36%`). Also pair with the widened rear hatch (`X = -38`) noted in `trex_v3_servo_mounts_discover.md` so DS3218MG/MG996R drop straight in.
5. **Recommended Plate Plan (Bambu Studio `.3MF`):**
   - **Plate 1 (PLA White + White Support PLA interface):** `skull_upper` + `jaw_lower` *(print snout/chin-down w/ `10 mm` brim + Tree Slim, OR `Y=0` split halves flat w/ `5 mm` brim)* — `0.12–0.16 mm` variable layer height, 3–4 walls, `15–20%` gyroid.
   - **Plate 2 (PLA Orange):** `truss_stand` (as-exported, 4–5 walls, `20%` gyroid, no supports needed except optional minor arch bridge) — `132–139 g`.
   - **Plate 3 (PLA Orange + White Support PLA interface):** `chest_shroud` (`-X down`, `5 mm` brim, 4 walls, `20%` gyroid) + batch of `neck_rib_sample` (`+X down` flat w/ `-0.5 mm` sink, `5 mm` brim).
   - **AMS Color Separation:** Keeping White bones and Orange chassis on **separate plates** eliminates hundreds of unnecessary Orange→White tool swaps; only run `500–600 mm³` flush volume if combining Orange + White accents on a single plate.
