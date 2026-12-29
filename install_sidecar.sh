#!/usr/bin/env bash
set -euo pipefail

# One-command installer for the native Antigravity Desktop App 3D Product Studio Sidecar
# Follows https://antigravity.google/docs/sidecars/ (installs into ~/.gemini/config/sidecars/product_studio/)

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STUDIO_DIR="${REPO_DIR}/product_studio"
SIDECAR_DST="${HOME}/.gemini/config/sidecars/product_studio"
CONFIG_JSON="${HOME}/.gemini/config/config.json"
SKIP_PIP=0

for arg in "$@"; do
  case "$arg" in
    --skip-pip) SKIP_PIP=1 ;;
  esac
done

echo "=== Installing 3D Product Studio Sidecar (Exact 3d_ring_creator Replica) ==="
echo "Repo   : ${REPO_DIR}"
echo "Target : ${SIDECAR_DST}"

if [ ! -f "${STUDIO_DIR}/app/main.py" ]; then
  echo "ERROR: ${STUDIO_DIR}/app/main.py not found." >&2
  exit 1
fi

PYTHON_BIN="python3"
if [ "${SKIP_PIP}" -eq 0 ]; then
  if [ ! -d "${STUDIO_DIR}/.venv" ]; then
    echo "-> Creating isolated virtual environment in ${STUDIO_DIR}/.venv ..."
    python3 -m venv "${STUDIO_DIR}/.venv"
  fi
  PYTHON_BIN="${STUDIO_DIR}/.venv/bin/python"
  echo "-> Installing Python CAD & Physics dependencies..."
  "${PYTHON_BIN}" -m pip install --upgrade pip >/dev/null
  "${PYTHON_BIN}" -m pip install -r "${STUDIO_DIR}/requirements.txt"
else
  PYTHON_BIN="$(command -v python3)"
  echo "-> --skip-pip set; using ${PYTHON_BIN}"
fi

mkdir -p "${SIDECAR_DST}"
cp "${REPO_DIR}/sidecars/product_studio/run_sidecar.py" "${SIDECAR_DST}/run_sidecar.py"
chmod +x "${SIDECAR_DST}/run_sidecar.py"

python3 - "${SIDECAR_DST}/sidecar.json" "${CONFIG_JSON}" "${PYTHON_BIN}" "${STUDIO_DIR}" <<'PY'
import json, pathlib, sys

sidecar_json = pathlib.Path(sys.argv[1])
config_json = pathlib.Path(sys.argv[2])
python_bin = sys.argv[3]
studio_dir = sys.argv[4]

manifest = {
    "display_name": "3D Product Studio",
    "description": "Exact 3d_ring_creator sidecar replica upgraded for Bambu Lab P1S 3D products, rigid-body physics, DFM auditing, and Walking T-Rex Mech v4.3.",
    "command": python_bin,
    "args": ["run_sidecar.py"],
    "env": {
        "PRODUCT_STUDIO_ROOT": studio_dir
    },
    "auto_start": True,
    "restart_policy": "on-failure",
    "max_restarts": 5,
    "has_web_ui": True,
    "ui_config": {
        "display_name": "3D Product Studio",
        "views": [
            {
                "path": "/",
                "entrypoint": "SIDECAR_UI_ENTRYPOINT_AUX_PANE",
                "title": "3D Product Studio"
            }
        ]
    }
}
sidecar_json.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

config_json.parent.mkdir(parents=True, exist_ok=True)
cfg = {}
if config_json.exists():
    try:
        cfg = json.loads(config_json.read_text(encoding="utf-8"))
    except Exception:
        cfg = {}
cfg.setdefault("sidecars", {})["product_studio"] = {"enabled": True}
config_json.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
print("-> Wrote", sidecar_json)
print("-> Enabled product_studio in", config_json)
PY

echo ""
echo "Installed! Restart or refresh Antigravity Desktop App, then open:"
echo "  [3D Product Studio](sidecar://product_studio/)"
echo "Or run standalone anytime:"
echo "  \"${PYTHON_BIN}\" \"${SIDECAR_DST}/run_sidecar.py\""
