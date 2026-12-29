# Part 3 Self-Improving Ralph — Maintain Audit (`steady_otter_94`, `SPEC v001`, `critic_200_rules`)

- **Topic / Question:** `spec_hygiene_check` — Verify `.safety.lock` SHA-256 integrity, audit all design specs (`designs/001`–`007`), Critic reviews (`critic_ralph/reviews/`), and CAD scripts (`worker_ralph/cad/`) for zero stolen STLs / IP violations and zero false `SHIP`/`TESTED` claims, independently verify `v4.2.1` T-Rex (`outputs/trex_v4_walker/`) and `#007 RC Engine Hoist` (`outputs/007_rc_engine_hoist/`) meshes, and propose 2 concrete rules to graduate into `SPEC v002`.
- **Verdict:** `UPDATED`
- **Usefulness Score (0–5):** `5`
- **Good Finds (`hits`):** `8` (verified `.safety.lock` OK, zero stolen STLs/IP violations, zero false `SHIP`/`TESTED` claims across all 7 designs & 7 Critic reviews, 12/12 T-Rex `v4.2.1` exact shells + 9/9 raycast-proved drilled `±Z` tail clevis bores, and 3/3 `#007` hoist DFM pass — while uncovering 5 actionable hygiene & geometry catches: `ralph_part3_self_improving/SPEC.md` still on `social_media_researcher` boilerplate, `#007` missing from `INDEX.md`/`TRACKER.md`/`dashboard/index.html`, `#007` mast caster bore `Y=±50` colliding with outrigger pivot `Y=±44` + Orange/White co-packed on 1 plate, multi-part per-component bed-area masking on `v4_03_neck_pack` at `37.3 mm²/collar`, and version/mass drift across `designs/001`–`006` + `dashboard/index.html`).

---

## 1. Safety Lock & Governance Verification (`self_improving_ralph.py checkup`)

| Check | Result | Verified Evidence |
| :--- | :---: | :--- |
| `python3 self_improving_ralph.py checkup` | **PASS (`OK`)** | `Safety rules : OK (locked & intact)` · `SPEC v001` · `4` work rounds · `Avg usefulness: 4.75 / 5` · `Dry streak: 0` |
| `ralph_part3_self_improving/.safety.lock` SHA-256 | **INTACT** | `a3c9d74f8eeb106a10edeaffad81c49eec75d2b1f5ff2c2c8d558a3a26114f98` matches `sha256sum SAFETY_RULES.md` |
| Root `/home/antigravity/3d-design-p1s/.safety.lock` | **INTACT** | Identical SHA-256 `a3c9d74f8eeb106a10edeaffad81c49eec75d2b1f5ff2c2c8d558a3a26114f98` |
| **Hygiene Catch (`SPEC.md` Boilerplate Drift)** | **WARN** | `ralph_part3_self_improving/SPEC.md` (`SPEC v001`) still contains the unadapted `social_media_researcher` starter text (`peer_posts`, `real_questions`, `neighbor_industries`, `<30-minute post ideas`), while actual studio rounds use `cad_engineering`, `trimesh_dfm`, `critic_200_rules`, `caliper_checklist`, `reference_teardown` (and studio rules live in parent `/home/antigravity/3d-design-p1s/SPEC.md`). Must be unified in `SPEC v002` while keeping all 5 `[LOCKED:...]` lines intact. |

---

## 2. Full Repo Audit: IP/STL Provenance, Honest Print Status & Cross-Lane Sync (`#001`–`#007`)

### 2A. IP / Third-Party STL Audit — **PASS (`0` Violations)**
- **All 11 CAD scripts in `worker_ralph/cad/`** (`001`–`003`, `005`, `007`, `002_v12`, `trex` v1/v2/v3/v3.2/v4.2.1): **100% original procedural CAD** (`OpenSCAD` primitives + `trimesh`/`manifold3d`/`skimage` SDFs). Verified via `rg`:
  - `0` external `import("*.stl")` or `trimesh.load()` calls on third-party meshes.
  - `0` network downloads (`requests`/`urllib`/`curl`/`wget`).
  - `0` embossed brand logos or `text()` logo extrusions.
- **`ring_studio/` STLs (`#004`):** Cloned directly from the owner's own attached repo (`breadforthehumans/3d_ring_creator`). *Minor commercialization hygiene note:* legacy template files (`dune_sandworm_ring*.stl`) contain a franchise keyword in their filename; keep commercial `#004` listings strictly original/unbranded.
- **Nominal compatibility references only:** `#001` (`Spektrum DX8`) and `#003` (`Tech Deck`) use brand names solely in prose/filenames as fit-compatibility descriptors, with zero logos on geometry.

### 2B. False `SHIP` / `TESTED` Claims Audit — **PASS (`0` Violations)**
- Audited every occurrence of `SHIP`, `TESTED`, `PRINTED`, `VERIFIED_PRINT` across `designs/001`–`007`, `designs/INDEX.md`, `critic_ralph/reviews/001`–`007`, `idea-to-print/07_track/TRACKER.md`, `DIGEST.md`, and `dashboard/index.html`.
- **Result:** **Zero false `SHIP` or `TESTED` claims.** Every design (`#001`–`#007`) is honestly marked `UNTESTED` physically and capped at `REVISE` pending physical coupon prints logged in `TRACKER.md`.

### 2C. Per-Design Hygiene & Cross-Lane Sync Matrix (`#001`–`#007`)

| ID | Design Spec (`designs/`) | Critic Review (`critic_ralph/reviews/`) | CAD Script (`worker_ralph/cad/`) | `INDEX.md` / `TRACKER.md` | IP / Logos | Print Status | Hygiene / Sync Drift Found |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`001`** | `001_dx8_transmitter_stand.md` (`v1.0`, `02_cad`) | `001_..._critic.md` (`76.5/100` `v1.1`) | `001_dx8_transmitter_stand.scad` (`v1.2` header) | Synced (`76.5`, `04_test_print`) | Clean | `UNTESTED` | Spec stuck at `v1.0`/`02_cad`; Critic stops at `v1.1` (`344.7 g`), missing `v1.2` void/overhang audit (`66.5/100` in R3). |
| **`002`** | `002_rc_crawler_garage_kit.md` (`v1.0`, `01_idea`) | `002_..._critic.md` (`79.0/100` `v1.1`, 3 STLs) | `002_rc_crawler_garage_kit.scad` + `002_crawler_v12_accessories.py` | `INDEX` says `5 STLs (v1.2)`; `TRACKER` says `~123.4 g` | Clean | `UNTESTED` | Spec stuck at `v1.0`/`01_idea`; `v1.2` accessories (`shackles`, `jerry_can_rack`) not yet Critic-audited (`dashboard` still shows 3 STLs). |
| **`003`** | `003_techdeck_obstacle_pack.md` (`v1.0`, `01_idea`) | `003_..._critic.md` (`77.5/100` `v1.1`) | `003_techdeck_obstacle_pack.scad` (`v1.2` header) | Synced (`77.5`, `04_test_print`) | Clean | `UNTESTED` | Spec stuck at `v1.0`/`01_idea`; recommends `3w+5–8%` which R3 challenged as hollow/light (needs `5w+10%` + `v1.2` nose/dovetail fixes). |
| **`004`** | `004_parametric_sculpted_ring.md` (`v1.0`, `02_cad`) | `004_..._critic.md` (`72.5/100` `v1.0`) | `ring_studio/` (`breadforthehumans/3d_ring_creator`) | Synced (`72.5`, `02_cad`) | Clean* | `UNTESTED` | *Legacy template filename `dune_sandworm_ring*.stl` — keep commercial exports unbranded. Awaiting user US ring size. |
| **`005`** | `005_static_heli_rack.md` (`v1.0`, `01_idea`) | `005_..._critic.md` (`76.0/100` `v1.1`) | `005_static_heli_rack.scad` | Synced (`76.0`, `04_test_print`) | Clean | `UNTESTED` | Spec stuck at `v1.0`/`01_idea` (`~105 g`) while `TRACKER.md` & Critic report `~280.9 g` across 3 STLs. |
| **`006`** | `006_animatronic_trex_dx8.md` (`v1.0` + `v2.0`) | `006_..._critic.md` (R1–R6 through `v4.1`, `91.0/100`) | `build_trex_v4_walker.py` (`v4.2` / `v4.2.1` tail fix) | Both say `v4.1` (`~529.4 g`, `91.0`) | Clean | `UNTESTED` | Spec stops at `v2.0` (missing `v3.2`/`v4.1`/`v4.2.1`); live `v4.2.1` STLs sum to **`611.3 g`** (not `529.4 g`); `dashboard` still shows `v3.2` (`89.0`). |
| **`007`** | `007_rc_scale_engine_hoist.md` (`v1.0`, `04_test_print`) | `007_..._critic.md` (`84.5/100` `v1.0`, `UNTESTED`) | `007_rc_engine_hoist.py` (`v1.0`, 3 STLs) | **MISSING from BOTH!** | Clean | `UNTESTED` | **GAP:** Missing from `INDEX.md`, `TRACKER.md`, `dashboard/index.html`; Critic missed mast bore collision (`Y=±50/±44`) & mixed-color `boom_and_ram` plate. |

---

## 3. Live Independent `trimesh` Verification — T-Rex `v4.2.1` (`outputs/trex_v4_walker/`)

All **12/12** printable STLs were loaded directly from disk and audited independently (no blind trust in `metrics.json`):
- **Watertight & Void-Free:** **`12 / 12` `watertight=True`**, **`0`** negative-volume blind voids (`neg=0` on every plate).
- **Safe P1S Bed Margin (`<= 240 mm`):** **`12 / 12` PASS** (largest extent `203.5 mm` on `v4_03_neck_pack.stl`, leaving `>= 52.5 mm` inside `256 mm`).
- **Exact Connected Components:** **`12 / 12` PASS** (`actual_components == expected_components`; all 4 `v4.1` floating/shattered bugs in `v4_02`, `v4_03`, `v4_05`, `v4_07` are confirmed resolved!).
- **Flat Bed Contact (`>= 100 mm²` plate total) & Grounding:** **`12 / 12` PASS** (`111.8 – 5,682.7 mm²`; every single component across all 12 plates sits at `z_min = 0.000 mm`).
- **Blunted Tip Gate (`r_tip >= 0.55 mm`):** Confirmed in [`mk_claw_or_tooth`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py#L138-L177) (`r = max(0.55, ...)`, flat-plane end caps, `>= 0.90 mm` minor width on D-section teeth; zero `0.00 mm` cone apices).
- **Total Est. Filament (`v4.2.1`):** **`611.3 g`** across 12 plates (`1,296.55 cm³` total volume; `TRACKER.md` still lists stale `v4.1` `529.4 g`).

| Plate STL (`outputs/trex_v4_walker/`) | WT | Comp (`Act/Exp`) | Neg Voids | BBox (`mm`) | `z_min` | Plate Bed (`mm²`) | Min Comp Bed (`mm²`) | `>45°` / `>60°` Ov% | Notes |
| :--- | :-: | :-: | :-: | :--- | :-: | :-: | :-: | :-: | :--- |
| `trex_v4_00_coupon_varABC.stl` | ✅ | `1/1` | `0` | `96.0 × 36.0 × 18.0` | `0.000` | `3,456.0` | `3,456.0` | `0.76%` / `0.45%` | Still lacks tactile `1/2/3` notches |
| `trex_v4_01_skull_upper.stl` | ✅ | `1/1` | `0` | `115.24 × 68.75 × 46.92` | `0.000` | `1,465.1` | `1,465.1` | `14.55%` / `8.51%` | Flipped dorsal-down, teeth UP |
| `trex_v4_02_jaw_lower.stl` | ✅ | `1/1` | `0` | `98.39 × 67.38 × 24.99` | `0.000` | `287.9` | `287.9` | `20.91%` / `12.08%` | Crossbar welds MG90S horn cleanly |
| `trex_v4_03_neck_pack.stl` | ✅ | `3/3` | `0` | `203.5 × 64.0 × 29.6` | `0.000` | `111.8` | **`37.3`** ⚠️ | `17.45%` / `17.28%` | **Catch:** 3 collars × `37.3 mm²` masks low per-part bed area (`ceil85 = 5,224 mm²` → needs brim or deeper flat land!) |
| `trex_v4_04_chassis_core.stl` | ✅ | `1/1` | `0` | `172.0 × 80.0 × 94.0` | `0.000` | `4,032.0` | `4,032.0` | `16.75%` / `16.59%` | Internal servo/LiPo bay ceilings |
| `trex_v4_05_torso_ribs_L_R.stl` | ✅ | `2/2` | `0` | `136.14 × 190.01 × 63.85` | `0.000` | `1,165.3` | `121.3` | `18.70%` / `10.77%` | **Note:** L/R asymmetric (`1,044.0` vs `121.3 mm²`; L carries spine beam) |
| `trex_v4_06_forearms_pair.stl` | ✅ | `2/2` | `0` | `88.38 × 26.7 × 13.31` | `0.000` | `146.6` | `73.3` ⚠️ | `14.68%` / `10.93%` | `<100 mm²` per individual arm (recommend brim) |
| `trex_v4_07_thighs_pair.stl` | ✅ | `2/2` | `0` | `144.22 × 85.5 × 38.86` | `0.000` | `2,799.5` | `1,399.8` | `14.06%` / `14.01%` | Through-bore & mirror orientation fixed |
| `trex_v4_08_shins_linkages.stl` | ✅ | `4/4` | `0` | `194.0 × 83.73 × 23.78` | `0.000` | `1,904.3` | `144.8` | `14.93%` / `14.70%` | Both L/R shins & rods flat on bed |
| `trex_v4_09_ankles_pair.stl` | ✅ | `2/2` | `0` | `98.4 × 47.95 × 27.13` | `0.000` | `135.9` | `67.9` ⚠️ | `16.86%` / `11.45%` | `<100 mm²` per individual ankle (recommend brim) |
| `trex_v4_10_feet_pair.stl` | ✅ | `2/2` | `0` | `192.65 × 51.97 × 27.08` | `0.000` | `5,682.7` | `2,841.4` | `1.51%` / `0.84%` | Rock-solid flat soles (`ceil85 = 0.0 mm²`) |
| `trex_v4_11_tail_segments.stl` | ✅ | `10/10` | `0` | `187.27 × 123.09 × 41.7` | `0.000` | `5,156.9` | `170.5` | `7.76%` / `6.50%` | **9/9 rear `±Z` clevis bores verified!** (see §3A) |

### 3A. Raycast Proof of Drilled M3 Bores in `trex_v4_11_tail_segments.stl` Rear `±Z` Clevis Ears
Because `pack_row` applies `rot_x_pos` (`+90°` about X), each tail segment's local `±Z` rear clevis ears map to plate `∓Y` ears with M3 yaw bores running along the plate Y-axis. Pure-NumPy Möller–Trumbore raycasting along `+Y` across all 10 sorted components proves **9/9 non-tip segments (`Seg 0–8`) have open drilled double-shear M3 through-bores** (center ray = `0` hits; all 4 radial wall probes at `±2.6 mm` = `4` hits = entry & exit of BOTH upper and lower ears; inscribed clear bore = **`Ø3.17 mm`** matching the 14-gon inscribed circle of nominal `r=1.65 mm`/`Ø3.30 mm` `M3` cutter):

| Tail Seg | Vol (`cm³`) | Rear `±Z` Ears Ray Hits `[ctr, +X, -X, +Z, -Z]` | Rear Bore Clear Ø | Ear 1 / Gap / Ear 2 (`mm`) | Front Tongue Ray Hits & Clear Ø | Status |
| :-: | :-: | :---: | :-: | :---: | :---: | :-: |
| `Seg 0` | `45.10` | `[0, 4, 4, 4, 4]` | `3.17 mm` | `5.88` / `14.10` / `5.88` | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ DRILLED |
| `Seg 1` | `36.36` | `[0, 4, 4, 4, 4]` | `3.17 mm` | `5.46` / `14.10` / `5.46` | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ DRILLED |
| `Seg 2` | `28.74` | `[0, 4, 4, 4, 4]` | `3.17 mm` | `5.03` / `14.10` / `5.04` | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ DRILLED |
| `Seg 3` | `22.17` | `[0, 4, 4, 4, 4]` | `3.17 mm` | `4.58` / `12.99` / `4.59` | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ DRILLED |
| `Seg 4` | `16.46` | `[0, 4, 4, 4, 4]` | `3.17 mm` | `4.13` / `11.55` / `4.13` | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ DRILLED |
| `Seg 5` | `11.69` | `[0, 4, 4, 4, 4]` | `3.17 mm` | `3.65` / `10.02` / `3.65` | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ DRILLED |
| `Seg 6` | `7.84` | `[0, 4, 4, 4, 4]` | `3.17 mm` | `3.20` / `8.38` / `3.20` | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ DRILLED |
| `Seg 7` | `5.46` | `[0, 4, 4, 4, 4]` | `3.17 mm` | `3.20` / `6.54` / `3.20` | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ DRILLED |
| `Seg 8` | `3.45` | `[0, 4, 4, 4, 4]` | `3.17 mm` | `3.20` / `6.20` / `3.20` | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ DRILLED |
| `Seg 9` *(tip)* | `1.54` | *(no rear clevis — expected)* | — | — | `[0, 2, 2, 2, 2]` · `3.17 mm` | ✅ PASS |

---

## 4. Live Independent `trimesh` Verification — `#007 RC Engine Hoist` (`outputs/007_rc_engine_hoist/`)

All **3/3** plates (`14/14` total components) independently verified from disk:
- **Watertight & Void-Free:** **`3 / 3` `watertight=True`**, `0` negative-volume voids (`neg=0`).
- **Safe `<= 240 mm`:** **`3 / 3` PASS** (note `007_hoist_boom_and_ram.stl` X-bbox = `239.0 mm`, only `1.0 mm` under the `240 mm` gate).
- **Exact Shells:** **`3 / 3` PASS** (`2/2`, `3/3`, `9/9` — all `14/14` components watertight & `z_min = 0.000 mm`).
- **Bed Contact `>= 150 mm²`:** **`3 / 3` PASS** (`2,541.3`, `8,245.1`, `4,707.0 mm²`; `13/14` individual components `>= 166.1 mm²`, while the `10×10 mm` male coupon plug has `100.0 mm²` = 100% of its footprint).
- **Low Overhangs:** **`3 / 3` PASS** (`0.00%`, `1.83%`, `7.24%` >45° / `5.91%` >60° — internal `10.6 mm` jib channel & `Ø8.6 mm` ram bore crowns bridge cleanly on P1S).

| Plate STL (`outputs/007_rc_engine_hoist/`) | WT | Comp (`Act/Exp`) | BBox (`mm`) | `z_min` | Plate Bed (`mm²`) | Min Comp Bed (`mm²`) | `>45°` / `>60°` Ov% | Est. Mass |
| :--- | :-: | :-: | :--- | :-: | :-: | :-: | :-: | :-: |
| `007_hoist_coupon_varABC.stl` | ✅ | `2/2` | `78.0 × 51.0 × 18.0` | `0.000` | `2,541.3` | `100.0` *(10×10 plug)* | `0.00%` / `0.00%` | `18.7 g` |
| `007_hoist_frame_and_legs.stl` | ✅ | `3/3` | `158.0 × 164.0 × 12.0` | `0.000` | `8,245.1` | `1,957.1` | `1.83%` / `1.83%` | `49.6 g` |
| `007_hoist_boom_and_ram.stl` | ✅ | `9/9` | `239.0 × 121.45 × 16.0` | `0.000` | `4,707.0` | `166.1` | `7.24%` / `5.91%` | `26.2 g` |

### 4A. Actionable Engineering Catches on `#007` (Hand Off to `hoist_007_dfm_check`)
1. **Intersecting M3 Bores in `build_mast_frame()` ([`007_rc_engine_hoist.py#L108-L112`](file:///home/antigravity/3d-design-p1s/worker_ralph/cad/007_rc_engine_hoist.py#L108-L112)):** The rear caster mounting bore (`center=(8, ±50, 6)`, `axis="y"`, `h=24.0` → spans `Y∈[38, 62]`) **passes directly through** the vertical outrigger folding pivot bore (`center=(8, ±44, 6)`, `axis="z"`, `r=1.75`) at `(X=8, Y=±44, Z=6)`. Two M3 fasteners cannot physically share that point — shorten the caster hole to `h=10` centered at `Y=±53` (or offset caster boss in `-X`).
2. **Mixed-Color Plate + Tight X-Margin (`007_hoist_boom_and_ram.stl`):** Combines `PLA Orange` (`outer_boom`, `ram_cyl`) and `PLA White` (`inner_jib`, `piston`, `hook`, `4× wheels`) on one `239.0 mm`-wide STL (`1.0 mm` from `240 mm`), forcing layer-by-layer AMS swaps or manual Bambu Studio splitting. Split into 2 monochrome plates (`<= 160 mm` each) in `v1.1`.
3. **Missing Registry / Tracker / Dashboard Entries:** Add `#007` (`84.5/100`, `UNTESTED`) to `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html`, and update `critic_ralph/reviews/007_rc_scale_engine_hoist_critic.md` to reflect the mast bore collision & mixed-color plate.

---

## 5. Two Concrete Rules Proposed to Graduate into `SPEC v002`

> Both rules preserve all 5 `[LOCKED:...]` lines in `SAFETY_RULES.md` verbatim and directly prevent the repeat failure modes surfaced across Rounds 1–5 (`v4.1` floating shells/blind voids, `0.00 mm` cone tips, masked per-component bed contact, `#007` bore collision, and un-synced registry/spec drift).

1. **Rule 1 — `[GATE:CAD_DFM_ASSERT]` (Mandatory Programmatic DFM Gate on Every CAD Export Script):**
   - Every CAD build script in `worker_ralph/cad/` must execute and assert (failing non-zero on violation) the following **6 quantitative invariants** before writing `metrics.json`:
     1. `watertight == True` AND `neg_volume_components == 0` (blocks blind internal voids like `#001 v1.2` and `v4.1` `v4_07`).
     2. `actual_components == expected_components` (blocks floating debris & shattered shells like `v4.1` `v4_02/03/05`).
     3. `max(bbox_mm) <= 240.0` (preferred `<= 230.0 mm` for brim/purge margin) AND per-component `z_min <= 0.25 mm`.
     4. `plate_bed_flat_mm2 >= 100.0` AND `min_component_bed_flat_mm2 >= 50.0` (eliminates multi-part masking like `v4_03_neck_pack` `3 × 37.3 = 111.8 mm²`; any part `< 100 mm²` auto-flags `brim_required: true`).
     5. Minimum tip radius `r_tip >= 0.55 mm` (`>= 0.90 mm` minor width) on all teeth, claws, and needles for the stock `0.4 mm` stainless nozzle (zero `0.00 mm` cone apices).
     6. Overhang `%` (`>45°` & `>60°`) logged per plate + bore-clearance raycast check on articulated clevis/pivot holes (catches missing/blocked bores and intersecting orthogonal holes like `#007` `Y=±44/±50`).

2. **Rule 2 — `[GATE:REGISTRY_AND_SPEC_SYNC]` (Atomic Cross-Lane Sync & Living-Spec Hygiene Gate):**
   - No new design (`#007+`) or major CAD revision (`vX.Y`) may be marked done until a single hygiene check confirms all 4 tracking surfaces are synchronized:
     1. `designs/NNN_<slug>.md` matches the active CAD version, `Stage`, and exact `metrics.json` gram totals (zero stale `01_idea` headers or outdated masses).
     2. `designs/INDEX.md`, `idea-to-print/07_track/TRACKER.md`, and `dashboard/index.html` list every design (including `#007`) with matching version/grams and honest `UNTESTED` status (zero `SHIP`/`TESTED` claims without physical print logs).
     3. A matching honest Critic audit exists in `critic_ralph/reviews/NNN_<slug>_critic.md` synced to the latest CAD revision (zero stale scores lagging behind `v1.2`/`v4.2.1` CAD).
     4. `ralph_part3_self_improving/SPEC.md` replaces the leftover `social_media_researcher` boilerplate with the studio's real 3D P1S approaches (`cad_engineering`, `trimesh_dfm`, `critic_200_rules`, `caliper_checklist`, `reference_teardown`) while leaving all 5 `[LOCKED:...]` rules untouched.

---

## Friction Encountered
- `rtree` is not installed in the VM Python environment (`trimesh.ray` and `trimesh.path.polygons_full` raise `ModuleNotFoundError: No module named 'rtree'`), so raycast verification of `trex_v4_11_tail_segments.stl` rear `±Z` clevis bores was executed via a pure-NumPy Möller–Trumbore ray-triangle intersector (zero external deps, exact results).
- `ralph_part3_self_improving/SPEC.md` still contained the unadapted `social_media_researcher` template while parent `/home/antigravity/3d-design-p1s/SPEC.md` held the studio's 3D P1S rules; both were audited and flagged for unification in `SPEC v002`.
