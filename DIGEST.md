# DIGEST.md — Studio Calm 1-Page Executive Brief

- **Date:** 2026-12-29 UTC | **Repo:** `mileschamberlain315-rgb/3d-design-p1s` | **Spec:** `v002`
- **Master STL Health:** **49 / 49 active printable STLs `watertight=True`** across `#001 v1.3`, `#002 v1.2`, `#003 v1.2`, `#005`, `#006 v1.1/v2.1/v3.2/v4.3`, and **`#007 RC Engine Hoist`** (`48/49 <= 240 mm`, only legacy `#006 v1.1` rib pack is `243.88 mm`).
- **Safety Lock:** Dual `.safety.lock` SHA-256 verified (`SAFETY_RULES.md LOCK OK`, `0` stolen STLs, `0` false `SHIP` claims).
- **Studio Sidecar & Mechanical CAD (`product_studio/` + `mech_primitives.py`):** Deployed exact `3d_ring_creator` sidecar replica in `product_studio/` with live 3D physics + DFM engines (`9/9` pytest pass), synced hardware-mass coordinate frames, and added the 6-part P1S FDM mechanical primitives library (`worker_ralph/cad/mech_primitives.py`). Real 3D physics caught an inverted hip-roll sign & `54°` phase lag on `#006`, leading directly to **`v4.3`'s `20/20` stable bipedal walking gait** (`min +4.32 mm`, `max +36.15 mm` / `+13.6°` at `phase=0.15`).
- **Ring Studio (`ring_studio/`):** Fixed P0 Linux `manifold3d 4.0.0` `circular_segments→quality` crash (US 4 & US 11 build unmodified) AND added live editable `trex_walking_mech` CAD mode.

## Full Critic Sweep (7 / 7 Audited — Every Design Backed by Real Watertight CAD!)
| ID | Design | Score | Stage | STL Plates | Key Next Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`006`** | **Walking T-Rex Mech `v4.3` (DX8)** | **`92.5 / 100`** | `04_test_print` | **12 (`v4.3` `20/20` gait, `~608.9 g`, `12/12` DFM)** | Print `trex_v4_00_coupon_varABC.stl` (`~10.4 g`) + measure servos |
| **`007`** | **1/10 RC Articulated Engine Hoist (`v1.1`)** | **`88.5 / 100`** | `04_test_print` | **3 watertight (`<=195 mm`, 4 casters)** | Print `007_hoist_coupon_varABC.stl` (`~18.7 g`, incl. male plug!) |
| `003` | Tech Deck Obstacle Pack (`v1.2`) | **`83.0 / 100`** | `04_test_print` | **4 watertight** | Print `003_techdeck_coupon_varABC.stl` (`~19.4 g`, bowtie + plug) |
| `002` | 1/10 RC Crawler Garage Kit (`v1.2`) | **`82.5 / 100`** | `04_test_print` | **5 watertight** | Print `002_garage_coupon_varABC.stl` (`~16.1 g`) + shackles/rack |
| `001` | Spektrum DX8 Stand (`v1.3`) | **`82.0 / 100`** | `04_test_print` | **3 watertight (`1-shell`)** | Print `001_dx8_coupon_varABC.stl` + `accent_rails` + verify DX8 grip |
| `005` | Static Heli Bench Cradle | **`76.0 / 100`** | `04_test_print` | 3 watertight | Verify heli skid tube Ø + coupon (`~25.2 g`) |
| `004` | Parametric Sculpted Ring | **`72.5 / 100`** | `02_cad` | `ring_studio/` | Provide target US ring size + sketch |

## Mandatory Post-Loop Report
### 1. What I Need / Wish I Had (`[NEEDS HUMAN CHECK]`)
- Fill out [`idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md`](idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md): servo batch ear-hole spacing (`DS3218MG`/`MG996R`/`MG90S`), `2S LiPo` pack size, DX8 lower grip width, heli skid Ø, cloth sleeve GSM/Ø, and `#004` US ring size.
- Print any `varA/B/C` coupon (~10–25 g each) and drop test/fail photos in `reference_inputs/failed_prints/`.

### 2. Anything Running Wrong or Out of Sync
- `git push` still returns HTTP `403` from this VM's scoped token — all commits are staged cleanly on local `main` ready to push from your local authenticated shell.
- All 7 designs remain honestly tagged **`UNTESTED`** physically until real Bambu Lab P1S prints are logged in `TRACKER.md`.
- Legacy `ring_studio/rithem_of_my_heart/HEART_ANTHOLOGY.md` still carries upstream macOS links untouched from the original clone.
