# T-Rex Head, Jaw & Neck Servo Torque Margin Audit (`trex_torque_margin`)

- **Lane:** Part 2 — Continuous Verification (`ralph_part2_continuous/findings/`)
- **Artifacts Audited:**
  - `outputs/trex_v4_walker/`: `trex_v4_01_skull_upper.stl`, `trex_v4_02_jaw_lower.stl`, `trex_v4_03_neck_pack.stl`, plus exact posed geometry & pivot coordinates from `worker_ralph/cad/build_trex_v4_walker.py`
  - `outputs/trex_v3_organic/`: `trex_v3_skull_upper.stl`, `trex_v3_jaw_lower.stl`, `trex_v3_chest_shroud.stl`, `trex_v3_neck_rib_sample.stl`, `trex_v3_truss_stand.stl`
- **Material Assumptions:**
  - PLA density: **`1.24 g/cm³`**
  - Studio standard effective infill (matching `build_trex_v4_walker.py`): **`38%`** (`0.38`) — `100%` solid sensitivity case also reported
  - `MG90S` jaw servo mass included where noted: **`13.4 g`**
- **Servo Torque Ratings Compared:**
  - **`DS3218MG` @ 6V:** `20.0 kg·cm`
  - **`DS3218MG` @ 5V:** `18.0 kg·cm`
  - **`MG996R` @ 6V:** `11.0 kg·cm`
  - **`MG90S` @ 6V:** `2.2 kg·cm`
- **Verdict:** **`PASS` (High Static Torque Margin across all head/jaw/neck servos)** — Worst-case static load for the entire `v4` head + jaw + 3-segment neck + `MG90S` is only **`0.646 kg·cm`** (`38%` infill) or **`1.580 kg·cm`** (`100%` solid PLA), giving **`17.0×` SF** on `MG996R` (`6V`) and **`31.0×` SF** on `DS3218MG` (`6V`). Even the jaw `MG90S` carries **`38.5× – 50.5×` SF** statically.

---

## 1. Real STL Volumes & PLA Masses (`1.24 g/cm³`)

### `outputs/trex_v4_walker/` (Printed Plates)

| STL File | Watertight | BBox (mm) | Volume (`cm³`) | Mass @ 38% Eff. Infill (g) | Mass @ 100% Solid (g) |
| :--- | :---: | :--- | ---: | ---: | ---: |
| `trex_v4_01_skull_upper.stl` | `True` | `115.24 × 68.75 × 46.92` | `111.14` | **`52.37 g`** | `137.82 g` |
| `trex_v4_02_jaw_lower.stl` | `True` | `98.39 × 67.38 × 24.99` | `43.16` | **`20.34 g`** | `53.52 g` |
| `trex_v4_03_neck_pack.stl` *(3 segs)* | `True` | `106.00 × 66.00 × 62.60` | `66.33` | **`31.25 g`** | `82.24 g` |

*Note: Un-trimmed posed sub-assembly volumes inside `build_trex_v4_walker.py` are marginally higher (`jaw`: `43.27 cm³` / `20.39 g` before `flat_trim_mm=0.9`; `neck_0+1+2`: `24.10 + 22.41 + 20.72 = 67.23 cm³` / `31.68 g` before `flat_trim_mm=1.4`). Torque calculations below use the slightly heavier un-trimmed posed meshes so margins are conservative.*

### `outputs/trex_v3_organic/` (Reference Organic Parts)

| STL File | Watertight | BBox (mm) | Volume (`cm³`) | Mass @ 38% Eff. Infill (g) | Mass @ 100% Solid (g) |
| :--- | :---: | :--- | ---: | ---: | ---: |
| `trex_v3_skull_upper.stl` | `True` | `137.47 × 68.34 × 59.86` | `150.67` | **`71.00 g`** | `186.83 g` |
| `trex_v3_jaw_lower.stl` | `True` | `123.27 × 71.31 × 29.13` | `62.27` | **`29.34 g`** | `77.22 g` |
| `trex_v3_chest_shroud.stl` | `True` | `82.74 × 87.87 × 83.87` | `110.16` | **`51.91 g`** | `136.60 g` |
| `trex_v3_neck_rib_sample.stl` | `True` | `7.82 × 74.80 × 64.80` | `12.02` | **`5.67 g`** | `14.91 g` |
| `trex_v3_truss_stand.stl` | `False` | `180.00 × 130.00 × 95.00` | `206.97` | **`97.53 g`** | `256.65 g` |

---

## 2. Exact Pivot & CoM Geometry (`v4`, Default Phase `0.15`)

- **Skull-local jaw pivot:** `[2.00, 0.00, 5.00] mm` (Y-axis hinge)
- **Skull-local jaw CoM:** `[28.59, 0.01, -3.93] mm` (radial distance `28.05 mm`, horizontal `X` offset `26.59 mm` closed / `21.4 mm` at `24°` open + gait `0.15`)
- **Skull-local skull CoM:** `[29.38, 0.00, 21.61] mm`
- **World-frame pivots at phase `0.15` (`body_roll = 0.0°`):**
  - Jaw pivot: `[128.32, 0.00, 159.66] mm`
  - Atlas / skull rear pivot: `[104.99, 0.00, 167.78] mm`
  - Neck-root pivot (chassis front yoke): `[79.88, 0.00, 147.55] mm`
  - Hip axle (context check): `[-11.93, 0.00, 130.47] mm`

---

## 3. Static Lever-Arm Torque & Safety Factor Matrix

Formula: $\tau = \frac{m_{\text{g}}}{1000} \cdot L_{\text{cm}}$ (`kg·cm`), $\text{SF} = \frac{\tau_{\text{servo}}}{\tau_{\text{static}}}$.

### A. T-Rex `v4` Walker (`build_trex_v4_walker.py`)

| Load Case | Mass (g) | Lever Arm (`cm`) | Static Torque (`kg·cm`) | SF `DS3218MG` 6V (`20.0`) | SF `DS3218MG` 5V (`18.0`) | SF `MG996R` 6V (`11.0`) | SF `MG90S` 6V (`2.2`) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Jaw only** (posed `24°` open, phase `0.15`) | `20.4` | `2.14` | **`0.0436`** | `459.0×` | `413.1×` | `252.5×` | **`50.5×`** |
| **Jaw only** (worst-case 3D radial arm) | `20.4` | `2.81` | **`0.0572`** | `349.7×` | `314.7×` | `192.3×` | **`38.5×`** |
| **Head PLA only** @ atlas pivot (horiz `X`) | `72.8` | `4.86` | **`0.3533`** | `56.6×` | `51.0×` | `31.1×` | `6.2×` |
| **Head + `MG90S`** @ atlas pivot (horiz `X`) | `86.2` | `4.26` | **`0.3672`** | `54.5×` | `49.0×` | **`30.0×`** | `6.0×` |
| **Head + `MG90S`** @ atlas pivot (3D radial) | `86.2` | `4.27` | **`0.3676`** | `54.4×` | `49.0×` | **`29.9×`** | `6.0×` |
| **Head + 3× neck PLA** @ neck root (horiz `X`) | `104.4` | `5.48` | **`0.5722`** | `35.0×` | `31.5×` | **`19.2×`** | `3.8×` |
| **Head + 3× neck + `MG90S`** @ neck root (horiz `X`) | `117.8` | `5.26` | **`0.6198`** | `32.3×` | `29.0×` | **`17.8×`** | `3.5×` |
| **Head + 3× neck + `MG90S`** @ neck root (3D radial) | `117.8` | `5.48` | **`0.6460`** | **`31.0×`** | **`27.9×`** | **`17.0×`** | `3.4×` |
| **Sensitivity: 100% Solid PLA** + `MG90S` @ neck root | `288.2` | `5.48` | **`1.5802`** | `12.7×` | `11.4×` | `7.0×` | `1.4×` *(FAIL < 2×)* |
| *Context:* Upper body PLA only vs hip axle (horiz `X`) | `451.2` | `1.57` | **`0.7095`** | `28.2×` | `25.4×` | `15.5×` | `3.1×` |

### B. T-Rex `v3` Organic (`outputs/trex_v3_organic/`)

Because `v3` STLs are standalone bed-grounded showcase exports without embedded hinge transforms, lever arms are measured conservatively from each part's rear hinge edge (`min X`) to its true mesh `center_mass.x`.

| Load Case | Mass (g) | Lever Arm (`cm`) | Static Torque (`kg·cm`) | SF `DS3218MG` 6V (`20.0`) | SF `DS3218MG` 5V (`18.0`) | SF `MG996R` 6V (`11.0`) | SF `MG90S` 6V (`2.2`) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`v3` Jaw only** (min-`X` hinge → CoM) | `29.3` | `5.65` | **`0.1657`** | `120.7×` | `108.6×` | `66.4×` | **`13.3×`** |
| **`v3` Skull only** (min-`X` atlas → CoM) | `71.0` | `6.45` | **`0.4577`** | `43.7×` | `39.3×` | `24.0×` | `4.8×` |
| **`v3` Head combined** (skull + jaw + `MG90S`) | `113.7` | `5.60` | **`0.6368`** | `31.4×` | `28.3×` | **`17.3×`** | `3.5×` |
| **`v3` Head + 3× `neck_rib_sample`** (45 mm span) | `130.8` | `9.08` | **`1.1869`** | **`16.9×`** | **`15.2×`** | **`9.3×`** | `1.9×` *(marginal)* |

---

## 4. Engineering Notes & Caveats

1. **All primary servo pairings pass static torque with huge headroom (`>= 9×` SF):**
   - **Jaw (`MG90S`, `2.2 kg·cm`):** `v4` = **`38.5× – 50.5×` SF**, `v3` = **`13.3×` SF**. Plenty of reserve for rapid snap-shut animation and friction losses.
   - **Neck / Head (`MG996R`, `11.0 kg·cm`):** `v4` = **`17.0× – 19.2×` SF** (`7.0×` even at 100% solid PLA), `v3` = **`9.3×` SF**.
   - **Hip / Structural (`DS3218MG`, `20.0 kg·cm` @ 6V / `18.0 kg·cm` @ 5V):** Static upper-body PLA pitch moment about hip axle is only **`0.710 kg·cm`** (`28.2×` SF at 6V) because the tail counterbalances the head/neck! Note that **real hip dynamic torque** will be higher once **2S LiPo, electronics, and single-leg stance acceleration/impact** are added — those belong in the full walking dynamics budget alongside resolving the 37 pairwise joint collisions found in Part 3.
2. **Real bottleneck is NOT torque — it is joint clearance & friction:** The Part 3 pairwise collision audit (`trex_v43_pairwise_collision_audit.md`) shows `skull <-> jaw` overlaps `3,096.07 mm³` and `neck_0..2` overlap `1,804–2,410 mm³` in the current `v4.3` rig. Clearing those interferences and holding `0.25–0.35 mm` running gaps will ensure the real servos experience the low loads calculated here rather than stalling against binding PLA.
3. **Brownout note:** Keep `MG90S` and `MG996R` / `DS3218MG` on a regulated `6V` UBEC (not a shared `5V` receiver rail) — even though `5V` still leaves `>11×` static SF on `DS3218MG`, high stall-current spikes during walking impact can reset the Lemon Rx.
