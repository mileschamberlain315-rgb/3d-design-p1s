# First-Principles Clean-Sheet Architecture: **`T-Rex v10.0` (`Living Apex Edition`)**

- **Lane:** `1. Reference Tear-Down & First-Principles Research (ref_ralph)`
- **Research Basis:**
  - *T. rex* flesh & `caudofemoralis` musculature: Scott Persons (2010), Hutchinson et al. (*Sue* FMNH PR 2081 & *Scotty* RSM P2523.8 volumetric reconstructions — `caudofemoralis` up to `+45%` bulkier than bare skeletal mounts).
  - *T. rex* walking & running speed biomechanics: R. McNeill Alexander Froude scaling ($Fr = v^2 / (g \cdot h)$), Hutchinson & Garcia (2002), Sellers & Manning (2007), Bishop et al. (2018), van Bijlert et al. (2021) tail natural-frequency preferred walk.
  - Stan Winston Studio overlapping shingled dermal shell articulation + modern HV brushless high-speed robotics.

---

## 1. Questioning Every Component from First Principles

| Subsystem | `v9.2` Status (What We Questioned) | `v10.0` Clean-Sheet Upgrade (`Living Apex`) | Why It's Necessary |
| :--- | :--- | :--- | :--- |
| **Torso (`Plate 05`)** | Exposed bare ribcage struts showing the rectangular servo chassis inside. | **Living-Flesh Muscular Torso Clamshells** — full contoured barrel-chest, smooth flank musculature, pectoral chest swells, dorsal spine scute ridge, completely enclosing `chassis_core`. | A real *T. rex* is not a skeleton; full clamshell skin hides 100% of electronics/wires while strengthening the hull. |
| **Neck (`Plate 03`)** | 4 collars with visible open gaps between segments. | **4 Overlapping Shingled Living-Flesh Cervical Shells** (Stan Winston overlapping-plate architecture) — thick `cervicalis/complexus` muscle depth tapering seamlessly from chest to skull with zero air gaps at `±15°` articulation. | Eliminates robotic neck gaps while keeping `Ø2.4 mm` Pleo tendon channels & Dupont routing 100% OPEN. |
| **Tail (`Plate 11`)** | 11 open-truss vertebrae with hollow square cutouts. | **11 Overlapping Shingled `Caudofemoralis` Living-Flesh Tail Segments** — massive ovoid muscular tail root behind the hips tapering smoothly into a streamlined cylindrical tail (zero square truss holes!). | Matches Persons (2010) *T. rex* tail-base musculature & provides authentic rear counterbalance. |
| **Head (`Plates 01–02`)** | Dry museum bone skull with hollow temporal fenestrae. | **Fleshed-Out Living Predator Head** — sculpted `pterygoideus` jaw/cheek muscle mass, forward-facing binocular brow crests, nostril ridges, dermal scale texture, recurved teeth (still upright snout-up `< 9%` OH / `100%` DFM!). | Transforms the head from a fossil skeleton into a living apex predator. |
| **Feet (`Plate 10`)** | 3-toed foot without inner rear dewclaw. | **Living Theropod Foot + Anatomical Dewclaw (Hallux — Toe I)** + sculpted ankle sheath + TPU grip sole pad recesses. | Every real *T. rex* has 3 weight-bearing toes + inner rear dewclaw; TPU sole pads enable high-speed running grip. |
| **Legs (`Plates 07–09, 13–14`)** | Proven `@c07arex` parallel-linkage leg + 3D-domed Pleo haunch + sculpted calf + patella. | **KEEP 100% OF LEG FUNCTION** — seamlessly blend the 3D-domed Pleo Pelvic Haunch Shroud into the new living-flesh torso & `caudofemoralis` tail root! | Preserves `98.7%/99.1%` concealed gears, `0.000000 mm` closure error, and `0.0000 mm³` collision. |
| **Actuators & Speed** | Slow `DS3218MG` (`0.14 s/60°`) + single `Walk` gait only. | **Drop-in `7.4V` HV Brushless High-Speed High-Torque Servos** (`30–35 kg·cm @ 0.08 s/60°`, same `40×20×40.5 mm` footprint so `DS3218MG` still fits!) + **6-axis IMU** + **Dual-Gait Engine (`Walk` 1.5 Hz + `Run / Sprint` 2.4 Hz)**! | Froude-scaled `1:17` *T. rex* walk is `~1.5 Hz` (`Fr ≈ 0.08`) and fast predator stalk/run is `~2.4 Hz` (`Fr ≈ 0.65`, `-10°` forward lunge, `32 mm` lift, dynamic tail whip). |
