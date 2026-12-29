# DIGEST.md — Studio Calm 1-Page Executive Brief

- **Date:** 2026-12-29 UTC | **Repo:** `mileschamberlain315-rgb/3d-design-p1s`
- **Hardware:** Bambu Lab P1S (`256³ mm`, stock `0.4 mm` stainless nozzle) · `PLA Orange` · `PLA White` · `White Support PLA` (interface only) · `Spektrum DX8`

## Active Studio Wins
- **Part 1 Plan Ralph (`phase 1 3d design/`):** **`5 / 5 (100%)`** dependency-gated plans verified with `--verify-artifact`.
- **Google Drive Video Tear-Down (`ref_ralph/`):** Inspected both real videos (`@c07arex` walk bob & `@dino_kimchi` animatronic T-Rex head/neck/chest rig) and extracted contact sheets + 80-rule teardown.
- **Hero #006 Animatronic T-Rex (DX8):** Upgraded in Round 2 with **safe `≤230 mm` plate margin** + **hollow sculpted `skull_upper`** + **9 smooth cloth-drape toroidal-oval neck ribs (`R=3.0 mm`)** + **verified DX8 electronics (`Lemon Rx LM0080` / `DS3218MG` / `MG996R` / `MG90S` / `5A UBEC`)**.
- **Interactive Studio Artifacts:** `dashboard/index.html` + `dashboard/trex_viewer.html` + pinned sidebar artifacts (`3d_product_studio_hub.html`, `trex_3d_studio_viewer.html`).

## Mandatory Post-Loop Report
### 1. What I Need / Wish I Had
- **Digital caliper measurements** on your exact servo batch (`DS3218MG`, `MG996R`, `MG90S` ear-hole spacing varies `±0.3 mm` across vendors) and lower rubber grips on your **Spektrum DX8**.
- **Stretch cloth sleeve specs** (fabric type, thickness, unstretched diameter) so rib tension can be tuned.
- **First test-print result & photo** of `outputs/trex_plates/trex_01_coupon_varABC.stl` dropped in `reference_inputs/failed_prints/` or logged in `idea-to-print/07_track/TRACKER.md`.
- **Target US ring size** (e.g., Women's 4 or Men's 11) + sketch if you want to generate your first custom ring via `ring_studio/`.

### 2. Anything Running Wrong or Out of Sync
- **Round 1 caught & fixed:** `trex_02_neck_rib_pack.stl` initially measured `253.88 mm` wide (only `2.12 mm` from P1S edge) — tightened in Round 2 (`≤230 mm` safe margin).
- **Honest print status:** ALL 6 designs are still **`UNTESTED`** physically, so `#006` is honestly capped at **`REVISE / READY_FOR_TEST_PRINT` (`84.0/100`)** — never falsely marked `SHIP`.
- **Next CAD upgrade:** Add sculpted brow/cheek detail pass in Blender/CadQuery if desired for museum-close-up realism on `skull_upper`.
