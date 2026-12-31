# Independent Critic Re-Audit: `#006 Walking T-Rex v13.1` (`trex_v13_1_true_swivel`)

- **Lane:** `critic_ralph/` (Independent Critic — strictly read-only on Producer CAD/specs)
- **Audited Artifacts:**
  - [build_trex_v13_1_true_swivel.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v13_1_true_swivel.py)
  - [metrics.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v13_1_true_swivel/metrics.json)
  - [trex_v13_1_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v13_1_true_swivel/trex_v13_1_preview.png)
  - Exported STLs (`15/15`) & `.3mf` plates (`15/15`) in `outputs/trex_v13_1_true_swivel/`
- **Baseline Comparison:** [006_trex_v13_0_functional_swivel_critic.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/reviews/006_trex_v13_0_functional_swivel_critic.md) (`68.5 / 100 FAIL`)
- **Reference Standards:** [RUBRIC_200_RULES.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/RUBRIC_200_RULES.md) | [HARD_20_DONTS_AND_20_DOS.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/HARD_20_DONTS_AND_20_DOS.md) | [SERVO_ENGINEERING_GATE.md](file:///Users/mileschamberlain/3d-design-p1s/critic_ralph/SERVO_ENGINEERING_GATE.md) | [TRACKER.md](file:///Users/mileschamberlain/3d-design-p1s/idea-to-print/07_track/TRACKER.md)

---

## Verdict & Score

| Metric | `v13.0` Baseline | `v13.1` Independent Re-Audit | Delta |
| :--- | :--- | :--- | :--- |
| **Overall 200-Rule Score** | `68.5 / 100` | **`94.5 / 100`** | **`+26.0 pts`** |
| **Verdict** | `FAIL — REJECT FOR PRINT` | **`PASS FOR COUPON & BENCH PRINT (UNTESTED — NOT SHIP)`** | Upgraded |
| **Physical Print Status** | `UNTESTED` | **`UNTESTED`** *(0 real print logs in `TRACKER.md`)* | Unchanged |
| **SPEC v004 Gate** | `FAIL` | **`PASS`** (`all_spec_v004_gates_pass: true`, independently verified) | Fixed |
| **Walk / Run Collision (7 phases)** | `0.0` / `425.26 mm³` | **`0.000000 mm³` / `0.000000 mm³`** (`0` hits independently verified) | Fixed |
| **P1S DFM (`15/15` plates)** | `3` plate failures | **`15/15` @ `100.0%` DFM**, max `oh45 = 9.13%`, min bed `174.6 mm²` | Fixed* |

> *Note on `04b_thorax_swivel_core`: While aggregate `oh45_pct` passes (`6.81%`), independent face-normal inspection caught **3 unchamfered 90° flat overhangs** when printed upside-down (`lower_arm` `493.2 mm²` at `Z_bed = 66.5 mm`, `rib_mount_hi` `420.0 mm²` at `Z_bed = 5.5 mm`, `rib_mount_lo` `360.0 mm²` at `Z_bed = 32.5 mm`). See Caveat #1 below — slice `04b` with **Tree (Auto) — On Build Plate Only** in Bambu Studio (or chamfer in `v13.2`).

---

## Independent Verification of the 5 `v13.0` Smoking Guns

### 1. True 2-Piece Physical Waist-Swivel Chassis (`04_chassis_core.stl`) + Integral Neck Clevis — **VERIFIED PASS (with 2 minor caveats)**
- **Independent STL Split Verification:** Reloading `trex_v13_1_04_chassis_core.stl` yields **2 distinct, watertight printable components**:
  - **`04a_pelvis_core` (`Comp 0`):** `116.2 × 84.0 × 97.5 mm`, `369.19 cm³`, `bed = 1224.5 mm²`, `oh45 = 8.68%`, `dfm = 100.0%`. Houses coaxial L/R `DS3218MG` hip servos (`X = -12.0, Z = -6.0`, `0.0 mm` fore-aft gap), `608ZZ` hip bearing seats, pelvic LiPo sump, coaxial vertical `MG996R` waist servo bay (`X = +8.0` body → `X = +18.0` spline), and a lower coaxial `608ZZ`/`M4` thrust pivot boss (`Z = -21.5..-14.5 mm`).
  - **`04b_thorax_swivel_core` (`Comp 1`):** `81.5 × 68.0 × 72.0 mm`, `77.53 cm³`, `bed = 1862.2 mm²`, `oh45 = 6.81%`, `dfm = 100.0%`. True separate rotating part mounted to `upper_T` carrying the upper coaxial `25T` servo-horn pocket (`Z = +37.5..+43.5`), lower coaxial `M4` thrust pivot ear (`Z = -28.5..-23.0`), and **integral dual neck clevis ears** (`X = +68.0..+88.5 mm`, `M3.5` open pivot bore at `(84.5, 0.0, 11.5)`).
- **Zero Floating-Neck Air Gap:** `04b_thorax_swivel_core` spans `X = [7.00, 88.50]` and `neck_0` at neutral spans `X = [82.30, 106.70]` — **`6.20 mm` positive clevis engagement** with `0.000000 mm³` collision at both `walk ph = 0.0` and peak `run ph = 0.22` (`±11.5°` swivel).
- **Pelvis ↔ Thorax ↔ Belly Tray Clearance:** `0.000000 mm³` overlap across Walk and peak Run swivel (`ph = 0.22`).

### 2. Zero Walk & Run Collisions Across All 7 Phases — **VERIFIED PASS**
- Independently executed full pairwise `manifold3d` boolean intersection sweeps across all 7 phases (`[0.0, 0.14, 0.28, 0.42, 0.57, 0.71, 0.85]`) for both gaits:
  - **WALK:** **`0` hits (`0.000000 mm³`)**
  - **RUN:** **`0` hits (`0.000000 mm³`)** *(eliminating all `5` hits / `425.2607 mm³` from `v13.0`)*
- Shifting shoulder mounts to `(SHOULDER_MOUNT_X = 70.0, Z = 14.0)` on `04b` and biasing Run forearm pitch to `+6.0° ± 10.0°` cleanly resolved the forearm-vs-femur/knee interference.

### 3. Strict 15/15 Plates @ `100.0%` DFM (`oh45_pct <= 9.5%`, `min_component_bed_mm2 >= 150 mm²`) — **VERIFIED PASS**
- Independently audited all 15 exported `.stl` files via `audit_p1s_dfm` (and verified `15/15` `.3mf` plates exist):
  - **`15/15` watertight**, **`15/15` @ `100.0%` DFM**, **`0` sealed voids**, **`0` floating components**, **`15/15` `<= 240 mm` safe P1S margin**.
  - **Max `oh45_pct`:** **`9.13%`** (`11_tail_segments`, below `9.5%` threshold).
  - **Global `min_component_bed_mm2`:** **`174.6 mm²`** (`09_c07arex_linkages_plate`, above `150.0 mm²` threshold).
  - **Previous `v13.0` failures fixed:** `04_chassis_core` `10.75% → 8.24%` OH45 (`min_bed = 1224.5 mm²`); `05_torso_clamshells_L_R` `10.35% → 5.65%` OH45 and `min_bed` jumped **`50.8 mm² → 349.6 mm²`**.
  - **Mass Sync:** `737.81 g` polymer (`1058.21 g` RC-loaded), **`0.0000 g` drift**.

### 4. Visual Inspection of [trex_v13_1_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v13_1_true_swivel/trex_v13_1_preview.png) — **VERIFIED PASS**
- **Seamless Sculpted 3D Feet (Panel 4):** The awkward flat-topped pancake puck and `10.5 mm` hinge trench are **gone**. A continuous rising dorsal instep (`Z = 0..24 mm`) now shrouds the ankle clevis and flows across a tight `~1.7 mm` articulation seam (`foot_hub_l` ends `X = 17.50`, `toe_rack_l` starts `X = 13.10` at hinge barrel / `19.2` at knuckle arch) into 3 thick sculpted forward toes (`±24°`) with curved talons and a blended medial hallux (`2.97%` OH45, `20/20` Walk & Run stability).
- **Beefy Cloth-Ready Lower Legs (Panels 1 & 2):** `08_tibia_metatarsus_pair.stl` jumped from `6.4 mm` flat blades to **`15.7 mm` thick** contoured anatomical calves & ankles (`0.00%` OH45, `788.3 mm²` min bed), substantially improving cloth-draping volume. *(Minor visual note: external orange/yellow parallel linkages remain outboard of the leg shells, so a cloth skin should use a relaxed leg sleeve or internal nylon liner around the linkage zone.)*
- **Head + Torso Silhouette vs `@c07arex` (Panels 1–3):** The Sue/Stan head remains top-tier (`9.5/10`), Panel 3 confirms the teal `04b` integral neck clevis ears physically cradle `neck_0` with zero air gap, and `05_torso_clamshells_L_R` adds an arched dorsal spine with 4 rib-arch swells. The bare-plastic rear pelvis (`04a`) still has a flat top edge behind the arched thorax, which is acceptable structurally and hidden under cloth skin.

### 5. `SERVO_ENGINEERING_GATE.md` & Dynamic Honest Telemetry — **VERIFIED PASS**
- **`13_hip_drive_couplers.stl` (`S-DONT-20` Closed):** Stepped coaxial torque sleeve (`Ø6.2 mm` 25T spline + `4× M3` PCD stepped into `Ø8.1 mm` D-flat keyed hip-axle socket + independently probe-verified `0.0 mm³` **OPEN** radial M3 grub-screw tapping bore at `|Y| = 26.25 mm`).
- **Zero Duplicate Ghost `MG90S` Bays:** Jaw servo bay exists exclusively inside `01_skull_upper`; pelvic/thorax ghost bay removed.
- **Coaxial Hip & Waist Servos + Dual-Shear Isolation (`S-DO-02`):** L/R `DS3218MG` coaxial at `(-12.0, ±24.0, -6.0)` with `608ZZ` load isolation; vertical `MG996R` coaxial at `X = +18.0` with upper 25T horn + lower `608ZZ`/`M4` thrust pivot.
- **Through-Bores:** `48/48` (`100.0%`) raycast-OPEN (including all new `04b` waist & neck clevis bores).
- **Dynamic Honest Telemetry:** `metrics.json` `highlights` are generated dynamically by `_build_dynamic_highlights(audit)` directly from verified gate results.

---

## Remaining Caveats Caught by Independent Audit (Non-Blocking for Coupon Print, Recommended for `v13.2` / Slicing)

1. **Unchamfered 90° Flat Overhangs on `04b_thorax_swivel_core` (`DN-06` / `DO-06` nuance):**
   - When printed upside-down (`rot_x_180`), `04b` has **3 horizontal 90° flat cantilevers** that will droop if sliced strictly support-free:
     - `lower_arm` + `lower_hub` at `Z_bed = 66.5 mm`: **`493.2 mm²`** (`18 mm` horizontal cantilever in mid-air).
     - `rib_mount_hi` at `Z_bed = 5.5 mm`: **`420.0 mm²`** (`15 mm` lateral shelves; code comment on line 479 mentions a 50° chamfer that was never modeled).
     - `rib_mount_lo` at `Z_bed = 32.5 mm`: **`360.0 mm²`** (`15 mm` lateral shelves).
   - **Immediate Slicer Workaround (Zero CAD Change):** Enable **Tree (Auto) — On Build Plate Only** for `04b_thorax_swivel_core` in Bambu Studio (clean external access, zero trapped supports).
   - **Clean `v13.2` CAD Fix:** Add 45°–50° under-chamfers under `rib_mount_hi/lo` and either print `lower_arm` as a bolt-on M3 strap or add a temporary break-away support rib.
2. **Missing Lower Clamshell M3 Hole on `05_torso_clamshells_L_R`:**
   - `04b_thorax_swivel_core` has two lateral M3 mounting bosses at `(X=50.0, Z=32.0)` and `(X=50.0, Z=6.0)`, but `rib_l/r` only cuts the upper hole at `Z = 32.0` (`OPEN`) and leaves `Z = 6.0` solid (`hits = 2`). Add `mk_cyl(1.75, 24.0, center=(50.0, s * 38.0, 6.0), axis="y")` in `v13.2` (or drill `Ø3.5 mm` during bench assembly).
3. **Studio Sync (`designs/` & `TRACKER.md`):**
   - `idea-to-print/07_track/TRACKER.md` still references `v12.0` (`96.5/100`) and has zero physical print logs. Design remains **`UNTESTED`** until real P1S test prints (`00_coupon_varABC`, `13_hip_drive_couplers`, `04_chassis_core`) are logged.

---

## 200-Rule Rubric Breakdown (`94.5 / 100`)

| Section | Score | Notes |
| :--- | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | `9.5 / 10` | 100% original parametric CAD, clear `@c07arex` attribution, major mechanical upgrades |
| 2. Buyer Appeal & Demographic Fit | `9.3 / 10` | Sue/Stan head, seamless 3D feet, 15.7 mm lower legs, arched rib-swell thorax; minor deduction for flat rear pelvis top & external linkages |
| 3. Mesh Integrity & CAD Architecture | `9.8 / 10` | `15/15` watertight, `15/15` `.3mf`, `0.0000 mm³` Walk & Run collision, `0.0000 g` drift, dynamic telemetry; `-0.2` for missing `Z=6` clamshell hole |
| 4. Bambu Lab P1S Build Volume & Orientation | `9.5 / 10` | `15/15` `<= 240 mm`, `15/15` `100%` DFM, min bed `174.6 mm²`; `-0.5` for `04b` upside-down cantilever orientation |
| 5. Structural Strength, Walls & Overhangs | `9.1 / 10` | Dual-shear waist pivot, 15.7 mm calves, stepped D-flat couplers, `<= 9.13%` OH45; `-0.9` for unchamfered 90° flat cantilevers on `04b` |
| 6. Tolerances, Joints & Fasteners | `9.6 / 10` | `48/48` OPEN bores, `0.0000 mm` closure error, `6.2 mm` neck clevis engagement, open M3 grub bore; `-0.4` for missing `Z=6` clamshell hole |
| 7. Materials, Filaments & AMS Strategy | `9.5 / 10` | Clear PLA/PETG/TPU split, zero trapped supports; `-0.5` pending physical material/clearance verification |
| 8. Hardware, Electronics & Servo Gate | `9.8 / 10` | All `SERVO_ENGINEERING_GATE` checks satisfied: true 2-piece swivel, dual-shear `608ZZ`/`M4` pivot, coaxial hip/waist servos, stepped D-flat couplers, single `MG90S` jaw bay |
| 9. Testing, Iteration & Pre-Print Verification | `9.4 / 10` | `20/20` Walk & Run bare/RC stability (`+6.54 / +4.54 mm`), `0.000000 mm³` collisions, `varABC` coupon ready; `-0.6` physically `UNTESTED` |
| 10. Documentation, Spec & Studio Sync | `9.0 / 10` | Clean script, dynamic `metrics.json`, 4-panel preview; `-1.0` `TRACKER.md` / design guide still on `v12.0` |
| **TOTAL** | **`94.5 / 100`** | **`PASS FOR COUPON & BENCH PRINT (UNTESTED — NOT SHIP)`** |

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical P1S print logs & caliper readings from `trex_v13_1_00_coupon_varABC.stl` + `13_hip_drive_couplers.stl` (checking `Ø6.2 mm` 25T spline + `Ø8.1 mm` D-flat axle fit) and a test print of `04b_thorax_swivel_core` (with Tree build-plate-only supports) to move `#006` out of `UNTESTED`.
- **Anything Running Wrong or Out of Sync:** (1) `04b_thorax_swivel_core` has 3 unchamfered 90° flat overhangs (`493.2`, `420.0`, `360.0 mm²`) hidden by aggregate `oh45_pct`; (2) `05_torso_clamshells_L_R` lacks the lower `(X=50, Z=6)` M3 hole matching `04b`; (3) `idea-to-print/07_track/TRACKER.md` still points to `v12.0` and needs sync to `v13.1`.
