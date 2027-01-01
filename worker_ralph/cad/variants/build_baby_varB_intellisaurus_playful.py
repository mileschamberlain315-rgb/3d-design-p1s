#!/usr/bin/env python3
"""
build_baby_varB_intellisaurus_playful.py — #009C Cute Baby Hatchling T-Rex: Variant B (`intellisaurus_gimbal`)
Bambu Lab P1S Product Folder: `outputs/bambu_products/baby_varB_intellisaurus_playful/`

Variant B (`intellisaurus_gimbal`):
  - Intellisaurus-style high-tech expo hatchling with precision nested gimbal collar rings & sculpted side actuator pods
  - Zero-Base-Box Wide Traction-Pad Pes B (`ArchZ ~5.2 mm`, `48 deg` lift-off / `+-44 deg` curl)
  - Playful wide-eyed head-tracking sweep with crisp wide stride
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional

_VARIANTS_DIR = Path(__file__).resolve().parent
if str(_VARIANTS_DIR) not in sys.path:
    sys.path.insert(0, str(_VARIANTS_DIR))

from _baby_variant_engine import (
    build_variant_assembled_at_phase,
    build_variant_raw_parts,
    build_variant_servo_test,
    make_default_params,
    run_variant_cli,
)

VARIANT_CODE = "B"
PRODUCT_SLUG = "baby_varB_intellisaurus_playful"
DEFAULT_PARAMS: Dict[str, Any] = make_default_params(VARIANT_CODE)


def _build_raw_parts(p: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return build_variant_raw_parts(VARIANT_CODE, p=p)


def build_assembled_at_phase(
    phase: float = 0.0,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    return build_variant_assembled_at_phase(
        VARIANT_CODE, phase=phase, scale=scale, gait_mode=gait_mode, raw_cache=raw_cache, **kwargs
    )


def build_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    jaw_deg: float = 24.0,
    tail_yaw_deg: float = 0.0,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **extra: Any,
) -> Dict[str, Any]:
    return build_variant_servo_test(
        VARIANT_CODE,
        l_hip_deg=l_hip_deg,
        r_hip_deg=r_hip_deg,
        neck_yaw_deg=neck_yaw_deg,
        neck_pitch_deg=neck_pitch_deg,
        jaw_deg=jaw_deg,
        tail_yaw_deg=tail_yaw_deg,
        scale=scale,
        raw_cache=raw_cache,
        **extra,
    )


if __name__ == "__main__":
    run_variant_cli(VARIANT_CODE)
