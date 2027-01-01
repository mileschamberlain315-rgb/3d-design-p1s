# Independent Intellisaurus Critic Audit (`SPEC v007`) — All 6 Utahraptor & Allosaurus Variants (A, B, C)

- **Auditor:** `critic_ralph` (Independent Critic — strictly read-only on Producer `.py` CAD and `designs/*.md`)
- **Rubrics & Gates:** [`critic_ralph/INTELLISAURUS_20_DOS_AND_20_DONTS.md`](../INTELLISAURUS_20_DOS_AND_20_DONTS.md) (`ID-DO-01..20`, `ID-DN-01..20`), [`critic_ralph/RUBRIC_200_RULES.md`](../RUBRIC_200_RULES.md), [`rules/CRITIQUE_RULES.md`](../../rules/CRITIQUE_RULES.md), `SPEC v007` (`[GATE:NO_FLAT_BASE_ARTICULATED_FOOT]`)
- **Target Product Folders:** `outputs/bambu_products/{utahraptor_varA_stalker_tendon, utahraptor_varB_intellisaurus_sprint, utahraptor_varC_sickle_biomech, allosaurus_varA_jurassic_tendon, allosaurus_varB_intellisaurus_hatchet, allosaurus_varC_crested_biomech}/`
- **Target CAD Modules:** `worker_ralph/cad/variants/build_{utahraptor,allosaurus}_var{A,B,C}_*.py`
- **Print Status:** **`UNTESTED`** *(all 6 variants are CAD-verified only; zero physical Bambu Lab P1S prints logged in [`idea-to-print/07_track/TRACKER.md`](../../idea-to-print/07_track/TRACKER.md) — `SHIP` is strictly blocked until physical test print evidence is logged)*
- **Overall Result:** **`6 / 6 READY_FOR_TEST_PRINT`** (`0` P0, `0` P1, `6` P2 non-blocking polish/sync notes)

---

## Executive Summary Table (All 6 Variants)

| Product Slug | Species / Var | Plates (`.stl` & `.3mf`) | `max_oh45` (Ind / Met) | Vol (`cm³`) / Mass (`g`) / Time | Zero-Base Foot (`ArchZ` / Bed÷Hull / Tripod) | Sickle Claw (`>=10 mm`) | Walk / Run / Dyn Jaw (`MG90S`) / 9-Corner | Skull Roof / Occipital | 200-Rule Score | Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`utahraptor_varA_stalker_tendon`** | Utahraptor **A** | `9/9` wt, `<=200 mm` | `9.63%` / `10.18%` | `431.95` / `317.14 g` / `19.18 h` | `4.91–7.81 mm` / `24.5%` / `2,903.9 mm²` | **`12.27 mm`** (`12.24` met) | **`0.000000 mm³`** / `0.000000 mm` | `2.15` / `2.42 mm` | **`92.5 / 100`** | **`READY_FOR_TEST_PRINT`** |
| **`utahraptor_varB_intellisaurus_sprint`** | Utahraptor **B** | `9/9` wt, `<=200 mm` | `9.49%` / `10.01%` | `436.85` / `320.73 g` / `19.39 h` | `5.00–8.29 mm` / `25.1%` / `3,136.1 mm²` | **`12.23 mm`** (`12.19` met) | **`0.000000 mm³`** / `0.000000 mm` | `2.15` / `2.42 mm` | **`93.0 / 100`** | **`READY_FOR_TEST_PRINT`** |
| **`utahraptor_varC_sickle_biomech`** | Utahraptor **C** | `9/9` wt, `<=200 mm` | `9.19%` / `9.17%` | `440.40` / `323.21 g` / `19.54 h` | `5.29–9.05 mm` / `24.3%` / `3,320.9 mm²` | **`10.06 mm`** (`12.14` met) | **`0.000000 mm³`** / `0.000000 mm` | `2.15` / `2.42 mm` | **`92.5 / 100`** | **`READY_FOR_TEST_PRINT`** |
| **`allosaurus_varA_jurassic_tendon`** | Allosaurus **A** | `9/9` wt, `<=200 mm` | `9.58%` / `10.28%` | `473.91` / `342.97 g` / `20.64 h` | `4.91–7.79 mm` / `24.1%` / `3,282.4 mm²` | N/A | **`0.000000 mm³`** / `0.000000 mm` | `2.92` / `2.72 mm` | **`92.5 / 100`** | **`READY_FOR_TEST_PRINT`** |
| **`allosaurus_varB_intellisaurus_hatchet`** | Allosaurus **B** | `9/9` wt, `<=200 mm` | `9.72%` / `10.37%` | `484.46` / `347.05 g` / `20.87 h` | `4.93–8.21 mm` / `24.3%` / `3,636.6 mm²` | N/A | **`0.000000 mm³`** / `0.000000 mm` | `2.92` / `2.72 mm` | **`93.0 / 100`** | **`READY_FOR_TEST_PRINT`** |
| **`allosaurus_varC_crested_biomech`** | Allosaurus **C** | `9/9` wt, `<=200 mm` | `9.23%` / `9.09%` | `480.20` / `346.31 g` / `20.84 h` | `5.22–8.97 mm` / `23.2%` / `3,883.0 mm²` | N/A | **`0.000000 mm³`** / `0.000000 mm` | `2.92` / `2.72 mm` | **`93.0 / 100`** | **`READY_FOR_TEST_PRINT`** |

---

## 1. Independent Verification Evidence (`trimesh` + `manifold3d` + Möller–Trumbore Raycast)

All 6 variants were independently verified using `product_studio/.venv/bin/python` directly on the exported `outputs/bambu_products/<slug>/*.stl`, `*.3mf`, `assembled.stl`, `preview.png`, `build_assembled_at_phase`, and `build_servo_test`:

### 1.1 Zero-Base-Box Articulated Foot Gate (`[GATE:NO_FLAT_BASE_ARTICULATED_FOOT]`) — **6/6 PASS**
- **NO Flat Base Box Proven Mathematically:** Across all 6 variants, actual ground-contact triangle area (`Z <= 0.45 mm`, `nz < -0.90`) is only **`23.2%–25.1%`** of the foot's 2D ConvexHull support polygon (`13.7%–15.9%` of XY bbox), confirming wide open daylight between toes and under the metatarsal instep rather than a flat slab (`> 85%`).
- **Arched Instep Daylight (`ArchZ > 3.5 mm`, `ID-DO-02 >= 4.0 mm`):** Independent upward Möller–Trumbore raycasts (`125` rays across the hub instep band) measured **`55–63` rays `>= 3.5 mm`** with arch ceiling daylight peaking at **`7.79–9.05 mm`** (`metrics.json` minimum arch throat **`4.91–5.29 mm`**).
- **Wider Tripod Support Polygon (`ID-DO-01`, `ID-DO-03`):**
  - *Utahraptor:* Var A `52.34×93.46 mm` (`2,903.9 mm²`, `1.18×` width / `1.42×` area), Var B `55.76×97.57 mm` (`3,136.1 mm²`, `1.26×` / `1.53×`), Var C `57.63×102.14 mm` (`3,320.9 mm²`, `1.30×` / `1.62×`).
  - *Allosaurus:* Var A `52.99×94.10 mm` (`3,282.4 mm²`, `1.18×` / `1.53×`), Var B `57.62×98.27 mm` (`3,636.6 mm²`, `1.28×` / `1.69×`), Var C `59.07×102.91 mm` (`3,883.0 mm²`, `1.32×` / `1.81×`).
- **Utahraptor Raised Digit II Sickle Claw (`>= 10.0 mm`):** Independently measured on posed `toe_rack_l` in stance (`Z = 0` ground):
  - `utahraptor_varA`: **`12.27 mm`** (`metrics.json`: `12.24 mm`) — **PASS**.
  - `utahraptor_varB`: **`12.23 mm`** (`metrics.json`: `12.19 mm`) — **PASS**.
  - `utahraptor_varC`: **`10.06 mm`** (`metrics.json`: `12.14 mm`) — **PASS** *(enlarged `1.18×` curved blade tip sits at `10.06 mm`; see P2-4)*.
- **Foot Articulation Collision (`foot_hub` ↔ `toe_rack`):** **`0.000000 mm³`** across stance, Walk, and Run on all 6 variants.

### 1.2 Genuine Architectural Distinctness (A vs B vs C) — **6/6 PASS**
Visual inspection of all 6 `preview.png` sheets (`read_file` high-res) AND independent per-plate STL geometry & live kinematic telemetry diffs confirm each variant is a genuinely distinct 3D architecture (never a recolored clone):

- **Utahraptor A vs B vs C:**
  - **Assembled BBox & Tris:** Var A `543.3×142.2×188.0 mm` (`107,634` tris, `431.95 cm³`) · Var B `541.9×147.5×185.1 mm` (`110,690` tris, `436.85 cm³`) · Var C `540.8×149.8×198.3 mm` (`109,086` tris, `440.40 cm³`).
  - **Sculptural Plate Deltas (`cm³`):** `01_skull_and_jaw` (`42.42 / 42.32 / 42.81`), `03_torso` (`34.81 / 37.55 / 37.00`), `04_neck` (`26.29 / 27.12 / 26.43`), `05_legs` (`38.91 / 38.30 / 40.32`), `07_feet` (`23.63 / 25.72 / 27.31`), `08_tail` (`59.32 / 59.37 / 59.70`).
  - **Visual & Kinematic Identity (`preview.png` + Walk `phase=0.25`):** Var A sleek aero fairing & dorsal tendon grooves (`jaw 22.0°`, `neck_yaw 12.935°`, `tail_yaw -12.438°`, `r_toe_curl 18.68°`); Var B Intellisaurus nested gimbal collars + ribbed flank actuator pods + traction pes (`jaw 28.0°`, `neck_yaw 16.169°`, `tail_yaw -13.681°`, `r_toe_curl 19.57°`); Var C dorsal quill/osteoderm crest + caudofemoralis thighs + `1.18×` sickle blade (`jaw 36.0°`, `neck_yaw 14.875°`, `tail_yaw -16.418°`, `r_toe_curl 20.46°`).
- **Allosaurus A vs B vs C:**
  - **Assembled BBox & Tris:** Var A `512.9×125.5×189.8 mm` (`122,216` tris, `473.91 cm³`) · Var B `511.6×130.1×187.8 mm` (`127,798` tris, `484.46 cm³`) · Var C `510.4×131.5×197.6 mm` (`124,468` tris, `480.20 cm³`).
  - **Sculptural Plate Deltas (`cm³`):** `01_skull_and_jaw` (`54.39 / 54.53 / 54.43`), `03_torso` (`37.25 / 39.87 / 36.55`), `04_neck` (`30.64 / 32.38 / 30.79`), `05_legs` (`34.30 / 33.46 / 36.46`), `07_feet` (`21.95 / 24.16 / 25.66`), `08_tail` (`89.21 / 93.98 / 89.89`).
  - **Visual & Kinematic Identity (`preview.png` + Walk `phase=0.25`):** Var A paired lacrimal brow horns & tendon torso fairing (`jaw 26.0°`, `tail_yaw -13.930°`, `l_hip -10.478°`); Var B nested gimbal collars + ribbed flank actuator pods + traction pes (`jaw 32.0°`, `tail_yaw -15.323°`, `l_hip -11.330°`); Var C dorsal neural-spine ridge + muscular thighs + wide `3,883.0 mm²` talon pes (`jaw 42.0°`, `tail_yaw -18.388°`, `l_hip -9.240°`).

### 1.3 Mesh Integrity, Dynamic Jaw, 9-Corner Neck & 17-Key Telemetry — **6/6 PASS**
- **Printable Plates (`54/54` `.stl` & `54/54` `.3mf`):** `100%` watertight, `100%` winding-consistent, `0` degenerate triangles, `0` floating components, all `<= 200.0 mm` (`<= 240 mm` P1S safe envelope), `max_oh45 = 9.19%–9.72% <= 12.0%`. All individual shells in `assembled.stl` are watertight (`53/53` on Utahraptor A/B/C; `52/52` on Allosaurus A/B/C).
- **Walk / Run Collisions (`manifold3d`):** **`0.000000 mm³`** across `skull↔jaw`, `foot_hub↔toe_rack`, and `leg↔torso` on all 6 variants.
- **Dynamic Jaw Sweep (`build_servo_test`):** **`0.000000 mm³`** across `0°, 10°, 20°, 30°, 40°` (Utahraptor) and `0°, 12°, 24°, 36°, 48°` (Allosaurus) for BOTH `skull↔jaw` AND real `MG90S` (`22.8×12.2×28.5 mm` + `32.5×12.2×2.5 mm` ears) vs `jaw` and `skull`.
- **9-Corner Bilateral Neck Sweep (`±22° Yaw × ±15° Pitch`):** **`0.000000 mm`** rigid pushrod closure error across all 6 variants.
- **Skull Wall Thickness (`ID-DN-16` `>= 2.0 mm`):** Independent Möller–Trumbore raycasts measure cranial roof `2.1500 mm` / occipital `2.4200 mm` (Utahraptor A/B/C) and cranial roof `2.9205 mm` / occipital `2.7200 mm` (Allosaurus A/B/C).
- **Live 17-Key Telemetry:** All 6 modules return exact 17-key `telemetry` dicts (`13/15` non-zero numeric keys at `phase=0.25` walk, `neck_style='bilateral_2axis'`, `mode='walk'|'run'|'bench_test'`) alongside distinct top-level `variant`/`variant_code`/`variant_spec` metadata.

---

## 2. Intellisaurus 20 Do's & 20 Don'ts Gate (`ID-DO-01..20` & `ID-DN-01..20`)

- **20 Don'ts (`ID-DN-01..20`):** **`20 / 20 PASS` (`0` Hard Disqualifiers)** across all 6 variants. Zero flat base boxes (`ID-DN-01`), zero plantigrade collapse (`ID-DN-02`), raised Hallux & Utahraptor Digit II sickle claw `>= 10.06 mm` (`ID-DN-03`), hip-centered COM balance (`ID-DN-04`), proximal hip/torso servo placement (`ID-DN-05`), double-supported shafts (`ID-DN-06`), M2/M3 machine fasteners (`ID-DN-07`), dynamic jaw & 9-corner neck sweeps verified `0.000000 mm³` (`ID-DN-08`), cranial walls `>= 2.15 mm` (`ID-DN-16`), `100%` watertight plates (`ID-DN-17`), `03_torso` bed contact `156.2–167.4 mm² >= 150 mm²` (`ID-DN-18`), 100% original parametric CAD (`ID-DN-19`), zero fabricated `SHIP`/`TESTED` claims (`ID-DN-20`).
- **20 Do's (`ID-DO-01..20`):** **`19 / 20 PASS`, `1` Partial/Advisory (`ID-DO-13`):** Base BOMs specify a single `5V 3A Micro UBEC`; recommend adding an explicit dual-rail / LC-filtered Rx power note (P2-5). All core mechanical, foot, COM (`mean 8.65–11.94 mm`), torque SF (`> 3.3×`), coupon (`00_coupon_varABC`), and `UNTESTED` gating requirements pass.

---

## 3. Ranked Findings for Producer (`0` P0, `0` P1, `6` P2)

1. **P2-1 (Explicit `print_status: "UNTESTED"` in `metrics.json` & Registry Sync):** Add `"print_status": "UNTESTED"` / `"status": "CAD-VERIFIED (UNTESTED)"` to all 6 variant `metrics.json` files (matching `baby_varA/B/C`) and register all 6 `SPEC v007` variants in `designs/INDEX.md` and `idea-to-print/07_track/TRACKER.md`.
2. **P2-2 (`04_neck_and_couplers.stl` Low Bed Contact):** `min_bed_mm2 = 75.42 mm²` (Utahraptor A/B/C) and `98.65 mm²` (Allosaurus A/B/C); widen neck-segment base pads to `>= 110 mm²` in a future pass or mandate a `5–6 mm` outer brim in Bambu Studio.
3. **P2-3 (Lower Belly Chassis Visual Integration):** Visually in `preview.png`, the shared `02_chassis_and_belly` core (`179.46 cm³`) exposes a slightly boxy dark-gray lower rim below the sculpted torso clamshells across all 6 variants; consider optional snap-on variant belly skirts in `v008` while preserving `ID-DO-04` bench access.
4. **P2-4 (Utahraptor Var C Enlarged Sickle Tip Margin):** Independent measurement on `utahraptor_varC_sickle_biomech` puts the `1.18×` sickle blade tip at **`10.06 mm`** (`+0.06 mm` above the `10.0 mm` threshold); raise the Digit II root `+1.5 mm` in a future revision for comfortable `>= 11.5 mm` margin.
5. **P2-5 (Dual Isolated 5V Power Rail BOM Note — `ID-DO-13`):** Document a dedicated `5V` Rx BEC or LC filter alongside the `5V 3A` servo UBEC in the variant wiring spec so simultaneous hip+neck stall currents cannot brown out the Lemon Rx.
6. **P2-6 (Physical Bambu Lab P1S Test Print Gate for `SHIP`):** Strictly **`UNTESTED`** until `*_00_coupon_varABC.3mf` is physically printed on the P1S, caliper-checked, and logged in `idea-to-print/07_track/TRACKER.md`.

---

## 4. 200-Rule Rubric Breakdown (All 6 Variants)

| Rubric Section | Utahraptor A | Utahraptor B | Utahraptor C | Allosaurus A | Allosaurus B | Allosaurus C | Key Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. Originality, IP & Category** | `9.5` | `9.5` | `9.5` | `9.5` | `9.5` | `9.5` | 100% original CAD; `-0.5` pending `INDEX.md` variant sync |
| **2. Buyer Appeal & Silhouette** | `9.5` | `10.0` | `10.0` | `9.5` | `10.0` | `10.0` | Distinct A/B/C sculpts & arched zero-base feet; `-0.5` on Var A for slimmer visual contrast vs B/C |
| **3. Mesh Integrity & CAD** | `10.0` | `10.0` | `10.0` | `10.0` | `10.0` | `10.0` | `9/9` wt `.stl` & `.3mf`, `0` degen, `0` voids, `52–53` wt shells |
| **4. P1S Volume & Orientation** | `9.0` | `9.0` | `9.0` | `9.0` | `9.0` | `9.0` | All `<= 200 mm`, `OH45 <= 9.72%`; `-1.0` for `04_neck` `75.4–98.7 mm²` bed |
| **5. Strength, Walls & Overhangs** | `9.5` | `9.5` | `9.0` | `9.5` | `9.5` | `9.5` | Roof `2.15–2.92 mm`, occ `2.42–2.72 mm`; `-0.5` unprinted PLA test (`-0.5` Var C `10.06 mm` sickle margin) |
| **6. Tolerances & Fasteners** | `9.5` | `9.5` | `9.5` | `9.5` | `9.5` | `9.5` | `00_coupon_varABC`, `0.000000 mm` pushrod err; `-0.5` awaiting caliper delta |
| **7. Materials, AMS & Slicing** | `9.5` | `9.5` | `9.5` | `9.5` | `9.5` | `9.5` | `9/9` `.3mf` support-free plates; `-0.5` variant slicer table sync |
| **8. Electronics & Kinematics** | `9.5` | `9.5` | `9.5` | `9.5` | `9.5` | `9.5` | `0.000000 mm³` Walk/Run/Jaw `MG90S`, 17-key telemetry; `-0.5` single-BEC note (`ID-DO-13`) |
| **9. Visuals & Documentation** | `9.0` | `9.0` | `9.0` | `9.0` | `9.0` | `9.0` | High-res 4-panel `preview.png`; `-1.0` missing `print_status` key in `metrics.json` & `INDEX.md` sync |
| **10. Tracking & Test Evidence** | `7.5` | `7.5` | `7.5` | `7.5` | `7.5` | `7.5` | `-2.5` honest `UNTESTED` deduction (no physical P1S print logged yet) |
| **TOTAL (`/100`)** | **`92.5`** | **`93.0`** | **`92.5`** | **`92.5`** | **`93.0`** | **`93.0`** | **ALL 6: `READY_FOR_TEST_PRINT` (`UNTESTED`)** |

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical Bambu Lab P1S print of `00_coupon_varABC.3mf` + `07_*feet_pair.3mf` (verifying real Textured PEI adhesion of the zero-base arched tripod feet without brim/supports and caliper deltas on `MG92B`/`MG90S` pockets), logged in `idea-to-print/07_track/TRACKER.md`.
- **Anything Running Wrong or Out of Sync:** (1) `designs/INDEX.md` and `idea-to-print/07_track/TRACKER.md` only list base `#010`/`#011` `v2.0`, not yet the 6 `SPEC v007` variant products; (2) all 6 variant `metrics.json` files omit an explicit `"print_status": "UNTESTED"` key (unlike `baby_varA/B/C`); (3) `utahraptor_varC` enlarged sickle tip sits at `10.06 mm` (`+0.06 mm` over `10.0 mm`).
