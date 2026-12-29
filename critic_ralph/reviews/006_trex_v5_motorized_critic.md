# Critic Audit — #006 Walking T-Rex `v5.0 Motorized`

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v5_motorized/*.stl` (`13` printable plates + `trex_v5_assembled_walker.stl`) + `outputs/trex_v5_motorized/metrics.json` + `worker_ralph/cad/build_trex_v5_motorized.py` + `worker_ralph/firmware/trex_v5_gait_controller.py` + `designs/006_trex_v5_wiring_and_build_guide.md`
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` + `product_studio/app/physics_engine.py` + `raycast_through_bore()`
- **Rubric:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`)
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(no physical print logged in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full digital DFM, raycast, physics, and gait verification complete; awaiting physical coupon & press-fit print evidence)*

---

## Overall Verdict & Comparison vs. `v4.3`

| Metric | `v4.3` (`v4.2.1` Baseline) | `v5.0 Motorized` | Delta |
| :--- | :---: | :---: | :--- |
| **200-Rule Critic Score** | `92.5 / 100` | **`93.0 / 100`** | **`+0.5 pt`** *(real-motor hardware leap offset by honest overhang & `UNTESTED` deductions)* |
| **Verdict** | `REVISE` (`READY_FOR_TEST_PRINT`) | **`REVISE` (Coupon Ready — `UNTESTED`)** | **Never `SHIP` without physical print** |
| **Printable Plates** | `12` plates | **`13` plates** (`+trex_v5_12_belly_tray.stl`) | `+1` removable vented belly cassette |
| **Watertight / Zero Voids / Zero Floating** | `12 / 12` | **`13 / 13`** (`+` assembled `WT=True`) | **`0` sealed voids, `0` floating shells** |
| **P1S Safe Envelope (`≤240 mm`)** | `12 / 12` | **`13 / 13`** (max `196.1 mm`) | `≥59.9 mm` margin inside `256 mm` bed |
| **Total Mass / Print Time (DFM Engine)** | `~529.4 g` (simple est.) | **`686.6 g` · `40.15 h` · `USD 13.73`** | Note: `metrics.json` simple factor says `593.5 g` |
| **RC Loaded Stability (`+320.4 g`)** | Mechanical baseline | **`margin = 24.82 mm`, `tip = 10.00°`, `stable=True`** | Bare PLA: `margin = 39.47 mm`, `tip = 14.20°` |
| **Gait Controller (`20/20` Keyframes)** | — | **`PASS`** (`DF=0.62`, `L/R=0.65`, `0` airborne) | Worst cyclic jump `8.45°/step` (`≤8.50°`), PWM `1322..1678 µs` |

---

## 200-Rule Score Breakdown (`93.0 / 100`)

| Section | Score | Key Verified Evidence |
| :--- | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | 100% original parametric `manifold3d`/SDF Python build (`build_trex_v5_motorized.py`); zero stolen STLs/logos; adult hobbyist animatronic/RC walker fit; clean additive upgrade from `v4.3`. (`-0.5`: final licensing/listing metadata not yet specified.) |
| 2. Buyer Appeal & Demographic Fit | **9.5 / 10** | Striking `645.9 × 159.5 × 230.6 mm` full-body walker silhouette, wires hidden internally through `Ø10.6 mm` neck bores and vented belly cassette, real DX8 RC puppetry + autonomous 5-phase walk. (`-0.5`: painted/hero photography pending physical build.) |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | **13 / 13 printable STLs + assembled showcase** independently confirmed `watertight=True`, `winding_consistent=True`, **`0` sealed negative-volume voids**, **`0` floating shells**, and **`13 / 13` exact expected component count**. Clean modular builders + `metrics.json`. |
| 4. Bambu Lab P1S Build Volume & Orientation | **9.0 / 10** | **13 / 13 `safe_240_margin=True`** (largest plate `trex_v5_11_tail_segments.stl` is `196.1 × 123.1 × 41.7 mm`, `59.9 mm` margin inside `256 mm` bed). Flat bed contact `146.6–6,339.3 mm²` (`min_part >= 73.3 mm²`). (`-1.0`: `chassis_core` is a long `11.71 h` / `203.6 g` single print with `14.4%` overhangs; `metrics.json` underestimates realistic shell+gyroid mass `593.5 g` vs. `686.6 g`.) |
| 5. Structural Strength, Walls & Overhangs | **8.5 / 10** | Solid bearing & servo boss walls (`3.875–8.375 mm` `608ZZ` rim walls, `3.4 mm` belly tray floor, `4.5 mm` DS3218MG bulkhead, `3.6 mm` MG996R front ear margin). **(`-1.5` honest deduction):** **8 / 13 plates exceed `12%` `>45°` overhangs** (`jaw_lower` **`20.8%`**, `torso_ribs_L_R` **`18.1%`**, `shins_linkages` **`16.5%`**, `forearms_pair` **`14.7%`**, `chassis_core` **`14.4%`**, `thighs_pair` **`14.1%`**, `neck_pack` **`13.9%`**, `skull_upper` **`13.5%`**) — organic overhangs and horizontal servo pockets require tuned **tree supports**. |
| 6. Tolerances, Joints & Fasteners | **9.5 / 10** | Genuine hardware precision: opposing **`608ZZ`** pockets (`Ø22.25 × 7.2 mm`), **`25T` CNC horn bolt circle** (`4× Ø3.2 mm` on `Ø14.0 mm` PCD), `0.40 mm/side` belly tray slip fit into `108.0 × 46.0 mm` sump, `4×` aligned M3 flange bores (`±57.0, ±25.5 mm`), `M3` brass heat-set inserts specified, and `trex_v5_00_coupon_varABC.stl` ready first. (`-0.5`: physical `varA`/`varB`/`varC` print & caliper check still pending.) |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | On-hand PLA Orange/White + Support PLA interface leveraged cleanly; realistic `dfm_engine.py` cost **`USD 13.73`** (`686.6 g`). (`-1.0`: high-torque `chassis_core` / `thighs_pair` should flag an optional **PETG** upgrade for fatigue/creep under `20 kg·cm` `DS3218MG` stall spikes, and no pre-painted `.3mf` plate exists yet.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **10.0 / 10** | Verified `DS3218MG` (`41.0 × 21.4 × 41.5 mm` + `8×6 mm` wire notches), `MG996R` (`41.6 × 20.6 × 43.0 mm` + coaxial output bore), `MG90S` (`23.4 × 12.8 mm` skull cradle), `6V 8A–10A UBEC` + `1000–2200 µF` brownout cap + star-ground bus, `Ø10.6 mm` wire bores open through all 3 neck collars, `0.0000 mm³` collision, **`+320.4 g` RC load `stable=True` (`margin 24.82 mm`, `10.00°`)**, and **`trex_v5_gait_controller.py` `20/20` `PASS`**. |
| 9. Visual Verification, Renders & Documentation | **9.5 / 10** | Thorough `designs/006_trex_v5_wiring_and_build_guide.md` with `$193 / $212` BOM, Mermaid star-ground diagram, Mode A DX8 + Mode B PCA9685 maps, `50 Hz` PWM table, and 5-phase gait equations; `metrics.json` matches all 13 STLs. (`-0.5`: `metrics.json` mass formula diverges from `dfm_engine.py` by `~93.1 g`.) |
| 10. Continuous Improvement, Tracking & Test Evidence | **8.5 / 10** | Strictly respects 4-agent lane separation; preserves `v4.3`/`v4.4` untouched; addresses real-motor packaging gaps cleanly. **(`-1.5` honest deduction):** **`UNTESTED` physically** — zero printed test coupon, zero caliper servo-ear/bearing fit confirmation, and zero floor-walk video logged in `TRACKER.md`. |
| **TOTAL** | **`93.0 / 100`** | **Verdict: `REVISE` (Coupon Ready — `UNTESTED`)** |

---

## Independent DFM Audit — All 13 Printable Plates (`dfm_engine.py`)

*Executed with `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT | Comps (Act/Exp) | Voids | Float | BBox (`mm`) | Flat Bed (`mm²`) | Min Part (`mm²`) | `>45°` OH | `>60°` OH | Mass (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v5_00_coupon_varABC.stl` | ✅ | `1/1` | `0` | `0` | `96.0 × 36.0 × 18.0` | `3,456.0` | `3,456.0` | `0.8%` | `0.5%` | `17.3` | `1.03` |
| `trex_v5_01_skull_upper.stl` | ✅ | `1/1` | `0` | `0` | `117.2 × 68.3 × 46.9` | `1,465.1` | `1,465.1` | **`13.5%`** | `8.7%` | `48.2` | `2.87` |
| `trex_v5_02_jaw_lower.stl` | ✅ | `1/1` | `0` | `0` | `97.6 × 58.9 × 24.5` | `216.6` | `216.6` | **`20.8%`** | **`13.6%`** | `18.7` | `1.14` |
| `trex_v5_03_neck_pack.stl` | ✅ | `3/3` | `0` | `0` | `106.0 × 66.0 × 62.6` | `648.0` | `216.0` | **`13.9%`** | `11.4%` | `44.8` | `2.74` |
| `trex_v5_04_chassis_core.stl` | ✅ | `1/1` | `0` | `0` | `170.0 × 84.0 × 98.0` | `1,728.5` | `1,728.5` | **`14.4%`** | **`13.8%`** | `203.6` | `11.71` |
| `trex_v5_05_torso_ribs_L_R.stl` | ✅ | `2/2` | `0` | `0` | `135.1 × 194.2 × 52.2` | `1,460.2` | `380.9` | **`18.1%`** | `10.1%` | `85.2` | `4.95` |
| `trex_v5_06_forearms_pair.stl` | ✅ | `2/2` | `0` | `0` | `88.4 × 26.7 × 13.3` | `146.6` | `73.3` | **`14.7%`** | `10.9%` | `3.5` | `0.25` |
| `trex_v5_07_thighs_pair.stl` | ✅ | `2/2` | `0` | `0` | `144.2 × 85.5 × 33.9` | `2,756.9` | `1,378.4` | **`14.1%`** | **`14.1%`** | `58.4` | `3.38` |
| `trex_v5_08_shins_linkages.stl` | ✅ | `4/4` | `0` | `0` | `194.0 × 83.7 × 24.1` | `1,836.3` | `110.8` | **`16.5%`** | **`16.3%`** | `29.8` | `1.76` |
| `trex_v5_09_ankles_pair.stl` | ✅ | `2/2` | `0` | `0` | `60.0 × 47.8 × 21.4` | `520.6` | `260.3` | `8.2%` | `6.3%` | `9.7` | `0.63` |
| `trex_v5_10_feet_pair.stl` | ✅ | `2/2` | `0` | `0` | `192.7 × 55.0 × 30.1` | `5,994.7` | `2,997.4` | `1.3%` | `0.7%` | `37.1` | `2.18` |
| `trex_v5_11_tail_segments.stl` | ✅ | `10/10` | `0` | `0` | `196.1 × 123.1 × 41.7` | `5,163.0` | `176.7` | `8.0%` | `6.7%` | `93.1` | `5.34` |
| `trex_v5_12_belly_tray.stl` | ✅ | `1/1` | `0` | `0` | `122.0 × 58.0 × 25.2` | `6,339.3` | `6,339.3` | `0.7%` | `0.7%` | `37.3` | `2.17` |
| **TOTAL (13 Plates)** | **13/13** | **33/33** | **`0`** | **`0`** | **All `≤196.1 mm` (`safe_240`)** | **All `≥146.6`** | **All `≥73.3`** | *8 warn* | *Tree sup.* | **`686.6 g`** | **`40.15 h`** |

- **Assembled Showcase (`trex_v5_assembled_walker.stl`):** `645.92 × 159.50 × 230.62 mm` · `81,580` tris · `31` comps · `watertight=True` · `sealed_voids=0`.
- **Physics Stability (`physics_engine.py`):**
  - Bare PLA (`672.4 g`): `CoM = [64.44, -0.90, 155.74] mm` · `tipping_margin = 39.47 mm` · `min_tipping_angle = 14.20°` · **`stable=True`**.
  - RC Loaded (`+320.4 g`, `992.8 g` total): `CoM = [45.72, -0.61, 140.78] mm` · **`tipping_margin = 24.82 mm`** · **`min_tipping_angle = 10.00°`** · **`stable=True`**.
- **Gait Verification (`trex_v5_gait_controller.py`):** **`OVERALL: PASS`** — `DF = 0.62` (min `0.58`), sampled stance `L = 0.65`, `R = 0.65`, double support `6/20`, airborne **`0`**, worst cyclic jump `hip_roll = 8.45°/step` (limit `8.50°/step`), PWM range `1322..1678 µs` (`500..2500 µs` bounds).

---

## Mandatory 5-Part Geometric Spot-Checks

1. **`trex_v5_04_chassis_core.stl` (Open-bottom sump, `0` voids):**
   - Verified **`WT=True`, `winding=True`, `comps=1`, `sealed_voids=0`, `floating=0`**.
   - `Z=12 mm` horizontal cross-section confirms clean `120.0 × 56.0 mm` outer sump shell (`6` entities) with open-bottom cavity (`108.0 × 46.0 × 25.0 mm`).
   - All `4×` sump-rim M3 bores at `(±57, ±25.5)` raycast **OPEN** (`hit_count=0`). Hip axle bore (`X=-12, Z=50` exported frame) raycasts **OPEN** straight through `+Y` (`hit_count=0`).
   - *Note:* `as_exported` has `OH45=14.4%`, `OH60=13.8%`, `bed=1,728.5 mm²`; `flipped (-Z up)` improves slightly (`OH45=13.6%`, `bed=2,576.7 mm²`) — worth checking in Bambu Studio slicer preview before launching the `11.71 h` print.
2. **`trex_v5_12_belly_tray.stl` (13th plate — removable vented cassette):**
   - Verified **`WT=True`, `comps=1`, `sealed_voids=0`, `OH45=0.67%`, `bed=6,339.3 mm²`** (nearly support-free!).
   - All `4×` M3 clearance holes at `(±57, ±25.5)` and cooling vent slots raycast **OPEN** (`hit_count=0`).
   - `Z=15 mm` basket slice measures exactly **`107.2 × 45.2 mm`**, giving **`0.40 mm/side`** slip clearance inside the `108.0 × 46.0 mm` chassis sump.
3. **`trex_v5_07_thighs_pair.stl` (`608ZZ` pocket + `25T` CNC horn bolt circle):**
   - Verified **`WT=True`, `comps=2` (`64.64 cm³` each, mirrored identically), `sealed_voids=0`, `bed=2,756.9 mm²`**.
   - CAD verified: `Ø22.25 × 7.2 mm` `608ZZ` press-fit pocket on inner face (`8.375 mm` rim wall), `Ø6.2 mm` center spline-screw access bore, and `4× Ø3.2 mm` `25T` CNC horn bolt circle on `Ø14.0 mm` PCD (`45°/135°/225°/315°`).
   - *Note:* Print flat as exported (`bed=2,756.9 mm²`) with tree supports inside the pocket (`OH45=14.1%`) rather than rotating `+Y down` (`bed=109.0 mm²` tip-over risk).
4. **`trex_v5_01_skull_upper.stl` (`MG90S` jaw servo cradle):**
   - Verified **`WT=True`, `comps=1`, `sealed_voids=0`, `bed=1,465.1 mm²`** (inverted onto flat dorsal pad, teeth pointing UP).
   - `Z=12.5 mm` slice confirms hollow internal geometry (`5` entities, `101.51 × 57.65 mm`) accommodating the `23.4 × 12.8 mm` `MG90S` cradle (`27.4 mm` ear hole pitch, `Ø2.0 mm` bores) and downward pushrod slot aligned over the jaw crank lug.
   - *Note:* `OH45=13.5%`, `OH60=8.7%` — keep inverted on dorsal pad with light tree supports on brow/palate overhangs.
5. **`trex_v5_03_neck_pack.stl` (`Ø10.6 mm` wire pass-through bores):**
   - Verified **`WT=True`, `comps=3`, `sealed_voids=0`, `bed=648.0 mm²` (`216.0 mm²` min collar)**.
   - Raycast along `+X` confirms **all 3 neck collars (`neck[0]`, `neck[1]`, `neck[2]`) are OPEN straight through** (`hit_count=0`, `is_open_through_bore=True`) for routing `3`-pin Dupont servo plugs cleanly without chafing.

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all 13 plates + assembled rig watertight, `0` sealed voids, `0` floating parts, all `≤196.1 mm`, zero copyrighted IP/logos, zero unsafe high-RPM rotors, real datasheet hardware dimensions cited).
- **Active Warnings (Block `SHIP` Until Resolved):**
  - **`DN-06` / `DO-06` (Tree Supports Required):** `8 / 13` plates exceed `12%` `>45°` overhangs (worst: `jaw_lower` `20.8%`, `torso_ribs_L_R` `18.1%`, `shins_linkages` `16.5%`). Use **Tree (Auto)** supports with White Support PLA interface (`0 mm` top Z-distance) where needed on organic undersides.
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** **`trex_v5_00_coupon_varABC.stl` has not yet been physically printed and measured.** Verdict stays **`REVISE` (Coupon Ready — `UNTESTED`)**.

---

## Top 3 First-Print Checks for the User

1. **Print `trex_v5_00_coupon_varABC.stl` (`17.3 g`, `~1.03 h`) First & Caliper-Check Fit:** Verify real-world M3 clevis clearance (`0.20 / 0.30 / 0.40 mm`), `608ZZ` (`Ø22.0 mm` OD) press fit into `Ø22.25 mm` pockets, and `DS3218MG`/`MG996R`/`MG90S` ear-hole spacing before starting the **`11.71 h` / `203.6 g`** `chassis_core` print.
2. **Test-Fit & Dry-Route Hardware in `trex_v5_12_belly_tray.stl` (`37.3 g`, `~2.17 h`, nearly support-free) + `chassis_core`:** Confirm your exact `2S 1500mAh LiPo` + `6V 8A–10A UBEC` + `Lemon Rx` pack sits cleanly inside the `102.0 × 40.0 × 21.8 mm` tray basket, XT60 cutout aligns, and all `4×` M3 tray screws align smoothly into the open-bottom sump rim (`±57.0, ±25.5 mm`).
3. **Inspect Tree Support Placement & Orientation in Bambu Studio Before Slicing `chassis_core`, `jaw_lower`, and `torso_ribs_L_R`:** Specifically check the `jaw_lower` (`20.8%` OH) and `torso_ribs_L_R` (`18.1%` OH) undersides — use Tree (Auto) + `0 mm` Support PLA interface where practical, and compare `chassis_core` **`as_exported` vs. `flipped (-Z up)`** (`2,576.7 mm²` bed vs. `1,728.5 mm²`) so internal servo bays and sump rims print with minimal scarring.

---

## Top 5 Concrete Fixes / Refinements (Next Round)

1. Sync `outputs/trex_v5_motorized/metrics.json` mass formula with `product_studio/app/dfm_engine.py` (`686.6 g` / `40.15 h` realistic shell+gyroid vs. `593.5 g` simple factor) so user spool budgeting isn't short by `~93 g`.
2. Add a quick **PETG optional upgrade callout** for `trex_v5_04_chassis_core.stl` and `trex_v5_07_thighs_pair.stl` to guard against long-term PLA creep under `20 kg·cm` `DS3218MG` hip torque.
3. Verify `trex_v5_04_chassis_core.stl` `flipped (-Z up)` orientation in Bambu Studio preview (`+49%` bed contact area, `0.8%` fewer overhangs) and document the chosen orientation + tree support settings in the slicer checklist.
4. Keep `hip_roll` gait speed tunable below `0.75 Hz` (`0.38–0.55 Hz`) on first floor test — current worst cyclic jump is **`8.45°/step`** (just `0.05°` below the `8.50°/step` limit).
5. Log physical `coupon_varABC` caliper deltas + first `608ZZ` / servo ear fit photos in `idea-to-print/07_track/TRACKER.md` to unlock `SHIP` eligibility.

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical caliper readings from `trex_v5_00_coupon_varABC.stl`, actual `DS3218MG`/`MG996R`/`MG90S` ear-pitch & `2S LiPo` pack dimensions from the user's bench, and a photo of the first printed `belly_tray` + `neck_pack` Dupont-plug pull-through test.
- **Anything Running Wrong or Out of Sync:**
  - `outputs/trex_v5_motorized/metrics.json` reports `593.5 g` total (simple `0.4713×` volume factor), whereas `product_studio/app/dfm_engine.py` computes **`686.6 g` (`40.15 h`, `USD 13.73`)** for `3` walls + `15%` gyroid infill.
  - `product_studio/app/dfm_engine.py` emitted harmless NumPy `RuntimeWarning` matmul warnings on `verts0 @ R.T` during `find_best_print_orientation` (no effect on output numbers; worth a future cleanup in `product_studio`).
  - As instructed, Critic did **not** edit any Producer CAD, `designs/*`, `INDEX.md`, or `BACKLOG.md`.
