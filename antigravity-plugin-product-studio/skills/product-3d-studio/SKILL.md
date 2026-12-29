---
name: product-3d-studio
description: Use this skill to launch, inspect, or iterate non-ring Bambu Lab P1S 3D products (Walking T-Rex Mech v4.3, #007 RC Engine Hoist, #001 DX8 Stand, #003 Tech Deck Obstacles, #002 RC Crawler Garage, custom STL/OBJ/3MF meshes, or rings) in the native Antigravity 3D Product Studio Sidecar with live 3D rigid-body physics and P1S DFM checks.
file_names:
    - scripts/product_cli.py
---
# 3D Product Studio Sidecar Skill (`product-3d-studio`)

Exact replica of the `3d_ring_creator` Antigravity Sidecar (`SIDECAR_UI_ENTRYPOINT_AUX_PANE`), upgraded for **Bambu Lab P1S (`256×256×256 mm`, stock `0.4 mm` stainless nozzle)** non-ring 3D products, rigid-body physics (`physics_engine.py`), and DFM auditing (`dfm_engine.py`).

## 1. Surface the Native Sidecar Pane (Antigravity Desktop App)
Surface a clickable pill in chat so the user opens the live sidecar right alongside the conversation:
- Global sidecar link: `[3D Product Studio](sidecar://product_studio/)`
- Plugin sidecar link: `[3D Product Studio](sidecar://product-3d-studio/product_studio/)`

> Note: Per official Antigravity docs, native `sidecar://` Aux-Pane sidecars run in the **Antigravity Desktop App** from `~/.gemini/config/sidecars/product_studio/` or `~/.gemini/config/plugins/product-3d-studio/sidecars/product_studio/`. Run `./install_sidecar.sh` (macOS/Linux) or `.\install_sidecar.ps1` (Windows) from `3d-design-p1s` to install and enable in one command.

## 2. Drive the Live Sidecar via `scripts/product_cli.py`
- **Inspect status & physics:**
  ```bash
  python3 scripts/product_cli.py status
  ```
- **Switch active 3D product tab:**
  ```bash
  python3 scripts/product_cli.py select p1s-rc-engine-hoist
  ```
- **Iterate via natural language (updates live Three.js viewport & physics):**
  ```bash
  python3 scripts/product_cli.py feedback "open jaw 35 deg and switch to petg"
  ```
- **Run bipedal walking gait stability sweep:**
  ```bash
  python3 scripts/product_cli.py physics-sweep --steps 8
  ```
- **Save Checkpoint / Undo / Redo:**
  ```bash
  python3 scripts/product_cli.py checkpoint --name "Verified v4.3 Stance"
  python3 scripts/product_cli.py undo
  ```

## 3. Mandatory `SPEC v003` Quality Gates
Before calling any printable STL ready for test printing:
1. **`[GATE:CAD_DFM_ASSERT]`:** `watertight=True`, `0` sealed negative voids, `0` floating shells, `<= 240 mm` P1S safe envelope, `>= 50 mm²/part` flat bed contact, raycast-open through-bores.
2. **`[GATE:PHYSICS_STABILITY]`:** Exact hardware-mass frame sync (`body_T`/`bed_shift_mm`), positive horizontal tipping margin (`> 0 mm`), `20/20` stable bipedal gait phases, servo torque SF `>= 2.0×`.
3. **`[GATE:COLLISION_FREE_PIP]`:** `0.0 mm³` boolean overlap between separate print-in-place movable shells.
