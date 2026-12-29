# Part 3 Self-Improving Ralph — Critic 200-Rule Challenge (`clever_acorn_44`, `SPEC v001`, `critic_200_rules`)

- **Topic / Question:** `waste_reduction_001_003` — Verify & challenge **`#001 DX8 Stand v1.2`** (`outputs/001_dx8_stand/001_dx8_stand_body.stl` & `worker_ralph/cad/001_dx8_transmitter_stand.scad`) and **`#003 Tech Deck Obstacles`** (`outputs/003_techdeck_obstacles/` & `worker_ralph/cad/003_techdeck_obstacle_pack.scad`) against `critic_ralph/RUBRIC_200_RULES.md`, `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`, and collector feel (`rules/DEMOGRAPHIC.md`).
- **Ralph Verdict:** `UPDATED`
- **Usefulness Score (0–5):** `5`
- **Good Finds (`hits`):** `8`
- **Updated `#001 v1.2` 200-Rule Critic Score Recommendation:** **`66.5 / 100` — `REVISE` (DO NOT PRINT `stand_body` `v1.2` AS-IS)** *(down from `v1.1`'s over-scored `76.5 / 100` because real `trimesh` + `shapely` audit caught **3 active Hard-20 fails** + `components = 3` sealed unreachable accent-rail voids + `59.7°` rear-spine arches + `UNTESTED` cap below `SHIP`).*

---

## 1. Exact `trimesh` + `shapely` Audit — `#001 DX8 Stand v1.2` vs `v1.1`

Measured directly from `001_dx8_stand_body.stl` (`v1.2`, current workspace) vs `HEAD:outputs/001_dx8_stand/001_dx8_stand_body.stl` (`v1.1`) using real layer-by-layer Shapely polygon slicing (`PLA = 1.24 g/cm³`, `0.20 mm` layer height, `0.42 mm` extrusion width, `5` top / `4` bottom solid layers; slice volume error = **`-0.00%`**, `400.48 cm³` exact).

### A. Mass & Volume Comparison (Real Sliced PLA Grams)

| Revision & Slicer Profile | Solid Vol (`cm³`) | Area (`cm²`) | Wall (`g`) | Top/Bot Skin (`g`) | Infill (`g`) | **Total Body (`g`)** | Solid % | Delta vs `v1.1` Doc (`246.5 g`) | Delta vs `v1.1` Same Kernel (`241.6 g`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v1.1`** (`4w + 20%`, prior audit ref) | `505.38` | `971.82` | `95.3` | `56.1` | `95.0` | **`246.5 g`** | `39.3%` | baseline | — |
| **`v1.1`** (`4w + 20%`, exact `5t/4b` kernel) | `505.38` | `971.82` | `95.3` | `50.1` | `96.3` | **`241.6 g`** | `38.6%` | — | baseline |
| **`v1.1`** (`3w + 15%`, exact `5t/4b`) | `505.38` | `971.82` | `72.1` | `51.3` | `75.5` | **`198.9 g`** | `31.7%` | `-19.3%` | `-17.7%` |
| **`v1.1`** (`3w + 8%`, exact `5t/4b`) | `505.38` | `971.82` | `72.1` | `51.3` | `40.3` | **`163.7 g`** | `26.1%` | `-33.6%` | `-32.2%` |
| **`v1.2`** (`3w + 8% gyroid`) | **`400.48`** | **`856.03`** | `68.2` | `39.2` | `31.1` | **`138.5 g`** | `27.9%` | **`-43.8%` (`-108.0 g`)** | **`-42.7%` (`-103.1 g`)** |
| **`v1.2`** (`3w + 15% gyroid`) | **`400.48`** | **`856.03`** | `68.2` | `39.2` | `58.4` | **`165.7 g`** | `33.4%` | **`-32.8%` (`-80.8 g`)** | **`-31.4%` (`-75.9 g`)** |
| **`v1.2`** (`4w + 15% gyroid`) | `400.48` | `856.03` | `89.7` | `37.6` | `55.4` | **`182.7 g`** | `36.8%` | `-25.9%` (`-63.8 g`) | `-24.4%` (`-58.9 g`) |
| **`v1.2`** (`4w + 20% gyroid`, CAD-only delta) | `400.48` | `856.03` | `89.7` | `37.6` | `73.9` | **`201.1 g`** | `40.5%` | `-18.4%` (`-45.4 g`) | `-16.8%` (`-40.5 g`) |
| **`v1.2`** (`5w + 15% gyroid`, strict `DO-02` `2.1 mm`) | `400.48` | `856.03` | `110.5` | `36.2` | `52.5` | **`199.2 g`** | `40.1%` | `-19.2%` (`-47.3 g`) | `-17.5%` (`-42.4 g`) |

- **Mass-Target Verdict:** **PASS ON FILAMENT SAVINGS.** Pure `v1.2` CAD cuts remove **`104.90 cm³` (`-20.76%`)** solid volume (`-40.5 g` at identical `4w+20%`). Combined with `3w + 8% gyroid`, `stand_body` drops to **`138.5 g`** (`+1.7 g` `accent_rails` = **`140.2 g`** total, hitting the `~141 g` target!), and **`165.7 g`** at `3w + 15% gyroid`.
- **Metadata Drift Catch (`outputs/001_dx8_stand/metrics.json`):** `metrics.json` updated `volume_cm3` (`400.48`) and `est_grams` (`149.0`) but left **stale `v1.1` values** for `triangles` (`728` logged vs **`940` actual**) and `size_bytes` (`105,893` logged vs **`135,491` actual**).

---

### B. Geometry, Components, Bed Contact & Overhang Gates (`001_dx8_stand_body.stl` `v1.2`)

| Check | Target | `v1.2` Measured Value | Status | Exact Root Cause / Evidence |
| :--- | :---: | :---: | :---: | :--- |
| `is_watertight` & `is_winding_consistent` | `True / True` | `True / True` (`0` degen tris) | **PASS** *(misleading alone!)* | Watertight check hides sealed internal cavities! |
| **Connected Components** | **`== 1`** | **`3` components!** (`+402.397`, **`-0.9574`**, **`-0.9574 cm³`**) | **FAIL (CRITICAL)** | Lines `87–89`: snap-in accent bumper rail slots (`6.4×34×4.4 mm` at `X=[15,21.4]` & `X=[157,163.4]`, `Y=[36,70]`, `Z=[20,24.4]`) are **100% sealed inside solid `18 mm` risers** (`X=[12,30]` & `[148,166]`, top at `Z=49.1..92 mm`)! Physically impossible to insert PLA Orange rails! Also asymmetric (`3.0 mm` vs `2.6 mm` from outer walls — fails Rule `055`). |
| **Flat Bed Contact (`Z <= 0.25 mm`)** | **`>= 150 cm²`** | **`181.15 cm²`** (`18,115.3 mm²`; `@0.20 mm` = `181.15 cm²`) | **PASS** | Retains `38 mm` wide U-base flanges, `10 mm` rear bridge, and all 4× `Ø12.4 mm` silicone foot pockets (`>=11.8 mm` flange margin). *(Note: `0.0000 mm²` diff between `Z=0.05` & `Z=0.50` — **zero elephant-foot chamfer**, fails `DO-05` / Rule `085`!)* |
| **Internal Web Wall (`>= 2.0 mm`)** | **`>= 2.0 mm` (`DO-02`)** | **`1.60 mm`** (`Z=24.4 → 26.0 mm` over `Y=[59,70]`) | **FAIL (`DN-02`)** | New `v1.2` side riser arch window floor (`Z=26.0 mm`) passes only `1.60 mm` above the sealed accent-rail void ceiling (`Z=24.4 mm`). |
| **`>45°` Overhangs (excl. bed)** | **0 supports (`<=45°`)** | **`31.58 cm²` (`3.69%`)** *(up `2.26×` from `v1.1`'s `13.99 cm²` / `1.44%`!)* | **FAIL (`DN-06`)** | See exact per-feature overhang breakdown below — **rear spine arches are `59.7°`**, NOT `<=42°`, and rear lanyard hook cantilevers `28 mm` at `90°/76°`! |

#### Exact Downward-Facing Surface Breakdown (`001_dx8_stand_body.stl` `v1.2`, excl. bed)

| Overhang Angle (from vertical) | Area (`cm²`) | `%` of Surface | Location (`X / Y / Z mm`) | CAD Feature | Support-Free Verdict |
| :---: | :---: | :---: | :--- | :--- | :--- |
| **`37.4°`** | `13.05` | `1.52%` | `X=[18,160], Y=[62.7,81.3], Z=[46.4,51.2]` | Side riser windows (`arch_window_x(26,30,24)`) | **PASS** — truly `<=42°` self-supporting! |
| **`59.7°`** | **`15.11`** | **`1.77%`** | `X=[40.7,137.3], Y=[91.3,104.7], Z=[28.9,36.7]` | **Rear spine windows (`arch_window_y(44,26,22)`)** | **FAIL (`DN-06`)** — `20.0 mm` horizontal run over `11.7 mm` rise (`atan2(20, 11.7) = 59.7°`), contradicts `<=42°` comment! Will droop visibly on rear display face! |
| **`76.0°`** | **`2.23`** | `0.26%` | `X=[79,99], Y=[118.7,129.3], Z=[23.2,25.8]` | **Rear lanyard hook underside** (`lines 57–60`) | **FAIL (`DN-06`)** — outer half of `28 mm` mid-air cantilever (`Y=114 → 130`), zero gusset! |
| **`90.0°` @ `Z=2.0`** | `4.78` | `0.56%` | `X=[11.9,166.1], Y=[15.9,132.1]` | 4× `Ø12.4 mm` silicone foot pocket roofs | **PASS (benign)** — `12.4 mm` span bridges cleanly (`<=25 mm`, Rule `090`). |
| **`90.0°` @ `Z=22.0`** | **`2.40`** | `0.28%` | `X=[76,102], Y=[104,112]` | **Rear lanyard hook horizontal overhang** (`Y=102 → 114`) | **FAIL (`DN-06`)** — `12 mm` pure `90°` cantilevered shelf into mid-air! Cannot print cleanly without supports! |
| **`90.0°` @ `Z=24.4`** | **`4.35`** | `0.51%` | `X=[17.1,161.3], Y=[47.3,58.7]` | **Sealed accent-rail internal void ceilings** | **CAD BUG** — hidden trapped void (`components=3`), shouldn't exist sealed! |
| **`90.0°` @ `Z=40.0`** | `1.28` | `0.15%` | `X=[55.3,122.7], Y=[91.3,96.7]` | Rear spine arch `4.0 mm` top bridge cap | **PASS (benign)** — `4.0 mm` bridge is trivial (though comment falsely claims `0 mm flat bridge!`). |
| **`90.0°` @ `Z=56.0`** | `1.44` | `0.17%` | `X=[18,160], Y=[71.3,72.7]` | Side riser arch `4.0 mm` top bridge cap | **PASS (benign)** — `4.0 mm` bridge is trivial. |

#### Additional `#001 v1.2` CAD Architecture Catches
- **Unused Parametric Header Variables (Rules `047`, `056`):** `wall_t = 2.8`, `cradle_w = 162.0`, and `tilt_deg = 18.0` (lines `18–20`) are **never referenced anywhere** in `stand_body()`. Actual inner gap between risers is `118.0 mm` (`X=30..148`, not `162 mm`); actual front riser slopes are `25.7°` lower / `48.0°` upper from vertical (not `18°`).
- **Dead / Asymmetric Side-Chamfer Cylinders (lines `91–93`):** `for (sx = [-2, stand_w-8])` with `h=14` puts the left cylinder at `X=[-2, 12]` (tangent to left riser `X=12.00`, removing `0.00 cm³` while leaving `24` extra coplanar vertices!) and the right cylinder at `X=[170, 184]` (missing the right riser `X=166` by `4.0 mm` in empty air!).

---

## 2. Exact `trimesh` + `shapely` Audit — `#003 Tech Deck Obstacles` (`v1.1`)

All 4 STLs in `outputs/003_techdeck_obstacles/` are watertight with exact expected component counts (`1, 1, 4, 3`) and strong flat bed contact (`112.86 cm²` kicker, `102.75 cm²` manual box). However, real geometry + slicing inspection uncovers **4 concrete DFM / functional defects** plus stale `metrics.json`:

| STL File | Vol (`cm³`) | Bed Flat (`cm²`) | `>45°` OH (`cm²` / `%`) | `metrics.json` (`g`) | **`3w + 5%`** (`0.16 mm`) | **`3w + 8%`** (`0.16 mm`) | **`3w + 15%`** (`0.16 mm`) | **`5w + 10%`** (`DO-02`) | **`5w + 20%`** (Doc) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `003_kicker_ramp.stl` | `332.74` | `112.86` | **`10.40`** (`2.71%`) | `226.9` *(stale!)* | **`63.7 g`** (`15.4%`) | **`74.7 g`** (`18.1%`) | `100.5 g` (`24.3%`) | **`93.0 g`** (`22.5%`) | `128.5 g` (`31.2%`) |
| `003_manual_box_coping.stl` | `377.90` | `102.75` | **`12.75`** (`3.18%`) | `257.7` *(stale!)* | **`69.8 g`** (`14.9%`) | **`82.4 g`** (`17.6%`) | `111.7 g` (`23.8%`) | **`104.9 g`** (`22.4%`) | `145.2 g` (`31.0%`) |
| `003_dovetail_keys_4x.stl` | `19.57` | `12.23` | `0.00` (`0.00%`) | `13.3` | `~9.5 g` | `~10.0 g` | `~10.9 g` | `~13.8 g` | `~14.4 g` |
| `003_techdeck_coupon_varABC.stl` | `23.02` | `19.29` | `0.00` (`0.00%`) | `15.7` | — | — | `~15.5 g` | — | `~20.9 g` |

*(Slicer kernel: `0.16 mm` layer, `0.42 mm` line width, `6` top / `5` bottom layers, `PLA = 1.24 g/cm³`; slice volume error `+0.02%` kicker, `-0.22%` manual box.)*

### Real `#003` CAD & Overhang Catches
1. **Wheel-Stopping `4.0 mm` Blunt Entry Wall on `003_kicker_ramp.stl` (`003_techdeck_obstacle_pack.scad:19`):** `cube([145, 82, 4])` leaves a **`4.0 mm` vertical step at `X=0`** — over **50% of a `~7.5 mm` Tech Deck wheel diameter**! A fingerboard rolling toward the kicker slams dead-stop into the lip instead of rolling up a `<=0.6 mm` feathered transition. Also, the ramp is a **flat `20.3°` linear wedge**, NOT a curved transition (contradicting `designs/003_techdeck_obstacle_pack.md`'s `"variable 0.12 mm on ramp curve"` note).
2. **Unsupported `90°` Side & Base Architectural Reveals (`DN-06` / `DO-06`):**
   - `003_kicker_ramp.stl`: `3.0 mm`-deep `90°` horizontal overhang at `Z=26.0 mm` (`4.36 cm²` across both side panels, `~73 mm` span) will sag/droop without a `45°` upper chamfer! *(Remaining `>45°` faces are benign short bridges: `4.60 cm²` `Ø12.2` foot pockets @ `Z=2.0`, `1.44 cm²` key socket roof @ `Z=19.0`.)*
   - `003_manual_box_coping.stl`: `1.5 mm`-deep `90°` horizontal shadow-reveal overhang at `Z=4.0 mm` along the full `165 mm` length on BOTH sides (`4.95 cm²` — `3.6` perimeter widths cantilevered into thin air!). Replace with a `45°` chamfered reveal so the concrete plinth edge prints razor-crisp.
3. **Fake "Dovetail" Keys (`003_dovetail_keys_4x.stl`, lines `57–61`):** Plain straight rectangular `19.6 × 15.6 × 16.0 mm` blocks (`0°` taper!) sliding into straight `10 × 16 × 19 mm` open-bottom sockets — **zero tensile pull-apart lock** along X when popping fingerboard tricks!

---

## 3. Collector Feel (`rules/DEMOGRAPHIC.md`) & `DO-02` Wall Challenge

`rules/DEMOGRAPHIC.md` and `RUBRIC_200_RULES.md` Rule `029` are unambiguous: adult collectors (18–45+) pay for **"weighted feel"** and parts that **"feel substantial/solid in hand (no hollow flimsy rattle)"** — and Hard-20 `DO-02` / `DN-02` mandates **`>=2.0 mm` structural walls (5 perimeters @ `0.4 mm` nozzle)**.

### A. `#001 DX8 Stand v1.2` — Does Removing the Central U-Base Slab Hurt Stability or Feel?
- **Tabletop Stability (Loaded): NO — ACTUALLY IMPROVED.**
  - All 4× `Ø12.4 mm` silicone feet stay at the exact outer `142 × 112 mm` rectangle, bed contact remains a massive **`181.15 cm²`**, and the U-base cutout shifts the empty stand's CoM slightly rearward (`Y: 77.94 → 82.45 mm`, `+4.51 mm`; `Z: 24.45 → 26.37 mm`, `+1.92 mm`), improving anti-forward-tip margin.
  - A real **Spektrum DX8 transmitter weighs `~760–850 g`** (`5.5–6.1×` the `138.5 g` stand), so loaded stability is completely governed by the DX8's mass and the silicone feet — the missing central slab under the empty gimbal bay contributed zero useful stability.
- **Empty Hand Feel & `DO-02` Wall Tension: MODERATE CAUTION AT `3w + 8%` (`138.5 g`).**
  - Picking up an empty `178 × 148 × 92 mm` stand at `3w` (`1.26 mm` shell) + `8%` gyroid feels slightly hollow/light (`138.5 g`), and `3w` technically undercuts `DO-02`'s `2.0 mm` perimeter rule.
  - **Best Collector-Grade Solution:** **Keep the U-base cutout + fixed `<=42°` arch windows** (far cleaner architectural silhouette + built-in charge-cable routing!), slice at **`4w + 12–15% gyroid` (`~175–183 g`)** (or `4w @ 0.50 mm` line width = true `2.0 mm` `DO-02` wall!), and optionally add a **2× M8 steel fender-washer ballast recess** under the rear spine (`+50 g` real metal heft for `~$0.40`, zero extra PLA!).

### B. `#003 Tech Deck Obstacles` — Does Lightening to `3w + 5–8%` Hurt Tabletop Stability & Concrete Acoustics?
- **YES — STRONG REJECT ON `3w + 5%` (`63.7 g` kicker / `69.8 g` box) FOR FINAL COLLECTOR PRINTS!**
  - Unlike `#001` (pinned down by an `800 g` transmitter), fingerboard obstacles are **free-standing under lateral finger-pop impact, ollie slams, and metal-truck grind drag**.
  - At `3w + 5%` gyroid (`14.9–15.4%` solid = **`85%` air**!), a `165 × 70 × 34 mm` "concrete-look" manual box weighs just **`69.8 g`**:
    1. **Hollow Plastic Drum Acoustics:** A `1.26 mm` wall over `5%` gyroid (~`18–20 mm` cell pitch) rings with a cheap, hollow Tupperware ping when metal trucks land — the exact opposite of architectural concrete, and risks top-skin pillowing on the flat manual pad.
    2. **Desk Creep / Chatter:** Halving normal mass (`145 g → 70 g`) halves static friction ($F_s = \mu m g$); hard grinds and pop-ins will slide/chatter the `63.7 g` kicker across smooth desks (compounded by the non-locking straight keys!).
  - **Best Collector-Grade Solution:**
    - Use `3w + 5–8%` (`133.5–157.1 g` pair) **strictly for `DRAFT` fit/geometry prototypes**.
    - For **retail/collector `FINAL` prints**, slice at **`5w + 10% gyroid` (`93.0 g` kicker + `104.9 g` box = `197.9 g` pair — passes strict `DO-02` `2.10 mm` shell, `-28%` vs `5w+20%`, deadened solid acoustic thud!)** OR **`4w + 10% gyroid` (`~85 g` / `~95 g`) + a hidden underside steel-washer / plaster ballast cavity** closed by a snap plug! That delivers genuine **200–250 g stone-like desk heft** without wasting PLA.

---

## 4. Honest Updated 200-Rule Critic Score — `#001 DX8 Stand v1.2`

| Section (`RUBRIC_200_RULES.md`) | `v1.1` (Prior) | **`v1.2` (Audited)** | Exact Evidence & Delta Rationale |
| :--- | :---: | :---: | :--- |
| 1. Originality, IP & Category | `9.0` | **`9.0`** | 100% original (`SHOULD #3`), clean `v1.2` changelog. |
| 2. Buyer Appeal & Demographic | `7.5` | **`7.5`** | U-base + truss silhouette improves look (`+0.5`), offset by sealed unusable Orange accent rail slots & hollow empty feel @ `3w+8%` (`-0.5`). |
| 3. Mesh & CAD Integrity | *(over-scored)* | **`6.0`** | **FAIL:** `components = 3` (2 sealed negative-volume `-0.957 cm³` accent slots); unused `wall_t`/`cradle_w`/`tilt_deg`; asymmetric right slot (`0.4 mm`); dead side cylinders; stale `metrics.json` (`728` vs `940` tris, `105.9 kB` vs `135.5 kB`). |
| 4. P1S Volume & Orientation | `7.0` | **`8.5`** | `178×148×92 mm <= 240 mm`, strong **`181.15 cm²`** flat bed contact, Gyroid + vented lid noted; missing seam/cooling checklist. |
| 5. Structural, Walls & Overhangs | `6.5` | **`5.5`** | **REGRESSION (`DN-06`/`DN-02`/`DO-05`):** `>45°` overhangs jumped `2.26×` (`1.44% → 3.69%`, `31.58 cm²`) due to **`59.7°`** `arch_window_y` (`15.11 cm²`) + `90°/76°` `28 mm` rear lanyard cantilever (`4.63 cm²`); **`1.60 mm` thin web** (`<2.0 mm`) above sealed slot; zero elephant-foot chamfer; `3w` vs `DO-02`. (`arch_window_x` passes @ `37.4°`!) |
| 6. Tolerances, Joints & Fasteners | `5.0` | **`5.5`** | `varA/B/C` coupon & `Ø12.4 mm` foot pockets exist, but accent-rail slots are **sealed shut inside risers** (un-assemblable!). |
| 7. Materials, AMS & Slicing | `7.5` | **`8.0`** | Verified **`-43.8%`** mass cut (`246.5 → 138.5 g` @ `3w+8%`, `165.7 g` @ `3w+15%`), zero AMS poop via separate Orange rails; deduct for `3w`/`DO-02` mismatch & stale `metrics.json`. |
| 8. Electronics & Hardware Fit | `4.5` | **`5.0`** | Static stand (N/A electronics), but DX8 lower grip width/radius & charge notch remain **`PENDING CALIPER VERIFICATION`**, and actual `118 mm` inner riser span disagrees with unused `cradle_w = 162 mm`. |
| 9. Visuals, Renders & Docs | `4.0` | **`5.0`** | Zero multi-angle/cross-section renders (would have immediately exposed sealed slots & `59.7°` arches); `designs/001_*.md` still labeled `Version: v1.0` / `Stage: 02_cad`. |
| 10. Tracking & Test Evidence | `4.0` | **`6.5`** | Great waste-reduction loop tracked, but **`UNTESTED`** physically (`0` prints logged) and introduced a `DN-06` regression without running multi-shell/overhang gate. |
| **TOTAL (`100 pts`)** | `76.5` *(unverified)* | **`66.5 / 100`** | **Verdict: `REVISE` (capped below `SHIP` by `UNTESTED` + 3 Hard-20 fails: `DN-02`, `DO-05`, `DN-06`).** |

---

## 5. Exact Actionable Fixes for `#001 v1.3` & `#003 v1.2` (Producer Handoff — No CAD Modified Here)

1. **`#001 v1.3` — Open & Symmetrize Accent Rail Slots (`components: 3 → 1`):** Move slots to break cleanly out of the **outer riser faces** (`sx = [11.6, stand_w - 18.0]` or top cradle faces) with symmetric coordinates, eliminating the `2× -0.957 cm³` sealed internal voids AND the `1.60 mm` thin web below `arch_window_x`.
2. **`#001 v1.3` — Fix `arch_window_y` Overhang (`59.7° → <=41.0°`):** Change `arch_window_y` straight-wall ratio from `0.55*h` to `0.12*h` (`dz = 22.9 mm` over `dx = 20.0 mm` → **`41.1°`**) OR narrow `w` from `44 → 32 mm` (`dx = 14 mm`, `0.35*h` → `dz = 16.9 mm` → **`39.6°`**).
3. **`#001 v1.3` — Gusset Rear Lanyard Hook (`90°/76° → <=42°`):** Add a `45°` triangular rib beneath `Y=102 → 130, Z=8 → 26` so the `28 mm` rear cantilever prints 100% support-free, add a real `0.20 mm` base elephant-foot chamfer (`DO-05`), remove dead side cylinders (`lines 91–93`), wire `wall_t`/`cradle_w`/`tilt_deg`, and re-sync `metrics.json`. *(Projects `#001 v1.3` to **`~80–82 / 100` `READY_FOR_TEST_PRINT`** — still capped `<85` until `varA/B/C` coupon + DX8 caliper check!)*
4. **`#003 v1.2` — Functional & Concrete-Feel Fixes:** Taper `kicker_ramp` nose from `4.0 mm` down to **`0.5 mm`** (plus optional curved transition), `45°`-chamfer the `90°` side/base reveals (`4.36 cm²` & `4.95 cm²`), give `dovetail_keys` a real `15°` dovetail flare so blocks lock under tension, update `#003 metrics.json` to real sliced weights, and set final collector profile to **`5w + 10% gyroid` (`93 / 105 g`)** (keeping `3w + 5–8%` strictly for `DRAFT` prototypes).

## Friction Encountered
- `rtree` is not installed in the VM Python environment (`trimesh`'s `polygons_full` and `proximity.closest_point` fail with `ModuleNotFoundError: No module named 'rtree'`); bypassed cleanly with direct `sec.discrete` + Shapely `symmetric_difference` even-odd polygon reconstruction (`0.00%` volume error on `#001 v1.2`).
- `outputs/001_dx8_stand/metrics.json` was only partially updated for `v1.2` (stale `triangles` and `size_bytes`), and `designs/001_dx8_transmitter_stand.md` still shows `Version: v1.0`.
