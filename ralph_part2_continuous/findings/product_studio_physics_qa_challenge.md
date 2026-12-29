# Wave 1 Ralph Physics & DFM Audit Report

- **Date:** 2026-12-29
- **Auditor:** Wave 1 Ralph Physics & DFM Auditor
- **Scope:**
  1. Unit test verification & bug audit of [`app/physics_engine.py`](file:///home/antigravity/3d-design-p1s/product_studio/app/physics_engine.py) and [`app/dfm_engine.py`](file:///home/antigravity/3d-design-p1s/product_studio/app/dfm_engine.py) via [`tests/test_physics_and_dfm.py`](file:///home/antigravity/3d-design-p1s/product_studio/tests/test_physics_and_dfm.py).
  2. Full 20-phase bipedal gait physics diagnosis (`gait_phase = 0.00..0.95`) and per-part mass/CoM budget on T-Rex v4.2.1 ([`build_trex_v4_walker.py`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) + [`app/generators/product_studio.py`](file:///home/antigravity/3d-design-p1s/product_studio/app/generators/product_studio.py)).
  3. Exact, simulation-verified CAD deltas for **T-Rex v4.3** achieving `> +28 mm` neutral tipping margin and **`20/20` stable walking gait phases**.

---

## 1. Unit Test Results (`tests/test_physics_and_dfm.py`)

Executed via `python3 -m pytest -v tests/test_physics_and_dfm.py` (Python 3.12.16, pytest 9.2.0, trimesh 5.2.6, manifold3d 4.0.0, scipy 1.18.1): **9 / 9 PASSED in 1.66 s**.

| # | Test Name | Target Module | Key Verified Quantitative Assertions | Result |
|---|---|---|---|---|
| 1 | `test_physics_centered_box_stability` | `physics_engine.py` | 40×30×20 mm box on `Z=0`: `CoM = [0.00, 0.00, 10.00]`, `tipping_margin_mm = 15.00` (±0.05), `min_tipping_angle_deg = 56.3°` (±0.2°), `is_stable = True`, hull area `1200.0 mm²`, dir margins `+20/-20/+15/-15 mm` | **PASS** |
| 2 | `test_physics_cantilever_l_shape_unstable` | `physics_engine.py` | Watertight L-shape (`10×20×30` pillar on `X=[0,10]` + `70×20×20` top arm): `CoM_X > 15 mm`, `is_stable = False`, `tipping_margin_mm < 0`, `min_tipping_angle_deg < 0`, grade `"UNSTABLE"` | **PASS** |
| 3 | `test_physics_hardware_mass_integration_and_parallel_axis` | `physics_engine.py` | +200 g mass at `[+20, 0, 5]`: exact weighted CoM shift in `+X` / `-Z` and exact match of `Ixx`, `Iyy`, `Izz` deltas against analytical parallel-axis theorem `m (||d||² I - d dᵀ)` | **PASS** |
| 4 | `test_physics_servo_torque_safety_factor` | `physics_engine.py` | 19 kg·cm servo @ 820 g, 64 mm lever → `req = 5.25 kg·cm`, `SF = 3.62×`, `passed = True`; 1.0 kg·cm servo → `SF = 0.19×`, `passed = False` | **PASS** |
| 5 | `test_dfm_floating_disconnected_shell` | `dfm_engine.py` | Base box (`Z=[0,20]`) + floating box (`Z=[29,41]`): `components = 2`, `floating_components >= 1`, Floating Parts check `False`, `overall_pass = False` | **PASS** |
| 6 | `test_dfm_sealed_negative_volume_void` | `dfm_engine.py` | Solid 40³ mm box with sealed 16³ mm internal cavity (`manifold` diff): `is_watertight = True`, `sealed_negative_voids >= 1`, Watertight/Void check `False`, `overall_pass = False` | **PASS** |
| 7 | `test_dfm_oversized_box_exceeds_p1s_256` | `dfm_engine.py` | 270×40×40 mm box: `fits_p1s_hard_256 = False`, `fits_p1s_safe_240 = False`, Envelope check `False`, `overall_pass = False` | **PASS** |
| 8 | `test_dfm_orientation_optimizer_upside_down_t_and_cone` | `dfm_engine.py` | Upside-down T-shape (`10×10` stem, `60×60` cap) & wide inverted cone (`r=40, h=20`, 63.4° slant): both recommend `"flipped (-Z up)"` with `0.0%` OH and `+40` / `+150+` score gain | **PASS** |
| 9 | `test_dfm_raycast_through_bore_open_vs_plugged` | `dfm_engine.py` | Open hollow tube (`r_out=12, r_in=5, h=40`): `is_open_through_bore = True` (`0` hits); solid cylinder & internally plugged tube: `is_open_through_bore = False` (`>0` hits) | **PASS** |

### Engine & Integration Bugs Found During Audit

| Severity | File & Lines | Bug Description & Engineering Impact | Recommended Fix |
|---|---|---|---|
| **CRITICAL** | [`product_studio.py#L160-L169`](file:///home/antigravity/3d-design-p1s/product_studio/app/generators/product_studio.py#L160-L169) vs [`build_trex_v4_walker.py#L798`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py#L798) | **Coordinate-Frame Desync:** `assemble_v4_walker()` applies `place_on_bed(full)` which translates the mesh by `[-cx, -cy, -z_min] = [+43.83, -1.61, +21.61] mm` at `phase=0.12` (due to tail/snout bbox asymmetry). `product_studio.py` passes `hardware_masses` (`300.4 g`, `31.4%` of robot mass) in **unshifted raw body coordinates**, placing the electronics `43.8 mm` behind the chassis in mid-air and artificially shifting `CoM_X` rearward by **`-13.82 mm`** (`+50.59 → +36.77 mm`) and tipping margin by **`-13.76 mm`** (`-12.23 → -25.99 mm`). | Return `body_T`, `T_skull`, and `bed_shift` from `assemble_v4_walker()`, and transform every hardware mass by `body_T` (or `T_skull`) + `bed_shift` before calling `analyze_mesh_physics()`. |
| **MEDIUM** | [`physics_engine.py#L207-L230`](file:///home/antigravity/3d-design-p1s/product_studio/app/physics_engine.py#L207-L230) | **Directional Margin Blow-Up Outside Hull:** `_signed_distance_to_convex_polygon_2d()` computes `t = ((a - p) · n_out) / (d · n_out)` for all edges with `d · n_out > 1e-9`. When `p` is **outside** the hull and a grazing edge has `n_out · d ≈ 1e-4` with negative numerator, `t` explodes (observed `right_minus_y_mm = -45345.19 mm` on T-Rex!). | Guard directional ray-casting when `not inside` (compute exact ray-segment intersections or clamp/report signed distance to hull bbox/projection along each axis). |
| **LOW** | [`dfm_engine.py#L149-L160`](file:///home/antigravity/3d-design-p1s/product_studio/app/dfm_engine.py#L149-L160) | **Void Double-Counting:** Sealed internal negative-volume shells (`volume < -1e-3`) are NOT skipped after incrementing `neg_voids`, so they also increment `floating_components` and set `min_component_bed_mm2 = 0.0` (causing 1 void to fail 3 checks). | Add `continue` after `neg_voids += 1` inside the `for c in comps:` loop. |
| **LOW** | [`dfm_engine.py#L172`](file:///home/antigravity/3d-design-p1s/product_studio/app/dfm_engine.py#L172) | **Hardcoded Filament Price:** `est_cost_usd` hardcodes `$20.0/kg` instead of using `mass_info["filament_cost_usd"]` (ignoring PETG `$22.99`, ABS `$24.99`, ASA `$29.99`, TPU `$35.99`). | Replace line 172 with `est_cost_usd = mass_info["filament_cost_usd"]`. |
| **LOW** | [`physics_engine.py#L297`](file:///home/antigravity/3d-design-p1s/product_studio/app/physics_engine.py#L297) | **Off-Diagonal Inertia Sign Loss:** `I_mesh = np.abs(I_raw) * scale_g_cm2` forces off-diagonal products of inertia (`Ixy, Ixz, Iyz`) positive. Diagonal terms `Ixx, Iyy, Izz` returned today are unaffected, but full-tensor consumers would see corrupted off-diagonals. | Use `sign = 1.0 if float(mesh.volume) >= 0 else -1.0; I_mesh = (I_raw * sign) * scale_g_cm2`. |

---

## 2. Root-Cause Analysis: Why T-Rex v4.2.1 Showed `CoM X = +36.77 mm` & `tipping_margin = -25.99 mm` at `gait_phase = 0.12`

Reproducing `generate_product_model("trex_walking_mech", {"gait_phase": 0.12})` yields exact agreement:
- **Reported by `product_studio.py`:** `printed = 655.54 g`, `hardware = 300.40 g`, `total = 955.94 g`, `CoM = [+36.77, -1.00, +142.75] mm`, `tipping_margin = -25.99 mm` (`-10.3°`, `UNSTABLE`), grounded support polygon = **Right Foot ONLY** (`161` vertices, `X = [+62.68, +153.51] mm`, `Y = [-44.69, +7.15] mm`, area `3799.4 mm²`). Left foot is **airborne** (`Z_min = +2.48 mm > 1.2 mm` contact tolerance).

Decomposing the `-25.99 mm` failure reveals **four compounding root causes**:

1. **Software Frame Desync (`-13.76 mm` of the `-25.99 mm` error):**
   `place_on_bed()` shifted the assembled mesh by **`[+43.83, -1.61, +21.61] mm`** (raw bbox `X = [-304.05, +216.40]` → centered `[-260.23, +260.23]`). Unshifted hardware (`300.4 g`, raw mean `X = +10.07 mm`) sat `43.8 mm` behind the real chassis, dragging total `CoM_X` from **`+50.59 mm` → `+36.77 mm`**. Fixing this bug alone reduces the error from `-25.99 mm` to **`-12.23 mm`** (`-4.7°`), which is **STILL UNSTABLE**.
2. **Default `gait_phase = 0.12` is Single-Stance Heel-Strike with Foot Planted Too Far Forward (`-12.22 mm` rearward fore-aft tip):**
   In the true kinematic frame, `CoM = [+6.76, +0.38, +128.24] mm`, while the sole grounded Right Foot spans `X = [+18.86, +109.68] mm`, `Y = [-43.08, +8.76] mm`. Although `Y_com = +0.38 mm` is *inside* the medial foot sole, **`X_com = +6.76 mm` lies `12.10 mm` BEHIND the grounded right heel (`X = +18.86 mm`)**. Why? The kinematic chain (`hip X=-12`, `knee_ang` biased to `-12°`, `ankle Fx=+22 mm`) places the neutral foot sole at `X = [+5.67, +96.48] mm` — leaving **only `+1.99 mm` rear heel margin even in dual-stance neutral pose** (`+88.82 mm` excess toe margin)!
3. **Inverted `body_roll_deg` Sign AND `54°` Stance-Phase Lag (Causes 100% of Mid-Stance Lateral Tipping, `-6.9` to `-14.7 mm`):**
   In [`build_trex_v4_walker.py#L710`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py#L710), `body_roll_deg = +5.5 * math.sin(phase)`. By right-hand rotation about `+X`, positive roll tilts the upper torso toward `-Y` (Right) while kicking the feet (`Z = -140 mm` below hip) toward `+Y` by `+13.4 mm`! At `phase = 0.25` (standing on Left foot `+Y`), this pushes the Left foot OUT to `Y = [+14.22, +66.48] mm` while leaning CoM AWAY to `Y = -3.90 mm` (`-14.65 mm` lateral tip!). Furthermore, Left-foot stance spans `phase = 0.15..0.65` (centered at `0.40 = 144°`), whereas `sin(phase)` peaks at `0.25 = 90°` — a **`54°` phase lag**!
4. **Docstring vs. Code Stance Mismatch (`hip_y = ±38 mm`, not `±26 mm`, and Neutral Inter-Foot Gap = `1.0 mm`, not `5.0 mm`):**
   Line 23/28 docstrings specify `Y = ±26 mm` hips and `5 mm` inter-sole gap, but line 770 places `T_hip` at `Y = ±38.0 mm` (needed for the `68 mm`-wide chassis), and the medial sole plate (`width 22 mm` centered at `Y = -side*16.5 mm` on a foot centered at `Y = ±28.0 mm`) reaches `Y = ±0.5 mm`, leaving only a `1.00 mm` neutral gap (which overlaps by `-2.8 mm` during `11°` roll unless trimmed `2 mm`).

---

## 3. Per-Part Mass & CoM Budget (`gait_phase = 0.12`, PLA 3w / 15% Gyroid)

Full printed mesh: solid volume `1279.61 cm³`, surface area `3834.1 cm²`, effective fill `41.3%`, total printed mass **`655.54 g`** (`655.55 g` per-part sum). Adding `300.40 g` hardware gives **`955.94 g`**.

### A. Printed Structural Parts

| Component | Solid Vol (cm³) | Uniform-Vol Mass (g) | Per-Part FDM Mass (g) | Raw Frame CoM (X, Y, Z mm) | Bed Frame CoM (X, Y, Z mm) |
|---|---:|---:|---:|---:|---:|
| `skull` | 111.14 | 56.94 | 48.09 | (+155.17, -2.55, +178.44) | (+199.00, -4.16, +200.04) |
| `jaw` | 43.27 | 22.17 | 21.46 | (+149.70, -0.20, +142.72) | (+193.53, -1.81, +164.33) |
| `neck` (3 segs) | 67.23 | 34.44 | 45.83 | (+91.35, -1.17, +156.89) | (+135.18, -2.78, +178.50) |
| `chassis` | 401.32 | 205.59 | 185.69 | (-0.65, +0.12, +136.53) | (+43.17, -1.50, +158.14) |
| `ribs` (L+R) | 150.70 | 77.20 | 108.67 | (+1.49, -1.32, +161.16) | (+45.32, -2.93, +182.77) |
| `forearms` (L+R) | 3.65 | 1.87 | 3.54 | (+66.16, +1.55, +115.30) | (+109.99, -0.06, +136.91) |
| `thighs` (L+R) | 160.14 | 82.04 | 64.22 | (+2.04, +1.77, +111.39) | (+45.87, +0.16, +132.99) |
| `shins` (L+R) | 61.89 | 31.71 | 28.97 | (+10.34, +5.37, +56.79) | (+54.17, +3.76, +78.39) |
| `rods` (2× 83mm) | 8.88 | 4.55 | 7.80 | (-2.63, +1.20, +120.03) | (+41.20, -0.41, +141.63) |
| `ankles` (L+R) | 27.30 | 13.99 | 14.50 | (+6.95, +8.22, +13.48) | (+50.78, +6.61, +35.09) |
| `foot_L` (airborne +2.48mm) | 31.87 | 16.33 | 17.46 | (+1.66, +33.05, -12.77) | (+45.49, +31.44, +8.83) |
| `foot_R` (grounded) | 31.87 | 16.33 | 17.46 | (+55.84, -14.64, -15.26) | (+99.67, -16.25, +6.35) |
| `tail` (10 segs) | 180.35 | 92.39 | 91.86 | (-146.46, -4.02, +155.90) | (-102.63, -5.63, +177.51) |
| **Printed Subtotal (Uniform)** | **1279.61** | **655.54** | **655.55** | **(+5.17, +0.15, +129.78)** | **(+49.00, -1.46, +151.38)** |
| *Printed Subtotal (Per-Part)* | — | — | *655.55* | *(+4.88, +0.08, +130.99)* | *(+48.70, -1.53, +152.59)* |

### B. Embedded Electronics Hardware (`product_studio.py` Unshifted vs. True Transformed)

| Hardware Item | Mass (g) | `product_studio.py` Unshifted `pos_mm` | True Bed-Frame `pos_mm` (`body_T`/`T_skull` + `bed_shift`) | X Error (mm) |
|---|---:|---:|---:|---:|
| DS3218MG Left Hip | 60.0 | (-12.00, +19.50, +132.00) | (+31.87, +18.24, +155.08) | -43.87 |
| DS3218MG Right Hip | 60.0 | (-12.00, -19.50, +132.00) | (+31.89, -20.67, +152.52) | -43.89 |
| MG996R Neck/Sway | 55.0 | (+46.00, +0.00, +148.00) | (+89.74, -2.27, +170.27) | -43.74 |
| MG90S Jaw Servo | 13.4 | (+132.00, +0.00, +156.00) | (+175.90, -3.62, +191.64) | -43.90 |
| 2S 1500mAh LiPo (Belly Sump) | 90.0 | (-3.00, +0.00, +99.00) | (+41.17, +0.95, +120.95) | -44.17 |
| Lemon Rx + 8A UBEC | 22.0 | (+20.00, +0.00, +102.00) | (+64.15, +0.75, +124.14) | -44.15 |
| **Hardware Subtotal** | **300.4** | **(+10.07, 0.00, +123.90)** | **(+54.05, -0.71, +146.51)** | **-43.98** |
| **COMBINED ROBOT (v4.2.1)** | **955.94** | **Bed CoM = (+36.77, -1.00, +142.75)** *(buggy)* | **Bed CoM = (+50.59, -1.23, +149.85)** / **Raw = (+6.76, +0.38, +128.24)** | **-13.82** |

*Grounded Foot Vertices (`Z <= z_min + 1.2 mm`) at `gait_phase = 0.12`:*
- **Raw Kinematic Frame (`z_min = -21.61 mm`):** Right Foot ONLY (`161` verts), `X = [+18.86, +109.68] mm`, `Y = [-43.08, +8.76] mm` (Left Foot airborne at `Z_min = -19.12 mm`, lift `+2.48 mm`).
- **Bed Frame (`z_min = 0.00 mm`, `bed_shift = [+43.83, -1.61, +21.61]`):** Right Foot ONLY, `X = [+62.68, +153.51] mm`, `Y = [-44.69, +7.15] mm`.

---

## 4. Full 20-Phase Bipedal Gait Physics Diagnosis (`gait_phase = 0.00 .. 0.95`)

| Phase | Foot L `Z_min` | Foot R `Z_min` | Grounded | `bed_shift` X | `PS_CoMX` (Buggy) | `PS_Margin` (Buggy) | `Fix_CoMX` (Bed) | `Fix_Margin` (True) | `Fix_Angle` | `Raw_CoMX` | Raw Support X `[min, max]` | Raw Support Y `[min, max]` | Dominant Failure Mode (True Frame) |
|---:|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0.00 | 5.13 | 0.00 | RIGHT | +43.3 | +36.70 | -16.89 | +50.60 | **-7.28** | -2.7° | +7.31 | [+5.67, +96.48] | [-52.34, -0.50] | Lateral/corner (`Y_com=+1.7` vs `Y_max=-0.5`) |
| 0.05 | 4.35 | 0.00 | RIGHT | +43.1 | +36.39 | -18.66 | +50.09 | **-7.57** | -2.9° | +6.95 | [+10.49, +101.32] | [-48.03, +3.79] | Fore-aft rear heel (`+6.95 < +10.49`) |
| 0.10 | 3.28 | 0.00 | RIGHT | +43.5 | +36.56 | -23.42 | +50.29 | **-9.95** | -3.8° | +6.76 | [+16.21, +107.04] | [-44.33, +7.50] | Fore-aft rear heel (`+6.76 < +16.21`) |
| *0.12* | *2.48* | *0.00* | *RIGHT* | *+43.8* | *+36.77* | *-25.99* | *+50.59* | ***-12.23*** | *-4.7°* | *+6.76* | *[+18.86, +109.68]* | *[-43.08, +8.76]* | *Fore-aft rear heel (`+6.76 < +18.86`)* |
| 0.15 | 0.71 | 0.00 | **BOTH** | +44.4 | +37.22 | +3.28 | +51.22 | **+11.76** | +4.5° | +6.83 | [-37.04, +113.96] | [-41.48, +63.26] | **STABLE (Double Support)** |
| 0.20 | 0.00 | 3.68 | LEFT | +45.4 | +38.12 | -12.87 | +52.52 | **-13.51** | -5.2° | +7.16 | [-34.89, +55.95] | [+13.39, +65.42] | Lateral roll-away (`Y_min=+13.39`) |
| 0.25 | 0.00 | 8.74 | LEFT | +45.9 | +38.85 | -13.82 | +53.56 | **-14.65** | -5.5° | +7.66 | [-27.28, +63.60] | [+14.22, +66.48] | Lateral roll-away (`Y_min=+14.22`) |
| 0.30 | 0.00 | 10.36 | LEFT | +45.8 | +38.83 | -13.36 | +53.65 | **-14.17** | -5.3° | +7.89 | [-20.57, +70.34] | [+13.51, +65.96] | Lateral roll-away (`Y_min=+13.51`) |
| 0.35 | 0.00 | 10.27 | LEFT | +45.3 | +38.53 | -13.64 | +53.27 | **-12.34** | -4.6° | +8.01 | [-12.69, +78.22] | [+11.59, +64.06] | Lateral roll-away (`Y_min=+11.59`) |
| 0.40 | 0.00 | 8.66 | LEFT | +44.6 | +37.99 | -16.29 | +52.52 | **-9.37** | -3.5° | +7.94 | [-5.34, +85.55] | [+8.59, +60.89] | Lateral roll-away (`Y_min=+8.59`) |
| 0.45 | 0.00 | 6.60 | LEFT | +43.8 | +37.32 | -17.39 | +51.53 | **-6.94** | -2.6° | +7.68 | [+0.70, +91.55] | [+4.77, +56.81] | Lateral + rear heel approaching |
| 0.50 | 0.00 | 5.13 | LEFT | +43.3 | +36.70 | -16.87 | +50.60 | **-7.26** | -2.7° | +7.31 | [+5.67, +96.48] | [+0.50, +52.34] | Lateral/corner (`Y_min=+0.50`) |
| 0.55 | 0.00 | 4.35 | LEFT | +43.1 | +36.39 | -18.65 | +50.09 | **-7.55** | -2.8° | +6.95 | [+10.49, +101.32] | [-3.79, +48.03] | Fore-aft rear heel (`+6.95 < +10.49`) |
| 0.60 | 0.00 | 3.28 | LEFT | +43.5 | +36.56 | -23.41 | +50.29 | **-9.94** | -3.8° | +6.76 | [+16.21, +107.04] | [-7.50, +44.33] | Fore-aft rear heel (`+6.76 < +16.21`) |
| 0.65 | 0.00 | 0.71 | **BOTH** | +44.4 | +37.22 | +3.26 | +51.22 | **+11.73** | +4.5° | +6.83 | [-37.04, +113.96] | [-63.26, +41.48] | **STABLE (Double Support)** |
| 0.70 | 3.68 | 0.00 | RIGHT | +45.4 | +38.12 | -12.90 | +52.52 | **-13.54** | -5.2° | +7.16 | [-34.89, +55.95] | [-65.42, -13.39] | Lateral roll-away (`Y_max=-13.39`) |
| 0.75 | 8.74 | 0.00 | RIGHT | +45.9 | +38.85 | -13.85 | +53.56 | **-14.68** | -5.5° | +7.66 | [-27.28, +63.60] | [-66.48, -14.22] | Lateral roll-away (`Y_max=-14.22`) |
| 0.80 | 10.36 | 0.00 | RIGHT | +45.8 | +38.83 | -13.39 | +53.64 | **-14.20** | -5.3° | +7.89 | [-20.57, +70.34] | [-65.96, -13.51] | Lateral roll-away (`Y_max=-13.51`) |
| 0.85 | 10.27 | 0.00 | RIGHT | +45.3 | +38.52 | -13.67 | +53.26 | **-12.37** | -4.6° | +8.01 | [-12.69, +78.22] | [-64.06, -11.59] | Lateral roll-away (`Y_max=-11.59`) |
| 0.90 | 8.66 | 0.00 | RIGHT | +44.6 | +37.99 | -16.31 | +52.51 | **-9.41** | -3.5° | +7.94 | [-5.34, +85.55] | [-60.89, -8.59] | Lateral roll-away (`Y_max=-8.59`) |
| 0.95 | 6.60 | 0.00 | RIGHT | +43.8 | +37.31 | -17.42 | +51.53 | **-6.97** | -2.6° | +7.69 | [+0.70, +91.55] | [-56.81, -4.77] | Lateral + rear heel approaching |

**Summary:** Only **`2 / 20`** phases (`0.15`, `0.65`, double support) are stable in v4.2.1; **`18 / 20`** single-stance phases fail (`mean = -8.41 mm`, `min = -14.68 mm` true / `-25.99 mm` buggy at `0.12`). Even in a forced dual-stance neutral pose (`hip_ang = 0°, body_roll = 0°`), v4.2.1 achieves only **`+1.99 mm` (`+0.8°`)** rear heel margin (`rear_minus_x = +1.99 mm`, `front_plus_x = +88.82 mm`).

---

## 5. Exact Simulation-Verified CAD Deltas for T-Rex v4.3

All deltas below keep the existing `68 mm`-wide chassis (`hip_y = ±38.0 mm`, zero chassis-width redesign required) and are verified in `analyze_mesh_physics()` across both dual-stance neutral pose and all 20 walking phases.

### Required v4.3 Changes (Minimal Zero-Collision Package)

| # | Parameter / Subsystem | v4.2.1 Value | **v4.3 Target Value** | Exact Delta | Engineering Effect |
|---|---|---|---|---|---|
| 1 | **Hardware Frame Sync** (`product_studio.py` + `build_trex_v4_walker.py`) | Unshifted raw coords on `place_on_bed` mesh | Transform all 6 HW masses by `body_T` (or `T_skull`) + `bed_shift` | `+43.8 mm` X alignment fix | Eliminates `-13.8 mm` phantom CoM error across all phases. |
| 2 | **Ankle Forward Offset `Fx`** (`build_v4_ankle` L554 & L790) | `Fx = +22.0 mm` | **`Fx = +6.0 mm`** *(or `+4.0 mm` if LiPo stays at `X=-3`)* | **`-16.0 mm`** (`-18.0 mm` alt) | Pulls ankle pivot & foot sole rearward under CoM without changing shin/4-bar linkage span (`83.0 mm` preserved!). |
| 3 | **Foot Attachment / Heel X-Shift** (`build_v4_foot` L579-586 & L792) | Foot pivot at `X=0`, heel rear edge `-27 mm` | **Shift foot `-10.0 mm` aft** (pivot at `X=+10` in foot local, or extend rear heel box `-10 mm` to `X=-37 mm`) | **`-10.0 mm`** (total `-26 mm` sole shift) | Balances neutral fore-aft margins from `+1.99 / +88.82 mm` → **`+28.4 / +62.4 mm`**! |
| 4 | **Hip-Roll Sway Sign & Phase** (`assemble_v4_walker` L710) | `+5.5° * sin(phase)` | **`-11.0° * sin(phase - 54°)`** *(min `-9.5°`)* | Flip sign + `-54°` phase lead | Shifts CoM **INTO** the grounded stance foot centered on mid-stance (`0.40` L / `0.90` R) instead of tipping away! |
| 5 | **Medial Foot Sole Clearance** (`build_v4_foot` L581) | `center_y = -side * 16.5`, `w = 22 mm` (`Y_inner = ±0.5 mm`, gap `1.0 mm`) | **`center_y = -side * 14.5`, `w = 20 mm`** (`Y_inner = ±3.5 mm`, gap `7.0 mm` neutral, `> +4 mm` dynamic) | Trim medial lip `3.0 mm` | Prevents L/R sole clash (`-2.8 mm` overlap) during `±11°` roll while retaining single-leg static support. |
| 6 | **2S LiPo Sump X-Position** (`build_v4_chassis_core` L376, L403) | `X = -3.0 mm` (90 g) | **Optional: `X = +12.0 mm`** *(or keep `X = -3.0 mm` with `Fx = +4.0 mm`)* | `+15.0 mm` (`ΔX_com = +1.41 mm`) | Sensitivity: **`ΔX_com = +0.094 mm` per `+1 mm` LiPo X-shift**. Forward shift gives extra heel safety; keeping `-3.0 mm` still passes `20/20`! |
| 7 | **Tail Infill / Counterweight** (`trex_v4_11_tail_segments.stl`) | `15%` infill (`92.4 g` @ `X = -146.5 mm`) | **Keep `15%` infill (0 g extra ballast!)** *(Optional: `10%` saves `~12 g` → `+1.9 mm` heel margin)* | `0 g` ballast | Sensitivity: **`ΔX_com = -0.159 mm` per `+1 g` added at tail CoM (`X = -146.5 mm`)**. T-Rex is **NOT** nose-heavy — do **NOT** add tail ballast! |
| 8 | **Default Studio Pose** (`DEFAULT_V4_PARAMS` L58) | `gait_phase = 0.12` (single-stance heel strike) | **Dual-Stance Neutral (`hip_ang = 0°, body_roll = 0°`)** OR **`gait_phase = 0.15`** (double-support) | Neutral default | Studio opens in rock-solid dual-stance (`+28.4 to +36.4 mm`, `+10.4° to +13.7°`), while gait slider sweeps `20/20` stable steps. |

### Verified Simulation Comparison (v4.2.1 vs. v4.3 Candidates)

| Configuration | Neutral Dual-Stance Margin (Target `> +8 mm`) | 20-Phase Stable Count | Min Walking Margin | Max Walking Margin | Verdict |
|---|---:|---:|---:|---:|---|
| v4.2.1 Current (`product_studio.py` buggy HW frame) | `-11.8 mm` *(approx)* | `2 / 20` | `-25.99 mm` *(ph=0.12)* | `+3.28 mm` | **FAIL** |
| v4.2.1 Fixed HW Frame Only | `+1.99 mm` (`+0.8°`) | `2 / 20` | `-14.68 mm` (`-5.5°`) | `+11.76 mm` (`+4.5°`) | **FAIL** |
| **v4.3-C (Zero LiPo/Chassis Change):** `Fx=4`, `foot_x=-10`, `LiPo=-3`, `roll=-11° @ -54°` | **`+28.90 mm` (`+10.6°`)** | **`20 / 20`** | **`+4.75 mm` (`+1.8°`)** | **`+36.42 mm` (`+13.7°`)** | **PASS (20/20)** |
| **v4.3-B (Balanced):** `Fx=6`, `foot_x=-10`, `LiPo=+12`, `roll=-11° @ -54°` | **`+28.39 mm` (`+10.4°`)** | **`20 / 20`** | **`+4.89 mm` (`+1.8°`)** | **`+36.10 mm` (`+13.5°`)** | **PASS (20/20)** |
| **v4.3-Max (If chassis narrowed to `hip_y=32 mm`):** `Fx=4`, `foot_x=-10`, `LiPo=-3`, `roll=-11° @ -54°` | **`+28.9 mm` (`+10.6°`)** | **`20 / 20`** | **`+9.93 mm` (`+3.7°`)** | **`+33.22 mm` (`+12.5°`)** | **ROCK SOLID** |
