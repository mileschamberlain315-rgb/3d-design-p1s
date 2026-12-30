# Critic Audit — #006 Lifelike Skeletal Walking T-Rex `v7.0`

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v7_skeletal/*.stl` (`14` printable plates + `trex_v7_assembled_walker.stl`) + `outputs/trex_v7_skeletal/metrics.json` + `worker_ralph/cad/build_trex_v7_skeletal.py`
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` + `product_studio/app/physics_engine.py` + `raycast_through_bore()`
- **Rubric:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`)
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(no physical print logged in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full digital DFM, raycast, cross-section, gear-mesh math, and rigid-body physics verification complete; awaiting physical coupon, `12T:24T` spur-gear mesh, M3 toe-hinge, and servo-fit print evidence)*

---

## Overall Verdict & Comparison vs. `v5.0` & `v6.0`

| Metric | `v5.0 Motorized` | `v6.0 Lifelike` | `v7.0 Skeletal` | Delta (`v7.0` vs `v6.0`) |
| :--- | :---: | :---: | :---: | :--- |
| **200-Rule Critic Score** | `93.0 / 100` | `92.5 / 100` | **`93.0 / 100`** | **`+0.5 pt`** *(ties `v5.0`; `6/14` plates at `100%` DFM + open truss tail + `0%` OH hip gears)* |
| **Verdict** | `REVISE` (`UNTESTED`) | `REVISE` (`UNTESTED`) | **`REVISE` (Coupon Ready — `UNTESTED`)** | **Never `SHIP` without physical print** |
| **Printable Plates / Total Shells** | `13` / `33` | `13` / `35` | **`14` / `38`** | **`+1` plate / `+3` shells** *(added `13_hip_gears`: `4` shells; `1` extra net total vs `v6.0`)* |
| **Watertight / Zero Voids / Zero Floating** | `13 / 13` | `13 / 13` | **`14 / 14`** (`+` assembled `WT=True`) | **`0` sealed voids, `0` floating shells** |
| **P1S Safe Envelope (`≤240 mm`)** | `13 / 13` (max `196.1`) | `13 / 13` (max `196.07`) | **`14 / 14`** (max `196.07 mm`) | `≥59.9 mm` margin inside `256 mm` bed |
| **Total Mass / Print Time (DFM Engine)** | `686.6 g` · `40.15 h` | `686.7 g` · `40.16 h` | **`700.2 g` · `40.93 h` · `USD 14.00`** | **`+13.5 g` / `+0.77 h`** (`metrics.json` says `562.1 g`, **`138.1 g` gap**) |
| **Assembled Showcase BBox (`mm`)** | `645.92 × 159.50 × 230.62` | `645.92 × 159.50 × 230.62` | **`627.67 × 191.07 × 234.96`** | `37` comps, `watertight=True`, `winding=True` |
| **Bare PLA Stability (`physics_engine.py`)** | `margin = 39.47 mm`, `14.2°` | `margin = 38.93 mm`, `14.1°` | **`margin = 38.16 mm`, `13.9°`** | `stable=True`, `support area = 12,504.5 mm²` |
| **RC Loaded Stability (`+320.4 g`)** | `margin = 24.82 mm`, `10.0°` | `margin = 32.81 mm`, `12.2°` | **`margin = 32.88 mm`, `12.3°`** | `stable=True`, `total = 1,006.18 g` (**`+0.07 mm`**, **`+0.1°`**) |

> **Why `93.0 / 100` (`+0.5 pt` vs `v6.0`, tied with `v5.0`)?** `v7.0` delivers four genuinely impressive mechanical upgrades with zero watertight/void regressions: **`trex_v7_13_hip_gears.stl`** (`4/4` shells, `0.0%` OH, **`100.0%` DFM**), **open truss-beam tail cutouts** (`tail[0]..tail[6]` all raycast OPEN through Z; `OH45` dropped `8.0% → 5.8%`), **rear-stacked dual `DS3218MG` hip bays** (`X=-39.0 mm`, `27.0 mm` behind hip axle matching exact `12T:24T` `m=1.5` center distance), and a **chest-recessed `MG90S` jaw-motor bay** exiting cleanly at the front chest (`hit_count=0`). Honest deductions remain for: **(1)** no standalone `designs/006_trex_v7_skeletal.md` build guide yet, **(2)** docstring drift (`center=(54.0, 0.0, -14.0)` vs actual pocket `center=(61.0, 0.0, -14.0)`), **(3)** `neck_pack` (`102.1 mm²` min bed) + `tail_segments` bed drop (`5,163.0 → 3,127.8 mm²`), **(4)** `metrics.json` mass divergence widening to **`138.1 g`**, and **(5)** **`UNTESTED`** physical status.

---

## 200-Rule Score Breakdown (`93.0 / 100`)

| Section | Score | Delta vs `v6.0` | Key Verified Evidence |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | `0.0` | 100% original parametric `manifold3d`/SDF Python build (`build_trex_v7_skeletal.py`); zero stolen STLs/logos; leaves `v6.0`, `v5.0`, `v4.4`, `v4.3` untouched. (`-0.5`: final licensing/listing metadata not yet specified.) |
| 2. Buyer Appeal & Demographic Fit | **9.5 / 10** | `0.0` | Exposed `12T:24T` involute hip gears, rear-stacked counterweight pelvis, chest-recessed jaw servo, open truss-beam tail, curling 3-toe feet, Bishop et al. (2021) yaw-canceling tail wag + head-bob stabilization. (`-0.5`: physical hero photos pending.) |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | `0.0` | **14 / 14 printable STLs + assembled showcase** independently confirmed `watertight=True`, `winding_consistent=True`, **`0` sealed voids**, **`0` floating shells**, and exact component counts (`38 / 38` across plates). |
| 4. Bambu Lab P1S Build Volume & Orientation | **9.0 / 10** | `0.0` | **14 / 14 `safe_240_margin=True`** (largest plate `196.07 × 123.09 × 41.70 mm`, `59.9 mm` margin). New `hip_gears` plate prints flat (`2,322.0 mm²`, `0.0%` OH). (`-1.0`: `chassis_core` is `11.85 h` / `206.1 g`; `neck_pack` min bed `102.1 mm²`; `tail_segments` bed fell `5,163.0 → 3,127.8 mm²`; `metrics.json` mass diverges by **`138.1 g`**.) |
| 5. Structural Strength, Walls & Overhangs | **9.0 / 10** | **`+0.5`** | **`6 / 14` plates hit `100.0%` DFM** (up from `5 / 13`): `hip_gears` **`0.0%` OH**, `belly_tray` `0.7%`, `coupon` `0.8%`, `feet_pair` `2.6%`, `tail_segments` **`5.8%`** (down `-2.2%` vs `v6.0` `8.0%`), `ankles_pair` `8.2%`. (`-1.0`: `8 / 14` plates still exceed `12%` `>45°` OH — worst: `jaw_lower` `20.8%`, `shins_linkages` `16.5%`, `neck_pack` `15.5%`, `torso_ribs_L_R` `14.9%`, `chassis_core` `14.6%`.) |
| 6. Tolerances, Joints & Fasteners | **9.5 / 10** | `0.0` | Verified `12T:24T` involute spur gears (`m=1.5 mm`, `GEAR_BACKLASH_MM=0.24`, exact **`27.0 mm`** center distance), rear `DS3218MG` bays (`49.6 × 10.0 mm` ear pitch), chest `MG90S` bay (`26.0 × 13.0 × 24.0 mm`, `27.4 mm` ear pitch), `M3` toe-hinge (`0.40 mm/side`), `608ZZ` pockets (`Ø22.25 mm`), belly tray (`0.40 mm/side` slip fit). (`-0.5`: physical `varA`/`varB`/`varC`, gear-mesh backlash, and M3 toe-hinge tests pending.) |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | `0.0` | On-hand PLA Orange/White + Support PLA interface leveraged cleanly; realistic `dfm_engine.py` cost **`USD 14.00`** (`700.2 g`). (`-1.0`: optional **PETG** upgrade still undocumented for `hip_gears` / `chassis_core` / `thighs_pair` under 2:1 multiplied hip torque; no pre-painted `.3mf` plate yet.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **10.0 / 10** | `0.0` | All motor bays & wire paths verified **OPEN** by raycast (`rear DS3218MG` shafts, `hip axle`, `chest MG90S` front exit, `neck_pack` `Ø10.6 mm` bores). RC-loaded (`+320.4 g`, `1,006.18 g` total) **`stable=True`**, `tipping_margin=32.88 mm`, `min_tipping_angle=12.3°`. |
| 9. Visual Verification, Renders & Documentation | **9.0 / 10** | `0.0` | Strong inline docstrings & exact matching `metrics.json` counts. (`-1.0`: still no standalone `designs/006_trex_v7_skeletal.md` build guide covering gear-mesh, chest `MG90S` pushrod, and toe-hinge rigging; docstring line 21 says `center=(54.0, 0.0, -14.0)` vs actual pocket `center=(61.0, 0.0, -14.0)`; `metrics.json` mass diverges by **`138.1 g`**.) |
| 10. Continuous Improvement, Tracking & Test Evidence | **8.5 / 10** | `0.0` | Strict 4-agent lane separation; clean additive evolution leaving `v6.0`, `v5.0`, `v4.4`, `v4.3` untouched. (`-1.5`: **`UNTESTED` physically** — zero printed test coupon, zero `12T:24T` gear-mesh run, zero caliper servo/hinge deltas, zero floor-walk video in `TRACKER.md`.) |
| **TOTAL** | **`93.0 / 100`** | **`+0.5 pt`** | **Verdict: `REVISE` (Coupon Ready — `UNTESTED`)** |

---

## Independent DFM Audit — All 14 Printable Plates (`dfm_engine.py`)

*Executed with `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT | Comps (Act/Exp) | Voids | Float | BBox (`mm`) | Flat Bed (`mm²`) | Min Part (`mm²`) | `>45°` OH | `>60°` OH | DFM | Mass (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v7_00_coupon_varABC.stl` | ✅ | `1/1` | `0` | `0` | `96.00 × 36.00 × 18.00` | `3,456.0` | `3,456.0` | `0.8%` | `0.5%` | **`100.0%`** | `17.3` | `1.03` |
| `trex_v7_01_skull_upper.stl` | ✅ | `1/1` | `0` | `0` | `117.24 × 68.59 × 46.92` | `1,684.3` | `1,684.3` | **`13.1%`** | `8.1%` | `83.3%` | `48.7` | `2.90` |
| `trex_v7_02_jaw_lower.stl` | ✅ | `1/1` | `0` | `0` | `97.57 × 58.90 × 24.51` | `216.6` | `216.6` | **`20.8%`** | **`13.6%`** | `83.3%` | `18.7` | `1.14` |
| `trex_v7_03_neck_pack.stl` | ✅ | `3/3` | `0` | `0` | `106.00 × 65.56 × 62.80` | `352.1` | `102.1` | **`15.5%`** | `11.5%` | `83.3%` | `42.5` | `2.61` |
| `trex_v7_04_chassis_core.stl` | ✅ | `1/1` | `0` | `0` | `170.00 × 84.00 × 98.00` | `1,728.5` | `1,728.5` | **`14.6%`** | **`13.9%`** | `83.3%` | `206.1` | `11.85` |
| `trex_v7_05_torso_ribs_L_R.stl` | ✅ | `2/2` | `0` | `0` | `134.89 × 194.26 × 52.66` | `1,325.2` | `329.8` | **`14.9%`** | **`12.9%`** | `83.3%` | `83.3` | `4.84` |
| `trex_v7_06_forearms_pair.stl` | ✅ | `2/2` | `0` | `0` | `88.38 × 26.70 × 13.31` | `146.6` | `73.3` | **`14.7%`** | `10.9%` | `83.3%` | `3.5` | `0.25` |
| `trex_v7_07_thighs_pair.stl` | ✅ | `2/2` | `0` | `0` | `144.22 × 85.50 × 33.85` | `2,756.9` | `1,378.4` | **`14.1%`** | **`14.1%`** | `83.3%` | `58.4` | `3.38` |
| `trex_v7_08_shins_linkages.stl` | ✅ | `4/4` | `0` | `0` | `194.00 × 83.73 × 24.10` | `1,836.3` | `110.8` | **`16.5%`** | **`16.3%`** | `83.3%` | `29.8` | `1.76` |
| `trex_v7_09_ankles_pair.stl` | ✅ | `2/2` | `0` | `0` | `60.00 × 47.76 × 21.40` | `520.6` | `260.3` | `8.2%` | `6.3%` | **`100.0%`** | `9.7` | `0.63` |
| `trex_v7_10_feet_pair.stl` | ✅ | `4/4` | `0` | `0` | `131.52 × 107.48 × 30.08` | `5,804.1` | `821.0` | `2.6%` | `1.7%` | **`100.0%`** | `40.9` | `2.40` |
| `trex_v7_11_tail_segments.stl` | ✅ | `10/10` | `0` | `0` | `196.07 × 123.09 × 41.70` | `3,127.8` | `176.7` | `5.8%` | `5.4%` | **`100.0%`** | `91.5` | `5.25` |
| `trex_v7_12_belly_tray.stl` | ✅ | `1/1` | `0` | `0` | `122.00 × 58.00 × 25.20` | `6,339.3` | `6,339.3` | `0.7%` | `0.7%` | **`100.0%`** | `37.3` | `2.17` |
| `trex_v7_13_hip_gears.stl` | ✅ | `4/4` | `0` | `0` | `87.68 × 69.68 × 6.00` | `2,322.0` | `213.1` | **`0.0%`** | **`0.0%`** | **`100.0%`** | `12.6` | `0.72` |
| **TOTAL (14 Plates)** | **14/14** | **38/38** | **`0`** | **`0`** | **All `≤196.07 mm` (`safe_240`)** | **All `≥146.6`** | **All `≥73.3`** | *8 warn* | *Tree sup.* | *6 @ 100%* | **`700.2 g`** | **`40.93 h`** |

- **Assembled Showcase (`trex_v7_assembled_walker.stl`):** `627.67 × 191.07 × 234.96 mm` · `37` comps · `watertight=True` · `winding_consistent=True` · `sealed_voids=0` · `bed=2,902.0 mm²`.
- **Physics Stability (`physics_engine.py`):**
  - Bare PLA (`685.78 g`): `CoM = [63.78, -6.48, 153.63] mm` · `tipping_margin = 38.16 mm` · `min_tipping_angle = 13.9°` · **`stable=True`**.
  - RC Loaded (`+320.4 g`, `1,006.18 g` total): `CoM = [42.82, -4.42, 151.11] mm` · **`tipping_margin = 32.88 mm`** · **`min_tipping_angle = 12.3°`** · **`stable=True`** *(directional margins: `+X 66.27 mm`, `-X 41.52 mm`, `+Y 61.47 mm`, `-Y 53.86 mm`; support polygon `12,504.5 mm²` across `18` contact vertices)*.

---

## Mandatory 5-Part Geometric Spot-Checks

1. **`trex_v7_13_hip_gears.stl` (NEW `12T:24T` involute spur gears — `4/4` shells, `100.0%` DFM):**
   - Verified **`WT=True`, `WC=True`, `4/4` shells, `sealed_voids=0`, `floating=0`, `DFM=100.0%`**, **`OH45=0.0%`, `OH60=0.0%`**, `bed=2,322.0 mm²` (`min_part=213.1 mm²`), `12.6 g`, `0.72 h`, `USD 0.25`.
   - Mirrored pair breakdown:
     - `2× 12T` driver pinions: `1.28 cm³` each, `20.84 × 20.84 × 6.00 mm`.
     - `2× 24T` driven bull gears: `5.69 cm³` each, `38.84 × 38.84 × 6.00 mm`.
   - Center-distance math verified: `0.5 × (12 + 24) × 1.5 mm = 27.0 mm` matches `HIP_SHAFT_X (-12.0) - REAR_MOTOR_X (-39.0) = 27.0 mm` with `GEAR_BACKLASH_MM = 0.24 mm`.

2. **`trex_v7_11_tail_segments.stl` (Open truss-beam cutouts — `10/10` WT, `100.0%` DFM):**
   - Verified **`WT=True`, `WC=True`, `10/10` shells, `sealed_voids=0`, `floating=0`, `DFM=100.0%`**, `OH45=5.8%` (improved `-2.2%` vs `v6.0` `8.0%`), `OH60=5.4%`, `91.5 g`, `5.25 h`.
   - Center Z-ray through bed confirms **all 7 proximal truss segments (`tail[0]..tail[6]`) have `center_ray_hits=0` (completely OPEN through-windows)**; tip segments `tail[7]..tail[9]` return `2` hits (solid top/bottom skins as intended).
   - *Trade-off noted:* Flat bed contact decreased from `5,163.0 mm²` (`v6.0`) → **`3,127.8 mm²`** (`min_part=176.7 mm²`, still comfortably above `50 mm²`).

3. **`trex_v7_10_feet_pair.stl` (`4/4` watertight hinged curling toe-pad shells — `100.0%` DFM):**
   - Verified **`WT=True`, `WC=True`, `4/4` shells, `sealed_voids=0`, `floating=0`, `DFM=100.0%`**, `OH45=2.6%`, `OH60=1.7%`, `bed=5,804.1 mm²`, `40.9 g`, `2.40 h`.
   - `foot_hub_l/r`: `21.63 cm³` each, `60.76 × 45.98 × 30.08 mm`, `bed=2,081.0 mm²`.
   - `toe_rack_l/r`: `8.58 cm³` each, `43.63 × 51.50 × 17.62 mm`, `bed=821.0 mm²`.

4. **`trex_v7_04_chassis_core.stl` (Rear `DS3218MG` bays + chest `MG90S` bay + `0` sealed voids):**
   - Verified **`WT=True`, `WC=True`, `1/1` shell, `sealed_voids=0`, `floating=0`**, `170.0 × 84.0 × 98.0 mm`, `bed=1,728.5 mm²` (`flipped (-Z up)` yields `2,576.7 mm²` and lowers `OH45` `14.6% → 13.8%`!), `206.1 g`, `11.85 h`, `USD 4.12`.
   - Exported Z-offset is `+56.0 mm` (bottom of `lipo_sump` at `orig_z=-56.0`).
   - **Independent raycast proof:**
     - Rear `DS3218MG` pinion shaft (`X=-39.0, Z=50.0` Y-ray): **`hit_count=0`, `OPEN=True`**.
     - Hip output axle (`X=-12.0, Z=50.0` Y-ray): **`hit_count=0`, `OPEN=True`**.
     - Chest `MG90S` front exit (`X=48..88, Y=0, Z=42` +X-ray): **`hit_count=0`, `OPEN=True`**.
     - Chest `MG90S` interior pocket Y-ray (`X=61, Z=42`): walls at `11.0, 38.5, 51.5, 79.0 mm` → exact **`13.0 mm` pocket width**.
     - `Z=50.0 mm` horizontal slice: `4` entities, `144.0 × 84.0 mm` (clean open twin rear bays).
   - *Micro-audit catch:* `build_trex_v7_skeletal.py` docstring line 21 lists `center=(54.0, 0.0, -14.0)`, while the actual boolean cutter at line 489 places the chest `MG90S` pocket at `center=(61.0, 0.0, -14.0)` (`26.0 × 13.0 × 24.0 mm`, exiting cleanly at `X=+72.0 mm`).

5. **`trex_v7_12_belly_tray.stl` (Removable vented cassette — `100.0%` DFM):**
   - Verified **`WT=True`, `1/1` shell, `sealed_voids=0`, `floating=0`, `DFM=100.0%`**, `OH45=0.7%`, `OH60=0.7%`, `bed=6,339.3 mm²`, `37.3 g`, `2.17 h`.
   - All `4×` M3 flange bores at `(±57.0, ±25.5)` raycast **OPEN** (`hit_count=0`).
   - `Z=15.0 mm` basket slice measures **`107.2 × 45.2 mm`**, confirming **`0.40 mm/side`** slip fit inside the `108.0 × 46.0 mm` chassis sump.

*(Bonus check — `trex_v7_03_neck_pack.stl`: all `3/3` collars raycast **OPEN** straight through `+X` with `hit_count=0`; `bed=352.1 mm²` / `102.1 mm²` min remains unchanged from `v6.0`.)*

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all `14` plates + assembled showcase watertight, `0` sealed voids, `0` floating parts, all `≤196.07 mm`, zero copyrighted IP/logos, zero unsafe high-RPM rotors, real datasheet hardware dimensions cited).
- **Active Warnings (Block `SHIP` Until Resolved):**
  - **`DN-06` / `DO-06` (Tree Supports Required):** `8 / 14` plates exceed `12%` `>45°` overhangs (worst: `jaw_lower` `20.8%`, `shins_linkages` `16.5%`, `neck_pack` `15.5%`, `torso_ribs_L_R` `14.9%`, `chassis_core` `14.6%`). Use **Tree (Auto)** supports with White Support PLA interface (`0 mm` top Z-distance).
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** **`trex_v7_00_coupon_varABC.stl` and `trex_v7_13_hip_gears.stl` have not been physically printed and tested.** Verdict stays **`REVISE` (Coupon Ready — `UNTESTED`)**.

---

## Top 3 First-Print Checks for the User

1. **Print `trex_v7_00_coupon_varABC.stl` (`17.3 g`, `1.03 h`) + `trex_v7_13_hip_gears.stl` (`12.6 g`, `0.72 h`) First:** Both are **`100.0%` DFM** (`0.0–0.8%` OH). Verify `M3` / `608ZZ` press fits on the coupon and test-mesh a `12T` pinion against a `24T` bull gear at **`27.0 mm`** center distance to confirm smooth backlash (`0.24 mm`) with zero binding or tooth-skip under thumb torque before committing to the **`11.85 h` / `206.1 g`** `chassis_core`.
2. **Verify `trex_v7_04_chassis_core.stl` Orientation (`flipped (-Z up)`) & Test-Fit `DS3218MG` + `MG90S` Bays:** In Bambu Studio, compare `as_exported (+Z up)` (`14.6%` OH, `1,728.5 mm²` bed) against **`flipped (-Z up)` (`13.8%` OH, `2,576.7 mm²` bed)** — flipping gains `+49%` bed contact and trims overhangs before starting the `11.85 h` print. Once printed, dry-fit both rear `DS3218MG` servos and confirm the chest `MG90S` slides cleanly out the front chest bay (`X=+72.0 mm`).
3. **Add a `5 mm` Outer Brim on `trex_v7_03_neck_pack.stl` (`102.1 mm²` min bed) & Spot-Check `trex_v7_11_tail_segments.stl` Truss Bed Adhesion:** Enable a `5 mm` brim for the small curved neck collar footprint and verify the `7` open-truss tail segments stick cleanly (`3,127.8 mm²` plate bed, down from `5,163.0 mm²` in `v6.0`), then pull-test a `3`-pin servo Dupont plug through the `Ø10.6 mm` neck bores.

---

## Mandatory Post-Loop Report

- **What I Need / Wish I Had:** Physical print & caliper measurements from `trex_v7_00_coupon_varABC.stl`, `trex_v7_13_hip_gears.stl` (tooth backlash / shaft bore fit at `27.0 mm` centers), `trex_v7_10_feet_pair.stl` (`M3` toe-hinge smoothness + micro-band return tension), and confirmation of `DS3218MG` / `MG90S` pocket fit inside `chassis_core`.
- **Anything Running Wrong or Out of Sync:**
  - Missing standalone **`designs/006_trex_v7_skeletal.md`** build & rigging guide.
  - Minor docstring coordinate drift in `build_trex_v7_skeletal.py` line 21 (`MG90S` listed at `X=54.0` vs actual cutter `X=61.0` on line 489).
  - `outputs/trex_v7_skeletal/metrics.json` simple mass sum (`562.1 g`) diverges from realistic `dfm_engine.py` mass (`700.2 g`) by **`138.1 g`**.
