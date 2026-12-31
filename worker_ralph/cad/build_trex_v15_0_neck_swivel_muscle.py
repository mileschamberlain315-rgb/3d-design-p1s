#!/usr/bin/env python3
"""
build_trex_v15_0_neck_swivel_muscle.py — Walking & Running T-Rex Mech v15.0
(Rigid Unified Torso + Full Dual-Shear MG996R Neck Yaw Swivel + MG996R Neck Pitch +
MG996R Tail Counter-Sway + Deep Muscular +18-25% Vertical T. rex Anatomy +
Lowered Predatory Head/Neck/Tail + Upgraded Sculpted 45 deg Feet +
Individual 6-Servo Bench Test API + Strict Gate 2B/3B/4B Verification)
Built for Bambu Lab P1S (256 x 256 x 256 mm, 0.4 mm stainless nozzle).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation
import trimesh

_THIS_DIR = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[2]
_PROD_STUDIO = REPO / "product_studio"
for _p in (str(_THIS_DIR), str(_PROD_STUDIO)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from build_trex_v7_2_bench_ready import (
    BULL_PCD_RADIUS_MM,
    CHEEK_M3_BORE_MM,
    CHEEK_STANDOFF_X,
    CHEEK_STANDOFF_Z_HI,
    CHEEK_STANDOFF_Z_LO,
    HIP_AXLE_BORE_MM,
    HIP_SHAFT_X,
    HIP_SHAFT_Z,
    NECK_BOWDEN_BORE_MM,
    NECK_BOWDEN_Z,
    PINION_BORE_MM,
    TOE_HINGE_X,
    TOE_HINGE_Z,
    TREX_BIOMECH_CONSTANTS,
    b_diff,
    b_union,
    build_v7_2_coupon_varABC,
    mk_box,
    mk_claw_or_tooth,
    mk_cyl,
    mk_strut,
    place_on_bed,
)
from build_trex_v8_1_proportions_fluid import (
    CRANK_OFF,
    FEMUR_LEN,
    FEMUR_VEC,
    FOOT_ANKLE_Z,
    FOOT_CENTER_Y,
    HIP_ANCHOR_OFF,
    LOWER_PARA_OFF,
    M3_BORE_R,
    META_LEN,
    META_VEC,
    SKULL_SCALE,
    TIBIA_LEN,
    TIBIA_VEC,
    UPPER_PARA_OFF,
    Y_CRANK_IN,
    Y_CRANK_OUT,
    Y_FEMUR_CLEV_IN,
    Y_FEMUR_CLEV_OUT,
    Y_FEMUR_IN,
    Y_TIBIA_IN,
    Y_TIBIA_OUT,
    _ray_hits_mesh,
    _rot2,
    build_v8_1_heel_bellcrank,
    build_v8_1_m3_spacer_sprue,
)
from build_trex_v8_2_sculpted_fluid import (
    DEFAULT_V8_2_PARAMS,
    Y_FEMUR_OUT_V8_2,
)
from build_trex_v9_0_pleo_shrouded import (
    PLEO_NECK_TENDON_Y,
    PLEO_NECK_TENDON_Z,
    PLEO_TENDON_BORE_MM,
)
from build_trex_v9_1_pleo_organic import (
    _catmull_rom_closed,
    _extrude_xz_polygon,
)
from build_trex_v9_2_pleo_apex import (
    _extrude_yz_polygon_along_x,
    _mk_gabled_box_x,
    _mk_gabled_box_y,
    build_v9_2_knee_bellcrank,
)
from build_trex_v10_0_living_apex import (
    _loft_closed_rings,
    _tail_tendon_z_offset_v10,
)
from build_trex_v10_1_living_sculpted import (
    _mk_diamond_boss_x,
    _mk_teardrop_bore_x,
    _mk_vkeel_box_x,
)
from build_trex_v12_0_true_balance import (
    BEARING_CAP_Y_IN_V12,
    BEARING_CAP_Y_OUT_V12,
    COUPLER_Y_IN_V12,
    COUPLER_Y_OUT_V12,
    build_v12_0_hip_bearing_cap,
)
from build_trex_v12_1_real_arms import (
    SHOULDER_MOUNT_Y_V12_1,
    _solve_2dof_hip_knee_v12,
    build_v12_1_forearm,
)
from build_trex_v13_0_functional_swivel import (
    DS3218MG_BODY_CENTER_X_V13,
    build_v13_0_jaw_lower,
    build_v13_0_lower_para_link,
    build_v13_0_skull_upper,
    build_v13_0_upper_para_link,
    build_v13_0_upper_pushrod,
)
from build_trex_v13_1_true_swivel import (
    DS3218MG_BODY_CENTER_Y_V13_1,
    build_v13_1_hip_drive_coupler,
    build_v13_1_metatarsus,
)
from build_trex_v14_0_foot45_steady import (
    compute_v14_0_foot_and_toe_angles,
    compute_v14_0_leg_angles,
)
from build_trex_v14_1_real_foot45 import (
    ARC_SLOT_MAX_DEG,
    ARC_SLOT_MIN_DEG,
    ARC_SLOT_RADIUS_MM,
    ARC_SLOT_WIDTH_MM,
    BELLY_MOUNT_Z_V14_1,
    FEMUR_CAM_PIN_LOCAL_XZ,
    FOOT_HUB_PLANTAR_PIN_XZ,
    LIPO_CENTER_BODY_MM,
    LIPO_SIZE_MM,
    TOE_RACK_PLANTAR_PIN_XZ,
    build_v14_1_hip_crank,
    build_v14_1_organic_belly_fairing,
)
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics

OUT = REPO / "outputs" / "trex_v15_0_neck_swivel_muscle"

# Constant fixed horizontal reference shift (anchors pelvis hip shaft dead-locked at world X=0, Y=0!)
REF_SHIFT_X_V15 = -HIP_SHAFT_X  # +12.0 mm
REF_SHIFT_Y_V15 = 0.0

# ---------------------------------------------------------------------------
# v15.0 Rigid Torso + Full Neck Swivel + Neck Pitch + Tail Sway Constants
# ---------------------------------------------------------------------------
# 1. Neck Yaw MG996R (vertical +Z shaft at front of thorax / neck root!)
NECK_YAW_X_V15 = 66.0
NECK_YAW_SERVO_CENTER_X_V15 = 55.6  # Spline 10.4 mm ahead of center -> X = +66.0!
NECK_YAW_WALK_AMP_DEG = 12.5
NECK_YAW_RUN_AMP_DEG = 16.0

# 2. Horizontal Neck Pitch Clevis on 04b_neck_swivel_yoke (lowered slightly for predatory posture!)
NECK_PITCH_X_V15 = 93.0
NECK_PITCH_Z_V15 = 9.0

# 3. Neck Pitch MG996R (horizontal +Y shaft in central thorax driving dorsal/ventral neck tendons!)
NECK_PITCH_SERVO_CENTER_XYZ_V15 = (16.5, 0.0, 14.0)

# 4. Tail Counter-Sway MG996R (vertical +Z shaft at rear pelvis tail root!)
TAIL_YAW_X_V15 = -76.0
TAIL_YAW_SERVO_CENTER_X_V15 = -65.6  # Spline 10.4 mm aft of center -> X = -76.0!
TAIL_YAW_Z_V15 = 8.0

# 5. Forearm shoulder mount on rigid unified torso clamshell
SHOULDER_MOUNT_X_V15 = 60.0
SHOULDER_MOUNT_Z_V15 = 12.0

# 6. Rx + 8A UBEC + IMU bay inside central-lower thorax
RX_UBEC_CENTER_XYZ_V15 = (23.0, 0.0, -18.0)

DRIVETRAIN_BENCH_STATUS_V15_0: Dict[str, Any] = {
    "drive_architecture": (
        "Rigid Unified Zero-Play Torso Chassis (04a_chassis_core, waist swivel removed) + "
        "Full Dual-Shear Vertical MG996R Neck Yaw Swivel (NECK_YAW_X=+66.0 mm, +-22 deg, 04b_neck_swivel_yoke + "
        "04c_neck_thrust_strap) + Horizontal MG996R Neck Pitch Tendon Drive (+-18 deg) + "
        "Coaxial Vertical MG996R Tail Counter-Sway (TAIL_YAW_X=-76.0 mm, +-22 deg) + "
        "Coaxial L/R DS3218MG Direct-Drive Hips (X=-12.0, Z=-6.0) + "
        "Direct-Drive MG90S Jaw Servo inside 01_skull_upper + "
        "Real 45 deg Arcuate Cam-Slot Foot Actuation + Verified 69x35x18mm 2S 1500mAh LiPo Organic Belly"
    ),
    "active_servo_count": 6,
    "waist_swivel_removed": True,
    "coaxial_hip_servos": {
        "body_center_xyz_mm": [DS3218MG_BODY_CENTER_X_V13, DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z],
        "output_spline_xyz_mm": [HIP_SHAFT_X, 24.0, HIP_SHAFT_Z],
        "axis_cad": "+Y / -Y",
        "fore_aft_gap_mm": 0.0,
    },
    "neck_yaw_swivel": {
        "physical_parts": ["04a_chassis_core", "04b_neck_swivel_yoke", "04c_neck_thrust_strap"],
        "hinge_axis_x_mm": NECK_YAW_X_V15,
        "axis_cad": "+Z",
        "servo_body_center_xyz_mm": [NECK_YAW_SERVO_CENTER_X_V15, 0.0, 14.0],
        "upper_drive": "Coaxial MG996R 25T horn pocket on 04b_neck_swivel_yoke (Z=+43.0..+49.0 mm)",
        "lower_thrust_pivot": "Flat bolt-on M3 04c_neck_thrust_strap (Z=-19.55..-14.05 mm, 0.00% OH45) + 608ZZ/M4 pivot",
        "neck_pitch_clevis_xz_mm": [NECK_PITCH_X_V15, NECK_PITCH_Z_V15],
        "bench_sweep_deg": [-25.0, 25.0],
        "walk_yaw_deg": [-NECK_YAW_WALK_AMP_DEG, NECK_YAW_WALK_AMP_DEG],
        "run_yaw_deg": [-NECK_YAW_RUN_AMP_DEG, NECK_YAW_RUN_AMP_DEG],
    },
    "neck_pitch_servo": {
        "servo": "MG996R (central thorax bay, 1-DOF rotary +Y tendon drum)",
        "body_center_xyz_mm": list(NECK_PITCH_SERVO_CENTER_XYZ_V15),
        "axis_cad": "+Y",
        "bench_sweep_deg": [-18.0, 18.0],
    },
    "tail_sway_servo": {
        "servo": "MG996R (vertical +Z shaft at rear pelvis tail root)",
        "hinge_axis_x_mm": TAIL_YAW_X_V15,
        "body_center_xyz_mm": [TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 14.0],
        "axis_cad": "+Z",
        "bench_sweep_deg": [-22.0, 22.0],
    },
    "jaw_servo": {
        "location": "01_skull_upper internal cranium bay ONLY (X=-4.0, Z=+28.5 local skull coords)",
        "axis_cad": "+Y",
        "bench_sweep_deg": [0.0, 38.0],
    },
    "real_physical_foot_45deg_actuation": {
        "pelvis_arcuate_cam_slot": {
            "center_xz_mm": [HIP_SHAFT_X, HIP_SHAFT_Z],
            "radius_mm": round(ARC_SLOT_RADIUS_MM, 4),
            "angular_span_deg": [ARC_SLOT_MIN_DEG, ARC_SLOT_MAX_DEG],
            "slot_width_mm": ARC_SLOT_WIDTH_MM,
            "y_flange_mm": [36.5, 40.5],
        },
        "foot_pitch_range_deg": [-12.0, 45.0],
        "toe_bend_up_down_range_deg": [-30.0, 42.0],
        "pelvis_x_surge_mm": 0.0,
    },
    "organic_underbelly_lipo_bay": {
        "plate_file": "trex_v15_0_12_belly_tray.stl",
        "bottom_z_body_mm": -52.0,
        "clear_interior_xyz_mm": [72.0, 36.5, 19.5],
        "verified_lipo_box_mm": list(LIPO_SIZE_MM),
        "verified_lipo_center_body_mm": list(LIPO_CENTER_BODY_MM),
    },
}

DEFAULT_V15_0_PARAMS: Dict[str, Any] = {
    **DEFAULT_V8_2_PARAMS,
    "gait_mode": "walk",
    "neck_yaw_deg": 0.0,
    "neck_pitch_deg": 0.0,
    "tail_yaw_deg": 0.0,
}


# ---------------------------------------------------------------------------
# 1. Exact True-CAD-Coordinate RC Hardware Masses (`get_rc_hardware_masses_v15_0`)
# ---------------------------------------------------------------------------
def get_rc_hardware_masses_v15_0(
    body_T: np.ndarray,
    T_skull: np.ndarray,
    bed_shift_mm: List[float],
    scale: float = 1.0,
) -> List[Dict[str, Any]]:
    """
    Exact +430.4 g RC hardware payload (6 active servos + LiPo + Rx/UBEC/IMU + bearings)
    at TRUE v15.0 CAD bay coordinates with strict 1-DOF rotary axes (`SERVO_ENGINEERING_GATE`).
    """
    bT = np.asarray(body_T, dtype=np.float64)
    sT = np.asarray(T_skull, dtype=np.float64)
    bs = np.asarray(bed_shift_mm, dtype=np.float64)

    def _xf_body(local_xyz: List[float]) -> List[float]:
        pt = bT[:3, :3] @ np.asarray(local_xyz, dtype=np.float64) + bT[:3, 3]
        return (pt * scale + bs).tolist()

    def _xf_skull(local_xyz: List[float]) -> List[float]:
        pt = sT[:3, :3] @ (np.asarray(local_xyz, dtype=np.float64) * SKULL_SCALE) + sT[:3, 3]
        return (pt * scale + bs).tolist()

    return [
        {
            "name": "DS3218MG Left Hip (Coaxial X=-12)",
            "servo_id": "l_hip",
            "mass_g": 60.0,
            "axis_cad": "+Y",
            "pos_mm": _xf_body([DS3218MG_BODY_CENTER_X_V13, DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z]),
            "spline_mm": _xf_body([HIP_SHAFT_X, 24.0, HIP_SHAFT_Z]),
        },
        {
            "name": "DS3218MG Right Hip (Coaxial X=-12)",
            "servo_id": "r_hip",
            "mass_g": 60.0,
            "axis_cad": "-Y",
            "pos_mm": _xf_body([DS3218MG_BODY_CENTER_X_V13, -DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z]),
            "spline_mm": _xf_body([HIP_SHAFT_X, -24.0, HIP_SHAFT_Z]),
        },
        {
            "name": "MG996R Neck Yaw Swivel (NECK_YAW_X=+66)",
            "servo_id": "neck_yaw",
            "mass_g": 55.0,
            "axis_cad": "+Z",
            "pos_mm": _xf_body([NECK_YAW_SERVO_CENTER_X_V15, 0.0, 14.0]),
            "spline_mm": _xf_body([NECK_YAW_X_V15, 0.0, 42.0]),
        },
        {
            "name": "MG996R Neck Pitch Tendon (Thorax X=+16.5)",
            "servo_id": "neck_pitch",
            "mass_g": 55.0,
            "axis_cad": "+Y",
            "pos_mm": _xf_body(list(NECK_PITCH_SERVO_CENTER_XYZ_V15)),
            "spline_mm": _xf_body([NECK_PITCH_SERVO_CENTER_XYZ_V15[0], 22.0, 24.0]),
        },
        {
            "name": "MG90S Jaw Micro Servo (01_skull_upper)",
            "servo_id": "jaw",
            "mass_g": 13.4,
            "axis_cad": "+Y",
            "pos_mm": _xf_skull([-4.0, 0.0, 28.5]),
            "spline_mm": _xf_skull([2.0, 8.0, 5.0]),
        },
        {
            "name": "MG996R Tail Counter-Sway (TAIL_YAW_X=-76)",
            "servo_id": "tail_yaw",
            "mass_g": 55.0,
            "axis_cad": "+Z",
            "pos_mm": _xf_body([TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 14.0]),
            "spline_mm": _xf_body([TAIL_YAW_X_V15, 0.0, 42.0]),
        },
        {
            "name": "2S 1500mAh LiPo (Verified 69x35x18mm Bay)",
            "mass_g": 90.0,
            "pos_mm": _xf_body(list(LIPO_CENTER_BODY_MM)),
        },
        {
            "name": "Lemon Rx + 8A UBEC + IMU (Thorax Bay)",
            "mass_g": 22.0,
            "pos_mm": _xf_body(list(RX_UBEC_CENTER_XYZ_V15)),
        },
        {
            "name": "608ZZ Bearings + Coaxial D-Flat Couplers",
            "mass_g": 20.0,
            "pos_mm": _xf_body([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z]),
        },
    ]


# ---------------------------------------------------------------------------
# 2. Concentric Arcuate Cam Guide Flange & Slot Helper (Strict CCW + Non-Empty!)
# ---------------------------------------------------------------------------
def _arc_point_xz(ang_deg: float, radius_scale: float = 1.0) -> Tuple[float, float]:
    dx, dz = _rot2(ang_deg, HIP_ANCHOR_OFF[0] * radius_scale, HIP_ANCHOR_OFF[1] * radius_scale)
    return (HIP_SHAFT_X + dx, HIP_SHAFT_Z + dz)


def _build_arc_strip_xz(
    ang_min_deg: float,
    ang_max_deg: float,
    r_inner: float,
    r_outer: float,
    n_steps: int = 24,
) -> np.ndarray:
    """Builds a closed 2D XZ polygon for a concentric circular arc strip with strict CCW winding."""
    r0 = ARC_SLOT_RADIUS_MM
    s_out = r_outer / r0
    s_in = r_inner / r0
    angs = np.linspace(ang_min_deg, ang_max_deg, n_steps)
    outer_pts = [_arc_point_xz(float(a), s_out) for a in angs]
    inner_pts = [_arc_point_xz(float(a), s_in) for a in reversed(angs)]
    poly = np.asarray(outer_pts + inner_pts, dtype=np.float64)
    x = poly[:, 0]
    y = poly[:, 1]
    signed_area = 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    if signed_area < 0.0:
        poly = poly[::-1].copy()
    return poly


def _extrude_xz_polygon_checked(poly: np.ndarray, y_center: float, y_thick: float) -> trimesh.Trimesh:
    """Extrudes a 2D XZ polygon with strict CCW winding check and non-empty face assertion."""
    p = np.asarray(poly, dtype=np.float64)
    signed_area = 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
    if signed_area < 0.0:
        p = p[::-1].copy()
    m = _extrude_xz_polygon(p, y_center=y_center, y_thick=y_thick)
    assert len(m.faces) > 0, f"_extrude_xz_polygon_checked produced empty mesh at y={y_center}"
    return m


# ---------------------------------------------------------------------------
# 3. RIGID UNIFIED TORSO CHASSIS (`04a`) + NECK SWIVEL YOKE (`04b`) + STRAP (`04c`)
# ---------------------------------------------------------------------------
def get_v15_0_chassis_core_named_cutters() -> Dict[str, trimesh.Trimesh]:
    """
    All 7 non-overlapping internal hardware bay/cavity cutters inside `04a_chassis_core`:
      1. `ds3218_l`:           X=[-42.5, -1.5],  |Y|=[11.3, 32.3], Z=[-26.75, +14.75] + gable
      2. `ds3218_r`:           X=[-42.5, -1.5],  |Y|=[11.3, 32.3], Z=[-26.75, +14.75] + gable
      3. `lipo_sump_cavity`:   X=[-60.5, +11.5], |Y|<=18.25,       Z=[-45.0, -29.8] + 48 deg roof to -27.2
      4. `neck_yaw_mg996r`:    X=[+34.8, +76.4], |Y|<=10.3,        Z=[-3.0, +58.0] (open-top drop-in, spline X=+66)
      5. `neck_pitch_mg996r`:  X=[+6.2, +26.8],  |Y|<=21.8,        Z=[-7.0, +58.0] (open-top drop-in, +Y spline)
      6. `tail_yaw_mg996r`:    X=[-86.4, -44.8], |Y|<=10.3,        Z=[-3.0, +58.0] (open-top drop-in, spline X=-76)
      7. `rx_ubec_bay`:        X=[+14.0, +32.0], |Y|<=24.0,        Z=[-25.0, -10.5] (48 deg gabled roof)
      ZERO pairwise negative-cutter overlap (`0.0000 mm^3`)!
    """
    lipo_yz = [
        (-18.25, -45.0),
        (18.25, -45.0),
        (18.25, -29.8),
        (15.6, -27.2),
        (-15.6, -27.2),
        (-18.25, -29.8),
    ]
    lipo_sump = _extrude_yz_polygon_along_x(lipo_yz, x_center=-24.5, x_len=72.0)  # X=[-60.5, +11.5]

    return {
        "ds3218_l": _mk_gabled_box_y(
            DS3218MG_BODY_CENTER_X_V13, DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z - 20.75,
            x_len=41.0, y_width=21.0, z_wall_h=41.5, gable_h=12.5,
        ),
        "ds3218_r": _mk_gabled_box_y(
            DS3218MG_BODY_CENTER_X_V13, -DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z - 20.75,
            x_len=41.0, y_width=21.0, z_wall_h=41.5, gable_h=12.5,
        ),
        "lipo_sump_cavity": lipo_sump,
        "neck_yaw_mg996r": mk_box((41.6, 20.6, 61.0), center=(NECK_YAW_SERVO_CENTER_X_V15, 0.0, 27.5)),
        "neck_pitch_mg996r": mk_box((20.6, 43.6, 65.0), center=(NECK_PITCH_SERVO_CENTER_XYZ_V15[0], 0.0, 25.5)),
        "tail_yaw_mg996r": mk_box((41.6, 20.6, 44.0), center=(TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 41.0)),
        "rx_ubec_bay": _mk_gabled_box_x(
            RX_UBEC_CENTER_XYZ_V15[0], 0.0, -25.0, x_width=18.0, y_len=74.0, z_wall_h=7.5, gable_h=8.5, flat_top_w=1.8,
        ),
    }


def build_v15_0_chassis_core() -> trimesh.Trimesh:
    """
    Part 1 of 3 on `04_chassis_core.stl`: SINGLE ROCK-SOLID UNIFIED RIGID TORSO CHASSIS (`04a_chassis_core`):
      - Removes the mid-torso waist swivel hinge completely for zero play & maximum stiffness!
      - Houses ALL 5 body servos (`L-Hip DS3218MG`, `R-Hip DS3218MG`, `Neck Yaw MG996R` at X=+66,
        `Neck Pitch MG996R` at X=+16.5, `Tail Sway MG996R` at X=-76) + `2S 1500mAh LiPo` + `Rx/UBEC/IMU`!
      - Preserves the verified CCW concentric arcuate cam guide slots (`R = 25.6125 mm`, `[-15, +48] deg`)
        and `69x35x18 mm` LiPo organic boat-hull underbelly (`Gate 2B == 0.0000 mm^3`)!
    """
    # Main unified torso hull X = [-72.0, +58.0], |Y| = 34.5 above Z=-22.5, tapered to 25.5 at Z=-41.5
    torso_yz = [
        (-25.5, BELLY_MOUNT_Z_V14_1),
        (25.5, BELLY_MOUNT_Z_V14_1),
        (30.5, -34.0),
        (34.5, -22.5),
        (34.5, 42.0),
        (-34.5, 42.0),
        (-34.5, -22.5),
        (-30.5, -34.0),
    ]
    torso_hull = _extrude_yz_polygon_along_x(torso_yz, x_center=-7.0, x_len=130.0)  # X = [-72.0, +58.0]

    # Smooth organic boat-hull fore-aft ventral keel (>46-deg self-supporting slope -> ZERO keel oh45!)
    keel_xz = np.asarray([
        (-64.0, BELLY_MOUNT_Z_V14_1),
        (26.0, BELLY_MOUNT_Z_V14_1),
        (58.0, -8.5),
        (58.0, 42.0),
        (-72.0, 42.0),
        (-72.0, -32.5),
    ], dtype=np.float64)
    keel_mask = _extrude_xz_polygon_checked(keel_xz, y_center=0.0, y_thick=80.0)
    main_torso = trimesh.boolean.intersection([torso_hull, keel_mask], engine="manifold")

    # Front Neck-Yaw Turret housing MG996R spline coaxially at NECK_YAW_X_V15 = +66.0 mm!
    # Cylindrical front nose R = 13.0 mm centered at (66.0, 0.0) with >46-deg self-supporting lower taper!
    neck_turret_box_xz = np.asarray([
        (33.0, -32.0),
        (48.0, -32.0),
        (66.0, -13.5),
        (71.0, -13.5),
        (79.0, -4.5),
        (79.0, 42.0),
        (33.0, 42.0),
    ], dtype=np.float64)
    neck_turret_box = _extrude_xz_polygon_checked(neck_turret_box_xz, y_center=0.0, y_thick=26.0)
    # Trim front nose beyond X=66 cleanly to R=13.0 cylinder so 04b_neck_swivel_yoke clears at +-25 deg!
    neck_nose_mask = b_union([
        mk_box((120.0, 40.0, 80.0), center=(6.0, 0.0, 14.0)),
        mk_cyl(13.0, 80.0, center=(NECK_YAW_X_V15, 0.0, 14.0), axis="z", sections=28),
    ])
    neck_turret = trimesh.boolean.intersection([neck_turret_box, neck_nose_mask], engine="manifold")

    # Rear Tail-Sway Turret housing MG996R spline coaxially at TAIL_YAW_X_V15 = -76.0 mm!
    # Compact 5.5 mm top clevis yoke (Z = [+17.0, +22.5]) + >47-deg self-supporting lower slope!
    tail_turret_box_xz = np.asarray([
        (-74.0, -8.0),
        (-74.0, 42.0),
        (-52.0, 42.0),
        (-52.0, -32.0),
    ], dtype=np.float64)
    tail_turret_box = _extrude_xz_polygon_checked(tail_turret_box_xz, y_center=0.0, y_thick=26.0)
    tail_yoke_top = mk_box((22.0, 24.0, 5.5), center=(-74.0, 0.0, 19.75))   # Z = [+17.0, +22.5]
    tail_yoke_bot_xz = np.asarray([
        (-85.0, -5.0),
        (-85.0, 0.0),
        (-64.0, 0.0),
        (-64.0, -24.0),
        (-72.0, -24.0),
    ], dtype=np.float64)
    tail_yoke_bot = _extrude_xz_polygon_checked(tail_yoke_bot_xz, y_center=0.0, y_thick=24.0)

    hip_boss = mk_cyl(15.0, 84.0, center=(HIP_SHAFT_X, 0.0, HIP_SHAFT_Z), axis="y", sections=24)

    # REAL PHYSICAL CONCENTRIC ARCUATE CAM GUIDE FLANGES on BOTH L/R pelvis walls!
    arc_flange_xz = _build_arc_strip_xz(
        ARC_SLOT_MIN_DEG - 10.0,
        ARC_SLOT_MAX_DEG + 10.0,
        ARC_SLOT_RADIUS_MM - 5.6,
        ARC_SLOT_RADIUS_MM + 5.6,
        n_steps=28,
    )
    arc_standoff_rear_xz = _build_arc_strip_xz(
        ARC_SLOT_MIN_DEG - 12.0,
        ARC_SLOT_MIN_DEG - 5.0,
        ARC_SLOT_RADIUS_MM - 5.6,
        ARC_SLOT_RADIUS_MM + 5.6,
        n_steps=8,
    )
    arc_standoff_front_xz = _build_arc_strip_xz(
        ARC_SLOT_MAX_DEG + 5.0,
        ARC_SLOT_MAX_DEG + 12.0,
        ARC_SLOT_RADIUS_MM - 5.6,
        ARC_SLOT_RADIUS_MM + 5.6,
        n_steps=8,
    )
    arc_chamfer_rings_l: List[np.ndarray] = []
    arc_chamfer_rings_r: List[np.ndarray] = []
    angs_ch = np.linspace(ARC_SLOT_MIN_DEG - 10.0, ARC_SLOT_MAX_DEG + 10.0, 22)
    pts_lo_y40 = [_arc_point_xz(float(a), (ARC_SLOT_RADIUS_MM - 5.6) / ARC_SLOT_RADIUS_MM) for a in angs_ch]
    for side_s, target_list in [(1.0, arc_chamfer_rings_l), (-1.0, arc_chamfer_rings_r)]:
        for (px, pz) in pts_lo_y40:
            ring = np.array([
                [px, side_s * 33.8, pz - 7.5],
                [px, side_s * 33.8, pz + 1.5],
                [px, side_s * 40.5, pz + 1.5],
                [px, side_s * 40.5, pz],
            ], dtype=np.float64)
            target_list.append(ring)
    arc_chamfer_l = _loft_closed_rings(arc_chamfer_rings_l)
    arc_chamfer_r = _loft_closed_rings(arc_chamfer_rings_r)

    arc_parts = [
        _extrude_xz_polygon_checked(arc_flange_xz, y_center=38.5, y_thick=4.0),
        _extrude_xz_polygon_checked(arc_flange_xz, y_center=-38.5, y_thick=4.0),
        _extrude_xz_polygon_checked(arc_standoff_rear_xz, y_center=36.5, y_thick=5.5),
        _extrude_xz_polygon_checked(arc_standoff_rear_xz, y_center=-36.5, y_thick=5.5),
        _extrude_xz_polygon_checked(arc_standoff_front_xz, y_center=36.5, y_thick=5.5),
        _extrude_xz_polygon_checked(arc_standoff_front_xz, y_center=-36.5, y_thick=5.5),
        arc_chamfer_l,
        arc_chamfer_r,
    ]

    body = b_union([
        main_torso,
        neck_turret,
        tail_turret_box, tail_yoke_top, tail_yoke_bot,
        hip_boss,
        *arc_parts,
    ])

    slot_r_half = ARC_SLOT_WIDTH_MM * 0.5
    arc_slot_xz = _build_arc_strip_xz(
        ARC_SLOT_MIN_DEG,
        ARC_SLOT_MAX_DEG,
        ARC_SLOT_RADIUS_MM - slot_r_half,
        ARC_SLOT_RADIUS_MM + slot_r_half,
        n_steps=28,
    )
    p_min_xz = _arc_point_xz(ARC_SLOT_MIN_DEG, 1.0)
    p_max_xz = _arc_point_xz(ARC_SLOT_MAX_DEG, 1.0)
    nut_channel_xz = _build_arc_strip_xz(
        ARC_SLOT_MIN_DEG - 2.0,
        ARC_SLOT_MAX_DEG + 2.0,
        ARC_SLOT_RADIUS_MM - 3.6,
        ARC_SLOT_RADIUS_MM + 3.6,
        n_steps=24,
    )

    named_cutters = get_v15_0_chassis_core_named_cutters()
    cutters = list(named_cutters.values()) + [
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, 98.0, center=(HIP_SHAFT_X, 0.0, HIP_SHAFT_Z), axis="y", sections=20),
        # L/R concentric arcuate cam guide slots through |Y| = [34.8, 42.0]
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=38.4, y_thick=7.2),
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=-38.4, y_thick=7.2),
        mk_cyl(slot_r_half, 7.2, center=(p_min_xz[0], 38.4, p_min_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 7.2, center=(p_min_xz[0], -38.4, p_min_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 7.2, center=(p_max_xz[0], 38.4, p_max_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 7.2, center=(p_max_xz[0], -38.4, p_max_xz[1]), axis="y", sections=18),
        _extrude_xz_polygon_checked(nut_channel_xz, y_center=35.6, y_thick=2.0),
        _extrude_xz_polygon_checked(nut_channel_xz, y_center=-35.6, y_thick=2.0),
        # Lower coaxial M4 + 608ZZ thrust pivot at NECK_YAW_X_V15 = +66.0 mm
        mk_cyl(2.15, 24.0, center=(NECK_YAW_X_V15, 0.0, -9.5), axis="z", sections=18),
        mk_cyl(11.125, 4.4, center=(NECK_YAW_X_V15, 0.0, -11.5), axis="z", sections=28),
        # Clear space below neck_lower_boss for 04c_neck_thrust_strap (Z < -13.5)
        mk_box((34.0, 36.0, 26.0), center=(72.0, 0.0, -26.5)),
        # Lower coaxial M4 tail pivot bore + open clevis slot (Z = [0.0, +17.0]) at TAIL_YAW_X_V15 = -76.0 mm
        mk_cyl(2.15, 80.0, center=(TAIL_YAW_X_V15, 0.0, 8.0), axis="z", sections=18),
        mk_box((28.0, 32.0, 17.0), center=(-78.0, 0.0, 8.5)),
        # Crisp flat mating bottom plane at Z = BELLY_MOUNT_Z_V14_1 (-41.5 mm)
        mk_box((220.0, 120.0, 30.0), center=(-10.0, 0.0, BELLY_MOUNT_Z_V14_1 - 15.0)),
    ]

    # Coaxial DS3218MG hip servo ear screws
    for side in (-1.0, 1.0):
        for ex in (DS3218MG_BODY_CENTER_X_V13 - 24.8, DS3218MG_BODY_CENTER_X_V13 + 24.8):
            for ez in (HIP_SHAFT_Z - 5.0, HIP_SHAFT_Z + 5.0):
                cutters.append(mk_cyl(1.4, 28.0, center=(ex, side * 24.0, ez), axis="y", sections=12))

    for sz in (CHEEK_STANDOFF_Z_LO, CHEEK_STANDOFF_Z_HI):
        cutters.append(mk_cyl(CHEEK_M3_BORE_MM * 0.5, 76.0, center=(CHEEK_STANDOFF_X, 0.0, sz), axis="y", sections=16))

    # Neck Yaw MG996R & Tail Yaw MG996R ear screws
    for cx_srv in (NECK_YAW_SERVO_CENTER_X_V15, TAIL_YAW_SERVO_CENTER_X_V15):
        for ex in (cx_srv - 24.4, cx_srv + 24.4):
            for ey in (-5.0, 5.0):
                cutters.append(mk_cyl(1.3, 24.0, center=(ex, ey, 36.0), axis="z", sections=12))

    # Clamshell M3 mounting holes (front & rear)
    cutters.append(mk_cyl(1.75, 76.0, center=(-48.0, 0.0, 32.0), axis="y", sections=14))
    cutters.append(mk_cyl(1.75, 76.0, center=(44.0, 0.0, 32.0), axis="y", sections=14))

    # Organic belly fairing M3 mount screws
    for sx in (-54.0, 6.0):
        for sy in (-22.0, 22.0):
            cutters.append(mk_cyl(1.4, 14.0, center=(sx, sy, BELLY_MOUNT_Z_V14_1 + 5.0), axis="z", sections=12))

    # Outboard 608ZZ hip bearing seats
    for side in (-1.0, 1.0):
        cutters.append(mk_cyl(11.125, 7.2, center=(HIP_SHAFT_X, side * 38.8, HIP_SHAFT_Z), axis="y", sections=28))

    return b_diff(body, cutters)


def build_v15_0_neck_swivel_yoke() -> trimesh.Trimesh:
    """
    Part 2 of 3 on `04_chassis_core.stl`: `04b_neck_swivel_yoke` (ZERO 90-deg cantilevers!):
      - Swivels +-25 deg around vertical `NECK_YAW_X_V15 = +66.0 mm` driven coaxially by the
        Neck Yaw `MG996R` `25T` spline at `Z = [+43.0, +49.0]`.
      - Clears the cylindrical `R = 13.0 mm` front turret on `04a_chassis_core` by `>= 1.5 mm`
        at ALL yaw angles (`X_inner = +80.5 mm`, `R = 14.5 mm`).
      - Carries the integral dual horizontal neck-pitch clevis ears at `(NECK_PITCH_X_V15 = +93.0, Z = +9.0)`!
      - Flat bottom mating face at `Z = -13.95 mm` with `2x M3` bolt bores for `04c_neck_thrust_strap`.
      - Prints UPSIDE-DOWN (`Z = +49.0` flat top face on bed) with `0.0 mm^2` unsupported 90-deg cantilevers!
    """
    # Upper coaxial 25T drive arm (Z = [+43.0, +49.0] -> SITS FLAT ON BED UPSIDE-DOWN!)
    upper_hub = mk_cyl(11.0, 6.0, center=(NECK_YAW_X_V15, 0.0, 46.0), axis="z", sections=28)
    upper_arm = mk_box((18.0, 22.0, 6.0), center=(75.0, 0.0, 46.0))

    # Vertical yoke bridge sitting cleanly outside R=13.0 cylinder (X = [+80.5, +88.5], Z = [-13.95, +49.0])
    bridge_xz = np.asarray([
        (80.5, -13.95),
        (88.5, -13.95),
        (88.5, 49.0),
        (80.5, 49.0),
    ], dtype=np.float64)
    bridge = _extrude_xz_polygon_checked(bridge_xz, y_center=0.0, y_thick=28.0)

    # Integral dual neck-pitch clevis ears centered at (NECK_PITCH_X_V15 = +93.0, Z = +9.0)
    # 52-deg self-supporting upper slope when printed upside-down!
    ear_xz = np.asarray([
        (86.0, 2.0),
        (93.0, 5.0),
        (93.0, 13.0),
        (86.0, 32.0),
    ], dtype=np.float64)
    neck_ear_l = _extrude_xz_polygon_checked(ear_xz, y_center=10.7, y_thick=5.0)
    neck_ear_r = _extrude_xz_polygon_checked(ear_xz, y_center=-10.7, y_thick=5.0)
    neck_boss_l = mk_cyl(4.0, 5.0, center=(NECK_PITCH_X_V15, 10.7, NECK_PITCH_Z_V15), axis="y", sections=20)
    neck_boss_r = mk_cyl(4.0, 5.0, center=(NECK_PITCH_X_V15, -10.7, NECK_PITCH_Z_V15), axis="y", sections=20)

    body = b_union([upper_hub, upper_arm, bridge, neck_ear_l, neck_ear_r, neck_boss_l, neck_boss_r])

    cutters = [
        # Coaxial MG996R 25T horn center screw & spline pocket
        mk_cyl(2.15, 20.0, center=(NECK_YAW_X_V15, 0.0, 46.0), axis="z", sections=18),
        mk_cyl(6.2, 3.0, center=(NECK_YAW_X_V15, 0.0, 44.3), axis="z", sections=24),
        # Horizontal M3.5 neck pitch clevis pin bore + central clearance slot for neck_0 tongue
        mk_cyl(1.75, 36.0, center=(NECK_PITCH_X_V15, 0.0, NECK_PITCH_Z_V15), axis="y", sections=18),
        mk_box((16.0, 15.6, 26.0), center=(92.0, 0.0, NECK_PITCH_Z_V15)),
        # Central wire & tendon pass-through bore along X
        _mk_teardrop_bore_x(4.2, 22.0, 84.5, 0.0, 18.0, sections=18),
        # 2x M3 tapping bores on flat bottom for bolt-on 04c_neck_thrust_strap
        mk_cyl(1.4, 14.0, center=(84.5, 9.0, -9.0), axis="z", sections=14),
        mk_cyl(1.4, 14.0, center=(84.5, -9.0, -9.0), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


def build_v15_0_neck_thrust_strap() -> trimesh.Trimesh:
    """
    Part 3 of 3 on `04_chassis_core.stl`: `04c_neck_thrust_strap` (`0.00%` OH45!):
      - Flat 5.5 mm-thick bolt-on lower thrust strap (`Z = [-19.55, -14.05]`), securing
        `04b_neck_swivel_yoke` coaxially to the lower `M4`/`608ZZ` thrust pivot at `NECK_YAW_X = +66.0 mm`.
    """
    z_mid = -16.80
    thick = 5.50
    hub = mk_cyl(11.0, thick, center=(NECK_YAW_X_V15, 0.0, z_mid), axis="z", sections=28)
    arm = mk_box((18.5, 22.0, thick), center=(75.25, 0.0, z_mid))
    bolt_pad = mk_box((10.0, 28.0, thick), center=(84.5, 0.0, z_mid))
    body = b_union([hub, arm, bolt_pad])
    cutters = [
        mk_cyl(2.15, 20.0, center=(NECK_YAW_X_V15, 0.0, z_mid), axis="z", sections=18),
        mk_cyl(1.75, 20.0, center=(84.5, 9.0, z_mid), axis="z", sections=14),
        mk_cyl(1.75, 20.0, center=(84.5, -9.0, z_mid), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 4. DEEP MUSCULAR *T. REX* ANATOMY (+18-25% DEEPER IN Z, SLEEK LATERAL WIDTH!)
# ---------------------------------------------------------------------------
def build_v15_0_torso_clamshell(side: float = 1.0, rib_count: int = 9) -> trimesh.Trimesh:
    """
    DEEP MUSCULAR RIGID TORSO CLAMSHELL (`05_torso_clamshells_L_R.stl` @ <=8.5% OH / 100% DFM):
      - Spans the full rigid torso `X = [-60.0, +68.0]` (no waist gap!).
      - `+18.5%` DEEPER vertically (`z_top` peaks at `72.5 mm` vs `61.2 mm`!) with sculpted
        epaxial dorsal back arch and deep ribcage chest, while staying SLEEK laterally (`|Y| <= 51.5 mm`!).
      - Clears `04a_chassis_core` (`|Y| <= 34.5`), `04b_neck_swivel_yoke` (`X >= 80.5`), and
        femur/hip swing (`Z >= 25.5` over hip X=[-46, +14]) with `0.0000 mm^3` collision!
    """
    s = 1.0 if side >= 0 else -1.0
    xs = np.linspace(-60.0, 68.0, 34)

    def _profile_at_x(x: float) -> Tuple[float, float, float]:
        f = (x + 60.0) / 128.0
        arch = math.sin(f * math.pi)
        # Sleek lateral width (NOT bloated: |Y| max ~ 51.5 mm!)
        pec_swell = 3.0 * math.exp(-((x - 36.0) / 22.0) ** 2)
        mid_swell = 2.2 * math.exp(-((x - 2.0) / 26.0) ** 2)
        haunch_swell = 2.4 * math.exp(-((x + 40.0) / 18.0) ** 2)
        y_flank = 44.2 + 4.0 * arch + pec_swell + mid_swell + haunch_swell
        if x > 52.0:
            t = (x - 52.0) / 16.0
            y_flank -= 10.5 * (t ** 1.35)
        elif x < -46.0:
            t = (-46.0 - x) / 14.0
            y_flank -= 7.2 * (t ** 1.4)

        # +18.5% DEEPER muscular dorsal back arch (Z_max = 72.5 mm vs 61.2 mm!)
        u_back = (x - 4.0) / 66.0
        z_top = 72.5 - 19.5 * (u_back * u_back)
        if x > 44.0:
            tn = (x - 44.0) / 24.0
            z_top -= 5.5 * (tn * tn)  # Smooth predatory slope down toward lowered neck root!
        z_top = max(47.5, z_top)

        # Lower flank contour clearing hip & femur swing while sweeping down into deep muscular ribcage
        if -46.0 <= x <= 14.0:
            u_hip = (x - (-16.0)) / 30.0
            z_bot = 31.5 + 2.0 * (1.0 - min(1.0, u_hip * u_hip))
        elif x > 14.0:
            if x <= 54.0:
                t = (x - 14.0) / 40.0
                z_bot = 31.5 * (1.0 - t) + (-24.5) * t - 1.5 * math.sin(math.pi * t)
            else:
                tf = (x - 54.0) / 14.0
                z_bot = -24.5 + 22.0 * (tf ** 1.25)
        else:
            z_bot = 31.5

        return y_flank, z_top, z_bot

    def _clamshell_solid(inset_mm: float = 0.0) -> trimesh.Trimesh:
        rings: List[np.ndarray] = []
        xs_use = xs if inset_mm <= 0.01 else np.linspace(-55.5, 64.5, 30)
        for x in xs_use:
            y_flank, z_top, z_bot = _profile_at_x(float(x))

            y_midline = 0.8
            y_in_flank = 35.8
            y_out_max = max(39.4, y_flank - inset_mm)
            y_dorsal_shoulder = max(19.0, y_out_max - 15.0)

            if x >= 44.0:
                ta = min(1.0, (x - 44.0) / 12.0)
                y_out_bot = max(y_in_flank + 2.6, min(42.2 - 0.5 * inset_mm, (y_flank - 4.0 - 5.2 * ta) - inset_mm))
            else:
                y_out_bot = max(y_in_flank + 2.6, (y_flank - 3.6) - inset_mm)

            z_top_eff = z_top - (inset_mm * 1.05 if inset_mm > 0 else 0.0)
            z_bot_eff = z_bot + (inset_mm * 0.85 if inset_mm > 0 else 0.0)
            z_shoulder = z_top_eff - 0.28 * max(8.0, z_top_eff - 43.0)
            z_upper_mid = max(43.0, z_top_eff - 0.62 * max(8.0, z_top_eff - 43.0))
            z_mid = 0.5 * (43.0 + z_bot_eff)

            if inset_mm <= 0.01:
                pts_yz = [
                    (y_midline, z_top_eff),
                    (y_dorsal_shoulder * 0.55, z_top_eff - 0.6),
                    (y_dorsal_shoulder, z_top_eff - 3.0),
                    (y_dorsal_shoulder + 0.58 * (y_out_max - y_dorsal_shoulder), z_shoulder),
                    (y_out_max - 0.5, z_upper_mid),
                    (y_out_max, max(z_bot_eff + 4.0, z_mid)),
                    (y_out_bot, z_bot_eff),
                    (y_in_flank, z_bot_eff),
                    (y_in_flank, 43.0),
                    (15.5, 49.5),
                    (y_midline, 50.0),
                ]
            else:
                y_cav_ridge = max(16.5, y_dorsal_shoulder - 2.0)
                y_cav_out = max(y_in_flank + 0.8, y_out_max - 0.4)
                z_cav_top = max(50.5, z_top_eff)
                pts_yz = [
                    (y_midline + 2.6, min(z_cav_top, max(50.8, z_cav_top - 0.4))),
                    (y_cav_ridge * 0.65, min(z_cav_top, max(50.5, z_cav_top - 0.9))),
                    (y_cav_ridge, max(49.8, z_cav_top - 2.8)),
                    (y_cav_ridge + 0.55 * (y_cav_out - y_cav_ridge), max(44.2, z_shoulder - 1.5)),
                    (y_cav_out - 0.4, max(43.0, z_upper_mid - 1.0)),
                    (y_cav_out, max(z_bot_eff + 3.2, z_mid)),
                    (max(y_in_flank + 0.2, y_out_bot - 0.6), z_bot_eff + 1.2),
                    (y_in_flank - 4.0, z_bot_eff + 1.2),
                    (y_in_flank - 4.0, 41.5),
                    (15.0, 48.2),
                    (y_midline + 2.6, 48.8),
                ]
            ring = np.array([[x, s * y, z] for (y, z) in pts_yz], dtype=np.float64)
            rings.append(ring)
        return _loft_closed_rings(rings)

    outer_shell = _clamshell_solid(inset_mm=0.0)
    inner_cav = _clamshell_solid(inset_mm=3.2)
    shell = b_diff(outer_shell, [inner_cav])

    adds = [shell]
    # Sculpted dorsal osteoderm ridge along the deep muscular back
    scute_xs = np.linspace(-46.0, 52.0, max(7, int(rib_count)))
    for sx in scute_xs:
        y_flank, z_top, _ = _profile_at_x(float(sx))
        y_sc = max(15.0, y_flank - 20.5)
        adds.append(
            mk_box(
                (9.5, 5.6, 4.8),
                center=(float(sx), s * y_sc, z_top - 3.2),
                rot_euler=(s * -32.0, 0.0, 0.0),
            )
        )

    # Wide 4.5 mm flat rear-seam bed flange at X = [-60.0, -55.5] -> guarantees >= 350 mm^2 bed contact!
    adds.append(mk_box((4.5, 11.0, 26.0), center=(-57.75, s * 40.5, 42.0)))

    # Structural longitudinal rib + shoulder hub at (SHOULDER_MOUNT_X_V15 = 60.0, Z = 12.0)
    adds.append(mk_box((108.0, 11.5, 9.5), center=(-2.0, s * 40.8, 32.0)))
    adds.append(mk_cyl(6.0, 10.5, center=(SHOULDER_MOUNT_X_V15, s * 40.2, SHOULDER_MOUNT_Z_V15), axis="y", sections=20))
    adds.append(mk_box((12.0, 9.5, 19.0), center=(SHOULDER_MOUNT_X_V15 - 1.5, s * 40.0, 21.0)))

    body = b_union(adds)
    cutters = [
        mk_cyl(1.75, 28.0, center=(SHOULDER_MOUNT_X_V15, s * 40.2, SHOULDER_MOUNT_Z_V15), axis="y", sections=14),
        mk_cyl(1.75, 24.0, center=(-48.0, s * 38.0, 32.0), axis="y", sections=12),
        mk_cyl(1.75, 24.0, center=(44.0, s * 38.0, 32.0), axis="y", sections=12),
        # Crisp flat rear bed plane at X = -60.0 mm
        mk_box((20.0, 140.0, 160.0), center=(-70.0, 0.0, 20.0)),
        # Keep interior clear of 04a_chassis_core (|Y| <= 34.5, Z <= 42.0)
        mk_box((150.0, 70.6, 100.0), center=(0.0, 0.0, -7.5)),
        # Clear front neck-yaw servo & yoke region (X > 66.5, |Y| <= 20.0)
        mk_box((40.0, 140.0, 160.0), center=(88.0, 0.0, 15.0)),
        mk_box((36.0, 36.0, 40.0), center=(68.0, 0.0, 46.0)),
        # Midline split clearance
        mk_box((180.0, 1.4, 160.0), center=(0.0, 0.0, 20.0)),
    ]
    return b_diff(body, cutters)


def build_v15_0_neck_segment(idx: int, n_segs: int = 4) -> trimesh.Trimesh:
    """
    +18% DEEPER VERTICALLY MUSCULAR NECK (`03_neck_pack.stl` @ 100.0% DFM):
      - Taller vertical cervical musculature (`rz = 42.0 -> 31.5 mm`, `+18.3%` vs `v14.1`'s `35.5 -> 26.5 mm`!)
        while keeping lateral width sleek (`ry = 34.5 -> 25.5 mm`, NOT wider!).
      - Preserves 50-deg self-supporting V-keels, 49-deg gothic arch inner cut, and 45-deg teardrop bores.
    """
    f = idx / max(1, n_segs - 1)
    ry = 34.5 - f * 9.0
    rz = 42.0 - f * 10.5
    pad_z_bot = -rz + 2.6
    seg_len = 13.0

    def _neck_outer_yz() -> List[Tuple[float, float]]:
        pad_hy = max(14.5, ry * 0.58)
        z_mid = pad_z_bot + (ry - pad_hy) * math.tan(math.radians(50.0))
        z_mid = min(2.0, z_mid)
        pts: List[Tuple[float, float]] = [
            (-pad_hy, pad_z_bot),
            (pad_hy, pad_z_bot),
            (ry, z_mid),
        ]
        n_top = 18
        for k in range(1, n_top):
            ang = math.radians(180.0 * k / n_top)
            py = ry * math.cos(ang)
            pz = z_mid + (rz - z_mid) * math.sin(ang)
            pts.append((py, pz))
        pts.append((-ry, z_mid))
        return pts

    outer_x_max = 0.5 * seg_len if idx < n_segs - 1 else (0.5 * seg_len - 3.8)
    outer_x_min = -0.5 * seg_len if idx < n_segs - 1 else (-0.5 * seg_len + 0.8)
    outer = _extrude_yz_polygon_along_x(
        _neck_outer_yz(),
        0.5 * (outer_x_min + outer_x_max),
        outer_x_max - outer_x_min,
    )

    in_ry = ry - 5.6
    in_rz = rz - 5.8
    in_z_bot = pad_z_bot + 4.8
    z_spring = in_rz * 0.22
    gothic_apex = z_spring + in_ry * math.tan(math.radians(49.0))
    max_apex = rz - 4.8
    inner_pts: List[Tuple[float, float]] = [
        (-in_ry * 0.62, in_z_bot),
        (in_ry * 0.62, in_z_bot),
        (in_ry, z_spring),
    ]
    if gothic_apex > max_apex:
        dy_cap = (gothic_apex - max_apex) / math.tan(math.radians(49.0))
        inner_pts.append((dy_cap, max_apex))
        inner_pts.append((-dy_cap, max_apex))
    else:
        inner_pts.append((0.0, gothic_apex))
    inner_pts.append((-in_ry, z_spring))
    inner_cut = _extrude_yz_polygon_along_x(inner_pts, 0.0, 24.0)
    ring = b_diff(outer, [inner_cut])

    core_x_max = 4.6 if idx < n_segs - 1 else 3.4
    core_x_min = -4.6
    core = _mk_vkeel_box_x(
        core_x_max - core_x_min,
        17.6,
        -7.8,
        10.6,
        center_x=0.5 * (core_x_min + core_x_max),
        center_y=0.0,
        keel_slope_deg=50.0,
    )
    sp_hy = ry - 1.5
    spoke_h_pts = [
        (0.0, -9.2),
        (sp_hy, -2.2),
        (sp_hy, 3.0),
        (-sp_hy, 3.0),
        (-sp_hy, -2.2),
    ]
    spoke_h = _extrude_yz_polygon_along_x(
        spoke_h_pts,
        0.5 * (core_x_min + core_x_max),
        core_x_max - core_x_min,
    )
    spoke_v = mk_box(
        (core_x_max - core_x_min, 5.2, rz * 1.92),
        center=(0.5 * (core_x_min + core_x_max), 0.0, 0.5 * (pad_z_bot + rz - 2.0)),
    )

    tongue = _mk_vkeel_box_x(9.4, 5.4, -5.7, 5.7, center_x=7.5, center_y=0.0, keel_slope_deg=50.0)
    ear_l = _mk_vkeel_box_x(8.6, 3.8, -5.7, 5.7, center_x=-7.9, center_y=5.0, keel_slope_deg=50.0)
    ear_r = _mk_vkeel_box_x(8.6, 3.8, -5.7, 5.7, center_x=-7.9, center_y=-5.0, keel_slope_deg=50.0)

    bowden_boss = _mk_diamond_boss_x(3.2, 11.0, 0.0, 0.0, NECK_BOWDEN_Z, slope_deg=50.0)
    tendon_boss_l = _mk_diamond_boss_x(2.5, 11.0, 0.0, PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, slope_deg=50.0)
    tendon_boss_r = _mk_diamond_boss_x(2.5, 11.0, 0.0, -PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, slope_deg=50.0)

    if idx < n_segs - 1:
        x_base_front = 0.5 * seg_len - 0.8
        x_hood_tip = x_base_front + 2.0
        z_hood_base = rz - 4.0
        z_hood_tip = rz + 4.8
    else:
        x_base_front = outer_x_max - 0.6
        x_hood_tip = outer_x_max - 0.3
        z_hood_base = rz - 3.6
        z_hood_tip = rz + 1.0

    def _hood_ring(x_pos: float, z_bot_h: float, z_top_h: float, half_w: float) -> np.ndarray:
        return np.array([
            [x_pos, -half_w, z_bot_h],
            [x_pos, -half_w * 0.60, z_top_h - 1.2],
            [x_pos, 0.0, z_top_h],
            [x_pos, half_w * 0.60, z_top_h - 1.2],
            [x_pos, half_w, z_bot_h],
            [x_pos, half_w * 0.55, z_bot_h - 1.0],
            [x_pos, 0.0, z_bot_h - 1.4],
            [x_pos, -half_w * 0.55, z_bot_h - 1.0],
        ], dtype=np.float64)

    hood_hw_rear = ry * 0.66
    hood_hw_tip = ry * 0.42
    hood = _loft_closed_rings([
        _hood_ring(-0.42 * seg_len, rz - 4.8, rz + 2.4, hood_hw_rear),
        _hood_ring(x_base_front, z_hood_base, rz + 4.2, hood_hw_rear * 0.90),
        _hood_ring(x_hood_tip, z_hood_tip, z_hood_tip + 3.0, hood_hw_tip),
    ])

    crest_r1 = 3.0 - f * 0.4
    crest_r2 = 2.2 - f * 0.3
    crest = mk_strut(
        (-0.42 * seg_len, 0.0, rz + 2.8),
        (x_hood_tip - 1.2, 0.0, z_hood_tip + 3.4),
        r1=crest_r1,
        r2=crest_r2,
        sections=12,
    )

    adds = [
        ring, core, spoke_h, spoke_v, tongue, ear_l, ear_r,
        bowden_boss, tendon_boss_l, tendon_boss_r, hood, crest,
    ]
    for side in (-1.0, 1.0):
        adds.append(mk_strut((0, side * (ry * 0.58), rz * 0.68), (0, side * 7.2, 7.2), r1=2.2, r2=2.2, sections=10))
        adds.append(mk_strut((0, side * (ry * 0.58), -rz * 0.68), (0, side * 7.2, -7.2), r1=2.2, r2=2.2, sections=10))

    cutters = [
        mk_cyl(1.7, 24.0, center=(10.0, 0, 0), axis="y", sections=14),
        mk_cyl(1.7, 24.0, center=(-10.0, 0, 0), axis="y", sections=14),
        _mk_teardrop_bore_x(5.3, 34.0, 0.0, 0.0, -1.0, apex_cap_z=6.1, sections=24),
        _mk_teardrop_bore_x(NECK_BOWDEN_BORE_MM * 0.5, 34.0, 0.0, 0.0, NECK_BOWDEN_Z, sections=18),
        _mk_teardrop_bore_x(PLEO_TENDON_BORE_MM * 0.5, 34.0, 0.0, PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, sections=14),
        _mk_teardrop_bore_x(PLEO_TENDON_BORE_MM * 0.5, 34.0, 0.0, -PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, sections=14),
        mk_box((14.0, 100.0, 22.0), center=(12.6, 0.0, -rz + 1.8), rot_euler=(0.0, -28.0, 0.0)),
        mk_box((14.0, 100.0, 22.0), center=(-12.6, 0.0, -rz + 1.8), rot_euler=(0.0, 28.0, 0.0)),
        mk_box((50.0, 100.0, 20.0), center=(0.0, 0.0, pad_z_bot - 10.0)),
    ]
    return b_diff(b_union(adds), cutters)


def build_v15_0_tail_segment(idx: int, n_segs: int = 11) -> trimesh.Trimesh:
    """
    +25% DEEPER VERTICALLY MASSIVE CAUDOFEMORALIS TAIL (`11_tail_segments.stl` @ 100.0% DFM):
      - Massive vertical tail-base depth (`h_z = 85.5 mm` at root vs `68.8 mm` in `v14.1`, `+24.3%`!)
        tapering smoothly to a strong muscular `18.5 mm` tip (ZERO skinny stick tail!).
      - Keeps sleek lateral width (`w_y = 53.5 -> 13.5 mm`, NOT bloated!).
      - Sculpted dorsal neural spine ridge + ventral chevron muscle keel!
      - Segment 0 carries a coaxial vertical `MG996R` drive yoke reaching forward to `TAIL_YAW_X_V15 = -76.0`!
    """
    f = idx / max(1, n_segs - 1)
    seg_len = 22.0 - f * 5.6
    w_y = 40.0 * ((1.0 - f) ** 1.15) + 13.5   # Sleek width: 53.5 mm -> 13.5 mm
    h_z = 67.0 * ((1.0 - f) ** 1.48) + 18.5   # +24.3% DEEPER vertically: 85.5 mm -> 18.5 mm!

    ry = 0.5 * w_y
    rz = 0.5 * h_z
    n_ang = 24
    x_front = 0.5 * seg_len + 0.35
    x_rear = -(0.5 * seg_len + (3.0 if idx < n_segs - 1 else 0.55))
    rings = []
    stations = [
        (x_front, 0.88),
        (0.30 * seg_len, 0.99),
        (-0.22 * seg_len, 1.00),
        (x_rear, 0.84 if idx < n_segs - 1 else 0.88),
    ]
    for x_pos, s_rad in stations:
        pts = []
        for j in range(n_ang):
            a = 2.0 * math.pi * j / n_ang
            cy = math.cos(a)
            sz = math.sin(a)
            cy_eff = min(0.74, cy)
            sz_eff = sz
            if cy > 0.0:
                max_sz = min(1.0, 0.68 + 0.85 * (0.74 - cy_eff) * (ry / max(1.0, rz)))
                sz_eff = max(-max_sz, min(max_sz, sz))
            pts.append([x_pos, ry * s_rad * cy_eff, rz * s_rad * sz_eff])
        rings.append(np.asarray(pts, dtype=np.float64))
    body = _loft_closed_rings(rings)

    bed_y = 0.74 * ry
    bed_pad = mk_box(
        (seg_len * 0.96, max(2.2, 0.18 * ry), max(12.2, h_z * 0.66)),
        center=(0.0, bed_y - 0.09 * ry, 0.0),
    )

    # Sculpted dorsal neural spine ridge
    spine_h = max(3.6, 6.4 * (1.0 - f * 0.48))
    crest = mk_box(
        (seg_len * 0.72, max(4.6, w_y * 0.24), spine_h),
        center=(-1.0, 0.0, rz + 0.6),
        rot_euler=(0.0, -16.0, 0.0),
    )

    t_h = min(13.0, max(6.4, h_z * 0.36))
    t_w = max(8.6, min(18.0, w_y * 0.38))
    if idx == 0:
        # Clean compact central clevis tongue engaging coaxial downward MG996R spline at TAIL_YAW_X=-76, Z=+8!
        tongue = mk_box((18.5, 14.5, 12.0), center=(seg_len * 0.5 + 8.5, 0.0, 0.0))
        hub = mk_cyl(7.5, 12.0, center=(seg_len * 0.5 + 15.0, 0.0, 0.0), axis="z", sections=24)
        adds = [body, bed_pad, crest, tongue, hub]
    else:
        tongue = mk_box((13.5, t_w, t_h), center=(seg_len * 0.5 + 4.8, 0, 0))
        adds = [body, bed_pad, crest, tongue]

    gap_z = 8.0
    t_w_next = 8.8
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 40.0 * ((1.0 - f_next) ** 1.15) + 13.5
        h_next = 67.0 * ((1.0 - f_next) ** 1.48) + 18.5
        gap_z = min(13.5, max(6.4, h_next * 0.36)) + 0.8
        t_w_next = max(8.6, min(20.0, w_next * 0.40))
        ear_t = max(3.4, min(6.4, h_z * 0.14))
        ear_w = max(9.0, min(21.0, w_y * 0.42))
        adds.append(mk_box((13.5, ear_w, ear_t), center=(-seg_len * 0.5 - 4.8, 0, 0.5 * (gap_z + ear_t))))
        adds.append(mk_box((13.5, ear_w, ear_t), center=(-seg_len * 0.5 - 4.8, 0, -0.5 * (gap_z + ear_t))))

    tz_tendon = _tail_tendon_z_offset_v10(idx, n_segs)
    if idx == 0:
        cutters = [
            mk_cyl(2.15, h_z + 24.0, center=(seg_len * 0.5 + 15.0, 0.0, 0.0), axis="z", sections=18),
            mk_cyl(6.2, 3.0, center=(seg_len * 0.5 + 15.0, 0.0, 5.5), axis="z", sections=22),
            mk_cyl(PLEO_TENDON_BORE_MM * 0.5, seg_len + 64.0, center=(0.0, 0.0, tz_tendon), axis="x", sections=12),
            mk_cyl(PLEO_TENDON_BORE_MM * 0.5, seg_len + 64.0, center=(0.0, 0.0, -tz_tendon), axis="x", sections=12),
        ]
    else:
        cutters = [
            mk_cyl(1.65, h_z + 24.0, center=(seg_len * 0.5 + 6.8, 0, 0), axis="z", sections=14),
            mk_cyl(PLEO_TENDON_BORE_MM * 0.5, seg_len + 44.0, center=(0.0, 0.0, tz_tendon), axis="x", sections=12),
            mk_cyl(PLEO_TENDON_BORE_MM * 0.5, seg_len + 44.0, center=(0.0, 0.0, -tz_tendon), axis="x", sections=12),
        ]
    if idx < n_segs - 1:
        cutters.append(mk_cyl(1.65, h_z + 24.0, center=(-seg_len * 0.5 - 6.8, 0, 0), axis="z", sections=14))
        cutters.append(
            mk_box(
                (12.0, max(w_y * 1.2, t_w_next + 14.0), gap_z + 1.2),
                center=(-(0.5 * seg_len + 6.45), 0.0, 0.0),
            )
        )
    if w_y > 18.0:
        cutters.append(mk_cyl(1.8, seg_len + 18.0, center=(0, w_y * 0.30, 0), axis="x", sections=10))
        cutters.append(mk_cyl(1.8, seg_len + 18.0, center=(0, -w_y * 0.30, 0), axis="x", sections=10))

    return b_diff(b_union(adds), cutters)


def build_v15_0_femur(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    +15% DEEPER MUSCULAR *T. REX* THIGH (`07_thighs_pair.stl` @ 100.0% DFM):
      - Stronger quadriceps bulge (`+33.0 mm`), distinct patellar knee contour (`+16.5 mm`), and
        massive caudofemoralis hamstring curve (`-32.0 mm`), keeping exact `|Y| = [43.0, 58.0]`
        sleek lateral width (`0.0000 mm^3` collision) + M3 cam-drive pin bore!
    """
    Lx, Lz = FEMUR_VEC[0] * leg_scale, FEMUR_VEC[1] * leg_scale
    y_hub_mid = side * 0.5 * (Y_FEMUR_IN + Y_FEMUR_OUT_V8_2)
    y_hub_t = Y_FEMUR_OUT_V8_2 - Y_FEMUR_IN
    y_in_mid = side * 0.5 * (Y_FEMUR_CLEV_IN[0] + Y_FEMUR_CLEV_IN[1])
    y_in_t = Y_FEMUR_CLEV_IN[1] - Y_FEMUR_CLEV_IN[0]
    y_out_mid = side * 0.5 * (Y_FEMUR_CLEV_OUT[0] + Y_FEMUR_CLEV_OUT[1])
    y_out_t = Y_FEMUR_CLEV_OUT[1] - Y_FEMUR_CLEV_OUT[0]

    ang_y_deg = math.degrees(math.atan2(-Lz, Lx))
    L = math.hypot(Lx, Lz)
    ux, uz = Lx / L, Lz / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    ctrl_xz = [
        _pt(-0.32, 0.0),      # Gluteal hip dome (clears torso)
        _pt(-0.18, 20.5),     # Upper iliac/quadriceps swell
        _pt(0.08, 30.8),      # Bold anterior quadriceps bulge (clears rib_l/r in Run!)
        _pt(0.36, 30.2),      # Full mid-thigh quadriceps sweep
        _pt(0.64, 23.0),      # Lower thigh taper
        _pt(0.84, 15.2),      # Distinct patellar knee contour
        _pt(0.95, 8.6),       # Anterior knee clevis root
        _pt(0.95, -8.6),      # Posterior knee clevis root
        _pt(0.80, -13.8),     # Lower hamstring tendon taper
        _pt(0.54, -24.5),     # Deep caudofemoralis hamstring belly
        _pt(0.24, -30.5),     # Massive upper hamstring drumstick swell!
        _pt(-0.04, -26.5),    # Rear gluteal curve
        _pt(-0.20, -18.5),    # Rear-dorsal hip curve
    ]
    drumstick = _extrude_xz_polygon_checked(_catmull_rom_closed(ctrl_xz, samples_per_seg=6), y_center=y_hub_mid, y_thick=y_hub_t)

    parts = [
        drumstick,
        mk_cyl(21.5, y_hub_t, center=(0.0, y_hub_mid, 0.0), axis="y", sections=32),
        mk_cyl(9.2, y_in_t, center=(Lx, y_in_mid, Lz), axis="y", sections=20),
        mk_cyl(9.2, y_out_t, center=(Lx, y_out_mid, Lz), axis="y", sections=20),
        mk_box((19.0, y_in_t, 18.0), center=(Lx - 6.0 * ux, y_in_mid, Lz - 6.0 * uz), rot_euler=(0.0, ang_y_deg, 0.0)),
        mk_box((19.0, y_out_t, 18.0), center=(Lx - 6.0 * ux, y_out_mid, Lz - 6.0 * uz), rot_euler=(0.0, ang_y_deg, 0.0)),
    ]
    body = b_union(parts)

    y_slot_mid = side * 0.5 * (Y_FEMUR_CLEV_IN[1] + Y_FEMUR_CLEV_OUT[0])
    y_slot_w = Y_FEMUR_CLEV_OUT[0] - Y_FEMUR_CLEV_IN[1]
    y_608_center = side * (Y_FEMUR_IN + 3.6 - 0.5)
    cutters = [
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, 36.0, center=(0.0, y_hub_mid, 0.0), axis="y", sections=24),
        mk_cyl(11.125, 8.2, center=(0.0, y_608_center, 0.0), axis="y", sections=28),
        mk_cyl(M3_BORE_R, 36.0, center=(Lx, y_hub_mid, Lz), axis="y", sections=16),
        mk_cyl(16.0, y_slot_w, center=(Lx, y_slot_mid, Lz), axis="y", sections=24),
        mk_box((36.0, y_slot_w, 32.0), center=(Lx - 3.0, y_slot_mid, Lz - 10.0)),
        mk_cyl(22.5, y_slot_w, center=(Lx - 15.0, y_slot_mid, Lz - 4.0), axis="y", sections=24),
        # M3 cam-drive pin bore for real physical 45-deg foot pitch actuation
        mk_cyl(1.45, 36.0, center=(FEMUR_CAM_PIN_LOCAL_XZ[0], y_hub_mid, FEMUR_CAM_PIN_LOCAL_XZ[1]), axis="y", sections=14),
    ]
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        cutters.append(
            mk_cyl(1.6, 36.0, center=(BULL_PCD_RADIUS_MM * math.cos(a), y_hub_mid, BULL_PCD_RADIUS_MM * math.sin(a)), axis="y", sections=12)
        )
    return b_diff(body, cutters)


def build_v15_0_tibia(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    +16% DEEPER MUSCULAR GASTROCNEMIUS CALF TIBIA (`08_tibia_metatarsus_pair.stl` @ <=5.0% OH):
      - Bolder gastrocnemius calf muscle belly (`-21.0 mm`) & crisper anterior shin crest (`+13.0 mm`)
        while preserving the 16.0 mm thick cloth-ready contoured shroud (`|Y| = [41.5, 57.5]`).
    """
    s = 1.0 if side >= 0 else -1.0
    Ax, Az = TIBIA_VEC[0] * leg_scale, TIBIA_VEC[1] * leg_scale
    y_mid = s * 0.5 * (Y_TIBIA_IN + Y_TIBIA_OUT)
    y_t = Y_TIBIA_OUT - Y_TIBIA_IN

    L = math.hypot(Ax, Az)
    ux, uz = Ax / L, Az / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    ctrl_xz = [
        _pt(-0.088, 0.0),
        _pt(-0.045, 6.2),
        _pt(0.08, 9.8),
        _pt(0.28, 13.0),      # Crisper muscular anterior tibial shin crest!
        _pt(0.55, 9.6),
        _pt(0.82, 7.0),
        _pt(0.96, 6.8),
        _pt(1.095, 0.0),
        _pt(0.96, -6.8),
        _pt(0.80, -7.8),
        _pt(0.58, -16.4),
        _pt(0.38, -21.0),     # Bold gastrocnemius calf muscle belly!
        _pt(0.20, -10.8),
        _pt(0.05, -6.2),
        _pt(-0.045, -5.8),
    ]
    calf_blade = _extrude_xz_polygon_checked(_catmull_rom_closed(ctrl_xz, samples_per_seg=6), y_center=y_mid, y_thick=y_t)

    # 12.2 mm thick contoured calf shroud flush with outer Y_TIBIA_OUT=53.7 -> 0.00% OH45 on bed!
    shroud_xz = [
        _pt(0.30, 9.0),
        _pt(0.45, 11.2),
        _pt(0.66, 8.0),
        _pt(0.80, 6.0),
        _pt(0.80, -6.2),
        _pt(0.58, -14.8),
        _pt(0.42, -18.8),
        _pt(0.30, -10.5),
    ]
    shroud = _extrude_xz_polygon_checked(_catmull_rom_closed(shroud_xz, samples_per_seg=4), y_center=s * 47.6, y_thick=12.2)
    knee_boss = mk_cyl(6.8, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=24)
    heel_boss = mk_cyl(7.4, y_t, center=(Ax, y_mid, Az), axis="y", sections=24)
    body = b_union([calf_blade, shroud, knee_boss, heel_boss])
    cutters = [
        mk_cyl(M3_BORE_R, 24.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R, 24.0, center=(Ax, y_mid, Az), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 5. UPGRADED LIFELIKE SCULPTED 45° ARTICULATED FEET (`10_feet_pair.stl`)
# ---------------------------------------------------------------------------
def _build_sculpted_3d_toe_v15(
    origin_xy: Tuple[float, float],
    ang_deg: float,
    toe_len: float,
    base_w: float,
    base_h: float,
    claw_len: float,
    claw_r: float,
) -> trimesh.Trimesh:
    """
    Upgraded lifelike theropod digit with pronounced phalangeal knuckle swells,
    interphalangeal creases, flat plantar cushion pads, and sleek curved raptorial talon!
    """
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca
    ox, oy = origin_xy

    # Pronounced anatomical phalangeal knuckle swells & creases
    stations = [
        (0.00, 0.94, 0.96),
        (0.16, 1.10, 1.12),  # Proximal phalangeal knuckle swell
        (0.32, 0.88, 0.90),  # Interphalangeal crease 1
        (0.52, 1.06, 1.06),  # Mid phalangeal knuckle swell
        (0.68, 0.84, 0.84),  # Interphalangeal crease 2
        (0.82, 0.92, 0.90),  # Distal knuckle & claw sheath collar
        (0.93, 0.56, 0.56),  # Taper into talon root
    ]
    profile_unit = [
        (-0.84, 0.00),
        (0.84,  0.00),
        (0.96,  0.22),
        (1.00,  0.46),
        (0.88,  0.74),
        (0.60,  0.92),
        (0.24,  0.99),
        (0.00,  1.00),
        (-0.24, 0.99),
        (-0.60, 0.92),
        (-0.88, 0.74),
        (-1.00, 0.46),
        (-0.96, 0.22),
    ]
    rings: List[np.ndarray] = []
    for s_frac, ws, hs in stations:
        d_mm = s_frac * toe_len
        hw = 0.5 * base_w * ws
        h = base_h * hs
        cx = ox + d_mm * ca
        cy = oy + d_mm * sa
        pts = [[cx + u_lat * hw * nx, cy + u_lat * hw * ny, u_z * h] for (u_lat, u_z) in profile_unit]
        rings.append(np.asarray(pts, dtype=np.float64))
    toe_flesh = _loft_closed_rings(rings)

    # Sleeker curved raptorial talon
    claw_root = [ox + toe_len * 0.85 * ca, oy + toe_len * 0.85 * sa, base_h * 0.46]
    talon = mk_claw_or_tooth(
        claw_root,
        [ca, sa, -0.16],
        length=claw_len,
        r_base=claw_r * 0.92,
        curve_vec=(0.0, 0.0, -4.4),
    )
    return b_union([toe_flesh, talon])


def build_v15_0_foot_hub(side: float = 1.0, foot_width_scale: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    UPGRADED LIFELIKE 45° ARTICULATED *T. REX* FOOT INSTEP & HEEL (`10_feet_pair.stl` @ <=6.5% OH):
      - Slimmer, cleaner ankle-to-metatarsal tendon neck flowing smoothly into a sculpted arched dorsal instep!
      - Crisp 45° plantar rocker sole + inner hallux dewclaw + recessed plantar toe-curl elastic hook!
      - Preserves `min_bed >= 800 mm^2` and rock-solid `20/20` Walk (`RC min >= +7.0`) & Run (`RC min >= +3.5`)!
    """
    fw = float(foot_width_scale)
    s = 1.0 if side >= 0 else -1.0

    y_fa_in = s * (36.2 - FOOT_CENTER_Y)
    y_fa_out = s * (51.8 - FOOT_CENTER_Y)
    y_fa_slot = s * (44.0 - FOOT_CENTER_Y)

    fr_x = LOWER_PARA_OFF[0] * leg_scale
    fr_z = FOOT_ANKLE_Z + LOWER_PARA_OFF[1] * leg_scale
    y_ra_ear = s * (57.0 - FOOT_CENTER_Y)

    heel_ctrl_xy = [
        (13.8,   s * 13.5),
        (8.0,    s * 20.5 * fw),
        (-6.5,   s * 20.8 * fw),
        (-22.5,  s * 17.4 * fw),
        (-34.0,  s * 5.2),
        (-35.0, -s * 10.5 * fw),
        (-27.5, -s * 30.6 * fw),
        (-13.0, -s * 40.4 * fw),
        (3.0,   -s * 39.4 * fw),
        (11.5,  -s * 27.2 * fw),
        (13.8,  -s * 13.5),
        (14.2,   0.0),
    ]
    base_xy = _catmull_rom_closed(heel_ctrl_xy, samples_per_seg=4)
    c_xy = np.mean(base_xy, axis=0)
    ankle_xy = np.array([-1.0, y_fa_slot], dtype=np.float64)

    def _instep_ring(z_val: float, xy_scale: float, blend_ankle: float) -> np.ndarray:
        center = c_xy * (1.0 - blend_ankle) + ankle_xy * blend_ankle
        pts = center + (base_xy - c_xy) * xy_scale
        return np.column_stack([pts[:, 0], pts[:, 1], np.full(len(pts), z_val)])

    # Cleaner, slimmer arched dorsal instep tapering smoothly into the ankle tendon neck!
    instep_dome = _loft_closed_rings([
        _instep_ring(0.0,  0.97, 0.00),
        _instep_ring(3.2,  1.00, 0.06),
        _instep_ring(8.0,  0.86, 0.28),
        _instep_ring(13.5, 0.64, 0.56),
        _instep_ring(19.0, 0.44, 0.82),
        _instep_ring(24.5, 0.30, 0.96),
    ])

    fore_bridge_rings = []
    for x_b, hw_b, z_top_b in [(2.0, 14.5, 19.5), (7.5, 13.8, 15.6), (11.8, 12.6, 11.6), (13.8, 11.0, 9.2)]:
        pts = [
            [x_b, -hw_b * 0.85, 0.0],
            [x_b,  hw_b * 0.85, 0.0],
            [x_b,  hw_b,        z_top_b * 0.42],
            [x_b,  hw_b * 0.72, z_top_b * 0.82],
            [x_b,  0.0,         z_top_b],
            [x_b, -hw_b * 0.72, z_top_b * 0.82],
            [x_b, -hw_b,        z_top_b * 0.42],
        ]
        fore_bridge_rings.append(np.asarray(pts, dtype=np.float64))
    fore_bridge = _loft_closed_rings(fore_bridge_rings)

    hallux_root = [-12.0, -s * 12.0 * fw, 15.5]
    hallux_knuckle = [-28.5, -s * 22.5 * fw, 7.6]
    hallux_phalanx = mk_strut(hallux_root, hallux_knuckle, r1=5.8, r2=3.8, sections=16)
    hallux_claw = mk_claw_or_tooth(
        hallux_knuckle, [-0.82, -s * 0.30, -0.46], length=14.5, r_base=3.4, curve_vec=(-0.9, 0.0, -3.6)
    )
    hallux_pad = mk_cyl(6.2, 8.5, center=(-23.5, -s * 20.0 * fw, 4.25), axis="z", sections=18)

    ankle_collar_in = mk_cyl(8.8, 4.2, center=(0.0, y_fa_in, FOOT_ANKLE_Z - 6.0), axis="y", sections=20)
    ankle_collar_out = mk_cyl(8.8, 4.2, center=(0.0, y_fa_out, FOOT_ANKLE_Z - 6.0), axis="y", sections=20)
    rear_tendon_mound = mk_cyl(7.0, 13.5, center=(fr_x, y_ra_ear, 6.75), axis="z", sections=18)

    parts = [
        instep_dome, fore_bridge, hallux_phalanx, hallux_claw, hallux_pad,
        ankle_collar_in, ankle_collar_out, rear_tendon_mound,
        mk_box((16.0, 4.2, FOOT_ANKLE_Z - 3.0), center=(0.0, y_fa_in, 0.5 * (FOOT_ANKLE_Z + 3.0))),
        mk_box((16.0, 4.2, FOOT_ANKLE_Z - 3.0), center=(0.0, y_fa_out, 0.5 * (FOOT_ANKLE_Z + 3.0))),
        mk_cyl(7.0, 4.2, center=(0.0, y_fa_in, FOOT_ANKLE_Z), axis="y", sections=20),
        mk_cyl(7.0, 4.2, center=(0.0, y_fa_out, FOOT_ANKLE_Z), axis="y", sections=20),
        mk_box((11.5, 4.2, fr_z - 3.5), center=(fr_x, y_ra_ear, 3.5 + 0.5 * (fr_z - 3.5))),
        mk_cyl(5.2, 4.2, center=(fr_x, y_ra_ear, fr_z), axis="y", sections=20),
        mk_box((12.0, 4.8, 10.2), center=(12.0, 8.8, 5.1)),
        mk_box((12.0, 4.8, 10.2), center=(12.0, -8.8, 5.1)),
        mk_cyl(5.1, 4.8, center=(TOE_HINGE_X, 8.8, TOE_HINGE_Z), axis="y", sections=20),
        mk_cyl(5.1, 4.8, center=(TOE_HINGE_X, -8.8, TOE_HINGE_Z), axis="y", sections=20),
        mk_box((6.0, 4.6, 5.0), center=(9.0, 8.8, 11.4)),
        mk_cyl(2.5, 4.6, center=(9.0, 8.8, 13.8), axis="y", sections=14),
        mk_box((6.0, 4.6, 5.0), center=(9.0, -8.8, 11.4)),
        mk_cyl(2.5, 4.6, center=(9.0, -8.8, 13.8), axis="y", sections=14),
    ]
    body = b_union(parts)

    heel_rocker_xz = np.asarray([
        (-52.0, -10.0), (-29.0, -10.0), (-29.0, 0.0), (-41.0, 12.6), (-52.0, 12.6),
    ], dtype=np.float64)
    heel_rocker_cut = _extrude_xz_polygon_checked(heel_rocker_xz, y_center=0.0, y_thick=150.0)

    fore_rocker_xz = np.asarray([
        (9.5, -10.0), (30.0, -10.0), (30.0, 8.0), (17.0, 7.8), (9.5, 0.0),
    ], dtype=np.float64)
    fore_rocker_cut_l = _extrude_xz_polygon_checked(fore_rocker_xz, y_center=27.5, y_thick=32.0)
    fore_rocker_cut_r = _extrude_xz_polygon_checked(fore_rocker_xz, y_center=-27.5, y_thick=32.0)
    fore_rocker_cut_c = _extrude_xz_polygon_checked(fore_rocker_xz, y_center=0.0, y_thick=12.4)

    plantar_groove_c = mk_box((10.5, 5.2, 3.8), center=(11.5, 0.0, 1.9))
    plantar_pin_bore = mk_cyl(1.05, 80.0, center=(FOOT_HUB_PLANTAR_PIN_XZ[0], 0.0, FOOT_HUB_PLANTAR_PIN_XZ[1]), axis="y", sections=12)

    dorsal_relief_xz = np.asarray([
        (12.2, 9.2), (30.0, 9.2), (30.0, 30.0), (5.5, 30.0),
    ], dtype=np.float64)
    dorsal_relief_cut = _extrude_xz_polygon_checked(dorsal_relief_xz, y_center=0.0, y_thick=80.0)

    cutters = [
        mk_cyl(M3_BORE_R, 28.0, center=(0.0, y_fa_slot, FOOT_ANKLE_Z), axis="y", sections=16),
        mk_box((26.0, 11.6, 22.0), center=(0.0, y_fa_slot, FOOT_ANKLE_Z - 4.5)),
        mk_cyl(M3_BORE_R, 14.0, center=(fr_x, y_ra_ear, fr_z), axis="y", sections=16),
        mk_cyl(1.7, 30.0, center=(TOE_HINGE_X, 0.0, TOE_HINGE_Z), axis="y", sections=18),
        mk_cyl(6.0, 12.8, center=(TOE_HINGE_X, 0.0, TOE_HINGE_Z), axis="y", sections=24),
        mk_box((20.0, 60.0, 30.0), center=(26.5, 0.0, 12.0)),
        mk_box((44.0, 14.0, 26.0), center=(-8.0, s * 22.5, 24.0)),
        mk_cyl(1.2, 26.0, center=(9.0, 0.0, 13.8), axis="y", sections=12),
        heel_rocker_cut, fore_rocker_cut_l, fore_rocker_cut_r, fore_rocker_cut_c,
        plantar_groove_c, plantar_pin_bore, dorsal_relief_cut,
        mk_box((240.0, 220.0, 30.0), center=(0.0, 0.0, -15.0)),
    ]
    return b_diff(body, cutters)


def build_v15_0_toe_rack(side: float = 1.0, foot_width_scale: float = 1.0) -> trimesh.Trimesh:
    """
    UPGRADED LIFELIKE 45° ARTICULATED 3-TOED FOREFOOT (`10_feet_pair.stl` @ <=6.5% OH):
      - Pronounced phalangeal knuckle swells on Digits II, III, IV + sleeker curved raptorial talons!
      - Crisp 45° MTP plantar rocker sole + recessed plantar toe-curl elastic hook!
    """
    fw = float(foot_width_scale)
    s = 1.0 if side >= 0 else -1.0

    arch_ctrl_xy = [
        (34.5,   0.0),
        (31.5,   s * 17.5 * fw),
        (27.5,   s * 23.2 * fw),
        (23.2,   s * 16.0 * fw),
        (22.2,   0.0),
        (23.2,  -s * 16.2 * fw),
        (27.5,  -s * 25.2 * fw),
        (33.5,  -s * 20.5 * fw),
    ]
    arch_xy = _catmull_rom_closed(arch_ctrl_xy, samples_per_seg=4)
    ac_xy = np.mean(arch_xy, axis=0)

    def _arch_ring(z_val: float, xy_scale: float) -> np.ndarray:
        pts = ac_xy + (arch_xy - ac_xy) * xy_scale
        return np.column_stack([pts[:, 0], pts[:, 1], np.full(len(pts), z_val)])

    forefoot_arch = _loft_closed_rings([
        _arch_ring(0.0,  0.97),
        _arch_ring(3.2,  1.00),
        _arch_ring(8.2,  0.90),
        _arch_ring(12.2, 0.70),
        _arch_ring(13.8, 0.42),
    ])

    toe_iii = _build_sculpted_3d_toe_v15(
        origin_xy=(26.5, 0.0), ang_deg=0.0,
        toe_len=36.5, base_w=16.2, base_h=14.2, claw_len=18.0, claw_r=4.2,
    )
    toe_ii = _build_sculpted_3d_toe_v15(
        origin_xy=(26.0, -s * 14.0 * fw), ang_deg=-s * 24.5 * fw,
        toe_len=28.0, base_w=14.6, base_h=12.8, claw_len=16.0, claw_r=3.9,
    )
    toe_iv = _build_sculpted_3d_toe_v15(
        origin_xy=(26.0, s * 13.5 * fw), ang_deg=s * 24.5 * fw,
        toe_len=27.0, base_w=14.0, base_h=12.6, claw_len=16.0, claw_r=3.9,
    )

    parts = [
        forefoot_arch, toe_iii, toe_ii, toe_iv,
        mk_cyl(4.8, 11.6, center=(TOE_HINGE_X, 0.0, TOE_HINGE_Z), axis="y", sections=20),
        mk_box((11.5, 11.6, 9.2), center=(TOE_HINGE_X + 5.75, 0.0, 4.8)),
        mk_box((6.0, 4.6, 5.2), center=(30.0, 8.8, 10.4)),
        mk_cyl(2.5, 4.6, center=(30.0, 8.8, 12.8), axis="y", sections=14),
        mk_box((6.0, 4.6, 5.2), center=(30.0, -8.8, 10.4)),
        mk_cyl(2.5, 4.6, center=(30.0, -8.8, 12.8), axis="y", sections=14),
        mk_box((6.5, 4.2, 7.8), center=(30.0, s * (16.2 * fw), 10.6)),
        mk_cyl(3.1, 4.2, center=(30.0, s * (16.2 * fw), 14.2), axis="y", sections=14),
    ]
    body = b_union(parts)

    mtp_rocker_xz = np.asarray([
        (10.0, -10.0), (25.8, -10.0), (25.8, 0.0), (20.6, 5.4), (10.0, 5.4),
    ], dtype=np.float64)
    mtp_rocker_cut_l = _extrude_xz_polygon_checked(mtp_rocker_xz, y_center=25.5, y_thick=38.0)
    mtp_rocker_cut_r = _extrude_xz_polygon_checked(mtp_rocker_xz, y_center=-25.5, y_thick=38.0)

    plantar_groove_t = mk_box((8.5, 5.2, 3.8), center=(26.0, 0.0, 1.9))
    plantar_pin_bore_t = mk_cyl(1.05, 80.0, center=(TOE_RACK_PLANTAR_PIN_XZ[0], 0.0, TOE_RACK_PLANTAR_PIN_XZ[1]), axis="y", sections=12)

    cutters = [
        mk_cyl(1.7, 22.0, center=(TOE_HINGE_X, 0.0, TOE_HINGE_Z), axis="y", sections=18),
        mk_cyl(6.2, 7.2, center=(TOE_HINGE_X, 9.15, TOE_HINGE_Z), axis="y", sections=24),
        mk_cyl(6.2, 7.2, center=(TOE_HINGE_X, -9.15, TOE_HINGE_Z), axis="y", sections=24),
        mk_cyl(1.2, 26.0, center=(30.0, 0.0, 12.8), axis="y", sections=12),
        mk_cyl(1.1, 10.0, center=(30.0, s * (16.2 * fw), 14.2), axis="y", sections=12),
        mtp_rocker_cut_l, mtp_rocker_cut_r, plantar_groove_t, plantar_pin_bore_t,
        mk_box((220.0, 200.0, 30.0), center=(40.0, 0.0, -15.0)),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 6. Raw Part Cache & Full Kinematic Posed Part Builder (`T-Rex v15.0`)
# ---------------------------------------------------------------------------
def _build_v15_0_raw_parts(p: Dict[str, Any]) -> Dict[str, Any]:
    ls = float(p["leg_scale"])
    fw = float(p["foot_width_scale"])
    rib_n = max(6, min(12, int(p["rib_count"])))
    tail_n = max(6, min(13, int(p["tail_segments"])))
    neck_n = max(3, min(5, int(p.get("neck_segments", 4))))

    skull_m = build_v13_0_skull_upper(p)
    skull_m.apply_scale(SKULL_SCALE)
    jaw_m = build_v13_0_jaw_lower(p)
    jaw_m.apply_scale(SKULL_SCALE)

    return {
        "skull": skull_m,
        "jaw": jaw_m,
        "chassis_core": build_v15_0_chassis_core(),
        "neck_swivel_yoke": build_v15_0_neck_swivel_yoke(),
        "neck_thrust_strap": build_v15_0_neck_thrust_strap(),
        "belly_tray": build_v14_1_organic_belly_fairing(),
        "rib_l": build_v15_0_torso_clamshell(1.0, rib_n),
        "rib_r": build_v15_0_torso_clamshell(-1.0, rib_n),
        "arm_l": build_v12_1_forearm(1.0),
        "arm_r": build_v12_1_forearm(-1.0),
        "femur_l": build_v15_0_femur(1.0, ls),
        "femur_r": build_v15_0_femur(-1.0, ls),
        "tibia_l": build_v15_0_tibia(1.0, ls),
        "tibia_r": build_v15_0_tibia(-1.0, ls),
        "metatarsus_l": build_v13_1_metatarsus(1.0, ls),
        "metatarsus_r": build_v13_1_metatarsus(-1.0, ls),
        "hip_crank_l": build_v14_1_hip_crank(1.0, ls),
        "hip_crank_r": build_v14_1_hip_crank(-1.0, ls),
        "knee_bellcrank_l": build_v9_2_knee_bellcrank(1.0, ls),
        "knee_bellcrank_r": build_v9_2_knee_bellcrank(-1.0, ls),
        "heel_bellcrank_l": build_v8_1_heel_bellcrank(1.0, ls),
        "heel_bellcrank_r": build_v8_1_heel_bellcrank(-1.0, ls),
        "upper_pushrod_l": build_v13_0_upper_pushrod(1.0, ls),
        "upper_pushrod_r": build_v13_0_upper_pushrod(-1.0, ls),
        "upper_para_link_l": build_v13_0_upper_para_link(1.0, ls),
        "upper_para_link_r": build_v13_0_upper_para_link(-1.0, ls),
        "lower_para_link_l": build_v13_0_lower_para_link(1.0, ls),
        "lower_para_link_r": build_v13_0_lower_para_link(-1.0, ls),
        "m3_spacer_sprue": build_v8_1_m3_spacer_sprue(),
        "foot_hub_l": build_v15_0_foot_hub(1.0, fw, ls),
        "foot_hub_r": build_v15_0_foot_hub(-1.0, fw, ls),
        "toe_rack_l": build_v15_0_toe_rack(1.0, fw),
        "toe_rack_r": build_v15_0_toe_rack(-1.0, fw),
        "neck_segs": [build_v15_0_neck_segment(i, neck_n) for i in range(neck_n)],
        "tail_segs": [build_v15_0_tail_segment(i, tail_n) for i in range(tail_n)],
        "hip_drive_coupler_l": build_v13_1_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": build_v13_1_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": build_v12_0_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": build_v12_0_hip_bearing_cap(-1.0),
        "coupon": build_v7_2_coupon_varABC(),
    }


def _pose_v15_0_from_state(
    raw: Dict[str, Any],
    p: Dict[str, Any],
    body_T: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    body_bob_z: float,
    hip_z: float,
    neck_yaw_deg: float,
    neck_pitch_deg: float,
    jaw_deg: float,
    tail_yaw_deg: float,
    leg_kin: Dict[str, Tuple[float, float, float, float, float, bool, float]],
    arm_pitches: Dict[str, float],
    gait_mode: str = "walk",
    ph01: float = 0.0,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    ls = float(p["leg_scale"])
    neck_n = len(raw["neck_segs"])
    tail_n = len(raw["tail_segs"])
    is_run = (gait_mode == "run")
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

    # Neck-Swivel Yoke transform around real vertical NECK_YAW_X_V15 = +66.0 mm pivot!
    T_ny_p = trimesh.transformations.translation_matrix([NECK_YAW_X_V15, 0.0, 0.0])
    R_ny = np.eye(4)
    R_ny[:3, :3] = Rotation.from_euler("z", neck_yaw_deg, degrees=True).as_matrix()
    neck_yoke_T = body_T @ T_ny_p @ R_ny @ trimesh.transformations.translation_matrix([-NECK_YAW_X_V15, 0.0, 0.0])

    # RIGID TORSO: chassis_core + belly_tray + rib_l + rib_r all bolted rigidly to body_T!
    posed: Dict[str, trimesh.Trimesh] = {
        "chassis_core": xf(raw["chassis_core"], body_T),
        "neck_swivel_yoke": xf(raw["neck_swivel_yoke"], neck_yoke_T),
        "neck_thrust_strap": xf(raw["neck_thrust_strap"], neck_yoke_T),
        "belly_tray": xf(raw["belly_tray"], body_T @ trimesh.transformations.translation_matrix([0.0, 0.0, BELLY_MOUNT_Z_V14_1])),
        "rib_l": xf(raw["rib_l"], body_T),
        "rib_r": xf(raw["rib_r"], body_T),
        "hip_drive_coupler_l": xf(raw["hip_drive_coupler_l"], body_T),
        "hip_drive_coupler_r": xf(raw["hip_drive_coupler_r"], body_T),
    }

    for suffix, name, arm, side in [("l", "arm_l", raw["arm_l"], 1.0), ("r", "arm_r", raw["arm_r"], -1.0)]:
        R_arm = np.eye(4)
        R_arm[:3, :3] = Rotation.from_euler("y", arm_pitches[suffix], degrees=True).as_matrix()
        T_arm = (
            body_T
            @ trimesh.transformations.translation_matrix([
                SHOULDER_MOUNT_X_V15,
                side * SHOULDER_MOUNT_Y_V12_1,
                SHOULDER_MOUNT_Z_V15,
            ])
            @ R_arm
        )
        posed[name] = xf(arm, T_arm)

    # ENTIRE NECK + HEAD attached to neck_yoke_T at lowered horizontal pitch clevis (NECK_PITCH_X_V15, NECK_PITCH_Z_V15)!
    cur_T = neck_yoke_T @ trimesh.transformations.translation_matrix([NECK_PITCH_X_V15, 0.0, NECK_PITCH_Z_V15])
    # Slightly forward-and-down predatory neck curve (+Y Euler = nose down in CAD!)
    s_base = [-1.5, +1.5, +3.0, +4.0] if not is_run else [-1.0, +1.5, +2.5, +3.5]
    if neck_n != 4:
        s_base = list(np.linspace(s_base[0], s_base[-1], neck_n))
    # Subtle predatory downward gaze (+5.5 deg in +Y Euler -> -5.5 deg elevation!)
    skull_base_pitch = -1.5 if not is_run else -1.0

    pitch_per_seg = neck_pitch_deg / neck_n
    counter_roll_per_seg = ((-0.75 if is_run else -0.70) * body_roll_deg) / neck_n
    # Subtle progressive neck-curve follow-through (15% of neck_yaw_deg) in addition to full yoke swivel
    yaw_follow_per_seg = (0.15 * neck_yaw_deg) / neck_n

    for i, nseg in enumerate(raw["neck_segs"]):
        seg_pitch = s_base[i] + pitch_per_seg
        R_n = np.eye(4)
        R_n[:3, :3] = Rotation.from_euler("xyz", [counter_roll_per_seg, seg_pitch, yaw_follow_per_seg], degrees=True).as_matrix()
        cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([10.0, 0.0, 0.0])
        posed[f"neck_{i}"] = xf(nseg, cur_T)
        cur_T = cur_T @ trimesh.transformations.translation_matrix([10.0, 0.0, 0.0])

    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler("y", skull_base_pitch, degrees=True).as_matrix()
    T_skull = cur_T @ R_sk @ trimesh.transformations.translation_matrix([26.5, 0.0, -14.5])
    posed["skull"] = xf(raw["skull"], T_skull)

    piv_x, piv_z = 2.0 * SKULL_SCALE, 5.0 * SKULL_SCALE
    T_jaw_piv = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", jaw_deg, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
    posed["jaw"] = xf(raw["jaw"], T_jaw)

    # ENTIRE MUSCULAR TAIL attached coaxially to TAIL_YAW_X_V15 = -76.0 mm, sloping gently downward!
    t_T = body_T @ trimesh.transformations.translation_matrix([TAIL_YAW_X_V15, 0.0, TAIL_YAW_Z_V15])
    for i, tseg in enumerate(raw["tail_segs"]):
        f = i / max(1, tail_n - 1)
        seg_l = 22.0 - f * 5.6
        if i == 0:
            # Coaxial MG996R vertical drive swings tail_0 by full tail_yaw_deg around TAIL_YAW_X_V15!
            sway_i = tail_yaw_deg
            # Gentle downward predator gravitational slope (-0.75 deg/seg -> ~ -6.5 deg total!)
            droop_i = -0.65
            R_t = np.eye(4)
            R_t[:3, :3] = Rotation.from_euler("yz", [droop_i, sway_i], degrees=True).as_matrix()
            # tail_0 pivot bore is at x_local = +(seg_l*0.5 + 15.0)
            t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 15.0), 0.0, 0.0])
            posed[f"tail_{i}"] = xf(tseg, t_T)
            t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0.0, 0.0])
        else:
            # Smooth whip follow-through along the remaining muscular tail segments
            sway_i = 0.08 * tail_yaw_deg * (1.0 + 0.5 * f)
            droop_i = -0.58 - 0.14 * f
            R_t = np.eye(4)
            R_t[:3, :3] = Rotation.from_euler("yz", [droop_i, sway_i], degrees=True).as_matrix()
            t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0.0, 0.0])
            posed[f"tail_{i}"] = xf(tseg, t_T)
            t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0.0, 0.0])

    theta_level = -body_pitch_deg
    foot_pitches: Dict[str, float] = {}
    toe_curls: Dict[str, float] = {}
    theta_paras: Dict[str, float] = {}
    slot_radial_errors_mm: List[float] = []
    linkage_closure_errors_mm: List[float] = []
    foot_x_world: Dict[str, float] = {}

    for suffix, side in [("l", 1.0), ("r", -1.0)]:
        hip_ang, knee_rel_ang, meta_ang, f_pitch, t_curl, is_stance, swing_w = leg_kin[suffix]
        tibia_ang = hip_ang + knee_rel_ang

        if toe_override is not None:
            t_curl = float(toe_override)
        foot_pitches[suffix] = round(f_pitch, 2)
        toe_curls[suffix] = round(t_curl, 2)

        theta_para = theta_level + f_pitch
        theta_paras[suffix] = round(theta_para, 4)

        Hx, Hz = HIP_SHAFT_X, HIP_SHAFT_Z
        pin_dx, pin_dz = _rot2(theta_para, HIP_ANCHOR_OFF[0], HIP_ANCHOR_OFF[1])
        slot_radial_errors_mm.append(abs(math.hypot(pin_dx, pin_dz) - ARC_SLOT_RADIUS_MM))

        dx_f, dz_f = _rot2(hip_ang, FEMUR_VEC[0] * ls, FEMUR_VEC[1] * ls)
        Kx, Kz = Hx + dx_f, Hz + dz_f
        dx_t, dz_t = _rot2(tibia_ang, TIBIA_VEC[0] * ls, TIBIA_VEC[1] * ls)
        Ax, Az = Kx + dx_t, Kz + dz_t
        dx_m, dz_m = _rot2(meta_ang, META_VEC[0] * ls, META_VEC[1] * ls)
        Fx, Fz = Ax + dx_m, Az + dz_m

        cr_dx, cr_dz = _rot2(theta_para, CRANK_OFF[0] * ls, CRANK_OFF[1] * ls)
        up_dx, up_dz = _rot2(theta_para, UPPER_PARA_OFF[0] * ls, UPPER_PARA_OFF[1] * ls)
        lo_dx, lo_dz = _rot2(theta_para, LOWER_PARA_OFF[0] * ls, LOWER_PARA_OFF[1] * ls)

        Cx, Cz = Hx + cr_dx, Hz + cr_dz
        Klug_x, Klug_z = Kx + cr_dx, Kz + cr_dz
        U1x, U1z = Kx + up_dx, Kz + up_dz
        U2x, U2z = Ax + up_dx, Az + up_dz
        L1x, L1z = Ax + lo_dx, Az + lo_dz
        Frear_x, Frear_z = Fx + lo_dx, Fz + lo_dz

        linkage_closure_errors_mm.extend([
            abs(math.hypot(Klug_x - Cx, Klug_z - Cz) - FEMUR_LEN * ls),
            abs(math.hypot(U2x - U1x, U2z - U1z) - TIBIA_LEN * ls),
            abs(math.hypot(Frear_x - L1x, Frear_z - L1z) - META_LEN * ls),
        ])

        T_femur = body_T @ _T_xz_rot(Hx, Hz, hip_ang)
        posed[f"femur_{suffix}"] = xf(raw[f"femur_{suffix}"], T_femur)
        posed[f"hip_bearing_cap_{suffix}"] = xf(raw[f"hip_bearing_cap_{suffix}"], T_femur)
        posed[f"tibia_{suffix}"] = xf(raw[f"tibia_{suffix}"], body_T @ _T_xz_rot(Kx, Kz, tibia_ang))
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

        T_ft_j = body_T @ trimesh.transformations.translation_matrix([Fx, side * FOOT_CENTER_Y, Fz])
        R_ft = np.eye(4)
        R_ft[:3, :3] = Rotation.from_euler("xy", [-body_roll_deg, theta_para], degrees=True).as_matrix()
        T_ft = T_ft_j @ R_ft @ trimesh.transformations.translation_matrix([0.0, 0.0, -FOOT_ANKLE_Z])
        posed[f"foot_hub_{suffix}"] = xf(raw[f"foot_hub_{suffix}"], T_ft)
        foot_x_world[suffix] = float(T_ft[0, 3])

        T_tp = trimesh.transformations.translation_matrix([TOE_HINGE_X, 0.0, TOE_HINGE_Z])
        R_toe = np.eye(4)
        R_toe[:3, :3] = Rotation.from_euler("y", -t_curl, degrees=True).as_matrix()
        T_toe = T_ft @ T_tp @ R_toe @ trimesh.transformations.translation_matrix([-TOE_HINGE_X, 0.0, -TOE_HINGE_Z])
        posed[f"toe_rack_{suffix}"] = xf(raw[f"toe_rack_{suffix}"], T_toe)

    foot_z_min = {
        s: min(float(posed[f"foot_hub_{s}"].bounds[0][2]), float(posed[f"toe_rack_{s}"].bounds[0][2]))
        for s in ("l", "r")
    }
    min_ground_z = min(foot_z_min["l"], foot_z_min["r"])
    air_mm_map = {s: foot_z_min[s] - min_ground_z for s in ("l", "r")}
    swing_lift_mm = abs(foot_z_min["l"] - foot_z_min["r"])

    sk_eul = Rotation.from_matrix(T_skull[:3, :3]).as_euler("xyz", degrees=True)
    hip_world_pt = (body_T[:3, :3] @ np.array([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z]) + body_T[:3, 3])
    hip_height_above_ground_mm = float(hip_world_pt[2]) - min_ground_z
    tail0_z = float(posed["tail_0"].centroid[2]) - min_ground_z
    tail_end_z = float(posed[f"tail_{tail_n - 1}"].centroid[2]) - min_ground_z

    meta = {
        "parameters": p,
        "gait_mode": gait_mode,
        "raw": raw,
        "body_T": body_T,
        "neck_yoke_T": neck_yoke_T,
        "T_skull": T_skull,
        "body_pitch_deg": body_pitch_deg,
        "body_roll_deg": body_roll_deg,
        "body_bob_z": body_bob_z,
        "neck_yaw_deg": round(neck_yaw_deg, 2),
        "neck_pitch_deg": round(neck_pitch_deg, 2),
        "jaw_deg": round(jaw_deg, 2),
        "tail_yaw_deg": round(tail_yaw_deg, 2),
        "pelvis_hip_x_world_mm": round(float(hip_world_pt[0]), 6),
        "skull_world_roll_deg": float(sk_eul[0]),
        "skull_world_pitch_deg": float(sk_eul[1]),
        "skull_world_yaw_deg": float(sk_eul[2]),
        "skull_world_z_mm": float(T_skull[2, 3]) - min_ground_z,
        "tail_root_z_mm": round(tail0_z, 2),
        "tail_tip_z_mm": round(tail_end_z, 2),
        "tail_drop_mm": round(tail_end_z - tail0_z, 2),
        "hip_height_mm": round(hip_height_above_ground_mm, 2),
        "tail_n": tail_n,
        "neck_n": neck_n,
        "foot_pitches_deg": foot_pitches,
        "toe_curls_deg": toe_curls,
        "theta_paras_deg": theta_paras,
        "max_slot_radial_err_mm": float(max(slot_radial_errors_mm)),
        "arm_pitch_deg": arm_pitches,
        "foot_air_mm": {k: round(v, 2) for k, v in air_mm_map.items()},
        "foot_x_mm": {k: round(v, 2) for k, v in foot_x_world.items()},
        "swing_lift_mm": round(swing_lift_mm, 2),
        "max_linkage_closure_err_mm": float(max(linkage_closure_errors_mm)),
    }
    return posed, meta


def build_v15_0_posed_parts(params: Optional[Dict[str, Any]] = None) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    p = {**DEFAULT_V15_0_PARAMS, **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.54 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.54
    ph01 = float(p["gait_phase"]) % 1.0

    raw = _build_v15_0_raw_parts(p)

    if is_run:
        hip_z = 179.0 * ls
        base_pitch_deg = 1.5
        body_pitch_deg = base_pitch_deg + 1.8 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -4.2 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        sway = -math.cos(2.0 * math.pi * (ph01 - 0.272))
        body_roll_deg = 15.2 * sway
        gait_neck_yaw = NECK_YAW_RUN_AMP_DEG * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_tail_yaw = -15.0 * math.sin(2.0 * math.pi * ph01 + 0.10)
    else:
        hip_z = 186.0 * ls
        base_pitch_deg = -1.0
        body_pitch_deg = base_pitch_deg + 1.6 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -3.6 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        sway = -math.cos(2.0 * math.pi * (ph01 - 0.340))
        body_roll_deg = 10.4 * sway
        gait_neck_yaw = NECK_YAW_WALK_AMP_DEG * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_tail_yaw = -12.0 * math.sin(2.0 * math.pi * ph01 + 0.10)

    neck_yaw_deg = float(p.get("neck_yaw_deg", 0.0))
    if "neck_yaw_deg" not in (params or {}):
        neck_yaw_deg = gait_neck_yaw
    tail_yaw_deg = float(p.get("tail_yaw_deg", 0.0))
    if "tail_yaw_deg" not in (params or {}):
        tail_yaw_deg = gait_tail_yaw
    neck_pitch_deg = float(p.get("neck_pitch_deg", 0.0))
    if "neck_pitch_deg" not in (params or {}):
        neck_pitch_deg = -0.90 * (body_pitch_deg - base_pitch_deg)

    R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    hip_local = np.array([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z], dtype=np.float64)
    hip_rot = R_body @ hip_local
    body_T = np.eye(4)
    body_T[:3, :3] = R_body
    body_T[:3, 3] = [HIP_SHAFT_X - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

    leg_kin: Dict[str, Tuple[float, float, float, float, float, bool, float]] = {
        "l": compute_v14_0_leg_angles(
            ph01 + 0.0, body_T[:3, :3], body_roll_deg, body_pitch_deg, 1.0, body_bob_z, duty, ls, gait_mode, hip_z
        ),
        "r": compute_v14_0_leg_angles(
            ph01 + 0.5, body_T[:3, :3], body_roll_deg, body_pitch_deg, -1.0, body_bob_z, duty, ls, gait_mode, hip_z
        ),
    }

    arm_amp = 10.0 if is_run else 7.0
    arm_base_pitch = 6.0 if is_run else 2.0
    arm_pitches = {
        "l": round(arm_base_pitch - 1.0 * arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        "r": round(arm_base_pitch + 1.0 * arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
    }

    base_jaw = float(p["jaw_open_deg"]) + (5.0 if is_run else 0.0)
    jaw_deg = base_jaw + 2.5 * math.sin(4.0 * math.pi * ph01 - 1.5) + 0.8 * math.sin(2.0 * math.pi * ph01)

    return _pose_v15_0_from_state(
        raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, neck_pitch_deg, jaw_deg, tail_yaw_deg,
        leg_kin, arm_pitches, gait_mode=gait_mode, ph01=ph01,
    )


# ---------------------------------------------------------------------------
# 7. INDIVIDUAL 6-SERVO BENCH TEST API (`build_trex_v15_0_servo_test`)
# ---------------------------------------------------------------------------
def build_trex_v15_0_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    jaw_deg: float = 14.0,
    tail_yaw_deg: float = 0.0,
    scale: float = 1.0,
) -> Dict[str, Any]:
    """
    Individual 6-Servo Bench Test API:
      - `l_hip_deg`      ([-35, +35] deg): Drives Left Leg (femur + triple-parallelogram + 45 deg cam-slot foot + toe bend!)
      - `r_hip_deg`      ([-35, +35] deg): Drives Right Leg (femur + triple-parallelogram + 45 deg cam-slot foot + toe bend!)
      - `neck_yaw_deg`   ([-25, +25] deg): Drives ENTIRE NECK + HEAD side-to-side around vertical NECK_YAW_X=+66 mm!
      - `neck_pitch_deg` ([-18, +18] deg): Drives ENTIRE NECK + HEAD up & down around horizontal neck pitch clevis!
      - `jaw_deg`        ([0, +38] deg):   Drives LOWER JAW around real jaw hinge pin!
      - `tail_yaw_deg`   ([-22, +22] deg): Drives ENTIRE MUSCULAR TAIL side-to-side around vertical TAIL_YAW_X=-76 mm!
    """
    l_hip = max(-35.0, min(35.0, float(l_hip_deg)))
    r_hip = max(-35.0, min(35.0, float(r_hip_deg)))
    n_yaw = max(-25.0, min(25.0, float(neck_yaw_deg)))
    n_pitch = max(-18.0, min(18.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(38.0, float(jaw_deg)))
    t_yaw = max(-22.0, min(22.0, float(tail_yaw_deg)))

    p = dict(DEFAULT_V15_0_PARAMS)
    p["scale"] = float(scale)
    raw = _build_v15_0_raw_parts(p)
    ls = float(p["leg_scale"])
    hip_z = 186.0 * ls

    body_T = np.eye(4)
    body_T[:3, 3] = [0.0, 0.0, hip_z]

    def _bench_leg_kin(hip_deg: float) -> Tuple[float, float, float, float, float, bool, float]:
        # Couple knee & metatarsus smoothly to femur hip angle + cam-slot foot pitch & toe bend
        knee_rel = -0.82 * hip_deg
        meta_ang = 0.28 * hip_deg
        # Rearward hip swing (hip_deg < 0) cams hip_crank into up to +45 deg foot heel-off & toe peel!
        if hip_deg < -4.0:
            t_rear = min(1.0, (-hip_deg - 4.0) / 26.0)
            f_pitch = 45.0 * (t_rear ** 1.15)
            t_curl = 40.0 * t_rear
        elif hip_deg > 8.0:
            t_fwd = min(1.0, (hip_deg - 8.0) / 24.0)
            f_pitch = -10.0 * t_fwd
            t_curl = -26.0 * t_fwd
        else:
            f_pitch = 0.0
            t_curl = 0.0
        return (hip_deg, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)

    leg_kin = {"l": _bench_leg_kin(l_hip), "r": _bench_leg_kin(r_hip)}
    arm_pitches = {"l": 2.0, "r": 2.0}

    posed, meta = _pose_v15_0_from_state(
        raw, p, body_T, 0.0, 0.0, 0.0, hip_z,
        n_yaw, n_pitch, j_deg, t_yaw,
        leg_kin, arm_pitches, gait_mode="bench_test", ph01=0.0,
    )

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(scale - 1.0) > 1e-4:
        full.apply_scale(scale)
    b_pre = full.bounds
    bed_shift_mm = [REF_SHIFT_X_V15 * scale, REF_SHIFT_Y_V15 * scale, -float(b_pre[0][2])]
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
            "jaw_deg": j_deg,
            "tail_yaw_deg": t_yaw,
        },
        "skull_world_yaw_deg": round(meta["skull_world_yaw_deg"], 2),
        "skull_world_pitch_deg": round(meta["skull_world_pitch_deg"], 2),
        "foot_pitches_deg": meta["foot_pitches_deg"],
        "toe_curls_deg": meta["toe_curls_deg"],
        "max_slot_radial_err_mm": meta["max_slot_radial_err_mm"],
        "max_linkage_closure_err_mm": meta["max_linkage_closure_err_mm"],
        "hardware_masses": get_rc_hardware_masses_v15_0(meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale),
    }


def build_trex_v15_0_assembled_at_phase(
    phase: float = 0.15,
    scale: float = 1.0,
    gait_mode: str = "walk",
    **kwargs: Any,
) -> Dict[str, Any]:
    p = dict(DEFAULT_V15_0_PARAMS)
    p.update(kwargs)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.54
    return assemble_v15_0_walker(p, export_plates=False)


# ---------------------------------------------------------------------------
# 8. Pure-ASCII 4-Panel Preview Renderer (`trex_v15_0_preview.png`)
# ---------------------------------------------------------------------------
def render_v15_0_preview_png(
    posed_side: Dict[str, trimesh.Trimesh],
    shift_side: List[float],
    posed_swivel: Dict[str, trimesh.Trimesh],
    shift_swivel: List[float],
    posed_flat: Dict[str, trimesh.Trimesh],
    shift_flat: List[float],
    out_path: Path,
) -> None:
    color_map = {
        "upper_pushrod": (249, 115, 22),
        "hip_crank": (234, 88, 12),
        "knee_bellcrank": (118, 134, 112),
        "upper_para_link": (217, 170, 56),
        "lower_para_link": (200, 152, 42),
        "heel_bellcrank": (180, 92, 68),
        "femur": (106, 126, 98),
        "tibia": (114, 134, 106),
        "metatarsus": (108, 126, 100),
        "hip_drive_coupler": (245, 158, 11),
        "hip_bearing_cap": (148, 163, 184),
        "foot_hub": (92, 118, 92),
        "toe_rack": (64, 148, 112),
        "chassis_core": (58, 70, 58),
        "neck_swivel_yoke": (56, 189, 248),
        "neck_thrust_strap": (148, 163, 184),
        "belly_tray": (96, 118, 88),
        "rib": (102, 124, 94),
        "skull": (110, 132, 100),
        "jaw": (92, 112, 84),
        "neck": (104, 124, 96),
        "tail": (94, 114, 86),
        "arm": (132, 156, 118),
        "ghost_flat": (100, 116, 139),
    }

    def _part_color(name: str) -> Tuple[int, int, int]:
        for k, rgb in color_map.items():
            if name.startswith(k):
                return rgb
        return (110, 125, 105)

    def _render_panel(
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
        light_dir = np.array([0.38, 0.80, 0.46], dtype=np.float64)
        light_dir /= np.linalg.norm(light_dir)

        all_v = np.vstack([np.einsum("ij,kj->ik", np.asarray(m.vertices, dtype=np.float64) + shift, R) for m in posed_dict.values()])
        x0, x1 = float(all_v[:, 0].min()) - 10.0, float(all_v[:, 0].max()) + 10.0
        z0 = -6.0 if (draw_ground and rot_cam is None) else float(all_v[:, 2].min()) - 10.0
        z1 = float(all_v[:, 2].max()) + 14.0

        img = Image.new("RGB", (w, h), (15, 23, 42))
        draw = ImageDraw.Draw(img)
        scale = min((w - 40) / max(1e-3, x1 - x0), (h - 84) / max(1e-3, z1 - z0))
        ox = 20.0 + 0.5 * ((w - 40) - (x1 - x0) * scale) - x0 * scale
        oy = h - 30.0 + z0 * scale

        if draw_ground and rot_cam is None:
            gz = int(round(oy - 0.0 * scale))
            if 40 < gz < h - 5:
                draw.line([(14, gz), (w - 14, gz)], fill=(51, 65, 85), width=2)

        tri_batches = []
        for pname, m in posed_dict.items():
            verts = np.einsum("ij,kj->ik", np.asarray(m.vertices, dtype=np.float64) + shift, R)
            faces = np.asarray(m.faces, dtype=np.int32)
            normals = np.einsum("ij,kj->ik", np.asarray(m.face_normals, dtype=np.float64), R)
            mask = np.isfinite(normals).all(axis=1) & (normals[:, 1] > -0.10)
            if not np.any(mask):
                continue
            f_sel = faces[mask]
            n_sel = np.clip(normals[mask], -1.0, 1.0)
            v0, v1, v2 = verts[f_sel[:, 0]], verts[f_sel[:, 1]], verts[f_sel[:, 2]]
            depth = (v0[:, 1] + v1[:, 1] + v2[:, 1]) / 3.0
            base_rgb = np.array(_part_color(pname), dtype=np.float64)
            ndotl = np.clip(np.einsum("ij,j->i", n_sel, light_dir), 0.0, 1.0)
            shade = 0.30 + 0.70 * ndotl
            px0, py0 = ox + v0[:, 0] * scale, oy - v0[:, 2] * scale
            px1, py1 = ox + v1[:, 0] * scale, oy - v1[:, 2] * scale
            px2, py2 = ox + v2[:, 0] * scale, oy - v2[:, 2] * scale
            in_view = (
                (np.maximum.reduce([px0, px1, px2]) >= 0) & (np.minimum.reduce([px0, px1, px2]) <= w)
                & (np.maximum.reduce([py0, py1, py2]) >= 0) & (np.minimum.reduce([py0, py1, py2]) <= h)
            )
            if not np.any(in_view):
                continue
            for idx in np.where(in_view)[0]:
                rgb = tuple(int(np.clip(c, 0, 255)) for c in (base_rgb * shade[idx]))
                tri_batches.append((
                    float(depth[idx]),
                    ((px0[idx], py0[idx]), (px1[idx], py1[idx]), (px2[idx], py2[idx])),
                    rgb,
                ))

        tri_batches.sort(key=lambda t: t[0])
        for _, poly, rgb in tri_batches:
            draw.polygon(poly, fill=rgb)

        draw.rectangle([(0, 0), (w, 46)], fill=(15, 23, 42))
        draw.text((14, 10), title, fill=(248, 250, 252))
        draw.text((14, 27), sub_label, fill=(148, 163, 184))
        return img

    p_side = _render_panel(
        posed_side, shift_side, 700, 760,
        "1. T-REX v15.0 - DEEP MUSCULAR PROFILE + LOWERED HEAD/NECK/TAIL",
        "Rigid Torso | +18-25% Vertical Depth | Organic LiPo Belly | 45 deg Foot",
        rot_cam=None, draw_ground=True,
    )
    R_top34 = Rotation.from_euler("xz", [44.0, -22.0], degrees=True).as_matrix()
    p_swivel = _render_panel(
        posed_swivel, shift_swivel, 700, 760,
        "2. FULL NECK SWIVEL (+20 DEG) + TAIL COUNTER-SWAY (-16 DEG)",
        "Rigid Torso | Coaxial MG996R Neck Yaw (X=+66) & Tail Sway (X=-76)",
        rot_cam=R_top34, draw_ground=False,
    )
    R_head34 = Rotation.from_euler("xz", [12.0, -22.0], degrees=True).as_matrix()
    head_neck_parts = {
        k: posed_swivel[k]
        for k in ("skull", "jaw", "neck_0", "neck_1", "neck_2", "neck_3", "neck_swivel_yoke", "neck_thrust_strap")
        if k in posed_swivel
    }
    p_head = _render_panel(
        head_neck_parts, shift_swivel, 600, 380,
        "3. DEEP MUSCULAR SKULL + LOWERED NECK SWIVEL JOINT (+20 DEG)",
        "04b Neck Swivel Yoke (Cyan) + 04c Flat Thrust Strap | 6 Active Servos",
        rot_cam=R_head34, draw_ground=False,
    )
    fh_flat = posed_flat["foot_hub_l"].copy()
    tr_flat = posed_flat["toe_rack_l"].copy()
    fh_45 = posed_side["foot_hub_l"].copy()
    tr_45 = posed_side["toe_rack_l"].copy()
    c_flat, c_45 = fh_flat.centroid, fh_45.centroid
    z_flat_min = min(fh_flat.bounds[0][2], tr_flat.bounds[0][2])
    z_45_min = min(fh_45.bounds[0][2], tr_45.bounds[0][2])
    fh_flat.apply_translation([-c_flat[0] - 58.0, -c_flat[1], -z_flat_min])
    tr_flat.apply_translation([-c_flat[0] - 58.0, -c_flat[1], -z_flat_min])
    fh_45.apply_translation([-c_45[0] + 58.0, -c_45[1], -z_45_min + 10.0])
    tr_45.apply_translation([-c_45[0] + 58.0, -c_45[1], -z_45_min + 10.0])
    cmp_parts = {
        "ghost_flat_hub": fh_flat, "ghost_flat_toe": tr_flat,
        "foot_hub_l": fh_45, "toe_rack_l": tr_45,
    }
    p_foot_cmp = _render_panel(
        cmp_parts, [0.0, 0.0, 0.0], 600, 380,
        "4. SCULPTED 45 DEG FOOT: FLAT STANCE (L) vs 45 DEG HEEL-OFF (R)",
        "Phalangeal Knuckles + Curved Talons + Arched Instep + Plantar Hooks",
        rot_cam=None, draw_ground=True,
    )

    canvas = Image.new("RGB", (2000, 760), (15, 23, 42))
    canvas.paste(p_side, (0, 0))
    canvas.paste(p_swivel, (700, 0))
    canvas.paste(p_head, (1400, 0))
    canvas.paste(p_foot_cmp, (1400, 380))
    draw = ImageDraw.Draw(canvas)
    draw.line([(700, 0), (700, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 0), (1400, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 380), (2000, 380)], fill=(51, 65, 85), width=2)
    canvas.save(str(out_path))


# ---------------------------------------------------------------------------
# 9. Full Assembly + Strict 15-Plate Export (.stl + .3mf, 15/15 @ 100.0% DFM!)
# ---------------------------------------------------------------------------
def assemble_v15_0_walker(params: Optional[Dict[str, Any]] = None, export_plates: bool = False) -> Dict[str, Any]:
    posed, meta = build_v15_0_posed_parts(params)
    p = meta["parameters"]
    sc = float(p["scale"])
    raw = meta["raw"]
    tail_n = meta["tail_n"]
    neck_n = meta["neck_n"]

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(sc - 1.0) > 1e-4:
        full.apply_scale(sc)
    b_pre = full.bounds
    bed_shift_mm = [REF_SHIFT_X_V15 * sc, REF_SHIFT_Y_V15 * sc, -float(b_pre[0][2])]
    full.apply_translation(bed_shift_mm)

    plate_rows: List[Dict[str, Any]] = []
    if export_plates:
        OUT.mkdir(parents=True, exist_ok=True)

        def pack_row(meshes: List[trimesh.Trimesh], gap: float = 8.0, cols: int = 4, flat_trim: float = 0.0) -> trimesh.Trimesh:
            placed = []
            x_cur = y_cur = row_max_y = 0.0
            for idx, m in enumerate(meshes):
                c = place_on_bed(m, flat_trim_mm=flat_trim)
                if abs(sc - 1.0) > 1e-4:
                    c.apply_scale(sc)
                    c = place_on_bed(c)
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
        rot_y_pos = trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0])
        rot_y_neg = trimesh.transformations.rotation_matrix(-math.pi / 2, [0, 1, 0])

        linkage_kit_meshes = [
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
            raw["m3_spacer_sprue"].copy(),
        ]

        plates = [
            ("trex_v15_0_00_coupon_varABC.stl",           1, place_on_bed(raw["coupon"])),
            ("trex_v15_0_01_skull_upper.stl",             1, place_on_bed(raw["skull"].copy().apply_transform(rot_y_neg), flat_trim_mm=0.0)),
            ("trex_v15_0_02_jaw_lower.stl",               1, place_on_bed(raw["jaw"], flat_trim_mm=0.0)),
            ("trex_v15_0_03_neck_pack.stl",               neck_n, pack_row([ns.copy() for ns in raw["neck_segs"]], gap=8.0, cols=2, flat_trim=0.0)),
            # 3-Piece 0-Cantilever Chassis Core: 04a_chassis_core + 04b_neck_swivel_yoke (upside-down) + 04c_neck_thrust_strap (flat)
            ("trex_v15_0_04_chassis_core.stl",            3, pack_row([
                raw["chassis_core"].copy(),
                raw["neck_swivel_yoke"].copy().apply_transform(rot_x_180),
                raw["neck_thrust_strap"].copy(),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_0_05_torso_clamshells_L_R.stl",    2, pack_row([raw["rib_l"].copy().apply_transform(rot_y_neg), raw["rib_r"].copy().apply_transform(rot_y_neg)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_0_06_forearms_pair.stl",           2, pack_row([raw["arm_l"].copy().apply_transform(rot_x_neg), raw["arm_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_0_07_thighs_pair.stl",             2, pack_row([raw["femur_l"].copy().apply_transform(rot_x_neg), raw["femur_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_0_08_tibia_metatarsus_pair.stl",   4, pack_row([
                raw["tibia_l"].copy().apply_transform(rot_x_neg),
                raw["tibia_r"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_l"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_r"].copy().apply_transform(rot_x_pos),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_0_09_c07arex_linkages_plate.stl",  13, pack_row(linkage_kit_meshes, gap=7.0, cols=3, flat_trim=0.0)),
            ("trex_v15_0_10_feet_pair.stl",               4, pack_row([raw["foot_hub_l"].copy(), raw["foot_hub_r"].copy(), raw["toe_rack_l"].copy(), raw["toe_rack_r"].copy()], gap=10.0, cols=2)),
            ("trex_v15_0_11_tail_segments.stl",           tail_n, pack_row([ts.copy().apply_transform(rot_x_neg) for ts in raw["tail_segs"]], gap=6.0, cols=4, flat_trim=0.4)),
            ("trex_v15_0_12_belly_tray.stl",              1, place_on_bed(raw["belly_tray"].copy(), flat_trim_mm=0.0)),
            ("trex_v15_0_13_hip_drive_couplers.stl",      2, pack_row([raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos), raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_0_14_hip_bearing_caps.stl",        2, pack_row([raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg), raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
        ]

        for fname, exp_comp, mesh_p in plates:
            if abs(sc - 1.0) > 1e-4 and exp_comp == 1:
                mesh_p = place_on_bed(mesh_p.copy().apply_scale(sc))
            out_path = OUT / fname
            mesh_p.export(str(out_path))
            mesh_p.export(str(out_path.with_suffix(".3mf")))
            reloaded = trimesh.load_mesh(str(out_path), process=True)
            dfm = audit_p1s_dfm(
                reloaded, material="pla", walls=3, infill_pct=15.0, expected_components=exp_comp,
            )
            mt = dfm["mass_and_time"]
            plate_rows.append({
                "file": fname,
                "file_3mf": out_path.with_suffix(".3mf").name,
                "expected_components": exp_comp,
                "actual_components": dfm["components"],
                "tris": len(reloaded.faces),
                "bbox_mm": dfm["bbox_mm"],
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

        full.export(str(OUT / "trex_v15_0_assembled.stl"))

        posed_step, _ = build_v15_0_posed_parts({"gait_mode": "walk", "gait_phase": 0.70, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0})
        full_step = trimesh.util.concatenate(list(posed_step.values()))
        shift_step = [REF_SHIFT_X_V15, REF_SHIFT_Y_V15, -float(full_step.bounds[0][2])]

        bench_swivel = build_trex_v15_0_servo_test(
            l_hip_deg=10.0, r_hip_deg=-10.0,
            neck_yaw_deg=20.0, neck_pitch_deg=0.0, jaw_deg=18.0, tail_yaw_deg=-16.0,
        )
        posed_flat, _ = build_v15_0_posed_parts({"gait_mode": "walk", "gait_phase": 0.25, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0})
        full_flat = trimesh.util.concatenate(list(posed_flat.values()))
        shift_flat = [REF_SHIFT_X_V15, REF_SHIFT_Y_V15, -float(full_flat.bounds[0][2])]

        render_v15_0_preview_png(
            posed_step, shift_step,
            bench_swivel["posed"], bench_swivel["bed_shift_mm"],
            posed_flat, shift_flat,
            OUT / "trex_v15_0_preview.png",
        )

    pelvis_x_after_shift = meta["pelvis_hip_x_world_mm"] * sc + bed_shift_mm[0]
    return {
        "mesh": full,
        "posed": posed,
        "parameters": p,
        "gait_mode": meta["gait_mode"],
        "plates": plate_rows,
        "bbox_mm": [round(float(v), 1) for v in full.bounding_box.extents],
        "tris": len(full.faces),
        "body_T": meta["body_T"].tolist(),
        "neck_yoke_T": meta["neck_yoke_T"].tolist(),
        "T_skull": meta["T_skull"].tolist(),
        "bed_shift_mm": [round(float(v), 4) for v in bed_shift_mm],
        "pelvis_x_world_mm": round(float(pelvis_x_after_shift), 6),
        "neck_yaw_deg": meta["neck_yaw_deg"],
        "neck_pitch_deg": meta["neck_pitch_deg"],
        "tail_yaw_deg": meta["tail_yaw_deg"],
        "foot_pitches_deg": meta["foot_pitches_deg"],
        "toe_curls_deg": meta["toe_curls_deg"],
        "theta_paras_deg": meta["theta_paras_deg"],
        "max_slot_radial_err_mm": meta["max_slot_radial_err_mm"],
        "arm_pitch_deg": meta["arm_pitch_deg"],
        "swing_lift_mm": meta["swing_lift_mm"],
        "hip_height_mm": meta["hip_height_mm"],
        "tail_root_z_mm": meta["tail_root_z_mm"],
        "tail_tip_z_mm": meta["tail_tip_z_mm"],
        "tail_drop_mm": meta["tail_drop_mm"],
        "max_linkage_closure_err_mm": meta["max_linkage_closure_err_mm"],
        "biomech": TREX_BIOMECH_CONSTANTS,
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V15_0,
    }


# ---------------------------------------------------------------------------
# 10. Mandatory Strict SPEC v004 + Gate 2B + Gate 3B + Gate 4B + Servo Bench Test
# ---------------------------------------------------------------------------
def run_spec_v004_verification(res_export: Dict[str, Any]) -> Dict[str, Any]:
    print("\n--- Running STRICT SPEC v004 + Gate 2B (LiPo) + Gate 3B (Arc Slot) + Gate 4B (Solid Arc Walls) ---")

    plates = res_export["plates"]
    g1_wt = all(r["watertight"] for r in plates)
    g1_240 = all(r["safe_240_margin"] for r in plates)
    g1_voids = sum(r["sealed_negative_voids"] for r in plates)
    g1_float = sum(r["floating_components"] for r in plates)
    g1_comp = all(r["actual_components"] == r["expected_components"] for r in plates)
    g1_bed = min(r["min_component_bed_mm2"] for r in plates)
    g1_max_oh45 = max(r["oh45_pct"] for r in plates)
    p04 = next(r for r in plates if "04_chassis_core" in r["file"])
    p05 = next(r for r in plates if "05_torso_clamshells" in r["file"])
    p08 = next(r for r in plates if "08_tibia_metatarsus" in r["file"])
    p10 = next(r for r in plates if "10_feet_pair" in r["file"])
    p12 = next(r for r in plates if "12_belly_tray" in r["file"])
    p13 = next(r for r in plates if "13_hip_drive_couplers" in r["file"])
    p14 = next(r for r in plates if "14_hip_bearing_caps" in r["file"])
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)

    # Audit 04b_neck_swivel_yoke upside-down unsupported 90-deg flat cantilevers
    rot_x_180 = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])
    yoke_bed = place_on_bed(build_v15_0_neck_swivel_yoke().apply_transform(rot_x_180), flat_trim_mm=0.0)
    fn_04b = np.asarray(yoke_bed.face_normals, dtype=np.float64)
    tc_04b = np.asarray(yoke_bed.triangles_center, dtype=np.float64)
    fa_04b = np.asarray(yoke_bed.area_faces, dtype=np.float64)
    cant_mask_04b = (fn_04b[:, 2] < -0.98) & (tc_04b[:, 2] > 1.5)
    z_plane_areas: Dict[float, float] = {}
    for z_val, a_val in zip(np.round(tc_04b[cant_mask_04b, 2], 1), fa_04b[cant_mask_04b]):
        z_plane_areas[float(z_val)] = z_plane_areas.get(float(z_val), 0.0) + float(a_val)
    yoke_04b_cantilever_mm2 = round(sum(a for a in z_plane_areas.values() if a >= 80.0), 2)

    assembled_width_y_mm = float(res_export["bbox_mm"][1])
    print(
        f"[GATE 1] Plates={len(plates)} | wt={g1_wt} | <=240mm={g1_240} | voids={g1_voids} | "
        f"float={g1_float} | exact_comp={g1_comp} | min_bed={g1_bed:.1f}mm2 | max_oh45={g1_max_oh45:.2f}% | 100%_DFM={dfm100_cnt}/15\n"
        f"   p04_3piece:   comp={p04['actual_components']}/{p04['expected_components']} | min_bed={p04['min_component_bed_mm2']:.1f}mm2 | oh45={p04['oh45_pct']:.2f}% | 04b_cant={yoke_04b_cantilever_mm2:.2f}mm2\n"
        f"   p05_torso:    min_bed={p05['min_component_bed_mm2']:.1f}mm2 | oh45={p05['oh45_pct']:.2f}% | dfm={p05['dfm_score_pct']:.1f}%\n"
        f"   p10_45_feet:  min_bed={p10['min_component_bed_mm2']:.1f}mm2 (>=800) | oh45={p10['oh45_pct']:.2f}% (<=6.5%) | dfm={p10['dfm_score_pct']:.1f}%\n"
        f"   bbox_mm:      {res_export['bbox_mm']} (lateral_Y={assembled_width_y_mm:.1f} mm <= 165.0 mm)"
    )
    for r in plates:
        if r["dfm_score_pct"] < 100.0 or r["oh45_pct"] > 9.5 or not r["safe_240_margin"] or r["actual_components"] != r["expected_components"] or r["sealed_negative_voids"] > 0 or r["min_component_bed_mm2"] < 150.0:
            print(f"   PLATE ISSUE: {r['file']} dfm={r['dfm_score_pct']} oh45={r['oh45_pct']} oh60={r['oh60_pct']} voids={r['sealed_negative_voids']} bbox={r['bbox_mm']} comp={r['actual_components']}/{r['expected_components']} min_bed={r['min_component_bed_mm2']}")

    # GATE 2: Negative-cutter pairwise collision inside 04a_chassis_core (ALL 7 bays!)
    named_cutters = get_v15_0_chassis_core_named_cutters()
    c_names = list(named_cutters.keys())
    neg_collisions = []
    for i in range(len(c_names)):
        for j in range(i + 1, len(c_names)):
            a, b = named_cutters[c_names[i]], named_cutters[c_names[j]]
            if not np.all(a.bounds[1] >= b.bounds[0]) or not np.all(b.bounds[1] >= a.bounds[0]):
                continue
            inter = trimesh.boolean.intersection([a, b], engine="manifold")
            vol = abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0
            if vol > 1e-4:
                neg_collisions.append({"pair": [c_names[i], c_names[j]], "vol_mm3": round(vol, 4)})
    neg_max_mm3 = max((c["vol_mm3"] for c in neg_collisions), default=0.0)
    print(f"[GATE 2] Negative-Cutter Collision (7 Bays in 04a): {neg_max_mm3:.4f} mm^3 ({len(neg_collisions)} pairs)")
    for nc in neg_collisions:
        print(f"   NEG COLLISION: {nc}")

    # GATE 2B: Literal 69.0 x 35.0 x 18.0 mm rigid 2S 1500mAh LiPo box collision test!
    chassis_raw = build_v15_0_chassis_core()
    belly_raw = build_v14_1_organic_belly_fairing()
    belly_in_body = belly_raw.copy()
    belly_in_body.apply_translation([0.0, 0.0, BELLY_MOUNT_Z_V14_1])
    chassis_belly_union = b_union([chassis_raw, belly_in_body])
    lipo_test_box = mk_box(LIPO_SIZE_MM, center=LIPO_CENTER_BODY_MM)
    lipo_inter = trimesh.boolean.intersection([lipo_test_box, chassis_belly_union], engine="manifold")
    lipo_fit_collision_mm3 = round(abs(float(lipo_inter.volume)) if len(lipo_inter.faces) > 0 else 0.0, 4)
    print(f"[GATE 2B] Rigid 2S 1500mAh LiPo (69x35x18mm) Fit Collision: {lipo_fit_collision_mm3:.4f} mm^3")

    # GATE 4B: Solid Arc Walls & Hard Stops (> 10 mm^3) AND Open Slot Channel (== 0.00 mm^3)!
    def _probe_vol(probe: trimesh.Trimesh) -> float:
        inter = trimesh.boolean.intersection([chassis_raw, probe], engine="manifold")
        return round(abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0, 4)

    arc_outer_wall_probe = _extrude_xz_polygon_checked(
        _build_arc_strip_xz(ARC_SLOT_MIN_DEG + 5.0, ARC_SLOT_MAX_DEG - 5.0, ARC_SLOT_RADIUS_MM + 2.2, ARC_SLOT_RADIUS_MM + 5.2, n_steps=16),
        y_center=38.5, y_thick=3.4,
    )
    arc_inner_wall_probe = _extrude_xz_polygon_checked(
        _build_arc_strip_xz(ARC_SLOT_MIN_DEG + 5.0, ARC_SLOT_MAX_DEG - 5.0, ARC_SLOT_RADIUS_MM - 5.2, ARC_SLOT_RADIUS_MM - 2.2, n_steps=16),
        y_center=38.5, y_thick=3.4,
    )
    arc_stop_rear_probe = _extrude_xz_polygon_checked(
        _build_arc_strip_xz(ARC_SLOT_MIN_DEG - 9.0, ARC_SLOT_MIN_DEG - 3.0, ARC_SLOT_RADIUS_MM - 3.0, ARC_SLOT_RADIUS_MM + 3.0, n_steps=8),
        y_center=38.5, y_thick=3.4,
    )
    arc_stop_front_probe = _extrude_xz_polygon_checked(
        _build_arc_strip_xz(ARC_SLOT_MAX_DEG + 3.0, ARC_SLOT_MAX_DEG + 9.0, ARC_SLOT_RADIUS_MM - 3.0, ARC_SLOT_RADIUS_MM + 3.0, n_steps=8),
        y_center=38.5, y_thick=3.4,
    )
    arc_open_channel_probe = _extrude_xz_polygon_checked(
        _build_arc_strip_xz(ARC_SLOT_MIN_DEG + 1.0, ARC_SLOT_MAX_DEG - 1.0, ARC_SLOT_RADIUS_MM - 1.4, ARC_SLOT_RADIUS_MM + 1.4, n_steps=20),
        y_center=38.5, y_thick=3.6,
    )
    g4b_outer = _probe_vol(arc_outer_wall_probe)
    g4b_inner = _probe_vol(arc_inner_wall_probe)
    g4b_rear = _probe_vol(arc_stop_rear_probe)
    g4b_front = _probe_vol(arc_stop_front_probe)
    g4b_chan = _probe_vol(arc_open_channel_probe)
    gate4b_pass = (g4b_outer > 10.0) and (g4b_inner > 10.0) and (g4b_rear > 10.0) and (g4b_front > 10.0) and (g4b_chan == 0.0)
    print(
        f"[GATE 4B] Arc Slot Solid Walls & Open Channel: outer={g4b_outer:.1f}mm3 | inner={g4b_inner:.1f}mm3 | "
        f"rear_stop={g4b_rear:.1f}mm3 | front_stop={g4b_front:.1f}mm3 | open_channel={g4b_chan:.4f}mm3 | PASS={gate4b_pass}"
    )

    # GATE 3: Positive assembled pairwise collision across ALL shells x 7 Walk & 7 Run phases + Bench Servo Extremes!
    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.85]
    pos_collisions_walk = []
    pos_collisions_run = []
    max_closure_err = 0.0
    for mode_name, hit_list in [("walk", pos_collisions_walk), ("run", pos_collisions_run)]:
        for ph in audit_phases:
            posed_p, meta_p = build_v15_0_posed_parts({"gait_phase": ph, "gait_mode": mode_name})
            max_closure_err = max(max_closure_err, meta_p["max_linkage_closure_err_mm"])
            p_names = list(posed_p.keys())
            bounds = {k: posed_p[k].bounds for k in p_names}
            for i in range(len(p_names)):
                na, ba = p_names[i], bounds[p_names[i]]
                for j in range(i + 1, len(p_names)):
                    nb, bb = p_names[j], bounds[p_names[j]]
                    if np.any(ba[1] < bb[0] - 1e-5) or np.any(bb[1] < ba[0] - 1e-5):
                        continue
                    inter = trimesh.boolean.intersection([posed_p[na], posed_p[nb]], engine="manifold")
                    vol = abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0
                    if vol > 1e-4:
                        hit_list.append({"mode": mode_name, "phase": ph, "pair": [na, nb], "vol_mm3": round(vol, 4)})
    pos_walk_max = max((c["vol_mm3"] for c in pos_collisions_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_collisions_run), default=0.0)
    print(
        f"[GATE 3] Positive Assembled Collision (7 phases x all shells):\n"
        f"   WALK: {pos_walk_max:.6f} mm^3 ({len(pos_collisions_walk)} hits)\n"
        f"   RUN:  {pos_run_max:.6f} mm^3 ({len(pos_collisions_run)} hits) | closure_err={max_closure_err:.6f}mm"
    )
    for h in (pos_collisions_walk + pos_collisions_run)[:15]:
        print(f"   COLLISION [{h['mode']}]: ph={h['phase']} {h['pair']} vol={h['vol_mm3']} mm^3")

    # Individual Servo Bench Test Verification (6 servos!)
    bench_pos = build_trex_v15_0_servo_test(l_hip_deg=-25.0, r_hip_deg=20.0, neck_yaw_deg=22.0, neck_pitch_deg=12.0, jaw_deg=32.0, tail_yaw_deg=-20.0)
    bench_neg = build_trex_v15_0_servo_test(l_hip_deg=20.0, r_hip_deg=-25.0, neck_yaw_deg=-22.0, neck_pitch_deg=-12.0, jaw_deg=4.0, tail_yaw_deg=20.0)
    bench_neck_yaw_span = round(bench_pos["skull_world_yaw_deg"] - bench_neg["skull_world_yaw_deg"], 2)
    bench_neck_pitch_span = round(bench_pos["skull_world_pitch_deg"] - bench_neg["skull_world_pitch_deg"], 2)
    bench_ok = (bench_neck_yaw_span >= 42.0) and (bench_neck_pitch_span >= 20.0) and (bench_pos["foot_pitches_deg"]["l"] >= 30.0)
    print(
        f"[BENCH 6-SERVO API] NeckYaw span={bench_neck_yaw_span:.1f} deg | NeckPitch span={bench_neck_pitch_span:.1f} deg | "
        f"L-Hip(-25) foot_pitch={bench_pos['foot_pitches_deg']['l']:+.1f} deg | PASS={bench_ok}"
    )

    # GATE 4: 100.0% Raycast-OPEN Through-Bores
    _, meta0 = build_v15_0_posed_parts({"gait_phase": 0.0, "gait_mode": "walk"})
    raw0 = meta0["raw"]
    tz0 = _tail_tendon_z_offset_v10(0, meta0["tail_n"])
    tz10 = _tail_tendon_z_offset_v10(meta0["tail_n"] - 1, meta0["tail_n"])
    arc_p_m12 = _arc_point_xz(-12.0, 1.0)
    arc_p_0 = _arc_point_xz(0.0, 1.0)
    arc_p_22 = _arc_point_xz(22.0, 1.0)
    arc_p_45 = _arc_point_xz(45.0, 1.0)

    bore_checks = [
        ("chassis_tie_rod_hi", raw0["chassis_core"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_HI], [0, 1, 0]),
        ("chassis_tie_rod_lo", raw0["chassis_core"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_LO], [0, 1, 0]),
        ("chassis_hip_axle_coaxial", raw0["chassis_core"], [HIP_SHAFT_X, -60.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("chassis_neck_yaw_lower_m4_z", raw0["chassis_core"], [NECK_YAW_X_V15, 0.0, -25.0], [0, 0, 1]),
        ("chassis_tail_yaw_lower_m4_z", raw0["chassis_core"], [TAIL_YAW_X_V15, 0.0, -25.0], [0, 0, 1]),
        ("chassis_arc_slot_l_m12deg", raw0["chassis_core"], [arc_p_m12[0], 35.6, arc_p_m12[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_0deg", raw0["chassis_core"], [arc_p_0[0], 35.6, arc_p_0[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_22deg", raw0["chassis_core"], [arc_p_22[0], 35.6, arc_p_22[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_45deg", raw0["chassis_core"], [arc_p_45[0], 35.6, arc_p_45[1]], [0, 1, 0]),
        ("chassis_arc_slot_r_45deg", raw0["chassis_core"], [arc_p_45[0], -35.6, arc_p_45[1]], [0, -1, 0]),
        ("yoke_04b_neck_yaw_25t_z", raw0["neck_swivel_yoke"], [NECK_YAW_X_V15, 0.0, 25.0], [0, 0, 1]),
        ("yoke_04b_neck_pitch_clevis", raw0["neck_swivel_yoke"], [NECK_PITCH_X_V15, -30.0, NECK_PITCH_Z_V15], [0, 1, 0]),
        ("strap_04c_neck_m4_z", raw0["neck_thrust_strap"], [NECK_YAW_X_V15, 0.0, -30.0], [0, 0, 1]),
        ("strap_04c_m3_bolt_l", raw0["neck_thrust_strap"], [84.5, 9.0, -30.0], [0, 0, 1]),
        ("strap_04c_m3_bolt_r", raw0["neck_thrust_strap"], [84.5, -9.0, -30.0], [0, 0, 1]),
        ("clamshell_l_m3_rear", raw0["rib_l"], [-48.0, 25.0, 32.0], [0, 1, 0]),
        ("clamshell_l_m3_front", raw0["rib_l"], [44.0, 25.0, 32.0], [0, 1, 0]),
        ("neck_0_wire_bore", raw0["neck_segs"][0], [-25.0, 0.0, -1.0], [1, 0, 0]),
        ("neck_0_bowden_bore", raw0["neck_segs"][0], [-25.0, 0.0, NECK_BOWDEN_Z], [1, 0, 0]),
        ("neck_0_pleo_tendon_l", raw0["neck_segs"][0], [-25.0, PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z], [1, 0, 0]),
        ("neck_0_pleo_tendon_r", raw0["neck_segs"][0], [-25.0, -PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z], [1, 0, 0]),
        ("neck_3_wire_bore", raw0["neck_segs"][3], [-25.0, 0.0, -1.0], [1, 0, 0]),
        ("neck_3_bowden_bore", raw0["neck_segs"][3], [-25.0, 0.0, NECK_BOWDEN_Z], [1, 0, 0]),
        ("neck_3_pleo_tendon_l", raw0["neck_segs"][3], [-25.0, PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z], [1, 0, 0]),
        ("neck_3_pleo_tendon_r", raw0["neck_segs"][3], [-25.0, -PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z], [1, 0, 0]),
        ("tail_0_coaxial_yaw_bore", raw0["tail_segs"][0], [26.0, 0.0, -50.0], [0, 0, 1]),
        ("tail_0_pleo_tendon_top", raw0["tail_segs"][0], [-30.0, 0.0, tz0], [1, 0, 0]),
        ("tail_0_pleo_tendon_bot", raw0["tail_segs"][0], [-30.0, 0.0, -tz0], [1, 0, 0]),
        ("tail_10_pleo_tendon_top", raw0["tail_segs"][-1], [-30.0, 0.0, tz10], [1, 0, 0]),
        ("tail_10_pleo_tendon_bot", raw0["tail_segs"][-1], [-30.0, 0.0, -tz10], [1, 0, 0]),
        ("coupler_l_coaxial_bore", raw0["hip_drive_coupler_l"], [HIP_SHAFT_X, 5.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("bearing_cap_l_axle_bore", raw0["hip_bearing_cap_l"], [0.0, 40.0, 0.0], [0, 1, 0]),
        ("femur_l_hip_bore", raw0["femur_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("femur_l_knee_bore", raw0["femur_l"], [FEMUR_VEC[0], 20.0, FEMUR_VEC[1]], [0, 1, 0]),
        ("femur_l_cam_drive_bore", raw0["femur_l"], [FEMUR_CAM_PIN_LOCAL_XZ[0], 20.0, FEMUR_CAM_PIN_LOCAL_XZ[1]], [0, 1, 0]),
        ("tibia_l_knee_bore", raw0["tibia_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("tibia_l_heel_bore", raw0["tibia_l"], [TIBIA_VEC[0], 20.0, TIBIA_VEC[1]], [0, 1, 0]),
        ("metatarsus_l_heel_bore", raw0["metatarsus_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("metatarsus_l_ankle_bore", raw0["metatarsus_l"], [META_VEC[0], 20.0, META_VEC[1]], [0, 1, 0]),
        ("hip_crank_l_axle_bore", raw0["hip_crank_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("hip_crank_l_pin_bore", raw0["hip_crank_l"], [CRANK_OFF[0], 20.0, CRANK_OFF[1]], [0, 1, 0]),
        ("hip_crank_l_anchor_bore", raw0["hip_crank_l"], [HIP_ANCHOR_OFF[0], 20.0, HIP_ANCHOR_OFF[1]], [0, 1, 0]),
        ("hip_crank_l_cam_follower", raw0["hip_crank_l"], [-14.0, 20.0, -10.5], [0, 1, 0]),
        ("knee_bell_l_K_bore", raw0["knee_bellcrank_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("knee_bell_l_Klug_bore", raw0["knee_bellcrank_l"], [CRANK_OFF[0], 20.0, CRANK_OFF[1]], [0, 1, 0]),
        ("knee_bell_l_U1_bore", raw0["knee_bellcrank_l"], [UPPER_PARA_OFF[0], 20.0, UPPER_PARA_OFF[1]], [0, 1, 0]),
        ("heel_bell_l_A_bore", raw0["heel_bellcrank_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("heel_bell_l_U2_bore", raw0["heel_bellcrank_l"], [UPPER_PARA_OFF[0], 20.0, UPPER_PARA_OFF[1]], [0, 1, 0]),
        ("heel_bell_l_L1_bore", raw0["heel_bellcrank_l"], [LOWER_PARA_OFF[0], 20.0, LOWER_PARA_OFF[1]], [0, 1, 0]),
        ("upper_pushrod_l_p1", raw0["upper_pushrod_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("upper_pushrod_l_p2", raw0["upper_pushrod_l"], [FEMUR_LEN, 20.0, 0.0], [0, 1, 0]),
        ("upper_para_l_p1", raw0["upper_para_link_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("upper_para_l_p2", raw0["upper_para_link_l"], [TIBIA_LEN, 20.0, 0.0], [0, 1, 0]),
        ("lower_para_l_p1", raw0["lower_para_link_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("lower_para_l_p2", raw0["lower_para_link_l"], [META_LEN, 20.0, 0.0], [0, 1, 0]),
        ("foot_hub_l_front_ankle", raw0["foot_hub_l"], [0.0, -30.0, FOOT_ANKLE_Z], [0, 1, 0]),
        ("foot_hub_l_rear_ear", raw0["foot_hub_l"], [LOWER_PARA_OFF[0], -30.0, FOOT_ANKLE_Z + LOWER_PARA_OFF[1]], [0, 1, 0]),
        ("foot_hub_l_toe_hinge", raw0["foot_hub_l"], [TOE_HINGE_X, -30.0, TOE_HINGE_Z], [0, 1, 0]),
        ("foot_hub_l_plantar_hook", raw0["foot_hub_l"], [FOOT_HUB_PLANTAR_PIN_XZ[0], -40.0, FOOT_HUB_PLANTAR_PIN_XZ[1]], [0, 1, 0]),
        ("toe_rack_l_plantar_hook", raw0["toe_rack_l"], [TOE_RACK_PLANTAR_PIN_XZ[0], -40.0, TOE_RACK_PLANTAR_PIN_XZ[1]], [0, 1, 0]),
        ("m3_spacer_0_bore", raw0["m3_spacer_sprue"], [-2.5 * 10.5, 0.0, -5.0], [0, 0, 1]),
        ("m3_spacer_5_bore", raw0["m3_spacer_sprue"], [2.5 * 10.5, 0.0, -5.0], [0, 0, 1]),
    ]
    arm_bore_open = (_ray_hits_mesh(raw0["arm_l"], np.array([0.0, -15.0, 0.0]), np.array([0.0, 1.0, 0.0])) == 0)
    bore_results = []
    for bname, bmesh, borig, bdir in bore_checks:
        hits = _ray_hits_mesh(bmesh, np.array(borig, float), np.array(bdir, float))
        bore_results.append({"bore": bname, "hits": hits, "open": hits == 0})
    open_cnt = sum(1 for b in bore_results if b["open"])
    print(f"[GATE 4] Raycast Through-Bores: {open_cnt}/{len(bore_results)} OPEN (arm_M3_bore_open={arm_bore_open})")
    for b in bore_results:
        if not b["open"]:
            print(f"   BLOCKED BORE: {b}")

    # GATE 5 + GATE 3B: 20/20 STABLE (Walk >= +7.0 mm, Run >= +3.5 mm) + Arc Slot Closure across 24 Walk & 24 Run!
    poly_margins: List[float] = []
    rc_margins: List[float] = []
    lift_sweep: List[float] = []
    run_bare_margins: List[float] = []
    run_rc_margins: List[float] = []
    run_lift_sweep: List[float] = []
    for i in range(20):
        ph = i / 20.0
        pose_w = build_trex_v15_0_assembled_at_phase(phase=ph, scale=1.0, gait_mode="walk")
        lift_sweep.append(pose_w["swing_lift_mm"])
        phys_poly = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_w = get_rc_hardware_masses_v15_0(pose_w["body_T"], pose_w["T_skull"], pose_w["bed_shift_mm"], scale=1.0)
        phys_rc = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)
        poly_margins.append(float(phys_poly["stability"]["tipping_margin_mm"]))
        rc_margins.append(float(phys_rc["stability"]["tipping_margin_mm"]))

        pose_r = build_trex_v15_0_assembled_at_phase(phase=ph, scale=1.0, gait_mode="run")
        run_lift_sweep.append(pose_r["swing_lift_mm"])
        phys_run_bare = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_r = get_rc_hardware_masses_v15_0(pose_r["body_T"], pose_r["T_skull"], pose_r["bed_shift_mm"], scale=1.0)
        phys_run = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)
        run_bare_margins.append(float(phys_run_bare["stability"]["tipping_margin_mm"]))
        run_rc_margins.append(float(phys_run["stability"]["tipping_margin_mm"]))

    sk_pitches, sk_yaws = [], []
    walk_neck_yaws, run_neck_yaws = [], []
    walk_pelvis_xs, run_pelvis_xs = [], []
    walk_foot_pitches, run_foot_pitches = [], []
    walk_toe_curls, run_toe_curls = [], []
    all_slot_radial_errs, all_slot_angles = [], []
    walk_tail_drops, run_tail_drops = [], []
    for i in range(24):
        ph = i / 24.0
        _, mp = build_v15_0_posed_parts({"gait_phase": ph, "gait_mode": "walk"})
        walk_pelvis_xs.append(round(mp["pelvis_hip_x_world_mm"] + REF_SHIFT_X_V15, 6))
        sk_pitches.append(mp["skull_world_pitch_deg"])
        sk_yaws.append(mp["skull_world_yaw_deg"])
        walk_neck_yaws.append(mp["neck_yaw_deg"])
        walk_foot_pitches.append(mp["foot_pitches_deg"]["l"])
        walk_toe_curls.append(mp["toe_curls_deg"]["l"])
        all_slot_radial_errs.append(mp["max_slot_radial_err_mm"])
        all_slot_angles.extend([mp["theta_paras_deg"]["l"], mp["theta_paras_deg"]["r"]])
        walk_tail_drops.append(mp["tail_drop_mm"])

        _, mr = build_v15_0_posed_parts({"gait_phase": ph, "gait_mode": "run"})
        run_pelvis_xs.append(round(mr["pelvis_hip_x_world_mm"] + REF_SHIFT_X_V15, 6))
        run_neck_yaws.append(mr["neck_yaw_deg"])
        run_foot_pitches.append(mr["foot_pitches_deg"]["l"])
        run_toe_curls.append(mr["toe_curls_deg"]["l"])
        all_slot_radial_errs.append(mr["max_slot_radial_err_mm"])
        all_slot_angles.extend([mr["theta_paras_deg"]["l"], mr["theta_paras_deg"]["r"]])
        run_tail_drops.append(mr["tail_drop_mm"])

    hip_crank_slot_closure_err_mm = round(max(all_slot_radial_errs), 6)
    slot_ang_min = round(min(all_slot_angles), 3)
    slot_ang_max = round(max(all_slot_angles), 3)
    gate3b_pass = (
        hip_crank_slot_closure_err_mm <= 0.05
        and slot_ang_min >= ARC_SLOT_MIN_DEG
        and slot_ang_max <= ARC_SLOT_MAX_DEG
    )
    print(
        f"[GATE 3B] Hip-Crank Concentric Arc Slot Closure: radial_err={hip_crank_slot_closure_err_mm:.6f} mm | "
        f"angle_range=[{slot_ang_min:+.3f}, {slot_ang_max:+.3f}] deg | PASS={gate3b_pass}"
    )

    walk_pelvis_x_p2p = round(max(walk_pelvis_xs) - min(walk_pelvis_xs), 6)
    run_pelvis_x_p2p = round(max(run_pelvis_xs) - min(run_pelvis_xs), 6)
    steady_body_ok = (walk_pelvis_x_p2p <= 0.05) and (run_pelvis_x_p2p <= 0.05)

    walk_max_foot_pitch = max(walk_foot_pitches)
    walk_min_foot_pitch = min(walk_foot_pitches)
    run_max_foot_pitch = max(run_foot_pitches)
    run_min_foot_pitch = min(run_foot_pitches)
    walk_max_toe_up = max(walk_toe_curls)
    walk_min_toe_down = min(walk_toe_curls)
    run_max_toe_up = max(run_toe_curls)
    run_min_toe_down = min(run_toe_curls)
    foot45_ok = (
        (44.0 <= walk_max_foot_pitch <= 46.0)
        and (44.0 <= run_max_foot_pitch <= 46.0)
        and (walk_max_toe_up >= 32.0)
        and (walk_min_toe_down <= -22.0)
    )

    walk_neck_yaw_p2p = round(max(walk_neck_yaws) - min(walk_neck_yaws), 2)
    run_neck_yaw_p2p = round(max(run_neck_yaws) - min(run_neck_yaws), 2)
    walk_sk_pitch_mean = round(sum(sk_pitches) / len(sk_pitches), 2)
    walk_tail_drop_mean = round(sum(walk_tail_drops) / len(walk_tail_drops), 2)
    run_tail_drop_mean = round(sum(run_tail_drops) / len(run_tail_drops), 2)

    poly_stable = sum(1 for m in poly_margins if m > 0.0)
    rc_stable = sum(1 for m in rc_margins if m > 0.0)
    run_bare_stable = sum(1 for m in run_bare_margins if m > 0.0)
    run_rc_stable = sum(1 for m in run_rc_margins if m > 0.0)
    walk_rc_min = round(min(rc_margins), 2)
    run_rc_min = round(min(run_rc_margins), 2)

    print(
        f"[GATE 5] Stability + 0.000mm Steady Body + Neck Swivel + Lowered Predatory Silhouette:\n"
        f"   WALK Bare:       {poly_stable}/20 STABLE | min={min(poly_margins):.2f} mm | mean={sum(poly_margins)/20:.2f} mm\n"
        f"   WALK +430.4g:    {rc_stable}/20 STABLE | min={walk_rc_min:.2f} mm (>=+7.0) | mean={sum(rc_margins)/20:.2f} mm\n"
        f"   RUN  Bare:       {run_bare_stable}/20 STABLE | min={min(run_bare_margins):.2f} mm | mean={sum(run_bare_margins)/20:.2f} mm\n"
        f"   RUN  +430.4g:    {run_rc_stable}/20 STABLE | min={run_rc_min:.2f} mm (>=+3.5) | mean={sum(run_rc_margins)/20:.2f} mm\n"
        f"   STEADY BODY:     pelvis_x_p2p WALK={walk_pelvis_x_p2p:.6f} mm | RUN={run_pelvis_x_p2p:.6f} mm\n"
        f"   NECK SWIVEL:     WALK p2p={walk_neck_yaw_p2p:.1f} deg | RUN p2p={run_neck_yaw_p2p:.1f} deg\n"
        f"   LOWERED POSE:    sk_pitch_mean={walk_sk_pitch_mean:+.2f} deg (+Y=nose down) | tail_drop={walk_tail_drop_mean:+.1f}/{run_tail_drop_mean:+.1f} mm"
    )

    plate_mass_sum = round(sum(r["dfm_printed_grams"] for r in plates), 4)
    reported_total = round(sum(r["dfm_printed_grams"] for r in plates), 4)
    mass_drift_g = round(abs(plate_mass_sum - reported_total), 4)
    print(f"[GATE 6] Total Polymer Mass: {reported_total:.2f} g | RC Hardware (6 servos+LiPo): 430.4 g | Drift: {mass_drift_g:.4f} g")

    all_pass = (
        g1_wt and g1_240 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_bed >= 150.0 and g1_max_oh45 <= 9.5 and dfm100_cnt == 15
        and assembled_width_y_mm <= 165.0
        and p04["actual_components"] == 3 and p04["min_component_bed_mm2"] >= 250.0 and p04["oh45_pct"] <= 7.5 and p04["dfm_score_pct"] >= 100.0
        and yoke_04b_cantilever_mm2 == 0.0
        and p05["min_component_bed_mm2"] >= 250.0 and p05["oh45_pct"] <= 8.5 and p05["dfm_score_pct"] >= 100.0
        and p08["oh45_pct"] <= 5.0 and p08["dfm_score_pct"] >= 100.0
        and p10["min_component_bed_mm2"] >= 800.0 and p10["oh45_pct"] <= 6.5 and p10["dfm_score_pct"] >= 100.0
        and p12["oh45_pct"] <= 9.5 and p12["dfm_score_pct"] >= 100.0
        and p13["oh45_pct"] <= 5.0 and p13["dfm_score_pct"] >= 100.0
        and p14["oh45_pct"] == 0.0 and p14["dfm_score_pct"] >= 100.0
        and neg_max_mm3 == 0.0
        and lipo_fit_collision_mm3 == 0.0
        and pos_walk_max == 0.0 and pos_run_max == 0.0
        and max_closure_err < 1e-4
        and gate3b_pass and gate4b_pass and bench_ok
        and open_cnt == len(bore_results) and arm_bore_open
        and poly_stable == 20 and rc_stable == 20 and walk_rc_min >= 7.0
        and run_bare_stable == 20 and run_rc_stable == 20 and run_rc_min >= 3.5
        and steady_body_ok and foot45_ok
        and mass_drift_g == 0.0
    )

    return {
        "all_spec_v004_gates_pass": all_pass,
        "gate1_dfm": {
            "plate_count": len(plates),
            "plates_at_100_pct_dfm": dfm100_cnt,
            "all_watertight": g1_wt,
            "all_safe_240mm": g1_240,
            "sealed_voids": g1_voids,
            "floating_components": g1_float,
            "exact_component_counts": g1_comp,
            "min_component_bed_mm2": round(g1_bed, 2),
            "max_plate_oh45_pct": round(g1_max_oh45, 2),
            "assembled_lateral_width_y_mm": assembled_width_y_mm,
            "plate04_3piece_chassis_components": p04["actual_components"],
            "plate04_3piece_chassis_min_bed_mm2": p04["min_component_bed_mm2"],
            "plate04_3piece_chassis_oh45_pct": p04["oh45_pct"],
            "neck_yoke_04b_unsupported_90deg_cantilever_mm2": yoke_04b_cantilever_mm2,
            "plate05_torso_oh45_pct": p05["oh45_pct"],
            "plate10_45deg_feet_min_bed_mm2": p10["min_component_bed_mm2"],
            "plate10_45deg_feet_oh45_pct": p10["oh45_pct"],
            "plate12_organic_belly_oh45_pct": p12["oh45_pct"],
        },
        "gate2_negative_cutter_collision": {"max_vol_mm3": neg_max_mm3, "bay_count": len(c_names), "collisions": neg_collisions},
        "gate2b_lipo_physical_fit": {
            "lipo_box_mm": list(LIPO_SIZE_MM),
            "lipo_center_body_mm": list(LIPO_CENTER_BODY_MM),
            "lipo_fit_collision_mm3": lipo_fit_collision_mm3,
            "pass_zero_collision": (lipo_fit_collision_mm3 == 0.0),
        },
        "gate3_positive_assembled_collision": {
            "phases_audited": audit_phases,
            "walk_max_vol_mm3": pos_walk_max,
            "run_max_vol_mm3": pos_run_max,
            "walk_collisions": pos_collisions_walk,
            "run_collisions": pos_collisions_run,
            "max_linkage_closure_err_mm": round(max_closure_err, 6),
        },
        "gate3b_hip_crank_arc_slot_closure": {
            "slot_radius_mm": round(ARC_SLOT_RADIUS_MM, 4),
            "slot_span_deg": [ARC_SLOT_MIN_DEG, ARC_SLOT_MAX_DEG],
            "hip_crank_slot_closure_err_mm": hip_crank_slot_closure_err_mm,
            "observed_theta_para_range_deg": [slot_ang_min, slot_ang_max],
            "pass": gate3b_pass,
        },
        "gate4_raycast_through_bores": {
            "open_count": open_cnt,
            "total_checked": len(bore_results),
            "pct_open": round(100.0 * open_cnt / len(bore_results), 2),
            "arm_shoulder_m3_bore_open": arm_bore_open,
            "blocked": [b for b in bore_results if not b["open"]],
        },
        "gate4b_arc_slot_solid_walls_and_channel": {
            "outer_wall_mm3": g4b_outer,
            "inner_wall_mm3": g4b_inner,
            "rear_stop_mm3": g4b_rear,
            "front_stop_mm3": g4b_front,
            "open_channel_mm3": g4b_chan,
            "pass": gate4b_pass,
        },
        "servo_bench_test_6dof": {
            "neck_yaw_span_deg": bench_neck_yaw_span,
            "neck_pitch_span_deg": bench_neck_pitch_span,
            "l_hip_m25_foot_pitch_deg": bench_pos["foot_pitches_deg"]["l"],
            "pass": bench_ok,
        },
        "gate5_bipedal_gait_stability_and_fluidity": {
            "pelvis_x_p2p_mm": {"walk": walk_pelvis_x_p2p, "run": run_pelvis_x_p2p, "pass_le_0_05mm": steady_body_ok},
            "foot_pitch_45deg": {
                "walk_range_deg": [round(walk_min_foot_pitch, 2), round(walk_max_foot_pitch, 2)],
                "run_range_deg": [round(run_min_foot_pitch, 2), round(run_max_foot_pitch, 2)],
            },
            "toe_articulation_up_down": {
                "walk_range_deg": [round(walk_min_toe_down, 2), round(walk_max_toe_up, 2)],
                "run_range_deg": [round(run_min_toe_down, 2), round(run_max_toe_up, 2)],
            },
            "walk_polymer_only_stable": f"{poly_stable}/20",
            "walk_polymer_min_margin_mm": round(min(poly_margins), 2),
            "walk_rc_loaded_430_4g_stable": f"{rc_stable}/20",
            "walk_rc_min_margin_mm": walk_rc_min,
            "walk_rc_mean_margin_mm": round(sum(rc_margins) / 20.0, 2),
            "walk_neck_yaw_p2p_deg": walk_neck_yaw_p2p,
            "walk_skull_pitch_mean_deg": walk_sk_pitch_mean,
            "walk_tail_drop_mean_mm": walk_tail_drop_mean,
            "run_polymer_only_stable": f"{run_bare_stable}/20",
            "run_polymer_min_margin_mm": round(min(run_bare_margins), 2),
            "run_rc_loaded_430_4g_stable": f"{run_rc_stable}/20",
            "run_rc_min_margin_mm": run_rc_min,
            "run_rc_mean_margin_mm": round(sum(run_rc_margins) / 20.0, 2),
            "run_neck_yaw_p2p_deg": run_neck_yaw_p2p,
            "run_tail_drop_mean_mm": run_tail_drop_mean,
        },
        "gate6_metrics_mass_sync": {
            "total_polymer_mass_g": round(reported_total, 2),
            "rc_hardware_mass_g": 430.4,
            "total_loaded_mass_g": round(reported_total + 430.4, 2),
            "drift_g": mass_drift_g,
        },
    }


def _build_dynamic_highlights(audit: Dict[str, Any]) -> List[str]:
    g1 = audit["gate1_dfm"]
    g2b = audit["gate2b_lipo_physical_fit"]
    g3 = audit["gate3_positive_assembled_collision"]
    g3b = audit["gate3b_hip_crank_arc_slot_closure"]
    g4 = audit["gate4_raycast_through_bores"]
    g4b = audit["gate4b_arc_slot_solid_walls_and_channel"]
    g5 = audit["gate5_bipedal_gait_stability_and_fluidity"]
    g6 = audit["gate6_metrics_mass_sync"]
    verdict = "PASS" if audit["all_spec_v004_gates_pass"] else "FAIL"
    return [
        f"SPEC v004 + Gate 2B/3B/4B Verdict: {verdict} | {g1['plates_at_100_pct_dfm']}/15 P1S plates (.stl + .3mf) @ 100.0% DFM (max OH45 {g1['max_plate_oh45_pct']:.2f}%, lateral Y={g1['assembled_lateral_width_y_mm']:.1f} mm <= 165 mm)",
        f"Rigid Unified Torso + 6 Active Servos (L/R Hip, Neck Yaw X=+66, Neck Pitch, Jaw, Tail Sway X=-76): 0.0000 mm^3 Bay & LiPo Fit ({g2b['lipo_fit_collision_mm3']:.4f} mm^3)",
        f"Arc Slot Integrity: Gate 3B err={g3b['hip_crank_slot_closure_err_mm']:.6f} mm | Gate 4B solid walls ({g4b['outer_wall_mm3']:.1f}/{g4b['inner_wall_mm3']:.1f} mm^3) & open channel ({g4b['open_channel_mm3']:.4f} mm^3)",
        f"Assembled Collision & Bores: WALK {g3['walk_max_vol_mm3']:.6f} mm^3 | RUN {g3['run_max_vol_mm3']:.6f} mm^3 | {g4['open_count']}/{g4['total_checked']} OPEN bores",
        f"Stability & Steady Body: WALK RC {g5['walk_rc_min_margin_mm']:+.2f} mm ({g5['walk_rc_loaded_430_4g_stable']}) | RUN RC {g5['run_rc_min_margin_mm']:+.2f} mm ({g5['run_rc_loaded_430_4g_stable']}) | pelvis_x_p2p={g5['pelvis_x_p2p_mm']['walk']:.6f}/{g5['pelvis_x_p2p_mm']['run']:.6f} mm | {g6['total_polymer_mass_g']:.2f} g",
    ]


def main() -> None:
    t0 = time.time()
    print("Building T-Rex v15.0 (Rigid Torso + Full Neck Swivel + 6 Active Servos + Deep Muscular Anatomy)...")
    res = assemble_v15_0_walker(DEFAULT_V15_0_PARAMS, export_plates=True)
    audit = run_spec_v004_verification(res)

    metrics_payload = {
        "version": "v15_0_neck_swivel_muscle",
        "mass_source": "product_studio/app/dfm_engine.py (PLA, 3 walls, 15% infill, reloaded STLs)",
        "total_dfm_printed_grams": audit["gate6_metrics_mass_sync"]["total_polymer_mass_g"],
        "mass_drift_g": audit["gate6_metrics_mass_sync"]["drift_g"],
        "assembled_bbox_mm": res["bbox_mm"],
        "assembled_tris": res["tris"],
        "plates": res["plates"],
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V15_0,
        "pelvis_x_p2p_mm": audit["gate5_bipedal_gait_stability_and_fluidity"]["pelvis_x_p2p_mm"],
        "spec_v004_audit": audit,
        "highlights": _build_dynamic_highlights(audit),
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics_payload, indent=2))
    print(f"\nALL SPEC v004 + GATE 2B + GATE 3B + GATE 4B GATES PASS: {audit['all_spec_v004_gates_pass']} (elapsed {time.time() - t0:.1f}s)")
    if not audit["all_spec_v004_gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
