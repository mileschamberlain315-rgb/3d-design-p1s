# DIGEST.md — Studio Calm 1-Page Executive Brief

- **Date:** 2026-12-29 UTC | **Repo:** `mileschamberlain315-rgb/3d-design-p1s` | **Spec:** `SPEC v003` *(Part 3 living spec; root `SPEC.md` remains `v001` baseline)*
- **Master STL Health:** **49 / 49 active printable STLs `watertight=True`** across `#001 v1.3`, `#002 v1.2`, `#003 v1.2`, `#005`, `#006 v1.1/v2.1/v3.2/v4.3`, and **`#007 v1.1` RC Engine Hoist** (`48/49 <= 240 mm`, only legacy `#006 v1.1` rib pack is `243.88 mm`).
- **Safety Lock:** Dual `.safety.lock` SHA-256 verified (`SAFETY_RULES.md LOCK OK`, `0` stolen STLs, `0` false `SHIP` claims, all `7/7` designs honestly `UNTESTED`).
- **Studio Sidecar & Tests (`product_studio/` + `mech_primitives.py`):** Exact `3d_ring_creator` 1:1 sidecar replica deployed in `product_studio/` with portable launcher, plugin package (`antigravity-plugin-product-studio`), `product_cli.py`, 1-click installers (`6/6` SidecarManager handshake), live 3D physics + DFM engines, and **`40/40` passing pytest suite** (`15` physics/DFM/mech + `25` FastAPI fuzz). Reference frames **`IMG_5560–5563`** (plus `IMG_4325.jpeg`, `hoist_007_v1_1_render.png`, `trex_v4_render.png`) are included in `product_studio/uploads/`.
- **SPEC v003 Gates:** Graduated `[GATE:PHYSICS_STABILITY]`, `[GATE:COLLISION_FREE_PIP]`, and `[GATE:SIDECAR_LIVE_QA]` in `ralph_part3_self_improving/SPEC.md` while preserving all 5 `[LOCKED]` safety rules.
- **Ring Studio (`ring_studio/`):** Fixed P0 Linux `manifold3d 4.0.0` `circular_segments→quality` crash (US 4 & US 11 build unmodified) AND added live editable `trex_walking_mech` CAD mode.

## Full Critic Sweep (7 / 7 Audited — Every Design Backed by Real Watertight CAD!)
| ID | Design | Score | Stage | STL Plates | Print Status | Key Next Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`006`** | **Walking T-Rex Mech `v4.3` (DX8)** | **`92.5 / 100`** | `04_test_print` | **12 (`v4.3` `20/20` stable gait: `+4.32..+36.15 mm`, `~608.9 g`, `12/12` `SPEC v003` DFM)** | **`UNTESTED`** | Print `trex_v4_00_coupon_varABC.stl` (`~10.4 g`) + measure servos |
| **`007`** | **1/10 RC Articulated Engine Hoist (`v1.1`)** | **`88.5 / 100`** | `04_test_print` | **3 watertight (`122.3 g` hoist / `141.3 g` w/ coupon, `<=195 mm`, 4 swivel casters; `v1.2` joint clearance fix in progress)** | **`UNTESTED`** | Finish `v1.2` clearance fix; print `007_hoist_coupon_varABC.stl` |
| `003` | Tech Deck Obstacle Pack (`v1.2`) | **`83.0 / 100`** | `04_test_print` | **4 watertight (`~223.8 g`)** | **`UNTESTED`** | Print `003_techdeck_coupon_varABC.stl` (`~19.4 g`, bowtie + plug) |
| `002` | 1/10 RC Crawler Garage Kit (`v1.2`) | **`82.5 / 100`** | `04_test_print` | **5 watertight (`~168.0 g`)** | **`UNTESTED`** | Print `002_garage_coupon_varABC.stl` (`~16.1 g`) + shackles/rack |
| `001` | Spektrum DX8 Stand (`v1.3`) | **`82.0 / 100`** | `04_test_print` | **3 watertight (`1-shell`, `~157.5 g` body+rails)** | **`UNTESTED`** | Print `001_dx8_coupon_varABC.stl` + `accent_rails` + verify DX8 grip |
| `005` | Static Heli Bench Cradle | **`76.0 / 100`** | `04_test_print` | 3 watertight (`~280.9 g`) | **`UNTESTED`** | Verify heli skid tube Ø + coupon (`~25.2 g`) |
| `004` | Parametric Sculpted Ring | **`72.5 / 100`** | `02_cad` | `ring_studio/` (`~4 g` fit test) | **`UNTESTED`** | Provide target US ring size + sketch |

## Part 2 Continuous Ralph Status & Hygiene
- **Queue Cleanup:** Closed 2 superseded backlog items via `continuous_ralph.py close-item` (`mech_primitives_library` & `trex_v421_closed_chain_sim`).
- **Remaining Open Backlog (`4` items):** `trex_torque_margin`, `design_008_crawler_ramp_bridge`, `makerworld_listing_kit`, `ring_studio_stl_hygiene`.
- **Doc Sync Completed:** `designs/007_rc_scale_engine_hoist.md` (`v1.0 → v1.1`, noting `v1.2` in progress), `designs/INDEX.md` (`9/9 → 40/40` pytest suite), `idea-to-print/07_track/TRACKER.md` (`#006` `SPEC v003`, `#007` `122.3 g` / `141.3 g` w/ coupon).

## Mandatory Post-Loop Report
### 1. What I Need / Wish I Had (`[NEEDS HUMAN CHECK]`)
- Fill out [`idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md`](idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md): servo batch ear-hole spacing (`DS3218MG`/`MG996R`/`MG90S`), `2S LiPo` pack size, DX8 lower grip width, heli skid Ø, cloth sleeve GSM/Ø, and `#004` US ring size.
- Print any `varA/B/C` coupon (~10–25 g each) and drop test/fail photos in `reference_inputs/failed_prints/`.

### 2. Anything Running Wrong or Out of Sync
- **`git push` HTTP `403`:** VM's scoped GitHub token cannot push; all commits are staged cleanly on local `main` ready to push from an authenticated shell.
- **Honest `UNTESTED` cap:** All `7/7` designs remain physically **`UNTESTED`** until real Bambu Lab P1S prints are logged in `TRACKER.md`.
- **`#007 v1.2` in progress:** 4 assembly joint overlaps logged in `v1.1` are actively being resolved by the Ralph worker.
- **Legacy `ring_studio/` links:** `ring_studio/rithem_of_my_heart/HEART_ANTHOLOGY.md` still carries upstream macOS links untouched from the original clone.
