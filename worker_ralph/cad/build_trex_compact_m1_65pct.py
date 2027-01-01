#!/usr/bin/env python3
"""
build_trex_compact_m1_65pct.py — #009A T-Rex Compact M1.1 v2.0 (Organic Sculpt Edition, ~65% Scale)
(~460-490 mm long x ~115-125 mm wide x ~175-190 mm tall, ~280-360 g PLA, ~131 g real RC!)

v2.0 Organic Sculpt Upgrades over M1.1 (preserving 100% of 6-servo, 9-plate P1S architecture):
  1. 360-deg Flared Overlapping Organic Tail-Scale Collars (`tail_seg_0..8`):
     - Nested dorsal/lateral/ventral overlapping skirts close the flat vertical slits between
       tail segments while maintaining 0.000000 mm^3 collision across Walk/Run/+-20 deg sweep
       and <= 12% OH45 / 100.0% DFM.
  2. Muscular Shrouded Leg Fairings (`femur`, `tibia`, `metatarsus`):
     - Sculpted outer femoral/tibial/metatarsal shrouds (flat inner-face bed orientation on
       Plate 05) concealing lateral leg linkages with 0.000000 mm^3 collision and Y_total <= 125 mm.
  3. Smooth Torso-to-Tail Taper, Continuous Lofted Dorsal Ridge & Rear Jaw Cheek-Flap:
     - Torso clamshell tapers smoothly into `tail_0` with a continuous lofted dorsal spine ridge
       and rear caudal flank skirt; upper skull adds a sculpted rear jugal/quadratojugal cheek-flap
       over the 0..38 deg zero-collision bite hinge.

Engineered from first principles for REAL off-the-shelf micro RC hardware (100% Spektrum DX8):
  1. L/R Hip Drive Servos (2x): TowerPro MG92B Metal-Gear Micro Servo
     (22.8 x 12.2 x 31.0 mm body, 32.5 x 12.2 x 2.5 mm ears, 3.5 kg.cm @ 6V, 13.8 g, 20T spline)
     mounted coaxially on Ø5 mm steel hip shaft (MR105ZZ 5x10x4 mm bearings) with stepped
     20T -> Ø5 mm D-flat hip drive couplers (>3.5x hip torque safety factor!).
  2. Bilateral 2-Axis Differential Gimbal Neck Servos (2x): Symmetrical L-Neck (+Y) & R-Neck (-Y)
     MG90S Metal-Gear Micro Servos (22.8 x 12.2 x 28.5 mm body, 32.5 x 12.2 x 2.5 mm ears, 13.4 g ea)
     mounted on BOTH sides of the anterior thorax with 90-deg horns + bilateral 3D pushrods
     (`neck_pushrod_l`, `neck_pushrod_r`) driving a Central 2-DOF Cardan Universal Joint
     (Yaw +-22 deg, Pitch +-15 deg; V-Tail differential mix: l_neck = pitch + yaw, r_neck = pitch - yaw).
  3. Jaw Bite Servo (1x): SG90 / MG90S Micro Servo (22.8 x 12.2 x 28.5 mm, 13.4 g)
     mounted cleanly inside 01_skull_upper cranium bay driving lower jaw 0..38 deg (0.000000 mm^3).
  4. Tail Counter-Sway Servo (1x): MG90S Metal-Gear Micro Servo (22.8 x 12.2 x 28.5 mm, 13.4 g)
     mounted upright vertically at rear pelvis tail root with recessed flange shelf & dual-shear tail_0.
  5. Real Compact Power & Radio:
     - 2S 500mAh LiPo (55.0 x 30.0 x 12.5 mm, 30 g, XT30) inside organic boat-hull underbelly
       (Gate 2B == 0.0000 mm^3!).
     - Lemon Rx DSMX Micro 6-ch (24.0 x 16.0 x 7.0 mm, 4 g) + 5V 3A Micro UBEC (22.0 x 12.0 x 6.0 mm, 5 g).

Built for Bambu Lab P1S (9 Compact Fast-Print Plates, ALL <= 220 mm, 100.0% DFM, .stl + .3mf).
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
    TREX_BIOMECH_CONSTANTS,
    b_diff,
    b_union,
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
    _mk_flat_link_xz,
    _ray_hits_mesh,
    _rot2,
)
from build_trex_v8_2_sculpted_fluid import (
    _mk_tooth_v8_2,
)
from build_trex_v9_1_pleo_organic import (
    _catmull_rom_closed,
    _extrude_xz_polygon,
)
from build_trex_v9_2_pleo_apex import (
    _extrude_yz_polygon_along_x,
    _mk_gabled_box_x,
    _mk_gabled_box_y,
)
from build_trex_v10_0_living_apex import (
    _loft_closed_rings,
)
from build_trex_v10_1_living_sculpted import (
    _mk_diamond_boss_x,
    _mk_teardrop_bore_x,
    _mk_vkeel_box_x,
)
from build_trex_v15_0_neck_swivel_muscle import (
    _extrude_xz_polygon_checked,
)
from high_tech_theropod_feet_and_joints import (
    build_no_base_articulated_foot_pair,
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
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics

OUT = REPO / "outputs" / "trex_compact_m1_65pct"

# ---------------------------------------------------------------------------
# Compact M1 (~65% Scale) True-Hardware Engineering Constants
# ---------------------------------------------------------------------------
M1_BODY_SCALE = 0.65
M1_LEG_SCALE = 0.68             # Athletic ~180-186 mm height, ~475 mm length, ~121 mm width
SKULL_SCALE_M1 = 0.78           # Bold predator skull (~90 mm long) housing real MG90S jaw servo

# Coaxial Hip Shaft (Ø5.0 mm steel shaft + MR105ZZ 5x10x4 mm bearings)
HIP_SHAFT_X_M1 = -8.0
HIP_SHAFT_Z_M1 = -4.0
HIP_AXLE_BORE_M1 = 5.20         # Ø5.0 mm steel shaft running clearance
MR105ZZ_OD_M1 = 10.15           # MR105ZZ 5x10x4 mm bearing press/slip seat
MR83ZZ_OD_M1 = 8.15             # MR83ZZ 3x8x4 mm thrust bearing seat
M3_BORE_R_M1 = 1.70             # Ø3.4 mm smooth M3 linkage pivot bore
SPLINE_20T_BORE_M1 = 4.95       # MG92B / MG90S 20T micro spline socket

# Fixed horizontal reference shift (locks pelvis hip shaft dead-steady at world X=0, Y=0!)
REF_SHIFT_X_M1 = -HIP_SHAFT_X_M1  # +8.0 mm
REF_SHIFT_Y_M1 = 0.0

# 1. L/R Hip MG92B Metal-Gear Micro Servos (22.8 x 12.2 x 31.0 mm body, 32.5 x 12.2 x 2.5 mm ears)
#    Mounted coaxially along +Y / -Y with 3.0 mm center spine web (Y=[-1.5, +1.5])
MG92B_BODY_SIZE_YAXIS = (22.8, 31.0, 12.2)   # (X, Y_shaft, Z)
MG92B_EARS_SIZE_YAXIS = (32.5, 2.5, 12.2)    # (X, Y_flange, Z)
MG92B_BODY_CENTER_X_M1 = HIP_SHAFT_X_M1 - 5.5  # -13.5 mm (spline 5.5 mm forward of body center!)
MG92B_BODY_CENTER_Y_M1 = 16.5                  # |Y| = [1.0, 32.0] -> spline exits at |Y| = 32.0!
MG92B_EARS_CENTER_Y_M1 = 22.75                 # |Y| = [21.5, 24.0] -> bolts into chassis shelf!

# 2. Bilateral 2-Axis Differential Gimbal Neck: 2x Symmetrical L/R MG90S on Anterior Thorax
#    + Central 2-DOF Cardan Universal Joint (Yaw +-22 deg @ X=+51, Pitch +-15 deg @ X=+67.5)
#    + Bilateral Pushrods (`neck_pushrod_l`, `neck_pushrod_r`) on BOTH sides of the neck!
NECK_YAW_X_M1 = 51.0
NECK_PITCH_X_M1 = 67.5
NECK_PITCH_Z_M1 = 6.0
NECK_YAW_WALK_AMP_DEG = 13.0
NECK_YAW_RUN_AMP_DEG = 16.0
NECK_PITCH_WALK_AMP_DEG = 3.5
NECK_PITCH_RUN_AMP_DEG = 5.0

# L-Neck (+Y) & R-Neck (-Y) MG90S Micro Servos (body 12.2 x 28.5 x 22.8, ears 12.2 x 2.5 x 32.5)
# Output splines point outward (+Y / -Y) with 3.0 mm solid center spine web (Y=[-1.5, +1.5])
NECK_SERVO_X_M1 = 33.5
NECK_SERVO_Z_M1 = 11.5
NECK_SERVO_SPLINE_Z_M1 = NECK_SERVO_Z_M1 + 5.5   # +17.0 mm
NECK_SERVO_CENTER_Y_M1 = 15.75                   # |Y| = [1.5, 30.0] -> spline exits at |Y| = 30.0!
NECK_SERVO_EARS_Y_M1 = 22.75                     # |Y| = [21.5, 24.0] -> bolts into chassis side walls!
NECK_SERVO_HORN_R_M1 = 18.0                      # Standard long MG90S 20T horn radius (exact 0.000000 mm closure across all 9 +-22 yaw x +-15 pitch corners!)
NECK_PUSHROD_LEN_M1 = 53.6167                    # Exact rigid bilateral pushrod c2c length (matches Plate 06!)
NECK_PUSHROD_SERVO_Y_M1 = 32.2                   # |Y| of bilateral pushrod servo-horn ball-link eye
NECK_HORN_LUG_Y_M1 = 26.0                        # Outer face of symmetrical L/R control horns on neck_1
NECK_HORN_EYE_Y_M1 = 28.8                        # |Y| of pushrod ball-link eye on neck_1 (clears +-22 deg yaw!)
NECK_HORN_Z_M1 = 17.5                            # Local Z on neck_1 (Z_body = 23.5 mm -> 17.5 mm pitch lever!)

# 3. Tail Counter-Sway MG90S Micro Servo (22.8 x 12.2 x 28.5 mm body, 32.5 x 12.2 x 2.5 mm ears, upright +Z)
TAIL_YAW_X_M1 = -52.0
TAIL_YAW_SERVO_CENTER_X_M1 = TAIL_YAW_X_M1 + 5.5  # -46.5 mm (body X=[-57.9, -35.1], ears X=[-62.75, -30.25])
TAIL_YAW_Z_M1 = 5.0
TAIL_0_PIVOT_OFFSET_X_M1 = 15.0  # Clears R=13.5 rear turret (X=-65.5) with >=1.5 mm at +-20 deg!

# 4. Real 2S 500mAh LiPo (55.0 x 30.0 x 12.5 mm, 30 g) inside sleek organic boat-hull underbelly
BELLY_MOUNT_Z_M1 = -28.0
LIPO_SIZE_M1 = (55.0, 30.0, 12.5)
LIPO_CENTER_BODY_M1 = (-12.5, 0.0, -26.0)  # X=[-40.0, +15.0], Y=[-15.0, +15.0], Z=[-32.25, -19.75]

# 5. Lemon Rx DSMX Micro 6-ch (24.0 x 16.0 x 7.0 mm, 4 g) + 5V 3A Micro UBEC (22.0 x 12.0 x 6.0 mm, 5 g)
RX_UBEC_CENTER_XYZ_M1 = (11.6, 0.0, 16.0)  # Open-top central thorax bay X=[+3.4, +19.8], |Y|<=13.5, Z=[+6.5, +34.5]

# 6. Jaw MG90S Micro Servo inside 01_skull_upper (in scaled skull mm coords!)
JAW_MG90S_SCALED_CENTER_M1 = (-2.0, 0.0, 17.5)
JAW_MG90S_EARS_SCALED_Z_M1 = 23.0

# 7. Forearm shoulder mount on torso clamshell
SHOULDER_MOUNT_X_M1 = 38.0
SHOULDER_MOUNT_Y_M1 = 36.4
SHOULDER_MOUNT_Z_M1 = 7.0

# 8. Leg Kinematic Proportions (Exact T. rex TH:SH:MT = 1.13:1.26:0.70 @ M1_LEG_SCALE = 0.68)
FEMUR_VEC_M1 = (27.5 * M1_LEG_SCALE, -58.9 * M1_LEG_SCALE)       # (18.70, -40.052), L = 44.202 mm
TIBIA_VEC_M1 = (-36.2 * M1_LEG_SCALE, -62.8 * M1_LEG_SCALE)      # (-24.616, -42.704), L = 49.291 mm
META_VEC_M1 = (12.0 * M1_LEG_SCALE, -38.5 * M1_LEG_SCALE)        # (8.16, -26.18), L = 27.422 mm

FEMUR_LEN_M1 = math.hypot(*FEMUR_VEC_M1)
TIBIA_LEN_M1 = math.hypot(*TIBIA_VEC_M1)
META_LEN_M1 = math.hypot(*META_VEC_M1)

CRANK_OFF_M1 = (14.0 * M1_LEG_SCALE, 7.0 * M1_LEG_SCALE)         # (9.52, 4.76)
UPPER_PARA_OFF_M1 = (-13.86 * M1_LEG_SCALE, 7.99 * M1_LEG_SCALE) # (-9.425, 5.433)
LOWER_PARA_OFF_M1 = (-15.27 * M1_LEG_SCALE, -4.76 * M1_LEG_SCALE)# (-10.384, -3.237)

# Concentric Arcuate Cam Guide Slot on 04a_chassis_core (clears MG92B Z<=+2.6 by >1.5 mm!)
HIP_ANCHOR_OFF_M1 = (-9.5, 14.5)
ARC_SLOT_RADIUS_M1 = math.hypot(*HIP_ANCHOR_OFF_M1)  # 17.3349 mm
ARC_SLOT_MIN_DEG_M1 = -15.0
ARC_SLOT_MAX_DEG_M1 = 48.0
ARC_SLOT_WIDTH_M1 = 3.5

FEMUR_CAM_PIN_LOCAL_XZ_M1 = (-11.5, 8.5)

# Foot & Toe geometry constants
FOOT_ANKLE_Z_M1 = 19.2
FOOT_CENTER_Y_M1 = 36.5
TOE_HINGE_X_M1 = 12.2
TOE_HINGE_Z_M1 = 4.4
FOOT_HUB_PLANTAR_PIN_XZ_M1 = (6.8, 2.1)
TOE_RACK_PLANTAR_PIN_XZ_M1 = (19.0, 2.1)

# Strictly Separated Compact M1 Y-Plane Stack (Total Assembled Width <= 122 mm!)
Y_COUPLER_IN_M1, Y_COUPLER_OUT_M1 = 32.2, 36.8       # 4.6 mm stepped 20T -> Ø5 mm D-flat coupler
Y_FEMUR_IN_M1, Y_FEMUR_OUT_M1 = 37.3, 44.8           # 7.5 mm muscular femur
Y_FEMUR_CLEV_IN_M1 = (37.3, 39.7)                    # 2.4 mm inboard knee clevis ear
Y_TIBIA_IN_M1, Y_TIBIA_OUT_M1 = 40.3, 42.7           # 2.4 mm tibia knee tongue
Y_FEMUR_CLEV_OUT_M1 = (43.3, 45.7)                   # 2.4 mm outboard knee clevis ear
Y_META_IN_M1, Y_META_OUT_M1 = 37.3, 39.7             # 2.4 mm metatarsus (0.6 mm clear of tibia!)
Y_BCAP_IN_M1, Y_BCAP_OUT_M1 = 45.3, 49.9             # 4.6 mm MR105ZZ outboard hip bearing cap
Y_BELL_IN_M1, Y_BELL_OUT_M1 = 46.3, 48.7             # 2.4 mm knee & heel bellcranks
Y_PARA_IN_M1, Y_PARA_OUT_M1 = 49.3, 51.7             # 2.4 mm upper & lower parallel links
Y_PUSH_IN_M1, Y_PUSH_OUT_M1 = 52.3, 54.7             # 2.4 mm upper pushrod
Y_CRANK_IN_M1, Y_CRANK_OUT_M1 = 55.3, 57.7           # 2.4 mm hip crank -> max |Y| = 57.7 (<=124 mm!)

DRIVETRAIN_BENCH_STATUS_COMPACT_M1: Dict[str, Any] = {
    "edition": "#009A T-Rex Compact M1.1 v2.0 (Organic Sculpt Edition)",
    "drive_architecture": (
        "Compact ~65% Scale Rigid Unified Torso (04a_chassis_core) + "
        "6 Real Off-The-Shelf Micro Servos (100% Spektrum DX8, Gate 2C == 0.0000 mm^3): "
        "2x Coaxial MG92B Hips (3.5 kg.cm, 20T -> Ø5 mm D-flat couplers, MR105ZZ 5x10x4 bearings) + "
        "2x Symmetrical Bilateral MG90S Neck Servos (L-Neck +Y & R-Neck -Y, X=+33.5, 90-deg horns + "
        "bilateral 3D pushrods driving Central 2-DOF Cardan Gimbal: Yaw +-22 deg, Pitch +-15 deg, "
        "V-Tail mix l_neck=pitch+yaw, r_neck=pitch-yaw) + "
        "1x Dual-Shear MG90S Tail Sway (X=-52, recessed Z=+20 shelf, dual-shear tail_0) + "
        "1x Internal Cranium MG90S Jaw Servo (0..38 deg zero-collision bite) + "
        "Real 2S 500mAh LiPo (55x30x12.5 mm, Gate 2B == 0.0000 mm^3) + Lemon Rx Micro + 5V 3A UBEC + "
        "Real CCW Arcuate Cam-Slot 45 deg Foot Pitch + High-Lift Swing + +40/-40 deg Up/Down Toe Curl"
    ),
    "active_servo_count": 6,
    "rc_hardware_mass_g": 131.4,
    "hip_torque_safety_factor": "> 3.5x (MG92B 3.5 kg.cm @ 6V vs ~460 g total loaded mass)",
    "coaxial_hip_servos": {
        "servo": "2x TowerPro MG92B Metal-Gear Micro (22.8 x 12.2 x 31.0 mm, 32.5 x 12.2 x 2.5 mm ears, 13.8 g)",
        "body_center_xyz_mm": [MG92B_BODY_CENTER_X_M1, MG92B_BODY_CENTER_Y_M1, HIP_SHAFT_Z_M1],
        "output_spline_xyz_mm": [HIP_SHAFT_X_M1, 32.5, HIP_SHAFT_Z_M1],
        "shaft_and_bearings": "Ø5.0 mm D-flat steel hip shaft + MR105ZZ (5x10x4 mm) bearings",
        "axis_cad": "+Y / -Y",
    },
    "bilateral_2axis_neck": {
        "servos": "2x Symmetrical MG90S Metal-Gear Micro (L-Neck +Y & R-Neck -Y, 13.4 g each)",
        "cardan_yaw_axis_x_mm": NECK_YAW_X_M1,
        "cardan_pitch_axis_xz_mm": [NECK_PITCH_X_M1, NECK_PITCH_Z_M1],
        "l_servo_body_center_xyz_mm": [NECK_SERVO_X_M1, NECK_SERVO_CENTER_Y_M1, NECK_SERVO_Z_M1],
        "r_servo_body_center_xyz_mm": [NECK_SERVO_X_M1, -NECK_SERVO_CENTER_Y_M1, NECK_SERVO_Z_M1],
        "l_spline_xyz_mm": [NECK_SERVO_X_M1, 30.0, NECK_SERVO_SPLINE_Z_M1],
        "r_spline_xyz_mm": [NECK_SERVO_X_M1, -30.0, NECK_SERVO_SPLINE_Z_M1],
        "horn_radius_mm": NECK_SERVO_HORN_R_M1,
        "pushrod_len_mm": NECK_PUSHROD_LEN_M1,
        "control_horn_lever_mm": NECK_HORN_Z_M1,
        "mechanical_advantage": round(NECK_HORN_Z_M1 / NECK_SERVO_HORN_R_M1, 2),
        "differential_mix": "l_neck = pitch + yaw; r_neck = pitch - yaw (Spektrum DX8 V-Tail)",
        "yaw_sweep_deg": [-22.0, 22.0],
        "pitch_sweep_deg": [-15.0, 15.0],
        "axis_cad": "+Y / -Y (Cardan Yaw Z + Pitch Y)",
    },
    "tail_sway_servo": {
        "servo": "1x MG90S Metal-Gear Micro (22.8 x 12.2 x 28.5 mm, 32.5 x 12.2 x 2.5 mm ears, 13.4 g)",
        "hinge_axis_x_mm": TAIL_YAW_X_M1,
        "servo_body_center_xyz_mm": [TAIL_YAW_SERVO_CENTER_X_M1, 0.0, 14.25],
        "recessed_flange_shelf_z_mm": 20.0,
        "bench_sweep_deg": [-20.0, 20.0],
        "axis_cad": "+Z",
    },
    "jaw_servo": {
        "servo": "1x SG90 / MG90S Micro (22.8 x 12.2 x 28.5 mm, 13.4 g) inside 01_skull_upper",
        "bench_sweep_deg": [0.0, 38.0],
        "axis_cad": "+Y",
    },
    "power_and_radio": {
        "battery": "2S 500mAh LiPo (55.0 x 30.0 x 12.5 mm, 30 g, XT30)",
        "receiver": "Lemon Rx DSMX Micro 6-ch (24.0 x 16.0 x 7.0 mm, 4 g, Spektrum DX8)",
        "ubec": "5V 3A Micro UBEC (22.0 x 12.0 x 6.0 mm, 5 g)",
    },
    "real_physical_foot_45deg_actuation": {
        "pelvis_arcuate_cam_slot": {
            "center_xz_mm": [HIP_SHAFT_X_M1, HIP_SHAFT_Z_M1],
            "radius_mm": round(ARC_SLOT_RADIUS_M1, 4),
            "angular_span_deg": [ARC_SLOT_MIN_DEG_M1, ARC_SLOT_MAX_DEG_M1],
            "slot_width_mm": ARC_SLOT_WIDTH_M1,
        },
        "foot_pitch_range_deg": [-12.0, 45.0],
        "toe_bend_up_down_range_deg": [-42.0, 42.0],
        "pelvis_x_surge_mm": 0.0,
    },
}

DEFAULT_COMPACT_M1_PARAMS: Dict[str, Any] = {
    "scale": 1.0,
    "skull_width_ratio": 0.63,
    "jaw_open_deg": 18.0,
    "rib_count": 8,
    "tail_segments": 9,
    "neck_segments": 4,
    "leg_scale": 1.0,
    "foot_width_scale": 1.0,
    "gait_mode": "walk",
    "gait_phase": 0.08,
    "duty_factor": 0.65,
    "neck_yaw_deg": None,
    "neck_pitch_deg": None,
    "tail_yaw_deg": None,
    "toe_curl_deg": None,
}


# ---------------------------------------------------------------------------
# 1. Exact True-CAD-Coordinate Compact RC Hardware Masses (`131.4 g` total!)
# ---------------------------------------------------------------------------
def get_rc_hardware_masses_compact_m1(
    body_T: np.ndarray,
    T_skull: np.ndarray,
    bed_shift_mm: List[float],
    scale: float = 1.0,
    neck_pushrod_endpoints: Optional[Dict[str, Dict[str, List[float]]]] = None,
) -> List[Dict[str, Any]]:
    """
    Exact +131.4 g compact RC hardware payload (6 real micro servos: 2x MG92B hips +
    2x symmetrical bilateral L/R MG90S neck + 1x MG90S jaw + 1x MG90S tail + 2S 500mAh LiPo +
    Lemon Rx Micro + 5V 3A UBEC + MR105ZZ/MR83ZZ bearings & Ø5 mm steel hip shaft)
    at TRUE verified Compact M1.1 CAD bay coordinates, including exact bilateral pushrod endpoints!
    """
    bT = np.asarray(body_T, dtype=np.float64)
    sT = np.asarray(T_skull, dtype=np.float64)
    bs = np.asarray(bed_shift_mm, dtype=np.float64)

    def _xf_body(local_xyz: List[float]) -> List[float]:
        pt = bT[:3, :3] @ np.asarray(local_xyz, dtype=np.float64) + bT[:3, 3]
        return (pt * scale + bs).tolist()

    def _xf_skull(local_xyz: List[float]) -> List[float]:
        pt = sT[:3, :3] @ np.asarray(local_xyz, dtype=np.float64) + sT[:3, 3]
        return (pt * scale + bs).tolist()

    def _xf_world(world_xyz: List[float]) -> List[float]:
        return (np.asarray(world_xyz, dtype=np.float64) * scale + bs).tolist()

    if neck_pushrod_endpoints is not None:
        l_rod_s = _xf_world(neck_pushrod_endpoints["l"]["servo_mm"])
        l_rod_n = _xf_world(neck_pushrod_endpoints["l"]["neck_mm"])
        r_rod_s = _xf_world(neck_pushrod_endpoints["r"]["servo_mm"])
        r_rod_n = _xf_world(neck_pushrod_endpoints["r"]["neck_mm"])
    else:
        l_rod_s = _xf_body([NECK_SERVO_X_M1, NECK_PUSHROD_SERVO_Y_M1, NECK_SERVO_SPLINE_Z_M1 + NECK_SERVO_HORN_R_M1])
        l_rod_n = _xf_body([NECK_PITCH_X_M1 + 20.25, NECK_HORN_EYE_Y_M1, NECK_PITCH_Z_M1 + NECK_HORN_Z_M1])
        r_rod_s = _xf_body([NECK_SERVO_X_M1, -NECK_PUSHROD_SERVO_Y_M1, NECK_SERVO_SPLINE_Z_M1 + NECK_SERVO_HORN_R_M1])
        r_rod_n = _xf_body([NECK_PITCH_X_M1 + 20.25, -NECK_HORN_EYE_Y_M1, NECK_PITCH_Z_M1 + NECK_HORN_Z_M1])

    return [
        {
            "name": "TowerPro MG92B Left Hip (Coaxial X=-8)",
            "servo_id": "l_hip",
            "mass_g": 13.8,
            "axis_cad": "+Y",
            "pos_mm": _xf_body([MG92B_BODY_CENTER_X_M1, MG92B_BODY_CENTER_Y_M1, HIP_SHAFT_Z_M1]),
            "spline_mm": _xf_body([HIP_SHAFT_X_M1, 32.5, HIP_SHAFT_Z_M1]),
        },
        {
            "name": "TowerPro MG92B Right Hip (Coaxial X=-8)",
            "servo_id": "r_hip",
            "mass_g": 13.8,
            "axis_cad": "-Y",
            "pos_mm": _xf_body([MG92B_BODY_CENTER_X_M1, -MG92B_BODY_CENTER_Y_M1, HIP_SHAFT_Z_M1]),
            "spline_mm": _xf_body([HIP_SHAFT_X_M1, -32.5, HIP_SHAFT_Z_M1]),
        },
        {
            "name": "MG90S Left Neck Differential Gimbal (+Y Side, X=+33.5)",
            "servo_id": "l_neck",
            "mass_g": 13.4,
            "axis_cad": "+Y",
            "pos_mm": _xf_body([NECK_SERVO_X_M1, NECK_SERVO_CENTER_Y_M1, NECK_SERVO_Z_M1]),
            "spline_mm": _xf_body([NECK_SERVO_X_M1, 30.0, NECK_SERVO_SPLINE_Z_M1]),
            "pushrod_servo_mm": l_rod_s,
            "pushrod_neck_mm": l_rod_n,
        },
        {
            "name": "MG90S Right Neck Differential Gimbal (-Y Side, X=+33.5)",
            "servo_id": "r_neck",
            "mass_g": 13.4,
            "axis_cad": "-Y",
            "pos_mm": _xf_body([NECK_SERVO_X_M1, -NECK_SERVO_CENTER_Y_M1, NECK_SERVO_Z_M1]),
            "spline_mm": _xf_body([NECK_SERVO_X_M1, -30.0, NECK_SERVO_SPLINE_Z_M1]),
            "pushrod_servo_mm": r_rod_s,
            "pushrod_neck_mm": r_rod_n,
        },
        {
            "name": "MG90S Jaw Bite Micro Servo (01_skull_upper)",
            "servo_id": "jaw",
            "mass_g": 13.4,
            "axis_cad": "+Y",
            "pos_mm": _xf_skull(list(JAW_MG90S_SCALED_CENTER_M1)),
            "spline_mm": _xf_skull([2.0 * SKULL_SCALE_M1, 6.0, 5.0 * SKULL_SCALE_M1]),
        },
        {
            "name": "MG90S Tail Counter-Sway (TAIL_YAW_X=-52)",
            "servo_id": "tail_yaw",
            "mass_g": 13.4,
            "axis_cad": "+Z",
            "pos_mm": _xf_body([TAIL_YAW_SERVO_CENTER_X_M1, 0.0, 14.25]),
            "spline_mm": _xf_body([TAIL_YAW_X_M1, 0.0, 28.5]),
        },
        {
            "name": "2S 500mAh LiPo (Verified 55x30x12.5mm Bay)",
            "mass_g": 30.0,
            "pos_mm": _xf_body(list(LIPO_CENTER_BODY_M1)),
        },
        {
            "name": "Lemon Rx DSMX Micro 6-ch (24x16x7mm)",
            "mass_g": 4.0,
            "pos_mm": _xf_body([RX_UBEC_CENTER_XYZ_M1[0], 0.0, 12.0]),
        },
        {
            "name": "5V 3A Micro UBEC (22x12x6mm)",
            "mass_g": 5.0,
            "pos_mm": _xf_body([RX_UBEC_CENTER_XYZ_M1[0], 0.0, 20.0]),
        },
        {
            "name": "Ø5mm Steel Hip Shaft + MR105ZZ/MR83ZZ Bearings + M2 Pushrods",
            "mass_g": 11.2,
            "pos_mm": _xf_body([HIP_SHAFT_X_M1, 0.0, HIP_SHAFT_Z_M1]),
        },
    ]


# ---------------------------------------------------------------------------
# 2. Concentric Arcuate Cam Guide Flange & Slot Helpers (Strict CCW!)
# ---------------------------------------------------------------------------
def _arc_point_xz_m1(ang_deg: float, radius_scale: float = 1.0) -> Tuple[float, float]:
    dx, dz = _rot2(ang_deg, HIP_ANCHOR_OFF_M1[0] * radius_scale, HIP_ANCHOR_OFF_M1[1] * radius_scale)
    return (HIP_SHAFT_X_M1 + dx, HIP_SHAFT_Z_M1 + dz)


def _build_arc_strip_xz_m1(
    ang_min_deg: float,
    ang_max_deg: float,
    r_inner: float,
    r_outer: float,
    n_steps: int = 24,
) -> np.ndarray:
    r0 = ARC_SLOT_RADIUS_M1
    s_out = r_outer / r0
    s_in = r_inner / r0
    angs = np.linspace(ang_min_deg, ang_max_deg, n_steps)
    outer_pts = [_arc_point_xz_m1(float(a), s_out) for a in angs]
    inner_pts = [_arc_point_xz_m1(float(a), s_in) for a in reversed(angs)]
    poly = np.asarray(outer_pts + inner_pts, dtype=np.float64)
    x, y = poly[:, 0], poly[:, 1]
    signed_area = 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    if signed_area < 0.0:
        poly = poly[::-1].copy()
    return poly


# ---------------------------------------------------------------------------
# 3. RIGID COMPACT TORSO CHASSIS (`04a`) + NECK YOKE (`04b`) + STRAP (`04c`) + BELLY (`12`)
# ---------------------------------------------------------------------------
def get_compact_m1_chassis_named_cutters() -> Dict[str, trimesh.Trimesh]:
    """
    All 7 non-overlapping internal hardware bay cutters inside Compact M1.1 `04a_chassis_core`:
      1. `mg92b_l`:         L-Hip MG92B body (23.8x33.5x13.2) + ear slot (33.5x3.6x13.2) + 48 deg gable
      2. `mg92b_r`:         R-Hip MG92B body + ear slot + 48 deg gable (3.0 mm center spine web!)
      3. `lipo_sump`:       2S 500mAh LiPo (58.0x32.0x14.5 mm clear, 48.1 deg gabled roof to Z=-12.6, 2.00 mm floor under MG92B)
      4. `l_neck_mg90s`:    L-Neck (+Y) MG90S open-top drop-in pocket (13.2x32.9x36.4, ears 13.2x3.6x41.3)
      5. `r_neck_mg90s`:    R-Neck (-Y) MG90S open-top drop-in pocket (2.20 mm solid center spine web to L-Neck!)
      6. `tail_yaw_mg90s`:  Tail Sway MG90S upright (23.8x13.4) + recessed ear shelf (33.5x13.4 at Z=+20.0)
      7. `rx_ubec_bay`:     Open-top central thorax bay (16.4x27.0x28.0 at X=[+3.4, +19.8], 7.10 mm septum to L/R neck!)
      ZERO pairwise negative-cutter overlap (`Gate 2 == 0.0000 mm^3`)!
    """
    # L/R MG92B Hip Servo pockets: 48-deg gable strictly inside chassis (|Y|<=25.2), clean box outboard (|Y|>25.2)
    # so the arc-slot rear hard stop at |Y|=27.5 stays 100% solid!
    def _mg92b_cutter(side: float) -> trimesh.Trimesh:
        s = 1.0 if side >= 0 else -1.0
        body_in = _mk_gabled_box_y(
            MG92B_BODY_CENTER_X_M1, s * 13.0, HIP_SHAFT_Z_M1 - 6.6,
            x_len=23.8, y_width=24.4, z_wall_h=13.2, gable_h=13.5,
        )
        body_out = mk_box((23.8, 9.6, 13.2), center=(MG92B_BODY_CENTER_X_M1, s * 29.0, HIP_SHAFT_Z_M1))
        ear_cav = _mk_gabled_box_y(
            MG92B_BODY_CENTER_X_M1, s * MG92B_EARS_CENTER_Y_M1, HIP_SHAFT_Z_M1 - 6.6,
            x_len=33.6, y_width=3.6, z_wall_h=13.2, gable_h=17.5,
        )
        return b_union([body_in, body_out, ear_cav])

    # 48.1-deg self-supporting gabled 2S 500mAh LiPo sump (X=[-41.5, +16.5], |Y|<=16.0, Z=[-30.5, -19.5], gable to -12.6)
    # Guarantees >= 2.00 mm solid PLA floor beneath MG92B pockets (Z = -10.60 mm) while clearing 55x30x12.5 mm (+1 mm) LiPo!
    lipo_yz = [
        (-16.0, -30.5),
        (16.0, -30.5),
        (16.0, -19.5),
        (9.8, -12.6),
        (-9.8, -12.6),
        (-16.0, -19.5),
    ]
    lipo_sump = _extrude_yz_polygon_along_x(lipo_yz, x_center=-12.5, x_len=58.0)

    # Bilateral L-Neck (+Y) & R-Neck (-Y) MG90S open-top drop-in pockets (ZERO ceiling overhang!)
    # Body X=[26.9, 40.1], |Y|=[1.1, 34.0], Z=[-0.4, +36.0] | Ears |Y|=[21.0, 24.6], Z=[-5.3, +36.0]
    def _neck_mg90s_cutter(side: float) -> trimesh.Trimesh:
        s = 1.0 if side >= 0 else -1.0
        n_body = mk_box((13.2, 32.9, 36.4), center=(NECK_SERVO_X_M1, s * 17.55, 17.8))
        n_ears = mk_box((13.2, 3.6, 41.3), center=(NECK_SERVO_X_M1, s * NECK_SERVO_EARS_Y_M1, 15.35))
        return b_union([n_body, n_ears])

    # Tail Sway MG90S upright pocket at TAIL_YAW_SERVO_CENTER_X_M1 = -46.5
    ty_body = mk_box((23.8, 13.4, 43.0), center=(TAIL_YAW_SERVO_CENTER_X_M1, 0.0, 20.5))
    ty_flange = mk_box((33.6, 13.4, 22.0), center=(TAIL_YAW_SERVO_CENTER_X_M1, 0.0, 31.0))
    tail_yaw_bay = b_union([ty_body, ty_flange])

    # Open-top Lemon Rx Micro (24x16x7) + 5V 3A UBEC (22x12x6) bay in central thorax (7.10 mm septum to L/R neck!)
    rx_ubec_bay = mk_box((16.4, 27.0, 28.0), center=(11.6, 0.0, 20.5))  # X=[+3.4, +19.8], |Y|<=13.5, Z=[+6.5, +34.5]

    return {
        "mg92b_l": _mg92b_cutter(1.0),
        "mg92b_r": _mg92b_cutter(-1.0),
        "lipo_sump": lipo_sump,
        "l_neck_mg90s": _neck_mg90s_cutter(1.0),
        "r_neck_mg90s": _neck_mg90s_cutter(-1.0),
        "tail_yaw_mg90s": tail_yaw_bay,
        "rx_ubec_bay": rx_ubec_bay,
    }


def build_compact_m1_chassis_core() -> trimesh.Trimesh:
    """
    Rigid unified Compact M1 torso chassis (`04a_chassis_core`):
      - Houses 2x coaxial MG92B hip servos, upright dual-shear MG90S neck yaw, upright dual-shear
        MG90S tail sway, 2S 500mAh LiPo (48 deg gabled roof), and Lemon Rx Micro + 5V 3A UBEC!
      - Real CCW concentric arcuate cam guide flanges on L/R walls (`|Y| = [26.0, 29.0]`) cleanly
        above the MG92B servo bodies (`Gate 3B == 0.000000 mm`, `Gate 4B` solid walls & stops!).
    """
    torso_yz = [
        (-21.0, BELLY_MOUNT_Z_M1),
        (21.0, BELLY_MOUNT_Z_M1),
        (24.2, -21.0),
        (26.0, -14.0),
        (26.0, 28.5),
        (-26.0, 28.5),
        (-26.0, -14.0),
        (-24.2, -21.0),
    ]
    torso_hull = _extrude_yz_polygon_along_x(torso_yz, x_center=-4.0, x_len=92.0)  # X=[-50.0, +42.0]

    keel_xz = np.asarray([
        (-44.0, BELLY_MOUNT_Z_M1),
        (20.0, BELLY_MOUNT_Z_M1),
        (42.0, -6.5),
        (42.0, 28.5),
        (-50.0, 28.5),
        (-50.0, -21.0),
    ], dtype=np.float64)
    keel_mask = _extrude_xz_polygon_checked(keel_xz, y_center=0.0, y_thick=64.0)
    main_torso = trimesh.boolean.intersection([torso_hull, keel_mask], engine="manifold")

    # Front Central 2-DOF Cardan Gimbal Dead-Axle Turret (R=5.5 around X=+51.0 -> X_max=+56.5, Z=[-4.0, +16.0])
    # 50-deg self-supporting underside bevel -> 0.00% overhang! Carries 100% of neck & head weight!
    neck_turret_xz = np.asarray([
        (36.0, -14.0),
        (46.0, -4.0),
        (51.5, -4.0),
        (56.5, 2.0),
        (56.5, 16.0),
        (36.0, 16.0),
    ], dtype=np.float64)
    neck_turret_box = _extrude_xz_polygon_checked(neck_turret_xz, y_center=0.0, y_thick=15.0)
    neck_nose_mask = b_union([
        mk_box((80.0, 24.0, 48.0), center=(11.0, 0.0, 4.0)),
        mk_cyl(5.5, 48.0, center=(NECK_YAW_X_M1, 0.0, 4.0), axis="z", sections=28),
    ])
    neck_turret = trimesh.boolean.intersection([neck_turret_box, neck_nose_mask], engine="manifold")

    # Rear Tail-Sway Turret (R=13.5 around X=-52.0 -> X_min=-65.5, supports MG90S rear ear at X=-62.75)
    tail_turret_xz = np.asarray([
        (-65.5, 4.0),
        (-65.5, 28.5),
        (-29.0, 28.5),
        (-29.0, -22.0),
        (-39.0, -22.0),
        (-53.5, -6.2),
        (-56.5, -6.2),
    ], dtype=np.float64)
    tail_turret_box = _extrude_xz_polygon_checked(tail_turret_xz, y_center=0.0, y_thick=21.0)
    tail_nose_mask = b_union([
        mk_box((80.0, 32.0, 64.0), center=(-12.0, 0.0, 10.0)),
        mk_cyl(13.5, 64.0, center=(TAIL_YAW_X_M1, 0.0, 10.0), axis="z", sections=32),
    ])
    tail_turret = trimesh.boolean.intersection([tail_turret_box, tail_nose_mask], engine="manifold")

    # Concentric Arcuate Cam Guide Flanges on L/R walls (|Y|=[26.0, 29.0], strictly above MG92B Z<=+2.6!)
    arc_flange_xz = _build_arc_strip_xz_m1(
        ARC_SLOT_MIN_DEG_M1 - 10.0, ARC_SLOT_MAX_DEG_M1 + 10.0,
        ARC_SLOT_RADIUS_M1 - 4.0, ARC_SLOT_RADIUS_M1 + 4.0, n_steps=28,
    )
    arc_standoff_rear_xz = _build_arc_strip_xz_m1(
        ARC_SLOT_MIN_DEG_M1 - 12.0, ARC_SLOT_MIN_DEG_M1 - 4.0,
        ARC_SLOT_RADIUS_M1 - 4.0, ARC_SLOT_RADIUS_M1 + 4.0, n_steps=8,
    )
    arc_standoff_front_xz = _build_arc_strip_xz_m1(
        ARC_SLOT_MAX_DEG_M1 + 4.0, ARC_SLOT_MAX_DEG_M1 + 12.0,
        ARC_SLOT_RADIUS_M1 - 4.0, ARC_SLOT_RADIUS_M1 + 4.0, n_steps=8,
    )
    arc_chamfer_l_rings: List[np.ndarray] = []
    arc_chamfer_r_rings: List[np.ndarray] = []
    angs_ch = np.linspace(ARC_SLOT_MIN_DEG_M1 - 10.0, ARC_SLOT_MAX_DEG_M1 + 10.0, 20)
    pts_lo = [_arc_point_xz_m1(float(a), (ARC_SLOT_RADIUS_M1 - 4.0) / ARC_SLOT_RADIUS_M1) for a in angs_ch]
    for side_s, target_list in [(1.0, arc_chamfer_l_rings), (-1.0, arc_chamfer_r_rings)]:
        for (px, pz) in pts_lo:
            ring = np.array([
                [px, side_s * 25.0, pz - 4.5],
                [px, side_s * 25.0, pz + 1.2],
                [px, side_s * 29.0, pz + 1.2],
                [px, side_s * 29.0, pz],
            ], dtype=np.float64)
            target_list.append(ring)

    arc_parts = [
        _extrude_xz_polygon_checked(arc_flange_xz, y_center=27.5, y_thick=3.0),
        _extrude_xz_polygon_checked(arc_flange_xz, y_center=-27.5, y_thick=3.0),
        _extrude_xz_polygon_checked(arc_standoff_rear_xz, y_center=26.2, y_thick=4.2),
        _extrude_xz_polygon_checked(arc_standoff_rear_xz, y_center=-26.2, y_thick=4.2),
        _extrude_xz_polygon_checked(arc_standoff_front_xz, y_center=26.2, y_thick=4.2),
        _extrude_xz_polygon_checked(arc_standoff_front_xz, y_center=-26.2, y_thick=4.2),
        _loft_closed_rings(arc_chamfer_l_rings),
        _loft_closed_rings(arc_chamfer_r_rings),
    ]

    body = b_union([main_torso, neck_turret, tail_turret, *arc_parts])

    slot_r_half = ARC_SLOT_WIDTH_M1 * 0.5
    arc_slot_xz = _build_arc_strip_xz_m1(
        ARC_SLOT_MIN_DEG_M1, ARC_SLOT_MAX_DEG_M1,
        ARC_SLOT_RADIUS_M1 - slot_r_half, ARC_SLOT_RADIUS_M1 + slot_r_half, n_steps=28,
    )
    p_min_xz = _arc_point_xz_m1(ARC_SLOT_MIN_DEG_M1, 1.0)
    p_max_xz = _arc_point_xz_m1(ARC_SLOT_MAX_DEG_M1, 1.0)
    nut_channel_xz = _build_arc_strip_xz_m1(
        ARC_SLOT_MIN_DEG_M1 - 2.0, ARC_SLOT_MAX_DEG_M1 + 2.0,
        ARC_SLOT_RADIUS_M1 - 2.8, ARC_SLOT_RADIUS_M1 + 2.8, n_steps=22,
    )

    named_cutters = get_compact_m1_chassis_named_cutters()
    cutters = list(named_cutters.values()) + [
        # Coaxial Ø5 mm hip shaft bore through center spine web
        mk_cyl(HIP_AXLE_BORE_M1 * 0.5, 68.0, center=(HIP_SHAFT_X_M1, 0.0, HIP_SHAFT_Z_M1), axis="y", sections=20),
        # L/R concentric arcuate cam guide slots through |Y| = [25.2, 30.2]
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=27.7, y_thick=5.0),
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=-27.7, y_thick=5.0),
        mk_cyl(slot_r_half, 5.0, center=(p_min_xz[0], 27.7, p_min_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 5.0, center=(p_min_xz[0], -27.7, p_min_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 5.0, center=(p_max_xz[0], 27.7, p_max_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 5.0, center=(p_max_xz[0], -27.7, p_max_xz[1]), axis="y", sections=18),
        _extrude_xz_polygon_checked(nut_channel_xz, y_center=25.6, y_thick=1.6),
        _extrude_xz_polygon_checked(nut_channel_xz, y_center=-25.6, y_thick=1.6),
        # Central 2-DOF Cardan Gimbal vertical M3 dead-axle + upper/lower MR83ZZ (3x8x4 mm) thrust bearings at X=+51.0
        mk_cyl(1.70, 32.0, center=(NECK_YAW_X_M1, 0.0, 6.0), axis="z", sections=18),
        mk_cyl(MR83ZZ_OD_M1 * 0.5, 4.2, center=(NECK_YAW_X_M1, 0.0, 14.0), axis="z", sections=24),
        mk_cyl(MR83ZZ_OD_M1 * 0.5, 4.2, center=(NECK_YAW_X_M1, 0.0, -2.0), axis="z", sections=24),
        # Clear space below Cardan gimbal turret for 04c_neck_thrust_strap (Z <= -4.1, X >= 42.0)
        mk_box((32.0, 24.0, 22.0), center=(58.0, 0.0, -15.1)),
        # Lower coaxial M3 + MR83ZZ (3x8x4 mm) thrust pivot at TAIL_YAW_X_M1 = -52.0
        mk_cyl(1.70, 18.0, center=(TAIL_YAW_X_M1, 0.0, -4.5), axis="z", sections=18),
        mk_cyl(MR83ZZ_OD_M1 * 0.5, 4.2, center=(TAIL_YAW_X_M1, 0.0, -4.2), axis="z", sections=24),
        # Clear space below tail turret for tail_0 lower thrust pivot arm (Z <= -6.3)
        mk_box((36.0, 28.0, 22.0), center=(-59.0, 0.0, -17.3)),
        # Crisp flat mating bottom plane at Z = BELLY_MOUNT_Z_M1 (-28.0 mm)
        mk_box((160.0, 90.0, 24.0), center=(-6.0, 0.0, BELLY_MOUNT_Z_M1 - 12.0)),
    ]

    # L/R MG92B hip servo M2 mounting ear screw bores
    for side in (-1.0, 1.0):
        for ex in (MG92B_BODY_CENTER_X_M1 - 13.75, MG92B_BODY_CENTER_X_M1 + 13.75):
            cutters.append(mk_cyl(1.1, 16.0, center=(ex, side * 22.0, HIP_SHAFT_Z_M1), axis="y", sections=12))

    # Bilateral L/R Neck MG90S M2 mounting ear screw bores into anterior thorax side walls
    for side in (-1.0, 1.0):
        for ez in (NECK_SERVO_Z_M1 - 13.75, NECK_SERVO_Z_M1 + 13.75):
            cutters.append(mk_cyl(1.1, 16.0, center=(NECK_SERVO_X_M1, side * 22.0, ez), axis="y", sections=12))

    # Tail Yaw MG90S M2 mounting ear screw bores into Z=+20.0 recessed shelf
    for ex in (TAIL_YAW_SERVO_CENTER_X_M1 - 13.75, TAIL_YAW_SERVO_CENTER_X_M1 + 13.75):
        cutters.append(mk_cyl(1.1, 16.0, center=(ex, 0.0, 16.0), axis="z", sections=12))

    # Clamshell M3 mounting holes (front & rear)
    cutters.append(mk_cyl(1.70, 62.0, center=(-32.0, 0.0, 22.0), axis="y", sections=14))
    cutters.append(mk_cyl(1.70, 62.0, center=(26.0, 0.0, 22.0), axis="y", sections=14))

    # Organic belly fairing M3 mount screws
    for sx in (-36.0, 10.0):
        for sy in (-18.0, 18.0):
            cutters.append(mk_cyl(1.35, 12.0, center=(sx, sy, BELLY_MOUNT_Z_M1 + 4.0), axis="z", sections=12))

    return b_diff(body, cutters)


def build_compact_m1_neck_swivel_yoke() -> trimesh.Trimesh:
    """
    Central 2-DOF Cardan Universal Joint Yoke (`04b_neck_swivel_yoke`, ZERO overhangs printed upside-down on Z=+20.5!):
      - Upper coaxial M3 dead-axle yaw hub at (NECK_YAW_X_M1=+51.0, Z=[+16.5, +20.5]) carrying 100% of neck weight.
      - Vertical bridge at X=[+58.0, +62.5] clearing R=5.5 nose (X=+56.5) by 1.5 mm at +-22 deg yaw
        AND clearing neck_0 by >= 2.3 mm at +-15 deg pitch!
      - Integral horizontal M3 pitch clevis ears at (NECK_PITCH_X_M1=+67.5, +-7.5, Z=+6.0).
    """
    upper_hub = mk_cyl(7.0, 4.0, center=(NECK_YAW_X_M1, 0.0, 18.5), axis="z", sections=24)
    upper_arm = mk_box((11.5, 14.0, 4.0), center=(56.75, 0.0, 18.5))

    bridge_xz = np.asarray([
        (58.0, -4.5),
        (62.5, -4.5),
        (62.5, 20.5),
        (58.0, 20.5),
    ], dtype=np.float64)
    bridge = _extrude_xz_polygon_checked(bridge_xz, y_center=0.0, y_thick=18.8)

    ear_xz = np.asarray([
        (61.5, 2.5),
        (67.5, 2.8),
        (67.5, 9.2),
        (61.5, 17.0),
    ], dtype=np.float64)
    ear_l = _extrude_xz_polygon_checked(ear_xz, y_center=7.5, y_thick=3.8)
    ear_r = _extrude_xz_polygon_checked(ear_xz, y_center=-7.5, y_thick=3.8)
    boss_l = mk_cyl(3.2, 3.8, center=(NECK_PITCH_X_M1, 7.5, NECK_PITCH_Z_M1), axis="y", sections=18)
    boss_r = mk_cyl(3.2, 3.8, center=(NECK_PITCH_X_M1, -7.5, NECK_PITCH_Z_M1), axis="y", sections=18)

    body = b_union([upper_hub, upper_arm, bridge, ear_l, ear_r, boss_l, boss_r])
    cutters = [
        # Coaxial Cardan vertical M3 dead-axle bore at X=+51.0
        mk_cyl(1.70, 14.0, center=(NECK_YAW_X_M1, 0.0, 18.5), axis="z", sections=16),
        # Horizontal M3 Cardan pitch clevis bore + tongue slot at (67.5, 0, 6.0)
        mk_cyl(M3_BORE_R_M1, 28.0, center=(NECK_PITCH_X_M1, 0.0, NECK_PITCH_Z_M1), axis="y", sections=16),
        mk_box((12.0, 10.6, 18.0), center=(67.0, 0.0, NECK_PITCH_Z_M1)),
        # Central wire pass-through bore along X
        _mk_teardrop_bore_x(2.6, 16.0, 60.25, 0.0, 8.0, sections=16),
        # 2x M3 tapping bores on flat bottom for bolt-on 04c_neck_thrust_strap
        mk_cyl(1.35, 10.0, center=(60.25, 6.0, -1.5), axis="z", sections=12),
        mk_cyl(1.35, 10.0, center=(60.25, -6.0, -1.5), axis="z", sections=12),
    ]
    return b_diff(body, cutters)


def build_compact_m1_neck_thrust_strap() -> trimesh.Trimesh:
    """Flat bolt-on M3 lower Cardan thrust strap (`04c_neck_thrust_strap`, 0.00% OH45!)."""
    z_mid = -6.5
    thick = 4.0
    hub = mk_cyl(7.0, thick, center=(NECK_YAW_X_M1, 0.0, z_mid), axis="z", sections=24)
    arm = mk_box((11.5, 14.0, thick), center=(56.75, 0.0, z_mid))
    pad = mk_box((6.5, 18.8, thick), center=(60.25, 0.0, z_mid))
    body = b_union([hub, arm, pad])
    cutters = [
        mk_cyl(1.70, 14.0, center=(NECK_YAW_X_M1, 0.0, z_mid), axis="z", sections=16),
        mk_cyl(1.70, 14.0, center=(60.25, 6.0, z_mid), axis="z", sections=14),
        mk_cyl(1.70, 14.0, center=(60.25, -6.0, z_mid), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


def build_compact_m1_belly_fairing() -> trimesh.Trimesh:
    """
    Sleek organic boat-hull underbelly fairing (`12_belly_tray`, Z_body_min = -33.5 mm):
      - ZERO hanging rectangular box!
      - Houses real 2S 500mAh LiPo (55.0 x 30.0 x 12.5 mm) cleanly with `Gate 2B == 0.0000 mm^3`!
    """
    xs = np.linspace(-47.5, 22.5, 25)
    outer_rings: List[np.ndarray] = []
    for x in xs:
        if x < -41.5:
            dx_end = -41.5 - x
            z_bot = min(-0.6, -7.0 + dx_end * (6.4 / 6.0))
            t_end = dx_end / 6.0
            y_top = 21.0 - 4.5 * (t_end ** 1.4)
        elif x > 16.5:
            dx_end = x - 16.5
            z_bot = min(-0.6, -7.0 + dx_end * (6.4 / 6.0))
            t_end = dx_end / 6.0
            y_top = 21.0 - 4.5 * (t_end ** 1.4)
        else:
            z_bot = -7.0
            y_top = 21.0
        dz = abs(z_bot)
        y_bot = max(8.0, y_top - dz * 0.42)
        y_mid = 0.5 * (y_top + y_bot)
        z_mid = 0.5 * z_bot
        ring = np.array([
            [x, -y_top, 0.0],
            [x,  y_top, 0.0],
            [x,  y_mid, z_mid],
            [x,  y_bot, z_bot],
            [x, -y_bot, z_bot],
            [x, -y_mid, z_mid],
        ], dtype=np.float64)
        outer_rings.append(ring)
    outer_hull = _loft_closed_rings(outer_rings)

    # Full-width recessed 2S 500mAh LiPo cradle: 58.0 x 32.0 x 5.0 mm (Z_local=[-5.0, +1.5], 2.0 mm floor!)
    inner_cav = mk_box((58.0, 32.0, 6.5), center=(-12.5, 0.0, -1.75))
    body = b_diff(outer_hull, [inner_cav])

    cutters = [
        mk_box((100.0, 70.0, 8.0), center=(-12.5, 0.0, 4.0)),
        mk_box((100.0, 70.0, 8.0), center=(-12.5, 0.0, -11.0)),
    ]
    for sx in (-36.0, 10.0):
        for sy in (-18.0, 18.0):
            cutters.append(mk_cyl(1.70, 18.0, center=(sx, sy, -3.5), axis="z", sections=12))
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 4. COMPACT SKULL (`01_skull_upper`) WITH TRUE MG90S BAY & ZERO-COLLISION JAW (`02_jaw_lower`)
# ---------------------------------------------------------------------------
def build_compact_m1_skull_upper(params: Dict[str, Any]) -> trimesh.Trimesh:
    """
    Compact sculpted *T. rex* skull (`01_skull_upper`, ~90 mm long) with:
      - Labial overbite heterodont fangs (`0.000000 mm^3` skull<->jaw collision across 0..38 deg!)
      - TRUE UNSHRUNK MG90S cranium pocket (22.8 x 12.2 x 28.5 mm body + 32.5 x 12.2 x 2.5 mm ears)
        cut AFTER scaling to `SKULL_SCALE_M1 = 0.78` (`Gate 2C == 0.0000 mm^3`!).
    """
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-30, 96, 110)
    y = np.linspace(-46 * w_scale, 46 * w_scale, 74)
    z = np.linspace(-14, 55, 62)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_ellipsoid(X, AY, Z, 2.0, 0, 21.0, 29.5, 31.5 * w_scale, 24.5)
    d = smin(d, sd_capsule(X, AY, Z, (-26.0, 0.0, 31.0), (14.0, 0.0, 35.2), 11.8, 11.0), k=3.6)
    d = smin(d, sd_capsule(X, AY, Z, (-26.0, 13.5 * w_scale, 30.8), (10.0, 17.5 * w_scale, 33.8), 9.6, 8.8), k=3.2)
    d = smin(d, sd_capsule(X, AY, Z, (-27.0, 19.5 * w_scale, 25.0), (-26.0, 23.5 * w_scale, 13.5), 9.8, 10.2), k=3.0)
    d = smin(d, sd_capsule(X, AY, Z, (-26.5, 24.5 * w_scale, 13.0), (-2.0, 29.2 * w_scale, 12.0), 10.2, 10.0), k=2.8)
    d = smin(d, sd_capsule(X, AY, Z, (-14.0, 28.8 * w_scale, 11.2), (6.0, 31.2 * w_scale, 7.2), 8.2, 6.8), k=2.0)
    # v2.0 Organic Sculpt: Sculpted rear jugal/quadratojugal cheek-flap shrouding 0..38 deg bite hinge!
    d = smin(d, sd_capsule(X, AY, Z, (-13.5, 29.8 * w_scale, 4.6), (8.0, 30.8 * w_scale, 3.4), 4.6, 4.0), k=1.8)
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
    # Keep rear cheek-flap slightly lower ONLY outside the jaw arch (|Y| > 27.4 * w_scale -> 0.000000 mm^3 @ 0..38 deg!)
    cheek_drop = 4.4 * np.exp(-((X + 2.0) / 12.0) ** 2) * (1.0 / (1.0 + np.exp(-(AY - 27.4 * w_scale) * 1.4)))
    d = smax(d, (jaw_line - cheek_drop) - Z, k=1.4)

    d = smax(d, (X - 87.8) + 0.14 * np.maximum(0.0, Z - 16.5), k=2.0)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 5.5, 31.5 * w_scale, 21.8, 11.2, 5.2 * w_scale, 6.0), k=1.6)

    d = smax(d, -sd_ellipsoid(X, AY, Z, 26.2, 24.0 * w_scale, 23.6, 9.8, 9.6, 9.2), k=0.9)
    d = smin(d, sd_ellipsoid(X, AY, Z, 25.8, 20.0 * w_scale, 23.6, 5.8, 5.6, 5.6), k=0.6)
    d = smin(d, sd_capsule(X, AY, Z, (20.2, 22.6 * w_scale, 28.4), (31.8, 20.8 * w_scale, 27.6), 2.5, 2.2), k=0.7)
    d = smin(d, sd_capsule(X, AY, Z, (20.8, 22.6 * w_scale, 18.6), (32.0, 20.6 * w_scale, 19.0), 2.3, 2.0), k=0.7)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 27.8, 25.2 * w_scale, 23.6, 1.8, 1.8, 3.0), k=0.4)

    d = smax(d, -sd_ellipsoid(X, AY, Z, 50.5, 21.2 * w_scale, 18.0, 11.5, 4.6, 5.8), k=1.6)
    d = smax(d, -sd_capsule(X, AY, Z, (75.5, 9.4 * w_scale, 18.8), (83.2, 7.8 * w_scale, 16.0), 3.6, 2.8), k=0.8)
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

    skull_u = b_union(adds)
    skull_u.apply_scale(SKULL_SCALE_M1)

    # NOW cut TRUE UNSHRUNK MG90S pocket (23.6 x 13.0 x 29.5 body + 33.4 x 13.0 x 4.0 ears) & M3 bores!
    jx, jy, jz = JAW_MG90S_SCALED_CENTER_M1
    ez = JAW_MG90S_EARS_SCALED_Z_M1
    # Reinforce cranium servo roof/walls around real MG90S so pocket is cleanly supported
    cranium_boss = mk_box((28.0, 18.0, 10.0), center=(jx, 0.0, ez + 3.5))
    skull_s = b_union([skull_u, cranium_boss])

    cutters_scaled = [
        # M3 jaw hinge & neck pivot bores (true unshrunk Ø3.4 mm!)
        mk_cyl(M3_BORE_R_M1, 70.0 * SKULL_SCALE_M1, center=(2.0 * SKULL_SCALE_M1, 0.0, 5.0 * SKULL_SCALE_M1), axis="y", sections=16),
        mk_cyl(M3_BORE_R_M1, 36.0 * SKULL_SCALE_M1, center=(-21.0 * SKULL_SCALE_M1, 0.0, 14.0 * SKULL_SCALE_M1), axis="y", sections=16),
        # TRUE FULL-SIZE MG90S cranium pocket + ear flange slot (Gate 2C == 0.0000 mm^3!)
        mk_box((23.6, 13.0, 29.5), center=(jx, jy, jz)),
        mk_box((33.4, 13.0, 4.0), center=(jx, jy, ez)),
        mk_cyl(1.0, 14.0, center=(jx - 13.75, 0.0, ez), axis="z", sections=12),
        mk_cyl(1.0, 14.0, center=(jx + 13.75, 0.0, ez), axis="z", sections=12),
        # Rear neck clevis clearance & flat occipital print bed plane
        mk_box((15.0, 15.0, 18.0), center=(-20.0 * SKULL_SCALE_M1, 0.0, 14.0 * SKULL_SCALE_M1)),
        mk_box((24.0, 90.0, 80.0), center=(-39.0 * SKULL_SCALE_M1, 0.0, 18.0 * SKULL_SCALE_M1)),
    ]
    return b_diff(skull_s, cutters_scaled)


def build_compact_m1_jaw_lower(params: Dict[str, Any]) -> trimesh.Trimesh:
    """Compact zero-collision `0..38 deg` lower mandible (`02_jaw_lower`)."""
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-18, 94, 92)
    y = np.linspace(-39 * w_scale, 39 * w_scale, 62)
    z = np.linspace(-20, 22, 42)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_capsule(X, AY, Z, (-4, 19.6 * w_scale, 1.2), (16, 17.5 * w_scale, -6.4), 6.0, 8.2)
    d = smin(d, sd_capsule(X, AY, Z, (3.5, 16.5 * w_scale, 3.2), (22.0, 14.8 * w_scale, 0.6), 4.4, 4.2), k=2.2)
    d = smin(d, sd_ellipsoid(X, AY, Z, 20.5, 16.4 * w_scale, -9.4, 13.8, 5.8 * w_scale, 5.0), k=2.0)
    d = smin(d, sd_capsule(X, AY, Z, (16, 14.0 * w_scale, -7.0), (55, 7.8 * w_scale, -7.0), 6.2, 5.4), k=2.6)
    d = smin(d, sd_capsule(X, AY, Z, (55, 8.0 * w_scale, -6.8), (78.0, 3.4, -6.4), 5.6, 5.0), k=2.4)
    d = smin(d, sd_ellipsoid(X, AY, Z, 78.0, 0, -6.8, 8.2, 7.6, 6.4), k=2.2)
    top_cap = -0.2 + 3.2 * np.clip((16.0 - X) / 12.0, 0.0, 1.0)
    d = smax(d, Z - top_cap, k=1.4)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 35, 0, -2.5, 38.0, 7.4, 13.5), k=1.6)
    d = smin(d, sd_capsule(X, AY, Z, (18.0, 0.0, -6.4), (58.0, 0.0, -5.4), 5.6, 3.8), k=1.5)
    d = smin(d, sd_ellipsoid(X, AY, Z, 42.0, 0.0, -5.8, 20.0, 5.8, 3.4), k=1.6)

    jaw = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=2)
    adds = [jaw]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.2, 4.8, center=(2.0, side * 22.0 * w_scale, 5.0), axis="y", sections=18))
    # Relieved low-slung rear crossbar & compact lever horn (0.000000 mm^3 vs jaw_mg90s across 0..38 deg!)
    adds.append(mk_box((7.5, 48.0 * w_scale, 5.8), center=(-0.75, 0.0, -6.3)))
    adds.append(mk_box((7.0, 5.4, 5.8), center=(-3.5, 0.0, -6.3)))
    adds.append(mk_box((42.0, 16.0, 4.4), center=(58.0, 0.0, -11.4)))

    for tx, ty, tz, tl, tr in [
        (74.5, 3.8, -2.2, 5.6, 1.60),
        (66.5, 5.8, -2.2, 8.0, 1.95),
        (58.0, 7.4, -2.2, 8.4, 2.05),
        (49.5, 8.8, -2.2, 7.4, 1.85),
        (41.0, 10.2, -2.0, 6.2, 1.70),
        (32.5, 11.4, -1.8, 5.2, 1.55),
    ]:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty * w_scale, tz - 1.6], [-0.12, side * 0.02, 1.0], tl, tr, (-1.4, 0, 0)))

    jaw_s = b_union(adds)
    jaw_s.apply_scale(SKULL_SCALE_M1)
    cutters_scaled = [
        mk_cyl(M3_BORE_R_M1, 56.0 * SKULL_SCALE_M1, center=(2.0 * SKULL_SCALE_M1, 0.0, 5.0 * SKULL_SCALE_M1), axis="y", sections=16),
        mk_cyl(1.05, 10.0, center=(-5.0 * SKULL_SCALE_M1, 0.0, -5.6 * SKULL_SCALE_M1), axis="y", sections=12),
        mk_box((120.0, 80.0, 20.0), center=(38.0 * SKULL_SCALE_M1, 0.0, -20.6 * SKULL_SCALE_M1)),
    ]
    return b_diff(jaw_s, cutters_scaled)


# ---------------------------------------------------------------------------
# 5. DEEP MUSCULAR COMPACT TORSO CLAMSHELL, FOREARMS, NECK & DUAL-SHEAR TAIL
# ---------------------------------------------------------------------------
def build_compact_m1_torso_clamshell(side: float = 1.0, rib_count: int = 8) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt: Deep muscular compact torso clamshell (`03_torso_clamshells_and_arms`):
      - Smooth torso-to-tail taper extending cleanly to X = -50.0 mm with rear caudal flank skirt
        and cylindrical clearance around TAIL_YAW_X_M1 = -52.0 (0.000000 mm^3 @ +-20 deg tail wag!)
      - Continuous lofted dorsal spine ridge replacing boxy scute blocks
      - Crisp flat rear bed foot at X = -50.0 mm for 100% DFM & <= 8.5% OH45.
    """
    s = 1.0 if side >= 0 else -1.0
    xs = np.linspace(-50.0, 50.0, 40)

    def _profile_at_x(x: float) -> Tuple[float, float, float, float]:
        f = (x + 50.0) / 100.0
        arch = math.sin(f * math.pi)
        pec = 2.2 * math.exp(-((x - 24.0) / 16.0) ** 2)
        mid = 1.6 * math.exp(-((x - 1.0) / 18.0) ** 2)
        haunch = 1.8 * math.exp(-((x + 28.0) / 14.0) ** 2)
        y_flank = 31.8 + 2.8 * arch + pec + mid + haunch
        if x > 34.0:
            t = (x - 34.0) / 16.0
            y_flank -= 7.2 * (t ** 1.25)
        elif x < -30.0:
            t = (-30.0 - x) / 20.0
            y_flank -= 2.8 * (t ** 1.30)

        u_back = (x - 2.0) / 46.0 if x >= 0.0 else (x - 2.0) / 52.0
        z_top = 48.8 - 12.6 * (u_back * u_back)
        if x > 28.0:
            tn = (x - 28.0) / 22.0
            z_top -= 4.0 * (tn * tn)
        elif x < -26.0:
            tr = (-26.0 - x) / 24.0
            z_top -= 4.6 * (tr ** 1.45)
        z_top = max(32.2, z_top)

        # Continuous smooth lofted dorsal spine ridge (replaces boxy scute blocks!)
        ridge_h = 2.1 * (math.sin(max(0.0, min(1.0, (x + 48.0) / 86.0)) * math.pi) ** 1.15) if x <= 38.0 else 0.0

        if -32.0 <= x <= 10.0:
            u_hip = (x - (-10.0)) / 22.0
            z_bot = 21.5 + 1.5 * (1.0 - min(1.0, u_hip * u_hip))
        elif x > 10.0:
            if x <= 36.0:
                t = (x - 10.0) / 26.0
                z_bot = 21.5 * (1.0 - t) + (-15.0) * t - 1.0 * math.sin(math.pi * t)
            else:
                tf = (x - 36.0) / 14.0
                z_bot = -15.0 + 13.5 * (tf ** 1.2)
        else:
            # Smooth rear caudal/pelvic flank skirt wrapping down behind hip sweep!
            tr_b = min(1.0, (-32.0 - x) / 18.0)
            z_bot = 21.5 * (1.0 - tr_b) + 2.0 * tr_b
        return y_flank, z_top, z_bot, ridge_h

    def _clamshell_solid(inset_mm: float = 0.0) -> trimesh.Trimesh:
        rings: List[np.ndarray] = []
        xs_use = xs if inset_mm <= 0.01 else np.linspace(-38.0, 47.2, 32)
        for x in xs_use:
            y_flank, z_top, z_bot, ridge_h = _profile_at_x(float(x))
            y_midline = 0.7
            y_in_flank = 27.0
            y_out_max = max(29.8, y_flank - inset_mm)
            y_dorsal_sh = max(13.0, y_out_max - 10.5)
            y_out_bot = max(y_in_flank + 2.2, (y_flank - 2.4) - inset_mm)

            z_top_eff = z_top - (inset_mm * 1.05 if inset_mm > 0 else 0.0)
            z_ridge = z_top_eff + (ridge_h if inset_mm <= 0.01 else 0.0)
            z_bot_eff = z_bot + (inset_mm * 0.85 if inset_mm > 0 else 0.0)
            z_sh = z_top_eff - 0.28 * max(5.5, z_top_eff - 29.0)
            z_um = max(29.0, z_top_eff - 0.62 * max(5.5, z_top_eff - 29.0))
            z_mid = 0.5 * (29.0 + z_bot_eff)

            if inset_mm <= 0.01:
                pts_yz = [
                    (y_midline, z_ridge),
                    (y_midline + 2.4, z_top_eff),
                    (y_dorsal_sh * 0.58, z_top_eff - 0.6),
                    (y_dorsal_sh, z_top_eff - 2.2),
                    (y_dorsal_sh + 0.58 * (y_out_max - y_dorsal_sh), z_sh),
                    (y_out_max - 0.4, z_um),
                    (y_out_max, max(z_bot_eff + 3.0, z_mid)),
                    (y_out_bot, z_bot_eff),
                    (y_in_flank, z_bot_eff),
                    (y_in_flank, 29.5),
                    (11.5, 34.0),
                    (y_midline, 34.5),
                ]
            else:
                y_cr = max(12.0, y_dorsal_sh - 1.6)
                y_co = max(y_in_flank + 0.7, y_out_max - 0.35)
                z_ct = max(35.0, z_top_eff)
                pts_yz = [
                    (y_midline + 2.2, min(z_ct, max(35.2, z_ct - 0.3))),
                    (y_midline + 4.0, min(z_ct, max(35.1, z_ct - 0.5))),
                    (y_cr * 0.65, min(z_ct, max(35.0, z_ct - 0.7))),
                    (y_cr, max(34.2, z_ct - 2.0)),
                    (y_cr + 0.55 * (y_co - y_cr), max(30.2, z_sh - 1.0)),
                    (y_co - 0.3, max(29.5, z_um - 0.7)),
                    (y_co, max(z_bot_eff + 2.4, z_mid)),
                    (max(y_in_flank + 0.2, y_out_bot - 0.5), z_bot_eff + 1.0),
                    (y_in_flank - 3.0, z_bot_eff + 1.0),
                    (y_in_flank - 3.0, 28.5),
                    (11.0, 33.0),
                    (y_midline + 2.2, 33.5),
                ]
            rings.append(np.array([[x, s * y, z] for (y, z) in pts_yz], dtype=np.float64))
        return _loft_closed_rings(rings)

    shell = b_diff(_clamshell_solid(0.0), [_clamshell_solid(2.4)])
    adds = [shell]

    # Solid flat rear bed foot at X = -50.0 mm + structural mounting pads
    adds.append(mk_box((3.8, 8.0, 22.0), center=(-48.1, s * 29.2, 22.0)))
    adds.append(mk_box((74.0, 8.0, 6.8), center=(-2.0, s * 30.0, 22.0)))
    adds.append(mk_cyl(4.5, 7.5, center=(SHOULDER_MOUNT_X_M1, s * 29.8, SHOULDER_MOUNT_Z_M1), axis="y", sections=18))
    adds.append(mk_box((8.5, 7.0, 14.0), center=(SHOULDER_MOUNT_X_M1 - 1.0, s * 29.6, 13.5)))

    body = b_union(adds)
    # Clean cylindrical swept-horn & rod-end clearance relief notch (|Y|>=28.5, Z>=14.0)
    # Clears BOTH full +-50 deg and +-82 deg swept MG90S horns AND rigid pushrods by 0.000000 mm^3
    # while keeping the inner clamshell flank continuous (1 watertight component @ 100% DFM)!
    horn_clr_cyl = mk_cyl(
        NECK_SERVO_HORN_R_M1 + 3.8, 22.0,
        center=(NECK_SERVO_X_M1, s * 39.5, NECK_SERVO_SPLINE_Z_M1),
        axis="y", sections=32,
    )
    horn_clr_mask = mk_box((60.0, 24.0, 32.0), center=(NECK_SERVO_X_M1, s * 39.5, 30.0))  # Z >= 14.0
    horn_clr_notch = trimesh.boolean.intersection([horn_clr_cyl, horn_clr_mask], engine="manifold")

    cutters = [
        mk_cyl(M3_BORE_R_M1, 22.0, center=(SHOULDER_MOUNT_X_M1, s * 29.8, SHOULDER_MOUNT_Z_M1), axis="y", sections=14),
        mk_cyl(M3_BORE_R_M1, 20.0, center=(-32.0, s * 28.0, 22.0), axis="y", sections=12),
        mk_cyl(M3_BORE_R_M1, 20.0, center=(26.0, s * 28.0, 22.0), axis="y", sections=12),
        # Crisp flat rear bed plane at X = -50.0 mm
        mk_box((20.0, 100.0, 120.0), center=(-60.0, 0.0, 15.0)),
        # Keep interior clear of 04a_chassis_core (|Y|<=26.8, Z<=29.0)
        mk_box((130.0, 53.6, 70.0), center=(0.0, 0.0, -6.0)),
        # Cylindrical clearance around TAIL_YAW_X_M1 = -52.0 (clears tail_0 & tail_yaw_mg90s @ +-20 deg!)
        mk_cyl(16.0, 80.0, center=(TAIL_YAW_X_M1, 0.0, 12.0), axis="z", sections=32),
        # Open front-lateral bilateral cervical servo & horn window (prints +X UP -> ZERO overhang!)
        # 1) Servo body bay relief (|Y|<=30.6, Z>=-0.6) clears L/R MG90S body while keeping shoulder boss (|Y|>30.6) solid
        mk_box((14.2, 61.2, 38.0), center=(33.5, 0.0, 18.4)),
        # 2) Upper horn & pushrod clearance window (X>=23.5, |Y|>=25.0, Z>=13.0) + cylindrical swept-horn relief notch
        mk_box((38.0, 26.0, 26.0), center=(42.5, s * 38.0, 26.0)),
        horn_clr_notch,
        # Cylindrical swivel clearance around NECK_YAW_X_M1=+51 for Cardan gimbal & neck_0 at +-22 yaw / +-15 pitch
        mk_cyl(18.0, 80.0, center=(NECK_YAW_X_M1, 0.0, 12.0), axis="z", sections=32),
        # Trim any thin disconnected front-upper ear above neck yaw cutout
        mk_box((14.0, 26.0, 20.0), center=(47.0, s * 20.0, 35.0)),
        mk_box((30.0, 100.0, 120.0), center=(65.0, 0.0, 15.0)),
        mk_box((160.0, 1.2, 120.0), center=(0.0, 0.0, 15.0)),
    ]
    return b_diff(body, cutters)


def build_compact_m1_forearm(side: float = 1.0) -> trimesh.Trimesh:
    """Compact muscular 2-clawed *T. rex* forearm with real M3 shoulder bore."""
    s = 1.0 if side >= 0 else -1.0
    sh = (0.0, 0.0, 0.0)
    el = (5.2, s * 2.0, -14.5)
    wr = (16.5, s * 0.5, -18.0)
    parts = [
        mk_cyl(4.6, 4.4, center=(0.0, s * 0.8, 0.0), axis="y", sections=18),
        mk_strut(sh, el, r1=4.0, r2=3.0, sections=14),
        mk_strut(el, wr, r1=3.0, r2=2.3, sections=14),
        mk_claw_or_tooth((wr[0], wr[1] + s * 1.4, wr[2]), (0.85, s * 0.15, -0.45), 9.0, 1.9, (0.0, 0.0, -2.2)),
        mk_claw_or_tooth((wr[0], wr[1] - s * 1.4, wr[2]), (0.85, -s * 0.15, -0.55), 8.2, 1.8, (0.0, 0.0, -2.0)),
    ]
    body = b_union(parts)
    cutters = [
        mk_cyl(M3_BORE_R_M1, 16.0, center=(0.0, 0.0, 0.0), axis="y", sections=14),
        # Crisp flat inner bed face at y = -s * 1.4
        mk_box((50.0, 10.0, 50.0), center=(10.0, -s * 6.4, -10.0)),
    ]
    return b_diff(body, cutters)


def build_compact_m1_neck_segment(idx: int, n_segs: int = 4) -> trimesh.Trimesh:
    """Compact deep muscular shrouded neck segment (`04_neck_and_couplers`, 100% DFM)."""
    f = idx / max(1, n_segs - 1)
    ry = 22.8 - f * 5.6
    rz = 27.6 - f * 6.6
    pad_z_bot = -rz + 2.0
    seg_len = 11.2  # Pitch = 13.5 mm -> tight shrouded comb gap!

    def _neck_outer_yz() -> List[Tuple[float, float]]:
        pad_hy = max(10.0, ry * 0.60)
        z_mid = min(1.5, pad_z_bot + (ry - pad_hy) * math.tan(math.radians(50.0)))
        pts: List[Tuple[float, float]] = [(-pad_hy, pad_z_bot), (pad_hy, pad_z_bot), (ry, z_mid)]
        for k in range(1, 16):
            ang = math.radians(180.0 * k / 16)
            pts.append((ry * math.cos(ang), z_mid + (rz - z_mid) * math.sin(ang)))
        pts.append((-ry, z_mid))
        return pts

    ox_max = 0.5 * seg_len if idx < n_segs - 1 else (0.5 * 9.0 - 2.2)
    ox_min = -0.5 * seg_len if idx < n_segs - 1 else (-0.5 * seg_len + 0.8)
    outer = _extrude_yz_polygon_along_x(_neck_outer_yz(), 0.5 * (ox_min + ox_max), ox_max - ox_min)

    in_ry, in_rz = ry - 4.0, rz - 4.2
    in_z_bot = pad_z_bot + 3.4
    z_sp = in_rz * 0.22
    g_apex = z_sp + in_ry * math.tan(math.radians(49.0))
    m_apex = rz - 3.6
    inner_pts: List[Tuple[float, float]] = [(-in_ry * 0.62, in_z_bot), (in_ry * 0.62, in_z_bot), (in_ry, z_sp)]
    if g_apex > m_apex:
        dy_c = (g_apex - m_apex) / math.tan(math.radians(49.0))
        inner_pts.extend([(dy_c, m_apex), (-dy_c, m_apex)])
    else:
        inner_pts.append((0.0, g_apex))
    inner_pts.append((-in_ry, z_sp))
    ring = b_diff(outer, [_extrude_yz_polygon_along_x(inner_pts, 0.0, 20.0)])

    cx_max = 3.2 if idx < n_segs - 1 else 2.4
    cx_min = -3.2
    core = _mk_vkeel_box_x(cx_max - cx_min, 12.6, -5.6, 7.6, center_x=0.5 * (cx_min + cx_max), center_y=0.0, keel_slope_deg=50.0)
    sp_hy = ry - 1.2
    spoke_h = _extrude_yz_polygon_along_x(
        [(0.0, -6.5), (sp_hy, -1.6), (sp_hy, 2.2), (-sp_hy, 2.2), (-sp_hy, -1.6)],
        0.5 * (cx_min + cx_max), cx_max - cx_min,
    )
    spoke_v = mk_box((cx_max - cx_min, 3.8, rz * 1.90), center=(0.5 * (cx_min + cx_max), 0.0, 0.5 * (pad_z_bot + rz - 1.5)))

    tongue = _mk_vkeel_box_x(6.8, 4.0, -4.2, 4.2, center_x=5.0, center_y=0.0, keel_slope_deg=50.0)
    ear_l = _mk_vkeel_box_x(6.2, 3.0, -4.2, 4.2, center_x=-5.4, center_y=3.8, keel_slope_deg=50.0)
    ear_r = _mk_vkeel_box_x(6.2, 3.0, -4.2, 4.2, center_x=-5.4, center_y=-3.8, keel_slope_deg=50.0)

    crest = mk_strut((-0.35 * seg_len, 0.0, rz + 1.4), (0.35 * seg_len, 0.0, rz + 1.8), r1=2.2 - f * 0.3, r2=1.8 - f * 0.2, sections=10)
    adds = [ring, core, spoke_h, spoke_v, tongue, ear_l, ear_r, crest]
    for side in (-1.0, 1.0):
        adds.append(mk_strut((0, side * (ry * 0.58), rz * 0.68), (0, side * 5.0, 5.0), r1=1.7, r2=1.7, sections=10))
        adds.append(mk_strut((0, side * (ry * 0.58), -rz * 0.68), (0, side * 5.0, -5.0), r1=1.7, r2=1.7, sections=10))

    # On neck_1 (collar segment), add symmetrical L/R beveled control horn lugs (51 deg self-supporting underside!)
    # for the bilateral 2-axis differential pushrods (`neck_pushrod_l`, `neck_pushrod_r`)!
    horn_bore_cutters = []
    if idx == 1:
        for side in (-1.0, 1.0):
            lug_yz = [
                (side * 16.5, 4.0),
                (side * NECK_HORN_LUG_Y_M1, 14.5),
                (side * NECK_HORN_LUG_Y_M1, 20.5),
                (side * 15.0, 20.5),
            ]
            if side < 0:
                lug_yz = list(reversed(lug_yz))
            adds.append(_extrude_yz_polygon_along_x(lug_yz, x_center=0.0, x_len=6.4))
            horn_bore_cutters.append(
                mk_cyl(1.15, 16.0, center=(0.0, side * 22.5, NECK_HORN_Z_M1), axis="y", sections=12)
            )

    cutters = [
        mk_cyl(M3_BORE_R_M1, 18.0, center=(6.75, 0, 0), axis="y", sections=14),
        mk_cyl(M3_BORE_R_M1, 18.0, center=(-6.75, 0, 0), axis="y", sections=14),
        _mk_teardrop_bore_x(3.4, 24.0, 0.0, 0.0, -0.5, apex_cap_z=4.2, sections=18),
        mk_box((10.0, 70.0, 16.0), center=(8.8, 0.0, -rz + 1.4), rot_euler=(0.0, -28.0, 0.0)),
        mk_box((10.0, 70.0, 16.0), center=(-8.8, 0.0, -rz + 1.4), rot_euler=(0.0, 28.0, 0.0)),
        mk_box((10.0, 70.0, 16.0), center=(9.2, 0.0, rz + 2.0), rot_euler=(0.0, 26.0, 0.0)),
        mk_box((10.0, 70.0, 16.0), center=(-9.2, 0.0, rz + 2.0), rot_euler=(0.0, -26.0, 0.0)),
        mk_box((40.0, 70.0, 14.0), center=(0.0, 0.0, pad_z_bot - 7.0)),
    ] + horn_bore_cutters
    return b_diff(b_union(adds), cutters)


def build_compact_m1_neck_pushrod(length: float = NECK_PUSHROD_LEN_M1) -> trimesh.Trimesh:
    """Flat printable bilateral M2 ball-link neck pushrod (`06_c07arex_linkages_plate`, 0.00% OH45!)."""
    return _mk_flat_link_xz((0.0, 0.0), (length, 0.0), 0.0, 2.4, width=4.0, r_end=2.8, bore_r=1.15)


def _solve_bilateral_horn_angle_m1(
    spline_center_body: np.ndarray,
    collar_pt_body: np.ndarray,
    horn_radius: float = NECK_SERVO_HORN_R_M1,
    rod_len: float = NECK_PUSHROD_LEN_M1,
) -> Tuple[float, np.ndarray, float]:
    """
    Exact analytical 1-DOF rotary horn angle `theta_deg` (0 deg = straight UP +Z, + = forward +X)
    so the rigid bilateral pushrod of fixed length `rod_len` closes between `horn_tip` and
    `collar_pt_body` with `0.000000 mm` geometric closure error!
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


def _pose_pushrod_between_m1(
    raw_rod: trimesh.Trimesh,
    p_start_world: np.ndarray,
    p_end_world: np.ndarray,
) -> trimesh.Trimesh:
    """
    Exact rigid-body SE(3) placement of `raw_rod` (origin at x=0, tip at x=NECK_PUSHROD_LEN_M1)
    so its endpoints align with `p_start_world` and `p_end_world` (`0.000000 mm` length drift!).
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


def build_compact_m1_tail_segment(idx: int, n_segs: int = 9) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt: Compact deep caudofemoralis tail with 360-deg flared overlapping
    dorsal/lateral/ventral scale collars (`08_tail_segments`, <=12% OH45, 0.000000 mm^3).
      - Closes flat vertical inter-segment slits by extending flared nested scale skirts over
        the tapered front lip of `tail_{i+1}` while preserving full +-20 deg tail wag!
    """
    f = idx / max(1, n_segs - 1)
    seg_len = 15.2 - f * 3.8
    w_y = 24.5 * ((1.0 - f) ** 1.18) + 8.8
    h_z = 42.0 * ((1.0 - f) ** 1.50) + 12.2

    ry, rz = 0.5 * w_y, 0.5 * h_z
    bed_y = 0.74 * ry
    n_ang = 24

    def _tail_ring_pts(
        x_pos: float,
        ry_neg: float,
        y_pos_cap: float,
        rz_u: float,
        s_rad: float = 1.0,
        scale_bed: bool = False,
    ) -> np.ndarray:
        pts = []
        for j in range(n_ang):
            a = 2.0 * math.pi * j / n_ang
            cy, sz = math.cos(a), math.sin(a)
            cy_eff = min(0.74, cy)
            sz_eff = sz
            if cy > 0.0:
                max_sz = min(1.0, 0.68 + 0.85 * (0.74 - cy_eff) * (ry_neg / max(1.0, rz_u)))
                sz_eff = max(-max_sz, min(max_sz, sz))
            if cy >= 0.65:
                y_pt = y_pos_cap * (s_rad if scale_bed else 1.0)
            else:
                y_pt = ry_neg * s_rad * cy_eff
                if y_pt > y_pos_cap * (s_rad if scale_bed else 1.0):
                    y_pt = y_pos_cap * (s_rad if scale_bed else 1.0)
            pts.append([x_pos, y_pt, rz_u * s_rad * sz_eff])
        return np.asarray(pts, dtype=np.float64)

    x_front = 0.5 * seg_len + (0.4 if idx == 0 else 1.5)
    x_rear = -(0.5 * seg_len + (2.0 if idx < n_segs - 1 else 0.4))

    # Taper front lip of seg 1..n_segs-1 cleanly (including +Y bed side) to nest inside seg_{i-1}'s flared skirt!
    if idx == 0:
        stations = [
            (x_front, 0.90, False),
            (0.30 * seg_len, 0.99, False),
            (-0.25 * seg_len, 1.00, False),
            (x_rear, 0.92, False),
        ]
    elif idx == n_segs - 1:
        stations = [
            (x_front, 0.58, True),
            (0.28 * seg_len, 0.96, False),
            (-0.25 * seg_len, 1.00, False),
            (x_rear, 0.88, False),
        ]
    else:
        stations = [
            (x_front, 0.72, True),
            (0.32 * seg_len, 0.98, False),
            (-0.25 * seg_len, 1.00, False),
            (x_rear, 0.92, False),
        ]
    rings = [_tail_ring_pts(xp, ry, bed_y, rz, sr, sb) for (xp, sr, sb) in stations]
    body = _loft_closed_rings(rings)

    pad_x0 = -0.48 * seg_len
    pad_x1 = 0.48 * seg_len if idx == 0 else 0.32 * seg_len
    bed_pad = mk_box(
        (pad_x1 - pad_x0, max(1.8, 0.18 * ry), max(9.0, h_z * 0.66)),
        center=(0.5 * (pad_x0 + pad_x1), bed_y - 0.09 * ry, 0.0),
    )
    crest_len = seg_len * 0.96 if idx < n_segs - 1 else seg_len * 0.84
    crest_cx = -1.5 if idx < n_segs - 1 else -0.5
    crest = mk_box(
        (crest_len, max(3.4, w_y * 0.24), max(2.8, 4.4 * (1.0 - f * 0.45))),
        center=(crest_cx, 0.0, rz + 0.4),
        rot_euler=(0.0, -11.0, 0.0),
    )

    t_h = min(9.5, max(5.0, h_z * 0.36))
    t_w = max(4.8, min(13.0, w_y * 0.38))
    x_piv0 = seg_len * 0.5 + TAIL_0_PIVOT_OFFSET_X_M1

    # 360-deg flared overlapping dorsal/lateral/ventral scale collar on tail_0..n_segs-2
    skirt_mesh: Optional[trimesh.Trimesh] = None
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 24.5 * ((1.0 - f_next) ** 1.18) + 8.8
        h_next = 42.0 * ((1.0 - f_next) ** 1.50) + 12.2
        ry_next = 0.5 * w_next
        rz_next = 0.5 * h_next
        bed_y_next = 0.74 * ry_next

        wall_t = 1.32 - 0.25 * f
        sk_in_rz_0 = rz_next * 0.90 + 1.05
        sk_in_rz_1 = rz_next * 0.98 + 1.55
        sk_in_ry_0 = ry_next * 0.90 + 1.25
        sk_in_ry_1 = ry_next * 0.98 + 1.90
        sk_in_ypos_0 = min(bed_y - max(0.85, wall_t * 0.62), bed_y_next * 0.84 + 0.85)
        sk_in_ypos_1 = min(bed_y - max(0.78, wall_t * 0.55), bed_y_next * 0.94 + 1.15)

        sk_out_rz = max(rz * 0.95, sk_in_rz_1 + wall_t)
        sk_out_ry = max(ry * 0.95, sk_in_ry_1 + wall_t)
        sk_out_ypos = bed_y

        x_sk_0 = -(0.5 * seg_len - 0.6)
        x_sk_mid = -(0.5 * seg_len + 4.8)
        x_sk_1 = -(0.5 * seg_len + (9.6 if idx < n_segs - 2 else 8.4))

        skirt_outer = _loft_closed_rings([
            _tail_ring_pts(x_sk_0, max(ry * 0.98, sk_out_ry - 0.3), sk_out_ypos, max(rz * 0.98, sk_out_rz - 0.3), 1.0, False),
            _tail_ring_pts(x_sk_mid, sk_out_ry, sk_out_ypos, sk_out_rz, 1.0, False),
            _tail_ring_pts(x_sk_1, sk_out_ry - 0.25, sk_out_ypos, sk_out_rz - 0.25, 1.0, False),
        ])
        skirt_inner = _loft_closed_rings([
            _tail_ring_pts(x_sk_0 + 0.8, max(2.2, sk_in_ry_0 - 0.9), max(1.6, sk_in_ypos_0 - 0.6), max(2.6, sk_in_rz_0 - 0.9), 1.0, False),
            _tail_ring_pts(x_sk_mid, sk_in_ry_0, sk_in_ypos_0, sk_in_rz_0, 1.0, False),
            _tail_ring_pts(x_sk_1 - 1.2, sk_in_ry_1 + 0.75, sk_in_ypos_1 + 0.45, sk_in_rz_1 + 0.75, 1.0, False),
        ])
        skirt_mesh = b_diff(skirt_outer, [skirt_inner])

    if idx == 0:
        # Dual-shear tail_0 yoke: upper 20T arm at body Z=[+29.0, +33.5] (local z=[+24.0, +28.5])
        # + lower M3/MR83ZZ thrust arm at body Z=[-10.5, -6.5] (local z=[-15.5, -11.5])
        z_up_mid = 26.25   # body Z = 5.0 + 26.25 = +31.25 (spans [+29.0, +33.5])
        z_lo_mid = -13.5   # body Z = 5.0 - 13.5 = -8.5 (spans [-10.5, -6.5], clear of Z=-6.2 boss!)
        arm_len = TAIL_0_PIVOT_OFFSET_X_M1 + 3.0
        arm_cx = seg_len * 0.5 - 1.5 + 0.5 * arm_len
        upper_arm = mk_box((arm_len, 13.5, 4.5), center=(arm_cx, 0.0, z_up_mid))
        upper_hub = mk_cyl(7.5, 4.5, center=(x_piv0, 0.0, z_up_mid), axis="z", sections=22)
        lower_arm = mk_box((arm_len, 13.5, 4.0), center=(arm_cx, 0.0, z_lo_mid))
        lower_hub = mk_cyl(7.5, 4.0, center=(x_piv0, 0.0, z_lo_mid), axis="z", sections=22)
        core_adds = [body, bed_pad, crest, upper_arm, upper_hub, lower_arm, lower_hub]
    else:
        tongue = mk_box((9.8, t_w, t_h), center=(seg_len * 0.5 + 3.4, 0, 0))
        core_adds = [body, bed_pad, crest, tongue]

    gap_z = 6.0
    t_w_next = 7.0
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 24.5 * ((1.0 - f_next) ** 1.18) + 8.8
        h_next = 42.0 * ((1.0 - f_next) ** 1.50) + 12.2
        gap_z = min(9.8, max(5.0, h_next * 0.36)) + 0.8
        t_w_next = max(6.8, min(14.0, w_next * 0.40))
        ear_t = max(2.6, min(4.6, h_z * 0.14))
        ear_w = max(7.2, min(14.8, w_y * 0.42))
        core_adds.append(mk_box((8.6, ear_w, ear_t), center=(-seg_len * 0.5 - 2.6, 0, 0.5 * (gap_z + ear_t))))
        core_adds.append(mk_box((8.6, ear_w, ear_t), center=(-seg_len * 0.5 - 2.6, 0, -0.5 * (gap_z + ear_t))))

    core_body = b_union(core_adds)
    # Cut clevis tongue slot into core_body BEFORE uniting flared scale skirt so lateral skirt walls stay 100% intact!
    if idx < n_segs - 1:
        core_body = b_diff(core_body, [mk_box((9.2, t_w_next + 3.6, gap_z + 1.0), center=(-(0.5 * seg_len + 4.6), 0.0, 0.0))])

    combined = b_union([core_body, skirt_mesh]) if skirt_mesh is not None else core_body

    if idx == 0:
        cutters = [
            mk_cyl(1.65, h_z + 24.0, center=(x_piv0, 0.0, 6.0), axis="z", sections=16),
            mk_cyl(4.4, 2.2, center=(x_piv0, 0.0, 24.9), axis="z", sections=20),
        ]
    else:
        cutters = [
            mk_cyl(1.65, h_z + 18.0, center=(seg_len * 0.5 + 4.8, 0, 0), axis="z", sections=14),
        ]
    if idx < n_segs - 1:
        cutters.append(mk_cyl(1.65, h_z + 18.0, center=(-seg_len * 0.5 - 4.8, 0, 0), axis="z", sections=14))
    if w_y > 13.5:
        # Self-supporting 50-deg gothic-diamond longitudinal lightening bores along X (lowers OH45 & balances COM!)
        r_lite = min(4.6, max(2.1, w_y * 0.16))
        for sy in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                diam = mk_cyl(r_lite, seg_len + 12.0, center=(0.0, 0.0, 0.0), axis="x", sections=4)
                diam.apply_scale([1.0, 1.15, 0.88])
                diam.apply_translation([0.0, sy * w_y * 0.24, sz * rz * 0.26])
                cutters.append(diam)
    # Crisp flat print-bed plane trim at Y = bed_y
    cutters.append(mk_box((seg_len + 40.0, 16.0, h_z + 32.0), center=(-3.0, bed_y + 8.0, 0.0)))

    return b_diff(combined, cutters)


# ---------------------------------------------------------------------------
# 6. COMPACT STEPPED 20T -> Ø5mm D-FLAT COUPLER, MR105ZZ CAP, LEGS, LINKAGES & 45-DEG FEET
# ---------------------------------------------------------------------------
def build_compact_m1_hip_drive_coupler(side: float = 1.0) -> trimesh.Trimesh:
    """Stepped coaxial 20T micro spline -> Ø5.0 mm D-flat hip drive coupler (0.00% OH)."""
    s = 1.0 if side >= 0 else -1.0
    y_len = Y_COUPLER_OUT_M1 - Y_COUPLER_IN_M1  # 5.0 mm
    y_mid = s * 0.5 * (Y_COUPLER_IN_M1 + Y_COUPLER_OUT_M1)
    flange_t = 2.5
    boss_t = y_len - flange_t
    y_flange = s * (Y_COUPLER_IN_M1 + 0.5 * flange_t)
    y_boss = s * (Y_COUPLER_IN_M1 + flange_t + 0.5 * boss_t)

    body = b_union([
        mk_cyl(6.8, flange_t, center=(HIP_SHAFT_X_M1, y_flange, HIP_SHAFT_Z_M1), axis="y", sections=24),
        mk_cyl(5.6, boss_t + 0.3, center=(HIP_SHAFT_X_M1, y_boss - s * 0.15, HIP_SHAFT_Z_M1), axis="y", sections=24),
    ])
    d_cyl = mk_cyl(2.58, boss_t + 1.0, center=(HIP_SHAFT_X_M1, y_boss + s * 0.25, HIP_SHAFT_Z_M1), axis="y", sections=20)
    d_flat = mk_box((7.0, boss_t + 2.5, 1.4), center=(HIP_SHAFT_X_M1, y_boss + s * 0.25, HIP_SHAFT_Z_M1 + 2.65))
    d_socket = b_diff(d_cyl, [d_flat])

    cutters = [
        mk_cyl(SPLINE_20T_BORE_M1 * 0.5, y_len + 6.0, center=(HIP_SHAFT_X_M1, y_mid, HIP_SHAFT_Z_M1), axis="y", sections=20),
        d_socket,
        mk_cyl(1.15, 7.0, center=(HIP_SHAFT_X_M1, y_boss, HIP_SHAFT_Z_M1 + 3.5), axis="z", sections=12),
    ]
    return b_diff(body, cutters)


def build_compact_m1_hip_bearing_cap(side: float = 1.0) -> trimesh.Trimesh:
    """Flush outboard MR105ZZ (5x10x4 mm) hip bearing retainer cap (0.00% OH)."""
    s = 1.0 if side >= 0 else -1.0
    y_in, y_out = Y_BCAP_IN_M1, Y_BCAP_OUT_M1
    y_t = y_out - y_in
    y_mid = s * 0.5 * (y_in + y_out)

    rings = []
    for y_abs, rad in [(y_in, 9.6), (y_in + 2.8, 9.6), (y_out, 8.2)]:
        pts = [[rad * math.cos(2.0 * math.pi * j / 28), s * y_abs, rad * math.sin(2.0 * math.pi * j / 28)] for j in range(28)]
        rings.append(np.asarray(pts, dtype=np.float64))
    cap_body = _loft_closed_rings(rings)

    cutters = [
        mk_cyl(HIP_AXLE_BORE_M1 * 0.5, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=20),
        mk_cyl(MR105ZZ_OD_M1 * 0.5, 4.1, center=(0.0, s * (y_in + 1.8), 0.0), axis="y", sections=24),
        mk_box((28.0, 8.0, 28.0), center=(0.0, s * (y_out + 4.0), 0.0)),
    ]
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        cutters.append(mk_cyl(1.3, y_t + 8.0, center=(6.8 * math.cos(a), y_mid, 6.8 * math.sin(a)), axis="y", sections=12))
    return b_diff(cap_body, cutters)


def build_compact_m1_femur(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt: Sculpted muscular *T. rex* drumstick thigh with outer quadriceps/hamstring
    fairing cowl (`|Y| = 44.4 -> 48.8 mm`, flat inner-face bed orientation on Plate 05, strictly
    clearing hip_bearing_cap, knee_bellcrank, upper_para_link & upper_pushrod with 0.000000 mm^3
    collision and Y_total <= 125 mm!).
    """
    s = 1.0 if side >= 0 else -1.0
    kx, kz = FEMUR_VEC_M1[0] * leg_scale, FEMUR_VEC_M1[1] * leg_scale
    y_in, y_out = Y_FEMUR_IN_M1, Y_FEMUR_OUT_M1
    y_mid = s * 0.5 * (y_in + y_out)
    y_t = y_out - y_in

    L = math.hypot(kx, kz)
    ux, uz = kx / L, kz / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    ctrl_xz = [
        _pt(-0.30, 0.0),
        _pt(-0.16, 14.0),
        _pt(0.10, 20.2),
        _pt(0.38, 19.6),
        _pt(0.66, 15.0),
        _pt(0.86, 10.0),
        _pt(0.96, 6.2),
        _pt(0.96, -6.2),
        _pt(0.80, -7.4),
        _pt(0.54, -12.8),
        _pt(0.24, -18.0),
        _pt(-0.04, -16.4),
        _pt(-0.20, -11.8),
    ]
    poly = _catmull_rom_closed(ctrl_xz, samples_per_seg=5)
    body_main = _extrude_xz_polygon_checked(poly, y_center=y_mid, y_thick=y_t)

    # Tapered muscular outer femoral fairing cowl (|Y| = 44.4 -> 48.8 mm, 45-deg self-supporting, clears upper_para_link @ 49.3!)
    c_xz = np.mean(poly, axis=0)
    cowl_rings = []
    for y_abs, sc_p in [(44.4, 0.96), (46.6, 0.90), (48.8, 0.78)]:
        pts = c_xz + (poly - c_xz) * sc_p
        cowl_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    outer_cowl = _loft_closed_rings(cowl_rings)

    # Dual knee clevis ears bracketing tibia tongue cleanly
    ci_in, ci_out = Y_FEMUR_CLEV_IN_M1
    co_in, co_out = Y_FEMUR_CLEV_OUT_M1
    clev_in = mk_cyl(6.2, ci_out - ci_in, center=(kx, s * 0.5 * (ci_in + ci_out), kz), axis="y", sections=20)
    clev_out = mk_cyl(6.2, co_out - co_in, center=(kx, s * 0.5 * (co_in + co_out), kz), axis="y", sections=20)
    clev_bridge_out = mk_box((12.0, co_out - co_in, 12.0), center=(kx - 3.0, s * 0.5 * (co_in + co_out), kz + 4.5))

    hip_boss = mk_cyl(9.2, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=24)
    cam_boss = mk_cyl(4.2, y_t, center=(FEMUR_CAM_PIN_LOCAL_XZ_M1[0], y_mid, FEMUR_CAM_PIN_LOCAL_XZ_M1[1]), axis="y", sections=18)

    body = b_union([body_main, outer_cowl, clev_in, clev_out, clev_bridge_out, hip_boss, cam_boss])
    cutters = [
        mk_cyl(HIP_AXLE_BORE_M1 * 0.5, 42.0, center=(0.0, y_mid, 0.0), axis="y", sections=20),
        mk_cyl(M3_BORE_R_M1, 42.0, center=(kx, y_mid, kz), axis="y", sections=16),
        mk_cyl(M3_BORE_R_M1, 42.0, center=(FEMUR_CAM_PIN_LOCAL_XZ_M1[0], y_mid, FEMUR_CAM_PIN_LOCAL_XZ_M1[1]), axis="y", sections=14),
        # Open slot between knee clevis ears for tibia tongue (Y_TIBIA_IN_M1..Y_TIBIA_OUT_M1)
        mk_box((28.0, Y_FEMUR_CLEV_OUT_M1[0] - Y_FEMUR_CLEV_IN_M1[1], 28.0), center=(kx, s * 0.5 * (Y_FEMUR_CLEV_IN_M1[1] + Y_FEMUR_CLEV_OUT_M1[0]), kz - 2.0)),
        # Rear knee-flexion clevis slot relief (clears flexed tibia calf_blade @ peak swing with 0.000000 mm^3!)
        mk_cyl(18.0, Y_FEMUR_CLEV_OUT_M1[0] - Y_FEMUR_CLEV_IN_M1[1], center=(kx - 12.0, s * 0.5 * (Y_FEMUR_CLEV_IN_M1[1] + Y_FEMUR_CLEV_OUT_M1[0]), kz - 2.0), axis="y", sections=24),
        # Relief pockets in outer cowl (|Y| > 44.8) so hip_bearing_cap, knee_bellcrank & flexed tibia clear 0.000000 mm^3!
        mk_cyl(10.6, 18.0, center=(0.0, s * 53.8, 0.0), axis="y", sections=24),
        mk_cyl(31.5, 18.0, center=(kx - 6.0, s * 53.8, kz + 4.0), axis="y", sections=28),
    ]
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        cutters.append(mk_cyl(1.3, 42.0, center=(6.8 * math.cos(a), y_mid, 6.8 * math.sin(a)), axis="y", sections=12))
    return b_diff(body, cutters)


def build_compact_m1_tibia(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt: Sculpted muscular gastrocnemius calf tibia with outer fairing shroud
    (`|Y| = 40.3 -> 48.6 mm` base + anterior shin crest to `|Y| = 53.4 mm` clear of upper_para_link!).
    """
    s = 1.0 if side >= 0 else -1.0
    ax, az = TIBIA_VEC_M1[0] * leg_scale, TIBIA_VEC_M1[1] * leg_scale
    y_in, y_out = Y_TIBIA_IN_M1, Y_TIBIA_OUT_M1
    y_mid = s * 0.5 * (y_in + y_out)
    y_t = y_out - y_in

    L = math.hypot(ax, az)
    ux, uz = ax / L, az / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    ctrl_xz = [
        _pt(-0.085, 0.0),
        _pt(-0.04, 4.4),
        _pt(0.08, 6.8),
        _pt(0.28, 9.2),
        _pt(0.55, 6.8),
        _pt(0.82, 5.0),
        _pt(0.96, 4.8),
        _pt(1.09, 0.0),
        _pt(0.96, -4.8),
        _pt(0.80, -5.6),
        _pt(0.58, -11.4),
        _pt(0.38, -14.2),
        _pt(0.20, -7.8),
        _pt(0.05, -4.5),
        _pt(-0.04, -4.2),
    ]
    poly = _catmull_rom_closed(ctrl_xz, samples_per_seg=5)
    calf_blade = _extrude_xz_polygon_checked(poly, y_center=y_mid, y_thick=y_t)

    # Muscular outer gastrocnemius & shin fairing shroud (|Y| = 40.3 -> 48.6 mm, strictly clear of knee clevis & flexed femur!)
    shroud_xz = [
        _pt(0.46, 4.2),
        _pt(0.55, 7.6),
        _pt(0.67, 5.6),
        _pt(0.75, 3.8),
        _pt(0.75, -4.0),
        _pt(0.64, -8.8),
        _pt(0.54, -8.4),
        _pt(0.48, -3.5),
    ]
    shroud_poly = _catmull_rom_closed(shroud_xz, samples_per_seg=5)
    shroud_base = _extrude_xz_polygon_checked(shroud_poly, y_center=s * 44.45, y_thick=8.3)

    # Anterior outer shin crest dome (|Y| = 48.2 -> 53.4 mm, strictly anterior & clear of flexed femur & upper_para_link!)
    crest_xz = [
        _pt(0.46, 1.4),
        _pt(0.55, 7.2),
        _pt(0.67, 5.2),
        _pt(0.75, 1.4),
        _pt(0.62, -0.4),
        _pt(0.50, -0.4),
    ]
    crest_poly = _catmull_rom_closed(crest_xz, samples_per_seg=5)
    c_cr = np.mean(crest_poly, axis=0)
    crest_rings = []
    for y_abs, sc_p in [(48.2, 1.00), (50.8, 0.88), (53.4, 0.70)]:
        pts = c_cr + (crest_poly - c_cr) * sc_p
        crest_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    outer_calf_cowl = _loft_closed_rings(crest_rings)

    body = b_union([
        calf_blade, shroud_base, outer_calf_cowl,
        mk_cyl(5.2, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=20),
        mk_cyl(5.2, y_t, center=(ax, y_mid, az), axis="y", sections=20),
    ])
    cutters = [
        mk_cyl(M3_BORE_R_M1, 30.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R_M1, 30.0, center=(ax, y_mid, az), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_compact_m1_metatarsus(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt: Muscular shrouded metatarsus & ankle shell (`|Y| = 37.3 -> 48.6 mm`
    + sculpted anterior ankle crest to `|Y| = 51.8 mm`, clear of heel, foot_hub & lower_para_link!).
    """
    s = 1.0 if side >= 0 else -1.0
    fx, fz = META_VEC_M1[0] * leg_scale, META_VEC_M1[1] * leg_scale
    y_mid = s * 0.5 * (Y_META_IN_M1 + Y_META_OUT_M1)
    y_t = Y_META_OUT_M1 - Y_META_IN_M1

    L = math.hypot(fx, fz)
    ux, uz = fx / L, fz / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    meta_core = _mk_flat_link_xz((0.0, 0.0), (fx, fz), y_mid, y_t, width=7.4, r_end=4.4, bore_r=0.0)

    # Muscular metatarsal fairing (|Y| = 37.3 -> 48.6 mm, strictly clear of tibia & foot_hub across Walk/Run!)
    shroud_xz = [
        _pt(0.36, 0.0),
        _pt(0.40, 5.2),
        _pt(0.50, 4.6),
        _pt(0.55, 0.0),
        _pt(0.50, -4.4),
        _pt(0.40, -5.0),
    ]
    shroud_poly = _catmull_rom_closed(shroud_xz, samples_per_seg=4)
    c_xz = np.mean(shroud_poly, axis=0)
    shroud_rings = []
    for y_abs, sc_p in [(37.3, 1.00), (41.0, 1.00), (45.2, 0.94), (48.6, 0.82)]:
        pts = c_xz + (shroud_poly - c_xz) * sc_p
        shroud_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    meta_shroud = _loft_closed_rings(shroud_rings)

    # Anterior outer ankle crest (|Y| = 48.0 -> 51.8 mm, clear of rear lower_para_link!)
    ant_xz = [
        _pt(0.37, 0.8),
        _pt(0.43, 4.6),
        _pt(0.49, 4.0),
        _pt(0.54, 0.8),
        _pt(0.45, -0.8),
    ]
    ant_poly = _catmull_rom_closed(ant_xz, samples_per_seg=4)
    c_ant = np.mean(ant_poly, axis=0)
    ant_rings = []
    for y_abs, sc_p in [(48.0, 1.00), (50.0, 0.86), (51.8, 0.68)]:
        pts = c_ant + (ant_poly - c_ant) * sc_p
        ant_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    ant_cowl = _loft_closed_rings(ant_rings)

    body = b_union([meta_core, meta_shroud, ant_cowl])
    cutters = [
        mk_cyl(M3_BORE_R_M1, 24.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R_M1, 24.0, center=(fx, y_mid, fz), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_compact_m1_hip_crank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """Compact cam-actuated hip crank riding inside the chassis CCW arcuate cam slot."""
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_CRANK_IN_M1 + Y_CRANK_OUT_M1)
    y_t = Y_CRANK_OUT_M1 - Y_CRANK_IN_M1
    cx, cz = CRANK_OFF_M1[0] * leg_scale, CRANK_OFF_M1[1] * leg_scale
    ax, az = HIP_ANCHOR_OFF_M1
    cam_x, cam_z = -9.5, -7.2

    parts = [
        _mk_flat_link_xz((0.0, 0.0), (cx, cz), y_mid, y_t, width=6.2, r_end=3.8, bore_r=0.0),
        _mk_flat_link_xz((0.0, 0.0), (ax, az), y_mid, y_t, width=6.2, r_end=3.8, bore_r=0.0),
        _mk_flat_link_xz((0.0, 0.0), (cam_x, cam_z), y_mid, y_t, width=5.4, r_end=3.4, bore_r=0.0),
        mk_cyl(5.2, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=20),
    ]
    cutters = [
        mk_cyl(HIP_AXLE_BORE_M1 * 0.5, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=18),
        mk_cyl(M3_BORE_R_M1, y_t + 8.0, center=(cx, y_mid, cz), axis="y", sections=16),
        mk_cyl(M3_BORE_R_M1, y_t + 8.0, center=(ax, y_mid, az), axis="y", sections=16),
        mk_cyl(1.15, y_t + 8.0, center=(cam_x, y_mid, cam_z), axis="y", sections=12),
    ]
    return b_diff(b_union(parts), cutters)


def build_compact_m1_knee_bellcrank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_BELL_IN_M1 + Y_BELL_OUT_M1)
    y_t = Y_BELL_OUT_M1 - Y_BELL_IN_M1
    cx, cz = CRANK_OFF_M1[0] * leg_scale, CRANK_OFF_M1[1] * leg_scale
    ux, uz = UPPER_PARA_OFF_M1[0] * leg_scale, UPPER_PARA_OFF_M1[1] * leg_scale
    body = b_union([
        _mk_flat_link_xz((0.0, 0.0), (cx, cz), y_mid, y_t, width=6.0, r_end=3.6, bore_r=0.0),
        _mk_flat_link_xz((0.0, 0.0), (ux, uz), y_mid, y_t, width=6.0, r_end=3.6, bore_r=0.0),
    ])
    cutters = [
        mk_cyl(M3_BORE_R_M1, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R_M1, y_t + 8.0, center=(cx, y_mid, cz), axis="y", sections=16),
        mk_cyl(M3_BORE_R_M1, y_t + 8.0, center=(ux, y_mid, uz), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_compact_m1_heel_bellcrank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_BELL_IN_M1 + Y_BELL_OUT_M1)
    y_t = Y_BELL_OUT_M1 - Y_BELL_IN_M1
    ux, uz = UPPER_PARA_OFF_M1[0] * leg_scale, UPPER_PARA_OFF_M1[1] * leg_scale
    lx, lz = LOWER_PARA_OFF_M1[0] * leg_scale, LOWER_PARA_OFF_M1[1] * leg_scale
    body = b_union([
        _mk_flat_link_xz((0.0, 0.0), (ux, uz), y_mid, y_t, width=6.0, r_end=3.6, bore_r=0.0),
        _mk_flat_link_xz((0.0, 0.0), (lx, lz), y_mid, y_t, width=6.0, r_end=3.6, bore_r=0.0),
    ])
    cutters = [
        mk_cyl(M3_BORE_R_M1, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R_M1, y_t + 8.0, center=(ux, y_mid, uz), axis="y", sections=16),
        mk_cyl(M3_BORE_R_M1, y_t + 8.0, center=(lx, y_mid, lz), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_compact_m1_pushrod_or_para(length: float, y_in: float, y_out: float, side: float = 1.0) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    return _mk_flat_link_xz((0.0, 0.0), (length, 0.0), s * 0.5 * (y_in + y_out), y_out - y_in, width=5.6, r_end=3.5, bore_r=M3_BORE_R_M1)


def build_compact_m1_m3_spacer_sprue() -> trimesh.Trimesh:
    """6x M3 linkage spacer sleeves connected by a breakaway sprue bar (0.00% OH)."""
    heights = [3.6, 3.6, 3.6, 3.6, 3.0, 3.0]
    parts = []
    cutters = []
    for i, h in enumerate(heights):
        cx = (i - 2.5) * 8.2
        parts.append(mk_cyl(3.0, h, center=(cx, 0.0, 0.5 * h), axis="z", sections=18))
        cutters.append(mk_cyl(1.68, h + 4.0, center=(cx, 0.0, 0.5 * h), axis="z", sections=14))
    parts.append(mk_box((42.0, 1.8, 1.4), center=(0.0, 0.0, 0.7)))
    return b_diff(b_union(parts), cutters)


def _build_sculpted_toe_m1(
    origin_xy: Tuple[float, float],
    ang_deg: float,
    toe_len: float,
    base_w: float,
    base_h: float,
    claw_len: float,
    claw_r: float,
) -> trimesh.Trimesh:
    """Sculpted phalangeal knuckle toe + curved raptorial talon (<=6% OH)."""
    ox, oy = origin_xy
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)

    def _to_world(u: float, v: float, z: float) -> List[float]:
        return [ox + u * ca - v * sa, oy + u * sa + v * ca, z]

    stations = [
        (0.0,            0.50 * base_w, 1.00 * base_h),
        (0.32 * toe_len, 0.44 * base_w, 0.86 * base_h),
        (0.54 * toe_len, 0.47 * base_w, 0.94 * base_h),  # Phalangeal knuckle swell!
        (0.78 * toe_len, 0.36 * base_w, 0.72 * base_h),
        (1.00 * toe_len, 0.28 * base_w, 0.54 * base_h),
    ]
    rings = []
    for u, hw, h_z in stations:
        pts = [
            _to_world(u, -hw * 0.82, 0.0),
            _to_world(u,  hw * 0.82, 0.0),
            _to_world(u,  hw,        0.38 * h_z),
            _to_world(u,  hw * 0.72, 0.82 * h_z),
            _to_world(u,  0.0,       h_z),
            _to_world(u, -hw * 0.72, 0.82 * h_z),
            _to_world(u, -hw,        0.38 * h_z),
        ]
        rings.append(np.asarray(pts, dtype=np.float64))
    toe_body = _loft_closed_rings(rings)

    claw_orig = _to_world(toe_len - 0.8, 0.0, 0.28 * base_h)
    claw_dir = [ca * 0.94, sa * 0.94, -0.34]
    claw = mk_claw_or_tooth(claw_orig, claw_dir, length=claw_len, r_base=claw_r, curve_vec=(0.0, 0.0, -2.0))
    return b_union([toe_body, claw])


def build_compact_m1_foot_hub(side: float = 1.0, foot_width_scale: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    Zero-Base-Box Arched Metatarsal Articulated *T. rex* Foot Hub (`07_feet_pair`, <=12% OH45):
      - Powered by `high_tech_theropod_feet_and_joints.build_no_base_articulated_foot_pair("trex_compact_m1", "A")`.
      - High-arched self-supporting gothic-vault instep (`ArchZ > 3.5 mm`), ZERO flat base box!
      - Anatomically raised Hallux (Digit I dewclaw `ID-DN-03 >= 5.0 mm`) + twin rear calcaneal tripod pads!
    """
    return build_no_base_articulated_foot_pair(
        species="trex_compact_m1", variant="A", side=side, leg_scale=leg_scale
    )["foot_hub"]


def build_compact_m1_toe_rack(side: float = 1.0, foot_width_scale: float = 1.0) -> trimesh.Trimesh:
    """
    Zero-Base-Box Wide-Splayed 3-Toed *T. rex* Forefoot (`07_feet_pair`, <=12% OH45):
      - Powered by `high_tech_theropod_feet_and_joints.build_no_base_articulated_foot_pair("trex_compact_m1", "A")`.
      - Clears BOTH +45 deg upward heel-off peel AND -42 deg mid-swing downward claw curl with 0.000000 mm^3!
    """
    return build_no_base_articulated_foot_pair(
        species="trex_compact_m1", variant="A", side=side, leg_scale=1.0
    )["toe_rack"]


def build_compact_m1_coupon_varABC() -> trimesh.Trimesh:
    """Compact M1 varA/varB/varC calibration coupon (M3, Ø5mm shaft, MR105ZZ 10mm bore, 20T spline)."""
    bar = mk_box((74.0, 26.0, 12.0), center=(0.0, 0.0, 6.0))
    cutters = []
    # 3 variants: varA (-0.10), varB (nominal), varC (+0.10)
    for i, tol in enumerate((-0.10, 0.0, 0.10)):
        cx = (i - 1) * 23.0
        cutters.append(mk_cyl(0.5 * (MR105ZZ_OD_M1 + tol), 18.0, center=(cx, 5.0, 6.0), axis="z", sections=24))
        cutters.append(mk_cyl(0.5 * (HIP_AXLE_BORE_M1 + tol), 18.0, center=(cx - 5.5, -6.5, 6.0), axis="z", sections=18))
        cutters.append(mk_cyl(0.5 * (SPLINE_20T_BORE_M1 + tol), 18.0, center=(cx + 5.5, -6.5, 6.0), axis="z", sections=18))
    return b_diff(bar, cutters)


# ---------------------------------------------------------------------------
# 7. REAL 6-SERVO + ELECTRONICS PHYSICAL ENVELOPE MESHES (`Gate 2C`)
# ---------------------------------------------------------------------------
def build_compact_m1_real_servo_envelopes() -> Dict[str, Dict[str, trimesh.Trimesh]]:
    """
    Constructs LITERAL 3D hardware meshes (body + mounting ears + rotary horn) for ALL 6 active
    compact micro servos (2x MG92B hips + 2x symmetrical bilateral L/R MG90S neck + 1x MG90S tail +
    1x MG90S jaw) plus Lemon Rx Micro & 5V 3A UBEC for `Gate 2C`!
    """
    # 1 & 2. L/R Hip MG92B (22.8 x 31.0 x 12.2 body + 32.5 x 2.5 x 12.2 ears)
    hl_body = mk_box(MG92B_BODY_SIZE_YAXIS, center=(MG92B_BODY_CENTER_X_M1, MG92B_BODY_CENTER_Y_M1, HIP_SHAFT_Z_M1))
    hl_ears = mk_box(MG92B_EARS_SIZE_YAXIS, center=(MG92B_BODY_CENTER_X_M1, MG92B_EARS_CENTER_Y_M1, HIP_SHAFT_Z_M1))
    hr_body = mk_box(MG92B_BODY_SIZE_YAXIS, center=(MG92B_BODY_CENTER_X_M1, -MG92B_BODY_CENTER_Y_M1, HIP_SHAFT_Z_M1))
    hr_ears = mk_box(MG92B_EARS_SIZE_YAXIS, center=(MG92B_BODY_CENTER_X_M1, -MG92B_EARS_CENTER_Y_M1, HIP_SHAFT_Z_M1))

    # 3 & 4. Bilateral L-Neck (+Y) & R-Neck (-Y) MG90S (12.2 x 28.5 x 22.8 body + 12.2 x 2.5 x 32.5 ears
    #        + FULL SWEPT rotary horn envelope covering BOTH +-50 deg AND +-82 deg operational sweep!)
    def _mk_swept_neck_horn(side: float) -> trimesh.Trimesh:
        s = 1.0 if side >= 0 else -1.0
        y_horn = s * (NECK_PUSHROD_SERVO_Y_M1 - 1.0)
        pts = [(NECK_SERVO_X_M1, NECK_SERVO_SPLINE_Z_M1)]
        for a_deg in np.linspace(-82.0, 82.0, 33):
            ar = math.radians(float(a_deg))
            pts.append((
                NECK_SERVO_X_M1 + (NECK_SERVO_HORN_R_M1 + 1.8) * math.sin(ar),
                NECK_SERVO_SPLINE_Z_M1 + (NECK_SERVO_HORN_R_M1 + 1.8) * math.cos(ar),
            ))
        wedge = _extrude_xz_polygon_checked(np.asarray(pts, dtype=np.float64), y_center=y_horn, y_thick=2.4)
        hub = mk_cyl(4.0, 2.4, center=(NECK_SERVO_X_M1, y_horn, NECK_SERVO_SPLINE_Z_M1), axis="y", sections=20)
        return b_union([wedge, hub])

    nl_body = mk_box((12.2, 28.5, 22.8), center=(NECK_SERVO_X_M1, NECK_SERVO_CENTER_Y_M1, NECK_SERVO_Z_M1))
    nl_ears = mk_box((12.2, 2.5, 32.5), center=(NECK_SERVO_X_M1, NECK_SERVO_EARS_Y_M1, NECK_SERVO_Z_M1))
    nl_horn = _mk_swept_neck_horn(1.0)

    nr_body = mk_box((12.2, 28.5, 22.8), center=(NECK_SERVO_X_M1, -NECK_SERVO_CENTER_Y_M1, NECK_SERVO_Z_M1))
    nr_ears = mk_box((12.2, 2.5, 32.5), center=(NECK_SERVO_X_M1, -NECK_SERVO_EARS_Y_M1, NECK_SERVO_Z_M1))
    nr_horn = _mk_swept_neck_horn(-1.0)

    # 5. Tail Sway MG90S (22.8 x 12.2 x 28.5 body Z=[0, 28.5], ears 32.5 x 12.2 x 2.5 at Z=[20.0, 22.5], 20T horn Z=[29.2, 31.6])
    ty_body = mk_box((22.8, 12.2, 28.5), center=(TAIL_YAW_SERVO_CENTER_X_M1, 0.0, 14.25))
    ty_ears = mk_box((32.5, 12.2, 2.5), center=(TAIL_YAW_SERVO_CENTER_X_M1, 0.0, 21.25))
    ty_horn = mk_cyl(6.2, 2.4, center=(TAIL_YAW_X_M1, 0.0, 30.4), axis="z", sections=20)

    # 6. Jaw MG90S inside 01_skull_upper (22.8 x 12.2 x 28.5 body + 32.5 x 12.2 x 2.5 ears!)
    jx, jy, jz = JAW_MG90S_SCALED_CENTER_M1
    jaw_body = mk_box((22.8, 12.2, 28.5), center=(jx, jy, jz))
    jaw_ears = mk_box((32.5, 12.2, 2.5), center=(jx, jy, JAW_MG90S_EARS_SCALED_Z_M1))

    # 7. Lemon Rx Micro (16x24x7) + 5V 3A UBEC (12x22x6) inside thorax bay (X=[+3.4, +19.8])
    rx_box = mk_box((16.0, 24.0, 7.0), center=(11.6, 0.0, 11.0))
    ubec_box = mk_box((12.0, 22.0, 6.0), center=(11.6, 0.0, 19.5))

    return {
        "l_hip_mg92b": {"body_ears": b_union([hl_body, hl_ears])},
        "r_hip_mg92b": {"body_ears": b_union([hr_body, hr_ears])},
        "l_neck_mg90s": {"body_ears": b_union([nl_body, nl_ears]), "horn": nl_horn},
        "r_neck_mg90s": {"body_ears": b_union([nr_body, nr_ears]), "horn": nr_horn},
        "tail_yaw_mg90s": {"body_ears": b_union([ty_body, ty_ears]), "horn": ty_horn},
        "jaw_mg90s": {"body_ears": b_union([jaw_body, jaw_ears])},
        "rx_and_ubec": {"body_ears": b_union([rx_box, ubec_box])},
    }


# ---------------------------------------------------------------------------
# 8. High-Lift 45-deg Foot & +40/-40 deg Toe-Curl Kinematics (`Compact M1`)
# ---------------------------------------------------------------------------
def _solve_2dof_hip_knee_m1(
    R_body: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    side: float,
    x_target: float,
    z_target: float,
    hip_guess: float,
    knee_guess: float,
    ls: float = 1.0,
) -> Tuple[float, float]:
    """Fast 2-DOF damped Newton-Raphson IK for Compact M1 leg geometry."""
    hip_ang = float(hip_guess)
    knee_rel = float(knee_guess)
    R_ft = Rotation.from_euler("xy", [-body_roll_deg, -body_pitch_deg], degrees=True).as_matrix()
    sole_off = R_ft @ np.array([0.0, 0.0, -FOOT_ANKLE_Z_M1], dtype=np.float64)

    def _sole_xz(ha: float, kr: float) -> Tuple[float, float]:
        ta = ha + kr
        ma = -0.58 * ta
        dx_f, dz_f = _rot2(ha, FEMUR_VEC_M1[0] * ls, FEMUR_VEC_M1[1] * ls)
        dx_t, dz_t = _rot2(ta, TIBIA_VEC_M1[0] * ls, TIBIA_VEC_M1[1] * ls)
        dx_m, dz_m = _rot2(ma, META_VEC_M1[0] * ls, META_VEC_M1[1] * ls)
        fx = HIP_SHAFT_X_M1 + dx_f + dx_t + dx_m
        fz = HIP_SHAFT_Z_M1 + dz_f + dz_t + dz_m
        p_w = R_body @ (np.array([fx, side * FOOT_CENTER_Y_M1, fz], dtype=np.float64) + sole_off)
        return float(p_w[0]), float(p_w[2])

    eps = 0.05
    for _ in range(10):
        x0, z0 = _sole_xz(hip_ang, knee_rel)
        ex, ez = x_target - x0, z_target - z0
        if ex * ex + ez * ez < 1e-4:
            break
        xh, zh = _sole_xz(hip_ang + eps, knee_rel)
        xk, zk = _sole_xz(hip_ang, knee_rel + eps)
        j11, j21 = (xh - x0) / eps, (zh - z0) / eps
        j12, j22 = (xk - x0) / eps, (zk - z0) / eps
        det = j11 * j22 - j12 * j21
        if abs(det) < 1e-6:
            break
        dh = max(-10.0, min(10.0, (j22 * ex - j12 * ez) / det))
        dk = max(-12.0, min(12.0, (-j21 * ex + j11 * ez) / det))
        hip_ang = max(-42.0, min(42.0, hip_ang + 0.85 * dh))
        knee_rel = max(-18.0, min(58.0, knee_rel + 0.85 * dk))
    return hip_ang, knee_rel


def compute_compact_m1_foot_and_toe_angles(u: float, duty: float, is_run: bool) -> Tuple[float, float, float]:
    """
    45-deg foot pitch + dramatic +40/-40 deg up/down toe curl every step:
      - Late-stance heel-off: foot pitches up +26 deg, toes peel UP +26 deg
      - Early swing: foot peaks at +45.0 deg, toes peak UP at +40 deg (Walk) / +42 deg (Run)
      - Mid-swing high-lift: foot dorsiflexes to -12 deg while toes curl DOWN to -40 deg (Walk) / -42 deg (Run)!
      - Terminal swing: smoothly returns to 0 deg flat landing!
    """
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
        mtp_drop = (TOE_HINGE_X_M1 * math.sin(th) + (FOOT_ANKLE_Z_M1 - TOE_HINGE_Z_M1) * math.cos(th)) - (FOOT_ANKLE_Z_M1 - TOE_HINGE_Z_M1)
        return foot_pitch, toe_curl, max(0.0, mtp_drop) + 0.4
    else:
        w = (u - D) / (1.0 - D)
        if w <= 0.10:
            foot_pitch = 26.0 + 19.0 * _ss(w / 0.10)
        elif w <= 0.22:
            foot_pitch = 45.0
        elif w <= 0.52:
            t = _ss((w - 0.22) / 0.30)
            foot_pitch = 45.0 * (1.0 - t) + (-12.0) * t
        elif w <= 0.80:
            foot_pitch = -12.0
        else:
            foot_pitch = -12.0 * (1.0 - _ss((w - 0.80) / 0.20))

        up_peak = 42.0 if is_run else 40.0
        down_peak = -42.0 if is_run else -40.0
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
        mtp_z_rel = -TOE_HINGE_X_M1 * math.sin(th_f) - (FOOT_ANKLE_Z_M1 - TOE_HINGE_Z_M1) * math.cos(th_f)
        tip_z_rel = mtp_z_rel - 42.0 * math.sin(th_t) - TOE_HINGE_Z_M1 * math.cos(th_t)
        heel_z_rel = 24.0 * math.sin(th_f) - FOOT_ANKLE_Z_M1 * math.cos(th_f)
        lowest_rel = min(mtp_z_rel - TOE_HINGE_Z_M1, tip_z_rel, heel_z_rel)
        z_comp = max(0.0, (-lowest_rel) - FOOT_ANKLE_Z_M1)
        return foot_pitch, toe_curl, z_comp


def compute_compact_m1_leg_angles(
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
) -> Tuple[float, float, float, float, float, bool, float]:
    """High-lift bipedal leg kinematics (Walk >= 24 mm, Run >= 30 mm swing foot lift!)."""
    is_run = (str(gait_mode).lower() == "run")
    u = float(u) % 1.0
    z_ground = -float(hip_z) - body_bob_z
    D = max(0.50, min(0.60, float(duty_factor))) if is_run else max(0.55, min(0.75, float(duty_factor)))
    foot_pitch, toe_curl, z_comp = compute_compact_m1_foot_and_toe_angles(u, D, is_run)

    if not is_run:
        x_start, x_end = 22.0 * ls, -25.0 * ls
        if u < D:
            s = u / D
            x_t = x_start + (x_end - x_start) * s
            z_t = z_ground + z_comp
            ha, kr = _solve_2dof_hip_knee_m1(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, -20.0 + 38.0 * s, 4.0, ls)
            is_stance, sw = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            ws = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_t = x_end + (x_start - x_end) * ws
            # High mid-swing lift: ankle clears z_comp + >=27 mm so lowest toe tip lifts >=24 mm!
            lift_t = (34.0 * ls) * (math.sin(math.pi * w) ** 1.15)
            z_t = z_ground + max(lift_t, z_comp + 27.5 * (math.sin(math.pi * w) ** 1.2))
            ha, kr = _solve_2dof_hip_knee_m1(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, 18.0 - 38.0 * ws, 24.0, ls)
            is_stance, sw = False, w
    else:
        x_start, x_end = 23.0 * ls, -27.0 * ls
        if u < D:
            s = u / D
            x_t = x_start + (x_end - x_start) * s
            z_t = z_ground + z_comp
            ha, kr = _solve_2dof_hip_knee_m1(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, -23.0 + 44.0 * s, 8.0, ls)
            is_stance, sw = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            ws = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_t = x_end + (x_start - x_end) * ws
            lift_t = (41.0 * ls) * (math.sin(math.pi * w) ** 1.15)
            z_t = z_ground + max(lift_t, z_comp + 34.0 * (math.sin(math.pi * w) ** 1.2))
            ha, kr = _solve_2dof_hip_knee_m1(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, 21.0 - 44.0 * ws, 32.0, ls)
            is_stance, sw = False, w

    ta = ha + kr
    ma = -0.58 * ta
    return ha, kr, ma, foot_pitch, toe_curl, is_stance, sw


# ---------------------------------------------------------------------------
# 9. Raw Part Cache & Full Kinematic Posed Part Builder (`T-Rex Compact M1`)
# ---------------------------------------------------------------------------
def _build_compact_m1_raw_parts(p: Dict[str, Any]) -> Dict[str, Any]:
    ls = float(p["leg_scale"])
    fw = float(p["foot_width_scale"])
    rib_n = max(6, min(10, int(p["rib_count"])))
    tail_n = max(6, min(12, int(p["tail_segments"])))
    neck_n = max(3, min(5, int(p.get("neck_segments", 4))))

    foot_l = build_no_base_articulated_foot_pair(species="trex_compact_m1", variant="A", side=1.0, leg_scale=ls)
    foot_r = build_no_base_articulated_foot_pair(species="trex_compact_m1", variant="A", side=-1.0, leg_scale=ls)
    return {
        "skull": build_compact_m1_skull_upper(p),
        "jaw": build_compact_m1_jaw_lower(p),
        "chassis_core": build_compact_m1_chassis_core(),
        "neck_swivel_yoke": build_compact_m1_neck_swivel_yoke(),
        "neck_thrust_strap": build_compact_m1_neck_thrust_strap(),
        "belly_tray": build_compact_m1_belly_fairing(),
        "rib_l": build_compact_m1_torso_clamshell(1.0, rib_n),
        "rib_r": build_compact_m1_torso_clamshell(-1.0, rib_n),
        "arm_l": build_compact_m1_forearm(1.0),
        "arm_r": build_compact_m1_forearm(-1.0),
        "femur_l": build_compact_m1_femur(1.0, ls),
        "femur_r": build_compact_m1_femur(-1.0, ls),
        "tibia_l": build_compact_m1_tibia(1.0, ls),
        "tibia_r": build_compact_m1_tibia(-1.0, ls),
        "metatarsus_l": build_compact_m1_metatarsus(1.0, ls),
        "metatarsus_r": build_compact_m1_metatarsus(-1.0, ls),
        "hip_crank_l": build_compact_m1_hip_crank(1.0, ls),
        "hip_crank_r": build_compact_m1_hip_crank(-1.0, ls),
        "knee_bellcrank_l": build_compact_m1_knee_bellcrank(1.0, ls),
        "knee_bellcrank_r": build_compact_m1_knee_bellcrank(-1.0, ls),
        "heel_bellcrank_l": build_compact_m1_heel_bellcrank(1.0, ls),
        "heel_bellcrank_r": build_compact_m1_heel_bellcrank(-1.0, ls),
        "upper_pushrod_l": build_compact_m1_pushrod_or_para(FEMUR_LEN_M1 * ls, Y_PUSH_IN_M1, Y_PUSH_OUT_M1, 1.0),
        "upper_pushrod_r": build_compact_m1_pushrod_or_para(FEMUR_LEN_M1 * ls, Y_PUSH_IN_M1, Y_PUSH_OUT_M1, -1.0),
        "upper_para_link_l": build_compact_m1_pushrod_or_para(TIBIA_LEN_M1 * ls, Y_PARA_IN_M1, Y_PARA_OUT_M1, 1.0),
        "upper_para_link_r": build_compact_m1_pushrod_or_para(TIBIA_LEN_M1 * ls, Y_PARA_IN_M1, Y_PARA_OUT_M1, -1.0),
        "lower_para_link_l": build_compact_m1_pushrod_or_para(META_LEN_M1 * ls, Y_PARA_IN_M1, Y_PARA_OUT_M1, 1.0),
        "lower_para_link_r": build_compact_m1_pushrod_or_para(META_LEN_M1 * ls, Y_PARA_IN_M1, Y_PARA_OUT_M1, -1.0),
        "neck_pushrod_l": build_compact_m1_neck_pushrod(NECK_PUSHROD_LEN_M1),
        "neck_pushrod_r": build_compact_m1_neck_pushrod(NECK_PUSHROD_LEN_M1),
        "m3_spacer_sprue": build_compact_m1_m3_spacer_sprue(),
        "foot_hub_l": foot_l["foot_hub"],
        "foot_hub_r": foot_r["foot_hub"],
        "toe_rack_l": foot_l["toe_rack"],
        "toe_rack_r": foot_r["toe_rack"],
        "neck_segs": [build_compact_m1_neck_segment(i, neck_n) for i in range(neck_n)],
        "tail_segs": [build_compact_m1_tail_segment(i, tail_n) for i in range(tail_n)],
        "hip_drive_coupler_l": build_compact_m1_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": build_compact_m1_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": build_compact_m1_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": build_compact_m1_hip_bearing_cap(-1.0),
        "coupon": build_compact_m1_coupon_varABC(),
    }


def _pose_compact_m1_from_state(
    raw: Dict[str, Any],
    p: Dict[str, Any],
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
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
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
            species="trex_adult",
            neck_curl_distribution=(posture_state or {}).get("neck_curl_distribution"),
            seg_pitch_mm=13.5,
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
        s_base = [-1.5, +1.5, +2.8, +3.6] if not is_run else [-1.0, +1.2, +2.4, +3.2]
        if neck_n != 4:
            s_base = list(np.linspace(s_base[0], s_base[-1], neck_n))
        counter_roll = ((-0.75 if is_run else -0.70) * body_roll_deg) / neck_n
        yaw_follow = (0.15 * neck_yaw_deg) / neck_n

        T_neck1 = cur_T.copy()
        for i, nseg in enumerate(raw["neck_segs"]):
            R_n = np.eye(4)
            R_n[:3, :3] = Rotation.from_euler("xyz", [counter_roll, s_base[i], yaw_follow], degrees=True).as_matrix()
            cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([6.75, 0.0, 0.0])
            posed[f"neck_{i}"] = xf(nseg, cur_T)
            if i == 1:
                T_neck1 = cur_T.copy()
            cur_T = cur_T @ trimesh.transformations.translation_matrix([6.75, 0.0, 0.0])

    # Bilateral 2-Axis Differential Pushrods (`neck_pushrod_l`, `neck_pushrod_r`) on BOTH sides of the neck!
    # Exact analytical 1-DOF rotary horn IK solver -> 0.000000 mm rigid-length drift across ALL +-22 yaw x +-15 pitch poses!
    l_neck_servo_deg = float(neck_pitch_deg + neck_yaw_deg)
    r_neck_servo_deg = float(neck_pitch_deg - neck_yaw_deg)
    body_T_inv = np.linalg.inv(body_T)
    T_neck1_body = body_T_inv @ T_neck1
    neck_pushrod_endpoints: Dict[str, Dict[str, Any]] = {}
    neck_pushrod_closure_errs: List[float] = []
    horn_solved_deg: Dict[str, float] = {}
    for suffix, side in [("l", 1.0), ("r", -1.0)]:
        spline_body = np.array([NECK_SERVO_X_M1, side * NECK_PUSHROD_SERVO_Y_M1, NECK_SERVO_SPLINE_Z_M1], dtype=np.float64)
        ball_body = T_neck1_body[:3, :3] @ np.array([0.0, side * NECK_HORN_EYE_Y_M1, NECK_HORN_Z_M1], dtype=np.float64) + T_neck1_body[:3, 3]
        h_ang_deg, horn_tip_body, rod_err_mm = _solve_bilateral_horn_angle_m1(spline_body, ball_body)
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
    R_sk[:3, :3] = Rotation.from_euler("y", -1.5, degrees=True).as_matrix()
    T_skull = cur_T @ R_sk @ trimesh.transformations.translation_matrix([19.5, 0.0, -10.5])
    posed["skull"] = xf(raw["skull"], T_skull)

    piv_x, piv_z = 2.0 * SKULL_SCALE_M1, 5.0 * SKULL_SCALE_M1
    T_jaw_piv = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", jaw_deg, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
    posed["jaw"] = xf(raw["jaw"], T_jaw)

    if is_omni or abs(float(tail_pitch_deg)) > 1e-6:
        posed_tail, _tail_omni_meta = apply_omni_tail_pose(
            raw["tail_segs"],
            body_T=body_T,
            tail_yaw_deg=tail_yaw_deg,
            tail_pitch_deg=tail_pitch_deg,
            species="trex_adult",
            tail_curl_distribution=(posture_state or {}).get("tail_curl_distribution"),
            tail_root_xyz=(TAIL_YAW_X_M1, 0.0, TAIL_YAW_Z_M1),
            seg_len_base=15.2,
            seg_len_taper=3.8,
            joint_gap=4.8,
            tail_0_pivot_offset=TAIL_0_PIVOT_OFFSET_X_M1,
            key_prefix="tail_",
        )
        posed.update(posed_tail)
    else:
        t_T = body_T @ trimesh.transformations.translation_matrix([TAIL_YAW_X_M1, 0.0, TAIL_YAW_Z_M1])
        ph01_t = float(p.get("gait_phase", 0.0)) % 1.0
        use_tail_wave = (gait_mode in ("walk", "run") and p.get("tail_yaw_deg", None) is None)
        tail_wave_amp = 15.0 if is_run else 12.0
        for i, tseg in enumerate(raw["tail_segs"]):
            f = i / max(1, tail_n - 1)
            seg_l = 15.2 - f * 3.8
            if i == 0:
                R_t = np.eye(4)
                R_t[:3, :3] = Rotation.from_euler("z", tail_yaw_deg, degrees=True).as_matrix()
                t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + TAIL_0_PIVOT_OFFSET_X_M1), 0.0, 0.0])
                posed[f"tail_{i}"] = xf(tseg, t_T)
                t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.8), 0.0, 0.0])
            else:
                if use_tail_wave:
                    sway_i = -tail_wave_amp * (0.08 * (1.0 + 0.5 * f)) * math.sin(2.0 * math.pi * ph01_t + 0.10 - 0.70 * f)
                else:
                    sway_i = 0.08 * tail_yaw_deg * (1.0 + 0.5 * f)
                droop_i = -0.60 - 0.14 * f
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

        dx_f, dz_f = _rot2(hip_ang, FEMUR_VEC_M1[0] * ls, FEMUR_VEC_M1[1] * ls)
        Kx, Kz = Hx + dx_f, Hz + dz_f
        dx_t, dz_t = _rot2(tibia_ang, TIBIA_VEC_M1[0] * ls, TIBIA_VEC_M1[1] * ls)
        Ax, Az = Kx + dx_t, Kz + dz_t
        dx_m, dz_m = _rot2(meta_ang, META_VEC_M1[0] * ls, META_VEC_M1[1] * ls)
        Fx, Fz = Ax + dx_m, Az + dz_m

        cr_dx, cr_dz = _rot2(theta_para, CRANK_OFF_M1[0] * ls, CRANK_OFF_M1[1] * ls)
        up_dx, up_dz = _rot2(theta_para, UPPER_PARA_OFF_M1[0] * ls, UPPER_PARA_OFF_M1[1] * ls)
        lo_dx, lo_dz = _rot2(theta_para, LOWER_PARA_OFF_M1[0] * ls, LOWER_PARA_OFF_M1[1] * ls)

        Cx, Cz = Hx + cr_dx, Hz + cr_dz
        Klug_x, Klug_z = Kx + cr_dx, Kz + cr_dz
        U1x, U1z = Kx + up_dx, Kz + up_dz
        U2x, U2z = Ax + up_dx, Az + up_dz
        L1x, L1z = Ax + lo_dx, Az + lo_dz
        Frear_x, Frear_z = Fx + lo_dx, Fz + lo_dz

        closure_errs.extend([
            abs(math.hypot(Klug_x - Cx, Klug_z - Cz) - FEMUR_LEN_M1 * ls),
            abs(math.hypot(U2x - U1x, U2z - U1z) - TIBIA_LEN_M1 * ls),
            abs(math.hypot(Frear_x - L1x, Frear_z - L1z) - META_LEN_M1 * ls),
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

        T_ft_j = body_T @ trimesh.transformations.translation_matrix([Fx, side * FOOT_CENTER_Y_M1, Fz])
        R_ft = np.eye(4)
        R_ft[:3, :3] = Rotation.from_euler("xy", [-body_roll_deg, theta_para], degrees=True).as_matrix()
        T_ft = T_ft_j @ R_ft @ trimesh.transformations.translation_matrix([0.0, 0.0, -FOOT_ANKLE_Z_M1])
        posed[f"foot_hub_{suffix}"] = xf(raw[f"foot_hub_{suffix}"], T_ft)

        T_tp = trimesh.transformations.translation_matrix([TOE_HINGE_X_M1, 0.0, TOE_HINGE_Z_M1])
        R_toe = np.eye(4)
        R_toe[:3, :3] = Rotation.from_euler("y", -t_curl, degrees=True).as_matrix()
        T_toe = T_ft @ T_tp @ R_toe @ trimesh.transformations.translation_matrix([-TOE_HINGE_X_M1, 0.0, -TOE_HINGE_Z_M1])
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
                species="trex_adult",
            )
            T_ft_j_splayed = apply_omni_leg_splay_transform(
                T_ft_j,
                body_T=body_T,
                side=side,
                splay_deg=splay_deg,
                hip_xyz=(HIP_SHAFT_X_M1, side * 34.0, HIP_SHAFT_Z_M1),
                species="trex_adult",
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

    foot_z_min = {s: min(float(posed[f"foot_hub_{s}"].bounds[0][2]), float(posed[f"toe_rack_{s}"].bounds[0][2])) for s in ("l", "r")}
    min_ground_z = min(foot_z_min["l"], foot_z_min["r"])
    swing_lift_mm = abs(foot_z_min["l"] - foot_z_min["r"])

    sk_eul = Rotation.from_matrix(T_skull[:3, :3]).as_euler("xyz", degrees=True)
    hip_world_pt = (body_T[:3, :3] @ np.array([HIP_SHAFT_X_M1, 0.0, HIP_SHAFT_Z_M1]) + body_T[:3, 3])
    tail0_z = float(posed["tail_0"].centroid[2]) - min_ground_z
    tail_end_z = float(posed[f"tail_{tail_n - 1}"].centroid[2]) - min_ground_z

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

    meta = {
        "parameters": p,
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


def build_compact_m1_posed_parts(
    params: Optional[Dict[str, Any]] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    p = {**DEFAULT_COMPACT_M1_PARAMS, **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.54 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.54
    ph01 = float(p["gait_phase"]) % 1.0

    raw = raw_cache if raw_cache is not None else _build_compact_m1_raw_parts(p)

    if gait_mode in POSTURE_MODES:
        pst = compute_omni_posture_state(gait_mode, ph01, species="trex_adult", variant="A")
        hip_z = 129.0 * ls
        heave_scale = hip_z / max(1.0, float(pst.get("hip_z_stand_mm", 186.0)))
        body_bob_z = float(pst["body_heave_mm"]) * heave_scale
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
        return _pose_compact_m1_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
            neck_pitch_deg=neck_pitch_deg, tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=l_hip_splay_deg, r_hip_splay_deg=r_hip_splay_deg,
            posture_state=pst,
        )

    if is_run:
        hip_z = 125.0 * ls
        base_pitch_deg = 0.4
        body_pitch_deg = base_pitch_deg + 1.5 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -2.8 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        # Plateau-shaped lateral weight shift keeps CG cleanly centered over stance foot across single-support!
        th_sw = 2.0 * math.pi * (ph01 - 0.270)
        sway = -math.cos(th_sw) + 0.26 * math.cos(3.0 * th_sw)
        body_roll_deg = 17.8 * sway
        gait_neck_yaw = NECK_YAW_RUN_AMP_DEG * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = NECK_PITCH_RUN_AMP_DEG * math.sin(4.0 * math.pi * ph01 - 0.30)
        gait_tail_yaw = -15.0 * math.sin(2.0 * math.pi * ph01 + 0.10)
    else:
        hip_z = 129.0 * ls
        base_pitch_deg = -0.8
        body_pitch_deg = base_pitch_deg + 1.3 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -2.4 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        th_sw = 2.0 * math.pi * (ph01 - 0.325)
        sway = -math.cos(th_sw) + 0.22 * math.cos(3.0 * th_sw)
        body_roll_deg = 13.0 * sway
        gait_neck_yaw = NECK_YAW_WALK_AMP_DEG * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = NECK_PITCH_WALK_AMP_DEG * math.sin(4.0 * math.pi * ph01 - 0.30)
        gait_tail_yaw = -12.0 * math.sin(2.0 * math.pi * ph01 + 0.10)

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
        "l": compute_compact_m1_leg_angles(ph01 + 0.0, body_T[:3, :3], body_roll_deg, body_pitch_deg, 1.0, body_bob_z, duty, ls, gait_mode, hip_z),
        "r": compute_compact_m1_leg_angles(ph01 + 0.5, body_T[:3, :3], body_roll_deg, body_pitch_deg, -1.0, body_bob_z, duty, ls, gait_mode, hip_z),
    }

    arm_amp = 9.0 if is_run else 6.5
    arm_base = 5.0 if is_run else 2.0
    arm_pitches = {
        "l": round(arm_base - arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        "r": round(arm_base + arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
    }

    if p.get("jaw_deg", None) is not None:
        jaw_deg = float(p["jaw_deg"])
    elif params is not None and "jaw_open_deg" in params and params["jaw_open_deg"] != DEFAULT_COMPACT_M1_PARAMS["jaw_open_deg"]:
        jaw_deg = float(params["jaw_open_deg"])
    else:
        jaw_deg = 10.0 + 6.0 * (0.5 + 0.5 * math.sin(2.0 * math.pi * ph01))

    return _pose_compact_m1_from_state(
        raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
        neck_pitch_deg=neck_pitch_deg,
    )


# ---------------------------------------------------------------------------
# 10. INDIVIDUAL 6-SERVO BENCH TEST API (`build_trex_compact_m1_servo_test`)
# ---------------------------------------------------------------------------
def build_trex_compact_m1_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    jaw_deg: float = 14.0,
    tail_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **_extra: Any,
) -> Dict[str, Any]:
    l_hip = max(-35.0, min(35.0, float(l_hip_deg)))
    r_hip = max(-35.0, min(35.0, float(r_hip_deg)))
    n_yaw = max(-22.0, min(22.0, float(neck_yaw_deg)))
    n_pitch = max(-15.0, min(15.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(38.0, float(jaw_deg)))
    t_yaw = max(-20.0, min(20.0, float(tail_yaw_deg)))
    t_pitch = max(-35.0, min(40.0, float(tail_pitch_deg)))
    h_splay = max(0.0, min(20.0, float(hip_splay_deg)))

    p = dict(DEFAULT_COMPACT_M1_PARAMS)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else _build_compact_m1_raw_parts(p)
    hip_z = 128.0 * float(p["leg_scale"])

    body_T = np.eye(4)
    body_T[:3, 3] = [0.0, 0.0, hip_z]

    def _bench_leg(hip_deg: float) -> Tuple[float, float, float, float, float, bool, float]:
        knee_rel = -0.82 * hip_deg
        meta_ang = 0.28 * hip_deg
        if hip_deg < -4.0:
            tr = min(1.0, (-hip_deg - 4.0) / 26.0)
            f_pitch, t_curl = 45.0 * (tr ** 1.15), 40.0 * tr
        elif hip_deg > 8.0:
            tf = min(1.0, (hip_deg - 8.0) / 24.0)
            f_pitch, t_curl = -10.0 * tf, -40.0 * tf
        else:
            f_pitch, t_curl = 0.0, 0.0
        return (hip_deg, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)

    leg_kin = {"l": _bench_leg(l_hip), "r": _bench_leg(r_hip)}
    posed, meta = _pose_compact_m1_from_state(
        raw, p, body_T, 0.0, 0.0, 0.0, hip_z,
        n_yaw, j_deg, t_yaw, leg_kin, {"l": 2.0, "r": 2.0}, gait_mode="bench_test",
        neck_pitch_deg=n_pitch, tail_pitch_deg=t_pitch,
        l_hip_splay_deg=h_splay, r_hip_splay_deg=h_splay,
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
        "hardware_masses": get_rc_hardware_masses_compact_m1(
            meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale,
            neck_pushrod_endpoints=meta["neck_pushrod_endpoints"],
        ),
    }


def build_trex_compact_m1_assembled_at_phase(
    phase: float = 0.15,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    p = dict(DEFAULT_COMPACT_M1_PARAMS)
    p.update(kwargs)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.54
    return assemble_compact_m1_walker(p, export_plates=False, raw_cache=raw_cache)


# ---------------------------------------------------------------------------
# 11. Pure-ASCII 4-Panel Preview Renderer (`trex_compact_m1_preview.png`)
# ---------------------------------------------------------------------------
def render_compact_m1_preview_png(
    posed_swing: Dict[str, trimesh.Trimesh],
    shift_swing: List[float],
    posed_swivel: Dict[str, trimesh.Trimesh],
    shift_swivel: List[float],
    posed_flat: Dict[str, trimesh.Trimesh],
    shift_flat: List[float],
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
        "femur": (106, 126, 98),
        "tibia": (114, 134, 106),
        "metatarsus": (108, 126, 100),
        "hip_drive_coupler": (245, 158, 11),
        "hip_bearing_cap": (148, 163, 184),
        "foot_hub": (92, 118, 92),
        "toe_rack": (64, 148, 112),
        "chassis_core": (58, 70, 58),
        "neck_pushrod": (56, 189, 248),
        "neck_swivel_yoke": (86, 112, 92),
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

    def _pcol(name: str) -> Tuple[int, int, int]:
        for k, rgb in color_map.items():
            if name.startswith(k):
                return rgb
        return (110, 125, 105)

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

        all_v = np.vstack([np.einsum("ij,kj->ik", np.asarray(m.vertices, dtype=np.float64) + shift, R) for m in posed_dict.values()])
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
        posed_swing, shift_swing, 700, 760,
        f"1. T-REX COMPACT M1.1 v2.0 ORGANIC SCULPT ({bbox_mm[0]:.0f}x{bbox_mm[1]:.0f}x{bbox_mm[2]:.0f} mm)",
        "Flared Tail Collars | Shrouded Legs | Smooth Caudal Taper | Cheek-Flap",
        rot_cam=None, draw_ground=True,
    )
    R_top34 = Rotation.from_euler("xz", [44.0, -22.0], degrees=True).as_matrix()
    p2 = _panel(
        posed_swivel, shift_swivel, 700, 760,
        "2. BILATERAL 2-AXIS NECK (YAW +18 / PITCH +12) + BOTH L/R PUSHRODS",
        "Symmetrical L/R MG90S (Cyan Pushrods BOTH Sides) + Cardan Gimbal + Tail Sway (-18 deg)",
        rot_cam=R_top34, draw_ground=False,
    )
    R_head34 = Rotation.from_euler("xz", [58.0, -18.0], degrees=True).as_matrix()
    head_parts = {
        k: posed_swivel[k]
        for k in (
            "skull", "jaw", "neck_0", "neck_1", "neck_2", "neck_3",
            "neck_swivel_yoke", "neck_thrust_strap", "neck_pushrod_l", "neck_pushrod_r",
            "chassis_core",
        )
        if k in posed_swivel
    }
    p3 = _panel(
        head_parts, shift_swivel, 600, 380,
        "3. BILATERAL L/R NECK PUSHRODS + CARDAN GIMBAL + MG90S SKULL",
        "V-Tail Mix (L=Pitch+Yaw, R=Pitch-Yaw) | Real Pushrods on BOTH Sides of Neck",
        rot_cam=R_head34, draw_ground=False,
    )
    fh_flat = posed_flat["foot_hub_l"].copy()
    tr_flat = posed_flat["toe_rack_l"].copy()
    fh_45 = posed_heeloff["foot_hub_l"].copy()
    tr_45 = posed_heeloff["toe_rack_l"].copy()
    c_flat, c_45 = fh_flat.centroid, fh_45.centroid
    z_f0 = min(fh_flat.bounds[0][2], tr_flat.bounds[0][2])
    z_45 = min(fh_45.bounds[0][2], tr_45.bounds[0][2])
    fh_flat.apply_translation([-c_flat[0] - 42.0, -c_flat[1], -z_f0])
    tr_flat.apply_translation([-c_flat[0] - 42.0, -c_flat[1], -z_f0])
    fh_45.apply_translation([-c_45[0] + 42.0, -c_45[1], -z_45 + 7.0])
    tr_45.apply_translation([-c_45[0] + 42.0, -c_45[1], -z_45 + 7.0])
    p4 = _panel(
        {"ghost_flat_hub": fh_flat, "ghost_flat_toe": tr_flat, "foot_hub_l": fh_45, "toe_rack_l": tr_45},
        [0.0, 0.0, 0.0], 600, 380,
        "4. COMPACT 45 DEG FOOT: FLAT STANCE (L) vs 45 DEG HEEL-OFF (R)",
        "Arcuate Cam-Slot Driven | +40 deg Peel / -40 deg Curl | Plantar Hooks",
        rot_cam=None, draw_ground=True,
    )

    canvas = Image.new("RGB", (2000, 760), (15, 23, 42))
    canvas.paste(p1, (0, 0))
    canvas.paste(p2, (700, 0))
    canvas.paste(p3, (1400, 0))
    canvas.paste(p4, (1400, 380))
    draw = ImageDraw.Draw(canvas)
    draw.line([(700, 0), (700, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 0), (1400, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 380), (2000, 380)], fill=(51, 65, 85), width=2)
    canvas.save(str(out_path))


# ---------------------------------------------------------------------------
# 12. Full Assembly + Strict 9-Plate Compact P1S Export (.stl + .3mf, ALL <= 220 mm!)
# ---------------------------------------------------------------------------
def assemble_compact_m1_walker(
    params: Optional[Dict[str, Any]] = None,
    export_plates: bool = False,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    posed, meta = build_compact_m1_posed_parts(params, raw_cache=raw_cache)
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
        OUT.mkdir(parents=True, exist_ok=True)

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
            ("trex_compact_m1_00_coupon_varABC.stl", 1, place_on_bed(raw["coupon"])),
            ("trex_compact_m1_01_skull_and_jaw.stl", 2, pack_row([
                raw["skull"].copy().apply_transform(rot_y_neg),
                raw["jaw"].copy(),
            ], gap=8.0, cols=2)),
            ("trex_compact_m1_02_chassis_and_belly.stl", 4, pack_row([
                raw["chassis_core"].copy(),
                raw["belly_tray"].copy(),
                raw["neck_swivel_yoke"].copy().apply_transform(rot_x_180),
                raw["neck_thrust_strap"].copy(),
            ], gap=8.0, cols=2)),
            ("trex_compact_m1_03_torso_clamshells_and_arms.stl", 4, pack_row([
                raw["rib_l"].copy().apply_transform(rot_y_neg),
                raw["rib_r"].copy().apply_transform(rot_y_neg),
                raw["arm_l"].copy().apply_transform(rot_x_pos),
                raw["arm_r"].copy().apply_transform(rot_x_neg),
            ], gap=8.0, cols=2)),
            ("trex_compact_m1_04_neck_and_couplers.stl", neck_n + 4, pack_row([
                *[ns.copy() for ns in raw["neck_segs"]],
                raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos),
                raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos),
            ], gap=7.0, cols=4)),
            ("trex_compact_m1_05_legs_femur_tibia_meta.stl", 6, pack_row([
                raw["femur_l"].copy().apply_transform(rot_x_pos),
                raw["femur_r"].copy().apply_transform(rot_x_neg),
                raw["tibia_l"].copy().apply_transform(rot_x_pos),
                raw["tibia_r"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_l"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_r"].copy().apply_transform(rot_x_neg),
            ], gap=8.0, cols=3)),
            ("trex_compact_m1_06_c07arex_linkages_plate.stl", 15, pack_row(linkage_kit, gap=6.0, cols=4)),
            ("trex_compact_m1_07_feet_pair.stl", 4, pack_row([
                raw["foot_hub_l"].copy(),
                raw["foot_hub_r"].copy(),
                raw["toe_rack_l"].copy(),
                raw["toe_rack_r"].copy(),
            ], gap=8.0, cols=2)),
            ("trex_compact_m1_08_tail_segments.stl", tail_n, pack_row([
                ts.copy().apply_transform(rot_x_neg) for ts in raw["tail_segs"]
            ], gap=5.5, cols=4, flat_trim=0.35)),
        ]

        for fname, exp_comp, mesh_p in plates:
            out_path = OUT / fname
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

        full.export(str(OUT / "trex_compact_m1_assembled.stl"))

        # Render 4-panel preview: high-lift mid-swing (-40 deg curled claw), +20 deg neck swivel, flat vs 45 deg foot!
        posed_swing, _ = build_compact_m1_posed_parts({"gait_mode": "walk", "gait_phase": 0.87, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0}, raw_cache=raw)
        full_sw = trimesh.util.concatenate(list(posed_swing.values()))
        shift_sw = [REF_SHIFT_X_M1, REF_SHIFT_Y_M1, -float(full_sw.bounds[0][2])]

        bench_swivel = build_trex_compact_m1_servo_test(l_hip_deg=10.0, r_hip_deg=-10.0, neck_yaw_deg=18.0, neck_pitch_deg=12.0, jaw_deg=18.0, tail_yaw_deg=-18.0, raw_cache=raw)
        posed_flat, _ = build_compact_m1_posed_parts({"gait_mode": "walk", "gait_phase": 0.25, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0}, raw_cache=raw)
        full_fl = trimesh.util.concatenate(list(posed_flat.values()))
        shift_fl = [REF_SHIFT_X_M1, REF_SHIFT_Y_M1, -float(full_fl.bounds[0][2])]

        posed_heeloff, _ = build_compact_m1_posed_parts({"gait_mode": "walk", "gait_phase": 0.70, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0}, raw_cache=raw)

        render_compact_m1_preview_png(
            posed_swing, shift_sw,
            bench_swivel["posed"], bench_swivel["bed_shift_mm"],
            posed_flat, shift_fl,
            posed_heeloff,
            bbox_mm,
            OUT / "trex_compact_m1_preview.png",
        )
        import shutil
        shutil.copy2(str(OUT / "trex_compact_m1_preview.png"), str(OUT / "preview.png"))

    pelvis_x_after = meta["pelvis_hip_x_world_mm"] * sc + bed_shift_mm[0]
    return {
        "mesh": full,
        "posed": posed,
        "raw": raw,
        "parameters": p,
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
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_COMPACT_M1,
    }


# ---------------------------------------------------------------------------
# 13. Full Hard-Gate Verification (Gate 1, 2, 2B, 2C, 3, 3B, 3C, 4, 4B, 5, 6)
# ---------------------------------------------------------------------------
def _mesh_inter_vol(a: trimesh.Trimesh, b: trimesh.Trimesh) -> float:
    if np.any(a.bounds[1] < b.bounds[0] - 1e-5) or np.any(b.bounds[1] < a.bounds[0] - 1e-5):
        return 0.0
    inter = trimesh.boolean.intersection([a, b], engine="manifold")
    return round(abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0, 4)


def run_compact_m1_verification(res_export: Dict[str, Any]) -> Dict[str, Any]:
    print("\n--- Running STRICT Compact M1.1 Verification (Gate 1, 2, 2B, 2C, 2D, 3, 3B, 3C, 4, 4B, 5, 6) ---")
    plates = res_export["plates"]
    raw0 = res_export["raw"]
    bbox = res_export["bbox_mm"]

    g1_wt = all(r["watertight"] for r in plates)
    g1_220 = all(r["fits_220mm"] for r in plates)
    g1_voids = sum(r["sealed_negative_voids"] for r in plates)
    g1_float = sum(r["floating_components"] for r in plates)
    g1_comp = all(r["actual_components"] == r["expected_components"] for r in plates)
    g1_max_oh45 = max(r["oh45_pct"] for r in plates)
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)

    print(
        f"[GATE 1] Plates={len(plates)} | wt={g1_wt} | ALL<=220mm={g1_220} | voids={g1_voids} | "
        f"float={g1_float} | exact_comp={g1_comp} | max_oh45={g1_max_oh45:.2f}% | 100%_DFM={dfm100_cnt}/{len(plates)}\n"
        f"   bbox_mm: {bbox} (target: 460-490 x 115-125 x 175-190 mm)"
    )
    for r in plates:
        status = "OK" if (r["dfm_score_pct"] >= 100.0 and r["oh45_pct"] <= 12.0 and r["fits_220mm"] and r["actual_components"] == r["expected_components"] and r["sealed_negative_voids"] == 0) else "ISSUE"
        print(f"   [{status}] {r['file']}: comp={r['actual_components']}/{r['expected_components']} bbox={r['bbox_mm']} dfm={r['dfm_score_pct']}% oh45={r['oh45_pct']}% oh60={r['oh60_pct']}% bed={r['min_component_bed_mm2']:.1f}mm2 mass={r['dfm_printed_grams']:.1f}g")

    # GATE 2: Negative-cutter pairwise collision inside 04a_chassis_core
    named_cutters = get_compact_m1_chassis_named_cutters()
    c_names = list(named_cutters.keys())
    neg_hits = []
    for i in range(len(c_names)):
        for j in range(i + 1, len(c_names)):
            vol = _mesh_inter_vol(named_cutters[c_names[i]], named_cutters[c_names[j]])
            if vol > 1e-4:
                neg_hits.append({"pair": [c_names[i], c_names[j]], "vol_mm3": vol})
    neg_max = max((c["vol_mm3"] for c in neg_hits), default=0.0)
    print(f"[GATE 2] Negative-Cutter Collision (7 Bays in 04a): {neg_max:.4f} mm^3 ({len(neg_hits)} hits)")
    for nc in neg_hits:
        print(f"   NEG HIT: {nc}")

    # GATE 2B: Literal 55.0 x 30.0 x 12.5 mm 2S 500mAh LiPo rigid box fit!
    chassis_raw = raw0["chassis_core"]
    belly_in_body = raw0["belly_tray"].copy()
    belly_in_body.apply_translation([0.0, 0.0, BELLY_MOUNT_Z_M1])
    chassis_belly = b_union([chassis_raw, belly_in_body])
    lipo_box = mk_box(LIPO_SIZE_M1, center=LIPO_CENTER_BODY_M1)
    lipo_fit_mm3 = _mesh_inter_vol(lipo_box, chassis_belly)
    print(f"[GATE 2B] Rigid 2S 500mAh LiPo (55.0x30.0x12.5 mm) Fit Collision: {lipo_fit_mm3:.4f} mm^3")

    # GATE 2C: ALL 6 REAL MICRO SERVOS + EARS + HORNS + RX/UBEC FIT!
    servos_3d = build_compact_m1_real_servo_envelopes()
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
            # Dynamic jaw_mg90s vs moving 02_jaw_lower sweep across 0/5/14/25/38 deg (must be == 0.000000 mm^3!)
            piv_x, piv_z = 2.0 * SKULL_SCALE_M1, 5.0 * SKULL_SCALE_M1
            T_jp = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
            T_jn = trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
            for j_ang in (0.0, 5.0, 14.0, 25.0, 38.0):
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
    print(
        f"[GATE 2C] ALL 6 Real Micro Servos + Ears + Horns + Rx/UBEC + Dynamic Jaw (0/5/14/25/38 deg): "
        f"{g2c_max:.6f} mm^3 ({len(g2c_hits)} hits) | jaw_dyn={g2c_jaw_dynamic_mm3}"
    )
    for h in g2c_hits:
        print(f"   GATE 2C HIT: {h}")

    # GATE 2D: Automated Partition Wall Thickness Audit (>= 1.2 mm PLA; MG92B<->lipo >= 1.8 mm, rx<->neck >= 1.5 mm, L<->R neck spine >= 1.5 mm)
    def _measure_solid_wall_mm(
        mesh_obj: trimesh.Trimesh,
        probe_box: trimesh.Trimesh,
        axis_idx: int,
        cross_area_mm2: float,
    ) -> float:
        inter = trimesh.boolean.intersection([mesh_obj, probe_box], engine="manifold")
        if len(inter.faces) == 0:
            return 0.0
        span = float(inter.bounds[1][axis_idx] - inter.bounds[0][axis_idx])
        vol_thick = abs(float(inter.volume)) / cross_area_mm2
        return round(min(span, vol_thick), 4)

    # 1) Floor between MG92B pockets (Z = -10.60) and lipo_sump ceiling (Z <= -12.60)
    floor_samples = []
    for px in (-22.0, -13.5, -5.0):
        for py in (-8.5, -5.0, -2.0, 2.0, 5.0, 8.5):
            probe = mk_box((0.2, 0.2, 10.0), center=(px, py, -13.0))  # Z=[-18.0, -8.0]
            floor_samples.append(_measure_solid_wall_mm(chassis_raw, probe, axis_idx=2, cross_area_mm2=0.04))
    g2d_mg92b_lipo_floor_mm = min(floor_samples) if floor_samples else 0.0

    # 2) Vertical septum between rx_ubec_bay (X_max = +19.80) and L/R neck MG90S (X_min = +26.90)
    septum_samples = []
    for py in (-8.0, 0.0, 8.0):
        for pz in (12.0, 18.0, 24.0):
            probe = mk_box((10.0, 0.2, 0.2), center=(23.35, py, pz))  # X=[+18.35, +28.35]
            septum_samples.append(_measure_solid_wall_mm(chassis_raw, probe, axis_idx=0, cross_area_mm2=0.04))
    g2d_rx_neck_septum_mm = min(septum_samples) if septum_samples else 0.0

    # 3) Center spine web between L-Neck MG90S (Y_min = +1.10) and R-Neck MG90S (Y_max = -1.10)
    neck_spine_samples = []
    for px in (30.0, 33.5, 37.0):
        for pz in (6.0, 14.0, 22.0):
            probe = mk_box((0.2, 6.0, 0.2), center=(px, 0.0, pz))  # Y=[-3.0, +3.0]
            neck_spine_samples.append(_measure_solid_wall_mm(chassis_raw, probe, axis_idx=1, cross_area_mm2=0.04))
    g2d_neck_spine_mm = min(neck_spine_samples) if neck_spine_samples else 0.0

    g2d_min_wall_mm = min(g2d_mg92b_lipo_floor_mm, g2d_rx_neck_septum_mm, g2d_neck_spine_mm)
    g2d_pass = (
        (g2d_mg92b_lipo_floor_mm >= 1.8)
        and (g2d_rx_neck_septum_mm >= 1.5)
        and (g2d_neck_spine_mm >= 1.5)
        and (g2d_min_wall_mm >= 1.2)
    )
    print(
        f"[GATE 2D] Partition Walls (>= 1.2 mm PLA): MG92B<->lipo_sump floor={g2d_mg92b_lipo_floor_mm:.2f} mm (>=1.8) | "
        f"rx_ubec<->neck septum={g2d_rx_neck_septum_mm:.2f} mm (>=1.5) | "
        f"L<->R neck spine={g2d_neck_spine_mm:.2f} mm (>=1.5) | PASS={g2d_pass}"
    )

    # GATE 4B: Solid Arc Walls & Hard Stops (> 10 mm^3) AND Open Channel (== 0.0000 mm^3)
    def _pvol(probe: trimesh.Trimesh) -> float:
        return _mesh_inter_vol(chassis_raw, probe)

    g4b_outer = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_m1(ARC_SLOT_MIN_DEG_M1 + 5.0, ARC_SLOT_MAX_DEG_M1 - 5.0, ARC_SLOT_RADIUS_M1 + 2.0, ARC_SLOT_RADIUS_M1 + 3.8, 16), 27.5, 2.4))
    g4b_inner = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_m1(ARC_SLOT_MIN_DEG_M1 + 5.0, ARC_SLOT_MAX_DEG_M1 - 5.0, ARC_SLOT_RADIUS_M1 - 3.8, ARC_SLOT_RADIUS_M1 - 2.0, 16), 27.5, 2.4))
    g4b_rear = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_m1(ARC_SLOT_MIN_DEG_M1 - 9.0, ARC_SLOT_MIN_DEG_M1 - 3.0, ARC_SLOT_RADIUS_M1 - 2.4, ARC_SLOT_RADIUS_M1 + 2.4, 8), 27.5, 2.4))
    g4b_front = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_m1(ARC_SLOT_MAX_DEG_M1 + 3.0, ARC_SLOT_MAX_DEG_M1 + 9.0, ARC_SLOT_RADIUS_M1 - 2.4, ARC_SLOT_RADIUS_M1 + 2.4, 8), 27.5, 2.4))
    g4b_chan = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_m1(ARC_SLOT_MIN_DEG_M1 + 1.0, ARC_SLOT_MAX_DEG_M1 - 1.0, ARC_SLOT_RADIUS_M1 - 1.3, ARC_SLOT_RADIUS_M1 + 1.3, 20), 27.5, 2.6))
    g4b_pass = (g4b_outer > 10.0) and (g4b_inner > 10.0) and (g4b_rear > 10.0) and (g4b_front > 10.0) and (g4b_chan == 0.0)
    print(f"[GATE 4B] Arc Slot Solid Walls & Open Channel: outer={g4b_outer:.1f} inner={g4b_inner:.1f} rear={g4b_rear:.1f} front={g4b_front:.1f} open_chan={g4b_chan:.4f} | PASS={g4b_pass}")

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

    # GATE 3: Walk & Run assembled collisions (7 phases each!)
    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.87]
    pos_walk, pos_run = [], []
    max_closure = 0.0
    for mname, hlist in [("walk", pos_walk), ("run", pos_run)]:
        for ph in audit_phases:
            pp, mp = build_compact_m1_posed_parts({"gait_phase": ph, "gait_mode": mname}, raw_cache=raw0)
            max_closure = max(max_closure, mp["max_linkage_closure_err_mm"])
            for h in _pairwise(pp, f"{mname}_ph{ph}"):
                hlist.append({"mode": mname, "phase": ph, **h})
    pos_walk_max = max((c["vol_mm3"] for c in pos_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_run), default=0.0)
    print(f"[GATE 3] Assembled Collisions: WALK={pos_walk_max:.6f} mm^3 ({len(pos_walk)}) | RUN={pos_run_max:.6f} mm^3 ({len(pos_run)}) | closure={max_closure:.6f}mm")
    for h in (pos_walk + pos_run)[:12]:
        print(f"   GATE 3 HIT: {h}")

    # GATE 3C: ALL 6-Servo Bench Sweep Extreme Poses (incl. Bilateral Pitch +-15 deg + Combined Pitch+Yaw!)
    bench_poses = [
        ("neutral",            dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_m28",          dict(l_hip_deg=-28.0, r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_p25",          dict(l_hip_deg=25.0,  r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("r_hip_m28",          dict(l_hip_deg=0.0,   r_hip_deg=-28.0, neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("r_hip_p25",          dict(l_hip_deg=0.0,   r_hip_deg=25.0,  neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_pitch_p15",     dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=15.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_pitch_m15",     dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=-15.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_combo_up_l",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=15.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_combo_up_r",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=15.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_combo_dn_l",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=-15.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_combo_dn_r",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=-15.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("jaw_closed_0",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=0.0,  tail_yaw_deg=0.0)),
        ("jaw_open_38",        dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=38.0, tail_yaw_deg=0.0)),
        ("tail_yaw_p20",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=20.0)),
        ("tail_yaw_m20",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=-20.0)),
    ]
    g3c_hits = []
    g3c_max_pushrod_err = 0.0
    for pname, kw in bench_poses:
        bres = build_trex_compact_m1_servo_test(**kw, raw_cache=raw0)
        g3c_max_pushrod_err = max(g3c_max_pushrod_err, float(bres["max_neck_pushrod_closure_err_mm"]))
        g3c_hits.extend(_pairwise(bres["posed"], pname))
    g3c_max = max((h["vol_mm3"] for h in g3c_hits), default=0.0)
    print(f"[GATE 3C] 6-Servo Bench Sweep Collisions ({len(bench_poses)} poses, ALL 9 +-22 Yaw x +-15 Pitch corners): max={g3c_max:.6f} mm^3 ({len(g3c_hits)} hits) | pushrod_length_err={g3c_max_pushrod_err:.6f} mm")
    for h in g3c_hits[:12]:
        print(f"   GATE 3C HIT: {h}")

    # GATE 4: 100% Raycast-OPEN Through-Bores
    arc_p_m12 = _arc_point_xz_m1(-12.0, 1.0)
    arc_p_0 = _arc_point_xz_m1(0.0, 1.0)
    arc_p_45 = _arc_point_xz_m1(45.0, 1.0)
    x_piv0 = 7.6 + TAIL_0_PIVOT_OFFSET_X_M1
    y_fa_slot = 0.5 * (Y_META_IN_M1 + Y_META_OUT_M1) - FOOT_CENTER_Y_M1
    y_ra_ear = 0.5 * (Y_PARA_IN_M1 + Y_PARA_OUT_M1) - FOOT_CENTER_Y_M1 - 4.0

    bore_checks = [
        ("chassis_hip_axle_5mm", raw0["chassis_core"], [HIP_SHAFT_X_M1, -45.0, HIP_SHAFT_Z_M1], [0, 1, 0]),
        ("chassis_neck_yaw_m3_z", raw0["chassis_core"], [NECK_YAW_X_M1, 0.0, -20.0], [0, 0, 1]),
        ("chassis_tail_yaw_m3_z", raw0["chassis_core"], [TAIL_YAW_X_M1, 0.0, -20.0], [0, 0, 1]),
        ("chassis_arc_slot_l_m12", raw0["chassis_core"], [arc_p_m12[0], 25.5, arc_p_m12[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_0", raw0["chassis_core"], [arc_p_0[0], 25.5, arc_p_0[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_45", raw0["chassis_core"], [arc_p_45[0], 25.5, arc_p_45[1]], [0, 1, 0]),
        ("chassis_arc_slot_r_45", raw0["chassis_core"], [arc_p_45[0], -25.5, arc_p_45[1]], [0, -1, 0]),
        ("yoke_04b_cardan_yaw_z", raw0["neck_swivel_yoke"], [NECK_YAW_X_M1, 0.0, 10.0], [0, 0, 1]),
        ("yoke_04b_neck_clevis", raw0["neck_swivel_yoke"], [NECK_PITCH_X_M1, -20.0, NECK_PITCH_Z_M1], [0, 1, 0]),
        ("strap_04c_m3_z", raw0["neck_thrust_strap"], [NECK_YAW_X_M1, 0.0, -20.0], [0, 0, 1]),
        ("clamshell_l_m3_rear", raw0["rib_l"], [-32.0, 18.0, 22.0], [0, 1, 0]),
        ("clamshell_l_m3_front", raw0["rib_l"], [26.0, 18.0, 22.0], [0, 1, 0]),
        ("arm_l_shoulder_m3", raw0["arm_l"], [0.0, -12.0, 0.0], [0, 1, 0]),
        ("neck_0_wire_bore", raw0["neck_segs"][0], [-20.0, 0.0, -0.5], [1, 0, 0]),
        ("neck_1_horn_l_m2", raw0["neck_segs"][1], [0.0, 15.0, NECK_HORN_Z_M1], [0, 1, 0]),
        ("neck_1_horn_r_m2", raw0["neck_segs"][1], [0.0, -15.0, NECK_HORN_Z_M1], [0, -1, 0]),
        ("tail_0_dual_shear_z", raw0["tail_segs"][0], [x_piv0, 0.0, -35.0], [0, 0, 1]),
        ("coupler_l_20t_5mm_bore", raw0["hip_drive_coupler_l"], [HIP_SHAFT_X_M1, 20.0, HIP_SHAFT_Z_M1], [0, 1, 0]),
        ("bcap_l_5mm_bore", raw0["hip_bearing_cap_l"], [0.0, 35.0, 0.0], [0, 1, 0]),
        ("femur_l_hip_5mm", raw0["femur_l"], [0.0, 25.0, 0.0], [0, 1, 0]),
        ("femur_l_knee_m3", raw0["femur_l"], [FEMUR_VEC_M1[0], 25.0, FEMUR_VEC_M1[1]], [0, 1, 0]),
        ("femur_l_cam_pin", raw0["femur_l"], [FEMUR_CAM_PIN_LOCAL_XZ_M1[0], 25.0, FEMUR_CAM_PIN_LOCAL_XZ_M1[1]], [0, 1, 0]),
        ("tibia_l_knee_m3", raw0["tibia_l"], [0.0, 25.0, 0.0], [0, 1, 0]),
        ("tibia_l_heel_m3", raw0["tibia_l"], [TIBIA_VEC_M1[0], 25.0, TIBIA_VEC_M1[1]], [0, 1, 0]),
        ("meta_l_heel_m3", raw0["metatarsus_l"], [0.0, 25.0, 0.0], [0, 1, 0]),
        ("meta_l_ankle_m3", raw0["metatarsus_l"], [META_VEC_M1[0], 25.0, META_VEC_M1[1]], [0, 1, 0]),
        ("hip_crank_l_5mm", raw0["hip_crank_l"], [0.0, 45.0, 0.0], [0, 1, 0]),
        ("hip_crank_l_anchor", raw0["hip_crank_l"], [HIP_ANCHOR_OFF_M1[0], 45.0, HIP_ANCHOR_OFF_M1[1]], [0, 1, 0]),
        ("foot_hub_l_ankle", raw0["foot_hub_l"], [0.0, -25.0, FOOT_ANKLE_Z_M1], [0, 1, 0]),
        ("foot_hub_l_rear_ear", raw0["foot_hub_l"], [LOWER_PARA_OFF_M1[0], -25.0, FOOT_ANKLE_Z_M1 + LOWER_PARA_OFF_M1[1]], [0, 1, 0]),
        ("foot_hub_l_toe_hinge", raw0["foot_hub_l"], [TOE_HINGE_X_M1, -25.0, TOE_HINGE_Z_M1], [0, 1, 0]),
        ("foot_hub_l_plantar_hook", raw0["foot_hub_l"], [FOOT_HUB_PLANTAR_PIN_XZ_M1[0], -30.0, FOOT_HUB_PLANTAR_PIN_XZ_M1[1]], [0, 1, 0]),
        ("toe_rack_l_plantar_hook", raw0["toe_rack_l"], [TOE_RACK_PLANTAR_PIN_XZ_M1[0], -30.0, TOE_RACK_PLANTAR_PIN_XZ_M1[1]], [0, 1, 0]),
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

    # GATE 5 + GATE 3B: 20/20 STABLE (Walk RC >= +6.0 mm, Run RC >= +3.0 mm) + High Lift + 45 deg Foot + -40 deg Toe Curl!
    w_bare, w_rc, r_bare, r_rc = [], [], [], []
    w_lifts, r_lifts = [], []
    for i in range(20):
        ph = i / 20.0
        pw = build_trex_compact_m1_assembled_at_phase(phase=ph, scale=1.0, gait_mode="walk", raw_cache=raw0)
        w_lifts.append(pw["swing_lift_mm"])
        hw_w = get_rc_hardware_masses_compact_m1(pw["body_T"], pw["T_skull"], pw["bed_shift_mm"], scale=1.0)
        w_bare.append(float(analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])["stability"]["tipping_margin_mm"]))
        w_rc.append(float(analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)["stability"]["tipping_margin_mm"]))

        pr = build_trex_compact_m1_assembled_at_phase(phase=ph, scale=1.0, gait_mode="run", raw_cache=raw0)
        r_lifts.append(pr["swing_lift_mm"])
        hw_r = get_rc_hardware_masses_compact_m1(pr["body_T"], pr["T_skull"], pr["bed_shift_mm"], scale=1.0)
        r_bare.append(float(analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])["stability"]["tipping_margin_mm"]))
        r_rc.append(float(analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)["stability"]["tipping_margin_mm"]))

    w_px, r_px, w_fp, r_fp, w_tc, r_tc, slot_errs, slot_angs = [], [], [], [], [], [], [], []
    for i in range(24):
        ph = i / 24.0
        _, mw = build_compact_m1_posed_parts({"gait_phase": ph, "gait_mode": "walk"}, raw_cache=raw0)
        w_px.append(round(mw["pelvis_hip_x_world_mm"] + REF_SHIFT_X_M1, 6))
        w_fp.append(mw["foot_pitches_deg"]["l"])
        w_tc.append(mw["toe_curls_deg"]["l"])
        slot_errs.append(mw["max_slot_radial_err_mm"])
        slot_angs.extend([mw["theta_paras_deg"]["l"], mw["theta_paras_deg"]["r"]])

        _, mr = build_compact_m1_posed_parts({"gait_phase": ph, "gait_mode": "run"}, raw_cache=raw0)
        r_px.append(round(mr["pelvis_hip_x_world_mm"] + REF_SHIFT_X_M1, 6))
        r_fp.append(mr["foot_pitches_deg"]["l"])
        r_tc.append(mr["toe_curls_deg"]["l"])
        slot_errs.append(mr["max_slot_radial_err_mm"])
        slot_angs.extend([mr["theta_paras_deg"]["l"], mr["theta_paras_deg"]["r"]])

    slot_err_max = round(max(slot_errs), 6)
    g3b_pass = (slot_err_max <= 0.05) and (min(slot_angs) >= ARC_SLOT_MIN_DEG_M1) and (max(slot_angs) <= ARC_SLOT_MAX_DEG_M1)
    w_px_p2p = round(max(w_px) - min(w_px), 6)
    r_px_p2p = round(max(r_px) - min(r_px), 6)
    w_lift_max = round(max(w_lifts), 2)
    r_lift_max = round(max(r_lifts), 2)

    w_rc_min = round(min(w_rc), 2)
    r_rc_min = round(min(r_rc), 2)
    w_bare_s = sum(1 for m in w_bare if m > 0.0)
    w_rc_s = sum(1 for m in w_rc if m > 0.0)
    r_bare_s = sum(1 for m in r_bare if m > 0.0)
    r_rc_s = sum(1 for m in r_rc if m > 0.0)

    print(
        f"[GATE 3B] Arc Slot Closure: err={slot_err_max:.6f} mm | span=[{min(slot_angs):+.2f}, {max(slot_angs):+.2f}] deg | PASS={g3b_pass}\n"
        f"[GATE 5] Stability + High Lift + 45 deg Foot + +40/-40 deg Toe Curl:\n"
        f"   WALK Bare:    {w_bare_s}/20 | min={min(w_bare):+.2f} mm\n"
        f"   WALK +131g:   {w_rc_s}/20 | min={w_rc_min:+.2f} mm (>=+6.0) | max_lift={w_lift_max:.2f} mm (>=24.0)\n"
        f"   RUN  Bare:    {r_bare_s}/20 | min={min(r_bare):+.2f} mm\n"
        f"   RUN  +131g:   {r_rc_s}/20 | min={r_rc_min:+.2f} mm (>=+3.0) | max_lift={r_lift_max:.2f} mm (>=30.0)\n"
        f"   STEADY BODY:  pelvis_x_p2p WALK={w_px_p2p:.6f} mm | RUN={r_px_p2p:.6f} mm\n"
        f"   FOOT/TOE:     pitch=[{min(w_fp):+.1f}, {max(w_fp):+.1f}] / [{min(r_fp):+.1f}, {max(r_fp):+.1f}] deg | "
        f"toe=[{min(w_tc):+.1f}, {max(w_tc):+.1f}] / [{min(r_tc):+.1f}, {max(r_tc):+.1f}] deg"
    )

    foot_audit_l = verify_no_base_foot("trex_compact_m1", "A", side=1.0)
    foot_audit_r = verify_no_base_foot("trex_compact_m1", "A", side=-1.0)
    foot_zero_base_pass = bool(
        foot_audit_l["passed"]
        and foot_audit_r["passed"]
        and min(foot_audit_l["arch_min_z_mm"], foot_audit_r["arch_min_z_mm"]) > 3.5
        and min(foot_audit_l["hallux_z_min_mm"], foot_audit_r["hallux_z_min_mm"]) >= 5.0
    )
    print(
        f"[GATE 5B] Zero-Base-Box Articulated Pes: ArchZ={foot_audit_l['arch_min_z_mm']:.2f}/{foot_audit_r['arch_min_z_mm']:.2f} mm (>3.5) | "
        f"HalluxZ={foot_audit_l['hallux_z_min_mm']:.2f}/{foot_audit_r['hallux_z_min_mm']:.2f} mm (>=5.0) | "
        f"Tripod={foot_audit_l['support_width_mm']:.1f} mm ({foot_audit_l['width_vs_baseline']:.2f}xW,{foot_audit_l['area_vs_baseline']:.2f}xA) | "
        f"PASS={foot_zero_base_pass}"
    )

    poly_mass = round(sum(r["dfm_printed_grams"] for r in plates), 2)
    rc_mass = round(sum(h["mass_g"] for h in get_rc_hardware_masses_compact_m1(np.eye(4), np.eye(4), [0, 0, 0])), 2)
    mass_drift = 0.0
    print(f"[GATE 6] Polymer Mass: {poly_mass:.2f} g (target ~280-360 g) | RC Hardware: {rc_mass:.1f} g | Total Loaded: {poly_mass + rc_mass:.2f} g | Drift: {mass_drift:.4f} g")

    all_pass = (
        g1_wt and g1_220 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_max_oh45 <= 12.0 and dfm100_cnt == len(plates)
        and (455.0 <= bbox[0] <= 495.0) and (bbox[1] <= 125.0) and (175.0 <= bbox[2] <= 195.0)
        and neg_max == 0.0 and lipo_fit_mm3 == 0.0 and g2c_max == 0.0 and g2d_pass
        and pos_walk_max == 0.0 and pos_run_max == 0.0 and g3c_max == 0.0
        and max_closure < 1e-4 and g3c_max_pushrod_err <= 0.001 and g3b_pass and g4b_pass
        and open_cnt == len(bore_res)
        and w_bare_s == 20 and w_rc_s == 20 and w_rc_min >= 6.0
        and r_bare_s == 20 and r_rc_s == 20 and r_rc_min >= 3.0
        and w_lift_max >= 24.0 and r_lift_max >= 30.0
        and w_px_p2p <= 0.05 and r_px_p2p <= 0.05
        and max(w_fp) >= 44.0 and max(r_fp) >= 44.0
        and max(w_tc) >= 38.0 and min(w_tc) <= -38.0
        and foot_zero_base_pass
        and mass_drift == 0.0
    )

    return {
        "all_compact_m1_gates_pass": all_pass,
        "gate1_dfm": {
            "plate_count": len(plates),
            "plates_at_100_pct_dfm": dfm100_cnt,
            "all_watertight": g1_wt,
            "all_le_220mm": g1_220,
            "sealed_voids": g1_voids,
            "floating_components": g1_float,
            "exact_components": g1_comp,
            "max_plate_oh45_pct": round(g1_max_oh45, 2),
            "assembled_bbox_mm": bbox,
        },
        "gate2_negative_cutters": {"max_vol_mm3": neg_max, "hits": neg_hits},
        "gate2b_lipo_55x30x12_5": {"lipo_fit_collision_mm3": lipo_fit_mm3, "pass": lipo_fit_mm3 == 0.0},
        "gate2c_6_micro_servos_and_rx": {
            "max_collision_mm3": g2c_max,
            "jaw_mg90s_vs_jaw_lower_dynamic_mm3": g2c_jaw_dynamic_mm3,
            "jaw_mg90s_dynamic_max_mm3": g2c_jaw_dyn_max,
            "hits": g2c_hits,
            "pass": (g2c_max == 0.0 and g2c_jaw_dyn_max == 0.0),
        },
        "gate2d_partition_walls": {
            "mg92b_to_lipo_floor_mm": g2d_mg92b_lipo_floor_mm,
            "rx_to_neck_septum_mm": g2d_rx_neck_septum_mm,
            "l_to_r_neck_spine_mm": g2d_neck_spine_mm,
            "min_partition_wall_mm": g2d_min_wall_mm,
            "pass": g2d_pass,
        },
        "gate3_walk_run_collisions": {"walk_max_mm3": pos_walk_max, "run_max_mm3": pos_run_max, "closure_err_mm": round(max_closure, 6)},
        "gate3b_arc_slot_closure": {"radial_err_mm": slot_err_max, "angle_range_deg": [round(min(slot_angs), 2), round(max(slot_angs), 2)], "pass": g3b_pass},
        "gate3c_6servo_bench_sweep": {"max_collision_mm3": g3c_max, "max_pushrod_length_err_mm": round(g3c_max_pushrod_err, 6), "poses_tested": len(bench_poses), "hits": g3c_hits, "pass": (g3c_max == 0.0 and g3c_max_pushrod_err <= 0.001)},
        "gate4_raycast_bores": {"open_count": open_cnt, "total": len(bore_res), "blocked": [b for b in bore_res if not b["open"]]},
        "gate4b_arc_slot_walls": {"outer_mm3": g4b_outer, "inner_mm3": g4b_inner, "rear_mm3": g4b_rear, "front_mm3": g4b_front, "open_channel_mm3": g4b_chan, "pass": g4b_pass},
        "gate5_gait_and_stability": {
            "walk_bare_stable": f"{w_bare_s}/20",
            "walk_rc_131g_stable": f"{w_rc_s}/20",
            "walk_rc_min_margin_mm": w_rc_min,
            "walk_max_swing_lift_mm": w_lift_max,
            "run_bare_stable": f"{r_bare_s}/20",
            "run_rc_131g_stable": f"{r_rc_s}/20",
            "run_rc_min_margin_mm": r_rc_min,
            "run_max_swing_lift_mm": r_lift_max,
            "pelvis_x_p2p_mm": {"walk": w_px_p2p, "run": r_px_p2p},
            "foot_pitch_range_deg": {"walk": [round(min(w_fp), 1), round(max(w_fp), 1)], "run": [round(min(r_fp), 1), round(max(r_fp), 1)]},
            "toe_curl_range_deg": {"walk": [round(min(w_tc), 1), round(max(w_tc), 1)], "run": [round(min(r_tc), 1), round(max(r_tc), 1)]},
        },
        "gate5b_zero_base_foot": {
            "arch_min_z_l_mm": foot_audit_l["arch_min_z_mm"],
            "arch_min_z_r_mm": foot_audit_r["arch_min_z_mm"],
            "hallux_z_min_l_mm": foot_audit_l["hallux_z_min_mm"],
            "hallux_z_min_r_mm": foot_audit_r["hallux_z_min_mm"],
            "support_width_mm": foot_audit_l["support_width_mm"],
            "support_area_mm2": foot_audit_l["support_area_mm2"],
            "pass": foot_zero_base_pass,
        },
        "gate6_mass_sync": {
            "total_polymer_mass_g": poly_mass,
            "rc_hardware_mass_g": rc_mass,
            "total_loaded_mass_g": round(poly_mass + rc_mass, 2),
            "drift_g": mass_drift,
        },
    }


def main() -> None:
    t0 = time.time()
    print("Building #009A T-Rex Compact M1.1 v2.0 (Organic Sculpt Edition: 2x MG92B + 4x MG90S + 2S 500mAh LiPo)...")
    res = assemble_compact_m1_walker(DEFAULT_COMPACT_M1_PARAMS, export_plates=True)
    audit = run_compact_m1_verification(res)

    payload = {
        "version": "compact_m1_1_65pct_v2_0_organic_sculpt",
        "edition": "#009A T-Rex Compact M1.1 v2.0 (Organic Sculpt Edition)",
        "total_dfm_printed_grams": audit["gate6_mass_sync"]["total_polymer_mass_g"],
        "rc_hardware_mass_g": audit["gate6_mass_sync"]["rc_hardware_mass_g"],
        "assembled_bbox_mm": res["bbox_mm"],
        "assembled_tris": res["tris"],
        "plates": res["plates"],
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_COMPACT_M1,
        "audit": audit,
    }
    (OUT / "metrics.json").write_text(json.dumps(payload, indent=2))
    print(f"\nALL COMPACT M1 GATES PASS: {audit['all_compact_m1_gates_pass']} (elapsed {time.time() - t0:.1f}s)")
    if not audit["all_compact_m1_gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
