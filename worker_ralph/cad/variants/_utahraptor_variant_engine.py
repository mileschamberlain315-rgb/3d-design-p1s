#!/usr/bin/env python3
"""
_utahraptor_variant_engine.py — Shared Kinematic, P1S Plate Export, Preview Renderer &
SPEC v007 Verification Engine for all 3 High-Tech #010 Utahraptor Variants (A, B, C).

Features:
  - Drop-in Zero-Base-Box Articulated Sickle-Claw Feet (`build_no_base_articulated_foot_pair`)
    with open arched daylight (`ArchZ >= 4.9 mm`, ZERO flat base box!) and raised Digit II
    killing claw (`>= 12.0 mm` ground clearance).
  - Distinct `apply_variant_kinematics` motion profiles per variant (stride amp, swing lift,
    neck yaw/pitch tracking, horizon stabilization, tail whip S-curve, jaw roar, toe curl).
  - Complete Bambu Lab P1S 9-plate `.stl` + `.3mf` export (ALL `<= 220 mm`, `100%` watertight,
    `max_oh45 <= 12.0%`), `assembled.stl`, 4-panel `preview.png` (side + 3/4 + head/torso
    detail + zero-base sickle-claw foot close-up), and `metrics.json`.
  - Full SPEC v007 gate verification (Watertight, <=220mm, OH45<=12%, Negative Cutters,
    LiPo fit, 6-Servo + Dynamic Jaw fit, Partition Walls >=2.0mm skull, Walk/Run 0.000000 mm^3
    collision, 6-Servo Bench Sweep 0.000000 mm^3, Open Through-Bores, ArchZ > 3.5 mm,
    Sickle Claw >= 12.0 mm, 20/20 Walk & Run Stability PASS).
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
import trimesh

_VARIANTS_DIR = Path(__file__).resolve().parent
_CAD_DIR = _VARIANTS_DIR.parent
REPO = _CAD_DIR.parents[1]
_PROD_STUDIO = REPO / "product_studio"
for _p in (str(_VARIANTS_DIR), str(_CAD_DIR), str(_PROD_STUDIO)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from build_trex_v7_2_bench_ready import (
    TREX_BIOMECH_CONSTANTS,
    b_diff,
    b_union,
    mk_box,
    mk_cyl,
    place_on_bed,
)
from build_trex_v8_1_proportions_fluid import _ray_hits_mesh, _rot2
from build_trex_v15_0_neck_swivel_muscle import _extrude_xz_polygon_checked
from build_trex_compact_m1_65pct import (
    ARC_SLOT_MAX_DEG_M1,
    ARC_SLOT_MIN_DEG_M1,
    ARC_SLOT_RADIUS_M1,
    BELLY_MOUNT_Z_M1,
    FEMUR_CAM_PIN_LOCAL_XZ_M1,
    HIP_ANCHOR_OFF_M1,
    HIP_SHAFT_X_M1,
    HIP_SHAFT_Z_M1,
    LIPO_CENTER_BODY_M1,
    LIPO_SIZE_M1,
    NECK_PITCH_X_M1,
    NECK_PITCH_Z_M1,
    NECK_PUSHROD_SERVO_Y_M1,
    NECK_SERVO_HORN_R_M1,
    NECK_SERVO_SPLINE_Z_M1,
    NECK_SERVO_X_M1,
    NECK_YAW_X_M1,
    REF_SHIFT_X_M1,
    REF_SHIFT_Y_M1,
    SHOULDER_MOUNT_X_M1,
    SHOULDER_MOUNT_Y_M1,
    SHOULDER_MOUNT_Z_M1,
    TAIL_0_PIVOT_OFFSET_X_M1,
    TAIL_YAW_X_M1,
    TAIL_YAW_Z_M1,
    Y_PARA_IN_M1,
    Y_PARA_OUT_M1,
    Y_PUSH_IN_M1,
    Y_PUSH_OUT_M1,
    Y_FEMUR_IN_M1,
    Y_FEMUR_OUT_M1,
    Y_TIBIA_IN_M1,
    Y_TIBIA_OUT_M1,
    _arc_point_xz_m1,
    _build_arc_strip_xz_m1,
    _pose_pushrod_between_m1,
    _solve_bilateral_horn_angle_m1,
    build_compact_m1_belly_fairing,
    build_compact_m1_chassis_core,
    build_compact_m1_coupon_varABC,
    build_compact_m1_hip_bearing_cap,
    build_compact_m1_hip_drive_coupler,
    build_compact_m1_m3_spacer_sprue,
    build_compact_m1_neck_pushrod,
    build_compact_m1_neck_swivel_yoke,
    build_compact_m1_neck_thrust_strap,
    build_compact_m1_pushrod_or_para,
    get_compact_m1_chassis_named_cutters,
)
from build_utahraptor_v1_0 import (
    CRANK_OFF_UR,
    DEFAULT_UTAHRAPTOR_V1_0_PARAMS,
    DRIVETRAIN_BENCH_STATUS_UTAHRAPTOR,
    FEMUR_LEN_UR,
    FEMUR_VEC_UR,
    FOOT_ANKLE_Z_UR,
    FOOT_CENTER_Y_UR,
    FOOT_HUB_PLANTAR_PIN_XZ_UR,
    JAW_MG90S_EARS_SCALED_Z_UR,
    JAW_MG90S_SCALED_CENTER_UR,
    LOWER_PARA_OFF_UR,
    META_LEN_UR,
    META_VEC_UR,
    NECK_HORN_EYE_Y_UR,
    NECK_HORN_Z_UR,
    NECK_PITCH_RUN_AMP_UR,
    NECK_PITCH_WALK_AMP_UR,
    NECK_PUSHROD_LEN_UR,
    NECK_S_CURVE_RUN_UR,
    NECK_S_CURVE_WALK_UR,
    NECK_SEG_PITCH_UR,
    NECK_YAW_RUN_AMP_UR,
    NECK_YAW_WALK_AMP_UR,
    SKULL_SCALE_UR,
    TAIL_SEG_LEN_BASE_UR,
    TAIL_SEG_LEN_TAPER_UR,
    TIBIA_LEN_UR,
    TIBIA_VEC_UR,
    TOE_HINGE_X_UR,
    TOE_HINGE_Z_UR,
    TOE_RACK_PLANTAR_PIN_XZ_UR,
    UPPER_PARA_OFF_UR,
    _solve_2dof_hip_knee_ur,
    build_utahraptor_forearm,
    build_utahraptor_heel_bellcrank,
    build_utahraptor_hip_crank,
    build_utahraptor_jaw_lower,
    build_utahraptor_knee_bellcrank,
    build_utahraptor_metatarsus,
    build_utahraptor_real_servo_envelopes,
    build_utahraptor_tibia,
    get_rc_hardware_masses_utahraptor_v1_0,
)
from high_tech_theropod_feet_and_joints import (
    apply_variant_kinematics,
    build_no_base_articulated_foot_pair,
    get_species_foot_config,
    get_variant_spec,
    verify_no_base_foot,
)
from omni_articulation_and_postures import (
    POSTURE_MODES,
    apply_omni_leg_splay_transform,
    apply_omni_neck_pose,
    apply_omni_tail_pose,
    apply_splayed_foot_leveling,
    augment_omni_telemetry,
    compute_omni_leg_kinematics,
    compute_omni_posture_state,
)
from v9_sprint_eyelids_shocks_and_covers import (
    attach_v9_eyelids_and_covers,
    augment_v9_telemetry,
    compute_full_extension_sprint_kinematics,
    compute_sprint_leg_kin_tuple,
)
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics


def make_variant_default_params(variant_code: str) -> Dict[str, Any]:
    """Create DEFAULT_PARAMS with `apply_variant_kinematics` applied."""
    base = dict(DEFAULT_UTAHRAPTOR_V1_0_PARAMS)
    out = apply_variant_kinematics(base, variant_code)
    # Clamp jaw_open_deg to mechanical 0..40 deg clearance envelope
    out["jaw_open_deg"] = min(40.0, float(out["jaw_open_deg"]))
    return out


def compute_variant_foot_and_toe_angles(
    u: float,
    duty: float,
    is_run: bool,
    variant_code: str,
) -> Tuple[float, float, float]:
    """Variant-tuned foot pitch (capped to ARC_SLOT_MAX_DEG_M1 safe envelope) and toe curl."""
    vspec = get_variant_spec(variant_code)
    fspec = vspec["foot_spec"]
    # Keep foot_pitch <= 45.0 deg so theta_para = -body_pitch + foot_pitch stays inside [-15, +48] arc slot!
    peak_pitch = min(45.0, float(fspec["lift_off_deg"]))
    curl_max = float(fspec["toe_curl_max_deg"])

    u = float(u) % 1.0
    D = float(duty)

    def _ss(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    if u < D:
        s = u / D
        if s <= 0.85:
            return 0.0, 0.0, 0.0
        tp = _ss((s - 0.85) / 0.15)
        foot_pitch = 26.0 * tp
        toe_curl = 26.0 * tp
        th = math.radians(foot_pitch)
        mtp_drop = (
            TOE_HINGE_X_UR * math.sin(th)
            + (FOOT_ANKLE_Z_UR - TOE_HINGE_Z_UR) * math.cos(th)
        ) - (FOOT_ANKLE_Z_UR - TOE_HINGE_Z_UR)
        return foot_pitch, toe_curl, max(0.0, mtp_drop) + 0.4
    else:
        w = (u - D) / (1.0 - D)
        if w <= 0.10:
            foot_pitch = 26.0 + (peak_pitch - 26.0) * _ss(w / 0.10)
        elif w <= 0.22:
            foot_pitch = peak_pitch
        elif w <= 0.52:
            t = _ss((w - 0.22) / 0.30)
            foot_pitch = peak_pitch * (1.0 - t) + (-12.0) * t
        elif w <= 0.80:
            foot_pitch = -12.0
        else:
            foot_pitch = -12.0 * (1.0 - _ss((w - 0.80) / 0.20))

        up_peak = curl_max
        down_peak = -curl_max
        if w <= 0.14:
            toe_curl = 26.0 + (up_peak - 26.0) * _ss(w / 0.14)
        elif w <= 0.56:
            t = _ss((w - 0.14) / 0.42)
            toe_curl = up_peak * (1.0 - t) + down_peak * t
        elif w <= 0.68:
            toe_curl = down_peak
        elif w <= 0.92:
            toe_curl = down_peak * (1.0 - _ss((w - 0.68) / 0.24))
        else:
            toe_curl = 0.0

        th_f = math.radians(foot_pitch)
        th_t = math.radians(foot_pitch - toe_curl)
        mtp_z_rel = -TOE_HINGE_X_UR * math.sin(th_f) - (FOOT_ANKLE_Z_UR - TOE_HINGE_Z_UR) * math.cos(th_f)
        tip_z_rel = mtp_z_rel - 46.0 * math.sin(th_t) - TOE_HINGE_Z_UR * math.cos(th_t)
        heel_z_rel = 24.0 * math.sin(th_f) - FOOT_ANKLE_Z_UR * math.cos(th_f)
        lowest_rel = min(mtp_z_rel - TOE_HINGE_Z_UR, tip_z_rel, heel_z_rel)
        z_comp = max(0.0, (-lowest_rel) - FOOT_ANKLE_Z_UR)
        return foot_pitch, toe_curl, z_comp


def compute_variant_leg_angles(
    u: float,
    R_body: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    side: float,
    body_bob_z: float,
    duty_factor: float,
    ls: float,
    gait_mode: str,
    hip_z: float,
    variant_code: str,
) -> Tuple[float, float, float, float, float, bool, float]:
    """Variant-distinct leg stride & swing-lift kinematics driven by `VARIANT_SPECS`."""
    vspec = get_variant_spec(variant_code)
    kin = vspec["movement_kinematics"]
    stride_m = float(kin["stride_amp_mult"])
    lift_m = float(kin["swing_lift_mult"])

    is_run = (str(gait_mode).lower() == "run")
    u = float(u) % 1.0
    z_ground = -float(hip_z) - body_bob_z
    D = max(0.50, min(0.60, float(duty_factor))) if is_run else max(0.55, min(0.75, float(duty_factor)))
    foot_pitch, toe_curl, z_comp = compute_variant_foot_and_toe_angles(u, D, is_run, variant_code)

    if not is_run:
        x_start = 22.0 * ls * min(1.12, stride_m)
        x_end = -25.0 * ls * min(1.12, stride_m)
        if u < D:
            s = u / D
            x_t = x_start + (x_end - x_start) * s
            z_t = z_ground + z_comp
            ha, kr = _solve_2dof_hip_knee_ur(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, -20.0 + 38.0 * s, 4.0, ls)
            is_stance, sw = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            ws = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_t = x_end + (x_start - x_end) * ws
            lift_t = (38.0 * ls * lift_m) * (math.sin(math.pi * w) ** 1.15)
            z_t = z_ground + max(lift_t, z_comp + (31.0 * lift_m) * (math.sin(math.pi * w) ** 1.2))
            ha, kr = _solve_2dof_hip_knee_ur(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, 18.0 - 38.0 * ws, 26.0, ls)
            is_stance, sw = False, w
    else:
        x_start = 23.0 * ls * min(1.10, stride_m)
        x_end = -27.0 * ls * min(1.10, stride_m)
        if u < D:
            s = u / D
            x_t = x_start + (x_end - x_start) * s
            z_t = z_ground + z_comp
            ha, kr = _solve_2dof_hip_knee_ur(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, -23.0 + 44.0 * s, 8.0, ls)
            is_stance, sw = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            ws = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_t = x_end + (x_start - x_end) * ws
            lift_t = (44.0 * ls * min(1.16, lift_m)) * (math.sin(math.pi * w) ** 1.15)
            z_t = z_ground + max(lift_t, z_comp + (36.0 * min(1.16, lift_m)) * (math.sin(math.pi * w) ** 1.2))
            ha, kr = _solve_2dof_hip_knee_ur(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, 21.0 - 44.0 * ws, 34.0, ls)
            is_stance, sw = False, w

    ta = ha + kr
    ma = -0.58 * ta
    return ha, kr, ma, foot_pitch, toe_curl, is_stance, sw


def _loft_closed_rings_belly(rings: List[np.ndarray]) -> trimesh.Trimesh:
    n_rings = len(rings)
    n_pts = len(rings[0])
    verts = np.vstack(rings)
    faces = []
    for i in range(n_rings - 1):
        b0, b1 = i * n_pts, (i + 1) * n_pts
        for j in range(n_pts):
            jn = (j + 1) % n_pts
            faces.append([b0 + j, b1 + j, b1 + jn])
            faces.append([b0 + j, b1 + jn, b0 + jn])
    c0 = np.mean(rings[0], axis=0)
    c1 = np.mean(rings[-1], axis=0)
    i0, i1 = len(verts), len(verts) + 1
    verts = np.vstack([verts, c0, c1])
    for j in range(n_pts):
        jn = (j + 1) % n_pts
        faces.append([i0, jn, j])
        faces.append([i1, (n_rings - 1) * n_pts + j, (n_rings - 1) * n_pts + jn])
    m = trimesh.Trimesh(vertices=verts, faces=np.asarray(faces, dtype=np.int64), process=True)
    trimesh.repair.fix_normals(m)
    if m.volume < 0:
        m.invert()
    return m


def _apply_organic_belly_fairing_skirt(
    rib: trimesh.Trimesh,
    side: float,
    x_rear: float = -49.5,
    y_out_mid: float = 32.2,
    z_top_overlap: float = 27.5,
) -> trimesh.Trimesh:
    """
    Contoured organic lower belly fairing skirt on the Utahraptor torso clamshells
    cleanly shrouding the dark-gray chassis core in side profile.
    Strictly clears chassis_core (|Y|<=29.0), belly_tray (Z<=-28.0), hip_drive_coupler
    (45-deg self-supporting teardrop R=11.5), and femur_l (|Y|>=37.3), while boosting
    rear bed contact and preserving OH45 <= 10%.
    """
    s = 1.0 if side >= 0 else -1.0
    stations = [
        (x_rear, -22.5, -17.0, 14.0, 26.5, 29.0, 29.6, 32.0),
        (-36.0,  -25.0, -19.0, 22.0, 26.5, 29.2, 30.5, 33.0),
        (-31.0,  -26.2, -19.8, 26.5, 26.5, 29.5, 32.5, 34.8),
        (-8.0,   -26.8, -20.0, 26.5, 26.5, 29.5, 32.5, 34.8),
        (4.0,    -26.2, -19.5, 24.5, 26.5, 29.5, 32.5, 34.8),
        (11.5,   -24.8, -18.5, 10.5, 26.5, 29.4, 30.8, 33.4),
        (22.0,   -21.5, -15.5,  7.5, 26.5, 29.2, 30.6, 33.0),
        (34.0,   -14.5, -10.5, -5.5, 26.8, 29.2, 30.6, 32.6),
    ]
    rings: List[np.ndarray] = []
    for xp, zb, zt, zhi, yib, yob, yim, yom in stations:
        pts = [
            [xp, s * yib, zb],
            [xp, s * yob, zb],
            [xp, s * yom, zt],
            [xp, s * yom, zhi],
            [xp, s * yim, zhi],
            [xp, s * yim, zt],
        ]
        if s < 0:
            pts = list(reversed(pts))
        rings.append(np.asarray(pts, dtype=np.float64))
    merged = b_union([rib, _loft_closed_rings_belly(rings)])

    # 45-deg self-supporting hip teardrop cutout pointing toward +X (print UP direction!)
    td_pts: List[List[float]] = []
    hx, hz, hr = HIP_SHAFT_X_M1, HIP_SHAFT_Z_M1, 10.0
    for k in range(25):
        ang = math.radians(45.0 + 270.0 * k / 24.0)
        td_pts.append([hx + hr * math.cos(ang), hz + hr * math.sin(ang)])
    td_pts.append([hx + hr * math.sqrt(2.0), hz])
    y_lo, y_hi = (22.0, 42.0) if s > 0 else (-42.0, -22.0)
    hip_td = _loft_closed_rings_belly([
        np.array([[p[0], y_lo, p[1]] for p in td_pts], dtype=np.float64),
        np.array([[p[0], y_hi, p[1]] for p in td_pts], dtype=np.float64),
    ])

    cutters = [
        hip_td,
        mk_box((20.0, 100.0, 140.0), center=(x_rear - 10.0, 0.0, 10.0)),
        mk_box((160.0, 1.2, 140.0), center=(0.0, 0.0, 10.0)),
        mk_cyl(1.75, 24.0, center=(-32.0, s * 28.0, 22.0), axis="y", sections=12),
        mk_cyl(1.75, 24.0, center=(26.0, s * 28.0, 22.0), axis="y", sections=12),
    ]
    return b_diff(merged, cutters)


def build_variant_raw_parts_base(
    p: Dict[str, Any],
    variant_code: str,
    skull_builder: Callable[[Dict[str, Any]], trimesh.Trimesh],
    torso_builder: Callable[[float, int], trimesh.Trimesh],
    femur_builder: Callable[[float, float], trimesh.Trimesh],
    neck_builder: Callable[[int, int], trimesh.Trimesh],
    tail_builder: Callable[[int, int], trimesh.Trimesh],
    tibia_builder: Optional[Callable[[float, float], trimesh.Trimesh]] = None,
) -> Dict[str, Any]:
    """Builds all raw CAD parts using the variant's sculptural builders + Zero-Base-Box Articulated Feet."""
    ls = float(p["leg_scale"])
    rib_n = max(6, min(10, int(p["rib_count"])))
    tail_n = max(8, min(12, int(p["tail_segments"])))
    neck_n = max(4, min(6, int(p.get("neck_segments", 5))))

    foot_l = build_no_base_articulated_foot_pair(species="utahraptor", variant=variant_code, side=1.0, leg_scale=ls)
    foot_r = build_no_base_articulated_foot_pair(species="utahraptor", variant=variant_code, side=-1.0, leg_scale=ls)
    tb = tibia_builder if tibia_builder is not None else build_utahraptor_tibia

    return {
        "skull": skull_builder(p),
        "jaw": build_utahraptor_jaw_lower(p),
        "chassis_core": build_compact_m1_chassis_core(),
        "neck_swivel_yoke": build_compact_m1_neck_swivel_yoke(),
        "neck_thrust_strap": build_compact_m1_neck_thrust_strap(),
        "belly_tray": build_compact_m1_belly_fairing(),
        "rib_l": _apply_organic_belly_fairing_skirt(torso_builder(1.0, rib_n), side=1.0),
        "rib_r": _apply_organic_belly_fairing_skirt(torso_builder(-1.0, rib_n), side=-1.0),
        "arm_l": build_utahraptor_forearm(1.0),
        "arm_r": build_utahraptor_forearm(-1.0),
        "femur_l": femur_builder(1.0, ls),
        "femur_r": femur_builder(-1.0, ls),
        "tibia_l": tb(1.0, ls),
        "tibia_r": tb(-1.0, ls),
        "metatarsus_l": build_utahraptor_metatarsus(1.0, ls),
        "metatarsus_r": build_utahraptor_metatarsus(-1.0, ls),
        "hip_crank_l": build_utahraptor_hip_crank(1.0, ls),
        "hip_crank_r": build_utahraptor_hip_crank(-1.0, ls),
        "knee_bellcrank_l": build_utahraptor_knee_bellcrank(1.0, ls),
        "knee_bellcrank_r": build_utahraptor_knee_bellcrank(-1.0, ls),
        "heel_bellcrank_l": build_utahraptor_heel_bellcrank(1.0, ls),
        "heel_bellcrank_r": build_utahraptor_heel_bellcrank(-1.0, ls),
        "upper_pushrod_l": build_compact_m1_pushrod_or_para(FEMUR_LEN_UR * ls, Y_PUSH_IN_M1, Y_PUSH_OUT_M1, 1.0),
        "upper_pushrod_r": build_compact_m1_pushrod_or_para(FEMUR_LEN_UR * ls, Y_PUSH_IN_M1, Y_PUSH_OUT_M1, -1.0),
        "upper_para_link_l": build_compact_m1_pushrod_or_para(TIBIA_LEN_UR * ls, Y_PARA_IN_M1, Y_PARA_OUT_M1, 1.0),
        "upper_para_link_r": build_compact_m1_pushrod_or_para(TIBIA_LEN_UR * ls, Y_PARA_IN_M1, Y_PARA_OUT_M1, -1.0),
        "lower_para_link_l": build_compact_m1_pushrod_or_para(META_LEN_UR * ls, Y_PARA_IN_M1, Y_PARA_OUT_M1, 1.0),
        "lower_para_link_r": build_compact_m1_pushrod_or_para(META_LEN_UR * ls, Y_PARA_IN_M1, Y_PARA_OUT_M1, -1.0),
        "neck_pushrod_l": build_compact_m1_neck_pushrod(NECK_PUSHROD_LEN_UR),
        "neck_pushrod_r": build_compact_m1_neck_pushrod(NECK_PUSHROD_LEN_UR),
        "m3_spacer_sprue": build_compact_m1_m3_spacer_sprue(),
        "foot_hub_l": foot_l["foot_hub"],
        "foot_hub_r": foot_r["foot_hub"],
        "toe_rack_l": foot_l["toe_rack"],
        "toe_rack_r": foot_r["toe_rack"],
        "neck_segs": [neck_builder(i, neck_n) for i in range(neck_n)],
        "tail_segs": [tail_builder(i, tail_n) for i in range(tail_n)],
        "hip_drive_coupler_l": build_compact_m1_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": build_compact_m1_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": build_compact_m1_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": build_compact_m1_hip_bearing_cap(-1.0),
        "coupon": build_compact_m1_coupon_varABC(),
    }


def pose_variant_from_state(
    raw: Dict[str, Any],
    p: Dict[str, Any],
    variant_code: str,
    body_T: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    body_bob_z: float,
    hip_z: float,
    neck_yaw_deg: float,
    jaw_deg: float,
    tail_yaw_deg: float,
    leg_kin: Dict[str, Tuple[float, float, float, float, float, bool, float]],
    arm_pitches: Dict[str, float],
    gait_mode: str = "walk",
    neck_pitch_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    l_hip_splay_deg: float = 0.0,
    r_hip_splay_deg: float = 0.0,
    posture_state: Optional[Dict[str, Any]] = None,
    eye_blink_01: float = 0.0,
    joint_covers: bool = True,
    shock_compression_mm: float = 0.0,
    sprint_pushoff_ext_deg: float = 0.0,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    vspec = get_variant_spec(variant_code)
    kin = vspec["movement_kinematics"]
    ls = float(p["leg_scale"])
    neck_n = len(raw["neck_segs"])
    tail_n = len(raw["tail_segs"])
    is_run = (gait_mode == "run")
    is_omni = (gait_mode in POSTURE_MODES)
    toe_override = p.get("toe_curl_deg", None)

    def xf(m: trimesh.Trimesh, T: np.ndarray) -> trimesh.Trimesh:
        c = m.copy()
        c.apply_transform(T)
        return c

    def _T_xz_rot(x: float, z: float, ang_y_deg: float) -> np.ndarray:
        T = np.eye(4)
        T[:3, :3] = Rotation.from_euler("y", ang_y_deg, degrees=True).as_matrix()
        T[:3, 3] = [x, 0.0, z]
        return T

    yoke_yaw_deg = 0.0 if is_omni else neck_yaw_deg
    T_ny_p = trimesh.transformations.translation_matrix([NECK_YAW_X_M1, 0.0, 0.0])
    R_ny = np.eye(4)
    R_ny[:3, :3] = Rotation.from_euler("z", yoke_yaw_deg, degrees=True).as_matrix()
    neck_yoke_T = body_T @ T_ny_p @ R_ny @ trimesh.transformations.translation_matrix([-NECK_YAW_X_M1, 0.0, 0.0])

    posed: Dict[str, trimesh.Trimesh] = {
        "chassis_core": xf(raw["chassis_core"], body_T),
        "neck_swivel_yoke": xf(raw["neck_swivel_yoke"], neck_yoke_T),
        "neck_thrust_strap": xf(raw["neck_thrust_strap"], neck_yoke_T),
        "belly_tray": xf(raw["belly_tray"], body_T @ trimesh.transformations.translation_matrix([0.0, 0.0, BELLY_MOUNT_Z_M1])),
        "rib_l": xf(raw["rib_l"], body_T),
        "rib_r": xf(raw["rib_r"], body_T),
        "hip_drive_coupler_l": xf(raw["hip_drive_coupler_l"], body_T),
        "hip_drive_coupler_r": xf(raw["hip_drive_coupler_r"], body_T),
    }

    for suffix, name, arm, side in [("l", "arm_l", raw["arm_l"], 1.0), ("r", "arm_r", raw["arm_r"], -1.0)]:
        R_arm = np.eye(4)
        R_arm[:3, :3] = Rotation.from_euler("y", arm_pitches[suffix], degrees=True).as_matrix()
        T_arm = body_T @ trimesh.transformations.translation_matrix([SHOULDER_MOUNT_X_M1, side * SHOULDER_MOUNT_Y_M1, SHOULDER_MOUNT_Z_M1]) @ R_arm
        posed[name] = xf(arm, T_arm)

    if is_omni:
        neck_base_T = neck_yoke_T @ trimesh.transformations.translation_matrix([NECK_PITCH_X_M1, 0.0, NECK_PITCH_Z_M1])
        posed_neck, cur_T, neck_omni_meta = apply_omni_neck_pose(
            raw["neck_segs"],
            neck_base_T=neck_base_T,
            neck_yaw_deg=neck_yaw_deg,
            neck_pitch_deg=neck_pitch_deg,
            species="utahraptor",
            neck_curl_distribution=(posture_state or {}).get("neck_curl_distribution"),
            seg_pitch_mm=NECK_SEG_PITCH_UR,
            body_roll_deg=body_roll_deg,
            key_prefix="neck_",
        )
        posed.update(posed_neck)
        n_xfs = neck_omni_meta["transforms"]
        T_neck1 = n_xfs[1] if len(n_xfs) > 1 else n_xfs[0]
    else:
        R_np = np.eye(4)
        R_np[:3, :3] = Rotation.from_euler("y", -neck_pitch_deg, degrees=True).as_matrix()
        cur_T = neck_yoke_T @ trimesh.transformations.translation_matrix([NECK_PITCH_X_M1, 0.0, NECK_PITCH_Z_M1]) @ R_np
        s_base = list(NECK_S_CURVE_RUN_UR if is_run else NECK_S_CURVE_WALK_UR)
        if neck_n != 5:
            s_base = list(np.linspace(s_base[0], s_base[-1], neck_n))
        stab = float(kin["head_horizon_stabilization"])
        counter_roll = (-stab * body_roll_deg) / neck_n
        yaw_follow = (0.14 * neck_yaw_deg) / neck_n
        half_p = 0.5 * NECK_SEG_PITCH_UR

        T_neck1 = cur_T.copy()
        for i, nseg in enumerate(raw["neck_segs"]):
            R_n = np.eye(4)
            R_n[:3, :3] = Rotation.from_euler("xyz", [counter_roll, s_base[i], yaw_follow], degrees=True).as_matrix()
            cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([half_p, 0.0, 0.0])
            posed[f"neck_{i}"] = xf(nseg, cur_T)
            if i == 1:
                T_neck1 = cur_T.copy()
            cur_T = cur_T @ trimesh.transformations.translation_matrix([half_p, 0.0, 0.0])

    # Bilateral 2-Axis Differential Pushrods
    l_neck_servo_deg = float(neck_pitch_deg + neck_yaw_deg)
    r_neck_servo_deg = float(neck_pitch_deg - neck_yaw_deg)
    body_T_inv = np.linalg.inv(body_T)
    T_neck1_body = body_T_inv @ T_neck1
    neck_pushrod_endpoints: Dict[str, Dict[str, Any]] = {}
    neck_pushrod_closure_errs: List[float] = []
    horn_solved_deg: Dict[str, float] = {}
    for suffix, side in [("l", 1.0), ("r", -1.0)]:
        spline_body = np.array([NECK_SERVO_X_M1, side * NECK_PUSHROD_SERVO_Y_M1, NECK_SERVO_SPLINE_Z_M1], dtype=np.float64)
        ball_body = T_neck1_body[:3, :3] @ np.array([0.0, side * NECK_HORN_EYE_Y_UR, NECK_HORN_Z_UR], dtype=np.float64) + T_neck1_body[:3, 3]
        h_ang_deg, horn_tip_body, rod_err_mm = _solve_bilateral_horn_angle_m1(
            spline_body, ball_body, horn_radius=NECK_SERVO_HORN_R_M1, rod_len=NECK_PUSHROD_LEN_UR,
        )
        horn_solved_deg[suffix] = round(float(h_ang_deg), 2)
        neck_pushrod_closure_errs.append(float(rod_err_mm))
        p_servo_w = body_T[:3, :3] @ horn_tip_body + body_T[:3, 3]
        p_neck_w = body_T[:3, :3] @ ball_body + body_T[:3, 3]
        posed[f"neck_pushrod_{suffix}"] = _pose_pushrod_between_m1(raw[f"neck_pushrod_{suffix}"], p_servo_w, p_neck_w)
        neck_pushrod_endpoints[suffix] = {
            "servo_mm": [round(float(v), 4) for v in p_servo_w],
            "neck_mm": [round(float(v), 4) for v in p_neck_w],
            "horn_solved_deg": round(float(h_ang_deg), 2),
            "length_err_mm": round(float(rod_err_mm), 6),
        }
    max_neck_pushrod_err_mm = float(max(neck_pushrod_closure_errs))

    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler("y", 2.0, degrees=True).as_matrix()
    T_skull = cur_T @ R_sk @ trimesh.transformations.translation_matrix([19.0, 0.0, -9.8])
    posed["skull"] = xf(raw["skull"], T_skull)

    piv_x, piv_z = 2.0 * SKULL_SCALE_UR, 5.0 * SKULL_SCALE_UR
    T_jaw_piv = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", jaw_deg, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
    posed["jaw"] = xf(raw["jaw"], T_jaw)

    # 10-segment balance rod-tail (2-axis omni curl in POSTURE_MODES or tail_pitch_deg != 0; variant whip in walk/run)
    if is_omni or abs(float(tail_pitch_deg)) > 1e-6:
        posed_tail, _tail_omni_meta = apply_omni_tail_pose(
            raw["tail_segs"],
            body_T=body_T,
            tail_yaw_deg=tail_yaw_deg,
            tail_pitch_deg=tail_pitch_deg,
            species="utahraptor",
            tail_curl_distribution=(posture_state or {}).get("tail_curl_distribution"),
            tail_root_xyz=(TAIL_YAW_X_M1, 0.0, TAIL_YAW_Z_M1),
            seg_len_base=TAIL_SEG_LEN_BASE_UR,
            seg_len_taper=TAIL_SEG_LEN_TAPER_UR,
            joint_gap=4.8,
            tail_0_pivot_offset=TAIL_0_PIVOT_OFFSET_X_M1,
            key_prefix="tail_",
        )
        posed.update(posed_tail)
    else:
        t_T = body_T @ trimesh.transformations.translation_matrix([TAIL_YAW_X_M1, 0.0, TAIL_YAW_Z_M1])
        ph01_t = float(p.get("gait_phase", 0.0)) % 1.0
        use_tail_wave = (gait_mode in ("walk", "run") and p.get("tail_yaw_deg", None) is None)
        tail_whip_m = float(kin["tail_whip_amp_mult"])
        tail_wave_amp = min(20.0, (16.0 if is_run else 13.0) * tail_whip_m)
        for i, tseg in enumerate(raw["tail_segs"]):
            f = i / max(1, tail_n - 1)
            seg_l = TAIL_SEG_LEN_BASE_UR - f * TAIL_SEG_LEN_TAPER_UR
            if i == 0:
                R_t = np.eye(4)
                R_t[:3, :3] = Rotation.from_euler("z", tail_yaw_deg, degrees=True).as_matrix()
                t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + TAIL_0_PIVOT_OFFSET_X_M1), 0.0, 0.0])
                posed[f"tail_{i}"] = xf(tseg, t_T)
                t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.8), 0.0, 0.0])
            else:
                if use_tail_wave:
                    sway_i = -tail_wave_amp * (0.06 * (1.0 + 0.35 * f)) * math.sin(2.0 * math.pi * ph01_t + 0.10 - 0.65 * f)
                else:
                    sway_i = 0.06 * tail_yaw_deg * (1.0 + 0.35 * f)
                droop_i = -0.18 - 0.04 * f
                R_t = np.eye(4)
                R_t[:3, :3] = Rotation.from_euler("yz", [droop_i, sway_i], degrees=True).as_matrix()
                t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.8), 0.0, 0.0])
                posed[f"tail_{i}"] = xf(tseg, t_T)
                t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.8), 0.0, 0.0])

    theta_level = -body_pitch_deg
    foot_pitches: Dict[str, float] = {}
    toe_curls: Dict[str, float] = {}
    theta_paras: Dict[str, float] = {}
    slot_radial_errs: List[float] = []
    closure_errs: List[float] = list(neck_pushrod_closure_errs)
    v9_leg_xforms: Dict[str, Dict[str, Any]] = {}

    for suffix, side in [("l", 1.0), ("r", -1.0)]:
        hip_ang, knee_rel_ang, meta_ang, f_pitch, t_curl, _, _ = leg_kin[suffix]
        tibia_ang = hip_ang + knee_rel_ang
        if toe_override is not None:
            t_curl = float(toe_override)
        foot_pitches[suffix] = round(f_pitch, 2)
        toe_curls[suffix] = round(t_curl, 2)
        theta_para = theta_level + f_pitch
        theta_paras[suffix] = round(theta_para, 4)

        Hx, Hz = HIP_SHAFT_X_M1, HIP_SHAFT_Z_M1
        pin_dx, pin_dz = _rot2(theta_para, HIP_ANCHOR_OFF_M1[0], HIP_ANCHOR_OFF_M1[1])
        slot_radial_errs.append(abs(math.hypot(pin_dx, pin_dz) - ARC_SLOT_RADIUS_M1))

        dx_f, dz_f = _rot2(hip_ang, FEMUR_VEC_UR[0] * ls, FEMUR_VEC_UR[1] * ls)
        Kx, Kz = Hx + dx_f, Hz + dz_f
        dx_t, dz_t = _rot2(tibia_ang, TIBIA_VEC_UR[0] * ls, TIBIA_VEC_UR[1] * ls)
        Ax, Az = Kx + dx_t, Kz + dz_t
        dx_m, dz_m = _rot2(meta_ang, META_VEC_UR[0] * ls, META_VEC_UR[1] * ls)
        Fx, Fz = Ax + dx_m, Az + dz_m

        cr_dx, cr_dz = _rot2(theta_para, CRANK_OFF_UR[0] * ls, CRANK_OFF_UR[1] * ls)
        up_dx, up_dz = _rot2(theta_para, UPPER_PARA_OFF_UR[0] * ls, UPPER_PARA_OFF_UR[1] * ls)
        lo_dx, lo_dz = _rot2(theta_para, LOWER_PARA_OFF_UR[0] * ls, LOWER_PARA_OFF_UR[1] * ls)

        Cx, Cz = Hx + cr_dx, Hz + cr_dz
        Klug_x, Klug_z = Kx + cr_dx, Kz + cr_dz
        U1x, U1z = Kx + up_dx, Kz + up_dz
        U2x, U2z = Ax + up_dx, Az + up_dz
        L1x, L1z = Ax + lo_dx, Az + lo_dz
        Frear_x, Frear_z = Fx + lo_dx, Fz + lo_dz

        closure_errs.extend([
            abs(math.hypot(Klug_x - Cx, Klug_z - Cz) - FEMUR_LEN_UR * ls),
            abs(math.hypot(U2x - U1x, U2z - U1z) - TIBIA_LEN_UR * ls),
            abs(math.hypot(Frear_x - L1x, Frear_z - L1z) - META_LEN_UR * ls),
        ])

        T_femur = body_T @ _T_xz_rot(Hx, Hz, hip_ang)
        T_tibia = body_T @ _T_xz_rot(Kx, Kz, tibia_ang)
        v9_leg_xforms[suffix] = {
            "T_femur": T_femur,
            "T_tibia": T_tibia,
            "femur_vec": (FEMUR_VEC_UR[0] * ls, FEMUR_VEC_UR[1] * ls),
            "tibia_vec": (TIBIA_VEC_UR[0] * ls, TIBIA_VEC_UR[1] * ls),
            "y_femur": 0.5 * (Y_FEMUR_IN_M1 + Y_FEMUR_OUT_M1),
            "y_tibia": 0.5 * (Y_TIBIA_IN_M1 + Y_TIBIA_OUT_M1),
        }
        posed[f"femur_{suffix}"] = xf(raw[f"femur_{suffix}"], T_femur)
        posed[f"hip_bearing_cap_{suffix}"] = xf(raw[f"hip_bearing_cap_{suffix}"], T_femur)
        posed[f"tibia_{suffix}"] = xf(raw[f"tibia_{suffix}"], T_tibia)
        posed[f"metatarsus_{suffix}"] = xf(raw[f"metatarsus_{suffix}"], body_T @ _T_xz_rot(Ax, Az, meta_ang))

        posed[f"hip_crank_{suffix}"] = xf(raw[f"hip_crank_{suffix}"], body_T @ _T_xz_rot(Hx, Hz, theta_para))
        posed[f"knee_bellcrank_{suffix}"] = xf(raw[f"knee_bellcrank_{suffix}"], body_T @ _T_xz_rot(Kx, Kz, theta_para))
        posed[f"heel_bellcrank_{suffix}"] = xf(raw[f"heel_bellcrank_{suffix}"], body_T @ _T_xz_rot(Ax, Az, theta_para))

        push_ang = math.degrees(math.atan2(-(Klug_z - Cz), Klug_x - Cx))
        upper_ang = math.degrees(math.atan2(-(U2z - U1z), U2x - U1x))
        lower_ang = math.degrees(math.atan2(-(Frear_z - L1z), Frear_x - L1x))

        posed[f"upper_pushrod_{suffix}"] = xf(raw[f"upper_pushrod_{suffix}"], body_T @ _T_xz_rot(Cx, Cz, push_ang))
        posed[f"upper_para_link_{suffix}"] = xf(raw[f"upper_para_link_{suffix}"], body_T @ _T_xz_rot(U1x, U1z, upper_ang))
        posed[f"lower_para_link_{suffix}"] = xf(raw[f"lower_para_link_{suffix}"], body_T @ _T_xz_rot(L1x, L1z, lower_ang))

        T_ft_j = body_T @ trimesh.transformations.translation_matrix([Fx, side * FOOT_CENTER_Y_UR, Fz])
        R_ft = np.eye(4)
        R_ft[:3, :3] = Rotation.from_euler("xy", [-body_roll_deg, theta_para], degrees=True).as_matrix()
        T_ft = T_ft_j @ R_ft @ trimesh.transformations.translation_matrix([0.0, 0.0, -FOOT_ANKLE_Z_UR])
        posed[f"foot_hub_{suffix}"] = xf(raw[f"foot_hub_{suffix}"], T_ft)

        T_tp = trimesh.transformations.translation_matrix([TOE_HINGE_X_UR, 0.0, TOE_HINGE_Z_UR])
        R_toe = np.eye(4)
        R_toe[:3, :3] = Rotation.from_euler("y", -t_curl, degrees=True).as_matrix()
        T_toe = T_ft @ T_tp @ R_toe @ trimesh.transformations.translation_matrix([-TOE_HINGE_X_UR, 0.0, -TOE_HINGE_Z_UR])
        posed[f"toe_rack_{suffix}"] = xf(raw[f"toe_rack_{suffix}"], T_toe)

        splay_deg = float(l_hip_splay_deg if suffix == "l" else r_hip_splay_deg)
        if splay_deg > 1e-6:
            leg_keys = (
                f"femur_{suffix}",
                f"hip_bearing_cap_{suffix}",
                f"tibia_{suffix}",
                f"metatarsus_{suffix}",
                f"hip_crank_{suffix}",
                f"knee_bellcrank_{suffix}",
                f"heel_bellcrank_{suffix}",
                f"upper_pushrod_{suffix}",
                f"upper_para_link_{suffix}",
                f"lower_para_link_{suffix}",
                f"foot_hub_{suffix}",
                f"toe_rack_{suffix}",
            )
            leg_dict = {k: posed[k] for k in leg_keys}
            splayed_leg = apply_omni_leg_splay_transform(
                leg_dict,
                body_T=body_T,
                side=side,
                splay_deg=splay_deg,
                hip_xyz=(HIP_SHAFT_X_M1, side * 34.0, HIP_SHAFT_Z_M1),
                species="utahraptor",
            )
            T_ft_j_splayed = apply_omni_leg_splay_transform(
                T_ft_j,
                body_T=body_T,
                side=side,
                splay_deg=splay_deg,
                hip_xyz=(HIP_SHAFT_X_M1, side * 34.0, HIP_SHAFT_Z_M1),
                species="utahraptor",
            )
            leveled_foot = apply_splayed_foot_leveling(
                {f"foot_hub_{suffix}": splayed_leg[f"foot_hub_{suffix}"], f"toe_rack_{suffix}": splayed_leg[f"toe_rack_{suffix}"]},
                ankle_world_xyz=T_ft_j_splayed[:3, 3],
                body_T=body_T,
                side=side,
                splay_deg=splay_deg,
            )
            splayed_leg.update(leveled_foot)
            posed.update(splayed_leg)

    # SPEC v009: Articulated blinking eyelids + zero-restriction snap-on joint covers & RC oil-shock dampers
    v9_parts = attach_v9_eyelids_and_covers(
        "utahraptor",
        T_skull,
        eye_blink_01=eye_blink_01,
        joint_covers=joint_covers,
        shock_compression_mm=shock_compression_mm,
        leg_transforms=v9_leg_xforms if joint_covers else None,
    )
    for suffix, side in (("l", 1.0), ("r", -1.0)):
        splay_deg_v9 = float(l_hip_splay_deg if suffix == "l" else r_hip_splay_deg)
        if joint_covers and splay_deg_v9 > 1e-6:
            v9_lkeys = [k for k in (
                f"v9_hip_thigh_cover_{suffix}",
                f"v9_knee_ankle_cover_{suffix}",
                f"v9_shock_body_{suffix}",
                f"v9_shock_piston_{suffix}",
            ) if k in v9_parts]
            if v9_lkeys:
                v9_parts.update(apply_omni_leg_splay_transform(
                    {k: v9_parts[k] for k in v9_lkeys},
                    body_T=body_T,
                    side=side,
                    splay_deg=splay_deg_v9,
                    hip_xyz=(HIP_SHAFT_X_M1, side * 34.0, HIP_SHAFT_Z_M1),
                    species="utahraptor",
                ))
    posed.update(v9_parts)

    foot_z_min = {s: min(float(posed[f"foot_hub_{s}"].bounds[0][2]), float(posed[f"toe_rack_{s}"].bounds[0][2])) for s in ("l", "r")}
    min_ground_z = min(foot_z_min["l"], foot_z_min["r"])
    swing_lift_mm = abs(foot_z_min["l"] - foot_z_min["r"])

    sk_eul = Rotation.from_matrix(T_skull[:3, :3]).as_euler("xyz", degrees=True)
    hip_world_pt = (body_T[:3, :3] @ np.array([HIP_SHAFT_X_M1, 0.0, HIP_SHAFT_Z_M1]) + body_T[:3, 3])
    tail0_z = float(posed["tail_0"].centroid[2]) - min_ground_z
    tail_end_z = float(posed[f"tail_{tail_n - 1}"].centroid[2]) - min_ground_z

    # Exact 17-key telemetry dict required by Product Studio & SPEC v007 + 4 omni keys!
    telemetry = {
        "l_hip_deg": float(round(float(leg_kin["l"][0]), 3)),
        "r_hip_deg": float(round(float(leg_kin["r"][0]), 3)),
        "neck_yaw_deg": float(round(float(neck_yaw_deg), 3)),
        "neck_pitch_deg": float(round(float(neck_pitch_deg), 3)),
        "l_neck_servo_deg": float(round(float(l_neck_servo_deg), 3)),
        "r_neck_servo_deg": float(round(float(r_neck_servo_deg), 3)),
        "jaw_deg": float(round(float(jaw_deg), 3)),
        "tail_yaw_deg": float(round(float(tail_yaw_deg), 3)),
        "body_heave_mm": float(round(float(body_bob_z), 3)),
        "body_pitch_deg": float(round(float(body_pitch_deg), 3)),
        "body_roll_deg": float(round(float(body_roll_deg), 3)),
        "l_ankle_deg": float(foot_pitches["l"]),
        "r_ankle_deg": float(foot_pitches["r"]),
        "l_toe_curl_deg": float(toe_curls["l"]),
        "r_toe_curl_deg": float(toe_curls["r"]),
        "neck_style": "bilateral_2axis",
        "mode": str(gait_mode),
    }
    telemetry = augment_omni_telemetry(
        telemetry,
        posture_state=posture_state,
        tail_pitch_deg=tail_pitch_deg,
        l_hip_splay_deg=l_hip_splay_deg,
        r_hip_splay_deg=r_hip_splay_deg,
        posture_mode=gait_mode,
    )
    telemetry = augment_v9_telemetry(
        telemetry,
        eye_blink_01=eye_blink_01,
        shock_compression_mm=shock_compression_mm,
        sprint_pushoff_ext_deg=sprint_pushoff_ext_deg,
        joint_covers_active=joint_covers,
    )

    meta = {
        "parameters": p,
        "variant_code": variant_code,
        "gait_mode": gait_mode,
        "raw": raw,
        "body_T": body_T,
        "neck_yoke_T": neck_yoke_T,
        "T_skull": T_skull,
        "body_pitch_deg": body_pitch_deg,
        "body_roll_deg": body_roll_deg,
        "neck_yaw_deg": round(neck_yaw_deg, 2),
        "neck_pitch_deg": round(neck_pitch_deg, 2),
        "l_neck_servo_deg": round(l_neck_servo_deg, 2),
        "r_neck_servo_deg": round(r_neck_servo_deg, 2),
        "l_horn_solved_deg": horn_solved_deg["l"],
        "r_horn_solved_deg": horn_solved_deg["r"],
        "max_neck_pushrod_closure_err_mm": round(max_neck_pushrod_err_mm, 6),
        "neck_pushrod_endpoints": neck_pushrod_endpoints,
        "jaw_deg": round(jaw_deg, 2),
        "tail_yaw_deg": round(tail_yaw_deg, 2),
        "pelvis_hip_x_world_mm": round(float(hip_world_pt[0]), 6),
        "skull_world_pitch_deg": float(sk_eul[1]),
        "skull_world_yaw_deg": float(sk_eul[2]),
        "tail_drop_mm": round(tail_end_z - tail0_z, 2),
        "hip_height_mm": round(float(hip_world_pt[2]) - min_ground_z, 2),
        "tail_n": tail_n,
        "neck_n": neck_n,
        "foot_pitches_deg": foot_pitches,
        "toe_curls_deg": toe_curls,
        "theta_paras_deg": theta_paras,
        "max_slot_radial_err_mm": float(max(slot_radial_errs)),
        "swing_lift_mm": round(swing_lift_mm, 2),
        "max_linkage_closure_err_mm": float(max(closure_errs)),
        "telemetry": telemetry,
    }
    return posed, meta


def build_variant_posed_parts(
    variant_code: str,
    default_params: Dict[str, Any],
    raw_builder: Callable[[Optional[Dict[str, Any]]], Dict[str, Any]],
    params: Optional[Dict[str, Any]] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    vspec = get_variant_spec(variant_code)
    kin = vspec["movement_kinematics"]

    p = {**default_params, **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.56 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.56
    ph01 = float(p["gait_phase"]) % 1.0

    raw = raw_cache if raw_cache is not None else raw_builder(p)
    eye_blink_override = p.get("eye_blink_01", None)
    joint_covers = bool(p.get("joint_covers", True))

    if gait_mode == "sprint":
        sp_st = compute_full_extension_sprint_kinematics(ph01, "utahraptor", variant=variant_code)
        hip_z = 140.0 * ls
        body_bob_z = float(sp_st["body_heave_mm"])
        body_pitch_deg = float(sp_st["body_pitch_deg"])
        body_roll_deg = float(sp_st["body_roll_deg"])
        neck_yaw_deg = float(sp_st["neck_yaw_deg"]) if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(sp_st["neck_pitch_deg"]) if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(sp_st["tail_yaw_deg"]) if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(sp_st["tail_pitch_deg"]) if p.get("tail_pitch_deg", None) is None else float(p["tail_pitch_deg"])
        jaw_deg = min(40.0, float(sp_st["jaw_deg"])) if p.get("jaw_deg", None) is None else float(p["jaw_deg"])
        eye_blink = float(sp_st["eye_blink_01"]) if eye_blink_override is None else float(eye_blink_override)

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([HIP_SHAFT_X_M1, 0.0, HIP_SHAFT_Z_M1], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [HIP_SHAFT_X_M1 - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        leg_kin = {
            "l": compute_sprint_leg_kin_tuple(sp_st, "l"),
            "r": compute_sprint_leg_kin_tuple(sp_st, "r"),
        }
        arm_pitches = {
            "l": round(4.0 - 8.5 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
            "r": round(4.0 + 8.5 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        }
        return pose_variant_from_state(
            raw, p, variant_code, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode="sprint",
            neck_pitch_deg=neck_pitch_deg, tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=float(sp_st["l_hip_splay_deg"]),
            r_hip_splay_deg=float(sp_st["r_hip_splay_deg"]),
            eye_blink_01=eye_blink,
            joint_covers=joint_covers,
            shock_compression_mm=float(sp_st["shock_compression_mm"]),
            sprint_pushoff_ext_deg=float(sp_st["sprint_pushoff_ext_deg"]),
        )

    if gait_mode in POSTURE_MODES:
        pst = compute_omni_posture_state(gait_mode, ph01, species="utahraptor", variant=variant_code)
        hip_z = 144.0 * ls
        body_bob_z = float(pst["body_heave_mm"])
        body_pitch_deg = float(pst["body_pitch_deg"])
        body_roll_deg = float(pst["body_roll_deg"])
        neck_yaw_deg = float(pst["neck_yaw_deg"]) if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(pst["neck_pitch_deg"]) if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(pst["tail_yaw_deg"]) if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(pst["tail_pitch_deg"]) if p.get("tail_pitch_deg", None) is None else float(p["tail_pitch_deg"])
        l_hip_splay_deg = float(pst["l_hip_splay_deg"])
        r_hip_splay_deg = float(pst["r_hip_splay_deg"])
        jaw_deg = float(pst["jaw_deg"]) if p.get("jaw_deg", None) is None else float(p["jaw_deg"])

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([HIP_SHAFT_X_M1, 0.0, HIP_SHAFT_Z_M1], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [HIP_SHAFT_X_M1 - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        def _omni_leg(hip_d: float, knee_d: float) -> Tuple[float, float, float, float, float, bool, float]:
            return compute_omni_leg_kinematics(hip_d, knee_d, gait_mode)

        leg_kin = {
            "l": _omni_leg(float(pst["l_hip_deg"]), float(pst["l_knee_extra_deg"])),
            "r": _omni_leg(float(pst["r_hip_deg"]), float(pst["r_knee_extra_deg"])),
        }
        arm_pitches = {"l": 4.0, "r": 4.0}
        return pose_variant_from_state(
            raw, p, variant_code, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
            neck_pitch_deg=neck_pitch_deg, tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=l_hip_splay_deg, r_hip_splay_deg=r_hip_splay_deg,
            posture_state=pst,
            eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
            joint_covers=joint_covers,
        )

    ny_m = float(kin["neck_yaw_amp_mult"])
    np_m = float(kin["neck_pitch_amp_mult"])
    tw_m = float(kin["tail_whip_amp_mult"])

    if is_run:
        hip_z = 140.0 * ls
        base_pitch_deg = -0.2
        body_pitch_deg = base_pitch_deg + 1.5 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -3.0 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        th_sw = 2.0 * math.pi * (ph01 - 0.255)
        sway = -math.cos(th_sw) + 0.26 * math.cos(3.0 * th_sw)
        body_roll_deg = (20.4 / ls) * sway
        gait_neck_yaw = min(21.5, NECK_YAW_RUN_AMP_UR * ny_m) * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = min(14.5, NECK_PITCH_RUN_AMP_UR * np_m) * math.sin(4.0 * math.pi * ph01 - 0.30)
        gait_tail_yaw = -min(19.5, 15.0 * tw_m) * math.sin(2.0 * math.pi * ph01 + 0.10)
    else:
        hip_z = 144.0 * ls
        base_pitch_deg = -1.2
        body_pitch_deg = base_pitch_deg + 1.3 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -2.6 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        th_sw = 2.0 * math.pi * (ph01 - 0.325)
        sway = -math.cos(th_sw) + 0.22 * math.cos(3.0 * th_sw)
        body_roll_deg = 13.4 * sway
        gait_neck_yaw = min(21.5, NECK_YAW_WALK_AMP_UR * ny_m) * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = min(14.5, NECK_PITCH_WALK_AMP_UR * np_m) * math.sin(4.0 * math.pi * ph01 - 0.30)
        gait_tail_yaw = -min(19.5, 12.5 * tw_m) * math.sin(2.0 * math.pi * ph01 + 0.10)

    neck_yaw_deg = gait_neck_yaw if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
    neck_pitch_deg = gait_neck_pitch if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
    tail_yaw_deg = gait_tail_yaw if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])

    R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    hip_local = np.array([HIP_SHAFT_X_M1, 0.0, HIP_SHAFT_Z_M1], dtype=np.float64)
    hip_rot = R_body @ hip_local
    body_T = np.eye(4)
    body_T[:3, :3] = R_body
    body_T[:3, 3] = [HIP_SHAFT_X_M1 - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

    leg_kin = {
        "l": compute_variant_leg_angles(ph01 + 0.0, body_T[:3, :3], body_roll_deg, body_pitch_deg, 1.0, body_bob_z, duty, ls, gait_mode, hip_z, variant_code),
        "r": compute_variant_leg_angles(ph01 + 0.5, body_T[:3, :3], body_roll_deg, body_pitch_deg, -1.0, body_bob_z, duty, ls, gait_mode, hip_z, variant_code),
    }

    arm_amp = 8.0 if is_run else 5.5
    arm_base = 2.0 if is_run else 0.0
    arm_pitches = {
        "l": round(arm_base - arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        "r": round(arm_base + arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
    }

    roar_max = min(40.0, float(kin["jaw_roar_amp_deg"]))
    if p.get("jaw_deg", None) is not None:
        jaw_deg = float(p["jaw_deg"])
    elif params is not None and "jaw_open_deg" in params and params["jaw_open_deg"] != default_params["jaw_open_deg"]:
        jaw_deg = min(40.0, float(params["jaw_open_deg"]))
    else:
        jaw_deg = min(40.0, 10.0 + (roar_max - 14.0) * (0.5 + 0.5 * math.sin(2.0 * math.pi * ph01)))

    return pose_variant_from_state(
        raw, p, variant_code, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
        neck_pitch_deg=neck_pitch_deg,
        eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
        joint_covers=joint_covers,
    )


def build_variant_servo_test(
    variant_code: str,
    default_params: Dict[str, Any],
    raw_builder: Callable[[Optional[Dict[str, Any]]], Dict[str, Any]],
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    jaw_deg: float = 16.0,
    tail_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    eye_blink_01: float = 0.0,
    joint_covers: bool = True,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **_extra: Any,
) -> Dict[str, Any]:
    vspec = get_variant_spec(variant_code)
    fspec = vspec["foot_spec"]
    peak_pitch = min(45.0, float(fspec["lift_off_deg"]))
    curl_max = float(fspec["toe_curl_max_deg"])

    l_hip = max(-35.0, min(35.0, float(l_hip_deg)))
    r_hip = max(-35.0, min(35.0, float(r_hip_deg)))
    n_yaw = max(-22.0, min(22.0, float(neck_yaw_deg)))
    n_pitch = max(-15.0, min(15.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(40.0, float(jaw_deg)))
    t_yaw = max(-20.0, min(20.0, float(tail_yaw_deg)))
    t_pitch = max(-35.0, min(40.0, float(tail_pitch_deg)))
    h_splay = max(0.0, min(20.0, float(hip_splay_deg)))

    p = dict(default_params)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else raw_builder(p)
    hip_z = 143.0 * float(p["leg_scale"])

    body_T = np.eye(4)
    body_T[:3, 3] = [0.0, 0.0, hip_z]

    def _bench_leg(hip_deg: float) -> Tuple[float, float, float, float, float, bool, float]:
        knee_rel = -0.82 * hip_deg
        meta_ang = 0.28 * hip_deg
        if hip_deg < -4.0:
            tr = min(1.0, (-hip_deg - 4.0) / 26.0)
            f_pitch, t_curl = peak_pitch * (tr ** 1.15), curl_max * tr
        elif hip_deg > 8.0:
            tf = min(1.0, (hip_deg - 8.0) / 24.0)
            f_pitch, t_curl = -10.0 * tf, -curl_max * tf
        else:
            f_pitch, t_curl = 0.0, 0.0
        return (hip_deg, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)

    leg_kin = {"l": _bench_leg(l_hip), "r": _bench_leg(r_hip)}
    posed, meta = pose_variant_from_state(
        raw, p, variant_code, body_T, 0.0, 0.0, 0.0, hip_z,
        n_yaw, j_deg, t_yaw, leg_kin, {"l": 0.0, "r": 0.0}, gait_mode="bench_test",
        neck_pitch_deg=n_pitch, tail_pitch_deg=t_pitch,
        l_hip_splay_deg=h_splay, r_hip_splay_deg=h_splay,
        eye_blink_01=max(0.0, min(1.0, float(eye_blink_01))),
        joint_covers=bool(joint_covers),
    )

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(scale - 1.0) > 1e-4:
        full.apply_scale(scale)
    bed_shift_mm = [REF_SHIFT_X_M1 * scale, REF_SHIFT_Y_M1 * scale, -float(full.bounds[0][2])]
    full.apply_translation(bed_shift_mm)

    return {
        "mesh": full,
        "posed": posed,
        "bed_shift_mm": [round(float(v), 4) for v in bed_shift_mm],
        "servo_angles_deg": {
            "l_hip_deg": l_hip,
            "r_hip_deg": r_hip,
            "neck_yaw_deg": n_yaw,
            "neck_pitch_deg": n_pitch,
            "l_neck_servo_deg": meta["l_neck_servo_deg"],
            "r_neck_servo_deg": meta["r_neck_servo_deg"],
            "jaw_deg": j_deg,
            "tail_yaw_deg": t_yaw,
            "tail_pitch_deg": t_pitch,
            "hip_splay_deg": h_splay,
        },
        "skull_world_yaw_deg": round(meta["skull_world_yaw_deg"], 2),
        "skull_world_pitch_deg": round(meta["skull_world_pitch_deg"], 2),
        "foot_pitches_deg": meta["foot_pitches_deg"],
        "toe_curls_deg": meta["toe_curls_deg"],
        "max_slot_radial_err_mm": meta["max_slot_radial_err_mm"],
        "max_linkage_closure_err_mm": meta["max_linkage_closure_err_mm"],
        "max_neck_pushrod_closure_err_mm": meta["max_neck_pushrod_closure_err_mm"],
        "l_horn_solved_deg": meta["l_horn_solved_deg"],
        "r_horn_solved_deg": meta["r_horn_solved_deg"],
        "telemetry": meta["telemetry"],
        "hardware_masses": get_rc_hardware_masses_utahraptor_v1_0(
            meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale,
            neck_pushrod_endpoints=meta["neck_pushrod_endpoints"],
        ),
    }


def render_variant_preview_png(
    variant_title: str,
    variant_subtitle: str,
    foot_subtitle: str,
    color_overrides: Dict[str, Tuple[int, int, int]],
    posed_swing: Dict[str, trimesh.Trimesh],
    shift_swing: List[float],
    posed_swivel: Dict[str, trimesh.Trimesh],
    shift_swivel: List[float],
    posed_flat: Dict[str, trimesh.Trimesh],
    posed_heeloff: Dict[str, trimesh.Trimesh],
    bbox_mm: List[float],
    out_path: Path,
) -> None:
    color_map = {
        "upper_pushrod": (249, 115, 22),
        "hip_crank": (234, 88, 12),
        "knee_bellcrank": (118, 134, 112),
        "upper_para_link": (217, 170, 56),
        "lower_para_link": (200, 152, 42),
        "heel_bellcrank": (180, 92, 68),
        "femur": (96, 130, 116),
        "tibia": (104, 138, 124),
        "metatarsus": (98, 132, 118),
        "hip_drive_coupler": (245, 158, 11),
        "hip_bearing_cap": (148, 163, 184),
        "foot_hub": (82, 122, 112),
        "toe_rack": (244, 114, 182),
        "chassis_core": (54, 68, 66),
        "neck_pushrod": (56, 189, 248),
        "neck_swivel_yoke": (82, 118, 110),
        "neck_thrust_strap": (118, 132, 128),
        "belly_tray": (86, 120, 108),
        "rib": (92, 128, 114),
        "skull": (108, 144, 126),
        "jaw": (88, 120, 104),
        "neck": (98, 134, 118),
        "tail": (88, 124, 108),
        "arm": (250, 204, 21),
        "ghost_flat": (100, 116, 139),
    }
    color_map.update(color_overrides)

    def _pcol(name: str) -> Tuple[int, int, int]:
        for k, rgb in color_map.items():
            if name.startswith(k):
                return rgb
        return (104, 132, 120)

    def _panel(
        posed_dict: Dict[str, trimesh.Trimesh],
        shift_vec: List[float],
        w: int,
        h: int,
        title: str,
        sub_label: str,
        rot_cam: Optional[np.ndarray] = None,
        draw_ground: bool = True,
    ) -> Image.Image:
        shift = np.asarray(shift_vec, dtype=np.float64)
        R = np.eye(3) if rot_cam is None else rot_cam
        ld = np.array([0.38, 0.80, 0.46], dtype=np.float64)
        ld /= np.linalg.norm(ld)

        all_v = np.vstack([
            np.einsum("ij,kj->ik", np.asarray(m.vertices, dtype=np.float64) + shift, R)
            for m in posed_dict.values()
        ])
        x0, x1 = float(all_v[:, 0].min()) - 8.0, float(all_v[:, 0].max()) + 8.0
        z0 = -5.0 if (draw_ground and rot_cam is None) else float(all_v[:, 2].min()) - 8.0
        z1 = float(all_v[:, 2].max()) + 10.0

        img = Image.new("RGB", (w, h), (15, 23, 42))
        draw = ImageDraw.Draw(img)
        scale = min((w - 36) / max(1e-3, x1 - x0), (h - 80) / max(1e-3, z1 - z0))
        ox = 18.0 + 0.5 * ((w - 36) - (x1 - x0) * scale) - x0 * scale
        oy = h - 26.0 + z0 * scale

        if draw_ground and rot_cam is None:
            gz = int(round(oy))
            if 40 < gz < h - 5:
                draw.line([(12, gz), (w - 12, gz)], fill=(51, 65, 85), width=2)

        tris = []
        for pname, m in posed_dict.items():
            verts = np.einsum("ij,kj->ik", np.asarray(m.vertices, dtype=np.float64) + shift, R)
            faces = np.asarray(m.faces, dtype=np.int32)
            norms = np.einsum("ij,kj->ik", np.asarray(m.face_normals, dtype=np.float64), R)
            mask = np.isfinite(norms).all(axis=1) & (norms[:, 1] > -0.10)
            if not np.any(mask):
                continue
            fs, ns = faces[mask], np.clip(norms[mask], -1.0, 1.0)
            v0, v1, v2 = verts[fs[:, 0]], verts[fs[:, 1]], verts[fs[:, 2]]
            depth = (v0[:, 1] + v1[:, 1] + v2[:, 1]) / 3.0
            base_rgb = np.array(_pcol(pname), dtype=np.float64)
            shade = 0.30 + 0.70 * np.clip(np.einsum("ij,j->i", ns, ld), 0.0, 1.0)
            px0, py0 = ox + v0[:, 0] * scale, oy - v0[:, 2] * scale
            px1, py1 = ox + v1[:, 0] * scale, oy - v1[:, 2] * scale
            px2, py2 = ox + v2[:, 0] * scale, oy - v2[:, 2] * scale
            in_v = (
                (np.maximum.reduce([px0, px1, px2]) >= 0) & (np.minimum.reduce([px0, px1, px2]) <= w)
                & (np.maximum.reduce([py0, py1, py2]) >= 0) & (np.minimum.reduce([py0, py1, py2]) <= h)
            )
            for idx in np.where(in_v)[0]:
                rgb = tuple(int(np.clip(c, 0, 255)) for c in (base_rgb * shade[idx]))
                tris.append((float(depth[idx]), ((px0[idx], py0[idx]), (px1[idx], py1[idx]), (px2[idx], py2[idx])), rgb))
        tris.sort(key=lambda t: t[0])
        for _, poly, rgb in tris:
            draw.polygon(poly, fill=rgb)

        draw.rectangle([(0, 0), (w, 46)], fill=(15, 23, 42))
        draw.text((14, 10), title, fill=(248, 250, 252))
        draw.text((14, 27), sub_label, fill=(148, 163, 184))
        return img

    p1 = _panel(
        posed_swing, shift_swing, 720, 760,
        f"1. {variant_title} ({bbox_mm[0]:.0f}x{bbox_mm[1]:.0f}x{bbox_mm[2]:.0f} mm)",
        variant_subtitle,
        rot_cam=None, draw_ground=True,
    )
    R_top34 = Rotation.from_euler("xz", [42.0, -24.0], degrees=True).as_matrix()
    p2 = _panel(
        posed_swivel, shift_swivel, 680, 760,
        "2. 3/4 VIEW: BILATERAL S-NECK + SCULPTED TORSO + ROD-TAIL WAG",
        "Zero-Base Tripod Stance | 6 Real Micro Servos | 0.000000 mm^3 Collision",
        rot_cam=R_top34, draw_ground=False,
    )
    R_head34 = Rotation.from_euler("xz", [18.0, -14.0], degrees=True).as_matrix()
    head_parts = {
        k: posed_swivel[k]
        for k in (
            "skull", "jaw", "neck_0", "neck_1", "neck_2", "neck_3", "neck_4",
            "neck_swivel_yoke", "neck_thrust_strap", "neck_pushrod_l", "neck_pushrod_r",
            "arm_l", "arm_r", "rib_l", "rib_r", "chassis_core",
        )
        if k in posed_swivel
    }
    p3 = _panel(
        head_parts, shift_swivel, 600, 380,
        "3. HEAD, NECK JOINT & TORSO DETAIL",
        variant_subtitle,
        rot_cam=R_head34, draw_ground=False,
    )
    # Panel 4: Close-up of the ZERO-BASE-BOX Articulated Sickle-Claw Foot (Flat Stance vs 45 deg Peel!)
    fh_flat = posed_flat["foot_hub_l"].copy()
    tr_flat = posed_flat["toe_rack_l"].copy()
    fh_45 = posed_heeloff["foot_hub_l"].copy()
    tr_45 = posed_heeloff["toe_rack_l"].copy()
    c_flat, c_45 = fh_flat.centroid, fh_45.centroid
    z_f0 = min(fh_flat.bounds[0][2], tr_flat.bounds[0][2])
    z_45 = min(fh_45.bounds[0][2], tr_45.bounds[0][2])
    fh_flat.apply_translation([-c_flat[0] - 54.0, -c_flat[1], -z_f0])
    tr_flat.apply_translation([-c_flat[0] - 54.0, -c_flat[1], -z_f0])
    fh_45.apply_translation([-c_45[0] + 54.0, -c_45[1], -z_45 + 7.0])
    tr_45.apply_translation([-c_45[0] + 54.0, -c_45[1], -z_45 + 7.0])
    p4 = _panel(
        {"ghost_flat_hub": fh_flat, "toe_rack_flat": tr_flat, "foot_hub_l": fh_45, "toe_rack_l": tr_45},
        [0.0, 0.0, 0.0], 600, 380,
        "4. ZERO-BASE-BOX ARCHED SICKLE-CLAW FOOT (FLAT vs 45 DEG PEEL)",
        foot_subtitle,
        rot_cam=None, draw_ground=True,
    )

    canvas = Image.new("RGB", (2000, 760), (15, 23, 42))
    canvas.paste(p1, (0, 0))
    canvas.paste(p2, (720, 0))
    canvas.paste(p3, (1400, 0))
    canvas.paste(p4, (1400, 380))
    draw = ImageDraw.Draw(canvas)
    draw.line([(720, 0), (720, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 0), (1400, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 380), (2000, 380)], fill=(51, 65, 85), width=2)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(out_path))


def assemble_variant_walker(
    slug: str,
    variant_code: str,
    variant_title: str,
    variant_subtitle: str,
    foot_subtitle: str,
    color_overrides: Dict[str, Tuple[int, int, int]],
    default_params: Dict[str, Any],
    raw_builder: Callable[[Optional[Dict[str, Any]]], Dict[str, Any]],
    out_dir: Path,
    params: Optional[Dict[str, Any]] = None,
    export_plates: bool = False,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    posed, meta = build_variant_posed_parts(
        variant_code, default_params, raw_builder, params=params, raw_cache=raw_cache,
    )
    p = meta["parameters"]
    sc = float(p["scale"])
    raw = meta["raw"]
    tail_n = meta["tail_n"]
    neck_n = meta["neck_n"]

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(sc - 1.0) > 1e-4:
        full.apply_scale(sc)
    bed_shift_mm = [REF_SHIFT_X_M1 * sc, REF_SHIFT_Y_M1 * sc, -float(full.bounds[0][2])]
    full.apply_translation(bed_shift_mm)
    bbox_mm = [round(float(v), 1) for v in full.bounding_box.extents]

    plate_rows: List[Dict[str, Any]] = []
    if export_plates:
        out_dir.mkdir(parents=True, exist_ok=True)

        def pack_row(meshes: List[trimesh.Trimesh], gap: float = 6.5, cols: int = 4, flat_trim: float = 0.0) -> trimesh.Trimesh:
            placed = []
            x_cur = y_cur = row_max_y = 0.0
            for idx, m in enumerate(meshes):
                c = place_on_bed(m, flat_trim_mm=flat_trim)
                ex = c.bounding_box.extents
                if idx > 0 and idx % cols == 0:
                    x_cur = 0.0
                    y_cur += row_max_y + gap
                    row_max_y = 0.0
                c.apply_translation([x_cur + ex[0] * 0.5, y_cur + ex[1] * 0.5, 0.0])
                placed.append(c)
                x_cur += ex[0] + gap
                row_max_y = max(row_max_y, ex[1])
            return place_on_bed(trimesh.util.concatenate(placed))

        rot_x_pos = trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0])
        rot_x_neg = trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0])
        rot_x_180 = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])
        rot_y_neg = trimesh.transformations.rotation_matrix(-math.pi / 2, [0, 1, 0])

        linkage_kit = [
            raw["upper_pushrod_l"].copy().apply_transform(rot_x_neg),
            raw["heel_bellcrank_l"].copy().apply_transform(rot_x_neg),
            raw["hip_crank_l"].copy().apply_transform(rot_x_neg),
            raw["upper_pushrod_r"].copy().apply_transform(rot_x_pos),
            raw["heel_bellcrank_r"].copy().apply_transform(rot_x_pos),
            raw["hip_crank_r"].copy().apply_transform(rot_x_pos),
            raw["upper_para_link_l"].copy().apply_transform(rot_x_neg),
            raw["knee_bellcrank_l"].copy().apply_transform(rot_x_neg),
            raw["lower_para_link_l"].copy().apply_transform(rot_x_neg),
            raw["upper_para_link_r"].copy().apply_transform(rot_x_pos),
            raw["knee_bellcrank_r"].copy().apply_transform(rot_x_pos),
            raw["lower_para_link_r"].copy().apply_transform(rot_x_pos),
            raw["neck_pushrod_l"].copy().apply_transform(rot_x_neg),
            raw["neck_pushrod_r"].copy().apply_transform(rot_x_pos),
            raw["m3_spacer_sprue"].copy(),
        ]

        plates = [
            (f"{slug}_00_coupon_varABC.stl", 1, place_on_bed(raw["coupon"])),
            (f"{slug}_01_skull_and_jaw.stl", 2, pack_row([
                raw["skull"].copy().apply_transform(rot_y_neg),
                raw["jaw"].copy(),
            ], gap=8.0, cols=2)),
            (f"{slug}_02_chassis_and_belly.stl", 4, pack_row([
                raw["chassis_core"].copy(),
                raw["belly_tray"].copy(),
                raw["neck_swivel_yoke"].copy().apply_transform(rot_x_180),
                raw["neck_thrust_strap"].copy(),
            ], gap=8.0, cols=2)),
            (f"{slug}_03_torso_clamshells_and_arms.stl", 4, pack_row([
                raw["rib_l"].copy().apply_transform(rot_y_neg),
                raw["rib_r"].copy().apply_transform(rot_y_neg),
                raw["arm_l"].copy().apply_transform(rot_x_pos),
                raw["arm_r"].copy().apply_transform(rot_x_neg),
            ], gap=8.0, cols=2)),
            (f"{slug}_04_neck_and_couplers.stl", neck_n + 4, pack_row([
                *[ns.copy() for ns in raw["neck_segs"]],
                raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos),
                raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos),
            ], gap=7.0, cols=4)),
            (f"{slug}_05_legs_femur_tibia_meta.stl", 6, pack_row([
                raw["femur_l"].copy().apply_transform(rot_x_pos),
                raw["femur_r"].copy().apply_transform(rot_x_neg),
                raw["tibia_l"].copy().apply_transform(rot_x_pos),
                raw["tibia_r"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_l"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_r"].copy().apply_transform(rot_x_neg),
            ], gap=8.0, cols=3)),
            (f"{slug}_06_c07arex_linkages_plate.stl", 15, pack_row(linkage_kit, gap=6.0, cols=4)),
            (f"{slug}_07_feet_pair.stl", 4, pack_row([
                raw["foot_hub_l"].copy(),
                raw["foot_hub_r"].copy(),
                raw["toe_rack_l"].copy(),
                raw["toe_rack_r"].copy(),
            ], gap=7.0, cols=2)),
            (f"{slug}_08_tail_segments.stl", tail_n, pack_row([
                ts.copy().apply_transform(rot_x_neg) for ts in raw["tail_segs"]
            ], gap=5.5, cols=4, flat_trim=0.35)),
        ]

        for fname, exp_comp, mesh_p in plates:
            out_path = out_dir / fname
            mesh_p.export(str(out_path))
            mesh_p.export(str(out_path.with_suffix(".3mf")))
            reloaded = trimesh.load_mesh(str(out_path), process=True)
            dfm = audit_p1s_dfm(reloaded, material="pla", walls=3, infill_pct=15.0, expected_components=exp_comp)
            mt = dfm["mass_and_time"]
            pb = dfm["bbox_mm"]
            plate_rows.append({
                "file": fname,
                "file_3mf": out_path.with_suffix(".3mf").name,
                "expected_components": exp_comp,
                "actual_components": dfm["components"],
                "tris": len(reloaded.faces),
                "bbox_mm": pb,
                "fits_220mm": max(pb[0], pb[1], pb[2]) <= 220.0,
                "volume_cm3": round(abs(float(reloaded.volume)) / 1000.0, 2) if reloaded.is_watertight else 0.0,
                "dfm_printed_grams": mt["printed_mass_g"],
                "dfm_print_hours_p1s": mt["est_print_hours_p1s"],
                "dfm_score_pct": dfm["dfm_score_pct"],
                "dfm_overall_pass": dfm["overall_pass"],
                "oh45_pct": dfm["oh45_pct"],
                "oh60_pct": dfm["oh60_pct"],
                "bed_flat_mm2": dfm["bed_flat_mm2"],
                "min_component_bed_mm2": dfm["min_component_bed_mm2"],
                "floating_components": dfm["floating_components"],
                "sealed_negative_voids": dfm["sealed_negative_voids"],
                "watertight": dfm["is_watertight"],
                "safe_240_margin": dfm["fits_p1s_safe_240"],
            })

        full.export(str(out_dir / "assembled.stl"))
        full.export(str(out_dir / f"{slug}_assembled.stl"))

        # Render 4-panel preview
        posed_swing, _ = build_variant_posed_parts(
            variant_code, default_params, raw_builder,
            params={"gait_mode": "walk", "gait_phase": 0.87, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0},
            raw_cache=raw,
        )
        full_sw = trimesh.util.concatenate(list(posed_swing.values()))
        shift_sw = [REF_SHIFT_X_M1, REF_SHIFT_Y_M1, -float(full_sw.bounds[0][2])]

        bench_swivel = build_variant_servo_test(
            variant_code, default_params, raw_builder,
            l_hip_deg=10.0, r_hip_deg=-10.0, neck_yaw_deg=18.0, neck_pitch_deg=12.0,
            jaw_deg=min(36.0, float(default_params["jaw_open_deg"])), tail_yaw_deg=-18.0,
            raw_cache=raw,
        )
        posed_flat, _ = build_variant_posed_parts(
            variant_code, default_params, raw_builder,
            params={"gait_mode": "walk", "gait_phase": 0.25, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0},
            raw_cache=raw,
        )
        posed_heeloff, _ = build_variant_posed_parts(
            variant_code, default_params, raw_builder,
            params={"gait_mode": "walk", "gait_phase": 0.70, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0},
            raw_cache=raw,
        )

        preview_path = out_dir / "preview.png"
        render_variant_preview_png(
            variant_title, variant_subtitle, foot_subtitle, color_overrides,
            posed_swing, shift_sw,
            bench_swivel["posed"], bench_swivel["bed_shift_mm"],
            posed_flat, posed_heeloff,
            bbox_mm, preview_path,
        )
        uploads_preview = _PROD_STUDIO / "uploads" / f"{slug}_preview.png"
        uploads_preview.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(preview_path, uploads_preview)

    pelvis_x_after = meta["pelvis_hip_x_world_mm"] * sc + bed_shift_mm[0]
    return {
        "mesh": full,
        "posed": posed,
        "raw": raw,
        "parameters": p,
        "variant_code": variant_code,
        "gait_mode": meta["gait_mode"],
        "plates": plate_rows,
        "bbox_mm": bbox_mm,
        "tris": len(full.faces),
        "body_T": meta["body_T"].tolist(),
        "neck_yoke_T": meta["neck_yoke_T"].tolist(),
        "T_skull": meta["T_skull"].tolist(),
        "bed_shift_mm": [round(float(v), 4) for v in bed_shift_mm],
        "pelvis_x_world_mm": round(float(pelvis_x_after), 6),
        "neck_yaw_deg": meta["neck_yaw_deg"],
        "neck_pitch_deg": meta["neck_pitch_deg"],
        "l_neck_servo_deg": meta["l_neck_servo_deg"],
        "r_neck_servo_deg": meta["r_neck_servo_deg"],
        "neck_pushrod_endpoints": meta["neck_pushrod_endpoints"],
        "tail_yaw_deg": meta["tail_yaw_deg"],
        "foot_pitches_deg": meta["foot_pitches_deg"],
        "toe_curls_deg": meta["toe_curls_deg"],
        "theta_paras_deg": meta["theta_paras_deg"],
        "max_slot_radial_err_mm": meta["max_slot_radial_err_mm"],
        "swing_lift_mm": meta["swing_lift_mm"],
        "hip_height_mm": meta["hip_height_mm"],
        "tail_drop_mm": meta["tail_drop_mm"],
        "max_linkage_closure_err_mm": meta["max_linkage_closure_err_mm"],
        "telemetry": meta["telemetry"],
        "biomech": TREX_BIOMECH_CONSTANTS,
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_UTAHRAPTOR,
    }


def _mesh_inter_vol(a: trimesh.Trimesh, b: trimesh.Trimesh) -> float:
    if np.any(a.bounds[1] < b.bounds[0] - 1e-5) or np.any(b.bounds[1] < a.bounds[0] - 1e-5):
        return 0.0
    inter = trimesh.boolean.intersection([a, b], engine="manifold")
    return round(abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0, 4)


def run_variant_verification(
    slug: str,
    variant_code: str,
    default_params: Dict[str, Any],
    raw_builder: Callable[[Optional[Dict[str, Any]]], Dict[str, Any]],
    res_export: Dict[str, Any],
) -> Dict[str, Any]:
    """Full SPEC v007 verification suite for a Utahraptor variant."""
    print(f"\n--- Running STRICT SPEC v007 Verification for {slug} (Variant {variant_code}) ---")
    plates = res_export["plates"]
    raw0 = res_export["raw"]
    bbox = res_export["bbox_mm"]
    ls = float(res_export["parameters"]["leg_scale"])
    vspec = get_variant_spec(variant_code)
    fspec = vspec["foot_spec"]

    # GATE 1: P1S DFM & Plates
    g1_wt = all(r["watertight"] for r in plates)
    g1_220 = all(r["fits_220mm"] for r in plates)
    g1_voids = sum(r["sealed_negative_voids"] for r in plates)
    g1_float = sum(r["floating_components"] for r in plates)
    g1_comp = all(r["actual_components"] == r["expected_components"] for r in plates)
    g1_max_oh45 = max(r["oh45_pct"] for r in plates)
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)
    plate03_row = next(r for r in plates if "03_torso_clamshells_and_arms" in r["file"])
    g1_plate03_min_bed_mm2 = float(plate03_row["min_component_bed_mm2"])
    g1_plate03_bed_pass = g1_plate03_min_bed_mm2 >= 165.0

    print(
        f"[GATE 1] Plates={len(plates)} | wt={g1_wt} | ALL<=220mm={g1_220} | voids={g1_voids} | "
        f"float={g1_float} | exact_comp={g1_comp} | max_oh45={g1_max_oh45:.2f}% | 100%_DFM={dfm100_cnt}/{len(plates)}\n"
        f"   bbox_mm: {bbox}"
    )
    for r in plates:
        st = "OK" if (r["dfm_score_pct"] >= 100.0 and r["oh45_pct"] <= 12.0 and r["fits_220mm"] and r["actual_components"] == r["expected_components"] and r["sealed_negative_voids"] == 0) else "ISSUE"
        print(f"   [{st}] {r['file']}: comp={r['actual_components']}/{r['expected_components']} bbox={r['bbox_mm']} dfm={r['dfm_score_pct']}% oh45={r['oh45_pct']}% bed={r['min_component_bed_mm2']:.1f}mm2 mass={r['dfm_printed_grams']:.1f}g")

    # ZERO-BASE-BOX FOOT GATE (ArchZ > 3.5 mm, Raised Digit II Sickle Claw >= 12.0 mm, Tripod > 1.15x)
    foot_audit = verify_no_base_foot("utahraptor", variant_code, side=1.0)
    # Also verify directly on the actual leg_scale-built raw foot_hub_l + toe_rack_l!
    cfg = get_species_foot_config("utahraptor")
    k = float(cfg["scale_ref"])
    vh = np.asarray(raw0["foot_hub_l"].vertices, dtype=np.float64)
    arch_mask = (vh[:, 0] >= -7.0 * k) & (vh[:, 0] <= 6.0 * k) & (np.abs(vh[:, 1]) <= 4.0 * k)
    arch_min_z = round(float(vh[arch_mask, 2].min()) if np.any(arch_mask) else 99.0, 2)
    vt_l = np.asarray(raw0["toe_rack_l"].vertices, dtype=np.float64)
    vt_r = np.asarray(raw0["toe_rack_r"].vertices, dtype=np.float64)
    sickle_l_z = round(float(vt_l[(vt_l[:, 0] >= 28.0) & (vt_l[:, 1] <= -10.0), 2].min()), 2)
    sickle_r_z = round(float(vt_r[(vt_r[:, 0] >= 28.0) & (-vt_r[:, 1] <= -10.0), 2].min()), 2)
    sickle_min_z = min(sickle_l_z, sickle_r_z)
    foot_zero_base_pass = bool(foot_audit["passed"] and arch_min_z > 3.5 and sickle_min_z >= 12.0)
    print(
        f"[ZERO-BASE FOOT] ArchZ={arch_min_z:.2f} mm (>3.5) | SickleZ=L:{sickle_l_z:.2f}/R:{sickle_r_z:.2f} mm (>=12.0) | "
        f"Tripod={foot_audit['support_width_mm']}mm ({foot_audit['width_vs_baseline']}x W, {foot_audit['area_vs_baseline']}x A) | "
        f"PASS={foot_zero_base_pass}"
    )

    # GATE 2: Negative cutters + 2B LiPo + 2C 6 Real Micro Servos + Dynamic Jaw
    named_cutters = get_compact_m1_chassis_named_cutters()
    c_names = list(named_cutters.keys())
    neg_hits = []
    for i in range(len(c_names)):
        for j in range(i + 1, len(c_names)):
            vol = _mesh_inter_vol(named_cutters[c_names[i]], named_cutters[c_names[j]])
            if vol > 1e-4:
                neg_hits.append({"pair": [c_names[i], c_names[j]], "vol_mm3": vol})
    neg_max = max((c["vol_mm3"] for c in neg_hits), default=0.0)

    chassis_raw = raw0["chassis_core"]
    belly_in_body = raw0["belly_tray"].copy()
    belly_in_body.apply_translation([0.0, 0.0, BELLY_MOUNT_Z_M1])
    chassis_belly = b_union([chassis_raw, belly_in_body])
    lipo_fit_mm3 = _mesh_inter_vol(mk_box(LIPO_SIZE_M1, center=LIPO_CENTER_BODY_M1), chassis_belly)

    servos_3d = build_utahraptor_real_servo_envelopes()
    body_shells_all = {
        "04a_chassis_core": raw0["chassis_core"],
        "04b_neck_swivel_yoke": raw0["neck_swivel_yoke"],
        "04c_neck_thrust_strap": raw0["neck_thrust_strap"],
        "05_torso_clamshell_l": raw0["rib_l"],
        "05_torso_clamshell_r": raw0["rib_r"],
    }
    g2c_hits = []
    g2c_jaw_dynamic_mm3: Dict[str, float] = {}
    for sname, sdict in servos_3d.items():
        if sname == "jaw_mg90s":
            vol = _mesh_inter_vol(sdict["body_ears"], raw0["skull"])
            if vol > 1e-4:
                g2c_hits.append({"servo": sname, "part": "body_ears", "target": "01_skull_upper", "vol_mm3": vol})
            piv_x, piv_z = 2.0 * SKULL_SCALE_UR, 5.0 * SKULL_SCALE_UR
            T_jp = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
            T_jn = trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
            for j_ang in (0.0, 10.0, 20.0, 30.0, 40.0):
                R_j = np.eye(4)
                R_j[:3, :3] = Rotation.from_euler("y", j_ang, degrees=True).as_matrix()
                jaw_rot = raw0["jaw"].copy()
                jaw_rot.apply_transform(T_jp @ R_j @ T_jn)
                j_vol = _mesh_inter_vol(sdict["body_ears"], jaw_rot)
                g2c_jaw_dynamic_mm3[f"{int(j_ang)}deg"] = round(j_vol, 6)
                if j_vol > 1e-4:
                    g2c_hits.append({"servo": sname, "part": "body_ears", "target": f"02_jaw_lower_{int(j_ang)}deg", "vol_mm3": j_vol})
            continue
        for sh_name, sh_mesh in body_shells_all.items():
            vol = _mesh_inter_vol(sdict["body_ears"], sh_mesh)
            if vol > 1e-4:
                g2c_hits.append({"servo": sname, "part": "body_ears", "target": sh_name, "vol_mm3": vol})
        if "horn" in sdict:
            for sh_name, sh_mesh in body_shells_all.items():
                vol = _mesh_inter_vol(sdict["horn"], sh_mesh)
                if vol > 1e-4:
                    g2c_hits.append({"servo": sname, "part": "horn", "target": sh_name, "vol_mm3": vol})
    g2c_max = max((h["vol_mm3"] for h in g2c_hits), default=0.0)
    g2c_jaw_dyn_max = max(g2c_jaw_dynamic_mm3.values(), default=0.0)
    print(f"[GATE 2/2B/2C] NegCut={neg_max:.4f} | LiPo={lipo_fit_mm3:.4f} | 6-Servo+DynJaw={g2c_max:.6f} mm^3 ({len(g2c_hits)} hits)")
    for h in g2c_hits[:8]:
        print(f"   GATE 2C HIT: {h}")

    # GATE 2D: Cranial Roof & Occipital Partition Walls
    def _measure_solid_wall_mm(mesh_obj: trimesh.Trimesh, probe_box: trimesh.Trimesh, axis_idx: int, cross_area_mm2: float) -> float:
        inter = trimesh.boolean.intersection([mesh_obj, probe_box], engine="manifold")
        if len(inter.faces) == 0:
            return 0.0
        span = float(inter.bounds[1][axis_idx] - inter.bounds[0][axis_idx])
        vol_thick = abs(float(inter.volume)) / cross_area_mm2
        return round(min(span, vol_thick), 4)

    jx, _, jz = JAW_MG90S_SCALED_CENTER_UR
    ez = JAW_MG90S_EARS_SCALED_Z_UR
    skull_raw = raw0["skull"]
    skull_roof_mm = min(
        _measure_solid_wall_mm(skull_raw, mk_box((0.2, 0.2, 10.0), center=(float(px), float(py), jz + 14.25 + 5.0)), 2, 0.04)
        for px in np.linspace(jx - 11.4, jx + 11.4, 7)
        for py in (-5.5, 0.0, 5.5)
    )
    skull_occipital_mm = min(
        _measure_solid_wall_mm(skull_raw, mk_box((6.0, 0.2, 0.2), center=(jx - 16.25 - 3.0, float(py), float(pz))), 0, 0.04)
        for py in (-5.5, 0.0, 5.5)
        for pz in (ez - 1.0, ez, ez + 1.0)
    )
    g2d_pass = (skull_roof_mm >= 2.0) and (skull_occipital_mm >= 2.0)
    print(f"[GATE 2D] Skull Roof={skull_roof_mm:.2f} mm (>=2.0) | Occipital={skull_occipital_mm:.2f} mm (>=2.0) | PASS={g2d_pass}")

    # GATE 3 & 3C: Walk/Run & 6-Servo Bench Sweep Pairwise Collisions
    def _pairwise(posed_dict: Dict[str, trimesh.Trimesh], tag: str) -> List[Dict[str, Any]]:
        hits = []
        p_names = list(posed_dict.keys())
        bounds = {k: posed_dict[k].bounds for k in p_names}
        for i in range(len(p_names)):
            na, ba = p_names[i], bounds[p_names[i]]
            for j in range(i + 1, len(p_names)):
                nb, bb = p_names[j], bounds[p_names[j]]
                if np.any(ba[1] < bb[0] - 1e-5) or np.any(bb[1] < ba[0] - 1e-5):
                    continue
                inter = trimesh.boolean.intersection([posed_dict[na], posed_dict[nb]], engine="manifold")
                vol = abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0
                if vol > 1e-4:
                    hits.append({"pose": tag, "pair": [na, nb], "vol_mm3": round(vol, 6)})
        return hits

    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.87]
    pos_walk, pos_run = [], []
    max_closure = 0.0
    for mname, hlist in [("walk", pos_walk), ("run", pos_run)]:
        for ph in audit_phases:
            pp, mp = build_variant_posed_parts(
                variant_code, default_params, raw_builder,
                params={"gait_phase": ph, "gait_mode": mname}, raw_cache=raw0,
            )
            max_closure = max(max_closure, mp["max_linkage_closure_err_mm"])
            for h in _pairwise(pp, f"{mname}_ph{ph}"):
                hlist.append({"mode": mname, "phase": ph, **h})
    pos_walk_max = max((c["vol_mm3"] for c in pos_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_run), default=0.0)
    print(f"[GATE 3] Assembled Collisions: WALK={pos_walk_max:.6f} mm^3 ({len(pos_walk)}) | RUN={pos_run_max:.6f} mm^3 ({len(pos_run)}) | closure={max_closure:.6f} mm")
    for h in (pos_walk + pos_run)[:10]:
        print(f"   GATE 3 HIT: {h}")

    bench_poses = [
        ("neutral",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=16.0, tail_yaw_deg=0.0)),
        ("l_hip_m28",       dict(l_hip_deg=-28.0, r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=16.0, tail_yaw_deg=0.0)),
        ("l_hip_p25",       dict(l_hip_deg=25.0,  r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=16.0, tail_yaw_deg=0.0)),
        ("r_hip_m28",       dict(l_hip_deg=0.0,   r_hip_deg=-28.0, neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=16.0, tail_yaw_deg=0.0)),
        ("r_hip_p25",       dict(l_hip_deg=0.0,   r_hip_deg=25.0,  neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=16.0, tail_yaw_deg=0.0)),
        ("neck_combo_up_l", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=15.0,  jaw_deg=16.0, tail_yaw_deg=0.0)),
        ("neck_combo_up_r", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=15.0,  jaw_deg=16.0, tail_yaw_deg=0.0)),
        ("neck_combo_dn_l", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=-15.0, jaw_deg=16.0, tail_yaw_deg=0.0)),
        ("neck_combo_dn_r", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=-15.0, jaw_deg=16.0, tail_yaw_deg=0.0)),
        ("jaw_closed_0",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=0.0,  tail_yaw_deg=0.0)),
        ("jaw_open_40",     dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=40.0, tail_yaw_deg=0.0)),
        ("tail_yaw_p20",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=16.0, tail_yaw_deg=20.0)),
        ("tail_yaw_m20",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=16.0, tail_yaw_deg=-20.0)),
    ]
    g3c_hits = []
    g3c_max_pushrod_err = 0.0
    g3c_max_horn_deg = 0.0
    telemetry_17_ok = True
    for pname, kw in bench_poses:
        bres = build_variant_servo_test(variant_code, default_params, raw_builder, **kw, raw_cache=raw0)
        if len(bres["telemetry"]) != 17:
            telemetry_17_ok = False
        g3c_max_pushrod_err = max(g3c_max_pushrod_err, float(bres["max_neck_pushrod_closure_err_mm"]))
        g3c_max_horn_deg = max(g3c_max_horn_deg, abs(float(bres["l_horn_solved_deg"])), abs(float(bres["r_horn_solved_deg"])))
        g3c_hits.extend(_pairwise(bres["posed"], pname))
    g3c_max = max((h["vol_mm3"] for h in g3c_hits), default=0.0)
    print(f"[GATE 3C] 6-Servo Bench Sweep ({len(bench_poses)} poses): max={g3c_max:.6f} mm^3 ({len(g3c_hits)} hits) | pushrod_err={g3c_max_pushrod_err:.6f} mm | max_horn={g3c_max_horn_deg:.1f} deg | tel17={telemetry_17_ok}")
    for h in g3c_hits[:10]:
        print(f"   GATE 3C HIT: {h}")

    # GATE 4: Raycast-OPEN Through-Bores (scaled to variant leg_scale!)
    x_piv0 = 0.5 * TAIL_SEG_LEN_BASE_UR + TAIL_0_PIVOT_OFFSET_X_M1
    bore_checks = [
        ("jaw_hinge_m3_y", raw0["jaw"], [2.0 * SKULL_SCALE_UR, -30.0, 5.0 * SKULL_SCALE_UR], [0, 1, 0]),
        ("chassis_hip_axle_5mm", raw0["chassis_core"], [HIP_SHAFT_X_M1, -45.0, HIP_SHAFT_Z_M1], [0, 1, 0]),
        ("chassis_neck_yaw_m3_z", raw0["chassis_core"], [NECK_YAW_X_M1, 0.0, -20.0], [0, 0, 1]),
        ("chassis_tail_yaw_m3_z", raw0["chassis_core"], [TAIL_YAW_X_M1, 0.0, -20.0], [0, 0, 1]),
        ("clamshell_l_m3_rear", raw0["rib_l"], [-32.0, 18.0, 22.0], [0, 1, 0]),
        ("clamshell_l_m3_front", raw0["rib_l"], [26.0, 18.0, 22.0], [0, 1, 0]),
        ("neck_0_wire_bore", raw0["neck_segs"][0], [-20.0, 0.0, -0.5], [1, 0, 0]),
        ("neck_1_horn_l_m2", raw0["neck_segs"][1], [0.0, 12.0, NECK_HORN_Z_UR], [0, 1, 0]),
        ("tail_0_dual_shear_z", raw0["tail_segs"][0], [x_piv0, 0.0, -35.0], [0, 0, 1]),
        ("femur_l_hip_5mm", raw0["femur_l"], [0.0, 25.0, 0.0], [0, 1, 0]),
        ("femur_l_knee_m3", raw0["femur_l"], [FEMUR_VEC_UR[0] * ls, 25.0, FEMUR_VEC_UR[1] * ls], [0, 1, 0]),
        ("tibia_l_knee_m3", raw0["tibia_l"], [0.0, 25.0, 0.0], [0, 1, 0]),
        ("tibia_l_heel_m3", raw0["tibia_l"], [TIBIA_VEC_UR[0] * ls, 25.0, TIBIA_VEC_UR[1] * ls], [0, 1, 0]),
        ("meta_l_ankle_m3", raw0["metatarsus_l"], [META_VEC_UR[0] * ls, 25.0, META_VEC_UR[1] * ls], [0, 1, 0]),
        ("foot_hub_l_ankle", raw0["foot_hub_l"], [0.0, -25.0, FOOT_ANKLE_Z_UR], [0, 1, 0]),
        ("foot_hub_l_rear_ear", raw0["foot_hub_l"], [LOWER_PARA_OFF_UR[0] * ls, -25.0, FOOT_ANKLE_Z_UR + LOWER_PARA_OFF_UR[1] * ls], [0, 1, 0]),
        ("foot_hub_l_toe_hinge", raw0["foot_hub_l"], [TOE_HINGE_X_UR, -25.0, TOE_HINGE_Z_UR], [0, 1, 0]),
        ("toe_rack_l_toe_hinge", raw0["toe_rack_l"], [TOE_HINGE_X_UR, -25.0, TOE_HINGE_Z_UR], [0, 1, 0]),
        ("foot_hub_l_plantar_hook", raw0["foot_hub_l"], [FOOT_HUB_PLANTAR_PIN_XZ_UR[0], -30.0, FOOT_HUB_PLANTAR_PIN_XZ_UR[1]], [0, 1, 0]),
        ("toe_rack_l_plantar_hook", raw0["toe_rack_l"], [TOE_RACK_PLANTAR_PIN_XZ_UR[0], -30.0, TOE_RACK_PLANTAR_PIN_XZ_UR[1]], [0, 1, 0]),
    ]
    bore_res = []
    for bn, bm, bo, bd in bore_checks:
        hits = _ray_hits_mesh(bm, np.array(bo, float), np.array(bd, float))
        bore_res.append({"bore": bn, "hits": hits, "open": hits == 0})
    open_cnt = sum(1 for b in bore_res if b["open"])
    print(f"[GATE 4] Raycast Through-Bores: {open_cnt}/{len(bore_res)} OPEN")
    for b in bore_res:
        if not b["open"]:
            print(f"   BLOCKED BORE: {b}")

    # GATE 5: 20/20 Walk & Run Stability + Swing Lift + COM Balance + Arc Slot Closure
    w_bare, w_rc, r_bare, r_rc = [], [], [], []
    w_lifts, r_lifts = [], []
    com_x_offsets = []
    slot_errs, slot_angs = [], []
    for i in range(20):
        ph = i / 20.0
        pw_posed, pw_meta = build_variant_posed_parts(
            variant_code, default_params, raw_builder,
            params={"gait_phase": ph, "gait_mode": "walk"}, raw_cache=raw0,
        )
        full_w = trimesh.util.concatenate(list(pw_posed.values()))
        bs_w = [REF_SHIFT_X_M1, REF_SHIFT_Y_M1, -float(full_w.bounds[0][2])]
        full_w.apply_translation(bs_w)
        w_lifts.append(pw_meta["swing_lift_mm"])
        slot_errs.append(pw_meta["max_slot_radial_err_mm"])
        slot_angs.extend([pw_meta["theta_paras_deg"]["l"], pw_meta["theta_paras_deg"]["r"]])

        hw_w = get_rc_hardware_masses_utahraptor_v1_0(pw_meta["body_T"], pw_meta["T_skull"], bs_w, scale=1.0)
        w_bare.append(float(analyze_mesh_physics(full_w, material="pla", walls=3, infill_pct=15.0, hardware_masses=[])["stability"]["tipping_margin_mm"]))
        phys_w_rc = analyze_mesh_physics(full_w, material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)
        w_rc.append(float(phys_w_rc["stability"]["tipping_margin_mm"]))
        pelvis_x_w = pw_meta["pelvis_hip_x_world_mm"] + bs_w[0]
        com_x_offsets.append(abs(float(phys_w_rc["center_of_mass_mm"][0]) - pelvis_x_w))

        pr_posed, pr_meta = build_variant_posed_parts(
            variant_code, default_params, raw_builder,
            params={"gait_phase": ph, "gait_mode": "run"}, raw_cache=raw0,
        )
        full_r = trimesh.util.concatenate(list(pr_posed.values()))
        bs_r = [REF_SHIFT_X_M1, REF_SHIFT_Y_M1, -float(full_r.bounds[0][2])]
        full_r.apply_translation(bs_r)
        r_lifts.append(pr_meta["swing_lift_mm"])
        slot_errs.append(pr_meta["max_slot_radial_err_mm"])
        slot_angs.extend([pr_meta["theta_paras_deg"]["l"], pr_meta["theta_paras_deg"]["r"]])

        hw_r = get_rc_hardware_masses_utahraptor_v1_0(pr_meta["body_T"], pr_meta["T_skull"], bs_r, scale=1.0)
        r_bare.append(float(analyze_mesh_physics(full_r, material="pla", walls=3, infill_pct=15.0, hardware_masses=[])["stability"]["tipping_margin_mm"]))
        r_rc.append(float(analyze_mesh_physics(full_r, material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)["stability"]["tipping_margin_mm"]))

    mean_com_hip_mm = round(float(np.mean(com_x_offsets)), 2)
    max_com_hip_mm = round(float(np.max(com_x_offsets)), 2)
    com_balance_pass = (mean_com_hip_mm <= 12.0)
    slot_err_max = round(max(slot_errs), 6)
    g3b_pass = (slot_err_max <= 0.05) and (min(slot_angs) >= ARC_SLOT_MIN_DEG_M1) and (max(slot_angs) <= ARC_SLOT_MAX_DEG_M1)

    w_lift_max = round(max(w_lifts), 2)
    r_lift_max = round(max(r_lifts), 2)
    w_rc_min = round(min(w_rc), 2)
    r_rc_min = round(min(r_rc), 2)
    w_bare_s = sum(1 for m in w_bare if m > 0.0)
    w_rc_s = sum(1 for m in w_rc if m > 0.0)
    r_bare_s = sum(1 for m in r_bare if m > 0.0)
    r_rc_s = sum(1 for m in r_rc if m > 0.0)

    poly_mass = round(sum(r["dfm_printed_grams"] for r in plates), 2)
    rc_mass = round(sum(h["mass_g"] for h in get_rc_hardware_masses_utahraptor_v1_0(np.eye(4), np.eye(4), [0, 0, 0])), 2)
    est_hours = round(sum(r["dfm_print_hours_p1s"] for r in plates), 2)

    print(
        f"[GATE 5] WALK +131g: {w_rc_s}/20 (min={w_rc_min:+.2f} mm, lift={w_lift_max:.1f} mm) | "
        f"RUN +131g: {r_rc_s}/20 (min={r_rc_min:+.2f} mm, lift={r_lift_max:.1f} mm) | "
        f"COM_off={mean_com_hip_mm:.2f} mm | ArcSlot=[{min(slot_angs):+.1f}, {max(slot_angs):+.1f}] PASS={g3b_pass}"
    )
    print(f"[GATE 6] Polymer={poly_mass:.1f} g | RC={rc_mass:.1f} g | Total={poly_mass + rc_mass:.1f} g | P1S Time={est_hours:.1f} h")

    all_pass = bool(
        g1_wt and g1_220 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_max_oh45 <= 12.0 and dfm100_cnt == len(plates) and g1_plate03_bed_pass
        and foot_zero_base_pass
        and neg_max == 0.0 and lipo_fit_mm3 == 0.0 and g2c_max == 0.0 and g2c_jaw_dyn_max == 0.0 and g2d_pass
        and pos_walk_max == 0.0 and pos_run_max == 0.0 and g3c_max == 0.0
        and max_closure < 1e-4 and g3c_max_pushrod_err <= 0.001 and g3c_max_horn_deg <= 82.0 and telemetry_17_ok
        and g3b_pass and open_cnt == len(bore_res)
        and com_balance_pass
        and w_bare_s == 20 and w_rc_s == 20 and w_rc_min > 0.0
        and r_bare_s == 20 and r_rc_s == 20 and r_rc_min > 0.0
        and w_lift_max >= 26.0 and r_lift_max >= 30.0
    )

    return {
        "all_spec_v007_gates_pass": all_pass,
        "gate1_dfm": {
            "plate_count": len(plates),
            "plates_at_100_pct_dfm": dfm100_cnt,
            "all_watertight": g1_wt,
            "all_le_220mm": g1_220,
            "sealed_voids": g1_voids,
            "floating_components": g1_float,
            "exact_components": g1_comp,
            "max_plate_oh45_pct": round(g1_max_oh45, 2),
            "plate03_min_component_bed_mm2": round(g1_plate03_min_bed_mm2, 2),
            "assembled_bbox_mm": bbox,
        },
        "zero_base_foot": {
            "arch_min_z_mm": arch_min_z,
            "hallux_z_min_mm": foot_audit["hallux_z_min_mm"],
            "sickle_claw_l_mm": sickle_l_z,
            "sickle_claw_r_mm": sickle_r_z,
            "sickle_claw_min_mm": sickle_min_z,
            "support_width_mm": foot_audit["support_width_mm"],
            "support_len_mm": foot_audit["support_len_mm"],
            "support_area_mm2": foot_audit["support_area_mm2"],
            "width_vs_baseline": foot_audit["width_vs_baseline"],
            "area_vs_baseline": foot_audit["area_vs_baseline"],
            "hub_oh45_pct": foot_audit["hub_oh45_pct"],
            "toe_oh45_pct": foot_audit["toe_oh45_pct"],
            "toe_curl_max_deg": float(fspec["toe_curl_max_deg"]),
            "pass": foot_zero_base_pass,
        },
        "gate2_hardware_fit": {
            "neg_cutters_mm3": neg_max,
            "lipo_fit_mm3": lipo_fit_mm3,
            "six_servo_and_jaw_mm3": g2c_max,
            "jaw_dynamic_max_mm3": g2c_jaw_dyn_max,
            "skull_roof_mm": skull_roof_mm,
            "skull_occipital_mm": skull_occipital_mm,
            "pass": (neg_max == 0.0 and lipo_fit_mm3 == 0.0 and g2c_max == 0.0 and g2d_pass),
        },
        "gate3_collisions": {
            "walk_max_mm3": pos_walk_max,
            "run_max_mm3": pos_run_max,
            "bench_sweep_max_mm3": g3c_max,
            "closure_err_mm": round(max_closure, 6),
            "pushrod_err_mm": round(g3c_max_pushrod_err, 6),
            "max_horn_deg": round(g3c_max_horn_deg, 2),
            "telemetry_17_keys": telemetry_17_ok,
            "arc_slot_pass": g3b_pass,
            "arc_slot_range_deg": [round(min(slot_angs), 2), round(max(slot_angs), 2)],
        },
        "gate4_raycast_bores": {
            "open_count": open_cnt,
            "total": len(bore_res),
            "blocked": [b for b in bore_res if not b["open"]],
        },
        "gate5_stability_and_gait": {
            "walk_bare_stable": f"{w_bare_s}/20",
            "walk_rc_131g_stable": f"{w_rc_s}/20",
            "walk_rc_min_margin_mm": w_rc_min,
            "walk_max_swing_lift_mm": w_lift_max,
            "run_bare_stable": f"{r_bare_s}/20",
            "run_rc_131g_stable": f"{r_rc_s}/20",
            "run_rc_min_margin_mm": r_rc_min,
            "run_max_swing_lift_mm": r_lift_max,
            "com_hip_offset_mean_mm": mean_com_hip_mm,
            "com_hip_offset_max_mm": max_com_hip_mm,
            "com_balance_pass": com_balance_pass,
        },
        "gate6_mass_and_time": {
            "total_polymer_mass_g": poly_mass,
            "rc_hardware_mass_g": rc_mass,
            "total_loaded_mass_g": round(poly_mass + rc_mass, 2),
            "est_print_hours_p1s": est_hours,
        },
    }


def run_variant_cli(
    slug: str,
    variant_code: str,
    variant_title: str,
    variant_subtitle: str,
    foot_subtitle: str,
    color_overrides: Dict[str, Tuple[int, int, int]],
    default_params: Dict[str, Any],
    raw_builder: Callable[[Optional[Dict[str, Any]]], Dict[str, Any]],
    out_dir: Path,
) -> None:
    t0 = time.time()
    print(f"Building {variant_title} ({slug})...")
    res = assemble_variant_walker(
        slug=slug,
        variant_code=variant_code,
        variant_title=variant_title,
        variant_subtitle=variant_subtitle,
        foot_subtitle=foot_subtitle,
        color_overrides=color_overrides,
        default_params=default_params,
        raw_builder=raw_builder,
        out_dir=out_dir,
        params=default_params,
        export_plates=True,
    )
    audit = run_variant_verification(slug, variant_code, default_params, raw_builder, res)

    vspec = get_variant_spec(variant_code)
    payload = {
        "slug": slug,
        "status": "CAD-VERIFIED (UNTESTED)",
        "print_status": "UNTESTED",
        "species": "utahraptor",
        "variant": variant_code,
        "variant_slug": vspec["slug"],
        "edition": variant_title,
        "tagline": vspec["tagline"],
        "spec_version": "SPEC v007",
        "total_dfm_printed_grams": audit["gate6_mass_and_time"]["total_polymer_mass_g"],
        "rc_hardware_mass_g": audit["gate6_mass_and_time"]["rc_hardware_mass_g"],
        "est_print_hours_p1s": audit["gate6_mass_and_time"]["est_print_hours_p1s"],
        "assembled_bbox_mm": res["bbox_mm"],
        "assembled_tris": res["tris"],
        "variant_kinematics": vspec["movement_kinematics"],
        "variant_joint_architecture": vspec["joint_architecture"],
        "variant_body_shape": vspec["body_shape_profile"],
        "plates": res["plates"],
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_UTAHRAPTOR,
        "audit": audit,
    }
    (out_dir / "metrics.json").write_text(json.dumps(payload, indent=2))
    print(f"\n[{slug}] ALL SPEC v007 GATES PASS: {audit['all_spec_v007_gates_pass']} (elapsed {time.time() - t0:.1f}s)")
    if not audit["all_spec_v007_gates_pass"]:
        sys.exit(1)
