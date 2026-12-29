# 3D Product Studio — Native Antigravity Sidecar Plugin

Exact replica of `breadforthehumans/3d_ring_creator` upgraded for **Bambu Lab P1S (`256×256×256 mm`, stock `0.4 mm` stainless nozzle)** non-ring 3D products, live rigid-body 3D physics (`physics_engine.py`), 6-axis DFM auditing (`dfm_engine.py`), and **Walking T-Rex Mech v4.3 (20/20 stable bipedal gait)**.

## One-Command Desktop Antigravity Install
From the `3d-design-p1s` repository root:

- **macOS / Linux:**
  ```bash
  ./install_sidecar.sh
  ```
- **Windows (PowerShell):**
  ```powershell
  .\install_sidecar.ps1
  ```

This creates an isolated `.venv`, installs `product_studio/requirements.txt`, writes a portable `~/.gemini/config/sidecars/product_studio/sidecar.json` (zero hardcoded paths), and enables `product_studio` in `~/.gemini/config/config.json`.

Restart or refresh the **Antigravity Desktop App**, then open `[3D Product Studio](sidecar://product_studio/)`.
