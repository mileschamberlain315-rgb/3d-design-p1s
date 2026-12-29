# Antigravity 3D Ring Creator Studio (Native Antigravity Sidecar)

An interactive **Image/Sketch → 3D-Printable Ring CAD Studio** built as a **native Google Antigravity Sidecar** (`SIDECAR_UI_ENTRYPOINT_AUX_PANE`) so you can chat with the Antigravity agent inline while inspecting and manipulating your 3D ring model side-by-side.

---

## Native Antigravity Sidecar Architecture

- **Manifest**: [sidecar.json](file:///Users/YI/Desktop/projects/3d_ring_creator/sidecar.json) (and `~/.gemini/config/sidecars/ring_studio/sidecar.json`) registers `ring_studio` with `SidecarManager` using `SIDECAR_UI_ENTRYPOINT_AUX_PANE`.
- **Entrypoint & Auth Bridge**: [app/main.py](file:///Users/YI/Desktop/projects/3d_ring_creator/app/main.py) binds to `ANTIGRAVITY_SIDECAR_WEB_PORT`, serves `/preload.js` ([static/js/preload.js](file:///Users/YI/Desktop/projects/3d_ring_creator/static/js/preload.js)), validates `ANTIGRAVITY_SIDECAR_UI_TOKEN`, and bridges `/_sidecar/*` endpoints to `ANTIGRAVITY_AGENTAPI_EXE`.
- **Adaptive Aux-Pane Workbench**: [static/index.html](file:///Users/YI/Desktop/projects/3d_ring_creator/static/index.html), [static/css/styles.css](file:///Users/YI/Desktop/projects/3d_ring_creator/static/css/styles.css), and [static/js/studio.js](file:///Users/YI/Desktop/projects/3d_ring_creator/static/js/studio.js) automatically pin the 3D Three.js viewport at the top of the Auxiliary Side Pane with a draggable height resizer (`#stage-resizer`) and a sticky Workbench navigation bar (`All`, `🎛 Sliders`, `🖼 Image`, `🕘 History`, `✔ Checks`), or expand into a 3-column studio in wide viewports.

### Four Core Pillars Preserved & Enhanced

1. **Interactive 3D Model Viewport**:
   - WebGL Three.js viewport with `ResizeObserver` for smooth Aux-Pane resizing, 4-point jewelry studio lighting, creased normal smoothing, camera presets (`Iso`, `Top Maw`, `Section A-A` clipping plane, `Bore`), 3D ASTM US Ring Size mandrel & bore guidelines, wireframe overlay, and 1-click `.STL`, `.3MF`, `.OBJ`, and `.STP` CAD exports.
2. **Anatomical Knobs & Sliders with Live 3D Zone Highlighting**:
   - Full ASTM US Ring Size selector (US 3.0 to 16.0 + quick-select chips for Women's 4/6/7 and Men's 9/10/11/12), CAD generation mode (`sandworm_lattice` / `sketch_relief_signet`), 6 casting/DMLS metal finishes, and 11 color-coded anatomical sliders (`Tooth Tiers`, `Teeth / Tier`, `Tooth Projection`, `Crown Height`, `Maw Opening Ratio`, `Lattice Windows`, `Lattice Rows`, `Lattice Rib Wall`, `Inner Band Wall`, `Bottom Shank Width`, `Carving Depth`) plus `Open Throat Bore` toggle. Hovering or dragging any slider highlights the corresponding 3D vertex zone on the ring mesh in real time.
3. **Per-Ring History, Parameter Diffs & Checkpoints**:
   - Every slider adjustment or Antigravity agent update is recorded in a per-ring history timeline with exact parameter diff pills (e.g., `US Size: 9 → 11`, `Tooth Tiers: 5 → 6`). Includes **↩ Undo**, **↪ Redo**, **★ Save Ckpt** (with custom checkpoint names), **⏮ Reset to Checkpoint**, and 1-click step restoration.
4. **Interactive Source Image / Blueprint Inspector**:
   - Interactive pan & zoom (`🔍+`, `🔍−`, `1:1`, mouse-wheel zoom, click-and-drag pan), **⤢ Inspect** fullscreen lightbox modal, multi-image switcher for `uploads/`, drag-and-drop or button upload, and automatic blueprint feature detection.

---

## Running as a Native Antigravity Sidecar or Standalone

- **Inside Antigravity IDE**: Managed automatically by `SidecarManager` (`sidecar://ring_studio/`).
- **Standalone Development Server**:
  ```bash
  /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/app/main.py
  ```
- **Antigravity Agent CLI (`ring_cli.py`)**:
  ```bash
  /Users/YI/.conda/envs/moltworld/bin/python /Users/YI/Desktop/projects/3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py status
  ```
