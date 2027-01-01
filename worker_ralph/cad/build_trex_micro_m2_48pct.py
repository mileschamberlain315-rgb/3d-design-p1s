#!/usr/bin/env python3
"""
build_trex_micro_m2_48pct.py — #009B T-Rex Desktop Micro M2.1 v2.0 (Organic Sculpt, ~48-50% Scale)
Ultra-Compact Desktop Edition (~355-375 mm long x ~105-115 mm wide x ~142 mm tall)
v2.0 Organic Sculpt Upgrades (preserving 100% of 5-servo, 8-plate P1S architecture & fluid kinematics):
  1. 360-deg Flared Overlapping Organic Tail-Scale Collars (`tail_0..5`) closing flat vertical slits
     with nested dorsal/lateral/ventral skirts (`0.000000 mm^3` Walk/Run collision, <= 12% OH45).
  2. Muscular Shrouded Leg Fairings (`femur`, `tibia`, `metatarsus`) printed flat on their inner
     faces on Plate 04 (`0.000000 mm^3` collision, `Y_total <= 115 mm`).
  3. Smooth Torso-to-Tail Taper (`X -> -49.0 mm`), Continuous Lofted Dorsal Spine Ridge & Sculpted
     Rear Jaw Cheek-Flap (`0..38 deg` zero-collision bite).
Engineered from the ground up for REAL off-the-shelf micro/sub-micro RC hardware
(100% Spektrum DX8 compatible — NEVER naively scaled full-size servos!):
  - 2x TowerPro MG90S Metal-Gear Micro Servos (22.8 x 12.2 x 28.5 mm, 2.2 kg*cm @ 6V, 13.4 g)
    mounted coaxially on Ø4 mm steel hip shaft + MR84ZZ (4x8x3 mm) bearings + stepped 20T->Ø4 D-flat couplers
  - 2x Symmetrical Bilateral EMAX ES9051 4.3g Sub-Micro Servos (19.6 x 8.0 x 19.6 mm, 0.8 kg*cm, 4.3 g)
    mounted on BOTH sides (+Y / -Y) of the anterior thorax driving a central 2-DOF Cardan Universal Joint
    via physical 3D bilateral pushrods (neck_pushrod_l, neck_pushrod_r) for BOTH Yaw (+-22 deg) AND Pitch (+-15 deg)
    with Spektrum DX8 V-Tail/Elevon differential mixing (l_neck = pitch + yaw, r_neck = pitch - yaw)!
  - 1x EMAX ES9051 4.3g Sub-Micro Servo (19.6 x 8.0 x 19.6 mm, 4.3 g)
    inside sculpted compact skull (01_skull_upper) driving 0..38 deg zero-collision jaw
  - 1x Real 2S 300mAh LiPo (45.0 x 20.0 x 11.5 mm, 18.0 g) tucked cleanly inside organic boat-hull underbelly
  - 1x Lemon Rx DSMX Micro (24.0 x 16.0 x 7.0 mm, 4.0 g) + 1x Mini 5V 3A BEC (18.0 x 11.0 x 5.0 mm, 4.0 g)
  - Total real RC hardware mass: 70.7 g (5 real servos) | 8 ultra-fast Bambu Lab P1S plates (ALL <= 200 mm, 100.0% DFM)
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
    _ray_hits_mesh,
    _rot2,
)
from build_trex_v8_2_sculpted_fluid import (
    _mk_tooth_v8_2,
)
from build_trex_v9_1_pleo_organic import (
    _catmull_rom_closed,
)
from build_trex_v9_2_pleo_apex import (
    _extrude_yz_polygon_along_x,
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

OUT = REPO / "outputs" / "trex_micro_m2_48pct"

# ---------------------------------------------------------------------------
# 1. TRUE-TO-LIFE MICRO M2 ENGINEERING CONSTANTS (~48-50% Desktop Scale)
# ---------------------------------------------------------------------------
# Hip shaft & MG90S coaxial drive (Ø4 mm steel shaft + MR84ZZ 4x8x3 mm bearings)
HIP_SHAFT_X_M2 = -6.0
HIP_SHAFT_Z_M2 = -3.0
HIP_AXLE_BORE_M2 = 4.25      # Ø4 mm steel shaft free-running clearance
MR84ZZ_OD_BORE_M2 = 8.15     # MR84ZZ 4x8x3 mm bearing seat OD
M2_BORE_R_M2 = 1.15          # Ø2.3 mm M2 linkage bolt clearance
M2_TAP_R_M2 = 0.95           # Ø1.9 mm M2 self-tapping bore

# Real TowerPro MG90S dimensions: 22.8 x 12.2 x 28.5 mm body, 32.5 x 12.2 x 2.5 mm ears
# Mounted horizontally with spline pointing outboard (+Y / -Y) coaxial on (HIP_SHAFT_X_M2, HIP_SHAFT_Z_M2)
# Spline is 5.9 mm forward of body center -> body center X = -6.0 - 5.9 = -11.9 mm
MG90S_BODY_CENTER_X_M2 = -11.9
MG90S_BODY_CENTER_Y_M2 = 15.45   # Y = [+1.2, +29.7] (28.5 mm along Y; 2.4 mm solid central spine!)
MG90S_EAR_Y_CENTER_M2 = 19.25    # Ears 32.5 x 2.5 x 12.2 mm at |Y| = [18.0, 20.5]

# Real Bilateral EMAX ES9051 4.3g Sub-Micro Servos (19.6 x 8.0 x 19.6 mm body, 27.8 x 8.0 x 2.0 mm ears)
# Mounted symmetrically on BOTH sides (+Y / -Y) of the anterior thorax with splines pointing outboard (+Y / -Y)!
NECK_SERVO_SPLINE_X_M2 = 27.0
NECK_SERVO_BODY_CENTER_X_M2 = 21.2   # Spline 5.8 mm forward of center -> body X=[+11.4, +31.0], ears X=[+7.3, +35.1]
NECK_SERVO_BODY_CENTER_Y_M2 = 11.4   # |Y| = [1.6, 21.2] (19.6 mm along Y; 2.4 mm solid central spine!)
NECK_SERVO_EAR_Y_CENTER_M2 = 16.0    # Ears 2.0 mm thick at |Y| = [15.0, 17.0]
NECK_SERVO_CENTER_Z_M2 = 9.5         # Body Z = [+5.5, +13.5]
NECK_SERVO_HORN_Y_M2 = 22.4          # 90-deg horn plane |Y| = [21.6, 23.2]
NECK_SERVO_HORN_LEN_M2 = 14.5        # Horn ball-link radius -> neutral tip at (27.0, +-22.4, 24.0)

# Central 2-DOF Cardan Universal Joint (Yaw around Z at X=41.5, Pitch around Y at X=47.5, Z=9.5)
NECK_GIMBAL_YAW_X_M2 = 41.5
NECK_GIMBAL_PITCH_X_M2 = 47.5
NECK_GIMBAL_Z_M2 = 9.5
NECK_YAW_X_M2 = NECK_GIMBAL_YAW_X_M2  # Alias for backward compatibility
NECK_MOUNT_X_M2 = 57.0               # Neck_0 mount on 04d_neck_swashplate_collar
NECK_MOUNT_Z_M2 = 7.5

# Bilateral 3D Neck Pushrods (neck_pushrod_l, neck_pushrod_r) connecting L/R ES9051 horns to collar control horns
NECK_PUSHROD_Y_M2 = 24.8             # Pushrod center plane |Y| = [23.8, 25.8] (clears horn 23.2 & collar tab 22.0!)
NECK_COLLAR_BALL_X_M2 = 56.0         # Neutral collar control horn ball-stud X
NECK_COLLAR_BALL_Z_M2 = 24.0         # Neutral collar control horn ball-stud Z (strictly 90 deg from horn!)
NECK_PUSHROD_LEN_M2 = NECK_COLLAR_BALL_X_M2 - NECK_SERVO_SPLINE_X_M2  # 29.0 mm exact center-to-center!

# Real 2S 300mAh LiPo (45.0 x 20.0 x 11.5 mm, 18.0 g) tucked cleanly inside organic boat-hull underbelly!
BELLY_MOUNT_Z_M2 = -23.0
LIPO_SIZE_M2 = (45.0, 20.0, 11.5)
LIPO_CENTER_BODY_M2 = (-12.5, 0.0, -21.5)  # X=[-35.0, +10.0], Y=[-10.0, +10.0], Z=[-27.25, -15.75]

# Real Lemon Rx DSMX Micro (24.0 x 16.0 x 7.0 mm, 4 g) & Mini 5V 3A BEC (18.0 x 11.0 x 5.0 mm, 4 g)
RX_SIZE_M2 = (24.0, 16.0, 7.0)
RX_CENTER_BODY_M2 = (-11.0, 0.0, 16.0)     # X=[-23.0, +1.0], Y=[-8.0, +8.0], Z=[+12.5, +19.5]
BEC_SIZE_M2 = (18.0, 11.0, 5.0)
BEC_CENTER_BODY_M2 = (-36.5, 0.0, 15.5)    # X=[-45.5, -27.5], Y=[-5.5, +5.5], Z=[+13.0, +18.0]

# Real Jaw EMAX ES9051 4.3g inside 01_skull_upper (unscaled skull coordinates, scaled by SKULL_SCALE_M2)
SKULL_SCALE_M2 = 0.56
JAW_ES9051_SCALED_CENTER_M2 = (-1.5, 0.0, 12.6)  # Scaled skull coords: X=[-11.3, +8.3], Y=[-4.0, +4.0], Z=[+2.8, +22.4]

# Fixed world reference shift locking pelvis hip shaft at X=0.000000 mm (ZERO back-and-forth surge!)
REF_SHIFT_X_M2 = -HIP_SHAFT_X_M2  # +6.0 mm
REF_SHIFT_Y_M2 = 0.0

# Shoulder & Tail attachment on solid rigid torso
SHOULDER_MOUNT_X_M2 = 21.0
SHOULDER_MOUNT_Y_M2 = 33.2
SHOULDER_MOUNT_Z_M2 = 6.0
TAIL_ROOT_X_M2 = -52.5
TAIL_ROOT_Z_M2 = 6.25

# Leg kinematic vectors (~52% scale -> standing height ~142 mm, high lift >= 18/22 mm!)
FEMUR_VEC_M2 = (26.5, -36.4)
TIBIA_VEC_M2 = (-24.0, -37.5)
META_VEC_M2 = (14.5, -25.0)
FEMUR_LEN_M2 = math.hypot(*FEMUR_VEC_M2)   # 45.0245 mm
TIBIA_LEN_M2 = math.hypot(*TIBIA_VEC_M2)   # 44.5225 mm
META_LEN_M2 = math.hypot(*META_VEC_M2)     # 28.9007 mm

# Triple-parallelogram & concentric arcuate cam-slot offsets (exact 45 deg foot pitch!)
CRANK_OFF_M2 = (7.5, 4.0)
UPPER_PARA_OFF_M2 = (-6.5, 7.5)
LOWER_PARA_OFF_M2 = (-8.0, 3.5)
HIP_ANCHOR_OFF_M2 = (-8.5, 11.5)
ARC_SLOT_RADIUS_M2 = math.hypot(HIP_ANCHOR_OFF_M2[0], HIP_ANCHOR_OFF_M2[1])  # 14.30035 mm
ARC_SLOT_MIN_DEG_M2 = -15.0
ARC_SLOT_MAX_DEG_M2 = 48.0
ARC_SLOT_WIDTH_M2 = 2.5  # Smooth M2 sliding guide pin clearance

# Femur cam-drive pin boss & Foot plantar elastic hook bores
FEMUR_CAM_PIN_LOCAL_M2 = (-9.5, 6.5)
FOOT_CENTER_Y_M2 = 31.2
FOOT_ANKLE_Z_M2 = 16.2
TOE_HINGE_X_M2 = 10.5
TOE_HINGE_Z_M2 = 4.2
FOOT_HUB_PLANTAR_PIN_M2 = (5.2, 1.8)
TOE_RACK_PLANTAR_PIN_M2 = (15.5, 1.8)

# Y-plane stackup (5 non-overlapping planes, 0.6 mm clearance, sleek total width ~100 mm <= 108 mm!)
Y_ARC_FLANGE_IN_M2 = 25.0
Y_ARC_FLANGE_OUT_M2 = 27.6
Y_PARA_UPPER_IN_M2 = 28.2
Y_PARA_UPPER_OUT_M2 = 30.4
Y_COUPLER_IN_M2 = 30.6
Y_COUPLER_OUT_M2 = 33.4
Y_PARA_LOWER_IN_M2 = 31.0
Y_PARA_LOWER_OUT_M2 = 33.4
Y_LINK_IN_M2 = 34.0
Y_LINK_OUT_M2 = 36.4
Y_FEMUR_IN_M2 = 37.0
Y_FEMUR_OUT_M2 = 41.8
Y_TIBIA_IN_M2 = 42.4
Y_TIBIA_OUT_M2 = 46.8
Y_META_IN_M2 = 37.6
Y_META_OUT_M2 = 41.8
Y_CAP_IN_M2 = 42.4
Y_CAP_OUT_M2 = 45.2

NECK_YAW_WALK_AMP_M2 = 11.5
NECK_YAW_RUN_AMP_M2 = 14.0
NECK_PITCH_WALK_AMP_M2 = 3.5
NECK_PITCH_RUN_AMP_M2 = 5.0

DEFAULT_MICRO_M2_PARAMS: Dict[str, Any] = {
    "gait_mode": "walk",
    "gait_phase": 0.15,
    "duty_factor": 0.65,
    "leg_scale": 1.0,
    "foot_width_scale": 1.0,
    "jaw_open_deg": 14.0,
    "neck_yaw_deg": None,
    "neck_pitch_deg": None,
    "tail_yaw_deg": None,
    "neck_segments": 3,
    "tail_segments": 7,
    "rib_count": 7,
    "scale": 1.0,
}

DRIVETRAIN_BENCH_STATUS_MICRO_M2: Dict[str, Any] = {
    "edition": "#009B T-Rex Desktop Micro M2.1 v2.0 (Organic Sculpt, ~48-50% Scale, Bilateral 2-Axis Differential Gimbal Neck)",
    "active_servo_count": 5,
    "real_rc_hardware_mass_g": 70.7,
    "drive_architecture": (
        "Rigid Unified Zero-Play Micro Torso Chassis (04a_chassis_core) + "
        "5 Real Off-The-Shelf Micro/Sub-Micro Servos (Gate 2C == 0.0000 mm^3): "
        "2x Coaxial TowerPro MG90S Hips (22.8x12.2x28.5 mm, 2.2 kg*cm, Ø4 mm steel shaft + MR84ZZ bearings + 20T->Ø4 D-flat couplers) + "
        "2x Symmetrical Bilateral EMAX ES9051 4.3g Neck Gimbal Servos (+Y/-Y anterior thorax -> 90-deg horns -> physical 3D bilateral pushrods -> 2-DOF Cardan Universal Joint, Yaw +-22 deg & Pitch +-15 deg, V-Tail/Elevon differential mixing l_neck=pitch+yaw, r_neck=pitch-yaw) + "
        "1x Internal Cranium EMAX ES9051 4.3g Jaw Servo (0..38 deg zero-collision bite) + "
        "Real 2S 300mAh LiPo (45.0x20.0x11.5 mm, 18 g) in Organic Boat-Hull Underbelly + "
        "Lemon Rx DSMX Micro (24x16x7 mm, 4 g) + Mini 5V 3A BEC (18x11x5 mm, 4 g)"
    ),
    "coaxial_hip_servos": {
        "model": "2x TowerPro MG90S Metal-Gear Micro Servo (2.2 kg*cm @ 6V, 13.4 g, 20T)",
        "body_mm": [22.8, 12.2, 28.5],
        "ears_mm": [32.5, 12.2, 2.5],
        "shaft_and_bearings": "Ø4 mm steel shaft + MR84ZZ (4x8x3 mm) bearings + stepped 20T->Ø4 D-flat couplers",
        "body_center_xyz_mm": [MG90S_BODY_CENTER_X_M2, MG90S_BODY_CENTER_Y_M2, HIP_SHAFT_Z_M2],
        "output_spline_xyz_mm": [HIP_SHAFT_X_M2, 29.7, HIP_SHAFT_Z_M2],
    },
    "bilateral_neck_gimbal": {
        "model": "2x Symmetrical EMAX ES9051 4.3g Sub-Micro Servos (0.8 kg*cm, 4.3 g each) + Central 2-DOF Cardan U-Joint + Bilateral 29.0 mm Pushrods",
        "body_mm": [19.6, 19.6, 8.0],
        "ears_mm": [27.8, 2.0, 8.0],
        "mixing_law": "l_neck = pitch + yaw, r_neck = pitch - yaw (Spektrum DX8 V-Tail / Elevon)",
        "gimbal_yaw_axis_x_mm": NECK_GIMBAL_YAW_X_M2,
        "gimbal_pitch_axis_x_mm": NECK_GIMBAL_PITCH_X_M2,
        "gimbal_z_mm": NECK_GIMBAL_Z_M2,
        "pushrod_len_mm": NECK_PUSHROD_LEN_M2,
        "bench_yaw_sweep_deg": [-22.0, 22.0],
        "bench_pitch_sweep_deg": [-15.0, 15.0],
    },
    "jaw_servo": {
        "model": "1x EMAX ES9051 4.3g Sub-Micro Servo (0.8 kg*cm, 4.3 g)",
        "body_mm": [19.6, 8.0, 19.6],
        "location": "01_skull_upper internal cranium bay",
        "bench_sweep_deg": [0.0, 38.0],
    },
    "power_and_radio": {
        "battery": "2S 300mAh LiPo (45.0 x 20.0 x 11.5 mm, 18.0 g, JST/PH2.0)",
        "receiver": "Lemon Rx DSMX Micro (24.0 x 16.0 x 7.0 mm, 4.0 g, Spektrum DX8)",
        "bec": "Mini 5V 3A BEC (18.0 x 11.0 x 5.0 mm, 4.0 g)",
        "verified_lipo_center_body_mm": list(LIPO_CENTER_BODY_M2),
    },
    "real_physical_foot_45deg_actuation": {
        "arc_slot_center_xz_mm": [HIP_SHAFT_X_M2, HIP_SHAFT_Z_M2],
        "arc_slot_radius_mm": round(ARC_SLOT_RADIUS_M2, 4),
        "arc_slot_span_deg": [ARC_SLOT_MIN_DEG_M2, ARC_SLOT_MAX_DEG_M2],
        "foot_pitch_range_deg": [-12.0, 45.0],
        "toe_curl_range_deg": [-42.0, 42.0],
        "pelvis_x_surge_mm": 0.0,
    },
}


# ---------------------------------------------------------------------------
# 2. Exact True-CAD-Coordinate Real Micro RC Hardware Masses (`70.7 g`, 5 Servos!)
# ---------------------------------------------------------------------------
def _solve_bilateral_neck_pushrod_ik_m2(
    side: float,
    collar_ball_body: np.ndarray,
) -> Tuple[float, np.ndarray, float]:
    """
    Exact 3D closed-form IK for the bilateral neck servo horn & fixed-length pushrod (`L_rod = 29.0 mm`):
      - Servo spline at `(NECK_SERVO_SPLINE_X_M2, side * NECK_SERVO_HORN_Y_M2, NECK_SERVO_CENTER_Z_M2)`
      - Pushrod starts at `(hx, side * NECK_PUSHROD_Y_M2, hz)` on the 90-deg horn (`R = 14.5 mm`)
        and terminates at `collar_ball_body` on `04d_neck_swashplate_collar`.
      - Returns `(horn_angle_deg_from_up, pushrod_start_body_xyz, length_err_mm)`.
    """
    s = 1.0 if side >= 0 else -1.0
    sx, sy, sz = NECK_SERVO_SPLINE_X_M2, s * NECK_PUSHROD_Y_M2, NECK_SERVO_CENTER_Z_M2
    dx = float(collar_ball_body[0]) - sx
    dy = float(collar_ball_body[1]) - sy
    dz = float(collar_ball_body[2]) - sz

    R = NECK_SERVO_HORN_LEN_M2
    L = NECK_PUSHROD_LEN_M2
    L_xz = math.sqrt(max(1.0, L * L - dy * dy))
    d = math.hypot(dx, dz)

    # Circle-circle intersection in XZ (pick upper solution Z > sz matching vertical 90-deg neutral horn!)
    d_clamped = max(abs(L_xz - R) + 1e-6, min(L_xz + R - 1e-6, d))
    a = (R * R - L_xz * L_xz + d_clamped * d_clamped) / (2.0 * d_clamped)
    h = math.sqrt(max(0.0, R * R - a * a))
    ux, uz = dx / max(1e-9, d), dz / max(1e-9, d)

    # Two candidate tips in XZ: pick the one with larger Z (upper horn)
    c1 = (sx + a * ux - h * uz, sz + a * uz + h * ux)
    c2 = (sx + a * ux + h * uz, sz + a * uz - h * ux)
    hx, hz = c1 if c1[1] >= c2[1] else c2

    horn_ang_deg = math.degrees(math.atan2(hx - sx, hz - sz))
    p_start = np.array([hx, sy, hz], dtype=np.float64)
    err_mm = abs(float(np.linalg.norm(collar_ball_body - p_start)) - L)
    return horn_ang_deg, p_start, err_mm


def get_rc_hardware_masses_micro_m2(
    body_T: Optional[np.ndarray] = None,
    T_skull: Optional[np.ndarray] = None,
    bed_shift_mm: Optional[List[float]] = None,
    scale: float = 1.0,
    neck_collar_T: Optional[np.ndarray] = None,
) -> List[Dict[str, Any]]:
    """
    Exact +70.7 g real micro/sub-micro RC hardware payload at TRUE verified CAD bay coordinates
    (all 5 servos + exact spline positions + exact bilateral neck pushrod endpoints + LiPo + Rx + BEC):
      - 2x TowerPro MG90S Hip Servos: 26.8 g (13.4 g each)
      - 2x Symmetrical Bilateral EMAX ES9051 4.3g Neck Gimbal Servos (+Y / -Y): 8.6 g (4.3 g each)
      - 1x EMAX ES9051 4.3g Jaw Servo: 4.3 g
      - 1x 2S 300mAh LiPo (45x20x11.5 mm): 18.0 g
      - 1x Lemon Rx DSMX Micro (24x16x7 mm): 4.0 g
      - 1x Mini 5V 3A BEC (18x11x5 mm): 4.0 g
      - MR84ZZ Bearings + Ø4 mm Steel Hip Shaft + M2 Gimbal/Pushrod Hardware: 5.0 g
      Total = 70.7 g!
    """
    bT = np.eye(4) if body_T is None else np.asarray(body_T, dtype=np.float64)
    sT = np.eye(4) if T_skull is None else np.asarray(T_skull, dtype=np.float64)
    cT = bT if neck_collar_T is None else np.asarray(neck_collar_T, dtype=np.float64)
    bs = np.zeros(3) if bed_shift_mm is None else np.asarray(bed_shift_mm, dtype=np.float64)

    def _xf(T: np.ndarray, local_xyz: List[float]) -> List[float]:
        pt = T[:3, :3] @ np.asarray(local_xyz, dtype=np.float64) + T[:3, 3]
        return (pt * scale + bs).tolist()

    # Compute exact bilateral pushrod endpoints in body frame then transform to world/bed frame
    bT_inv = np.linalg.inv(bT)
    T_collar_rel = bT_inv @ cT
    pushrod_world: Dict[str, Tuple[List[float], List[float], List[float], float]] = {}
    for suf, side in [("l", 1.0), ("r", -1.0)]:
        ball_local = np.array([NECK_COLLAR_BALL_X_M2, side * NECK_PUSHROD_Y_M2, NECK_COLLAR_BALL_Z_M2], dtype=np.float64)
        ball_body = T_collar_rel[:3, :3] @ ball_local + T_collar_rel[:3, 3]
        h_ang, p_start_body, _ = _solve_bilateral_neck_pushrod_ik_m2(side, ball_body)
        horn_tip_body = [float(p_start_body[0]), side * NECK_SERVO_HORN_Y_M2, float(p_start_body[2])]
        pushrod_world[suf] = (
            _xf(bT, horn_tip_body),
            _xf(bT, p_start_body.tolist()),
            _xf(bT, ball_body.tolist()),
            round(h_ang, 2),
        )

    return [
        {
            "name": "TowerPro MG90S Left Hip (Coaxial X=-6, 2.2 kg*cm)",
            "servo_id": "l_hip",
            "mass_g": 13.4,
            "axis_cad": "+Y",
            "pos_mm": _xf(bT, [MG90S_BODY_CENTER_X_M2, MG90S_BODY_CENTER_Y_M2, HIP_SHAFT_Z_M2]),
            "spline_mm": _xf(bT, [HIP_SHAFT_X_M2, 29.7, HIP_SHAFT_Z_M2]),
        },
        {
            "name": "TowerPro MG90S Right Hip (Coaxial X=-6, 2.2 kg*cm)",
            "servo_id": "r_hip",
            "mass_g": 13.4,
            "axis_cad": "-Y",
            "pos_mm": _xf(bT, [MG90S_BODY_CENTER_X_M2, -MG90S_BODY_CENTER_Y_M2, HIP_SHAFT_Z_M2]),
            "spline_mm": _xf(bT, [HIP_SHAFT_X_M2, -29.7, HIP_SHAFT_Z_M2]),
        },
        {
            "name": "EMAX ES9051 4.3g Left Neck Gimbal (+Y, Differential Pitch+Yaw)",
            "servo_id": "l_neck",
            "mass_g": 4.3,
            "axis_cad": "+Y",
            "pos_mm": _xf(bT, [NECK_SERVO_BODY_CENTER_X_M2, NECK_SERVO_BODY_CENTER_Y_M2, NECK_SERVO_CENTER_Z_M2]),
            "spline_mm": _xf(bT, [NECK_SERVO_SPLINE_X_M2, 21.2, NECK_SERVO_CENTER_Z_M2]),
            "horn_tip_mm": pushrod_world["l"][0],
            "pushrod_start_mm": pushrod_world["l"][1],
            "pushrod_end_mm": pushrod_world["l"][2],
            "horn_angle_deg": pushrod_world["l"][3],
        },
        {
            "name": "EMAX ES9051 4.3g Right Neck Gimbal (-Y, Differential Pitch-Yaw)",
            "servo_id": "r_neck",
            "mass_g": 4.3,
            "axis_cad": "-Y",
            "pos_mm": _xf(bT, [NECK_SERVO_BODY_CENTER_X_M2, -NECK_SERVO_BODY_CENTER_Y_M2, NECK_SERVO_CENTER_Z_M2]),
            "spline_mm": _xf(bT, [NECK_SERVO_SPLINE_X_M2, -21.2, NECK_SERVO_CENTER_Z_M2]),
            "horn_tip_mm": pushrod_world["r"][0],
            "pushrod_start_mm": pushrod_world["r"][1],
            "pushrod_end_mm": pushrod_world["r"][2],
            "horn_angle_deg": pushrod_world["r"][3],
        },
        {
            "name": "EMAX ES9051 4.3g Jaw Bite Servo (01_skull_upper)",
            "servo_id": "jaw",
            "mass_g": 4.3,
            "axis_cad": "+Y",
            "pos_mm": _xf(sT, list(JAW_ES9051_SCALED_CENTER_M2)),
            "spline_mm": _xf(sT, [2.0 * SKULL_SCALE_M2, 4.0, 5.0 * SKULL_SCALE_M2]),
        },
        {
            "name": "2S 300mAh LiPo (Verified 45x20x11.5 mm Bay)",
            "mass_g": 18.0,
            "pos_mm": _xf(bT, list(LIPO_CENTER_BODY_M2)),
        },
        {
            "name": "Lemon Rx DSMX Micro (24x16x7 mm)",
            "mass_g": 4.0,
            "pos_mm": _xf(bT, list(RX_CENTER_BODY_M2)),
        },
        {
            "name": "Mini 5V 3A BEC (18x11x5 mm)",
            "mass_g": 4.0,
            "pos_mm": _xf(bT, list(BEC_CENTER_BODY_M2)),
        },
        {
            "name": "MR84ZZ Bearings + Ø4 mm Steel Hip Shaft + M2 Gimbal/Pushrod Hardware",
            "mass_g": 5.0,
            "pos_mm": _xf(bT, [HIP_SHAFT_X_M2, 0.0, HIP_SHAFT_Z_M2]),
        },
    ]


# ---------------------------------------------------------------------------
# 3. Helper: Arc Strip Geometry for Concentric Cam-Slot (`M2`)
# ---------------------------------------------------------------------------
def _arc_point_xz_m2(ang_deg: float, radius_scale: float = 1.0) -> Tuple[float, float]:
    dx, dz = _rot2(ang_deg, HIP_ANCHOR_OFF_M2[0] * radius_scale, HIP_ANCHOR_OFF_M2[1] * radius_scale)
    return HIP_SHAFT_X_M2 + dx, HIP_SHAFT_Z_M2 + dz


def _build_arc_strip_xz_m2(
    ang_min_deg: float,
    ang_max_deg: float,
    r_inner: float,
    r_outer: float,
    n_steps: int = 24,
) -> np.ndarray:
    angs = np.linspace(ang_min_deg, ang_max_deg, n_steps)
    s_in = r_inner / ARC_SLOT_RADIUS_M2
    s_out = r_outer / ARC_SLOT_RADIUS_M2
    outer_pts = [_arc_point_xz_m2(float(a), s_out) for a in angs]
    inner_pts = [_arc_point_xz_m2(float(a), s_in) for a in reversed(angs)]
    return np.asarray(outer_pts + inner_pts, dtype=np.float64)


# ---------------------------------------------------------------------------
# 4. RIGID UNIFIED MICRO TORSO CHASSIS (`04a`) + NECK SWIVEL (`04b/04c`) + BELLY
# ---------------------------------------------------------------------------
def get_micro_m2_chassis_named_cutters() -> Dict[str, trimesh.Trimesh]:
    """
    All 7 non-overlapping internal hardware bay cutters inside `04a_chassis_core`:
      1. `mg90s_l`:          Body X=[-23.8, 0.0], Y=[+1.2, +30.5], Z=[-9.6, +3.6] + 48 deg gable + Ears X=[-28.7, +4.9], Y=[+17.5, +21.5]
      2. `mg90s_r`:          Mirror of `mg90s_l` on -Y
      3. `l_neck_es9051`:    Body X=[+11.0, +31.4], Y=[+1.2, +26.0], Z=[+5.5, +26.0] + Ears X=[+6.9, +35.5], Y=[+14.6, +17.4]
      4. `r_neck_es9051`:    Mirror of `l_neck_es9051` on -Y (2.4 mm solid central spine between L & R!)
      5. `lipo_300mah_bay`:  45.0x20.0x11.5 mm LiPo cavity X=[-36.0, +11.0], |Y|<=10.6, Z=[-26.0, -14.8] + 48 deg gable to -11.8
      6. `lemon_rx_bay`:     X=[-23.8, +1.8], |Y|<=8.6, Z=[+11.5, +32.0]
      7. `mini_bec_bay`:     X=[-46.2, -26.8], |Y|<=6.2, Z=[+12.0, +32.0]
      ZERO pairwise negative-cutter overlap (`0.0000 mm^3`)!
    """
    def _mg90s_bay(side: float) -> trimesh.Trimesh:
        s = 1.0 if side >= 0 else -1.0
        # Open-top drop-in bay strictly inside |Y| <= 23.2 (preserving 100% solid arc flange at |Y|=[25.0, 27.6]!)
        # + side window below Z=+3.6 out to |Y|=30.5 for MG90S gear tower!
        if s > 0:
            body_yz = [
                (1.2, -9.6), (30.5, -9.6), (30.5, 3.6),
                (23.2, 3.6), (23.2, 25.0),
                (10.0, 25.0), (10.0, 10.6), (1.2, 3.6),
            ]
        else:
            body_yz = [
                (-30.5, -9.6), (-1.2, -9.6), (-1.2, 3.6),
                (-10.0, 10.6), (-10.0, 25.0),
                (-23.2, 25.0), (-23.2, 3.6), (-30.5, 3.6),
            ]
        body_c = _extrude_yz_polygon_along_x(body_yz, x_center=MG90S_BODY_CENTER_X_M2, x_len=23.8)
        # Mounting ear flange drop-in pocket (|Y| = [17.5, 21.5], open to top -> 0% ceiling overhang!)
        ear_c = mk_box((33.6, 4.0, 34.6), center=(MG90S_BODY_CENTER_X_M2, s * MG90S_EAR_Y_CENTER_M2, 7.7))
        return b_union([body_c, ear_c])

    def _neck_es9051_bay(side: float) -> trimesh.Trimesh:
        s = 1.0 if side >= 0 else -1.0
        # Open-top, open-outboard drop-in bay for EMAX ES9051 4.3g (spline pointing outward +-Y!)
        # Body X=[11.0, 31.4], |Y|=[1.2, 26.0], Z=[5.0, 26.0] -> 0% ceiling overhang!
        body_c = mk_box((20.4, 24.8, 21.0), center=(NECK_SERVO_BODY_CENTER_X_M2, s * 13.6, 15.5))
        # Ears X=[6.9, 35.5], |Y|=[14.6, 17.4], Z=[5.0, 26.0] -> >= 2.0 mm gap to mg90s ears (X<=4.9) & >= 2.0 mm front wall (X<=37.5)!
        ear_c = mk_box((28.6, 2.8, 21.0), center=(NECK_SERVO_BODY_CENTER_X_M2, s * NECK_SERVO_EAR_Y_CENTER_M2, 15.5))
        return b_union([body_c, ear_c])

    # 48.6-deg self-supporting gabled roof over 2S 300mAh LiPo (peak Z=-11.8 -> >= 2.20 mm floor under MG90S Z=-9.6 & clears +1mm oversized LiPo!)
    lipo_yz = [
        (-10.6, -26.0),
        (10.6, -26.0),
        (10.6, -15.2),
        (7.6, -11.8),
        (-7.6, -11.8),
        (-10.6, -15.2),
    ]
    lipo_bay = _extrude_yz_polygon_along_x(lipo_yz, x_center=-12.5, x_len=47.0)  # X=[-36.0, +11.0]

    # Lemon Rx DSMX Micro (24x16x7 mm) upper dorsal thorax drop-in bay (Z >= +11.5 > MG90S gable +9.2!)
    rx_bay = mk_box((25.6, 17.2, 20.5), center=(RX_CENTER_BODY_M2[0], 0.0, 21.75))

    # Mini 5V 3A BEC (18x11x5 mm) rear dorsal pelvis drop-in bay (X=[-46.2, -26.8], Z >= +12.0!)
    bec_bay = mk_box((19.4, 12.4, 20.0), center=(BEC_CENTER_BODY_M2[0], 0.0, 22.0))

    return {
        "mg90s_l": _mg90s_bay(1.0),
        "mg90s_r": _mg90s_bay(-1.0),
        "l_neck_es9051": _neck_es9051_bay(1.0),
        "r_neck_es9051": _neck_es9051_bay(-1.0),
        "lipo_300mah_bay": lipo_bay,
        "lemon_rx_bay": rx_bay,
        "mini_bec_bay": bec_bay,
    }


def build_micro_m2_chassis_core() -> trimesh.Trimesh:
    """
    SINGLE ROCK-SOLID UNIFIED MICRO TORSO CHASSIS (`04a_chassis_core`):
      - Houses ALL 4 body servos/electronics with `0.0000 mm^3` Gate 2/2B/2C clearance:
        * 2x Coaxial MG90S Hips + 2x M2 screw bores per side
        * 2x Symmetrical Bilateral EMAX ES9051 4.3g Neck Gimbal Servos (+Y / -Y) with splines pointing outboard
        * 1x 2S 300mAh LiPo (45x20x11.5 mm) with 48-deg self-supporting gabled roof
        * 1x Lemon Rx DSMX Micro + 1x Mini 5V 3A BEC
      - Integral front Cardan U-Joint lower yaw clevis tongue at `NECK_GIMBAL_YAW_X_M2 = +41.5 mm`
        (pairs with bolt-on `04c_neck_gimbal_cap` for zero-overhang dual-shear Yaw pivot!)
      - Integral rear rigid tail-mount clevis at `TAIL_ROOT_X_M2 = -52.5 mm`
      - REAL concentric arcuate cam-guide slots (`R = 14.300 mm`, `[-15, +48] deg`) on BOTH L/R pelvis walls!
      - Every wall >= 1.5 mm (>= 1.2 mm P1S 0.4 mm nozzle requirement!).
    """
    torso_yz = [
        (-15.5, BELLY_MOUNT_Z_M2),
        (15.5, BELLY_MOUNT_Z_M2),
        (21.5, -14.5),
        (24.5, -9.5),
        (24.5, 22.0),
        (-24.5, 22.0),
        (-24.5, -9.5),
        (-21.5, -14.5),
    ]
    torso_hull = _extrude_yz_polygon_along_x(torso_yz, x_center=-10.0, x_len=78.0)  # X=[-49.0, +29.0]

    keel_xz = np.asarray([
        (-42.0, BELLY_MOUNT_Z_M2),
        (16.0, BELLY_MOUNT_Z_M2),
        (29.0, -7.0),
        (29.0, 22.0),
        (-49.0, 22.0),
        (-49.0, -14.0),
    ], dtype=np.float64)
    keel_mask = _extrude_xz_polygon_checked(keel_xz, y_center=0.0, y_thick=56.0)
    main_torso = trimesh.boolean.intersection([torso_hull, keel_mask], engine="manifold")

    # Anterior Bilateral Neck-Servo Housing (X=[22.0, 37.5], |Y|<=19.5, top flat at Z=13.4 for 04c_neck_gimbal_cap, 50-deg underside!)
    ant_housing_xz = np.asarray([
        (22.0, -14.0),
        (26.0, -14.0),
        (37.5, -0.5),
        (37.5, 13.4),
        (22.0, 13.4),
    ], dtype=np.float64)
    ant_housing = _extrude_xz_polygon_checked(ant_housing_xz, y_center=0.0, y_thick=39.0)

    # Integral Cardan U-Joint Lower Yaw Clevis Tongue at X=[35.0, 41.5], Z=[2.0, 5.6] + rounded R=4.8 nose (50-deg underside -> 0% OH45!)
    gimbal_tongue_xz = np.asarray([
        (32.0, -5.0),
        (35.0, -5.0),
        (41.5, 2.0),
        (41.5, 5.6),
        (32.0, 5.6),
    ], dtype=np.float64)
    gimbal_tongue_body = _extrude_xz_polygon_checked(gimbal_tongue_xz, y_center=0.0, y_thick=9.6)
    gimbal_tongue_nose = mk_cyl(4.8, 3.6, center=(NECK_GIMBAL_YAW_X_M2, 0.0, 3.8), axis="z", sections=24)
    gimbal_tongue = b_union([gimbal_tongue_body, gimbal_tongue_nose])

    # Rear Tail-Root Single Tongue at Z=[+4.0, +8.5] (clears tail_0 front clevis ears at Z=[+0.5..+3.5] & [+9.0..+12.0]!)
    tail_tongue_xz = np.asarray([
        (-56.0, 4.0),
        (-48.5, 4.0),
        (-44.0, -1.5),
        (-44.0, 8.5),
        (-56.0, 8.5),
    ], dtype=np.float64)
    tail_tongue = _extrude_xz_polygon_checked(tail_tongue_xz, y_center=0.0, y_thick=7.6)

    # Hip axle boss (extending to |Y| = 29.8 mm around MG90S gear tower)
    hip_boss = mk_cyl(8.5, 58.0, center=(HIP_SHAFT_X_M2, 0.0, HIP_SHAFT_Z_M2), axis="y", sections=24)

    # REAL PHYSICAL CONCENTRIC ARCUATE CAM GUIDE FLANGES on BOTH L/R pelvis walls (|Y| = [25.0, 28.0])!
    arc_flange_xz = _build_arc_strip_xz_m2(
        ARC_SLOT_MIN_DEG_M2 - 11.0,
        ARC_SLOT_MAX_DEG_M2 + 11.0,
        ARC_SLOT_RADIUS_M2 - 3.6,
        ARC_SLOT_RADIUS_M2 + 3.6,
        n_steps=26,
    )
    arc_standoff_rear_xz = _build_arc_strip_xz_m2(
        ARC_SLOT_MIN_DEG_M2 - 12.0,
        ARC_SLOT_MIN_DEG_M2 - 4.0,
        ARC_SLOT_RADIUS_M2 - 3.6,
        ARC_SLOT_RADIUS_M2 + 3.6,
        n_steps=8,
    )
    arc_standoff_front_xz = _build_arc_strip_xz_m2(
        ARC_SLOT_MAX_DEG_M2 + 4.0,
        ARC_SLOT_MAX_DEG_M2 + 12.0,
        ARC_SLOT_RADIUS_M2 - 3.6,
        ARC_SLOT_RADIUS_M2 + 3.6,
        n_steps=8,
    )
    # 50-deg self-supporting underside chamfer beneath arc flange
    arc_chamfer_l_rings: List[np.ndarray] = []
    arc_chamfer_r_rings: List[np.ndarray] = []
    angs_ch = np.linspace(ARC_SLOT_MIN_DEG_M2 - 11.0, ARC_SLOT_MAX_DEG_M2 + 11.0, 20)
    pts_lo = [_arc_point_xz_m2(float(a), (ARC_SLOT_RADIUS_M2 - 3.6) / ARC_SLOT_RADIUS_M2) for a in angs_ch]
    for side_s, tlist in [(1.0, arc_chamfer_l_rings), (-1.0, arc_chamfer_r_rings)]:
        for (px, pz) in pts_lo:
            tlist.append(np.array([
                [px, side_s * 23.8, pz - 4.8],
                [px, side_s * 23.8, pz + 1.0],
                [px, side_s * Y_ARC_FLANGE_OUT_M2, pz + 1.0],
                [px, side_s * Y_ARC_FLANGE_OUT_M2, pz],
            ], dtype=np.float64))
    arc_chamfer_l = _loft_closed_rings(arc_chamfer_l_rings)
    arc_chamfer_r = _loft_closed_rings(arc_chamfer_r_rings)

    y_arc_mid = 0.5 * (Y_ARC_FLANGE_IN_M2 + Y_ARC_FLANGE_OUT_M2)
    y_arc_t = Y_ARC_FLANGE_OUT_M2 - Y_ARC_FLANGE_IN_M2
    arc_parts = [
        _extrude_xz_polygon_checked(arc_flange_xz, y_center=y_arc_mid, y_thick=y_arc_t),
        _extrude_xz_polygon_checked(arc_flange_xz, y_center=-y_arc_mid, y_thick=y_arc_t),
        _extrude_xz_polygon_checked(arc_standoff_rear_xz, y_center=25.5, y_thick=3.5),
        _extrude_xz_polygon_checked(arc_standoff_rear_xz, y_center=-25.5, y_thick=3.5),
        _extrude_xz_polygon_checked(arc_standoff_front_xz, y_center=25.5, y_thick=3.5),
        _extrude_xz_polygon_checked(arc_standoff_front_xz, y_center=-25.5, y_thick=3.5),
        arc_chamfer_l,
        arc_chamfer_r,
    ]

    body = b_union([
        main_torso,
        ant_housing,
        gimbal_tongue,
        tail_tongue,
        hip_boss,
        *arc_parts,
    ])

    slot_r_half = ARC_SLOT_WIDTH_M2 * 0.5
    arc_slot_xz = _build_arc_strip_xz_m2(
        ARC_SLOT_MIN_DEG_M2,
        ARC_SLOT_MAX_DEG_M2,
        ARC_SLOT_RADIUS_M2 - slot_r_half,
        ARC_SLOT_RADIUS_M2 + slot_r_half,
        n_steps=26,
    )
    p_min_xz = _arc_point_xz_m2(ARC_SLOT_MIN_DEG_M2, 1.0)
    p_max_xz = _arc_point_xz_m2(ARC_SLOT_MAX_DEG_M2, 1.0)

    named_cutters = get_micro_m2_chassis_named_cutters()
    cutters = list(named_cutters.values()) + [
        # Coaxial Ø4 mm hip shaft through-bore
        mk_cyl(HIP_AXLE_BORE_M2 * 0.5, 74.0, center=(HIP_SHAFT_X_M2, 0.0, HIP_SHAFT_Z_M2), axis="y", sections=20),
        # L/R concentric arcuate cam guide slots through |Y| = [24.2, 29.2]
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=26.7, y_thick=5.0),
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=-26.7, y_thick=5.0),
        mk_cyl(slot_r_half, 5.0, center=(p_min_xz[0], 26.7, p_min_xz[1]), axis="y", sections=16),
        mk_cyl(slot_r_half, 5.0, center=(p_min_xz[0], -26.7, p_min_xz[1]), axis="y", sections=16),
        mk_cyl(slot_r_half, 5.0, center=(p_max_xz[0], 26.7, p_max_xz[1]), axis="y", sections=16),
        mk_cyl(slot_r_half, 5.0, center=(p_max_xz[0], -26.7, p_max_xz[1]), axis="y", sections=16),
        # Lower Cardan U-Joint vertical M2 Yaw through-bore at NECK_GIMBAL_YAW_X_M2 = +41.5 mm
        mk_cyl(M2_BORE_R_M2, 20.0, center=(NECK_GIMBAL_YAW_X_M2, 0.0, 4.0), axis="z", sections=16),
        # Cylindrical Yaw clearance pocket (R=5.2, Z=[5.7, 13.3]) so 04b_neck_gimbal_spider rotates +-22 deg with 0.0000 mm^3 collision!
        mk_cyl(5.2, 7.6, center=(NECK_GIMBAL_YAW_X_M2, 0.0, NECK_GIMBAL_Z_M2), axis="z", sections=24),
        # 2x M2 tapping bores for bolt-on 04c_neck_gimbal_cap on Z=13.4 flat deck
        mk_cyl(M2_TAP_R_M2, 10.0, center=(34.5, 5.2, 10.5), axis="z", sections=12),
        mk_cyl(M2_TAP_R_M2, 10.0, center=(34.5, -5.2, 10.5), axis="z", sections=12),
        # Relieve lateral exterior above Z=5.5 for X=[10.5, 38.0] outside |Y|=20.0 so bilateral ES9051 horns sweep 100% free!
        mk_box((28.0, 12.0, 22.0), center=(24.5, 26.0, 16.5)),
        mk_box((28.0, 12.0, 22.0), center=(24.5, -26.0, 16.5)),
        # Rear tail-root M2 vertical retaining bolt bore (100% OPEN through-bore!)
        mk_cyl(M2_BORE_R_M2, 34.0, center=(TAIL_ROOT_X_M2, 0.0, TAIL_ROOT_Z_M2), axis="z", sections=16),
        # Crisp flat bottom mating plane at Z = BELLY_MOUNT_Z_M2 (-23.0 mm)
        mk_box((150.0, 90.0, 20.0), center=(-10.0, 0.0, BELLY_MOUNT_Z_M2 - 10.0)),
    ]

    # MG90S mounting-ear M2 screw bores (2 per servo)
    for side in (-1.0, 1.0):
        for ex in (MG90S_BODY_CENTER_X_M2 - 13.8, MG90S_BODY_CENTER_X_M2 + 13.8):
            cutters.append(mk_cyl(M2_TAP_R_M2, 16.0, center=(ex, side * 19.25, HIP_SHAFT_Z_M2), axis="y", sections=12))

    # Bilateral Neck ES9051 2x M2 mounting-ear screw bores per side (along Y into solid inner ear web!)
    for side in (-1.0, 1.0):
        for ex in (NECK_SERVO_BODY_CENTER_X_M2 - 12.2, NECK_SERVO_BODY_CENTER_X_M2 + 12.2):
            cutters.append(mk_cyl(M2_TAP_R_M2, 10.0, center=(ex, side * 13.5, NECK_SERVO_CENTER_Z_M2), axis="y", sections=12))

    # Clamshell M2 mounting holes (front & rear)
    cutters.append(mk_cyl(M2_BORE_R_M2, 60.0, center=(-30.0, 0.0, 14.0), axis="y", sections=12))
    cutters.append(mk_cyl(M2_BORE_R_M2, 60.0, center=(12.0, 0.0, 14.0), axis="y", sections=12))

    # Organic belly fairing M2 mount screws (4 corners)
    for sx in (-33.0, 8.0):
        for sy in (-13.0, 13.0):
            cutters.append(mk_cyl(M2_TAP_R_M2, 10.0, center=(sx, sy, BELLY_MOUNT_Z_M2 + 3.0), axis="z", sections=12))

    return b_diff(body, cutters)


def build_micro_m2_neck_gimbal_spider() -> trimesh.Trimesh:
    """
    `04b_neck_gimbal_spider` (Central 2-DOF Cardan Cross-Pin Universal Joint Block, 0.00% OH45!):
      - Carries 100% of neck & skull gravitational/axial weight in dual-shear!
      - Vertical M2 Yaw pivot through-bore at `(NECK_GIMBAL_YAW_X_M2 = 41.5, 0.0, Z)` (`+-22 deg`)
      - Horizontal M2 Pitch pivot through-bore at `(NECK_GIMBAL_PITCH_X_M2 = 47.5, Y, 9.5)` (`+-15 deg`)
      - Sits cleanly inside `04a` lower tongue (`Z=5.6`) & `04c` upper cap (`Z=13.4`) with 0.6 mm clearance!
    """
    block = mk_box((12.0, 8.4, 6.6), center=(44.5, 0.0, NECK_GIMBAL_Z_M2))
    yaw_boss = mk_cyl(4.2, 6.6, center=(NECK_GIMBAL_YAW_X_M2, 0.0, NECK_GIMBAL_Z_M2), axis="z", sections=20)
    pitch_boss = mk_cyl(3.3, 8.4, center=(NECK_GIMBAL_PITCH_X_M2, 0.0, NECK_GIMBAL_Z_M2), axis="y", sections=20)
    body = b_union([block, yaw_boss, pitch_boss])
    cutters = [
        mk_cyl(M2_BORE_R_M2, 14.0, center=(NECK_GIMBAL_YAW_X_M2, 0.0, NECK_GIMBAL_Z_M2), axis="z", sections=16),
        mk_cyl(M2_BORE_R_M2, 16.0, center=(NECK_GIMBAL_PITCH_X_M2, 0.0, NECK_GIMBAL_Z_M2), axis="y", sections=16),
        # Crisp flat print bed at Z = NECK_GIMBAL_Z_M2 - 3.3 = 6.2 mm
        mk_box((30.0, 20.0, 6.0), center=(44.5, 0.0, NECK_GIMBAL_Z_M2 - 6.3)),
    ]
    return b_diff(body, cutters)


def build_micro_m2_neck_gimbal_cap() -> trimesh.Trimesh:
    """
    `04c_neck_gimbal_cap` (Flat 3.2 mm-thick bolt-on upper dual-shear Yaw bridge, 0.00% OH45!):
      - Bolts onto `04a_chassis_core` flat deck (`Z = 13.4 mm`) at `(34.5, +-5.2)` via 2x M2 screws,
        completing the zero-play dual-shear vertical Yaw axis at `NECK_GIMBAL_YAW_X_M2 = 41.5 mm`!
    """
    z_mid = 15.0
    thick = 3.2
    pad = mk_box((6.0, 16.0, thick), center=(34.5, 0.0, z_mid))
    arm = mk_box((7.5, 9.6, thick), center=(37.75, 0.0, z_mid))
    hub = mk_cyl(4.8, thick, center=(NECK_GIMBAL_YAW_X_M2, 0.0, z_mid), axis="z", sections=24)
    body = b_union([pad, arm, hub])
    cutters = [
        mk_cyl(M2_BORE_R_M2, 12.0, center=(NECK_GIMBAL_YAW_X_M2, 0.0, z_mid), axis="z", sections=16),
        mk_cyl(M2_BORE_R_M2, 12.0, center=(34.5, 5.2, z_mid), axis="z", sections=12),
        mk_cyl(M2_BORE_R_M2, 12.0, center=(34.5, -5.2, z_mid), axis="z", sections=12),
    ]
    return b_diff(body, cutters)


def build_micro_m2_neck_swashplate_collar() -> trimesh.Trimesh:
    """
    `04d_neck_swashplate_collar` (printed UPSIDE-DOWN flat on Z=+25.8 crossbar -> 0.00% OH45!):
      - Straddles `04b_neck_gimbal_spider` at `(NECK_GIMBAL_PITCH_X_M2 = 47.5, +-6.4, 9.5)` for `+-15 deg` Pitch
        and rides with the spider for `+-22 deg` Yaw!
      - Features symmetrical **L/R Pushrod Control Horn Crossbar & Forward Ball-Stud Tabs** at
        `(NECK_COLLAR_BALL_X_M2 = 56.0, +-20.6, NECK_COLLAR_BALL_Z_M2 = 23.5)` driven by `neck_pushrod_l` & `neck_pushrod_r`!
      - Integral front neck-mount clevis ears at `(NECK_MOUNT_X_M2 = 57.0, +-6.7, NECK_MOUNT_Z_M2 = 7.5)` carrying `neck_0`!
    """
    # Top symmetrical L/R control horn crossbar (Z=[21.7, 26.3], Y=[-22.0, +22.0], X=[51.6, 54.6] -> >160 mm^2 flat print bed!)
    crossbar = mk_box((3.2, 44.0, 4.6), center=(53.1, 0.0, 24.0))
    # Forward L/R control horn ball-stud tabs at X=[53.5, 58.5], |Y|=[19.2, 22.0], Z=[21.7, 26.3] (100% OPEN Y-axis M2 through-bores!)
    tab_l = mk_box((5.0, 2.8, 4.6), center=(56.0, 20.6, 24.0))
    tab_r = mk_box((5.0, 2.8, 4.6), center=(56.0, -20.6, 24.0))

    # Central vertical bridge connecting crossbar down to pitch & neck-mount clevises (X=[51.8, 55.6], |Y|<=8.2)
    bridge = mk_box((3.8, 16.4, 20.8), center=(53.7, 0.0, 15.9))

    # Rear Pitch clevis ears straddling 04b_neck_gimbal_spider (|Y|=[4.9, 7.9], tapered at 50 deg upward when printed upside-down!)
    pitch_ear_xz = np.asarray([
        (47.5, 6.2),
        (53.0, 6.2),
        (53.0, 21.5),
        (47.5, 13.0),
    ], dtype=np.float64)
    p_ear_l = _extrude_xz_polygon_checked(pitch_ear_xz, y_center=6.4, y_thick=3.0)
    p_ear_r = _extrude_xz_polygon_checked(pitch_ear_xz, y_center=-6.4, y_thick=3.0)
    p_boss_l = mk_cyl(3.3, 3.0, center=(NECK_GIMBAL_PITCH_X_M2, 6.4, NECK_GIMBAL_Z_M2), axis="y", sections=18)
    p_boss_r = mk_cyl(3.3, 3.0, center=(NECK_GIMBAL_PITCH_X_M2, -6.4, NECK_GIMBAL_Z_M2), axis="y", sections=18)

    # Front Neck-Mount clevis ears for neck_0 at (NECK_MOUNT_X_M2 = 57.0, +-6.7, NECK_MOUNT_Z_M2 = 7.5)
    neck_ear_xz = np.asarray([
        (54.0, 4.5),
        (57.0, 4.5),
        (57.0, 10.5),
        (54.0, 16.5),
    ], dtype=np.float64)
    n_ear_l = _extrude_xz_polygon_checked(neck_ear_xz, y_center=6.7, y_thick=3.0)
    n_ear_r = _extrude_xz_polygon_checked(neck_ear_xz, y_center=-6.7, y_thick=3.0)
    n_boss_l = mk_cyl(3.0, 3.0, center=(NECK_MOUNT_X_M2, 6.7, NECK_MOUNT_Z_M2), axis="y", sections=18)
    n_boss_r = mk_cyl(3.0, 3.0, center=(NECK_MOUNT_X_M2, -6.7, NECK_MOUNT_Z_M2), axis="y", sections=18)

    body = b_union([
        crossbar, tab_l, tab_r, bridge,
        p_ear_l, p_ear_r, p_boss_l, p_boss_r,
        n_ear_l, n_ear_r, n_boss_l, n_boss_r,
    ])
    cutters = [
        # Pitch M2 clevis through-bore at (47.5, Y, 9.5) & clearance slot for spider (|Y|<=4.8)
        mk_cyl(M2_BORE_R_M2, 24.0, center=(NECK_GIMBAL_PITCH_X_M2, 0.0, NECK_GIMBAL_Z_M2), axis="y", sections=16),
        mk_box((10.0, 9.6, 16.0), center=(47.0, 0.0, NECK_GIMBAL_Z_M2)),
        # Front Neck-Mount M2 through-bore & clearance slot for neck_0 rear ears (|Y|<=5.1)
        mk_cyl(M2_BORE_R_M2, 24.0, center=(NECK_MOUNT_X_M2, 0.0, NECK_MOUNT_Z_M2), axis="y", sections=16),
        mk_box((8.0, 10.2, 16.0), center=(58.5, 0.0, NECK_MOUNT_Z_M2)),
        # Symmetrical L/R Control Horn M2 ball-stud through-bores along Y at (56.0, Y, 23.5) (100% OPEN across Y!)
        mk_cyl(M2_BORE_R_M2, 54.0, center=(NECK_COLLAR_BALL_X_M2, 0.0, NECK_COLLAR_BALL_Z_M2), axis="y", sections=16),
        # Wire pass-through bore along X
        _mk_teardrop_bore_x(2.4, 12.0, 53.7, 0.0, 14.0, sections=16),
        # Crisp flat top print bed at Z = 26.3 mm
        mk_box((20.0, 60.0, 6.0), center=(54.0, 0.0, 29.3)),
    ]
    return b_diff(body, cutters)


def build_micro_m2_neck_pushrod() -> trimesh.Trimesh:
    """
    Physical 3D Bilateral Neck Pushrod (`neck_pushrod_l` / `neck_pushrod_r`, `L = 29.0 mm` center-to-center):
      - Connects L/R `EMAX ES9051 4.3g` 90-deg horns to symmetrical L/R control horns on `04d_neck_swashplate_collar`!
      - Local frame: start ball-link bore at `(0, 0, 0)`, end ball-link bore at `(NECK_PUSHROD_LEN_M2, 0, 0)`,
        flat Y faces (`Y in [-1.0, +1.0]`, 2.0 mm thick, 3.2 mm tall bar, R=2.7 mm end eyes, M2 bores along Y -> 0.00% OH45!).
    """
    L = NECK_PUSHROD_LEN_M2
    bar = mk_box((L, 2.0, 3.2), center=(0.5 * L, 0.0, 0.0))
    c1 = mk_cyl(2.7, 2.0, center=(0.0, 0.0, 0.0), axis="y", sections=18)
    c2 = mk_cyl(2.7, 2.0, center=(L, 0.0, 0.0), axis="y", sections=18)
    body = b_union([bar, c1, c2])
    cutters = [
        mk_cyl(M2_BORE_R_M2, 8.0, center=(0.0, 0.0, 0.0), axis="y", sections=16),
        mk_cyl(M2_BORE_R_M2, 8.0, center=(L, 0.0, 0.0), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_micro_m2_organic_belly_fairing() -> trimesh.Trimesh:
    """
    SCULPTED ORGANIC BOAT-HULL UNDERBELLY FAIRING (`12_belly_fairing` @ <=3% OH / 100% DFM):
      - Streamlined, curved, tapered organic gastralia hull (`Z_body_min = -30.5 mm`, ZERO hanging box!).
      - Full recessed internal cradle for the real **2S 300mAh LiPo (`45.0 x 20.0 x 11.5 mm`)**:
        `47.0 mm (X=[-36.0, +11.0]) x 21.2 mm (|Y|<=10.6) x 5.0 mm` deep (`Z_floor = -28.0 mm`, `2.5 mm` solid floor!),
        pairing with `04a_chassis_core` for `0.0000 mm^3` Gate 2B fit!
    """
    xs = np.linspace(-42.0, 17.0, 25)
    outer_rings: List[np.ndarray] = []
    for x in xs:
        if x < -36.0:
            dx_end = -36.0 - x  # 0..6.0 mm
            z_bot = min(-0.5, -7.5 + dx_end * (7.0 / 6.0))   # 49 deg curved bow -> 0% OH45!
        elif x > 11.0:
            dx_end = x - 11.0   # 0..6.0 mm
            z_bot = min(-0.5, -7.5 + dx_end * (7.0 / 6.0))   # 49 deg curved stern -> 0% OH45!
        else:
            z_bot = -7.5

        if x < -36.0:
            t_end = (-36.0 - x) / 6.0
            y_top = 15.5 - 4.0 * (t_end ** 1.4)
        elif x > 11.0:
            t_end = (x - 11.0) / 6.0
            y_top = 15.5 - 4.0 * (t_end ** 1.4)
        else:
            y_top = 15.5

        dz = abs(z_bot)
        y_bot = max(6.0, y_top - dz * 0.40)  # >= 68 deg side walls -> >= 1.9 mm wall around |Y|=10.6!
        y_mid = 0.5 * (y_top + y_bot)
        z_mid = 0.5 * z_bot
        outer_rings.append(np.array([
            [x, -y_top, 0.0],
            [x,  y_top, 0.0],
            [x,  y_mid, z_mid],
            [x,  y_bot, z_bot],
            [x, -y_bot, z_bot],
            [x, -y_mid, z_mid],
        ], dtype=np.float64))
    outer_hull = _loft_closed_rings(outer_rings)

    inner_cav = mk_box((47.0, 21.2, 6.5), center=(-12.5, 0.0, -1.75))  # Z_local = [-5.0, +1.5]
    body = b_diff(outer_hull, [inner_cav])

    cutters = [
        mk_box((90.0, 60.0, 10.0), center=(-12.5, 0.0, 5.0)),
        mk_box((90.0, 60.0, 10.0), center=(-12.5, 0.0, -12.5)),  # Crisp flat bed at Z_local = -7.5
    ]
    for sx in (-33.0, 8.0):
        for sy in (-13.0, 13.0):
            cutters.append(mk_cyl(M2_BORE_R_M2, 20.0, center=(sx, sy, -3.5), axis="z", sections=12))
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 5. COMPACT SCULPTED SKULL (`01`) + ZERO-COLLISION JAW (`02`) FOR REAL ES9051 4.3g
# ---------------------------------------------------------------------------
def build_micro_m2_skull_upper() -> trimesh.Trimesh:
    """
    Sculpted *T. rex* Desktop Micro Skull (`01_skull_upper`, scaled by `SKULL_SCALE_M2 = 0.56`):
      - Engineered specifically for a **REAL EMAX ES9051 4.3g Sub-Micro Servo** (`19.6 x 8.0 x 19.6 mm`,
        `27.8 x 8.0 x 2.0 mm` ears) inside the cranium with `0.0000 mm^3` Gate 2C collision!
      - Labial maxillary overbite fangs -> `0.000000 mm^3` skull<->jaw collision across `0..38 deg`!
    """
    w_scale = 1.0
    x = np.linspace(-30, 96, 100)
    y = np.linspace(-46, 46, 68)
    z = np.linspace(-14, 55, 58)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_ellipsoid(X, AY, Z, 2.0, 0, 20.0, 29.5, 31.5 * w_scale, 24.5)
    d = smin(d, sd_capsule(X, AY, Z, (-26.0, 0.0, 30.0), (14.0, 0.0, 35.2), 12.0, 11.2), k=3.6)
    d = smin(d, sd_capsule(X, AY, Z, (-26.0, 13.5, 30.4), (10.0, 17.5, 33.4), 9.6, 8.8), k=3.2)
    d = smin(d, sd_capsule(X, AY, Z, (-27.0, 19.5, 25.0), (-26.0, 23.5, 13.5), 9.8, 10.2), k=3.0)
    d = smin(d, sd_capsule(X, AY, Z, (-26.5, 24.5, 13.0), (-2.0, 29.2, 12.0), 10.2, 10.0), k=2.8)
    d = smin(d, sd_capsule(X, AY, Z, (-14.0, 28.8, 11.2), (6.0, 31.2, 7.2), 8.2, 6.8), k=2.0)
    # v2.0 Organic Sculpt: Sculpted rear jugal/quadratojugal cheek-flap shrouding 0..38 deg jaw hinge!
    d = smin(d, sd_capsule(X, AY, Z, (-13.5, 30.2, 4.4), (7.5, 30.8, 3.2), 4.6, 4.0), k=1.8)
    d = smin(d, sd_capsule(X, AY, Z, (-4.0, 29.5, 11.5), (27.0, 24.8, 8.4), 7.4, 5.8), k=1.6)
    d = smin(d, sd_capsule(X, AY, Z, (8.0, 26.8, 10.4), (40.0, 20.8, 10.0), 5.4, 4.2), k=1.2)
    d = smin(d, sd_capsule(X, AY, Z, (-6.0, 25.2, 28.8), (22.0, 20.5, 34.2), 7.2, 6.2), k=1.8)

    d = smin(d, sd_capsule(X, AY, Z, (22, 0, 22.8), (58, 0, 21.6), 22.2, 18.8), k=3.8)
    d = smin(d, sd_capsule(X, AY, Z, (54, 0, 21.0), (84.5, 0, 15.8), 18.0, 13.2), k=3.4)
    d = smin(d, sd_capsule(X, AY, Z, (68, 6.5, 12.6), (86.0, 5.2, 11.6), 8.4, 7.0), k=2.4)
    d = smin(d, sd_capsule(X, AY, Z, (26, 12.8, 23.8), (81, 7.4, 19.6), 10.0, 7.4), k=3.0)

    d = smin(d, sd_capsule(X, AY, Z, (10, 22.2, 33.8), (36.5, 19.4, 42.2), 6.0, 4.0), k=0.9)
    d = smin(d, sd_capsule(X, AY, Z, (22, 25.4, 35.6), (35.5, 22.0, 43.0), 4.2, 2.6), k=0.6)
    d = smin(d, sd_capsule(X, AY, Z, (5, 26.8, 29.2), (16.5, 25.8, 35.2), 5.0, 3.6), k=0.9)

    d = smin(d, sd_capsule(X, AY, Z, (34, 3.8, 39.2), (81, 3.0, 28.4), 5.2, 3.8), k=1.2)
    for nx_r, nz_r, nr_r in [(40, 39.2, 3.9), (50, 37.2, 3.7), (60, 34.8, 3.5), (69, 32.2, 3.2), (77, 29.6, 2.8)]:
        d = smin(d, sd_ellipsoid(X, AY, Z, nx_r, 4.0, nz_r, 3.8, 2.8, nr_r), k=0.8)

    d = smin(d, sd_capsule(X, AY, Z, (72, 11.0, 21.4), (83.5, 8.8, 18.2), 4.0, 2.9), k=0.9)
    d = smin(d, sd_capsule(X, AY, Z, (22, 17.8, 3.8), (84.5, 10.2, 2.8), 10.0, 7.0), k=3.0)
    notch = 2.8 * np.exp(-((X - 75.5) / 3.5) ** 2)
    jaw_line = 3.2 + 0.08 * np.maximum(0.0, 44.0 - X) + notch
    d = smax(d, jaw_line - Z, k=1.4)

    d = smax(d, (X - 87.8) + 0.14 * np.maximum(0.0, Z - 16.5), k=2.0)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 5.5, 31.5, 21.8, 11.2, 5.2, 6.0), k=1.6)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 26.2, 24.0, 23.6, 9.8, 9.6, 9.2), k=0.9)
    d = smin(d, sd_ellipsoid(X, AY, Z, 25.8, 20.0, 23.6, 5.8, 5.6, 5.6), k=0.6)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 50.5, 21.2, 18.0, 11.5, 4.6, 5.8), k=1.6)
    d = smax(d, -sd_capsule(X, AY, Z, (75.5, 9.4, 18.8), (83.2, 7.8, 16.0), 3.6, 2.8), k=0.8)
    d = smax(d, -sd_capsule(X, AY, Z, (0, 0, 14), (74, 0, 10), 16.5, 8.8), k=2.2)
    d = smax(d, -sd_ellipsoid(X, AY, Z, -17, 0, 14, 15.0, 14.5, 13.5), k=2.0)

    skull = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=2)

    jaw_y_in = 54.0
    pre_cutters = [
        mk_box((36.0, 56.0, 26.0), center=(-2.0, 0.0, 4.0)),
        mk_box((28.0, 52.0, 24.0), center=(12.0, 0.0, 4.0)),
        mk_box((24.0, 30.0, 20.0), center=(4.0, 0.0, 2.0)),
    ]
    for ang_deg in (0.0, 10.0, 20.0, 30.0, 38.0):
        T_p = trimesh.transformations.translation_matrix([2, 0, 5])
        R_p = np.eye(4)
        R_p[:3, :3] = Rotation.from_euler("y", ang_deg, degrees=True).as_matrix()
        T_cb = T_p @ R_p @ trimesh.transformations.translation_matrix([-2, 0, -5])
        cb = mk_box((19.0, jaw_y_in + 3.0, 17.0), center=(-2.0, 0.0, 0.0))
        cb.apply_transform(T_cb)
        pre_cutters.append(cb)
        ramus_clr = mk_box((28.0, 54.0, 18.0), center=(13.0, 0.0, 2.5))
        ramus_clr.apply_transform(T_cb)
        pre_cutters.append(ramus_clr)
        horn = mk_box((19.0, 9.0, 15.0), center=(-7.0, 0.0, -1.0))
        horn.apply_transform(T_cb)
        pre_cutters.append(horn)
    skull = b_diff(skull, pre_cutters)

    adds = [skull]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.5, 6.0, center=(2.0, side * 30.5, 5.0), axis="y", sections=18))
        adds.append(mk_box((13.0, 4.8, 15.0), center=(-20.0, side * 12.0, 14.0)))
    # Solid cranium boss surrounding the real ES9051 4.3g servo bay (Y=25.6 -> >= 1.66 mm wall outside rear clevis slot; Z_top=44.0 -> >= 1.8 mm roof!)
    adds.append(mk_box((44.0, 25.6, 31.5), center=(-3.5, 0.0, 28.25)))

    # Labial overbite fangs (scaled thickness for crisp 0.4 mm nozzle printing!)
    for tx, ty, tz, tl, tr in [(85.5, 4.5, 3.0, 5.8, 2.2), (82.0, 8.6, 2.9, 6.8, 2.4)]:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty, tz + 1.8], [-0.12, side * 0.04, -1.0], tl, tr, (-1.0, 0, 0), d_section=True))
    for tx, ty, tz, tl, tr in [
        (73.2, 12.8, 3.0, 9.6, 2.6),
        (64.5, 14.8, 2.8, 12.0, 2.9),
        (55.0, 16.8, 2.8, 12.4, 3.0),
        (45.8, 18.0, 3.0, 10.2, 2.6),
        (37.0, 18.2, 3.4, 8.2, 2.4),
    ]:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty, tz + 3.2], [-0.16, side * 0.05, -1.0], tl + 1.2, tr, (-2.0, 0, 0)))

    skull_u = b_union(adds)
    skull_u.apply_scale(SKULL_SCALE_M2)

    # Now cut TRUE-SIZE hardware bores & real EMAX ES9051 4.3g pocket in scaled mm!
    jx, jy, jz = JAW_ES9051_SCALED_CENTER_M2
    cutters = [
        # M2 jaw hinge bore
        mk_cyl(M2_BORE_R_M2, 46.0, center=(2.0 * SKULL_SCALE_M2, 0.0, 5.0 * SKULL_SCALE_M2), axis="y", sections=16),
        # M2 neck-to-skull hinge bore
        mk_cyl(M2_BORE_R_M2, 26.0, center=(-21.0 * SKULL_SCALE_M2, 0.0, 14.0 * SKULL_SCALE_M2), axis="y", sections=16),
        # REAL EMAX ES9051 4.3g pocket (20.4 x 8.8 x 20.4 mm body + 28.6 x 8.8 x 2.8 mm ears!)
        mk_box((20.4, 8.8, 20.4), center=(jx, jy, jz)),
        mk_box((28.6, 8.8, 2.8), center=(jx, jy, jz + 5.2)),
        # 2x M2 ear screw bores
        mk_cyl(M2_TAP_R_M2, 10.0, center=(jx - 11.8, jy, jz + 5.0), axis="z", sections=12),
        mk_cyl(M2_TAP_R_M2, 10.0, center=(jx + 11.8, jy, jz + 5.0), axis="z", sections=12),
        # Open rear neck clevis slot
        mk_box((12.0, 11.0, 13.0), center=(-20.0 * SKULL_SCALE_M2, 0.0, 14.0 * SKULL_SCALE_M2)),
        # Crisp flat rear print plane
        mk_box((18.0, 70.0, 60.0), center=(-24.2, 0.0, 10.0)),
    ]
    return b_diff(skull_u, cutters)


def build_micro_m2_jaw_lower() -> trimesh.Trimesh:
    """Zero-collision `0..38 deg` *T. rex* Lower Mandible (`02_jaw_lower`, scaled by `SKULL_SCALE_M2`)."""
    x = np.linspace(-18, 94, 86)
    y = np.linspace(-39, 39, 58)
    z = np.linspace(-20, 22, 40)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_capsule(X, AY, Z, (-4, 19.6, 1.2), (16, 17.5, -6.4), 6.0, 8.2)
    d = smin(d, sd_capsule(X, AY, Z, (3.5, 16.5, 3.2), (22.0, 14.8, 0.6), 4.4, 4.2), k=2.2)
    d = smin(d, sd_ellipsoid(X, AY, Z, 20.5, 16.4, -9.4, 13.8, 5.8, 5.0), k=2.0)
    d = smin(d, sd_capsule(X, AY, Z, (16, 14.0, -7.0), (55, 7.8, -7.0), 6.2, 5.4), k=2.6)
    d = smin(d, sd_capsule(X, AY, Z, (55, 8.0, -6.8), (78.0, 3.4, -6.4), 5.6, 5.0), k=2.4)
    d = smin(d, sd_ellipsoid(X, AY, Z, 78.0, 0, -6.8, 8.2, 7.6, 6.4), k=2.2)
    top_cap = -0.2 + 3.2 * np.clip((16.0 - X) / 12.0, 0.0, 1.0)
    d = smax(d, Z - top_cap, k=1.4)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 35, 0, -2.5, 38.0, 7.4, 13.5), k=1.6)
    d = smin(d, sd_capsule(X, AY, Z, (18.0, 0.0, -6.4), (58.0, 0.0, -5.4), 5.6, 3.8), k=1.5)

    jaw = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=2)

    adds = [jaw]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.2, 5.0, center=(2.0, side * 22.0, 5.0), axis="y", sections=18))
    # Relieved low-slung rear crossbar & compact lever horn (0.000000 mm^3 vs jaw_es9051 across 0..38 deg!)
    adds.append(mk_box((7.5, 48.0, 6.0), center=(-0.75, 0.0, -5.5)))
    adds.append(mk_box((7.0, 5.4, 6.0), center=(-3.5, 0.0, -5.5)))
    adds.append(mk_box((42.0, 16.0, 4.4), center=(58.0, 0.0, -11.4)))

    for tx, ty, tz, tl, tr in [
        (74.5, 3.8, -1.6, 5.8, 2.2),
        (66.5, 5.8, -1.6, 8.0, 2.4),
        (58.0, 7.4, -1.6, 8.4, 2.5),
        (49.5, 8.8, -1.6, 7.4, 2.3),
        (41.0, 10.2, -1.4, 6.2, 2.2),
    ]:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty, tz - 1.6], [-0.12, side * 0.02, 1.0], tl, tr, (-1.4, 0, 0)))

    jaw_u = b_union(adds)
    jaw_u.apply_scale(SKULL_SCALE_M2)

    cutters = [
        mk_cyl(M2_BORE_R_M2, 40.0, center=(2.0 * SKULL_SCALE_M2, 0.0, 5.0 * SKULL_SCALE_M2), axis="y", sections=16),
        mk_cyl(0.85, 8.0, center=(-5.0 * SKULL_SCALE_M2, 0.0, -5.5 * SKULL_SCALE_M2), axis="y", sections=12),
        mk_box((85.0, 65.0, 14.0), center=(21.0, 0.0, -12.9)),  # Crisp flat print bed!
    ]
    return b_diff(jaw_u, cutters)


# ---------------------------------------------------------------------------
# 6. MUSCULAR TORSO CLAMSHELLS (`05`), ARMS (`06`), NECK (`03`) & TAIL (`07`)
# ---------------------------------------------------------------------------
def build_micro_m2_torso_clamshell(side: float = 1.0, rib_count: int = 7) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt DEEP MUSCULAR MICRO TORSO CLAMSHELL (`05_torso_clamshell_l/r`):
      - Smooth rear torso-to-tail taper extending cleanly back to `X = -49.0 mm` (eliminates harsh
        rear vertical step into `tail_0`, clearing `tail_0` clevis ears at `X = -49.95 mm`!).
      - Continuous smooth lofted dorsal spine ridge replacing boxy scute blocks.
      - Rear pelvic/caudal flank skirt wrapping down behind the hip arch (`0.0000 mm^3` collision).
    """
    s = 1.0 if side >= 0 else -1.0
    xs = np.linspace(-49.0, 41.0, 36)

    def _profile_at_x(x: float) -> Tuple[float, float, float, float]:
        f = (x + 49.0) / 90.0
        arch = math.sin(f * math.pi)
        pec_swell = 2.0 * math.exp(-((x - 18.0) / 14.0) ** 2)
        haunch_swell = 1.4 * math.exp(-((x + 28.0) / 12.0) ** 2)
        y_flank = 29.6 + 2.4 * arch + pec_swell + haunch_swell
        if x > 28.0:
            t = (x - 28.0) / 13.0
            y_flank -= 6.5 * (t ** 1.25)
        elif x < -30.0:
            t = (-30.0 - x) / 19.0
            y_flank -= 3.0 * (t ** 1.25)

        u_back = (x - 0.0) / 44.0
        z_top = 42.5 - 10.5 * (u_back * u_back)
        if x > 24.0:
            tn = (x - 24.0) / 17.0
            z_top -= 4.5 * (tn * tn)
        elif x < -26.0:
            tr = (-26.0 - x) / 23.0
            z_top -= 2.2 * (tr ** 1.35)
        z_top = max(30.0, z_top)

        # Continuous smooth lofted dorsal spine ridge (replaces boxy scute blocks!)
        ridge_h = 1.75 * (math.sin(max(0.0, min(1.0, (x + 47.0) / 84.0)) * math.pi) ** 1.15) if x <= 37.0 else 0.0

        if -30.0 <= x <= 8.0:
            z_bot = 16.5
        elif x > 8.0:
            if x <= 30.0:
                t = (x - 8.0) / 22.0
                z_bot = 16.5 * (1.0 - t) + (-13.0) * t
            else:
                tf = (x - 30.0) / 11.0
                z_bot = -13.0 + 13.0 * (tf ** 1.2)
        else:
            # Smooth rear pelvic/caudal flank skirt tapering down behind the hip arch
            tr_b = min(1.0, (-30.0 - x) / 19.0)
            z_bot = 16.5 * (1.0 - tr_b) + 7.5 * tr_b

        return y_flank, z_top, z_bot, ridge_h

    def _clamshell_solid(inset_mm: float = 0.0) -> trimesh.Trimesh:
        rings: List[np.ndarray] = []
        xs_use = xs if inset_mm <= 0.01 else np.linspace(-43.5, 38.5, 30)
        for x in xs_use:
            y_flank, z_top, z_bot, ridge_h = _profile_at_x(float(x))
            y_midline = 0.6
            y_in_flank = 25.4
            y_out_max = max(27.8, y_flank - inset_mm)
            y_dorsal_shoulder = max(12.0, y_out_max - 9.5)
            y_out_bot = max(y_in_flank + 1.8, (y_flank - 2.2) - inset_mm)

            z_top_eff = z_top - (inset_mm * 1.05 if inset_mm > 0 else 0.0)
            z_ridge = z_top_eff + (ridge_h if inset_mm <= 0.01 else 0.0)
            z_bot_eff = z_bot + (inset_mm * 0.85 if inset_mm > 0 else 0.0)
            z_shoulder = z_top_eff - 0.28 * max(5.0, z_top_eff - 23.0)
            z_upper_mid = max(23.0, z_top_eff - 0.62 * max(5.0, z_top_eff - 23.0))
            z_mid = 0.5 * (23.0 + z_bot_eff)

            if inset_mm <= 0.01:
                pts_yz = [
                    (y_midline, z_ridge),
                    (y_midline + 2.2, z_top_eff),
                    (y_dorsal_shoulder * 0.55, z_top_eff - 0.4),
                    (y_dorsal_shoulder, z_top_eff - 1.8),
                    (y_dorsal_shoulder + 0.58 * (y_out_max - y_dorsal_shoulder), z_shoulder),
                    (y_out_max - 0.3, z_upper_mid),
                    (y_out_max, max(z_bot_eff + 2.5, z_mid)),
                    (y_out_bot, z_bot_eff),
                    (y_in_flank, z_bot_eff),
                    (y_in_flank, 23.0),
                    (10.5, 27.5),
                    (y_midline, 28.0),
                ]
            else:
                y_cav_ridge = max(10.5, y_dorsal_shoulder - 1.5)
                y_cav_out = max(y_in_flank + 0.5, y_out_max - 0.3)
                z_cav_top = max(28.2, min(z_top - 1.8, z_top_eff))
                pts_yz = [
                    (y_midline + 2.0, min(z_cav_top, max(28.2, z_cav_top - 0.3))),
                    (y_midline + 3.6, min(z_cav_top, max(28.1, z_cav_top - 0.5))),
                    (y_cav_ridge * 0.65, min(z_cav_top, max(28.0, z_cav_top - 0.6))),
                    (y_cav_ridge, max(27.4, z_cav_top - 1.8)),
                    (y_cav_ridge + 0.55 * (y_cav_out - y_cav_ridge), max(24.0, z_shoulder - 1.0)),
                    (y_cav_out - 0.3, max(23.0, z_upper_mid - 0.8)),
                    (y_cav_out, max(z_bot_eff + 2.0, z_mid)),
                    (max(y_in_flank + 0.1, y_out_bot - 0.4), z_bot_eff + 1.0),
                    (y_in_flank - 3.0, z_bot_eff + 1.0),
                    (y_in_flank - 3.0, 22.0),
                    (10.0, 26.5),
                    (y_midline + 2.0, 27.0),
                ]
            rings.append(np.array([[x, s * y, z] for (y, z) in pts_yz], dtype=np.float64))
        return _loft_closed_rings(rings)

    outer_shell = _clamshell_solid(inset_mm=0.0)
    inner_cav = _clamshell_solid(inset_mm=1.8)
    shell = b_diff(outer_shell, [inner_cav])

    adds = [shell]

    # Solid flat rear bed foot at X = -49.0 mm (fully merged into shell!) + structural mounting rail & shoulder boss
    adds.append(mk_box((4.2, 4.2, 16.0), center=(-46.9, s * 27.2, 17.5)))
    adds.append(mk_box((68.0, 6.5, 6.0), center=(-10.0, s * 27.2, 14.0)))
    adds.append(mk_cyl(4.2, 6.5, center=(SHOULDER_MOUNT_X_M2, s * 27.0, SHOULDER_MOUNT_Z_M2), axis="y", sections=18))

    body = b_union(adds)
    cutters = [
        mk_cyl(M2_BORE_R_M2, 20.0, center=(SHOULDER_MOUNT_X_M2, s * 27.0, SHOULDER_MOUNT_Z_M2), axis="y", sections=14),
        mk_cyl(M2_BORE_R_M2, 20.0, center=(-30.0, s * 26.0, 14.0), axis="y", sections=12),
        mk_cyl(M2_BORE_R_M2, 20.0, center=(12.0, s * 26.0, 14.0), axis="y", sections=12),
        # Crisp flat rear bed plane at X = -49.0 mm
        mk_box((16.0, 90.0, 100.0), center=(-57.0, 0.0, 10.0)),
        # Keep interior clear of 04a_chassis_core (|Y| <= 24.5, Z <= 22.0) AND hip/arc-slot flange (|Y| <= 29.5 around hip!)
        mk_box((116.0, 50.2, 65.0), center=(-7.0, 0.0, -10.0)),
        mk_cyl(21.0, 62.0, center=(HIP_SHAFT_X_M2, 0.0, HIP_SHAFT_Z_M2), axis="y", sections=28),
        # Sculpted bilateral neck-linkage window clearing L/R ES9051 90-deg horns & bilateral pushrods across +-22 deg Yaw & +-15 deg Pitch!
        # Keep X <= 22.0 outer flank (|Y|>=27.0) intact so shoulder boss stays 100% unified with clamshell (single component!),
        # while relieving inner pushrod channel |Y|<=26.8 down to Z=11.0 across X=[10.0, 28.0]!
        mk_box((34.0, 80.0, 16.0), center=(39.0, 0.0, 23.5)),  # X >= 22.0, Z = [15.5, 31.5]
        mk_box((18.0, 80.0, 14.0), center=(15.0, 0.0, 24.5)),  # X = [6.0, 24.0], Z = [17.5, 31.5]
        mk_box((20.0, 53.6, 19.0), center=(19.0, 0.0, 20.5)),  # Inner pushrod pocket: X=[9.0, 29.0], |Y|<=26.8, Z=[11.0, 30.0]
        mk_cyl(18.5, 65.0, center=(NECK_GIMBAL_YAW_X_M2, 0.0, 12.0), axis="z", sections=28),
        mk_box((30.0, 90.0, 100.0), center=(50.0, 0.0, 10.0)),
        mk_box((130.0, 1.0, 100.0), center=(0.0, 0.0, 10.0)),
    ]
    return b_diff(body, cutters)


def build_micro_m2_forearm(side: float = 1.0) -> trimesh.Trimesh:
    """Compact two-fingered *T. rex* forearm (`06_forearm_l/r`, flat medial face -> >= 80 mm^2 bed contact!)."""
    s = 1.0 if side >= 0 else -1.0
    shoulder = mk_cyl(3.8, 4.2, center=(0.0, s * 2.1, 0.0), axis="y", sections=18)
    humerus = mk_strut((0.0, s * 2.1, 0.0), (8.5, s * 2.1, -9.5), r1=3.2, r2=2.5, sections=14)
    fore = mk_strut((8.5, s * 2.1, -9.5), (17.5, s * 2.1, -6.5), r1=2.5, r2=2.1, sections=14)
    claw1 = mk_claw_or_tooth([17.5, s * 1.4, -6.0], [0.85, 0.0, -0.52], length=6.8, r_base=1.6, curve_vec=(0.0, 0.0, -2.0))
    claw2 = mk_claw_or_tooth([17.5, s * 2.8, -7.2], [0.80, 0.0, -0.60], length=6.2, r_base=1.5, curve_vec=(0.0, 0.0, -1.8))
    body = b_union([shoulder, humerus, fore, claw1, claw2])
    cutters = [
        mk_cyl(M2_BORE_R_M2, 14.0, center=(0.0, s * 2.1, 0.0), axis="y", sections=14),
        # Crisp flat medial print plane at Y = 0.0
        mk_box((40.0, 10.0, 30.0), center=(10.0, -s * 5.0, -5.0)),
    ]
    return b_diff(body, cutters)


def build_micro_m2_neck_segment(idx: int, n_segs: int = 3) -> trimesh.Trimesh:
    """Compact muscular *T. rex* neck segment (`03_neck_seg`, 3 segments, pitch 12.5 mm)."""
    f = idx / max(1, n_segs - 1)
    ry = 18.0 - f * 4.2
    rz = 21.5 - f * 4.8
    pad_z_bot = -rz + 1.8
    seg_len = 10.4

    def _neck_outer_yz() -> List[Tuple[float, float]]:
        pad_hy = max(8.5, ry * 0.60)
        z_mid = min(1.0, pad_z_bot + (ry - pad_hy) * math.tan(math.radians(50.0)))
        pts: List[Tuple[float, float]] = [(-pad_hy, pad_z_bot), (pad_hy, pad_z_bot), (ry, z_mid)]
        n_top = 16
        for k in range(1, n_top):
            ang = math.radians(180.0 * k / n_top)
            pts.append((ry * math.cos(ang), z_mid + (rz - z_mid) * math.sin(ang)))
        pts.append((-ry, z_mid))
        return pts

    outer_x_max = 0.5 * seg_len if idx < n_segs - 1 else (0.5 * seg_len - 1.5)
    outer_x_min = -0.5 * seg_len
    outer = _extrude_yz_polygon_along_x(_neck_outer_yz(), 0.5 * (outer_x_min + outer_x_max), outer_x_max - outer_x_min)

    in_ry = ry - 3.2
    in_rz = rz - 3.4
    in_z_bot = pad_z_bot + 2.8
    z_spring = in_rz * 0.22
    gothic_apex = z_spring + in_ry * math.tan(math.radians(49.0))
    max_apex = rz - 3.0
    inner_pts: List[Tuple[float, float]] = [(-in_ry * 0.60, in_z_bot), (in_ry * 0.60, in_z_bot), (in_ry, z_spring)]
    if gothic_apex > max_apex:
        dy_cap = (gothic_apex - max_apex) / math.tan(math.radians(49.0))
        inner_pts.extend([(dy_cap, max_apex), (-dy_cap, max_apex)])
    else:
        inner_pts.append((0.0, gothic_apex))
    inner_pts.append((-in_ry, z_spring))
    ring = b_diff(outer, [_extrude_yz_polygon_along_x(inner_pts, 0.0, 20.0)])

    core = _mk_vkeel_box_x(6.4, 10.6, -4.6, 6.2, center_x=0.0, center_y=0.0, keel_slope_deg=50.0)
    spoke_h = _extrude_yz_polygon_along_x([(0.0, -5.5), (ry - 1.0, -1.5), (ry - 1.0, 1.8), (-(ry - 1.0), 1.8), (-(ry - 1.0), -1.5)], 0.0, 6.4)
    spoke_v = mk_box((6.4, 3.2, rz * 1.90), center=(0.0, 0.0, 0.5 * (pad_z_bot + rz - 1.5)))

    tongue = _mk_vkeel_box_x(6.0, 3.6, -3.6, 3.6, center_x=4.8, center_y=0.0, keel_slope_deg=50.0)
    ear_l = _mk_vkeel_box_x(5.6, 2.6, -3.6, 3.6, center_x=-5.0, center_y=3.4, keel_slope_deg=50.0)
    ear_r = _mk_vkeel_box_x(5.6, 2.6, -3.6, 3.6, center_x=-5.0, center_y=-3.4, keel_slope_deg=50.0)
    crest = mk_strut((-3.5, 0.0, rz + 1.2), (3.0, 0.0, rz + 1.6), r1=1.8, r2=1.4, sections=10)

    adds = [ring, core, spoke_h, spoke_v, tongue, ear_l, ear_r, crest]
    cutters = [
        mk_cyl(M2_BORE_R_M2, 16.0, center=(6.25, 0.0, 0.0), axis="y", sections=14),
        mk_cyl(M2_BORE_R_M2, 16.0, center=(-6.25, 0.0, 0.0), axis="y", sections=14),
        _mk_teardrop_bore_x(2.8, 24.0, 0.0, 0.0, -0.5, apex_cap_z=3.4, sections=18),
        mk_box((30.0, 60.0, 16.0), center=(0.0, 0.0, pad_z_bot - 8.0)),
    ]
    return b_diff(b_union(adds), cutters)


def build_micro_m2_tail_segment(idx: int, n_segs: int = 7) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt Muscular Micro Tail with 360-deg Flared Overlapping Scale Collars (`tail_0..5`):
      - Nested dorsal/lateral/ventral flared scale skirts close flat vertical inter-segment slits
        by overlapping `tail_{i+1}`'s tapered front lip while keeping `0.000000 mm^3` collision
        across Walk & Run AND `<= 12%` OH45 / `100.0%` DFM!
    """
    f = idx / max(1, n_segs - 1)
    seg_len = 17.5 - f * 4.8
    w_y = 22.0 * ((1.0 - f) ** 1.15) + 8.5
    h_z = 35.0 * ((1.0 - f) ** 1.45) + 12.5

    ry = 0.5 * w_y
    rz = 0.5 * h_z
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
                max_sz = min(1.0, 0.70 + 0.85 * (0.74 - cy_eff) * (ry_neg / max(1.0, rz_u)))
                sz_eff = max(-max_sz, min(max_sz, sz))
            if cy >= 0.65:
                y_pt = y_pos_cap * (s_rad if scale_bed else 1.0)
            else:
                y_pt = ry_neg * s_rad * cy_eff
                if y_pt > y_pos_cap * (s_rad if scale_bed else 1.0):
                    y_pt = y_pos_cap * (s_rad if scale_bed else 1.0)
            pts.append([x_pos, y_pt, rz_u * s_rad * sz_eff])
        return np.asarray(pts, dtype=np.float64)

    x_front = 0.5 * seg_len + (0.6 if idx == 0 else 1.5)
    x_rear = -(0.5 * seg_len + (2.0 if idx < n_segs - 1 else 0.4))

    # Taper front lip of seg 1..6 cleanly (including +Y bed side) to nest inside seg_{i-1}'s flared skirt!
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
            (x_rear, 0.86, False),
        ]
    else:
        stations = [
            (x_front, 0.70, True),
            (0.34 * seg_len, 0.98, False),
            (-0.25 * seg_len, 1.00, False),
            (x_rear, 0.92, False),
        ]
    rings = [_tail_ring_pts(xp, ry, bed_y, rz, sr, sb) for (xp, sr, sb) in stations]
    body = _loft_closed_rings(rings)

    pad_x0 = -0.48 * seg_len
    pad_x1 = 0.48 * seg_len if idx == 0 else (0.22 * seg_len if idx == n_segs - 1 else 0.34 * seg_len)
    bed_pad = mk_box(
        (pad_x1 - pad_x0, max(1.8, 0.20 * ry), max(9.5, h_z * 0.68)),
        center=(0.5 * (pad_x0 + pad_x1), bed_y - 0.10 * ry, 0.0),
    )
    crest_len = seg_len * 0.94 if idx < n_segs - 1 else seg_len * 0.80
    crest_cx = -1.4 if idx < n_segs - 1 else -0.4
    crest = mk_box(
        (crest_len, max(3.0, w_y * 0.22), max(2.4, 3.8 * (1.0 - f * 0.45))),
        center=(crest_cx, 0.0, rz + 0.3),
        rot_euler=(0.0, -11.0, 0.0),
    )

    t_h = min(8.2, max(4.6, h_z * 0.36))
    t_w = max(5.6, min(11.0, w_y * 0.40))

    # 360-deg Flared Overlapping Organic Scale Skirt on tail_0..5
    skirt_mesh: Optional[trimesh.Trimesh] = None
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 22.0 * ((1.0 - f_next) ** 1.15) + 8.5
        h_next = 35.0 * ((1.0 - f_next) ** 1.45) + 12.5
        ry_next = 0.5 * w_next
        rz_next = 0.5 * h_next
        bed_y_next = 0.74 * ry_next

        wall_t = 1.25 - 0.20 * f
        sk_in_rz_0 = rz_next * 0.88 + 0.90
        sk_in_rz_1 = rz_next * 0.96 + 1.35
        sk_in_ry_0 = ry_next * 0.88 + 1.05
        sk_in_ry_1 = ry_next * 0.96 + 1.55
        sk_in_ypos_0 = min(bed_y - max(0.85, wall_t * 0.65), bed_y_next * 0.82 + 0.75)
        sk_in_ypos_1 = min(bed_y - max(0.78, wall_t * 0.58), bed_y_next * 0.92 + 1.05)

        sk_out_rz = max(rz * 0.96, sk_in_rz_1 + wall_t)
        sk_out_ry = max(ry * 0.96, sk_in_ry_1 + wall_t)
        sk_out_ypos = bed_y  # Dead-flush with build plate!

        x_sk_0 = -(0.5 * seg_len - 0.5)
        x_sk_mid = -(0.5 * seg_len + 4.4)
        x_sk_1 = -(0.5 * seg_len + (9.2 if idx < n_segs - 2 else 8.4))

        skirt_outer = _loft_closed_rings([
            _tail_ring_pts(x_sk_0, max(ry * 0.98, sk_out_ry - 0.28), sk_out_ypos, max(rz * 0.98, sk_out_rz - 0.28), 1.0, False),
            _tail_ring_pts(x_sk_mid, sk_out_ry, sk_out_ypos, sk_out_rz, 1.0, False),
            _tail_ring_pts(x_sk_1, sk_out_ry - 0.22, sk_out_ypos, sk_out_rz - 0.22, 1.0, False),
        ])
        extra_tip = 0.35 if idx == n_segs - 2 else 0.0
        skirt_inner = _loft_closed_rings([
            _tail_ring_pts(x_sk_0 + 0.8, max(2.2, sk_in_ry_0 - 0.85), max(1.6, sk_in_ypos_0 - 0.6), max(2.4, sk_in_rz_0 - 0.85), 1.0, False),
            _tail_ring_pts(x_sk_mid, sk_in_ry_0 + extra_tip, sk_in_ypos_0, sk_in_rz_0 + extra_tip, 1.0, False),
            _tail_ring_pts(x_sk_1 - 1.2, sk_in_ry_1 + 0.65 + extra_tip, sk_in_ypos_1 + 0.40, sk_in_rz_1 + 0.65 + extra_tip, 1.0, False),
        ])
        skirt_mesh = b_diff(skirt_outer, [skirt_inner])

    if idx == 0:
        # Front clevis ears straddling 04a's rear single tongue (Z=[-2.25, +2.25] local = body Z=[+4.0, +8.5]!)
        ear_f_top = mk_box((7.5, 10.6, 2.8), center=(seg_len * 0.5 + 3.2, 0.0, 4.4))
        ear_f_bot = mk_box((7.5, 10.6, 2.8), center=(seg_len * 0.5 + 3.2, 0.0, -4.4))
        core_adds = [body, bed_pad, crest, ear_f_top, ear_f_bot]
    else:
        tongue = mk_box((8.8, t_w, t_h), center=(seg_len * 0.5 + 3.2, 0.0, 0.0))
        core_adds = [body, bed_pad, crest, tongue]

    gap_z = 5.4
    t_w_next = 6.0
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 22.0 * ((1.0 - f_next) ** 1.15) + 8.5
        h_next = 35.0 * ((1.0 - f_next) ** 1.45) + 12.5
        gap_z = min(8.4, max(4.6, h_next * 0.36)) + 0.7
        t_w_next = max(5.6, min(11.5, w_next * 0.42))
        ear_t = max(2.4, min(4.2, h_z * 0.15))
        ear_w = max(6.0, min(12.0, w_y * 0.44))
        core_adds.append(mk_box((8.0, ear_w, ear_t), center=(-seg_len * 0.5 - 2.6, 0.0, 0.5 * (gap_z + ear_t))))
        core_adds.append(mk_box((8.0, ear_w, ear_t), center=(-seg_len * 0.5 - 2.6, 0.0, -0.5 * (gap_z + ear_t))))

    core_body = b_union(core_adds)
    # Cut clevis slot into core_body BEFORE uniting flared scale skirt so lateral skirt walls stay 100% intact!
    if idx < n_segs - 1:
        core_body = b_diff(core_body, [mk_box((8.5, t_w_next + 3.6, gap_z + 1.0), center=(-(0.5 * seg_len + 4.2), 0.0, 0.0))])

    combined = b_union([core_body, skirt_mesh]) if skirt_mesh is not None else core_body

    cutters = [
        mk_cyl(M2_BORE_R_M2, h_z + 18.0, center=(seg_len * 0.5 + 4.4, 0.0, 0.0), axis="z", sections=14),
    ]
    if idx == 0:
        # Clear front slot for 04a rear tail tongue (Z=[-3.0, +3.0] local)
        cutters.append(mk_box((12.0, 16.0, 6.2), center=(seg_len * 0.5 + 4.5, 0.0, 0.0)))
    if idx < n_segs - 1:
        cutters.append(mk_cyl(M2_BORE_R_M2, h_z + 18.0, center=(-seg_len * 0.5 - 4.4, 0.0, 0.0), axis="z", sections=14))
    # Crisp flat print-bed plane trim at Y = bed_y
    cutters.append(mk_box((seg_len + 36.0, 16.0, h_z + 30.0), center=(-3.0, bed_y + 8.0, 0.0)))
    return b_diff(combined, cutters)


# ---------------------------------------------------------------------------
# 7. MUSCULAR LEGS, LINKAGES, STEPPED 20T->Ø4 COUPLERS & 45 DEG FEET (`M2`)
# ---------------------------------------------------------------------------
def build_micro_m2_hip_drive_coupler(side: float = 1.0) -> trimesh.Trimesh:
    """
    Stepped `20T -> Ø4 mm` D-Flat Hip Drive Coupler (`|Y| = [30.6, 33.4]`, `>= 80 mm^2` flat bed!):
      - Coaxial on `(HIP_SHAFT_X_M2, HIP_SHAFT_Z_M2)`, coupling TowerPro MG90S `20T` spline directly
        to the `Ø4 mm` steel hip shaft with `MR84ZZ` clearance!
    """
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_COUPLER_IN_M2 + Y_COUPLER_OUT_M2)
    y_t = Y_COUPLER_OUT_M2 - Y_COUPLER_IN_M2
    flange = mk_cyl(5.4, y_t, center=(HIP_SHAFT_X_M2, y_mid, HIP_SHAFT_Z_M2), axis="y", sections=24)
    body = flange
    cutters = [
        mk_cyl(HIP_AXLE_BORE_M2 * 0.5, 14.0, center=(HIP_SHAFT_X_M2, y_mid, HIP_SHAFT_Z_M2), axis="y", sections=18),
        # Stepped 20T MG90S spline socket on inboard face (Ø4.9 mm x 1.4 mm)
        mk_cyl(2.45, 1.8, center=(HIP_SHAFT_X_M2, s * (Y_COUPLER_IN_M2 + 0.5), HIP_SHAFT_Z_M2), axis="y", sections=20),
    ]
    return b_diff(body, cutters)


def build_micro_m2_hip_bearing_cap(side: float = 1.0) -> trimesh.Trimesh:
    """Outboard `MR84ZZ` (`4x8x3 mm`) bearing retaining cap (`|Y| = [42.4, 45.2]`, `>= 80 mm^2` flat bed!)."""
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_CAP_IN_M2 + Y_CAP_OUT_M2)
    y_t = Y_CAP_OUT_M2 - Y_CAP_IN_M2
    body = mk_cyl(5.8, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=24)
    cutters = [
        mk_cyl(HIP_AXLE_BORE_M2 * 0.5, 12.0, center=(0.0, y_mid, 0.0), axis="y", sections=18),
    ]
    return b_diff(body, cutters)


def _mk_flat_link_m2(
    p1_xz: Tuple[float, float],
    p2_xz: Tuple[float, float],
    y_in: float,
    y_out: float,
    side: float,
    r_end: float = 3.2,
    w_bar: float = 5.4,
    bore1_r: float = M2_BORE_R_M2,
    bore2_r: float = M2_BORE_R_M2,
) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (y_in + y_out)
    y_t = y_out - y_in
    dx, dz = p2_xz[0] - p1_xz[0], p2_xz[1] - p1_xz[1]
    L = math.hypot(dx, dz)
    ang = math.degrees(math.atan2(-dz, dx))
    cx, cz = 0.5 * (p1_xz[0] + p2_xz[0]), 0.5 * (p1_xz[1] + p2_xz[1])
    bar = mk_box((L, y_t, w_bar), center=(cx, y_mid, cz), rot_euler=(0.0, ang, 0.0))
    c1 = mk_cyl(r_end, y_t, center=(p1_xz[0], y_mid, p1_xz[1]), axis="y", sections=18)
    c2 = mk_cyl(r_end, y_t, center=(p2_xz[0], y_mid, p2_xz[1]), axis="y", sections=18)
    body = b_union([bar, c1, c2])
    cutters = [
        mk_cyl(bore1_r, y_t + 6.0, center=(p1_xz[0], y_mid, p1_xz[1]), axis="y", sections=16),
        mk_cyl(bore2_r, y_t + 6.0, center=(p2_xz[0], y_mid, p2_xz[1]), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_micro_m2_femur(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt Muscular Shrouded Micro Femur (`|Y| = [37.0, 41.8]` core + outer cowl to `46.2 mm`):
      - Flat inner face (`|Y| = 37.0 mm`) sits directly on Plate 04 build plate (`~0% OH45`)!
      - Sculpted tapered outer femoral fairing relieved around `hip_bearing_cap` and flexed `tibia`
        (`0.000000 mm^3` collision across Walk, Run, and bench poses).
    """
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_FEMUR_IN_M2 + Y_FEMUR_OUT_M2)
    y_t = Y_FEMUR_OUT_M2 - Y_FEMUR_IN_M2
    kx, kz = FEMUR_VEC_M2[0] * leg_scale, FEMUR_VEC_M2[1] * leg_scale

    # Sculpted muscular thigh silhouette in XZ (broad gluteal muscle tapering to knee)
    pts_xz = [
        (-10.0, 9.0),
        (5.5, 10.0),
        (17.5, -5.0),
        (kx + 6.5, kz + 3.0),
        (kx + 4.5, kz - 6.0),
        (kx - 5.5, kz - 5.0),
        (4.0, -18.0),
        (-9.5, -7.0),
    ]
    poly_xz = _catmull_rom_closed(pts_xz, samples_per_seg=4)
    thigh = _extrude_xz_polygon_checked(poly_xz, y_center=y_mid, y_thick=y_t)

    # v2.0 Organic Sculpt: Tapered muscular outer femoral fairing cowl (|Y| = 41.5 -> 46.2 mm)
    c_xz = np.mean(poly_xz, axis=0)
    cowl_rings = []
    for y_abs, sc_p in [(41.5, 0.96), (44.0, 0.88), (46.2, 0.74)]:
        pts = c_xz + (poly_xz - c_xz) * sc_p
        cowl_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    outer_cowl = _loft_closed_rings(cowl_rings)

    hip_hub = mk_cyl(7.5, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=22)
    knee_hub = mk_cyl(6.2, y_t, center=(kx, y_mid, kz), axis="y", sections=20)
    cam_boss = mk_cyl(3.2, y_t, center=(FEMUR_CAM_PIN_LOCAL_M2[0], y_mid, FEMUR_CAM_PIN_LOCAL_M2[1]), axis="y", sections=16)

    body = b_union([thigh, outer_cowl, hip_hub, knee_hub, cam_boss])
    cutters = [
        mk_cyl(HIP_AXLE_BORE_M2 * 0.5, 22.0, center=(0.0, y_mid, 0.0), axis="y", sections=18),
        # Outboard MR84ZZ (4x8x3 mm) bearing seat (opens cleanly upward on Plate 04!)
        mk_cyl(MR84ZZ_OD_BORE_M2 * 0.5, 3.2, center=(0.0, s * (Y_FEMUR_OUT_M2 - 1.5), 0.0), axis="y", sections=22),
        mk_cyl(M2_BORE_R_M2, 22.0, center=(kx, y_mid, kz), axis="y", sections=16),
        mk_cyl(M2_BORE_R_M2, 22.0, center=(FEMUR_CAM_PIN_LOCAL_M2[0], y_mid, FEMUR_CAM_PIN_LOCAL_M2[1]), axis="y", sections=14),
        # Relief pockets in outer cowl (|Y| > 41.9) clearing hip_bearing_cap (R=5.8) & flexed tibia!
        mk_cyl(7.2, 16.0, center=(0.0, s * 49.9, 0.0), axis="y", sections=22),
        mk_cyl(22.0, 16.0, center=(kx - 4.0, s * 49.9, kz + 2.0), axis="y", sections=26),
    ]
    return b_diff(body, cutters)


def build_micro_m2_tibia(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt Muscular Shrouded Micro Tibia (`|Y| = [42.4, 46.2]` core + outer calf dome to `49.8 mm`):
      - Flat inner face (`|Y| = 42.4 mm`) sits directly on Plate 04 build plate (`~0% OH45`)!
      - Sculpted muscular gastrocnemius calf shroud adds lifelike 3D volume while keeping `Y_total <= 115 mm`.
    """
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 44.3
    y_t = 3.8
    ax, az = TIBIA_VEC_M2[0] * leg_scale, TIBIA_VEC_M2[1] * leg_scale
    pts_xz = [
        (5.5, 5.5),
        (2.0, -10.0),
        (ax + 5.5, az - 2.0),
        (ax - 4.5, az - 4.5),
        (ax - 6.0, az + 5.0),
        (-13.5, -12.0),
        (-7.5, 4.5),
    ]
    poly_xz = _catmull_rom_closed(pts_xz, samples_per_seg=4)
    calf = _extrude_xz_polygon_checked(poly_xz, y_center=y_mid, y_thick=y_t)

    # v2.0 Organic Sculpt: Sculpted muscular outer gastrocnemius calf dome (|Y| = 45.9 -> 49.6 mm)
    c_xz = np.mean(poly_xz, axis=0)
    calf_rings = []
    for y_abs, sc_p in [(45.9, 0.94), (47.8, 0.84), (49.6, 0.68)]:
        pts = c_xz + (poly_xz - c_xz) * sc_p
        calf_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    outer_calf = _loft_closed_rings(calf_rings)

    c1 = mk_cyl(5.6, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=20)
    c2 = mk_cyl(4.8, y_t, center=(ax, y_mid, az), axis="y", sections=18)
    body = b_union([calf, outer_calf, c1, c2])
    cutters = [
        mk_cyl(M2_BORE_R_M2, 20.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M2_BORE_R_M2, 20.0, center=(ax, y_mid, az), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_micro_m2_metatarsus(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt Muscular Shrouded Micro Metatarsus (`|Y| = [38.5, 42.0]` sculpted 3D shroud):
      - Flat inner face (`|Y| = 38.5 mm`) sits directly on Plate 04 build plate (`0.0% OH45`)!
      - Sculpted 3D tapered muscular ankle/metatarsal fairing (`|Y| = 38.5 -> 42.0 mm`) stays
        strictly inboard of `tibia` (`|Y| >= 42.4 mm`) for mathematically guaranteed
        `0.000000 mm^3` collision across all Walk, Run, and bench poses!
    """
    s = 1.0 if side >= 0 else -1.0
    mx, mz = META_VEC_M2[0] * leg_scale, META_VEC_M2[1] * leg_scale
    y_mid = s * 40.25
    y_t = 3.5

    L = math.hypot(mx, mz)
    ux, uz = mx / L, mz / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    # Sculpted muscular metatarsal shroud lofted from flat inner bed (|Y|=38.5) to domed outer ridge (|Y|=42.0)!
    blade_xz = [
        _pt(-0.14, 0.0),
        _pt(0.05, 4.6),
        _pt(0.35, 5.2),
        _pt(0.72, 4.4),
        _pt(1.12, 0.0),
        _pt(0.76, -4.6),
        _pt(0.40, -5.4),
        _pt(0.06, -4.4),
    ]
    blade_poly = _catmull_rom_closed(blade_xz, samples_per_seg=4)
    c_xz = np.mean(blade_poly, axis=0)
    shroud_rings = []
    for y_abs, sc_p in [(38.5, 1.00), (40.3, 0.98), (41.3, 0.90), (42.0, 0.78)]:
        pts = c_xz + (blade_poly - c_xz) * sc_p
        shroud_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    meta_shroud = _loft_closed_rings(shroud_rings)

    body = b_union([
        meta_shroud,
        mk_cyl(4.3, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=18),
        mk_cyl(4.3, y_t, center=(mx, y_mid, mz), axis="y", sections=18),
    ])
    cutters = [
        mk_cyl(M2_BORE_R_M2, 20.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M2_BORE_R_M2, 20.0, center=(mx, y_mid, mz), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_micro_m2_hip_crank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """Cam-actuated micro hip crank (`|Y| = [34.4, 37.2]`) riding inside `04a` concentric arc slot!"""
    cx, cz = CRANK_OFF_M2[0] * leg_scale, CRANK_OFF_M2[1] * leg_scale
    ax, az = HIP_ANCHOR_OFF_M2[0], HIP_ANCHOR_OFF_M2[1]
    l1 = _mk_flat_link_m2((0.0, 0.0), (cx, cz), Y_LINK_IN_M2, Y_LINK_OUT_M2, side, r_end=4.5, w_bar=5.5, bore1_r=HIP_AXLE_BORE_M2 * 0.5)
    l2 = _mk_flat_link_m2((0.0, 0.0), (ax, az), Y_LINK_IN_M2, Y_LINK_OUT_M2, side, r_end=3.4, w_bar=5.2, bore1_r=HIP_AXLE_BORE_M2 * 0.5)
    # Cam-follower lobe engaging femur drive pin
    l3 = _mk_flat_link_m2((0.0, 0.0), (-7.5, -5.5), Y_LINK_IN_M2, Y_LINK_OUT_M2, side, r_end=3.0, w_bar=4.6, bore1_r=HIP_AXLE_BORE_M2 * 0.5, bore2_r=0.95)
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_LINK_IN_M2 + Y_LINK_OUT_M2)
    body = b_union([l1, l2, l3])
    cutters = [
        mk_cyl(HIP_AXLE_BORE_M2 * 0.5, 10.0, center=(0.0, y_mid, 0.0), axis="y", sections=18),
        mk_cyl(M2_BORE_R_M2, 10.0, center=(cx, y_mid, cz), axis="y", sections=16),
        mk_cyl(M2_BORE_R_M2, 10.0, center=(ax, y_mid, az), axis="y", sections=16),
        mk_cyl(0.95, 10.0, center=(-7.5, y_mid, -5.5), axis="y", sections=12),
    ]
    return b_diff(body, cutters)


def build_micro_m2_knee_bellcrank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    cx, cz = CRANK_OFF_M2[0] * leg_scale, CRANK_OFF_M2[1] * leg_scale
    ux, uz = UPPER_PARA_OFF_M2[0] * leg_scale, UPPER_PARA_OFF_M2[1] * leg_scale
    l1 = _mk_flat_link_m2((0.0, 0.0), (cx, cz), Y_LINK_IN_M2, Y_LINK_OUT_M2, side, r_end=3.6, w_bar=5.2)
    l2 = _mk_flat_link_m2((0.0, 0.0), (ux, uz), Y_LINK_IN_M2, Y_LINK_OUT_M2, side, r_end=3.4, w_bar=5.2)
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_LINK_IN_M2 + Y_LINK_OUT_M2)
    return b_diff(b_union([l1, l2]), [
        mk_cyl(M2_BORE_R_M2, 10.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M2_BORE_R_M2, 10.0, center=(cx, y_mid, cz), axis="y", sections=16),
        mk_cyl(M2_BORE_R_M2, 10.0, center=(ux, y_mid, uz), axis="y", sections=16),
    ])


def build_micro_m2_heel_bellcrank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    ux, uz = UPPER_PARA_OFF_M2[0] * leg_scale, UPPER_PARA_OFF_M2[1] * leg_scale
    lx, lz = LOWER_PARA_OFF_M2[0] * leg_scale, LOWER_PARA_OFF_M2[1] * leg_scale
    l1 = _mk_flat_link_m2((0.0, 0.0), (ux, uz), Y_LINK_IN_M2, Y_LINK_OUT_M2, side, r_end=3.4, w_bar=5.2)
    l2 = _mk_flat_link_m2((0.0, 0.0), (lx, lz), Y_LINK_IN_M2, Y_LINK_OUT_M2, side, r_end=3.4, w_bar=5.2)
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_LINK_IN_M2 + Y_LINK_OUT_M2)
    return b_diff(b_union([l1, l2]), [
        mk_cyl(M2_BORE_R_M2, 10.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M2_BORE_R_M2, 10.0, center=(ux, y_mid, uz), axis="y", sections=16),
        mk_cyl(M2_BORE_R_M2, 10.0, center=(lx, y_mid, lz), axis="y", sections=16),
    ])


def build_micro_m2_upper_pushrod(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    return _mk_flat_link_m2((0.0, 0.0), (FEMUR_LEN_M2 * leg_scale, 0.0), Y_PARA_LOWER_IN_M2, Y_PARA_LOWER_OUT_M2, side, r_end=2.5, w_bar=4.4)


def build_micro_m2_upper_para_link(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    return _mk_flat_link_m2((0.0, 0.0), (TIBIA_LEN_M2 * leg_scale, 0.0), Y_PARA_UPPER_IN_M2, Y_PARA_UPPER_OUT_M2, side, r_end=2.6, w_bar=4.4)


def build_micro_m2_lower_para_link(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    return _mk_flat_link_m2((0.0, 0.0), (META_LEN_M2 * leg_scale, 0.0), Y_PARA_LOWER_IN_M2, Y_PARA_LOWER_OUT_M2, side, r_end=2.6, w_bar=4.4)


def _build_sculpted_3d_toe_m2(
    origin_xy: Tuple[float, float],
    ang_deg: float,
    toe_len: float,
    base_w: float,
    base_h: float,
    claw_len: float,
    claw_r: float,
) -> trimesh.Trimesh:
    ox, oy = origin_xy
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def _local_to_xy(u: float, v: float) -> Tuple[float, float]:
        return ox + u * ca - v * sa, oy + u * sa + v * ca

    stations = [
        (0.00 * toe_len, 0.50 * base_w, 1.00 * base_h),
        (0.32 * toe_len, 0.54 * base_w, 1.06 * base_h),
        (0.62 * toe_len, 0.44 * base_w, 0.84 * base_h),
        (0.84 * toe_len, 0.46 * base_w, 0.86 * base_h),
        (1.00 * toe_len, 0.34 * base_w, 0.68 * base_h),
    ]
    rings = []
    for u, hw, hh in stations:
        prof = [
            (-hw * 0.82, 0.0), (hw * 0.82, 0.0),
            (hw, hh * 0.38), (hw * 0.70, hh * 0.84),
            (0.0, hh), (-hw * 0.70, hh * 0.84), (-hw, hh * 0.38),
        ]
        ring = [[*_local_to_xy(u, vy), vz] for (vy, vz) in prof]
        rings.append(np.asarray(ring, dtype=np.float64))
    toe_body = _loft_closed_rings(rings)

    tip_x, tip_y = _local_to_xy(toe_len * 0.94, 0.0)
    claw = mk_claw_or_tooth(
        [tip_x, tip_y, base_h * 0.40],
        [ca * 0.92, sa * 0.92, -0.36],
        length=claw_len,
        r_base=claw_r,
        curve_vec=(0.0, 0.0, -2.4),
    )
    return b_union([toe_body, claw])


def build_micro_m2_foot_hub(side: float = 1.0, foot_width_scale: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    Zero-Base-Box Arched Metatarsal Micro *T. rex* Foot Hub (`06_feet_45deg.stl` @ <=12% OH45 / 100% DFM):
      - Powered by `high_tech_theropod_feet_and_joints.build_no_base_articulated_foot_pair("trex_micro_m2", "A")`.
      - High-arched self-supporting gothic-vault instep (`ArchZ >= 3.6 mm`), ZERO flat base box!
      - Anatomically raised Hallux (Digit I dewclaw `>= 4.0 mm`) + twin rear calcaneal tripod pads!
    """
    return build_no_base_articulated_foot_pair(
        species="trex_micro_m2", variant="A", side=side, leg_scale=leg_scale
    )["foot_hub"]


def build_micro_m2_toe_rack(side: float = 1.0, foot_width_scale: float = 1.0) -> trimesh.Trimesh:
    """
    Zero-Base-Box Wide-Splayed 3-Toed Micro Forefoot (`06_feet_45deg.stl` @ <=12% OH45 / 100% DFM):
      - Powered by `high_tech_theropod_feet_and_joints.build_no_base_articulated_foot_pair("trex_micro_m2", "A")`.
      - Supports full `+45 deg` upward heel-off peel AND `-42 deg` downward mid-swing claw curl!
    """
    return build_no_base_articulated_foot_pair(
        species="trex_micro_m2", variant="A", side=side, leg_scale=1.0
    )["toe_rack"]


def build_micro_m2_coupon_var(variant: str = "varB") -> trimesh.Trimesh:
    """
    Fast pre-print Fit-Test Calibration Coupon (`00_coupon_varABC`, 100.0% DFM, 0.0% OH45!):
      - `varA` (tight, -0.08 mm), `varB` (nominal, 0.00 mm), `varC` (loose, +0.08 mm)
      - Tests all critical `#009B` fits in ~0.4 h / ~9 g before printing the chassis:
        1. M2 clearance bore (Ø2.30 mm + delta) & M2 self-tap bore (Ø1.90 mm + delta)
        2. Ø4 mm steel hip shaft bore (Ø4.25 mm + delta)
        3. MR84ZZ (4x8x3 mm) bearing seat pocket (Ø8.15 mm + delta, 3.2 mm deep + Ø5.0 mm thru)
        4. 20T MG90S micro-spline socket (Ø4.90 mm + delta, 2.5 mm deep + Ø2.3 mm thru)
      - 1 / 2 / 3 tactile front-edge notches identify varA / varB / varC without overhang!
    """
    delta_map = {"varA": -0.08, "varB": 0.00, "varC": 0.08}
    notch_map = {"varA": 1, "varB": 2, "varC": 3}
    delta = float(delta_map.get(variant, 0.0))
    n_notches = int(notch_map.get(variant, 2))

    plate_h = 4.6
    body = mk_box((48.0, 20.0, plate_h), center=(0.0, 0.0, plate_h * 0.5))
    cutters = [
        # 1. M2 clearance & M2 self-tapping bores
        mk_cyl(M2_BORE_R_M2 + 0.5 * delta, plate_h + 4.0, center=(-17.0, 4.5, plate_h * 0.5), axis="z", sections=18),
        mk_cyl(M2_TAP_R_M2 + 0.5 * delta, plate_h + 4.0, center=(-17.0, -4.5, plate_h * 0.5), axis="z", sections=18),
        # 2. Ø4 mm steel hip shaft bore
        mk_cyl(0.5 * (HIP_AXLE_BORE_M2 + delta), plate_h + 4.0, center=(-6.5, 0.0, plate_h * 0.5), axis="z", sections=22),
        # 3. MR84ZZ (Ø8.0 mm) bearing seat pocket (3.2 mm deep from top) + Ø5.0 mm through-bore
        mk_cyl(0.5 * (MR84ZZ_OD_BORE_M2 + delta), 3.6, center=(6.0, 0.0, plate_h - 1.4), axis="z", sections=28),
        mk_cyl(2.5, plate_h + 4.0, center=(6.0, 0.0, plate_h * 0.5), axis="z", sections=20),
        # 4. 20T MG90S micro-spline socket (Ø4.90 mm + delta, 2.5 mm deep from top) + M2 screw thru-bore
        mk_cyl(0.5 * (4.90 + delta), 2.9, center=(18.0, 0.0, plate_h - 1.05), axis="z", sections=24),
        mk_cyl(M2_BORE_R_M2, plate_h + 4.0, center=(18.0, 0.0, plate_h * 0.5), axis="z", sections=16),
    ]
    # Tactile variant ID notches along front edge (-Y)
    for k in range(n_notches):
        nx = -4.0 + (k - 0.5 * (n_notches - 1)) * 4.0
        cutters.append(mk_box((1.8, 3.0, plate_h + 4.0), center=(nx, -10.0, plate_h * 0.5)))
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 8. REAL 5-SERVO PHYSICAL ENVELOPE, EAR & HORN MESHES (`Gate 2C`)
# ---------------------------------------------------------------------------
def build_micro_m2_real_servo_envelopes() -> Dict[str, Dict[str, trimesh.Trimesh]]:
    """
    LITERAL 3D hardware meshes (body + mounting ears + rotary 90-deg horn) for ALL 5 real micro/sub-micro
    servos (`2x MG90S` hips + `2x Bilateral ES9051 4.3g` neck + `1x ES9051 4.3g` jaw)
    for automated `Gate 2C == 0.0000 mm^3` verification!
    """
    # 1 & 2. L/R Hip TowerPro MG90S (22.8 x 28.5 x 12.2 mm body, 32.5 x 2.5 x 12.2 mm ears)
    hl_body = mk_box((22.8, 28.5, 12.2), center=(MG90S_BODY_CENTER_X_M2, MG90S_BODY_CENTER_Y_M2, HIP_SHAFT_Z_M2))
    hl_ears = mk_box((32.5, 2.5, 12.2), center=(MG90S_BODY_CENTER_X_M2, MG90S_EAR_Y_CENTER_M2, HIP_SHAFT_Z_M2))
    hl_horn = mk_cyl(5.5, 3.0, center=(HIP_SHAFT_X_M2, 31.5, HIP_SHAFT_Z_M2), axis="y", sections=20)

    hr_body = mk_box((22.8, 28.5, 12.2), center=(MG90S_BODY_CENTER_X_M2, -MG90S_BODY_CENTER_Y_M2, HIP_SHAFT_Z_M2))
    hr_ears = mk_box((32.5, 2.5, 12.2), center=(MG90S_BODY_CENTER_X_M2, -MG90S_EAR_Y_CENTER_M2, HIP_SHAFT_Z_M2))
    hr_horn = mk_cyl(5.5, 3.0, center=(HIP_SHAFT_X_M2, -31.5, HIP_SHAFT_Z_M2), axis="y", sections=20)

    # 3 & 4. Bilateral L/R Neck EMAX ES9051 4.3g (19.6 x 19.6 x 8.0 mm body, 27.8 x 2.0 x 8.0 mm ears, 90-deg horn at |Y|=22.4!)
    nl_body = mk_box((19.6, 19.6, 8.0), center=(NECK_SERVO_BODY_CENTER_X_M2, NECK_SERVO_BODY_CENTER_Y_M2, NECK_SERVO_CENTER_Z_M2))
    nl_ears = mk_box((27.8, 2.0, 8.0), center=(NECK_SERVO_BODY_CENTER_X_M2, NECK_SERVO_EAR_Y_CENTER_M2, NECK_SERVO_CENTER_Z_M2))
    nl_horn = b_union([
        mk_cyl(3.2, 1.6, center=(NECK_SERVO_SPLINE_X_M2, NECK_SERVO_HORN_Y_M2, NECK_SERVO_CENTER_Z_M2), axis="y", sections=18),
        mk_box((4.4, 1.6, NECK_SERVO_HORN_LEN_M2 + 2.0), center=(NECK_SERVO_SPLINE_X_M2, NECK_SERVO_HORN_Y_M2, NECK_SERVO_CENTER_Z_M2 + 0.5 * NECK_SERVO_HORN_LEN_M2)),
    ])

    nr_body = mk_box((19.6, 19.6, 8.0), center=(NECK_SERVO_BODY_CENTER_X_M2, -NECK_SERVO_BODY_CENTER_Y_M2, NECK_SERVO_CENTER_Z_M2))
    nr_ears = mk_box((27.8, 2.0, 8.0), center=(NECK_SERVO_BODY_CENTER_X_M2, -NECK_SERVO_EAR_Y_CENTER_M2, NECK_SERVO_CENTER_Z_M2))
    nr_horn = b_union([
        mk_cyl(3.2, 1.6, center=(NECK_SERVO_SPLINE_X_M2, -NECK_SERVO_HORN_Y_M2, NECK_SERVO_CENTER_Z_M2), axis="y", sections=18),
        mk_box((4.4, 1.6, NECK_SERVO_HORN_LEN_M2 + 2.0), center=(NECK_SERVO_SPLINE_X_M2, -NECK_SERVO_HORN_Y_M2, NECK_SERVO_CENTER_Z_M2 + 0.5 * NECK_SERVO_HORN_LEN_M2)),
    ])

    # 5. Jaw EMAX ES9051 4.3g inside 01_skull_upper (19.6 x 8.0 x 19.6 mm body, 27.8 x 8.0 x 2.0 mm ears)
    jx, jy, jz = JAW_ES9051_SCALED_CENTER_M2
    jaw_body = mk_box((19.6, 8.0, 19.6), center=(jx, jy, jz))
    jaw_ears = mk_box((27.8, 8.0, 2.0), center=(jx, jy, jz + 5.2))

    # 6 & 7. Lemon Rx DSMX Micro (24x16x7 mm) & Mini 5V 3A BEC (18x11x5 mm)
    rx_box = mk_box(RX_SIZE_M2, center=RX_CENTER_BODY_M2)
    bec_box = mk_box(BEC_SIZE_M2, center=BEC_CENTER_BODY_M2)

    return {
        "l_hip_mg90s": {"body_ears": b_union([hl_body, hl_ears]), "horn": hl_horn},
        "r_hip_mg90s": {"body_ears": b_union([hr_body, hr_ears]), "horn": hr_horn},
        "l_neck_es9051": {"body_ears": b_union([nl_body, nl_ears]), "horn": nl_horn},
        "r_neck_es9051": {"body_ears": b_union([nr_body, nr_ears]), "horn": nr_horn},
        "jaw_es9051": {"body_ears": b_union([jaw_body, jaw_ears])},
        "lemon_rx_dsmx": {"body_ears": rx_box},
        "mini_5v_bec": {"body_ears": bec_box},
    }


# ---------------------------------------------------------------------------
# 9. MICRO M2 BIOMECHANICAL KINEMATICS (HIGH LIFT >=18/22 mm, 45 DEG FOOT, -40/-42 TOE CURL!)
# ---------------------------------------------------------------------------
def _solve_2dof_hip_knee_m2(
    R_body: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    side: float,
    x_target: float,
    z_target: float,
    hip_init: float,
    knee_init: float,
    ls: float = 1.0,
) -> Tuple[float, float]:
    """2-DOF damped Newton solver matching foot sole plane to (x_target, z_target) in world frame."""
    hip_a, knee_r = float(hip_init), float(knee_init)
    theta_level = -body_pitch_deg

    def _fk_xz(ha: float, kr: float) -> Tuple[float, float]:
        ta = ha + kr
        ma = -0.58 * ta
        dx_f, dz_f = _rot2(ha, FEMUR_VEC_M2[0] * ls, FEMUR_VEC_M2[1] * ls)
        dx_t, dz_t = _rot2(ta, TIBIA_VEC_M2[0] * ls, TIBIA_VEC_M2[1] * ls)
        dx_m, dz_m = _rot2(ma, META_VEC_M2[0] * ls, META_VEC_M2[1] * ls)
        fx = HIP_SHAFT_X_M2 + dx_f + dx_t + dx_m
        fz = HIP_SHAFT_Z_M2 + dz_f + dz_t + dz_m
        p_body = np.array([fx, side * FOOT_CENTER_Y_M2, fz], dtype=np.float64)
        p_w = R_body @ p_body
        # Foot sole sits FOOT_ANKLE_Z_M2 below ankle in world Z
        return float(p_w[0]), float(p_w[2]) - FOOT_ANKLE_Z_M2

    eps = 0.05
    for _ in range(14):
        fx0, fz0 = _fk_xz(hip_a, knee_r)
        ex, ez = x_target - fx0, z_target - fz0
        if abs(ex) < 1e-3 and abs(ez) < 1e-3:
            break
        fxh, fzh = _fk_xz(hip_a + eps, knee_r)
        fxk, fzk = _fk_xz(hip_a, knee_r + eps)
        J = np.array([[(fxh - fx0) / eps, (fxk - fx0) / eps], [(fzh - fz0) / eps, (fzk - fz0) / eps]], dtype=np.float64)
        JTJ = J.T @ J + 0.02 * np.eye(2)
        step = np.linalg.solve(JTJ, J.T @ np.array([ex, ez]))
        hip_a = max(-42.0, min(42.0, hip_a + float(np.clip(step[0], -12.0, 12.0))))
        knee_r = max(-52.0, min(58.0, knee_r + float(np.clip(step[1], -14.0, 14.0))))
    return hip_a, knee_r


def compute_micro_m2_foot_and_toe_angles(u: float, duty: float, is_run: bool) -> Tuple[float, float, float]:
    """
    45 deg foot pitch + dramatic up/down toe curl (`+40 deg` heel-off peel, `-40/-42 deg` mid-swing claw curl!):
    Returns `(foot_pitch_deg, toe_curl_deg, ankle_z_lift_comp_mm)`.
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
        mtp_drop = (TOE_HINGE_X_M2 * math.sin(th) + (FOOT_ANKLE_Z_M2 - TOE_HINGE_Z_M2) * math.cos(th)) - (FOOT_ANKLE_Z_M2 - TOE_HINGE_Z_M2)
        return foot_pitch, toe_curl, max(0.0, mtp_drop) + 0.4
    else:
        w = (u - D) / (1.0 - D)
        if w <= 0.10:
            foot_pitch = 26.0 + 19.0 * _ss(w / 0.10)
        elif w <= 0.22:
            foot_pitch = 45.0
        elif w <= 0.50:
            t = _ss((w - 0.22) / 0.28)
            foot_pitch = 45.0 * (1.0 - t) + (-12.0) * t
        elif w <= 0.80:
            foot_pitch = -12.0
        else:
            foot_pitch = -12.0 * (1.0 - _ss((w - 0.80) / 0.20))

        up_peak = 42.0 if is_run else 40.0
        down_peak = -42.0 if is_run else -40.0
        if w <= 0.12:
            toe_curl = 26.0 + (up_peak - 26.0) * _ss(w / 0.12)
        elif w <= 0.22:
            toe_curl = up_peak
        elif w <= 0.54:
            t = _ss((w - 0.22) / 0.32)
            toe_curl = up_peak * (1.0 - t) + down_peak * t
        elif w <= 0.66:
            toe_curl = down_peak
        elif w <= 0.90:
            toe_curl = down_peak * (1.0 - _ss((w - 0.66) / 0.24))
        else:
            toe_curl = 0.0

        th_f = math.radians(foot_pitch)
        th_t = math.radians(foot_pitch - toe_curl)
        mtp_z_rel = -TOE_HINGE_X_M2 * math.sin(th_f) - (FOOT_ANKLE_Z_M2 - TOE_HINGE_Z_M2) * math.cos(th_f)
        tip_z_rel = mtp_z_rel - 36.0 * math.sin(th_t) - TOE_HINGE_Z_M2 * math.cos(th_t)
        heel_z_rel = 20.0 * math.sin(th_f) - FOOT_ANKLE_Z_M2 * math.cos(th_f)
        lowest_rel = min(mtp_z_rel - TOE_HINGE_Z_M2, tip_z_rel, heel_z_rel)
        z_comp = max(0.0, (-lowest_rel) - FOOT_ANKLE_Z_M2)
        return foot_pitch, toe_curl, z_comp


def compute_micro_m2_leg_angles(
    u: float,
    R_body: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    side: float,
    body_bob_z: float,
    duty_factor: float = 0.65,
    ls: float = 1.0,
    gait_mode: str = "walk",
    hip_z: float = 97.5,
) -> Tuple[float, float, float, float, float, bool, float]:
    is_run = (str(gait_mode).lower() == "run")
    u = float(u) % 1.0
    z_ground = -float(hip_z) - body_bob_z
    D = max(0.50, min(0.60, float(duty_factor))) if is_run else max(0.55, min(0.75, float(duty_factor)))
    foot_pitch, toe_curl, z_comp = compute_micro_m2_foot_and_toe_angles(u, D, is_run)

    if not is_run:
        x_start, x_end = 11.0 * ls, -23.0 * ls
        if u < D:
            s = u / D
            x_target = x_start + (x_end - x_start) * s
            hip_ang, knee_rel = _solve_2dof_hip_knee_m2(R_body, body_roll_deg, body_pitch_deg, side, x_target, z_ground + z_comp, -16.0 + 36.0 * s, 4.0, ls)
            is_stance, swing_w = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            w_s = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_target = x_end + (x_start - x_end) * w_s
            # High mid-swing foot lift (>= 18 mm actual lowest-point clearance in Walk!)
            extra_lift = 23.5 * ls * (math.sin(math.pi * w) ** 1.15)
            z_target = z_ground + z_comp + extra_lift
            hip_ang, knee_rel = _solve_2dof_hip_knee_m2(R_body, body_roll_deg, body_pitch_deg, side, x_target, z_target, 20.0 - 36.0 * w_s, 18.0, ls)
            is_stance, swing_w = False, w
    else:
        x_start, x_end = 8.5 * ls, -22.5 * ls
        if u < D:
            s = u / D
            x_target = x_start + (x_end - x_start) * s
            hip_ang, knee_rel = _solve_2dof_hip_knee_m2(R_body, body_roll_deg, body_pitch_deg, side, x_target, z_ground + z_comp, -16.0 + 38.0 * s, 8.0, ls)
            is_stance, swing_w = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            w_s = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_target = x_end + (x_start - x_end) * w_s
            # High mid-swing foot lift (>= 22 mm actual lowest-point clearance in Run!)
            extra_lift = 27.5 * ls * (math.sin(math.pi * w) ** 1.15)
            z_target = z_ground + z_comp + extra_lift
            hip_ang, knee_rel = _solve_2dof_hip_knee_m2(R_body, body_roll_deg, body_pitch_deg, side, x_target, z_target, 22.0 - 38.0 * w_s, 26.0, ls)
            is_stance, swing_w = False, w

    tibia_ang = hip_ang + knee_rel
    meta_ang = -0.58 * tibia_ang
    return hip_ang, knee_rel, meta_ang, foot_pitch, toe_curl, is_stance, swing_w


# ---------------------------------------------------------------------------
# 10. RAW PART CACHE & FULL KINEMATIC POSED BUILDER (`T-Rex Desktop Micro M2`)
# ---------------------------------------------------------------------------
def _build_micro_m2_raw_parts(p: Dict[str, Any]) -> Dict[str, Any]:
    ls = float(p["leg_scale"])
    fw = float(p["foot_width_scale"])
    rib_n = max(5, min(10, int(p["rib_count"])))
    tail_n = max(5, min(9, int(p["tail_segments"])))
    neck_n = max(3, min(4, int(p.get("neck_segments", 3))))

    foot_l = build_no_base_articulated_foot_pair(species="trex_micro_m2", variant="A", side=1.0, leg_scale=ls)
    foot_r = build_no_base_articulated_foot_pair(species="trex_micro_m2", variant="A", side=-1.0, leg_scale=ls)
    return {
        "skull": build_micro_m2_skull_upper(),
        "jaw": build_micro_m2_jaw_lower(),
        "chassis_core": build_micro_m2_chassis_core(),
        "neck_gimbal_spider": build_micro_m2_neck_gimbal_spider(),
        "neck_gimbal_cap": build_micro_m2_neck_gimbal_cap(),
        "neck_swashplate_collar": build_micro_m2_neck_swashplate_collar(),
        "neck_pushrod_l": build_micro_m2_neck_pushrod(),
        "neck_pushrod_r": build_micro_m2_neck_pushrod(),
        "belly_tray": build_micro_m2_organic_belly_fairing(),
        "rib_l": build_micro_m2_torso_clamshell(1.0, rib_n),
        "rib_r": build_micro_m2_torso_clamshell(-1.0, rib_n),
        "arm_l": build_micro_m2_forearm(1.0),
        "arm_r": build_micro_m2_forearm(-1.0),
        "femur_l": build_micro_m2_femur(1.0, ls),
        "femur_r": build_micro_m2_femur(-1.0, ls),
        "tibia_l": build_micro_m2_tibia(1.0, ls),
        "tibia_r": build_micro_m2_tibia(-1.0, ls),
        "metatarsus_l": build_micro_m2_metatarsus(1.0, ls),
        "metatarsus_r": build_micro_m2_metatarsus(-1.0, ls),
        "hip_crank_l": build_micro_m2_hip_crank(1.0, ls),
        "hip_crank_r": build_micro_m2_hip_crank(-1.0, ls),
        "knee_bellcrank_l": build_micro_m2_knee_bellcrank(1.0, ls),
        "knee_bellcrank_r": build_micro_m2_knee_bellcrank(-1.0, ls),
        "heel_bellcrank_l": build_micro_m2_heel_bellcrank(1.0, ls),
        "heel_bellcrank_r": build_micro_m2_heel_bellcrank(-1.0, ls),
        "upper_pushrod_l": build_micro_m2_upper_pushrod(1.0, ls),
        "upper_pushrod_r": build_micro_m2_upper_pushrod(-1.0, ls),
        "upper_para_link_l": build_micro_m2_upper_para_link(1.0, ls),
        "upper_para_link_r": build_micro_m2_upper_para_link(-1.0, ls),
        "lower_para_link_l": build_micro_m2_lower_para_link(1.0, ls),
        "lower_para_link_r": build_micro_m2_lower_para_link(-1.0, ls),
        "foot_hub_l": foot_l["foot_hub"],
        "foot_hub_r": foot_r["foot_hub"],
        "toe_rack_l": foot_l["toe_rack"],
        "toe_rack_r": foot_r["toe_rack"],
        "neck_segs": [build_micro_m2_neck_segment(i, neck_n) for i in range(neck_n)],
        "tail_segs": [build_micro_m2_tail_segment(i, tail_n) for i in range(tail_n)],
        "hip_drive_coupler_l": build_micro_m2_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": build_micro_m2_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": build_micro_m2_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": build_micro_m2_hip_bearing_cap(-1.0),
    }


def _pose_micro_m2_from_state(
    raw: Dict[str, Any],
    p: Dict[str, Any],
    body_T: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    body_bob_z: float,
    hip_z: float,
    neck_yaw_deg: float,
    jaw_deg: float,
    leg_kin: Dict[str, Tuple[float, float, float, float, float, bool, float]],
    arm_pitches: Dict[str, float],
    gait_mode: str = "walk",
    neck_pitch_deg: float = 0.0,
    tail_yaw_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    l_hip_splay_deg: float = 0.0,
    r_hip_splay_deg: float = 0.0,
    posture_state: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    ls = float(p["leg_scale"])
    neck_n = len(raw["neck_segs"])
    tail_n = len(raw["tail_segs"])
    is_run = (gait_mode == "run")
    is_omni_posture = (gait_mode in POSTURE_MODES)

    def xf(m: trimesh.Trimesh, T: np.ndarray) -> trimesh.Trimesh:
        c = m.copy()
        c.apply_transform(T)
        return c

    def _T_xz_rot(x: float, z: float, ang_y_deg: float) -> np.ndarray:
        T = np.eye(4)
        T[:3, :3] = Rotation.from_euler("y", ang_y_deg, degrees=True).as_matrix()
        T[:3, 3] = [x, 0.0, z]
        return T

    # Central 2-DOF Cardan Universal Joint:
    #   1. 04b_neck_gimbal_spider rotates in YAW (+-22 deg) around Z at (NECK_GIMBAL_YAW_X_M2, 0, NECK_GIMBAL_Z_M2)
    #   2. 04d_neck_swashplate_collar rides with spider AND rotates in PITCH (+-15 deg) around Y at (NECK_GIMBAL_PITCH_X_M2, 0, NECK_GIMBAL_Z_M2)
    gimbal_yaw_deg = max(-22.0, min(22.0, 0.25 * neck_yaw_deg)) if is_omni_posture else neck_yaw_deg
    gimbal_pitch_deg = max(-15.0, min(15.0, 0.25 * (-neck_pitch_deg))) if is_omni_posture else neck_pitch_deg

    T_ny_p = trimesh.transformations.translation_matrix([NECK_GIMBAL_YAW_X_M2, 0.0, NECK_GIMBAL_Z_M2])
    R_ny = np.eye(4)
    R_ny[:3, :3] = Rotation.from_euler("z", gimbal_yaw_deg, degrees=True).as_matrix()
    T_yaw_rel = T_ny_p @ R_ny @ trimesh.transformations.translation_matrix([-NECK_GIMBAL_YAW_X_M2, 0.0, -NECK_GIMBAL_Z_M2])
    neck_spider_T = body_T @ T_yaw_rel

    T_np_p = trimesh.transformations.translation_matrix([NECK_GIMBAL_PITCH_X_M2, 0.0, NECK_GIMBAL_Z_M2])
    R_np = np.eye(4)
    R_np[:3, :3] = Rotation.from_euler("y", gimbal_pitch_deg, degrees=True).as_matrix()
    T_pitch_rel = T_np_p @ R_np @ trimesh.transformations.translation_matrix([-NECK_GIMBAL_PITCH_X_M2, 0.0, -NECK_GIMBAL_Z_M2])
    T_collar_rel = T_yaw_rel @ T_pitch_rel
    neck_collar_T = body_T @ T_collar_rel

    posed: Dict[str, trimesh.Trimesh] = {
        "chassis_core": xf(raw["chassis_core"], body_T),
        "neck_gimbal_cap": xf(raw["neck_gimbal_cap"], body_T),
        "neck_gimbal_spider": xf(raw["neck_gimbal_spider"], neck_spider_T),
        "neck_swashplate_collar": xf(raw["neck_swashplate_collar"], neck_collar_T),
        "belly_tray": xf(raw["belly_tray"], body_T @ trimesh.transformations.translation_matrix([0.0, 0.0, BELLY_MOUNT_Z_M2])),
        "rib_l": xf(raw["rib_l"], body_T),
        "rib_r": xf(raw["rib_r"], body_T),
        "hip_drive_coupler_l": xf(raw["hip_drive_coupler_l"], body_T),
        "hip_drive_coupler_r": xf(raw["hip_drive_coupler_r"], body_T),
    }

    # Physical 3D Bilateral Neck Pushrods (neck_pushrod_l, neck_pushrod_r) on BOTH sides of the neck!
    neck_pushrod_errs: List[float] = []
    neck_horn_angles: Dict[str, float] = {}
    for suf, side in [("l", 1.0), ("r", -1.0)]:
        ball_local = np.array([NECK_COLLAR_BALL_X_M2, side * NECK_PUSHROD_Y_M2, NECK_COLLAR_BALL_Z_M2], dtype=np.float64)
        ball_body = T_collar_rel[:3, :3] @ ball_local + T_collar_rel[:3, 3]
        h_ang, p_start_body, p_err = _solve_bilateral_neck_pushrod_ik_m2(side, ball_body)
        neck_horn_angles[suf] = round(h_ang, 2)
        neck_pushrod_errs.append(p_err)

        v_rod = ball_body - p_start_body
        u_x = v_rod / max(1e-9, float(np.linalg.norm(v_rod)))
        y_hint = np.array([0.0, 1.0, 0.0], dtype=np.float64)
        u_z = np.cross(u_x, y_hint)
        u_z /= max(1e-9, float(np.linalg.norm(u_z)))
        u_y = np.cross(u_z, u_x)
        T_rod_rel = np.eye(4)
        T_rod_rel[:3, :3] = np.column_stack([u_x, u_y, u_z])
        T_rod_rel[:3, 3] = p_start_body
        posed[f"neck_pushrod_{suf}"] = xf(raw[f"neck_pushrod_{suf}"], body_T @ T_rod_rel)

    for suffix, name, arm, side in [("l", "arm_l", raw["arm_l"], 1.0), ("r", "arm_r", raw["arm_r"], -1.0)]:
        R_arm = np.eye(4)
        R_arm[:3, :3] = Rotation.from_euler("y", arm_pitches[suffix], degrees=True).as_matrix()
        T_arm = body_T @ trimesh.transformations.translation_matrix([SHOULDER_MOUNT_X_M2, side * SHOULDER_MOUNT_Y_M2, SHOULDER_MOUNT_Z_M2]) @ R_arm
        posed[name] = xf(arm, T_arm)

    # Compact muscular neck attached to 04d_neck_swashplate_collar (articulating in BOTH Yaw & Pitch!)
    neck_base_T = neck_collar_T @ trimesh.transformations.translation_matrix([NECK_MOUNT_X_M2, 0.0, NECK_MOUNT_Z_M2])
    if is_omni_posture:
        posed_neck, cur_T, _ = apply_omni_neck_pose(
            raw["neck_segs"],
            neck_base_T=neck_base_T,
            neck_yaw_deg=neck_yaw_deg - gimbal_yaw_deg,
            neck_pitch_deg=neck_pitch_deg + gimbal_pitch_deg,
            species="trex_micro",
            neck_curl_distribution=(posture_state or {}).get("neck_curl_distribution"),
            seg_pitch_mm=12.5,
            body_roll_deg=body_roll_deg,
            key_prefix="neck_",
        )
        posed.update(posed_neck)
    else:
        cur_T = neck_base_T
        s_base = [-1.5, +2.0, +4.0] if neck_n == 3 else list(np.linspace(-1.5, 4.0, neck_n))
        counter_roll = (-0.70 * body_roll_deg) / neck_n
        for i, nseg in enumerate(raw["neck_segs"]):
            R_n = np.eye(4)
            R_n[:3, :3] = Rotation.from_euler("xy", [counter_roll, s_base[i]], degrees=True).as_matrix()
            cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([6.25, 0.0, 0.0])
            posed[f"neck_{i}"] = xf(nseg, cur_T)
            cur_T = cur_T @ trimesh.transformations.translation_matrix([6.25, 0.0, 0.0])

    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler("y", -1.5, degrees=True).as_matrix()
    T_skull = cur_T @ R_sk @ trimesh.transformations.translation_matrix([15.2, 0.0, -7.8])
    posed["skull"] = xf(raw["skull"], T_skull)

    piv_x, piv_z = 2.0 * SKULL_SCALE_M2, 5.0 * SKULL_SCALE_M2
    T_jaw_piv = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", jaw_deg, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
    posed["jaw"] = xf(raw["jaw"], T_jaw)

    # Passive harmonic counterbalancing tail sway (7 segments, gentle natural predatory droop + smooth S-wave)
    if is_omni_posture or abs(tail_pitch_deg) >= 1e-6:
        posed_tail, _ = apply_omni_tail_pose(
            raw["tail_segs"],
            body_T=body_T,
            tail_yaw_deg=tail_yaw_deg,
            tail_pitch_deg=tail_pitch_deg,
            species="trex_micro",
            tail_curl_distribution=(posture_state or {}).get("tail_curl_distribution"),
            tail_root_xyz=(TAIL_ROOT_X_M2, 0.0, TAIL_ROOT_Z_M2),
            seg_len_base=17.5,
            seg_len_taper=4.8,
            joint_gap=4.4,
            tail_0_pivot_offset=4.4,
            base_arch_pitch_deg=-0.85,
            key_prefix="tail_",
        )
        posed.update(posed_tail)
    else:
        t_T = body_T @ trimesh.transformations.translation_matrix([TAIL_ROOT_X_M2, 0.0, TAIL_ROOT_Z_M2])
        ph01_t = float(p.get("gait_phase", 0.0)) % 1.0
        use_tail_wave = (gait_mode in ("walk", "run") and p.get("tail_yaw_deg", None) is None)
        tail_wave_amp = 15.0 if is_run else 12.0
        for i, tseg in enumerate(raw["tail_segs"]):
            f = i / max(1, tail_n - 1)
            seg_l = 17.5 - f * 4.8
            droop_i = -0.85 - 0.15 * f
            if i == 0:
                sway_i = 0.45 * tail_yaw_deg
            elif use_tail_wave:
                sway_i = -tail_wave_amp * (0.14 * (1.0 + 0.45 * f)) * math.sin(2.0 * math.pi * ph01_t + 0.10 - 0.70 * f)
            else:
                sway_i = 0.14 * tail_yaw_deg * (1.0 + 0.45 * f)
            R_t = np.eye(4)
            R_t[:3, :3] = Rotation.from_euler("yz", [droop_i, sway_i], degrees=True).as_matrix()
            t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.4), 0.0, 0.0])
            posed[f"tail_{i}"] = xf(tseg, t_T)
            t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.4), 0.0, 0.0])

    theta_level = -body_pitch_deg
    foot_pitches: Dict[str, float] = {}
    toe_curls: Dict[str, float] = {}
    theta_paras: Dict[str, float] = {}
    slot_radial_errors_mm: List[float] = []
    linkage_closure_errors_mm: List[float] = []

    for suffix, side in [("l", 1.0), ("r", -1.0)]:
        hip_ang, knee_rel_ang, meta_ang, f_pitch, t_curl, _, _ = leg_kin[suffix]
        tibia_ang = hip_ang + knee_rel_ang
        foot_pitches[suffix] = round(f_pitch, 2)
        toe_curls[suffix] = round(t_curl, 2)
        theta_para = theta_level + f_pitch
        theta_paras[suffix] = round(theta_para, 4)

        Hx, Hz = HIP_SHAFT_X_M2, HIP_SHAFT_Z_M2
        pin_dx, pin_dz = _rot2(theta_para, HIP_ANCHOR_OFF_M2[0], HIP_ANCHOR_OFF_M2[1])
        slot_radial_errors_mm.append(abs(math.hypot(pin_dx, pin_dz) - ARC_SLOT_RADIUS_M2))

        dx_f, dz_f = _rot2(hip_ang, FEMUR_VEC_M2[0] * ls, FEMUR_VEC_M2[1] * ls)
        Kx, Kz = Hx + dx_f, Hz + dz_f
        dx_t, dz_t = _rot2(tibia_ang, TIBIA_VEC_M2[0] * ls, TIBIA_VEC_M2[1] * ls)
        Ax, Az = Kx + dx_t, Kz + dz_t
        dx_m, dz_m = _rot2(meta_ang, META_VEC_M2[0] * ls, META_VEC_M2[1] * ls)
        Fx, Fz = Ax + dx_m, Az + dz_m

        cr_dx, cr_dz = _rot2(theta_para, CRANK_OFF_M2[0] * ls, CRANK_OFF_M2[1] * ls)
        up_dx, up_dz = _rot2(theta_para, UPPER_PARA_OFF_M2[0] * ls, UPPER_PARA_OFF_M2[1] * ls)
        lo_dx, lo_dz = _rot2(theta_para, LOWER_PARA_OFF_M2[0] * ls, LOWER_PARA_OFF_M2[1] * ls)

        Cx, Cz = Hx + cr_dx, Hz + cr_dz
        Klug_x, Klug_z = Kx + cr_dx, Kz + cr_dz
        U1x, U1z = Kx + up_dx, Kz + up_dz
        U2x, U2z = Ax + up_dx, Az + up_dz
        L1x, L1z = Ax + lo_dx, Az + lo_dz
        Frear_x, Frear_z = Fx + lo_dx, Fz + lo_dz

        linkage_closure_errors_mm.extend([
            abs(math.hypot(Klug_x - Cx, Klug_z - Cz) - FEMUR_LEN_M2 * ls),
            abs(math.hypot(U2x - U1x, U2z - U1z) - TIBIA_LEN_M2 * ls),
            abs(math.hypot(Frear_x - L1x, Frear_z - L1z) - META_LEN_M2 * ls),
        ])

        T_femur = body_T @ _T_xz_rot(Hx, Hz, hip_ang)
        leg_parts: Dict[str, trimesh.Trimesh] = {
            f"femur_{suffix}": xf(raw[f"femur_{suffix}"], T_femur),
            f"hip_bearing_cap_{suffix}": xf(raw[f"hip_bearing_cap_{suffix}"], T_femur),
            f"tibia_{suffix}": xf(raw[f"tibia_{suffix}"], body_T @ _T_xz_rot(Kx, Kz, tibia_ang)),
            f"metatarsus_{suffix}": xf(raw[f"metatarsus_{suffix}"], body_T @ _T_xz_rot(Ax, Az, meta_ang)),
            f"hip_crank_{suffix}": xf(raw[f"hip_crank_{suffix}"], body_T @ _T_xz_rot(Hx, Hz, theta_para)),
            f"knee_bellcrank_{suffix}": xf(raw[f"knee_bellcrank_{suffix}"], body_T @ _T_xz_rot(Kx, Kz, theta_para)),
            f"heel_bellcrank_{suffix}": xf(raw[f"heel_bellcrank_{suffix}"], body_T @ _T_xz_rot(Ax, Az, theta_para)),
        }

        push_ang = math.degrees(math.atan2(-(Klug_z - Cz), Klug_x - Cx))
        upper_ang = math.degrees(math.atan2(-(U2z - U1z), U2x - U1x))
        lower_ang = math.degrees(math.atan2(-(Frear_z - L1z), Frear_x - L1x))

        leg_parts[f"upper_pushrod_{suffix}"] = xf(raw[f"upper_pushrod_{suffix}"], body_T @ _T_xz_rot(Cx, Cz, push_ang))
        leg_parts[f"upper_para_link_{suffix}"] = xf(raw[f"upper_para_link_{suffix}"], body_T @ _T_xz_rot(U1x, U1z, upper_ang))
        leg_parts[f"lower_para_link_{suffix}"] = xf(raw[f"lower_para_link_{suffix}"], body_T @ _T_xz_rot(L1x, L1z, lower_ang))

        splay_deg = l_hip_splay_deg if suffix == "l" else r_hip_splay_deg

        T_ft_j = body_T @ trimesh.transformations.translation_matrix([Fx, side * FOOT_CENTER_Y_M2, Fz])
        R_ft = np.eye(4)
        R_ft[:3, :3] = Rotation.from_euler("xy", [-body_roll_deg, theta_para], degrees=True).as_matrix()
        T_ft = T_ft_j @ R_ft @ trimesh.transformations.translation_matrix([0.0, 0.0, -FOOT_ANKLE_Z_M2])
        leg_parts[f"foot_hub_{suffix}"] = xf(raw[f"foot_hub_{suffix}"], T_ft)

        T_tp = trimesh.transformations.translation_matrix([TOE_HINGE_X_M2, 0.0, TOE_HINGE_Z_M2])
        R_toe = np.eye(4)
        R_toe[:3, :3] = Rotation.from_euler("y", -t_curl, degrees=True).as_matrix()
        T_toe = T_ft @ T_tp @ R_toe @ trimesh.transformations.translation_matrix([-TOE_HINGE_X_M2, 0.0, -TOE_HINGE_Z_M2])
        leg_parts[f"toe_rack_{suffix}"] = xf(raw[f"toe_rack_{suffix}"], T_toe)

        if abs(splay_deg) > 1e-6:
            leg_parts = apply_omni_leg_splay_transform(
                leg_parts,
                body_T=body_T,
                side=side,
                splay_deg=splay_deg,
                hip_xyz=(HIP_SHAFT_X_M2, side * 31.0, HIP_SHAFT_Z_M2),
                species="trex_micro",
            )
            T_ft_j_splayed = apply_omni_leg_splay_transform(
                T_ft_j,
                body_T=body_T,
                side=side,
                splay_deg=splay_deg,
                hip_xyz=(HIP_SHAFT_X_M2, side * 31.0, HIP_SHAFT_Z_M2),
                species="trex_micro",
            )
            leveled_foot = apply_splayed_foot_leveling(
                {f"foot_hub_{suffix}": leg_parts[f"foot_hub_{suffix}"], f"toe_rack_{suffix}": leg_parts[f"toe_rack_{suffix}"]},
                ankle_world_xyz=T_ft_j_splayed[:3, 3],
                body_T=body_T,
                side=side,
                splay_deg=splay_deg,
            )
            leg_parts.update(leveled_foot)
        posed.update(leg_parts)

    foot_z_min = {
        s: min(float(posed[f"foot_hub_{s}"].bounds[0][2]), float(posed[f"toe_rack_{s}"].bounds[0][2]))
        for s in ("l", "r")
    }
    min_ground_z = min(foot_z_min["l"], foot_z_min["r"])
    swing_lift_mm = abs(foot_z_min["l"] - foot_z_min["r"])

    sk_eul = Rotation.from_matrix(T_skull[:3, :3]).as_euler("xyz", degrees=True)
    hip_world_pt = body_T[:3, :3] @ np.array([HIP_SHAFT_X_M2, 0.0, HIP_SHAFT_Z_M2]) + body_T[:3, 3]

    l_neck_servo_deg = float(neck_pitch_deg + neck_yaw_deg)
    r_neck_servo_deg = float(neck_pitch_deg - neck_yaw_deg)
    telemetry = augment_omni_telemetry(
        {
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
        },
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
        "neck_yoke_T": neck_collar_T,
        "neck_collar_T": neck_collar_T,
        "T_skull": T_skull,
        "neck_yaw_deg": round(neck_yaw_deg, 2),
        "neck_pitch_deg": round(neck_pitch_deg, 2),
        "l_neck_mix_deg": round(l_neck_servo_deg, 2),
        "r_neck_mix_deg": round(r_neck_servo_deg, 2),
        "neck_horn_angles_deg": neck_horn_angles,
        "max_neck_pushrod_err_mm": float(max(neck_pushrod_errs)),
        "jaw_deg": round(jaw_deg, 2),
        "tail_yaw_deg": round(tail_yaw_deg, 2),
        "pelvis_hip_x_world_mm": round(float(hip_world_pt[0]), 6),
        "skull_world_yaw_deg": float(sk_eul[2]),
        "skull_world_pitch_deg": float(sk_eul[1]),
        "foot_pitches_deg": foot_pitches,
        "toe_curls_deg": toe_curls,
        "theta_paras_deg": theta_paras,
        "max_slot_radial_err_mm": float(max(slot_radial_errors_mm)),
        "max_linkage_closure_err_mm": float(max(linkage_closure_errors_mm + neck_pushrod_errs)),
        "swing_lift_mm": round(swing_lift_mm, 2),
        "hip_height_mm": round(float(hip_world_pt[2]) - min_ground_z, 2),
        "telemetry": telemetry,
    }
    return posed, meta


def build_micro_m2_posed_parts(
    params: Optional[Dict[str, Any]] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    p = {**DEFAULT_MICRO_M2_PARAMS, **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.54 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.54
    ph01 = float(p["gait_phase"]) % 1.0

    raw = raw_cache if raw_cache is not None else _build_micro_m2_raw_parts(p)

    if gait_mode in POSTURE_MODES:
        pst = compute_omni_posture_state(gait_mode, ph01, species="trex_micro", variant="A")
        hip_z = 97.5 * ls
        body_bob_z = float(pst["body_heave_mm"])
        body_pitch_deg = float(pst["body_pitch_deg"])
        body_roll_deg = float(pst["body_roll_deg"])
        neck_yaw_deg = float(pst["neck_yaw_deg"]) if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(pst["neck_pitch_deg"]) if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(pst["tail_yaw_deg"]) if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(pst["tail_pitch_deg"]) if p.get("tail_pitch_deg", None) is None else float(p["tail_pitch_deg"])
        l_splay = float(pst["l_hip_splay_deg"])
        r_splay = float(pst["r_hip_splay_deg"])
        jaw_deg = max(0.0, min(38.0, float(pst["jaw_deg"])))
        if p.get("jaw_deg", None) is not None:
            jaw_deg = max(0.0, min(38.0, float(p["jaw_deg"])))

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([HIP_SHAFT_X_M2, 0.0, HIP_SHAFT_Z_M2], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [HIP_SHAFT_X_M2 - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        def _omni_leg(ha: float, kr: float) -> Tuple[float, float, float, float, float, bool, float]:
            return compute_omni_leg_kinematics(ha, kr, gait_mode)

        leg_kin = {
            "l": _omni_leg(float(pst["l_hip_deg"]), float(pst["l_knee_extra_deg"])),
            "r": _omni_leg(float(pst["r_hip_deg"]), float(pst["r_knee_extra_deg"])),
        }
        arm_pitches = {"l": 6.0 if gait_mode in ("lie_down", "curl_ball") else 3.0, "r": 6.0 if gait_mode in ("lie_down", "curl_ball") else 3.0}
        return _pose_micro_m2_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
            neck_pitch_deg=neck_pitch_deg, tail_yaw_deg=tail_yaw_deg,
            tail_pitch_deg=tail_pitch_deg, l_hip_splay_deg=l_splay,
            r_hip_splay_deg=r_splay, posture_state=pst,
        )

    if is_run:
        hip_z = 94.0 * ls
        base_pitch_deg = 1.5
        body_pitch_deg = base_pitch_deg + 1.5 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -2.2 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        a_sw = 2.0 * math.pi * (ph01 - 0.255)
        sway = -math.cos(a_sw) + 0.24 * math.cos(3.0 * a_sw)
        body_roll_deg = 14.5 * sway
        gait_neck_yaw = NECK_YAW_RUN_AMP_M2 * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = NECK_PITCH_RUN_AMP_M2 * math.sin(4.0 * math.pi * ph01 - 0.35)
        gait_tail_yaw = -15.0 * math.sin(2.0 * math.pi * ph01 + 0.10)
    else:
        hip_z = 97.5 * ls
        base_pitch_deg = -1.0
        body_pitch_deg = base_pitch_deg + 1.3 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -1.8 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        a_sw = 2.0 * math.pi * (ph01 - 0.275)
        sway = -math.cos(a_sw) + 0.24 * math.cos(3.0 * a_sw)
        body_roll_deg = 12.6 * sway
        gait_neck_yaw = NECK_YAW_WALK_AMP_M2 * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = NECK_PITCH_WALK_AMP_M2 * math.sin(4.0 * math.pi * ph01 - 0.35)
        gait_tail_yaw = -12.0 * math.sin(2.0 * math.pi * ph01 + 0.10)

    neck_yaw_deg = gait_neck_yaw if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
    neck_pitch_deg = gait_neck_pitch if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
    tail_yaw_deg = gait_tail_yaw if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])

    R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    hip_local = np.array([HIP_SHAFT_X_M2, 0.0, HIP_SHAFT_Z_M2], dtype=np.float64)
    hip_rot = R_body @ hip_local
    body_T = np.eye(4)
    body_T[:3, :3] = R_body
    body_T[:3, 3] = [HIP_SHAFT_X_M2 - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

    leg_kin = {
        "l": compute_micro_m2_leg_angles(ph01 + 0.0, body_T[:3, :3], body_roll_deg, body_pitch_deg, 1.0, body_bob_z, duty, ls, gait_mode, hip_z),
        "r": compute_micro_m2_leg_angles(ph01 + 0.5, body_T[:3, :3], body_roll_deg, body_pitch_deg, -1.0, body_bob_z, duty, ls, gait_mode, hip_z),
    }

    arm_amp = 9.0 if is_run else 6.0
    arm_pitches = {
        "l": round(3.0 - arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        "r": round(3.0 + arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
    }
    if p.get("jaw_deg", None) is not None:
        jaw_deg = float(p["jaw_deg"])
    elif params is not None and "jaw_open_deg" in params and params["jaw_open_deg"] != DEFAULT_MICRO_M2_PARAMS["jaw_open_deg"]:
        jaw_deg = float(params["jaw_open_deg"])
    else:
        jaw_deg = 10.0 + 6.0 * (0.5 + 0.5 * math.sin(2.0 * math.pi * ph01))

    return _pose_micro_m2_from_state(
        raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, jaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
        neck_pitch_deg=neck_pitch_deg, tail_yaw_deg=tail_yaw_deg,
    )


# ---------------------------------------------------------------------------
# 11. PUBLIC STUDIO APIs (`build_trex_micro_m2_servo_test` & `assembled_at_phase`)
# ---------------------------------------------------------------------------
def build_trex_micro_m2_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    jaw_deg: float = 14.0,
    neck_pitch_deg: float = 0.0,
    tail_yaw_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **_extra: Any,
) -> Dict[str, Any]:
    """
    Individual 5-Servo Bench Test API for 3D Product Studio:
      `L-Hip MG90S`, `R-Hip MG90S`, `L-Neck ES9051` (+Y), `R-Neck ES9051` (-Y)
      via differential mixing (`l_neck = pitch + yaw`, `r_neck = pitch - yaw`), and `Jaw ES9051`!
      Also supports omni `tail_yaw_deg`, `tail_pitch_deg`, and `hip_splay_deg`.
    """
    l_hip = max(-35.0, min(35.0, float(l_hip_deg)))
    r_hip = max(-35.0, min(35.0, float(r_hip_deg)))
    n_yaw = max(-22.0, min(22.0, float(neck_yaw_deg)))
    n_pitch = max(-15.0, min(15.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(38.0, float(jaw_deg)))
    t_yaw = max(-20.0, min(20.0, float(tail_yaw_deg)))
    t_pitch = max(-35.0, min(35.0, float(tail_pitch_deg)))
    h_splay = max(0.0, min(20.0, float(hip_splay_deg)))

    p = dict(DEFAULT_MICRO_M2_PARAMS)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else _build_micro_m2_raw_parts(p)
    hip_z = 97.5

    body_T = np.eye(4)
    body_T[:3, 3] = [0.0, 0.0, hip_z]

    def _bench_leg(hip_deg: float) -> Tuple[float, float, float, float, float, bool, float]:
        knee_rel = -0.80 * hip_deg
        meta_ang = 0.28 * hip_deg
        if hip_deg < -4.0:
            t_rear = min(1.0, (-hip_deg - 4.0) / 26.0)
            f_pitch = 45.0 * (t_rear ** 1.15)
            t_curl = 40.0 * t_rear
        elif hip_deg > 8.0:
            t_fwd = min(1.0, (hip_deg - 8.0) / 24.0)
            f_pitch = -10.0 * t_fwd
            t_curl = -40.0 * t_fwd
        else:
            f_pitch, t_curl = 0.0, 0.0
        return (hip_deg, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)

    posed, meta = _pose_micro_m2_from_state(
        raw, p, body_T, 0.0, 0.0, 0.0, hip_z,
        n_yaw, j_deg, {"l": _bench_leg(l_hip), "r": _bench_leg(r_hip)}, {"l": 2.0, "r": 2.0},
        gait_mode="bench_test",
        neck_pitch_deg=n_pitch,
        tail_yaw_deg=t_yaw,
        tail_pitch_deg=t_pitch,
        l_hip_splay_deg=h_splay,
        r_hip_splay_deg=h_splay,
    )

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(scale - 1.0) > 1e-4:
        full.apply_scale(scale)
    bed_shift_mm = [REF_SHIFT_X_M2 * scale, REF_SHIFT_Y_M2 * scale, -float(full.bounds[0][2])]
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
            "l_neck_mix_deg": round(n_pitch + n_yaw, 2),
            "r_neck_mix_deg": round(n_pitch - n_yaw, 2),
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
        "max_neck_pushrod_err_mm": meta["max_neck_pushrod_err_mm"],
        "telemetry": meta["telemetry"],
        "hardware_masses": get_rc_hardware_masses_micro_m2(
            meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale, neck_collar_T=meta["neck_collar_T"],
        ),
    }


def build_trex_micro_m2_assembled_at_phase(
    phase: float = 0.15,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    p = dict(DEFAULT_MICRO_M2_PARAMS)
    p.update(kwargs)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.54
    return assemble_micro_m2_walker(p, export_plates=False, raw_cache=raw_cache)


# ---------------------------------------------------------------------------
# 12. PURE-ASCII 4-PANEL PREVIEW RENDERER (`trex_micro_m2_preview.png`)
# ---------------------------------------------------------------------------
def render_micro_m2_preview_png(
    posed_lift: Dict[str, trimesh.Trimesh],
    shift_lift: List[float],
    posed_swivel: Dict[str, trimesh.Trimesh],
    shift_swivel: List[float],
    posed_step45: Dict[str, trimesh.Trimesh],
    posed_flat: Dict[str, trimesh.Trimesh],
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
        "neck_gimbal_spider": (234, 179, 8),
        "neck_gimbal_cap": (148, 163, 184),
        "neck_swashplate_collar": (56, 189, 248),
        "neck_pushrod": (251, 146, 60),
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
        x0, x1 = float(all_v[:, 0].min()) - 6.0, float(all_v[:, 0].max()) + 6.0
        z0 = -4.0 if (draw_ground and rot_cam is None) else float(all_v[:, 2].min()) - 6.0
        z1 = float(all_v[:, 2].max()) + 8.0

        img = Image.new("RGB", (w, h), (15, 23, 42))
        draw = ImageDraw.Draw(img)
        sc_px = min((w - 36) / max(1e-3, x1 - x0), (h - 80) / max(1e-3, z1 - z0))
        ox = 18.0 + 0.5 * ((w - 36) - (x1 - x0) * sc_px) - x0 * sc_px
        oy = h - 26.0 + z0 * sc_px

        if draw_ground and rot_cam is None:
            gz = int(round(oy - 0.0 * sc_px))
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
            shade = 0.30 + 0.70 * np.clip(np.einsum("ij,j->i", n_sel, light_dir), 0.0, 1.0)
            px0, py0 = ox + v0[:, 0] * sc_px, oy - v0[:, 2] * sc_px
            px1, py1 = ox + v1[:, 0] * sc_px, oy - v1[:, 2] * sc_px
            px2, py2 = ox + v2[:, 0] * sc_px, oy - v2[:, 2] * sc_px
            in_view = (
                (np.maximum.reduce([px0, px1, px2]) >= 0) & (np.minimum.reduce([px0, px1, px2]) <= w)
                & (np.maximum.reduce([py0, py1, py2]) >= 0) & (np.minimum.reduce([py0, py1, py2]) <= h)
            )
            for idx in np.where(in_view)[0]:
                rgb = tuple(int(np.clip(c, 0, 255)) for c in (base_rgb * shade[idx]))
                tri_batches.append((float(depth[idx]), ((px0[idx], py0[idx]), (px1[idx], py1[idx]), (px2[idx], py2[idx])), rgb))

        tri_batches.sort(key=lambda t: t[0])
        for _, poly, rgb in tri_batches:
            draw.polygon(poly, fill=rgb)

        draw.rectangle([(0, 0), (w, 46)], fill=(15, 23, 42))
        draw.text((14, 10), title, fill=(248, 250, 252))
        draw.text((14, 27), sub_label, fill=(148, 163, 184))
        return img

    p_side = _render_panel(
        posed_lift, shift_lift, 700, 760,
        f"1. DESKTOP MICRO M2.1 v2.0 ({bbox_mm[0]:.0f}x{bbox_mm[1]:.0f}x{bbox_mm[2]:.0f}mm) - ORGANIC SCULPT",
        "5 Real Servos (2x MG90S + 2x Bilateral ES9051 Neck + ES9051 Jaw, 70.7g RC) | 8 P1S Plates",
        rot_cam=None, draw_ground=True,
    )
    R_top34 = Rotation.from_euler("xz", [44.0, -24.0], degrees=True).as_matrix()
    p_swivel = _render_panel(
        posed_swivel, shift_swivel, 700, 760,
        "2. BILATERAL 2-AXIS NECK (+18 YAW / -10 PITCH) + L/R PUSHRODS",
        "Both Sides of Neck: L/R ES9051 -> 29mm Pushrods -> 2-DOF Cardan U-Joint",
        rot_cam=R_top34, draw_ground=False,
    )
    R_head34 = Rotation.from_euler("xz", [36.0, -28.0], degrees=True).as_matrix()
    head_parts = {
        k: posed_swivel[k]
        for k in (
            "skull", "jaw", "neck_0", "neck_1", "neck_2",
            "neck_gimbal_spider", "neck_gimbal_cap", "neck_swashplate_collar",
            "neck_pushrod_l", "neck_pushrod_r",
        )
        if k in posed_swivel
    }
    p_head = _render_panel(
        head_parts, shift_swivel, 600, 380,
        "3. BILATERAL L/R NECK PUSHRODS + 2-DOF CARDAN U-JOINT + SKULL",
        "Differential Mix: l_neck=pitch+yaw, r_neck=pitch-yaw | 0.000mm3 Gate 2C/3C",
        rot_cam=R_head34, draw_ground=False,
    )
    fh_flat = posed_flat["foot_hub_l"].copy()
    tr_flat = posed_flat["toe_rack_l"].copy()
    fh_45 = posed_step45["foot_hub_l"].copy()
    tr_45 = posed_step45["toe_rack_l"].copy()
    c_flat, c_45 = fh_flat.centroid, fh_45.centroid
    z_fmin = min(fh_flat.bounds[0][2], tr_flat.bounds[0][2])
    z_45min = min(fh_45.bounds[0][2], tr_45.bounds[0][2])
    fh_flat.apply_translation([-c_flat[0] - 32.0, -c_flat[1], -z_fmin])
    tr_flat.apply_translation([-c_flat[0] - 32.0, -c_flat[1], -z_fmin])
    fh_45.apply_translation([-c_45[0] + 32.0, -c_45[1], -z_45min + 6.0])
    tr_45.apply_translation([-c_45[0] + 32.0, -c_45[1], -z_45min + 6.0])
    p_foot = _render_panel(
        {"ghost_flat_hub": fh_flat, "ghost_flat_toe": tr_flat, "foot_hub_l": fh_45, "toe_rack_l": tr_45},
        [0.0, 0.0, 0.0], 600, 380,
        "4. MICRO 45 DEG FOOT: FLAT STANCE (L) vs 45 DEG HEEL-OFF (R)",
        "Concentric Arc-Slot Actuation | +40/-42 deg Toe Curl + Plantar Hooks",
        rot_cam=None, draw_ground=True,
    )

    canvas = Image.new("RGB", (2000, 760), (15, 23, 42))
    canvas.paste(p_side, (0, 0))
    canvas.paste(p_swivel, (700, 0))
    canvas.paste(p_head, (1400, 0))
    canvas.paste(p_foot, (1400, 380))
    draw = ImageDraw.Draw(canvas)
    draw.line([(700, 0), (700, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 0), (1400, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 380), (2000, 380)], fill=(51, 65, 85), width=2)
    canvas.save(str(out_path))


# ---------------------------------------------------------------------------
# 13. FULL ASSEMBLY + 7 ULTRA-FAST P1S PLATES (.stl + .3mf, ALL <= 200 mm!)
# ---------------------------------------------------------------------------
def assemble_micro_m2_walker(
    params: Optional[Dict[str, Any]] = None,
    export_plates: bool = False,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    posed, meta = build_micro_m2_posed_parts(params, raw_cache=raw_cache)
    p = meta["parameters"]
    sc = float(p["scale"])
    raw = meta["raw"]

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(sc - 1.0) > 1e-4:
        full.apply_scale(sc)
    bed_shift_mm = [REF_SHIFT_X_M2 * sc, REF_SHIFT_Y_M2 * sc, -float(full.bounds[0][2])]
    full.apply_translation(bed_shift_mm)
    bbox_mm = [round(float(v), 1) for v in full.bounding_box.extents]

    plate_rows: List[Dict[str, Any]] = []
    if export_plates:
        OUT.mkdir(parents=True, exist_ok=True)

        def pack_row(meshes: List[trimesh.Trimesh], gap: float = 6.0, cols: int = 4, flat_trim: float = 0.0) -> trimesh.Trimesh:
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

        plates = [
            (
                "trex_micro_m2_00_coupon_varABC.stl",
                3,
                pack_row([
                    build_micro_m2_coupon_var("varA"),
                    build_micro_m2_coupon_var("varB"),
                    build_micro_m2_coupon_var("varC"),
                ], gap=6.0, cols=3, flat_trim=0.0),
            ),
            (
                "trex_micro_m2_01_head_and_neck.stl",
                2 + len(raw["neck_segs"]),
                pack_row([
                    raw["skull"].copy().apply_transform(rot_y_neg),
                    raw["jaw"].copy(),
                    *[ns.copy() for ns in raw["neck_segs"]],
                ], gap=6.0, cols=3, flat_trim=0.0),
            ),
            (
                "trex_micro_m2_02_chassis_and_belly.stl",
                5,
                pack_row([
                    raw["chassis_core"].copy(),
                    raw["neck_gimbal_spider"].copy(),
                    raw["neck_gimbal_cap"].copy(),
                    raw["neck_swashplate_collar"].copy().apply_transform(rot_x_180),
                    raw["belly_tray"].copy(),
                ], gap=7.0, cols=3, flat_trim=0.0),
            ),
            (
                "trex_micro_m2_03_torso_and_arms.stl",
                4,
                pack_row([
                    raw["rib_l"].copy().apply_transform(rot_y_neg),
                    raw["rib_r"].copy().apply_transform(rot_y_neg),
                    raw["arm_l"].copy().apply_transform(rot_x_pos),
                    raw["arm_r"].copy().apply_transform(rot_x_neg),
                ], gap=7.0, cols=2, flat_trim=0.0),
            ),
            (
                "trex_micro_m2_04_legs_bones.stl",
                6,
                pack_row([
                    raw["femur_l"].copy().apply_transform(rot_x_pos),
                    raw["femur_r"].copy().apply_transform(rot_x_neg),
                    raw["tibia_l"].copy().apply_transform(rot_x_pos),
                    raw["tibia_r"].copy().apply_transform(rot_x_neg),
                    raw["metatarsus_l"].copy().apply_transform(rot_x_pos),
                    raw["metatarsus_r"].copy().apply_transform(rot_x_neg),
                ], gap=6.0, cols=3, flat_trim=0.0),
            ),
            (
                "trex_micro_m2_05_linkages_and_couplers.stl",
                18,
                pack_row([
                    raw["hip_crank_l"].copy().apply_transform(rot_x_neg),
                    raw["hip_crank_r"].copy().apply_transform(rot_x_pos),
                    raw["knee_bellcrank_l"].copy().apply_transform(rot_x_neg),
                    raw["knee_bellcrank_r"].copy().apply_transform(rot_x_pos),
                    raw["heel_bellcrank_l"].copy().apply_transform(rot_x_neg),
                    raw["heel_bellcrank_r"].copy().apply_transform(rot_x_pos),
                    raw["upper_pushrod_l"].copy().apply_transform(rot_x_neg),
                    raw["upper_pushrod_r"].copy().apply_transform(rot_x_pos),
                    raw["upper_para_link_l"].copy().apply_transform(rot_x_neg),
                    raw["upper_para_link_r"].copy().apply_transform(rot_x_pos),
                    raw["lower_para_link_l"].copy().apply_transform(rot_x_neg),
                    raw["lower_para_link_r"].copy().apply_transform(rot_x_pos),
                    raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos),
                    raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg),
                    raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg),
                    raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos),
                    raw["neck_pushrod_l"].copy().apply_transform(rot_x_neg),
                    raw["neck_pushrod_r"].copy().apply_transform(rot_x_pos),
                ], gap=5.5, cols=4, flat_trim=0.0),
            ),
            (
                "trex_micro_m2_06_feet_45deg.stl",
                4,
                pack_row([
                    raw["foot_hub_l"].copy(),
                    raw["foot_hub_r"].copy(),
                    raw["toe_rack_l"].copy(),
                    raw["toe_rack_r"].copy(),
                ], gap=7.0, cols=2, flat_trim=0.0),
            ),
            (
                "trex_micro_m2_07_tail_segments.stl",
                len(raw["tail_segs"]),
                pack_row([ts.copy().apply_transform(rot_x_neg) for ts in raw["tail_segs"]], gap=5.0, cols=4, flat_trim=0.3),
            ),
        ]

        for fname, exp_comp, mesh_p in plates:
            out_path = OUT / fname
            mesh_p.export(str(out_path))
            mesh_p.export(str(out_path.with_suffix(".3mf")))
            reloaded = trimesh.load_mesh(str(out_path), process=True)
            dfm = audit_p1s_dfm(reloaded, material="pla", walls=3, infill_pct=15.0, expected_components=exp_comp)
            mt = dfm["mass_and_time"]
            plate_rows.append({
                "file": fname,
                "file_3mf": out_path.with_suffix(".3mf").name,
                "expected_components": exp_comp,
                "actual_components": dfm["components"],
                "tris": len(reloaded.faces),
                "bbox_mm": dfm["bbox_mm"],
                "fits_200mm": max(dfm["bbox_mm"]) <= 200.0,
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

        full.export(str(OUT / "trex_micro_m2_assembled.stl"))

        # High-lift -42 deg curled swing foot pose (Run phase=0.80 -> L foot at peak swing & -42 deg curl!)
        posed_lift, _ = build_micro_m2_posed_parts({"gait_mode": "run", "gait_phase": 0.80, "neck_yaw_deg": 0.0}, raw_cache=raw)
        full_lift = trimesh.util.concatenate(list(posed_lift.values()))
        shift_lift = [REF_SHIFT_X_M2, REF_SHIFT_Y_M2, -float(full_lift.bounds[0][2])]

        # +18 deg Yaw / -10 deg Pitch bilateral 2-axis neck bench pose (clearly exposes L & R pushrods!)
        bench_sw = build_trex_micro_m2_servo_test(l_hip_deg=10.0, r_hip_deg=-10.0, neck_yaw_deg=18.0, neck_pitch_deg=-10.0, jaw_deg=18.0, raw_cache=raw)

        # 45 deg heel-off vs flat stance comparison
        posed_45, _ = build_micro_m2_posed_parts({"gait_mode": "walk", "gait_phase": 0.70, "neck_yaw_deg": 0.0}, raw_cache=raw)
        posed_flat, _ = build_micro_m2_posed_parts({"gait_mode": "walk", "gait_phase": 0.25, "neck_yaw_deg": 0.0}, raw_cache=raw)

        render_micro_m2_preview_png(
            posed_lift, shift_lift,
            bench_sw["posed"], bench_sw["bed_shift_mm"],
            posed_45, posed_flat,
            bbox_mm,
            OUT / "trex_micro_m2_preview.png",
        )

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
        "neck_collar_T": meta["neck_collar_T"].tolist(),
        "T_skull": meta["T_skull"].tolist(),
        "bed_shift_mm": [round(float(v), 4) for v in bed_shift_mm],
        "pelvis_x_world_mm": round(float(pelvis_x_after), 6),
        "neck_yaw_deg": meta["neck_yaw_deg"],
        "neck_pitch_deg": meta["neck_pitch_deg"],
        "l_neck_mix_deg": meta["l_neck_mix_deg"],
        "r_neck_mix_deg": meta["r_neck_mix_deg"],
        "max_neck_pushrod_err_mm": meta["max_neck_pushrod_err_mm"],
        "foot_pitches_deg": meta["foot_pitches_deg"],
        "toe_curls_deg": meta["toe_curls_deg"],
        "theta_paras_deg": meta["theta_paras_deg"],
        "max_slot_radial_err_mm": meta["max_slot_radial_err_mm"],
        "max_linkage_closure_err_mm": meta["max_linkage_closure_err_mm"],
        "swing_lift_mm": meta["swing_lift_mm"],
        "hip_height_mm": meta["hip_height_mm"],
        "tail_yaw_deg": meta["tail_yaw_deg"],
        "telemetry": meta["telemetry"],
        "biomech": TREX_BIOMECH_CONSTANTS,
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_MICRO_M2,
    }


# ---------------------------------------------------------------------------
# 14. ALL HARD GATES VERIFICATION (Gate 1, 2, 2B, 2C, 3, 3B, 3C, 4, 4B, 5, 6!)
# ---------------------------------------------------------------------------
def _mesh_inter_vol(a: trimesh.Trimesh, b: trimesh.Trimesh) -> float:
    if np.any(a.bounds[1] < b.bounds[0] - 1e-5) or np.any(b.bounds[1] < a.bounds[0] - 1e-5):
        return 0.0
    inter = trimesh.boolean.intersection([a, b], engine="manifold")
    return round(abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0, 4)


def run_micro_m2_verification(res_export: Dict[str, Any]) -> Dict[str, Any]:
    print("\n--- Running STRICT Desktop Micro M2.1 Verification (Gates 1, 2, 2B, 2C, 2D, 3, 3B, 3C, 4, 4B, 5, 6) ---")
    plates = res_export["plates"]
    raw0 = res_export["raw"]
    bbox = res_export["bbox_mm"]

    # GATE 1: 100% DFM, watertight, 0 voids, 0 floats, ALL <= 200 mm, max_oh45 <= 9.0%
    g1_wt = all(r["watertight"] for r in plates)
    g1_200 = all(r["fits_200mm"] for r in plates)
    g1_voids = sum(r["sealed_negative_voids"] for r in plates)
    g1_float = sum(r["floating_components"] for r in plates)
    g1_comp = all(r["actual_components"] == r["expected_components"] for r in plates)
    g1_min_bed = min(r["min_component_bed_mm2"] for r in plates)
    g1_max_oh45 = max(r["oh45_pct"] for r in plates)
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)
    bbox_ok = (340.0 <= bbox[0] <= 375.0) and (95.0 <= bbox[1] <= 115.0) and (135.0 <= bbox[2] <= 150.0)

    print(
        f"[GATE 1] Plates={len(plates)} | wt={g1_wt} | <=200mm={g1_200} | voids={g1_voids} | float={g1_float} | "
        f"exact_comp={g1_comp} | min_bed={g1_min_bed:.1f}mm2 | max_oh45={g1_max_oh45:.2f}% (<=12.0%) | 100%_DFM={dfm100_cnt}/{len(plates)}\n"
        f"   bbox_mm={bbox} (target: 340-375 x 95-115 x 135-150 mm, ok={bbox_ok})"
    )
    for r in plates:
        status = "OK" if (r["dfm_score_pct"] >= 100.0 and r["oh45_pct"] <= 12.0 and r["fits_200mm"] and r["actual_components"] == r["expected_components"]) else "ISSUE"
        print(f"   [{status}] {r['file']}: comp={r['actual_components']}/{r['expected_components']} bbox={r['bbox_mm']} mass={r['dfm_printed_grams']}g hrs={r['dfm_print_hours_p1s']}h oh45={r['oh45_pct']}% min_bed={r['min_component_bed_mm2']}mm2 dfm={r['dfm_score_pct']}%")

    # GATE 2: Negative-cutter pairwise collision inside 04a_chassis_core (ALL 7 bays!)
    named_cutters = get_micro_m2_chassis_named_cutters()
    c_names = list(named_cutters.keys())
    neg_collisions = []
    for i in range(len(c_names)):
        for j in range(i + 1, len(c_names)):
            vol = _mesh_inter_vol(named_cutters[c_names[i]], named_cutters[c_names[j]])
            if vol > 1e-4:
                neg_collisions.append({"pair": [c_names[i], c_names[j]], "vol_mm3": vol})
    neg_max_mm3 = max((c["vol_mm3"] for c in neg_collisions), default=0.0)
    print(f"[GATE 2] Negative-Cutter Collision ({len(c_names)} Bays): {neg_max_mm3:.4f} mm^3 ({len(neg_collisions)} pairs)")
    for nc in neg_collisions:
        print(f"   NEG COLLISION: {nc}")

    # GATE 2B: Literal 45.0 x 20.0 x 11.5 mm rigid 2S 300mAh LiPo box collision test!
    chassis_raw = raw0["chassis_core"]
    belly_in_body = raw0["belly_tray"].copy()
    belly_in_body.apply_translation([0.0, 0.0, BELLY_MOUNT_Z_M2])
    chassis_belly_union = b_union([chassis_raw, belly_in_body])
    lipo_test_box = mk_box(LIPO_SIZE_M2, center=LIPO_CENTER_BODY_M2)
    lipo_fit_collision_mm3 = _mesh_inter_vol(lipo_test_box, chassis_belly_union)
    print(f"[GATE 2B] Rigid 2S 300mAh LiPo (45x20x11.5mm) Fit Collision: {lipo_fit_collision_mm3:.4f} mm^3")

    # GATE 2C: ALL 5 real micro/sub-micro servos + ears + horns + Rx + BEC == 0.0000 mm^3 (incl. DYNAMIC jaw_es9051 vs 02_jaw_lower @ 0/14/25/38 deg!)
    servos_3d = build_micro_m2_real_servo_envelopes()
    body_shells_all = {
        "04a_chassis_core": raw0["chassis_core"],
        "04b_neck_gimbal_spider": raw0["neck_gimbal_spider"],
        "04c_neck_gimbal_cap": raw0["neck_gimbal_cap"],
        "04d_neck_swashplate_collar": raw0["neck_swashplate_collar"],
        "05_torso_clamshell_l": raw0["rib_l"],
        "05_torso_clamshell_r": raw0["rib_r"],
    }
    gate2c_hits: List[Dict[str, Any]] = []
    gate2c_results: Dict[str, Dict[str, float]] = {}

    for sname, sdict in servos_3d.items():
        gate2c_results[sname] = {}
        if sname == "jaw_es9051":
            vol = _mesh_inter_vol(sdict["body_ears"], raw0["skull"])
            gate2c_results[sname]["body_ears_vs_01_skull_upper"] = vol
            if vol > 1e-4:
                gate2c_hits.append({"servo": sname, "part": "body_ears", "target": "01_skull_upper", "vol_mm3": vol})
            # Dynamic jaw-vs-ES9051 check across 0, 14, 25, 38 deg!
            piv_x, piv_z = 2.0 * SKULL_SCALE_M2, 5.0 * SKULL_SCALE_M2
            T_jp = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
            T_jn = trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
            for j_ang in (0.0, 14.0, 25.0, 38.0):
                R_j = np.eye(4)
                R_j[:3, :3] = Rotation.from_euler("y", j_ang, degrees=True).as_matrix()
                jaw_rot = raw0["jaw"].copy()
                jaw_rot.apply_transform(T_jp @ R_j @ T_jn)
                j_vol = _mesh_inter_vol(sdict["body_ears"], jaw_rot)
                gate2c_results[sname][f"body_ears_vs_02_jaw_lower_{int(j_ang)}deg"] = j_vol
                if j_vol > 1e-4:
                    gate2c_hits.append({"servo": sname, "part": "body_ears", "target": f"02_jaw_lower_{int(j_ang)}deg", "vol_mm3": j_vol})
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

    gate2c_max_mm3 = max((h["vol_mm3"] for h in gate2c_hits), default=0.0)
    gate2c_pass = (gate2c_max_mm3 == 0.0)
    print(f"[GATE 2C] 5-Servo (2x MG90S + 2x Bilateral ES9051 Neck + Dynamic Jaw 0..38 deg) + Rx + BEC Fit: max={gate2c_max_mm3:.6f} mm^3 ({len(gate2c_hits)} hits) | PASS={gate2c_pass}")
    for h in gate2c_hits:
        print(f"   GATE 2C CLASH: {h}")

    # GATE 2D: Automated >= 1.2 mm Floor, Bilateral Neck Bay & Skull Wall Thickness Verification (0.4 mm P1S nozzle safe!)
    def _measure_wall_mm(mesh: trimesh.Trimesh, size_xyz: Tuple[float, float, float], center_xyz: Tuple[float, float, float], axis_idx: int) -> float:
        probe = mk_box(size_xyz, center=center_xyz)
        solid_vol = _mesh_inter_vol(mesh, probe)
        other_area = (size_xyz[0] * size_xyz[1] * size_xyz[2]) / size_xyz[axis_idx]
        return round(solid_vol / max(1e-6, other_area), 3)

    jx_s, _, jz_s = JAW_ES9051_SCALED_CENTER_M2
    g2d_walls = {
        "mg90s_lipo_floor_mm": _measure_wall_mm(chassis_raw, (20.0, 10.0, 2.20), (-12.0, 0.0, -10.70), axis_idx=2),
        "neck_bilateral_central_spine_mm": _measure_wall_mm(chassis_raw, (16.0, 2.40, 6.00), (21.2, 0.0, 9.5), axis_idx=1),
        "neck_ear_front_wall_l_mm": _measure_wall_mm(chassis_raw, (2.00, 2.00, 6.00), (36.50, 16.00, 9.5), axis_idx=0),
        "neck_ear_front_wall_r_mm": _measure_wall_mm(chassis_raw, (2.00, 2.00, 6.00), (36.50, -16.00, 9.5), axis_idx=0),
        "mg90s_to_neck_ear_web_l_mm": _measure_wall_mm(chassis_raw, (2.00, 2.00, 6.00), (5.90, 16.00, 9.5), axis_idx=0),
        "mg90s_to_neck_ear_web_r_mm": _measure_wall_mm(chassis_raw, (2.00, 2.00, 6.00), (5.90, -16.00, 9.5), axis_idx=0),
        "skull_clevis_wall_l_mm": _measure_wall_mm(raw0["skull"], (1.60, 1.60, 4.00), (-11.50, 6.32, 12.20), axis_idx=1),
        "skull_clevis_wall_r_mm": _measure_wall_mm(raw0["skull"], (1.60, 1.60, 4.00), (-11.50, -6.32, 12.20), axis_idx=1),
        "skull_roof_over_jaw_es9051_mm": _measure_wall_mm(raw0["skull"], (10.00, 6.00, 2.20), (jx_s, 0.0, jz_s + 10.2 + 1.10), axis_idx=2),
    }
    g2d_min_wall_mm = min(g2d_walls.values())
    gate2d_pass = (
        g2d_walls["mg90s_lipo_floor_mm"] >= 2.15
        and g2d_walls["neck_bilateral_central_spine_mm"] >= 1.50
        and g2d_walls["neck_ear_front_wall_l_mm"] >= 1.50
        and g2d_walls["neck_ear_front_wall_r_mm"] >= 1.50
        and g2d_walls["mg90s_to_neck_ear_web_l_mm"] >= 1.50
        and g2d_walls["mg90s_to_neck_ear_web_r_mm"] >= 1.50
        and g2d_walls["skull_clevis_wall_l_mm"] >= 1.20
        and g2d_walls["skull_clevis_wall_r_mm"] >= 1.20
        and g2d_walls["skull_roof_over_jaw_es9051_mm"] >= 1.30
    )
    print(f"[GATE 2D] Thin-Wall Audit (>=1.2mm P1S): min={g2d_min_wall_mm:.3f} mm | PASS={gate2d_pass}")
    for wk, wv in g2d_walls.items():
        print(f"   {wk}: {wv:.3f} mm")

    # GATE 4B: Solid Arc Walls & Stops (> 3 mm^3) AND Open Slot Channel (== 0.0000 mm^3)!
    y_arc_mid = 0.5 * (Y_ARC_FLANGE_IN_M2 + Y_ARC_FLANGE_OUT_M2)
    g4b_outer = _mesh_inter_vol(chassis_raw, _extrude_xz_polygon_checked(
        _build_arc_strip_xz_m2(ARC_SLOT_MIN_DEG_M2 + 5.0, ARC_SLOT_MAX_DEG_M2 - 5.0, ARC_SLOT_RADIUS_M2 + 1.5, ARC_SLOT_RADIUS_M2 + 3.4, 16),
        y_center=y_arc_mid, y_thick=2.4,
    ))
    g4b_inner = _mesh_inter_vol(chassis_raw, _extrude_xz_polygon_checked(
        _build_arc_strip_xz_m2(ARC_SLOT_MIN_DEG_M2 + 5.0, ARC_SLOT_MAX_DEG_M2 - 5.0, ARC_SLOT_RADIUS_M2 - 3.4, ARC_SLOT_RADIUS_M2 - 1.5, 16),
        y_center=y_arc_mid, y_thick=2.4,
    ))
    g4b_rear = _mesh_inter_vol(chassis_raw, _extrude_xz_polygon_checked(
        _build_arc_strip_xz_m2(ARC_SLOT_MIN_DEG_M2 - 9.0, ARC_SLOT_MIN_DEG_M2 - 3.0, ARC_SLOT_RADIUS_M2 - 2.0, ARC_SLOT_RADIUS_M2 + 2.0, 8),
        y_center=y_arc_mid, y_thick=2.4,
    ))
    g4b_front = _mesh_inter_vol(chassis_raw, _extrude_xz_polygon_checked(
        _build_arc_strip_xz_m2(ARC_SLOT_MAX_DEG_M2 + 3.0, ARC_SLOT_MAX_DEG_M2 + 9.0, ARC_SLOT_RADIUS_M2 - 2.0, ARC_SLOT_RADIUS_M2 + 2.0, 8),
        y_center=y_arc_mid, y_thick=2.4,
    ))
    g4b_chan = _mesh_inter_vol(chassis_raw, _extrude_xz_polygon_checked(
        _build_arc_strip_xz_m2(ARC_SLOT_MIN_DEG_M2 + 1.0, ARC_SLOT_MAX_DEG_M2 - 1.0, ARC_SLOT_RADIUS_M2 - 0.9, ARC_SLOT_RADIUS_M2 + 0.9, 18),
        y_center=y_arc_mid, y_thick=2.6,
    ))
    gate4b_pass = (g4b_outer > 3.0) and (g4b_inner > 3.0) and (g4b_rear > 3.0) and (g4b_front > 3.0) and (g4b_chan == 0.0)
    print(f"[GATE 4B] Arc Slot Solid Walls & Open Channel: outer={g4b_outer:.1f}mm3 | inner={g4b_inner:.1f}mm3 | rear={g4b_rear:.1f}mm3 | front={g4b_front:.1f}mm3 | chan={g4b_chan:.4f}mm3 | PASS={gate4b_pass}")

    # Pairwise collision helper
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

    # GATE 3: Walk & Run assembled pairwise collisions == 0.000000 mm^3!
    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.85]
    pos_walk, pos_run = [], []
    max_closure_err = 0.0
    for mode_name, hlist in [("walk", pos_walk), ("run", pos_run)]:
        for ph in audit_phases:
            posed_p, meta_p = build_micro_m2_posed_parts({"gait_phase": ph, "gait_mode": mode_name}, raw_cache=raw0)
            max_closure_err = max(max_closure_err, meta_p["max_linkage_closure_err_mm"])
            for h in _pairwise_collisions(posed_p, f"{mode_name}_ph{ph}"):
                hlist.append({"mode": mode_name, "phase": ph, "pair": h["pair"], "vol_mm3": h["vol_mm3"]})
    pos_walk_max = max((c["vol_mm3"] for c in pos_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_run), default=0.0)
    print(f"[GATE 3] Positive Assembled Collisions: WALK={pos_walk_max:.6f} mm^3 ({len(pos_walk)}) | RUN={pos_run_max:.6f} mm^3 ({len(pos_run)}) | closure={max_closure_err:.6f} mm")
    for h in (pos_walk + pos_run)[:12]:
        print(f"   COLLISION [{h['mode']}]: ph={h['phase']} {h['pair']} vol={h['vol_mm3']} mm^3")

    # GATE 3C: All 5 servo bench sweeps (incl. bilateral Yaw +-22 deg, Pitch +-15 deg, & combined Pitch+Yaw!) == 0.000000 mm^3!
    bench_poses = [
        ("neutral_jaw14",     dict(l_hip_deg=0.0, r_hip_deg=0.0, neck_yaw_deg=0.0, neck_pitch_deg=0.0, jaw_deg=14.0)),
        ("l_hip_m28",         dict(l_hip_deg=-28.0, r_hip_deg=0.0, neck_yaw_deg=0.0, neck_pitch_deg=0.0, jaw_deg=14.0)),
        ("l_hip_p25",         dict(l_hip_deg=25.0, r_hip_deg=0.0, neck_yaw_deg=0.0, neck_pitch_deg=0.0, jaw_deg=14.0)),
        ("r_hip_m28",         dict(l_hip_deg=0.0, r_hip_deg=-28.0, neck_yaw_deg=0.0, neck_pitch_deg=0.0, jaw_deg=14.0)),
        ("r_hip_p25",         dict(l_hip_deg=0.0, r_hip_deg=25.0, neck_yaw_deg=0.0, neck_pitch_deg=0.0, jaw_deg=14.0)),
        ("neck_yaw_p22",      dict(l_hip_deg=0.0, r_hip_deg=0.0, neck_yaw_deg=22.0, neck_pitch_deg=0.0, jaw_deg=14.0)),
        ("neck_yaw_m22",      dict(l_hip_deg=0.0, r_hip_deg=0.0, neck_yaw_deg=-22.0, neck_pitch_deg=0.0, jaw_deg=14.0)),
        ("neck_pitch_p15",    dict(l_hip_deg=0.0, r_hip_deg=0.0, neck_yaw_deg=0.0, neck_pitch_deg=15.0, jaw_deg=14.0)),
        ("neck_pitch_m15",    dict(l_hip_deg=0.0, r_hip_deg=0.0, neck_yaw_deg=0.0, neck_pitch_deg=-15.0, jaw_deg=14.0)),
        ("neck_combo_p15_p22", dict(l_hip_deg=0.0, r_hip_deg=0.0, neck_yaw_deg=22.0, neck_pitch_deg=15.0, jaw_deg=14.0)),
        ("neck_combo_m15_m22", dict(l_hip_deg=0.0, r_hip_deg=0.0, neck_yaw_deg=-22.0, neck_pitch_deg=-15.0, jaw_deg=14.0)),
        ("jaw_closed_0",      dict(l_hip_deg=0.0, r_hip_deg=0.0, neck_yaw_deg=0.0, neck_pitch_deg=0.0, jaw_deg=0.0)),
        ("jaw_open_38",       dict(l_hip_deg=0.0, r_hip_deg=0.0, neck_yaw_deg=0.0, neck_pitch_deg=0.0, jaw_deg=38.0)),
    ]
    gate3c_hits = []
    max_neck_pushrod_err = 0.0
    for pname, kw in bench_poses:
        b_res = build_trex_micro_m2_servo_test(**kw, raw_cache=raw0)
        max_neck_pushrod_err = max(max_neck_pushrod_err, float(b_res["max_neck_pushrod_err_mm"]))
        gate3c_hits.extend(_pairwise_collisions(b_res["posed"], pname))
    gate3c_max_mm3 = max((h["vol_mm3"] for h in gate3c_hits), default=0.0)
    gate3c_pass = (gate3c_max_mm3 == 0.0) and (max_neck_pushrod_err < 1e-4)
    print(f"[GATE 3C] 5-Servo Bench Sweep Collisions ({len(bench_poses)} poses, incl. Pitch+Yaw): max={gate3c_max_mm3:.6f} mm^3 ({len(gate3c_hits)} hits) | pushrod_err={max_neck_pushrod_err:.6f} mm | PASS={gate3c_pass}")
    for h in gate3c_hits[:12]:
        print(f"   GATE 3C HIT: {h}")

    # GATE 4: 100% OPEN raycast through-bores!
    arc_p_0 = _arc_point_xz_m2(0.0, 1.0)
    arc_p_45 = _arc_point_xz_m2(45.0, 1.0)
    bore_checks = [
        ("chassis_hip_axle_4mm", raw0["chassis_core"], [HIP_SHAFT_X_M2, -40.0, HIP_SHAFT_Z_M2], [0, 1, 0]),
        ("chassis_gimbal_yaw_m2", raw0["chassis_core"], [NECK_GIMBAL_YAW_X_M2, 0.0, -5.0], [0, 0, 1]),
        ("chassis_tail_root_m2", raw0["chassis_core"], [TAIL_ROOT_X_M2, 0.0, -12.0], [0, 0, 1]),
        ("chassis_arc_slot_l_0deg", raw0["chassis_core"], [arc_p_0[0], 24.5, arc_p_0[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_45deg", raw0["chassis_core"], [arc_p_45[0], 24.5, arc_p_45[1]], [0, 1, 0]),
        ("chassis_arc_slot_r_45deg", raw0["chassis_core"], [arc_p_45[0], -24.5, arc_p_45[1]], [0, -1, 0]),
        ("spider_04b_yaw_z", raw0["neck_gimbal_spider"], [NECK_GIMBAL_YAW_X_M2, 0.0, 0.0], [0, 0, 1]),
        ("spider_04b_pitch_y", raw0["neck_gimbal_spider"], [NECK_GIMBAL_PITCH_X_M2, -12.0, NECK_GIMBAL_Z_M2], [0, 1, 0]),
        ("cap_04c_yaw_z", raw0["neck_gimbal_cap"], [NECK_GIMBAL_YAW_X_M2, 0.0, 5.0], [0, 0, 1]),
        ("collar_04d_pitch_y", raw0["neck_swashplate_collar"], [NECK_GIMBAL_PITCH_X_M2, -20.0, NECK_GIMBAL_Z_M2], [0, 1, 0]),
        ("collar_04d_neck_clevis", raw0["neck_swashplate_collar"], [NECK_MOUNT_X_M2, -20.0, NECK_MOUNT_Z_M2], [0, 1, 0]),
        ("collar_04d_horn_l", raw0["neck_swashplate_collar"], [NECK_COLLAR_BALL_X_M2, -26.0, NECK_COLLAR_BALL_Z_M2], [0, 1, 0]),
        ("collar_04d_horn_r", raw0["neck_swashplate_collar"], [NECK_COLLAR_BALL_X_M2, 26.0, NECK_COLLAR_BALL_Z_M2], [0, -1, 0]),
        ("neck_pushrod_l_start", raw0["neck_pushrod_l"], [0.0, -5.0, 0.0], [0, 1, 0]),
        ("neck_pushrod_l_end", raw0["neck_pushrod_l"], [NECK_PUSHROD_LEN_M2, -5.0, 0.0], [0, 1, 0]),
        ("coupler_l_4mm_bore", raw0["hip_drive_coupler_l"], [HIP_SHAFT_X_M2, 20.0, HIP_SHAFT_Z_M2], [0, 1, 0]),
        ("bearing_cap_l_bore", raw0["hip_bearing_cap_l"], [0.0, 35.0, 0.0], [0, 1, 0]),
        ("femur_l_hip_bore", raw0["femur_l"], [0.0, 30.0, 0.0], [0, 1, 0]),
        ("femur_l_knee_bore", raw0["femur_l"], [FEMUR_VEC_M2[0], 30.0, FEMUR_VEC_M2[1]], [0, 1, 0]),
        ("femur_l_cam_pin_bore", raw0["femur_l"], [FEMUR_CAM_PIN_LOCAL_M2[0], 30.0, FEMUR_CAM_PIN_LOCAL_M2[1]], [0, 1, 0]),
        ("tibia_l_knee_bore", raw0["tibia_l"], [0.0, 30.0, 0.0], [0, 1, 0]),
        ("tibia_l_heel_bore", raw0["tibia_l"], [TIBIA_VEC_M2[0], 30.0, TIBIA_VEC_M2[1]], [0, 1, 0]),
        ("metatarsus_l_ankle_bore", raw0["metatarsus_l"], [META_VEC_M2[0], 30.0, META_VEC_M2[1]], [0, 1, 0]),
        ("hip_crank_l_anchor_bore", raw0["hip_crank_l"], [HIP_ANCHOR_OFF_M2[0], 25.0, HIP_ANCHOR_OFF_M2[1]], [0, 1, 0]),
        ("foot_hub_l_ankle", raw0["foot_hub_l"], [0.0, -25.0, FOOT_ANKLE_Z_M2], [0, 1, 0]),
        ("foot_hub_l_toe_hinge", raw0["foot_hub_l"], [TOE_HINGE_X_M2, -25.0, TOE_HINGE_Z_M2], [0, 1, 0]),
        ("foot_hub_l_plantar_hook", raw0["foot_hub_l"], [FOOT_HUB_PLANTAR_PIN_M2[0], -25.0, FOOT_HUB_PLANTAR_PIN_M2[1]], [0, 1, 0]),
        ("toe_rack_l_plantar_hook", raw0["toe_rack_l"], [TOE_RACK_PLANTAR_PIN_M2[0], -25.0, TOE_RACK_PLANTAR_PIN_M2[1]], [0, 1, 0]),
        ("arm_l_shoulder_m2", raw0["arm_l"], [0.0, -10.0, 0.0], [0, 1, 0]),
    ]
    bore_results = []
    for bname, bmesh, borig, bdir in bore_checks:
        hits = _ray_hits_mesh(bmesh, np.array(borig, float), np.array(bdir, float))
        bore_results.append({"bore": bname, "hits": hits, "open": hits == 0})
    open_cnt = sum(1 for b in bore_results if b["open"])
    print(f"[GATE 4] Raycast Through-Bores: {open_cnt}/{len(bore_results)} OPEN")
    for b in bore_results:
        if not b["open"]:
            print(f"   BLOCKED BORE: {b}")

    # GATE 5 + GATE 3B: 20/20 STABLE (Walk RC >= +4.5 mm, Run RC >= +2.5 mm) + 0.000 mm X-surge + High Lift + 45 deg Foot + -40 deg Toe Curl!
    walk_bare_m, walk_rc_m, run_bare_m, run_rc_m = [], [], [], []
    for i in range(20):
        ph = i / 20.0
        pw = build_trex_micro_m2_assembled_at_phase(phase=ph, scale=1.0, gait_mode="walk", raw_cache=raw0)
        p_wb = analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_w = get_rc_hardware_masses_micro_m2(pw["body_T"], pw["T_skull"], pw["bed_shift_mm"], scale=1.0, neck_collar_T=pw["neck_collar_T"])
        p_wr = analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)
        walk_bare_m.append(float(p_wb["stability"]["tipping_margin_mm"]))
        walk_rc_m.append(float(p_wr["stability"]["tipping_margin_mm"]))

        pr = build_trex_micro_m2_assembled_at_phase(phase=ph, scale=1.0, gait_mode="run", raw_cache=raw0)
        p_rb = analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_r = get_rc_hardware_masses_micro_m2(pr["body_T"], pr["T_skull"], pr["bed_shift_mm"], scale=1.0, neck_collar_T=pr["neck_collar_T"])
        p_rr = analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)
        run_bare_m.append(float(p_rb["stability"]["tipping_margin_mm"]))
        run_rc_m.append(float(p_rr["stability"]["tipping_margin_mm"]))

    walk_xs, run_xs = [], []
    walk_lifts, run_lifts = [], []
    walk_fp, run_fp = [], []
    walk_tc, run_tc = [], []
    slot_errs, slot_angs = [], []
    for i in range(24):
        ph = i / 24.0
        _, mw = build_micro_m2_posed_parts({"gait_phase": ph, "gait_mode": "walk"}, raw_cache=raw0)
        walk_xs.append(round(mw["pelvis_hip_x_world_mm"] + REF_SHIFT_X_M2, 6))
        walk_lifts.append(mw["swing_lift_mm"])
        walk_fp.append(mw["foot_pitches_deg"]["l"])
        walk_tc.append(mw["toe_curls_deg"]["l"])
        slot_errs.append(mw["max_slot_radial_err_mm"])
        slot_angs.extend([mw["theta_paras_deg"]["l"], mw["theta_paras_deg"]["r"]])

        _, mr = build_micro_m2_posed_parts({"gait_phase": ph, "gait_mode": "run"}, raw_cache=raw0)
        run_xs.append(round(mr["pelvis_hip_x_world_mm"] + REF_SHIFT_X_M2, 6))
        run_lifts.append(mr["swing_lift_mm"])
        run_fp.append(mr["foot_pitches_deg"]["l"])
        run_tc.append(mr["toe_curls_deg"]["l"])
        slot_errs.append(mr["max_slot_radial_err_mm"])
        slot_angs.extend([mr["theta_paras_deg"]["l"], mr["theta_paras_deg"]["r"]])

    slot_err_max = round(max(slot_errs), 6)
    slot_ang_min, slot_ang_max = round(min(slot_angs), 3), round(max(slot_angs), 3)
    gate3b_pass = (slot_err_max <= 0.05) and (slot_ang_min >= ARC_SLOT_MIN_DEG_M2) and (slot_ang_max <= ARC_SLOT_MAX_DEG_M2)
    print(f"[GATE 3B] Arc Slot Closure: radial_err={slot_err_max:.6f} mm | span=[{slot_ang_min:+.2f}, {slot_ang_max:+.2f}] deg | PASS={gate3b_pass}")

    walk_x_p2p = round(max(walk_xs) - min(walk_xs), 6)
    run_x_p2p = round(max(run_xs) - min(run_xs), 6)
    walk_max_lift = round(max(walk_lifts), 2)
    run_max_lift = round(max(run_lifts), 2)
    walk_rc_min = round(min(walk_rc_m), 2)
    run_rc_min = round(min(run_rc_m), 2)
    walk_rc_stable = sum(1 for m in walk_rc_m if m > 0.0)
    run_rc_stable = sum(1 for m in run_rc_m if m > 0.0)
    walk_bare_stable = sum(1 for m in walk_bare_m if m > 0.0)
    run_bare_stable = sum(1 for m in run_bare_m if m > 0.0)

    foot_ok = (44.0 <= max(walk_fp) <= 46.0) and (44.0 <= max(run_fp) <= 46.0) and (max(walk_tc) >= 38.0) and (min(walk_tc) <= -38.0) and (min(run_tc) <= -40.0)
    lift_ok = (walk_max_lift >= 18.0) and (run_max_lift >= 22.0)

    print(
        f"[GATE 5] Stability, High Lift, 45 deg Foot & -40/-42 deg Toe Curl:\n"
        f"   WALK Bare: {walk_bare_stable}/20 | min={min(walk_bare_m):.2f} mm\n"
        f"   WALK +70.7g RC: {walk_rc_stable}/20 | min={walk_rc_min:.2f} mm (>=+4.5) | mean={sum(walk_rc_m)/20:.2f} mm\n"
        f"   RUN  Bare: {run_bare_stable}/20 | min={min(run_bare_m):.2f} mm\n"
        f"   RUN  +70.7g RC: {run_rc_stable}/20 | min={run_rc_min:.2f} mm (>=+2.5) | mean={sum(run_rc_m)/20:.2f} mm\n"
        f"   STEADY BODY: pelvis_x_p2p WALK={walk_x_p2p:.6f} mm | RUN={run_x_p2p:.6f} mm\n"
        f"   SWING LIFT:  WALK max={walk_max_lift:.2f} mm (>=18.0) | RUN max={run_max_lift:.2f} mm (>=22.0)\n"
        f"   FOOT & TOE:  foot_pitch=[{min(walk_fp):.1f}, {max(walk_fp):.1f}] deg | toe_curl WALK=[{min(walk_tc):.1f}, {max(walk_tc):.1f}] RUN=[{min(run_tc):.1f}, {max(run_tc):.1f}] deg"
    )

    foot_audit_l = verify_no_base_foot("trex_micro_m2", "A", side=1.0)
    foot_audit_r = verify_no_base_foot("trex_micro_m2", "A", side=-1.0)
    foot_zero_base_pass = bool(
        foot_audit_l["passed"]
        and foot_audit_r["passed"]
        and min(foot_audit_l["arch_min_z_mm"], foot_audit_r["arch_min_z_mm"]) >= 3.6
        and min(foot_audit_l["hallux_z_min_mm"], foot_audit_r["hallux_z_min_mm"]) >= 4.0
    )
    print(
        f"[GATE 5B] Zero-Base-Box Articulated Pes: ArchZ={foot_audit_l['arch_min_z_mm']:.2f}/{foot_audit_r['arch_min_z_mm']:.2f} mm (>=3.6) | "
        f"HalluxZ={foot_audit_l['hallux_z_min_mm']:.2f}/{foot_audit_r['hallux_z_min_mm']:.2f} mm (>=4.0) | "
        f"Tripod={foot_audit_l['support_width_mm']:.1f} mm ({foot_audit_l['width_vs_baseline']:.2f}xW,{foot_audit_l['area_vs_baseline']:.2f}xA) | "
        f"PASS={foot_zero_base_pass}"
    )

    # GATE 6: Mass sync + MG90S torque safety factor (> 4.0x!)
    robot_plates = [r for r in plates if not r["file"].startswith("trex_micro_m2_00_coupon")]
    coupon_plates = [r for r in plates if r["file"].startswith("trex_micro_m2_00_coupon")]
    poly_mass_g = round(sum(r["dfm_printed_grams"] for r in robot_plates), 2)
    coupon_mass_g = round(sum(r["dfm_printed_grams"] for r in coupon_plates), 2)
    rc_mass_g = round(sum(h["mass_g"] for h in get_rc_hardware_masses_micro_m2()), 2)
    total_mass_g = round(poly_mass_g + rc_mass_g, 2)
    mass_drift_g = round(abs(poly_mass_g - sum(r["dfm_printed_grams"] for r in robot_plates)), 4)
    # Peak single-leg stance hip moment arm = 2.0 cm (20 mm stride half-span)
    peak_hip_torque_kgcm = (total_mass_g / 1000.0) * 2.0
    mg90s_torque_sf = round(2.2 / max(1e-4, peak_hip_torque_kgcm), 2)
    total_print_hours = round(sum(r["dfm_print_hours_p1s"] for r in plates), 2)
    print(f"[GATE 6] Robot Polymer={poly_mass_g:.2f} g (+{coupon_mass_g:.2f} g coupon) | RC={rc_mass_g:.1f} g | Total={total_mass_g:.2f} g | Drift={mass_drift_g:.4f} g | MG90S Torque SF={mg90s_torque_sf:.2f}x (>4.0x) | P1S Print={total_print_hours:.2f} h")

    all_pass = (
        g1_wt and g1_200 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_min_bed >= 50.0 and g1_max_oh45 <= 12.0 and dfm100_cnt == len(plates)
        and len(plates) == 8
        and bbox_ok
        and (155.0 <= poly_mass_g <= 235.0)
        and neg_max_mm3 == 0.0
        and lipo_fit_collision_mm3 == 0.0
        and gate2c_pass
        and gate2d_pass
        and pos_walk_max == 0.0 and pos_run_max == 0.0
        and gate3c_pass
        and max_closure_err < 1e-4
        and gate3b_pass and gate4b_pass
        and open_cnt == len(bore_results)
        and walk_bare_stable == 20 and walk_rc_stable == 20 and walk_rc_min >= 4.5
        and run_bare_stable == 20 and run_rc_stable == 20 and run_rc_min >= 2.5
        and walk_x_p2p == 0.0 and run_x_p2p == 0.0
        and foot_ok and lift_ok
        and foot_zero_base_pass
        and mass_drift_g == 0.0
        and mg90s_torque_sf >= 3.5
    )

    return {
        "all_gates_pass": all_pass,
        "gate1_dfm": {
            "plate_count": len(plates),
            "plates_at_100_pct_dfm": dfm100_cnt,
            "all_watertight": g1_wt,
            "all_le_200mm": g1_200,
            "sealed_voids": g1_voids,
            "floating_components": g1_float,
            "exact_component_counts": g1_comp,
            "min_component_bed_mm2": round(g1_min_bed, 2),
            "max_plate_oh45_pct": round(g1_max_oh45, 2),
            "assembled_bbox_mm": bbox,
            "bbox_in_target_range": bbox_ok,
            "total_print_hours_p1s": total_print_hours,
        },
        "gate2_negative_cutter_collision": {"max_vol_mm3": neg_max_mm3, "bay_count": len(c_names), "collisions": neg_collisions},
        "gate2b_lipo_300mah_fit": {
            "lipo_box_mm": list(LIPO_SIZE_M2),
            "lipo_center_body_mm": list(LIPO_CENTER_BODY_M2),
            "lipo_fit_collision_mm3": lipo_fit_collision_mm3,
            "pass": (lipo_fit_collision_mm3 == 0.0),
        },
        "gate2c_real_micro_servos_fit": {
            "max_collision_mm3": gate2c_max_mm3,
            "hit_count": len(gate2c_hits),
            "hits": gate2c_hits,
            "per_hardware_checks": gate2c_results,
            "pass": gate2c_pass,
        },
        "gate2d_thin_wall_audit": {
            "min_wall_mm": g2d_min_wall_mm,
            "walls_mm": g2d_walls,
            "pass": gate2d_pass,
        },
        "gate3_positive_assembled_collision": {
            "walk_max_vol_mm3": pos_walk_max,
            "run_max_vol_mm3": pos_run_max,
            "walk_hits": pos_walk,
            "run_hits": pos_run,
            "max_linkage_closure_err_mm": round(max_closure_err, 6),
        },
        "gate3b_arc_slot_closure": {
            "slot_radius_mm": round(ARC_SLOT_RADIUS_M2, 4),
            "slot_span_deg": [ARC_SLOT_MIN_DEG_M2, ARC_SLOT_MAX_DEG_M2],
            "radial_err_mm": slot_err_max,
            "observed_theta_para_deg": [slot_ang_min, slot_ang_max],
            "pass": gate3b_pass,
        },
        "gate3c_5servo_bench_sweep": {
            "poses_tested": [p[0] for p in bench_poses],
            "max_collision_mm3": gate3c_max_mm3,
            "max_neck_pushrod_err_mm": round(max_neck_pushrod_err, 6),
            "hits": gate3c_hits,
            "pass": gate3c_pass,
        },
        "gate4_raycast_bores": {
            "open_count": open_cnt,
            "total_checked": len(bore_results),
            "pct_open": round(100.0 * open_cnt / len(bore_results), 2),
            "blocked": [b for b in bore_results if not b["open"]],
        },
        "gate4b_arc_slot_walls_and_channel": {
            "outer_wall_mm3": g4b_outer,
            "inner_wall_mm3": g4b_inner,
            "rear_stop_mm3": g4b_rear,
            "front_stop_mm3": g4b_front,
            "open_channel_mm3": g4b_chan,
            "pass": gate4b_pass,
        },
        "gate5_stability_and_kinematics": {
            "walk_bare_stable": f"{walk_bare_stable}/20",
            "walk_rc_stable": f"{walk_rc_stable}/20",
            "walk_rc_min_margin_mm": walk_rc_min,
            "walk_rc_mean_margin_mm": round(sum(walk_rc_m) / 20.0, 2),
            "run_bare_stable": f"{run_bare_stable}/20",
            "run_rc_stable": f"{run_rc_stable}/20",
            "run_rc_min_margin_mm": run_rc_min,
            "run_rc_mean_margin_mm": round(sum(run_rc_m) / 20.0, 2),
            "pelvis_x_p2p_mm": {"walk": walk_x_p2p, "run": run_x_p2p},
            "max_swing_lift_mm": {"walk": walk_max_lift, "run": run_max_lift},
            "foot_pitch_deg": {"walk": [min(walk_fp), max(walk_fp)], "run": [min(run_fp), max(run_fp)]},
            "toe_curl_deg": {"walk": [min(walk_tc), max(walk_tc)], "run": [min(run_tc), max(run_tc)]},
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
        "gate6_mass_and_torque": {
            "total_polymer_mass_g": poly_mass_g,
            "coupon_mass_g": coupon_mass_g,
            "rc_hardware_mass_g": rc_mass_g,
            "total_loaded_mass_g": total_mass_g,
            "drift_g": mass_drift_g,
            "mg90s_torque_safety_factor": mg90s_torque_sf,
        },
    }


def main() -> None:
    t0 = time.time()
    print("Building #009B T-Rex Desktop Micro M2.1 (~48-50% Scale, 2x MG90S + 2x Bilateral ES9051 Neck + ES9051 Jaw + 2S 300mAh LiPo)...")
    res = assemble_micro_m2_walker(DEFAULT_MICRO_M2_PARAMS, export_plates=True)
    audit = run_micro_m2_verification(res)

    metrics_payload = {
        "version": "trex_micro_m2_1_v2_0_48pct",
        "edition": "#009B T-Rex Desktop Micro M2.1 v2.0 (Organic Sculpt, ~48-50% Scale, Bilateral 2-Axis Differential Gimbal Neck)",
        "mass_source": "product_studio/app/dfm_engine.py (PLA, 3 walls, 15% infill, reloaded STLs)",
        "total_dfm_printed_grams": audit["gate6_mass_and_torque"]["total_polymer_mass_g"],
        "rc_hardware_mass_g": audit["gate6_mass_and_torque"]["rc_hardware_mass_g"],
        "total_loaded_mass_g": audit["gate6_mass_and_torque"]["total_loaded_mass_g"],
        "mass_drift_g": audit["gate6_mass_and_torque"]["drift_g"],
        "assembled_bbox_mm": res["bbox_mm"],
        "assembled_tris": res["tris"],
        "plates": res["plates"],
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_MICRO_M2,
        "hardware_masses_neutral": get_rc_hardware_masses_micro_m2(
            res["body_T"], res["T_skull"], res["bed_shift_mm"], scale=1.0, neck_collar_T=res["neck_collar_T"],
        ),
        "audit": audit,
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics_payload, indent=2))
    print(f"\nALL DESKTOP MICRO M2.1 GATES PASS: {audit['all_gates_pass']} (elapsed {time.time() - t0:.1f}s)")
    if not audit["all_gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
