# Real *T. rex* Anatomy, LEGO Walker Mechanics & Articulated Toe-Curl Research (`v6.0`)

**Date:** 2026-12-29  
**Goal:** Evolve `#006` into **`v6.0 Lifelike Walking T-Rex`** — looking, balancing, and walking like a real *Tyrannosaurus rex* with **moving/curling feet & toes**, **sweeping S-curve neck rib hoops** (inspired by your `dino_kimchi` Drive video), and **full real-motor hardware readiness** (`DS3218MG`, `MG996R`, `MG90S`, `608ZZ`, removable vented belly tray).

---

## 1. Real *T. rex* Skeletal Proportions (`CM 9380` / `Sue` Biomechanics)

| Body Region | Real *T. rex* Anatomy | `v6.0` Mechanical Translation |
| :--- | :--- | :--- |
| **Femur : Tibia : Metatarsus** | Femur `~1.27 m` (`1.00`), Tibia `~1.17 m` (`0.92`), elongated **arctometatarsalian** foot (`~0.50+`) | Short powerful femur + long shin (`83 mm` 4-bar linkage) + sweeping digitigrade ankle/foot |
| **Skull** | Deep, wide, reinforced (`~2.4:1` L:W ratio), heavy brow ridges, binocular forward vision | Sculpted maxilla, prominent lacrimal brow ridges, nasal crest, interlocking tooth rows, recessed orbits |
| **Cervical Neck** | Distinct **sigmoid S-curve** drawing heavy skull closer to hip CoM | Multi-hoop curved oval/rib-arch neck (`dino_kimchi` silhouette!) keeping `Ø10.6 mm` Dupont wire bore |
| **Torso & Arms** | Barrel ribcage with gastralia & tiny 2-fingered arms tucked inward | Smooth rounded chest shroud framing `MG996R` bay + vertical curved rib armor + 2-fingered forearms |
| **Tail** | `~50%` of total length, ligament-suspended counterbalance (`0.66 Hz` resonance) | 10-segment tapering clevis tail (`180°` out-of-phase lateral counter-sway + vertical heave) |
| **Digitigrade Feet** | Deep toe-pad impressions, springy metatarsal-phalangeal roll | **2-piece hinged foot:** rigid metatarsal hub + **articulated 3-toe rack** that curls/flexes each step! |

---

## 2. How the Brick/LEGO Walker Achieves Moving/Curling Feet

Two proven mechanical methods from LEGO Technic & 3D-printed bipedal robotics:

1. **Passive Ground-Triggered + Elastic-Return Toe Flexion (Selected Primary for `v6.0` — Zero Extra Servo Weight!):**
   - Split the foot at the metatarsal-phalangeal knuckle on an **`M3` (`Ø3.4 mm`) hinge pin**.
   - **Range-of-motion mechanical stops:** **`+22°` upward dorsiflexion** (rolls cleanly onto toes during push-off) and **`-18°` downward curl** (tucks/curls naturally when lifted in swing!).
   - **Return tendon:** Hook a **small orthodontic/silicone micro-band (or TPU loop / braided line)** across the dorsal anchor lugs so the toes return softly to neutral after push-off and never drag on hardwood or carpet.
2. **Optional Active Push-Rod Upgrade (Future Mod):**
   - Include a small **push-rod ear** on the hinged toe rack so builders who want *forced* servo-free toe curl can link a thin wire/rod directly to the shin's 4-bar linkage!

---

## 3. Complete `v6.0` Living Motion Target (Every Part Moves!)

| Part | Motion Every Stride (`0.75 Hz`, `DF = 0.62`) | Actuation |
| :--- | :--- | :--- |
| **Hips L/R** | Alternate stride swing (`±19°`, `180°` out of phase) | `2× DS3218MG` + `608ZZ` idler bearings |
| **Hip Roll Sway** | `tanh`-shaped **`±12°`** weight shift over stance foot | `MG996R` (or coupled cam) |
| **Knees & Ankles** | Parallel 4-bar shin linkage keeps sole level in stance, tucks in swing | Passive closed-chain 4-bar (`83 mm` rod) |
| **Toes / Feet L/R** | **Roll flat → push-off flex (`+22°`) → swing curl (`-18°`) → soft plant** | **Hinged M3 knuckle + elastic return band** |
| **Neck & Head** | Smooth **S-curve pitch (`-0.7 × body_pitch` avian gaze lock)** + subtle scan yaw | `DS3218MG` / `MG996R` |
| **Lower Jaw** | Slow rhythmic predatory breathing pulse (`4°–14°`) + DX8 roar snap (`38°`) | `MG90S` internal skull cradle |
| **Tail (10 segs)** | **`180°` out-of-phase lateral counter-sway** + gentle vertical heave | `MG996R` / passive ligament coupling |
