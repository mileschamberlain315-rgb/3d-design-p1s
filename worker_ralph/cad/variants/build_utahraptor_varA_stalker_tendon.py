#!/usr/bin/env python3
"""
build_utahraptor_varA_stalker_tendon.py — #010 Utahraptor Variant A (`tendon_apex`)
Sleek Aerodynamic Stalker Raptor with Concealed Internal Tendon Spine &
Zero-Base-Box Articulated Sickle-Claw Pes A (`ArchZ=4.91 mm`, raised Digit II `>= 12 mm`).

Distinct 3D Sculptural & Joint Differences (Variant A — `tendon_apex`):
  1. Zero-Base-Box Articulated Sickle-Claw Pes A (`build_no_base_articulated_foot_pair(..., "A")`):
     - High-arched gothic metatarsal vault (`ArchZ ~ 4.9 mm`), dorsal flexion tendon groove,
       wide splayed walking Digits III & IV + raised Digit II sickle killing claw (`~12.2 mm` clear).
  2. Aerodynamic Stalker Torso Fairing (`rib_l`/`rib_r`):
     - Streamlined concealed-tendon longitudinal flank aero-grooves + sleek continuous dorsal
       tendon spine keel (slim low-drag predator silhouette).
  3. Contoured Tendon-Grooved Femoral Shroud (`femur_l`/`femur_r`):
     - Sculpted longitudinal extensor tendon channel recessed cleanly into the outer thigh dome.
  4. Sleek Aero-Crest Raptor Skull (`skull`) & Swept Plume Neck (`neck_segs`):
     - Low-profile aerodynamic nasal-to-parietal ridge + swept dorsal tendon spine along the 5-seg neck.
  5. Fluid Stealth Stalk Kinematics (`apply_variant_kinematics(..., "A")`):
     - Horizon-stabilized (`0.85`) stalking stride, `45 deg` foot peel, `+-42 deg` toe curl,
       smooth `26 deg` predator bite cadence.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np
import trimesh

_VARIANTS_DIR = Path(__file__).resolve().parent
_CAD_DIR = _VARIANTS_DIR.parent
REPO = _CAD_DIR.parents[1]
for _p in (str(_VARIANTS_DIR), str(_CAD_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from build_trex_v7_2_bench_ready import b_diff, b_union, mk_box, mk_cyl, mk_strut
from build_trex_compact_m1_65pct import (
    M3_BORE_R_M1,
    NECK_SERVO_HORN_R_M1,
    NECK_SERVO_SPLINE_Z_M1,
    NECK_SERVO_X_M1,
    TAIL_YAW_X_M1,
)
from build_utahraptor_v1_0 import (
    FEMUR_VEC_UR,
    JAW_MG90S_EARS_SCALED_Z_UR,
    JAW_MG90S_SCALED_CENTER_UR,
    SKULL_SCALE_UR,
    TAIL_SEG_LEN_BASE_UR,
    TAIL_SEG_LEN_TAPER_UR,
    build_utahraptor_femur,
    build_utahraptor_neck_segment,
    build_utahraptor_skull_upper,
    build_utahraptor_tail_segment,
    build_utahraptor_torso_clamshell,
)
from _utahraptor_variant_engine import (
    assemble_variant_walker,
    build_variant_raw_parts_base,
    build_variant_servo_test,
    make_variant_default_params,
    run_variant_cli,
)

SLUG = "utahraptor_varA_stalker_tendon"
VARIANT_CODE = "A"
VARIANT_TITLE = "#010 UTAHRAPTOR VAR-A: STALKER TENDON APEX"
VARIANT_SUBTITLE = "Sleek Aero Stalker Fairing + Tendon Grooves + Horizon-Stabilized Stalk Gait"
FOOT_SUBTITLE = "Zero-Base ArchZ=4.9mm | Raised Digit II Sickle >=12mm | Dorsal Tendon Groove | +-42 deg"
OUT_DIR = REPO / "outputs" / "bambu_products" / SLUG

COLOR_OVERRIDES = {
    "skull": (88, 152, 138),
    "jaw": (72, 128, 116),
    "rib": (78, 136, 124),
    "neck": (84, 142, 130),
    "tail": (74, 130, 118),
    "femur": (80, 138, 126),
    "tibia": (88, 146, 134),
    "foot_hub": (64, 126, 118),
    "toe_rack": (56, 189, 248),     # Cyan-teal highlight on stalker sickle-claw pes
    "arm": (250, 204, 21),
}

DEFAULT_PARAMS: Dict[str, Any] = make_variant_default_params(VARIANT_CODE)


# ---------------------------------------------------------------------------
# VARIANT A — 3D SCULPTURAL PART OVERRIDES (`tendon_apex`)
# ---------------------------------------------------------------------------
def build_varA_skull(p: Dict[str, Any]) -> trimesh.Trimesh:
    """Sleek aerodynamic stalker skull with continuous swept nasal-to-parietal aero keel."""
    base = build_utahraptor_skull_upper(p)
    # Continuous low-drag aerodynamic dorsal nasal keel (strictly above jaw_mg90s Z_top=32.25!)
    keel_pts = [
        (-16.5, 0.0, 35.0),
        (10.0,  0.0, 35.0),
        (28.0,  0.0, 27.0),
        (54.0,  0.0, 21.8),
        (72.0,  0.0, 17.5),
    ]
    struts = [
        mk_strut(keel_pts[i], keel_pts[i + 1], r1=2.0 - 0.25 * i, r2=1.8 - 0.25 * i, sections=10)
        for i in range(len(keel_pts) - 1)
    ]
    jx, jy, jz = JAW_MG90S_SCALED_CENTER_UR
    ez = JAW_MG90S_EARS_SCALED_Z_UR
    return b_diff(b_union([base, *struts]), [
        mk_box((23.6, 13.0, 29.5), center=(jx, jy, jz)),
        mk_box((33.4, 13.0, 4.0), center=(jx, jy, ez)),
    ])


def build_varA_torso_clamshell(side: float = 1.0, rib_count: int = 8) -> trimesh.Trimesh:
    """Aerodynamic stalker torso clamshell with sleek dorsal tendon spine & sculpted aero flank channel."""
    s = 1.0 if side >= 0 else -1.0
    base = build_utahraptor_torso_clamshell(side=side, rib_count=rib_count)

    # Streamlined longitudinal dorsal tendon keel (clear of tail_0 turret & neck horn!)
    spine_ridge = mk_strut((-36.0, s * 2.4, 37.8), (18.0, s * 2.4, 43.2), r1=1.6, r2=1.8, sections=10)
    spine_front = mk_strut((18.0, s * 2.4, 43.2), (32.0, s * 2.4, 39.8), r1=1.8, r2=1.2, sections=10)
    # Sleek lateral aerodynamic tendon bead along upper flank (stops cleanly at X=+14 before neck horn!)
    flank_bead = mk_strut((-38.0, s * 31.2, 27.5), (14.0, s * 32.8, 29.8), r1=1.4, r2=1.5, sections=10)

    merged = b_union([base, spine_ridge, spine_front, flank_bead])
    # Re-apply precision clearance cutters (neck horn sweep, tail turret, M3 bores, bed & midline)
    horn_clr_cyl = mk_cyl(
        NECK_SERVO_HORN_R_M1 + 3.8, 22.0,
        center=(NECK_SERVO_X_M1, s * 39.5, NECK_SERVO_SPLINE_Z_M1),
        axis="y", sections=32,
    )
    horn_clr_mask = mk_box((60.0, 24.0, 32.0), center=(NECK_SERVO_X_M1, s * 39.5, 30.0))
    horn_clr_notch = trimesh.boolean.intersection([horn_clr_cyl, horn_clr_mask], engine="manifold")
    aero_groove = mk_strut((-36.0, s * 33.8, 24.0), (12.0, s * 35.0, 26.2), r1=1.35, r2=1.35, sections=10)
    cutters = [
        aero_groove,
        horn_clr_notch,
        mk_cyl(15.6, 90.0, center=(TAIL_YAW_X_M1, 0.0, 14.0), axis="z", sections=32),
        mk_cyl(M3_BORE_R_M1, 20.0, center=(-32.0, s * 28.0, 22.0), axis="y", sections=12),
        mk_cyl(M3_BORE_R_M1, 20.0, center=(26.0, s * 28.0, 22.0), axis="y", sections=12),
        mk_box((20.0, 100.0, 120.0), center=(-59.5, 0.0, 15.0)),
        mk_box((140.0, 1.2, 120.0), center=(0.0, 0.0, 15.0)),
    ]
    return b_diff(merged, cutters)


def build_varA_femur(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """Sleek stalker femur with sculpted longitudinal tendon-flexion channel on outer thigh dome."""
    s = 1.0 if side >= 0 else -1.0
    base = build_utahraptor_femur(side=side, leg_scale=leg_scale)
    kx, kz = FEMUR_VEC_UR[0] * leg_scale, FEMUR_VEC_UR[1] * leg_scale
    # Recessed sleek tendon channel along the outer thigh fairing (clear of hip/knee bores!)
    p0 = (kx * 0.28, s * 51.4, kz * 0.28 + 3.0)
    p1 = (kx * 0.70, s * 51.4, kz * 0.70 + 2.0)
    groove = mk_strut(p0, p1, r1=1.6, r2=1.4, sections=10)
    return b_diff(base, [groove])


def build_varA_neck_segment(idx: int, n_segs: int = 5) -> trimesh.Trimesh:
    """Concealed-tendon stalker neck segment with sleek elongated dorsal aero-fin."""
    base = build_utahraptor_neck_segment(idx, n_segs)
    f = idx / max(1, n_segs - 1)
    rz = 21.0 - f * 5.8
    # Sleek forward-swept aerodynamic tendon fin along dorsal spine (strictly within X in [-4.0, +4.0])
    fin = mk_strut((-3.8, 0.0, rz + 1.2), (3.8, 0.0, rz + 2.6), r1=1.4 - 0.2 * f, r2=1.0 - 0.15 * f, sections=10)
    return b_union([base, fin])


def build_varA_tail_segment(idx: int, n_segs: int = 10) -> trimesh.Trimesh:
    """Sleek aerodynamic stalker rod-tail segment with crisp dorsal tendon keel."""
    base = build_utahraptor_tail_segment(idx, n_segs)
    f = idx / max(1, n_segs - 1)
    seg_len = TAIL_SEG_LEN_BASE_UR - f * TAIL_SEG_LEN_TAPER_UR
    w_y = 19.0 * ((1.0 - f) ** 1.10) + 7.2
    h_z = 27.5 * ((1.0 - f) ** 1.35) + 9.2
    ry, rz = 0.5 * w_y, 0.5 * h_z
    bed_y = 0.74 * ry
    keel = mk_strut((-0.44 * seg_len, 0.0, rz + 0.5), (0.14 * seg_len, 0.0, rz + 0.9), r1=1.2, r2=0.9, sections=10)
    bed_trim = mk_box((seg_len + 36.0, 16.0, h_z + 32.0), center=(-3.0, bed_y + 8.0, 0.0))
    return b_diff(b_union([base, keel]), [bed_trim])


# ---------------------------------------------------------------------------
# PUBLIC STUDIO API (`_build_raw_parts`, `build_assembled_at_phase`, `build_servo_test`)
# ---------------------------------------------------------------------------
def _build_raw_parts(p: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    params = {**DEFAULT_PARAMS, **(p or {})}
    return build_variant_raw_parts_base(
        params,
        variant_code=VARIANT_CODE,
        skull_builder=build_varA_skull,
        torso_builder=build_varA_torso_clamshell,
        femur_builder=build_varA_femur,
        neck_builder=build_varA_neck_segment,
        tail_builder=build_varA_tail_segment,
    )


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
        p["duty_factor"] = 0.54
    return assemble_variant_walker(
        slug=SLUG,
        variant_code=VARIANT_CODE,
        variant_title=VARIANT_TITLE,
        variant_subtitle=VARIANT_SUBTITLE,
        foot_subtitle=FOOT_SUBTITLE,
        color_overrides=COLOR_OVERRIDES,
        default_params=DEFAULT_PARAMS,
        raw_builder=_build_raw_parts,
        out_dir=OUT_DIR,
        params=p,
        export_plates=False,
        raw_cache=raw_cache,
    )


def build_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    jaw_deg: float = 16.0,
    tail_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **_extra: Any,
) -> Dict[str, Any]:
    return build_variant_servo_test(
        variant_code=VARIANT_CODE,
        default_params=DEFAULT_PARAMS,
        raw_builder=_build_raw_parts,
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
        **_extra,
    )


def main() -> None:
    run_variant_cli(
        slug=SLUG,
        variant_code=VARIANT_CODE,
        variant_title=VARIANT_TITLE,
        variant_subtitle=VARIANT_SUBTITLE,
        foot_subtitle=FOOT_SUBTITLE,
        color_overrides=COLOR_OVERRIDES,
        default_params=DEFAULT_PARAMS,
        raw_builder=_build_raw_parts,
        out_dir=OUT_DIR,
    )


if __name__ == "__main__":
    main()
