# T-Rex `v6.0` Lifelike Anatomy & Moving-Foot CAD Report (`trex_v6_lifelike_cad`)

- **Lane:** Producer (`worker_ralph/`) → Verification Findings (`ralph_part3_self_improving/findings/`)
- **Candidate Script:** [build_trex_v6_lifelike.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v6_lifelike.py)
- **Baselines Preserved Untouched:** [build_trex_v4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_walker.py) (`v4.3`), [build_trex_v4_4_walker.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_4_walker.py) (`v4.4/v4.5`), & [build_trex_v5_motorized.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v5_motorized.py) (`v5.0`)
- **Output Directory:** [outputs/trex_v6_lifelike/](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v6_lifelike) (`13` printable plates + `trex_v6_assembled_walker.stl` + `metrics.json`)
- **Tooling:** `product_studio/.venv/bin/python` (`trimesh` + `manifold3d`, `app/dfm_engine.py`, `app/physics_engine.py`)
- **Triple Crown Verdict:** **`PASS (DIGITAL)`** — **`0.0000 mm³`** pairwise collisions across all `33` shells × `7` gait phases (`3,696` pairs, **`0` hits**), **`0.0000 mm³`** across full `-18°..+22°` toe-hinge ROM sweep, **`3/3`** `Ø10.6 mm` neck Dupont wire bores raycast **`OPEN`**, **`20 / 20`** positive bipedal stability (polymer-only AND `+320.4 g` real RC/motor/LiPo/UBEC/Rx/bearing hardware), **`13 / 13`** watertight P1S plates (`<= 240 mm`, exact shell counts including `4/4` on `trex_v6_10_feet_pair.stl`, `0` floating shells, `0` sealed negative voids).
- **Overall Release Status:** **`DRAFT / READY FOR PHYSICAL PRINT GATE`** (NOT `SHIP` — no physical print logged in `idea-to-print/07_track/TRACKER.md` yet; `8/13` plates flag `oh45 > 12%` for tree supports on organic arches/sockets).

---

## 1. All 3 Signature Lifelike Anatomy & Moving-Foot Upgrades (+ All 5 `v5.0` Motor Bays Preserved)

| # | Upgrade | Part(s) | Exact Implemented Dimensions & Behavior | Verification |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Articulated Hinged Curling Toe-Pad Feet** | `trex_v6_10_feet_pair.stl` (`foot_hub_l/r` + `toe_rack_l/r`) | Split each foot into **2 watertight articulated parts** hinged on an **`M3` (`Ø3.4 mm`, `r=1.7`)** transverse pin at `(18.0, 0.0, 5.5)`:<br>• **`foot_hub_l/r`:** rearfoot/metatarsal pad, ankle clevis ears, **`+6.0 mm` medial balance pad**, `M3` clevis ears at `Y = ±8.8` (`4.8 mm` thick, inner gap **`12.8 mm`**), twin symmetric dorsal micro-band tendon hook lugs (`Ø2.4 mm` bores at `(11.5, ±8.8, 14.0)`).<br>• **`toe_rack_l/r`:** `12.0 mm` mating hinge tongue (**`0.4 mm/side`** running clearance), `3` sculpted curved digitigrade toes + claws (starting `d0=37.2 mm` forward of ear arc, `r=5.75 mm` outer ear clearance pockets), twin dorsal tendon lugs (`(28.0, ±8.8, 13.0)`), optional lateral active push-rod ear (`Ø2.2 mm` bore at `(28.0, ±16.2*fw, 14.5)`).<br>• **Gait-coupled `toe_curl_deg`:** smooth `+22°` push-off dorsiflexion / `-18°` swing curl gated by foot `air_mm` clearance above the stance sole so the stance foot stays `0.0°` flat on the floor (`4,161.5 mm²` single-support, `12,504.6 mm²` double-support). | **`4/4`** shells flat on bed (`100.0%` DFM, `oh45=2.60%`, `min_bed=821.0 mm²`), **`0.0000 mm³`** across `-18°..+22°` ROM |
| **2** | **Sleek `dino_kimchi`-Inspired Curved Neck Rib Hoops** | `trex_v6_03_neck_pack.stl` (`neck_0..2`) | Exact `v5.0` **`24.0 mm`** pin-to-pin clevis spacing (`±12.0 mm` bores) & **`Ø10.6 mm` (`r=5.3`)** Dupont wire bore at `(0, 0, -1.0)`. Sculpted tapered elliptical hoops (`31.0 → 26.2 mm` Y, `29.0 → 25.0 mm` Z, `11.4 mm` thick), angled internal arch ribs, dorsal neural crest arch, and carved side lightening windows (`r=2.6 mm`). | **`3/3`** watertight shells, **`3/3`** wire bores raycast **`OPEN`** (`5` rays, `r <= 4.6 mm`), **`0.0000 mm³`** collision |
| **3** | **Refined Anatomical Skull & Rounded Chest Shroud** | `trex_v6_01_skull_upper.stl` & `trex_v6_05_torso_ribs_L_R.stl` | **`skull_upper`:** preserved exact `MG90S` internal jaw servo cradle (`23.4 × 12.8 mm` pocket, `27.4 mm` ear pitch `Ø2.0 mm`) & `0.0000 mm³` jaw clearance; added stronger sculpted **lacrimal brow-ridge crests**, deeper binocular orbits, and crisper arched nasal crest.<br>**`torso_ribs_L_R`:** sleeker tapered rib struts (`r=3.5 → 3.3 mm`) + rounded front chest shroud framing the `MG996R` bay. | **`1/1`** & **`2/2`** watertight shells, `0` voids, **`0.0000 mm³`** collision |
| **+5** | **All 5 `v5.0` Real-Motor Bays Preserved** | `chassis_core`, `thigh_l/r`, `belly_tray` | Exact `DS3218MG` hip bays (`41.0 × 21.4 × 41.5 mm`, `49.6 × 10.0 mm` bores), `MG996R` front bay (`41.6 × 20.6 × 43.0 mm`, `48.8 × 10.0 mm` bores), open-bottom belly sump + `trex_v6_12_belly_tray.stl` (`100.0%` DFM), opposing `608ZZ` pockets (`Ø22.25 × 7.2 mm`), `25T` CNC horn bolt circle (`4× Ø3.2 mm` on `Ø14.0 mm` PCD), `MG90S` jaw cradle. | `chassis_core` **`1/1`** shell, **`0`** sealed negative voids |

*Issues caught & fixed during `v6.0` build & verification:*
1. `hump` scaling was applied after `center=(0, 0, rz-2.5)` in `build_v6_neck_segment`, floating `2` extra shells above the ring; scaling first fixed `neck_pack` to **`3/3`**.
2. `foot_hub` center dorsal tendon lug was clipped by the ankle relief pocket; replaced with **twin symmetric dorsal lugs on top of the toe-hinge ears** (`Y = ±8.8`) aligned with matching lugs on `toe_rack`, fixing `feet_pair` to **`4/4`**.
3. Initial `toe_rack` side toes overlapped the front edge of `foot_hub`'s hinge ears (`139.5 mm³`); moved `d0` forward to `37.2 mm` (`tlen=50.0` side toes) and added `r=5.75 mm` outer ear clearance pockets → **`0.0000 mm³`** across `-18°..+22°`.
4. Initial auto `toe_curl_deg` flexed toes downward during double-support handoff and dorsiflexed upward on the stance foot at `gp=0.10`/`0.60`; gating downward swing curl (`air_mm: 12 → 20 mm`) and upward push-off flex (`air_mm: 2 → 12 mm`) kept the stance foot flat (`0.0°`) → **`20 / 20` polymer AND `20 / 20` `+320.4 g` RC `STABLE`**.

---

## 2. Pairwise `manifold3d` Collision Audit (`33` Shells × `7` Gait Phases)

| Gait Phase | Body Pitch (°) | Body Roll (°) | Body Bob Z (mm) | `toe_curls` L/R (°) | Shells | Non-WT | Pairs | AABB Cands | Hits (`>1e-4 mm³`) | Overlap (`mm³`) |
| :---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| **`0.00`** | `-4.000` | `+11.744` | `+4.500` | `-18.0 / 0.0` | `33` | `0` | `528` | `39` | **`0`** | **`0.0000`** |
| **`0.15`** *(default)* | `-0.671` | `-0.000` | `-1.391` | `0.0 / 0.0` | `33` | `0` | `528` | `33` | **`0`** | **`0.0000`** |
| **`0.35`** | `-7.329` | `-11.955` | `-1.391` | `0.0 / -9.85` | `33` | `0` | `528` | `44` | **`0`** | **`0.0000`** |
| **`0.55`** | `-1.943` | `-10.940` | `+3.641` | `0.0 / -17.87` | `33` | `0` | `528` | `40` | **`0`** | **`0.0000`** |
| **`0.70`** | `-1.943` | `+7.886` | `-3.641` | `+21.86 / 0.0` | `33` | `0` | `528` | `38` | **`0`** | **`0.0000`** |
| **`0.75`** | `-4.000` | `+10.940` | `-4.500` | `+22.0 / 0.0` | `33` | `0` | `528` | `40` | **`0`** | **`0.0000`** |
| **`0.90`** | `-7.329` | `+12.000` | `+1.391` | `-16.04 / 0.0` | `33` | `0` | `528` | `41` | **`0`** | **`0.0000`** |

**7-Phase Total:** **`3,696`** pairs checked, **`0` hits**, **`0.0000 mm³`**.
**Toe-Hinge ROM Sweep (`foot_hub_l` vs `toe_rack_l`):** `-18.0°`, `-10.0°`, `0.0°`, `+10.0°`, `+22.0°` → ALL **`0.0000 mm³`**.
**Neck Dupont Wire Bore Raycast (`Ø10.6 mm`, `5` rays `r <= 4.6 mm`):** `neck_0` **`OPEN`**, `neck_1` **`OPEN`**, `neck_2` **`OPEN`**.

---

## 3. `physics_engine.py` Bipedal Stability — ALL `20 / 20` Gait Phases

*(Material: Bambu PLA Basic, `3` walls, `20%` infill. Hardware = **`320.4 g`**: `2× DS3218MG 60 g`, `MG996R 55 g`, `MG90S 13.4 g`, `2S 1500mAh LiPo 90 g`, `6V 8A UBEC + Lemon Rx 22 g`, `2× 608ZZ bearings 10 g` via `pos_mm` in `body_T`/`T_skull` + `bed_shift_mm`.)*

| Gait Phase | `toe_curls` L/R (°) | Polymer Margin (`mm`) | Polymer Tip (°) | Polymer Stable? | `+320.4 g` RC Margin (`mm`) | RC Tip (°) | RC Stable? | Support Area (`mm²`) |
| :---: | :---: | ---: | ---: | :---: | ---: | ---: | :---: | ---: |
| `0.00` | `-18.0 / +0.0` | `+15.40` | `+5.3°` | **`True`** | `+15.65` | `+5.4°` | **`True`** | `4,161.5` |
| `0.05` | `-17.9 / +0.0` | `+13.95` | `+4.9°` | **`True`** | `+13.97` | `+4.9°` | **`True`** | `4,161.6` |
| `0.10` | `-4.8 / +0.0` | `+7.02` | `+2.5°` | **`True`** | `+6.83` | `+2.4°` | **`True`** | `4,161.6` |
| `0.15` | `0.0 / 0.0` | `+38.93` | `+14.1°` | **`True`** | `+40.22` | `+14.6°` | **`True`** | `12,504.6` |
| `0.20` | `0.0 / +21.9` | `+1.75` | `+0.6°` | **`True`** | `+1.80` | `+0.6°` | **`True`** | `4,161.6` |
| `0.25` | `0.0 / +22.0` | `+10.66` | `+3.6°` | **`True`** | `+10.83` | `+3.7°` | **`True`** | `4,161.5` |
| `0.30` | `0.0 / -1.0` | `+13.72` | `+4.7°` | **`True`** | `+13.98` | `+4.8°` | **`True`** | `4,161.5` |
| `0.35` | `0.0 / -9.8` | `+15.22` | `+5.1°` | **`True`** | `+15.80` | `+5.4°` | **`True`** | `4,161.5` |
| `0.40` | `0.0 / -16.0` | `+15.43` | `+5.2°` | **`True`** | `+15.95` | `+5.4°` | **`True`** | `4,161.5` |
| `0.45` | `0.0 / -17.9` | `+15.64` | `+5.3°` | **`True`** | `+16.03` | `+5.5°` | **`True`** | `4,161.5` |
| `0.50` | `0.0 / -18.0` | `+15.60` | `+5.4°` | **`True`** | `+15.80` | `+5.5°` | **`True`** | `4,161.5` |
| `0.55` | `0.0 / -17.9` | `+14.16` | `+4.9°` | **`True`** | `+14.11` | `+4.9°` | **`True`** | `4,161.6` |
| `0.60` | `0.0 / -4.8` | `+7.23` | `+2.6°` | **`True`** | `+6.98` | `+2.5°` | **`True`** | `4,161.6` |
| `0.65` | `0.0 / 0.0` | `+38.80` | `+14.0°` | **`True`** | `+40.13` | `+14.6°` | **`True`** | `12,504.6` |
| `0.70` | `+21.9 / 0.0` | **`+1.55`** | **`+0.5°`** | **`True`** | **`+1.66`** | **`+0.6°`** | **`True`** | `4,161.6` |
| `0.75` | `+22.0 / 0.0` | `+10.46` | `+3.6°` | **`True`** | `+10.69` | `+3.7°` | **`True`** | `4,161.5` |
| `0.80` | `-1.0 / 0.0` | `+13.52` | `+4.6°` | **`True`** | `+13.84` | `+4.7°` | **`True`** | `4,161.5` |
| `0.85` | `-9.8 / 0.0` | `+15.01` | `+5.1°` | **`True`** | `+15.65` | `+5.3°` | **`True`** | `4,161.5` |
| `0.90` | `-16.0 / 0.0` | `+15.22` | `+5.2°` | **`True`** | `+15.81` | `+5.4°` | **`True`** | `4,161.5` |
| `0.95` | `-17.9 / 0.0` | `+15.44` | `+5.3°` | **`True`** | `+15.89` | `+5.5°` | **`True`** | `4,161.5` |

**Stability Total:** Polymer-only **`20 / 20`**, `+320.4 g` real motorized hardware **`20 / 20`**.

---

## 4. `dfm_engine.py` Audit — All `13 / 13` Printable P1S Plates

| Plate File | `overall_pass` | Score (%) | Watertight | `<= 240 mm` | Shells | Float / Voids | `min_bed` (`mm²`) | `oh > 45°` (%) | `oh > 60°` (%) | Mass (`g`) |
| :--- | :---: | ---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| `trex_v6_00_coupon_varABC.stl` | **`True`** | `100.0` | `True` | `True` | `1/1` | `0 / 0` | `3,456.0` | `0.76%` | `0.45%` | `17.3` |
| `trex_v6_01_skull_upper.stl` | `False` | `83.3` | `True` | `True` | `1/1` | `0 / 0` | `1,684.3` | `13.13%` | `8.12%` | `48.7` |
| `trex_v6_02_jaw_lower.stl` | `False` | `83.3` | `True` | `True` | `1/1` | `0 / 0` | `216.6` | `20.81%` | `13.60%` | `18.7` |
| `trex_v6_03_neck_pack.stl` | `False` | `83.3` | `True` | `True` | `3/3` | `0 / 0` | `102.1` | `15.48%` | `11.50%` | `42.5` |
| `trex_v6_04_chassis_core.stl` | `False` | `83.3` | `True` | `True` | `1/1` | **`0 / 0`** | `1,728.5` | `14.37%` | `13.85%` | `203.6` |
| `trex_v6_05_torso_ribs_L_R.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `329.8` | `14.91%` | `12.87%` | `83.3` |
| `trex_v6_06_forearms_pair.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `73.3` | `14.68%` | `10.93%` | `3.5` |
| `trex_v6_07_thighs_pair.stl` | `False` | `83.3` | `True` | `True` | `2/2` | `0 / 0` | `1,378.4` | `14.14%` | `14.09%` | `58.4` |
| `trex_v6_08_shins_linkages.stl` | `False` | `83.3` | `True` | `True` | `4/4` | `0 / 0` | `110.8` | `16.46%` | `16.29%` | `29.8` |
| `trex_v6_09_ankles_pair.stl` | **`True`** | `100.0` | `True` | `True` | `2/2` | `0 / 0` | `260.3` | `8.23%` | `6.32%` | `9.7` |
| `trex_v6_10_feet_pair.stl` | **`True`** | `100.0` | `True` | `True` | **`4/4`** | `0 / 0` | `821.0` | `2.60%` | `1.66%` | `40.9` |
| `trex_v6_11_tail_segments.stl` | **`True`** | `100.0` | `True` | `True` | `10/10` | `0 / 0` | `176.7` | `7.95%` | `6.72%` | `93.1` |
| `trex_v6_12_belly_tray.stl` | **`True`** | `100.0` | `True` | `True` | `1/1` | `0 / 0` | `6,339.3` | `0.67%` | `0.67%` | `37.3` |

- **Assembled showcase:** `87,658` tris, bbox `[645.9, 159.5, 230.6] mm`.
- **Total `dfm_engine` printed mass (PLA, 3 walls, 15% infill):** **`686.8 g`** (quick `metrics.json` estimate: `~586.6 g`).
- **Articulated Feet Plate (`trex_v6_10_feet_pair.stl`):** **`4/4` watertight shells**, `bed_flat_mm2 = 5,804.1 mm²` (`min_component_bed_mm2 = 821.0 mm²`), `100.0%` DFM score!

---

## 5. Mandatory Post-Loop Report
- **What I Need / Wish I Had:**
  - Physical test-print fit check on Bambu P1S of `trex_v6_10_feet_pair.stl` with `2× M3` transverse hinge pins + micro orthodontic/silicone return bands to confirm smooth `-18°..+22°` toe curl/return feel on carpet and hardwood.
  - Physical fit check of `trex_v6_03_neck_pack.stl` (Dupont plug pass-through) and `trex_v6_04_chassis_core.stl` + `trex_v6_12_belly_tray.stl` with real `DS3218MG`, `MG996R`, `MG90S`, `608ZZ`, `25T` CNC horn, and `2S 1500mAh LiPo` + `6V 8A UBEC`.
- **Anything Running Wrong or Out of Sync:**
  - Baselines `v4.3` (`build_trex_v4_walker.py`), `v4.4/v4.5` (`build_trex_v4_4_walker.py`), and `v5.0` (`build_trex_v5_motorized.py`) were all left untouched.
  - `designs/INDEX.md`, `BACKLOG.md`, `TRACKER.md`, and `critic_ralph/reviews/*` were intentionally NOT edited per task boundaries.
  - Independent Critic (`critic_ralph/`) and Website/Hub (`website_ralph/`) have not yet audited/synced `v6.0`.
