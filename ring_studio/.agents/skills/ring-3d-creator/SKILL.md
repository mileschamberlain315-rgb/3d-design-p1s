---
name: ring-3d-creator
description: >-
  Use this skill when the user wants to convert an image, sketch, blueprint, or drawing
  into a 3D-printable ring model (.stl, .obj, .3mf, .stp), iterate on ring design feedback,
  visually inspect the 3D ring from multiple camera angles or cross-sections,
  calibrate to standard US women's or men's ring sizes (e.g., US Women's Size 4, US Men's Size 11),
  verify dropshipper metal 3D printing tolerances, or launch/update the interactive 3D Ring Studio sidecar.
---

# 3D Ring Creator & Visual Iteration Skill (`ring-3d-creator`)

This skill equips Antigravity to convert 2D sketches, drawings, or blueprints into watertight, 2-manifold 3D ring models ready for metal 3D printing dropshippers (Craftcloud, Shapeways, i.materialise, lost-wax silver/gold/bronze casting, or DMLS steel/titanium), visually inspect the actual 3D geometry from any camera angle or cross-section, iterate rapidly based on user feedback, and display live results inline in the native **Antigravity 3D Ring Studio Sidecar** (`[3D Ring Studio](sidecar://ring_studio/)`).

## Environment Requirement

Always execute commands using the `moltworld` conda environment:
`/Users/YI/.conda/envs/moltworld/bin/python`

---

## Core Rule: Visual-First Iteration (View the Actual Ring Every 2–3 Steps!)

> **MANDATORY RULE FOR AGENTS:** Never design or debug a 3D ring blind by looking only at Python code or numeric metrics! After **every 2–3 steps of CAD/code work** (and before presenting any change to the user), you **MUST**:
> 1. **Pick the camera angle(s), zoom level, or cross-section slice** that directly shows the feature you are working on (using `ring_cli.py view` or `ring_camera.py`).
> 2. **Call `read_file` on the rendered PNG image** to inspect the actual 3D ring with your own eyes.
> 3. **Critique what you see visually:** Check silhouette proportions, surface smoothness (`--shading clay`), 3D print overhangs (`--shading overhang`), undercut connections (`--preset spines_section`), shoulder transitions (`--preset shoulder_closeup`), and gallery contrast (`--shading patina`).
> 4. If you spot any faceting, bumpy notching, floating/overhanging geometry, or awkward proportions in the render, **fix it immediately and re-render to verify** before finishing.

Being visually connected to how the ring looks in practice is essential to crafting heirloom-quality jewelry.

---

## Camera & Render Inspection Tool (`ring_cli.py view` / `ring_camera.py`)

Use [`ring_cli.py view`](./scripts/ring_cli.py) (or the standalone [`ring_camera.py`](./scripts/ring_camera.py)) to render high-resolution supersampled Z-buffer views of the ring from any preset, custom spherical camera angle, macro zoom, or cross-section slice.

### 1. Named Camera Presets (`--preset <name>`)
| Preset Name | Angle (`Yaw`, `Pitch`, `Zoom`) | Best Used For |
| :--- | :--- | :--- |
| `iso` | `38°`, `26°`, `1.0×` | Overall 3/4 isometric perspective of bezel, Maw, and shoulder lattice |
| `iso_left` | `-38°`, `26°`, `1.0×` | Left-front 3/4 isometric perspective (checks symmetry & opposite shoulder) |
| `top_maw` | `0°`, `89°`, `1.12×` | Plan view directly into the crown/Maw aperture & radial baleen spines |
| `maw_closeup` | `20°`, `54°`, `1.75×` | Macro close-up inside the Maw funnel, teeth tips, and stepped bezel rim |
| `shoulder_closeup` | `46°`, `18°`, `1.72×` | Macro close-up of the upper shoulder lattice struts & bezel transition |
| `right_shoulder` | `90°`, `10°`, `1.08×` | Direct right side elevation of the diamond lattice cage & arch profile |
| `left_shoulder` | `-90°`, `10°`, `1.08×` | Direct left side elevation of the diamond lattice cage |
| `front_arch` | `0°`, `8°`, `1.05×` | Direct front elevation looking through the finger bore arch |
| `back_arch` | `180°`, `8°`, `1.05×` | Direct rear elevation looking through the finger bore arch |
| `bottom_shank` | `25°`, `-65°`, `1.08×` | Underside view of the bottom shank bridge and lower lattice merge |
| `section_aa` | `0°`, `10°`, `1.08×` (`Z ≤ 0`) | Midplane cross-section showing inner comfort sleeve, hollow gallery & Maw |
| `spines_section` | `10°`, `24°`, `1.70×` (`Z ≤ 0`) | Macro cross-section of baleen spines proving 100% bottom-wall connection |

### 2. Diagnostic Shading Modes (`--shading <mode>`)
- `patina` *(default)*: Studio oxidized dark silver (`925`) with recessed dark gallery/funnel contrast and bright burnished bezel collar & struts.
- `clay`: Uniform matte warm plaster/clay studio shading — strips away material contrast so you can clearly spot any bumpy notching, sawtooth faceting, or silhouette defects.
- `overhang`: 3D printing DFM overhang diagnostic heatmap — colors upward/safe surfaces **emerald green**, moderate 30°–50° slopes **amber**, and steep downward overhangs **red**, while highlighting cross-section cut planes in **gold**.
- `normal`: World-space RGB surface normal map (`R=X, G=-Y, B=Z`) for inspecting curvature continuity ($C^1 / C^\infty$ smoothness) along the arch and collar.

### 3. Common Camera Inspection Commands

- **Render a Multi-Angle 6-Panel Contact Sheet (Recommended every 2–3 steps!):**
  ```bash
  /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py view \
    --presets iso,top_maw,maw_closeup,shoulder_closeup,right_shoulder,spines_section \
    --shading patina \
    --out /Users/YI/Desktop/projects/3d_ring_creator/outputs/ring_multi_angle_view.png
  ```
  *(Then immediately call `read_file` on `/Users/YI/Desktop/projects/3d_ring_creator/outputs/ring_multi_angle_view.png`!)*

- **Render a 360° Turntable Sheet in Matte Clay Mode (to check for bumps/notching):**
  ```bash
  /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py view \
    --turntable --shading clay \
    --out /Users/YI/Desktop/projects/3d_ring_creator/outputs/ring_turntable_clay.png
  ```

- **Render a Custom Camera Angle, Macro Zoom, or Cross-Section Slice:**
  ```bash
  /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py view \
    --yaw 32 --pitch 28 --zoom 1.8 --pan-y -5.5 --slice-z 0.0 --shading overhang \
    --out /Users/YI/Desktop/projects/3d_ring_creator/outputs/ring_custom_slice.png
  ```

- **Render Side-by-Side 2D Blueprint vs. 3D CAD Inspection Sheet:**
  ```bash
  /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py inspect \
    --out /Users/YI/Desktop/projects/3d_ring_creator/outputs/latest_blueprint_inspection.png
  ```

---

## Step-by-Step Workflow

### 1. Open or Surface the Native 3D Ring Studio Sidecar
- Surface a one-click pill in chat so the user can open the 3D Ring Studio in the Antigravity Auxiliary Side Pane right alongside their chat:
  `[3D Ring Studio](sidecar://ring_studio/)`

### 2. Inspect the Source Sketch / Blueprint & Current Studio State
1. View the user's sketch or blueprint image directly with `read_file` to understand its visual features (bezel shape, aperture/relief details, shoulder lattice/shanks, cross-sections).
2. Run [ring_cli.py](./scripts/ring_cli.py) with `status` or `analyze` to inspect the active workspace state, ring history, and image properties:
   ```bash
   /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py status
   ```

### 3. Generate or Iterate the 3D Ring Model
You can iterate the 3D model either via natural-language feedback, explicit CAD parameters, or by authoring/modifying a procedural generator in `app/generators/`:

- **Via Natural-Language Feedback / Iteration (auto-updates live 3D sidecar):**
  ```bash
  /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py feedback "Make it a US Women's Size 4 with 6 tiers of sharper teeth and thicker lattice struts"
  ```

- **Via Explicit Parametric Build & Export (`.stl`, `.obj`, `.3mf`, `.stp`):**
  ```bash
  /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py build \
    --image IMG_4325.jpeg \
    --us-size 9 \
    --mode sandworm_lattice \
    --teeth-tiers 7 \
    --tooth-scale 1.35 \
    --strut-thickness 1.15 \
    --material oxidized_dark_silver \
    --note "Calibrated to US Size 9 with elongated 1.35x bottom-connected baleen spines"
  ```

- **Save a Named Checkpoint on the Ring History Timeline:**
  ```bash
  /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py checkpoint --name "Approved US 9 Prototype"
  ```

- **For Bespoke New Ring Geometries:**
  Use [custom_ring_template.py](./examples/custom_ring_template.py) as a starting point to construct 100% watertight CSG geometry with `manifold3d` and `trimesh`.

### 4. Visually Inspect Multiple Angles & Validate Printability
1. **Render & View (`read_file`) the ring from relevant angles** using `ring_cli.py view` (remember the **Core Rule**: inspect the rendered ring every 2–3 steps!).
2. **Validate 2-manifold watertightness and metal casting tolerances** using [validate_mesh.py](./scripts/validate_mesh.py):
   ```bash
   /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/validate_mesh.py /Users/YI/Desktop/projects/3d_ring_creator/outputs/current_ring.stl --us-size 9
   ```

See [us_ring_sizes.md](./references/us_ring_sizes.md) for the complete ASTM US Ring Size chart (Women's Size 3–9, Men's Size 8–16) and dropshipper metal casting tolerances.
