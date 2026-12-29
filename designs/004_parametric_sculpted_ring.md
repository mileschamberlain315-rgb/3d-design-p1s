# Design #004 — Parametric Sculpted Ring Line (`3d_ring_creator`)

- **ID:** `004_parametric_sculpted_ring`
- **Category:** Parametric Sculpted Rings (`SHOULD #1`)
- **Version:** `v1.0` | **Stage:** `02_cad` | **Print Status:** `UNTESTED`
- **Template Source:** Cloned from `breadforthehumans/3d_ring_creator` (`ring_studio/`)
- **Sizing:** ASTM US Women's **3–9** (`14.07–18.89 mm` ID), Men's **8–16** (`18.14–24.64 mm` ID), comfort-fit inner bore chamfer (`0.4–0.6 mm`)

## Dual Print Plan
- **P1S Fit-Test Ring (PLA White/Orange):** `0.12 mm` fine, `≥1.6 mm` wall (`2.0 mm` target), `~0.4 h / 4 g`
- **Final Metal Cast (Dropshipper):** `.STL`/`.OBJ`/`.3MF`/`.STP` verified watertight via `trimesh`/`manifold3d`, min shank `≥1.8 mm`, min strut `≥0.95 mm`
- **3-Variation Coupon (`varA`/`varB`/`varC`):** Target US size `-0.25 / nominal / +0.25`.

## Open Needs
- User's desired target US ring size + preferred style/sketch in `reference_inputs/ring_maker/`.
