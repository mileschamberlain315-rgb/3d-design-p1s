#!/usr/bin/env python3
"""
build_utahraptor_varC_sickle_biomech.py — #010 Utahraptor Variant C (`biomech_muscular`)
Aggressive Hyper-Muscular Pack-Hunter Raptor with Bold Dorsal Quill/Osteoderm Crest,
Reinforced Caudofemoralis Thighs & Zero-Base-Box Articulated Sickle-Claw Pes C
(`ArchZ=5.29 mm`, raised Digit II `>= 12 mm`).

Distinct 3D Sculptural & Joint Differences (Variant C — `biomech_muscular`):
  1. Zero-Base-Box Articulated Sickle-Claw Pes C (`build_no_base_articulated_foot_pair(..., "C")`):
     - Highest gothic metatarsal arch (`ArchZ ~ 5.3 mm`), twin dorsal extensor tendon ridges,
       armored calcaneal spur, aggressive osteoderm toe crests, `1.18x` enlarged raised Digit II
       sickle killing claw (`~12.1 mm` clear), widest tripod (`1.30x W, 1.62x A`).
  2. Bold Dorsal Quill/Osteoderm Crest & Muscular Haunch Plates (`rib_l`/`rib_r`):
     - Sculpted interlocking dorsal osteoderm scutes running along the spine (self-supporting
       swept quill wedges, `0%` OH45 on rear-flange print!) + muscular haunch armor fairing.
  3. Reinforced Caudofemoralis Thighs (`femur_l`/`femur_r`):
     - Bold twin muscular extensor tendon cords + armored anterior femoral crest (within
       `|Y| <= 51.8` & clear of hip/knee relief pockets!).
  4. Pack-Hunter Osteoderm Skull Crest (`skull`), Armored Neck Quills (`neck_segs`) &
     Plumed Whip Tail (`tail_segs`):
     - Raised lacrimal predator horns + dorsal osteoderm spine crest across skull, 5-seg neck,
       and 10-seg whip tail with flared distal raptor feather-fan crest!
  5. Dramatic High-Lift Leap Stride & Deep S-Curve Whip Tail (`apply_variant_kinematics(..., "C")`):
     - `1.05x` longer cursorial legs, `1.16x` stride amp, `1.22x` high-lift swing, `1.32x`
       whip-tail S-wave, `+-46 deg` toe curl, `40 deg` full predator roar.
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

SLUG = "utahraptor_varC_sickle_biomech"
VARIANT_CODE = "C"
VARIANT_TITLE = "#010 UTAHRAPTOR VAR-C: SICKLE BIOMECH APEX"
VARIANT_SUBTITLE = "Dorsal Quill/Osteoderm Crest + Caudofemoralis Thighs + High-Lift Whip Tail"
FOOT_SUBTITLE = "Zero-Base ArchZ=5.3mm | 1.18x Sickle Blade >=12mm | Twin Tendon Ridges | +-46 deg"
OUT_DIR = REPO / "outputs" / "bambu_products" / SLUG

COLOR_OVERRIDES = {
    "skull": (168, 86, 78),
    "jaw": (142, 68, 62),
    "rib": (156, 78, 70),
    "neck": (162, 82, 74),
    "tail": (148, 72, 66),
    "femur": (158, 80, 72),
    "tibia": (166, 88, 80),
    "foot_hub": (136, 66, 60),
    "toe_rack": (244, 114, 182),    # Crimson-rose highlight on enlarged sickle-claw biomech pes
    "arm": (250, 204, 21),
}

DEFAULT_PARAMS: Dict[str, Any] = make_variant_default_params(VARIANT_CODE)


# ---------------------------------------------------------------------------
# VARIANT C — 3D SCULPTURAL PART OVERRIDES (`biomech_muscular`)
# ---------------------------------------------------------------------------
def build_varC_skull(p: Dict[str, Any]) -> trimesh.Trimesh:
    """Hyper-muscular pack-hunter skull with raised lacrimal brow horns & armored dorsal osteoderms."""
    base = build_utahraptor_skull_upper(p)
    adds = [base]
    # Raised predator lacrimal brow horns (self-supporting along +X nose-up skull print!)
    for sy in (-1.0, 1.0):
        adds.append(mk_strut((10.0, sy * 11.8, 23.5), (29.0, sy * 10.6, 26.8), r1=2.6, r2=1.4, sections=10))
    # Armored dorsal parietal osteoderm crest ridge (strictly above jaw_mg90s Z_top=32.25!)
    crest_nodes = [
        (-17.0, 0.0, 35.2, 2.5),
        (-5.0,  0.0, 36.6, 2.4),
        (8.0,   0.0, 36.0, 2.1),
        (24.0,  0.0, 28.4, 2.0),
        (46.0,  0.0, 23.2, 1.7),
    ]
    for i in range(len(crest_nodes) - 1):
        p0, r0 = crest_nodes[i][:3], crest_nodes[i][3]
        p1, r1 = crest_nodes[i + 1][:3], crest_nodes[i + 1][3]
        adds.append(mk_strut(p0, p1, r1=r0, r2=r1, sections=10))
    jx, jy, jz = JAW_MG90S_SCALED_CENTER_UR
    ez = JAW_MG90S_EARS_SCALED_Z_UR
    return b_diff(b_union(adds), [
        mk_box((23.6, 13.0, 29.5), center=(jx, jy, jz)),
        mk_box((33.4, 13.0, 4.0), center=(jx, jy, ez)),
    ])


def build_varC_torso_clamshell(side: float = 1.0, rib_count: int = 8) -> trimesh.Trimesh:
    """Hyper-muscular pack-hunter torso clamshell with bold dorsal quill/osteoderm crest & haunch armor."""
    s = 1.0 if side >= 0 else -1.0
    base = build_utahraptor_torso_clamshell(side=side, rib_count=rib_count)
    adds = [base]

    # Bold segmented dorsal quill/osteoderm crest anchored deeply into spine (0 floating shells, 0% OH45!)
    quill_xs = [-34.0, -24.0, -14.0, -4.0, 6.0, 16.0]
    for qx in quill_xs:
        u = qx / 48.0
        z_spine = max(34.5, 44.8 - 10.2 * u * u)
        adds.append(mk_strut((qx - 4.5, s * 3.2, z_spine - 2.4), (qx + 4.5, s * 2.4, z_spine + 4.0), r1=2.6, r2=1.1, sections=10))

    # Muscular caudofemoralis haunch & pectoral armor plates on outer flank (clear of neck horn & M3 rear bore!)
    adds.append(mk_strut((-38.0, s * 31.8, 28.5), (-14.0, s * 34.4, 31.2), r1=3.0, r2=3.4, sections=12))
    adds.append(mk_strut((-14.0, s * 34.4, 31.2), (12.0, s * 34.0, 31.8), r1=3.4, r2=2.8, sections=12))

    merged = b_union(adds)
    horn_clr_cyl = mk_cyl(
        NECK_SERVO_HORN_R_M1 + 3.8, 22.0,
        center=(NECK_SERVO_X_M1, s * 39.5, NECK_SERVO_SPLINE_Z_M1),
        axis="y", sections=32,
    )
    horn_clr_mask = mk_box((60.0, 24.0, 32.0), center=(NECK_SERVO_X_M1, s * 39.5, 30.0))
    horn_clr_notch = trimesh.boolean.intersection([horn_clr_cyl, horn_clr_mask], engine="manifold")
    cutters = [
        horn_clr_notch,
        mk_cyl(15.6, 90.0, center=(TAIL_YAW_X_M1, 0.0, 14.0), axis="z", sections=32),
        mk_cyl(M3_BORE_R_M1, 20.0, center=(-32.0, s * 28.0, 22.0), axis="y", sections=12),
        mk_cyl(M3_BORE_R_M1, 20.0, center=(26.0, s * 28.0, 22.0), axis="y", sections=12),
        mk_box((20.0, 100.0, 120.0), center=(-59.5, 0.0, 15.0)),
        mk_box((140.0, 1.2, 120.0), center=(0.0, 0.0, 15.0)),
    ]
    return b_diff(merged, cutters)


def build_varC_femur(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """Reinforced hyper-muscular caudofemoralis thigh with bold twin muscular tendon cords."""
    s = 1.0 if side >= 0 else -1.0
    base = build_utahraptor_femur(side=side, leg_scale=leg_scale)
    kx, kz = FEMUR_VEC_UR[0] * leg_scale, FEMUR_VEC_UR[1] * leg_scale

    # Bold twin caudofemoralis muscular cords tucked cleanly inside |Y| <= 49.0 (clears upper_para_link at |Y|=49.3!)
    L = math.hypot(kx, kz)
    ux, uz = kx / L, kz / L
    nx, nz = -uz, ux
    cords = [
        mk_strut(
            (ux * (0.24 * L) + nx * 4.8, s * 47.4, uz * (0.24 * L) + nz * 4.8),
            (ux * (0.64 * L) + nx * 3.6, s * 47.6, uz * (0.64 * L) + nz * 3.6),
            r1=1.6, r2=1.4, sections=12,
        ),
        mk_strut(
            (ux * (0.26 * L) - nx * 2.2, s * 47.0, uz * (0.26 * L) - nz * 2.2),
            (ux * (0.60 * L) - nx * 1.8, s * 47.0, uz * (0.60 * L) - nz * 1.8),
            r1=1.5, r2=1.4, sections=12,
        ),
    ]
    merged = b_union([base, *cords])
    cutters = [
        mk_cyl(11.8, 18.0, center=(0.0, s * 53.8, 0.0), axis="y", sections=24),
        mk_cyl(20.4 * max(1.0, leg_scale), 18.0, center=(kx, s * 53.8, kz), axis="y", sections=26),
    ]
    return b_diff(merged, cutters)


def build_varC_neck_segment(idx: int, n_segs: int = 5) -> trimesh.Trimesh:
    """Hyper-muscular neck segment with bold interlocking dorsal osteoderm quill crest."""
    base = build_utahraptor_neck_segment(idx, n_segs)
    f = idx / max(1, n_segs - 1)
    rz = 21.0 - f * 5.8
    # Bold swept dorsal osteoderm quill spine (strictly within X in [-3.8, +3.8], self-supporting!)
    quill = mk_strut((-3.6, 0.0, rz + 0.8), (3.4, 0.0, rz + 4.8 - 0.8 * f), r1=2.3 - 0.3 * f, r2=1.1 - 0.15 * f, sections=10)
    return b_union([base, quill])


def build_varC_tail_segment(idx: int, n_segs: int = 10) -> trimesh.Trimesh:
    """Aggressive biomech whip-tail segment with dorsal osteoderm spines & flared distal raptor fan."""
    base = build_utahraptor_tail_segment(idx, n_segs)
    f = idx / max(1, n_segs - 1)
    seg_len = TAIL_SEG_LEN_BASE_UR - f * TAIL_SEG_LEN_TAPER_UR
    w_y = 19.0 * ((1.0 - f) ** 1.10) + 7.2
    h_z = 27.5 * ((1.0 - f) ** 1.35) + 9.2
    ry, rz = 0.5 * w_y, 0.5 * h_z
    bed_y = 0.74 * ry

    adds = [base]
    # Prominent dorsal osteoderm spine ridge (swept cleanly behind front tapered lip!)
    adds.append(mk_strut((-0.44 * seg_len, 0.0, rz + 0.6), (0.08 * seg_len, 0.0, rz + 2.8 - 0.6 * f), r1=1.7, r2=1.1, sections=10))
    # Flared distal raptor whip-tail feather fan crest on last 3 segments (tail_7..9)
    if idx >= n_segs - 3:
        adds.append(mk_strut((-0.42 * seg_len, -ry * 0.85, 0.0), (0.05 * seg_len, -ry * 1.18, 0.0), r1=2.2, r2=1.5, sections=10))

    bed_trim = mk_box((seg_len + 36.0, 16.0, h_z + 32.0), center=(-3.0, bed_y + 8.0, 0.0))
    return b_diff(b_union(adds), [bed_trim])


# ---------------------------------------------------------------------------
# PUBLIC STUDIO API (`_build_raw_parts`, `build_assembled_at_phase`, `build_servo_test`)
# ---------------------------------------------------------------------------
def _build_raw_parts(p: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    params = {**DEFAULT_PARAMS, **(p or {})}
    return build_variant_raw_parts_base(
        params,
        variant_code=VARIANT_CODE,
        skull_builder=build_varC_skull,
        torso_builder=build_varC_torso_clamshell,
        femur_builder=build_varC_femur,
        neck_builder=build_varC_neck_segment,
        tail_builder=build_varC_tail_segment,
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
