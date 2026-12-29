# AGENTS.md — 4-Agent Studio Lanes (`3d-design-p1s`)

> **Strictly Separated Lanes.** Every agent reads its own rules + the shared studio specs (`rules/DEMOGRAPHIC.md`, `rules/PRINTER_SPECS.md`, `rules/PRINTING_RULES.md`) and **never** silently overwrites another agent's lane.

## Lane Map
| Agent Lane | Folder | Role | Reads | Writes |
| :--- | :--- | :--- | :--- | :--- |
| **1. Reference Tear-Down** | `ref_ralph/` | Analyzes videos/photos/products to extract CAD skills & 100% original inspiration skeletons | `rules/REFERENCE_REVIEW_RULES.md`, `reference_inputs/`, Google Drive `3d prints photos` | `ref_ralph/teardowns/*.md`, contact sheets |
| **2. Producer** | `worker_ralph/` | Designs & upgrades `designs/NNN_<slug>.md` + parametric `.scad`/`.py` CAD + `.stl`/`.3mf` plates + `varA`/`varB`/`varC` coupons | `rules/WORKER_RULES.md`, `rules/DEMOGRAPHIC.md`, `rules/PRINTER_SPECS.md`, `rules/PRINTING_RULES.md`, `MEMORY.md`, prior Critic reviews | `designs/NNN_<slug>.md`, `worker_ralph/cad/*`, `outputs/*`, `designs/INDEX.md` |
| **3. Independent Critic** | `critic_ralph/` | Audits every design against the **200-rule rubric** (`10×20 = 200`, `100 pts`) + **Hard 20 Don'ts & 20 Do's** gate | `rules/CRITIQUE_RULES.md`, `rules/DEMOGRAPHIC.md`, `critic_ralph/RUBRIC_200_RULES.md`, `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`, `designs/*`, `worker_ralph/cad/*` | `critic_ralph/reviews/NNN_<slug>_critic.md` |
| **4. Website / Studio Hub** | `website_ralph/` | Keeps the interactive Studio Hub & 3D T-Rex Viewer in sync with `designs/INDEX.md`, scores, Kanban, and upload lab | `designs/INDEX.md`, `critic_ralph/reviews/*`, `DIGEST.md`, `idea-to-print/`, `rules/` | `dashboard/index.html`, `dashboard/trex_viewer.html`, sidebar artifacts |

## Pipeline Order (Every Ralph Round)
```mermaid
flowchart LR
    R["1. ref_ralph\n(Tear-Down & Inspiration)"] --> W["2. worker_ralph\n(CAD + Spec + Test Plate)"]
    W --> C["3. critic_ralph\n(200-Rule Audit + Hard 20 Gate)"]
    C --> M["Meta-Critic\n(MEMORY.md + DIGEST.md + Rule Check)"]
    M --> WEB["4. website_ralph\n(Studio Hub + 3D Viewer Sync)"]
    WEB -->|"Next Round"| R
```

## Non-Negotiable Cross-Agent Boundaries
1. **Critic NEVER edits Producer's `.scad`/`.py` or `designs/NNN_*.md`** to inflate scores.
2. **Producer NEVER edits `critic_ralph/reviews/*`** or self-awards `SHIP` without a real physical print in `idea-to-print/07_track/TRACKER.md`.
3. **Website Agent reflects real verified data** — never displays stale/hardcoded fake scores.
4. **Reference Agent never copies copyrighted STLs** — only extracts kinematics, proportions, and original inspiration skeletons.
5. **Every round ends with a Mandatory Post-Loop Report:**
   - **What I Need / Wish I Had** (caliper measurements, failed test-print photos, ring-maker params, filament choices, missing angles)
   - **Anything Running Wrong or Out of Sync** (stale `INDEX.md`, dashboard lag, rule drift, boundary issues)

## Sidecar Architecture (`ring_studio/`)
- Cloned/adapted from **`https://github.com/breadforthehumans/3d_ring_creator`** (`SIDECAR_UI_ENTRYPOINT_AUX_PANE`):
  - Pinned interactive 3D viewport with draggable height resizer
  - Sticky workbench tabs & live 3D zone highlighting sliders
  - Per-ring history, parameter diffs, undo/redo, named checkpoints
  - Image/blueprint pan-zoom inspector
  - `trimesh`/`manifold3d` watertight checks & `.STL`/`.3MF`/`.OBJ`/`.STP` exports
