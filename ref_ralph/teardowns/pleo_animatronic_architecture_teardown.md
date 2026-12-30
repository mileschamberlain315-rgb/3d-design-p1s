# Reference Tear-Down: Ugobe / Innvo Labs **Pleo** Animatronic Dinosaur Architecture

- **Lane:** `1. Reference Tear-Down (ref_ralph)`
- **Subject:** Ugobe Pleo / Innvo Labs Pleo rb (designed by Caleb Chung; 1-week-old *Camarasaurus* biomimetic robot)
- **Research Sources:** iFixit teardown, New Atlas, RobotShop, engineering architecture analyses (2007–2024)
- **Copyright Rule:** 100% original mechanical & biomimetic design principles applied to our P1S-printable Walking T-Rex (`v9.0+`).

---

## 1. Pleo's 4 Core Animatronic Breakthroughs

| Pleo Engineering Pillar | How Pleo Does It | How We Apply It to **`T-Rex v9.0` (`Pleo-Shrouded Edition`)** |
| :--- | :--- | :--- |
| **1. Concealed Internal / Haunch-Shrouded Gearboxes** | Buries 14 motors + >100 miniature Delrin/POM spur & planetary gears *inside* natural volumetric hiding spaces (thick haunches & upper limbs) so zero exposed gears or boxy brackets break the silhouette. | Compact the `2:1` hip gear stage from oversized `m=2.0` (`Ø60 mm`) to sleek **`m=1.5` (`Z=14 → Z=28`, `Ø24 / Ø45 mm`, `31.5 mm` center distance)** and **completely shroud it inside sculpted, organic *T. rex* Pelvic Haunch Cowls (`Plate 14`) + Beefy Muscular Thigh Shrouds (`Plate 07`)** — zero boxy outboard cheeks or exposed side gears, while keeping the `@c07arex` triple-parallelogram leg **100% functionally identical**! |
| **2. Antagonistic Cable-Tendon Neck & Tail** | Uses core-mounted motors pulling braided tendons through overlapping flexible vertebrae instead of putting heavy motors in the neck/tail, keeping extremities light and organically curved. | Upgrade our 4 overlapping S-curve neck collars (`Plate 03`) and 11 chamfered caudal vertebrae (`Plate 11`) with **internal `Ø2.4 mm` dorsal/ventral/lateral tendon guide channels** and smoother overlapping organic shells so the spine flows seamlessly from skull to tail tip. |
| **3. Smooth Rounded Contoured Shelling** | Eliminates sharp rectangular robot frames with rounded organic torso, shoulder, and haunch contours so the eye reads a living creature rather than an erector set. | Sculpt **organic barrel-chested flank shells** (`Plate 05`) + **contoured pelvic haunch cowls** (`Plate 14`) + **beefy muscular drumstick thighs** (`Plate 07`) that blend seamlessly over the internal servo/battery chassis and tuck the upper hip-to-knee push-rod neatly along the sculpted thigh muscle line. |
| **4. Life-OS Weighted Organic Motion** | Smooth ease-in/ease-out weight shifts, compliant foot contact, subtle inquisitive head-tilt/look, rhythmic breathing, and traveling-wave tail follow-through. | Layer **Pleo-inspired organic head-look micro-yaw (`±2.2°`), inquisitive subtle head-tilt, rhythmic breathing, and smooth tail-tip follow-through** onto our proven `v8.3` zero-skate `-3.00 mm/f` 2-DOF ground-lock forward gait (`24-FPS` `Walk 3D`). |

---

## 2. Exact Side-Gear Concealment Geometry (`v8.3` → `v9.0`)

- **`v8.3` Exposed Side Gear Stackup:**
  - `m = 2.0 mm`, `Z=14` pinion (`OD = 32 mm`) + `Z=28` bull gear (`OD = 60 mm`), center distance `42.0 mm`, sitting exposed at `|Y| = 84.0 mm` behind a flat rectangular `gearbox_cheek` (`|Y| = 89–94.9 mm`).
- **`v9.0` Pleo-Shrouded Sleek Haunch Stackup (100% Same Leg Function!):**
  - **Compact `m = 1.5 mm` 2:1 Spur Gear Stage (`Plate 13`):** `Z=14` pinion (`OD = 24.0 mm`) + `Z=28` bull gear (`OD = 45.0 mm`), `31.5 mm` center distance (`-25%` smaller diameter, `2.35 mm` tooth root — rock-solid on stock `0.4 mm` P1S nozzle!), keeping exact `2:1` hip torque multiplication.
  - **Sculpted Organic Pelvic Haunch Shroud (`Plate 14`, replaces flat rectangular `gearbox_cheek`):** Contoured teardrop/muscle-sculpted outer haunch shell (`|Y| = 88.5..93.5 mm` outer dome tapering smoothly into the chassis at front, top, and rear!) that **completely encloses and hides the `m=1.5` gears from the side view** while still housing the exact `608ZZ` outboard bearing pocket, `Ø6.4 mm` pinion support bore, and full-width `M3 × 200 mm` tie-rod through-bores (`0.000000 mm³` collision)!
  - **Beefy Sculpted Muscular Thigh (`Plate 07`):** Thick, organic quadriceps + hamstring drumstick profile (`+6 mm` fuller fore-aft muscle sweep) with a sculpted outer recess channel that visually blends the upper hip-to-knee push-rod into the thigh silhouette — while keeping `>= 0.8 mm` clearance across all 7 gait phases!
