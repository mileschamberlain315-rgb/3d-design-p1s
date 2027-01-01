#!/usr/bin/env python3
"""
build_trex_varA_tendon_apex.py — #006 Adult Apex T-Rex Variant A: Internal Tendon Apex (SPEC v007)

Joints / Shape / Motion:
  - Sleek Internal-Tendon Organic Monocoque (`variant="A"`), streamlined dorsal tendon grooves
    on skull, 6-segment neck, torso clamshells, and aerodynamic femoral cowls.
  - Zero-Base-Box Articulated Pes A (`ArchZ=6.6 mm > 3.5 mm`, 1.24x wider 28 deg splayed tripod,
    45 deg lift-off / +-42 deg curl, dorsal tendon flexion groove, ZERO flat base box).
  - Smooth predatory stalking stride + 0.85 head-horizon stabilization.
  - Exports 15 Bambu Lab P1S plates (.stl + .3mf), assembled.stl, preview.png (with foot close-up),
    and metrics.json into `outputs/bambu_products/trex_varA_tendon_apex/`.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional

_VARIANTS_DIR = Path(__file__).resolve().parent
if str(_VARIANTS_DIR) not in sys.path:
    sys.path.insert(0, str(_VARIANTS_DIR))

from _trex_adult_variant_engine import (
    REPO,
    build_variant_assembled_at_phase,
    build_variant_raw_parts,
    build_variant_servo_test,
    make_variant_default_params,
    run_variant_cli,
)

VARIANT = "A"
SLUG = "trex_varA_tendon_apex"
TITLE = "#006 Adult Apex T-Rex — Variant A: Internal Tendon Apex (SPEC v007)"
TITLE_SHORT = "T-REX VAR A (TENDON APEX)"
OUT = REPO / "outputs" / "bambu_products" / SLUG

DEFAULT_PARAMS: Dict[str, Any] = make_variant_default_params(VARIANT)


def _build_raw_parts(p: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return build_variant_raw_parts(VARIANT, p)


def build_assembled_at_phase(
    phase: float = 0.0,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    return build_variant_assembled_at_phase(
        VARIANT, phase=phase, scale=scale, gait_mode=gait_mode, raw_cache=raw_cache, **kwargs
    )


def build_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    jaw_deg: float = 14.0,
    tail_yaw_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **_extra: Any,
) -> Dict[str, Any]:
    return build_variant_servo_test(
        VARIANT,
        l_hip_deg=l_hip_deg,
        r_hip_deg=r_hip_deg,
        neck_yaw_deg=neck_yaw_deg,
        neck_pitch_deg=neck_pitch_deg,
        jaw_deg=jaw_deg,
        tail_yaw_deg=tail_yaw_deg,
        tail_pitch_deg=tail_pitch_deg,
        hip_splay_deg=hip_splay_deg,
        scale=scale,
        raw_cache=raw_cache,
        **_extra,
    )


def main() -> None:
    run_variant_cli(VARIANT, SLUG, TITLE, TITLE_SHORT, OUT)


if __name__ == "__main__":
    main()
