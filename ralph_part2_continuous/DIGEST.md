# Executive Digest: 3D P1S Studio Continuous Ralph

*Updated: 2026-12-29 UTC · Owner: Miles · Printer: Bambu Lab P1S (`256×256×256 mm`, `0.4 mm` stainless nozzle, PLA Orange / White / Support PLA interface)*

---

## 1. Active Designs & Scores (`7` Designs · `49 / 49` Active Printable STLs `watertight=True`)

- **Fleet Health:** **`49 / 49` active printable STLs `watertight=True`** · **`48 / 49 ≤ 240 mm`** safe P1S bed margin *(only legacy `#006 v1.1` rib pack is `243.88 mm`)* · **`70 / 70` original provenance** (`0` stolen STLs) · **`.safety.lock` SHA-256 OK** · **`0` false `SHIP` claims**.

| ID | Design | Latest CAD / Key Upgrades | Active STLs & Mass | Critic Score | Stage & Status |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **`006`** | **Walking Mechanical T-Rex (DX8)** | **`v4.2.1`** — `12/12` perfect DFM + balance fixes (`85,524` tris, `520×122×220 mm`) | `12/12` wt · **`611.3 g`** *(+prev revs)* | **`91.0 / 100`** *(v4.1)* | `04_test_print` · `REVISE` · `UNTESTED` |
| `002` | 1/10 RC Crawler Garage Kit | **`v1.2`** — +2 original STLs (tow shackles `3.1 g` + dual jerry-can rack `42.9 g`) | `5/5` wt · **`~168.0 g`** | `79.0 / 100` *(v1.1)* | `04_test_print` · `REVISE` · `UNTESTED` |
| `003` | Tech Deck Obstacle Pack | **`v1.2`** — feather-nose lip, 45° chamfers, locking bowtie dovetails, male-plug coupon | `4/4` wt · **`223.8 g`** *(`204.4 g` excl. cpn)* | `77.5 / 100` *(v1.1)* | `04_test_print` · `REVISE` · `UNTESTED` |
| `001` | Spektrum DX8 Transmitter Stand | **`v1.3`** — monolithic `1`-shell body (`2.05%` OH), through-cutout weight drop | `3/3` wt · **`157.5 g`** body *(`179.0 g` all 3)* | `76.5 / 100` *(v1.1)* | `04_test_print` · `REVISE` · `UNTESTED` |
| `005` | Static Heli Bench Cradle | **`v1.1`** — padded skid cradle + LiPo checker tray (`0.55×` est., unsliced) | `3/3` wt · `~280.9 g` | `76.0 / 100` | `04_test_print` · `REVISE` · `UNTESTED` |
| `004` | Parametric Sculpted Ring | **`ring_studio/`** — `manifold3d 4.0` `circular_segments→quality` **fixed** (`68` sites); `trex` live-edit `5/5` OK | `ring_studio/` (`~4 g` fit test) | `72.5 / 100` | `02_cad` · `REVISE` · `UNTESTED` |
| **`007`** | **1/10 RC Scale Articulated Engine Hoist** *(NEW)* | **`v1.0`** — support-free folding outriggers, 3-pos telescopic jib, ram, hook, `varABC` coupon | `3/3` wt · **`94.5 g`** *(max `239.0 mm`)* | *Pending* | `04_test_print` · `UNAUDITED` · `UNTESTED` |

---

## 2. Latest T-Rex (`#006 v4.2.1`) Engineering Status

- **Physics & DFM Upgrades (`12/12` Perfect Plates, `611.3 g` nominal / `~800–820 g` real 12-plate P1S budget):**
  - **Dropped Belly LiPo Sump:** Open-access `74×38×20 mm` sump (`1/1` single solid; `X_com = +8.0 mm` dead-center on ankle with **`0 g` ballast**), clearing both `DS3218MG` hips and front `MG996R` neck servo.
  - **Narrowed Medial-Sole 3-Toed Feet:** Foot track narrowed `±42 → ±26 mm` with medial sole flange to `Y = ±2.5 mm` (`5,683 mm²` flat sole) + `135.9 mm²` flat ankle print land, solving `v4.1`'s `-23.1 mm` single-leg lateral tipping failure.
  - **Closed-Chain Leg Kinematics:** Exact **`83.0 mm` 4-bar linkage rods** (replacing `v4.1`'s `19 mm`-short `64 mm` rod) + Stage-2 ankle-leveling rod + outboard `608ZZ` double-shear hip bearing bosses.
  - **Drilled `±Z` Tail Clevis Ears & Nozzle-Safe Details:** `10/10` tail segments switched to drilled `±Z` yaw clevis ears matching the widened chassis rear Z-yoke; blunted **`≥0.55 mm` teeth** (`1/1` jaw crossbar, `2/2` monolithic torso rib shells).
- **Hardware BOM, Power & DX8 Control Plan (`trex_v4_bom_assembly_synthesize.md`):**
  - **BOM (`USD 200.76` excl. owned DX8 & filament):** `2× DS3218MG` hips, `3× MG996R` (hip-roll sway + neck yaw/pitch), `1× MG90S` jaw, `Lemon Rx LM0080`, **`8A–10A` UBEC (`6.0V`) + `3300 µF 10V` brownout cap** (covers `8.0–9.6 A` stall spike), `2S 1500mAh LiPo`, `2× 608ZZ`, `~88` M3 SHCS / `40` Nylocs.
  - **Spektrum DX8 `ACRO` 6/8-Ch P-Mix Map:** `CH1/CH2` anti-phase hips (`0.66–0.78 Hz` stride, `+30%` Expo), `CH3` `±6°` hip-roll sway (`+11.5 mm` inside sole), `CH4/CH5` damped neck yaw/pitch, `CH6` 3-pos jaw (`0°` / `0–5°` idle boom / `40°` max), optional `CH7–8` active tail & audio. Print **Plate 00 (`coupon_varABC`) first**; use `White Support PLA` as **interface ONLY**; set Orange→White flush to **`550 mm³`**.

---

## 3. What I Need / Wish I Had (`[NEEDS HUMAN CHECK]`)

- **Complete the 1-page caliper card:** Fill in [`idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md`](../idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md) — actual servo batch ear spacing (`±0.3 mm` clone drift on `DS3218MG`/`MG996R`/`MG90S`), `2S LiPo` pack size, Spektrum DX8 lower grip/charge port, and `#005` heli skid tube Ø.
- **First `coupon_varABC` prints:** Run `trex_v4_00_coupon_varABC.stl` + catalog coupons (`PLA Orange/White`, `0.20 mm`, 0 supports, door/top glass propped `<35–40 °C`), drop caliper/fit photos in `reference_inputs/failed_prints/`, and log winners in `idea-to-print/07_track/TRACKER.md`.
- **Cloth sleeve sample:** Unstretched width, thickness, GSM (`200–320 GSM` 4-way nylon-spandex), and stretch recovery for neck drape validation.
- **Target US ring size & goal:** Desired US size (`3–16`) and sketch/metal vs. PLA goal to unblock `#004`.

---

## 4. Anything Running Wrong or Out of Sync

- **Honest `UNTESTED` cap:** All `7 / 7` designs remain physically **`UNTESTED`** — zero `SHIP` badges until real P1S test prints are logged in `TRACKER.md`.
- **`git push` HTTP `403`:** VM's scoped GitHub token cannot push; local commits are clean and ready on `main`.
- **Registry & Critic sync drift (`studio_4lane_health_audit`):**
  - `#007` (`94.5 g`) is missing from `0/6` tracking surfaces (`INDEX.md`, `TRACKER.md`, `dashboard/`, `CALIPER_AND_FIRST_PRINT_CARD.md`) and still needs its Critic audit (`SPEC.md` Habit #3).
  - `INDEX.md`, `TRACKER.md`, `critic_ralph/reviews/`, `dashboard/index.html`, and `dashboard/trex_v4_interactive_studio.html` lag behind live CAD (`#006 v4.2.1`, `#001 v1.3`, `#003 v1.2`, `#002 v1.2`); `ralph_part3_self_improving/SPEC.md` still contains `social_media_researcher` boilerplate; archived `outputs/trex_v3_organic/trex_v3_truss_stand.stl` (`wt=False`) still sits in `outputs/`.
- **`ring_studio/` legacy hygiene:** `91` broken relative STL links in `ring_studio/rithem_of_my_heart/HEART_ANTHOLOGY.md` (`rings/` empty), `4` macOS `/Users/YI/...` paths in `RING_BIBLE.md`, `9/13` legacy sandworm STLs non-watertight on disk, plus `-0.11 mm` US 11 sizing drift (`sizing.py`) and `float32` export sliver (`exporters.py`) queued for cleanup.

---

## 5. Top 3 Next Moves

1. **Print first `coupon_varABC` batch & fill caliper card `[NEEDS HUMAN CHECK]`** — Print `#006` + catalog `varABC` coupons (including `#007`'s `18.7 g` hoist coupon), measure real servo/DX8/LiPo/skid dimensions on `CALIPER_AND_FIRST_PRINT_CARD.md`, and log winners in `TRACKER.md`.
2. **Run Critic audits & sync all studio registries to `7/7` designs (`49/49` watertight)** — Audit `#007 v1.0` and re-score `#006 v4.2.1`, `#001 v1.3`, `#003 v1.2`, `#002 v1.2`, then sync `INDEX.md`, `TRACKER.md`, `dashboard/`, `CALIPER_AND_FIRST_PRINT_CARD.md`, and cross-lane `MEMORY.md`.
3. **Resolve Part 3 `SPEC.md` boilerplate & `ring_studio/` hygiene** — Replace `social_media_researcher` template in `ralph_part3_self_improving/SPEC.md`, refresh `ring_studio/` exports to `v4.2.1`, patch US mandrel table + `float32` sliver filter, and prune dead `HEART_ANTHOLOGY.md` / `RING_BIBLE.md` links.
