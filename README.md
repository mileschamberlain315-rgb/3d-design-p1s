# 3D Product Design & 3D Printing Studio (`3d-design-p1s`)

Full **Bambu Lab P1S (`256×256×256 mm`)** studio combining:
1. **`ring_studio/`** — Exact architecture clone of [`breadforthehumans/3d_ring_creator`](https://github.com/breadforthehumans/3d_ring_creator) (`SIDECAR_UI_ENTRYPOINT_AUX_PANE`, `trimesh`/`manifold3d` watertight checks, `.STL`/`.3MF`/`.OBJ`/`.STP` exports).
2. **`phase 1 3d design/`** — **Ralph Part 1 (`plan_ralph.py`)** dependency-gated planning (`5/5` verified plans in `artifacts/`).
3. **`continuous_ralph.py` + `CONSTITUTION.md` + `MEMORY.md` + `DIGEST.md`** — **Ralph Part 2** continuous 4-agent rounds (`ref_ralph` → `worker_ralph` → `critic_ralph` → Meta-Critic → `website_ralph`).
4. **Hero Build `#006`:** **Hyper-Realistic Articulated Animatronic T-Rex (Spektrum DX8 Rig)** with smooth rounded cloth-drape neck ribs, `DS3218MG` / `MG996R` / `MG90S` / `Lemon Rx LM0080` / `5A UBEC`, parametric OpenSCAD CAD (`worker_ralph/cad/trex_animatronic_dx8.scad`), **7 watertight validated `.stl` plates** (`outputs/trex_plates/`), and interactive 3D Viewer (`dashboard/trex_viewer.html`).

## Quick Links
- **Studio Hub Dashboard:** [`dashboard/index.html`](./dashboard/index.html)
- **3D T-Rex Animatronic Viewer:** [`dashboard/trex_viewer.html`](./dashboard/trex_viewer.html)
- **Design Registry:** [`designs/INDEX.md`](./designs/INDEX.md)
- **200-Rule Critic Rubric:** [`critic_ralph/RUBRIC_200_RULES.md`](./critic_ralph/RUBRIC_200_RULES.md)
- **Hard 20 Gate:** [`critic_ralph/HARD_20_DONTS_AND_20_DOS.md`](./critic_ralph/HARD_20_DONTS_AND_20_DOS.md)
- **7-Stage Tracker:** [`idea-to-print/07_track/TRACKER.md`](./idea-to-print/07_track/TRACKER.md)
- **Calm Executive Digest:** [`DIGEST.md`](./DIGEST.md)
