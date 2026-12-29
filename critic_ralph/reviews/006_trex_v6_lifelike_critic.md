# Critic Audit — #006 Lifelike Motorized Walking T-Rex `v6.0`

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `outputs/trex_v6_lifelike/*.stl` (`13` printable plates + `trex_v6_assembled_walker.stl`) + `outputs/trex_v6_lifelike/metrics.json` + `worker_ralph/cad/build_trex_v6_lifelike.py`
- **Verification Toolchain:** `product_studio/.venv/bin/python` + `product_studio/app/dfm_engine.py` + `product_studio/app/physics_engine.py` + `raycast_through_bore()`
- **Rubric:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`)
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(no physical print logged in `idea-to-print/07_track/TRACKER.md` — **`SHIP` is strictly blocked**)*
- **Confidence Rating:** **`MEDIUM`** *(full digital DFM, raycast, cross-section, and rigid-body physics verification complete; awaiting physical coupon, M3 toe-hinge, and servo-fit print evidence)*

---

## Overall Verdict & Comparison vs. `v5.0 Motorized`

| Metric | `v5.0 Motorized` | `v6.0 Lifelike` | Delta |
| :--- | :---: | :---: | :--- |
| **200-Rule Critic Score** | `93.0 / 100` | **`92.5 / 100`** | **`-0.5 pt`** *(real foot/anatomy upgrades offset by missing v6.0 standalone build doc, neck_pack bed/OH regression, and `UNTESTED` status)* |
| **Verdict** | `REVISE` (Coupon Ready — `UNTESTED`) | **`REVISE` (Coupon Ready — `UNTESTED`)** | **Never `SHIP` without physical print** |
| **Printable Plates / Total Shells** | `13` plates / `33` shells | **`13` plates / `35` shells** | **`+2` articulated shells** (`foot_hub_l/r` + `toe_rack_l/r`) |
| **Watertight / Zero Voids / Zero Floating** | `13 / 13` (`+` assembled) | **`13 / 13`** (`+` assembled `WT=True`) | **`0` sealed voids, `0` floating shells** |
| **P1S Safe Envelope (`≤240 mm`)** | `13 / 13` (max `196.1 mm`) | **`13 / 13`** (max `196.07 mm`) | `≥59.9 mm` margin inside `256 mm` bed |
| **Total Mass / Print Time (DFM Engine)** | `686.6 g` · `40.15 h` · `USD 13.73` | **`686.7 g` · `40.16 h` · `USD 13.73`** | `metrics.json` simple factor says `586.6 g` (**`100.1 g` gap**) |
| **Assembled Showcase BBox (`mm`)** | `645.92 × 159.50 × 230.62` | **`645.92 × 159.50 × 230.62`** | `87,658` tris (vs `81,580`), `33` comps (vs `31`) |
| **Bare PLA Stability (`physics_engine.py`)** | `margin = 39.47 mm`, `tip = 14.20°` | **`margin = 38.93 mm`, `tip = 14.10°`** | `stable=True`, `support area = 12,504.6 mm²` |
| **RC Loaded Stability (`+320.4 g`)** | `margin = 24.82 mm`, `tip = 10.00°` | **`margin = 32.81 mm`, `tip = 12.20°`** | `stable=True`, `total = 992.68 g` |

> **Why `92.5 / 100` (`-0.5 pt` vs `v5.0`)?** `v6.0` earns genuine engineering credit for splitting the rigid feet into **`4/4` watertight hinged curling toe-pad shells (`100.0%` DFM)**, reducing **`torso_ribs_L_R` `>45°` overhangs by `-3.2%`**, and tightening **`skull_upper` overhangs (`13.1%`) + bed contact (`+219.2 mm²`)**. However, an honest independent audit notes three regressions/gaps: **(1)** no standalone `designs/006_trex_v6_lifelike.md` guide exists yet for the new M3 toe-hinge assembly & tendon/micro-band rigging (`-0.5 pt` in Section 9), **(2)** `trex_v6_03_neck_pack.stl` bed contact dropped from `648.0 → 352.1 mm²` (`min_part 216.0 → 102.1 mm²`) and `>45°` OH ticked up from `13.9% → 15.5%`, and **(3)** `metrics.json` mass divergence widened to **`100.1 g`**.

---

## 200-Rule Score Breakdown (`92.5 / 100`)

| Section | Score | Delta vs `v5.0` | Key Verified Evidence |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP Safety & Category Fit | **9.5 / 10** | `0.0` | 100% original parametric `manifold3d`/SDF Python build (`build_trex_v6_lifelike.py`); zero stolen STLs/logos; preserves `v5.0`, `v4.4`, `v4.3` untouched. (`-0.5`: final licensing/listing metadata not yet specified.) |
| 2. Buyer Appeal & Demographic Fit | **9.5 / 10** | `0.0` | Authentic anatomical upgrades: curling 3-toe feet (`+22°` push-off / `-18°` swing), sleek `dino_kimchi`-inspired arched neck rib hoops, refined lacrimal brow ridges & rounded chest shroud. (`-0.5`: physical hero photography pending.) |
| 3. Mesh Integrity & CAD Architecture | **10.0 / 10** | `0.0` | **13 / 13 printable STLs + assembled showcase** independently confirmed `watertight=True`, `winding_consistent=True`, **`0` sealed voids**, **`0` floating shells**, and exact expected component count (`35 / 35` across plates). |
| 4. Bambu Lab P1S Build Volume & Orientation | **9.0 / 10** | `0.0` | **13 / 13 `safe_240_margin=True`** (largest plate `196.07 × 123.09 × 41.70 mm`, `59.9 mm` margin). All flat bed contacts `146.6–6,339.3 mm²`. (`-1.0`: `chassis_core` remains an `11.71 h` / `203.6 g` single print; `neck_pack` bed contact fell to `352.1 mm²` / `102.1 mm²` min; `metrics.json` underestimates realistic mass by `100.1 g`.) |
| 5. Structural Strength, Walls & Overhangs | **8.5 / 10** | `0.0` | Wins: **`feet_pair` `100.0%` DFM (`OH45=2.6%`)**, `torso_ribs_L_R` `OH45` improved **`18.1% → 14.9%`**, `skull_upper` improved **`13.5% → 13.1%`**. **(`-1.5` honest deduction):** **`8 / 13` plates exceed `12%` `>45°` OH** (worst: `jaw_lower` **`20.8%`**, `shins_linkages` **`16.5%`**, `neck_pack` **`15.5%`** up `+1.6%` vs v5.0, `torso_ribs_L_R` `OH60` up `10.1% → 12.9%`). |
| 6. Tolerances, Joints & Fasteners | **9.5 / 10** | `0.0` | Verified **`M3` toe-hinge ears** (`Ø3.4 mm` bore, `±6.4 mm` inner gap = `12.8 mm`), `12.0 mm` mating tongue (**`0.40 mm/side` clearance**), outer arc relief pockets (`r=5.75 mm`), twin `Ø2.4 mm` dorsal tendon hook lugs, optional `Ø2.2 mm` push-rod ear, plus all v5.0 tolerances (`608ZZ`, `25T` horn, `0.40 mm/side` belly tray slip fit). (`-0.5`: physical `varA`/`varB`/`varC` & M3 hinge test pending.) |
| 7. Materials, AMS Color & Slicing Strategy | **9.0 / 10** | `0.0` | On-hand PLA Orange/White + Support PLA interface leveraged cleanly; realistic `dfm_engine.py` cost **`USD 13.73`** (`686.7 g`). (`-1.0`: optional **PETG** upgrade still undocumented for `chassis_core` / `thighs_pair` under `20 kg·cm` hip torque; no pre-painted `.3mf` plate yet.) |
| 8. Electronics, Kinematics & Real Hardware Fit | **10.0 / 10** | `0.0` | All 5 real-motor bays preserved (`DS3218MG`, `MG996R`, `MG90S`, `608ZZ`, `25T` CNC horn, removable belly tray). All 3 `neck_pack` collars raycast **OPEN** straight through `+X` (`hit_count=0`). RC-loaded (`+320.4 g`, `992.68 g` total) **`stable=True`**, `tipping_margin=32.81 mm`, `min_tipping_angle=12.2°`. |
| 9. Visual Verification, Renders & Documentation | **9.0 / 10** | **`-0.5`** | Clean inline docstrings in `build_trex_v6_lifelike.py` & matching `metrics.json` geometry counts. **(`-1.0` deduction):** No standalone `designs/006_trex_v6_lifelike.md` build guide yet for the new M3 toe-hinge assembly & micro-band tendon routing (`designs/006_trex_v5_wiring_and_build_guide.md` predates v6.0 feet), and `metrics.json` mass diverges by **`100.1 g`**. |
| 10. Continuous Improvement, Tracking & Test Evidence | **8.5 / 10** | `0.0` | Strict 4-agent lane separation; clean additive evolution from `v5.0`. **(`-1.5` honest deduction):** **`UNTESTED` physically** — zero printed test coupon, zero caliper servo-ear/toe-hinge delta readings, and zero floor-walk video in `TRACKER.md`. |
| **TOTAL** | **`92.5 / 100`** | **`-0.5 pt`** | **Verdict: `REVISE` (Coupon Ready — `UNTESTED`)** |

---

## Independent DFM Audit — All 13 Printable Plates (`dfm_engine.py`)

*Executed with `product_studio/.venv/bin/python` · `PLA`, `3` walls, `15%` gyroid infill, `0.4 mm` nozzle.*

| Plate File | WT | Comps (Act/Exp) | Voids | Float | BBox (`mm`) | Flat Bed (`mm²`) | Min Part (`mm²`) | `>45°` OH | `>60°` OH | DFM | Mass (`g`) | Time (`h`) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `trex_v6_00_coupon_varABC.stl` | ✅ | `1/1` | `0` | `0` | `96.0 × 36.0 × 18.0` | `3,456.0` | `3,456.0` | `0.8%` | `0.5%` | **`100.0%`** | `17.3` | `1.03` |
| `trex_v6_01_skull_upper.stl` | ✅ | `1/1` | `0` | `0` | `117.24 × 68.59 × 46.92` | `1,684.3` | `1,684.3` | **`13.1%`** | `8.1%` | `83.3%` | `48.7` | `2.90` |
| `trex_v6_02_jaw_lower.stl` | ✅ | `1/1` | `0` | `0` | `97.57 × 58.90 × 24.51` | `216.6` | `216.6` | **`20.8%`** | **`13.6%`** | `83.3%` | `18.7` | `1.14` |
| `trex_v6_03_neck_pack.stl` | ✅ | `3/3` | `0` | `0` | `106.0 × 65.56 × 62.80` | `352.1` | `102.1` | **`15.5%`** | `11.5%` | `83.3%` | `42.5` | `2.61` |
| `trex_v6_04_chassis_core.stl` | ✅ | `1/1` | `0` | `0` | `170.0 × 84.0 × 98.0` | `1,728.5` | `1,728.5` | **`14.4%`** | **`13.8%`** | `83.3%` | `203.6` | `11.71` |
| `trex_v6_05_torso_ribs_L_R.stl` | ✅ | `2/2` | `0` | `0` | `134.89 × 194.26 × 52.66` | `1,325.2` | `329.8` | **`14.9%`** | **`12.9%`** | `83.3%` | `83.3` | `4.84` |
| `trex_v6_06_forearms_pair.stl` | ✅ | `2/2` | `0` | `0` | `88.38 × 26.70 × 13.31` | `146.6` | `73.3` | **`14.7%`** | `10.9%` | `83.3%` | `3.5` | `0.25` |
| `trex_v6_07_thighs_pair.stl` | ✅ | `2/2` | `0` | `0` | `144.22 × 85.50 × 33.85` | `2,756.9` | `1,378.4` | **`14.1%`** | **`14.1%`** | `83.3%` | `58.4` | `3.38` |
| `trex_v6_08_shins_linkages.stl` | ✅ | `4/4` | `0` | `0` | `194.0 × 83.73 × 24.10` | `1,836.3` | `110.8` | **`16.5%`** | **`16.3%`** | `83.3%` | `29.8` | `1.76` |
| `trex_v6_09_ankles_pair.stl` | ✅ | `2/2` | `0` | `0` | `60.0 × 47.76 × 21.40` | `520.6` | `260.3` | `8.2%` | `6.3%` | **`100.0%`** | `9.7` | `0.63` |
| `trex_v6_10_feet_pair.stl` | ✅ | `4/4` | `0` | `0` | `131.52 × 107.48 × 30.08` | `5,804.1` | `821.0` | `2.6%` | `1.7%` | **`100.0%`** | `40.9` | `2.40` |
| `trex_v6_11_tail_segments.stl` | ✅ | `10/10` | `0` | `0` | `196.07 × 123.09 × 41.70` | `5,163.0` | `176.7` | `8.0%` | `6.7%` | **`100.0%`** | `93.1` | `5.34` |
| `trex_v6_12_belly_tray.stl` | ✅ | `1/1` | `0` | `0` | `122.0 × 58.0 × 25.20` | `6,339.3` | `6,339.3` | `0.7%` | `0.7%` | **`100.0%`** | `37.3` | `2.17` |
| **TOTAL (13 Plates)** | **13/13** | **35/35** | **`0`** | **`0`** | **All `≤196.07 mm` (`safe_240`)** | **All `≥146.6`** | **All `≥73.3`** | *8 warn* | *Tree sup.* | *5 @ 100%* | **`686.7 g`** | **`40.16 h`** |

- **Assembled Showcase (`trex_v6_assembled_walker.stl`):** `645.92 × 159.50 × 230.62 mm` · `87,658` tris · `33` comps · `watertight=True` · `winding_consistent=True` · `sealed_voids=0` · `bed=2,902.0 mm²`.
- **Physics Stability (`physics_engine.py`):**
  - Bare PLA (`672.28 g`): `CoM = [63.77, -0.92, 155.17] mm` · `tipping_margin = 38.93 mm` · `min_tipping_angle = 14.1°` · **`stable=True`**.
  - RC Loaded (`+320.4 g`, `992.68 g` total): `CoM = [55.81, -0.63, 151.90] mm` · **`tipping_margin = 32.81 mm`** · **`min_tipping_angle = 12.2°`** · **`stable=True`** *(directional margins: `+X 66.08 mm`, `-X 41.42 mm`, `+Y 66.86 mm`, `-Y 52.77 mm`; support polygon `12,504.6 mm²` across `18` contact vertices)*.

---

## Mandatory 4-Part Geometric Spot-Checks

1. **`trex_v6_10_feet_pair.stl` (`4/4` watertight hinged curling toe-pad shells — `100.0%` DFM):**
   - Verified **`WT=True`, `WC=True`, `4/4` shells, `sealed_voids=0`, `floating=0`, `DFM=100.0%`**, `OH45=2.6%`, `OH60=1.7%`, `bed=5,804.1 mm²`.
   - Mirrored pair breakdown:
     - `foot_hub_l/r` (2 shells): `21.63 cm³` each, `60.76 × 45.98 × 30.08 mm`, `bed = 2,081.0 mm²` each.
     - `toe_rack_l/r` (2 shells): `8.58 cm³` each, `43.63 × 51.50 × 17.62 mm`, `bed = 821.0 mm²` each.
   - CAD verified (`build_trex_v6_lifelike.py` lines 699–820):
     - **`M3` transverse toe-hinge ears:** `Ø3.4 mm` (`r=1.7`) bore at `TOE_HINGE_X=18.0`, `TOE_HINGE_Z=5.5`, ears at `Y=±8.8 mm` (`4.8 mm` thick → inner gap `±6.4 mm` = `12.8 mm`).
     - **`0.40 mm/side` running clearance:** mating `toe_rack` hinge tongue width is `12.0 mm` (`Y ∈ [-6.0, +6.0]`), plus outer arc clearance pockets (`r=5.75 mm`).
     - **Tendon hook lugs:** twin symmetric dorsal lugs on both `foot_hub` (`X=11.5, Z=14.0`) and `toe_rack` (`X=28.0, Z=13.0`) with **`Ø2.4 mm` (`r=1.2`)** anchor bores, plus optional active push-rod ear (`Ø2.2 mm`).
2. **`trex_v6_03_neck_pack.stl` (Curved rib hoops + `Ø10.6 mm` wire bore raycast `OPEN`):**
   - Verified **`WT=True`, `WC=True`, `3/3` collars, `sealed_voids=0`, `floating=0`**.
   - Volumes: `Collar 0 = 18.93 cm³` (`30.0 × 65.56 × 62.80 mm`), `Collar 1 = 17.36 cm³` (`30.0 × 61.56 × 58.00 mm`), `Collar 2 = 15.79 cm³` (`30.0 × 57.56 × 53.20 mm`).
   - Raycast along `+X` confirms **all 3 collars (`Neck[0]`, `Neck[1]`, `Neck[2]`) are OPEN straight through** (`hit_count=0`, `is_open_through_bore=True`) across `mid_z - 2.0` to `mid_z + 1.0 mm`, preserving clean `Ø10.6 mm` (`r=5.3`) Dupont-plug routing.
   - *Regression warning:* Curved arch lightening reduced bed contact from `648.0 mm²` (`216.0 mm²` min) in `v5.0` to **`352.1 mm²` (`102.1 mm²` min)** and raised `OH45` from `13.9%` → **`15.5%`**. Add a **`5 mm` outer brim** when slicing `neck_pack` to protect the smaller collar footprint from tip-over.
3. **`trex_v6_04_chassis_core.stl` (Open-bottom sump, `0` sealed voids):**
   - Verified **`WT=True`, `WC=True`, `1/1` shell, `sealed_voids=0`, `floating=0`**, `bed=1,728.5 mm²`, `OH45=14.4%`, `OH60=13.8%` (`flipped (-Z up)` slightly reduces OH to `13.6%`).
   - `Z=12 mm` horizontal cross-section confirms clean `120.0 × 56.0 mm` outer sump shell (`6` entities).
   - Hip axle Y raycast at `(-12, *, 50)` is **OPEN** (`hit_count=0`).
   - All `4×` sump-rim M3 screw bosses at `(±57.0, ±25.5)` are verified **blind `Ø2.8 mm × 13 mm` deep pilot/heat-set bores** (raycast hits closed ceiling cleanly at `13.0 mm` from `Z=0`, matching `mk_cyl(1.4, 14.0, center=(sx, sy, -50.0))` in CAD).
4. **`trex_v6_12_belly_tray.stl` (Removable vented cassette — `100.0%` DFM):**
   - Verified **`WT=True`, `1/1` shell, `sealed_voids=0`, `floating=0`, `DFM=100.0%`**, `OH45=0.67%`, `bed=6,339.3 mm²`, `37.3 g`, `2.17 h` (nearly support-free!).
   - All `4×` M3 flange clearance bores at `(±57.0, ±25.5)` raycast **OPEN** (`hit_count=0`).
   - `Z=15 mm` basket slice measures exact **`107.2 × 45.2 mm`**, confirming **`0.40 mm/side`** slip fit inside the `108.0 × 46.0 mm` chassis sump.

---

## Hard 20 Gate Check (`HARD_20_DONTS_AND_20_DOS.md`)

- **Critical Fails:** **`0`** (all 13 plates + assembled showcase watertight, `0` sealed voids, `0` floating parts, all `≤196.07 mm`, zero copyrighted IP/logos, zero unsafe high-RPM rotors, real datasheet hardware dimensions cited).
- **Active Warnings (Block `SHIP` Until Resolved):**
  - **`DN-06` / `DO-06` (Tree Supports Required):** `8 / 13` plates exceed `12%` `>45°` overhangs (worst: `jaw_lower` `20.8%`, `shins_linkages` `16.5%`, `neck_pack` `15.5%`). Use **Tree (Auto)** supports with White Support PLA interface (`0 mm` top Z-distance) on organic undersides.
  - **`DN-09` / `DN-19` / `DO-19` (`UNTESTED`):** **`trex_v6_00_coupon_varABC.stl` has not been physically printed and measured.** Verdict stays **`REVISE` (Coupon Ready — `UNTESTED`)**.

---

## Top 3 First-Print Checks for the User

1. **Print `trex_v6_00_coupon_varABC.stl` (`17.3 g`, `~1.03 h`, `100.0%` DFM) First + `trex_v6_10_feet_pair.stl` (`40.9 g`, `~2.40 h`, `100.0%` DFM):** Verify M3 clearance & `608ZZ` (`Ø22.0 mm`) press fit on the coupon first, then print one articulated foot pair to test **`0.40 mm/side` M3 toe-hinge smoothness**, `+22° / -18°` curl travel, and elastic micro-band return tension through the `Ø2.4 mm` dorsal hook lugs before committing to the **`11.71 h` / `203.6 g`** `chassis_core`.
2. **Add a `5 mm` Outer Brim on `trex_v6_03_neck_pack.stl` (`42.5 g`, `~2.61 h`) & Pull-Test a 3-Pin Dupont Plug:** Because the curved `dino_kimchi` lightening lowered collar bed contact to **`102.1 mm²` min (`352.1 mm²` plate)**, enable a `5 mm` brim to prevent mid-print detachment, then confirm your `3`-pin servo Dupont plug pulls cleanly through the `Ø10.6 mm` internal bore without snagging.
3. **Inspect Tree Support Placement & `chassis_core` Orientation in Bambu Studio Before Slicing:** Preview `jaw_lower` (`20.8%` OH), `shins_linkages` (`16.5%` OH), and `torso_ribs_L_R` (`14.9%` OH / `12.9%` `>60°` OH) with **Tree (Auto)** supports, and compare `trex_v6_04_chassis_core.stl` `as_exported` vs `flipped (-Z up)` (`13.6%` OH) before launching the `11.71 h` print.

---

## Top 5 Concrete Fixes / Refinements (Next Round)

1. Author a concise standalone **`designs/006_trex_v6_lifelike.md`** build supplement documenting the M3 toe-hinge fastener length, elastic micro-band / return-tendon rigging, optional push-rod linkage, and brim callout for `neck_pack`.
2. Sync `outputs/trex_v6_lifelike/metrics.json` mass formula with `product_studio/app/dfm_engine.py` (`686.7 g` / `40.16 h` realistic shell+gyroid vs `586.6 g` simple factor — currently short by **`100.1 g`**).
3. Add a **`+2 mm` flat-bottom pad** or default `5 mm` brim recommendation on `trex_v6_03_neck_pack.stl` to recover bed stability lost vs `v5.0` (`648.0 → 352.1 mm²`).
4. Add an optional **PETG** print-profile note for `trex_v6_04_chassis_core.stl` and `trex_v6_07_thighs_pair.stl` to resist creep under `20 kg·cm` `DS3218MG` hip torque.
5. Log physical `coupon_varABC` + `feet_pair` caliper deltas & video in `idea-to-print/07_track/TRACKER.md` to unlock `SHIP` eligibility.

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical caliper readings from `trex_v6_00_coupon_varABC.stl`, a real `M3` screw + elastic micro-band articulation test video of `trex_v6_10_feet_pair.stl`, and a `3`-pin Dupont plug pull-through check on `trex_v6_03_neck_pack.stl`.
- **Anything Running Wrong or Out of Sync:**
  - `outputs/trex_v6_lifelike/metrics.json` reports `586.6 g` total (simple volume factor), whereas `product_studio/app/dfm_engine.py` computes **`686.7 g` (`40.16 h`, `USD 13.73`)** for `3` walls + `15%` gyroid infill (`100.1 g` delta).
  - No standalone `designs/006_trex_v6_lifelike.md` exists yet (only `006_trex_v5_wiring_and_build_guide.md`).
  - `product_studio/app/dfm_engine.py` still emits harmless NumPy `RuntimeWarning` matmul warnings during orientation optimization (no impact on numbers).
  - As instructed, Critic did **not** edit any Producer CAD, `designs/*`, `INDEX.md`, or `BACKLOG.md`.
