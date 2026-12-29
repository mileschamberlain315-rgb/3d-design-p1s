# DIGEST.md — Studio Calm 1-Page Executive Brief

- **Date:** 2026-12-29 UTC | **Repo:** `mileschamberlain315-rgb/3d-design-p1s` | **Spec:** `v002`
- **Master STL Health:** **34 / 34 `watertight=True`** across `#001`, `#002` (+`v1.2` add-ons), `#003`, `#005`, `#006 v1.1`, `#006 v2.1`, and **`#006 v3.2 Organic`** (`33/34 <= 240 mm`, only `#006 v1.1` rib pack is `243.88 mm` — `v2.1` is `219.28 mm`, `v3.2` max is `184.0 mm`!).
- **Safety Lock:** `.safety.lock` SHA-256 verified (`SAFETY_RULES.md LOCK OK`).

## Full Critic Sweep (6 / 6 Audited — Zero Pending, Zero Prose-Only OpenSCAD Specs!)
| ID | Design | Score | Stage | STL Plates | Key Next Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`006`** | **T-Rex `v3.2` Organic SDF (DX8)** | **`89.0 / 100`** | `04_test_print` | 5 (`v3.2`) + 7 (`v2.1`) + 7 (`v1.1`) | Print `varABC` coupon + test rib (`-0.5 mm` Z-sink) |
| `002` | 1/10 RC Crawler Garage Kit | **`79.0 / 100`** | `04_test_print` | 5 watertight (`v1.2`) | Print `002_garage_coupon_varABC.stl` + shackles/rack |
| `003` | Tech Deck Obstacle Pack | **`77.5 / 100`** | `04_test_print` | 4 watertight | Apply `nimble_acorn_83` lightening cuts in `v1.2` |
| `001` | Spektrum DX8 Stand | **`76.5 / 100`** | `04_test_print` | 3 watertight | Apply `nimble_acorn_83` lightening cuts in `v1.2` |
| `005` | Static Heli Bench Cradle | **`76.0 / 100`** | `04_test_print` | 3 watertight | Verify heli skid tube diameter + coupon |
| `004` | Parametric Sculpted Ring | **`72.5 / 100`** | `02_cad` | `ring_studio/` | Provide target US ring size + sketch |

## Mandatory Post-Loop Report
### 1. What I Need / Wish I Had
- Digital caliper measurements for servos (`DS3218MG`/`MG996R`/`MG90S`), Spektrum DX8 lower grip, and heli skid diameter.
- First physical test-print results/photos of any `varA/B/C` coupon dropped in `reference_inputs/failed_prints/`.
- Stretch cloth sleeve thickness/diameter + target US ring size for `#004`.

### 2. Anything Running Wrong or Out of Sync
- Real Critic catches queued for `v1.2`: **`#001` `stand_body` (`246.5 g` real sliced @ `4w+20%` → `~141 g` w/ U-base/spine cutouts + `3w+8%`)** and **`#003` `kicker`+`manual_box` (`279.0 g` real sliced @ `5w+20%` → `~140–163 g` via slicer `3w+5–8%` gyroid)**.
- `git push` still returns HTTP `403` from this VM's scoped token — all commits wait cleanly on `main`.
- All 6 designs remain honestly tagged **`UNTESTED`** physically until real P1S prints are logged in `TRACKER.md`.
