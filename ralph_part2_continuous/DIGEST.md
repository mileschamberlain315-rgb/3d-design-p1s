# Executive Digest: 3D P1S Studio Continuous Ralph

*Updated: 2026-12-29 UTC · Owner: Miles · Printer: Bambu Lab P1S (`256×256×256 mm`, `0.4 mm` stainless nozzle, PLA Orange / White / Support PLA interface)*

---

## 1. Active Designs & Scores

- **Fleet Mesh Health:** **`32 / 32 watertight=True`** · **`31 / 32 ≤ 240 mm`** safe P1S bed margin *(only legacy `#006 v1.1` rib pack is `243.88 mm`; `v2.1` is `219.28 mm`, `v3.2` max is `184.0 mm`)* · **6 / 6 audited** by `critic_ralph`.

| ID | Design | Score | Stage | STLs | Status |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`006`** | **T-Rex `v3.2` Organic SDF (Spektrum DX8)** | **`89.0 / 100`** | `04_test_print` | `5` (`v3.2`) + `7` (`v2.1`) + `7` (`v1.1`) | `REVISE` · `UNTESTED` `[NEEDS HUMAN CHECK]` |
| `002` | 1/10 RC Crawler Garage Kit | `79.0 / 100` | `04_test_print` | `3` watertight | `REVISE` · `UNTESTED` `[NEEDS HUMAN CHECK]` |
| `003` | Tech Deck Obstacle Pack | `77.5 / 100` | `04_test_print` | `4` watertight | `REVISE` · `UNTESTED` `[NEEDS HUMAN CHECK]` |
| `001` | Spektrum DX8 Transmitter Stand | `76.5 / 100` | `04_test_print` | `3` watertight | `REVISE` · `UNTESTED` `[NEEDS HUMAN CHECK]` |
| `005` | Static Heli Bench Cradle | `76.0 / 100` | `04_test_print` | `3` watertight | `REVISE` · `UNTESTED` `[NEEDS HUMAN CHECK]` |
| `004` | Parametric Sculpted Ring | `72.5 / 100` | `02_cad` | `ring_studio/` | `REVISE` · `UNTESTED` `[NEEDS HUMAN CHECK]` |

---

## 2. Latest T-Rex (`#006 v3.2`) Engineering Status

- **Anatomy & Silhouette:** Temporal skull width jumped `49.7% →` **`62.4%`** (`87.7 / 140.5 mm`, inside `TR-01` SUE target); inward "clapping" forearms, forward-angled orbital rims, and nozzle-safe D-premax + maxillary/dentary teeth.
- **Cloth-Safe Neck Ribs:** **`8` cloth-safe ribs** with **`8.05 mm` crown** delivering **`+2.49 mm` neutral** / **`+1.01 mm` pitch clearance** *(replacing the earlier `10`-rib `9.2 mm` crown layout that overlapped `-0.98 mm` neutral / `-2.14 mm` at `+22°` pitch at ribs #4–#7)*. `[NEEDS HUMAN CHECK]` on physical articulation & rib-to-bed adhesion (`-0.5 mm` Z-sink or flat bottom land).
- **Exact Cloth-Sleeve Cut Pattern** *(from `v3.2` S-curve synthesis; dorsal is `+42.4%` longer than ventral — contoured 1-piece, `15%` circ / `12%` axial neg. ease, `+6 mm` side SA, `+15 mm` collar cuffs)*:
  - **Flat cut dims:** **`207.2 → 148.3 mm` W** · **`153.2 mm` dorsal / `134.5 mm` lateral / `116.5 mm` ventral L** *(sewn body: `195.2 → 136.3 mm` W, `123.2 / 104.5 / 86.5 mm` L)*.
  - **Strain envelope:** `+2.4% to +34.3%` across `±40°` yaw & `-25°/+22°` pitch; single ventral (`6 o'clock`) seam + snap-fit skull collar retention ring. `[NEEDS HUMAN CHECK]` swatch drape & recovery.
- **Packaging & Structural Fixes:** Widened rear chest hatch (**`X=-50 → X=-38`**) for DS3218MG + MG996R drop-in; **vented Lemon Rx LM0080 (`42×23 mm`) + 5A UBEC base cassette**; coaxial jaw clevis bosses at `(X=2, Z=6)` *(reamed `Ø3.7 mm` bore pending final drill)*; **`truss_stand` boolean-unioned** via `manifold3d` (`184×134×95 mm`, `watertight=True`).
- **P1S Print Strategy:** All `5` printable STLs fit `240³ mm` with no split needed. Rotate `chest_shroud` `-X down` (`659 mm²` base, `3×` less OH) and `skull_upper`/`jaw_lower` `+X down` (`5.6–10.2×` less OH, `8–10 mm` brim + Tree Slim, or `Y=0` split). Keep teeth grouped in `.3MF`. Orange→White AMS flush: **`500–600 mm³`**.

---

## 3. Real Sliced Filament Truth (`#001` & `#003`)

`metrics.json` used a flat `0.55 × 1.24 g/cm³` estimate while older docs understated grams by `1.7–2.5×`. True layer-sliced PLA (`1.24 g/cm³`) figures:

| Design | Old Doc / Flat `metrics.json` | Real Sliced (Doc Spec) | Real Sliced (`3w + 15%` Gyroid) | Optimized Target | Strategy |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`#001` DX8 Stand** *(body + rails)* | `~145 g` / `346.1 g` | **`248.5 g`** (`4w+20%`) | `205.9 g` | **`~141 g`** (`-43%` vs doc spec) | U-base through-cutout (`-22.4 g`) + spine/riser windows + `3w / 8%` gyroid |
| **`#003` Tech Deck Pack** *(ramp + box + keys)* | `~120 g` / `497.9 g` | **`293.4 g`** (`5w+20%`) | `228.8 g` | **`~140–163 g`** (`-42–50%` vs doc spec) | **Slicer-only** (`3w / 5–8%` gyroid + closed bottom) — *no dense CAD rib grids!* |

---

## 4. What I Need / Wish I Had

- **Digital caliper readings** `[NEEDS HUMAN CHECK]` — Servo brand batch (`DS3218MG` / `MG996R` / `MG90S`) ear-hole spacing (`±0.3 mm` clone drift), Spektrum DX8 lower grip, and `#005` heli skid tube diameter.
- **Test-print photos** `[NEEDS HUMAN CHECK]` — Print any `varA/varB/varC` (`0.20 / 0.30 / 0.40 mm`) coupon in `PLA Orange` and drop photos/results in `reference_inputs/failed_prints/`.
- **Cloth sleeve sample** `[NEEDS HUMAN CHECK]` — Unstretched flat width, thickness, and stretch recovery of the target `200–320 GSM` 4-way nylon-spandex / cotton-lycra fabric.
- **US ring size & material goal** `[NEEDS HUMAN CHECK]` — Target US size (and sketch/metal vs. PLA goal) to unblock `#004`.

---

## 5. Anything Running Wrong or Out of Sync

- **Honest `UNTESTED` status:** All `6 / 6` designs remain **`UNTESTED`** physically — no `SHIP` badge can be issued until real P1S prints are logged in `idea-to-print/07_track/TRACKER.md`.
- **`git push` HTTP 403:** VM's scoped token cannot push to GitHub; local commits remain ready on `main`.
- **Sync drift flagged (`maintain` audit, `0` broken links / `0` stale `27/27` hits):**
  - `[P0]` `TRACKER.md:L10` still shows `#006 v2.1` (`87.5/100`, `~468 g`) instead of `v3.2` (`89.0/100`).
  - `[P0]` `TRACKER.md`, `dashboard/index.html`, and root `DIGEST.md` still carry flat `0.55×1.24` weights for `#001` (`366.2/344.7 g`) and `#003` (`513.6/484.6 g`); `#002` & `#005` not yet layer-sliced.
  - `[P1–P2]` `dashboard/index.html` History tab frozen at `v1.0 → v1.1`; root `MEMORY.md` missing 4 confirmed facts; `BACKLOG.md:L10` targets `v3.1` instead of `v3.2`; `outputs/trex_v3_2_organic/metrics.json` lists `truss_stand: 984 tris` vs. Critic's `1,848 tris`.

---

## 6. Top 3 Next Moves

1. **Print first physical coupons + rib swatch `[NEEDS HUMAN CHECK]`** — Run `#006` `varABC` coupon + `neck_rib_sample` (`-0.5 mm` Z-sink, `PLA Orange`), log fit/calipers in `TRACKER.md`, and drape-test the contoured sleeve swatch (`207.2 → 148.3 mm` W).
2. **Sync P0 drift & real sliced weights** — Update `TRACKER.md`, `dashboard/index.html`, and `metrics.json` estimator to replace flat `0.55×` grams (`#001`: `248.5 g`, `#003`: `293.4 g`) and promote `#006` to `v3.2` (`89.0/100`).
3. **Cut `#001 v1.2` + re-slice `#003` profile** — Add U-base/spine/riser through-cutouts to `#001` (`~141 g` target) and switch `#003` slicer profile to `3w / 5–8%` gyroid (`~140–163 g` target, closed bottom).
