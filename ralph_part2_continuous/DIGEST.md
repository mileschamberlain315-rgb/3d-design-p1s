# Executive Digest: 3D P1S Studio Continuous Ralph

*Updated: 2026-12-29 UTC · Owner: Miles · Spec: `SPEC v003` (Part 3 living spec) · Printer: Bambu Lab P1S (`256×256×256 mm`, `0.4 mm` stainless nozzle, PLA Orange / White / Support PLA interface)*

---

## 1. Active Designs & Scores (`7` Designs · `49 / 49` Active Printable STLs `watertight=True`)

- **Fleet Health:** **`49 / 49` active printable STLs `watertight=True`** · **`48 / 49 ≤ 240 mm`** safe P1S bed margin *(only legacy `#006 v1.1` rib pack is `243.88 mm`)* · **`.safety.lock` SHA-256 OK** · **`0` stolen STLs** · **`0` false `SHIP` claims** (all `7/7` honestly **`UNTESTED`**).
- **Studio Sidecar & Automated QA:** [`product_studio/`](../product_studio/) is a **1:1 replica of `3d_ring_creator`** with live 3D physics + DFM engines, portable launcher, plugin package, `product_cli.py`, 1-click installers (`6/6` SidecarManager handshake), **`40/40` passing pytest suite** (`15` physics/DFM/mech + `25` FastAPI fuzz), and **`IMG_5560–5563`** T-Rex reference frames included in `product_studio/uploads/` (alongside `IMG_4325.jpeg`, `hoist_007_v1_1_render.png`, and `trex_v4_render.png`).

| ID | Design | Latest CAD / Key Upgrades | Active STLs & Mass | Critic Score | Stage & Status |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **`006`** | **Walking Mechanical T-Rex (DX8)** | **`v4.3`** — **`20/20` stable bipedal gait** (`+4.32..+36.15 mm` / `+13.6°` at `phase=0.15`), `12/12` `SPEC v003` DFM pass, hardware masses transformed via `body_T`/`bed_shift_mm` | `12/12` wt · **`~608.9 g`** *(+prev revs)* | **`92.5 / 100`** | `04_test_print` · `REVISE` · **`UNTESTED`** |
| **`007`** | **1/10 RC Scale Articulated Engine Hoist** | **`v1.1`** — 4 swivel caster fork yokes + packed Plate 02 (`<=195 mm`), `3/3` `SPEC v003` DFM pass, `36/36` open bores, rock-solid w/ 150 g RC V8 load *( **`v1.2` joint clearance fix currently in progress by Ralph worker** )* | `3/3` wt · **`122.3 g`** hoist *(`141.3 g` w/ coupon)* | **`88.5 / 100`** | `04_test_print` · `REVISE` · **`UNTESTED`** |
| `003` | Tech Deck Obstacle Pack | **`v1.2`** — feather-nose lip, 45° chamfers, locking bowtie dovetails, male-plug coupon | `4/4` wt · **`~223.8 g`** *(`5w+10%` collector heft)* | **`83.0 / 100`** | `04_test_print` · `REVISE` · **`UNTESTED`** |
| `002` | 1/10 RC Crawler Garage Kit | **`v1.2`** — +2 original STLs (tow shackles `3.1 g` + dual jerry-can rack `42.9 g`) | `5/5` wt · **`~168.0 g`** | **`82.5 / 100`** | `04_test_print` · `REVISE` · **`UNTESTED`** |
| `001` | Spektrum DX8 Transmitter Stand | **`v1.3`** — monolithic `1`-shell body (`2.05%` OH), through-cutout weight drop | `3/3` wt · **`~157.5 g`** body+rails | **`82.0 / 100`** | `04_test_print` · `REVISE` · **`UNTESTED`** |
| `005` | Static Heli Bench Cradle | **`v1.1`** — padded skid cradle + LiPo checker tray (`0.55×` est., unsliced) | `3/3` wt · `~280.9 g` | **`76.0 / 100`** | `04_test_print` · `REVISE` · **`UNTESTED`** |
| `004` | Parametric Sculpted Ring | **`ring_studio/`** — `manifold3d 4.0` `circular_segments→quality` **fixed**; `trex_walking_mech` live-edit OK | `ring_studio/` (`~4 g` fit test) | **`72.5 / 100`** | `02_cad` · `REVISE` · **`UNTESTED`** |

---

## 2. `SPEC v003` & Reusable Mechanical Primitives

- **`ralph_part3_self_improving/SPEC.md` (`v003`):** Graduated 3 hard gates while preserving all 5 `[LOCKED]` safety rules:
  1. `[GATE:PHYSICS_STABILITY]` — catches tip-over / CoM / inverted-sign errors (`#006 v4.2.1` `2/20` → `v4.3` `20/20` stable gait).
  2. `[GATE:COLLISION_FREE_PIP]` — catches print-in-place interpenetration (`mech_primitives.py` PiP hinge `1.8 mm` → `0.0 mm³`).
  3. `[GATE:SIDECAR_LIVE_QA]` — API fuzz suite `19/25` → **`25/25` PASS**; **`40/40` total pytest pass**.
- **`worker_ralph/cad/mech_primitives.py`:** 6-part reusable Bambu P1S watertight mechanical primitives library (involute spur gear, double-shear clevis, M3 heat-set boss, print-in-place hinge, snap ball-socket, nozzle-safe claw).

---

## 3. Part 2 Continuous Ralph Status & Queue Hygiene

- **Status:** Round `19 / 100` (today: `19/30`) · `DIGEST` round executed · Avg novelty `4.00/5` across 15 work rounds.
- **Superseded Backlog Items Closed (`close-item`):**
  - `mech_primitives_library` — completed & verified (`6/6` tests passing in `product_studio/tests/test_mech_primitives.py`).
  - `trex_v421_closed_chain_sim` — superseded & verified by T-Rex `v4.3` `20/20` stable bipedal gait.
- **Remaining Open Backlog (`4` items):** `trex_torque_margin`, `design_008_crawler_ramp_bridge`, `makerworld_listing_kit`, `ring_studio_stl_hygiene`.

---

## 4. What I Need / Wish I Had (`[NEEDS HUMAN CHECK]`)

- **Complete the 1-page caliper card:** Fill in [`idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md`](../idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md) — actual servo batch ear spacing (`DS3218MG`/`MG996R`/`MG90S`), `2S LiPo` pack size, Spektrum DX8 lower grip/charge port, and `#005` heli skid tube Ø.
- **First `coupon_varABC` prints:** Run `trex_v4_00_coupon_varABC.stl` + catalog coupons (`PLA Orange/White`, `0.20 mm`, 0 supports, door/top glass propped `<35–40 °C`), drop caliper/fit photos in `reference_inputs/failed_prints/`, and log winners in `idea-to-print/07_track/TRACKER.md`.
- **Cloth sleeve sample & `#004` ring size:** Unstretched sleeve width/thickness/GSM (`200–320 GSM` 4-way nylon-spandex) and target US ring size (`3–16`).

---

## 5. Anything Running Wrong or Out of Sync

- **Honest `UNTESTED` cap:** All `7 / 7` designs remain physically **`UNTESTED`** — zero `SHIP` badges until real P1S test prints are logged in `TRACKER.md`.
- **`git push` HTTP `403`:** VM's scoped GitHub token cannot push; local commits are clean and ready on `main`.
- **`#007 v1.2` joint clearance fix in progress:** 4 assembly joint overlaps caught in `v1.1` (`SPEC v003`) are currently being fixed by the Ralph worker.
- **`ring_studio/` legacy hygiene:** Upstream macOS links and `9/13` legacy non-watertight STLs remain queued under `ring_studio_stl_hygiene`.
- **Doc lag fixed this round:** Synced `designs/007_rc_scale_engine_hoist.md` (`v1.0 → v1.1`), `designs/INDEX.md` (`9/9 → 40/40` pytest suite), and `idea-to-print/07_track/TRACKER.md` (`#006` `SPEC v003`, `#007` `122.3 g` / `141.3 g` w/ coupon).

---

## 6. Top 3 Next Moves

1. **Print first `coupon_varABC` batch & fill caliper card `[NEEDS HUMAN CHECK]`** — Print `#006` + catalog `varABC` coupons, measure real servo/DX8/LiPo/skid dimensions, and log winners in `TRACKER.md`.
2. **Finish `#007 v1.2` joint clearance fix & re-run `SPEC v003` audit** — Confirm `0` assembly overlaps and re-verify `3/3` watertight plates.
3. **Advance remaining Part 2 backlog** — `trex_torque_margin`, `design_008_crawler_ramp_bridge`, `makerworld_listing_kit`, and `ring_studio_stl_hygiene`.
