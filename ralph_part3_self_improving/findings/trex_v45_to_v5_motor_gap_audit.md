# T-Rex `v4.4/v4.5` → `v5.0` Motorized Walking CAD Gap Audit

- **Source audited (read-only):** [`build_trex_v4_4_walker.py`](file:///Users/mileschamberlain/3d-design-p1s/worker_ralph/cad/build_trex_v4_4_walker.py) (986 lines) + [`metrics.json`](file:///Users/mileschamberlain/3d-design-p1s/outputs/trex_v4_4_walker/metrics.json)
- **Status:** Read-only gap audit for `v5.0` motorized upgrade planning. No `.py` CAD files modified.

---

## 1. Builder Function Map (`build_trex_v4_4_walker.py`)

| Subsystem | Function | Line Range | Notes |
| :--- | :--- | :--- | :--- |
| Upper Skull | `build_v4_skull_upper()` | `L233–L295` | SDF skull + jaw-rami relief cutters + pivot bosses (`±31.0*w_scale`) + neck clevis ears (`X=-21`) |
| Lower Jaw | `build_v4_jaw_lower()` | `L301–L334` | SDF mandible + crossbar (`center=(-3, 0, -1)`) + `MG90S` crank lug hole (`Ø2.2 mm` at `(-11, 0, -0.5)`) |
| Neck Pack (`×3`) | `build_v4_neck_segment()` | `L340–L368` | Hollow oval collar ring + solid cross-spokes + `24.0 mm` pin-to-pin clevis |
| Chassis Core | `build_v4_chassis_core()` | `L374–L404` | `main_frame`, `lipo_sump`, front/rear yokes, `hip_boss`, `link_boss`, `spine_rail` |
| Torso Rib Armor (`L/R`) | `build_v4_torso_rib_armor()` | `L411–L463` | 9 arched vertical ribs, dorsal plates on `rib_l` only, shoulder boss at `(56, ±42.05, -14)` |
| Forearms (`L/R`) | `build_v4_forearm()` | `L469–L486` | Passive pinned 2-claw arms mounted at `Y=±55.5 mm` |
| Thighs (`L/R`) | `build_v4_thigh()` | `L492–L520` | Solid femur + outer armor + knee clevis (`±10.5`, inner gap `15.5 mm`) + bearing-ish pocket |
| Shins (`L/R`) | `build_v4_shin()` | `L527–L553` | `14.8 mm` knee tongue + ankle clevis (`±9.0`, inner gap `13.0 mm`) + rear 4-bar crank boss |
| 4-Bar Linkage Rods (`×2`) | `build_v4_linkage_rod()` | `L556–L565` | `83.0 × 5.5 × 9.0 mm` flat link bar, `Ø3.5 mm` pin bores (`r=1.75`) |
| Ankles (`L/R`) | `build_v4_ankle()` | `L572–L592` | Digitigrade S-strut, `12.4 mm` upper tongue, `15.2 mm` lower tongue |
| Feet (`L/R`) | `build_v4_foot()` | `L598–L637` | `v4.5` medial-extended `+6.0 mm` pad, ankle ears at `±12.4 mm` (inner gap `19.3 mm`), pin `Z=22.0` |
| Tail Segments (`0..9`) | `build_v4_tail_segment()` | `L643–L673` | 10-segment tapered yaw chain, `±(seg_len*0.5 + 6.8)` bore offset |
| Kinematics & Assembly | `build_posed_parts()` | `L699–L856` | Single-source-of-truth pose + `v4.5` `tanh` hip-roll sway (`-12.0°`) |
| Plate Export | `assemble_v4_walker()` | `L862–L961` | Exports 12 watertight STLs + `metrics.json` |

---

## 2. Motorized `v5.0` Hardware Fit Gap Matrix

| Requirement | Present in `v4.4/v4.5`? | Current Geometry in Code | Gap vs `v5.0` Spec |
| :--- | :---: | :--- | :--- |
| **Recessed `DS3218MG` hip pockets** (`40.6 × 21.1 mm`, `49.5–50.0 × 10.0 mm` ear pitch) | **PARTIAL / NO** | `chassis_core` cuts two raw boxes `41.0 × 21.0 × 41.5 mm` at `(-12, ±19.5, -6)` (`L392–L393`) | **Missing** ear flanges, **`49.5–50.0 × 10.0 mm`** mounting screw pattern, M3/heat-set bosses, and `0.1 mm` Y-width margin (`21.0` vs `21.1 mm`). Also no rear-wire notch. |
| **True `MG996R` pockets** (`41.3 × 20.3 mm`, `48.5–49.0 × 10.0 mm` pitch) | **NO** | Front cavity is an undifferentiated `22.0 × 42.0 × 42.0 mm` box at `(46, 0, 10)` (`L396`) | **Not sized for `MG996R`** (`22.0` X is nearly half of `41.3 mm`). No mounting ear tabs, no `48.5–49.0 × 10.0 mm` hole pattern, no spline output bore. |
| **True `MG90S` jaw pocket** (`23.4 × 12.8 mm`, `27.3–27.5 mm` pitch) | **NO** | `skull_upper` has zero servo pocket/mounts. `jaw_lower` only has a crank lug `14×5×10 mm` with `Ø2.2 mm` bore at `(-11, 0, -0.5)` (`L319, L332`) | **Missing** recessed `MG90S` cradle + `27.3–27.5 mm` ear holes inside `skull_upper` rear cavity (or neck-0 servo bay) + linkage pushrod clearance slot. |
| **Opposing idler bearing pockets** (`608ZZ`: `Ø22.25 × 7.2 mm` or `MR105ZZ`/`623ZZ`: `Ø10.2 × 4.2 mm`) | **PARTIAL** | `thigh` cuts `Ø20.4 × 6.0 mm` (`r=10.2, h=6.0`) at `(0, -side*8.5, 0)` (`L509`) — intended for `25T` horn or bearing, **not** `608ZZ` (`Ø22.25 × 7.2`). `chassis` has raw `Ø8.4 mm` through-bore (`r=4.2`) (`L394`). | **No `608ZZ` pocket** (`Ø22.25 × 7.2 mm`) and **no `MR105ZZ`/`623ZZ` pocket** (`Ø10.2 × 4.2 mm`) in hip/thigh/knee/ankle clevises. Need proper opposing double-shear idler seats + `Ø8.0 mm` stub axle boss or `M5`/`M3` shoulder bolt seats. |
| **`25T` round horn bolt-circle clearances & wire channels** | **NO** | `thigh` has `Ø20.4 × 6.0 mm` blind pocket (`L509`); `neck_segs` have `Ø7.6 mm` central hole (`r=3.8`, `L366`); `tail_segs` (`w_y > 16`) have two `Ø4.0 mm` side holes (`r=2.0`, `L670–L671`) | **Missing** `Ø20.5–21.0 mm` `25T` aluminum round horn recess **with 4× `M3` / `14.0 mm` PCD bolt-circle holes** + horn spline center access. **Missing** dedicated continuous wire routing channels from `chassis` to `neck`/`jaw` and `thigh`/`ankle` exit slots. |
| **Removable belly cassette** (`2S 1500mAh LiPo` `~72×35×18 mm` + `6V 8A UBEC` + `Lemon Rx LM0080` / `ESP32`) | **NO** | Fixed monolithic `lipo_sump` `84×48×26 mm` with internal pocket `82.0 × 38.0 × 20.0 mm` at `(-3, 0, -39)` (`L377, L397`) — **no bottom opening!** | **Sealed internal void bug / non-removable!** Pocket is capped on bottom by `3.0 mm` of solid box (`Z=-52..-49`) and top is fused to `main_frame`. Only fits a `72×35×18 mm` LiPo with zero room left for `6V 8A UBEC` + `Lemon Rx LM0080` (`42×23 mm`) / `ESP32`. Needs slide/bolt-on vented removable tray + side wire grommet + XT60/power switch notch. |

---

## 3. Exact Current Part Dimensions (`v4.4/v4.5`)

| Part | Key Source Dimensions (`mm`) | Exported Plate BBox (`metrics.json`, `mm`) |
| :--- | :--- | :--- |
| **`chassis_core`** | `main_frame`: `144×68×64` at `(0,0,4)` • `lipo_sump`: `84×48×26` at `(1,0,-39)` (cavity `82×38×20`) • `spine_rail`: `136×20×8` at `(0,0,38)` • `front_yoke`: 2× `18×5×22` (bore `(80,0,10)`) • `rear_yoke`: 2× `21×24×5.5` (bore `(-81,0,8)`) • `link_boss`: `Ø11.0×80.0` at `(-28,0,14)` | `170.0 × 84.0 × 94.0` (`405.5 cm³`, `~191.1 g`) |
| **`hip_boss`** | `Ø30.0 × 84.0` (`r=15.0, h=84.0`, `Y=±42.0 mm`) centered at `(-12, 0, -6)`, through-bore `Ø8.4 mm` (`r=4.2`) | Integrated in `chassis_core` |
| **`thigh` (each)** | Hip cylinder `Ø39.0×20.0` (`r=19.5, h=20.0`), femur `(0,0,0)→(36,0,-54)` (`r1=18.5→r2=13.5`), outer armor to `Y=±21.0`, knee clevis ears `20×5.5×24` at `Y=±10.5` (inner gap `15.5 mm`), pocket `Ø20.4×6.0` at `(0,-side*8.5,0)`, bore `Ø6.4` at hip / `Ø3.5` at knee | Pair plate: `144.22 × 85.5 × 33.85` (`132.58 cm³`, `~62.5 g`) |
| **`neck_pack` (`×3`)** | Outer oval ring `len=12.0`, wall `6.5`, core `12×18×18`, pin-to-pin `24.0 mm` (`±12.0`), tongue `10×5.6×12`, rear ears `10×4×12` (inner gap `6.4 mm`), center wire bore `Ø7.6`: <br>• `neck_0`: `W=62.0` (`ry=31.0`), `H=58.0` (`rz=29.0`) <br>• `neck_1`: `W=57.5` (`ry=28.75`), `H=54.5` (`rz=27.25`) <br>• `neck_2`: `W=53.0` (`ry=26.5`), `H=51.0` (`rz=25.5`) | 3-up plate: `106.0 × 66.0 × 62.6` (`66.33 cm³`, `~31.3 g`) |
| **`skull_upper`** | SDF grid `X:[-26,90]`, `Y:[-44,44]`, `Z:[-14,48]` (`skull_width_ratio=0.63`), pivot bosses `Ø11.0×6.0` at `(2,±31.0,5)`, neck clevis ears `14×4.5×16` at `(-20,±12.5,14)`, bore `Ø3.4` at both pivots | `117.24 × 68.35 × 46.92` (`102.06 cm³`, `~48.1 g`) |
| **`jaw_lower`** | SDF grid `X:[-18,84]`, `Y:[-38,38]`, `Z:[-20,22]`, pivot bosses `Ø10.4×4.8` at `(2,±22.0,5)`, crossbar `10×48×8` at `(-3,0,-1)`, crank lug `14×5×10` at `(-7,0,-1)` (`Ø2.2` hole at `(-11,0,-0.5)`) | `97.57 × 58.9 × 24.51` (`36.24 cm³`, `~17.1 g`) |
| **`tail_0..9`** | Bore offset `±(seg_len*0.5 + 6.8)`, `Ø3.3` bores, crest/keel fins, `Ø4.0` twin wire channels when `w_y > 16`:<br>• `tail_0`: `22.00 × 42.00 × 42.00` (tongue `13.5×20.16×13.50`, bore `±17.80`)<br>• `tail_1`: `21.11 × 37.69 × 39.02` (tongue `13.5×18.09×13.50`, bore `±17.36`)<br>• `tail_2`: `20.22 × 33.47 × 35.95` (tongue `13.5×16.06×13.50`, bore `±16.91`)<br>• `tail_3`: `19.33 × 29.33 × 32.78` (tongue `13.5×14.08×13.50`, bore `±16.47`)<br>• `tail_4`: `18.44 × 25.29 × 29.50` (tongue `13.5×12.14×12.39`, bore `±16.02`)<br>• `tail_5`: `17.56 × 21.38 × 26.06` (tongue `13.5×10.26×10.95`, bore `±15.58`)<br>• `tail_6`: `16.67 × 17.61 × 22.43` (tongue `13.5×8.45×9.42`, bore `±15.13`)<br>• `tail_7`: `15.78 × 14.03 × 18.52` (tongue `13.5×8.00×7.78`, bore `±14.69`)<br>• `tail_8`: `14.89 × 10.72 × 14.13` (tongue `13.5×8.00×5.93`, bore `±14.24`)<br>• `tail_9`: `14.00 × 8.00 × 8.00` (tongue `13.5×8.00×5.60`, bore `±13.80`) | 10-up plate: `196.07 × 123.09 × 41.7` (`181.58 cm³`, `~85.6 g`) |

---

## 4. Surgical `v5.0` CAD Upgrade Checklist (Top 5 Upgrades First)

1. **True `DS3218MG` Hip Servo Bays + Ear Mounts (`chassis_core`)**
   - [ ] Widen pocket from `41.0 × 21.0` to **`40.6 × 21.1 mm`** (`+0.1 mm` clearance fix; consider `41.2 × 21.4 mm` print tolerance).
   - [ ] Add `4×` mounting flange pads with **`49.5–50.0 × 10.0 mm`** hole pitch (`M3` heat-set or self-tap `Ø2.6 mm`).
   - [ ] Add rear servo-lead exit notch (`8×6 mm`) feeding straight into the central electronics bay.
2. **True `MG996R` Sway/Yaw Servo Bay (`chassis_core` front bay)**
   - [ ] Replace placeholder `22.0 × 42.0 × 42.0 mm` box at `(46, 0, 10)` with a real **`41.3 × 20.3 mm`** pocket + **`48.5–49.0 × 10.0 mm`** ear hole pitch.
   - [ ] Route servo spline output axis coaxially to the front neck/yaw or sway pivot mechanism (verify `25T` round horn clearance).
3. **Removable Vented Belly Cassette (`chassis_core` → split into `chassis_core` + `belly_tray`)**
   - [ ] Open bottom of `lipo_sump` (currently sealed `Z=-52..-49`) and add 4× `M3` corner standoffs/retaining rails.
   - [ ] Size tray interior for **`2S 1500mAh LiPo` (`~72×35×18 mm`) + `6V 8A UBEC` + `Lemon Rx LM0080` (`42×23 mm`) / `ESP32`** (target ≥ `108 × 46 × 24 mm` internal or stacked two-tier tray).
   - [ ] Add cooling vents, XT60/power-switch cutout, Velcro battery strap slots, and top wire pass-through into `main_frame`.
4. **Opposing Idler Bearings + `25T` Horn Bolt-Circle Recesses (`thigh` + `chassis_core`)**
   - [ ] Add **`608ZZ` (`Ø22.25 × 7.2 mm`)** or **`MR105ZZ`/`623ZZ` (`Ø10.2 × 4.2 mm`)** opposing idler pocket opposite each `DS3218MG` spline in `chassis`/`hip_boss` (or thigh inner ear) to eliminate cantilevered shaft bending.
   - [ ] Upgrade `thigh` pocket (`Ø20.4 × 6.0 mm`) to a true **`25T` aluminum round horn recess** with **`4× M3` bolt-circle holes (`Ø14.0 mm` PCD)** + center spline screw access bore (`Ø6.2 mm`).
5. **`MG90S` Jaw Servo Cradle + Continuous Wire Routing (`skull_upper` / `neck_0..2`)**
   - [ ] Carve **`23.4 × 12.8 mm`** recessed `MG90S` pocket with **`27.3–27.5 mm`** ear hole pitch inside `skull_upper` rear cavity (above palate, behind `jaw_lower` crossbar).
   - [ ] Align horn/pushrod slot directly with `jaw_lower` crank lug (`(-11, 0, -0.5)`).
   - [ ] Enlarge `neck_0..2` wire bore from `Ø7.6 mm` to **≥ `Ø10.0 mm`** (with strain-relief lip) and add matching wire exit tunnel from `chassis` `front_yoke` into `neck_0` for `3`-wire servo plug clearance (`~8.0 × 3.0 mm` JST/Dupont housing).
   - [ ] *(Secondary)* Verify `tail_0..9` twin `Ø4.0 mm` wire channels accommodate LED/counterweight wires if motorized tail sway is added.
