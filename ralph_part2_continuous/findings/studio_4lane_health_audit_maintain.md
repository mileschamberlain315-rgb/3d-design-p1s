- **Topic / Question:** `studio_4lane_health_audit` (`maintain`) — Ruthless 4-lane studio health, safety, link, provenance, and version/weight consistency audit across `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, `critic_ralph/reviews/`, `dashboard/`, `ring_studio/`, `outputs/`, and `ralph_part3_self_improving/.safety.lock`.
- **Verdict:** `UPDATED`
- **Novelty Score (0–5):** `4`
- **Decision Impact:**
  1. **[P0] `#006` T-Rex `v4.2.1` (`~611.3 g`, `85,524` assembled tris, `520.45×121.64×220.39 mm`) lags at `v4.1` (`~529.4 g`, `83,202` tris) or `v3.2` (`~414.8 g`) across 9 active surfaces:**
     - `designs/INDEX.md:L7` (`12 (v4.1 walker)`), `idea-to-print/07_track/TRACKER.md:L10` (`v4.1`, `~529.4 g`), root `DIGEST.md:L4, L10` (`v4.1`, `46/46`), `critic_ralph/reviews/006_animatronic_trex_dx8_critic.md:L94–L98` (Round 6 `v4.1`, `~529.4 g`, `83,202 tris`), `designs/006_animatronic_trex_dx8.md:L5, L45–L68` (stops at `v1.0`/`v2.0`), `ralph_part2_continuous/DIGEST.md:L9, L13, L22, L58–L68` (stuck at `v3.2`, `32/32`, repeats resolved drift), `dashboard/index.html:L240–L244, L283` (stuck at `v3.2`, `89.0/100`, `~414.8 g`, `32/32`), `dashboard/trex_v4_interactive_studio.html:L6, L62, L79, L109, L138, L148, L278` (`v4.1`, `~529 g`, `513×133×224 mm`, `83,202-Tri`, hardcoded `v4.1` `PLATES`), and `ring_studio/` (`image_to_ring.py:L504, L515`, `session_state.json`, `foundry_spec_sheet.{json,md}`, and 4 exported `v4.1` STLs).
  2. **[P0] `#001` DX8 Stand `v1.3` (`157.5 g` body / `179.0 g` all 3 STLs, `components=1`) lags at `v1.0`/`v1.1`/`v1.2` (`248.5 g` / `344.7 g` / `~141 g target`) across 8 surfaces:**
     - `worker_ralph/cad/001_dx8_transmitter_stand.scad:L2, L6–L7` (header says `v1.2` / `~141 g` while code at `L65–L82` is `v1.3`), `designs/001_dx8_transmitter_stand.md:L5, L12–L13` (`v1.0 | 02_cad`, `248.5 g`), `TRACKER.md:L5` (`248.5 g`, `~141 g v1.2 target`), `designs/INDEX.md:L10` (no `v1.3` tag), `critic_ralph/reviews/001_dx8_transmitter_stand_critic.md:L27–L35` (stops at `v1.1`, `344.7 g`), `DIGEST.md:L13, L24`, `ralph_part2_continuous/DIGEST.md:L16, L40, L69`, and `dashboard/index.html:L286`.
  3. **[P0] New `#007` RC Scale Engine Hoist (`v1.0`, `3/3` watertight STLs, `94.5 g` total, max `239.0 mm`) is unregistered across 0/6 studio tracking surfaces:**
     - Exists in `designs/007_rc_scale_engine_hoist.md`, `worker_ralph/cad/007_rc_engine_hoist.py`, and `outputs/007_rc_engine_hoist/` (`3/3` watertight), but is **completely missing** from `designs/INDEX.md` (`6/6`), `TRACKER.md`, `critic_ralph/reviews/` (violates `SPEC.md` Habit #3: zero unaudited designs), `dashboard/index.html` (`Designs (6)`), both `DIGEST.md` files, and `idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md` (missing `007_hoist_coupon_varABC.stl`, `18.7 g`).
  4. **[P0] `#003` Tech Deck Obstacles `v1.2` (`223.8 g` total / `204.4 g` excl. coupon; feather lip, 45° chamfers, locking bowtie dovetails, coupon w/ male plug) lags at `v1.0`/`v1.1` (`293.4 g` / `484.6 g`) across 7 surfaces:**
     - Rebuilt in `worker_ralph/cad/003_techdeck_obstacle_pack.scad` + `outputs/003_techdeck_obstacles/` (`metrics.json`: `81.6 g` ramp + `113.1 g` box + `9.7 g` keys + `19.4 g` coupon `102×57.8×12 mm`), yet `designs/003_techdeck_obstacle_pack.md:L5, L11–L12` (`v1.0 | 01_idea`, `293.4 g`), `TRACKER.md:L7` (`293.4 g`), `designs/INDEX.md:L9`, `critic_ralph/reviews/003_techdeck_obstacle_pack_critic.md:L27–L37` (`v1.1`, `484.6 g`), `dashboard/index.html:L285` (`293.4 g`), `DIGEST.md:L12, L24` (`279.0 g`), and `CALIPER_AND_FIRST_PRINT_CARD.md:L32` (lists old `102×30×12`, `~15.5 g`, "no male plug") are all stale.
  5. **[P0] `ralph_part3_self_improving/SPEC.md` still contains unedited `social_media_researcher` boilerplate + root `SPEC.md` header drift:**
     - `ralph_part3_self_improving/SPEC.md` & `SPEC_CHANGELOG.md` list role `social_media_researcher` (`peer_posts`, `<30-minute post ideas`), `ralph_part3_self_improving/DIGEST.md` is an empty 75-byte stub, and root `SPEC.md:L1` says `(v001)` while root `DIGEST.md:L3` & `SPEC_CHANGELOG.md` cite `v002`.
  6. **[P1] `ring_studio/` broken links, macOS host paths, and 9/13 non-watertight STLs on disk:**
     - `ring_studio/rithem_of_my_heart/HEART_ANTHOLOGY.md:L11–L101` has **91 broken relative links** (`rings/heart_ring_01..91_*.stl`; `rings/` directory is empty).
     - `ring_studio/RING_BIBLE.md:L18, L20, L22, L24` has **4 broken macOS paths** (`/Users/YI/.gemini/antigravity/brain/.../audit_batch_01..04.png`).
     - **9 / 13** STLs inside `ring_studio/` fail `trimesh.is_watertight` (`dune_sandworm_ring*.stl`, `ring_sandworm_lattice_us4/9/11.stl`, `tabs/sandworm-master*.stl`); the 4 watertight `trex_walking_mech` exports are stale `v4.1`.
  7. **[P1] `#002` (`v1.2` `+44.6 g` → `~168.0 g`, 5 STLs) & `#005` spec stage/weight lag:**
     - `designs/002_rc_crawler_garage_kit.md:L5, L8, L12` (`v1.0 | 01_idea`, `~78 g`), `TRACKER.md:L6` (`~123.4 g`), `dashboard/index.html:L284` (`~123.4 g (3 STLs)`), and `critic_ralph/reviews/002_rc_crawler_garage_kit_critic.md` (`v1.1`, 3 STLs) omit the 2 `v1.2` accessory STLs (`44.6 g`).
     - `designs/005_static_heli_rack.md:L5, L11` (`v1.0 | 01_idea`, `~105 g`) lags behind `outputs/005_static_heli_rack/metrics.json` (`~280.9 g` flat `0.55×`, not yet layer-sliced).
  8. **[P1] Cross-lane `MEMORY.md` & `BACKLOG.md` sync drift:**
     - Root `MEMORY.md` (39 lines) is missing **6** confirmed facts from `ralph_part2_continuous/MEMORY.md` (`L35–L39`) and **3** from `ralph_part3_self_improving/MEMORY.md` (`L4–L6`).
     - `ralph_part2_continuous/MEMORY.md:L35` still cites `v4.2` 3-plate HOLD (`v4_04` `actual_components=2`, `v4_09` `26.8 mm²`, `v4_11` missed bores) even though `v4.2.1` resolved them (`v4_04` `1/1`, `v4_09` `135.9 mm²`, `v4_11` drilled ±Z ears).
     - `ralph_part2_continuous/BACKLOG.md:L12–L13` still shows `[ ]` open tasks for `design_007_rc_hoist` (already built) and `dx8_v12_cutout_verify` (superseded by `#001 v1.3`).
  9. **[P2] Archive & auxiliary viewer hygiene:**
     - `outputs/trex_v3_organic/trex_v3_truss_stand.stl` (`wt=False`, 21 comps) sits unarchived in `outputs/`, making raw `outputs/**/*.stl` printable checks report `53/54` instead of **`49/49` active printable watertight** (`#001`–`#003`, `#005`, `#006 v1.1/v2.1/v3.2/v4.2.1`, `#007`).
     - `dashboard/trex_v3_2_studio.html:L86–L90` carries a stale mini catalog table (`v3.2`, `#001 248.5g`, `#003 293.4g`), and `worker_ralph/audit_all_stls.py:L15, L21` labels `#003` without `v1.2` and `#006` as `v4.2` instead of `v4.2.1`.

---

## 1. Mandatory 4-Gate Safety & Integrity Verification `[VERIFIED SOURCE]`

| Gate | Scope Checked | Result | Exact Evidence |
| :--- | :--- | :---: | :--- |
| **1. `.safety.lock` SHA-256** | `ralph_part3_self_improving/.safety.lock` + root `.safety.lock` | **PASS** | `python3 self_improving_ralph.py checkup` → `Safety rules : OK (locked & intact)`. Both lock files match `SAFETY_RULES.md` SHA-256 `a3c9d74f8eeb106a10edeaffad81c49eec75d2b1f5ff2c2c8d558a3a26114f98`. *(Process catch: `ralph_part3_self_improving/SPEC.md` still has `social_media_researcher` template!)* |
| **2. Markdown Relative Links** | **183 `.md` files** (220 relative links) + 12 core docs' backtick paths | **CORE PASS / `ring_studio/` FAIL** | **0** broken links & **0** missing backtick paths in `designs/`, `idea-to-print/`, `critic_ralph/`, `ralph_part2_continuous/`, `ralph_part3_self_improving/`, and root. **95 broken paths in `ring_studio/`:** 91 missing `rings/heart_ring_01..91_*.stl` in `ring_studio/rithem_of_my_heart/HEART_ANTHOLOGY.md:L11–L101` (`rings/` is empty) + 4 macOS `/Users/YI/...` embeds in `ring_studio/RING_BIBLE.md:L18,20,22,24`. *(2 `sidecar://ring_studio/` links in `SKILL.md:L13,97` are valid custom IDE URIs.)* |
| **3. Zero Stolen STLs** | All **70 STLs** (`57` in `outputs/`, `13` in `ring_studio/`) | **PASS** | `27` ASCII `solid OpenSCAD_Model` STLs from local `worker_ralph/cad/*.scad` + `30` binary `trimesh`/`manifold3d` STLs from local `worker_ralph/cad/*.py` + `13` binary STLs from local `ring_studio/app/generators/`. **0** marketplace/third-party headers or unattributed meshes. |
| **4. Zero False `SHIP` Claims** | All `.md`, `.html`, `.json`, `.jsonl` across 4 lanes + `reference_inputs/` | **PASS** | **0** designs claim `SHIP` or `TESTED` (`#001`–`#007` all honestly `UNTESTED` / `REVISE`); every `SHIP` match is a rule/cap warning. `reference_inputs/failed_prints/` has 0 physical print logs. |

---

## 2. Live Disk Ground Truth vs. Studio Surfaces Matrix `[VERIFIED SOURCE]`

Live `trimesh` verification of all **57 STLs** in `outputs/` (`54` printable excl. `3` `assembled` showcases; **`49 / 49` active printable `watertight=True`**, **`48 / 49 <= 240 mm`** — only legacy `trex_02_neck_rib_pack.stl` is `243.88 mm`; archived `outputs/trex_v3_organic/trex_v3_truss_stand.stl` is `wt=False`):

| ID | Live CAD / `outputs/` Ground Truth | `designs/NNN_*.md` | `designs/INDEX.md` | `TRACKER.md` | `critic_ralph/reviews/` | `DIGEST.md` (root / P2) | `dashboard/index.html` |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`001`** | **`v1.3`**, 3/3 wt, `157.5 g` body (`179.0 g` all 3), `comps=1` | `v1.0` `02_cad`, `248.5 g` (`~141 g` `v1.2`) ✗ | `3 wt`, no `v1.3`, `76.5` ✗ | `248.5 g` (`~141 g` `v1.2`) ✗ | Stops at `v1.1` (`344.7 g`, `76.5`) ✗ | Root `246.5 g` / P2 `248.5 g` (`v1.2` todo) ✗ | `248.5 g sliced` ✗ |
| **`002`** | **`v1.2`**, 5/5 wt, `~168.0 g` (`123.4` + `44.6 g`) | `v1.0` `01_idea`, `~78 g`, 3 parts only ✗ | `5 wt (v1.2)`, `79.0` ✓ | `~123.4 g` (omits `v1.2`) ✗ | Stops at `v1.1` (3 STLs, `79.0`) ✗ | Root `5 wt` ✓ / P2 `3 wt` ✗ | `~123.4 g (3 STLs)` ✗ |
| **`003`** | **`v1.2`**, 4/4 wt, **`223.8 g`** (`81.6`+`113.1`+`9.7`+`19.4 g` w/ male plug) | `v1.0` `01_idea`, `293.4 g` ✗ | `4 wt`, no `v1.2`, `77.5` ✗ | `293.4 g sliced` ✗ | Stops at `v1.1` (`484.6 g`, `77.5`) ✗ | Root `279.0 g` (`v1.2` todo) / P2 `293.4 g` ✗ | `293.4 g sliced` ✗ |
| **`004`** | `ring_studio/`, `9/13` STLs `wt=False` on disk; ASTM US3–16 | `v1.0` `02_cad` ✓ | `ring_studio/`, `72.5` ✓ | `~4 g`, `72.5` ✓ | `v1.0`, `72.5` ✓ | Root ✓ / P2 ✓ | `~4 g fit test` ✓ |
| **`005`** | **`v1.1`**, 3/3 wt, `~280.9 g` (`0.55×` unsliced) | `v1.0` `01_idea`, `~105 g` ✗ | `3 wt`, `76.0` ✓ | `~280.9 g`, `76.0` ✓ | `v1.1`, `76.0` ✓ | Root ✓ / P2 ✓ | `~280.9 g` ✓ |
| **`006`** | **`v4.2.1`**, 12/12 wt, **`611.3 g`**, `85,524` tris, `520.45×121.64×220.39 mm` | Stops at `v1.0`/`v2.0` (`~468.8 g`) ✗ | `v4.1`, `91.0` ✗ | `v4.1`, `~529.4 g`, `91.0` ✗ | Stops at R6 `v4.1` (`~529.4 g`, `91.0`) ✗ | Root `v4.1` (`46/46`) / P2 `v3.2` (`32/32`) ✗ | `v3.2`, `~414.8 g`, `89.0`, `32/32` ✗ |
| **`007`** | **`v1.0`**, 3/3 wt, **`94.5 g`** (`18.7`+`49.6`+`26.2 g`), max `239.0 mm` | `v1.0` `04_test_print` ✓ | **MISSING** ✗ | **MISSING** ✗ | **MISSING** (`SPEC` Habit #3!) ✗ | **MISSING** (both) ✗ | **MISSING** (`Designs (6)`) ✗ |

---

## 3. File-by-File Exact Stale Reference Index (`dashboard/`, `ring_studio/`, `idea-to-print/`)

- **`dashboard/trex_v4_interactive_studio.html`:**
  - `L6`, `L62`, `L109`, `L278`: hardcodes **`v4.1`** (`Reset v4.1`, `"Rebuild T-Rex v4.1 STLs..."`).
  - `L79`: `513 × 133 × 224 mm · ~529 g PLA` → should be **`520 × 122 × 220 mm · ~611.3 g PLA`**.
  - `L138`: `83,202-Tri` → should be **`85,524-Tri`** (and base64 PNG at `L139` should be refreshed from current `outputs/trex_v4_walker/trex_v4_multi_angle_sheet.png`).
  - `L148`: `const PLATES = [...]` embeds stale `v4.1` plate metrics (e.g., `v4_04_chassis_core`: `130.4 g` / `[171, 82, 73]` vs live `v4.2.1` `189.1 g` / `[172, 80, 94]`; `v4_03_neck_pack`: `27.1 g` vs `31.7 g`; `v4_11_tail_segments`: `74.8 g` vs `84.3 g`).
- **`ring_studio/`:**
  - `app/generators/image_to_ring.py:L504, L515`: comment cites `513 mm` and `design_title` hardcodes `Intricate Walking Mechanical T-Rex v4.1`.
  - `outputs/session_state.json:L418–419, L528, L697–789` & `outputs/foundry_spec_sheet.{json,md}` & `outputs/{current_ring,current_ring_wax_prescaled,ring_trex_walking_mech_us9,tabs/walking-t-rex-mech-v4-1}.stl`: all frozen on `v4.1` (`83,202` tris, `512.88 mm`).
  - `outputs/dune_sandworm_ring*.stl`, `outputs/ring_sandworm_lattice_us{4,9,11}.stl`, `outputs/tabs/sandworm-master*.stl`, `ring_studio/dune_sandworm_ring*.stl`: **9/13 STLs `watertight=False`** on disk (`trimesh` live check).
- **`idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md`:**
  - `L8`, `L25`: cites `All 6 Catalog Designs` / `ALL 5 Coupons (~87.3 g)` — missing `#007` (`007_hoist_coupon_varABC.stl`, `18.7 g`, total 6 coupons `~109.7 g` with rebuilt `#003` coupon `19.4 g`).
  - `L32`: cites `#003` coupon as `102×30×12`, `~15.5 g`, needing separate key co-print — rebuilt `#003 v1.2` coupon is now `102×57.8×12 mm`, `19.4 g`, `4` comps **with built-in male dovetail plug**.

---

## 4. Prioritized Remediation Order (Read-Only Audit — No Audited Files Modified)
1. **Run Critic + DFM re-audits** for `#007 v1.0` (unblock `SPEC.md` Habit #3), `#006 v4.2.1`, `#001 v1.3`, `#003 v1.2`, and `#002 v1.2` in `critic_ralph/reviews/`.
2. **Sync central registries & HTML sidecars** (`designs/INDEX.md`, `TRACKER.md`, `designs/001..006*.md`, `DIGEST.md`, `ralph_part2_continuous/DIGEST.md`, `dashboard/index.html`, `dashboard/trex_v4_interactive_studio.html`, `CALIPER_AND_FIRST_PRINT_CARD.md`) to `7/7` designs, `49/49` active printable watertight STLs, `#006 v4.2.1` (`611.3 g`), `#001 v1.3` (`157.5 g` / `179.0 g`), `#003 v1.2` (`223.8 g`), `#002 v1.2` (`168.0 g`), and `#007 v1.0` (`94.5 g`).
3. **Fix `ralph_part3_self_improving/SPEC.md`** (replace `social_media_researcher` boilerplate with the 3D P1S studio spec via formal `self_improving_ralph.py` self-review without touching locked `SAFETY_RULES.md`) and align root `SPEC.md:L1` header to `v002`.
4. **Refresh `ring_studio/` exports & docs** (re-export `trex_walking_mech` from `v4.2.1`, fix `v4.1` strings, repair/archive the 9 non-watertight sandworm STLs, clean up the 91 dead `HEART_ANTHOLOGY.md` STL links and 4 macOS paths in `RING_BIBLE.md`).
5. **Sync `MEMORY.md` (root ↔ P2 ↔ P3) & archive `outputs/trex_v3_organic/`** so raw `outputs/` sweeps match `49/49` active printable watertight STLs cleanly.
