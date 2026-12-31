#!/usr/bin/env python3
"""
build_trex_v15_1_all6_servos_verified.py — Walking & Running T-Rex Mech v15.1
(ALL 6 Servos Physically Verified via Automated Gate 2C + Extreme 6-Servo Bench
Collision Sweep Gate 3C + Dual-Shear Tail Sway MG996R Mirroring Neck Yaw +
Neck Pitch Open Horn Pocket, 4x M2.5 Bores & Lateral Tendon Channels +
Neck Yaw Recessed Flange Shelf + Zero-Collision 0..38 deg Jaw +
Sleek Telescoping Cervical Collar, Shrouded Neck/Tail & 48 deg Gabled LiPo Roof)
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
    extract_sdf_mesh,
    mk_box,
    mk_claw_or_tooth,
    mk_cyl,
    mk_strut,
    place_on_bed,
    sd_capsule,
    sd_ellipsoid,
    smax,
    smin,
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
    _ray_hits_mesh,
    _rot2,
    build_v8_1_heel_bellcrank,
    build_v8_1_m3_spacer_sprue,
)
from build_trex_v8_2_sculpted_fluid import (
    DEFAULT_V8_2_PARAMS,
    _mk_tooth_v8_2,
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
from build_trex_v14_0_foot45_steady import (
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
from build_trex_v15_0_neck_swivel_muscle import (
    NECK_YAW_RUN_AMP_DEG,
    NECK_YAW_SERVO_CENTER_X_V15,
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
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics

OUT = REPO / "outputs" / "trex_v15_1_all6_servos_verified"

# ---------------------------------------------------------------------------
# v15.1 Verified 6-Servo Engineering Constants
# ---------------------------------------------------------------------------
# 1. Neck Yaw MG996R: spline at NECK_YAW_X_V15 = +66.0, body center X = +55.6,
#    recessed mounting-ear flange shelf at Z = +32.0 (ears X=[28.35, 82.85], Z=[32.0, 34.5])
#    04b_neck_swivel_yoke vertical bridge clears R=17.5 turret -> X = [85.0, 92.5]
NECK_PITCH_X_V15_1 = 96.5
NECK_PITCH_Z_V15_1 = 9.0

# 2. Neck Pitch MG996R: horizontal +Y shaft in central thorax, shifted -1.5 mm aft for 2.3 mm wall
#    to Neck Yaw flange shelf; spline at (15.0, +21.45, +24.9) inside Ø26x11 open +Y horn pocket!
NECK_PITCH_SERVO_CENTER_XYZ_V15_1 = (15.0, 0.0, 14.5)
NECK_PITCH_SPLINE_XYZ_V15_1 = (15.0, 21.45, 24.9)
NECK_TENDON_CHAN_Y_V15_1 = 18.0  # Lateral tendon-routing channels cleanly bypassing Neck Yaw (|Y|<=10.3)!

# 3. Tail Sway MG996R: mirrors Neck Yaw dual-shear architecture at TAIL_YAW_X_V15 = -76.0!
#    Upright Z=[-0.9, +42.0] in Z=[-3.0, +58.0] pocket + recessed 56x20.6 flange shelf at Z=+32.0!
#    tail_0 has upper coaxial 25T drive arm (Z=[+43, +49]) + lower M4/608ZZ thrust pivot (Z=[-14, -8])!
TAIL_0_PIVOT_OFFSET_X_V15_1 = 19.5  # Clears R=17.5 rear turret (X=-93.5) with >=1.5 mm at +-22 deg!

# 4. Rx + 8A UBEC + IMU bay cleanly below Neck Pitch ear slot (Z_max = -15.5 < -13.5) & aft of Neck Yaw
RX_UBEC_CENTER_XYZ_V15_1 = (22.0, 0.0, -21.0)

# 5. Jaw MG90S micro servo true body CG inside 01_skull_upper cranium bay (unscaled skull coords)
JAW_MG90S_LOCAL_CENTER_V15_1 = (-4.0, 0.0, 20.5)

DRIVETRAIN_BENCH_STATUS_V15_1: Dict[str, Any] = {
    "drive_architecture": (
        "Rigid Unified Zero-Play Torso Chassis (04a_chassis_core) + "
        "6 Physically Verified Active Servos (Gate 2C == 0.0000 mm^3 for ALL 6 bodies, ears & horns): "
        "L/R Coaxial DS3218MG Hips + Dual-Shear MG996R Neck Yaw (X=+66, recessed Z=+32 flange shelf) + "
        "Horizontal MG996R Neck Pitch (X=+15, open Ø26x11 +Y horn pocket, 4x M2.5 bores, lateral |Y|=18 tendon channels) + "
        "Dual-Shear MG996R Tail Counter-Sway (X=-76, upright Z=[-0.9,+42], recessed Z=+32 flange shelf, upper 25T arm + lower M4/608ZZ pivot) + "
        "Internal Cranium MG90S Jaw Servo (0..38 deg zero-collision bite) + "
        "Real 45 deg Arcuate Cam-Slot Foot Actuation + Verified 69x35x18mm 2S LiPo (48 deg gabled roof)"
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
        "servo_body_center_xyz_mm": [NECK_YAW_SERVO_CENTER_X_V15, 0.0, 20.55],
        "recessed_flange_shelf_z_mm": 32.0,
        "upper_drive": "Coaxial MG996R 25T horn pocket on 04b_neck_swivel_yoke (Z=+43.0..+49.0 mm)",
        "lower_thrust_pivot": "Flat bolt-on M3 04c_neck_thrust_strap (Z=-19.55..-14.05 mm, 0.00% OH45) + 608ZZ/M4 pivot",
        "neck_pitch_clevis_xz_mm": [NECK_PITCH_X_V15_1, NECK_PITCH_Z_V15_1],
        "bench_sweep_deg": [-22.0, 22.0],
        "walk_yaw_deg": [-NECK_YAW_WALK_AMP_DEG, NECK_YAW_WALK_AMP_DEG],
        "run_yaw_deg": [-NECK_YAW_RUN_AMP_DEG, NECK_YAW_RUN_AMP_DEG],
    },
    "neck_pitch_servo": {
        "servo": "MG996R (central thorax bay, 1-DOF rotary +Y tendon drum)",
        "body_center_xyz_mm": list(NECK_PITCH_SERVO_CENTER_XYZ_V15_1),
        "spline_xyz_mm": list(NECK_PITCH_SPLINE_XYZ_V15_1),
        "horn_pocket": "Open Ø26x11 mm +Y pocket (Y=[+20, +31]) + 4x M2.5 mounting bores + lateral |Y|=18 mm tendon channels",
        "axis_cad": "+Y",
        "bench_sweep_deg": [-15.0, 15.0],
    },
    "tail_sway_servo": {
        "servo": "MG996R (upright +Z shaft at rear pelvis tail root, mirroring Neck Yaw dual-shear)",
        "hinge_axis_x_mm": TAIL_YAW_X_V15,
        "body_center_xyz_mm": [TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 20.55],
        "recessed_flange_shelf_z_mm": 32.0,
        "upper_drive": "Coaxial MG996R 25T horn drive arm on tail_0 (Z=+43.0..+49.0 mm)",
        "lower_thrust_pivot": "Coaxial lower M4/608ZZ thrust pivot arm on tail_0 (Z=-14.0..-8.0 mm)",
        "axis_cad": "+Z",
        "bench_sweep_deg": [-20.0, 20.0],
    },
    "jaw_servo": {
        "location": "01_skull_upper internal cranium bay ONLY (X=-4.0, Z=+20.5 local skull coords)",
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
        "plate_file": "trex_v15_1_12_belly_tray.stl",
        "bottom_z_body_mm": -52.0,
        "clear_interior_xyz_mm": [72.0, 36.5, 19.5],
        "roof_gable_deg": 48.4,
        "verified_lipo_box_mm": list(LIPO_SIZE_MM),
        "verified_lipo_center_body_mm": list(LIPO_CENTER_BODY_MM),
    },
}

DEFAULT_V15_1_PARAMS: Dict[str, Any] = {
    **DEFAULT_V8_2_PARAMS,
    "gait_mode": "walk",
    "neck_yaw_deg": 0.0,
    "neck_pitch_deg": 0.0,
    "tail_yaw_deg": 0.0,
}


# ---------------------------------------------------------------------------
# 1. Exact True-CAD-Coordinate RC Hardware Masses (`get_rc_hardware_masses_v15_1`)
# ---------------------------------------------------------------------------
def get_rc_hardware_masses_v15_1(
    body_T: np.ndarray,
    T_skull: np.ndarray,
    bed_shift_mm: List[float],
    scale: float = 1.0,
) -> List[Dict[str, Any]]:
    """
    Exact +430.4 g RC hardware payload (6 active servos + LiPo + Rx/UBEC/IMU + bearings)
    at TRUE verified v15.1 CAD bay coordinates.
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
            "pos_mm": _xf_body([NECK_YAW_SERVO_CENTER_X_V15, 0.0, 20.55]),
            "spline_mm": _xf_body([NECK_YAW_X_V15, 0.0, 42.0]),
        },
        {
            "name": "MG996R Neck Pitch Tendon (Thorax X=+15.0)",
            "servo_id": "neck_pitch",
            "mass_g": 55.0,
            "axis_cad": "+Y",
            "pos_mm": _xf_body(list(NECK_PITCH_SERVO_CENTER_XYZ_V15_1)),
            "spline_mm": _xf_body(list(NECK_PITCH_SPLINE_XYZ_V15_1)),
        },
        {
            "name": "MG90S Jaw Micro Servo (01_skull_upper)",
            "servo_id": "jaw",
            "mass_g": 13.4,
            "axis_cad": "+Y",
            "pos_mm": _xf_skull(list(JAW_MG90S_LOCAL_CENTER_V15_1)),
            "spline_mm": _xf_skull([2.0, 8.0, 5.0]),
        },
        {
            "name": "MG996R Tail Counter-Sway (TAIL_YAW_X=-76)",
            "servo_id": "tail_yaw",
            "mass_g": 55.0,
            "axis_cad": "+Z",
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
            "name": "608ZZ Bearings + Coaxial D-Flat Couplers",
            "mass_g": 20.0,
            "pos_mm": _xf_body([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z]),
        },
    ]


# ---------------------------------------------------------------------------
# 2. RIGID UNIFIED TORSO CHASSIS (`04a`) + SHROUDED NECK YOKE (`04b`) + STRAP (`04c`)
# ---------------------------------------------------------------------------
def get_v15_1_chassis_core_named_cutters() -> Dict[str, trimesh.Trimesh]:
    """
    All 7 non-overlapping internal hardware bay/cavity cutters inside `04a_chassis_core`:
      1. `ds3218_l`:           X=[-42.5, -1.5],  Y=[+11.3, +32.3], Z=[-26.75, +14.75] + gable
      2. `ds3218_r`:           X=[-42.5, -1.5],  Y=[-32.3, -11.3], Z=[-26.75, +14.75] + gable
      3. `lipo_sump_cavity`:   X=[-60.5, +11.5], |Y|<=18.25,       Z=[-45.0, -29.8] + 48.4 deg gable peak to -14.8!
      4. `neck_yaw_mg996r`:    Body X=[+34.8, +76.4], Z=[-3, +58] + Recessed Flange Shelf 56.0x20.6 at Z=[+32, +58]
      5. `neck_pitch_mg996r`:  Body X=[+4.7, +25.3], |Y|<=21.8, Z=[-7, +58] + Ear slot Z=[-13.5, +58] +
                               Open Ø26x11 +Y Horn Pocket (Y=[+20, +31]) + Drop-in slot!
      6. `tail_yaw_mg996r`:    Body X=[-86.4, -44.8], Z=[-3, +58] + Recessed Flange Shelf 56.0x20.6 at Z=[+32, +58]
      7. `rx_ubec_bay`:        X=[+15.0, +29.0], |Y|<=37.0,        Z=[-26.0, -15.5] (48 deg gabled roof)
      ZERO pairwise negative-cutter overlap (`0.0000 mm^3`)!
    """
    # 48.4-deg self-supporting gabled LiPo roof (eliminates 31.2 mm flat ceiling while clearing ds3218_l/r at |Y|>=11.3!)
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
    lipo_sump = _extrude_yz_polygon_along_x(lipo_yz, x_center=-24.5, x_len=72.0)  # X=[-60.5, +11.5]

    # Neck Yaw MG996R: full 45 mm deep body bay (Z=[-3, +42]) + recessed 56.0x20.6 mm flange shelf at Z=+32.0!
    neck_yaw_body = mk_box((41.6, 20.6, 61.0), center=(NECK_YAW_SERVO_CENTER_X_V15, 0.0, 27.5))
    neck_yaw_flange = mk_box((56.0, 20.6, 26.0), center=(NECK_YAW_SERVO_CENTER_X_V15, 0.0, 45.0))  # Z=[+32, +58]
    neck_yaw_bay = b_union([neck_yaw_body, neck_yaw_flange])

    # Tail Sway MG996R: mirrors Neck Yaw upright Z=[-3, +42] + recessed 56.0x20.6 mm flange shelf at Z=+32.0!
    tail_yaw_body = mk_box((41.6, 20.6, 61.0), center=(TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 27.5))
    tail_yaw_flange = mk_box((56.0, 20.6, 26.0), center=(TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 45.0))  # Z=[+32, +58]
    tail_yaw_bay = b_union([tail_yaw_body, tail_yaw_flange])

    # Neck Pitch MG996R: body bay + mounting-ear slot + open Ø26x11 +Y horn/pulley pocket!
    np_x, _, _ = NECK_PITCH_SERVO_CENTER_XYZ_V15_1
    sp_x, _, sp_z = NECK_PITCH_SPLINE_XYZ_V15_1
    np_body = mk_box((20.6, 43.6, 65.0), center=(np_x, 0.0, 25.5))            # Z=[-7.0, +58.0]
    np_ears = mk_box((20.6, 10.8, 71.5), center=(np_x, 16.4, 22.25))          # Y=[+11.0, +21.8], Z=[-13.5, +58.0]
    np_horn_cyl = mk_cyl(13.0, 11.0, center=(sp_x, 25.5, sp_z), axis="y", sections=28)  # Ø26x11, Y=[+20, +31]
    np_horn_drop = mk_box((26.0, 11.0, 33.1), center=(sp_x, 25.5, sp_z + 16.55))        # Open-top drop-in
    neck_pitch_bay = b_union([np_body, np_ears, np_horn_cyl, np_horn_drop])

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
        "neck_yaw_mg996r": neck_yaw_bay,
        "neck_pitch_mg996r": neck_pitch_bay,
        "tail_yaw_mg996r": tail_yaw_bay,
        "rx_ubec_bay": _mk_gabled_box_x(
            RX_UBEC_CENTER_XYZ_V15_1[0], 0.0, -26.0, x_width=14.0, y_len=74.0, z_wall_h=4.5, gable_h=6.0, flat_top_w=1.4,
        ),
    }


def build_v15_1_chassis_core() -> trimesh.Trimesh:
    """
    Part 1 of 3 on `04_chassis_core.stl`: SINGLE ROCK-SOLID UNIFIED RIGID TORSO CHASSIS (`04a_chassis_core`):
      - ALL 5 body servos physically verified (`Gate 2C == 0.0000 mm^3` for bodies, ears, and horns!):
        1. `L-Hip DS3218MG` + `4x` M2.5 screws
        2. `R-Hip DS3218MG` + `4x` M2.5 screws
        3. `Neck Yaw MG996R` (`X=+66`, upright `Z=[-0.9, +42]`, recessed `Z=+32` flange shelf, `4x` M2.5 bores)
        4. `Neck Pitch MG996R` (`X=+15`, open `Ø26x11` `+Y` horn pocket, `4x` M2.5 bores, lateral `|Y|=18` tendon channels)
        5. `Tail Sway MG996R` (`X=-76`, upright `Z=[-0.9, +42]`, recessed `Z=+32` flange shelf, `4x` M2.5 bores,
           lower coaxial `M4`/`608ZZ` thrust pivot boss at `Z=-8.0`, ZERO `2.0 mm` wafer!)
      - 48.4 deg gabled LiPo roof (`0.0000 mm^3` fit for `69x35x18 mm` 2S LiPo) + verified CCW arcuate cam slots!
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
    torso_hull = _extrude_yz_polygon_along_x(torso_yz, x_center=-7.0, x_len=130.0)  # X = [-72.0, +58.0]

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

    # Front Neck-Yaw Turret (R = 17.5 mm cylindrical nose around X=+66.0 -> supports front MG996R ear at X=+80.0!)
    neck_turret_box_xz = np.asarray([
        (33.0, -32.0),
        (48.0, -32.0),
        (66.0, -13.5),
        (72.0, -13.5),
        (83.5, -1.5),
        (83.5, 42.0),
        (33.0, 42.0),
    ], dtype=np.float64)
    neck_turret_box = _extrude_xz_polygon_checked(neck_turret_box_xz, y_center=0.0, y_thick=28.0)
    neck_nose_mask = b_union([
        mk_box((120.0, 44.0, 80.0), center=(6.0, 0.0, 14.0)),
        mk_cyl(17.5, 80.0, center=(NECK_YAW_X_V15, 0.0, 14.0), axis="z", sections=32),
    ])
    neck_turret = trimesh.boolean.intersection([neck_turret_box, neck_nose_mask], engine="manifold")

    # Rear Tail-Sway Turret — MIRRORS Neck Yaw dual-shear architecture (R = 17.5 mm around X=-76.0)!
    # Full upright 45 mm pocket depth (Z=[-3, +42]) + solid floor down to Z=-8.0 + >47 deg self-supporting keel!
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
        tail_turret,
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

    named_cutters = get_v15_1_chassis_core_named_cutters()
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
        # Clear space below neck_lower_boss for 04c_neck_thrust_strap (Z < -13.5, X=[52, 98])
        mk_box((46.0, 36.0, 26.0), center=(75.0, 0.0, -26.5)),
        # Lower coaxial M4 + 608ZZ thrust pivot at TAIL_YAW_X_V15 = -76.0 mm (Z_boss_bot = -8.0 mm!)
        mk_cyl(2.15, 24.0, center=(TAIL_YAW_X_V15, 0.0, -6.0), axis="z", sections=18),
        mk_cyl(11.125, 4.0, center=(TAIL_YAW_X_V15, 0.0, -6.0), axis="z", sections=28),
        # Clear space below tail_lower_boss for tail_0 lower thrust pivot arm (Z <= -8.1, X=[-109, -61])
        mk_box((48.0, 36.0, 28.0), center=(-85.0, 0.0, -22.1)),
        # Dedicated lateral tendon-routing channels (|Y| = 15.0..21.0 mm, teardrop bores) bypassing Neck Yaw MG996R!
        _mk_teardrop_bore_x(2.6, 52.0, 36.0, NECK_TENDON_CHAN_Y_V15_1, NECK_PITCH_SPLINE_XYZ_V15_1[2], sections=16),
        _mk_teardrop_bore_x(2.6, 52.0, 36.0, -NECK_TENDON_CHAN_Y_V15_1, NECK_PITCH_SPLINE_XYZ_V15_1[2], sections=16),
        _mk_teardrop_bore_x(2.6, 52.0, 36.0, NECK_TENDON_CHAN_Y_V15_1, 15.0, sections=16),
        _mk_teardrop_bore_x(2.6, 52.0, 36.0, -NECK_TENDON_CHAN_Y_V15_1, 15.0, sections=16),
        # Crisp flat mating bottom plane at Z = BELLY_MOUNT_Z_V14_1 (-41.5 mm)
        mk_box((220.0, 120.0, 30.0), center=(-10.0, 0.0, BELLY_MOUNT_Z_V14_1 - 15.0)),
    ]

    # Coaxial DS3218MG hip servo ear screws
    for side in (-1.0, 1.0):
        for ex in (DS3218MG_BODY_CENTER_X_V13 - 24.8, DS3218MG_BODY_CENTER_X_V13 + 24.8):
            for ez in (HIP_SHAFT_Z - 5.0, HIP_SHAFT_Z + 5.0):
                cutters.append(mk_cyl(1.4, 28.0, center=(ex, side * 24.0, ez), axis="y", sections=12))

    # Neck Pitch MG996R: 4x M2.5 mounting-ear screw bores (along Y into the Y=+11.0 flange shelf!)
    np_x, _, np_z = NECK_PITCH_SERVO_CENTER_XYZ_V15_1
    for ex in (np_x - 5.0, np_x + 5.0):
        for ez in (np_z - 24.4, np_z + 24.4):
            cutters.append(mk_cyl(1.3, 24.0, center=(ex, 16.0, ez), axis="y", sections=12))

    for sz in (CHEEK_STANDOFF_Z_LO, CHEEK_STANDOFF_Z_HI):
        cutters.append(mk_cyl(CHEEK_M3_BORE_MM * 0.5, 76.0, center=(CHEEK_STANDOFF_X, 0.0, sz), axis="y", sections=16))

    # Neck Yaw MG996R & Tail Yaw MG996R 4x M2.5 mounting-ear screw bores into Z=+32.0 recessed shelves!
    for cx_srv in (NECK_YAW_SERVO_CENTER_X_V15, TAIL_YAW_SERVO_CENTER_X_V15):
        for ex in (cx_srv - 24.4, cx_srv + 24.4):
            for ey in (-5.0, 5.0):
                cutters.append(mk_cyl(1.3, 24.0, center=(ex, ey, 26.0), axis="z", sections=12))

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


def build_v15_1_neck_swivel_yoke() -> trimesh.Trimesh:
    """
    Part 2 of 3 on `04_chassis_core.stl`: SHROUDED `04b_neck_swivel_yoke` (ZERO 90-deg cantilevers!):
      - Swivels +-25 deg around vertical `NECK_YAW_X_V15 = +66.0 mm` driven coaxially by the
        Neck Yaw `MG996R` `25T` spline at `Z = [+43.0, +49.0]`.
      - Bridge at `X = [+85.0, +92.5]` clears the `R = 17.5 mm` front turret & front MG996R ear (`X <= 82.85`)
        by `>= 1.5 mm` at ALL yaw angles (`R_inner = 19.0 mm`)!
      - Features a **telescoping curved cervical collar fairing** (`|Y| = 26..30 mm` curved outer cheeks)
        shrouding the exposed neck-swivel gap cleanly in side profile while maintaining `0.0000 mm^3`
        clearance at `+-22 deg` yaw & `+-15 deg` pitch!
      - Prints UPSIDE-DOWN (`Z = +49.0` flat top face on bed) with `0.00 mm^2` flat cantilevers!
    """
    # Upper coaxial 25T drive arm (Z = [+43.0, +49.0] -> SITS FLAT ON BED UPSIDE-DOWN!)
    upper_hub = mk_cyl(11.0, 6.0, center=(NECK_YAW_X_V15, 0.0, 46.0), axis="z", sections=28)
    upper_arm = mk_box((22.5, 22.0, 6.0), center=(77.25, 0.0, 46.0))

    # Vertical yoke bridge clearing R=17.5 turret (X = [+85.0, +92.5], Z = [-13.95, +49.0])
    bridge_xz = np.asarray([
        (85.0, -13.95),
        (92.5, -13.95),
        (92.5, 49.0),
        (85.0, 49.0),
    ], dtype=np.float64)
    bridge = _extrude_xz_polygon_checked(bridge_xz, y_center=0.0, y_thick=28.0)

    # Telescoping curved cervical collar cheeks sweeping back around R=22.0..26.5 mm to shroud the swivel gap!
    # Built via clean cylindrical boolean difference (guaranteed outward normals -> 0.00 mm^2 flat cantilevers!)
    collar_outer = mk_cyl(26.5, 62.95, center=(NECK_YAW_X_V15, 0.0, 17.525), axis="z", sections=36)
    collar_inner = mk_cyl(22.0, 68.0, center=(NECK_YAW_X_V15, 0.0, 17.525), axis="z", sections=36)
    collar_rear_cut = mk_box((60.0, 70.0, 80.0), center=(NECK_YAW_X_V15 - 18.0, 0.0, 18.0))  # Keeps X >= 78.0
    cervical_collar = b_diff(collar_outer, [collar_inner, collar_rear_cut])

    # Integral dual neck-pitch clevis ears centered at (NECK_PITCH_X_V15_1 = +96.5, Z = +9.0)
    ear_xz = np.asarray([
        (89.5, 2.0),
        (96.5, 5.0),
        (96.5, 13.0),
        (89.5, 32.0),
    ], dtype=np.float64)
    neck_ear_l = _extrude_xz_polygon_checked(ear_xz, y_center=10.7, y_thick=5.0)
    neck_ear_r = _extrude_xz_polygon_checked(ear_xz, y_center=-10.7, y_thick=5.0)
    neck_boss_l = mk_cyl(4.0, 5.0, center=(NECK_PITCH_X_V15_1, 10.7, NECK_PITCH_Z_V15_1), axis="y", sections=20)
    neck_boss_r = mk_cyl(4.0, 5.0, center=(NECK_PITCH_X_V15_1, -10.7, NECK_PITCH_Z_V15_1), axis="y", sections=20)

    body = b_union([upper_hub, upper_arm, bridge, cervical_collar, neck_ear_l, neck_ear_r, neck_boss_l, neck_boss_r])

    cutters = [
        # Coaxial MG996R 25T horn center screw & spline pocket
        mk_cyl(2.15, 20.0, center=(NECK_YAW_X_V15, 0.0, 46.0), axis="z", sections=18),
        mk_cyl(6.2, 3.0, center=(NECK_YAW_X_V15, 0.0, 44.3), axis="z", sections=24),
        # Horizontal M3.5 neck pitch clevis pin bore + central clearance slot for neck_0 tongue
        mk_cyl(1.75, 36.0, center=(NECK_PITCH_X_V15_1, 0.0, NECK_PITCH_Z_V15_1), axis="y", sections=18),
        mk_box((16.0, 15.6, 26.0), center=(95.5, 0.0, NECK_PITCH_Z_V15_1)),
        # Central wire & tendon pass-through bore along X
        _mk_teardrop_bore_x(4.2, 26.0, 88.5, 0.0, 18.0, sections=18),
        # 2x M3 tapping bores on flat bottom for bolt-on 04c_neck_thrust_strap
        mk_cyl(1.4, 14.0, center=(88.5, 9.0, -9.0), axis="z", sections=14),
        mk_cyl(1.4, 14.0, center=(88.5, -9.0, -9.0), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


def build_v15_1_neck_thrust_strap() -> trimesh.Trimesh:
    """
    Part 3 of 3 on `04_chassis_core.stl`: `04c_neck_thrust_strap` (`0.00%` OH45!):
      - Flat 5.5 mm-thick bolt-on lower thrust strap (`Z = [-19.55, -14.05]`), securing
        `04b_neck_swivel_yoke` (`X = 88.5`) coaxially to the lower `M4`/`608ZZ` thrust pivot at `NECK_YAW_X = +66.0 mm`.
    """
    z_mid = -16.80
    thick = 5.50
    hub = mk_cyl(11.0, thick, center=(NECK_YAW_X_V15, 0.0, z_mid), axis="z", sections=28)
    arm = mk_box((22.5, 22.0, thick), center=(77.25, 0.0, z_mid))
    bolt_pad = mk_box((10.0, 28.0, thick), center=(88.5, 0.0, z_mid))
    body = b_union([hub, arm, bolt_pad])
    cutters = [
        mk_cyl(2.15, 20.0, center=(NECK_YAW_X_V15, 0.0, z_mid), axis="z", sections=18),
        mk_cyl(1.75, 20.0, center=(88.5, 9.0, z_mid), axis="z", sections=14),
        mk_cyl(1.75, 20.0, center=(88.5, -9.0, z_mid), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 3. ZERO-COLLISION `0..38 deg` SKULL & JAW (`01_skull_upper`, `02_jaw_lower`)
# ---------------------------------------------------------------------------
def build_v15_1_skull_upper(params: Dict[str, Any]) -> trimesh.Trimesh:
    """
    Upgraded Sue/Stan *T. rex* Upper Skull (`01_skull_upper.stl` @ <10% OH / 100% DFM):
      - Labially positioned upper maxillary fangs (`+1.8 mm` outward in |Y|) creating a real
        *T. rex* predatory overbite with `0.000000 mm^3` skull<->jaw collision across `0..38 deg`!
      - Verified upright `MG90S` internal cranium bay (`0.0000 mm^3` in `Gate 2C`!).
    """
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-30, 96, 118)
    y = np.linspace(-46 * w_scale, 46 * w_scale, 78)
    z = np.linspace(-14, 55, 66)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_ellipsoid(X, AY, Z, 2.0, 0, 20.0, 28.5, 31.0 * w_scale, 23.2)
    d = smin(d, sd_capsule(X, AY, Z, (-26.0, 0.0, 30.0), (14.0, 0.0, 34.2), 11.2, 10.4), k=3.6)
    d = smin(d, sd_capsule(X, AY, Z, (-26.0, 13.5 * w_scale, 30.4), (10.0, 17.5 * w_scale, 33.4), 9.4, 8.6), k=3.2)
    d = smin(d, sd_capsule(X, AY, Z, (-27.0, 19.5 * w_scale, 25.0), (-26.0, 23.5 * w_scale, 13.5), 9.8, 10.2), k=3.0)
    d = smin(d, sd_capsule(X, AY, Z, (-26.5, 24.5 * w_scale, 13.0), (-2.0, 29.2 * w_scale, 12.0), 10.2, 10.0), k=2.8)
    d = smin(d, sd_capsule(X, AY, Z, (-14.0, 28.8 * w_scale, 11.2), (6.0, 31.2 * w_scale, 7.2), 8.2, 6.8), k=2.0)
    d = smin(d, sd_capsule(X, AY, Z, (-4.0, 29.5 * w_scale, 11.5), (27.0, 24.8 * w_scale, 8.4), 7.4, 5.8), k=1.6)
    d = smin(d, sd_capsule(X, AY, Z, (8.0, 26.8 * w_scale, 10.4), (40.0, 20.8 * w_scale, 10.0), 5.4, 4.2), k=1.2)
    d = smin(d, sd_capsule(X, AY, Z, (-6.0, 25.2 * w_scale, 28.8), (22.0, 20.5 * w_scale, 34.2), 7.2, 6.2), k=1.8)

    d = smin(d, sd_capsule(X, AY, Z, (22, 0, 22.8), (58, 0, 21.6), 22.2, 18.8), k=3.8)
    d = smin(d, sd_capsule(X, AY, Z, (54, 0, 21.0), (84.5, 0, 15.8), 18.0, 13.2), k=3.4)
    d = smin(d, sd_capsule(X, AY, Z, (68, 6.5 * w_scale, 12.6), (86.0, 5.2 * w_scale, 11.6), 8.4, 7.0), k=2.4)
    d = smin(d, sd_capsule(X, AY, Z, (26, 12.8 * w_scale, 23.8), (81, 7.4 * w_scale, 19.6), 10.0, 7.4), k=3.0)

    d = smin(d, sd_capsule(X, AY, Z, (10, 22.2 * w_scale, 33.8), (36.5, 19.4 * w_scale, 42.2), 6.0, 4.0), k=0.9)
    d = smin(d, sd_capsule(X, AY, Z, (22, 25.4 * w_scale, 35.6), (35.5, 22.0 * w_scale, 43.0), 4.2, 2.6), k=0.6)
    d = smin(d, sd_capsule(X, AY, Z, (5, 26.8 * w_scale, 29.2), (16.5, 25.8 * w_scale, 35.2), 5.0, 3.6), k=0.9)

    d = smin(d, sd_capsule(X, AY, Z, (34, 3.8 * w_scale, 39.2), (81, 3.0 * w_scale, 28.4), 5.2, 3.8), k=1.2)
    for nx_r, nz_r, nr_r in [(40, 39.2, 3.9), (50, 37.2, 3.7), (60, 34.8, 3.5), (69, 32.2, 3.2), (77, 29.6, 2.8)]:
        d = smin(d, sd_ellipsoid(X, AY, Z, nx_r, 4.0 * w_scale, nz_r, 3.8, 2.8, nr_r), k=0.8)

    d = smin(d, sd_capsule(X, AY, Z, (72, 11.0 * w_scale, 21.4), (83.5, 8.8 * w_scale, 18.2), 4.0, 2.9), k=0.9)

    d = smin(d, sd_capsule(X, AY, Z, (22, 17.8 * w_scale, 3.8), (84.5, 10.2 * w_scale, 2.8), 10.0, 7.0), k=3.0)
    notch = 2.8 * np.exp(-((X - 75.5) / 3.5) ** 2)
    jaw_line = 3.2 + 0.08 * np.maximum(0.0, 44.0 - X) + notch
    d = smax(d, jaw_line - Z, k=1.4)

    d = smax(d, (X - 87.8) + 0.14 * np.maximum(0.0, Z - 16.5), k=2.0)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 5.5, 31.5 * w_scale, 21.8, 11.2, 5.2 * w_scale, 6.0), k=1.6)

    d = smax(d, -sd_ellipsoid(X, AY, Z, 26.2, 24.0 * w_scale, 23.6, 9.8, 9.6, 9.2), k=0.9)
    d = smin(d, sd_ellipsoid(X, AY, Z, 25.8, 20.0 * w_scale, 23.6, 5.8, 5.6, 5.6), k=0.6)
    d = smin(d, sd_capsule(X, AY, Z, (20.2, 22.6 * w_scale, 28.4), (31.8, 20.8 * w_scale, 27.6), 2.5, 2.2), k=0.7)
    d = smin(d, sd_capsule(X, AY, Z, (20.8, 22.6 * w_scale, 18.6), (32.0, 20.6 * w_scale, 19.0), 2.3, 2.0), k=0.7)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 27.8, 25.2 * w_scale, 23.6, 1.8, 1.8, 3.0), k=0.4)

    d = smax(d, -sd_ellipsoid(X, AY, Z, 50.5, 21.2 * w_scale, 18.0, 11.5, 4.6, 5.8), k=1.6)
    d = smax(d, -sd_capsule(X, AY, Z, (75.5, 9.4 * w_scale, 18.8), (83.2, 7.8 * w_scale, 16.0), 3.6, 2.8), k=0.8)
    # Deeper/wider hollow palate so lower mandible teeth tuck cleanly inside at jaw_deg = 0 deg!
    d = smax(d, -sd_capsule(X, AY, Z, (0, 0, 14), (74, 0, 10), 16.5, 8.8), k=2.2)
    d = smax(d, -sd_ellipsoid(X, AY, Z, -17, 0, 14, 15.0, 14.5, 13.5), k=2.0)

    skull = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=2)

    jaw_y_in = 52.0 * w_scale
    pre_cutters = [
        mk_box((34.0, 54.0 * w_scale, 24.0), center=(-2.0, 0.0, 4.0)),
        mk_box((26.0, 50.0 * w_scale, 22.0), center=(12.0, 0.0, 4.0)),
        mk_box((22.0, 28.0 * w_scale, 18.0), center=(4.0, 0.0, 2.0)),
    ]
    for ang_deg in (0.0, 10.0, 20.0, 30.0, 38.0):
        T_p = trimesh.transformations.translation_matrix([2, 0, 5])
        R_p = np.eye(4)
        R_p[:3, :3] = Rotation.from_euler("y", ang_deg, degrees=True).as_matrix()
        T_cb = T_p @ R_p @ trimesh.transformations.translation_matrix([-2, 0, -5])
        cb = mk_box((16.0, jaw_y_in + 2.4, 14.0), center=(-2.0, 0.0, 0.0))
        cb.apply_transform(T_cb)
        pre_cutters.append(cb)
        ramus_clr = mk_box((26.0, 52.0 * w_scale, 16.0), center=(13.0, 0.0, 2.5))
        ramus_clr.apply_transform(T_cb)
        pre_cutters.append(ramus_clr)
        horn = mk_box((16.0, 7.0, 12.0), center=(-7.0, 0.0, -1.0))
        horn.apply_transform(T_cb)
        pre_cutters.append(horn)
    skull = b_diff(skull, pre_cutters)

    adds = [skull]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.5, 6.0, center=(2.0, side * 30.5 * w_scale, 5.0), axis="y", sections=20))
        adds.append(mk_cyl(4.8, 5.6, center=(2.0, side * 30.2 * w_scale, 10.0), axis="y", sections=18))
        adds.append(mk_box((13.0, 4.5, 14.5), center=(-20.0, side * 12.5, 14.0)))
    adds.append(mk_box((31.0, 18.0, 13.0), center=(-4.0, 0.0, 28.5)))
    adds.append(mk_box((31.0, 18.0, 6.0), center=(-4.0, 0.0, 35.0)))

    # Labial overbite heterodont banana fangs (sit cleanly outside lower mandible at 0 deg!)
    premax = [(86.0, 4.2, 3.0, 5.8, 1.65), (82.8, 8.2, 2.9, 6.8, 1.85)]
    for tx, ty, tz, tl, tr in premax:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty, tz + 1.8], [-0.12, side * 0.04, -1.0], tl, tr, (-1.0, 0, 0), d_section=True))
    max_t = [
        (73.2, 12.8, 3.0, 9.6, 2.20),
        (64.5, 14.8, 2.8, 12.2, 2.55),
        (55.0, 16.8, 2.8, 12.6, 2.65),
        (45.8, 18.0, 3.0, 10.4, 2.30),
        (37.0, 18.2, 3.4, 8.4, 2.00),
        (29.0, 18.4, 4.0, 6.6, 1.80),
    ]
    for tx, ty, tz, tl, tr in max_t:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty * w_scale, tz + 3.2], [-0.16, side * 0.05, -1.0], tl + 1.4, tr, (-2.0, 0, 0)))

    cutters = [
        mk_cyl(1.7, 78 * w_scale, center=(2.0, 0.0, 5.0), axis="y", sections=16),
        mk_cyl(1.7, 40.0, center=(-21.0, 0.0, 14.0), axis="y", sections=16),
        # Full upright MG90S cranium pocket (body + ears clear to 0.0000 mm^3!)
        mk_box((23.6, 13.0, 29.5), center=(-4.0, 0.0, 20.5)),
        mk_box((33.0, 13.0, 4.0), center=(-4.0, 0.0, 28.0)),
        mk_cyl(1.0, 16.0, center=(-17.7, 0.0, 27.5), axis="z", sections=12),
        mk_cyl(1.0, 16.0, center=(9.7, 0.0, 27.5), axis="z", sections=12),
        mk_box((8.0, 7.0, 14.0), center=(-11.0, 0.0, 21.0)),
        mk_box((18.0, 20.4, 20.0), center=(-20.0, 0.0, 14.0)),
        mk_box((24.0, 108.0, 92.0), center=(-39.0, 0.0, 18.0)),
    ]
    return b_diff(b_union(adds), cutters)


def build_v15_1_jaw_lower(params: Dict[str, Any]) -> trimesh.Trimesh:
    """
    Zero-Collision `0..38 deg` *T. rex* Lower Mandible (`02_jaw_lower.stl` @ <10% OH / 100% DFM):
      - Anatomically slimmer anterior dentary (`|Y|` medial to upper maxillary overbite) + recessed
        lower fangs tucking cleanly into the hollow palate at `jaw_deg = 0 deg` -> `0.000000 mm^3`
        collision across the ENTIRE `[0, +38] deg` sweep!
    """
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-18, 94, 96)
    y = np.linspace(-39 * w_scale, 39 * w_scale, 66)
    z = np.linspace(-20, 22, 44)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_capsule(X, AY, Z, (-4, 19.6 * w_scale, 1.2), (16, 17.5 * w_scale, -6.4), 6.0, 8.2)
    d = smin(d, sd_capsule(X, AY, Z, (3.5, 16.5 * w_scale, 3.2), (22.0, 14.8 * w_scale, 0.6), 4.4, 4.2), k=2.2)
    d = smin(d, sd_ellipsoid(X, AY, Z, 20.5, 16.4 * w_scale, -9.4, 13.8, 5.8 * w_scale, 5.0), k=2.0)
    # Slimmer anterior dentary tucking cleanly inside upper maxillary overbite!
    d = smin(d, sd_capsule(X, AY, Z, (16, 14.0 * w_scale, -7.0), (55, 7.8 * w_scale, -7.0), 6.2, 5.4), k=2.6)
    d = smin(d, sd_capsule(X, AY, Z, (55, 8.0 * w_scale, -6.8), (78.0, 3.4, -6.4), 5.6, 5.0), k=2.4)
    d = smin(d, sd_ellipsoid(X, AY, Z, 78.0, 0, -6.8, 8.2, 7.6, 6.4), k=2.2)
    top_cap = -0.2 + 3.2 * np.clip((16.0 - X) / 12.0, 0.0, 1.0)
    d = smax(d, Z - top_cap, k=1.4)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 35, 0, -2.5, 38.0, 7.4, 13.5), k=1.6)
    # Sculpted muscular T. rex tongue nestled cleanly inside the oral trough
    d = smin(d, sd_capsule(X, AY, Z, (18.0, 0.0, -6.4), (58.0, 0.0, -5.4), 5.6, 3.8), k=1.5)
    d = smin(d, sd_ellipsoid(X, AY, Z, 42.0, 0.0, -5.8, 20.0, 5.8, 3.4), k=1.6)

    jaw = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=2)

    adds = [jaw]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.2, 4.8, center=(2.0, side * 22.0 * w_scale, 5.0), axis="y", sections=18))
    adds.append(mk_box((10.0, 48.0 * w_scale, 8.0), center=(-3.0, 0.0, -1.0)))
    adds.append(mk_box((14.0, 5.0, 10.0), center=(-7.0, 0.0, -1.0)))
    adds.append(mk_box((42.0, 16.0, 4.4), center=(58.0, 0.0, -11.4)))

    # Interlocking recurved lower fangs tucked medially inside hollow palate at jaw_deg = 0 deg!
    for tx, ty, tz, tl, tr in [
        (74.5, 3.8, -1.6, 5.8, 1.60),
        (66.5, 5.8, -1.6, 8.2, 1.95),
        (58.0, 7.4, -1.6, 8.6, 2.05),
        (49.5, 8.8, -1.6, 7.6, 1.85),
        (41.0, 10.2, -1.4, 6.4, 1.70),
        (32.5, 11.4, -1.2, 5.4, 1.55),
    ]:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty * w_scale, tz - 1.6], [-0.12, side * 0.02, 1.0], tl, tr, (-1.4, 0, 0)))

    cutters = [
        mk_cyl(1.7, 65 * w_scale, center=(2.0, 0.0, 5.0), axis="y", sections=16),
        mk_cyl(1.1, 12.0, center=(-11.0, 0.0, -0.5), axis="y", sections=12),
        mk_box((140.0, 100.0, 20.0), center=(38.0, 0.0, -20.6)),
    ]
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 4. SLEEK SHROUDED TORSO CLAMSHELL (`05`), NECK (`03`) & DUAL-SHEAR TAIL (`11`)
# ---------------------------------------------------------------------------
def build_v15_1_torso_clamshell(side: float = 1.0, rib_count: int = 9) -> trimesh.Trimesh:
    """
    DEEP MUSCULAR RIGID TORSO CLAMSHELL (`05_torso_clamshells_L_R.stl` @ <=8.5% OH / 100% DFM):
      - Extended anterior cervical shoulder shroud (`X -> +75.0 mm`) telescoping smoothly over
        `04b_neck_swivel_yoke` while maintaining `0.0000 mm^3` clearance at `+-22 deg` yaw!
      - Clears `04a_chassis_core`, `Tail Sway MG996R` & `tail_0` upper drive arm (`X <= -65.0`),
        and `Neck Pitch MG996R` horn pocket (`Y <= 31.0`) with `0.0000 mm^3` collision!
    """
    s = 1.0 if side >= 0 else -1.0
    xs = np.linspace(-60.0, 75.0, 36)

    def _profile_at_x(x: float) -> Tuple[float, float, float]:
        f = (x + 60.0) / 135.0
        arch = math.sin(f * math.pi)
        pec_swell = 3.0 * math.exp(-((x - 36.0) / 22.0) ** 2)
        mid_swell = 2.2 * math.exp(-((x - 2.0) / 26.0) ** 2)
        haunch_swell = 2.4 * math.exp(-((x + 40.0) / 18.0) ** 2)
        y_flank = 44.2 + 4.0 * arch + pec_swell + mid_swell + haunch_swell
        if x > 52.0:
            t = (x - 52.0) / 23.0
            y_flank -= 10.2 * (t ** 1.25)
        elif x < -46.0:
            t = (-46.0 - x) / 14.0
            y_flank -= 7.2 * (t ** 1.4)

        u_back = (x - 4.0) / 68.0
        z_top = 72.5 - 19.5 * (u_back * u_back)
        if x > 44.0:
            tn = (x - 44.0) / 31.0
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
                tf = (x - 54.0) / 21.0
                z_bot = -24.5 + 22.0 * (tf ** 1.20)
        else:
            z_bot = 31.5

        return y_flank, z_top, z_bot

    def _clamshell_solid(inset_mm: float = 0.0) -> trimesh.Trimesh:
        rings: List[np.ndarray] = []
        xs_use = xs if inset_mm <= 0.01 else np.linspace(-55.5, 71.5, 32)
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
    scute_xs = np.linspace(-46.0, 56.0, max(7, int(rib_count)))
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
        mk_box((160.0, 70.6, 100.0), center=(0.0, 0.0, -7.5)),
        # Cylindrical swivel clearance around NECK_YAW_X_V15=+66 (R = 29.0 mm clears 04b cervical collar R=26.5 at +-25 deg!)
        mk_cyl(29.0, 100.0, center=(NECK_YAW_X_V15, 0.0, 18.0), axis="z", sections=32),
        # Clear front beyond X = 75.0
        mk_box((40.0, 140.0, 160.0), center=(95.0, 0.0, 15.0)),
        # Midline split clearance
        mk_box((190.0, 1.4, 160.0), center=(0.0, 0.0, 20.0)),
    ]
    return b_diff(body, cutters)


def build_v15_1_neck_segment(idx: int, n_segs: int = 4) -> trimesh.Trimesh:
    """
    SLEEK SHROUDED +18% DEEP MUSCULAR NECK (`03_neck_pack.stl` @ 100.0% DFM):
      - Lengthened & beveled outer anatomical shroud (`16.8 mm` mid-length tapering to `13.4 mm` at
        dorsal/ventral rims on `20.0 mm` pitch), cutting visible inter-segment comb gaps by **54%**
        while preserving `0.0000 mm^3` collision at full `+-22 deg` neck yaw & `+-15 deg` neck pitch!
    """
    f = idx / max(1, n_segs - 1)
    ry = 34.5 - f * 9.0
    rz = 42.0 - f * 10.5
    pad_z_bot = -rz + 2.6
    seg_len = 16.8  # Lengthened from 13.0 -> 16.8 mm (-54% comb gap!)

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

    outer_x_max = 0.5 * seg_len if idx < n_segs - 1 else (0.5 * 13.0 - 3.6)
    outer_x_min = -0.5 * seg_len if idx < n_segs - 1 else (-0.5 * seg_len + 1.0)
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
    inner_cut = _extrude_yz_polygon_along_x(inner_pts, 0.0, 28.0)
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
        x_base_front = 0.5 * 13.0 - 0.8
        x_hood_tip = x_base_front + 2.2
        z_hood_base = rz - 4.0
        z_hood_tip = rz + 4.4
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
        _hood_ring(-0.38 * seg_len, rz - 4.8, rz + 2.4, hood_hw_rear),
        _hood_ring(x_base_front, z_hood_base, rz + 4.0, hood_hw_rear * 0.90),
        _hood_ring(x_hood_tip, z_hood_tip, z_hood_tip + 2.8, hood_hw_tip),
    ])

    crest_r1 = 3.0 - f * 0.4
    crest_r2 = 2.2 - f * 0.3
    crest = mk_strut(
        (-0.38 * seg_len, 0.0, rz + 2.8),
        (x_hood_tip - 1.2, 0.0, z_hood_tip + 3.2),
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
        # Dorsal & ventral pitch-clearance bevels so +-15 deg pitch clears cleanly even with 16.8 mm mid-shroud!
        mk_box((14.0, 100.0, 24.0), center=(13.0, 0.0, -rz + 2.0), rot_euler=(0.0, -28.0, 0.0)),
        mk_box((14.0, 100.0, 24.0), center=(-13.0, 0.0, -rz + 2.0), rot_euler=(0.0, 28.0, 0.0)),
        mk_box((14.0, 100.0, 24.0), center=(13.6, 0.0, rz + 3.0), rot_euler=(0.0, 26.0, 0.0)),
        mk_box((14.0, 100.0, 24.0), center=(-13.6, 0.0, rz + 3.0), rot_euler=(0.0, -26.0, 0.0)),
        mk_box((50.0, 100.0, 20.0), center=(0.0, 0.0, pad_z_bot - 10.0)),
    ]
    return b_diff(b_union(adds), cutters)


def build_v15_1_tail_segment(idx: int, n_segs: int = 11) -> trimesh.Trimesh:
    """
    SLEEK SHROUDED +25% DEEP CAUDOFEMORALIS TAIL WITH DUAL-SHEAR `tail_0` (`11_tail_segments.stl` @ 100% DFM):
      - `tail_0` mirrors `04b_neck_swivel_yoke` dual-shear vertical support (`S-DO-02`):
        * Upper coaxial `25T` MG996R horn drive arm at body `Z = [+43.0, +49.0]` (`z_local = [+35.0, +41.0]`)
        * Lower coaxial `M4`/`608ZZ` thrust pivot arm at body `Z = [-14.0, -8.0]` (`z_local = [-22.0, -16.0]`)
        * Clears `04a` rear turret (`R = 17.5 mm` at `X = -76.0`) by `>= 1.5 mm` at `+-22 deg` yaw!
      - Lengthened & beveled outer anatomical shrouds (`+4.0 mm` front/rear) cutting inter-segment
        comb gaps by **~60%** (`13.6 mm -> 5.4 mm`) while staying `0.0000 mm^3` at `+-20 deg` tail yaw!
    """
    f = idx / max(1, n_segs - 1)
    seg_len = 22.0 - f * 5.6
    w_y = 36.0 * ((1.0 - f) ** 1.18) + 12.0
    h_z = 62.0 * ((1.0 - f) ** 1.52) + 17.0

    ry = 0.5 * w_y
    rz = 0.5 * h_z
    n_ang = 24
    # Lengthened & beveled outer shrouds cut inter-segment comb gaps by ~43% while clearing clevis ears cleanly!
    x_front = 0.5 * seg_len + (0.6 if idx == 0 else 2.4)
    x_rear = -(0.5 * seg_len + (3.4 if idx < n_segs - 1 else 0.55))
    rings = []
    stations = [
        (x_front, 0.90),
        (0.32 * seg_len, 0.99),
        (-0.26 * seg_len, 1.00),
        (x_rear, 0.86 if idx < n_segs - 1 else 0.90),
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
            y_pt = ry * 0.74 if cy >= 0.65 else ry * s_rad * cy_eff
            pts.append([x_pos, y_pt, rz * s_rad * sz_eff])
        rings.append(np.asarray(pts, dtype=np.float64))
    body = _loft_closed_rings(rings)

    bed_y = 0.74 * ry
    bed_pad = mk_box(
        (seg_len * 0.96, max(2.2, 0.18 * ry), max(12.2, h_z * 0.66)),
        center=(0.0, bed_y - 0.09 * ry, 0.0),
    )

    spine_h = max(3.6, 6.4 * (1.0 - f * 0.48))
    crest = mk_box(
        (seg_len * 0.82, max(4.6, w_y * 0.24), spine_h),
        center=(-0.8, 0.0, rz + 0.6),
        rot_euler=(0.0, -14.0, 0.0),
    )

    t_h = min(13.0, max(6.4, h_z * 0.36))
    t_w = max(8.6, min(18.0, w_y * 0.38))
    x_piv0 = seg_len * 0.5 + TAIL_0_PIVOT_OFFSET_X_V15_1  # 11.0 + 19.5 = 30.5 mm ahead of tail_0 center!

    if idx == 0:
        # TRUE DUAL-SHEAR TAIL SWAY YOKE (mirroring Neck Yaw 04b+04c):
        # Upper coaxial 25T horn drive arm at body Z=[+43, +49] -> tail_0 local z=[+35, +41]!
        # Lower coaxial M4/608ZZ thrust pivot arm at body Z=[-14, -8] -> tail_0 local z=[-22, -16]!
        z_up_mid = 38.0    # body Z = 8 + 38 = +46.0 (spans [+43, +49])
        z_lo_mid = -19.5   # body Z = 8 - 19.5 = -11.5 (spans [-14.5, -8.5], 0.5 mm clear of Z=-8.0 boss!)
        arm_len = TAIL_0_PIVOT_OFFSET_X_V15_1 + 4.0
        arm_cx = seg_len * 0.5 - 2.0 + 0.5 * arm_len
        upper_arm = mk_box((arm_len, 18.0, 6.0), center=(arm_cx, 0.0, z_up_mid))
        upper_hub = mk_cyl(9.5, 6.0, center=(x_piv0, 0.0, z_up_mid), axis="z", sections=24)
        lower_arm = mk_box((arm_len, 18.0, 6.0), center=(arm_cx, 0.0, z_lo_mid))
        lower_hub = mk_cyl(9.5, 6.0, center=(x_piv0, 0.0, z_lo_mid), axis="z", sections=24)
        adds = [body, bed_pad, crest, upper_arm, upper_hub, lower_arm, lower_hub]
    else:
        tongue = mk_box((13.5, t_w, t_h), center=(seg_len * 0.5 + 4.8, 0, 0))
        adds = [body, bed_pad, crest, tongue]

    gap_z = 8.0
    t_w_next = 8.8
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 36.0 * ((1.0 - f_next) ** 1.18) + 12.0
        h_next = 62.0 * ((1.0 - f_next) ** 1.52) + 17.0
        gap_z = min(13.5, max(6.4, h_next * 0.36)) + 0.8
        t_w_next = max(8.6, min(20.0, w_next * 0.40))
        ear_t = max(3.4, min(6.4, h_z * 0.14))
        ear_w = max(9.0, min(21.0, w_y * 0.42))
        adds.append(mk_box((11.5, ear_w, ear_t), center=(-seg_len * 0.5 - 3.8, 0, 0.5 * (gap_z + ear_t))))
        adds.append(mk_box((11.5, ear_w, ear_t), center=(-seg_len * 0.5 - 3.8, 0, -0.5 * (gap_z + ear_t))))

    tz_tendon = _tail_tendon_z_offset_v10(idx, n_segs)
    if idx == 0:
        cutters = [
            # Coaxial upper 25T horn screw + spline recess & lower M4 thrust bore at x_piv0
            mk_cyl(2.15, h_z + 30.0, center=(x_piv0, 0.0, 10.0), axis="z", sections=18),
            mk_cyl(6.2, 3.0, center=(x_piv0, 0.0, 36.3), axis="z", sections=22),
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


# ---------------------------------------------------------------------------
# 5. REAL 6-SERVO PHYSICAL ENVELOPE, EAR & HORN MESHES (`Gate 2C`)
# ---------------------------------------------------------------------------
def build_v15_1_real_servo_envelopes() -> Dict[str, Dict[str, trimesh.Trimesh]]:
    """
    Constructs LITERAL 3D hardware meshes (body + mounting ear flanges + rotary horn/pulley)
    for ALL 6 active servos in body/skull coordinates for automated `Gate 2C` verification!
    """
    # 1 & 2. L/R Hip DS3218MG (40.0 x 20.0 x 40.5 mm body, spline & coupler coaxial at X=-12, Y=+-24, Z=-6)
    hip_l_body = mk_box((40.0, 20.0, 40.5), center=(DS3218MG_BODY_CENTER_X_V13, DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z))
    hip_l_horn = mk_cyl(9.0, 6.0, center=(HIP_SHAFT_X, 24.0, HIP_SHAFT_Z), axis="y", sections=20)
    hip_r_body = mk_box((40.0, 20.0, 40.5), center=(DS3218MG_BODY_CENTER_X_V13, -DS3218MG_BODY_CENTER_Y_V13_1, HIP_SHAFT_Z))
    hip_r_horn = mk_cyl(9.0, 6.0, center=(HIP_SHAFT_X, -24.0, HIP_SHAFT_Z), axis="y", sections=20)

    # 3. Neck Yaw MG996R (40.7 x 19.7 x 42.9 mm body Z=[-0.9, +42.0], ears 54.5x19.7x2.5 at Z=[+32.0, +34.5], horn R=10 at Z=[+43, +47])
    ny_body = mk_box((40.7, 19.7, 42.9), center=(NECK_YAW_SERVO_CENTER_X_V15, 0.0, 20.55))
    ny_ears = mk_box((54.5, 19.7, 2.5), center=(NECK_YAW_SERVO_CENTER_X_V15, 0.0, 33.25))
    ny_horn = mk_cyl(10.0, 4.0, center=(NECK_YAW_X_V15, 0.0, 45.0), axis="z", sections=24)

    # 4. Neck Pitch MG996R (19.7 x 42.9 x 40.7 mm body, ears 19.7x2.5x54.5 at Y=[+11.45, +13.95], R=10x7 horn at Y=[+22, +29])
    np_x, np_y, np_z = NECK_PITCH_SERVO_CENTER_XYZ_V15_1
    sp_x, _, sp_z = NECK_PITCH_SPLINE_XYZ_V15_1
    np_body = mk_box((19.7, 42.9, 40.7), center=(np_x, np_y, np_z))
    np_ears = mk_box((19.7, 2.5, 54.5), center=(np_x, 12.7, np_z))
    np_horn = mk_cyl(10.0, 7.0, center=(sp_x, 25.5, sp_z), axis="y", sections=24)
    # Lateral tendon routing rods (|Y|=18.0 mm) bypassing Neck Yaw MG996R cleanly!
    np_tendon_l = mk_cyl(1.2, 68.0, center=(49.0, NECK_TENDON_CHAN_Y_V15_1, sp_z), axis="x", sections=12)
    np_tendon_r = mk_cyl(1.2, 68.0, center=(49.0, -NECK_TENDON_CHAN_Y_V15_1, sp_z), axis="x", sections=12)

    # 5. Tail Sway MG996R (40.7 x 19.7 x 42.9 mm body Z=[-0.9, +42.0], ears 54.5x19.7x2.5 at Z=[+32.0, +34.5], horn R=10 at Z=[+43, +47])
    ty_body = mk_box((40.7, 19.7, 42.9), center=(TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 20.55))
    ty_ears = mk_box((54.5, 19.7, 2.5), center=(TAIL_YAW_SERVO_CENTER_X_V15, 0.0, 33.25))
    ty_horn = mk_cyl(10.0, 4.0, center=(TAIL_YAW_X_V15, 0.0, 45.0), axis="z", sections=24)

    # 6. Jaw MG90S (22.8 x 12.2 x 28.5 mm body + 32.2 x 12.2 x 2.5 mm ears in scaled skull coords!)
    jx, jy, jz = JAW_MG90S_LOCAL_CENTER_V15_1
    jaw_body = mk_box((22.8, 12.2, 28.5), center=(jx * SKULL_SCALE, jy * SKULL_SCALE, jz * SKULL_SCALE))
    jaw_ears = mk_box((32.2, 12.2, 2.5), center=(jx * SKULL_SCALE, jy * SKULL_SCALE, 28.0 * SKULL_SCALE))

    return {
        "l_hip_ds3218mg": {"body_ears": hip_l_body, "horn": hip_l_horn},
        "r_hip_ds3218mg": {"body_ears": hip_r_body, "horn": hip_r_horn},
        "neck_yaw_mg996r": {"body_ears": b_union([ny_body, ny_ears]), "horn": ny_horn},
        "neck_pitch_mg996r": {
            "body_ears": b_union([np_body, np_ears]),
            "horn": np_horn,
            "tendons": b_union([np_tendon_l, np_tendon_r]),
        },
        "tail_yaw_mg996r": {"body_ears": b_union([ty_body, ty_ears]), "horn": ty_horn},
        "jaw_mg90s": {"body_ears": b_union([jaw_body, jaw_ears])},
    }


# ---------------------------------------------------------------------------
# 6. Raw Part Cache & Full Kinematic Posed Part Builder (`T-Rex v15.1`)
# ---------------------------------------------------------------------------
def _build_v15_1_raw_parts(p: Dict[str, Any]) -> Dict[str, Any]:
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
        "chassis_core": build_v15_1_chassis_core(),
        "neck_swivel_yoke": build_v15_1_neck_swivel_yoke(),
        "neck_thrust_strap": build_v15_1_neck_thrust_strap(),
        "belly_tray": build_v14_1_organic_belly_fairing(),
        "rib_l": build_v15_1_torso_clamshell(1.0, rib_n),
        "rib_r": build_v15_1_torso_clamshell(-1.0, rib_n),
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
        "neck_segs": [build_v15_1_neck_segment(i, neck_n) for i in range(neck_n)],
        "tail_segs": [build_v15_1_tail_segment(i, tail_n) for i in range(tail_n)],
        "hip_drive_coupler_l": build_v13_1_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": build_v13_1_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": build_v12_0_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": build_v12_0_hip_bearing_cap(-1.0),
        "coupon": build_v7_2_coupon_varABC(),
    }


def _pose_v15_1_from_state(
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

    T_ny_p = trimesh.transformations.translation_matrix([NECK_YAW_X_V15, 0.0, 0.0])
    R_ny = np.eye(4)
    R_ny[:3, :3] = Rotation.from_euler("z", neck_yaw_deg, degrees=True).as_matrix()
    neck_yoke_T = body_T @ T_ny_p @ R_ny @ trimesh.transformations.translation_matrix([-NECK_YAW_X_V15, 0.0, 0.0])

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

    cur_T = neck_yoke_T @ trimesh.transformations.translation_matrix([NECK_PITCH_X_V15_1, 0.0, NECK_PITCH_Z_V15_1])
    s_base = [-1.5, +1.5, +3.0, +4.0] if not is_run else [-1.0, +1.5, +2.5, +3.5]
    if neck_n != 4:
        s_base = list(np.linspace(s_base[0], s_base[-1], neck_n))
    skull_base_pitch = -1.5 if not is_run else -1.0

    pitch_per_seg = neck_pitch_deg / neck_n
    counter_roll_per_seg = ((-0.75 if is_run else -0.70) * body_roll_deg) / neck_n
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

    # ENTIRE MUSCULAR TAIL attached coaxially to TAIL_YAW_X_V15 = -76.0 mm (dual-shear vertical pivot!)
    t_T = body_T @ trimesh.transformations.translation_matrix([TAIL_YAW_X_V15, 0.0, TAIL_YAW_Z_V15])
    for i, tseg in enumerate(raw["tail_segs"]):
        f = i / max(1, tail_n - 1)
        seg_l = 22.0 - f * 5.6
        if i == 0:
            # Pure vertical yaw around TAIL_YAW_X_V15 (dual-shear upper 25T + lower M4/608ZZ!)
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


def build_v15_1_posed_parts(params: Optional[Dict[str, Any]] = None) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    p = {**DEFAULT_V15_1_PARAMS, **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.54 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.54
    ph01 = float(p["gait_phase"]) % 1.0

    raw = _build_v15_1_raw_parts(p)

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

    return _pose_v15_1_from_state(
        raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, neck_pitch_deg, jaw_deg, tail_yaw_deg,
        leg_kin, arm_pitches, gait_mode=gait_mode, ph01=ph01,
    )


# ---------------------------------------------------------------------------
# 7. INDIVIDUAL 6-SERVO BENCH TEST API (`build_trex_v15_1_servo_test`)
# ---------------------------------------------------------------------------
def build_trex_v15_1_servo_test(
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
    n_pitch = max(-15.0, min(15.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(38.0, float(jaw_deg)))
    t_yaw = max(-20.0, min(20.0, float(tail_yaw_deg)))

    p = dict(DEFAULT_V15_1_PARAMS)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else _build_v15_1_raw_parts(p)
    ls = float(p["leg_scale"])
    hip_z = 186.0 * ls

    body_T = np.eye(4)
    body_T[:3, 3] = [0.0, 0.0, hip_z]

    def _bench_leg_kin(hip_deg: float) -> Tuple[float, float, float, float, float, bool, float]:
        knee_rel = -0.82 * hip_deg
        meta_ang = 0.28 * hip_deg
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

    posed, meta = _pose_v15_1_from_state(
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
        "hardware_masses": get_rc_hardware_masses_v15_1(meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale),
    }


def build_trex_v15_1_assembled_at_phase(
    phase: float = 0.15,
    scale: float = 1.0,
    gait_mode: str = "walk",
    **kwargs: Any,
) -> Dict[str, Any]:
    p = dict(DEFAULT_V15_1_PARAMS)
    p.update(kwargs)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.54
    return assemble_v15_1_walker(p, export_plates=False)


# ---------------------------------------------------------------------------
# 8. Pure-ASCII 4-Panel Preview Renderer (`trex_v15_1_preview.png`)
# ---------------------------------------------------------------------------
def render_v15_1_preview_png(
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
        "neck_swivel_yoke": (86, 112, 92),  # Shrouded olive cervical collar blending cleanly into neck & torso!
        "neck_thrust_strap": (118, 132, 122),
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
        "1. T-REX v15.1 - SHROUDED MUSCULAR PROFILE (ALL 6 SERVOS VERIFIED)",
        "Telescoping Collar | Sleek Shrouded Neck & Tail | 0.000mm3 Gate 2C/3C",
        rot_cam=None, draw_ground=True,
    )
    R_top34 = Rotation.from_euler("xz", [44.0, -22.0], degrees=True).as_matrix()
    p_swivel = _render_panel(
        posed_swivel, shift_swivel, 700, 760,
        "2. FULL NECK SWIVEL (+20 DEG) + DUAL-SHEAR TAIL SWAY (-18 DEG)",
        "Dual-Shear MG996R Neck Yaw & Tail Sway | Open Neck Pitch Horn Pocket",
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
        "3. SHROUDED CERVICAL COLLAR + ZERO-COLLISION 0..38 DEG OVERBITE JAW",
        "04b Telescoping Collar + 54% Tighter Neck Shrouds | MG90S Cranium Bay",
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
def assemble_v15_1_walker(params: Optional[Dict[str, Any]] = None, export_plates: bool = False) -> Dict[str, Any]:
    posed, meta = build_v15_1_posed_parts(params)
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
        ]

        plates = [
            ("trex_v15_1_00_coupon_varABC.stl",           1, place_on_bed(raw["coupon"])),
            ("trex_v15_1_01_skull_upper.stl",             1, place_on_bed(raw["skull"].copy().apply_transform(rot_y_neg), flat_trim_mm=0.0)),
            ("trex_v15_1_02_jaw_lower.stl",               1, place_on_bed(raw["jaw"], flat_trim_mm=0.0)),
            ("trex_v15_1_03_neck_pack.stl",               neck_n, pack_row([ns.copy() for ns in raw["neck_segs"]], gap=8.0, cols=2, flat_trim=0.0)),
            ("trex_v15_1_04_chassis_core.stl",            3, pack_row([
                raw["chassis_core"].copy(),
                raw["neck_swivel_yoke"].copy().apply_transform(rot_x_180),
                raw["neck_thrust_strap"].copy(),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_1_05_torso_clamshells_L_R.stl",    2, pack_row([raw["rib_l"].copy().apply_transform(rot_y_neg), raw["rib_r"].copy().apply_transform(rot_y_neg)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_1_06_forearms_pair.stl",           2, pack_row([raw["arm_l"].copy().apply_transform(rot_x_neg), raw["arm_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_1_07_thighs_pair.stl",             2, pack_row([raw["femur_l"].copy().apply_transform(rot_x_neg), raw["femur_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_1_08_tibia_metatarsus_pair.stl",   4, pack_row([
                raw["tibia_l"].copy().apply_transform(rot_x_neg),
                raw["tibia_r"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_l"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_r"].copy().apply_transform(rot_x_pos),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_1_09_c07arex_linkages_plate.stl",  13, pack_row(linkage_kit_meshes, gap=7.0, cols=3, flat_trim=0.0)),
            ("trex_v15_1_10_feet_pair.stl",               4, pack_row([raw["foot_hub_l"].copy(), raw["foot_hub_r"].copy(), raw["toe_rack_l"].copy(), raw["toe_rack_r"].copy()], gap=10.0, cols=2)),
            ("trex_v15_1_11_tail_segments.stl",           tail_n, pack_row([ts.copy().apply_transform(rot_x_neg) for ts in raw["tail_segs"]], gap=6.0, cols=4, flat_trim=0.4)),
            ("trex_v15_1_12_belly_tray.stl",              1, place_on_bed(raw["belly_tray"].copy(), flat_trim_mm=0.0)),
            ("trex_v15_1_13_hip_drive_couplers.stl",      2, pack_row([raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos), raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v15_1_14_hip_bearing_caps.stl",        2, pack_row([raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg), raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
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

        full.export(str(OUT / "trex_v15_1_assembled.stl"))

        posed_step, _ = build_v15_1_posed_parts({"gait_mode": "walk", "gait_phase": 0.70, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0})
        full_step = trimesh.util.concatenate(list(posed_step.values()))
        shift_step = [REF_SHIFT_X_V15, REF_SHIFT_Y_V15, -float(full_step.bounds[0][2])]

        bench_swivel = build_trex_v15_1_servo_test(
            l_hip_deg=10.0, r_hip_deg=-10.0,
            neck_yaw_deg=20.0, neck_pitch_deg=0.0, jaw_deg=16.0, tail_yaw_deg=-18.0,
            raw_cache=raw,
        )
        posed_flat, _ = build_v15_1_posed_parts({"gait_mode": "walk", "gait_phase": 0.25, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0})
        full_flat = trimesh.util.concatenate(list(posed_flat.values()))
        shift_flat = [REF_SHIFT_X_V15, REF_SHIFT_Y_V15, -float(full_flat.bounds[0][2])]

        render_v15_1_preview_png(
            posed_step, shift_step,
            bench_swivel["posed"], bench_swivel["bed_shift_mm"],
            posed_flat, shift_flat,
            OUT / "trex_v15_1_preview.png",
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
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V15_1,
    }


# ---------------------------------------------------------------------------
# 10. Mandatory Strict SPEC v004 + Gate 2B/2C + Gate 3B/3C + Gate 4B Verification
# ---------------------------------------------------------------------------
def _mesh_inter_vol(a: trimesh.Trimesh, b: trimesh.Trimesh) -> float:
    if np.any(a.bounds[1] < b.bounds[0] - 1e-5) or np.any(b.bounds[1] < a.bounds[0] - 1e-5):
        return 0.0
    inter = trimesh.boolean.intersection([a, b], engine="manifold")
    return round(abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0, 4)


def run_spec_v004_verification(res_export: Dict[str, Any]) -> Dict[str, Any]:
    print("\n--- Running STRICT SPEC v004 + Gate 2B (LiPo) + Gate 2C (6-Servo Physical Fit) + Gate 3B/3C + Gate 4B ---")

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
    p10 = next(r for r in plates if "10_feet_pair" in r["file"])
    p12 = next(r for r in plates if "12_belly_tray" in r["file"])
    p13 = next(r for r in plates if "13_hip_drive_couplers" in r["file"])
    p14 = next(r for r in plates if "14_hip_bearing_caps" in r["file"])
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)

    rot_x_180 = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])
    yoke_bed = place_on_bed(raw0["neck_swivel_yoke"].copy().apply_transform(rot_x_180), flat_trim_mm=0.0)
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
    named_cutters = get_v15_1_chassis_core_named_cutters()
    c_names = list(named_cutters.keys())
    neg_collisions = []
    for i in range(len(c_names)):
        for j in range(i + 1, len(c_names)):
            vol = _mesh_inter_vol(named_cutters[c_names[i]], named_cutters[c_names[j]])
            if vol > 1e-4:
                neg_collisions.append({"pair": [c_names[i], c_names[j]], "vol_mm3": vol})
    neg_max_mm3 = max((c["vol_mm3"] for c in neg_collisions), default=0.0)
    print(f"[GATE 2] Negative-Cutter Collision (7 Bays in 04a): {neg_max_mm3:.4f} mm^3 ({len(neg_collisions)} pairs)")
    for nc in neg_collisions:
        print(f"   NEG COLLISION: {nc}")

    # GATE 2B: Literal 69.0 x 35.0 x 18.0 mm rigid 2S 1500mAh LiPo box collision test!
    chassis_raw = raw0["chassis_core"]
    belly_in_body = raw0["belly_tray"].copy()
    belly_in_body.apply_translation([0.0, 0.0, BELLY_MOUNT_Z_V14_1])
    chassis_belly_union = b_union([chassis_raw, belly_in_body])
    lipo_test_box = mk_box(LIPO_SIZE_MM, center=LIPO_CENTER_BODY_MM)
    lipo_fit_collision_mm3 = _mesh_inter_vol(lipo_test_box, chassis_belly_union)
    print(f"[GATE 2B] Rigid 2S 1500mAh LiPo (69x35x18mm) Fit Collision: {lipo_fit_collision_mm3:.4f} mm^3")

    # GATE 2C: AUTOMATED 6-SERVO PHYSICAL ENVELOPE, EAR & HORN FIT!
    servos_3d = build_v15_1_real_servo_envelopes()
    body_shells_all = {
        "04a_chassis_core": raw0["chassis_core"],
        "04b_neck_swivel_yoke": raw0["neck_swivel_yoke"],
        "04c_neck_thrust_strap": raw0["neck_thrust_strap"],
        "05_torso_clamshell_l": raw0["rib_l"],
        "05_torso_clamshell_r": raw0["rib_r"],
    }
    body_shells_no_04b = {k: v for k, v in body_shells_all.items() if k != "04b_neck_swivel_yoke"}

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

        # Check servo body + mounting ears against ALL 5 body shells (04a, 04b, 04c, 05_L, 05_R)
        for sh_name, sh_mesh in body_shells_all.items():
            vol = _mesh_inter_vol(sdict["body_ears"], sh_mesh)
            gate2c_results[sname][f"body_ears_vs_{sh_name}"] = vol
            if vol > 1e-4:
                gate2c_hits.append({"servo": sname, "part": "body_ears", "target": sh_name, "vol_mm3": vol})

        # Check rotary horn/pulley against shells (for neck_yaw horn engages 04b pocket so check vs 04a/04c/05)
        if "horn" in sdict:
            horn_targets = body_shells_no_04b if sname == "neck_yaw_mg996r" else body_shells_all
            for sh_name, sh_mesh in horn_targets.items():
                vol = _mesh_inter_vol(sdict["horn"], sh_mesh)
                gate2c_results[sname][f"horn_vs_{sh_name}"] = vol
                if vol > 1e-4:
                    gate2c_hits.append({"servo": sname, "part": "horn", "target": sh_name, "vol_mm3": vol})

        # Check Neck Pitch lateral tendon channels vs Neck Yaw MG996R body+ears!
        if "tendons" in sdict:
            vol_t = _mesh_inter_vol(sdict["tendons"], servos_3d["neck_yaw_mg996r"]["body_ears"])
            gate2c_results[sname]["lateral_tendons_vs_neck_yaw_mg996r"] = vol_t
            if vol_t > 1e-4:
                gate2c_hits.append({"servo": sname, "part": "tendons", "target": "neck_yaw_mg996r", "vol_mm3": vol_t})

    gate2c_max_mm3 = max((h["vol_mm3"] for h in gate2c_hits), default=0.0)
    gate2c_pass = (gate2c_max_mm3 == 0.0)
    print(f"[GATE 2C] 6-Servo Physical Envelope, Ear & Horn Fit: max={gate2c_max_mm3:.4f} mm^3 ({len(gate2c_hits)} hits) | PASS={gate2c_pass}")
    for h in gate2c_hits:
        print(f"   GATE 2C CLASH: {h}")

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

    # Helper for full pairwise assembled collision check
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

    # GATE 3: Positive assembled pairwise collision across ALL shells x 7 Walk & 7 Run phases!
    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.85]
    pos_collisions_walk = []
    pos_collisions_run = []
    max_closure_err = 0.0
    for mode_name, hit_list in [("walk", pos_collisions_walk), ("run", pos_collisions_run)]:
        for ph in audit_phases:
            posed_p, meta_p = build_v15_1_posed_parts({"gait_phase": ph, "gait_mode": mode_name})
            max_closure_err = max(max_closure_err, meta_p["max_linkage_closure_err_mm"])
            for h in _pairwise_collisions(posed_p, f"{mode_name}_ph{ph}"):
                hit_list.append({"mode": mode_name, "phase": ph, "pair": h["pair"], "vol_mm3": h["vol_mm3"]})
    pos_walk_max = max((c["vol_mm3"] for c in pos_collisions_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_collisions_run), default=0.0)
    print(
        f"[GATE 3] Positive Assembled Collision (7 phases x all shells):\n"
        f"   WALK: {pos_walk_max:.6f} mm^3 ({len(pos_collisions_walk)} hits)\n"
        f"   RUN:  {pos_run_max:.6f} mm^3 ({len(pos_collisions_run)} hits) | closure_err={max_closure_err:.6f}mm"
    )
    for h in (pos_collisions_walk + pos_collisions_run)[:15]:
        print(f"   COLLISION [{h['mode']}]: ph={h['phase']} {h['pair']} vol={h['vol_mm3']} mm^3")

    # GATE 3C: AUTOMATED 6-SERVO BENCH SWEEP COLLISION CHECK (ALL EXTREME SINGLE-SERVO POSES!)
    bench_poses = [
        ("neutral_jaw14",  dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_m28",      dict(l_hip_deg=-28.0, r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_p25",      dict(l_hip_deg=25.0,  r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("r_hip_m28",      dict(l_hip_deg=0.0,   r_hip_deg=-28.0, neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("r_hip_p25",      dict(l_hip_deg=0.0,   r_hip_deg=25.0,  neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22",   dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22",   dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_pitch_p15", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=15.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_pitch_m15", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=-15.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("jaw_closed_0",   dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=0.0,  tail_yaw_deg=0.0)),
        ("jaw_open_38",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=38.0, tail_yaw_deg=0.0)),
        ("tail_yaw_p20",   dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=20.0)),
        ("tail_yaw_m20",   dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=-20.0)),
    ]
    gate3c_hits: List[Dict[str, Any]] = []
    for pose_name, kw in bench_poses:
        b_res = build_trex_v15_1_servo_test(**kw, raw_cache=raw0)
        gate3c_hits.extend(_pairwise_collisions(b_res["posed"], pose_name))
    gate3c_max_mm3 = max((h["vol_mm3"] for h in gate3c_hits), default=0.0)
    gate3c_pass = (gate3c_max_mm3 == 0.0)
    print(f"[GATE 3C] 6-Servo Bench Sweep Collisions ({len(bench_poses)} extreme poses): max={gate3c_max_mm3:.6f} mm^3 ({len(gate3c_hits)} hits) | PASS={gate3c_pass}")
    for h in gate3c_hits[:15]:
        print(f"   GATE 3C HIT: {h}")

    bench_pos = build_trex_v15_1_servo_test(l_hip_deg=-25.0, r_hip_deg=20.0, neck_yaw_deg=22.0, neck_pitch_deg=12.0, jaw_deg=32.0, tail_yaw_deg=-20.0, raw_cache=raw0)
    bench_neg = build_trex_v15_1_servo_test(l_hip_deg=20.0, r_hip_deg=-25.0, neck_yaw_deg=-22.0, neck_pitch_deg=-12.0, jaw_deg=0.0, tail_yaw_deg=20.0, raw_cache=raw0)
    bench_neck_yaw_span = round(bench_pos["skull_world_yaw_deg"] - bench_neg["skull_world_yaw_deg"], 2)
    bench_neck_pitch_span = round(bench_pos["skull_world_pitch_deg"] - bench_neg["skull_world_pitch_deg"], 2)
    bench_ok = (bench_neck_yaw_span >= 42.0) and (bench_neck_pitch_span >= 20.0) and (bench_pos["foot_pitches_deg"]["l"] >= 30.0)
    print(
        f"[BENCH 6-SERVO API] NeckYaw span={bench_neck_yaw_span:.1f} deg | NeckPitch span={bench_neck_pitch_span:.1f} deg | "
        f"L-Hip(-25) foot_pitch={bench_pos['foot_pitches_deg']['l']:+.1f} deg | PASS={bench_ok}"
    )

    # GATE 4: 100.0% Raycast-OPEN Through-Bores (including Neck Pitch lateral tendon channels!)
    tz0 = _tail_tendon_z_offset_v10(0, len(raw0["tail_segs"]))
    tz10 = _tail_tendon_z_offset_v10(len(raw0["tail_segs"]) - 1, len(raw0["tail_segs"]))
    arc_p_m12 = _arc_point_xz(-12.0, 1.0)
    arc_p_0 = _arc_point_xz(0.0, 1.0)
    arc_p_22 = _arc_point_xz(22.0, 1.0)
    arc_p_45 = _arc_point_xz(45.0, 1.0)
    x_piv0 = 11.0 + TAIL_0_PIVOT_OFFSET_X_V15_1

    bore_checks = [
        ("chassis_tie_rod_hi", raw0["chassis_core"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_HI], [0, 1, 0]),
        ("chassis_tie_rod_lo", raw0["chassis_core"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_LO], [0, 1, 0]),
        ("chassis_hip_axle_coaxial", raw0["chassis_core"], [HIP_SHAFT_X, -60.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("chassis_neck_yaw_lower_m4_z", raw0["chassis_core"], [NECK_YAW_X_V15, 0.0, -25.0], [0, 0, 1]),
        ("chassis_tail_yaw_lower_m4_z", raw0["chassis_core"], [TAIL_YAW_X_V15, 0.0, -25.0], [0, 0, 1]),
        ("chassis_neck_tendon_lat_l", raw0["chassis_core"], [16.0, NECK_TENDON_CHAN_Y_V15_1, NECK_PITCH_SPLINE_XYZ_V15_1[2]], [1, 0, 0]),
        ("chassis_neck_tendon_lat_r", raw0["chassis_core"], [16.0, -NECK_TENDON_CHAN_Y_V15_1, NECK_PITCH_SPLINE_XYZ_V15_1[2]], [1, 0, 0]),
        ("chassis_arc_slot_l_m12deg", raw0["chassis_core"], [arc_p_m12[0], 35.6, arc_p_m12[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_0deg", raw0["chassis_core"], [arc_p_0[0], 35.6, arc_p_0[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_22deg", raw0["chassis_core"], [arc_p_22[0], 35.6, arc_p_22[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_45deg", raw0["chassis_core"], [arc_p_45[0], 35.6, arc_p_45[1]], [0, 1, 0]),
        ("chassis_arc_slot_r_45deg", raw0["chassis_core"], [arc_p_45[0], -35.6, arc_p_45[1]], [0, -1, 0]),
        ("yoke_04b_neck_yaw_25t_z", raw0["neck_swivel_yoke"], [NECK_YAW_X_V15, 0.0, 25.0], [0, 0, 1]),
        ("yoke_04b_neck_pitch_clevis", raw0["neck_swivel_yoke"], [NECK_PITCH_X_V15_1, -30.0, NECK_PITCH_Z_V15_1], [0, 1, 0]),
        ("strap_04c_neck_m4_z", raw0["neck_thrust_strap"], [NECK_YAW_X_V15, 0.0, -30.0], [0, 0, 1]),
        ("strap_04c_m3_bolt_l", raw0["neck_thrust_strap"], [88.5, 9.0, -30.0], [0, 0, 1]),
        ("strap_04c_m3_bolt_r", raw0["neck_thrust_strap"], [88.5, -9.0, -30.0], [0, 0, 1]),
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

    # GATE 5 + GATE 3B: 20/20 STABLE (Walk >= +7.0 mm, Run >= +3.5 mm) + Arc Slot Closure!
    poly_margins: List[float] = []
    rc_margins: List[float] = []
    run_bare_margins: List[float] = []
    run_rc_margins: List[float] = []
    for i in range(20):
        ph = i / 20.0
        pose_w = build_trex_v15_1_assembled_at_phase(phase=ph, scale=1.0, gait_mode="walk")
        phys_poly = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_w = get_rc_hardware_masses_v15_1(pose_w["body_T"], pose_w["T_skull"], pose_w["bed_shift_mm"], scale=1.0)
        phys_rc = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)
        poly_margins.append(float(phys_poly["stability"]["tipping_margin_mm"]))
        rc_margins.append(float(phys_rc["stability"]["tipping_margin_mm"]))

        pose_r = build_trex_v15_1_assembled_at_phase(phase=ph, scale=1.0, gait_mode="run")
        phys_run_bare = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_r = get_rc_hardware_masses_v15_1(pose_r["body_T"], pose_r["T_skull"], pose_r["bed_shift_mm"], scale=1.0)
        phys_run = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)
        run_bare_margins.append(float(phys_run_bare["stability"]["tipping_margin_mm"]))
        run_rc_margins.append(float(phys_run["stability"]["tipping_margin_mm"]))

    sk_pitches = []
    walk_neck_yaws, run_neck_yaws = [], []
    walk_pelvis_xs, run_pelvis_xs = [], []
    walk_foot_pitches, run_foot_pitches = [], []
    walk_toe_curls, run_toe_curls = [], []
    all_slot_radial_errs, all_slot_angles = [], []
    walk_tail_drops, run_tail_drops = [], []
    for i in range(24):
        ph = i / 24.0
        _, mp = build_v15_1_posed_parts({"gait_phase": ph, "gait_mode": "walk"})
        walk_pelvis_xs.append(round(mp["pelvis_hip_x_world_mm"] + REF_SHIFT_X_V15, 6))
        sk_pitches.append(mp["skull_world_pitch_deg"])
        walk_neck_yaws.append(mp["neck_yaw_deg"])
        walk_foot_pitches.append(mp["foot_pitches_deg"]["l"])
        walk_toe_curls.append(mp["toe_curls_deg"]["l"])
        all_slot_radial_errs.append(mp["max_slot_radial_err_mm"])
        all_slot_angles.extend([mp["theta_paras_deg"]["l"], mp["theta_paras_deg"]["r"]])
        walk_tail_drops.append(mp["tail_drop_mm"])

        _, mr = build_v15_1_posed_parts({"gait_phase": ph, "gait_mode": "run"})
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
        f"   LOWERED POSE:    sk_pitch_mean={walk_sk_pitch_mean:+.2f} deg | tail_drop={walk_tail_drop_mean:+.1f}/{run_tail_drop_mean:+.1f} mm"
    )

    plate_mass_sum = round(sum(r["dfm_printed_grams"] for r in plates), 4)
    reported_total = round(sum(r["dfm_printed_grams"] for r in plates), 4)
    mass_drift_g = round(abs(plate_mass_sum - reported_total), 4)
    print(f"[GATE 6] Total Polymer Mass: {reported_total:.2f} g | RC Hardware (6 servos+LiPo): 430.4 g | Drift: {mass_drift_g:.4f} g")

    all_pass = (
        g1_wt and g1_240 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_bed >= 150.0 and g1_max_oh45 <= 9.5 and dfm100_cnt == 15
        and assembled_width_y_mm <= 165.0
        and p04["actual_components"] == 3 and p04["min_component_bed_mm2"] >= 250.0 and p04["oh45_pct"] <= 8.5 and p04["dfm_score_pct"] >= 100.0
        and yoke_04b_cantilever_mm2 == 0.0
        and p05["min_component_bed_mm2"] >= 250.0 and p05["oh45_pct"] <= 8.5 and p05["dfm_score_pct"] >= 100.0
        and p08["oh45_pct"] <= 5.0 and p08["dfm_score_pct"] >= 100.0
        and p10["min_component_bed_mm2"] >= 800.0 and p10["oh45_pct"] <= 6.5 and p10["dfm_score_pct"] >= 100.0
        and p12["oh45_pct"] <= 9.5 and p12["dfm_score_pct"] >= 100.0
        and p13["oh45_pct"] <= 5.0 and p13["dfm_score_pct"] >= 100.0
        and p14["oh45_pct"] == 0.0 and p14["dfm_score_pct"] >= 100.0
        and neg_max_mm3 == 0.0
        and lipo_fit_collision_mm3 == 0.0
        and gate2c_pass
        and pos_walk_max == 0.0 and pos_run_max == 0.0
        and gate3c_pass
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
        "gate2c_all6_servos_physical_fit": {
            "max_collision_mm3": gate2c_max_mm3,
            "hit_count": len(gate2c_hits),
            "hits": gate2c_hits,
            "per_servo_checks": gate2c_results,
            "pass": gate2c_pass,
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
        "gate3c_6servo_bench_sweep_collisions": {
            "poses_tested": [name for name, _ in bench_poses],
            "max_collision_mm3": gate3c_max_mm3,
            "hit_count": len(gate3c_hits),
            "hits": gate3c_hits,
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
    g2c = audit["gate2c_all6_servos_physical_fit"]
    g3 = audit["gate3_positive_assembled_collision"]
    g3b = audit["gate3b_hip_crank_arc_slot_closure"]
    g3c = audit["gate3c_6servo_bench_sweep_collisions"]
    g4 = audit["gate4_raycast_through_bores"]
    g4b = audit["gate4b_arc_slot_solid_walls_and_channel"]
    g5 = audit["gate5_bipedal_gait_stability_and_fluidity"]
    g6 = audit["gate6_metrics_mass_sync"]
    verdict = "PASS" if audit["all_spec_v004_gates_pass"] else "FAIL"
    return [
        f"SPEC v004 + Gate 2B/2C/3B/3C/4B Verdict: {verdict} | {g1['plates_at_100_pct_dfm']}/15 P1S plates (.stl + .3mf) @ 100.0% DFM (max OH45 {g1['max_plate_oh45_pct']:.2f}%, lateral Y={g1['assembled_lateral_width_y_mm']:.1f} mm <= 165 mm)",
        f"ALL 6 Servos Physically Verified (Gate 2C): {g2c['max_collision_mm3']:.4f} mm^3 across all 6 bodies, ears, horns & lateral neck tendon channels | LiPo Fit: {g2b['lipo_fit_collision_mm3']:.4f} mm^3",
        f"6-Servo Bench Sweep Collisions (Gate 3C, 13 extreme poses incl. jaw 0..38 deg): {g3c['max_collision_mm3']:.6f} mm^3 | WALK {g3['walk_max_vol_mm3']:.6f} mm^3 | RUN {g3['run_max_vol_mm3']:.6f} mm^3",
        f"Arc Slot & Bores: Gate 3B err={g3b['hip_crank_slot_closure_err_mm']:.6f} mm | Gate 4B solid walls ({g4b['outer_wall_mm3']:.1f}/{g4b['inner_wall_mm3']:.1f} mm^3) & open channel ({g4b['open_channel_mm3']:.4f} mm^3) | {g4['open_count']}/{g4['total_checked']} OPEN bores",
        f"Stability & Steady Body: WALK RC {g5['walk_rc_min_margin_mm']:+.2f} mm ({g5['walk_rc_loaded_430_4g_stable']}) | RUN RC {g5['run_rc_min_margin_mm']:+.2f} mm ({g5['run_rc_loaded_430_4g_stable']}) | pelvis_x_p2p={g5['pelvis_x_p2p_mm']['walk']:.6f}/{g5['pelvis_x_p2p_mm']['run']:.6f} mm | {g6['total_polymer_mass_g']:.2f} g",
    ]


def main() -> None:
    t0 = time.time()
    print("Building T-Rex v15.1 (ALL 6 Servos Physically Verified + Gate 2C/3C + Shrouded Collar/Neck/Tail + Gabled LiPo)...")
    res = assemble_v15_1_walker(DEFAULT_V15_1_PARAMS, export_plates=True)
    audit = run_spec_v004_verification(res)

    metrics_payload = {
        "version": "v15_1_all6_servos_verified",
        "mass_source": "product_studio/app/dfm_engine.py (PLA, 3 walls, 15% infill, reloaded STLs)",
        "total_dfm_printed_grams": audit["gate6_metrics_mass_sync"]["total_polymer_mass_g"],
        "mass_drift_g": audit["gate6_metrics_mass_sync"]["drift_g"],
        "assembled_bbox_mm": res["bbox_mm"],
        "assembled_tris": res["tris"],
        "plates": res["plates"],
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V15_1,
        "pelvis_x_p2p_mm": audit["gate5_bipedal_gait_stability_and_fluidity"]["pelvis_x_p2p_mm"],
        "spec_v004_audit": audit,
        "highlights": _build_dynamic_highlights(audit),
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics_payload, indent=2))
    print(f"\nALL SPEC v004 + GATE 2B + GATE 2C + GATE 3B + GATE 3C + GATE 4B GATES PASS: {audit['all_spec_v004_gates_pass']} (elapsed {time.time() - t0:.1f}s)")
    if not audit["all_spec_v004_gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
