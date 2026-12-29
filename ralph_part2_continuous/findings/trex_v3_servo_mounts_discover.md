# T-Rex v3.1 Internal Servo Mount Brackets & Jaw-Pivot Clevis Blueprint

- **Topic / Question:** Exact DS3218MG / MG996R / MG90S internal servo mount brackets, electronics bay packaging, 4-tendon neck pushrod anchors, and jaw-pivot clevis blueprint for organic T-Rex v3.1 (`outputs/trex_v3_organic/`).
- **Verdict:** NEW
- **Novelty Score (0–5):** 3 *(Complete datasheet-verified engineering blueprint & SDF interference audit ready for v3.1 CAD; STL export & physical print pending per `CONSTITUTION.md` §4.)*
- **Decision Impact:** **Do NOT print the raw v3.0 `trex_v3_chest_shroud.stl` or `trex_v3_skull_upper.stl` / `trex_v3_jaw_lower.stl` for motorized assembly yet.** Three real packaging conflicts were found in `worker_ralph/cad/build_trex_v3_organic.py`: (1) the rear chest hatch (`X = -50`) is too small to drop in the dual servos, (2) the Lemon Rx + 5A UBEC will not fit beside DS3218MG + MG996R inside the `(40, 38, 36)` mm ovoid cavity without a lower plinth/truss electronics bay or vertical stacking sled, and (3) the skull cheek and jaw ramus overlap at the hinge with zero physical clevis bosses. Patch these into `v3.1` CAD, verify servo ear spacing with calipers, then print the `varA/varB/varC` tolerance coupon first.

---

## 1. Verified Electronics Datasheets & Pocket Clearances

All clearances follow Bambu Lab P1S (`0.4 mm` stainless nozzle, PLA Orange/White) tolerances anchored to the `varA/varB/varC` coupon:
- **Snug press/locate fit:** `+0.20 mm` per side (`+0.40 mm` total width/length)
- **Sliding / drop-in / moving pivot:** `+0.30 to +0.40 mm` radial or per side

| Component | Role (DX8 Map) | Nominal Body (`L × W × H`, mm) | Snug Pocket (`+0.20/side`, mm) | Moving / Service Envelope (`+0.35/side`, mm) | Notes / Mounting Hardware |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DS3218MG** (`~60 g`) | Neck Pitch (CH1) | `40.0 × 20.0 × 40.5` | `40.4 × 20.4 × 40.9` | `40.7 × 20.7 × 41.2` | 25T metal spline (`Ø5.9 mm`); `19 kg·cm @ 5V` / `21.5 kg·cm @ 6.8V`; ~`54.5 mm` ear-to-ear tab span (verify w/ calipers). |
| **MG996R** (`55 g`) | Neck Yaw (CH2) | `40.7 × 19.7 × 42.9` | `41.1 × 20.1 × 43.3` | `41.4 × 20.4 × 43.6` | Metal gear; `9.4 kg·cm @ 4.8V` / `11.0 kg·cm @ 6V`; ~`54.0 mm` ear-to-ear tab span (verify w/ calipers). |
| **MG90S** (`13.4 g`) | Jaw Roar (CH3) + optional Forearms (CH4–5) | `22.8 × 12.2 × 28.5` | `23.2 × 12.6 × 28.9` | `23.5 × 12.9 × 29.2` | 20T metal spline (`Ø4.9 mm`); `1.8 kg·cm @ 4.8V` / `2.2 kg·cm @ 6V`; ~`32.5 mm` ear-to-ear tab span (verify w/ calipers). |
| **Lemon Rx LM0080** (`2.3 g`) | 6-ch DSMP/DSMX Rx | `42.0 × 23.0 × ~10.0` | `42.4 × 23.4` (tray) | `43.0 × 24.0 × 14.0` | Mount with thin double-sided foam tape + zip-tie slot; leave aerial antenna exit clear of steel/carbon. *(Alt: Spektrum AR620 `32.1 × 26.4 × 17.9 mm`.)* |
| **5V/6V 5A UBEC** | Regulated Power Rail | `~44.0 × 24.0 × 14.0` | `44.4 × 24.4` (bay) | `46.0 × 26.0 × 18.0` | Switching regulator; add `≥2 mm` air gap / vent slots so heat dissipates cleanly inside enclosed stand/plinth. **Never power DS3218 + MG996R off bare Rx rail.** |

---

## 2. M3 Brass Heat-Set Insert Boss Spec (P1S PLA)

Use standard short **M3×4.0 mm** or **M3×5.7 mm** knurled brass heat-set inserts on all servo sleds, rear service hatch, and truss-to-chest structural joints (zero self-tapping straight into PLA on load-bearing brackets):

- **Pilot bore:** `Ø4.0 mm` (tapered bottom to `Ø3.8 mm`) or `Ø4.2 mm` straight bore *(verify on coupon)*
- **Lead-in chamfer:** `0.5 mm × 45°` at entry face to self-center soldering tip
- **Boss OD:** `≥ Ø9.0 mm` *(minimum `2.4–2.5 mm` radial wall around `Ø4.0–4.2 mm` insert so hoop stress won't crack PLA)*
- **Boss depth:** `6.0 mm` blind hole for M3×4.0 insert (`7.0 mm` for M3×5.7); keep `≥ 2.0 mm` solid floor below bore
- **Fasteners:** M3×8 or M3×10 socket-head cap screws + stainless washers over servo rubber grommets; torque snug by hand (`~0.35–0.45 N·m`).
- **Slicer rule:** `5` perimeter walls (`~2.0 mm`), `25–30% Gyroid` infill on all bracket sleds.

---

## 3. Ovoid Chest Shroud Internal Packaging & Interference Audit

From `outputs/trex_v3_organic/trex_v3_chest_shroud.stl` (`watertight=True`, `vol=110.16 cm³`, bbox `82.74 × 87.87 × 83.87 mm`) and `worker_ralph/cad/build_trex_v3_organic.py`:
- Outer ellipsoid: center `(-10, 0, -2)`, radii `(46, 44, 42)` mm
- Inner hollow cavity: center `(-10, 0, -2)`, radii `(40, 38, 36)` mm → **nominal wall thickness `~6.0 mm`**
- Forward collar aperture: capsule `(22, 0, 8) → (52, 0, 10)`, `R = 27.0 mm` (`Ø54 mm`)
- Side arm recesses: `(4, ±42, -16)`, radii `(13, 12, 13)` mm → intrude inward to **`|Y| = 30.0 mm`** across `X ∈ [-9, 17]`, `Z ∈ [-29, -3]`

### Cross-Section Width Inside Inner Cavity
| Slice `X` (mm) | Max Half-`Y` (mm) | Total Inner `W` (mm) | Max Half-`Z` (mm) | Total Inner `H` (mm) |
| :---: | :---: | :---: | :---: | :---: |
| `-40` | `25.1` | `50.3` | `23.8` | `47.6` |
| `-30` | `32.9` | `65.8` | `31.2` | `62.4` |
| `-20` | `36.8` | `73.6` | `34.9` | `69.7` |
| `-10` | `38.0` | `76.0` | `36.0` | `72.0` |
| `0` | `36.8` | `73.6` | `34.9` | `69.7` |
| `+10` | `32.9` | `65.8` | `31.2` | `62.4` |
| `+20` | `25.1` | `50.3` | `23.8` | `47.6` |

### Key Packaging Findings & Recommended v3.1 Layout
1. **Rear Hatch Must Be Widened (`X = -50 → X = -38`):** Cutting at `X = -50` barely grazes the inner ellipsoid pole — no servo can pass through. Shift the service cut to `X = -38` (`~Ø56 × 52 mm` rear hatch) OR split the chest into left/right clamshells bolted on 4× M3 heat-set bosses.
2. **Side-by-Side Dual Servo Sled (`DS3218MG` + `MG996R`):**
   - Place both servos on a removable **vertical/horizontal central sled** spanning `X ∈ [-30, +10]` (`40 mm` length), separated by a `4.0 mm` center spine wall → outer body faces at `|Y| = 22.0 mm` (leaving `8.0 mm` clearance to the `|Y| = 30.0 mm` arm recess!).
   - Available `Z` height at `Y = ±22 mm`, `X ∈ [-28, +10]` is **`46.4–58.7 mm`** — clears `40.5 mm` (`DS3218MG`) and `42.9 mm` (`MG996R`) bodies with `~5.9–15.8 mm` margin for bottom wire exit + top horn sweep.
   - **Orient servo output shafts forward toward `+X`** so both dual-pull tendon horns sit cleanly in the forward collar plane (`X ≈ +18 to +24 mm`), directly aligned with Rib 0 (`X = 28 mm`).
3. **Relocate Lemon Rx LM0080 + 5A UBEC Out of the Servo Core:**
   - Do **not** cram `42×23 mm` Rx + `44×24×14 mm` UBEC into the remaining curved corners of the chest cavity.
   - **Best v3.1 packaging:** Add a clean **vented snap-in electronics cassette** nested **under the flat truss stand base plate** (`180 × 130 mm` footprint — massive space, easy XT30/battery swap, better thermal cooling, and keeps high-current power wires away from moving horns!). Route only the 3-wire servo extensions up the rear truss corner post into the chest.

---

## 4. 4-Tendon Neck Pushrod Anchoring (Chest → 10 Smooth Ribs → Skull)

Exact geometry from `build_trex_v3_organic.py` (lines 366–403):
- **Rib 0 (Chest Collar, `X = 28, Z = 14 mm`):** `ry = 34.0`, `rz = 29.0`, flattened crown `7.82 mm` (`tube = 3.4 mm`) — keeps stretch Lycra cloth completely smooth over tendons.
- **Rib 9 (Skull Collar, `X = 124, Z = 40.5 mm`):** tapered `ry = 22.0`, `rz = 19.0`.
- **4 Internal Tendon Channels (`R = 1.1 mm` steel rod / `Ø1.2–1.5 mm` sleeved pushrod or `0.8 mm` braided Dyneema):**
  - **Pitch pair (DS3218MG):** `(dy, dz) = (0, +16.0 mm)` top & `(0, -16.0 mm)` bottom at Rib 0 → tapered `0.65×` to `(0, ±10.4 mm)` at Rib 9.
  - **Yaw pair (MG996R):** `(dy, dz) = (+18.0, 0 mm)` left & `(-18.0, 0 mm)` right at Rib 0 → tapered `0.65×` to `(±11.7, 0 mm)` at Rib 9.
- **Chest-Side Anchor & Tensioning:**
  - Mount a **symmetric dual-arm 25T aluminum horn (`R = 16.0 mm` hole-to-center)** on DS3218MG and a **dual-arm horn (`R = 18.0 mm`)** on MG996R.
  - Use **M2 clevis / micro barrel-adjuster turnbuckles** (or dual-hole brass crimp ferrules for Dyneema cable) right behind the collar bulkhead so each opposing tendon pair can be zero-tensioned independently after cloth sleeve install.
  - Add `Ø3.0 mm` flared PTFE liner bushings in Rib 0 and Rib 9 guide holes to cut friction and prevent PLA sawing.
- **Static Torque Sanity Check:**
  - Skull (`150.67 cm³`) + Jaw (`62.27 cm³`) at `25%` Gyroid ≈ `95–120 g` PLA + `~15 g` hardware ≈ `135 g` at `~14 cm` lever arm ≈ **`1.9 kg·cm` static load** (+ `~0.5–1.5 kg·cm` cloth stretch = `~3.4 kg·cm` peak static).
  - **DS3218MG @ 5V (`19.0 kg·cm`) / `R = 1.6 cm`:** `11.9 kgf` (`116.5 N`) tendon force → **`~5.6×` margin** (`6.3×` @ 6.8V).
  - **MG996R @ 6V (`11.0 kg·cm`) / `R = 1.8 cm`:** `6.1 kgf` (`59.9 N`) tendon force → **`~3.2×+` margin** for yaw + fabric drag.

---

## 5. Jaw-Pivot Clevis Alignment (`skull_upper` ↔ `jaw_lower`)

Measured from `outputs/trex_v3_organic/` STLs (`watertight=True`):
- `trex_v3_skull_upper.stl`: `137.47 × 68.34 × 59.86 mm` (`150.67 cm³`), inner capsule `(2,0,17) → (86,0,10)`, `r = 18.5 → 8.5 mm` (`Ø37.0 mm` max at `X = 2`).
- `trex_v3_jaw_lower.stl`: `123.27 × 71.31 × 29.13 mm` (`62.27 cm³`), rear ramus `(-10, ±26, 8) → (18, ±22, -4)`, `r = 10.0 → 11.5 mm`.

### Critical v3.0 Hinge Interference Found
- At the rear hinge, the **skull cheek capsule** (`(2, ±23, 12)`, `r = 11.5`) reaches `|Y| = 34.5 mm`, while the **jaw ramus capsule** (`(-10, ±26, 8)`, `r = 10.0`) spans `|Y| = 16.0–36.0 mm`.
- **They interpenetrate in v3.0 and have NO printed hinge pin bosses or clevis ears.**

### v3.1 Double-Shear Clevis Blueprint
- **Common pivot axis (world/skull local):** `X = 2.0 mm`, `Z = 6.0 mm`, coaxial along **Y-axis** (`0° to 40°` jaw roar sweep).
- **Male tang (on `skull_upper` inner cheek):** Extend a flat `6.0 mm`-thick ear from `|Y| = 19.0 → 25.0 mm`, `OD = 12.0 mm`, with a **`Ø3.7 mm` reamed pivot bore** (`Ø3.0 mm` M3 shoulder pin + `0.35 mm` radial moving clearance).
- **Female fork (on `jaw_lower` rear ramus):** Trim inner face to `|Y| = 25.35 mm` (`0.35 mm` axial rubbing clearance per side) and outer face at `|Y| = 32.0 mm`, with **`Ø3.0 mm` M3 lock-pin bore** (or brass heat-set insert on outer ear for removable service!).
- **Use a `M3 × 16 mm` smooth partial-threaded shoulder bolt + nylon locknut** on each side (never threads grinding inside PLA).

### MG90S Jaw Actuation: Two Clean Options
- **Option A — In-Skull Longitudinal Mount:** Because an MG90S's `32.5 mm` ear span **cannot** sit transversely inside the `Ø31.2–37.0 mm` tapered skull capsule, rotate it **longitudinally along X** (`X ∈ [2, 26]`, `Y ∈ [-6.3, +6.3]`, `22.8 mm` length in X, `12.2 mm` width in Y, `28.5 mm` height in Z) with the horn facing `-Z`/`±Y` to drive a short `M2` pushrod link down to a jaw horn tab (`8–10 mm` ahead of the pivot).
- **Option B — Recommended Zero-Inertia Chest-Mounted MG90S (Bowden Pull-Tendon):** Mount the jaw MG90S on the chest sled and run a `0.8 mm` braided line inside a `Ø2.0 mm` PTFE sleeve through the hollow neck rib center hub (`R = 9.5 mm`) up to a jaw torque-arm tab (`12 mm` lever arm ahead of pivot). Add a light stainless **return torsion/extension spring** at the clevis to snap the jaw closed — saves **`~15–20 g` at the nose tip**, drastically improving neck crispness!

---

## 6. Wire-Routing Slack Loops & Cloth-Drape Safety

- **Zero external wires:** Every servo lead routes strictly inside the chest cavity → **central spine hub (`Ø19 mm` OD rib hub)** → rear skull opening (`(-18,0,16)`).
- **Service slack loop (`~45–60 mm` S-bend):** Leave one soft, unsupported **U-shaped slack loop** inside the chest behind Rib 0 before zip-tying to the sled so full **`±40°` yaw + `-25°/+22°` pitch** never pulls on a Dupont/JST header.
- **Chafe & bend-radius rule:** Keep bend radius `≥ 12 mm` on 22–26 AWG servo bundles; wrap neck umbilical in **thin spiral wrap or braided PET mesh** (`6 mm` ID) so it glides freely against the inner rib hubs without snagging.
- **Cloth-sleeve clearance:** All tendons, zip-tie heads, and M3 bolt heads stay `≥ 4 mm` radially inside the flattened `7.82 mm`-wide rib crowns (`R ≥ 3.0 mm` edges).

---

## 7. Open Physical Caliper Checks Needed From User

Before locking `v3.1` CAD and printing the full multi-plate build:
1. **Servo brand batch check (DS3218MG, MG996R, MG90S):** Measure with digital calipers — *(a)* exact body `L × W`, *(b)* mounting-ear outer span & hole-to-hole spacing (varies `±0.3 mm` across clones), *(c)* ear-bottom-to-horn-center height.
2. **Tolerance coupon pick:** Print `varA (0.20)` / `varB (0.30)` / `varC (0.40 mm)` coupon first in `PLA Orange` and report which letter gives a snug zero-wobble servo fit and free-moving `Ø3.0 mm` clevis pin.
3. **Cloth sleeve specs:** Measure unstretched flat width and wall thickness of the target 4-way Lycra/spandex neck sleeve (confirms whether neck rib taper stays `34→22 mm` or scales down).
4. **Tendon choice:** Confirm preference between **steel pushrods (`Ø1.1–1.2 mm`)** vs. **braided Dyneema + PTFE liner** (impacts Rib 0/9 bushing ID and horn clevis geometry).
5. **Electronics mounting choice:** Confirm moving **Lemon Rx + 5A UBEC** to a **vented under-base electronics cassette** in `v3.1`.
