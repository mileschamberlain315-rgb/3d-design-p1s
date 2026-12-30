# DIGEST.md — Studio Calm 1-Page Executive Brief

- **Date:** 2026-12-30 UTC | **Repo:** `mileschamberlain315-rgb/3d-design-p1s` | **Spec:** `SPEC v004` *(Part 3 living spec; root `SPEC.md` remains `v001` baseline)*
- **Meta-Ralph Governance (`ralph_meta_loop/`):** **`8 / 8` (`100.0%`)** deterministic `meta_critic_audit.py` score — dual `.safety.lock` SHA-256 verified (`a3c9d74f8eeb...`), `0` false `SHIP` claims, `8/8` Critic coverage, `SPEC v004` graduated (`[GATE:INTERNAL_CAVITY_ZERO_OVERLAP]` + `[GATE:DRIVETRAIN_LOAD_PATH]`), and `LEDGER.jsonl` synced (`19/19` rounds, lag `0`).
- **Flagship — Bench-Ready Skeletal T-Rex `v7.2` (`outputs/trex_v7_2_bench_ready/`):** **`15` P1S plates (`757.73 g`, `44.33 h`, `0.0 g` DFM mass drift, `40/40` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 196.07 mm`, `8/15` plates at `100.0%` DFM)**. Adds `Plate 14` outboard `5.0 mm` gearbox cheek plates (`608ZZ` counterbore + `27.0 mm` CD `12T:24T` support + `2× M3` rear standoffs at `X = -71.5 mm`), `neck_pack` flat ventral pads (`273.6 mm²` min bed), `forearms_pair` flush pads (`258.6 mm²` min bed), and standalone build guide [`designs/006_trex_v7_2_complete_build_guide.md`](designs/006_trex_v7_2_complete_build_guide.md). Status: **`BENCH_READY_WITH_STEEL_SHAFTS`** / **`UNTESTED`** *(independent `v7.2` Critic audit queued in `META_BACKLOG.md`)*.
- **Studio Sidecar & Tests (`product_studio/` + `mech_primitives.py`):** Exact `3d_ring_creator` sidecar replica with live 3D physics + DFM engines, real-time 3D Walk Sim (`/static/walk_sim.html` + `/api/trex_pose_stl`), 3D hardware overlay (`DS3218MG`/`MG996R`/`MG90S`/`LiPo`/`UBEC`/`608ZZ`), `0` BLAS warnings, and **`55 / 55` passing pytest suite**.

## Full Critic Sweep (`8 / 8` Designs Audited — All Backed by Real Watertight CAD)

| ID | Design | Critic Score | Stage | STL Plates & Latest Build | Print Status | Key Next Action |
| :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| **`006`** | **Bench-Ready Skeletal T-Rex `v7.2` (DX8)** | **`93.0 / 100`** *(v7.0/v7.1 baseline; v7.2 audit queued)* | `04_test_print` | **15 plates (`v7.2`, `757.73 g`, `15/15` wt, `0 mm³` cutters, `12T:24T` + outboard cheeks, `DUTY=0.65`)** | **`UNTESTED`** | Print `Plate 00` coupon + `Plate 13` gears + `Plate 14` cheeks; run `v7.2` Critic audit |
| **`007`** | **1/10 RC Articulated Engine Hoist (`v1.2`)** | **`88.5 / 100`** | `04_test_print` | **3 watertight (`v1.2`, `122.2 g` hoist / `141.2 g` w/ coupon, `0.0000 mm³` collision)** | **`UNTESTED`** | Print `007_hoist_coupon_varABC.stl` (incl. male plug) |
| **`003`** | **Tech Deck Obstacle Pack (`v1.2`)** | **`83.0 / 100`** | `04_test_print` | **4 watertight (`~223.8 g`, `5w+10%` collector heft)** | **`UNTESTED`** | Print `003_techdeck_coupon_varABC.stl` (`~19.4 g`, bowtie + plug) |
| **`002`** | **1/10 RC Crawler Garage Kit (`v1.3`)** | **`82.5 / 100`** | `04_test_print` | **5 watertight (`v1.3`, `198.93 g` / `183.48 g` kit, `100%` DFM)** | **`UNTESTED`** | Print `002_garage_coupon_varABC.stl` (`~16.1 g`) + shackles/rack |
| **`001`** | **Spektrum DX8 Stand (`v1.3`)** | **`82.0 / 100`** | `04_test_print` | **3 watertight (`1-shell`, `~157.5 g` body+rails, `2.05%` OH)** | **`UNTESTED`** | Print `001_dx8_coupon_varABC.stl` + verify DX8 grip width |
| **`008`** | **1/10 RC Crawler Flex Ramp & Bridge (`v1.0`)** | **`81.5 / 100`** | `04_test_print` | **4 watertight (`v1.0`, `369.7 g` kit / `389.3 g` w/ coupon, `≤180 mm`, `100%` DFM, `0.0000 mm³`)** | **`UNTESTED`** | Print `008_ramp_coupon_varABC.stl` (`~19.7 g`) |
| **`005`** | **Static Heli Bench Cradle** | **`76.0 / 100`** | `04_test_print` | **3 watertight (`~280.9 g`)** | **`UNTESTED`** | Verify heli skid tube Ø + print coupon (`~25.2 g`) |
| **`004`** | **Parametric Sculpted Ring** | **`72.5 / 100`** | `02_cad` | **`ring_studio/` (`manifold3d 4.0` Linux fixed, `~4 g` fit test)** | **`UNTESTED`** | Provide target US ring size + sketch |

## Ralph Loop Health & Queue Status
- **Part 2 Continuous (`ralph_part2_continuous/`):** `23` done, `0` open.
- **Part 3 Self-Improving (`ralph_part3_self_improving/`):** `20` done, `0` open, `19` logged rounds (`SPEC v004` active).
- **Meta-Ralph (`ralph_meta_loop/`):** Round 1 complete (`6/8 → 8/8`, `100.0%`). Remaining `META_BACKLOG.md` items: **(1)** independent Critic audit on `T-Rex v7.2 Bench-Ready`, **(2)** sync `dashboard/index.html` with `#008` + `T-Rex v7.2` + Meta-Ralph `8/8`, **(3)** final live browser QA + `55/55` pytest verification.

## Mandatory Post-Loop Report
### 1. What I Need / Wish I Had (`[NEEDS HUMAN CHECK]`)
- Fill out [`idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md`](idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md): servo batch ear-hole spacing (`DS3218MG`/`MG996R`/`MG90S`), `2S 1500mAh LiPo` dimensions, `Ø8 mm` & `Ø6 mm` steel shaft stock, DX8 lower grip width, heli skid Ø, and `#004` US ring size.
- Print `trex_v7_2_00_coupon_varABC.stl` (`17.26 g`), `trex_v7_2_13_hip_gears.stl` (`13.45 g`), and `trex_v7_2_14_gearbox_cheeks.stl` (`30.56 g`) first, and log caliper deltas / photos in [`idea-to-print/07_track/TRACKER.md`](idea-to-print/07_track/TRACKER.md).

### 2. Anything Running Wrong or Out of Sync
- **Honest `UNTESTED` Cap:** All **`8 / 8` designs** remain physically **`UNTESTED`**; zero designs may enter `SHIP` until real Bambu Lab P1S prints are logged in `TRACKER.md`.
- **Pending `v7.2` Critic Audit & Registry Sync:** `designs/INDEX.md` and `idea-to-print/07_track/TRACKER.md` still reflect the audited `T-Rex v7.1` (`14` plates, `723.24 g`) baseline until the independent Critic audits `v7.2` (`15` plates, `757.73 g`).
- **Legacy `ring_studio/` links:** `ring_studio/rithem_of_my_heart/HEART_ANTHOLOGY.md` retains original upstream macOS links untouched from the clone.
