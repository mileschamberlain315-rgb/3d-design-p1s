- **Topic / Question:** Read-only drift & link audit across `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, `MEMORY.md`, `ralph_part2_continuous/MEMORY.md`, `DIGEST.md`, `dashboard/index.html`, and `ralph_part2_continuous/BACKLOG.md` for stale filament weights, broken links, outdated `#006` version refs, and missing Critic sync.
- **Verdict:** UPDATED
- **Novelty Score (0–5):** 3
- **Decision Impact:**
  1. **[P0] `idea-to-print/07_track/TRACKER.md:L10`** — Still shows `#006` as `v2.1`, `~468 g`, **`87.5 / 100`**. Update title to **`T-Rex v3.2 Organic SDF (DX8)`**, score to **`89.0 / 100`**, and weight/coupon note to distinguish `v3.2` (`outputs/trex_v3_2_organic/`, 5 printable STLs) from legacy `v2.1` (`~468 g`, `trex_v2_00_coupon_varABC.stl`).
  2. **[P0] Stale flat-factor (`0.55×1.24 = 0.682 g/cm³`) filament weights:**
     - `idea-to-print/07_track/TRACKER.md:L5` (`#001`): `~366.2 g` → **`248.5 g`** (`4w+20%` doc spec, body+rails) / **`205.9 g`** (`3w+15%`) / `~141 g` `v1.2` target (+ coupon `23.4 g`).
     - `idea-to-print/07_track/TRACKER.md:L7` (`#003`): `~513.6 g` → **`293.4 g`** (`5w+20%` doc spec, ramp+box+keys) / **`228.8 g`** (`3w+15%`) / `~140–163 g` `v1.2` target (+ coupon `20.9 g`).
     - `dashboard/index.html:L285` (`#003`): `~513.6 g (4 STLs)` → **`~293.4 g (doc spec, 4 STLs)`** (or `~228.8 g @ 3w+15%`).
     - `dashboard/index.html:L286` (`#001`): `~366.2 g (3 STLs)` → **`~248.5 g (doc spec, 3 STLs)`** (or `~205.9 g @ 3w+15%`).
     - `DIGEST.md:L24`: `#001 stand_body (~344.7 g)` → **`246.5 g` (`4w+20%`) / `204.2 g` (`3w+15%`)**; `#003 kicker+manual_box (~484.6 g)` → **`279.0 g` (`5w+20%`) / `217.9 g` (`3w+15%`)**.
  3. **[P1] `dashboard/index.html:L240–L244`** — History tab is frozen at `v1.0 → v1.1` (`79.5/100 → 84.0/100`, `6/6 → 7/7 PASS`). Add a `v1.1 → v2.1 → v3.2` diff card (`84.0 → 87.5 → 89.0 / 100`, skull width `49.7% → 62.4%`, `manifold3d` `truss_stand`, `32/32` watertight printable STLs).
  4. **[P1] `MEMORY.md` sync gap** — Root `MEMORY.md` (36 lines) is missing the 4 Confirmed Facts recorded in `ralph_part2_continuous/MEMORY.md` (L35–L37, L39: `v3.2` cloth sleeve, `#001/#003` filament audit, `v3.0` STL verify, `v3.0` SDF audit).
  5. **[P2] `ralph_part2_continuous/BACKLOG.md:L10`** — Open `[ ]` item `[topic:trex_torque_margin]` still targets **`v3.1`** instead of **`v3.2`** (`outputs/trex_v3_2_organic/`). (`L3, L4, L6` are completed `[x]` historical tasks referencing `v3.1`.)
  6. **[P2] Bonus CAD/Critic sync drift** — `outputs/trex_v3_2_organic/metrics.json` still lists `truss_stand.tris: 984` while `critic_ralph/reviews/006_animatronic_trex_dx8_critic.md:L72` reports `1,848 tris` post-`manifold3d` boolean union.

---

## 1. Markdown Relative Link & Backtick Path Verification
| File | Relative Markdown Links | Broken | Backtick Paths Missing |
|---|---:|---:|---:|
| `designs/INDEX.md` | 12 | **0** | **0** |
| `DIGEST.md` | 0 | **0** | **0** |
| `idea-to-print/07_track/TRACKER.md` | — (backticks only) | — | **0** |

All 6 design specs and all 6 Critic review links in `designs/INDEX.md` resolve cleanly on disk.

## 2. Full Stale Pattern Scan (`~145 g`, `~120 g`, `~366.2 g`, `~513.6 g`, `~468 g`, `27/27`, `v2.1`, `v1.1`)
- **`27/27`:** **0 hits** anywhere in the entire repo (already retired).
- **`~145 g` / `~120 g`:** **0 stale active hits** in the 7 audited files. The only mentions (`ralph_part2_continuous/MEMORY.md:L36`, `designs/001_dx8_transmitter_stand.md:L13`, `designs/003_techdeck_obstacle_pack.md:L12`) are deliberate historical baselines (*"corrected from earlier..."*).
- **`~366.2 g` / `~513.6 g` / `344.7 g` / `484.6 g` (flat `0.55×1.24` estimator):**
  - `idea-to-print/07_track/TRACKER.md:L5` (`~366.2 g`)
  - `idea-to-print/07_track/TRACKER.md:L7` (`~513.6 g`)
  - `dashboard/index.html:L285` (`~513.6 g`)
  - `dashboard/index.html:L286` (`~366.2 g`)
  - `DIGEST.md:L24` (`~344.7 g`, `~484.6 g`)
  - `ralph_part2_continuous/BACKLOG.md:L5` (`344.7 g`, `484.6 g` — completed `[x]` historical task description)
- **`~468 g` / `v2.1` / `v1.1` / `87.5` / `84.0`:**
  - `idea-to-print/07_track/TRACKER.md:L10` — **STALE** (`v2.1`, `~468 g`, `87.5 / 100` instead of `v3.2`, `89.0 / 100`).
  - `dashboard/index.html:L240, L243` — **STALE** (`v1.0 → v1.1`, `84.0/100` only in History tab).
  - `designs/INDEX.md:L7` & `DIGEST.md:L4, L10` — **OK** (legitimate inventory counts: `5 (v3.2) + 7 (v2.1) + 7 (v1.1)` matching actual directories in `outputs/`).

## 3. Critic Score Sync Check (6 / 6)
| ID | Critic Review | `designs/INDEX.md` | `DIGEST.md` | `dashboard/index.html` | `TRACKER.md` |
|---|---|---|---|---|---|
| `006` | `89.0 / 100` (`v3.2`) | `89.0 / 100` ✓ | `89.0 / 100` ✓ | `89.0/100` ✓ | **`87.5 / 100` (`v2.1`) ✗** |
| `002` | `79.0 / 100` | `79.0 / 100` ✓ | `79.0 / 100` ✓ | `79.0/100` ✓ | `79.0 / 100` ✓ |
| `003` | `77.5 / 100` | `77.5 / 100` ✓ | `77.5 / 100` ✓ | `77.5/100` ✓ | `77.5 / 100` ✓ |
| `001` | `76.5 / 100` | `76.5 / 100` ✓ | `76.5 / 100` ✓ | `76.5/100` ✓ | `76.5 / 100` ✓ |
| `005` | `76.0 / 100` | `76.0 / 100` ✓ | `76.0 / 100` ✓ | `76.0/100` ✓ | `76.0 / 100` ✓ |
| `004` | `72.5 / 100` | `72.5 / 100` ✓ | `72.5 / 100` ✓ | `72.5/100` ✓ | `72.5 / 100` ✓ |

## 4. Honest Unchecked Scope
- `#002` (`~123.4 g`) and `#005` (`~280.9 g`) in `TRACKER.md`/`dashboard/index.html` also originate from the flat `0.55×1.24` `metrics.json` estimator and have not yet been layer-sliced like `#001` and `#003`.
- No source files were modified (read-only audit per instructions); `git status` left clean except this finding and the `memory-add` entry.
