# T-Rex v3.2 Cloth-Sleeve Cut Pattern & Collar Anchor Spec (`synthesize`)

- **Topic / Question:** Synthesize exact 4-way stretch cloth-sleeve patterning (front neck rib #9, rear chest-collar rib #0, S-curve arc lengths, `10–20%` negative-ease stretch margins for `200–320 GSM` matte 4-way stretch nylon-spandex / cotton-lycra, ventral hidden seam & seam allowance) and zero-snag skull/chest collar anchor strategy for T-Rex `v3.2` smooth ribs (`outputs/trex_v3_2_organic/`, `build_trex_v3_2_organic.py`, `rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md`, `ref_ralph/teardowns/001_trex_drive_videos_teardown.md`) across `±35–40° yaw` & `-25° to +22° pitch`.
- **Verdict:** UPDATED
- **Novelty Score (0–5):** 4 *(Exact elliptic-integral + 3D S-curve kinematics caught two concrete CAD/patterning traps: **(1)** the dorsal ridge (`139.98 mm`) is **`42.4%` longer** than the ventral ridge (`98.27 mm`), so a flat uniform trapezoid at `15%–20%` ease pushes dorsal strain to **`+49.9%–59.3%`** at `+22°` pitch (near/past fabric rating) while leaving ventral throat slack; and **(2)** `crown_width = 9.2 mm` produces **`-0.14` to `-0.98 mm` ventral inter-rib overlap** even in neutral pose at ribs `4→7` (`-2.14 mm` at `+22°` pitch).)*
- **Decision Impact:**
  - **Recommended Pattern (Option B — Contoured 1-Piece Sleeve, `15%` circumferential / `12%` axial negative ease):**
    - **Sewn body:** Rear width **`195.2 mm` (`7.68 in`)**, Front width **`136.3 mm` (`5.37 in`)**, Dorsal center length **`123.2 mm` (`4.85 in`)**, Lateral mid length **`104.5 mm` (`4.11 in`)**, Ventral seam edges **`86.5 mm` (`3.40 in`)** *(gentle `+18.4 mm` dorsal bow at each collar end)*.
    - **Flat cut incl. SA (`+6 mm` / `1/4 in` side seam allowance; `+15 mm` / `0.59 in` anchor cuff each end):** Rear **`207.2 mm` (`8.16 in`)**, Front **`148.3 mm` (`5.84 in`)**, Dorsal **`153.2 mm` (`6.03 in`)**, Lateral **`134.5 mm` (`5.29 in`)**, Ventral **`116.5 mm` (`4.59 in`)**.
    - **Strain verification (`±40° yaw`, `-25° to +22° pitch`):** Circumferential **`+17.6%`** neutral; axial **`+2.4% to +26.5%`** dorsal/ventral (always taut, zero bunching!) and **`-6.9% to +34.3%`** lateral (comfortable margin inside `≥50%` stretch rating).
  - **Quick Prototype Fallback (Option A — Straight 1-Piece Trapezoid, `10%` negative ease):**
    - **Sewn body:** **`206.6 × 144.3 × 106.3 mm`** (`8.14 × 5.68 × 4.18 in`)
    - **Flat cut w/ SA (`+6 mm`/side, `+15 mm`/end):** **`218.6 × 156.3 × 136.3 mm`** (`8.61 × 6.15 × 5.37 in`) — safe `+41.6%` peak dorsal strain at `+22°` pitch, minor ventral slack absorbed by rib curvature.
  - **Sewing & Gluing Order:**
    1. Cut with **greatest-stretch grain circumferential** (4-way stretch; orient primary warp/stretch perpendicular to spine centerline).
    2. Sew the single **ventral (`6 o'clock`) longitudinal seam** right-sides-together with a **4-thread serger** or **narrow stretch zig-zag (`2.5 mm × 2.5 mm`, ballpoint `75/11–90/14` needle)** at `6 mm` (`1/4 in`) SA; press/tack seam flat inside (no exterior ridge).
    3. Slide sleeve over ribs `#9 → #0` seam-down; align dorsal crest with rib midlines (`a = +π/2`).
    4. Anchor **rear chest cuff (`15 mm`)** first inside/behind rib #0 groove using **hidden flat silicone O-ring or `2.5 mm` braided shock-cord** (or low-profile zip-tie with head tucked ventrally); optional light bead of **flexible fabric adhesive (`Fabri-Tac` / `E6000`)** on the **rigid collar lip only** (never on moving ribs).
    5. Pull gently forward to **tension**, cycle DX8 servo test (`±35–40° yaw`, `-25° to +22° pitch`, `0–40° jaw`), then tuck **front skull cuff (`15 mm`)** into rear skull collar cavity (`sd_ellipsoid(-19,0,16, 18.5,20.0,17.5)`) locked by an elliptical snap-fit retention ring.
  - **Top 3 Highest-Leverage Next Studio Actions:**
    1. **Fix `v3.2` ventral rib interference (`-0.98 mm` neutral / `-2.14 mm` @ `+22°`):** Taper ventral crown thickness on ribs `#4–#7` from `9.2 mm` → `6.4–6.8 mm` (keeping `R ≥ 3.0 mm` outer fillet) or increase spline spacing by `+1.5–2.0 mm` so ribs never click or pinch fabric during nose-down pitch.
    2. **Add integral collar anchor lips in `v3.3` CAD:** Print a `3.0 × 2.5 mm` filleted retaining groove behind chest rib `#0` and a matching **snap-fit elliptical retention ring (`0.25–0.30 mm` clearance)** inside the skull rear cavity for tool-less, glue-free sleeve swaps.
    3. **Cut & test-drape Option B muslin/scuba swatch on `trex_v3_2_neck_rib_sample.stl`:** Verify exact stretch recovery and matte light-absorption of your local `200–320 GSM` nylon-spandex / cotton-lycra fabric before printing the final skull/chest.

---

## 1. Exact Tapered Rib Perimeters (`build_trex_v3_2_organic.py`)

Source parameters: `n_ribs = 10` (`f = i / 9`), `ry = 35.0 → 23.0 mm`, `rz = 30.0 → 20.0 mm`, `tube = 4.0 mm` (`ry_o = ry + 4.0`, `rz_o = rz + 4.0`), `crown_width = 2 × 4.0 × 1.15 = 9.2 mm`, `px = 28 + 96f`, `pz = 14 + 34·sin(0.92πf) + 18f`, `pitch_deg = -26 + 48f`. Perimeters computed via exact complete elliptic integral of the second kind (`scipy.special.ellipe`) and cross-checked against the exported 44-segment polygon (`n_maj = 44`).

| Rib # | `f` | `ry` (mm) | `rz` (mm) | `ry_o` (mm) | `rz_o` (mm) | `P_ctr` (mm) | `P_out` Exact (mm / in) | `P_poly44` (mm) | `px` (mm) | `pz` (mm) | Pitch (°) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0 (Chest)** | 0.000 | 35.00 | 30.00 | **39.00** | **34.00** | 204.51 | **229.61** (9.04 in) | 229.41 | 28.00 | 14.00 | -26.00 |
| 1 | 0.111 | 33.67 | 28.89 | 37.67 | 32.89 | 196.81 | 221.91 (8.74 in) | 221.72 | 38.67 | 26.73 | -20.67 |
| 2 | 0.222 | 32.33 | 27.78 | 36.33 | 31.78 | 189.12 | 214.22 (8.43 in) | 214.03 | 49.33 | 38.37 | -15.33 |
| 3 | 0.333 | 31.00 | 26.67 | 35.00 | 30.67 | 181.42 | 206.52 (8.13 in) | 206.35 | 60.00 | 47.92 | -10.00 |
| 4 | 0.444 | 29.67 | 25.56 | 33.67 | 29.56 | 173.73 | 198.83 (7.83 in) | 198.66 | 70.67 | 54.62 | -4.67 |
| 5 | 0.556 | 28.33 | 24.44 | 32.33 | 28.44 | 166.03 | 191.13 (7.52 in) | 190.97 | 81.33 | 57.98 | +0.67 |
| 6 | 0.667 | 27.00 | 23.33 | 31.00 | 27.33 | 158.34 | 183.44 (7.22 in) | 183.28 | 92.00 | 57.87 | +6.00 |
| 7 | 0.778 | 25.67 | 22.22 | 29.67 | 26.22 | 150.64 | 175.75 (6.92 in) | 175.60 | 102.67 | 54.50 | +11.33 |
| 8 | 0.889 | 24.33 | 21.11 | 28.33 | 25.11 | 142.95 | 168.05 (6.62 in) | 167.91 | 113.33 | 48.42 | +16.67 |
| **9 (Skull)** | 1.000 | 23.00 | 20.00 | **27.00** | **24.00** | 135.25 | **160.36** (6.31 in) | 160.22 | 124.00 | 40.46 | +22.00 |

- All 4 internal tendon pushrods (`(0, ±16)` and `(±18, 0)` scaled by `1 − 0.35f`) sit safely **inside** every rib perimeter — **zero fabric snagging** against pushrods.

---

## 2. Exact S-Curve Arc Lengths & Inter-Rib Clear Gaps

| Meridian (rib #0 → #9) | Continuous Integral (mm / in) | 10-Rib Chord (mm) | Notes |
| :--- | :---: | :---: | :--- |
| **Centerline** | **118.11** (4.65 in) | 117.93 | Mean rib step `13.10 mm` (mean clear gap `3.90 mm`) |
| **Dorsal (`a = +π/2`)** | **139.98** (5.51 in) | 139.81 | **`+42.4%` longer** than ventral; max clear gap `9.84 mm` (`0→1`) |
| **Ventral (`a = -π/2`)** | **98.27** (3.87 in) | 98.10 | **`-0.14` to `-0.98 mm` overlap** at `4→5`, `5→6`, `6→7` (`crown = 9.2 mm`) |
| **Lateral (`a = 0, π`)** | **118.73** (4.67 in) | 118.56 | Symmetric left/right neutral baseline |

> **CAD Overlap Flag:** At `crown_width = 9.2 mm`, ventral segments drop to `9.06 mm` (`4→5`), `8.22 mm` (`5→6`), and `8.58 mm` (`6→7`) in **neutral pose**, tightening to **`7.06 mm`** (`-2.14 mm` collision!) at **`+22°` nose-down pitch**. Outer cloth surface stays smooth, but internal ribs should trim ventral crown or add `+1.5–2.0 mm` pitch margin in `v3.3`.

---

## 3. Pitch / Yaw Extreme Stretch-Margin Check (Distributed Across 9 Joints)

| Articulated Pose | Dorsal (mm / Δ%) | Ventral (mm / Δ%) | Left (mm / Δ%) | Right (mm / Δ%) | Min Ventral Seg (mm) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Neutral | 139.81 (+0.0%) | 98.10 (+0.0%) | 118.56 (+0.0%) | 118.56 (+0.0%) | 8.22 |
| Pitch `-25°` (nose up) | 127.73 (-8.6%) | **109.34 (+11.5%)** | 118.56 (+0.0%) | 118.56 (+0.0%) | 9.55 |
| Pitch `+22°` (nose down) | **150.50 (+7.6%)** | 88.51 (-9.8%) | 118.56 (+0.0%) | 118.56 (+0.0%) | **7.06** |
| Yaw `±35°` | 139.80 (-0.0%) | 98.12 (+0.0%) | 99.99 (-15.7%) | 137.56 (+16.0%) | 8.22 |
| Yaw `±40°` | 139.79 (-0.0%) | 98.12 (+0.0%) | 97.38 (-17.9%) | **140.30 (+18.3%)** | 8.22 |
| Worst `+22°` P + `+40°` Y | **150.47 (+7.6%)** | 88.54 (-9.8%) | 97.48 (-17.8%) | 140.23 (+18.3%) | **7.06** |
| Worst `-25°` P + `+40°` Y | 127.73 (-8.6%) | **109.36 (+11.5%)** | 97.29 (-17.9%) | **140.36 (+18.4%)** | 9.55 |

---

## 4. Cut-Pattern Matrix (`200–320 GSM` Matte 4-Way Stretch, `≥50%` Recovery)

### 4.1 Straight 1-Piece Trapezoid Comparison (Centerline-Based)
| Neg. Ease | Sewn Rear W (`mm / in`) | Sewn Front W (`mm / in`) | Sewn Body L (`mm / in`) | Cut w/ SA (`+6`/side, `+15`/end) | Circ. Strain (Neutral) | Axial Strain Range (Worst Pose) | Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **10%** | 206.6 (8.14 in) | 144.3 (5.68 in) | 106.3 (4.18 in) | **218.6 × 156.3 × 136.3 mm** | +11.1% | -16.7% to **+41.6%** | Safe quick prototype (minor ventral slack) |
| **15%** | 195.2 (7.68 in) | 136.3 (5.37 in) | 100.4 (3.95 in) | **207.2 × 148.3 × 130.4 mm** | +17.6% | -11.8% to **+49.9%** | Borderline dorsal peak at `+22°` pitch |
| **20%** | 183.7 (7.23 in) | 128.3 (5.05 in) | 94.5 (3.72 in) | **195.7 × 140.3 × 124.5 mm** | +25.0% | -6.3% to **+59.3%** | **Exceeds 50%** — avoid for straight cut |

### 4.2 Recommended: Contoured 1-Piece Sleeve (`15%` Circ. / `12%` Axial Neg. Ease)
- **Circumference:** Sewn `W_rear = 195.2 mm` (`7.68 in`), `W_front = 136.3 mm` (`5.37 in`) | Cut w/ `6 mm` (`1/4 in`) side SA: **`207.2 mm` (`8.16 in`)** rear, **`148.3 mm` (`5.84 in`)** front.
- **Contoured Meridian Lengths (Sewn / Cut w/ `+15 mm` collar cuff each end):**
  - **Dorsal center:** `123.2 mm` (`4.85 in`) / **`153.2 mm` (`6.03 in`)** → strain **`+3.7%` to `+22.2%`** (neutral `+13.6%`)
  - **Ventral seam edges:** `86.5 mm` (`3.40 in`) / **`116.5 mm` (`4.59 in`)** → strain **`+2.4%` to `+26.5%`** (neutral `+13.6%`)
  - **Lateral midlines:** `104.5 mm` (`4.11 in`) / **`134.5 mm` (`5.29 in`)** → strain **`-6.9%` to `+34.3%`** (neutral `+13.6%`)
- **Shape note:** Draw smooth cosine-blended arcs bowing outward by **`+18.4 mm`** at dorsal center relative to the ventral edges on each end (or split `50/50` into a soft curved collar hem).

---

## 5. Seam Placement & Zero-Snag Collar Anchor Spec
- **Hidden Seam:** Single ventral (`6 o'clock`) seam; trim excess SA to `5–6 mm` after overlocking. No dorsal or lateral seams.
- **Chest Collar (Rear, Rib #0):** Rib #0 (`ry_o=39, rz_o=34`) sits proud of the chest forward cutout (`R=28 mm`). Wrap the `15 mm` cuff onto a smooth recessed collar lip (`R ≥ 1.5 mm`), secured by a **flat silicone O-ring / `2.5 mm` braided shock-cord** (or zip-tie with head tucked at `6 o'clock`).
- **Skull Collar (Front, Rib #9):** Rib #9 (`ry_o=27, rz_o=24`) feeds directly into the rear skull cavity (`sd_ellipsoid(-19,0,16, 18.5,20.0,17.5)`). Fold the `15 mm` cuff inward around a **snap-fit elliptical retention ring** seated inside the skull cavity so zero hardware, raw fabric edges, or glue beads are ever exposed during `±40° yaw` & `-25° to +22° pitch`.
- **Anti-Snag Check:** Confirm **zero** protruding screw heads, zip-tie tails, or sharp edges on outer faces; apply fabric-safe silicone lube spray lightly if desired on high-friction matte cotton-lycra during break-in.
