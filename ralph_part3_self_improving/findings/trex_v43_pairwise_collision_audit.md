# T-Rex v4.3 Pairwise `manifold3d` Collision Audit (`trex_v43_pairwise_collision_check`)

- **Lane:** Part 3 — Self-Improving Verification (`ralph_part3_self_improving/findings/`)
- **Artifacts Audited:**
  - `outputs/trex_v4_walker/trex_v4_assembled_walker.stl` (`85,446` faces, bbox `521.41 × 118.00 × 220.09 mm`)
  - `worker_ralph/cad/build_trex_v4_walker.py` (exact posed per-shell manifolds rebuilt read-only via module import)
- **Benchmark Standard:** Design `#007 v1.2` (`hoist_007_v12_clearance_fix_verify.md`) — **`0.0000 mm³`** total pairwise intersection across all 120 pairs × 5 articulation angles.
- **Tooling:** `product_studio/.venv/bin/python` (`trimesh` + `manifold3d` exact boolean intersection, AABB broadphase → exact volume & centroid).
- **Verdict:** **`FAIL`** — **`37 / 435` pairs intersect (`86,810.43 – 88,231.09 mm³` total solid overlap)** in every single audited gait phase, versus `#007 v1.2`'s **`0.0000 mm³`**.

---

## 1. Executive Summary

| Metric | Value | Standard (`#007 v1.2`) | Status |
| :--- | ---: | ---: | :--- |
| Connected manifold shells (`trex_v4_assembled_walker.stl`) | **`30`** (`30/30` watertight) | `16` (`16/16` watertight) | `PASS` |
| Rebuilt named posed shells per phase | **`30`** (`0` non-watertight) | `16` (`0` non-watertight) | `PASS` |
| Unique pairs checked per phase (`30 × 29 / 2`) | **`435`** | `120` | — |
| Total pair checks across 5 gait phases | **`2,175`** | `600` | — |
| Non-zero intersections (`> 0.0001 mm³`) per phase | **`37`** | **`0`** | **`FAIL`** |
| Total overlap volume across 5 phases (`mm³`) | **`86,810.43 – 88,231.09 mm³`** (`86.8–88.2 cm³`) | **`0.0000 mm³`** | **`FAIL`** |
| Worst single-pair overlap volume | **`13,594.03 mm³`** (`chassis <-> rib_l`) | `0.0000 mm³` | **`FAIL`** |
| Worst overlap % of smaller shell | **`76.99%`** (`thigh_l <-> rod_l`) | `0.00%` | **`FAIL`** |

> **Key Takeaway:** Although `trex_v4_assembled_walker.stl` is **30/30 watertight** and the 12 printable plates pass P1S DFM checks, the **kinematic assembly & joint clevis offsets** in `assemble_v4_walker()` embed virtually every mating joint inside its neighbor rather than seating with running clearance. Even static (pose-invariant) pairs like `chassis <-> rib_l` (`13.59 cm³`), `chassis <-> rib_r` (`5.01 cm³`), `skull <-> jaw` (`3.10 cm³`), `rib_l <-> arm_l` (`42.8%` of arm), and `rib_l <-> rib_r` (`0.82 cm³`) penetrate solidly at every phase.

---

## 2. Per-Phase Totals (5 Gait Phases)

| Gait Phase (`gait_phase`) | Body Pitch (°) | Body Roll (°) | Body Bob Z (mm) | Shells | Pairs Checked | AABB Candidates | Non-Zero Intersections | Total Overlap (`mm³`) | Non-Watertight |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`0.00`** | `-4.000` | `+8.899` | `+4.500` | `30` | `435` | `49` | **`37`** | **`86,810.4348`** | `0` |
| **`0.15`** *(default)* | `-0.671` | `0.000` | `-1.391` | `30` | `435` | `47` | **`37`** | **`87,688.7223`** | `0` |
| **`0.35`** | `-1.171` | `-10.443` | `-2.645` | `30` | `435` | `53` | **`37`** | **`87,800.4257`** | `0` |
| **`0.55`** | `-5.082` | `-5.002` | `-4.280` | `30` | `435` | `48` | **`37`** | **`86,868.5766`** | `0` |
| **`0.75`** | `-4.000` | `+6.466` | `-4.500` | `30` | `435` | `51` | **`37`** | **`88,231.0914`** | `0` |

*All 37 colliding pairs persist at all 5 gait phases (`0` pairs cleared by motion). Notice the default pose `0.15` has `body_roll = 0.000°`, matching the exported `trex_v4_assembled_walker.stl`.*

---

## 3. Complete Table of All 37 Colliding Pairs

Ranked by peak overlap volume across the 5 audited phases. `STATIC` means overlap varies by `< 5.0 mm³` across phases (pure geometric/offset clash); `GAIT-VAR` means overlap varies significantly with gait articulation. Centroids are reported at default phase `0.15` (pre-bed-shift walker coordinates, matching `build_trex_v4_walker.py`).

| # | Pair (`A <-> B`) | Type | Min Vol (`mm³`) | Max Vol (`mm³`) | Phase `0.15` (`mm³`) | % of Smaller Shell (`0.15`) | Intersection Centroid `[X, Y, Z]` (mm) |
| ---: | :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| 1 | `chassis <-> rib_l` | `STATIC` | `13,594.02` | `13,594.03` | `13,594.03` | `15.04%` | `[0.45, 17.99, 163.98]` |
| 2 | `chassis <-> thigh_l` | `GAIT-VAR` | `7,852.65` | `10,153.90` | `7,852.65` | `9.81%` | `[-8.46, 31.48, 122.76]` |
| 3 | `chassis <-> thigh_r` | `GAIT-VAR` | `7,799.59` | `9,690.27` | `9,690.27` | `12.10%` | `[-2.72, -31.51, 123.50]` |
| 4 | `rib_l <-> thigh_l` | `GAIT-VAR` | `2,521.88` | `5,052.79` | `2,521.88` | `3.15%` | `[-3.85, 41.40, 134.49]` |
| 5 | `chassis <-> rib_r` | `STATIC` | `5,010.00` | `5,010.01` | `5,010.01` | `8.31%` | `[1.03, -29.93, 157.46]` |
| 6 | `rib_r <-> thigh_r` | `GAIT-VAR` | `2,334.72` | `4,716.86` | `4,716.85` | `7.82%` | `[4.94, -41.70, 128.26]` |
| 7 | `thigh_l <-> shin_l` | `GAIT-VAR` | `4,364.98` | `4,708.40` | `4,546.63` | `14.69%` | `[7.16, 40.15, 70.06]` |
| 8 | `thigh_r <-> shin_r` | `GAIT-VAR` | `4,364.98` | `4,687.73` | `4,364.98` | `14.11%` | `[32.36, -40.00, 84.20]` |
| 9 | `chassis <-> tail_0` | `GAIT-VAR` | `4,280.98` | `4,286.68` | `4,282.95` | `9.44%` | `[-77.16, -0.19, 144.95]` |
| 10 | `thigh_r <-> rod_r` | `GAIT-VAR` | `3,352.85` | `3,440.68` | `3,416.05` | **`76.93%`** | `[9.53, -47.74, 118.35]` |
| 11 | `thigh_l <-> rod_l` | `GAIT-VAR` | `3,352.26` | `3,440.55` | `3,418.64` | **`76.99%`** | `[-5.35, 47.76, 106.73]` |
| 12 | `skull <-> jaw` | `STATIC` | `3,096.07` | `3,096.07` | `3,096.07` | `7.16%` | `[122.90, -0.02, 161.59]` |
| 13 | `neck_0 <-> neck_1` | `STATIC` | `2,409.51` | `2,409.51` | `2,409.51` | `10.75%` | `[84.66, 0.00, 160.69]` |
| 14 | `tail_0 <-> tail_1` | `GAIT-VAR` | `2,074.47` | `2,079.97` | `2,078.79` | `5.68%` | `[-102.03, -2.48, 147.30]` |
| 15 | `neck_1 <-> neck_2` | `STATIC` | `1,804.34` | `1,804.34` | `1,804.34` | `8.71%` | `[97.05, 0.00, 156.68]` |
| 16 | `tail_1 <-> tail_2` | `STATIC` | `1,774.92` | `1,779.34` | `1,779.34` | `6.14%` | `[-128.71, -5.73, 149.71]` |
| 17 | `shin_l <-> ankle_l` | `GAIT-VAR` | `1,528.09` | `1,551.68` | `1,551.68` | `13.04%` | `[-30.32, 37.00, 27.53]` |
| 18 | `shin_r <-> ankle_r` | `GAIT-VAR` | `1,527.83` | `1,547.65` | `1,527.83` | `12.85%` | `[24.07, -37.04, 27.61]` |
| 19 | `tail_2 <-> tail_3` | `STATIC` | `1,493.58` | `1,497.07` | `1,496.65` | `6.69%` | `[-154.37, -8.94, 153.11]` |
| 20 | `tail_3 <-> tail_4` | `STATIC` | `1,175.93` | `1,178.71` | `1,177.18` | `7.08%` | `[-179.30, -11.07, 157.28]` |
| 21 | `chassis <-> neck_0` | `STATIC` | `985.02` | `985.02` | `985.02` | `4.09%` | `[74.36, 0.00, 150.27]` |
| 22 | `tail_4 <-> tail_5` | `STATIC` | `883.16` | `885.17` | `883.16` | `7.47%` | `[-203.37, -11.32, 162.03]` |
| 23 | `rib_l <-> rib_r` | `STATIC` | `823.28` | `823.29` | `823.29` | `1.36%` | `[-0.50, -10.97, 179.64]` |
| 24 | `rib_r <-> arm_r` | `STATIC` | `781.64` | `781.64` | `781.64` | **`42.80%`** | `[58.10, -39.41, 120.27]` |
| 25 | `rib_l <-> arm_l` | `STATIC` | `781.64` | `781.64` | `781.64` | **`42.80%`** | `[58.10, 39.41, 120.27]` |
| 26 | `tail_5 <-> tail_6` | `STATIC` | `630.88` | `632.08` | `630.88` | `7.93%` | `[-226.41, -9.32, 167.15]` |
| 27 | `tail_6 <-> tail_7` | `STATIC` | `466.19` | `469.04` | `467.08` | `8.42%` | `[-247.98, -5.27, 172.37]` |
| 28 | `tail_7 <-> tail_8` | `STATIC` | `401.42` | `402.28` | `402.10` | `11.46%` | `[-268.79, 0.41, 177.72]` |
| 29 | `rib_l <-> rod_l` | `GAIT-VAR` | `147.41` | `387.13` | `147.41` | `3.32%` | `[-28.22, 46.49, 149.15]` |
| 30 | `ankle_l <-> foot_l` | `GAIT-VAR` | `168.95` | `340.88` | `177.79` | `1.50%` | `[-28.24, 32.89, -1.15]` |
| 31 | `rib_r <-> rod_r` | `GAIT-VAR` | `147.24` | `317.75` | `317.75` | `7.16%` | `[-4.88, -46.11, 131.48]` |
| 32 | `ankle_r <-> foot_r` | `GAIT-VAR` | `165.61` | `309.20` | `180.19` | `1.51%` | `[31.21, -33.13, -0.19]` |
| 33 | `tail_8 <-> tail_9` | `STATIC` | `268.71` | `270.66` | `270.66` | `17.00%` | `[-287.60, 6.46, 182.78]` |
| 34 | `neck_2 <-> skull` | `STATIC` | `242.55` | `242.55` | `242.55` | `1.17%` | `[103.65, -0.03, 172.41]` |
| 35 | `neck_2 <-> jaw` | `STATIC` | `160.00` | `160.00` | `160.00` | `0.77%` | `[114.93, 0.00, 160.92]` |
| 36 | `shin_l <-> rod_l` | `GAIT-VAR` | `3.48` | `97.47` | `97.47` | `2.19%` | `[8.76, 47.04, 75.77]` |
| 37 | `shin_r <-> rod_r` | `GAIT-VAR` | `3.77` | `85.99` | `3.77` | `0.09%` | `[35.30, -45.33, 93.76]` |

---

## 4. Root-Cause Grouping & Priority Fix Plan (to reach `#007 v1.2` `0.0000 mm³`)

1. **Torso / Ribcage / Chassis (`chassis <-> rib_l/r`, `rib_l <-> rib_r`, `rib_l/r <-> arm_l/r` — `21,000+ mm³` static):**
   - `rib_l` includes dorsal spine plates extending to `Y = -12 mm` (overlapping `chassis` spine rail AND `rib_r`), while inner mounting bars sit at `Y = ±36 mm` inside the `Y = ±34 mm` chassis frame. Forearms mount at `Y = ±40 mm` right through the rib lower arc (`42.8%` overlap).
   - **Fix:** Offset `rib_l/r` outer mounting flanges flush at `Y = ±34.5 mm` with `0.3 mm` bolt clearance, trim dorsal spine plates strictly to `Y >= +0.5 mm` on `rib_l` only, and add a shoulder boss clearing the rib arc for `arm_l/r`.
2. **Hip / Thigh / 4-Bar Linkage (`chassis <-> thigh_l/r`, `rib_l/r <-> thigh_l/r`, `thigh_l/r <-> rod_l/r`, `rib_l/r <-> rod_l/r` — `~30,000–35,000 mm³`):**
   - Thighs are mounted at `Y = ±38 mm` with `20 mm` medial width (`Y = ±28..±48 mm`), driving straight through the `Y = ±34 mm` chassis wall (`~8–10 cm³`/side) and `hip_boss`.
   - `rod_l/r` sits at `Y = ±48 mm`, directly intersecting the proud outer thigh armor plate (`Y = ±48..±59 mm`) for **`76.99%`** of the rod's volume!
   - **Fix:** Widen `hip_boss` spacer collar to seat thigh inner face outside chassis wall (`Y_inner >= 38.5 mm` with `0.5 mm` clearance), carve a hip cutout in `rib_l/r`, and push `rod_l/r` outboard of the thigh armor face (or recess a linkage channel on the thigh exterior).
3. **Knee / Ankle / Foot Clevises (`thigh <-> shin`, `shin <-> ankle`, `ankle <-> foot` — `~12,500 mm³`):**
   - All three joints have solid yoke/boss overlap (likely cheek widths narrower than inner tongue widths, or rounded strut ends protruding into clevis throats).
   - **Fix:** Apply the `#007 v1.2` double-shear clevis rule: `gap_inner = tongue_width + 0.6 mm` (`0.3 mm`/side running clearance) and verify pin-center-to-throat clearance at full stroke.
4. **Tail Chain (`chassis <-> tail_0` + 9 inter-segment joints — `~13,500 mm³`):**
   - `tail_0..9` spacing in `assemble_v4_walker()` (`-(seg_l * 0.5 + 4.5)` then `-(seg_l * 0.5 + 1.5)`) places each segment's body inside the preceding segment's clevis ears.
   - **Fix:** Match kinematic step length strictly to the actual pin-to-pin distance `L_pin` between front tongue bore (`seg_l*0.5 + 6.0`) and rear ear bore (`-seg_l*0.5 - 6.0`) with `0.3–0.4 mm` axial gap.
5. **Neck Chain & Jaw (`chassis <-> neck_0`, `neck_0 <-> neck_1 <-> neck_2`, `neck_2 <-> skull/jaw`, `skull <-> jaw` — `~8,700 mm³`):**
   - Same pin-to-pin step mismatch (`11.5 mm` pitch vs `24 mm` collar-to-collar bore span), plus `skull <-> jaw` (`3,096.07 mm³` static) where the mandible crossbar/rami intersect the skull maxilla/palate cavity.
   - **Fix:** Step neck segments at true clevis pin-to-pin distance and carve matching clearance recess in the skull cavity for the jaw crossbar.

---

## 5. Comparison to `#007 v1.2` Standard

- **`#007 v1.2` (`007_rc_engine_hoist`):** `120` pairs × `5` angles = `600` checks → **`0` collisions, `0.0000 mm³`** total interference.
- **`T-Rex v4.3` (`trex_v4_assembled_walker.stl`):** `435` pairs × `5` phases = `2,175` checks → **`37` colliding pairs in every phase, `86,810.43 – 88,231.09 mm³`** total interference.
- **Note on Prior Watertightness/DFM Reports:** This audit does **not** contradict `trex_v4_assembled_walker.stl` being 30/30 watertight; it reveals that watertight per-shell geometry is **necessary but not sufficient** for a printable/articulating assembly. Promoting `T-Rex v4.3` to mechanical `PASS` requires adding a pairwise `manifold3d` clearance gate (`0.0000 mm³`) matching `#007 v1.2`.
