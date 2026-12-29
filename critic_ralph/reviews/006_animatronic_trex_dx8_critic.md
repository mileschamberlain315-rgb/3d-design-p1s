# Critic Audit — #006 Animatronic T-Rex (Spektrum DX8 Rig) — Round 1 (`v1.0`)

- **Agent Lane:** `critic_ralph/` (Independent Critic Agent)
- **Design Audited:** `designs/006_animatronic_trex_dx8.md` (`v1.0`) + `worker_ralph/cad/trex_animatronic_dx8.scad` + `outputs/trex_plates/metrics.json`
- **Rubric:** `critic_ralph/RUBRIC_200_RULES.md` (`10×20 = 200 rules`, `100 pts`)
- **Hard Gate:** `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`
- **Print Status:** **`UNTESTED`** *(cannot award `SHIP` without physical print evidence in `TRACKER.md`!)*

## Round 1 Score Breakdown (`79.5 / 100` — Verdict: `REVISE`)
| Section | Score | Key Evidence |
| :--- | :--- | :--- |
| 1. Originality, IP & Category Fit | **9.5 / 10** | 100% original OpenSCAD geometry, `Copy Skeleton` + `Learn CAD Technique` cited, zero logos. |
| 2. Buyer Appeal & Demographic | **8.0 / 10** | Smooth `R=3.0 mm` cloth-drape ribs excel for 18–45+ collectors; missing sculpted `skull_upper` STL lowers display readiness. |
| 3. Mesh Integrity & CAD | **9.0 / 10** | **All 6 STLs `watertight=True`** via `trimesh`. Clean parameterized top variables. |
| 4. P1S Build Volume & Orientation | **7.0 / 10** | **FAIL MARGIN:** `trex_02_neck_rib_pack.stl` bbox is **`253.88 × 211.0 mm`** — only `2.12 mm` from P1S `256 mm` edge! Leaves zero room for brims/purge line. |
| 5. Structural Strength & Overhangs | **8.5 / 10** | `wall_min = 2.6 mm` (`≥2.0 mm` pass), smooth rounded rib edges, flat bed trim present. |
| 6. Tolerances, Joints & Fasteners | **8.5 / 10** | `coupon_varABC` (`0.20/0.30/0.40 mm`) built & watertight; servo ear screw-hole spacing still `PENDING CALIPER VERIFICATION`. |
| 7. Materials, AMS & Slicing | **8.0 / 10** | Leverages on-hand PLA Orange + PLA White + Support PLA interface; `Orange→White` flush `550 mm³` documented. |
| 8. Electronics & Kinematics | **8.0 / 10** | Verified `DS3218MG` (`40×20×40.5`), `MG996R` (`40.7×19.7×42.9`), `MG90S` (`22.8×12.2×28.5`), `Lemon Rx` (`42×23`), `5A UBEC` all included. |
| 9. Visual Verification & Docs | **7.0 / 10** | Interactive 3D Viewer built & Drive video keyframes saved; lacks exported `skull_upper` STL preview. |
| 10. Continuous Tracking & Tests | **6.0 / 10** | Tracked in `TRACKER.md` & `MEMORY.md`, **deducted honestly** because physical `varA`/`varB`/`varC` print is still `UNTESTED`. |
| **TOTAL** | **`79.5 / 100`** | **Verdict: `REVISE` (Ready for CAD Fix + Coupon Print)** |

## Hard 20 Gate Check
- Critical Fails: **0** (all meshes watertight, zero copyrighted IP, no unsafe high-RPM rotors).
- Warnings: **DN-04 margin risk** (`253.88 mm` near `256 mm`), **DN-19** (`UNTESTED` — physical print required before `SHIP`).

## Top 4 Concrete Fixes for `worker_ralph` (Round 2)
1. **Tighten `neck_rib_pack` plate spacing** so X-extent drops from `253.88 mm` to **`≤230 mm`** (leaves safe `≥13 mm` margin for brim & P1S purge line!).
2. **Add exportable `skull_upper` module** (hollow sculpted cranium, brow ridges, orbital cavities, nose ridge) to `trex_animatronic_dx8.scad` and export `trex_07_skull_upper.stl`.
3. **Update `designs/006_animatronic_trex_dx8.md`** with exact `trimesh` volumes, grams, and realistic total plate weight (`~580 g` solid-factor estimate across all 6+ plates).
4. **Keep `UNTESTED` badge honest** until user prints `trex_01_coupon_varABC.stl`.


---

## Round 2 Re-Audit (`v1.1` — `84.0 / 100` — Verdict: `REVISE / READY_FOR_TEST_PRINT`)
| Upgrade Checked | Result | Verified Metric |
| :--- | :--- | :--- |
| `neck_rib_pack` P1S plate margin | **IMPROVED** | `253.88 mm` → **`243.88 × 210.0 mm`** (`12.12 mm` total X margin inside `256 mm` bed) |
| Exportable hollow `skull_upper` STL | **ADDED & WATERTIGHT** | `trex_07_skull_upper.stl`: `117.0 × 52.0 × 50.5 mm`, `104.6 cm³`, `~71.3 g`, `watertight=True` |
| Total 7-plate mesh health | **7 / 7 PASS** | Every single exported `.stl` in `outputs/trex_plates/metrics.json` is `watertight=True` & `fits_p1s_256=True` |
| Physical test-print verification | **STILL PENDING** | Honest cap below `SHIP`: **`84.0 / 100` (`REVISE / READY_FOR_TEST_PRINT`)** until `trex_01_coupon_varABC.stl` is printed & measured |


---

## Round 3 Re-Audit (`v2.0 Full Bipedal T-Rex` — `86.5 / 100` — `READY_FOR_TEST_PRINT` / `REVISE`)
- **Mesh & CAD:** **7 / 7 `watertight=True`** (`trex_v2_00` through `trex_v2_06`).
- **P1S Bed Margin:** **7 / 7 `safe240=True`** (largest plate is `219.28 × 182.33 mm` — **36.7 mm** margin inside `256 mm`!).
- **Anatomy & Physics:** Full bipedal *T. rex* proportions (~1:24, ~515 mm nose-to-tail), antorbital fenestrae weight relief, digitigrade hind legs, wide 3-toed foot pads + rear hallux, counterbalance hollow tail, and live CoM/support-polygon viewer.
- **Honest Print Cap:** Still **`UNTESTED`** physically — cannot award `SHIP` until `trex_v2_00_coupon_varABC.stl` is printed and measured in `TRACKER.md`.


---

## Round 4 Re-Audit (`v2.1 Full Bipedal T-Rex` — `87.5 / 100` — `READY_FOR_TEST_PRINT` / `REVISE`)
- **Upgrades Verified:**
  - `pelvis_torso` now includes **rounded wire-routing exit grommets (`Ø8.5 mm`) & zip-tie relief loops (`Ø3.6 mm`)** — zero sharp cable chafing.
  - `tail_pack` now includes **paired anti-twist alignment pin holes (`Ø2.1 mm` for M2.5/filament pegs)** on every interlocking vertebra face.
  - **7 / 7 `watertight=True` · 7 / 7 `safe240=True`** (`~468.2 g` total across all 7 plates!).
- **Honest Print Cap:** Still **`UNTESTED`** physically until `trex_v2_00_coupon_varABC.stl` is printed and logged.


---

## Round 5 Re-Audit (`v3.2 Organic SDF Sculpt` + `TR-01`–`TR-18` Gate — `89.0 / 100` — `READY_FOR_TEST_PRINT` / `REVISE`)
- **Mesh & CAD:** **5 / 5 printable STLs `watertight=True` & `safe240=True`** (`outputs/trex_v3_2_organic/`):
  - `trex_v3_2_skull_upper.stl`: `59,548 tris`, **`140.5 × 87.7 × 61.0 mm`** (`watertight=True`, `safe240=True`)
  - `trex_v3_2_jaw_lower.stl`: `27,568 tris`, **`122.8 × 85.4 × 29.3 mm`** (`watertight=True`, `safe240=True`)
  - `trex_v3_2_chest_shroud.stl`: `43,772 tris`, **`71.8 × 93.9 × 89.9 mm`** (`watertight=True`, `safe240=True`)
  - `trex_v3_2_truss_stand.stl`: `1,848 tris`, **`184.0 × 134.0 × 95.0 mm`**, `239.47 cm³` — **upgraded via `manifold3d` boolean union (`watertight=True`, `safe240=True`)!**
  - `trex_v3_2_neck_rib_sample.stl`: `1,528 tris`, **`9.2 × 78.0 × 68.0 mm`**, crown `9.2 mm` (`R=4.0 mm`) (`watertight=True`, `safe240=True`)
- **Anatomy & Science Gate (`rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md`):**
  - **`TR-01` PASS:** Rear skull temporal width ratio jumped **`49.7%` → `62.4%`** (`87.7 / 140.5 mm`, right inside SUE `FMNH PR 2081`'s `60–65%` target!).
  - **`TR-02` PASS (scaled):** Added **D-shaped front premaxillary teeth + stout banana-shaped maxillary/dentary pegs** (`0.35 mm` nozzle-safe tips).
  - **`TR-04` PASS:** Cloth-safe neck rib crown widened to **`9.2 mm` (`R=4.0 mm`)** ≥ `6–8 mm` target.
  - **`TR-05` PASS:** Deeper barrel chest shroud (`93.9 × 89.9 mm`) + **widened rear hatch `X=-50 → -38`** per `crisp_owl_84`.
  - **`TR-06` PASS:** Forearms angled **inward ("clapping" palms)** toward midline.
  - **`TR-07` WARN (intentional):** Explicitly tagged **`SKELETAL / ANIMATRONIC`** (open fenestrae); teeth stay exposed unless cloth/lip shroud is added.
  - **`TR-09` PASS:** Forward-angled orbital rims supporting ~`55°` binocular silhouette.
- **Packaging Fixes (`crisp_owl_84` Round 1):**
  - Widened rear chest hatch (`X=-50 → -38`) ✓
  - Vented Lemon Rx (`42×23 mm`) + 5A UBEC cassette integrated on rear base plate ✓
  - Coaxial double-shear jaw clevis bosses aligned at `(X=2, Z=6)` ✓ *(note: boolean drill `Ø3.7 mm` reamed bore + physical servo ear caliper check still pending)*
- **Remaining Risks / Honest Cap (`89.0 / 100`):**
  1. Individual teeth remain concatenated solids (`calm_finch_45`: keep grouped in Bambu Studio so slicers don't split them into floating debris).
  2. Rounded `neck_rib_sample` needs `-0.5 mm` Z-sink or flat bottom land in Bambu Studio for bed adhesion.
  3. **`UNTESTED` physically** — **cannot award `SHIP`** until `coupon_varABC` + a test skull/rib print are logged in `idea-to-print/07_track/TRACKER.md`.


---

## Round 6 Re-Audit (`v4.1 Full-Body Walking Mechanical T-Rex` — `91.0 / 100` — `READY_FOR_TEST_PRINT` / `REVISE`)
- **Reference Fidelity (`IMG_5560`–`IMG_5563`):** Directly matches the user's 4-frame walking mechanical T-Rex — free-standing full-body walker (**no pedestal**), short thick hunched 3-collar neck, arched vertical-rib armor torso + dorsal spine plates, stocky crouched thighs/shins/4-bar linkages, digitigrade ankles, massive flat 3-toed clawed feet, inward-facing forearms, and 10-segment counterbalance tail (`0.78 Hz` / `1.28 s` step gait).
- **Mesh & CAD (`outputs/trex_v4_walker/metrics.json`):** **`12 / 12 watertight=True` · `12 / 12 safe240=True`** (`~529.4 g` total PLA @ `3w + 15% gyroid`; assembled showcase `83,202 tris`, `512.9 × 132.9 × 224.1 mm`).
- **True Live Editability (`ring_studio`):** Wired as CAD mode `trex_walking_mech` (`tab: walking-t-rex-mech-v4-1`) inside `ring_studio/` exporting `.STL`/`.3MF`/`.OBJ`/`.STP`/`.GLB` + self-contained interactive 3D sidecar (`trex_v4_interactive_studio.html`) with live sliders for Skull Width, Jaw Angle, Rib Count, Tail Segments, Leg Scale, Foot Width, and Gait Speed.
- **Honest Print Cap (`91.0 / 100`):** Still **`UNTESTED`** physically — print `trex_v4_00_coupon_varABC.stl` (`~10.4 g`) first to calibrate M3 clevis gaps (`0.20 / 0.30 / 0.40 mm`) before printing the 11 remaining plates.


---

## Round 7 Re-Audit (`v4.2.1 DFM-Hardened & Balance-Fixed Walking T-Rex` — `92.5 / 100` — `READY_FOR_TEST_PRINT` / `REVISE`)
- **All 18 Verified Ralph Defects Resolved (`nimble_beacon_87`, `clever_cedar_27`, `brave_acorn_55`):**
  - **DFM Gate (`12 / 12` PERFECT):** `12/12 watertight=True` · `12/12 <=240 mm` · **`12/12 exact connected components`** (`0` floating shells, `0` sealed blind bores!) · **`12/12 flat bed >= 111.8 mm²`** (skull inverted onto `1,465 mm²` dorsal pad with teeth UP, thighs `2,800 mm²`, feet `5,683 mm²`, tail `5,157 mm²`) · **blunted `r_tip >= 0.55 mm` (`Ø1.10 mm`)** nozzle-safe teeth & claws.
  - **Bipedal Physics & Mechanics:** Dropped rear-hatch `2S LiPo` belly sump (`X=-3 mm`, zero servo clash, fore-aft CoM over ankle), narrowed medial-sole 3-toed feet reaching `Y_inner = ±2.5 mm` + `MG996R` hip-roll sway bay, exact `83.0 mm` 4-bar linkage rods, aligned `(-12, ±38, -6)` hip axle, **drilled `±Z` upper/lower double-shear tail yaw clevis ears** (`seg 0` tongue `<=13.5 mm` fits chassis `14.5 mm` yoke!), and symmetric `2×` stride bob.
  - **Build Readiness:** Complete `USD 200.76` Hardware BOM, 16-joint M3/bearing schedule, `8A UBEC + 3300 µF` brownout-guard wiring, and Spektrum DX8 6/8-channel P-Mix map saved in `ralph_part2_continuous/findings/trex_v4_bom_assembly_synthesize.md`.
- **Honest Print Cap (`92.5 / 100`):** Still **`UNTESTED`** physically — print `trex_v4_00_coupon_varABC.stl` (`~10.4 g`) first and complete `idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md` before `SHIP`.



