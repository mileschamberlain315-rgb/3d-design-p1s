# Independent Critic Audit — `#006 Adult Apex T-Rex v17.0`, `#010 Utahraptor ostrommaysi v1.0`, & `#011 Allosaurus fragilis v1.0`

- **Critic Lane:** `critic_ralph/` (Independent Critic — strictly read-only on `worker_ralph/`, `designs/`, `product_studio/`)
- **Audited Editions:**
  1. **`#006 Adult Apex T-Rex v17.0`** — [build_trex_v17_0_intellisaurus_neck.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v17_0_intellisaurus_neck.py), [trex_v17_0_manifest.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v17_0_intellisaurus_neck/trex_v17_0_manifest.json), [trex_v17_0_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v17_0_intellisaurus_neck/trex_v17_0_preview.png)
  2. **`#010 Utahraptor ostrommaysi v1.0`** — [build_utahraptor_v1_0.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_utahraptor_v1_0.py), [metrics.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/utahraptor_v1_0/metrics.json), [utahraptor_v1_0_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/utahraptor_v1_0/utahraptor_v1_0_preview.png)
  3. **`#011 Allosaurus fragilis v1.0`** — [build_allosaurus_v1_0.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_allosaurus_v1_0.py), [metrics.json](file:///Users/mileschamberlain/3d-design-p1s/outputs/allosaurus_v1_0/metrics.json), [allosaurus_v1_0_preview.png](file:///Users/mileschamberlain/3d-design-p1s/outputs/allosaurus_v1_0/allosaurus_v1_0_preview.png)
- **Independent Verification Engine:** Live `manifold3d` (`trimesh.boolean.intersection(..., engine="manifold")`) + reloaded `.stl` & `.3mf` DFM audit (`audit_p1s_dfm`) + 9-corner `±22° Yaw × ±15°/16° Pitch` rigid SVD length & closure audit (both static AND combined with Walk body roll!) + swept rotary horn & insertion checks + 20-phase Walk/Run physics stability (`analyze_mesh_physics`) + visual anatomy inspection
- **Physical Print Status (All 3 Editions):** **`UNTESTED — physical print required`** (Zero `SHIP` verdicts awarded; mandatory `-10.0 pts` untested deduction retained on all three editions per [CRITIQUE_RULES.md](file:///Users/mileschamberlain/3d-design-p1s/rules/CRITIQUE_RULES.md))

---

## Executive Scoreboard & Verdicts

| Edition | Score | Physical Status | Verdict | P0 | P1 | P2 | Key Takeaway |
| :--- | :---: | :---: | :---: | :-: | :-: | :-: | :--- |
| **`#006 Adult Apex T-Rex v17.0`** | **`89.5 / 100.0`** | `UNTESTED` | **`READY_FOR_TEST_PRINT (UNTESTED)`** | **0** | **0** | **1** | Best CAD flagship yet: `15/15` plates `100%` DFM, `0.000000 mm` SVD drift on BOTH pushrods & head tie-bars, `59.44°` peak horn angle (inside `±60°`!), `±82°` swept horn clearance (`0.000000 mm³`), seamless `+22%` muscular neck & museum-grade boxy skull, `20/20` Walk/Run stability. |
| **`#010 Utahraptor ostrommaysi v1.0`** | **`86.5 / 100.0`** | `UNTESTED` | **`REVISE (UNTESTED)`** | **0** | **1** | **1** | Iconic dromaeosaurid silhouette, `9/9` plates `100%` DFM (`≤220 mm`), `+10.671 mm` raised Digit II sickle claw, `20/20` Walk/Run stability, `0.000000 mm` SVD drift — **BUT** `jaw_mg90s` pocket blows through the sleek dorsal skull roof (`-1.40 mm` skylight) & rear occipital edge (`-1.83 mm`, P1-1), and peak neck horn reaches `77.73°` (P2-1). |
| **`#011 Allosaurus fragilis v1.0`** | **`87.5 / 100.0`** | `UNTESTED` | **`READY_FOR_TEST_PRINT (UNTESTED)`** | **0** | **0** | **2** | Unmistakable Jurassic predator: `+10.13 mm` paired lacrimal brow horns, `48°` wide-gape hatchet jaw (`0.000000 mm³`), `+3.11 mm` closed dorsal roof over `jaw_mg90s`, tightest COM balance (`+7.31 mm`), `9/9` plates `100%` DFM (`≤220 mm`), `20/20` RC Walk/Run stability. Minor P2s: `79.23°` peak neck horn (P2-1) and `-0.16 mm` bare-PLA Run graze at `D=0.56` (P2-2). |

---

## 1. `#006 Adult Apex T-Rex v17.0` — **`89.5 / 100.0`** (`READY_FOR_TEST_PRINT (UNTESTED)`)

### Independent Verification Matrix
| Audit Check | Independent Result | Status |
| :--- | :--- | :---: |
| **Reloaded Plates (`.stl` + `.3mf`)** | **`15/15 PASS`** @ `100.0%` DFM; all watertight, all valid `.3mf` zips (`[Content_Types].xml` + `.model`), exact component counts, `0` floating parts, `0` sealed voids, all `≤ 240 mm`, max `OH45 = 7.53%`, `859.37 g` PLA (`0.0000 g` mass drift vs manifest), `50.32 h` P1S | **PASS** |
| **Reloaded Plate 09 Linkages** | `17/17` components; `neck_pushrod_l/r` = **`65.6174 mm`** overall (`58.8174 mm` c2c, 2/2 exact); `head_tiebar_l/r` = **`73.8042 mm`** overall (`67.4042 mm` c2c, 2/2 exact) | **PASS** |
| **All 6 Real Servos + Ears (`Gate 2C`)** | `2× DS3218MG` hips + `2× SPT4412LV` bilateral neck + `1× MG996R` tail + `1× MG90S` jaw: **`0.000000 mm³`** (`0` hits) across `chassis_core`, `neck_gimbal_yoke`, `neck_thrust_strap`, `rib_l/r`, mounted `belly_tray`, and `skull` | **PASS** |
| **Swept Neck Horns & Insertion (`Gate 2D`)** | 9-corner peak solved horn angle = **`59.44°`** (cleanly inside nominal `±60°` RC servo travel!). Swept horns clear **`0.000000 mm³`** at `±55°`, `±65°`, `±75°`, AND **`±82°`** (v16.1's `±75°..±82°` over-travel graze is eliminated!). Lateral `±Y` insertion (`0..70 mm`): **`0.000000 mm³`** | **PASS** |
| **Gate 2B LiPo Fit & Walls** | `69 × 35 × 18 mm` LiPo: **`0.000000 mm³`** vs chassis & belly tray. L/R neck central spine = **`8.50 mm`**, skull roof above `jaw_mg90s` = **`23.57 mm`** (all `≥ 2.0 mm`) | **PASS** |
| **9-Corner `±22° Yaw × ±16° Pitch` SVD & Collisions** | SVD drift: `neck_pushrod_l/r = 0.000000 mm`, `head_tiebar_l/r = 0.000000 mm`; rigid closure error = **`0.000000 mm`** (static AND with `±5°` Walk roll!); `manifold3d` collisions (28 pairs × 9 corners + jaw `0°/38°` + tail `±20°`) = **`0` hits (`0.000000 mm³`)**; head gaze pitch `[-2.39°, +14.19°]`, yaw `[-23.32°, +23.32°]` | **PASS** |
| **COM Balance, Stability, X-Surge, Lift & Toe Curl** | Mass-Moment `mean(COM_x - hip_x)` = **`+12.65 mm`** Walk / **`+12.69 mm`** Run (`max |offset| = 13.42 mm ≤ 18.0 mm`, Gate 5B static `+11.89 mm`); Walk **`20/20`** bare & **`20/20`** RC (`+15.46 mm`); Run **`20/20`** bare & **`20/20`** RC (`+8.74 mm`); X-surge = **`0.000000 mm`**; Lift = **`43.64 mm`** Walk / **`48.08 mm`** Run (`D=0.54`, `40.63 mm` at default `D=0.65`); Foot pitch `[-12°, +45°]`, Toe curl `[-42°, +42°]` Walk / `[-44°, +44°]` Run | **PASS** |
| **Visual Anatomy (`trex_v17_0_preview.png`)** | `747.3 × 161.4 × 262.6 mm`: dramatic visual upgrade — thick `+22%` overlapping muscular cervical collars flow seamlessly into the dorsal torso shoulder cowl (zero exposed neck gap!), deep broad boxy adult *T. rex* cranium with blunt snout, Sue/Stan lacrimal brow horns, binocular eye sockets, deep curved mandible, and crisp gold pushrods + emerald tie-bars | **PASS** |

### Findings (`#006 Adult Apex T-Rex v17.0`)
- **P0 Blockers:** None (`0`).
- **P1 Defects:** None (`0`).
- **P2 Minor Polish (`-0.5 pt`):**
  1. **P2-1 — Stale Inherited `bilateral_2axis_neck_gimbal` Sub-Block in `trex_v17_0_manifest.json`:** `drivetrain_status.bilateral_2axis_neck_gimbal` (inherited from `DRIVETRAIN_BENCH_STATUS_V16_0`) still reports `"pushrod_length_mm": 59.0304` and `"pitch_range_deg": [-18.0, 18.0]`, whereas the actual v17.0 geometry (`nested_2stage_intellisaurus_neck` and reloaded Plate 09 STL) uses **`58.8174 mm`** c2c (`65.6174 mm` overall) and **`[-16.0, 16.0]`**. Sync that inherited block so downstream consumers don't read the stale v16.0 pushrod length.

### Hard-20 Gate (`#006 v17.0`)
- **20 Don'ts:** `0` critical fails (`DN-01`..`DN-20` clear; `UNTESTED` honestly retained per `DN-19`).
- **20 Do's:** `19/20` complete in CAD (`trex_v17_0_00_coupon_varABC.stl/.3mf` exported); `DO-09` awaits physical P1S print.

---

## 2. `#010 Utahraptor ostrommaysi v1.0` — **`86.5 / 100.0`** (`REVISE (UNTESTED)`)

### Independent Verification Matrix
| Audit Check | Independent Result | Status |
| :--- | :--- | :---: |
| **Reloaded Plates (`.stl` + `.3mf`)** | **`9/9 PASS`** @ `100.0%` DFM; all watertight, all valid `.3mf` zips, exact component counts (`15/15` on Plate 06), `0` floating parts, `0` sealed voids, ALL **`≤ 220 mm`**, max `OH45 = 7.99%`, `296.29 g` PLA (`0.0000 g` mass drift), `17.96 h` P1S | **PASS** |
| **All 6 Real Servos + Ears (`Gate 2C`)** | `2× MG92B` hips + `2× MG90S` neck + `1× MG90S` tail + `1× MG90S` jaw + `Rx/UBEC`: **`0.000000 mm³`** (`0` hits) across chassis, yoke, strap, clamshells, mounted belly tray, and skull (`jaw_mg90s` vs `neck_4` at `P+15°` = `0.000000 mm³`) | **PASS** |
| **Swept Horns, Insertion (`Gate 2D`) & LiPo (`Gate 2B`)** | Swept neck horns clear **`0.000000 mm³`** at `±60°`, `±78°`, `±85°`, AND **`±90°`**. Both `+Z` and `±Y` insertion (`0..50 mm`) = **`0.000000 mm³`**. `55×30×12.5 mm` LiPo = **`0.000000 mm³`** vs chassis & belly tray | **PASS** |
| **Wall Thicknesses (`≥ 1.2 mm` / `≥ 2.0 mm`)** | Chassis partitions pass (`L/R neck spine = 3.00 mm` envelope / `2.2 mm` cutters, `hip-to-LiPo floor = 2.0 mm`, `Rx-to-neck septum = 7.1 mm`). **HOWEVER**, `01_skull_upper` dorsal roof directly over `jaw_mg90s` (`Z_top = 31.75 mm`) peaks at **`Z = 30.35 mm` (`-1.40 mm` open blowout)** and rear mounting ear (`X = -20.25 mm`) extends **`1.83 mm` behind** the occipital wall (`X_min = -18.42 mm`) — **see P1-1** | **P1 FAIL** |
| **9-Corner `±22° Yaw × ±15° Pitch` SVD & Collisions** | SVD drift: `neck_pushrod_l/r = 0.000000 mm`; rigid closure error = **`0.000000 mm`** (static AND with `±4.5°` Walk roll!); `manifold3d` collisions across all 9 corners + jaw `0°/40°` + tail `±20°` = **`0` hits (`0.000000 mm³`)**. Peak solved neck horn angle = **`77.73°`** static / **`77.84°`** with roll — **see P2-1** | **PASS (P2)** |
| **COM Balance, Stability, X-Surge, Lift & Toe Curl** | `mean(COM_x - hip_x)` = **`+11.48 mm`** Walk / **`+11.53 mm`** Run (`max |offset| = 12.11 mm`); Walk **`20/20`** bare & **`20/20`** RC (`+10.61 mm`); Run **`20/20`** bare & **`20/20`** RC (`+4.32 mm`); X-surge = **`0.000000 mm`**; Lift = **`31.71 mm`** Walk / **`36.37 mm`** Run; Foot pitch `[-12°, +45°]`, Toe curl `[-42°, +42°]` Walk / `[-42°, +41.8°]` Run | **PASS** |
| **Signature Anatomy (`utahraptor_v1_0_preview.png`)** | `547.0 × 115.7 × 187.0 mm`: unmistakably *Utahraptor* — sleek elongated dromaeosaurid skull with large antorbital/orbital fenestrae, 5-segment agile S-neck, `2.4×` longer 3-clawed gold grasping arms, long 10-segment rod-tail, and **independently verified `+10.671 mm` L/R raised Digit II sickle claw clearance** (`≥ +8.0 mm` target!) clearly hovering off the floor in both flat stance & 45° heel-off | **PASS** |

### Findings (`#010 Utahraptor ostrommaysi v1.0`)
- **P0 Blockers:** None (`0`).
- **P1 Defects (`-2.5 pts`):**
  1. **P1-1 (`-2.5 pts`) — `jaw_mg90s` Cranium Pocket Blows Out Dorsal Skull Roof (`-1.40 mm`) & Rear Occipital Edge (`-1.83 mm`):** In [build_utahraptor_v1_0.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_utahraptor_v1_0.py#L565-L580), the `29.5 mm`-tall unshrunk `MG90S` pocket (`Z ∈ [2.75, 32.25]`) cuts straight through the top of the sleek low-profile dromaeosaurid skull (`Z_max = 30.35 mm` over the jaw XY footprint), leaving `0.0 mm` dorsal roof thickness and an open rectangular skylight where the `MG90S` cap (`Z = 31.75 mm`) protrudes `+1.40 mm`, while the rear mounting ear (`X = -20.25 mm`) overhangs `1.83 mm` behind the rear skull boundary (`X = -18.42 mm`, leaving the rear ear screw boss floating/unengaged). Shift `JAW_MG90S_SCALED_CENTER_UR` forward (`-4.0 -> -1.0 mm`) and lower `jz`/`ez` by `~2.0 mm` (or raise `cranium_boss` into a sleek tapered parietal crest to `Z = +34.0 mm`) so `jaw_mg90s` sits inside a closed `≥ 1.8 mm` dorsal roof with both M2 ear screw bosses fully supported in solid PLA.
- **P2 Minor Polish (`-1.0 pt`):**
  1. **P2-1 (`-1.0 pt`) — `77.73°` Peak Solved Neck Horn Angle at `Y-22°/P+15°`:** Rigid closure is `0.000000 mm` (even with `±4.5°` Walk roll) and swept horns clear `0.000000 mm³` up to `±90°`, so there is zero mechanical toggle or interference; however, `77.73°` exceeds nominal `±60°` standard RC servo travel and requires `±80°` EPA on the Spektrum DX8. Slightly increasing `NECK_SERVO_HORN_R_M1` (or documenting `±80°` DX8 EPA explicitly) avoids bench stall risk.

### Hard-20 Gate (`#010 Utahraptor v1.0`)
- **20 Don'ts:** `1` minor wall-thickness fail (`DN-02` on skull dorsal roof above `jaw_mg90s` — P1-1 above; all chassis/limb walls pass `≥ 2.0 mm`).
- **20 Do's:** `18/20` complete in CAD (`DO-02` skull roof P1-1; `DO-09` coupon `utahraptor_v1_0_00_coupon_varABC.stl/.3mf` awaits physical P1S print).

---

## 3. `#011 Allosaurus fragilis v1.0` — **`87.5 / 100.0`** (`READY_FOR_TEST_PRINT (UNTESTED)`)

### Independent Verification Matrix
| Audit Check | Independent Result | Status |
| :--- | :--- | :---: |
| **Reloaded Plates (`.stl` + `.3mf`)** | **`9/9 PASS`** @ `100.0%` DFM; all watertight, all valid `.3mf` zips, exact component counts (`15/15` on Plate 06), `0` floating parts, `0` sealed voids, ALL **`≤ 220 mm`**, max `OH45 = 6.83%`, `315.75 g` PLA (`0.0000 g` mass drift), `19.06 h` P1S | **PASS** |
| **All 6 Real Servos + Ears (`Gate 2C`)** | `2× MG92B` hips + `2× MG90S` neck + `1× MG90S` tail + `1× MG90S` jaw + `Rx/UBEC`: **`0.000000 mm³`** (`0` hits) across chassis, yoke, strap, clamshells, mounted belly tray, and skull | **PASS** |
| **Swept Horns, Insertion (`Gate 2D`) & LiPo (`Gate 2B`)** | Swept neck horns clear **`0.000000 mm³`** at `±60°`, `±78°`, `±85°`, AND **`±90°`**. Both `+Z` and `±Y` insertion (`0..50 mm`) = **`0.000000 mm³`**. `55×30×12.5 mm` LiPo = **`0.000000 mm³`** vs chassis & belly tray | **PASS** |
| **Wall Thicknesses (`≥ 1.2 mm` / `≥ 2.0 mm`)** | L/R neck spine = **`3.00 mm`** envelope (`2.2 mm` cutters), hip-to-LiPo floor = **`2.0 mm`**, Rx-to-neck septum = **`7.1 mm`**, AND skull dorsal roof directly over `jaw_mg90s` = **`+3.11 mm`** solid PLA (`Z_roof = 34.86 mm` vs `jaw_top = 31.75 mm`, completely enclosed, unlike Utahraptor!) | **PASS** |
| **9-Corner `±22° Yaw × ±15° Pitch` SVD, `48°` Jaw & Collisions** | SVD drift: `neck_pushrod_l/r = 0.000000 mm`; rigid closure error = **`0.000000 mm`** (static AND with `±4.5°` Walk roll!); `manifold3d` collisions across all 9 corners + **`0°` & `48°` wide-gape hatchet jaw** + tail `±20°` = **`0` hits (`0.000000 mm³`)**. Peak solved neck horn angle = **`79.23°`** static / **`79.52°`** with roll — **see P2-1** | **PASS (P2)** |
| **COM Balance, Stability, X-Surge, Lift & Toe Curl** | Tightest Mass-Moment COM balance of all 3 editions: `mean(COM_x - hip_x)` = **`+7.31 mm`** Walk / **`+7.50 mm`** Run (`max |offset| = 7.97 mm`); Walk **`20/20`** bare & **`20/20`** RC (`+7.60 mm`); Run **`20/20`** RC (`+4.69 mm`) and `20/20` bare at `D=0.65` (`+2.57 mm`), **but `18/20` bare at `D=0.56`** (`-0.16 mm` at `ph=0.10`, `-0.11 mm` at `ph=0.60`, **see P2-2**); X-surge = **`0.000000 mm`**; Lift = **`30.94 mm`** Walk / **`33.27 mm`** Run; Foot pitch `[-12°, +45°]`, Toe curl `[-42°, +42°]` (Walk & Run) | **PASS (P2)** |
| **Signature Anatomy (`allosaurus_v1_0_preview.png`)** | `517.1 × 115.7 × 186.2 mm`: instantly recognizable *Allosaurus fragilis* — **independently measured `+10.13 mm` paired lacrimal brow horns** rising sharply ahead of the eyes (`Z = 44.98 mm` peaks), arched lighter Jurassic skull with dramatic **`48°` hatchet-bite gape**, muscular 3-fingered hooked arms, agile 3-toed traction feet, and long 10-segment muscular tail | **PASS** |

### Findings (`#011 Allosaurus fragilis v1.0`)
- **P0 Blockers:** None (`0`).
- **P1 Defects:** None (`0`).
- **P2 Minor Polish (`-2.5 pts`):**
  1. **P2-1 (`-1.0 pt`) — `79.23°` Peak Solved Neck Horn Angle at `Y-22°/P+15°`:** Rigid closure is `0.000000 mm` (even with `±4.5°` Walk roll) and swept horns clear `0.000000 mm³` up to `±90°`, but `79.23°` requires `±80°` EPA on the Spektrum DX8 (above nominal `±60°` standard servo travel).
  2. **P2-2 (`-1.5 pts`) — Bare Unpopulated PLA Run Stability `18/20` at `duty_factor = 0.56` (`-0.16 mm` Graze):** When run with `duty_factor = 0.56` (the Run fallback in [build_allosaurus_v1_0.py](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_allosaurus_v1_0.py#L2311)), the bare unpopulated PLA shell dips to `-0.16 mm` at `phase = 0.10` and `-0.11 mm` at `phase = 0.60`. Note that with real RC hardware (`131.4 g`), Run stability is a rock-solid **`20/20` (`+4.69 mm`)**, and `metrics.json` reported `20/20` bare only because `DEFAULT_ALLOSAURUS_V1_0_PARAMS` hardcodes `"duty_factor": 0.65` even in `run` mode. Widening lateral weight shift by `+0.5 mm` or adding `+2 g` tail-root mass makes bare Run `20/20` even at `duty_factor = 0.56`.

### Hard-20 Gate (`#011 Allosaurus v1.0`)
- **20 Don'ts:** `0` critical fails (`DN-01`..`DN-20` clear; `UNTESTED` honestly retained per `DN-19`).
- **20 Do's:** `19/20` complete in CAD (`allosaurus_v1_0_00_coupon_varABC.stl/.3mf` exported); `DO-09` awaits physical P1S print.

---

## Top 5 Concrete Fixes & Next Round Priority

1. **`#010 Utahraptor` P1-1 (`worker_ralph/cad/build_utahraptor_v1_0.py:L177-L178, L565-L580`):** Shift `JAW_MG90S_SCALED_CENTER_UR` forward (`-4.0 -> -1.0 mm`) and lower `jz`/`ez` by `~2.0 mm` (or raise `cranium_boss` to `Z = +34.0 mm`) so the `MG90S` jaw servo has a solid `≥ 1.8 mm` dorsal roof and fully supported rear mounting ear boss inside the skull.
2. **`#010 Utahraptor` & `#011 Allosaurus` P2-1 (`NECK_SERVO_HORN_R_M1` / `NECK_SERVO_HORN_R_ALLO`):** Increase neck horn radius slightly (`18.0 -> 20.5 mm`) or reduce extreme combined yaw/pitch corner from `±22°×±15°` to `±20°×±14°` so peak solved horn angle drops from `77.7°–79.2°` to `≤ 60°` (native Spektrum DX8 100% travel without needing `±80°` EPA).
3. **`#011 Allosaurus` P2-2 (`worker_ralph/cad/build_allosaurus_v1_0.py:L2311, L3126`):** Ensure `run_allosaurus_v1_0_verification` passes `duty_factor = 0.56` explicitly in Run mode (not inherited `0.65`) and add `+0.5 mm` lateral weight-shift margin so even bare unpopulated PLA hits `20/20` at `D=0.56`.
4. **`#006 T-Rex v17.0` P2-1 (`worker_ralph/cad/build_trex_v17_0_intellisaurus_neck.py`):** Update the inherited `drivetrain_status.bilateral_2axis_neck_gimbal` block in `trex_v17_0_manifest.json` from `59.0304 mm` / `±18°` to `58.8174 mm` / `±16°` to match the actual v17.0 Plate 09 STL.
5. **Registry Sync & Physical Print Gate (All 3 Editions):** Create `designs/010_utahraptor_v1_0.md` & `designs/011_allosaurus_v1_0.md`, update `designs/INDEX.md` and `idea-to-print/07_track/TRACKER.md` with `#006 v17.0`, `#010`, and `#011`, and print `00_coupon_varABC` (`varA`/`varB`/`varC`) on the Bambu Lab P1S to log real caliper measurements before any edition leaves `UNTESTED`.

---

## Mandatory Post-Loop Report
- **What I Need / Wish I Had:** Physical Bambu Lab P1S test-print photos and caliper measurements of `00_coupon_varABC` for `#006 v17.0`, `#010 Utahraptor v1.0`, and `#011 Allosaurus v1.0`, plus real `SPT4412LV` / `MG92B` / `MG90S` horn travel limits on the user's Spektrum DX8 (confirming `±60°` vs `±80°` EPA).
- **Anything Running Wrong or Out of Sync:**
  1. `designs/INDEX.md` and `idea-to-print/07_track/TRACKER.md` are still on `#006 v16.1` and do not yet list `#006 v17.0`, `#010 Utahraptor v1.0`, or `#011 Allosaurus v1.0` (and `designs/010_*.md` / `designs/011_*.md` spec files do not exist yet).
  2. `trex_v17_0_manifest.json` retains a stale inherited `bilateral_2axis_neck_gimbal.pushrod_length_mm = 59.0304` (actual v17.0 Plate 09 STL is `58.8174 mm` c2c).
  3. `build_allosaurus_v1_0.py`'s `run_allosaurus_v1_0_verification` evaluates Run mode with `DEFAULT_ALLOSAURUS_V1_0_PARAMS["duty_factor"] = 0.65` instead of `0.56`, masking the microscopic `-0.16 mm` bare-PLA graze at `D=0.56`.
