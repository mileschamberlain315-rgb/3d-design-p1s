# T-Rex v4.5 Balance-Polish Report (`trex_v45_balance_polish`)

- **Lane:** Producer (`worker_ralph/`) → Verification Findings (`ralph_part3_self_improving/findings/`)
- **Candidate Script:** [build_trex_v4_4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_4_walker.py) (`v4.5` balance polish applied on top of `v4.4` clearance fixes)
- **Baseline Preserved Untouched:** [build_trex_v4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) (`v4.3` unmodified)
- **Output Directory:** [outputs/trex_v4_4_walker/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v4_4_walker) (`12` printable plates + `trex_v4_4_assembled_walker.stl` + `metrics.json`)
- **Prior Report:** [trex_v44_clearance_fix.md](file:///Users/mileschamberlain/3d-design-p1s/ralph_part3_self_improving/findings/trex_v44_clearance_fix.md)
- **Tooling:** `product_studio/.venv/bin/python` (`trimesh` + `manifold3d`, `app/dfm_engine.py`, `app/physics_engine.py`)
- **Triple Crown Verdict:** **`PASS (DIGITAL)`** — **`0.0000 mm³`** pairwise collisions across all `30` shells × `5` core gait phases (`2,175` checks, plus `2` bonus phases `0.70`/`0.90` = `3,045` checks), **`20 / 20`** positive bipedal stability (polymer-only AND `+300.4 g` RC hardware), **`12 / 12`** watertight P1S plates (`<= 240 mm`, `0` floating shells, `0` sealed negative voids).
- **Overall Release Status:** **`DRAFT / READY FOR PHYSICAL PRINT GATE`** (NOT `SHIP` — no physical print logged in `idea-to-print/07_track/TRACKER.md` yet; `8/12` plates flag `oh45 > 10%` for tree supports on organic arches/sockets).

---

## 1. Root-Cause Diagnosis & Changes Applied (`v4.4` → `v4.5`)

Widening the hip axle from `±38.0` to `±52.5 mm` in `v4.4` eliminated all pairwise intersections, but pushed the feet outward (`27.75 mm` inner L/R dead-air gap). A pure sinusoidal sway (`-11.0° * sin(phase - 54°)`) only reached `31%` of peak roll at `0.05` away from double-stance (`gp=0.10, 0.20, 0.60, 0.70`), leaving **`12 / 20`** polymer-only phases stable (`min = -10.36 mm` at `gp=0.70`) — including `-0.69 mm` (`0.55`) and `-2.36 mm` (`0.75`) in the 5-phase sample.

Two minimal, physically realistic changes fixed all 20 phases with generous clearance:
1. **Medial foot pad extension (`+6.0 mm` inward)** in `build_v4_foot()`:
   - `med_pad_w = 20.0 * fw + 6.0`, `med_pad_cy = -side * (14.5 * fw + 3.0)`
   - Double-shear ankle ears left **completely unchanged** at `Y = ±12.4 mm` (`19.3 mm` inner gap).
   - Single-stance foot support polygon area increased from `3,720.4 mm²` → `3,989.2 mm²` while keeping L/R foot gap `>= 19.12 mm`.
2. **Smooth weight-transfer lateral hip-roll sway** in `build_posed_parts()`:
   - Replaced `-11.0 * math.sin(phase - math.radians(54.0))` with:
     ```python
     sway_s = math.sin(phase - math.radians(54.0))
     body_roll_deg = -12.0 * math.tanh(2.5 * sway_s) / math.tanh(2.5)
     ```
   - Shifts CoM onto the stance foot earlier through the double-stance transitions while only increasing peak body roll by `+1.0°` (`11.0°` → `12.0°`).

---

## 2. Before vs. After Comparison (`v4.3` → `v4.4` → `v4.5`)

| Metric | `v4.3` Baseline | `v4.4` Clearance-Fix | `v4.5` Balance-Polish | Status |
| :--- | ---: | ---: | ---: | :--- |
| Assembled tris / bbox (`mm`) | `85,446` / `521.4 × 118.0 × 220.1` | `80,600` / `645.9 × 159.5 × 230.6` | **`80,584` / `645.9 × 159.5 × 230.6`** | — |
| Core 5-phase collisions (`2,175` pairs) | `37` hits / `86,810–88,231 mm³` | `0` hits / `0.0000 mm³` | **`0` hits / `0.0000 mm³`** | **`PASS`** |
| Bonus `0.70` / `0.90` collisions (`870` pairs) | — | — | **`0` hits / `0.0000 mm³`** | **`PASS`** |
| Stability (polymer-only, 20 phases) | `20/20` *(clashing)* | `12/20` (`min -10.36 mm @ 0.70`) | **`20/20` (`min +3.01 mm @ 0.70`)** | **`PASS`** |
| Stability (`+300.4 g` RC hw, 20 phases) | — | `12/20` (`min -10.37 mm @ 0.70`) | **`20/20` (`min +1.96 mm @ 0.70`)** | **`PASS`** |
| P1S plates watertight / `<=240 mm` / exact shells | `12/12` | `12/12` | **`12/12`** | **`PASS`** |
| Floating shells / sealed negative voids | `0 / 0` | `0 / 0` | **`0 / 0`** | **`PASS`** |
| Total estimated print mass (`metrics.json` / `dfm_engine`) | — | `~554.2 g` / `628.6 g` | **`~555.7 g` / `630.3 g`** | — |

---

## 3. Pairwise `manifold3d` Collision Audit (`30` Shells, `435` Pairs/Phase)

| Gait Phase (`gait_phase`) | Body Pitch (°) | Body Roll (°) | Body Bob Z (mm) | Shells | Non-WT | Pairs Checked | AABB Candidates | Hits (`>0.0001 mm³`) | Total Overlap (`mm³`) |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`0.00`** *(core)* | `-4.000` | `+11.744` | `+4.500` | `30` | `0` | `435` | `34` | **`0`** | **`0.0000`** |
| **`0.15`** *(core, default)* | `-0.671` | `-0.000` | `-1.391` | `30` | `0` | `435` | `30` | **`0`** | **`0.0000`** |
| **`0.35`** *(core)* | `-7.329` | `-11.955` | `-1.391` | `30` | `0` | `435` | `36` | **`0`** | **`0.0000`** |
| **`0.55`** *(core)* | `-1.943` | `-10.940` | `+3.641` | `30` | `0` | `435` | `34` | **`0`** | **`0.0000`** |
| **`0.75`** *(core)* | `-4.000` | `+10.940` | `-4.500` | `30` | `0` | `435` | `34` | **`0`** | **`0.0000`** |
| **`0.70`** *(bonus, tightest margin)* | `-1.943` | `+7.886` | `-3.641` | `30` | `0` | `435` | `34` | **`0`** | **`0.0000`** |
| **`0.90`** *(bonus, peak roll)* | `-7.329` | `+12.000` | `+1.391` | `30` | `0` | `435` | `34` | **`0`** | **`0.0000`** |

**Core 5-phase total:** `2,175` pairs checked, **`0` hits**, **`0.0000 mm³`**.
**With bonus phases:** `3,045` pairs checked, **`0` hits**, **`0.0000 mm³`**.

---

## 4. `physics_engine.py` Bipedal Stability — ALL `20 / 20` Gait Phases

*(Material: Bambu PLA Basic, `3` walls, `20%` infill. RC hardware = `300.4 g` exact rig from `product_studio/app/generators/product_studio.py`: `2× DS3218MG 60 g`, `MG996R 55 g`, `MG90S 13.4 g`, `2S 1500mAh LiPo 90 g`, `Lemon Rx + 8A UBEC 22 g` transformed via `body_T`/`T_skull` + `bed_shift_mm`.)*

| Gait Phase | Polymer Margin (`mm`) | Polymer Tip Angle (°) | Polymer Stable? | `+300.4 g` RC Margin (`mm`) | RC Tip Angle (°) | RC Stable? | Support Area (`mm²`) |
| :---: | ---: | ---: | :---: | ---: | ---: | :---: | ---: |
| `0.00` | `+15.65` | `+5.3°` | **`True`** | `+15.67` | `+5.4°` | **`True`** | `3,989.2` |
| `0.05` | `+14.23` | `+4.9°` | **`True`** | `+14.00` | `+4.9°` | **`True`** | `3,989.2` |
| `0.10` | `+7.26` | `+2.6°` | **`True`** | `+6.87` | `+2.5°` | **`True`** | `3,989.2` |
| `0.15` | `+38.49` | `+13.8°` | **`True`** | `+40.81` | `+14.8°` | **`True`** | `11,870.4` |
| `0.20` | `+3.22` | `+1.1°` | **`True`** | `+2.10` | `+0.7°` | **`True`** | `3,989.2` |
| `0.25` | `+13.27` | `+4.5°` | **`True`** | `+12.44` | `+4.3°` | **`True`** | `3,989.2` |
| `0.30` | `+15.02` | `+5.0°` | **`True`** | `+15.36` | `+5.2°` | **`True`** | `3,989.1` |
| `0.35` | `+15.43` | `+5.2°` | **`True`** | `+15.81` | `+5.4°` | **`True`** | `3,989.1` |
| `0.40` | `+15.65` | `+5.3°` | **`True`** | `+15.97` | `+5.4°` | **`True`** | `3,989.1` |
| `0.45` | `+15.89` | `+5.4°` | **`True`** | `+16.06` | `+5.5°` | **`True`** | `3,989.2` |
| `0.50` | `+15.89` | `+5.4°` | **`True`** | `+15.83` | `+5.5°` | **`True`** | `3,989.2` |
| `0.55` | `+14.46` | `+5.0°` | **`True`** | `+14.16` | `+5.0°` | **`True`** | `3,989.2` |
| `0.60` | `+7.50` | `+2.6°` | **`True`** | `+7.03` | `+2.5°` | **`True`** | `3,989.2` |
| `0.65` | `+38.34` | `+13.7°` | **`True`** | `+40.71` | `+14.8°` | **`True`** | `11,870.4` |
| `0.70` | **`+3.01`** | **`+1.0°`** | **`True`** | **`+1.96`** | **`+0.7°`** | **`True`** | `3,989.2` |
| `0.75` | `+13.04` | `+4.4°` | **`True`** | `+12.30` | `+4.2°` | **`True`** | `3,989.2` |
| `0.80` | `+14.79` | `+5.0°` | **`True`** | `+15.20` | `+5.2°` | **`True`** | `3,989.2` |
| `0.85` | `+15.20` | `+5.1°` | **`True`** | `+15.65` | `+5.3°` | **`True`** | `3,989.1` |
| `0.90` | `+15.41` | `+5.2°` | **`True`** | `+15.81` | `+5.4°` | **`True`** | `3,989.1` |
| `0.95` | `+15.66` | `+5.3°` | **`True`** | `+15.90` | `+5.4°` | **`True`** | `3,989.2` |

*Notes:*
- `gp=0.20` and `gp=0.70` are the tightest single-stance transition phases (`+3.22` / `+3.01 mm` polymer-only; `+2.10` / `+1.96 mm` with RC hardware) — well inside the support hull, though in the `MARGINAL (NARROW STANCE)` band for real-world dynamic walking.
- Every other single-stance phase (`16/20`) has `+6.87 mm` to `+16.06 mm` margin, and double-stance (`0.15`, `0.65`) has `+38.34 mm` to `+40.81 mm`.

---

## 5. `dfm_engine.py` Audit — All `12 / 12` Printable P1S Plates

| Plate File | `overall_pass` | Score (%) | Watertight | `<= 240 mm` | Shells | Float / Voids | `min_bed` (`mm²`) | `oh > 45°` (%) | `oh > 60°` (%) | Mass (`g`) |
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
| `trex_v4_4_10_feet_pair.stl` | **`True`** | `100.0` | `True` | `True` | `2/2` | `0 / 0` | `2,997.4` | `1.34%` | `0.74%` | `37.1` |
| `trex_v4_4_11_tail_segments.stl` | **`True`** | `100.0` | `True` | `True` | `10/10` | `0 / 0` | `176.7` | `7.95%` | `6.72%` | `93.1` |

*Total `dfm_engine` printed mass (PLA, 3 walls, 15% infill): `630.3 g` (quick `metrics.json` estimate: `~555.7 g`).*
*Only the `oh45_pct <= 10%` check fails on the 8 organic/bracket plates (unchanged from `v4.4`, handled by tree supports).*

---

## 6. Mandatory Post-Loop Report
- **What I Need / Wish I Had:**
  - Physical test print of `trex_v4_4_00_coupon_varABC.stl`, `trex_v4_4_09_ankles_pair.stl`, and `trex_v4_4_10_feet_pair.stl` on Bambu P1S to confirm the `0.30 mm`/side double-shear clevis fit and flat medial foot pad adhesion.
  - Firmware note for real hardware: program the MG996R hip-roll sway channel with the smooth `tanh`-shaped weight-transfer curve (`-12.0° * tanh(2.5 * sin(phase - 54°)) / tanh(2.5)`) rather than a raw sine wave.
- **Anything Running Wrong or Out of Sync:**
  - `build_trex_v4_walker.py` (`v4.3`) was left untouched as the baseline.
  - `product_studio/app/generators/product_studio.py` still points its `trex_walking_mech` label/text at `v4.3` — syncing the Studio Hub / product generator to `v4.5` is a clean follow-up for the Website/Hub lane.
  - `designs/INDEX.md`, `BACKLOG.md`, `TRACKER.md`, and `critic_ralph/reviews/*` were intentionally NOT edited per task boundaries.
