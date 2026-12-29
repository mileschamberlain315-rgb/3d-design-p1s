#!/usr/bin/env python3
"""
Portable Antigravity Sidecar Launcher (`sidecars/product_studio/run_sidecar.py`).

Follows the official Google Antigravity Sidecars specification:
  - Runs with the sidecar folder as `cwd` (zero hardcoded `/Users/...` paths!)
  - Locates `product_studio/app/main.py` via `PRODUCT_STUDIO_ROOT` env var or relative path
  - Automatically re-execs inside `product_studio/.venv` if present
  - Honors `ANTIGRAVITY_SIDECAR_WEB_PORT`, `ANTIGRAVITY_SIDECAR_UI_TOKEN`,
    `ANTIGRAVITY_AGENTAPI_EXE`, and `ANTIGRAVITY_EXECUTABLE_DATA_DIR`
"""
from __future__ import annotations

import os
import sys
from pathlib import Path


def _find_studio_root() -> Path:
    env_root = os.environ.get("PRODUCT_STUDIO_ROOT", "").strip()
    if env_root:
        cand = Path(env_root).expanduser().resolve()
        if (cand / "app" / "main.py").exists():
            return cand
        if (cand / "product_studio" / "app" / "main.py").exists():
            return cand / "product_studio"

    here = Path(__file__).resolve().parent
    # Search upward (handles repo `sidecars/product_studio/` and plugin `antigravity-plugin-product-studio/sidecars/product_studio/`)
    for parent in [here, *here.parents]:
        for sub in ("product_studio", ""):
            cand = (parent / sub) if sub else parent
            if (cand / "app" / "main.py").exists():
                return cand
    raise FileNotFoundError(
        "Could not locate product_studio/app/main.py. "
        "Set PRODUCT_STUDIO_ROOT or run ./install_sidecar.sh from the 3d-design-p1s repo."
    )


def main() -> None:
    studio_root = _find_studio_root()

    # Auto-activate dedicated .venv if present and not already running inside it
    venv_py = (
        studio_root / ".venv" / "Scripts" / "python.exe"
        if os.name == "nt"
        else studio_root / ".venv" / "bin" / "python"
    )
    if venv_py.exists() and Path(sys.executable).resolve() != venv_py.resolve() and not os.environ.get("_PS_VENV_EXEC"):
        env = dict(os.environ)
        env["_PS_VENV_EXEC"] = "1"
        env["PRODUCT_STUDIO_ROOT"] = str(studio_root)
        os.execve(str(venv_py), [str(venv_py), str(Path(__file__).resolve()), *sys.argv[1:]], env)

    os.chdir(str(studio_root))
    if str(studio_root) not in sys.path:
        sys.path.insert(0, str(studio_root))

    import uvicorn
    from app.main import app

    port = int(os.environ.get("ANTIGRAVITY_SIDECAR_WEB_PORT", os.environ.get("PORT", "8000")))
    print(f"[product_studio sidecar] root={studio_root} listening on 127.0.0.1:{port}", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")


if __name__ == "__main__":
    main()
