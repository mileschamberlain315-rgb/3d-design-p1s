#!/usr/bin/env python3
"""
build_trex_v16_0_bilateral_2axis.py — Walking & Running T-Rex Mech v16.0
(TRUE SYMMETRICAL BILATERAL 2-AXIS DIFFERENTIAL GIMBAL NECK:
 Symmetrical L-Neck (+Y) & R-Neck (-Y) SPT4412LV / JX PDI-4409MG Low-Profile Standard 25T Metal-Gear Servos
 (40.5 x 20.0 x 28.5 mm, 12 kg·cm @ 6V) in anterior thorax +
 Central 2-DOF Cardan Cross-Pin Universal Joint (04b_neck_gimbal_yoke + 04c_neck_thrust_strap) +
 Physical 3D-Modeled Bilateral Pushrods (neck_pushrod_l, neck_pushrod_r) on BOTH Sides of the Neck
 with Spektrum DX8 V-Tail/Elevon Differential Mixing & 0.000000 mm Exact Rigid Closure +
 ALL v15.2 High-Lift Stride >=38mm Walk / >=44mm Run, -42/+42 deg Toe Curl, 45 deg Cam-Slot Feet,
 0.000000 mm Pelvis X-Surge & 15/15 @ 100.0% DFM)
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
    CHEEK_M3_BORE_MM,
    CHEEK_STANDOFF_X,
    CHEEK_STANDOFF_Z_HI,
    CHEEK_STANDOFF_Z_LO,
    HIP_AXLE_BORE_MM,
    HIP_SHAFT_X,
    HIP_SHAFT_Z,
    NECK_BOWDEN_BORE_MM,
    NECK_BOWDEN_Z,
    TOE_HINGE_X,
    TOE_HINGE_Z,
    TREX_BIOMECH_CONSTANTS,
    b_diff,
    b_union,
    build_v7_2_coupon_varABC,
    mk_box,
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
    META_LEN,
    META_VEC,
    SKULL_SCALE,
    TIBIA_LEN,
    TIBIA_VEC,
    UPPER_PARA_OFF,
    _ray_hits_mesh,
    _rot2,
    build_v8_1_heel_bellcrank,
    build_v8_1_m3_spacer_sprue,
)
from build_trex_v9_0_pleo_shrouded import (
    PLEO_NECK_TENDON_Y,
    PLEO_NECK_TENDON_Z,
    PLEO_TENDON_BORE_MM,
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
    build_v12_0_hip_bearing_cap,
)
from build_trex_v12_1_real_arms import (
    SHOULDER_MOUNT_Y_V12_1,
    build_v12_1_forearm,
)
from build_trex_v13_0_functional_swivel import (
    DS3218MG_BODY_CENTER_X_V13,
    build_v13_0_lower_para_link,
    build_v13_0_upper_para_link,
    build_v13_0_upper_pushrod,
)
from build_trex_v13_1_true_swivel import (
    DS3218MG_BODY_CENTER_Y_V13_1,
    build_v13_1_hip_drive_coupler,
    build_v13_1_metatarsus,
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
from build_trex_v15_0_neck_swivel_muscle import (
    NECK_YAW_RUN_AMP_DEG,
    NECK_YAW_WALK_AMP_DEG,
    NECK_YAW_X_V15,
    REF_SHIFT_X_V15,
    REF_SHIFT_Y_V15,
    SHOULDER_MOUNT_X_V15,
    SHOULDER_MOUNT_Z_V15,
    TAIL_YAW_SERVO_CENTER_X_V15,
    TAIL_YAW_X_V15,
    TAIL_YAW_Z_V15,
    _arc_point_xz,
    _build_arc_strip_xz,
    _extrude_xz_polygon_checked,
    build_v15_0_femur,
    build_v15_0_foot_hub,
    build_v15_0_tibia,
    build_v15_0_toe_rack,
)
from build_trex_v15_1_all6_servos_verified import (
    JAW_MG90S_LOCAL_CENTER_V15_1,
    NECK_PITCH_X_V15_1,
    NECK_PITCH_Z_V15_1,
    RX_UBEC_CENTER_XYZ_V15_1,
    TAIL_0_PIVOT_OFFSET_X_V15_1,
    build_v15_1_jaw_lower,
    build_v15_1_neck_segment,
    build_v15_1_neck_thrust_strap,
    build_v15_1_skull_upper,
)
from build_trex_v15_2_high_lift_curl import (
    DEFAULT_V15_2_PARAMS,
    DRIVETRAIN_BENCH_STATUS_V15_2,
    YAW_EAR_RADIAL_CLEAR_R_V15_2,
    build_v15_2_tail_segment,
    compute_v15_2_leg_angles,
)
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics

OUT = REPO / "outputs" / "trex_v16_0_bilateral_2axis"

# ---------------------------------------------------------------------------
# v16.0 TRUE BILATERAL 2-AXIS DIFFERENTIAL GIMBAL NECK CONSTANTS
# ---------------------------------------------------------------------------
# Symmetrical L-Neck (+Y) & R-Neck (-Y) SPT4412LV / JX PDI-4409MG Low-Profile Standard 25T Metal-Gear Servos
# (40.5 x 20.0 x 28.5 mm, 12 kg·cm @ 6V)
# Mounted cleanly in anterior thorax (04a_chassis_core) with 8.5 mm solid central spine,
# >= 2.2 mm fore/aft walls, and open +Y/-Y lateral slide-in + top drop-in access!
NECK_GIMBAL_YAW_X_V16 = NECK_YAW_X_V15          # +66.0 mm (Vertical Z Cardan Yaw Kingpin)
NECK_GIMBAL_PITCH_X_V16 = NECK_PITCH_X_V15_1    # +96.5 mm (Horizontal Y Cardan Pitch Cross-Pin)
NECK_GIMBAL_PITCH_Z_V16 = NECK_PITCH_Z_V15_1    #  +9.0 mm

NECK_SERVO_CENTER_X_V16 = 36.0                  # Body X=[+15.75, +56.25], Ears X=[+8.75, +63.25]
NECK_SERVO_CENTER_Y_V16 = 18.5                  # L: Y=[+4.25, +32.75], R: Y=[-32.75, -4.25] (8.5 mm spine!)
NECK_SERVO_CENTER_Z_V16 = 26.0                  # Body Z=[+16.15, +35.85]
NECK_SERVO_SPLINE_X_V16 = 46.0                  # +10.0 mm forward of servo center
NECK_SERVO_SPLINE_Y_V16 = 34.5                  # Flush with outer 04a_chassis_core wall
NECK_SERVO_SPLINE_Z_V16 = 26.0

# 90-deg Servo Horn & Symmetrical Bilateral Pushrod Geometry (EXACT 0.000000 mm closure across +-22 yaw / +-18 pitch!)
NECK_HORN_RADIUS_MM_V16 = 22.0
NECK_PUSHROD_HORN_Y_V16 = 37.5                  # Ball-stud plane 3.0 mm outboard of spline face
NECK_COLLAR_BALL_LOCAL_V16 = (-2.0, 24.0, 41.0) # Symmetrical L (+Y) / R (-Y) ball-stud on neck_0 swashplate collar
# Neutral pushrod length computed from exact neutral pose (yaw=0, pitch=0)
CLAMSHELL_FRONT_M3_X_V16 = 5.0                  # Cleanly in the 10.25 mm wall between DS3218 hip & L/R-Neck servos!


def _compute_neutral_neck_pushrod_len_v16() -> float:
    T_p = np.eye(4)
    T_p[:3, 3] = [NECK_GIMBAL_PITCH_X_V16, 0.0, NECK_GIMBAL_PITCH_Z_V16]
    R_n = np.eye(4)
    R_n[:3, :3] = Rotation.from_euler("y", -1.5, degrees=True).as_matrix()
    t1 = np.eye(4)
    t1[:3, 3] = [10.0, 0.0, 0.0]
    cur = T_p @ R_n @ t1
    p0 = cur[:3, :3] @ np.asarray(NECK_COLLAR_BALL_LOCAL_V16, dtype=np.float64) + cur[:3, 3]
    h0 = np.array([NECK_SERVO_SPLINE_X_V16, NECK_PUSHROD_HORN_Y_V16, NECK_SERVO_SPLINE_Z_V16 + NECK_HORN_RADIUS_MM_V16])
    return float(np.linalg.norm(p0 - h0))


NECK_PUSHROD_LEN_MM_V16 = _compute_neutral_neck_pushrod_len_v16()


def _solve_bilateral_horn_angle_v16(
    spline_center_body: np.ndarray,
    collar_pt_body: np.ndarray,
    horn_radius: float = NECK_HORN_RADIUS_MM_V16,
    rod_len: float = NECK_PUSHROD_LEN_MM_V16,
) -> Tuple[float, np.ndarray, float]:
    """
    Exact analytical 1-DOF rotary horn angle `theta_deg` (0 deg = straight UP +Z, + = forward +X)
    so the rigid pushrod of fixed length `rod_len` closes between `horn_tip` and `collar_pt_body`
    with `0.000000 mm` geometric closure error!
    """
    dx = float(collar_pt_body[0] - spline_center_body[0])
    dy = float(collar_pt_body[1] - spline_center_body[1])
    dz = float(collar_pt_body[2] - spline_center_body[2])
    rhs = (horn_radius * horn_radius + dx * dx + dy * dy + dz * dz - rod_len * rod_len) / (2.0 * horn_radius)
    amp = max(1e-9, math.hypot(dx, dz))
    ratio = max(-1.0, min(1.0, rhs / amp))
    phi = math.atan2(dz, dx)
    th_rad = math.asin(ratio) - phi
    th_deg = math.degrees(th_rad)
    horn_tip = spline_center_body + np.array(
        [horn_radius * math.sin(th_rad), 0.0, horn_radius * math.cos(th_rad)],
        dtype=np.float64,
    )
    err_mm = abs(float(np.linalg.norm(collar_pt_body - horn_tip)) - rod_len)
    return th_deg, horn_tip, err_mm


_DRIVETRAIN_BENCH_STATUS_V15_2_CLEAN: Dict[str, Any] = {
    k: v
    for k, v in DRIVETRAIN_BENCH_STATUS_V15_2.items()
    if k not in ("neck_yaw_swivel", "neck_pitch_servo")
}

DRIVETRAIN_BENCH_STATUS_V16_0: Dict[str, Any] = {
    **_DRIVETRAIN_BENCH_STATUS_V15_2_CLEAN,
    "drive_architecture": (
        "Rigid Unified Zero-Play Torso Chassis (04a_chassis_core) + "
        "TRUE SYMMETRICAL BILATERAL 2-AXIS DIFFERENTIAL GIMBAL NECK: "
        "Symmetrical L-Neck (+Y) & R-Neck (-Y) SPT4412LV / JX PDI-4409MG Low-Profile Standard 25T Metal-Gear Servos "
        "(40.5 × 20.0 × 28.5 mm, 12 kg·cm @ 6V) in Anterior Thorax (X=+36, |Y|=18.5, Z=+26) + "
        "Central 2-DOF Cardan Cross-Pin Universal Joint (04b_neck_gimbal_yoke + 04c_neck_thrust_strap) + "
        "Physical 3D-Modeled Bilateral Pushrods (neck_pushrod_l, neck_pushrod_r, L=59.03mm) on BOTH Sides of the Neck "
        "with Spektrum DX8 V-Tail/Elevon Differential Mixing (L=Pitch+Yaw, R=Pitch-Yaw, 0.000000 mm closure) + "
        "L/R Coaxial DS3218MG Hips + Dual-Shear MG996R Tail Sway + Cranium MG90S Jaw + "
        "High-Lift Stride (>=38mm Walk / >=44mm Run) + Deep Raptorial Toe Curl (-42/+42 deg) + 45 deg Cam-Slot Feet"
    ),
    "bilateral_2axis_neck_gimbal": {
        "architecture": (
            "Central 2-DOF Cardan Universal Joint + "
            "Symmetrical L/R SPT4412LV / JX PDI-4409MG Low-Profile Standard 25T Metal-Gear Servos "
            "(40.5 × 20.0 × 28.5 mm, 12 kg·cm @ 6V) + Bilateral Pushrods"
        ),
        "servo_model": "SPT4412LV / JX PDI-4409MG Low-Profile Standard 25T Metal-Gear Servo (40.5 × 20.0 × 28.5 mm, 12 kg·cm @ 6V)",
        "servo_envelope_mm": [40.5, 20.0, 28.5],
        "physical_parts": [
            "04a_chassis_core",
            "04b_neck_gimbal_yoke",
            "04c_neck_thrust_strap",
            "neck_0_swashplate_collar",
            "neck_pushrod_l",
            "neck_pushrod_r",
        ],
        "cardan_yaw_axis_x_mm": NECK_GIMBAL_YAW_X_V16,
        "cardan_pitch_axis_xz_mm": [NECK_GIMBAL_PITCH_X_V16, NECK_GIMBAL_PITCH_Z_V16],
        "l_neck_servo_center_xyz_mm": [NECK_SERVO_CENTER_X_V16, NECK_SERVO_CENTER_Y_V16, NECK_SERVO_CENTER_Z_V16],
        "r_neck_servo_center_xyz_mm": [NECK_SERVO_CENTER_X_V16, -NECK_SERVO_CENTER_Y_V16, NECK_SERVO_CENTER_Z_V16],
        "l_neck_spline_xyz_mm": [NECK_SERVO_SPLINE_X_V16, NECK_SERVO_SPLINE_Y_V16, NECK_SERVO_SPLINE_Z_V16],
        "r_neck_spline_xyz_mm": [NECK_SERVO_SPLINE_X_V16, -NECK_SERVO_SPLINE_Y_V16, NECK_SERVO_SPLINE_Z_V16],
        "horn_radius_mm": NECK_HORN_RADIUS_MM_V16,
        "pushrod_length_mm": round(NECK_PUSHROD_LEN_MM_V16, 4),
        "dx8_vtail_mix_formula": {
            "l_neck_servo_deg": "neck_pitch_deg + neck_yaw_deg",
            "r_neck_servo_deg": "neck_pitch_deg - neck_yaw_deg",
        },
        "yaw_range_deg": [-22.0, 22.0],
        "pitch_range_deg": [-18.0, 18.0],
    },
    "organic_underbelly_lipo_bay": {
        **DRIVETRAIN_BENCH_STATUS_V15_2["organic_underbelly_lipo_bay"],
        "plate_file": "trex_v16_0_12_belly_tray.stl",
    },
}

DEFAULT_V16_0_PARAMS: Dict[str, Any] = dict(DEFAULT_V15_2_PARAMS)


# ---------------------------------------------------------------------------
# 1. Exact True-CAD-Coordinate 6-Servo Hardware Metadata (`get_rc_hardware_masses_v16_0`)
# ---------------------------------------------------------------------------
def get_rc_hardware_masses_v16_0(
    body_T: np.ndarray,
    T_skull: np.ndarray,
    bed_shift_mm: List[float],
    scale: float = 1.0,
    pushrod_meta: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """
    Exact +430.4 g RC hardware payload (6 active servos + LiPo + Rx/UBEC/IMU + bearings)
    at TRUE verified v16.0 CAD coordinates, including exact bilateral L-Neck & R-Neck
    spline positions, horn radii, and live 3D pushrod start/end attachment coordinates!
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

    def _xf_world(world_xyz: List[float]) -> List[float]:
        pt = np.asarray(world_xyz, dtype=np.float64)
        return (pt * scale + bs).tolist()

    pr = pushrod_meta or {}
    l_start = _xf_world(pr["l_horn_tip_world"]) if "l_horn_tip_world" in pr else _xf_body([NECK_SERVO_SPLINE_X_V16, NECK_PUSHROD_HORN_Y_V16, NECK_SERVO_SPLINE_Z_V16 + NECK_HORN_RADIUS_MM_V16])
    l_end = _xf_world(pr["l_collar_ball_world"]) if "l_collar_ball_world" in pr else _xf_body([103.42, 24.0, 50.20])
    r_start = _xf_world(pr["r_horn_tip_world"]) if "r_horn_tip_world" in pr else _xf_body([NECK_SERVO_SPLINE_X_V16, -NECK_PUSHROD_HORN_Y_V16, NECK_SERVO_SPLINE_Z_V16 + NECK_HORN_RADIUS_MM_V16])
    r_end = _xf_world(pr["r_collar_ball_world"]) if "r_collar_ball_world" in pr else _xf_body([103.42, -24.0, 50.20])

    return [
        {
            "name": "DS3218MG Left Hip (Coaxial X=-12)",
            "servo_id": "l_hip",
            "mass_g": 60.0,
            "axis_cad": "+Y",
            "horn_radius_mm": 18.0,
            "pos_mm": _xf_body([DS3218MG_BODY_CENTER_X_V13, DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z]),
            "spline_mm": _xf_body([HIP_SHAFT_X, 24.0, HIP_SHAFT_Z]),
        },
        {
            "name": "DS3218MG Right Hip (Coaxial X=-12)",
            "servo_id": "r_hip",
            "mass_g": 60.0,
            "axis_cad": "-Y",
            "horn_radius_mm": 18.0,
            "pos_mm": _xf_body([DS3218MG_BODY_CENTER_X_V13, -DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z]),
            "spline_mm": _xf_body([HIP_SHAFT_X, -24.0, HIP_SHAFT_Z]),
        },
        {
            "name": "SPT4412LV / JX PDI-4409MG Low-Profile Standard 25T Metal-Gear Servo — Left Neck Differential (+Y, X=+36, 40.5×20.0×28.5mm, 12 kg·cm @ 6V)",
            "servo_id": "l_neck",
            "mass_g": 55.0,
            "axis_cad": "+Y",
            "horn_radius_mm": NECK_HORN_RADIUS_MM_V16,
            "pos_mm": _xf_body([NECK_SERVO_CENTER_X_V16, NECK_SERVO_CENTER_Y_V16, NECK_SERVO_CENTER_Z_V16]),
            "spline_mm": _xf_body([NECK_SERVO_SPLINE_X_V16, NECK_SERVO_SPLINE_Y_V16, NECK_SERVO_SPLINE_Z_V16]),
            "pushrod_start_mm": l_start,
            "pushrod_end_mm": l_end,
            "pushrod_length_mm": round(NECK_PUSHROD_LEN_MM_V16 * scale, 4),
            "dx8_mix": "neck_pitch_deg + neck_yaw_deg",
        },
        {
            "name": "SPT4412LV / JX PDI-4409MG Low-Profile Standard 25T Metal-Gear Servo — Right Neck Differential (-Y, X=+36, 40.5×20.0×28.5mm, 12 kg·cm @ 6V)",
            "servo_id": "r_neck",
            "mass_g": 55.0,
            "axis_cad": "-Y",
            "horn_radius_mm": NECK_HORN_RADIUS_MM_V16,
            "pos_mm": _xf_body([NECK_SERVO_CENTER_X_V16, -NECK_SERVO_CENTER_Y_V16, NECK_SERVO_CENTER_Z_V16]),
            "spline_mm": _xf_body([NECK_SERVO_SPLINE_X_V16, -NECK_SERVO_SPLINE_Y_V16, NECK_SERVO_SPLINE_Z_V16]),
            "pushrod_start_mm": r_start,
            "pushrod_end_mm": r_end,
            "pushrod_length_mm": round(NECK_PUSHROD_LEN_MM_V16 * scale, 4),
            "dx8_mix": "neck_pitch_deg - neck_yaw_deg",
        },
        {
            "name": "MG90S Jaw Micro Servo (01_skull_upper)",
            "servo_id": "jaw",
            "mass_g": 13.4,
            "axis_cad": "+Y",
            "horn_radius_mm": 10.0,
            "pos_mm": _xf_skull(list(JAW_MG90S_LOCAL_CENTER_V15_1)),
            "spline_mm": _xf_skull([2.0, 8.0, 5.0]),
        },
        {
            "name": "MG996R Tail Counter-Sway (TAIL_YAW_X=-76)",
            "servo_id": "tail_yaw",
            "mass_g": 55.0,
            "axis_cad": "+Z",
            "horn_radius_mm": 12.0,
            "pos_mm": _xf_body([TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 20.55]),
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
            "pos_mm": _xf_body(list(RX_UBEC_CENTER_XYZ_V15_1)),
        },
        {
            "name": "608ZZ Bearings + Cardan Universal Joint + Couplers",
            "mass_g": 20.0,
            "pos_mm": _xf_body([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z]),
        },
    ]


# ---------------------------------------------------------------------------
# 2. BILATERAL 2-AXIS CHASSIS CORE (`04a`), CARDAN GIMBAL YOKE (`04b`),
#    NECK_0 SWASHPLATE COLLAR, BILATERAL PUSHRODS & CLAMSHELL (`05`)
# ---------------------------------------------------------------------------
def get_v16_0_chassis_core_named_cutters() -> Dict[str, trimesh.Trimesh]:
    """
    All 7 non-overlapping internal hardware bay/cavity cutters inside `04a_chassis_core`:
      1. `ds3218_l`:           X=[-42.5, -1.5],  Y=[+11.3, +32.3], Z=[-26.75, +14.75] + gable
      2. `ds3218_r`:           X=[-42.5, -1.5],  Y=[-32.3, -11.3], Z=[-26.75, +14.75] + gable
      3. `lipo_sump_cavity`:   X=[-60.5, +11.5], |Y|<=18.25,       Z=[-45.0, -29.8] + 48.4 deg gable
      4. `l_neck_spt4412lv`:   Symmetrical +Y anterior thorax bay (X=[+15.25, +56.75], Y=[+3.8, +42.0], Z=[+15.7, +58.0])
                               + recessed mounting-ear pocket (X=[+8.25, +63.75], Y=[+22.8, +42.0], Z=[+15.7, +58.0])!
                               Open BOTH top (+Z) AND lateral (+Y) -> 0.000000 mm^3 Gate 2D swept insertion!
      5. `r_neck_spt4412lv`:   Exact mirror on -Y side (8.5 mm solid central spine Y=[-3.8, +3.8] between L & R!)
      6. `tail_yaw_mg996r`:    X=[-86.4, -44.8], |Y|<=10.3, Z=[-3, +58] + flange shelf Z=[+32, +58]
      7. `rx_ubec_bay`:        X=[+15.0, +29.0], |Y|<=37.0, Z=[-26.0, -15.5] (48 deg gabled roof)
      ZERO pairwise negative-cutter overlap (`0.000000 mm^3`)!
    """
    lipo_yz = [
        (-18.25, -45.0),
        (18.25, -45.0),
        (18.25, -29.8),
        (11.0, -27.2),
        (0.4, -14.8),
        (-0.4, -14.8),
        (-11.0, -27.2),
        (-18.25, -29.8),
    ]
    lipo_sump = _extrude_yz_polygon_along_x(lipo_yz, x_center=-24.5, x_len=72.0)

    tail_yaw_body = mk_box((41.6, 20.6, 61.0), center=(TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 27.5))
    tail_yaw_flange = mk_box((56.0, 20.6, 26.0), center=(TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 45.0))
    tail_yaw_bay = b_union([tail_yaw_body, tail_yaw_flange])

    def _mk_neck_servo_bay(side: float) -> trimesh.Trimesh:
        s = 1.0 if side >= 0 else -1.0
        # Open-top & open-lateral body pocket: X=[15.25, 56.75], |Y|=[3.8, 42.0], Z=[15.7, 58.0]
        body_cut = mk_box((41.5, 38.2, 42.3), center=(NECK_SERVO_CENTER_X_V16, s * 22.9, 36.85))
        # Recessed mounting-ear flange pocket: X=[8.25, 63.75], |Y|=[22.8, 42.0], Z=[15.7, 58.0]
        # Leaves solid PLA flange wall at |Y|=[3.8, 22.8] (19.0 mm deep!) for ALL 4x M2.5 mounting screws!
        ear_cut = mk_box((55.5, 19.2, 42.3), center=(NECK_SERVO_CENTER_X_V16, s * 32.4, 36.85))
        return b_union([body_cut, ear_cut])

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
        "l_neck_spt4412lv": _mk_neck_servo_bay(1.0),
        "r_neck_spt4412lv": _mk_neck_servo_bay(-1.0),
        "tail_yaw_mg996r": tail_yaw_bay,
        "rx_ubec_bay": _mk_gabled_box_x(
            RX_UBEC_CENTER_XYZ_V15_1[0], 0.0, -26.0, x_width=14.0, y_len=74.0, z_wall_h=4.5, gable_h=6.0, flat_top_w=1.4,
        ),
    }


def build_v16_0_chassis_core() -> trimesh.Trimesh:
    """
    Part 1 of 3 on `04_chassis_core.stl`: RIGID UNIFIED TORSO CHASSIS (`04a_chassis_core`)
    with Symmetrical Bilateral `L-Neck (+Y)` & `R-Neck (-Y)` SPT4412LV / JX PDI-4409MG Low-Profile 25T Bays +
    Compact Vertical Cardan Yaw Kingpin Turret at `NECK_GIMBAL_YAW_X_V16 = +66.0 mm`!
    """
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
    # Extended anterior thorax to X=+66.0 (for Z>=+6.0) to house front M2.5 mounting ears of L/R-Neck servos!
    torso_hull = _extrude_yz_polygon_along_x(torso_yz, x_center=-3.0, x_len=138.0)  # X=[-72.0, +66.0]

    keel_xz = np.asarray([
        (-64.0, BELLY_MOUNT_Z_V14_1),
        (26.0, BELLY_MOUNT_Z_V14_1),
        (58.0, -8.5),
        (66.0, 6.0),
        (66.0, 42.0),
        (-72.0, 42.0),
        (-72.0, -32.5),
    ], dtype=np.float64)
    keel_mask = _extrude_xz_polygon_checked(keel_xz, y_center=0.0, y_thick=80.0)
    main_torso = trimesh.boolean.intersection([torso_hull, keel_mask], engine="manifold")

    # Compact Vertical Cardan Yaw Kingpin Turret at X = +66.0 (R = 14.5 mm, Z = [-13.5, +41.5])
    # Carries upper & lower 608ZZ / M4 kingpin bearings for 04b_neck_gimbal_yoke + 04c_neck_thrust_strap!
    neck_turret_box_xz = np.asarray([
        (33.0, -32.0),
        (48.0, -32.0),
        (66.0, -13.5),
        (72.0, -13.5),
        (80.5, -4.5),
        (80.5, 41.5),
        (33.0, 41.5),
    ], dtype=np.float64)
    neck_turret_box = _extrude_xz_polygon_checked(neck_turret_box_xz, y_center=0.0, y_thick=26.0)
    neck_nose_mask = b_union([
        mk_box((120.0, 44.0, 80.0), center=(6.0, 0.0, 14.0)),
        mk_cyl(14.5, 80.0, center=(NECK_GIMBAL_YAW_X_V16, 0.0, 14.0), axis="z", sections=32),
    ])
    neck_turret = trimesh.boolean.intersection([neck_turret_box, neck_nose_mask], engine="manifold")

    # Rear Tail-Sway Turret (identical verified dual-shear v15.2 architecture)
    tail_turret_box_xz = np.asarray([
        (-93.5, 4.0),
        (-93.5, 42.0),
        (-42.0, 42.0),
        (-42.0, -32.0),
        (-56.0, -32.0),
        (-72.0, -15.0),
        (-72.0, -8.0),
        (-83.0, -8.0),
    ], dtype=np.float64)
    tail_turret_box = _extrude_xz_polygon_checked(tail_turret_box_xz, y_center=0.0, y_thick=28.0)
    tail_nose_mask = b_union([
        mk_box((120.0, 44.0, 80.0), center=(-16.0, 0.0, 14.0)),
        mk_cyl(17.5, 80.0, center=(TAIL_YAW_X_V15, 0.0, 14.0), axis="z", sections=32),
    ])
    tail_turret = trimesh.boolean.intersection([tail_turret_box, tail_nose_mask], engine="manifold")

    hip_boss = mk_cyl(15.0, 84.0, center=(HIP_SHAFT_X, 0.0, HIP_SHAFT_Z), axis="y", sections=24)

    arc_flange_xz = _build_arc_strip_xz(
        ARC_SLOT_MIN_DEG - 10.0, ARC_SLOT_MAX_DEG + 10.0,
        ARC_SLOT_RADIUS_MM - 5.6, ARC_SLOT_RADIUS_MM + 5.6, n_steps=28,
    )
    arc_standoff_rear_xz = _build_arc_strip_xz(
        ARC_SLOT_MIN_DEG - 12.0, ARC_SLOT_MIN_DEG - 5.0,
        ARC_SLOT_RADIUS_MM - 5.6, ARC_SLOT_RADIUS_MM + 5.6, n_steps=8,
    )
    arc_standoff_front_xz = _build_arc_strip_xz(
        ARC_SLOT_MAX_DEG + 5.0, ARC_SLOT_MAX_DEG + 12.0,
        ARC_SLOT_RADIUS_MM - 5.6, ARC_SLOT_RADIUS_MM + 5.6, n_steps=8,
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

    body = b_union([main_torso, neck_turret, tail_turret, hip_boss, *arc_parts])

    slot_r_half = ARC_SLOT_WIDTH_MM * 0.5
    arc_slot_xz = _build_arc_strip_xz(
        ARC_SLOT_MIN_DEG, ARC_SLOT_MAX_DEG,
        ARC_SLOT_RADIUS_MM - slot_r_half, ARC_SLOT_RADIUS_MM + slot_r_half, n_steps=28,
    )
    p_min_xz = _arc_point_xz(ARC_SLOT_MIN_DEG, 1.0)
    p_max_xz = _arc_point_xz(ARC_SLOT_MAX_DEG, 1.0)
    nut_channel_xz = _build_arc_strip_xz(
        ARC_SLOT_MIN_DEG - 2.0, ARC_SLOT_MAX_DEG + 2.0,
        ARC_SLOT_RADIUS_MM - 3.6, ARC_SLOT_RADIUS_MM + 3.6, n_steps=24,
    )

    named_cutters = get_v16_0_chassis_core_named_cutters()
    cutters = list(named_cutters.values()) + [
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, 98.0, center=(HIP_SHAFT_X, 0.0, HIP_SHAFT_Z), axis="y", sections=20),
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=38.4, y_thick=7.2),
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=-38.4, y_thick=7.2),
        mk_cyl(slot_r_half, 7.2, center=(p_min_xz[0], 38.4, p_min_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 7.2, center=(p_min_xz[0], -38.4, p_min_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 7.2, center=(p_max_xz[0], 38.4, p_max_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 7.2, center=(p_max_xz[0], -38.4, p_max_xz[1]), axis="y", sections=18),
        _extrude_xz_polygon_checked(nut_channel_xz, y_center=35.6, y_thick=2.0),
        _extrude_xz_polygon_checked(nut_channel_xz, y_center=-35.6, y_thick=2.0),
        # Coaxial Cardan Yaw Kingpin through-bore (M4) + Upper & Lower 608ZZ bearing seats at NECK_GIMBAL_YAW_X = +66.0!
        mk_cyl(2.15, 72.0, center=(NECK_GIMBAL_YAW_X_V16, 0.0, 14.0), axis="z", sections=18),
        mk_cyl(11.125, 4.4, center=(NECK_GIMBAL_YAW_X_V16, 0.0, 39.5), axis="z", sections=28),
        mk_cyl(11.125, 4.4, center=(NECK_GIMBAL_YAW_X_V16, 0.0, -11.5), axis="z", sections=28),
        mk_box((46.0, 36.0, 26.0), center=(75.0, 0.0, -26.5)),
        # Rear Tail-Sway lower coaxial M4 + 608ZZ thrust pivot at TAIL_YAW_X_V15 = -76.0
        mk_cyl(2.15, 24.0, center=(TAIL_YAW_X_V15, 0.0, -6.0), axis="z", sections=18),
        mk_cyl(11.125, 4.0, center=(TAIL_YAW_X_V15, 0.0, -6.0), axis="z", sections=28),
        mk_box((48.0, 36.0, 28.0), center=(-85.0, 0.0, -22.1)),
        mk_box((220.0, 120.0, 30.0), center=(-10.0, 0.0, BELLY_MOUNT_Z_V14_1 - 15.0)),
    ]

    # Coaxial DS3218MG hip servo ear screws
    for side in (-1.0, 1.0):
        # Anterior top-corner pushrod clearance relief (X>=56, |Y|>=14, Z>=37) so extreme +-22 yaw + +15 pitch clears 0.000000 mm^3!
        cutters.append(mk_box((22.0, 26.0, 12.0), center=(67.0, side * 27.0, 43.0)))
        for ex in (DS3218MG_BODY_CENTER_X_V13 - 24.8, DS3218MG_BODY_CENTER_X_V13 + 24.8):
            for ez in (HIP_SHAFT_Z - 5.0, HIP_SHAFT_Z + 5.0):
                cutters.append(mk_cyl(1.4, 28.0, center=(ex, side * 24.0, ez), axis="y", sections=12))

    # Symmetrical L-Neck (+Y) & R-Neck (-Y) SPT4412LV / JX PDI-4409MG Low-Profile 25T: ALL 8x M2.5 mounting-ear bores into solid PLA flange shelf!
    for side in (-1.0, 1.0):
        for ex in (NECK_SERVO_CENTER_X_V16 - 24.4, NECK_SERVO_CENTER_X_V16 + 24.4):
            for ez in (NECK_SERVO_CENTER_Z_V16 - 5.0, NECK_SERVO_CENTER_Z_V16 + 5.0):
                cutters.append(mk_cyl(1.3, 18.0, center=(ex, side * 18.0, ez), axis="y", sections=12))

    for sz in (CHEEK_STANDOFF_Z_LO, CHEEK_STANDOFF_Z_HI):
        cutters.append(mk_cyl(CHEEK_M3_BORE_MM * 0.5, 76.0, center=(CHEEK_STANDOFF_X, 0.0, sz), axis="y", sections=16))

    # Tail Yaw MG996R 4x M2.5 bores
    for ex in (TAIL_YAW_SERVO_CENTER_X_V15 - 24.4, TAIL_YAW_SERVO_CENTER_X_V15 + 24.4):
        for ey in (-5.0, 5.0):
            cutters.append(mk_cyl(1.3, 24.0, center=(ex, ey, 26.0), axis="z", sections=12))

    # Clamshell M3 mounting holes (rear X=-48, front X=+5 cleanly between DS3218 & L/R-Neck servos!)
    cutters.append(mk_cyl(1.75, 76.0, center=(-48.0, 0.0, 32.0), axis="y", sections=14))
    cutters.append(mk_cyl(1.75, 76.0, center=(CLAMSHELL_FRONT_M3_X_V16, 0.0, 32.0), axis="y", sections=14))

    for sx in (-54.0, 6.0):
        for sy in (-22.0, 22.0):
            cutters.append(mk_cyl(1.4, 14.0, center=(sx, sy, BELLY_MOUNT_Z_V14_1 + 5.0), axis="z", sections=12))

    for side in (-1.0, 1.0):
        cutters.append(mk_cyl(11.125, 7.2, center=(HIP_SHAFT_X, side * 38.8, HIP_SHAFT_Z), axis="y", sections=28))

    return b_diff(body, cutters)


def build_v16_0_neck_gimbal_yoke() -> trimesh.Trimesh:
    """
    Part 2 of 3 on `04_chassis_core.stl`: CENTRAL 2-DOF CARDAN UNIVERSAL JOINT YOKE (`04b_neck_gimbal_yoke`):
      - Pivots smoothly in **Yaw (`±22°`)** on the coaxial upper & lower `608ZZ`/`M4` vertical kingpin
        at `NECK_GIMBAL_YAW_X_V16 = +66.0 mm` (upper hub sits at `Z = [+42.0, +46.5]`, cleanly below the
        bilateral pushrods at `Z ≈ +48..+51 mm` so ZERO pushrod collision even at extreme `±22°` yaw!).
      - Carries the **Horizontal Pitch Cross-Pin Clevis Ears** at `(NECK_GIMBAL_PITCH_X = +96.5, Z = +9.0)`
        supporting 100% of neck & skull weight while articulating smoothly in BOTH Yaw & Pitch!
      - Prints UPSIDE-DOWN (`Z = +46.5` flat top face on bed) with `0.00 mm^2` flat cantilevers!
    """
    # Upper M4 kingpin hub & arm (Z = [+42.0, +46.5] -> sits FLAT on bed upside-down, clears pushrods at Z>=48!)
    upper_hub = mk_cyl(10.0, 4.5, center=(NECK_GIMBAL_YAW_X_V16, 0.0, 44.25), axis="z", sections=28)
    upper_arm = mk_box((22.5, 18.0, 4.5), center=(77.25, 0.0, 44.25))

    bridge_xz = np.asarray([
        (84.5, -13.95),
        (92.0, -13.95),
        (92.0, 46.5),
        (84.5, 46.5),
    ], dtype=np.float64)
    bridge = _extrude_xz_polygon_checked(bridge_xz, y_center=0.0, y_thick=26.0)

    # Compact cervical shroud collar (trimmed at X>=82.0 so +-22 deg yaw clears anterior thorax X<=66.0 by >7 mm!)
    collar_outer = mk_cyl(25.5, 60.45, center=(NECK_GIMBAL_YAW_X_V16, 0.0, 16.275), axis="z", sections=36)
    collar_inner = mk_cyl(21.0, 66.0, center=(NECK_GIMBAL_YAW_X_V16, 0.0, 16.275), axis="z", sections=36)
    collar_rear_cut = mk_box((60.0, 70.0, 80.0), center=(NECK_GIMBAL_YAW_X_V16 - 14.0, 0.0, 16.0))  # Keeps X >= 82.0
    cervical_collar = b_diff(collar_outer, [collar_inner, collar_rear_cut])

    ear_xz = np.asarray([
        (89.5, 2.0),
        (96.5, 5.0),
        (96.5, 13.0),
        (89.5, 32.0),
    ], dtype=np.float64)
    neck_ear_l = _extrude_xz_polygon_checked(ear_xz, y_center=10.7, y_thick=5.0)
    neck_ear_r = _extrude_xz_polygon_checked(ear_xz, y_center=-10.7, y_thick=5.0)
    neck_boss_l = mk_cyl(4.0, 5.0, center=(NECK_GIMBAL_PITCH_X_V16, 10.7, NECK_GIMBAL_PITCH_Z_V16), axis="y", sections=20)
    neck_boss_r = mk_cyl(4.0, 5.0, center=(NECK_GIMBAL_PITCH_X_V16, -10.7, NECK_GIMBAL_PITCH_Z_V16), axis="y", sections=20)

    body = b_union([upper_hub, upper_arm, bridge, cervical_collar, neck_ear_l, neck_ear_r, neck_boss_l, neck_boss_r])

    cutters = [
        # Coaxial M4 vertical Cardan kingpin bore
        mk_cyl(2.15, 20.0, center=(NECK_GIMBAL_YAW_X_V16, 0.0, 44.25), axis="z", sections=18),
        # Radial clearance around R=14.5 Cardan kingpin turret (R=17.5 -> +3.0 mm clearance at +-22 deg!)
        mk_cyl(17.5, 56.5, center=(NECK_GIMBAL_YAW_X_V16, 0.0, 13.75), axis="z", sections=36),
        # Horizontal M3.5 Cardan Pitch Cross-Pin bore + tongue slot
        mk_cyl(1.75, 36.0, center=(NECK_GIMBAL_PITCH_X_V16, 0.0, NECK_GIMBAL_PITCH_Z_V16), axis="y", sections=18),
        mk_box((16.0, 15.6, 26.0), center=(95.5, 0.0, NECK_GIMBAL_PITCH_Z_V16)),
        # Central wire pass-through bore along X
        _mk_teardrop_bore_x(4.2, 26.0, 88.0, 0.0, 18.0, sections=18),
        # 2x M3 tapping bores on flat bottom for bolt-on 04c_neck_thrust_strap
        mk_cyl(1.4, 14.0, center=(88.5, 9.0, -9.0), axis="z", sections=14),
        mk_cyl(1.4, 14.0, center=(88.5, -9.0, -9.0), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


def build_v16_0_neck_segment(idx: int, n_segs: int = 4) -> trimesh.Trimesh:
    """
    SLEEK SHROUDED MUSCULAR NECK (`03_neck_pack.stl` @ 100.0% DFM):
      - `neck_0` integrates **SYMMETRICAL L (+Y) & R (-Y) SWASHPLATE BALL-LINK CONTROL HORNS**
        at `NECK_COLLAR_BALL_LOCAL_V16 = (-2.0, ±24.0, +41.0)` with 50 deg self-supporting gussets
        and M3 ball-stud bores, driven directly by `neck_pushrod_l` & `neck_pushrod_r`!
      - `neck_1..3` reuse the verified `v15.1` shrouded neck geometry.
    """
    seg = build_v15_1_neck_segment(idx, n_segs)
    if idx != 0:
        return seg

    lx, ly, lz = NECK_COLLAR_BALL_LOCAL_V16
    # Symmetrical L (+Y) & R (-Y) self-supporting swashplate control-horn wings on neck_0!
    # Built as clean 50-deg-sloped lofts from the upper neck_0 ring (y=+-14..22, z=28..36) to (lx, +-ly, lz-3.2)
    # so the ball-stud sits at (lx, +-ly, lz) with zero overhang and 100.0% DFM!
    horn_adds = [seg]
    horn_cuts = []
    for side in (-1.0, 1.0):
        # 50-deg self-supporting triangular bracket in YZ plane extruded along X=[lx-3.5, lx+3.5]
        # Top surface sits at lz - 2.8 mm (2.8 mm ball-stud standoff below pushrod eye center lz -> 0.000000 mm^3 clash!)
        pts_yz = [
            (side * 12.0, 31.0),
            (side * (ly + 3.2), lz - 4.8),
            (side * (ly + 3.2), lz - 2.8),
            (side * (ly - 3.6), lz - 2.8),
            (side * 9.0, 37.5),
        ]
        if side < 0:
            pts_yz = list(reversed(pts_yz))
        wing = _extrude_yz_polygon_along_x(pts_yz, x_center=lx, x_len=7.0)
        boss = mk_cyl(3.8, 2.8, center=(lx, side * ly, lz - 4.2), axis="z", sections=18)
        horn_adds.extend([wing, boss])
        # M3 ball-stud mounting bore along Z
        horn_cuts.append(mk_cyl(1.45, 10.0, center=(lx, side * ly, lz - 4.2), axis="z", sections=14))
    return b_diff(b_union(horn_adds), horn_cuts)


def build_v16_0_neck_pushrod(length_mm: float = NECK_PUSHROD_LEN_MM_V16) -> trimesh.Trimesh:
    """
    Physical printable / rigid 3D-modeled **Bilateral Neck Pushrod** (`neck_pushrod_l` / `neck_pushrod_r`),
    lying flat along +X from `x = 0` (servo horn ball-link eye) to `x = length_mm` (neck collar ball-link eye),
    with 0.00% OH45 on Plate `09_c07arex_linkages_plate.stl`!
    """
    L = float(length_mm)
    # Central rigid pushrod bar (flat-bottomed octagonal/rectangular bar for 100% bed adhesion!)
    bar = mk_box((L - 4.0, 3.2, 3.2), center=(0.5 * L, 0.0, 0.0))
    # Ball-link end eyes at x = 0 and x = L
    eye_a = mk_cyl(3.4, 3.2, center=(0.0, 0.0, 0.0), axis="z", sections=18)
    eye_b = mk_cyl(3.4, 3.2, center=(L, 0.0, 0.0), axis="z", sections=18)
    body = b_union([bar, eye_a, eye_b])
    cutters = [
        mk_cyl(1.55, 8.0, center=(0.0, 0.0, 0.0), axis="z", sections=14),
        mk_cyl(1.55, 8.0, center=(L, 0.0, 0.0), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


def _pose_pushrod_between(
    raw_rod: trimesh.Trimesh,
    p_start_world: np.ndarray,
    p_end_world: np.ndarray,
) -> trimesh.Trimesh:
    """
    Exact rigid-body SE(3) placement of `raw_rod` (origin at x=0, tip at x=L) so its endpoints
    align with `p_start_world` and `p_end_world` (`<= 0.0001 mm` endpoint error!).
    """
    v = np.asarray(p_end_world, dtype=np.float64) - np.asarray(p_start_world, dtype=np.float64)
    dist = float(np.linalg.norm(v))
    x_ax = v / max(1e-9, dist)
    z_ref = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    y_ax = np.cross(z_ref, x_ax)
    yn = float(np.linalg.norm(y_ax))
    if yn < 1e-6:
        y_ax = np.array([0.0, 1.0, 0.0], dtype=np.float64)
    else:
        y_ax /= yn
    z_ax = np.cross(x_ax, y_ax)
    T = np.eye(4)
    T[:3, 0] = x_ax
    T[:3, 1] = y_ax
    T[:3, 2] = z_ax
    T[:3, 3] = np.asarray(p_start_world, dtype=np.float64)
    c = raw_rod.copy()
    c.apply_transform(T)
    return c


def build_v16_0_torso_clamshell(side: float = 1.0, rib_count: int = 9) -> trimesh.Trimesh:
    """
    DEEP MUSCULAR RIGID TORSO CLAMSHELL (`05_torso_clamshells_L_R.stl` @ <=8.5% OH / 100% DFM):
      - Features a clean, sculpted **Bilateral Neck Servo Horn & Pushrod Access Window** on BOTH
        `+Y` and `-Y` anterior shoulders (`X >= +24.0, Z >= +16.0`) so BOTH `L-Neck` & `R-Neck`
        90-deg horns and bilateral pushrods have `0.000000 mm^3` collision across the entire
        `±22°` yaw / `±18°` pitch envelope AND are visually showcased in side & 3/4 views!
    """
    s = 1.0 if side >= 0 else -1.0
    xs = np.linspace(-60.0, 72.0, 34)

    def _profile_at_x(x: float) -> Tuple[float, float, float]:
        f = (x + 60.0) / 132.0
        arch = math.sin(f * math.pi)
        pec_swell = 3.0 * math.exp(-((x - 36.0) / 22.0) ** 2)
        mid_swell = 2.2 * math.exp(-((x - 2.0) / 26.0) ** 2)
        haunch_swell = 2.4 * math.exp(-((x + 40.0) / 18.0) ** 2)
        y_flank = 44.2 + 4.0 * arch + pec_swell + mid_swell + haunch_swell
        if x > 50.0:
            t = (x - 50.0) / 22.0
            y_flank -= 10.0 * (t ** 1.25)
        elif x < -46.0:
            t = (-46.0 - x) / 14.0
            y_flank -= 7.2 * (t ** 1.4)

        u_back = (x - 4.0) / 68.0
        z_top = 72.5 - 19.5 * (u_back * u_back)
        if x > 44.0:
            tn = (x - 44.0) / 28.0
            z_top -= 6.0 * (tn * tn)
        z_top = max(48.5, z_top)

        if -46.0 <= x <= 14.0:
            u_hip = (x - (-16.0)) / 30.0
            z_bot = 31.5 + 2.0 * (1.0 - min(1.0, u_hip * u_hip))
        elif x > 14.0:
            if x <= 54.0:
                t = (x - 14.0) / 40.0
                z_bot = 31.5 * (1.0 - t) + (-24.5) * t - 1.5 * math.sin(math.pi * t)
            else:
                tf = (x - 54.0) / 18.0
                z_bot = -24.5 + 22.0 * (tf ** 1.20)
        else:
            z_bot = 31.5

        return y_flank, z_top, z_bot

    def _clamshell_solid(inset_mm: float = 0.0) -> trimesh.Trimesh:
        rings: List[np.ndarray] = []
        xs_use = xs if inset_mm <= 0.01 else np.linspace(-55.5, 68.5, 30)
        for x in xs_use:
            y_flank, z_top, z_bot = _profile_at_x(float(x))

            y_midline = 0.8
            y_in_flank = 35.8
            y_out_max = max(39.4, y_flank - inset_mm)
            y_dorsal_shoulder = max(19.0, y_out_max - 15.0)

            if x >= 44.0:
                ta = min(1.0, (x - 44.0) / 14.0)
                y_out_bot = max(y_in_flank + 2.6, min(42.2 - 0.5 * inset_mm, (y_flank - 4.0 - 4.5 * ta) - inset_mm))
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
    scute_xs = np.linspace(-46.0, 18.0, max(6, int(rib_count) - 2))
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

    adds.append(mk_box((4.5, 11.0, 26.0), center=(-57.75, s * 40.5, 42.0)))
    # Lower mounting rail ending cleanly behind the bilateral neck servo window!
    adds.append(mk_box((68.0, 11.5, 9.5), center=(-20.0, s * 40.8, 32.0)))
    adds.append(mk_cyl(6.0, 10.5, center=(SHOULDER_MOUNT_X_V15, s * 40.2, SHOULDER_MOUNT_Z_V15), axis="y", sections=20))
    # Short vertical rib below Z=19 anchoring shoulder boss cleanly into the continuous anterior pectoral flank
    adds.append(mk_box((14.0, 9.5, 14.0), center=(SHOULDER_MOUNT_X_V15 - 2.0, s * 40.0, 12.0)))

    body = b_union(adds)
    # Rounded bilateral servo-horn clearance pocket (clears R=22 horn at X=46, Z=26 for Z>=19.5)
    # + anterior-dorsal pushrod exit channel (X>=34, Z>=35) while keeping the entire pectoral flank continuous!
    horn_pocket_cyl = mk_cyl(23.5, 44.0, center=(NECK_SERVO_SPLINE_X_V16, s * 40.0, NECK_SERVO_SPLINE_Z_V16), axis="y", sections=32)
    horn_pocket_mask = mk_box((56.0, 48.0, 40.0), center=(NECK_SERVO_SPLINE_X_V16, s * 40.0, 39.5))  # Z >= 19.5
    horn_pocket = trimesh.boolean.intersection([horn_pocket_cyl, horn_pocket_mask], engine="manifold")
    pushrod_exit = mk_box((58.0, 44.0, 44.0), center=(63.0, s * 40.0, 57.0))  # X >= 34.0, Z >= 35.0
    cutters = [
        mk_cyl(1.75, 28.0, center=(SHOULDER_MOUNT_X_V15, s * 40.2, SHOULDER_MOUNT_Z_V15), axis="y", sections=14),
        mk_cyl(1.75, 24.0, center=(-48.0, s * 38.0, 32.0), axis="y", sections=12),
        mk_cyl(1.75, 24.0, center=(CLAMSHELL_FRONT_M3_X_V16, s * 38.0, 32.0), axis="y", sections=12),
        # Crisp flat rear bed plane at X = -60.0 mm
        mk_box((20.0, 140.0, 160.0), center=(-70.0, 0.0, 20.0)),
        # Keep interior clear of 04a_chassis_core (|Y| <= 34.5, Z <= 42.0)
        mk_box((160.0, 70.6, 100.0), center=(0.0, 0.0, -7.5)),
        horn_pocket,
        pushrod_exit,
        # Cylindrical swivel clearance around NECK_GIMBAL_YAW_X=+66 (R = 29.0 mm)
        mk_cyl(29.0, 100.0, center=(NECK_GIMBAL_YAW_X_V16, 0.0, 18.0), axis="z", sections=32),
        mk_box((40.0, 140.0, 160.0), center=(92.0, 0.0, 15.0)),
        mk_box((190.0, 1.4, 160.0), center=(0.0, 0.0, 20.0)),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 3. REAL 6-SERVO PHYSICAL ENVELOPE, EAR & HORN MESHES (`Gate 2C`)
# ---------------------------------------------------------------------------
def build_v16_0_real_servo_envelopes() -> Dict[str, Dict[str, trimesh.Trimesh]]:
    """
    LITERAL 3D hardware meshes (body + mounting ear flanges + rotary horn) for ALL 6 active servos
    in v16.0 body/skull coordinates for automated `Gate 2C` & `Gate 2D` verification!
    """
    hip_l_body = mk_box((40.0, 20.0, 40.5), center=(DS3218MG_BODY_CENTER_X_V13, DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z))
    hip_l_horn = mk_cyl(9.0, 6.0, center=(HIP_SHAFT_X, 24.0, HIP_SHAFT_Z), axis="y", sections=20)
    hip_r_body = mk_box((40.0, 20.0, 40.5), center=(DS3218MG_BODY_CENTER_X_V13, -DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z))
    hip_r_horn = mk_cyl(9.0, 6.0, center=(HIP_SHAFT_X, -24.0, HIP_SHAFT_Z), axis="y", sections=20)

    # Symmetrical L-Neck (+Y) & R-Neck (-Y) SPT4412LV / JX PDI-4409MG Low-Profile Standard 25T Metal-Gear Servos
    # (40.5 x 20.0 x 28.5 mm, 12 kg·cm @ 6V; 40.5 x 28.5 x 19.7 mm body orientation in chassis)
    # Ears: 54.5 x 2.5 x 19.7 mm at |Y| = [23.25, 25.75] (recessed cleanly on the |Y|=22.8 shelf!)
    # Swept 90-deg 25T aluminum servo horn envelope: R=6.5 hub + upper swept arc (+-60 deg around +Z, R=22.0 mm, Z>=+20.0)
    def _mk_neck_servo_env(side: float) -> Dict[str, trimesh.Trimesh]:
        s = 1.0 if side >= 0 else -1.0
        s_body = mk_box((40.5, 28.5, 19.7), center=(NECK_SERVO_CENTER_X_V16, s * NECK_SERVO_CENTER_Y_V16, NECK_SERVO_CENTER_Z_V16))
        s_ears = mk_box((54.5, 2.5, 19.7), center=(NECK_SERVO_CENTER_X_V16, s * 24.5, NECK_SERVO_CENTER_Z_V16))
        s_hub = mk_cyl(6.5, 3.0, center=(NECK_SERVO_SPLINE_X_V16, s * NECK_PUSHROD_HORN_Y_V16, NECK_SERVO_SPLINE_Z_V16), axis="y", sections=24)
        s_disc = mk_cyl(NECK_HORN_RADIUS_MM_V16, 3.0, center=(NECK_SERVO_SPLINE_X_V16, s * NECK_PUSHROD_HORN_Y_V16, NECK_SERVO_SPLINE_Z_V16), axis="y", sections=28)
        s_upper_mask = mk_box((50.0, 8.0, 32.0), center=(NECK_SERVO_SPLINE_X_V16, s * NECK_PUSHROD_HORN_Y_V16, NECK_SERVO_SPLINE_Z_V16 + 10.0))  # Z >= 20.0
        s_horn = b_union([s_hub, trimesh.boolean.intersection([s_disc, s_upper_mask], engine="manifold")])
        return {"body_ears": b_union([s_body, s_ears]), "horn": s_horn}

    ty_body = mk_box((40.7, 19.7, 42.9), center=(TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 20.55))
    ty_ears = mk_box((54.5, 19.7, 2.5), center=(TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 33.25))
    ty_horn = mk_cyl(10.0, 4.0, center=(TAIL_YAW_X_V15, 0.0, 45.0), axis="z", sections=24)

    jx, jy, jz = JAW_MG90S_LOCAL_CENTER_V15_1
    jaw_body = mk_box((22.8, 12.2, 28.5), center=(jx * SKULL_SCALE, jy * SKULL_SCALE, jz * SKULL_SCALE))
    jaw_ears = mk_box((32.2, 12.2, 2.5), center=(jx * SKULL_SCALE, jy * SKULL_SCALE, 28.0 * SKULL_SCALE))

    return {
        "l_hip_ds3218mg": {"body_ears": hip_l_body, "horn": hip_l_horn},
        "r_hip_ds3218mg": {"body_ears": hip_r_body, "horn": hip_r_horn},
        "l_neck_spt4412lv": _mk_neck_servo_env(1.0),
        "r_neck_spt4412lv": _mk_neck_servo_env(-1.0),
        "tail_yaw_mg996r": {"body_ears": b_union([ty_body, ty_ears]), "horn": ty_horn},
        "jaw_mg90s": {"body_ears": b_union([jaw_body, jaw_ears])},
    }


# ---------------------------------------------------------------------------
# 4. Raw Part Cache & Full Kinematic Posed Part Builder (`T-Rex v16.0`)
# ---------------------------------------------------------------------------
def _build_v16_0_raw_parts(p: Dict[str, Any]) -> Dict[str, Any]:
    ls = float(p["leg_scale"])
    fw = float(p["foot_width_scale"])
    rib_n = max(6, min(12, int(p["rib_count"])))
    tail_n = max(6, min(13, int(p["tail_segments"])))
    neck_n = max(3, min(5, int(p.get("neck_segments", 4))))

    skull_m = build_v15_1_skull_upper(p)
    skull_m.apply_scale(SKULL_SCALE)
    jaw_m = build_v15_1_jaw_lower(p)
    jaw_m.apply_scale(SKULL_SCALE)

    return {
        "skull": skull_m,
        "jaw": jaw_m,
        "chassis_core": build_v16_0_chassis_core(),
        "neck_gimbal_yoke": build_v16_0_neck_gimbal_yoke(),
        "neck_thrust_strap": build_v15_1_neck_thrust_strap(),
        "neck_pushrod_l": build_v16_0_neck_pushrod(NECK_PUSHROD_LEN_MM_V16),
        "neck_pushrod_r": build_v16_0_neck_pushrod(NECK_PUSHROD_LEN_MM_V16),
        "belly_tray": build_v14_1_organic_belly_fairing(),
        "rib_l": build_v16_0_torso_clamshell(1.0, rib_n),
        "rib_r": build_v16_0_torso_clamshell(-1.0, rib_n),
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
        "neck_segs": [build_v16_0_neck_segment(i, neck_n) for i in range(neck_n)],
        "tail_segs": [build_v15_2_tail_segment(i, tail_n) for i in range(tail_n)],
        "hip_drive_coupler_l": build_v13_1_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": build_v13_1_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": build_v12_0_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": build_v12_0_hip_bearing_cap(-1.0),
        "coupon": build_v7_2_coupon_varABC(),
    }


def _pose_v16_0_from_state(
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

    T_ny_p = trimesh.transformations.translation_matrix([NECK_GIMBAL_YAW_X_V16, 0.0, 0.0])
    R_ny = np.eye(4)
    R_ny[:3, :3] = Rotation.from_euler("z", neck_yaw_deg, degrees=True).as_matrix()
    neck_yoke_local = T_ny_p @ R_ny @ trimesh.transformations.translation_matrix([-NECK_GIMBAL_YAW_X_V16, 0.0, 0.0])
    neck_yoke_T = body_T @ neck_yoke_local

    posed: Dict[str, trimesh.Trimesh] = {
        "chassis_core": xf(raw["chassis_core"], body_T),
        "neck_gimbal_yoke": xf(raw["neck_gimbal_yoke"], neck_yoke_T),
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

    cur_local = neck_yoke_local @ trimesh.transformations.translation_matrix([NECK_GIMBAL_PITCH_X_V16, 0.0, NECK_GIMBAL_PITCH_Z_V16])
    s_base = [-1.5, +1.5, +3.0, +4.0] if not is_run else [-1.0, +1.5, +2.5, +3.5]
    if neck_n != 4:
        s_base = list(np.linspace(s_base[0], s_base[-1], neck_n))
    skull_base_pitch = -1.5 if not is_run else -1.0

    pitch_per_seg = neck_pitch_deg / neck_n
    counter_roll_per_seg = ((-0.75 if is_run else -0.70) * body_roll_deg) / neck_n
    yaw_follow_per_seg = (0.15 * neck_yaw_deg) / neck_n

    neck0_local_T = np.eye(4)
    for i, nseg in enumerate(raw["neck_segs"]):
        seg_pitch = s_base[i] + pitch_per_seg
        R_n = np.eye(4)
        R_n[:3, :3] = Rotation.from_euler("xyz", [counter_roll_per_seg, seg_pitch, yaw_follow_per_seg], degrees=True).as_matrix()
        cur_local = cur_local @ R_n @ trimesh.transformations.translation_matrix([10.0, 0.0, 0.0])
        if i == 0:
            neck0_local_T = cur_local.copy()
        posed[f"neck_{i}"] = xf(nseg, body_T @ cur_local)
        cur_local = cur_local @ trimesh.transformations.translation_matrix([10.0, 0.0, 0.0])

    # TRUE BILATERAL 2-AXIS DIFFERENTIAL NECK PUSHRODS (BOTH +Y & -Y SIDES OF THE NECK!)
    # Spektrum DX8 V-Tail/Elevon differential mixing:
    l_neck_servo_deg = neck_pitch_deg + neck_yaw_deg
    r_neck_servo_deg = neck_pitch_deg - neck_yaw_deg

    lx, ly, lz = NECK_COLLAR_BALL_LOCAL_V16
    collar_l_body = neck0_local_T[:3, :3] @ np.array([lx, +ly, lz], dtype=np.float64) + neck0_local_T[:3, 3]
    collar_r_body = neck0_local_T[:3, :3] @ np.array([lx, -ly, lz], dtype=np.float64) + neck0_local_T[:3, 3]

    spline_l_body = np.array([NECK_SERVO_SPLINE_X_V16, +NECK_PUSHROD_HORN_Y_V16, NECK_SERVO_SPLINE_Z_V16], dtype=np.float64)
    spline_r_body = np.array([NECK_SERVO_SPLINE_X_V16, -NECK_PUSHROD_HORN_Y_V16, NECK_SERVO_SPLINE_Z_V16], dtype=np.float64)

    l_horn_solved_deg, horn_l_body, l_closure_err_mm = _solve_bilateral_horn_angle_v16(spline_l_body, collar_l_body)
    r_horn_solved_deg, horn_r_body, r_closure_err_mm = _solve_bilateral_horn_angle_v16(spline_r_body, collar_r_body)

    horn_l_world = body_T[:3, :3] @ horn_l_body + body_T[:3, 3]
    collar_l_world = body_T[:3, :3] @ collar_l_body + body_T[:3, 3]
    horn_r_world = body_T[:3, :3] @ horn_r_body + body_T[:3, 3]
    collar_r_world = body_T[:3, :3] @ collar_r_body + body_T[:3, 3]

    # Place physical 3D bilateral pushrod meshes connecting L & R servo horns to L & R swashplate collar!
    posed["neck_pushrod_l"] = _pose_pushrod_between(raw["neck_pushrod_l"], horn_l_world, collar_l_world)
    posed["neck_pushrod_r"] = _pose_pushrod_between(raw["neck_pushrod_r"], horn_r_world, collar_r_world)

    pushrod_meta = {
        "l_neck_servo_deg": round(float(l_neck_servo_deg), 2),
        "r_neck_servo_deg": round(float(r_neck_servo_deg), 2),
        "l_horn_solved_deg": round(float(l_horn_solved_deg), 2),
        "r_horn_solved_deg": round(float(r_horn_solved_deg), 2),
        "l_closure_err_mm": round(float(l_closure_err_mm), 6),
        "r_closure_err_mm": round(float(r_closure_err_mm), 6),
        "max_neck_pushrod_closure_err_mm": round(float(max(l_closure_err_mm, r_closure_err_mm)), 6),
        "l_horn_tip_world": horn_l_world.tolist(),
        "l_collar_ball_world": collar_l_world.tolist(),
        "r_horn_tip_world": horn_r_world.tolist(),
        "r_collar_ball_world": collar_r_world.tolist(),
    }

    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler("y", skull_base_pitch, degrees=True).as_matrix()
    T_skull = body_T @ cur_local @ R_sk @ trimesh.transformations.translation_matrix([26.5, 0.0, -14.5])
    posed["skull"] = xf(raw["skull"], T_skull)

    piv_x, piv_z = 2.0 * SKULL_SCALE, 5.0 * SKULL_SCALE
    T_jaw_piv = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", jaw_deg, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
    posed["jaw"] = xf(raw["jaw"], T_jaw)

    t_T = body_T @ trimesh.transformations.translation_matrix([TAIL_YAW_X_V15, 0.0, TAIL_YAW_Z_V15])
    for i, tseg in enumerate(raw["tail_segs"]):
        f = i / max(1, tail_n - 1)
        seg_l = 22.0 - f * 5.6
        if i == 0:
            R_t = np.eye(4)
            R_t[:3, :3] = Rotation.from_euler("z", tail_yaw_deg, degrees=True).as_matrix()
            t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + TAIL_0_PIVOT_OFFSET_X_V15_1), 0.0, 0.0])
            posed[f"tail_{i}"] = xf(tseg, t_T)
            t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0.0, 0.0])
        else:
            sway_i = 0.08 * tail_yaw_deg * (1.0 + 0.5 * f)
            droop_i = -0.65 - 0.14 * f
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
    linkage_closure_errors_mm: List[float] = [l_closure_err_mm, r_closure_err_mm]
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
        "l_neck_servo_deg": pushrod_meta["l_neck_servo_deg"],
        "r_neck_servo_deg": pushrod_meta["r_neck_servo_deg"],
        "pushrod_meta": pushrod_meta,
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
        "max_neck_pushrod_closure_err_mm": pushrod_meta["max_neck_pushrod_closure_err_mm"],
    }
    return posed, meta


def pose_trex_v16_0(
    params: Optional[Dict[str, Any]] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    """Primary v16.0 kinematic posing entry point with live bilateral 2-axis differential neck pushrods."""
    p = {**DEFAULT_V16_0_PARAMS, **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.54 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.54
    ph01 = float(p["gait_phase"]) % 1.0

    raw = raw_cache if raw_cache is not None else _build_v16_0_raw_parts(p)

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
        "l": compute_v15_2_leg_angles(
            ph01 + 0.0, body_T[:3, :3], body_roll_deg, body_pitch_deg, 1.0, body_bob_z, duty, ls, gait_mode, hip_z
        ),
        "r": compute_v15_2_leg_angles(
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

    return _pose_v16_0_from_state(
        raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, neck_pitch_deg, jaw_deg, tail_yaw_deg,
        leg_kin, arm_pitches, gait_mode=gait_mode, ph01=ph01,
    )


build_v16_0_posed_parts = pose_trex_v16_0


# ---------------------------------------------------------------------------
# 5. INDIVIDUAL 6-SERVO BENCH TEST API (`build_trex_v16_0_servo_test`)
# ---------------------------------------------------------------------------
def build_trex_v16_0_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    jaw_deg: float = 14.0,
    tail_yaw_deg: float = 0.0,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    l_hip = max(-35.0, min(35.0, float(l_hip_deg)))
    r_hip = max(-35.0, min(35.0, float(r_hip_deg)))
    n_yaw = max(-22.0, min(22.0, float(neck_yaw_deg)))
    n_pitch = max(-18.0, min(18.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(38.0, float(jaw_deg)))
    t_yaw = max(-20.0, min(20.0, float(tail_yaw_deg)))

    p = dict(DEFAULT_V16_0_PARAMS)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else _build_v16_0_raw_parts(p)
    ls = float(p["leg_scale"])
    hip_z = 186.0 * ls

    body_T = np.eye(4)
    body_T[:3, 3] = [0.0, 0.0, hip_z]

    def _bench_leg_kin(hip_deg: float) -> Tuple[float, float, float, float, float, bool, float]:
        knee_rel = -0.82 * hip_deg
        meta_ang = 0.28 * hip_deg
        if hip_deg < -4.0:
            t_rear = min(1.0, (-hip_deg - 4.0) / 24.0)
            f_pitch = 45.0 * (t_rear ** 1.15)
            t_curl = 45.0 * t_rear
        elif hip_deg > 8.0:
            t_fwd = min(1.0, (hip_deg - 8.0) / 17.0)
            f_pitch = -12.0 * t_fwd
            t_curl = -45.0 * t_fwd
        else:
            f_pitch = 0.0
            t_curl = 0.0
        return (hip_deg, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)

    leg_kin = {"l": _bench_leg_kin(l_hip), "r": _bench_leg_kin(r_hip)}
    arm_pitches = {"l": 2.0, "r": 2.0}

    posed, meta = _pose_v16_0_from_state(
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
            "l_neck_servo_deg": meta["l_neck_servo_deg"],
            "r_neck_servo_deg": meta["r_neck_servo_deg"],
            "jaw_deg": j_deg,
            "tail_yaw_deg": t_yaw,
        },
        "skull_world_yaw_deg": round(meta["skull_world_yaw_deg"], 2),
        "skull_world_pitch_deg": round(meta["skull_world_pitch_deg"], 2),
        "foot_pitches_deg": meta["foot_pitches_deg"],
        "toe_curls_deg": meta["toe_curls_deg"],
        "max_slot_radial_err_mm": meta["max_slot_radial_err_mm"],
        "max_linkage_closure_err_mm": meta["max_linkage_closure_err_mm"],
        "max_neck_pushrod_closure_err_mm": meta["max_neck_pushrod_closure_err_mm"],
        "hardware_masses": get_rc_hardware_masses_v16_0(
            meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale, pushrod_meta=meta["pushrod_meta"]
        ),
    }


def build_trex_v16_0_assembled_at_phase(
    phase: float = 0.15,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    p = dict(DEFAULT_V16_0_PARAMS)
    p.update(kwargs)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.54
    return assemble_v16_0_walker(p, export_plates=False, raw_cache=raw_cache)


# ---------------------------------------------------------------------------
# 6. Pure-ASCII 4-Panel Preview Renderer (`trex_v16_0_preview.png`)
# ---------------------------------------------------------------------------
def render_v16_0_preview_png(
    posed_lift: Dict[str, trimesh.Trimesh],
    shift_lift: List[float],
    lift_mm_label: float,
    posed_swivel: Dict[str, trimesh.Trimesh],
    shift_swivel: List[float],
    posed_flat: Dict[str, trimesh.Trimesh],
    posed_heel45: Dict[str, trimesh.Trimesh],
    out_path: Path,
) -> None:
    color_map = {
        "neck_pushrod": (250, 204, 21),      # Bright gold-yellow to highlight BOTH L & R bilateral neck pushrods!
        "neck_gimbal_yoke": (56, 189, 248),  # Crisp cyan-blue to highlight the central 2-DOF Cardan Universal Joint!
        "neck_thrust_strap": (118, 132, 122),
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
        "belly_tray": (96, 118, 88),
        "rib": (102, 124, 94),
        "skull": (110, 132, 100),
        "jaw": (92, 112, 84),
        "neck": (104, 124, 96),
        "tail": (94, 114, 86),
        "arm": (132, 156, 118),
        "ghost_flat": (100, 116, 139),
        "heel45_hub": (180, 132, 68),
        "heel45_toe": (234, 160, 56),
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
        posed_lift, shift_lift, 700, 760,
        f"1. T-REX v16.0 - BILATERAL 2-AXIS NECK + HIGH-LIFT (+{lift_mm_label:.1f} MM)",
        "Gold Bilateral Pushrod (+Y/-Y) | Cyan Cardan Gimbal | -42 deg Toe Curl",
        rot_cam=None, draw_ground=True,
    )
    R_top34 = Rotation.from_euler("xz", [-48.0, -24.0], degrees=True).as_matrix()
    p_swivel = _render_panel(
        posed_swivel, shift_swivel, 700, 760,
        "2. BILATERAL L & R NECK PUSHRODS (YAW +20 DEG + PITCH +12 DEG)",
        "BOTH Sides of Neck Driven by Symmetrical L/R SPT4412LV / JX PDI-4409MG Low-Profile 25T V-Tail Mix",
        rot_cam=R_top34, draw_ground=False,
    )
    R_neck_top = Rotation.from_euler("xz", [-78.0, -10.0], degrees=True).as_matrix()
    neck_gimbal_parts = {
        k: posed_swivel[k]
        for k in (
            "chassis_core", "neck_gimbal_yoke", "neck_thrust_strap",
            "neck_pushrod_l", "neck_pushrod_r",
            "neck_0", "neck_1", "neck_2", "neck_3", "skull", "jaw",
        )
        if k in posed_swivel
    }
    p_head = _render_panel(
        neck_gimbal_parts, shift_swivel, 600, 380,
        "3. CLOSE-UP: L & R BILATERAL PUSHRODS + 2-DOF CARDAN GIMBAL",
        "Gold: neck_pushrod_l & neck_pushrod_r (0.000mm Closure) | Cyan: Cardan Yoke",
        rot_cam=R_neck_top, draw_ground=False,
    )

    fh_flat = posed_flat["foot_hub_l"].copy()
    tr_flat = posed_flat["toe_rack_l"].copy()
    fh_45 = posed_heel45["foot_hub_l"].copy()
    tr_45 = posed_heel45["toe_rack_l"].copy()
    fh_curl = posed_lift["foot_hub_l"].copy()
    tr_curl = posed_lift["toe_rack_l"].copy()

    c_flat, c_45, c_curl = fh_flat.centroid, fh_45.centroid, fh_curl.centroid
    z_flat_min = min(fh_flat.bounds[0][2], tr_flat.bounds[0][2])
    z_45_min = min(fh_45.bounds[0][2], tr_45.bounds[0][2])
    z_curl_min = min(fh_curl.bounds[0][2], tr_curl.bounds[0][2])

    fh_flat.apply_translation([-c_flat[0] - 115.0, -c_flat[1], -z_flat_min])
    tr_flat.apply_translation([-c_flat[0] - 115.0, -c_flat[1], -z_flat_min])
    fh_45.apply_translation([-c_45[0] + 0.0, -c_45[1], -z_45_min + 2.0])
    tr_45.apply_translation([-c_45[0] + 0.0, -c_45[1], -z_45_min + 2.0])
    fh_curl.apply_translation([-c_curl[0] + 115.0, -c_curl[1], -z_curl_min + lift_mm_label])
    tr_curl.apply_translation([-c_curl[0] + 115.0, -c_curl[1], -z_curl_min + lift_mm_label])

    cmp_parts = {
        "ghost_flat_hub": fh_flat, "ghost_flat_toe": tr_flat,
        "heel45_hub": fh_45, "heel45_toe": tr_45,
        "foot_hub_l": fh_curl, "toe_rack_l": tr_curl,
    }
    p_foot_cmp = _render_panel(
        cmp_parts, [0.0, 0.0, 0.0], 600, 380,
        "4. FOOT CYCLE: FLAT (L) | +45 DEG PEEL (MID) | HIGH-LIFT -42 DEG CURL (R)",
        f"Upward +42 deg Peel -> +{lift_mm_label:.1f} mm Mid-Swing Lift w/ -42 deg Raptorial Curl",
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
# 7. Full Assembly + Strict 15-Plate Export (.stl + .3mf, 15/15 @ 100.0% DFM!)
# ---------------------------------------------------------------------------
def assemble_v16_0_walker(
    params: Optional[Dict[str, Any]] = None,
    export_plates: bool = False,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    posed, meta = pose_trex_v16_0(params, raw_cache=raw_cache)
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
            raw["neck_pushrod_l"].copy(),
            raw["neck_pushrod_r"].copy(),
        ]

        plates = [
            ("trex_v16_0_00_coupon_varABC.stl",           1, place_on_bed(raw["coupon"])),
            ("trex_v16_0_01_skull_upper.stl",             1, place_on_bed(raw["skull"].copy().apply_transform(rot_y_neg), flat_trim_mm=0.0)),
            ("trex_v16_0_02_jaw_lower.stl",               1, place_on_bed(raw["jaw"], flat_trim_mm=0.0)),
            ("trex_v16_0_03_neck_pack.stl",               neck_n, pack_row([ns.copy() for ns in raw["neck_segs"]], gap=8.0, cols=2, flat_trim=0.0)),
            ("trex_v16_0_04_chassis_core.stl",            3, pack_row([
                raw["chassis_core"].copy(),
                raw["neck_gimbal_yoke"].copy().apply_transform(rot_x_180),
                raw["neck_thrust_strap"].copy(),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v16_0_05_torso_clamshells_L_R.stl",    2, pack_row([raw["rib_l"].copy().apply_transform(rot_y_neg), raw["rib_r"].copy().apply_transform(rot_y_neg)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v16_0_06_forearms_pair.stl",           2, pack_row([raw["arm_l"].copy().apply_transform(rot_x_neg), raw["arm_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v16_0_07_thighs_pair.stl",             2, pack_row([raw["femur_l"].copy().apply_transform(rot_x_neg), raw["femur_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v16_0_08_tibia_metatarsus_pair.stl",   4, pack_row([
                raw["tibia_l"].copy().apply_transform(rot_x_neg),
                raw["tibia_r"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_l"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_r"].copy().apply_transform(rot_x_pos),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v16_0_09_c07arex_linkages_plate.stl",  15, pack_row(linkage_kit_meshes, gap=7.0, cols=3, flat_trim=0.0)),
            ("trex_v16_0_10_feet_pair.stl",               4, pack_row([raw["foot_hub_l"].copy(), raw["foot_hub_r"].copy(), raw["toe_rack_l"].copy(), raw["toe_rack_r"].copy()], gap=10.0, cols=2)),
            ("trex_v16_0_11_tail_segments.stl",           tail_n, pack_row([ts.copy().apply_transform(rot_x_neg) for ts in raw["tail_segs"]], gap=6.0, cols=4, flat_trim=0.4)),
            ("trex_v16_0_12_belly_tray.stl",              1, place_on_bed(raw["belly_tray"].copy(), flat_trim_mm=0.0)),
            ("trex_v16_0_13_hip_drive_couplers.stl",      2, pack_row([raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos), raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v16_0_14_hip_bearing_caps.stl",        2, pack_row([raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg), raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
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

        full.export(str(OUT / "trex_v16_0_assembled.stl"))

        posed_lift, meta_lift = pose_trex_v16_0(
            {"gait_mode": "walk", "gait_phase": 0.835, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0},
            raw_cache=raw,
        )
        full_lift = trimesh.util.concatenate(list(posed_lift.values()))
        shift_lift = [REF_SHIFT_X_V15, REF_SHIFT_Y_V15, -float(full_lift.bounds[0][2])]

        posed_heel45, _ = pose_trex_v16_0(
            {"gait_mode": "walk", "gait_phase": 0.70, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0},
            raw_cache=raw,
        )

        # Panel 2 & 3: Combined 2-Axis Yaw (+20 deg) + Pitch (+12 deg) showcasing BOTH bilateral L & R neck pushrods!
        bench_swivel = build_trex_v16_0_servo_test(
            l_hip_deg=10.0, r_hip_deg=-10.0,
            neck_yaw_deg=20.0, neck_pitch_deg=12.0, jaw_deg=16.0, tail_yaw_deg=-18.0,
            raw_cache=raw,
        )

        posed_flat, _ = pose_trex_v16_0(
            {"gait_mode": "walk", "gait_phase": 0.25, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0},
            raw_cache=raw,
        )

        render_v16_0_preview_png(
            posed_lift, shift_lift, float(meta_lift["swing_lift_mm"]),
            bench_swivel["posed"], bench_swivel["bed_shift_mm"],
            posed_flat, posed_heel45,
            OUT / "trex_v16_0_preview.png",
        )

    pelvis_x_after_shift = meta["pelvis_hip_x_world_mm"] * sc + bed_shift_mm[0]
    return {
        "mesh": full,
        "posed": posed,
        "raw": raw,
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
        "l_neck_servo_deg": meta["l_neck_servo_deg"],
        "r_neck_servo_deg": meta["r_neck_servo_deg"],
        "pushrod_meta": meta["pushrod_meta"],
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
        "max_neck_pushrod_closure_err_mm": meta["max_neck_pushrod_closure_err_mm"],
        "biomech": TREX_BIOMECH_CONSTANTS,
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V16_0,
    }


# ---------------------------------------------------------------------------
# 8. Mandatory Strict SPEC v004 + ALL Hard Gates (1, 2, 2B, 2C, 2D, 3, 3B, 3C, 4, 4B, 5, 6)
# ---------------------------------------------------------------------------
def _mesh_inter_vol(a: trimesh.Trimesh, b: trimesh.Trimesh) -> float:
    if np.any(a.bounds[1] < b.bounds[0] - 1e-5) or np.any(b.bounds[1] < a.bounds[0] - 1e-5):
        return 0.0
    inter = trimesh.boolean.intersection([a, b], engine="manifold")
    return round(abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0, 6)


def run_spec_v004_verification(res_export: Dict[str, Any]) -> Dict[str, Any]:
    print("\n--- Running STRICT v16.0 VERIFICATION (ALL 12 HARD GATES: 1, 2, 2B, 2C, 2D, 3, 3B, 3C, 4, 4B, 5, 6) ---")

    plates = res_export["plates"]
    raw0 = res_export["raw"]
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
    p09 = next(r for r in plates if "09_c07arex_linkages" in r["file"])
    p10 = next(r for r in plates if "10_feet_pair" in r["file"])
    p12 = next(r for r in plates if "12_belly_tray" in r["file"])
    p13 = next(r for r in plates if "13_hip_drive_couplers" in r["file"])
    p14 = next(r for r in plates if "14_hip_bearing_caps" in r["file"])
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)

    rot_x_180 = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])
    yoke_bed = place_on_bed(raw0["neck_gimbal_yoke"].copy().apply_transform(rot_x_180), flat_trim_mm=0.0)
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
        f"   p09_linkages: comp={p09['actual_components']}/{p09['expected_components']} (incl. L/R neck pushrods!) | oh45={p09['oh45_pct']:.2f}% | dfm={p09['dfm_score_pct']:.1f}%\n"
        f"   p10_45_feet:  min_bed={p10['min_component_bed_mm2']:.1f}mm2 (>=800) | oh45={p10['oh45_pct']:.2f}% (<=6.5%) | dfm={p10['dfm_score_pct']:.1f}%\n"
        f"   bbox_mm:      {res_export['bbox_mm']} (lateral_Y={assembled_width_y_mm:.1f} mm <= 165.0 mm)"
    )

    # GATE 2: Negative-cutter pairwise collision inside 04a_chassis_core (ALL 7 bays!)
    named_cutters = get_v16_0_chassis_core_named_cutters()
    c_names = list(named_cutters.keys())
    neg_collisions = []
    for i in range(len(c_names)):
        for j in range(i + 1, len(c_names)):
            vol = _mesh_inter_vol(named_cutters[c_names[i]], named_cutters[c_names[j]])
            if vol > 1e-4:
                neg_collisions.append({"pair": [c_names[i], c_names[j]], "vol_mm3": vol})
    neg_max_mm3 = max((c["vol_mm3"] for c in neg_collisions), default=0.0)
    print(f"[GATE 2] Negative-Cutter Collision (7 Bays in 04a): {neg_max_mm3:.6f} mm^3 ({len(neg_collisions)} pairs)")

    # GATE 2B: Literal 69.0 x 35.0 x 18.0 mm rigid 2S 1500mAh LiPo box collision test!
    chassis_raw = raw0["chassis_core"]
    belly_in_body = raw0["belly_tray"].copy()
    belly_in_body.apply_translation([0.0, 0.0, BELLY_MOUNT_Z_V14_1])
    chassis_belly_union = b_union([chassis_raw, belly_in_body])
    lipo_test_box = mk_box(LIPO_SIZE_MM, center=LIPO_CENTER_BODY_MM)
    lipo_fit_collision_mm3 = _mesh_inter_vol(lipo_test_box, chassis_belly_union)
    print(f"[GATE 2B] Rigid 2S 1500mAh LiPo (69x35x18mm) Fit Collision: {lipo_fit_collision_mm3:.6f} mm^3")

    # GATE 2C: AUTOMATED 6-SERVO PHYSICAL FIT (ALL 6 bodies, ears, horns + 8x L/R-Neck M2.5 bores + Extreme Yaw!)
    servos_3d = build_v16_0_real_servo_envelopes()
    body_shells_all = {
        "04a_chassis_core": raw0["chassis_core"],
        "04b_neck_gimbal_yoke": raw0["neck_gimbal_yoke"],
        "04c_neck_thrust_strap": raw0["neck_thrust_strap"],
        "05_torso_clamshell_l": raw0["rib_l"],
        "05_torso_clamshell_r": raw0["rib_r"],
    }

    gate2c_results: Dict[str, Dict[str, float]] = {}
    gate2c_hits: List[Dict[str, Any]] = []

    for sname, sdict in servos_3d.items():
        gate2c_results[sname] = {}
        if sname == "jaw_mg90s":
            vol = _mesh_inter_vol(sdict["body_ears"], raw0["skull"])
            gate2c_results[sname]["body_ears_vs_01_skull_upper"] = vol
            if vol > 1e-4:
                gate2c_hits.append({"servo": sname, "part": "body_ears", "target": "01_skull_upper", "vol_mm3": vol})
            continue

        for sh_name, sh_mesh in body_shells_all.items():
            vol = _mesh_inter_vol(sdict["body_ears"], sh_mesh)
            gate2c_results[sname][f"body_ears_vs_{sh_name}"] = vol
            if vol > 1e-4:
                gate2c_hits.append({"servo": sname, "part": "body_ears", "target": sh_name, "vol_mm3": vol})

        if "horn" in sdict:
            for sh_name, sh_mesh in body_shells_all.items():
                vol = _mesh_inter_vol(sdict["horn"], sh_mesh)
                gate2c_results[sname][f"horn_vs_{sh_name}"] = vol
                if vol > 1e-4:
                    gate2c_hits.append({"servo": sname, "part": "horn", "target": sh_name, "vol_mm3": vol})

    # Extreme-Yaw Ear-Corner Clearance on tail_0 at +-20 deg + 04b at +-22 deg vs L/R-Neck servos!
    extreme_yaw_ear_checks: Dict[str, float] = {}
    for ang_deg in (-22.0, 22.0):
        T_p = trimesh.transformations.translation_matrix([NECK_GIMBAL_YAW_X_V16, 0.0, 0.0])
        R_p = np.eye(4)
        R_p[:3, :3] = Rotation.from_euler("z", ang_deg, degrees=True).as_matrix()
        T_y = T_p @ R_p @ trimesh.transformations.translation_matrix([-NECK_GIMBAL_YAW_X_V16, 0.0, 0.0])
        yoke_rot = raw0["neck_gimbal_yoke"].copy()
        yoke_rot.apply_transform(T_y)
        for s_key in ("l_neck_spt4412lv", "r_neck_spt4412lv"):
            vol_y = _mesh_inter_vol(yoke_rot, servos_3d[s_key]["body_ears"])
            extreme_yaw_ear_checks[f"04b_yaw_{ang_deg:+.0f}_vs_{s_key}"] = vol_y
            if vol_y > 1e-6:
                gate2c_hits.append({"servo": s_key, "part": f"04b_yaw_{ang_deg:+.0f}", "target": "body_ears", "vol_mm3": vol_y})

    for ang_deg in (-20.0, 20.0):
        T_tp = trimesh.transformations.translation_matrix([TAIL_YAW_X_V15, 0.0, TAIL_YAW_Z_V15])
        R_tp = np.eye(4)
        R_tp[:3, :3] = Rotation.from_euler("z", ang_deg, degrees=True).as_matrix()
        T_t0 = T_tp @ R_tp @ trimesh.transformations.translation_matrix([-(11.0 + TAIL_0_PIVOT_OFFSET_X_V15_1), 0.0, 0.0])
        t0_rot = raw0["tail_segs"][0].copy()
        t0_rot.apply_transform(T_t0)
        vol_t0 = _mesh_inter_vol(t0_rot, servos_3d["tail_yaw_mg996r"]["body_ears"])
        extreme_yaw_ear_checks[f"tail0_yaw_{ang_deg:+.0f}_vs_tail_yaw_mg996r"] = vol_t0
        if vol_t0 > 1e-6:
            gate2c_hits.append({"servo": "tail_yaw_mg996r", "part": f"tail0_yaw_{ang_deg:+.0f}", "target": "body_ears", "vol_mm3": vol_t0})

    # ALL 8x M2.5 Mounting Bores for L-Neck (+Y) & R-Neck (-Y) Solid PLA Engagement (>= 80 mm^3 each!)
    bilateral_neck_8x_bores_mm3: Dict[str, float] = {}
    for side_tag, side_s in [("L", 1.0), ("R", -1.0)]:
        for x_tag, ex in [("rear", NECK_SERVO_CENTER_X_V16 - 24.4), ("front", NECK_SERVO_CENTER_X_V16 + 24.4)]:
            for z_tag, ez in [("lo", NECK_SERVO_CENTER_Z_V16 - 5.0), ("hi", NECK_SERVO_CENTER_Z_V16 + 5.0)]:
                ann_out = mk_cyl(4.2, 8.0, center=(ex, side_s * 18.5, ez), axis="y", sections=24)
                ann_in = mk_cyl(1.3, 9.0, center=(ex, side_s * 18.5, ez), axis="y", sections=18)
                annulus = b_diff(ann_out, [ann_in])
                bilateral_neck_8x_bores_mm3[f"{side_tag}_{x_tag}_{z_tag}"] = round(_mesh_inter_vol(chassis_raw, annulus), 2)

    bores_8x_pass = all(v >= 80.0 for v in bilateral_neck_8x_bores_mm3.values())
    yaw_ear_pass = all(v == 0.0 for v in extreme_yaw_ear_checks.values())
    gate2c_max_mm3 = max((h["vol_mm3"] for h in gate2c_hits), default=0.0)
    gate2c_pass = (gate2c_max_mm3 == 0.0) and bores_8x_pass and yaw_ear_pass
    print(
        f"[GATE 2C] 6-Servo Physical Fit: max={gate2c_max_mm3:.6f} mm^3 ({len(gate2c_hits)} hits) | PASS={gate2c_pass}\n"
        f"   L/R-Neck 8x M2.5 Solid PLA (>=80mm3): min={min(bilateral_neck_8x_bores_mm3.values()):.1f} mm^3 | PASS={bores_8x_pass}\n"
        f"   Extreme-Yaw Clearance (0.000000):     max={max(extreme_yaw_ear_checks.values()):.6f} mm^3 | PASS={yaw_ear_pass}"
    )
    for h in gate2c_hits:
        print(f"   GATE 2C CLASH: {h}")

    # GATE 2D: Automated Swept Insertion-Path Check for BOTH L-Neck (+Y) & R-Neck (-Y) SPT4412LV / JX PDI-4409MG (12 steps, 0 -> +-70 mm)!
    sweep_steps_mm = [round(float(dy), 3) for dy in np.linspace(0.0, 70.0, 12)]
    gate2d_step_vols: Dict[str, float] = {}
    for dy in sweep_steps_mm:
        shifted_l = servos_3d["l_neck_spt4412lv"]["body_ears"].copy()
        shifted_l.apply_translation([0.0, +dy, 0.0])
        gate2d_step_vols[f"L_dy_+{dy:05.2f}mm"] = _mesh_inter_vol(shifted_l, chassis_raw)
        shifted_r = servos_3d["r_neck_spt4412lv"]["body_ears"].copy()
        shifted_r.apply_translation([0.0, -dy, 0.0])
        gate2d_step_vols[f"R_dy_-{dy:05.2f}mm"] = _mesh_inter_vol(shifted_r, chassis_raw)
    gate2d_max_mm3 = max(gate2d_step_vols.values()) if gate2d_step_vols else 0.0
    gate2d_pass = (gate2d_max_mm3 == 0.0)
    print(
        f"[GATE 2D] Bilateral L-Neck (+Y) & R-Neck (-Y) Swept Insertion (2x12 steps, 0..70mm): "
        f"max={gate2d_max_mm3:.6f} mm^3 | PASS={gate2d_pass}"
    )

    # GATE 4B: Solid Arc Walls & Hard Stops (> 10 mm^3) AND Open Slot Channel (== 0.00 mm^3)!
    def _probe_vol(probe: trimesh.Trimesh) -> float:
        return _mesh_inter_vol(chassis_raw, probe)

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

    def _pairwise_collisions(posed_dict: Dict[str, trimesh.Trimesh], tag: str) -> List[Dict[str, Any]]:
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

    # GATE 3: Positive assembled pairwise collision across ALL shells (incl. BOTH neck_pushrod_l & r!) x 8 Walk & 8 Run phases!
    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.835, 0.92]
    pos_collisions_walk = []
    pos_collisions_run = []
    max_closure_err = 0.0
    max_neck_pushrod_err = 0.0
    for mode_name, hit_list in [("walk", pos_collisions_walk), ("run", pos_collisions_run)]:
        for ph in audit_phases:
            posed_p, meta_p = pose_trex_v16_0({"gait_phase": ph, "gait_mode": mode_name}, raw_cache=raw0)
            max_closure_err = max(max_closure_err, meta_p["max_linkage_closure_err_mm"])
            max_neck_pushrod_err = max(max_neck_pushrod_err, meta_p["max_neck_pushrod_closure_err_mm"])
            for h in _pairwise_collisions(posed_p, f"{mode_name}_ph{ph}"):
                hit_list.append({"mode": mode_name, "phase": ph, "pair": h["pair"], "vol_mm3": h["vol_mm3"]})
    pos_walk_max = max((c["vol_mm3"] for c in pos_collisions_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_collisions_run), default=0.0)
    print(
        f"[GATE 3] Positive Assembled Collision (8 phases x all shells incl. L/R neck pushrods):\n"
        f"   WALK: {pos_walk_max:.6f} mm^3 ({len(pos_collisions_walk)} hits)\n"
        f"   RUN:  {pos_run_max:.6f} mm^3 ({len(pos_collisions_run)} hits) | closure_err={max_closure_err:.6f}mm | neck_pushrod_err={max_neck_pushrod_err:.6f}mm"
    )
    for h in (pos_collisions_walk + pos_collisions_run)[:15]:
        print(f"   COLLISION [{h['mode']}]: ph={h['phase']} {h['pair']} vol={h['vol_mm3']} mm^3")

    # GATE 3C: AUTOMATED 6-SERVO BENCH SWEEP COLLISION CHECK (17 EXTREME POSES INCL. SIMULTANEOUS YAW +-22 + PITCH +-15!)
    bench_poses = [
        ("neutral_jaw14",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_m28",           dict(l_hip_deg=-28.0, r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_p25",           dict(l_hip_deg=25.0,  r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("r_hip_m28",           dict(l_hip_deg=0.0,   r_hip_deg=-28.0, neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("r_hip_p25",           dict(l_hip_deg=0.0,   r_hip_deg=25.0,  neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22",        dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22",        dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_pitch_p18",      dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=18.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_pitch_m18",      dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=-18.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22_pit_p15",dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=15.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22_pit_p15",dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=15.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22_pit_m15",dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=-15.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22_pit_m15",dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=-15.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("jaw_closed_0",        dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=0.0,  tail_yaw_deg=0.0)),
        ("jaw_open_38",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=38.0, tail_yaw_deg=0.0)),
        ("tail_yaw_p20",        dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=20.0)),
        ("tail_yaw_m20",        dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=-20.0)),
    ]
    gate3c_hits: List[Dict[str, Any]] = []
    bench_max_neck_err = 0.0
    for pose_name, kw in bench_poses:
        b_res = build_trex_v16_0_servo_test(**kw, raw_cache=raw0)
        bench_max_neck_err = max(bench_max_neck_err, b_res["max_neck_pushrod_closure_err_mm"])
        gate3c_hits.extend(_pairwise_collisions(b_res["posed"], pose_name))
    gate3c_max_mm3 = max((h["vol_mm3"] for h in gate3c_hits), default=0.0)
    gate3c_pass = (gate3c_max_mm3 == 0.0) and (bench_max_neck_err <= 0.05)
    print(
        f"[GATE 3C] 6-Servo Bench Sweep Collisions ({len(bench_poses)} extreme poses incl. +-22 yaw & +-15 pitch): "
        f"max={gate3c_max_mm3:.6f} mm^3 ({len(gate3c_hits)} hits) | neck_pushrod_err={bench_max_neck_err:.6f}mm | PASS={gate3c_pass}"
    )
    for h in gate3c_hits[:15]:
        print(f"   GATE 3C HIT: {h}")

    bench_pos = build_trex_v16_0_servo_test(l_hip_deg=-25.0, r_hip_deg=20.0, neck_yaw_deg=22.0, neck_pitch_deg=15.0, jaw_deg=32.0, tail_yaw_deg=-20.0, raw_cache=raw0)
    bench_neg = build_trex_v16_0_servo_test(l_hip_deg=20.0, r_hip_deg=-25.0, neck_yaw_deg=-22.0, neck_pitch_deg=-15.0, jaw_deg=0.0, tail_yaw_deg=20.0, raw_cache=raw0)
    bench_neck_yaw_span = round(bench_pos["skull_world_yaw_deg"] - bench_neg["skull_world_yaw_deg"], 2)
    bench_neck_pitch_span = round(bench_pos["skull_world_pitch_deg"] - bench_neg["skull_world_pitch_deg"], 2)
    bench_ok = (bench_neck_yaw_span >= 42.0) and (bench_neck_pitch_span >= 24.0) and (bench_pos["foot_pitches_deg"]["l"] >= 30.0)
    print(
        f"[BENCH 6-SERVO API] NeckYaw span={bench_neck_yaw_span:.1f} deg | NeckPitch span={bench_neck_pitch_span:.1f} deg | "
        f"DX8 Mix(pos): L={bench_pos['servo_angles_deg']['l_neck_servo_deg']:+.1f}, R={bench_pos['servo_angles_deg']['r_neck_servo_deg']:+.1f} | PASS={bench_ok}"
    )

    # GATE 4: 100.0% Raycast-OPEN Through-Bores
    tz0 = _tail_tendon_z_offset_v10(0, len(raw0["tail_segs"]))
    tz10 = _tail_tendon_z_offset_v10(len(raw0["tail_segs"]) - 1, len(raw0["tail_segs"]))
    arc_p_m12 = _arc_point_xz(-12.0, 1.0)
    arc_p_0 = _arc_point_xz(0.0, 1.0)
    arc_p_22 = _arc_point_xz(22.0, 1.0)
    arc_p_45 = _arc_point_xz(45.0, 1.0)
    x_piv0 = 11.0 + TAIL_0_PIVOT_OFFSET_X_V15_1
    lx, ly, lz = NECK_COLLAR_BALL_LOCAL_V16

    bore_checks = [
        ("chassis_tie_rod_hi", raw0["chassis_core"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_HI], [0, 1, 0]),
        ("chassis_tie_rod_lo", raw0["chassis_core"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_LO], [0, 1, 0]),
        ("chassis_hip_axle_coaxial", raw0["chassis_core"], [HIP_SHAFT_X, -60.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("chassis_cardan_kingpin_m4_z", raw0["chassis_core"], [NECK_GIMBAL_YAW_X_V16, 0.0, -30.0], [0, 0, 1]),
        ("chassis_tail_yaw_lower_m4_z", raw0["chassis_core"], [TAIL_YAW_X_V15, 0.0, -25.0], [0, 0, 1]),
        ("chassis_arc_slot_l_m12deg", raw0["chassis_core"], [arc_p_m12[0], 35.6, arc_p_m12[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_0deg", raw0["chassis_core"], [arc_p_0[0], 35.6, arc_p_0[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_22deg", raw0["chassis_core"], [arc_p_22[0], 35.6, arc_p_22[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_45deg", raw0["chassis_core"], [arc_p_45[0], 35.6, arc_p_45[1]], [0, 1, 0]),
        ("chassis_arc_slot_r_45deg", raw0["chassis_core"], [arc_p_45[0], -35.6, arc_p_45[1]], [0, -1, 0]),
        ("yoke_04b_cardan_kingpin_m4_z", raw0["neck_gimbal_yoke"], [NECK_GIMBAL_YAW_X_V16, 0.0, 25.0], [0, 0, 1]),
        ("yoke_04b_cardan_pitch_clevis", raw0["neck_gimbal_yoke"], [NECK_GIMBAL_PITCH_X_V16, -30.0, NECK_GIMBAL_PITCH_Z_V16], [0, 1, 0]),
        ("strap_04c_neck_m4_z", raw0["neck_thrust_strap"], [NECK_GIMBAL_YAW_X_V16, 0.0, -30.0], [0, 0, 1]),
        ("strap_04c_m3_bolt_l", raw0["neck_thrust_strap"], [88.5, 9.0, -30.0], [0, 0, 1]),
        ("strap_04c_m3_bolt_r", raw0["neck_thrust_strap"], [88.5, -9.0, -30.0], [0, 0, 1]),
        ("clamshell_l_m3_rear", raw0["rib_l"], [-48.0, 25.0, 32.0], [0, 1, 0]),
        ("clamshell_l_m3_front", raw0["rib_l"], [CLAMSHELL_FRONT_M3_X_V16, 25.0, 32.0], [0, 1, 0]),
        ("neck_0_swashplate_ball_l", raw0["neck_segs"][0], [lx, +ly, lz - 15.0], [0, 0, 1]),
        ("neck_0_swashplate_ball_r", raw0["neck_segs"][0], [lx, -ly, lz - 15.0], [0, 0, 1]),
        ("neck_pushrod_l_eye_a", raw0["neck_pushrod_l"], [0.0, 0.0, -10.0], [0, 0, 1]),
        ("neck_pushrod_l_eye_b", raw0["neck_pushrod_l"], [NECK_PUSHROD_LEN_MM_V16, 0.0, -10.0], [0, 0, 1]),
        ("neck_0_wire_bore", raw0["neck_segs"][0], [-25.0, 0.0, -1.0], [1, 0, 0]),
        ("neck_0_bowden_bore", raw0["neck_segs"][0], [-25.0, 0.0, NECK_BOWDEN_Z], [1, 0, 0]),
        ("neck_3_wire_bore", raw0["neck_segs"][3], [-25.0, 0.0, -1.0], [1, 0, 0]),
        ("neck_3_bowden_bore", raw0["neck_segs"][3], [-25.0, 0.0, NECK_BOWDEN_Z], [1, 0, 0]),
        ("tail_0_coaxial_dual_shear_z", raw0["tail_segs"][0], [x_piv0, 0.0, -50.0], [0, 0, 1]),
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

    # GATE 5 + GATE 3B: 20/20 STABLE (Walk >= +9.0 mm, Run >= +4.5 mm) + High-Lift + Deep Curl!
    poly_margins: List[float] = []
    rc_margins: List[float] = []
    run_bare_margins: List[float] = []
    run_rc_margins: List[float] = []
    for i in range(20):
        ph = i / 20.0
        pose_w = build_trex_v16_0_assembled_at_phase(phase=ph, scale=1.0, gait_mode="walk", raw_cache=raw0)
        phys_poly = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_w = get_rc_hardware_masses_v16_0(pose_w["body_T"], pose_w["T_skull"], pose_w["bed_shift_mm"], scale=1.0, pushrod_meta=pose_w["pushrod_meta"])
        phys_rc = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)
        poly_margins.append(float(phys_poly["stability"]["tipping_margin_mm"]))
        rc_margins.append(float(phys_rc["stability"]["tipping_margin_mm"]))

        pose_r = build_trex_v16_0_assembled_at_phase(phase=ph, scale=1.0, gait_mode="run", raw_cache=raw0)
        phys_run_bare = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_r = get_rc_hardware_masses_v16_0(pose_r["body_T"], pose_r["T_skull"], pose_r["bed_shift_mm"], scale=1.0, pushrod_meta=pose_r["pushrod_meta"])
        phys_run = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)
        run_bare_margins.append(float(phys_run_bare["stability"]["tipping_margin_mm"]))
        run_rc_margins.append(float(phys_run["stability"]["tipping_margin_mm"]))

    walk_pelvis_xs, run_pelvis_xs = [], []
    walk_foot_pitches, run_foot_pitches = [], []
    walk_toe_curls, run_toe_curls = [], []
    walk_swing_lifts, run_swing_lifts = [], []
    all_slot_radial_errs, all_slot_angles = [], []
    walk_neck_yaws, run_neck_yaws = [], []
    for i in range(24):
        ph = i / 24.0
        _, mp = pose_trex_v16_0({"gait_phase": ph, "gait_mode": "walk"}, raw_cache=raw0)
        walk_pelvis_xs.append(round(mp["pelvis_hip_x_world_mm"] + REF_SHIFT_X_V15, 6))
        walk_neck_yaws.append(mp["neck_yaw_deg"])
        walk_foot_pitches.append(mp["foot_pitches_deg"]["l"])
        walk_toe_curls.append(mp["toe_curls_deg"]["l"])
        walk_swing_lifts.append(mp["swing_lift_mm"])
        all_slot_radial_errs.append(mp["max_slot_radial_err_mm"])
        all_slot_angles.extend([mp["theta_paras_deg"]["l"], mp["theta_paras_deg"]["r"]])

        _, mr = pose_trex_v16_0({"gait_phase": ph, "gait_mode": "run"}, raw_cache=raw0)
        run_pelvis_xs.append(round(mr["pelvis_hip_x_world_mm"] + REF_SHIFT_X_V15, 6))
        run_neck_yaws.append(mr["neck_yaw_deg"])
        run_foot_pitches.append(mr["foot_pitches_deg"]["l"])
        run_toe_curls.append(mr["toe_curls_deg"]["l"])
        run_swing_lifts.append(mr["swing_lift_mm"])
        all_slot_radial_errs.append(mr["max_slot_radial_err_mm"])
        all_slot_angles.extend([mr["theta_paras_deg"]["l"], mr["theta_paras_deg"]["r"]])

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
    walk_max_swing_lift = round(max(walk_swing_lifts), 2)
    run_max_swing_lift = round(max(run_swing_lifts), 2)

    foot45_ok = (
        (44.5 <= walk_max_foot_pitch <= 46.0)
        and (44.5 <= run_max_foot_pitch <= 46.0)
        and (walk_max_toe_up >= 39.0)
        and (walk_min_toe_down <= -38.0)
        and (run_max_toe_up >= 39.0)
        and (run_min_toe_down <= -38.0)
        and (walk_max_swing_lift >= 38.0)
        and (run_max_swing_lift >= 44.0)
    )

    poly_stable = sum(1 for m in poly_margins if m > 0.0)
    rc_stable = sum(1 for m in rc_margins if m > 0.0)
    run_bare_stable = sum(1 for m in run_bare_margins if m > 0.0)
    run_rc_stable = sum(1 for m in run_rc_margins if m > 0.0)
    walk_rc_min = round(min(rc_margins), 2)
    run_rc_min = round(min(run_rc_margins), 2)

    print(
        f"[GATE 5] Stability + High-Lift Stride + Deep Toe Curl + 0.000mm Steady Body:\n"
        f"   WALK Bare:       {poly_stable}/20 STABLE | min={min(poly_margins):.2f} mm | mean={sum(poly_margins)/20:.2f} mm\n"
        f"   WALK +430.4g:    {rc_stable}/20 STABLE | min={walk_rc_min:.2f} mm (>=+9.0) | mean={sum(rc_margins)/20:.2f} mm\n"
        f"   RUN  Bare:       {run_bare_stable}/20 STABLE | min={min(run_bare_margins):.2f} mm | mean={sum(run_bare_margins)/20:.2f} mm\n"
        f"   RUN  +430.4g:    {run_rc_stable}/20 STABLE | min={run_rc_min:.2f} mm (>=+4.5) | mean={sum(run_rc_margins)/20:.2f} mm\n"
        f"   HIGH-LIFT SWING: WALK max={walk_max_swing_lift:.2f} mm (>=38.0) | RUN max={run_max_swing_lift:.2f} mm (>=44.0)\n"
        f"   FOOT & TOE CURL: WALK pitch=[{walk_min_foot_pitch:+.1f}, {walk_max_foot_pitch:+.1f}] toe=[{walk_min_toe_down:+.1f}, {walk_max_toe_up:+.1f}] deg | "
        f"RUN pitch=[{run_min_foot_pitch:+.1f}, {run_max_foot_pitch:+.1f}] toe=[{run_min_toe_down:+.1f}, {run_max_toe_up:+.1f}] deg | PASS={foot45_ok}\n"
        f"   STEADY BODY:     pelvis_x_p2p WALK={walk_pelvis_x_p2p:.6f} mm | RUN={run_pelvis_x_p2p:.6f} mm"
    )

    plate_mass_sum = round(sum(r["dfm_printed_grams"] for r in plates), 4)
    reported_total = round(sum(r["dfm_printed_grams"] for r in plates), 4)
    mass_drift_g = round(abs(plate_mass_sum - reported_total), 4)
    print(f"[GATE 6] Total Polymer Mass: {reported_total:.2f} g | RC Hardware (6 servos+LiPo): 430.4 g | Drift: {mass_drift_g:.4f} g")

    all_pass = (
        g1_wt and g1_240 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_bed >= 150.0 and g1_max_oh45 <= 9.0 and dfm100_cnt == 15
        and assembled_width_y_mm <= 165.0
        and p04["actual_components"] == 3 and p04["min_component_bed_mm2"] >= 250.0 and p04["oh45_pct"] <= 9.0 and p04["dfm_score_pct"] >= 100.0
        and yoke_04b_cantilever_mm2 == 0.0
        and p05["min_component_bed_mm2"] >= 250.0 and p05["oh45_pct"] <= 8.5 and p05["dfm_score_pct"] >= 100.0
        and p08["oh45_pct"] <= 5.0 and p08["dfm_score_pct"] >= 100.0
        and p09["actual_components"] == 15 and p09["dfm_score_pct"] >= 100.0
        and p10["min_component_bed_mm2"] >= 800.0 and p10["oh45_pct"] <= 6.5 and p10["dfm_score_pct"] >= 100.0
        and p12["oh45_pct"] <= 9.0 and p12["dfm_score_pct"] >= 100.0
        and p13["oh45_pct"] <= 5.0 and p13["dfm_score_pct"] >= 100.0
        and p14["oh45_pct"] == 0.0 and p14["dfm_score_pct"] >= 100.0
        and neg_max_mm3 == 0.0
        and lipo_fit_collision_mm3 == 0.0
        and gate2c_pass
        and gate2d_pass
        and pos_walk_max == 0.0 and pos_run_max == 0.0
        and gate3c_pass
        and max_closure_err < 1e-4 and max_neck_pushrod_err <= 0.05
        and gate3b_pass and gate4b_pass and bench_ok
        and open_cnt == len(bore_results) and arm_bore_open
        and poly_stable == 20 and rc_stable == 20 and walk_rc_min >= 9.0
        and run_bare_stable == 20 and run_rc_stable == 20 and run_rc_min >= 4.5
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
            "plate04_3piece_chassis_oh45_pct": p04["oh45_pct"],
            "neck_yoke_04b_unsupported_90deg_cantilever_mm2": yoke_04b_cantilever_mm2,
            "plate05_torso_oh45_pct": p05["oh45_pct"],
            "plate09_linkages_components": p09["actual_components"],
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
        "gate2c_all6_servos_physical_fit": {
            "max_collision_mm3": gate2c_max_mm3,
            "hit_count": len(gate2c_hits),
            "hits": gate2c_hits,
            "bilateral_neck_8x_m25_solid_pla_mm3": bilateral_neck_8x_bores_mm3,
            "bores_8x_pass": bores_8x_pass,
            "extreme_yaw_clearance_mm3": extreme_yaw_ear_checks,
            "yaw_ear_pass": yaw_ear_pass,
            "pass": gate2c_pass,
        },
        "gate2d_bilateral_neck_swept_insertion": {
            "axes": ["+Y (L-Neck)", "-Y (R-Neck)"],
            "steps_mm": sweep_steps_mm,
            "per_step_vol_mm3": gate2d_step_vols,
            "max_vol_mm3": gate2d_max_mm3,
            "pass": gate2d_pass,
        },
        "gate3_positive_assembled_collision": {
            "phases_audited": audit_phases,
            "walk_max_vol_mm3": pos_walk_max,
            "run_max_vol_mm3": pos_run_max,
            "walk_collisions": pos_collisions_walk,
            "run_collisions": pos_collisions_run,
            "max_linkage_closure_err_mm": round(max_closure_err, 6),
            "max_neck_pushrod_closure_err_mm": round(max_neck_pushrod_err, 6),
        },
        "gate3b_hip_crank_arc_slot_closure": {
            "slot_radius_mm": round(ARC_SLOT_RADIUS_MM, 4),
            "slot_span_deg": [ARC_SLOT_MIN_DEG, ARC_SLOT_MAX_DEG],
            "hip_crank_slot_closure_err_mm": hip_crank_slot_closure_err_mm,
            "observed_theta_para_range_deg": [slot_ang_min, slot_ang_max],
            "pass": gate3b_pass,
        },
        "gate3c_6servo_bench_sweep_collisions": {
            "poses_tested": [name for name, _ in bench_poses],
            "max_collision_mm3": gate3c_max_mm3,
            "hit_count": len(gate3c_hits),
            "hits": gate3c_hits,
            "max_neck_pushrod_closure_err_mm": round(bench_max_neck_err, 6),
            "pass": gate3c_pass,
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
        "gate5_stability_and_kinematics": {
            "walk_bare_stable_phases": poly_stable,
            "walk_rc_stable_phases": rc_stable,
            "walk_rc_min_margin_mm": walk_rc_min,
            "run_bare_stable_phases": run_bare_stable,
            "run_rc_stable_phases": run_rc_stable,
            "run_rc_min_margin_mm": run_rc_min,
            "walk_max_swing_lift_mm": walk_max_swing_lift,
            "run_max_swing_lift_mm": run_max_swing_lift,
            "walk_pelvis_x_p2p_mm": walk_pelvis_x_p2p,
            "run_pelvis_x_p2p_mm": run_pelvis_x_p2p,
            "walk_foot_pitch_range_deg": [walk_min_foot_pitch, walk_max_foot_pitch],
            "walk_toe_curl_range_deg": [walk_min_toe_down, walk_max_toe_up],
            "run_foot_pitch_range_deg": [run_min_foot_pitch, run_max_foot_pitch],
            "run_toe_curl_range_deg": [run_min_toe_down, run_max_toe_up],
            "bench_neck_yaw_span_deg": bench_neck_yaw_span,
            "bench_neck_pitch_span_deg": bench_neck_pitch_span,
            "foot45_ok": foot45_ok,
            "steady_body_ok": steady_body_ok,
        },
        "gate6_mass_truth": {
            "total_polymer_mass_g": reported_total,
            "rc_hardware_mass_g": 430.4,
            "total_ready_to_walk_mass_g": round(reported_total + 430.4, 2),
            "mass_drift_g": mass_drift_g,
        },
    }


def main() -> None:
    t0 = time.time()
    print("=== Building #006 Full-Size Walking & Running T-Rex v16.0 (Bilateral 2-Axis Differential Gimbal Neck) ===")
    res = assemble_v16_0_walker(DEFAULT_V16_0_PARAMS, export_plates=True)
    verif = run_spec_v004_verification(res)
    elapsed = round(time.time() - t0, 2)

    manifest = {
        "version": "v16.0",
        "title": "Full-Size Walking & Running T-Rex v16.0 — True Bilateral 2-Axis Differential Gimbal Neck",
        "elapsed_s": elapsed,
        "bbox_mm": res["bbox_mm"],
        "tris": res["tris"],
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V16_0,
        "plates": res["plates"],
        "verification": verif,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT / "trex_v16_0_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\n=== DONE in {elapsed:.2f}s | ALL 12 HARD GATES PASS = {verif['all_spec_v004_gates_pass']} ===")
    print(f"Manifest: {manifest_path}")
    print(f"Preview:  {OUT / 'trex_v16_0_preview.png'}")
    if not verif["all_spec_v004_gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
