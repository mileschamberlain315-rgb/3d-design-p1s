# DIGEST.md — Studio Calm 1-Page Executive Brief

- **Date:** 2026-12-30 UTC | **Repo:** `mileschamberlain315-rgb/3d-design-p1s` | **Spec:** `SPEC v004` *(Part 3 living spec; root `SPEC.md` remains `v001` baseline)*
- **Meta-Ralph Governance (`ralph_meta_loop/`):** **`10 / 10` (`100.0%`)** deterministic `meta_critic_audit.py` score — dual `.safety.lock` SHA-256 verified (`a3c9d74f8eeb...`), `0` false `SHIP` claims, `8/8` Critic coverage, `SPEC v004` graduated (`[GATE:INTERNAL_CAVITY_ZERO_OVERLAP]` + `[GATE:DRIVETRAIN_LOAD_PATH]`), `LEDGER.jsonl` synced (`20/20` rounds, lag `0`), and `T-Rex v8.3` 24-frame continuity + `15/15` `.3mf` parity verified ([`trex_v8_3_60min_campaign_synthesis.md`](ralph_meta_loop/reviews/trex_v8_3_60min_campaign_synthesis.md)).
- **Flagship — Walking T-Rex `v8.3` (`Museum Fluid`, `outputs/trex_v8_3_museum_fluid/`):** **`97.0 / 100`** independent Critic score (`15` P1S plates + `15/15` watertight `.3mf` plates with exact STL triangle parity, `742.05 g`, `43.61 h`, `0.0000 g` mass drift, `53/53` watertight shells, `0` voids/floating, all `≤ 198.04 mm`, **`13/15` plates at `100.0%` DFM**, `39/39` raycast-OPEN bores, `0.000000 mm³` collision across 7 phases). Features true `1.13:1.26:0.70` *T. rex* leg proportions, 2-DOF zero-skate ground-lock IK (`-3.0000 mm/f` stance, `20/20` STABLE @ `+6.37 mm` min RC margin, `0` loop-seam pop across 24 frames), upright snout-up skull (`8.19%` OH), `52°` teardrop ribs (`6.71%` OH), `±7.0°` forearm counter-sway, `+7.40°` late-stance toe-off, and `3.20 mm` skull Z-bob. Status: **`BENCH_READY_WITH_STEEL_SHAFTS`** / **`UNTESTED`**.
- **Studio Sidecar & Tests (`product_studio/` + `mech_primitives.py`):** Exact `3d_ring_creator` sidecar replica with live 3D physics + DFM engines, seamless `24-FPS` 3D Walk Sim (`/static/walk_sim.html` + `/api/trex_pose_stl`), 3D hardware overlay (`DS3218MG`/`MG996R`/`MG90S`/`LiPo`/`UBEC`/`608ZZ`), `0` BLAS warnings, and **`55 / 55` passing pytest suite**.

## Full Critic Sweep (`8 / 8` Designs Audited — All Backed by Real Watertight CAD)

| ID | Design | Critic Score | Stage | STL Plates & Latest Build | Print Status | Key Next Action |
| :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| **`006`** | **Walking T-Rex `v8.3` (`Museum Fluid`, DX8)** | **`97.0 / 100`** *(v8.3 audited)* | `04_test_print` | **15 plates + 15 `.3mf` (`v8.3`, `742.05 g`, `13/15` @ `100%` DFM, `39/39` OPEN, 2-DOF zero-skate, `DUTY=0.65`)** | **`UNTESTED`** | Print `4.0 h` starter pack (`00` coupon, `08` legs, `09` linkages, `13` gears) & log in `TRACKER.md` |
| **`007`** | **1/10 RC Articulated Engine Hoist (`v1.2`)** | **`88.5 / 100`** | `04_test_print` | **3 watertight (`v1.2`, `122.2 g` hoist / `141.2 g` w/ coupon, `0.0000 mm³` collision)** | **`UNTESTED`** | Print `007_hoist_coupon_varABC.stl` (incl. male plug) |
| **`003`** | **Tech Deck Obstacle Pack (`v1.2`)** | **`83.0 / 100`** | `04_test_print` | **4 watertight (`~223.8 g`, `5w+10%` collector heft)** | **`UNTESTED`** | Print `003_techdeck_coupon_varABC.stl` (`~19.4 g`, bowtie + plug) |
| **`002`** | **1/10 RC Crawler Garage Kit (`v1.3`)** | **`82.5 / 100`** | `04_test_print` | **5 watertight (`v1.3`, `198.93 g` / `183.48 g` kit, `100%` DFM)** | **`UNTESTED`** | Print `002_garage_coupon_varABC.stl` (`~16.1 g`) + shackles/rack |
| **`001`** | **Spektrum DX8 Stand (`v1.3`)** | **`82.0 / 100`** | `04_test_print` | **3 watertight (`1-shell`, `~157.5 g` body+rails, `2.05%` OH)** | **`UNTESTED`** | Print `001_dx8_coupon_varABC.stl` + verify DX8 grip width |
| **`008`** | **1/10 RC Crawler Flex Ramp & Bridge (`v1.0`)** | **`81.5 / 100`** | `04_test_print` | **4 watertight (`v1.0`, `369.7 g` kit / `389.3 g` w/ coupon, `≤180 mm`, `100%` DFM, `0.0000 mm³`)** | **`UNTESTED`** | Print `008_ramp_coupon_varABC.stl` (`~19.7 g`) |
| **`005`** | **Static Heli Bench Cradle** | **`76.0 / 100`** | `04_test_print` | **3 watertight (`~280.9 g`)** | **`UNTESTED`** | Verify heli skid tube Ø + print coupon (`~25.2 g`) |
| **`004`** | **Parametric Sculpted Ring** | **`72.5 / 100`** | `02_cad` | **`ring_studio/` (`manifold3d 4.0` Linux fixed, `~4 g` fit test)** | **`UNTESTED`** | Provide target US ring size + sketch |

## Ralph Loop Health & Queue Status
- **Part 2 Continuous (`ralph_part2_continuous/`):** `23` done, `0` open.
- **Part 3 Self-Improving (`ralph_part3_self_improving/`):** `20` done, `0` open, `20` logged rounds (`SPEC v004` active).
- **Meta-Ralph (`ralph_meta_loop/`):** Wave 8 complete (**`10/10`, `100.0%`**); 60-minute `v8.0 → v8.3` campaign (`93.5 → 97.0/100`), 24-frame loop-seam continuity audit (`21/21` pop-free), and `15/15` `.3mf` parity verified.

## Mandatory Post-Loop Report
### 1. What I Need / Wish I Had (`[NEEDS HUMAN CHECK]`)
- Fill out [`idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md`](idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md): servo batch ear-hole spacing (`DS3218MG`/`MG996R`/`MG90S`), `2S 1500mAh LiPo` dimensions, `Ø8 mm` & `Ø6 mm` steel shaft stock, DX8 lower grip width, heli skid Ø, and `#004` US ring size.
- Print the `4.0 h` `v8.3` starter bench pack (`trex_v8_3_00_coupon_varABC.3mf`, `08_tibia_metatarsus_pair.3mf`, `09_c07arex_linkages_plate.3mf`, `13_hip_gears.3mf`) first, and log caliper deltas / photos in [`idea-to-print/07_track/TRACKER.md`](idea-to-print/07_track/TRACKER.md).

### 2. Anything Running Wrong or Out of Sync
- **Honest `UNTESTED` Cap:** All **`8 / 8` designs** remain physically **`UNTESTED`**; zero designs may enter `SHIP` until real Bambu Lab P1S prints are logged in `TRACKER.md`.
- **Legacy `ring_studio/` links:** `ring_studio/rithem_of_my_heart/HEART_ANTHOLOGY.md` retains original upstream macOS links untouched from the clone.
