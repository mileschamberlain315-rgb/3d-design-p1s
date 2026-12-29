# Part 3 Self-Improving Ralph — Trimesh DFM Verification (`nimble_beacon_87`, `SPEC v001`, `trimesh_dfm`)

- **Topic / Question:** `trex_v3_watertight_check` — Real Python `trimesh` + `shapely` DFM audit across ALL 17 printable STLs (`5` in `outputs/trex_v3_2_organic/` + `12` in `outputs/trex_v4_walker/`) for Bambu Lab P1S (`<=240 mm` safe margin, stock `0.4 mm` stainless nozzle).
- **Verdict:** `UPDATED` (Overall Print Readiness: **FAIL — DO NOT SLICE `v4.1` OR `v3.2` AS-IS**; `17/17` pass raw `is_watertight` and `<=240 mm` bbox, but **4 `v4.1` plates have catastrophic disconnected/floating or sealed-bore geometry**, **3 `v3.2` plates have un-unioned overlapping shells**, **8 plates have `<=40 mm²` flat bed contact**, and **all skulls/jaws/claws taper to `0.00 mm` cone apices**).
- **Usefulness Score (0–5):** `5`
- **Good Finds (`hits`):** `9` high-impact, verified geometric DFM defects directly blocking successful P1S prints.
- **Decision Impact:** Proves `metrics.json` / `audit_all_stls.py` (`is_watertight` + `bbox <= 240 mm`) creates a dangerous false-green signal. Establishes the exact `v4.2` CAD repair checklist before any filament is burned on the P1S.

---

## Executive Summary (17/17 Printable STLs Audited)

| Metric | `trex_v3_2_organic` (5 STLs) | `trex_v4_walker` (12 STLs) | Combined (17 STLs) | Status |
| :--- | :---: | :---: | :---: | :--- |
| `is_watertight` & `is_winding_consistent` | `5/5` (`0` boundary / `0` non-manifold edges) | `12/12` (`0` boundary / `0` non-manifold edges) | `17/17` | **PASS (misleading alone!)** |
| Safe P1S Bed Margin (`<=240 mm` all axes) | `5/5` (max `184.0 mm`) | `12/12` (max `203.5 mm`) | `17/17` | **PASS** |
| True Single/Expected Connected Components (No Floating/Detached Sub-shells) | `2/5` (`skull`, `jaw`, `neck_rib` un-unioned) | `8/12` (`jaw`, `neck_pack`, `torso_ribs`, `thighs` broken!) | `10/17` | **FAIL (CRITICAL)** |
| Safe Flat Bed Contact (`>=100 mm²` flat at `Z <= min_z + 0.25 mm`, all parts grounded) | `1/5` (`truss_stand` only) | `4/12` (`coupon`, `chassis`, `feet`, `tail`; `shins` 1/2 flat) | `5/17` | **FAIL (CRITICAL)** |
| Low Overhang Risk (`>45°` `< 10%` of surface, excl. bed) | `1/5` (`truss_stand`: `0.7%`) | `3/12` (`coupon`: `0.8%`, `feet`: `1.9%`, `chassis`: `9.9%`*) | `4/17` | **WARN — Needs Tree Supports / Re-orientation** |
| `0.4 mm` Nozzle Safe (No `< 0.45 mm` tooth/claw tips or knife edges) | `1/5` (`truss_stand` only) | `2/12` (`coupon`, `chassis` only; `feet` rear hallux & `tail` crest thin) | `3/17` | **FAIL — Blunted Tips Required** |

*\*`v4_04_chassis_core` has `9.9%` `>45°` overhang overall, but `9.3%` (`84.3 cm²`) are flat `90°` horizontal internal ceilings (`nz < -0.98`) requiring support/bridging.*

---

## Exact Per-Plate DFM Table

### Part A — `outputs/trex_v3_2_organic/` (5 Printable STLs)

| STL File | WT / WC | Comp (Exp / Actual / Float / Ovlp) | BBox `X×Y×Z` (mm) | `<=240` | Bed Flat `<=0.25` (mm²) | Slice `0.25` / `0.50` (mm²) | `>45°` OH (`>60°` / `>80°`) | Min Feature / Tip (`0.4 mm` Nozzle) | Print Risk & Immediate Flag |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `trex_v3_2_skull_upper.stl` | `T/T` | `1 / 23 / 21 / 22` | `140.5 × 87.7 × 61.0` | `PASS` | **`0.3`** (`0.0%`) | `0.7` / `1.0` | **`24.3%`** (`18.5%` / `9.9%`) | **20 cone apices `0.00 mm`** (`0.27 mm` @ `z+0.1`; D-premax `0.44 mm` ring) | **CRITICAL:** Balances on 2 tooth tips (`0.7 mm²`); un-unioned teeth/clevises (`concatenate`); heavy overhangs. |
| `trex_v3_2_jaw_lower.stl` | `T/T` | `1 / 17 / 16 / 16` | `122.8 × 85.5 × 29.3` | `PASS` | **`26.9`** (`0.3%`) | `49.9` / `123.0` | **`22.7%`** (`13.8%` / `4.1%`) | **14 cone apices `0.00 mm`** (`0.08–0.14 mm` slices near tips) | **FAIL:** Un-unioned teeth/clevises (`concatenate`); curved chin point-contact needs `-0.5 mm` sink + brim. |
| `trex_v3_2_chest_shroud.stl` | `T/T` | `1 / 1 / 0 / 0` | `71.8 × 93.9 × 89.9` | `PASS` | **`59.1`** (`0.9%`) | `77.9` / `155.8` | **`21.0%`** (`11.1%` / `1.3%`) | Collar feather edge `XYMin=0.25 mm` (`X=28.2`); Z-wall `>=6.0 mm` | **WARN:** Tall (`89.9 mm`) on tiny curved belly contact (`59.1 mm²`); needs `-0.5 mm` sink (or print on rear hatch `X=-38` flat cut!) + tree supports. |
| `trex_v3_2_truss_stand.stl` | `T/T` | `1 / 1 / 0 / 0` | `184.0 × 134.0 × 95.0` | `PASS` | **`24,656.0`** (`100%`) | `24,656` / `24,656` | **`0.7%`** (`0.0%` / `0.0%`) | Min strut/wall **`3.00 mm`** (`0` sub-`0.85 mm` islands) | **PASS (GOLD STANDARD):** `manifold3d` unioned, 100% flat base, zero severe overhangs. |
| `trex_v3_2_neck_rib_sample.stl` | `T/T` | `1 / 4 / 3 / 6` | `8.1 × 77.0 × 67.0` | `PASS` | **`0.0`** (`0.0%`) | `11.6` / `36.2` | `13.9%` (`8.3%` / `4.8%`) | Sharp spoke/ring intersection sliver `0.37 mm` @ `z=6.4 mm` | **FAIL:** Standing **vertically on curved edge** (`X=8.1 mm`, `Z=67 mm`); un-unioned (`concatenate`); rotate `90°` around Y to lay flat (`Z=8.1 mm`) + `-0.5 mm` sink! |

### Part B — `outputs/trex_v4_walker/` (12 Printable STLs)

| STL File | WT / WC | Comp (Exp / Actual / Float / Ovlp) | BBox `X×Y×Z` (mm) | `<=240` | Bed Flat `<=0.25` (mm²) | Slice `0.25` / `0.50` (mm²) | `>45°` OH (`>60°` / `>80°`) | Min Feature / Tip (`0.4 mm` Nozzle) | Print Risk & Immediate Flag |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `trex_v4_00_coupon_varABC.stl` | `T/T` | `1 / 1 / 0 / 0` | `96.0 × 36.0 × 18.0` | `PASS` | **`3,456.0`** (`100%`) | `3,456` / `3,456` | **`0.8%`** (`0.5%` / `0.0%`) | Min wall **`3.27 mm`** (`0` sub-`0.85 mm` islands) | **PASS (PRINT FIRST):** Clean calibration plate, ready for P1S. |
| `trex_v4_01_skull_upper.stl` | `T/T` | `1 / 1 / 0 / 0` | `115.2 × 68.8 × 50.1` | `PASS` | **`0.0`** (`0.0%`) | **`0.5`** / `0.9` | **`24.0%`** (`18.3%` / `9.8%`) | **16 cone apices `0.00 mm`** (`0.04–0.22 mm` slices; D-premax `0.44 mm` ring) | **CRITICAL:** Rests on 2 pointed tooth tips (`0.5 mm²`); `100%` knock-over risk. Needs re-orientation + blunted tips + tree supports. |
| `trex_v4_02_jaw_lower.stl` | `T/T` | `1 /` **`2 / 1`** `/ 1` | `98.4 × 67.4 × 25.9` | `PASS` | **`38.3`** (`0.6%`) | `53.2` / `129.4` | **`21.9%`** (`12.4%` / `3.2%`) | **12 cone apices `0.00 mm`** (`0.035–0.14 mm` slices) | **CRITICAL (BROKEN CAD):** `MG90S` pushrod horn (`14×4×10 mm`) **floats `11.77 mm` in mid-air** (`11.58 mm` 3D air gap inside hollow throat!). Also low curved bed contact. |
| `trex_v4_03_neck_pack.stl` | `T/T` | `3 /` **`6 / 3`** `/ 3` | `68.0 × 127.0 × 67.8` | `PASS` | **`0.0`** (`0.0%`) | `144.2` / `288.3` | **`16.9%`** (`12.6%` / `8.2%`) | Thin sliver `0.15 mm` @ `z=27.9` (angled dorsal crest edge) | **CRITICAL (BROKEN CAD):** All **3 inner gimbal cores (`30×18×18 mm`) float `16.5–20.0 mm` in mid-air** (`6.55–10.46 mm` radial air gap inside hollow elliptical rings — zero spokes!). Also standing upright on curved rim (`0 mm²` flat). |
| `trex_v4_04_chassis_core.stl` | `T/T` | `1 / 1 / 0 / 0` | `171.0 × 82.0 × 73.0` | `PASS` | **`9,792.0`** (`69.8%`) | `9,792` / `9,792` | `9.9%` (`9.6%` / **`9.3%`**) | Min wall **`2.96 mm`** (`0` sub-`0.85 mm` islands) | **WARN (SUPPORT NEEDED):** Rock-solid bed & walls, but `84.3 cm²` (`9.3%`) are flat `90°` internal pocket ceilings (`Z=10..61 mm`) needing normal/tree supports. |
| `trex_v4_05_torso_ribs_L_R.stl` | `T/T` | `2 /` **`19 / 8`** `/ 8` | `139.6 × 203.5 × 66.5` | `PASS` | `945.0` (`3.3%`, **spine plates only!**) | `950.2` / `966.7` | **`15.3%`** (`9.4%` / `5.2%`) | Knife-edge strut bevels `0.003–0.07 mm` | **CRITICAL (SHATTERED CAD):** **19 separate pieces!** 9 dorsal spine plates sit at `Z=0` while the **entire Left rib cage (`35.6 cm³`) floats `24.65 mm` in mid-air** (`0.86 mm` 3D gap) AND **8 mid-flank ribs** (4/side) float detached (`0.88–4.81 mm` gaps) from rails! |
| `trex_v4_06_forearms_pair.stl` | `T/T` | `2 / 2 / 0 / 0` | `88.1 × 26.7 × 14.0` | `PASS` | **`0.3`** (`0.01%`) | **`4.0`** / `11.2` | **`21.0%`** (`16.5%` / `11.4%`) | **4 claw apices `0.00 mm`** (`0.001 mm` slice @ `z=0.2`; ring `0.70 mm`) | **FAIL:** Point contact (`0.3 mm²` / `0.0 mm²` per arm) on curved forearm tubes + razor claw tips; needs flat back-side cut or `-0.5 mm` sink + brim + tree supports. |
| `trex_v4_07_thighs_pair.stl` | `T/T` | `2 /` **`4 / 2`** `/ 2` | `147.3 × 87.0 × 40.0` | `PASS` | **`0.0`** (`0.0%`) | **`6.8`** / **`1,245.6`** | **`23.1%`** (`20.6%` / **`17.6%`**) | `0.64 mm` contact crest @ `z=0.1`; walls `>=3.96 mm` | **CRITICAL (SEALED BORE + ZERO BED):** 4-bar linkage M3 bore cutter (`28 mm` tall) is shorter than `35.3 mm` thigh width → **sealed blind internal tube** (`comp[1],[3]`, inverted by `fix_normals()`!). Also femur protrudes **`0.50 mm`** past flat armor face (`6.8 mm²` → **`1,245.6 mm²`** at `-0.5 mm` sink!). |
| `trex_v4_08_shins_linkages.stl` | `T/T` | `4 / 4 / 0 / 0` | `155.2 × 83.3 × 24.7` | `PASS` | `1,342.3` (`10.4%`) *(1 shin=`0.0`!)* | `1,349` / `1,372` | **`17.1%`** (`16.2%` / `12.4%`) | Thin chamfer sliver `0.78 mm` @ `z=24.6`; linkage walls `>=3.0 mm` | **FAIL (MIRROR BUG):** Linkages (`598.7 mm²` ea) & `shin_r` (`144.8 mm²`) sit flat, but `shin_l` (`comp[0]`) is **flipped upside-down** (`bottom_flat=0.0 mm²`, `top_flat=144.8 mm²`) because both shins used the same `+90°` X-rotation! |
| `trex_v4_09_ankles_pair.stl` | `T/T` | `2 / 2 / 0 / 0` | `98.4 × 48.0 × 26.5` | `PASS` | **`0.0`** (`0.0%`) | **`9.9`** / `32.8` | **`16.2%`** (`10.6%` / `8.1%`) | `0.76 mm` tangent contact @ `z=0.1`; walls `>=3.3 mm` | **FAIL:** Both ankles sit on tangent cylinder edges (`0.0 mm²` flat, `5.0 mm²` each at `0.25 mm`); need flat side land / `-0.5 mm` sink + brim + supports. |
| `trex_v4_10_feet_pair.stl` | `T/T` | `2 / 2 / 0 / 0` | `193.1 × 49.0 × 27.1` | `PASS` | **`4,461.2`** (`47.2%`) | `4,479` / `4,521` | **`1.9%`** (`1.1%` / `0.1%`) | **2 rear hallux claw apices `0.00 mm`** (`0.72 mm` near tip; front claws trimmed cleanly flat by `Z=0` cut) | **PASS (WITH MINOR BLUNT FIX):** Excellent `Z=0` razor-flat sole (`2,231 mm²`/foot) and tiny `1.9%` overhang; just blunt the 2 rear hallux tips. |
| `trex_v4_11_tail_segments.stl` | `T/T` | `10 / 10 / 0 / 0` | `171.7 × 88.9 × 50.9` | `PASS` | **`929.0`** (`6.1%`, all 10 grounded: `33.6–187.1 mm²`) | `929.0` / `929.0` | `11.2%` (`11.2%` / **`9.2%`**) | Angled dorsal crest top `0.26 mm` @ `z=43.9`; tip clevis ear `2.6 mm` thick with `1.35 mm` M3 bore end-wall | **WARN:** All 10 segments sit flat on keels, but overhanging horizontal tongues & double-shear clevis ears create `45.3 cm²` (`9.2%`) `90°` ceilings needing supports, and tip clevis end-wall (`1.35 mm`) is fragile under M3 tension. |

---

## Deep-Dive Root Causes (Verified Against CAD Source)

1. **False-Green Audit Blind Spot (`is_watertight == True` hides floating & inverted shells):**
   - `trimesh.Trimesh.is_watertight` returns `True` even when a mesh consists of 19 disconnected floating solids (`v4_05`), 23 overlapping un-unioned shells (`v3_2_skull`), or an inverted internal blind cavity (`v4_07`).
   - Additionally, calling `m.fix_normals()` inside `b_diff()` (`build_trex_v4_walker.py:76`) flips the winding of any fully enclosed internal void to outward-facing, turning a failed through-bore into a positive-volume nested shell.
2. **Floating Structural Sub-Assemblies in `v4.1` (3 Show-Stoppers):**
   - **`v4_02_jaw_lower` (`build_trex_v4_walker.py:323`):** `mk_box((14, 4.0, 10), center=(-7, 0, 1))` sits on the midline `Y=0` inside the hollow throat (`-sd_ellipsoid(..., 37, 10.8, 15)`), leaving an **`11.58 mm` 3D air gap** to the mandible rami.
   - **`v4_03_neck_pack` (`build_trex_v4_walker.py:348–361`):** Inner core (`18×18 mm`, `Y,Z ∈ [-9, +9]`) sits inside a hollow elliptical ring (`inner ry=24.5..20.0 mm`, `rz=22.5..19.0 mm`) with **zero radial struts**, creating `6.55–10.46 mm` air gaps on all 3 collars.
   - **`v4_05_torso_ribs_L_R` (`build_trex_v4_walker.py:421–450`):** Two compounding bugs: (a) dorsal spine plates (`width=24 mm`, `Y ∈ [-12, +12]`) stop `2 mm` short of rib top endpoints (`p_top` at `Y=±14 mm`, `0.86 mm` 3D gap after tube radius), detaching all 9 dorsal plates from `rib_l` so `rib_l` floats `24.65 mm` above the bed; (b) mid-flank ribs (`rx ∈ [-38, +6]`) have `z_bot = max(z_bot, 2.0)` (thigh wheel-well) and arched `z_top = 31 + 17.5*arch` rising above the `Z=24` upper rail, leaving **4 ribs per side** completely disconnected (`0.88–4.81 mm` gaps)!
3. **Sealed Blind Linkage Bore & `0.50 mm` Bed Stand-Off on `v4_07_thighs_pair` (`build_trex_v4_walker.py:490–505`):**
   - The `mk_cyl(1.75, 28.0)` cutter (`Y ∈ [-14, +14]`) is shorter than the combined femur (`r≈15.8 mm`) + outer armor plates (`Y=+19.5 mm`) width of `~35.3 mm`, so the 4-bar linkage hole never exits either side!
   - Femur strut `r1=20.0 mm` protrudes `0.50 mm` beyond the flat outer thigh armor plate (`Y = 16.0 + 3.5 = 19.5 mm`), reducing bed contact from **`1,245.6 mm²` to `0.0 mm²`**!
4. **Mirror-Part Orientation Bug on `v4_08_shins_linkages` (`build_trex_v4_walker.py:842`):**
   - Both `shin_l` (`side=+1.0`) and `shin_r` (`side=-1.0`) receive `+90°` X rotation (`rot_flat_y`), putting `shin_r`'s flat face on the bed (`144.8 mm²`) and `shin_l`'s flat face on the ceiling (`0.0 mm²` bed contact).
5. **Razor Cone-Apex Teeth & Claws (`0.4 mm` Nozzle Failure):**
   - Both `make_curved_tooth` (`build_trex_v3_2_organic.py:89–101`) and `mk_claw_or_tooth` (`build_trex_v4_walker.py:149–159`) set the last ring to `r=0.35 mm` (squashed to `0.44 mm` minor width when `d_section=True`) and then cap it with a **single zero-width tip vertex** (`length * 1.02–1.03`), producing `0.035–0.27 mm` cross-sections that fail to slice cleanly or snap off during support removal.

---

## Concrete CAD Fixes for `v4.2` (Actionable Checklist — Do Not Edit Until `v4.2` Build)

1. **`build_v4_jaw_lower` (Fix floating `MG90S` horn + bed contact):**
   - Add a **transverse rear crossbar bridge** (`mk_box((10, 50*w_scale, 7), center=(-4, 0, 1))`) joining the `MG90S` horn (`center=(-7, 0, 1)`) solidly into both rear mandibular rami (`Y=±25*w_scale`).
   - Add a `-0.8 mm` bottom flat trim (or flat chin/ramus print pad) so `BedFlat >= 200 mm²` without losing mandibular silhouette.
2. **`build_v4_neck_segment` (Connect floating cores + lay collars flat):**
   - Add **4 radial structural spokes** (`mk_box((10.0, 5.0, rz*2.0 - 2.0))` and `mk_box((10.0, ry*2.0 - 2.0, 5.0))`) linking `core` directly into `ring`, verified to yield `len(split) == 1` per collar.
   - Rotate neck collars `90°` around Y before `pack_row()` so their flat `12 mm` axial collar face sits squarely on `Z=0` (`BedFlat > 1,500 mm²`, eliminating vertical overhangs!).
3. **`build_v4_torso_rib_armor` (Unify spine plates & detached mid-ribs):**
   - Widen dorsal spine plates to `Y = 32 mm` (`Y ∈ [-16, +16]`) OR pull `p_top` inward to `Y = side * 10.0` AND add a continuous **dorsal spine beam** (`mk_box((136, 16, 8), center=(0, 0, 42))` curved along `z_top`) so all 9 dorsal plates weld monolithically to `rib_l`.
   - Extend an arched **upper rib spine rail** following `z_top(rx) - 4` and a **wheel-well arch rail** following `z_bot(rx) + 4` across `rx ∈ [-62, +62]` so every single rib intersects at least two continuous rails (`len(split) == 2` for `L + R`, `0` floating shells!).
   - Export `rib_l` with `-90°` X-rot and `rib_r` with `+90°` X-rot (or trim a flat mounting flange on `Z=0`) so both halves sit flat on their inner mounting rails.
4. **`build_v4_thigh` (Open sealed M3 bore + unlock `1,246 mm²` bed contact):**
   - Increase linkage bore cutter length from `28.0 mm` → **`48.0 mm`** (`mk_cyl(1.75, 48.0, ...)`) and remove blind `m.fix_normals()` inversion (use `manifold3d` output directly or assert `len(split) == 1`).
   - Increase outer armor plate `Y` center from `side * 16.0` → **`side * 17.0`** (reaching `Y = 20.5 mm`, `0.5 mm` proud of the `r=20 mm` femur!) AND rotate `thigh_l` by `-90°` X vs `thigh_r` by `+90°` X so **both** thighs rest flat on their outer armor plate (`BedFlat >= 2,400 mm²` total, `0` point contact!).
5. **`build_v4_shin` (Fix mirror rotation on `v4_08_shins_linkages`):**
   - Apply `rot_flat_y_neg = rotation_matrix(-math.pi/2, [1, 0, 0])` to `shin_l` and `+math.pi/2` to `shin_r` (matching their mirrored `side` faces), giving **both** shins `144.8 mm²` flat bed contact (or add a flat outer calf armor face flush at `Y = ±11.5 mm` for `>500 mm²` bed contact each).
6. **`build_v4_skull_upper` & `v3.2` Skull (Stop balancing on tooth tips!):**
   - Print **upside-down (dorsal cranial plates / flat brow plane down)** OR split along a horizontal palate datum with alignment pins, AND add a flat `2 mm` print pad on the dorsal crest so `BedFlat >= 600 mm²` and teeth print **pointing UP** (zero tooth-tip bed contact, drastically reduced overhangs).
   - For `v3.2` (`skull`, `jaw`, `neck_rib`), replace `trimesh.util.concatenate` with `trimesh.boolean.union(..., engine="manifold")` and rotate `neck_rib_sample` `90°` around Y.
7. **`mk_claw_or_tooth` / `make_curved_tooth` (`0.4 mm` Nozzle Safe Blunted Tips):**
   - Raise tip ring radius from `r = 0.35 mm` → **`r = 0.55 mm`** (`Ø1.10 mm`, and clamp `d_section` lingual flatten `ca >= -0.65` at tip so minor width `>= 0.90 mm` = 2 full `0.42 mm` perimeters!).
   - Replace the zero-width cone apex (`length * 1.03`) with a **flat cap or rounded hemispherical dome** (`r_cap = 0.45 mm` at `length * 1.01`) so NO cross-section anywhere on any tooth or claw drops below `0.85 mm`.
8. **`build_v4_forearm`, `build_v4_ankle`, `build_v4_tail_segment`, `build_v4_chassis_core`:**
   - **Forearms (`v4_06`) & Ankles (`v4_09`):** Add a `-0.8 mm` flat-bottom slice on the plate (`b_diff` with `Z < 0` box after sinking `0.8 mm`) so curved cylinders get `>150 mm²` flat bed contact; mirror-rotate `arm_l` (`-90°`) vs `arm_r` (`+90°`).
   - **Tail (`v4_11`):** Print tail segments **on their flat side (`90°` X-rot)** or chamfer clevis undersides `45°` to eliminate the `9.2%` (`45.3 cm²`) `90°` overhangs; increase tip clevis ear thickness `2.6 → 3.2 mm` and extend ear length `+1.5 mm` past the M3 bore so bore end-wall `>= 2.8 mm` (currently `1.35 mm`).
   - **Chassis (`v4_04`):** Add `45°` chamfered roof transitions inside the belly LiPo bay and side airflow vents, and verify tree supports are enabled for the `84.3 cm²` horizontal servo-pocket ceilings.
9. **Upgrade `worker_ralph/audit_all_stls.py` (Permanent Guardrail):**
   - Fail any STL automatically if: `len(mesh.split()) != expected_parts`, any component has `z_min_offset > 0.25 mm`, any component has `flat_bed_area < 50 mm²`, `oh45_pct > 20%`, or any Z-slice island has `inscribed_diam < 0.80 mm`.

---

## Honest Friction Encountered
- **Friction 1 (`rtree` missing in VM Python env):** `trimesh.Path2D.polygons_full` and `trimesh.proximity.closest_point` require optional `rtree`, which is not installed; had to bypass `to_2D()`/`polygons_full` with a custom `shapely` even-odd loop builder from `sec.discrete` and `scipy.spatial.cKDTree` for exact 3D air-gap measurements.
- **Friction 2 (`metrics.json` false-green trap):** Prior `audit_all_stls.py` only reads cached `metrics.json` (`watertight` + `bbox`), which completely blinded earlier checks to 4 broken multi-shell `v4.1` STLs and 8 point-contact plates.
