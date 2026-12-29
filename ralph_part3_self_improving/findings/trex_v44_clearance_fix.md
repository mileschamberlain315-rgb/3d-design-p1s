# T-Rex v4.4 Clearance-Fix Report (`trex_v44_clearance_fix`)

- **Lane:** Producer (`worker_ralph/`) → Verification Findings (`ralph_part3_self_improving/findings/`)
- **Candidate Script:** [build_trex_v4_4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_4_walker.py)
- **Baseline Preserved Untouched:** [build_trex_v4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) (`v4.3` unmodified)
- **Output Directory:** [outputs/trex_v4_4_walker/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v4_4_walker) (`12` printable plates + `trex_v4_4_assembled_walker.stl` + `metrics.json`)
- **Audit Reference:** [trex_v43_pairwise_collision_audit.md](file:///Users/mileschamberlain/3d-design-p1s/ralph_part3_self_improving/findings/trex_v43_pairwise_collision_audit.md)
- **Tooling:** `product_studio/.venv/bin/python` (`trimesh` + `manifold3d`, `app/dfm_engine.py`, `app/physics_engine.py`)
- **Clearance Verdict:** **`PASS`** — **`0 / 435` intersecting pairs (`0.0000 mm³`) across all 5 gait phases (`2,175` total pair checks)**, matching the `#007 v1.2` benchmark (`0.0000 mm³`).
- **Overall Release Status:** **`DRAFT / NEEDS v4.5 STANCE-SWAY TUNING & PHYSICAL PRINT`** (NOT `SHIP` — no physical print yet, and widening the hip stance slightly shifted 2 single-stance polymer-only phases `-0.69 mm` / `-2.36 mm` outside the lateral support edge; `8/12` plates flag `oh45 > 10%` for tree supports).

---

## 1. Before vs. After Comparison (`v4.3` → `v4.4`)

| Metric | `v4.3` Baseline | `v4.4` Clearance-Fixed | `#007 v1.2` Standard | Status |
| :--- | ---: | ---: | ---: | :--- |
| Connected manifold shells (assembled STL) | `30` (`30/30` wt) | **`30` (`30/30` wt)** | `16` (`16/16` wt) | `PASS` |
| Assembled bbox (`mm`) | `521.41 × 118.00 × 220.09` | **`645.92 × 159.50 × 230.62`** | — | — |
| Assembled triangle count | `85,446` | **`80,600`** | — | — |
| Unique pairs checked per phase (`30 × 29 / 2`) | `435` | **`435`** | `120` | — |
| Total pair checks across 5 gait phases | `2,175` | **`2,175`** | `600` | — |
| Non-zero intersections (`> 0.0001 mm³`) per phase | `37` | **`0`** | `0` | **`PASS`** |
| Total overlap volume across 5 phases (`mm³`) | `86,810.43 – 88,231.09` | **`0.0000`** | `0.0000` | **`PASS`** |
| Worst single-pair overlap (`mm³`) | `13,594.03` | **`0.0000`** | `0.0000` | **`PASS`** |
| Printable plates watertight / `<= 240 mm` / exact shells | `12/12` | **`12/12`** | — | **`PASS`** |
| Printable plates floating / sealed negative voids | `0 / 0` | **`0 / 0`** | `0 / 0` | **`PASS`** |
| Total estimated print mass (metrics.json / `dfm_engine`) | — | **`~554.2 g` / `628.6 g`** *(PLA, 3 walls, 15% infill)* | — | — |

---

## 2. Pairwise `manifold3d` Collision Audit — All 5 Gait Phases (`v4.4`)

| Gait Phase (`gait_phase`) | Body Pitch (°) | Body Roll (°) | Body Bob Z (mm) | Shells | Pairs Checked | AABB Candidates | Non-Zero Intersections | Total Overlap (`mm³`) | Non-Watertight |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`0.00`** | `-4.000` | `+8.899` | `+4.500` | `30` | `435` | `34` | **`0`** | **`0.0000`** | `0` |
| **`0.15`** *(default)* | `-0.671` | `0.000` | `-1.391` | `30` | `435` | `30` | **`0`** | **`0.0000`** | `0` |
| **`0.35`** | `-7.329` | `-10.462` | `-1.391` | `30` | `435` | `35` | **`0`** | **`0.0000`** | `0` |
| **`0.55`** | `-1.943` | `-6.466` | `+3.641` | `30` | `435` | `34` | **`0`** | **`0.0000`** | `0` |
| **`0.75`** | `-4.000` | `+6.466` | `-4.500` | `30` | `435` | `34` | **`0`** | **`0.0000`** | `0` |

### Summary of Fixes Applied Across All 5 Root-Cause Groups

1. **Torso / Ribcage / Chassis / Arms (was `21,000+ mm³` static → `0.0000 mm³`):**
   - Raised rib arch with elbowed upper spline (`p_top` at `Y=±15.0, Z>=46.5`, `p_elbow` at `Y=±39.2`) so ribs clear both `chassis` `main_frame` (`±34.0`, `Z<=36.0`) and `spine_rail` (`±10.0`, `Z<=42.0`).
   - Inner mounting bar offset flush outside chassis at `Y=±37.6` (`inner face = ±34.6 mm`).
   - Dorsal spine plates kept strictly on `rib_l` (`Y >= +1.0 mm`, `Z_bot >= 42.8 mm`).
   - Extended hip rib cutout to `-44 <= rx <= 34` (`z_bot >= 22.0`).
   - Extended rib shoulder boss to `Y=±49.5 mm` and mounted `arm_l/r` at `Y=±55.5 mm`.
2. **Hip / Thigh / 4-Bar Linkage (was `~30,000–35,000 mm³` → `0.0000 mm³`):**
   - Widened chassis `hip_boss` to `h=84.0 mm` (`Y=±42.0 mm`), slimmed `link_boss` to `r=5.5 mm`.
   - Mounted `thigh_l/r` at `Y=±52.5 mm` with flat inner trim at `Y_local=∓10.0 mm` (`Y_inner=±42.5 mm`, `+0.5 mm` clear of `hip_boss`).
   - Pushed 4-bar linkage `rod_l/r` outboard to `Y=±77.0 mm` (`Y_inner=±74.25 mm`, `+0.75 mm` clear of thigh outer armor at `±73.5 mm`).
3. **Knee / Ankle / Foot Double-Shear Clevises (was `~12,500 mm³` → `0.0000 mm³`):**
   - **Knee:** Thigh ears at `±10.5` (`15.5 mm` inner gap) + carved throat slot (`r=15.8, h=15.6 mm`); shin knee tongue `14.8 mm` (`±7.4 mm`), calf armor slimmed to `14.4 mm`, 4-bar rear crank boss dropped to `Z=-14 mm`.
   - **Ankle:** Shin ears at `±9.0` (`13.0 mm` inner gap) + carved throat slot (`r=14.8, h=13.0 mm`); ankle upper tongue `12.4 mm` (`±6.2 mm`).
   - **Foot:** Foot ears widened to `±12.4` (`19.3 mm` inner gap, clears `±11°` body roll sway!) with pin raised to `Z=22.0 mm` and `34 × 17.9 × 9.0 mm` relief pocket beneath pin; ankle S-curve drops vertically through shin ears (`Z=0→-10.8`), jogs inward (`-10.8→-17.5`), and drops vertically into foot ears (`-17.5→-32.0`) with lower tongue `15.2 mm` (`±7.6 mm`).
4. **Tail Chain (was `~13,500 mm³` → `0.0000 mm³`):**
   - Shortened chassis rear yoke outer face to `X=-85.0 mm` (bore at `-81.0 mm`).
   - Stepped `tail_0..9` at true pin-to-pin bore distance (`bore offset = seg_len*0.5 + 6.8 mm` front & rear), starting `tail_0` front bore exactly at chassis rear bore `(-81, 0, 8)`.
5. **Neck Chain & Skull-Jaw (was `~8,700 mm³` → `0.0000 mm³`):**
   - Stepped `neck_0..2` at true `24.0 mm` pin-to-pin distance (`±12.0 mm`), starting `neck_0` rear bore on chassis front bore `(80, 0, 10)` and placing `skull` `(-21, 0, 14)` bore ahead of `neck_2` with `+1.5 mm` axial gap.
   - Carved swept jaw-rami/crossbar relief out of `skull` SDF shell prior to adding outboard pivot bosses (`Y=±31.0*w_scale`) connected upward via cheek bridges; lowered `jaw` crossbar to `Z=-1.0 mm` and slimmed rear rami to `Y=±21.0*w_scale, r=6.0 mm`.

---

## 3. `dfm_engine.py` Audit — All 12 Printable Plates

| Plate File | `overall_pass` | Score (%) | Watertight | `<= 240 mm` | Shells | Float / Voids | `min_bed` (`mm²`) | `oh > 45°` (%) | `oh > 60°` (%) | `dfm_engine` Mass (`g`) |
| :--- | :---: | ---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| `trex_v4_4_00_coupon_varABC.stl` | **`True`** | `100.0` | `True` | `True` | `1/1` | `0 / 0` | `3,456.0` | `0.76%` | `0.45%` | `17.3` |
| `trex_v4_4_01_skull_upper.stl` | `False` | `83.3` | `True` | `True` | `1/1` | `0 / 0` | `1,465.1` | `14.33%` | `8.65%` | `46.2` |
| `trex_v4_4_02_jaw_lower.stl` | `False` | `83.3` | `True` | `True` | `1/1` | `0 / 0` | `216.6` | `20.81%` | `13.60%` | `18.7` |
| `trex_v4_4_03_neck_pack.stl` | `False` | `83.3` | `True` | `True` | `3/3` | `0 / 0` | `216.0` | `13.63%` | `11.91%` | `45.4` |
| `trex_v4_4_04_chassis_core.stl` | `False` | `83.3` | `True` | `True` | `1/1` | `0 / 0` | `4,032.0` | `16.81%` | `16.54%` | `187.2` |
| `trex_v4_4_05_torso_ribs_L_R.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `380.9` | `18.05%` | `10.09%` | `85.2` |
| `trex_v4_4_06_forearms_pair.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `73.3` | `14.68%` | `10.93%` | `3.5` |
| `trex_v4_4_07_thighs_pair.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `1,399.8` | `15.05%` | `14.99%` | `57.1` |
| `trex_v4_4_08_shins_linkages.stl` | `False` | `83.3` | `True` | `True` | `4/4` | `0 / 0` | `110.8` | `16.46%` | `16.29%` | `29.8` |
| `trex_v4_4_09_ankles_pair.stl` | **`True`** | `100.0` | `True` | `True` | `2/2` | `0 / 0` | `260.3` | `8.23%` | `6.32%` | `9.7` |
| `trex_v4_4_10_feet_pair.stl` | **`True`** | `100.0` | `True` | `True` | `2/2` | `0 / 0` | `2,778.5` | `1.40%` | `0.78%` | `35.4` |
| `trex_v4_4_11_tail_segments.stl` | **`True`** | `100.0` | `True` | `True` | `10/10` | `0 / 0` | `176.7` | `7.95%` | `6.72%` | `93.1` |

*Note: All 8 plates scoring `83.3%` pass watertightness, `<= 240 mm` build volume, bed contact (`>= 73.3 mm²`), `0` floating components, and `0` sealed negative voids; they trigger only the `oh45_pct <= 10%` check (`13.63%–20.81%`), requiring tree supports on organic arches/sockets.*

---

## 4. `physics_engine.py` Bipedal Stability (Polymer-Only, `662.78 g` PLA, 3 walls / 20% infill)

| Gait Phase | Stable? | Grade | Horizontal Margin (`mm`) | Min Tip Angle (°) | Support Area (`mm²`) | CoM `[X, Y, Z]` (mm) | Weakest Edge (`mm`) |
| :---: | :---: | :--- | ---: | ---: | ---: | :--- | :--- |
| **`0.00`** | **`True`** | `MARGINAL (NARROW STANCE)` | `+4.51` | `+1.5°` | `3,720.4` | `[61.73, -0.73, 167.12]` | `left +Y (+4.51)` |
| **`0.15`** | **`True`** | `STABLE (BALANCED)` | `+38.49` | `+13.7°` | `11,870.4` | `[63.25, -0.97, 157.33]` | `rear -X (+48.60)` |
| **`0.35`** | **`True`** | `MARGINAL (NARROW STANCE)` | `+7.67` | `+2.6°` | `3,720.4` | `[65.12, 1.39, 170.52]` | `right -Y (+7.67)` |
| **`0.55`** | `False` | `UNSTABLE (WILL TIP)` | **`-0.69`** | `-0.2°` | `3,720.4` | `[61.40, 1.09, 164.47]` | `right -Y (-0.53)` |
| **`0.75`** | `False` | `UNSTABLE (WILL TIP)` | **`-2.36`** | `-0.8°` | `3,720.4` | `[65.71, 1.85, 167.78]` | `left +Y (-2.34)` |

### Honest Trade-Off & `v4.5` Next Step
- Widening the hip axle from `±38.0 mm` to `±52.5 mm` (`+14.5 mm`/side) to seat the thighs outside the chassis wall and the 4-bar rods outside the thigh armor eliminated **`100%`** of pairwise solid intersections (`0.0000 mm³`), **but** also pushed the feet outward from `±28.0 mm` to `±42.5 mm`.
- As a result, the inherited `-11°` lateral sway amplitude falls `0.53–2.34 mm` short of centering the CoM inside the single-stance foot edge at phases `0.55` and `0.75`.
- **Clean `v4.5` fix:** Increase lateral sway amplitude from `-11°` to `-14°` (or extend the foot medial flange `+5 mm` inward, since there is now `+35 mm` extra center gap between the widened feet), and verify servo/LiPo hardware mass inside `physics_engine.py`.

---

## 5. Mandatory Post-Loop Report
- **What I Need / Wish I Had:**
  - Physical print of `trex_v4_4_00_coupon_varABC.stl` + `trex_v4_4_09_ankles_pair.stl` / `trex_v4_4_10_feet_pair.stl` to verify `0.30 mm`/side double-shear clevis running fit on Bambu P1S with your actual PLA filament.
  - Confirmation on whether you want `v4.5` to keep the wider `±42.5 mm` stance with `-14°` sway / wider medial foot flanges OR slim the thigh outer armor plate so hips can tuck closer to `±46 mm`.
- **Anything Running Wrong or Out of Sync:**
  - `build_trex_v4_walker.py` (`v4.3`) was intentionally left untouched as the baseline.
  - `designs/INDEX.md`, `BACKLOG.md`, `TRACKER.md`, and `critic_ralph/reviews/*` were intentionally NOT edited per task boundaries.
  - `dfm_engine.py` emitted harmless NumPy `RuntimeWarning` matmul warnings inside `find_best_print_orientation()` (unrelated to `v4.4` geometry).
