#!/usr/bin/env python3
"""
build_utahraptor_varB_intellisaurus_sprint.py — #010 Utahraptor Variant B (`intellisaurus_gimbal`)
Intellisaurus-Inspired High-Tech Sprinter Raptor with Precision Nested Gimbal Collars,
Ribbed Flank Actuator Pods & Zero-Base-Box Wide Traction Sickle-Claw Pes B
(`ArchZ=5.00 mm`, raised Digit II `>= 12 mm`).

Distinct 3D Sculptural & Joint Differences (Variant B — `intellisaurus_gimbal`):
  1. Zero-Base-Box Wide Traction Sickle-Claw Pes B (`build_no_base_articulated_foot_pair(..., "B")`):
     - High-arched gothic metatarsal vault (`ArchZ ~ 5.0 mm`), exposed Intellisaurus nested
       gimbal collar rings around ankle/MTP joints, lateral traction pad ribs, wide splayed
       tripod (`1.26x W, 1.53x A`) + raised Digit II sickle killing claw (`~12.2 mm` clear).
  2. Ribbed Flank Actuator Pods (`rib_l`/`rib_r`):
     - High-tech Intellisaurus flared mid-flank actuator pods with 4 precision chamfered
       cooling/telemetry ribs + dorsal telemetry spine rail (100% self-supporting on rear bed!).
  3. Exposed Nested Gimbal Collar Rings (`neck_segs` & `tail_segs`):
     - Precision beveled nested-gimbal bands around each neck segment & tail collar rim.
  4. Actuator-Ribbed Femoral Pod (`femur_l`/`femur_r`) & Twin-Rail Sensor Brow (`skull`):
     - Precision raised longitudinal actuator ribs on outer thigh fairing + twin chamfered
       sensor rails along the cranial roof (`roof >= 2.15 mm`).
  5. Crisp Predatory Head-Tracking & Wide Sprint Stride (`apply_variant_kinematics(..., "B")`):
     - `1.25x` neck yaw tracking sweep, `0.95` horizon stabilization, `1.08x` stride amp,
       `1.12x` swing lift, `+-44 deg` toe curl, `32 deg` jaw roar.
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
from build_trex_v15_0_neck_swivel_muscle import _extrude_xz_polygon_checked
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

SLUG = "utahraptor_varB_intellisaurus_sprint"
VARIANT_CODE = "B"
VARIANT_TITLE = "#010 UTAHRAPTOR VAR-B: INTELLISAURUS SPRINT"
VARIANT_SUBTITLE = "Nested Gimbal Collars + Ribbed Flank Actuator Pods + Head-Tracking Sprint"
FOOT_SUBTITLE = "Zero-Base ArchZ=5.0mm | Raised Digit II Sickle >=12mm | Gimbal Collars & Traction Ribs | +-44 deg"
OUT_DIR = REPO / "outputs" / "bambu_products" / SLUG

COLOR_OVERRIDES = {
    "skull": (96, 134, 178),
    "jaw": (78, 112, 152),
    "rib": (86, 124, 168),
    "neck": (102, 142, 186),
    "tail": (82, 120, 164),
    "femur": (90, 128, 172),
    "tibia": (98, 136, 180),
    "foot_hub": (76, 118, 158),
    "toe_rack": (245, 158, 11),     # Amber-gold highlight on Intellisaurus traction sickle-claw pes
    "arm": (56, 189, 248),
}

DEFAULT_PARAMS: Dict[str, Any] = make_variant_default_params(VARIANT_CODE)


# ---------------------------------------------------------------------------
# VARIANT B — 3D SCULPTURAL PART OVERRIDES (`intellisaurus_gimbal`)
# ---------------------------------------------------------------------------
def build_varB_skull(p: Dict[str, Any]) -> trimesh.Trimesh:
    """Intellisaurus precision twin-rail dorsal telemetry brow & chamfered parietal housing."""
    base = build_utahraptor_skull_upper(p)
    adds = [base]
    # Twin parallel precision sensor rails along parietal cranium roof (adds solid thickness >= 2.15 mm!)
    for sy in (-1.0, 1.0):
        adds.append(mk_strut((-17.5, sy * 4.2, 34.4), (10.5, sy * 4.2, 34.4), r1=1.45, r2=1.35, sections=8))
        adds.append(mk_strut((10.5, sy * 4.2, 34.4), (30.0, sy * 5.8, 25.8), r1=1.25, r2=1.05, sections=8))
    return b_union(adds)


def build_varB_torso_clamshell(side: float = 1.0, rib_count: int = 8) -> trimesh.Trimesh:
    """Intellisaurus-inspired torso clamshell with flared ribbed flank actuator pod & dorsal telemetry rail."""
    s = 1.0 if side >= 0 else -1.0
    base = build_utahraptor_torso_clamshell(side=side, rib_count=rib_count)

    # Flared Intellisaurus mid-flank actuator pod (X = -34..+13, strictly clear of neck horn & pushrod!)
    # Self-supporting diamond/trapezoid profile in XZ so printing on X=-49.5 rear flange has 0% OH45!
    pod_xz = np.asarray([
        (-34.0, 27.5),
        (-24.0, 24.5),
        (8.0,   24.5),
        (14.0,  28.5),
        (8.0,   36.0),
        (-22.0, 35.8),
    ], dtype=np.float64)
    pod_base = _extrude_xz_polygon_checked(pod_xz, y_center=s * 32.0, y_thick=5.4)

    # 4 crisp chamfered Intellisaurus actuator cooling ribs sweeping along the flank pod (self-supporting in X!)
    adds = [base, pod_base]
    for z_rib in (26.2, 29.0, 31.8, 34.4):
        adds.append(mk_strut((-27.0, s * 34.6, z_rib), (9.0, s * 34.8, z_rib + 0.5), r1=1.15, r2=1.15, sections=8))

    # Precision twin-chamfer dorsal telemetry spine rail (clear of tail_0 turret!)
    adds.append(mk_strut((-36.0, s * 4.2, 37.2), (22.0, s * 4.2, 42.4), r1=1.45, r2=1.45, sections=8))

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


def build_varB_femur(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """Intellisaurus precision actuator-ribbed outer femoral fairing (strictly inside |Y| <= 51.6)."""
    s = 1.0 if side >= 0 else -1.0
    base = build_utahraptor_femur(side=side, leg_scale=leg_scale)
    kx, kz = FEMUR_VEC_UR[0] * leg_scale, FEMUR_VEC_UR[1] * leg_scale

    # 3 crisp parallel actuator ribs along outer thigh fairing (clear of hip R=11.8 & knee R=18.5 relief pockets!)
    L = math.hypot(kx, kz)
    ux, uz = kx / L, kz / L
    nx, nz = -uz, ux
    ribs = []
    for n_off in (-4.2, 0.0, 4.2):
        p0 = (ux * (0.28 * L) + nx * n_off, s * 50.6, uz * (0.28 * L) + nz * n_off)
        p1 = (ux * (0.64 * L) + nx * n_off, s * 50.6, uz * (0.64 * L) + nz * n_off)
        ribs.append(mk_strut(p0, p1, r1=1.15, r2=1.15, sections=8))

    merged = b_union([base, *ribs])
    # Re-apply hip/knee relief pockets to guarantee 0.000000 mm^3 clearance!
    cutters = [
        mk_cyl(11.8, 18.0, center=(0.0, s * 53.8, 0.0), axis="y", sections=24),
        mk_cyl(18.5, 18.0, center=(kx, s * 53.8, kz), axis="y", sections=26),
    ]
    return b_diff(merged, cutters)


def build_varB_neck_segment(idx: int, n_segs: int = 5) -> trimesh.Trimesh:
    """Intellisaurus exposed nested-gimbal collar band around each neck segment."""
    base = build_utahraptor_neck_segment(idx, n_segs)
    f = idx / max(1, n_segs - 1)
    ry = 17.6 - f * 4.8
    rz = 21.0 - f * 5.8
    pad_z_bot = -rz + 2.0

    # Twin lateral gimbal actuator collar bosses & dorsal bridge band (strictly within X in [-3.4, +3.4])
    adds = [base]
    for sy in (-1.0, 1.0):
        adds.append(mk_strut((0.0, sy * (ry - 0.3), -rz * 0.32), (0.0, sy * (ry + 0.5), rz * 0.42), r1=1.55, r2=1.45, sections=10))
    # Precision dorsal gimbal bridge bar
    adds.append(mk_strut((0.0, -(ry * 0.55), rz * 0.86), (0.0, (ry * 0.55), rz * 0.86), r1=1.35, r2=1.35, sections=10))

    # Flat bed trim at Z = pad_z_bot
    bed_trim = mk_box((40.0, 70.0, 14.0), center=(0.0, 0.0, pad_z_bot - 7.0))
    return b_diff(b_union(adds), [bed_trim])


def build_varB_tail_segment(idx: int, n_segs: int = 10) -> trimesh.Trimesh:
    """Intellisaurus precision gimbal-ribbed tail segment with crisp lateral telemetry ribs."""
    base = build_utahraptor_tail_segment(idx, n_segs)
    f = idx / max(1, n_segs - 1)
    seg_len = TAIL_SEG_LEN_BASE_UR - f * TAIL_SEG_LEN_TAPER_UR
    w_y = 19.0 * ((1.0 - f) ** 1.10) + 7.2
    h_z = 27.5 * ((1.0 - f) ** 1.35) + 9.2
    ry, rz = 0.5 * w_y, 0.5 * h_z
    bed_y = 0.74 * ry

    # Precision gimbal collar ring bead near rear collar lip (on exposed -Y flank & dorsal crest, trimmed at +Y=bed_y!)
    x_ring = -0.32 * seg_len
    ring_rib = mk_strut((x_ring, -ry * 0.82, -rz * 0.52), (x_ring, -ry * 0.82, rz * 0.62), r1=1.15, r2=1.15, sections=8)
    dorsal_rail = mk_strut((-0.44 * seg_len, 0.0, rz + 0.6), (0.10 * seg_len, 0.0, rz + 0.6), r1=1.1, r2=1.1, sections=8)
    bed_trim = mk_box((seg_len + 36.0, 16.0, h_z + 32.0), center=(-3.0, bed_y + 8.0, 0.0))
    return b_diff(b_union([base, ring_rib, dorsal_rail]), [bed_trim])


# ---------------------------------------------------------------------------
# PUBLIC STUDIO API (`_build_raw_parts`, `build_assembled_at_phase`, `build_servo_test`)
# ---------------------------------------------------------------------------
def _build_raw_parts(p: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    params = {**DEFAULT_PARAMS, **(p or {})}
    return build_variant_raw_parts_base(
        params,
        variant_code=VARIANT_CODE,
        skull_builder=build_varB_skull,
        torso_builder=build_varB_torso_clamshell,
        femur_builder=build_varB_femur,
        neck_builder=build_varB_neck_segment,
        tail_builder=build_varB_tail_segment,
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
