#!/usr/bin/env python3
"""
Dedicated Camera & Render Inspection Tool for the `ring-3d-creator` Skill.

Empowers the AI agent to visually inspect the 3D ring mesh from any angle, zoom level,
cross-section slice, or diagnostic shading mode (`patina`, `clay`, `normal`, `overhang`)
and immediately view the resulting PNG via `read_file`.

Examples:
  # List all 12 camera presets
  python ring_camera.py --list-presets

  # Render a single preset (e.g., top_maw, maw_closeup, shoulder_closeup, right_shoulder, spines_section)
  python ring_camera.py --preset shoulder_closeup --out /tmp/shoulder.png

  # Render a 6-panel multi-angle inspection sheet
  python ring_camera.py --presets iso,top_maw,maw_closeup,shoulder_closeup,right_shoulder,spines_section

  # Render a 360-degree turntable sheet
  python ring_camera.py --turntable --shading clay

  # Render a custom camera angle & cross-section slice in overhang diagnostic mode
  python ring_camera.py --yaw 35 --pitch 28 --zoom 1.8 --pan-y -5.5 --shading overhang
"""

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ring_cli import main as ring_cli_main

if __name__ == "__main__":
    if len(sys.argv) == 1 or sys.argv[1] != "view":
        sys.argv.insert(1, "view")
    ring_cli_main()
