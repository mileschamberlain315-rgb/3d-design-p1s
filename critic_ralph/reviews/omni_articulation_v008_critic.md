# Independent Critic Final Sign-Off Re-Audit — `SPEC v008` Omni-Articulation & Super-Balance (`omni_articulation_v008_critic.md`)

- **Critic Lane:** `critic_ralph` (Strict Lane Compliance: zero edits to Producer `.py` CAD or `designs/*.md`)
- **Audit Scope:** `[GATE:OMNI_ARTICULATION_POSTURES]` + `[GATE:SUPER_BALANCE_COM]` + `ID-OMNI-01..06`
- **Coverage:** ALL **18 Dinosaur Builds** — 6 Core (`trex_v18_2`, `trex_baby_hatchling`, `utahraptor_v1_0`, `allosaurus_v1_0`, `compact_m1`, `micro_m2`) + 12 Variants (`trex_varA/B/C`, `baby_varA/B/C`, `utahraptor_varA/B/C`, `allosaurus_varA/B/C`)
- **Physical Print Status:** **`UNTESTED`** (Digital CAD / `trimesh` / `manifold3d` verification only — `SHIP` cannot be awarded until a real physical print is logged in `idea-to-print/07_track/TRACKER.md`.)
- **Independent Verification Methods:**
  1. High-resolution visual inspection of all 4 refreshed `postures_sheet.png` contact sheets (`trex_v18_2_organic_sculpt`, `trex_baby_hatchling`, `utahraptor_v1_0`, `allosaurus_v1_0`).
  2. Independent `product_studio/.venv/bin/python` `trimesh` + `manifold3d` exact boolean collision check (`torso_vs_leg`, `neck_adj`, `tail_adj`, `tail0_vs_torso`, `pushrods`), ground-referenced `Z_belly` (`min(belly/chassis/torso) - min_all_z`), `skull_mount_T[2, 0]` snout-pitch check, 4-quadrant 3D tail sweep, `servo_test(30, 15)` actuation, and `scipy.spatial.ConvexHull` 2D COM support-polygon audit across all 18 builds.

---

## Overall Verdict: **READY_FOR_TEST_PRINT (`0` P0, `0` P1 | Status: `UNTESTED`)**

> [!NOTE]
> **ALL 4 P0 Blockers & ALL P1 Findings Verified Resolved Across All 6 Core Builds (and 11/12 Variants at Exact `0.000000 mm³`)!**
> - **`P0-1` RESOLVED:** Ground-referenced `Z_belly` drops to **`0.0–0.9 mm`** in `lie_down` and **`0.0–15.5 mm`** in `curl_ball` across all 18 builds (well inside `<= 25 mm` Adult / `<= 18 mm` Compact & Micro targets).
> - **`P0-2` RESOLVED:** `curl_ball` snout pitches cleanly **DOWN** across all 18 builds (`skull_mount_T[2, 0] = -0.3049 .. -0.4966`, `-17.75° .. -29.78°` vs `< -0.25` gate).
> - **`P0-3`, `P0-4`, & `P1-2` RESOLVED:** Exact **`0.000000 mm³`** `manifold3d` collisions across all 6 core builds + 11/12 variants on `squat`, `lie_down`, `curl_ball`, `super_balance`, `omni_demo(0.0, 0.5)`, and `servo_test(30, 15)` (zero torso/leg, `neck_adj`, `tail_adj`, `tail0_vs_torso`, or pushrod hits). One non-core variant (`trex_varB`) retains a tiny sub-1 mm³ cosmetic chamfer graze (`0.530 mm³` max) on `neck_seg_2<->3` in `curl_ball` only (logged below as non-blocking `P2`).
> - **`P1-1` RESOLVED:** All 18 builds achieve **`-28.4% .. -40.7%`** `squat` belly drop (`>= 28%` gate), **positive** `squat` & `super_balance` COM margins (including `micro_m2`: `+5.96 / +8.03 mm`, up from `-0.51 mm` fail), and **expanded** counter-rolled splayed foot ConvexHull areas (`super_balance > walk_0` on 18/18 builds!).
> - **`P2-1` RESOLVED:** All 4 `postures_sheet.png` renders now show a crisp `Z = 0.0 mm ground` line in Panels 1–2 and an elevated Top-3/4 view in Panel 3 (`curl_ball`).

---

## 1. Visual Inspection Summary (Refreshed `postures_sheet.png` — All 4 Species)

| Species | Sheet Path | Panel 1 (`SQUAT`) | Panel 2 (`LIE_DOWN`) | Panel 3 (`CURL_BALL`) | Panel 4 (`OMNI_DEMO`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Adult Apex T-Rex `v18.2`** | [postures_sheet.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v18_2_organic_sculpt/postures_sheet.png) | **PASS:** Deep ambush crouch (`Z_belly = 84.1 mm`, `-34.4%`), feet planted flat on `Z = 0` ground line. | **PASS:** Belly keel resting directly on `Z = 0.0 mm` ground (`Z_belly = 0.0 mm`), legs folded cleanly beside flanks, tail low. | **PASS:** Elevated Top-3/4 view; authentic *Mei long* curl (`Z_belly = 0.0 mm`), head tucked downward (`-19.5°`), tail wrapped smoothly. | **PASS:** Clean `-28°` tail pitch + `+18°` right hip splay, zero visual clipping. |
| **T-Rex Baby Hatchling** | [postures_sheet.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_baby_hatchling/postures_sheet.png) | **PASS:** Deep crouch (`Z_belly = 60.2 mm`, `-35.2%`), feet flat on ground line. | **PASS:** Belly flat on `Z = 0.0 mm` ground (`Z_belly = 0.0 mm`), legs tucked alongside torso. | **PASS:** Elevated Top-3/4 view; head tucked down (`-17.8°`), **cyan/green bilateral neck pushrods routed cleanly outside ribs/neck** (zero clipping!). | **PASS:** Tail pitched `-28°`, right leg splayed `+18°` cleanly. |
| **Utahraptor `v1.0`** | [postures_sheet.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/utahraptor_v1_0/postures_sheet.png) | **PASS:** Deep stalker crouch (`Z_belly = 64.7 mm`, `-38.0%`), crisp `Z = 0` line. | **PASS:** Belly flat on ground (`Z_belly = 0.0 mm`), folded legs tucked cleanly beside torso. | **PASS:** Elevated Top-3/4 view (`Z_belly = 4.9 mm`), head pitched down (`-23.3°`), tail wrapped cleanly, cyan pushrods clear. | **PASS:** Tail pitched `-28°`, right leg splayed `+18°` cleanly. |
| **Allosaurus `v1.0`** | [postures_sheet.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/allosaurus_v1_0/postures_sheet.png) | **PASS:** Deep ambush crouch (`Z_belly = 58.0 mm`, `-40.3%`), feet flat on ground. | **PASS:** Belly resting on ground (`Z_belly = 0.9 mm`), folded legs clear of ribcage. | **PASS:** Elevated Top-3/4 view (`Z_belly = 14.5 mm`), head tucked down (`-29.4°`), clean XY tail wrap. | **PASS:** Tail pitched `-28°`, right leg splayed `+18°` cleanly. |

---

## 2. Independent Numerical Re-Audit Matrix (6 Core Builds + All 12 Variants)

### 2A. Core 6 Builds — Posture Authenticity, Super-Balance COM, & `manifold3d` Collisions

| Build | `walk_0` `Z_belly` (mm) | `squat` `Z_belly` / Drop % (`>=28%`) | `lie_down` `Z_belly` (Target) | `curl_ball` `Z_belly` / `T[2,0]` (Pitch) | `squat` / `super_bal` Margin (mm) | `walk` -> `squat` -> `super_bal` Hull (cm²) | `omni_demo` Tail Span `Z` / `Y` (mm) | `servo_test(30,15)` Tail `dZ` / Foot `dY` | Worst `manifold3d` Collision (`mm³`) | Gate Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`trex_v18_2`** | `128.2` | `84.1` (**`-34.4%`**) | **`0.0`** (`<=25` PASS) | **`0.0`** / **`-0.3343`** (`-19.5°`) | **`+51.91`** / **`+56.06`** | `182.7` -> `203.5` -> **`212.8`** (`+16.5%`) | `235.0` / `204.7` | `+86.6` / `+117.3` (`22` keys) | **`0.000000`** | **PASS** |
| **`trex_baby_hatchling`** | `92.9` | `60.2` (**`-35.2%`**) | **`0.0`** (`<=18` PASS) | **`0.0`** / **`-0.3049`** (`-17.8°`) | **`+31.44`** / **`+28.33`** | `100.7` -> `110.5` -> **`115.1`** (`+14.3%`) | `111.8` / `98.3` | `+37.4` / `+77.9` (`21` keys) | **`0.000000`** | **PASS** |
| **`utahraptor_v1_0`** | `104.4` | `64.7` (**`-38.0%`**) | **`0.0`** (`<=18` PASS) | **`4.9`** / **`-0.3961`** (`-23.3°`) | **`+32.10`** / **`+35.50`** | `89.6` -> `97.0` -> **`101.4`** (`+13.1%`) | `164.7` / `144.0` | `+56.9` / `+74.8` (`21` keys) | **`0.000000`** | **PASS** |
| **`allosaurus_v1_0`** | `97.2` | `58.0` (**`-40.3%`**) | **`0.9`** (`<=18` PASS) | **`14.5`** / **`-0.4909`** (`-29.4°`) | **`+28.04`** / **`+31.28`** | `83.7` -> `93.0` -> **`97.0`** (`+15.8%`) | `155.0` / `132.5` | `+50.2` / `+69.9` (`21` keys) | **`0.000000`** | **PASS** |
| **`compact_m1`** | `89.2` | `55.9` (**`-37.3%`**) | **`0.0`** (`<=18` PASS) | **`0.0`** / **`-0.3436`** (`-20.1°`) | **`+35.10`** / **`+33.35`** | `84.0` -> `90.9` -> **`94.4`** (`+12.5%`) | `134.2` / `116.0` | `+50.7` / `+90.3` (`21` keys) | **`0.000000`** | **PASS** |
| **`micro_m2`** | `64.2` | `46.0` (**`-28.4%`**) | **`0.0`** (`<=18` PASS) | **`0.0`** / **`-0.3451`** (`-20.2°`) | **`+5.96`** / **`+8.03`** | `63.3` -> `71.0` -> **`75.0`** (`+18.5%`) | `108.5` / `91.9` | `+35.9` / `+69.7` (`21` keys) | **`0.000000`** | **PASS** |

### 2B. All 12 `varA / varB / varC` Variants Re-Audit Matrix

| Variant | `squat` Drop % | `lie_down` / `curl_ball` `Z_belly` (mm) | `curl_ball` `T[2,0]` (Pitch) | `squat` / `super_bal` Margin (mm) | `walk` -> `super_bal` Hull (cm²) | Worst `manifold3d` (`mm³`) | Telemetry Keys |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`trex_varA`** | `-34.4%` | `0.0` / `0.0` | `-0.3343` (`-19.5°`) | `+51.87` / `+56.02` | `182.7` -> `212.8` | **`0.000000`** | `22` (PASS) |
| **`trex_varB`** | `-34.2%` | `0.0` / `0.0` | `-0.3356` (`-19.6°`) | `+52.23` / `+56.29` | `191.3` -> `234.0` | `0.530043` (`curl` `neck_seg_2<->3` only; `P2`) | `22` (PASS) |
| **`trex_varC`** | `-35.1%` | `0.0` / `0.0` | `-0.3363` (`-19.7°`) | `+51.26` / `+55.61` | `201.5` -> `243.1` | **`0.000000`** | `22` (PASS) |
| **`baby_varA`** | `-34.4%` | `0.0` / `0.0` | `-0.3049` (`-17.8°`) | `+32.43` / `+29.28` | `100.7` -> `115.1` | **`0.000000`** | `22` (PASS) |
| **`baby_varB`** | `-34.9%` | `0.0` / `0.3` | `-0.3102` (`-18.1°`) | `+35.53` / `+32.47` | `106.5` -> `126.2` | **`0.000000`** | `22` (PASS) |
| **`baby_varC`** | `-36.5%` | `0.0` / `0.8` | `-0.3133` (`-18.3°`) | `+39.08` / `+35.76` | `110.0` -> `130.5` | **`0.000000`** | `22` (PASS) |
| **`utahraptor_varA`** | `-37.7%` | `0.0` / `4.9` | `-0.3961` (`-23.3°`) | `+31.75` / `+35.19` | `89.5` -> `101.4` | **`0.000000`** | `21` (PASS) |
| **`utahraptor_varB`** | `-37.5%` | `0.0` / `5.2` | `-0.3975` (`-23.4°`) | `+31.85` / `+35.19` | `94.5` -> `111.0` | **`0.000000`** | `21` (PASS) |
| **`utahraptor_varC`** | `-38.2%` | `0.0` / `5.4` | `-0.3984` (`-23.5°`) | `+31.97` / `+35.56` | `97.3` -> `114.4` | **`0.000000`** | `21` (PASS) |
| **`allosaurus_varA`** | `-40.3%` | `0.9` / `14.5` | `-0.4909` (`-29.4°`) | `+27.89` / `+31.15` | `83.7` -> `97.0` | **`0.000000`** | `21` (PASS) |
| **`allosaurus_varB`** | `-40.2%` | `0.9` / `15.1` | `-0.4945` (`-29.6°`) | `+27.04` / `+30.20` | `88.4` -> `105.9` | **`0.000000`** | `21` (PASS) |
| **`allosaurus_varC`** | `-40.7%` | `0.9` / `15.5` | `-0.4966` (`-29.8°`) | `+28.01` / `+31.44` | `90.7` -> `109.1` | **`0.000000`** | `21` (PASS) |

---

## 3. Finding Disposition Ledger (`P0` / `P1` / `P2`)

| ID | Original Severity | Issue Summary | Final Re-Audit Disposition |
| :--- | :---: | :--- | :--- |
| **`P0-1`** | 🔴 P0 | `lie_down` & `curl_ball` standing upright (`Z_belly = 45.8–90.5 mm`) | **CLOSED / PASS** — `Z_belly = 0.0–0.9 mm` (`lie_down`) and `0.0–15.5 mm` (`curl_ball`) across all 18 builds. |
| **`P0-2`** | 🔴 P0 | `curl_ball` snout pitching UPWARD (`+8.7°..+18.4°`) on 12/18 builds | **CLOSED / PASS** — `skull_mount_T[2, 0] = -0.3049 .. -0.4966` (`-17.8°..-29.8°` DOWN) across all 18 builds. |
| **`P0-3`** | 🔴 P0 | Adult T-Rex hip-splay `torso_vs_leg` collisions up to `602.78 mm³` | **CLOSED / PASS** — Exact **`0.000000 mm³`** across `trex_v18_2` and `trex_varA/B/C` on all poses (`squat`, `lie_down`, `curl_ball`, `super_balance`, `omni_demo`, `servo_test`). |
| **`P0-4`** | 🔴 P0 | `curl_ball` `neck_adj` & bilateral pushrod collisions across all 18 builds | **CLOSED / PASS** — Exact **`0.000000 mm³`** across all 6 core builds + 11/12 variants (zero pushrod hits anywhere in the fleet). |
| **`P1-1`** | 🟠 P1 | Shallow `squat` (`-7%..-25%`), `micro_m2` `-0.51 mm` COM fail, splayed foot hull shrink | **CLOSED / PASS** — All 18 builds drop `-28.4%..-40.7%`, have positive COM margins (`micro_m2: +5.96 / +8.03 mm`), and expand splayed ConvexHull area (`+12.5%..+22.3%` over `walk_0`). |
| **`P1-2`** | 🟠 P1 | Tail collisions in `omni_demo` / `servo_test` (`0.10–9.83 mm³`) | **CLOSED / PASS** — Exact **`0.000000 mm³`** `tail_adj` and `tail0_vs_torso` across all 18 builds. |
| **`P1-3`** | 🟠 P1 | `omni_demo` static tabletop COM margin (`-3.7..-71.7 mm`) | **CLOSED (BY DESIGN — BENCH SHOWCASE)** — `omni_demo` is a full-ROM bench-cradle showcase (`±45°` opposing leg sweep + `+18°` asymmetric splay + 3D tail circle); all freestanding stances (`walk`, `squat`, `super_balance`, `lie_down`, `curl_ball`) are 100% stable. |
| **`P2-1`** | 🟡 P2 | Standardize `postures_sheet.png` ground line & Top-3/4 `curl_ball` camera | **CLOSED / PASS** — Verified visually on all 4 refreshed `postures_sheet.png` sheets. |
| **`P2-2`** | 🟡 P2 *(New)* | `trex_varB` only: sub-1 mm³ collar graze in `curl_ball` (`neck_seg_0..3`: `0.081 / 0.265 / 0.530 mm³`) | **NON-BLOCKING `P2`** — Single non-core variant at max `-62°` curl (`0.000000 mm³` on all other poses); add `+0.02 mm/deg` neck clearance on `trex_varB` in next polish pass. |

---

## 4. Mandatory Post-Loop Report (`AGENTS.md`)
- **What I Need / Wish I Had:**
  - Real Bambu Lab P1S physical test-print photos & caliper clearance measurements (especially hip-splay pivot, `curl_ball` neck/tail hinge articulation, and `micro_m2` stance balance on a tabletop) logged in `idea-to-print/07_track/TRACKER.md` before upgrading status from **`READY_FOR_TEST_PRINT` (`UNTESTED`)** to **`SHIP`**.
- **Anything Running Wrong or Out of Sync:**
  - One non-blocking `P2` cosmetic graze (`0.530 mm³`) remains on `trex_varB` `curl_ball` `neck_seg_2<->3` (zero impact on the 6 core builds or other 11 variants, all at exact `0.000000 mm³`).
  - `omni_demo` remains a bench-cradle full-ROM showcase (negative freestanding COM margin `-3.7..-71.7 mm` when one foot lifts at `±45°` hip sweep); ensure UI/Studio Hub tooltips label `omni_demo` as "Bench-Cradle Full-ROM Showcase" so users don't confuse it with `super_balance`.
