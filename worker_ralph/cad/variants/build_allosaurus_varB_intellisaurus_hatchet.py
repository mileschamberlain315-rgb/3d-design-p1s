#!/usr/bin/env python3
"""
build_allosaurus_varB_intellisaurus_hatchet.py — #011B Allosaurus fragilis (Variant B: Intellisaurus Hatchet Gimbal)
SPEC v007 Compliant | Bambu Lab P1S Product Folder: `outputs/bambu_products/allosaurus_varB_intellisaurus_hatchet/`

Key Features:
  - Variant B (`intellisaurus_gimbal`): Intellisaurus-inspired expo carnosaur with precision nested
    gimbal collar rings (neck & tail) & flared ribbed flank actuator pods
  - 0..48 deg wide-gape hatchet-bite jaw + bilateral 2-axis differential gimbal neck
  - Zero-Base-Box Wide Traction-Pad Pes B (`ArchZ ~ 4.9 mm`, ZERO flat base slab!)
  - Crisp predatory head-tracking & wide athletic stance (`apply_variant_kinematics(..., "B")`)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from _allosaurus_variant_core import (
    assemble_variant_walker,
    build_variant_raw_parts,
    build_variant_servo_test,
    make_default_params,
    run_variant_cli,
)

VARIANT = "B"
DEFAULT_PARAMS: Dict[str, Any] = make_default_params(VARIANT)


def _build_raw_parts(p: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return build_variant_raw_parts(VARIANT, p)


def build_assembled_at_phase(
    phase: float = 0.0,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    p = dict(DEFAULT_PARAMS)
    p.update(kwargs)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.56
    return assemble_variant_walker(VARIANT, p, export_plates=False, raw_cache=raw_cache)


def build_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    jaw_deg: float = 24.0,
    tail_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    return build_variant_servo_test(
        VARIANT,
        l_hip_deg=l_hip_deg,
        r_hip_deg=r_hip_deg,
        neck_yaw_deg=neck_yaw_deg,
        jaw_deg=jaw_deg,
        tail_yaw_deg=tail_yaw_deg,
        neck_pitch_deg=neck_pitch_deg,
        tail_pitch_deg=tail_pitch_deg,
        hip_splay_deg=hip_splay_deg,
        scale=scale,
        raw_cache=raw_cache,
        **kwargs,
    )


if __name__ == "__main__":
    run_variant_cli(VARIANT)
