# Reference Tear-Down #001 — Animatronic T-Rex & Walk Cycle Videos

- **Agent Lane:** `ref_ralph/` (Reference Tear-Down Agent)
- **Tag:** **`Copy Skeleton` + `Learn CAD Technique`** *(100% original parametric CAD geometry — zero stolen STLs, zero trademarked movie logos)*
- **Source Folder:** Google Drive **`3d prints photos`** (`1GJ9JfW_pn-o3Jg47Bozs14nKIbwCoEDm`)
  1. `ScreenRecording_12-28-2026 13-28-52_1.mp4` (`12.1 s`, `1206×2622`, creator credit visible: `@c07arex`) — contact sheet: [`trex_ref_video1_walk_sheet.jpg`](./trex_ref_video1_walk_sheet.jpg)
  2. `ScreenRecording_12-28-2026 16-11-03_1.mp4` (`19.8 s`, `1206×2622`, creator credit visible: `@dino_kimchi`) — contact sheet: [`trex_ref_video2_animatronic_sheet.jpg`](./trex_ref_video2_animatronic_sheet.jpg)
- **Rule Compliance:** Audited under all 80 rules of `rules/REFERENCE_REVIEW_RULES.md`.

---

## Key Observations (Frame-by-Frame Evidence)

### Video 1 — Locomotion & Posture (`@c07arex`, 12.1 s)
1. **Horizontal Predator Stance:** Low crouching silhouette with skull extended horizontally forward, counterbalanced by a long straight tapering tail.
2. **Walk-Cycle Bob:** Alternating leg strides introduce a subtle rhythmic **vertical chest bob (`±4–6 mm` at desk scale)** and slight **pitch oscillation (`±3–5°`)** paired with subtle jaw bounce.
3. **Forelimb Proportions:** Tiny two-clawed arms hang tucked forward under the anterior chest wall.
4. **Lens/Scale Caveat:** Smartphone floor perspective distorts exact length; ratios extracted proportionally (`ASSUMED` desk scale ~1:15–1:20).

### Video 2 — Head/Neck/Chest Animatronic Rig (`@dino_kimchi`, 19.8 s)
1. **Sculpted Skull Shell:** Distinct anatomical brow crests, recessed orbital sockets, dual nasal openings, prominent snout ridge, separate upper/lower tooth rows, and deep curved **hinged lower jaw (~38–42° opening)**.
2. **S-Curved Ribbed Neck:** Uses a tapered series of **~9–11 elliptical/oval neck ribs** around a central articulated spine. Creates compelling organic muscle curvature during extreme **yaw (`±35°`)** and **pitch (`-25° to +20°`)** turns.
3. **Chest Shroud & Pedestal Base:** Rounded clamshell chest housing conceals the bulk of internal actuator pivots and mounts to a triangulated truss pedestal bolted onto a **heavy flat rectangular base plate** to resist forward head tipping.
4. **Exposed Hardware Weakness (Opportunity!):** The reference uses thin bare metal-like ribs and exposed wires/pushrods between ribs. If draped with a **small stretch cloth sleeve**, thin ribs and external pushrods would **sag, snag, tear, and telegraph hard mechanical lines** instead of looking like living dinosaur skin!
5. **Occluded Zones (`ASSUMED`):** Rear chest electronics bay, exact servo models, power supply voltage, and internal spine joint type are not directly visible in the frames — therefore marked **`PENDING / ORIGINAL ENGINEERING DESIGN`**.

---

## Extracted Inspiration Skeleton (Original Kinematics Only)
- **DOF 1 — Neck Yaw (Chest Base Turntable):** `±40°` (`MG996R` metal-gear servo, `11 kg·cm @ 6V`, dual-shear/bushing collar).
- **DOF 2 — Neck Pitch (S-Spine Lift/Drop):** `-25° to +22°` (`DS3218` `20 kg·cm` digital metal-gear servo — carries cantilevered skull + ribs with generous torque margin).
- **DOF 3 — Jaw Open/Close (Mandible Hinge):** `0° to 40°` (`MG90S` `2.2–2.8 kg·cm` metal-gear micro servo tucked in cranium/rear jaw with pushrod).
- **DOF 4 & 5 — Left/Right Forearms (Subtle Sway):** `±20°` (`MG90S` ×2 inside chest shroud).
- **Optional Walk-Bob Simulation:** Pre-programmed **Spektrum DX8** mix or servo curve coupling neck pitch (`±4°`) + jaw micro-crack (`3–5°`) for alive breathing/walking display idle.

---

## 5 Concrete Upgrades Over Both Reference Videos
1. **Smooth Rounded Cloth-Drape Neck Ribs:** Replace thin exposed rings with **wide, smoothly filleted toroidal-oval PLA Orange/White ribs** (`6–8 mm` crown width, `R ≥ 3.0 mm` rounded outer edges, tight `~14–16 mm` pitch spacing) with zero sharp tips so a **4-way stretch cloth sleeve** glides effortlessly with hyper-realistic reptile muscle folds.
2. **Internal Wire & Pushrod Tunnels:** Route ALL servo cables and jaw linkage internally through the central spine ribs with zip-tie strain-relief loops — zero external snagging wires against fabric.
3. **Bambu Lab P1S `256³ mm` Split-Plate Manufacturing:** Every sub-assembly (Skull Upper, Jaw, Skull Collar, Neck Ribs, Chest Clamshell, Truss Pedestal, Weighted Base, Forearms) fits flat on a single P1S Textured PEI bed using **PLA White** (skull/bone), **PLA Orange** (high-contrast internal ribs/linkages for easy debugging), and **White Support PLA** (interface layer only).
4. **Spektrum DX8 Native + Safe 5A UBEC Power:** Pair the user's on-hand **Spektrum DX8** with a low-cost **Lemon Rx LM0080 (6-ch DSMP/DSMX, ~$19.99)** (or **Spektrum AR620** upgrade) powered by a dedicated **5V/6V 5A UBEC** so stalling the DS3218 never browns out the receiver.
5. **3-Variation Test Print Coupon (`varA`/`varB`/`varC`):** Ships with a fast printable coupon testing servo horn spline/ear clearances and spine-rib ball/hinge clearance (`0.20 / 0.30 / 0.40 mm`) before printing the full T-Rex!

## Handoff to `worker_ralph`
- Target design ID: **`006_animatronic_trex_dx8`**
- Must include: parametric OpenSCAD `.scad` + exported watertight `.stl` test plates + `varA`/`varB`/`varC` coupon + full DX8 channel map + cloth-sleeve collar anchor lip!
