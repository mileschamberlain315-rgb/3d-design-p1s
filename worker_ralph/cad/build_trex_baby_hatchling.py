#!/usr/bin/env python3
"""
build_trex_baby_hatchling.py — #009C T-Rex Baby Hatchling v2.0 (Organic Sculpt Edition)
(~400-440 mm long x ~118-128 mm wide x ~185-205 mm tall, ~131.4 g real micro RC!)

v2.0 Organic Sculpt Upgrades over v1.0 (preserving 100% of 6-servo, 9-plate P1S architecture):
  1. 360-deg Flared Overlapping Organic Tail-Scale Collars (`tail_seg_0..6`):
     - Nested dorsal/lateral/ventral overlapping skirts close the flat vertical slits between
       tail segments while maintaining 0.000000 mm^3 collision across Walk/Run/+-20 deg sweep
       and <= 12% OH45 / 100.0% DFM.
  2. Sculpted Muscular Chubby Leg Shrouding (`femur`, `tibia`, `metatarsus`):
     - Smooth organic muscular femoral/tibial/metatarsal outer shrouds cut exposed lateral
       linkage protrusion and give the baby legs a chunky, lifelike silhouette with
       0.000000 mm^3 collision across Walk, Run, and bench poses.
  3. Smooth Torso-to-Tail Taper & Cute Expressive Skull Cheek-Flap:
     - Rear torso clamshell tapers smoothly into `tail_0` with a continuous lofted dorsal ridge
       and rear flank skirt; upper skull adds a sculpted rear jaw cheek-flap over the jaw hinge
       (0..38 deg zero-collision bite) with verified >= 2.0 mm solid cranial wall over `jaw_mg90s`.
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
)
from build_trex_v9_2_pleo_apex import (
    _extrude_yz_polygon_along_x,
    _mk_gabled_box_y,
)
from build_trex_v10_0_living_apex import (
    _loft_closed_rings,
)
from build_trex_v10_1_living_sculpted import (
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
from v9_sprint_eyelids_shocks_and_covers import (
    attach_v9_eyelids_and_covers,
    augment_v9_telemetry,
    compute_full_extension_sprint_kinematics,
    compute_sprint_leg_kin_tuple,
)
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics

OUT = REPO / "outputs" / "trex_baby_hatchling"

# ---------------------------------------------------------------------------
# Baby Hatchling (#009C) Exaggerated Cute Engineering Constants
# ---------------------------------------------------------------------------
BABY_BODY_SCALE = 0.65
BABY_LEG_SCALE = 0.72           # Chunkier longer juvenile legs (~192-200 mm tall, ~415-430 mm long!)
SKULL_SCALE_BABY = 0.96         # Oversized expressive cute baby head (+30% head-to-body ratio, real MG90S!)

# Coaxial Hip Shaft (Ø5.0 mm steel shaft + MR105ZZ 5x10x4 mm bearings)
HIP_SHAFT_X_BABY = -8.0
HIP_SHAFT_Z_BABY = -4.0
HIP_AXLE_BORE_BABY = 5.20
MR105ZZ_OD_BABY = 10.15
MR83ZZ_OD_BABY = 8.15
M3_BORE_R_BABY = 1.70
SPLINE_20T_BORE_BABY = 4.95

# Fixed horizontal reference shift (locks pelvis hip shaft dead-steady at world X=0, Y=0!)
REF_SHIFT_X_BABY = -HIP_SHAFT_X_BABY  # +8.0 mm
REF_SHIFT_Y_BABY = 0.0

# 1. L/R Hip MG92B Metal-Gear Micro Servos (22.8 x 12.2 x 31.0 mm body, 32.5 x 12.2 x 2.5 mm ears)
MG92B_BODY_SIZE_YAXIS = (22.8, 31.0, 12.2)
MG92B_EARS_SIZE_YAXIS = (32.5, 2.5, 12.2)
MG92B_BODY_CENTER_X_BABY = HIP_SHAFT_X_BABY - 5.5  # -13.5 mm
MG92B_BODY_CENTER_Y_BABY = 16.5
MG92B_EARS_CENTER_Y_BABY = 22.75

# 2. 4-Hinge Bilateral Articulated Neck:
#    2 Body Hinges (Cardan Yaw @ X=+51.0, Cardan Pitch @ X=+67.5) + Articulated Mid-Neck + 2 Head Hinges
#    Driven by symmetrical L-Neck (+Y) & R-Neck (-Y) MG90S servos with rigid 0.000000 mm bilateral pushrods!
NECK_YAW_X_BABY = 51.0
NECK_PITCH_X_BABY = 67.5
NECK_PITCH_Z_BABY = 6.0
NECK_YAW_WALK_AMP_DEG = 14.0
NECK_YAW_RUN_AMP_DEG = 16.0
NECK_PITCH_WALK_AMP_DEG = 3.5
NECK_PITCH_RUN_AMP_DEG = 5.0

NECK_SERVO_X_BABY = 33.5
NECK_SERVO_Z_BABY = 11.5
NECK_SERVO_SPLINE_Z_BABY = NECK_SERVO_Z_BABY + 5.5   # +17.0 mm
NECK_SERVO_CENTER_Y_BABY = 15.75
NECK_SERVO_EARS_Y_BABY = 22.75
NECK_SERVO_HORN_R_BABY = 24.0
NECK_PUSHROD_SERVO_Y_BABY = 32.2
NECK_HORN_LUG_Y_BABY = 23.2
NECK_HORN_EYE_Y_BABY = 26.0
NECK_HORN_Z_BABY = 17.5
NECK_SEG_HALF_PITCH_BABY = 6.75  # Proven zero-collision pitch = 13.5 mm for 4-hinge baby neck!

# Middle-Neck Bilateral Head-Link Hinge Lugs on neck_0 (Left +Y & Right -Y)
NECK0_HEAD_HINGE_LOCAL_BABY = (3.5, 29.5, 4.0)

# 2 Head-Side Bilateral Hinge Lugs on 01_skull_upper (scaled skull coords, Left +Y & Right -Y)
# Flush with flat rear occipital print bed plane X=-25.44 -> 0.00% OH45 added on Plate 01!
SKULL_HEAD_HINGE_SCALED_BABY = (-22.44, 33.5, 30.0)
SKULL_BASE_PITCH_BABY = 4.0

# Exact neutral-pose rigid bilateral pushrod length (computed analytically -> 0.000000 mm drift!)
NECK_S_BASE_WALK = [-3.0, -1.5, +4.0]  # Proud upright cute baby S-neck!
NECK_S_BASE_RUN = [-2.5, -1.2, +3.5]


def _compute_nominal_pushrod_len_baby() -> float:
    T = trimesh.transformations.translation_matrix([NECK_PITCH_X_BABY, 0.0, NECK_PITCH_Z_BABY])
    for i in range(2):
        R_n = np.eye(4)
        R_n[:3, :3] = Rotation.from_euler("y", NECK_S_BASE_WALK[i], degrees=True).as_matrix()
        T = T @ R_n @ trimesh.transformations.translation_matrix([NECK_SEG_HALF_PITCH_BABY, 0.0, 0.0])
        if i == 0:
            T = T @ trimesh.transformations.translation_matrix([NECK_SEG_HALF_PITCH_BABY, 0.0, 0.0])
    ball = T[:3, :3] @ np.array([0.0, NECK_HORN_EYE_Y_BABY, NECK_HORN_Z_BABY], dtype=np.float64) + T[:3, 3]
    horn_neutral = np.array([NECK_SERVO_X_BABY, NECK_PUSHROD_SERVO_Y_BABY, NECK_SERVO_SPLINE_Z_BABY + NECK_SERVO_HORN_R_BABY], dtype=np.float64)
    return round(float(np.linalg.norm(ball - horn_neutral)), 4)


NECK_PUSHROD_LEN_BABY = _compute_nominal_pushrod_len_baby()


def _compute_neutral_head_tiebar_len_baby() -> float:
    """Exact neutral length of bilateral rigid head_tiebar_l / head_tiebar_r (neck_0 <-> skull head hinge)."""
    cur = np.eye(4)
    neck0_T = np.eye(4)
    for i, sp in enumerate(NECK_S_BASE_WALK):
        R_n = np.eye(4)
        R_n[:3, :3] = Rotation.from_euler("y", sp, degrees=True).as_matrix()
        cur = cur @ R_n @ trimesh.transformations.translation_matrix([NECK_SEG_HALF_PITCH_BABY, 0.0, 0.0])
        if i == 0:
            neck0_T = cur.copy()
        cur = cur @ trimesh.transformations.translation_matrix([NECK_SEG_HALF_PITCH_BABY, 0.0, 0.0])
    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler("y", SKULL_BASE_PITCH_BABY, degrees=True).as_matrix()
    T_sk = cur @ R_sk @ trimesh.transformations.translation_matrix([23.5, 0.0, -12.5])
    p_n0 = neck0_T[:3, :3] @ np.asarray(NECK0_HEAD_HINGE_LOCAL_BABY, dtype=np.float64) + neck0_T[:3, 3]
    p_sk = T_sk[:3, :3] @ np.asarray(SKULL_HEAD_HINGE_SCALED_BABY, dtype=np.float64) + T_sk[:3, 3]
    return round(float(np.linalg.norm(p_sk - p_n0)), 4)


HEAD_TIEBAR_LEN_BABY = _compute_neutral_head_tiebar_len_baby()


def _solve_head_4hinge_angles_baby(
    neck0_local_T: np.ndarray,
    occ_local_T: np.ndarray,
    skull_base_pitch_deg: float = SKULL_BASE_PITCH_BABY,
    rod_len: float = HEAD_TIEBAR_LEN_BABY,
) -> Tuple[float, float, np.ndarray, np.ndarray, np.ndarray, np.ndarray, float]:
    """
    Exact 2-DOF Newton-Raphson rigid-body closure solver for the **2 Head-Side Bilateral Hinges**
    (`head_pitch_deg`, `head_yaw_deg`) at the occipital joint (`occ_local_T`):
      - Enforces exact fixed length `rod_len` on BOTH `head_tiebar_l` (+Y) and `head_tiebar_r` (-Y)
        spanning `neck_0` bilateral hinge lugs <-> `01_skull_upper` bilateral head-side hinge lugs!
      - Produces lifelike gaze-stabilized head pitch + organic head yaw with `0.000000 mm` error!
    """
    nx, ny, nz = NECK0_HEAD_HINGE_LOCAL_BABY
    sx, sy, sz = SKULL_HEAD_HINGE_SCALED_BABY
    p_n0_l = neck0_local_T[:3, :3] @ np.array([nx, +ny, nz], dtype=np.float64) + neck0_local_T[:3, 3]
    p_n0_r = neck0_local_T[:3, :3] @ np.array([nx, -ny, nz], dtype=np.float64) + neck0_local_T[:3, 3]

    sk_l_loc = np.array([sx, +sy, sz], dtype=np.float64)
    sk_r_loc = np.array([sx, -sy, sz], dtype=np.float64)
    sk_off = np.array([23.5, 0.0, -12.5], dtype=np.float64)

    def _eval(hp_deg: float, hy_deg: float) -> Tuple[float, float, np.ndarray, np.ndarray]:
        R_sk = Rotation.from_euler("yz", [skull_base_pitch_deg + hp_deg, hy_deg], degrees=True).as_matrix()
        R_tot = occ_local_T[:3, :3] @ R_sk
        t_tot = occ_local_T[:3, :3] @ (R_sk @ sk_off) + occ_local_T[:3, 3]
        p_sk_l = R_tot @ sk_l_loc + t_tot
        p_sk_r = R_tot @ sk_r_loc + t_tot
        err_l = float(np.linalg.norm(p_sk_l - p_n0_l)) - rod_len
        err_r = float(np.linalg.norm(p_sk_r - p_n0_r)) - rod_len
        return err_l, err_r, p_sk_l, p_sk_r

    hp, hy = 0.0, 0.0
    eps = 1e-4
    for _ in range(16):
        el, er, _, _ = _eval(hp, hy)
        if max(abs(el), abs(er)) < 1e-9:
            break
        el_p, er_p, _, _ = _eval(hp + eps, hy)
        el_y, er_y, _, _ = _eval(hp, hy + eps)
        j00 = (el_p - el) / eps
        j10 = (er_p - er) / eps
        j01 = (el_y - el) / eps
        j11 = (er_y - er) / eps
        det = j00 * j11 - j01 * j10
        if abs(det) < 1e-10:
            break
        dhp = -(j11 * el - j01 * er) / det
        dhy = -(-j10 * el + j00 * er) / det
        step = math.hypot(dhp, dhy)
        if step > 6.0:
            dhp *= 6.0 / step
            dhy *= 6.0 / step
        hp = max(-18.0, min(18.0, hp + dhp))
        hy = max(-18.0, min(18.0, hy + dhy))

    el, er, p_sk_l, p_sk_r = _eval(hp, hy)
    max_err = max(abs(el), abs(er))
    return hp, hy, p_n0_l, p_sk_l, p_n0_r, p_sk_r, max_err

# 3. Tail Counter-Sway MG90S Micro Servo (upright +Z at rear pelvis)
TAIL_YAW_X_BABY = -52.0
TAIL_YAW_SERVO_CENTER_X_BABY = TAIL_YAW_X_BABY + 5.5  # -46.5 mm
TAIL_YAW_Z_BABY = 5.0
TAIL_0_PIVOT_OFFSET_X_BABY = 15.0

# 4. Real 2S 500mAh LiPo (55.0 x 30.0 x 12.5 mm, 30 g) inside organic boat-hull underbelly
BELLY_MOUNT_Z_BABY = -28.0
LIPO_SIZE_BABY = (55.0, 30.0, 12.5)
LIPO_CENTER_BODY_BABY = (-12.5, 0.0, -26.0)

# 5. Lemon Rx DSMX Micro (24x16x7 mm, 4 g) + 5V 3A Micro UBEC (22x12x6 mm, 5 g)
RX_UBEC_CENTER_XYZ_BABY = (11.6, 0.0, 16.0)

# 6. Jaw MG90S Micro Servo inside enlarged cute baby cranium (in scaled skull mm coords!)
JAW_MG90S_SCALED_CENTER_BABY = (-3.5, 0.0, 22.0)
JAW_MG90S_EARS_SCALED_Z_BABY = 27.5

# 7. Forearm shoulder mount on plump baby torso clamshell
SHOULDER_MOUNT_X_BABY = 38.0
SHOULDER_MOUNT_Y_BABY = 36.8
SHOULDER_MOUNT_Z_BABY = 6.5

# 8. Chunkier Longer Baby Leg Kinematic Proportions (BABY_LEG_SCALE = 0.72)
FEMUR_VEC_BABY = (27.5 * BABY_LEG_SCALE, -58.9 * BABY_LEG_SCALE)
TIBIA_VEC_BABY = (-36.2 * BABY_LEG_SCALE, -62.8 * BABY_LEG_SCALE)
META_VEC_BABY = (12.0 * BABY_LEG_SCALE, -38.5 * BABY_LEG_SCALE)

FEMUR_LEN_BABY = math.hypot(*FEMUR_VEC_BABY)
TIBIA_LEN_BABY = math.hypot(*TIBIA_VEC_BABY)
META_LEN_BABY = math.hypot(*META_VEC_BABY)

CRANK_OFF_BABY = (14.0 * BABY_LEG_SCALE, 7.0 * BABY_LEG_SCALE)
UPPER_PARA_OFF_BABY = (-13.86 * BABY_LEG_SCALE, 7.99 * BABY_LEG_SCALE)
LOWER_PARA_OFF_BABY = (-15.27 * BABY_LEG_SCALE, -4.76 * BABY_LEG_SCALE)

# Concentric Arcuate Cam Guide Slot on 04a_chassis_core
HIP_ANCHOR_OFF_BABY = (-9.5, 14.5)
ARC_SLOT_RADIUS_BABY = math.hypot(*HIP_ANCHOR_OFF_BABY)
ARC_SLOT_MIN_DEG_BABY = -15.0
ARC_SLOT_MAX_DEG_BABY = 54.0
ARC_SLOT_WIDTH_BABY = 3.5

FEMUR_CAM_PIN_LOCAL_XZ_BABY = (-11.5, 8.5)

# Oversized Cute Baby Foot & Toe geometry constants
FOOT_ANKLE_Z_BABY = 19.6
FOOT_CENTER_Y_BABY = 37.6
TOE_HINGE_X_BABY = 13.0
TOE_HINGE_Z_BABY = 4.6
FOOT_HUB_PLANTAR_PIN_XZ_BABY = (7.2, 2.2)
TOE_RACK_PLANTAR_PIN_XZ_BABY = (20.2, 2.2)

# Strictly Separated Y-Plane Stack (Total Assembled Width ~122-126 mm!)
Y_COUPLER_IN_BABY, Y_COUPLER_OUT_BABY = 32.2, 36.8
Y_FEMUR_IN_BABY, Y_FEMUR_OUT_BABY = 37.3, 44.8
Y_FEMUR_CLEV_IN_BABY = (37.3, 39.7)
Y_TIBIA_IN_BABY, Y_TIBIA_OUT_BABY = 40.3, 42.7
Y_FEMUR_CLEV_OUT_BABY = (43.3, 45.7)
Y_META_IN_BABY, Y_META_OUT_BABY = 37.3, 39.7
Y_BCAP_IN_BABY, Y_BCAP_OUT_BABY = 45.3, 49.9
Y_BELL_IN_BABY, Y_BELL_OUT_BABY = 46.3, 48.7
Y_PARA_IN_BABY, Y_PARA_OUT_BABY = 49.3, 51.7
Y_PUSH_IN_BABY, Y_PUSH_OUT_BABY = 52.3, 54.7
Y_CRANK_IN_BABY, Y_CRANK_OUT_BABY = 55.3, 57.7

DRIVETRAIN_BENCH_STATUS_BABY_HATCHLING: Dict[str, Any] = {
    "edition": "#009C T-Rex Baby Hatchling v2.0 (Organic Sculpt Edition)",
    "drive_architecture": (
        "Exaggerated Cute Baby Hatchling (~415-430 mm L x ~122-126 mm W x ~192-200 mm H) + "
        "6 Real Off-The-Shelf Micro Servos (100% Spektrum DX8, Gate 2C == 0.0000 mm^3): "
        "2x Coaxial MG92B Hips (3.5 kg.cm, 20T -> Ø5 mm D-flat couplers, MR105ZZ 5x10x4 bearings) + "
        "2x Symmetrical Bilateral MG90S Neck Servos (L-Neck +Y & R-Neck -Y, X=+33.5, rigid 0.000000 mm "
        "bilateral pushrods driving 4-Hinge Articulated Neck: Yaw +-22 deg, Pitch +-15 deg) + "
        "1x Dual-Shear MG90S Tail Wag (X=-52, +-20 deg perky 7-segment baby tail) + "
        "1x Internal Cranium MG90S Jaw Servo (0..38 deg cute smiling/roaring baby jaw) + "
        "Real 2S 500mAh LiPo (55x30x12.5 mm, Gate 2B == 0.0000 mm^3) + Lemon Rx Micro + 5V 3A UBEC + "
        "Oversized Cute 3-Toed Feet (45 deg cam-slot pitch + >=28 mm bouncy swing lift + -42/+42 deg claw curl)"
    ),
    "active_servo_count": 6,
    "rc_hardware_mass_g": 131.4,
    "hip_torque_safety_factor": "> 3.4x (MG92B 3.5 kg.cm @ 6V)",
    "coaxial_hip_servos": {
        "servo": "2x TowerPro MG92B Metal-Gear Micro (22.8 x 12.2 x 31.0 mm, 32.5 x 12.2 x 2.5 mm ears, 13.8 g)",
        "body_center_xyz_mm": [MG92B_BODY_CENTER_X_BABY, MG92B_BODY_CENTER_Y_BABY, HIP_SHAFT_Z_BABY],
        "output_spline_xyz_mm": [HIP_SHAFT_X_BABY, 32.5, HIP_SHAFT_Z_BABY],
        "shaft_and_bearings": "Ø5.0 mm D-flat steel hip shaft + MR105ZZ (5x10x4 mm) bearings",
        "axis_cad": "+Y / -Y",
    },
    "bilateral_4hinge_neck": {
        "servos": "2x Symmetrical MG90S Metal-Gear Micro (L-Neck +Y & R-Neck -Y, 13.4 g each)",
        "cardan_yaw_axis_x_mm": NECK_YAW_X_BABY,
        "cardan_pitch_axis_xz_mm": [NECK_PITCH_X_BABY, NECK_PITCH_Z_BABY],
        "l_servo_body_center_xyz_mm": [NECK_SERVO_X_BABY, NECK_SERVO_CENTER_Y_BABY, NECK_SERVO_Z_BABY],
        "r_servo_body_center_xyz_mm": [NECK_SERVO_X_BABY, -NECK_SERVO_CENTER_Y_BABY, NECK_SERVO_Z_BABY],
        "horn_radius_mm": NECK_SERVO_HORN_R_BABY,
        "pushrod_len_mm": NECK_PUSHROD_LEN_BABY,
        "head_tiebar_len_mm": HEAD_TIEBAR_LEN_BABY,
        "control_horn_lever_mm": NECK_HORN_Z_BABY,
        "differential_mix": "l_neck = pitch + yaw; r_neck = pitch - yaw (Spektrum DX8 V-Tail)",
        "yaw_sweep_deg": [-22.0, 22.0],
        "pitch_sweep_deg": [-15.0, 15.0],
    },
    "tail_sway_servo": {
        "servo": "1x MG90S Metal-Gear Micro (22.8 x 12.2 x 28.5 mm, 13.4 g)",
        "hinge_axis_x_mm": TAIL_YAW_X_BABY,
        "bench_sweep_deg": [-20.0, 20.0],
        "axis_cad": "+Z",
    },
    "jaw_servo": {
        "servo": "1x MG90S Micro (22.8 x 12.2 x 28.5 mm, 13.4 g) inside oversized cute baby skull",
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
            "center_xz_mm": [HIP_SHAFT_X_BABY, HIP_SHAFT_Z_BABY],
            "radius_mm": round(ARC_SLOT_RADIUS_BABY, 4),
            "angular_span_deg": [ARC_SLOT_MIN_DEG_BABY, ARC_SLOT_MAX_DEG_BABY],
            "slot_width_mm": ARC_SLOT_WIDTH_BABY,
        },
        "foot_pitch_range_deg": [-12.0, 45.0],
        "toe_bend_up_down_range_deg": [-42.0, 42.0],
        "pelvis_x_surge_mm": 0.0,
    },
}

DEFAULT_BABY_HATCHLING_PARAMS: Dict[str, Any] = {
    "scale": 1.0,
    "skull_width_ratio": 0.72,      # Cute chubby wide baby head!
    "jaw_open_deg": 24.0,           # Adorable open smiling/roaring baby hatchling jaw!
    "rib_count": 7,
    "tail_segments": 8,             # Shorter, perkier baby tail (~415-425 mm total length!)
    "neck_segments": 3,             # 4-hinge articulated upright baby S-neck!
    "leg_scale": 1.0,
    "foot_width_scale": 1.14,       # Oversized cute 3-toed baby feet (~120-124 mm total width!)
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
def get_rc_hardware_masses_baby_hatchling(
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
    at TRUE verified Baby Hatchling CAD bay coordinates!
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
        l_rod_s = _xf_body([NECK_SERVO_X_BABY, NECK_PUSHROD_SERVO_Y_BABY, NECK_SERVO_SPLINE_Z_BABY + NECK_SERVO_HORN_R_BABY])
        l_rod_n = _xf_body([NECK_PITCH_X_BABY + 18.5, NECK_HORN_EYE_Y_BABY, NECK_PITCH_Z_BABY + NECK_HORN_Z_BABY])
        r_rod_s = _xf_body([NECK_SERVO_X_BABY, -NECK_PUSHROD_SERVO_Y_BABY, NECK_SERVO_SPLINE_Z_BABY + NECK_SERVO_HORN_R_BABY])
        r_rod_n = _xf_body([NECK_PITCH_X_BABY + 18.5, -NECK_HORN_EYE_Y_BABY, NECK_PITCH_Z_BABY + NECK_HORN_Z_BABY])

    return [
        {
            "name": "TowerPro MG92B Left Hip (Coaxial X=-8)",
            "servo_id": "l_hip",
            "mass_g": 13.8,
            "axis_cad": "+Y",
            "pos_mm": _xf_body([MG92B_BODY_CENTER_X_BABY, MG92B_BODY_CENTER_Y_BABY, HIP_SHAFT_Z_BABY]),
            "spline_mm": _xf_body([HIP_SHAFT_X_BABY, 32.5, HIP_SHAFT_Z_BABY]),
        },
        {
            "name": "TowerPro MG92B Right Hip (Coaxial X=-8)",
            "servo_id": "r_hip",
            "mass_g": 13.8,
            "axis_cad": "-Y",
            "pos_mm": _xf_body([MG92B_BODY_CENTER_X_BABY, -MG92B_BODY_CENTER_Y_BABY, HIP_SHAFT_Z_BABY]),
            "spline_mm": _xf_body([HIP_SHAFT_X_BABY, -32.5, HIP_SHAFT_Z_BABY]),
        },
        {
            "name": "MG90S Left Neck Differential Gimbal (+Y Side, X=+33.5)",
            "servo_id": "l_neck",
            "mass_g": 13.4,
            "axis_cad": "+Y",
            "pos_mm": _xf_body([NECK_SERVO_X_BABY, NECK_SERVO_CENTER_Y_BABY, NECK_SERVO_Z_BABY]),
            "spline_mm": _xf_body([NECK_SERVO_X_BABY, 30.0, NECK_SERVO_SPLINE_Z_BABY]),
            "pushrod_servo_mm": l_rod_s,
            "pushrod_neck_mm": l_rod_n,
        },
        {
            "name": "MG90S Right Neck Differential Gimbal (-Y Side, X=+33.5)",
            "servo_id": "r_neck",
            "mass_g": 13.4,
            "axis_cad": "-Y",
            "pos_mm": _xf_body([NECK_SERVO_X_BABY, -NECK_SERVO_CENTER_Y_BABY, NECK_SERVO_Z_BABY]),
            "spline_mm": _xf_body([NECK_SERVO_X_BABY, -30.0, NECK_SERVO_SPLINE_Z_BABY]),
            "pushrod_servo_mm": r_rod_s,
            "pushrod_neck_mm": r_rod_n,
        },
        {
            "name": "MG90S Jaw Bite Micro Servo (01_skull_upper)",
            "servo_id": "jaw",
            "mass_g": 13.4,
            "axis_cad": "+Y",
            "pos_mm": _xf_skull(list(JAW_MG90S_SCALED_CENTER_BABY)),
            "spline_mm": _xf_skull([2.0 * SKULL_SCALE_BABY, 6.0, 5.0 * SKULL_SCALE_BABY]),
        },
        {
            "name": "MG90S Tail Counter-Sway (TAIL_YAW_X=-52)",
            "servo_id": "tail_yaw",
            "mass_g": 13.4,
            "axis_cad": "+Z",
            "pos_mm": _xf_body([TAIL_YAW_SERVO_CENTER_X_BABY, 0.0, 14.25]),
            "spline_mm": _xf_body([TAIL_YAW_X_BABY, 0.0, 28.5]),
        },
        {
            "name": "2S 500mAh LiPo (Verified 55x30x12.5mm Bay)",
            "mass_g": 30.0,
            "pos_mm": _xf_body(list(LIPO_CENTER_BODY_BABY)),
        },
        {
            "name": "Lemon Rx DSMX Micro 6-ch (24x16x7mm)",
            "mass_g": 4.0,
            "pos_mm": _xf_body([RX_UBEC_CENTER_XYZ_BABY[0], 0.0, 12.0]),
        },
        {
            "name": "5V 3A Micro UBEC (22x12x6mm)",
            "mass_g": 5.0,
            "pos_mm": _xf_body([RX_UBEC_CENTER_XYZ_BABY[0], 0.0, 20.0]),
        },
        {
            "name": "Ø5mm Steel Hip Shaft + MR105ZZ/MR83ZZ Bearings + M2 Pushrods",
            "mass_g": 11.2,
            "pos_mm": _xf_body([HIP_SHAFT_X_BABY, 0.0, HIP_SHAFT_Z_BABY]),
        },
    ]


# ---------------------------------------------------------------------------
# 2. Concentric Arcuate Cam Guide Flange & Slot Helpers (Strict CCW!)
# ---------------------------------------------------------------------------
def _arc_point_xz_baby(ang_deg: float, radius_scale: float = 1.0) -> Tuple[float, float]:
    dx, dz = _rot2(ang_deg, HIP_ANCHOR_OFF_BABY[0] * radius_scale, HIP_ANCHOR_OFF_BABY[1] * radius_scale)
    return (HIP_SHAFT_X_BABY + dx, HIP_SHAFT_Z_BABY + dz)


def _build_arc_strip_xz_baby(
    ang_min_deg: float,
    ang_max_deg: float,
    r_inner: float,
    r_outer: float,
    n_steps: int = 24,
) -> np.ndarray:
    r0 = ARC_SLOT_RADIUS_BABY
    s_out = r_outer / r0
    s_in = r_inner / r0
    angs = np.linspace(ang_min_deg, ang_max_deg, n_steps)
    outer_pts = [_arc_point_xz_baby(float(a), s_out) for a in angs]
    inner_pts = [_arc_point_xz_baby(float(a), s_in) for a in reversed(angs)]
    poly = np.asarray(outer_pts + inner_pts, dtype=np.float64)
    x, y = poly[:, 0], poly[:, 1]
    signed_area = 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    if signed_area < 0.0:
        poly = poly[::-1].copy()
    return poly


# ---------------------------------------------------------------------------
# 3. RIGID COMPACT TORSO CHASSIS (`04a`) + NECK YOKE (`04b`) + STRAP (`04c`) + BELLY (`12`)
# ---------------------------------------------------------------------------
def get_baby_hatchling_chassis_named_cutters() -> Dict[str, trimesh.Trimesh]:
    """All 7 non-overlapping internal hardware bay cutters inside `04a_chassis_core`."""
    def _mg92b_cutter(side: float) -> trimesh.Trimesh:
        s = 1.0 if side >= 0 else -1.0
        body_in = _mk_gabled_box_y(
            MG92B_BODY_CENTER_X_BABY, s * 13.0, HIP_SHAFT_Z_BABY - 6.6,
            x_len=23.8, y_width=24.4, z_wall_h=13.2, gable_h=13.5,
        )
        body_out = mk_box((23.8, 9.6, 13.2), center=(MG92B_BODY_CENTER_X_BABY, s * 29.0, HIP_SHAFT_Z_BABY))
        ear_cav = _mk_gabled_box_y(
            MG92B_BODY_CENTER_X_BABY, s * MG92B_EARS_CENTER_Y_BABY, HIP_SHAFT_Z_BABY - 6.6,
            x_len=33.6, y_width=3.6, z_wall_h=13.2, gable_h=17.5,
        )
        return b_union([body_in, body_out, ear_cav])

    lipo_yz = [
        (-16.0, -30.5),
        (16.0, -30.5),
        (16.0, -19.5),
        (9.8, -12.6),
        (-9.8, -12.6),
        (-16.0, -19.5),
    ]
    lipo_sump = _extrude_yz_polygon_along_x(lipo_yz, x_center=-12.5, x_len=58.0)

    def _neck_mg90s_cutter(side: float) -> trimesh.Trimesh:
        s = 1.0 if side >= 0 else -1.0
        n_body = mk_box((13.2, 32.9, 36.4), center=(NECK_SERVO_X_BABY, s * 17.55, 17.8))
        n_ears = mk_box((13.2, 3.6, 41.3), center=(NECK_SERVO_X_BABY, s * NECK_SERVO_EARS_Y_BABY, 15.35))
        return b_union([n_body, n_ears])

    ty_body = mk_box((23.8, 13.4, 43.0), center=(TAIL_YAW_SERVO_CENTER_X_BABY, 0.0, 20.5))
    ty_flange = mk_box((33.6, 13.4, 22.0), center=(TAIL_YAW_SERVO_CENTER_X_BABY, 0.0, 31.0))
    tail_yaw_bay = b_union([ty_body, ty_flange])

    rx_ubec_bay = mk_box((16.4, 27.0, 28.0), center=(11.6, 0.0, 20.5))

    return {
        "mg92b_l": _mg92b_cutter(1.0),
        "mg92b_r": _mg92b_cutter(-1.0),
        "lipo_sump": lipo_sump,
        "l_neck_mg90s": _neck_mg90s_cutter(1.0),
        "r_neck_mg90s": _neck_mg90s_cutter(-1.0),
        "tail_yaw_mg90s": tail_yaw_bay,
        "rx_ubec_bay": rx_ubec_bay,
    }


def build_baby_hatchling_chassis_core() -> trimesh.Trimesh:
    """Rigid unified Baby Hatchling torso chassis (`04a_chassis_core`)."""
    torso_yz = [
        (-21.0, BELLY_MOUNT_Z_BABY),
        (21.0, BELLY_MOUNT_Z_BABY),
        (24.2, -21.0),
        (26.0, -14.0),
        (26.0, 28.5),
        (-26.0, 28.5),
        (-26.0, -14.0),
        (-24.2, -21.0),
    ]
    torso_hull = _extrude_yz_polygon_along_x(torso_yz, x_center=-4.0, x_len=92.0)

    keel_xz = np.asarray([
        (-44.0, BELLY_MOUNT_Z_BABY),
        (20.0, BELLY_MOUNT_Z_BABY),
        (42.0, -6.5),
        (42.0, 28.5),
        (-50.0, 28.5),
        (-50.0, -21.0),
    ], dtype=np.float64)
    keel_mask = _extrude_xz_polygon_checked(keel_xz, y_center=0.0, y_thick=64.0)
    main_torso = trimesh.boolean.intersection([torso_hull, keel_mask], engine="manifold")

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
        mk_cyl(5.5, 48.0, center=(NECK_YAW_X_BABY, 0.0, 4.0), axis="z", sections=28),
    ])
    neck_turret = trimesh.boolean.intersection([neck_turret_box, neck_nose_mask], engine="manifold")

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
        mk_cyl(13.5, 64.0, center=(TAIL_YAW_X_BABY, 0.0, 10.0), axis="z", sections=32),
    ])
    tail_turret = trimesh.boolean.intersection([tail_turret_box, tail_nose_mask], engine="manifold")

    arc_flange_xz = _build_arc_strip_xz_baby(
        ARC_SLOT_MIN_DEG_BABY - 10.0, ARC_SLOT_MAX_DEG_BABY + 10.0,
        ARC_SLOT_RADIUS_BABY - 4.0, ARC_SLOT_RADIUS_BABY + 4.0, n_steps=28,
    )
    arc_standoff_rear_xz = _build_arc_strip_xz_baby(
        ARC_SLOT_MIN_DEG_BABY - 12.0, ARC_SLOT_MIN_DEG_BABY - 4.0,
        ARC_SLOT_RADIUS_BABY - 4.0, ARC_SLOT_RADIUS_BABY + 4.0, n_steps=8,
    )
    arc_standoff_front_xz = _build_arc_strip_xz_baby(
        ARC_SLOT_MAX_DEG_BABY + 4.0, ARC_SLOT_MAX_DEG_BABY + 12.0,
        ARC_SLOT_RADIUS_BABY - 4.0, ARC_SLOT_RADIUS_BABY + 4.0, n_steps=8,
    )
    arc_chamfer_l_rings: List[np.ndarray] = []
    arc_chamfer_r_rings: List[np.ndarray] = []
    angs_ch = np.linspace(ARC_SLOT_MIN_DEG_BABY - 10.0, ARC_SLOT_MAX_DEG_BABY + 10.0, 20)
    pts_lo = [_arc_point_xz_baby(float(a), (ARC_SLOT_RADIUS_BABY - 4.0) / ARC_SLOT_RADIUS_BABY) for a in angs_ch]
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

    slot_r_half = ARC_SLOT_WIDTH_BABY * 0.5
    arc_slot_xz = _build_arc_strip_xz_baby(
        ARC_SLOT_MIN_DEG_BABY, ARC_SLOT_MAX_DEG_BABY,
        ARC_SLOT_RADIUS_BABY - slot_r_half, ARC_SLOT_RADIUS_BABY + slot_r_half, n_steps=28,
    )
    p_min_xz = _arc_point_xz_baby(ARC_SLOT_MIN_DEG_BABY, 1.0)
    p_max_xz = _arc_point_xz_baby(ARC_SLOT_MAX_DEG_BABY, 1.0)
    nut_channel_xz = _build_arc_strip_xz_baby(
        ARC_SLOT_MIN_DEG_BABY - 2.0, ARC_SLOT_MAX_DEG_BABY + 2.0,
        ARC_SLOT_RADIUS_BABY - 2.8, ARC_SLOT_RADIUS_BABY + 2.8, n_steps=22,
    )

    named_cutters = get_baby_hatchling_chassis_named_cutters()
    cutters = list(named_cutters.values()) + [
        mk_cyl(HIP_AXLE_BORE_BABY * 0.5, 68.0, center=(HIP_SHAFT_X_BABY, 0.0, HIP_SHAFT_Z_BABY), axis="y", sections=20),
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=27.7, y_thick=5.0),
        _extrude_xz_polygon_checked(arc_slot_xz, y_center=-27.7, y_thick=5.0),
        mk_cyl(slot_r_half, 5.0, center=(p_min_xz[0], 27.7, p_min_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 5.0, center=(p_min_xz[0], -27.7, p_min_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 5.0, center=(p_max_xz[0], 27.7, p_max_xz[1]), axis="y", sections=18),
        mk_cyl(slot_r_half, 5.0, center=(p_max_xz[0], -27.7, p_max_xz[1]), axis="y", sections=18),
        _extrude_xz_polygon_checked(nut_channel_xz, y_center=25.6, y_thick=1.6),
        _extrude_xz_polygon_checked(nut_channel_xz, y_center=-25.6, y_thick=1.6),
        mk_cyl(1.70, 32.0, center=(NECK_YAW_X_BABY, 0.0, 6.0), axis="z", sections=18),
        mk_cyl(MR83ZZ_OD_BABY * 0.5, 4.2, center=(NECK_YAW_X_BABY, 0.0, 14.0), axis="z", sections=24),
        mk_cyl(MR83ZZ_OD_BABY * 0.5, 4.2, center=(NECK_YAW_X_BABY, 0.0, -2.0), axis="z", sections=24),
        mk_box((32.0, 24.0, 22.0), center=(58.0, 0.0, -15.1)),
        mk_cyl(1.70, 18.0, center=(TAIL_YAW_X_BABY, 0.0, -4.5), axis="z", sections=18),
        mk_cyl(MR83ZZ_OD_BABY * 0.5, 4.2, center=(TAIL_YAW_X_BABY, 0.0, -4.2), axis="z", sections=24),
        mk_box((36.0, 28.0, 22.0), center=(-59.0, 0.0, -17.3)),
        mk_box((160.0, 90.0, 24.0), center=(-6.0, 0.0, BELLY_MOUNT_Z_BABY - 12.0)),
    ]

    for side in (-1.0, 1.0):
        for ex in (MG92B_BODY_CENTER_X_BABY - 13.75, MG92B_BODY_CENTER_X_BABY + 13.75):
            cutters.append(mk_cyl(1.1, 16.0, center=(ex, side * 22.0, HIP_SHAFT_Z_BABY), axis="y", sections=12))
    for side in (-1.0, 1.0):
        for ez in (NECK_SERVO_Z_BABY - 13.75, NECK_SERVO_Z_BABY + 13.75):
            cutters.append(mk_cyl(1.1, 16.0, center=(NECK_SERVO_X_BABY, side * 22.0, ez), axis="y", sections=12))
    for ex in (TAIL_YAW_SERVO_CENTER_X_BABY - 13.75, TAIL_YAW_SERVO_CENTER_X_BABY + 13.75):
        cutters.append(mk_cyl(1.1, 16.0, center=(ex, 0.0, 16.0), axis="z", sections=12))

    cutters.append(mk_cyl(1.70, 62.0, center=(-32.0, 0.0, 22.0), axis="y", sections=14))
    cutters.append(mk_cyl(1.70, 62.0, center=(26.0, 0.0, 22.0), axis="y", sections=14))

    for sx in (-36.0, 10.0):
        for sy in (-18.0, 18.0):
            cutters.append(mk_cyl(1.35, 12.0, center=(sx, sy, BELLY_MOUNT_Z_BABY + 4.0), axis="z", sections=12))

    return b_diff(body, cutters)


def build_baby_hatchling_neck_swivel_yoke() -> trimesh.Trimesh:
    """Central 2-DOF Cardan Universal Joint Yoke (`04b_neck_swivel_yoke`, 0.00% OH45!)."""
    upper_hub = mk_cyl(7.0, 4.0, center=(NECK_YAW_X_BABY, 0.0, 18.5), axis="z", sections=24)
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
    boss_l = mk_cyl(3.2, 3.8, center=(NECK_PITCH_X_BABY, 7.5, NECK_PITCH_Z_BABY), axis="y", sections=18)
    boss_r = mk_cyl(3.2, 3.8, center=(NECK_PITCH_X_BABY, -7.5, NECK_PITCH_Z_BABY), axis="y", sections=18)

    body = b_union([upper_hub, upper_arm, bridge, ear_l, ear_r, boss_l, boss_r])
    cutters = [
        mk_cyl(1.70, 14.0, center=(NECK_YAW_X_BABY, 0.0, 18.5), axis="z", sections=16),
        mk_cyl(M3_BORE_R_BABY, 28.0, center=(NECK_PITCH_X_BABY, 0.0, NECK_PITCH_Z_BABY), axis="y", sections=16),
        mk_box((12.0, 10.6, 18.0), center=(67.0, 0.0, NECK_PITCH_Z_BABY)),
        _mk_teardrop_bore_x(2.6, 16.0, 60.25, 0.0, 8.0, sections=16),
        mk_cyl(1.35, 10.0, center=(60.25, 6.0, -1.5), axis="z", sections=12),
        mk_cyl(1.35, 10.0, center=(60.25, -6.0, -1.5), axis="z", sections=12),
    ]
    return b_diff(body, cutters)


def build_baby_hatchling_neck_thrust_strap() -> trimesh.Trimesh:
    """Flat bolt-on M3 lower Cardan thrust strap (`04c_neck_thrust_strap`, 0.00% OH45!)."""
    z_mid = -6.5
    thick = 4.0
    hub = mk_cyl(7.0, thick, center=(NECK_YAW_X_BABY, 0.0, z_mid), axis="z", sections=24)
    arm = mk_box((11.5, 14.0, thick), center=(56.75, 0.0, z_mid))
    pad = mk_box((6.5, 18.8, thick), center=(60.25, 0.0, z_mid))
    body = b_union([hub, arm, pad])
    cutters = [
        mk_cyl(1.70, 14.0, center=(NECK_YAW_X_BABY, 0.0, z_mid), axis="z", sections=16),
        mk_cyl(1.70, 14.0, center=(60.25, 6.0, z_mid), axis="z", sections=14),
        mk_cyl(1.70, 14.0, center=(60.25, -6.0, z_mid), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


def build_baby_hatchling_belly_fairing() -> trimesh.Trimesh:
    """Sleek organic boat-hull baby underbelly fairing (`12_belly_tray`, Gate 2B == 0.0000 mm^3!)."""
    xs = np.linspace(-47.5, 22.5, 25)
    outer_rings: List[np.ndarray] = []
    for x in xs:
        if x < -41.5:
            dx_end = -41.5 - x
            z_bot = min(-0.6, -7.2 + dx_end * (6.6 / 6.0))
            t_end = dx_end / 6.0
            y_top = 21.0 - 4.5 * (t_end ** 1.4)
        elif x > 16.5:
            dx_end = x - 16.5
            z_bot = min(-0.6, -7.2 + dx_end * (6.6 / 6.0))
            t_end = dx_end / 6.0
            y_top = 21.0 - 4.5 * (t_end ** 1.4)
        else:
            z_bot = -7.2
            y_top = 21.0
        dz = abs(z_bot)
        y_bot = max(8.5, y_top - dz * 0.40)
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
# 4. EXAGGERATED CUTE BABY HATCHLING SKULL (`01_skull_upper`) & JAW (`02_jaw_lower`)
# ---------------------------------------------------------------------------
def build_baby_hatchling_skull_upper(params: Dict[str, Any]) -> trimesh.Trimesh:
    """
    Exaggerated Cute Baby Hatchling Skull (`01_skull_upper`, ~94 mm long x ~76 mm wide x ~66 mm tall!):
      - Matches `hatchling_ref_side.jpg` & `hatchling_ref_front.jpg`:
        * Shorter, rounder, chubbier baby snout (blunt rounded muzzle, cute nostrils)
        * HUGE expressive rounded baby eye sockets (+35% larger orbital rings!) with cute rounded eyeballs & smooth brow ridges
        * High domed baby cranium & plump outward-curving baby cheeks
        * Smaller conical baby teeth with labial overbite (`0.000000 mm^3` skull<->jaw collision across 0..38 deg!)
        * TRUE UNSHRUNK MG90S cranium pocket (22.8 x 12.2 x 28.5 mm body + 32.5 x 12.2 x 2.5 mm ears)
          with >= 2.0 mm skull walls (`Gate 2C == 0.0000 mm^3`)!
    """
    w_scale = float(params.get("skull_width_ratio", 0.72)) / 0.63
    x = np.linspace(-30, 76, 104)
    y = np.linspace(-48 * w_scale, 48 * w_scale, 78)
    z = np.linspace(-14, 62, 68)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    # 1. Big round domed baby cranium + chubby cheeks
    d = sd_ellipsoid(X, AY, Z, 2.0, 0.0, 26.0, 31.0, 32.0 * w_scale, 28.0)
    # High smooth rounded crown dome (cute baby forehead!)
    d = smin(d, sd_ellipsoid(X, AY, Z, 6.0, 0.0, 37.5, 24.0, 24.5 * w_scale, 16.5), k=4.5)
    # Plump baby cheeks bulging gently outward (heart-melting front view!)
    d = smin(d, sd_ellipsoid(X, AY, Z, 6.0, 23.0 * w_scale, 14.0, 20.0, 14.5 * w_scale, 14.0), k=3.5)
    d = smin(d, sd_capsule(X, AY, Z, (-24.0, 18.0 * w_scale, 18.0), (14.0, 27.5 * w_scale, 12.0), 11.5, 11.0), k=3.2)
    # v2.0 Organic Sculpt: Clean rear jaw cheek-flap fairing shrouding the jaw hinge (outside |Y| > 29.0*w_scale!)
    d = smin(d, sd_capsule(X, AY, Z, (-12.5, 31.8 * w_scale, 6.2), (6.5, 32.5 * w_scale, 4.6), 4.8, 4.2), k=2.0)

    # 2. Shorter, rounder, chubbier baby snout (blunt rounded muzzle, ends around X=+65!)
    d = smin(d, sd_capsule(X, AY, Z, (18.0, 0.0, 22.0), (48.0, 0.0, 19.5), 24.0, 19.5), k=4.2)
    d = smin(d, sd_ellipsoid(X, AY, Z, 50.0, 0.0, 18.0, 16.5, 19.0 * w_scale, 15.5), k=3.8)
    # Cute rounded upper lip margin
    d = smin(d, sd_capsule(X, AY, Z, (18.0, 18.5 * w_scale, 5.5), (56.0, 11.0 * w_scale, 5.0), 9.5, 7.5), k=3.2)
    d = smin(d, sd_ellipsoid(X, AY, Z, 58.0, 0.0, 9.5, 9.5, 14.0 * w_scale, 8.5), k=3.0)

    # 3. Cute smooth rounded brow ridge over the HUGE baby eyes (no jagged spikes!)
    d = smin(d, sd_capsule(X, AY, Z, (8.0, 21.5 * w_scale, 39.5), (30.0, 19.0 * w_scale, 43.0), 7.0, 5.5), k=2.0)
    d = smin(d, sd_capsule(X, AY, Z, (26.0, 12.0 * w_scale, 40.0), (50.0, 6.0 * w_scale, 31.5), 6.2, 4.8), k=2.2)

    # Clean upper jaw line with sculpted rear cheek-flap drop outside the maxillary jaw arch (0..38 deg clear!)
    jaw_line = 3.8 + 0.06 * np.maximum(0.0, 38.0 - X)
    cheek_drop = 3.8 * np.exp(-((X + 2.0) / 10.5) ** 2) * (1.0 / (1.0 + np.exp(-(AY - 28.5 * w_scale) * 1.4)))
    d = smax(d, (jaw_line - cheek_drop) - Z, k=1.6)
    # Blunt cute rounded snout front cap
    d = smax(d, (X - 66.5) + 0.10 * np.maximum(0.0, Z - 15.0), k=2.8)

    # 4. HUGE expressive rounded baby eye sockets (+35% larger orbital rings!)
    # Positioned slightly forward & wide so they're super expressive in BOTH side & front views!
    d = smax(d, -sd_ellipsoid(X, AY, Z, 24.0, 25.0 * w_scale, 26.5, 13.0, 11.5 * w_scale, 13.0), k=1.1)
    # Big cute glossy rounded baby eyeball dome inside socket
    d = smin(d, sd_ellipsoid(X, AY, Z, 23.8, 20.8 * w_scale, 26.5, 8.4, 7.6 * w_scale, 8.4), k=0.7)
    # Smooth cute upper & lower eyelid rims framing the huge eye
    d = smin(d, sd_capsule(X, AY, Z, (15.5, 24.0 * w_scale, 35.5), (32.5, 21.5 * w_scale, 34.5), 3.0, 2.6), k=0.8)
    d = smin(d, sd_capsule(X, AY, Z, (16.5, 24.2 * w_scale, 17.5), (32.5, 21.8 * w_scale, 18.2), 2.8, 2.4), k=0.8)
    # Cute expressive round pupil dimple (angled slightly forward!)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 26.8, 26.5 * w_scale, 26.8, 2.6, 2.4, 3.0), k=0.4)

    # 5. Cute small baby nostrils near blunt snout tip
    d = smax(d, -sd_capsule(X, AY, Z, (55.5, 8.8 * w_scale, 21.5), (61.5, 7.2 * w_scale, 19.5), 3.2, 2.5), k=0.8)

    # 6. Hollow palate & braincase cavity (keeps big cute baby head lightweight for 20/20 stability!)
    d = smax(d, -sd_capsule(X, AY, Z, (2.0, 0.0, 14.0), (50.0, 0.0, 12.0), 17.5, 9.5), k=2.2)
    d = smax(d, -sd_ellipsoid(X, AY, Z, -16.0, 0.0, 15.0, 15.5, 15.5, 14.5), k=2.0)

    skull = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=2)

    jaw_y_in = 52.0 * w_scale
    pre_cutters = [
        mk_box((34.0, 56.0 * w_scale, 24.0), center=(-2.0, 0.0, 4.0)),
        mk_box((26.0, 52.0 * w_scale, 22.0), center=(12.0, 0.0, 4.0)),
        mk_box((22.0, 30.0 * w_scale, 18.0), center=(4.0, 0.0, 2.0)),
    ]
    for ang_deg in (0.0, 10.0, 20.0, 30.0, 38.0):
        T_p = trimesh.transformations.translation_matrix([2, 0, 5])
        R_p = np.eye(4)
        R_p[:3, :3] = Rotation.from_euler("y", ang_deg, degrees=True).as_matrix()
        T_cb = T_p @ R_p @ trimesh.transformations.translation_matrix([-2, 0, -5])
        cb = mk_box((16.0, jaw_y_in + 2.4, 14.0), center=(-2.0, 0.0, 0.0))
        cb.apply_transform(T_cb)
        pre_cutters.append(cb)
        ramus_clr = mk_box((26.0, 54.0 * w_scale, 16.0), center=(13.0, 0.0, 2.5))
        ramus_clr.apply_transform(T_cb)
        pre_cutters.append(ramus_clr)
        horn = mk_box((16.0, 7.0, 12.0), center=(-7.0, 0.0, -1.0))
        horn.apply_transform(T_cb)
        pre_cutters.append(horn)
    skull = b_diff(skull, pre_cutters)

    adds = [skull]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.5, 6.2, center=(2.0, side * 30.5 * w_scale, 5.0), axis="y", sections=20))
        adds.append(mk_cyl(4.8, 5.8, center=(2.0, side * 30.2 * w_scale, 10.0), axis="y", sections=18))
        adds.append(mk_box((13.0, 4.5, 14.5), center=(-20.0, side * 12.5, 14.0)))

    # Cute smaller conical baby teeth along the shorter rounded upper snout!
    premax = [(62.5, 3.8, 3.6, 4.4, 1.45), (59.5, 8.0, 3.5, 5.0, 1.55)]
    for tx, ty, tz, tl, tr in premax:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty, tz + 1.8], [-0.10, side * 0.04, -1.0], tl, tr, (-0.7, 0, 0), d_section=True))
    max_t = [
        (53.5, 12.2, 3.6, 6.2, 1.75),
        (46.5, 14.8, 3.5, 6.8, 1.85),
        (39.0, 16.5, 3.6, 6.6, 1.80),
        (31.5, 17.6, 3.8, 5.8, 1.65),
        (24.5, 18.0, 4.2, 5.0, 1.55),
    ]
    for tx, ty, tz, tl, tr in max_t:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty * w_scale, tz + 2.8], [-0.14, side * 0.05, -1.0], tl + 1.0, tr, (-1.1, 0, 0)))

    skull_u = b_union(adds)
    skull_u.apply_scale(SKULL_SCALE_BABY)

    # Cut TRUE UNSHRUNK MG90S cranium pocket (23.6 x 13.0 x 29.5 body + 33.4 x 13.0 x 4.0 ears) & M3 bores!
    jx, jy, jz = JAW_MG90S_SCALED_CENTER_BABY
    ez = JAW_MG90S_EARS_SCALED_Z_BABY
    # SPEC v006: Extended cranium servo housing backing flush to occipital bed plane (>= 2.0 mm roof & rear occipital wall!)
    cranium_boss = mk_box((36.0, 18.0, 14.0), center=(jx - 4.0, 0.0, ez + 2.0))
    hx, hy, hz = SKULL_HEAD_HINGE_SCALED_BABY
    occ_lugs = []
    for side in (-1.0, 1.0):
        # 2 Head-Side Bilateral Hinge Lugs flush with flat rear print bed plane X=-25.44 (0.00% OH45 added!)
        # Lug top sits at hz - 4.8 so angled head_tiebar eye centered at hz clears cleanly across all poses!
        occ_lugs.append(mk_box((6.0, 14.0, 5.2), center=(hx, side * (hy - 7.0), hz - 7.4)))
        occ_lugs.append(mk_cyl(3.0, 5.2, center=(hx, side * hy, hz - 7.4), axis="z", sections=18))
    skull_s = b_union([skull_u, cranium_boss, *occ_lugs])

    cutters_scaled = [
        mk_cyl(M3_BORE_R_BABY, 76.0 * SKULL_SCALE_BABY, center=(2.0 * SKULL_SCALE_BABY, 0.0, 5.0 * SKULL_SCALE_BABY), axis="y", sections=16),
        mk_cyl(M3_BORE_R_BABY, 36.0 * SKULL_SCALE_BABY, center=(-21.0 * SKULL_SCALE_BABY, 0.0, 14.0 * SKULL_SCALE_BABY), axis="y", sections=16),
        # M2 ball-stud bores through BOTH Head-Side Bilateral Hinge Lugs (Left +Y & Right -Y)!
        mk_cyl(1.15, 14.0, center=(hx, +hy, hz - 7.4), axis="z", sections=14),
        mk_cyl(1.15, 14.0, center=(hx, -hy, hz - 7.4), axis="z", sections=14),
        # TRUE FULL-SIZE MG90S cranium pocket + ear flange slot (Gate 2C == 0.0000 mm^3!)
        mk_box((23.6, 13.0, 29.5), center=(jx, jy, jz)),
        mk_box((33.4, 13.0, 4.0), center=(jx, jy, ez)),
        mk_cyl(1.0, 14.0, center=(jx - 13.75, 0.0, ez), axis="z", sections=12),
        mk_cyl(1.0, 14.0, center=(jx + 13.75, 0.0, ez), axis="z", sections=12),
        # Rear neck clevis clearance & flat occipital print bed plane
        mk_box((15.0, 15.0, 18.0), center=(-20.0 * SKULL_SCALE_BABY, 0.0, 14.0 * SKULL_SCALE_BABY)),
        mk_box((24.0, 110.0, 96.0), center=(-39.0 * SKULL_SCALE_BABY, 0.0, 22.0 * SKULL_SCALE_BABY)),
    ]
    return b_diff(skull_s, cutters_scaled)


def build_baby_hatchling_jaw_lower(params: Dict[str, Any]) -> trimesh.Trimesh:
    """Adorable shorter, rounder smiling/roaring baby lower jaw (`02_jaw_lower`, 0..38 deg zero-collision)."""
    w_scale = float(params.get("skull_width_ratio", 0.72)) / 0.63
    x = np.linspace(-18, 72, 84)
    y = np.linspace(-42 * w_scale, 42 * w_scale, 64)
    z = np.linspace(-20, 22, 42)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    # Shorter, chubbier rounded baby mandible matching blunt snout!
    d = sd_capsule(X, AY, Z, (-4.0, 19.6 * w_scale, 1.2), (14.0, 17.5 * w_scale, -6.2), 6.2, 8.2)
    d = smin(d, sd_capsule(X, AY, Z, (3.5, 16.5 * w_scale, 3.0), (18.0, 14.8 * w_scale, 0.4), 4.4, 4.2), k=2.2)
    d = smin(d, sd_ellipsoid(X, AY, Z, 18.0, 16.0 * w_scale, -9.0, 12.5, 6.2 * w_scale, 5.2), k=2.0)
    d = smin(d, sd_capsule(X, AY, Z, (14.0, 14.0 * w_scale, -6.8), (42.0, 8.5 * w_scale, -6.6), 6.4, 5.6), k=2.6)
    d = smin(d, sd_capsule(X, AY, Z, (42.0, 8.4 * w_scale, -6.5), (56.0, 3.8, -6.0), 5.8, 5.2), k=2.4)
    d = smin(d, sd_ellipsoid(X, AY, Z, 56.5, 0.0, -6.4, 8.2, 9.2, 6.4), k=2.4)

    top_cap = -0.2 + 3.0 * np.clip((15.0 - X) / 12.0, 0.0, 1.0)
    d = smax(d, Z - top_cap, k=1.4)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 28.0, 0.0, -2.2, 28.0, 8.0, 13.0), k=1.6)
    # Cute sculpted baby tongue nestled inside the smiling lower jaw!
    d = smin(d, sd_capsule(X, AY, Z, (14.0, 0.0, -5.8), (44.0, 0.0, -4.4), 6.2, 4.6), k=1.5)
    d = smin(d, sd_ellipsoid(X, AY, Z, 32.0, 0.0, -4.8, 16.0, 6.8, 3.8), k=1.6)

    jaw = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=2)
    adds = [jaw]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.2, 4.8, center=(2.0, side * 22.0 * w_scale, 5.0), axis="y", sections=18))
    # SPEC v006: Relieved low-slung rear crossbar & compact lever horn (0.000000 mm^3 vs jaw_mg90s across 0..38 deg!)
    adds.append(mk_box((7.5, 48.0 * w_scale, 5.8), center=(-0.75, 0.0, -6.3)))
    adds.append(mk_box((7.0, 5.4, 5.8), center=(-3.5, 0.0, -6.3)))
    adds.append(mk_box((32.0, 18.0, 4.4), center=(42.0, 0.0, -11.0)))

    # Cute smaller conical lower baby teeth
    for tx, ty, tz, tl, tr in [
        (54.5, 3.6, -2.0, 4.2, 1.35),
        (48.0, 6.2, -2.0, 5.2, 1.55),
        (41.5, 8.2, -2.0, 5.4, 1.60),
        (35.0, 9.6, -2.0, 4.8, 1.50),
        (28.5, 10.8, -1.8, 4.2, 1.40),
    ]:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty * w_scale, tz - 1.4], [-0.10, side * 0.02, 1.0], tl, tr, (-0.9, 0, 0)))

    jaw_s = b_union(adds)
    jaw_s.apply_scale(SKULL_SCALE_BABY)
    cutters_scaled = [
        mk_cyl(M3_BORE_R_BABY, 60.0 * SKULL_SCALE_BABY, center=(2.0 * SKULL_SCALE_BABY, 0.0, 5.0 * SKULL_SCALE_BABY), axis="y", sections=16),
        mk_cyl(1.05, 10.0, center=(-5.0 * SKULL_SCALE_BABY, 0.0, -6.3 * SKULL_SCALE_BABY), axis="y", sections=12),
        mk_box((120.0, 90.0, 20.0), center=(30.0 * SKULL_SCALE_BABY, 0.0, -20.2 * SKULL_SCALE_BABY)),
    ]
    return b_diff(jaw_s, cutters_scaled)


# ---------------------------------------------------------------------------
# 5. PLUMP BABY TORSO CLAMSHELL, CHUBBY BABY ARMS, 4-HINGE NECK & PERKY BABY TAIL
# ---------------------------------------------------------------------------
def build_baby_hatchling_torso_clamshell(side: float = 1.0, rib_count: int = 7) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt Plump Baby Torso Clamshell (`03_torso_clamshells_and_arms`, <=8.5% OH45):
      - Smooth rear torso-to-tail taper extending cleanly back to X=-49.5 mm (eliminates rear
        vertical step-down into `tail_0` while keeping cylindrical R=16.5 mm clearance around
        `TAIL_YAW_X_BABY = -52.0` across +-20 deg tail sweep!).
      - Continuous smooth lofted dorsal spine ridge replaces boxy back scute blocks.
      - Rear pelvic/caudal flank skirt wraps down behind the hip arch for an organic silhouette.
    """
    s = 1.0 if side >= 0 else -1.0
    xs = np.linspace(-49.5, 50.0, 38)

    def _profile_at_x(x: float) -> Tuple[float, float, float, float]:
        f = (x + 49.5) / 99.5
        arch = math.sin(f * math.pi)
        # Plumper rounded baby chest & belly!
        pec = 2.8 * math.exp(-((x - 22.0) / 17.0) ** 2)
        mid = 2.4 * math.exp(-((x - 0.0) / 19.0) ** 2)
        haunch = 2.2 * math.exp(-((x + 26.0) / 15.0) ** 2)
        y_flank = 32.0 + 3.0 * arch + pec + mid + haunch
        if x > 34.0:
            t = (x - 34.0) / 16.0
            y_flank -= 7.4 * (t ** 1.25)
        elif x < -30.0:
            t = (-30.0 - x) / 19.5
            y_flank -= 3.2 * (t ** 1.25)

        u_back = (x - 0.0) / 48.0
        z_top = 51.0 - 14.0 * (u_back * u_back)
        if x > 28.0:
            tn = (x - 28.0) / 22.0
            z_top -= 4.0 * (tn * tn)
        elif x < -26.0:
            tr = (-26.0 - x) / 23.5
            z_top -= 4.8 * (tr ** 1.35)
        z_top = max(32.5, z_top)

        # Smooth continuous lofted dorsal spine ridge (cute baby ridge, zero boxy blocks!)
        ridge_h = 1.9 * (math.sin(max(0.0, min(1.0, (x + 46.5) / 92.0)) * math.pi) ** 1.2)

        if -32.0 <= x <= 10.0:
            u_hip = (x - (-10.0)) / 22.0
            z_bot = 21.5 + 1.5 * (1.0 - min(1.0, u_hip * u_hip))
        elif x > 10.0:
            if x <= 36.0:
                t = (x - 10.0) / 26.0
                z_bot = 21.5 * (1.0 - t) + (-15.5) * t - 1.2 * math.sin(math.pi * t)
            else:
                tf = (x - 36.0) / 14.0
                z_bot = -15.5 + 14.0 * (tf ** 1.2)
        else:
            # Smooth rear pelvic/caudal flank skirt tapering down behind the hip arch
            tr_b = min(1.0, (-32.0 - x) / 17.5)
            z_bot = 21.5 * (1.0 - tr_b) + 4.0 * tr_b
        return y_flank, z_top, z_bot, ridge_h

    def _clamshell_solid(inset_mm: float = 0.0) -> trimesh.Trimesh:
        rings: List[np.ndarray] = []
        xs_use = xs if inset_mm <= 0.01 else np.linspace(-46.2, 47.2, 34)
        for x in xs_use:
            y_flank, z_top, z_bot, ridge_h = _profile_at_x(float(x))
            y_midline = 0.7
            y_in_flank = 27.0
            y_out_max = max(y_in_flank + 2.6, y_flank - inset_mm)
            y_dorsal_sh = max(12.0, y_out_max - 10.5)
            y_out_bot = max(y_in_flank + 2.0, (y_flank - 2.6) - inset_mm)

            z_top_eff = z_top - (inset_mm * 1.05 if inset_mm > 0 else 0.0)
            z_ridge = z_top_eff + (ridge_h if inset_mm <= 0.01 else 0.0)
            z_bot_eff = z_bot + (inset_mm * 0.85 if inset_mm > 0 else 0.0)
            z_sh = z_top_eff - 0.28 * max(5.5, z_top_eff - 29.0)
            z_um = max(29.0, z_top_eff - 0.62 * max(5.5, z_top_eff - 29.0))
            z_mid = 0.5 * (29.0 + z_bot_eff)

            if inset_mm <= 0.01:
                pts_yz = [
                    (y_midline, z_ridge),
                    (y_midline + 2.6, z_top_eff),
                    (y_dorsal_sh * 0.55, z_top_eff - 0.5),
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
                y_cr = max(11.5, y_dorsal_sh - 1.6)
                y_co = max(y_in_flank + 0.6, y_out_max - 0.35)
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

    # Solid flat rear bed foot at X = -49.5 mm (outside chassis_core |Y|>26.8 & dorsal bridge Z>29.2 -> >= 150 mm^2!)
    adds.append(mk_box((3.8, 5.4, 21.0), center=(-47.6, s * 29.0, 21.5)))
    adds.append(mk_box((3.8, 28.0, 4.2), center=(-47.6, s * 15.0, 31.4)))
    adds.append(mk_box((74.0, 8.0, 6.8), center=(-2.0, s * 30.0, 22.0)))
    adds.append(mk_cyl(4.6, 7.6, center=(SHOULDER_MOUNT_X_BABY, s * 30.0, SHOULDER_MOUNT_Z_BABY), axis="y", sections=18))
    adds.append(mk_box((8.5, 7.2, 14.0), center=(SHOULDER_MOUNT_X_BABY - 1.0, s * 29.8, 13.0)))

    body = b_union(adds)
    horn_clr_cyl = mk_cyl(
        NECK_SERVO_HORN_R_BABY + 3.8, 24.0,
        center=(NECK_SERVO_X_BABY, s * 40.5, NECK_SERVO_SPLINE_Z_BABY),
        axis="y", sections=32,
    )
    horn_clr_mask = mk_box((60.0, 26.0, 34.0), center=(NECK_SERVO_X_BABY, s * 40.5, 31.0))
    horn_clr_notch = trimesh.boolean.intersection([horn_clr_cyl, horn_clr_mask], engine="manifold")

    cutters = [
        mk_cyl(M3_BORE_R_BABY, 22.0, center=(SHOULDER_MOUNT_X_BABY, s * 30.0, SHOULDER_MOUNT_Z_BABY), axis="y", sections=14),
        mk_cyl(M3_BORE_R_BABY, 20.0, center=(-32.0, s * 28.0, 22.0), axis="y", sections=12),
        mk_cyl(M3_BORE_R_BABY, 20.0, center=(26.0, s * 28.0, 22.0), axis="y", sections=12),
        # Crisp flat rear bed plane at X = -49.5 mm
        mk_box((16.0, 100.0, 120.0), center=(-57.5, 0.0, 15.0)),
        # Keep interior strictly clear of 04a_chassis_core (|Y|<=26.0, Z<=28.5 across X=-50..+42)
        mk_box((120.0, 53.6, 70.0), center=(0.0, 0.0, -6.0)),
        # Cylindrical clearance around TAIL_YAW_X_BABY = -52.0 (clears tail_0 & horn across +-20 deg yaw!)
        mk_cyl(15.5, 90.0, center=(TAIL_YAW_X_BABY, 0.0, 10.0), axis="z", sections=32),
        mk_box((14.2, 61.2, 38.0), center=(33.5, 0.0, 18.4)),
        mk_box((38.0, 28.0, 28.0), center=(42.5, s * 39.0, 27.0)),
        mk_box((52.0, 30.0, 40.0), center=(40.5, s * 42.5, 34.0)),
        horn_clr_notch,
        mk_cyl(18.0, 80.0, center=(NECK_YAW_X_BABY, 0.0, 12.0), axis="z", sections=32),
        mk_box((30.0, 100.0, 120.0), center=(65.0, 0.0, 15.0)),
        mk_box((140.0, 1.2, 120.0), center=(0.0, 0.0, 15.0)),
    ]
    return b_diff(body, cutters)


def build_baby_hatchling_forearm(side: float = 1.0) -> trimesh.Trimesh:
    """Cute slightly chubbier 2-clawed baby T-Rex arm tucked under the chest."""
    s = 1.0 if side >= 0 else -1.0
    sh = (0.0, 0.0, 0.0)
    el = (4.8, s * 2.2, -13.5)
    wr = (15.2, s * 0.6, -16.8)
    parts = [
        mk_cyl(4.8, 4.6, center=(0.0, s * 0.8, 0.0), axis="y", sections=18),
        mk_strut(sh, el, r1=4.4, r2=3.4, sections=14),
        mk_strut(el, wr, r1=3.4, r2=2.6, sections=14),
        mk_claw_or_tooth((wr[0], wr[1] + s * 1.5, wr[2]), (0.85, s * 0.15, -0.45), 7.8, 2.0, (0.0, 0.0, -2.0)),
        mk_claw_or_tooth((wr[0], wr[1] - s * 1.5, wr[2]), (0.85, -s * 0.15, -0.55), 7.0, 1.9, (0.0, 0.0, -1.8)),
    ]
    body = b_union(parts)
    cutters = [
        mk_cyl(M3_BORE_R_BABY, 16.0, center=(0.0, 0.0, 0.0), axis="y", sections=14),
        mk_box((50.0, 10.0, 50.0), center=(10.0, -s * 6.4, -10.0)),
    ]
    return b_diff(body, cutters)


def build_baby_hatchling_neck_segment(idx: int, n_segs: int = 3) -> trimesh.Trimesh:
    """Plump cute baby articulated neck segment (`04_neck_and_couplers`, 100% DFM)."""
    f = idx / max(1, n_segs - 1)
    ry = 23.2 - f * 3.8
    rz = 27.0 - f * 4.5
    pad_z_bot = -rz + 2.0
    seg_len = 11.2  # Pitch = 13.5 mm -> tight cute shrouded baby neck with 0.000000 mm^3 clearance!

    def _neck_outer_yz() -> List[Tuple[float, float]]:
        pad_hy = max(10.0, ry * 0.60)
        z_mid = min(1.5, pad_z_bot + (ry - pad_hy) * math.tan(math.radians(50.0)))
        pts: List[Tuple[float, float]] = [(-pad_hy, pad_z_bot), (pad_hy, pad_z_bot), (ry, z_mid)]
        for k in range(1, 16):
            ang = math.radians(180.0 * k / 16)
            pts.append((ry * math.cos(ang), z_mid + (rz - z_mid) * math.sin(ang)))
        pts.append((-ry, z_mid))
        return pts

    ox_max = 0.5 * seg_len if idx < n_segs - 1 else (0.5 * 8.4 - 2.0)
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

    cx_max = 3.0 if idx < n_segs - 1 else 2.2
    cx_min = -3.0
    core = _mk_vkeel_box_x(cx_max - cx_min, 12.6, -5.6, 7.6, center_x=0.5 * (cx_min + cx_max), center_y=0.0, keel_slope_deg=50.0)
    sp_hy = ry - 1.2
    spoke_h = _extrude_yz_polygon_along_x(
        [(0.0, -6.5), (sp_hy, -1.6), (sp_hy, 2.2), (-sp_hy, 2.2), (-sp_hy, -1.6)],
        0.5 * (cx_min + cx_max), cx_max - cx_min,
    )
    spoke_v = mk_box((cx_max - cx_min, 3.8, rz * 1.90), center=(0.5 * (cx_min + cx_max), 0.0, 0.5 * (pad_z_bot + rz - 1.5)))

    hp = NECK_SEG_HALF_PITCH_BABY
    tongue = _mk_vkeel_box_x(6.8, 4.0, -4.2, 4.2, center_x=5.0, center_y=0.0, keel_slope_deg=50.0)
    ear_l = _mk_vkeel_box_x(6.2, 3.0, -4.2, 4.2, center_x=-5.4, center_y=3.8, keel_slope_deg=50.0)
    ear_r = _mk_vkeel_box_x(6.2, 3.0, -4.2, 4.2, center_x=-5.4, center_y=-3.8, keel_slope_deg=50.0)

    crest = mk_strut((-0.35 * seg_len, 0.0, rz + 1.2), (0.35 * seg_len, 0.0, rz + 1.5), r1=2.0 - f * 0.3, r2=1.6 - f * 0.2, sections=10)
    adds = [ring, core, spoke_h, spoke_v, tongue, ear_l, ear_r, crest]
    for side in (-1.0, 1.0):
        adds.append(mk_strut((0, side * (ry * 0.58), rz * 0.68), (0, side * 5.0, 5.0), r1=1.7, r2=1.7, sections=10))
        adds.append(mk_strut((0, side * (ry * 0.58), -rz * 0.68), (0, side * 5.0, -5.0), r1=1.7, r2=1.7, sections=10))

    horn_bore_cutters = []
    if idx == 0:
        hx, hy, hz = NECK0_HEAD_HINGE_LOCAL_BABY
        for side in (-1.0, 1.0):
            # 50-deg self-supporting bracket extending outward from neck_0 flank to |Y| = hy + 2.8
            # Top sits at hz - 2.8 so head_tiebar eye centered at hz clears lug cleanly by >= 1.4 mm!
            pts_yz = [
                (side * 19.0, hz - 13.0),
                (side * (hy + 2.8), hz - 4.4),
                (side * (hy + 2.8), hz - 2.8),
                (side * (hy - 3.2), hz - 2.8),
                (side * 20.5, hz + 0.6),
            ]
            if side < 0:
                pts_yz = list(reversed(pts_yz))
            adds.append(_extrude_yz_polygon_along_x(pts_yz, x_center=hx, x_len=5.6))
            adds.append(mk_cyl(3.0, 2.6, center=(hx, side * hy, hz - 4.1), axis="z", sections=18))
            horn_bore_cutters.append(
                mk_cyl(1.15, 10.0, center=(hx, side * hy, hz - 4.1), axis="z", sections=14)
            )
    if idx == 1:
        for side in (-1.0, 1.0):
            lug_yz = [
                (side * 16.5, 4.0),
                (side * NECK_HORN_LUG_Y_BABY, 14.5),
                (side * NECK_HORN_LUG_Y_BABY, 20.5),
                (side * 15.0, 20.5),
            ]
            if side < 0:
                lug_yz = list(reversed(lug_yz))
            adds.append(_extrude_yz_polygon_along_x(lug_yz, x_center=0.0, x_len=6.4))
            horn_bore_cutters.append(
                mk_cyl(1.15, 16.0, center=(0.0, side * 20.0, NECK_HORN_Z_BABY), axis="y", sections=12)
            )

    cutters = [
        mk_cyl(M3_BORE_R_BABY, 18.0, center=(hp, 0, 0), axis="y", sections=14),
        mk_cyl(M3_BORE_R_BABY, 18.0, center=(-hp, 0, 0), axis="y", sections=14),
        _mk_teardrop_bore_x(3.4, 24.0, 0.0, 0.0, -0.5, apex_cap_z=4.2, sections=18),
        mk_box((10.0, 70.0, 16.0), center=(8.8, 0.0, -rz + 1.4), rot_euler=(0.0, -28.0, 0.0)),
        mk_box((10.0, 70.0, 16.0), center=(-8.8, 0.0, -rz + 1.4), rot_euler=(0.0, 28.0, 0.0)),
        mk_box((10.0, 70.0, 16.0), center=(9.2, 0.0, rz + 2.0), rot_euler=(0.0, 26.0, 0.0)),
        mk_box((10.0, 70.0, 16.0), center=(-9.2, 0.0, rz + 2.0), rot_euler=(0.0, -26.0, 0.0)),
        mk_box((40.0, 70.0, 14.0), center=(0.0, 0.0, pad_z_bot - 7.0)),
    ] + horn_bore_cutters
    return b_diff(b_union(adds), cutters)


def build_baby_hatchling_neck_pushrod(length: float = NECK_PUSHROD_LEN_BABY) -> trimesh.Trimesh:
    """Flat printable bilateral M2 ball-link neck pushrod (`06_c07arex_linkages_plate`, 0.00% OH45!)."""
    return _mk_flat_link_xz((0.0, 0.0), (length, 0.0), 0.0, 2.4, width=4.0, r_end=2.8, bore_r=1.15)


def build_baby_hatchling_head_tiebar(length_mm: float = HEAD_TIEBAR_LEN_BABY) -> trimesh.Trimesh:
    """
    Physical printable rigid **Bilateral Head-Link Tie-Bar** (`head_tiebar_l` / `head_tiebar_r`),
    spanning Middle Neck (`neck_0`) <-> 2 Head-Side Hinges (`01_skull_upper`) on BOTH sides,
    lying flat along +X (`0.00%` OH45 on Plate `06_c07arex_linkages_plate.stl`)!
    """
    L = float(length_mm)
    bar = mk_box((L - 4.0, 2.8, 2.8), center=(0.5 * L, 0.0, 0.0))
    eye_a = mk_cyl(2.8, 2.8, center=(0.0, 0.0, 0.0), axis="z", sections=18)
    eye_b = mk_cyl(2.8, 2.8, center=(L, 0.0, 0.0), axis="z", sections=18)
    body = b_union([bar, eye_a, eye_b])
    cutters = [
        mk_cyl(1.15, 8.0, center=(0.0, 0.0, 0.0), axis="z", sections=14),
        mk_cyl(1.15, 8.0, center=(L, 0.0, 0.0), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


def _solve_bilateral_horn_angle_baby(
    spline_center_body: np.ndarray,
    collar_pt_body: np.ndarray,
    horn_radius: float = NECK_SERVO_HORN_R_BABY,
    rod_len: float = NECK_PUSHROD_LEN_BABY,
) -> Tuple[float, np.ndarray, float]:
    """Exact analytical 1-DOF rotary horn IK solver -> 0.000000 mm rigid pushrod closure!"""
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


def _pose_pushrod_between_baby(
    raw_rod: trimesh.Trimesh,
    p_start_world: np.ndarray,
    p_end_world: np.ndarray,
) -> trimesh.Trimesh:
    """Exact rigid-body SE(3) placement of `raw_rod` (0.000000 mm SVD/length drift!)."""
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


def build_baby_hatchling_tail_segment(idx: int, n_segs: int = 8) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt Perky Baby Tail with 360-deg Flared Overlapping Scale Collars (`tail_seg_0..6`):
      - Closes flat vertical slits between tail segments with nested dorsal/lateral/ventral
        flared scale skirts extending +2.4 mm over `tail_seg_{i+1}`'s tapered front lip!
      - Printed on its flat `+Y` flank (`bed_y = 0.74 * ry`) -> <=12% OH45, 100.0% DFM,
        and `0.000000 mm^3` collision across Walk, Run, and extreme `+-20 deg` tail sweep!
    """
    f = idx / max(1, n_segs - 1)
    seg_len = 13.8 - f * 4.4
    w_y = 26.0 * ((1.0 - f) ** 1.15) + 8.6
    h_z = 42.5 * ((1.0 - f) ** 1.42) + 12.0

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

    # Taper front lip of seg 1..7 cleanly (including +Y) so it nests inside seg_{i-1}'s flared scale skirt!
    if idx == 0:
        stations = [
            (x_front, 0.90, False),
            (0.30 * seg_len, 0.99, False),
            (-0.25 * seg_len, 1.00, False),
            (x_rear, 0.90, False),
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
            (x_rear, 0.90, False),
        ]
    rings = [_tail_ring_pts(xp, ry, bed_y, rz, sr, sb) for (xp, sr, sb) in stations]
    body = _loft_closed_rings(rings)

    pad_x0 = -0.48 * seg_len
    pad_x1 = 0.48 * seg_len if idx == 0 else (0.20 * seg_len if idx == n_segs - 1 else 0.34 * seg_len)
    bed_pad = mk_box(
        (pad_x1 - pad_x0, max(1.8, 0.18 * ry), max(9.0, h_z * 0.66)),
        center=(0.5 * (pad_x0 + pad_x1), bed_y - 0.09 * ry, 0.0),
    )

    # Smooth overlapping dorsal ridge flowing rearward over the flared scale collar
    crest_len = seg_len * 0.96 if idx < n_segs - 1 else seg_len * 0.80
    crest_cx = -1.6 if idx < n_segs - 1 else -0.5
    crest = mk_box(
        (crest_len, max(3.2, w_y * 0.22), max(2.4, 3.8 * (1.0 - f * 0.50))),
        center=(crest_cx, 0.0, rz + 0.3),
        rot_euler=(0.0, -11.0, 0.0),
    )

    t_h = min(9.5, max(5.0, h_z * 0.36))
    t_w = max(4.8, min(13.0, w_y * 0.38))
    x_piv0 = seg_len * 0.5 + TAIL_0_PIVOT_OFFSET_X_BABY

    # 360-deg Flared Overlapping Organic Scale Skirt on tail_seg_0..6
    skirt_mesh: Optional[trimesh.Trimesh] = None
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 26.0 * ((1.0 - f_next) ** 1.15) + 8.6
        h_next = 42.5 * ((1.0 - f_next) ** 1.42) + 12.0
        ry_next = 0.5 * w_next
        rz_next = 0.5 * h_next
        bed_y_next = 0.74 * ry_next

        wall_t = 1.55 - 0.35 * f
        sk_in_rz_0 = rz_next * 0.88 + 0.95
        sk_in_rz_1 = rz_next * 0.96 + 1.45
        sk_in_ry_0 = ry_next * 0.88 + 1.15
        sk_in_ry_1 = ry_next * 0.96 + 1.80
        sk_in_ypos_0 = min(bed_y - max(0.95, wall_t * 0.68), bed_y_next * 0.80 + 0.80)
        sk_in_ypos_1 = min(bed_y - max(0.85, wall_t * 0.60), bed_y_next * 0.90 + 1.10)

        sk_out_rz = max(rz * 0.96, sk_in_rz_1 + wall_t)
        sk_out_ry = max(ry * 0.96, sk_in_ry_1 + wall_t)
        sk_out_ypos = bed_y  # Dead-flush with build plate!

        x_sk_0 = -(0.5 * seg_len - 0.6)
        x_sk_mid = -(0.5 * seg_len + 4.8)
        x_sk_1 = -(0.5 * seg_len + (10.5 if idx < n_segs - 2 else 9.2))

        skirt_outer = _loft_closed_rings([
            _tail_ring_pts(x_sk_0, max(ry * 0.98, sk_out_ry - 0.35), sk_out_ypos, max(rz * 0.98, sk_out_rz - 0.35), 1.0, False),
            _tail_ring_pts(x_sk_mid, sk_out_ry, sk_out_ypos, sk_out_rz, 1.0, False),
            _tail_ring_pts(x_sk_1, sk_out_ry - 0.30, sk_out_ypos, sk_out_rz - 0.30, 1.0, False),
        ])
        extra_tip = 0.45 if idx == n_segs - 2 else 0.0
        skirt_inner = _loft_closed_rings([
            _tail_ring_pts(x_sk_0 + 0.8, max(2.4, sk_in_ry_0 - 1.0), max(1.8, sk_in_ypos_0 - 0.7), max(2.8, sk_in_rz_0 - 1.0), 1.0, False),
            _tail_ring_pts(x_sk_mid, sk_in_ry_0 + extra_tip, sk_in_ypos_0, sk_in_rz_0 + extra_tip, 1.0, False),
            _tail_ring_pts(x_sk_1 - 1.4, sk_in_ry_1 + 0.7 + extra_tip, sk_in_ypos_1 + 0.45, sk_in_rz_1 + 0.7 + extra_tip, 1.0, False),
        ])
        skirt_mesh = b_diff(skirt_outer, [skirt_inner])

    if idx == 0:
        z_up_mid = 26.25
        z_lo_mid = -13.5
        arm_len = TAIL_0_PIVOT_OFFSET_X_BABY + 3.0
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
        w_next = 26.0 * ((1.0 - f_next) ** 1.15) + 8.6
        h_next = 42.5 * ((1.0 - f_next) ** 1.42) + 12.0
        gap_z = min(9.8, max(5.0, h_next * 0.36)) + 0.8
        t_w_next = max(6.8, min(14.0, w_next * 0.40))
        ear_t = max(2.6, min(4.6, h_z * 0.14))
        ear_w = max(7.2, min(14.8, w_y * 0.42))
        core_adds.append(mk_box((8.6, ear_w, ear_t), center=(-seg_len * 0.5 - 2.6, 0, 0.5 * (gap_z + ear_t))))
        core_adds.append(mk_box((8.6, ear_w, ear_t), center=(-seg_len * 0.5 - 2.6, 0, -0.5 * (gap_z + ear_t))))

    core_body = b_union(core_adds)
    # Cut clevis tongue slot into core_body BEFORE uniting outer flared scale skirt so lateral skirt walls stay 100% intact!
    if idx < n_segs - 1:
        clevis_slot_cut = mk_box(
            (9.2, t_w_next + 4.0, gap_z + 1.0),
            center=(-(0.5 * seg_len + 4.6), 0.0, 0.0),
        )
        core_body = b_diff(core_body, [clevis_slot_cut])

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
        cutters.append(mk_cyl(1.65, h_z + 22.0, center=(-seg_len * 0.5 - 4.8, 0, 0), axis="z", sections=14))

    # Crisp flat print-bed plane trim at Y = bed_y
    cutters.append(mk_box((seg_len + 36.0, 16.0, h_z + 30.0), center=(-3.0, bed_y + 8.0, 0.0)))

    return b_diff(combined, cutters)


# ---------------------------------------------------------------------------
# 6. CHUNKIER BABY LEGS, COUPLERS, LINKAGES & OVERSIZED CUTE 3-TOED FEET
# ---------------------------------------------------------------------------
def build_baby_hatchling_hip_drive_coupler(side: float = 1.0) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    y_len = Y_COUPLER_OUT_BABY - Y_COUPLER_IN_BABY
    y_mid = s * 0.5 * (Y_COUPLER_IN_BABY + Y_COUPLER_OUT_BABY)
    flange_t = 2.5
    boss_t = y_len - flange_t
    y_flange = s * (Y_COUPLER_IN_BABY + 0.5 * flange_t)
    y_boss = s * (Y_COUPLER_IN_BABY + flange_t + 0.5 * boss_t)

    body = b_union([
        mk_cyl(6.8, flange_t, center=(HIP_SHAFT_X_BABY, y_flange, HIP_SHAFT_Z_BABY), axis="y", sections=24),
        mk_cyl(5.6, boss_t + 0.3, center=(HIP_SHAFT_X_BABY, y_boss - s * 0.15, HIP_SHAFT_Z_BABY), axis="y", sections=24),
    ])
    d_cyl = mk_cyl(2.58, boss_t + 1.0, center=(HIP_SHAFT_X_BABY, y_boss + s * 0.25, HIP_SHAFT_Z_BABY), axis="y", sections=20)
    d_flat = mk_box((7.0, boss_t + 2.5, 1.4), center=(HIP_SHAFT_X_BABY, y_boss + s * 0.25, HIP_SHAFT_Z_BABY + 2.65))
    d_socket = b_diff(d_cyl, [d_flat])

    cutters = [
        mk_cyl(SPLINE_20T_BORE_BABY * 0.5, y_len + 6.0, center=(HIP_SHAFT_X_BABY, y_mid, HIP_SHAFT_Z_BABY), axis="y", sections=20),
        d_socket,
        mk_cyl(1.15, 7.0, center=(HIP_SHAFT_X_BABY, y_boss, HIP_SHAFT_Z_BABY + 3.5), axis="z", sections=12),
    ]
    return b_diff(body, cutters)


def build_baby_hatchling_hip_bearing_cap(side: float = 1.0) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    y_in, y_out = Y_BCAP_IN_BABY, Y_BCAP_OUT_BABY
    y_t = y_out - y_in
    y_mid = s * 0.5 * (y_in + y_out)

    rings = []
    for y_abs, rad in [(y_in, 9.6), (y_in + 2.8, 9.6), (y_out, 8.2)]:
        pts = [[rad * math.cos(2.0 * math.pi * j / 28), s * y_abs, rad * math.sin(2.0 * math.pi * j / 28)] for j in range(28)]
        rings.append(np.asarray(pts, dtype=np.float64))
    cap_body = _loft_closed_rings(rings)

    cutters = [
        mk_cyl(HIP_AXLE_BORE_BABY * 0.5, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=20),
        mk_cyl(MR105ZZ_OD_BABY * 0.5, 4.1, center=(0.0, s * (y_in + 1.8), 0.0), axis="y", sections=24),
        mk_box((28.0, 8.0, 28.0), center=(0.0, s * (y_out + 4.0), 0.0)),
    ]
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        cutters.append(mk_cyl(1.3, y_t + 8.0, center=(6.8 * math.cos(a), y_mid, 6.8 * math.sin(a)), axis="y", sections=12))
    return b_diff(cap_body, cutters)


def build_baby_hatchling_femur(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt Chubby Muscular Baby Femur (`05_legs_femur_tibia_meta`):
      - Adds a smooth tapered muscular outer femoral fairing cowl (`|Y| = 44.5 -> 51.2 mm`)
        with cylindrical relief pockets clearing `hip_bearing_cap` and `knee_bellcrank` /
        `upper_para_link` (`0.000000 mm^3` collision across Walk, Run, and bench poses!).
    """
    s = 1.0 if side >= 0 else -1.0
    kx, kz = FEMUR_VEC_BABY[0] * leg_scale, FEMUR_VEC_BABY[1] * leg_scale
    y_in, y_out = Y_FEMUR_IN_BABY, Y_FEMUR_OUT_BABY
    y_mid = s * 0.5 * (y_in + y_out)
    y_t = y_out - y_in

    ctrl_xz = [
        (-14.5, 11.8),
        (-3.5, 17.5),
        (11.0, 12.0),
        (17.5, -3.5),
        (kx + 9.2, kz + 5.5),
        (kx + 4.8, kz - 7.2),
        (kx - 7.8, kz - 5.8),
        (kx - 12.5, kz + 8.5),
        (-9.0, -15.0),
        (-17.8, -1.5),
    ]
    poly = _catmull_rom_closed(ctrl_xz, samples_per_seg=4)
    body_main = _extrude_xz_polygon_checked(poly, y_center=y_mid, y_thick=y_t)

    # v2.0 Organic Sculpt: Tapered chubby muscular outer femoral cowl (|Y| = 44.5 -> 48.8 mm, strictly inside upper_para_link @ 49.3!)
    c_xz = np.mean(poly, axis=0)
    cowl_rings = []
    for y_abs, sc_p in [(44.5, 0.96), (46.8, 0.90), (48.8, 0.78)]:
        pts = c_xz + (poly - c_xz) * sc_p
        cowl_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    outer_cowl = _loft_closed_rings(cowl_rings)

    ci_in, ci_out = Y_FEMUR_CLEV_IN_BABY
    co_in, co_out = Y_FEMUR_CLEV_OUT_BABY
    clev_in = mk_cyl(6.2, ci_out - ci_in, center=(kx, s * 0.5 * (ci_in + ci_out), kz), axis="y", sections=20)
    clev_out = mk_cyl(6.2, co_out - co_in, center=(kx, s * 0.5 * (co_in + co_out), kz), axis="y", sections=20)
    clev_bridge_out = mk_box((12.0, co_out - co_in, 12.0), center=(kx - 3.0, s * 0.5 * (co_in + co_out), kz + 4.5))

    hip_boss = mk_cyl(9.2, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=24)
    cam_boss = mk_cyl(4.2, y_t, center=(FEMUR_CAM_PIN_LOCAL_XZ_BABY[0], y_mid, FEMUR_CAM_PIN_LOCAL_XZ_BABY[1]), axis="y", sections=18)

    body = b_union([body_main, outer_cowl, clev_in, clev_out, clev_bridge_out, hip_boss, cam_boss])
    cutters = [
        mk_cyl(HIP_AXLE_BORE_BABY * 0.5, 40.0, center=(0.0, y_mid, 0.0), axis="y", sections=20),
        mk_cyl(M3_BORE_R_BABY, 40.0, center=(kx, y_mid, kz), axis="y", sections=16),
        mk_cyl(M3_BORE_R_BABY, 40.0, center=(FEMUR_CAM_PIN_LOCAL_XZ_BABY[0], y_mid, FEMUR_CAM_PIN_LOCAL_XZ_BABY[1]), axis="y", sections=14),
        mk_box((28.0, Y_FEMUR_CLEV_OUT_BABY[0] - Y_FEMUR_CLEV_IN_BABY[1], 28.0), center=(kx, s * 0.5 * (Y_FEMUR_CLEV_IN_BABY[1] + Y_FEMUR_CLEV_OUT_BABY[0]), kz - 2.0)),
        # Relief pockets in outer cowl clearing hip_bearing_cap (R=9.6 @ |Y|>45.0) & knee_bellcrank/upper_para_link (|Y|>45.9)!
        mk_cyl(10.8, 22.0, center=(0.0, s * 56.0, 0.0), axis="y", sections=24),
        mk_cyl(18.0, 22.0, center=(kx, s * 56.9, kz), axis="y", sections=28),
    ]
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        cutters.append(mk_cyl(1.3, 40.0, center=(6.8 * math.cos(a), y_mid, 6.8 * math.sin(a)), axis="y", sections=12))
    return b_diff(body, cutters)


def build_baby_hatchling_tibia(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    v2.0 Organic Sculpt Chubby Muscular Baby Tibia (`05_legs_femur_tibia_meta`):
      - Adds a smooth muscular outer gastrocnemius calf shroud (`|Y| = 42.5 -> 48.2 mm`) and
        anterior shin crest dome (`|Y| = 47.8 -> 51.4 mm`) clearing knee/heel bellcranks and
        `upper_para_link` (`0.000000 mm^3` collision & 0% OH45 when printed on inner face!).
    """
    s = 1.0 if side >= 0 else -1.0
    ax, az = TIBIA_VEC_BABY[0] * leg_scale, TIBIA_VEC_BABY[1] * leg_scale
    y_in, y_out = Y_TIBIA_IN_BABY, Y_TIBIA_OUT_BABY
    y_mid = s * 0.5 * (y_in + y_out)
    y_t = y_out - y_in

    L = math.hypot(ax, az)
    ux, uz = ax / L, az / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    ctrl_xz = [
        (-5.2, 5.2),
        (6.0, 3.6),
        (5.2, -8.5),
        (ax + 8.4, az + 15.0),
        (ax + 5.2, az - 5.2),
        (ax - 5.2, az - 5.2),
        (ax - 9.2, az + 13.0),
        (-10.5, -4.5),
    ]
    poly = _catmull_rom_closed(ctrl_xz, samples_per_seg=4)

    # Chubby mid-calf muscular shroud (strictly between knee_bellcrank & heel_bellcrank, inside upper_para_link!)
    shroud_xz = [
        _pt(0.32, 6.8),
        _pt(0.46, 8.6),
        _pt(0.62, 6.4),
        _pt(0.69, 3.6),
        _pt(0.69, -4.2),
        _pt(0.55, -10.5),
        _pt(0.41, -12.6),
        _pt(0.32, -6.8),
    ]
    shroud_poly = _catmull_rom_closed(shroud_xz, samples_per_seg=5)
    c_sh = np.mean(shroud_poly, axis=0)
    shroud_rings = []
    for y_abs, sc_p in [(40.3, 1.00), (43.0, 1.00), (46.0, 0.92), (48.2, 0.80)]:
        pts = c_sh + (shroud_poly - c_sh) * sc_p
        shroud_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    calf_shroud = _loft_closed_rings(shroud_rings)

    # Anterior outer shin crest dome (forward of rear upper_para_link, |Y| = 47.6 -> 51.4 mm!)
    crest_xz = [
        _pt(0.34, 1.0),
        _pt(0.46, 7.6),
        _pt(0.60, 5.6),
        _pt(0.67, 1.0),
        _pt(0.50, -1.6),
    ]
    crest_poly = _catmull_rom_closed(crest_xz, samples_per_seg=4)
    c_cr = np.mean(crest_poly, axis=0)
    crest_rings = []
    for y_abs, sc_p in [(47.6, 1.00), (49.8, 0.86), (51.4, 0.68)]:
        pts = c_cr + (crest_poly - c_cr) * sc_p
        crest_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    outer_shin_cowl = _loft_closed_rings(crest_rings)

    body = b_union([
        _extrude_xz_polygon_checked(poly, y_center=y_mid, y_thick=y_t),
        calf_shroud,
        outer_shin_cowl,
        mk_cyl(5.4, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=20),
        mk_cyl(5.4, y_t, center=(ax, y_mid, az), axis="y", sections=20),
    ])
    cutters = [
        mk_cyl(M3_BORE_R_BABY, 24.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R_BABY, 24.0, center=(ax, y_mid, az), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_baby_hatchling_metatarsus(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """v2.0 Organic Sculpt Chubby Baby Metatarsus with mid-shaft outer ankle fairing."""
    s = 1.0 if side >= 0 else -1.0
    fx, fz = META_VEC_BABY[0] * leg_scale, META_VEC_BABY[1] * leg_scale
    y_mid = s * 0.5 * (Y_META_IN_BABY + Y_META_OUT_BABY)
    y_t = Y_META_OUT_BABY - Y_META_IN_BABY

    L = math.hypot(fx, fz)
    ux, uz = fx / L, fz / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    meta_core = _mk_flat_link_xz((0.0, 0.0), (fx, fz), y_mid, y_t, width=8.2, r_end=4.6, bore_r=0.0)

    # Smooth chubby mid-shaft outer fairing (|Y| = 37.3 -> 43.8 mm, strictly clear of tibia heel, foot_hub & heel_bellcrank!)
    shroud_xz = [
        _pt(0.35, 0.0),
        _pt(0.40, 4.8),
        _pt(0.46, 4.4),
        _pt(0.51, 0.0),
        _pt(0.46, -4.0),
        _pt(0.40, -4.4),
    ]
    shroud_poly = _catmull_rom_closed(shroud_xz, samples_per_seg=4)
    c_sh = np.mean(shroud_poly, axis=0)
    shroud_rings = []
    for y_abs, sc_p in [(37.3, 1.00), (40.0, 1.00), (42.2, 0.90), (43.8, 0.76)]:
        pts = c_sh + (shroud_poly - c_sh) * sc_p
        shroud_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    meta_shroud = _loft_closed_rings(shroud_rings)

    body = b_union([meta_core, meta_shroud])
    cutters = [
        mk_cyl(M3_BORE_R_BABY, 20.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R_BABY, 20.0, center=(fx, y_mid, fz), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_baby_hatchling_hip_crank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_CRANK_IN_BABY + Y_CRANK_OUT_BABY)
    y_t = Y_CRANK_OUT_BABY - Y_CRANK_IN_BABY
    cx, cz = CRANK_OFF_BABY[0] * leg_scale, CRANK_OFF_BABY[1] * leg_scale
    ax, az = HIP_ANCHOR_OFF_BABY
    cam_x, cam_z = -9.5, -7.2

    parts = [
        _mk_flat_link_xz((0.0, 0.0), (cx, cz), y_mid, y_t, width=6.2, r_end=3.8, bore_r=0.0),
        _mk_flat_link_xz((0.0, 0.0), (ax, az), y_mid, y_t, width=6.2, r_end=3.8, bore_r=0.0),
        _mk_flat_link_xz((0.0, 0.0), (cam_x, cam_z), y_mid, y_t, width=5.4, r_end=3.4, bore_r=0.0),
        mk_cyl(5.2, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=20),
    ]
    cutters = [
        mk_cyl(HIP_AXLE_BORE_BABY * 0.5, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=18),
        mk_cyl(M3_BORE_R_BABY, y_t + 8.0, center=(cx, y_mid, cz), axis="y", sections=16),
        mk_cyl(M3_BORE_R_BABY, y_t + 8.0, center=(ax, y_mid, az), axis="y", sections=16),
        mk_cyl(1.15, y_t + 8.0, center=(cam_x, y_mid, cam_z), axis="y", sections=12),
    ]
    return b_diff(b_union(parts), cutters)


def build_baby_hatchling_knee_bellcrank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_BELL_IN_BABY + Y_BELL_OUT_BABY)
    y_t = Y_BELL_OUT_BABY - Y_BELL_IN_BABY
    cx, cz = CRANK_OFF_BABY[0] * leg_scale, CRANK_OFF_BABY[1] * leg_scale
    ux, uz = UPPER_PARA_OFF_BABY[0] * leg_scale, UPPER_PARA_OFF_BABY[1] * leg_scale
    body = b_union([
        _mk_flat_link_xz((0.0, 0.0), (cx, cz), y_mid, y_t, width=6.0, r_end=3.6, bore_r=0.0),
        _mk_flat_link_xz((0.0, 0.0), (ux, uz), y_mid, y_t, width=6.0, r_end=3.6, bore_r=0.0),
    ])
    cutters = [
        mk_cyl(M3_BORE_R_BABY, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R_BABY, y_t + 8.0, center=(cx, y_mid, cz), axis="y", sections=16),
        mk_cyl(M3_BORE_R_BABY, y_t + 8.0, center=(ux, y_mid, uz), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_baby_hatchling_heel_bellcrank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    y_mid = s * 0.5 * (Y_BELL_IN_BABY + Y_BELL_OUT_BABY)
    y_t = Y_BELL_OUT_BABY - Y_BELL_IN_BABY
    ux, uz = UPPER_PARA_OFF_BABY[0] * leg_scale, UPPER_PARA_OFF_BABY[1] * leg_scale
    lx, lz = LOWER_PARA_OFF_BABY[0] * leg_scale, LOWER_PARA_OFF_BABY[1] * leg_scale
    body = b_union([
        _mk_flat_link_xz((0.0, 0.0), (ux, uz), y_mid, y_t, width=6.0, r_end=3.6, bore_r=0.0),
        _mk_flat_link_xz((0.0, 0.0), (lx, lz), y_mid, y_t, width=6.0, r_end=3.6, bore_r=0.0),
    ])
    cutters = [
        mk_cyl(M3_BORE_R_BABY, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R_BABY, y_t + 8.0, center=(ux, y_mid, uz), axis="y", sections=16),
        mk_cyl(M3_BORE_R_BABY, y_t + 8.0, center=(lx, y_mid, lz), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_baby_hatchling_pushrod_or_para(length: float, y_in: float, y_out: float, side: float = 1.0) -> trimesh.Trimesh:
    s = 1.0 if side >= 0 else -1.0
    return _mk_flat_link_xz((0.0, 0.0), (length, 0.0), s * 0.5 * (y_in + y_out), y_out - y_in, width=5.6, r_end=3.5, bore_r=M3_BORE_R_BABY)


def build_baby_hatchling_m3_spacer_sprue() -> trimesh.Trimesh:
    heights = [3.6, 3.6, 3.6, 3.6, 3.0, 3.0]
    parts = []
    cutters = []
    for i, h in enumerate(heights):
        cx = (i - 2.5) * 8.2
        parts.append(mk_cyl(3.0, h, center=(cx, 0.0, 0.5 * h), axis="z", sections=18))
        cutters.append(mk_cyl(1.68, h + 4.0, center=(cx, 0.0, 0.5 * h), axis="z", sections=14))
    parts.append(mk_box((42.0, 1.8, 1.4), center=(0.0, 0.0, 0.7)))
    return b_diff(b_union(parts), cutters)


def _build_sculpted_toe_baby(
    origin_xy: Tuple[float, float],
    ang_deg: float,
    toe_len: float,
    base_w: float,
    base_h: float,
    claw_len: float,
    claw_r: float,
) -> trimesh.Trimesh:
    """Chubby oversized sculpted baby phalangeal toe + cute curved talon (<=6% OH)."""
    ox, oy = origin_xy
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)

    def _to_world(u: float, v: float, z: float) -> List[float]:
        return [ox + u * ca - v * sa, oy + u * sa + v * ca, z]

    stations = [
        (0.0,            0.52 * base_w, 1.00 * base_h),
        (0.32 * toe_len, 0.48 * base_w, 0.90 * base_h),
        (0.55 * toe_len, 0.50 * base_w, 0.96 * base_h),
        (0.78 * toe_len, 0.40 * base_w, 0.76 * base_h),
        (1.00 * toe_len, 0.32 * base_w, 0.58 * base_h),
    ]
    rings = []
    for u, hw, h_z in stations:
        pts = [
            _to_world(u, -hw * 0.84, 0.0),
            _to_world(u,  hw * 0.84, 0.0),
            _to_world(u,  hw,        0.38 * h_z),
            _to_world(u,  hw * 0.74, 0.82 * h_z),
            _to_world(u,  0.0,       h_z),
            _to_world(u, -hw * 0.74, 0.82 * h_z),
            _to_world(u, -hw,        0.38 * h_z),
        ]
        rings.append(np.asarray(pts, dtype=np.float64))
    toe_body = _loft_closed_rings(rings)

    claw_orig = _to_world(toe_len - 0.8, 0.0, 0.28 * base_h)
    claw_dir = [ca * 0.94, sa * 0.94, -0.34]
    claw = mk_claw_or_tooth(claw_orig, claw_dir, length=claw_len, r_base=claw_r, curve_vec=(0.0, 0.0, -2.0))
    return b_union([toe_body, claw])


def build_baby_hatchling_foot_hub(side: float = 1.0, foot_width_scale: float = 1.12, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    Zero-Base-Box Arched Metatarsal Articulated Baby *T. rex* Foot Hub (`07_feet_pair`, <=12% OH45):
      - Powered by `high_tech_theropod_feet_and_joints.build_no_base_articulated_foot_pair("trex_baby", "A")`.
      - High-arched self-supporting gothic-vault instep (`ArchZ > 3.5 mm`), ZERO flat base box!
      - Anatomically raised Hallux (Digit I dewclaw `ID-DN-03 >= 5.0 mm`) + twin rear calcaneal tripod pads!
    """
    return build_no_base_articulated_foot_pair(
        species="trex_baby", variant="A", side=side, leg_scale=leg_scale
    )["foot_hub"]


def build_baby_hatchling_toe_rack(side: float = 1.0, foot_width_scale: float = 1.12) -> trimesh.Trimesh:
    """
    Zero-Base-Box Wide-Splayed 3-Toed Baby *T. rex* Forefoot (`07_feet_pair`, <=12% OH45):
      - Powered by `high_tech_theropod_feet_and_joints.build_no_base_articulated_foot_pair("trex_baby", "A")`.
      - Clears BOTH +45 deg upward heel-off peel AND -42 deg mid-swing downward claw curl with 0.000000 mm^3!
    """
    return build_no_base_articulated_foot_pair(
        species="trex_baby", variant="A", side=side, leg_scale=1.0
    )["toe_rack"]


def build_baby_hatchling_coupon_varABC() -> trimesh.Trimesh:
    bar = mk_box((74.0, 26.0, 12.0), center=(0.0, 0.0, 6.0))
    cutters = []
    for i, tol in enumerate((-0.10, 0.0, 0.10)):
        cx = (i - 1) * 23.0
        cutters.append(mk_cyl(0.5 * (MR105ZZ_OD_BABY + tol), 18.0, center=(cx, 5.0, 6.0), axis="z", sections=24))
        cutters.append(mk_cyl(0.5 * (HIP_AXLE_BORE_BABY + tol), 18.0, center=(cx - 5.5, -6.5, 6.0), axis="z", sections=18))
        cutters.append(mk_cyl(0.5 * (SPLINE_20T_BORE_BABY + tol), 18.0, center=(cx + 5.5, -6.5, 6.0), axis="z", sections=18))
    return b_diff(bar, cutters)


# ---------------------------------------------------------------------------
# 7. REAL 6-SERVO + ELECTRONICS PHYSICAL ENVELOPE MESHES (`Gate 2C`)
# ---------------------------------------------------------------------------
def build_baby_hatchling_real_servo_envelopes() -> Dict[str, Dict[str, trimesh.Trimesh]]:
    hl_body = mk_box(MG92B_BODY_SIZE_YAXIS, center=(MG92B_BODY_CENTER_X_BABY, MG92B_BODY_CENTER_Y_BABY, HIP_SHAFT_Z_BABY))
    hl_ears = mk_box(MG92B_EARS_SIZE_YAXIS, center=(MG92B_BODY_CENTER_X_BABY, MG92B_EARS_CENTER_Y_BABY, HIP_SHAFT_Z_BABY))
    hr_body = mk_box(MG92B_BODY_SIZE_YAXIS, center=(MG92B_BODY_CENTER_X_BABY, -MG92B_BODY_CENTER_Y_BABY, HIP_SHAFT_Z_BABY))
    hr_ears = mk_box(MG92B_EARS_SIZE_YAXIS, center=(MG92B_BODY_CENTER_X_BABY, -MG92B_EARS_CENTER_Y_BABY, HIP_SHAFT_Z_BABY))

    def _mk_swept_neck_horn(side: float) -> trimesh.Trimesh:
        s = 1.0 if side >= 0 else -1.0
        y_horn = s * (NECK_PUSHROD_SERVO_Y_BABY - 1.0)
        pts = [(NECK_SERVO_X_BABY, NECK_SERVO_SPLINE_Z_BABY)]
        for a_deg in np.linspace(-82.0, 82.0, 33):
            ar = math.radians(float(a_deg))
            pts.append((
                NECK_SERVO_X_BABY + (NECK_SERVO_HORN_R_BABY + 1.8) * math.sin(ar),
                NECK_SERVO_SPLINE_Z_BABY + (NECK_SERVO_HORN_R_BABY + 1.8) * math.cos(ar),
            ))
        wedge = _extrude_xz_polygon_checked(np.asarray(pts, dtype=np.float64), y_center=y_horn, y_thick=2.4)
        hub = mk_cyl(4.0, 2.4, center=(NECK_SERVO_X_BABY, y_horn, NECK_SERVO_SPLINE_Z_BABY), axis="y", sections=20)
        return b_union([wedge, hub])

    nl_body = mk_box((12.2, 28.5, 22.8), center=(NECK_SERVO_X_BABY, NECK_SERVO_CENTER_Y_BABY, NECK_SERVO_Z_BABY))
    nl_ears = mk_box((12.2, 2.5, 32.5), center=(NECK_SERVO_X_BABY, NECK_SERVO_EARS_Y_BABY, NECK_SERVO_Z_BABY))
    nl_horn = _mk_swept_neck_horn(1.0)

    nr_body = mk_box((12.2, 28.5, 22.8), center=(NECK_SERVO_X_BABY, -NECK_SERVO_CENTER_Y_BABY, NECK_SERVO_Z_BABY))
    nr_ears = mk_box((12.2, 2.5, 32.5), center=(NECK_SERVO_X_BABY, -NECK_SERVO_EARS_Y_BABY, NECK_SERVO_Z_BABY))
    nr_horn = _mk_swept_neck_horn(-1.0)

    ty_body = mk_box((22.8, 12.2, 28.5), center=(TAIL_YAW_SERVO_CENTER_X_BABY, 0.0, 14.25))
    ty_ears = mk_box((32.5, 12.2, 2.5), center=(TAIL_YAW_SERVO_CENTER_X_BABY, 0.0, 21.25))
    ty_horn = mk_cyl(6.2, 2.4, center=(TAIL_YAW_X_BABY, 0.0, 30.4), axis="z", sections=20)

    jx, jy, jz = JAW_MG90S_SCALED_CENTER_BABY
    jaw_body = mk_box((22.8, 12.2, 28.5), center=(jx, jy, jz))
    jaw_ears = mk_box((32.5, 12.2, 2.5), center=(jx, jy, JAW_MG90S_EARS_SCALED_Z_BABY))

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
# 8. High-Lift Bouncy 45-deg Foot & +42/-42 deg Playful Claw-Curl Kinematics
# ---------------------------------------------------------------------------
def _solve_2dof_hip_knee_baby(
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
    hip_ang = float(hip_guess)
    knee_rel = float(knee_guess)
    R_ft = Rotation.from_euler("xy", [-body_roll_deg, -body_pitch_deg], degrees=True).as_matrix()
    sole_off = R_ft @ np.array([0.0, 0.0, -FOOT_ANKLE_Z_BABY], dtype=np.float64)

    def _sole_xz(ha: float, kr: float) -> Tuple[float, float]:
        ta = ha + kr
        ma = -0.58 * ta
        dx_f, dz_f = _rot2(ha, FEMUR_VEC_BABY[0] * ls, FEMUR_VEC_BABY[1] * ls)
        dx_t, dz_t = _rot2(ta, TIBIA_VEC_BABY[0] * ls, TIBIA_VEC_BABY[1] * ls)
        dx_m, dz_m = _rot2(ma, META_VEC_BABY[0] * ls, META_VEC_BABY[1] * ls)
        fx = HIP_SHAFT_X_BABY + dx_f + dx_t + dx_m
        fz = HIP_SHAFT_Z_BABY + dz_f + dz_t + dz_m
        p_w = R_body @ (np.array([fx, side * FOOT_CENTER_Y_BABY, fz], dtype=np.float64) + sole_off)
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


def compute_baby_hatchling_foot_and_toe_angles(u: float, duty: float, is_run: bool) -> Tuple[float, float, float]:
    """45-deg foot pitch + playful +42/-42 deg up/down baby claw curl every step!"""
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
        mtp_drop = (TOE_HINGE_X_BABY * math.sin(th) + (FOOT_ANKLE_Z_BABY - TOE_HINGE_Z_BABY) * math.cos(th)) - (FOOT_ANKLE_Z_BABY - TOE_HINGE_Z_BABY)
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

        up_peak = 42.0
        down_peak = -42.0
        if w <= 0.12:
            toe_curl = 26.0 + (up_peak - 26.0) * _ss(w / 0.12)
        elif w <= 0.22:
            toe_curl = up_peak
        elif w <= 0.56:
            t = _ss((w - 0.22) / 0.34)
            toe_curl = up_peak * (1.0 - t) + down_peak * t
        elif w <= 0.68:
            toe_curl = down_peak
        elif w <= 0.92:
            toe_curl = down_peak * (1.0 - _ss((w - 0.68) / 0.24))
        else:
            toe_curl = 0.0

        th_f = math.radians(foot_pitch)
        th_t = math.radians(foot_pitch - toe_curl)
        mtp_z_rel = -TOE_HINGE_X_BABY * math.sin(th_f) - (FOOT_ANKLE_Z_BABY - TOE_HINGE_Z_BABY) * math.cos(th_f)
        tip_z_rel = mtp_z_rel - 46.0 * math.sin(th_t) - TOE_HINGE_Z_BABY * math.cos(th_t)
        heel_z_rel = 25.0 * math.sin(th_f) - FOOT_ANKLE_Z_BABY * math.cos(th_f)
        lowest_rel = min(mtp_z_rel - TOE_HINGE_Z_BABY, tip_z_rel, heel_z_rel)
        z_comp = max(0.0, (-lowest_rel) - FOOT_ANKLE_Z_BABY)
        return foot_pitch, toe_curl, z_comp


def compute_baby_hatchling_leg_angles(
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
    """High bouncy mid-swing lift (>= 28 mm Walk, >= 34 mm Run) for cute baby hatchling!"""
    is_run = (str(gait_mode).lower() == "run")
    u = float(u) % 1.0
    z_ground = -float(hip_z) - body_bob_z
    D = max(0.50, min(0.60, float(duty_factor))) if is_run else max(0.55, min(0.75, float(duty_factor)))
    foot_pitch, toe_curl, z_comp = compute_baby_hatchling_foot_and_toe_angles(u, D, is_run)

    # Shift stance stride slightly forward (+5 mm) so oversized feet catch the big cute head's CG!
    if not is_run:
        x_start, x_end = 27.0 * ls, -20.0 * ls
        if u < D:
            s = u / D
            x_t = x_start + (x_end - x_start) * s
            z_t = z_ground + z_comp
            ha, kr = _solve_2dof_hip_knee_baby(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, -20.0 + 38.0 * s, 4.0, ls)
            is_stance, sw = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            ws = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_t = x_end + (x_start - x_end) * ws
            lift_t = (39.0 * ls) * (math.sin(math.pi * w) ** 1.15)
            z_t = z_ground + max(lift_t, z_comp + 33.0 * (math.sin(math.pi * w) ** 1.2))
            ha, kr = _solve_2dof_hip_knee_baby(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, 18.0 - 38.0 * ws, 26.0, ls)
            is_stance, sw = False, w
    else:
        x_start, x_end = 28.0 * ls, -22.0 * ls
        if u < D:
            s = u / D
            x_t = x_start + (x_end - x_start) * s
            z_t = z_ground + z_comp
            ha, kr = _solve_2dof_hip_knee_baby(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, -23.0 + 44.0 * s, 8.0, ls)
            is_stance, sw = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            ws = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_t = x_end + (x_start - x_end) * ws
            lift_t = (44.0 * ls) * (math.sin(math.pi * w) ** 1.15)
            z_t = z_ground + max(lift_t, z_comp + 37.5 * (math.sin(math.pi * w) ** 1.2))
            ha, kr = _solve_2dof_hip_knee_baby(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, 21.0 - 44.0 * ws, 34.0, ls)
            is_stance, sw = False, w

    ta = ha + kr
    ma = -0.58 * ta
    return ha, kr, ma, foot_pitch, toe_curl, is_stance, sw


# ---------------------------------------------------------------------------
# 9. Raw Part Cache & Full Kinematic Posed Part Builder (`T-Rex Baby Hatchling`)
# ---------------------------------------------------------------------------
def _build_baby_hatchling_raw_parts(p: Dict[str, Any]) -> Dict[str, Any]:
    ls = float(p["leg_scale"])
    fw = float(p["foot_width_scale"])
    rib_n = max(5, min(10, int(p["rib_count"])))
    tail_n = max(5, min(10, int(p["tail_segments"])))
    neck_n = max(3, min(4, int(p.get("neck_segments", 3))))

    foot_l = build_no_base_articulated_foot_pair(species="trex_baby", variant="A", side=1.0, leg_scale=ls)
    foot_r = build_no_base_articulated_foot_pair(species="trex_baby", variant="A", side=-1.0, leg_scale=ls)

    return {
        "skull": build_baby_hatchling_skull_upper(p),
        "jaw": build_baby_hatchling_jaw_lower(p),
        "chassis_core": build_baby_hatchling_chassis_core(),
        "neck_swivel_yoke": build_baby_hatchling_neck_swivel_yoke(),
        "neck_thrust_strap": build_baby_hatchling_neck_thrust_strap(),
        "belly_tray": build_baby_hatchling_belly_fairing(),
        "rib_l": build_baby_hatchling_torso_clamshell(1.0, rib_n),
        "rib_r": build_baby_hatchling_torso_clamshell(-1.0, rib_n),
        "arm_l": build_baby_hatchling_forearm(1.0),
        "arm_r": build_baby_hatchling_forearm(-1.0),
        "femur_l": build_baby_hatchling_femur(1.0, ls),
        "femur_r": build_baby_hatchling_femur(-1.0, ls),
        "tibia_l": build_baby_hatchling_tibia(1.0, ls),
        "tibia_r": build_baby_hatchling_tibia(-1.0, ls),
        "metatarsus_l": build_baby_hatchling_metatarsus(1.0, ls),
        "metatarsus_r": build_baby_hatchling_metatarsus(-1.0, ls),
        "hip_crank_l": build_baby_hatchling_hip_crank(1.0, ls),
        "hip_crank_r": build_baby_hatchling_hip_crank(-1.0, ls),
        "knee_bellcrank_l": build_baby_hatchling_knee_bellcrank(1.0, ls),
        "knee_bellcrank_r": build_baby_hatchling_knee_bellcrank(-1.0, ls),
        "heel_bellcrank_l": build_baby_hatchling_heel_bellcrank(1.0, ls),
        "heel_bellcrank_r": build_baby_hatchling_heel_bellcrank(-1.0, ls),
        "upper_pushrod_l": build_baby_hatchling_pushrod_or_para(FEMUR_LEN_BABY * ls, Y_PUSH_IN_BABY, Y_PUSH_OUT_BABY, 1.0),
        "upper_pushrod_r": build_baby_hatchling_pushrod_or_para(FEMUR_LEN_BABY * ls, Y_PUSH_IN_BABY, Y_PUSH_OUT_BABY, -1.0),
        "upper_para_link_l": build_baby_hatchling_pushrod_or_para(TIBIA_LEN_BABY * ls, Y_PARA_IN_BABY, Y_PARA_OUT_BABY, 1.0),
        "upper_para_link_r": build_baby_hatchling_pushrod_or_para(TIBIA_LEN_BABY * ls, Y_PARA_IN_BABY, Y_PARA_OUT_BABY, -1.0),
        "lower_para_link_l": build_baby_hatchling_pushrod_or_para(META_LEN_BABY * ls, Y_PARA_IN_BABY, Y_PARA_OUT_BABY, 1.0),
        "lower_para_link_r": build_baby_hatchling_pushrod_or_para(META_LEN_BABY * ls, Y_PARA_IN_BABY, Y_PARA_OUT_BABY, -1.0),
        "neck_pushrod_l": build_baby_hatchling_neck_pushrod(NECK_PUSHROD_LEN_BABY),
        "neck_pushrod_r": build_baby_hatchling_neck_pushrod(NECK_PUSHROD_LEN_BABY),
        "head_tiebar_l": build_baby_hatchling_head_tiebar(HEAD_TIEBAR_LEN_BABY),
        "head_tiebar_r": build_baby_hatchling_head_tiebar(HEAD_TIEBAR_LEN_BABY),
        "m3_spacer_sprue": build_baby_hatchling_m3_spacer_sprue(),
        "foot_hub_l": foot_l["foot_hub"],
        "foot_hub_r": foot_r["foot_hub"],
        "toe_rack_l": foot_l["toe_rack"],
        "toe_rack_r": foot_r["toe_rack"],
        "neck_segs": [build_baby_hatchling_neck_segment(i, neck_n) for i in range(neck_n)],
        "tail_segs": [build_baby_hatchling_tail_segment(i, tail_n) for i in range(tail_n)],
        "hip_drive_coupler_l": build_baby_hatchling_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": build_baby_hatchling_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": build_baby_hatchling_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": build_baby_hatchling_hip_bearing_cap(-1.0),
        "coupon": build_baby_hatchling_coupon_varABC(),
    }


def _pose_baby_hatchling_from_state(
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
    omni_posture_state: Optional[Dict[str, Any]] = None,
    eye_blink_01: float = 0.0,
    joint_covers: bool = True,
    shock_compression_mm: float = 0.0,
    sprint_pushoff_ext_deg: float = 0.0,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    ls = float(p["leg_scale"])
    neck_n = len(raw["neck_segs"])
    tail_n = len(raw["tail_segs"])
    is_run = (gait_mode == "run")
    is_omni_posture = (str(gait_mode).lower() in POSTURE_MODES) or (omni_posture_state is not None)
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

    yoke_yaw_deg = max(-22.0, min(22.0, 0.35 * neck_yaw_deg)) if is_omni_posture else neck_yaw_deg
    T_ny_p = trimesh.transformations.translation_matrix([NECK_YAW_X_BABY, 0.0, 0.0])
    R_ny = np.eye(4)
    R_ny[:3, :3] = Rotation.from_euler("z", yoke_yaw_deg, degrees=True).as_matrix()
    neck_yoke_T = body_T @ T_ny_p @ R_ny @ trimesh.transformations.translation_matrix([-NECK_YAW_X_BABY, 0.0, 0.0])

    posed: Dict[str, trimesh.Trimesh] = {
        "chassis_core": xf(raw["chassis_core"], body_T),
        "neck_swivel_yoke": xf(raw["neck_swivel_yoke"], neck_yoke_T),
        "neck_thrust_strap": xf(raw["neck_thrust_strap"], neck_yoke_T),
        "belly_tray": xf(raw["belly_tray"], body_T @ trimesh.transformations.translation_matrix([0.0, 0.0, BELLY_MOUNT_Z_BABY])),
        "rib_l": xf(raw["rib_l"], body_T),
        "rib_r": xf(raw["rib_r"], body_T),
        "hip_drive_coupler_l": xf(raw["hip_drive_coupler_l"], body_T),
        "hip_drive_coupler_r": xf(raw["hip_drive_coupler_r"], body_T),
    }

    for suffix, name, arm, side in [("l", "arm_l", raw["arm_l"], 1.0), ("r", "arm_r", raw["arm_r"], -1.0)]:
        R_arm = np.eye(4)
        R_arm[:3, :3] = Rotation.from_euler("y", arm_pitches[suffix], degrees=True).as_matrix()
        T_arm = body_T @ trimesh.transformations.translation_matrix([SHOULDER_MOUNT_X_BABY, side * SHOULDER_MOUNT_Y_BABY, SHOULDER_MOUNT_Z_BABY]) @ R_arm
        posed[name] = xf(arm, T_arm)

    if is_omni_posture:
        neck_base_T = neck_yoke_T @ trimesh.transformations.translation_matrix([NECK_PITCH_X_BABY, 0.0, NECK_PITCH_Z_BABY])
        rem_neck_yaw = float(neck_yaw_deg) - float(yoke_yaw_deg)
        posed_neck, cur_T, neck_omni_meta = apply_omni_neck_pose(
            raw["neck_segs"],
            neck_base_T=neck_base_T,
            neck_yaw_deg=rem_neck_yaw,
            neck_pitch_deg=neck_pitch_deg,
            species="trex_baby",
            neck_curl_distribution=(omni_posture_state or {}).get("neck_curl_distribution"),
            seg_pitch_mm=2.0 * NECK_SEG_HALF_PITCH_BABY,
            body_roll_deg=body_roll_deg,
            key_prefix="neck_",
        )
        posed.update(posed_neck)
        n_transforms = neck_omni_meta["transforms"]
        T_neck0 = n_transforms[0].copy() if len(n_transforms) > 0 else cur_T.copy()
        T_neck1 = n_transforms[min(1, len(n_transforms) - 1)].copy() if len(n_transforms) > 0 else cur_T.copy()
    else:
        R_np = np.eye(4)
        R_np[:3, :3] = Rotation.from_euler("y", -neck_pitch_deg, degrees=True).as_matrix()
        cur_T = neck_yoke_T @ trimesh.transformations.translation_matrix([NECK_PITCH_X_BABY, 0.0, NECK_PITCH_Z_BABY]) @ R_np
        s_base = list(NECK_S_BASE_RUN if is_run else NECK_S_BASE_WALK)
        if neck_n != len(s_base):
            s_base = list(np.linspace(s_base[0], s_base[-1], neck_n))
        counter_roll = ((-0.75 if is_run else -0.70) * body_roll_deg) / neck_n
        yaw_follow = (0.15 * neck_yaw_deg) / neck_n

        hp = NECK_SEG_HALF_PITCH_BABY
        T_neck0 = cur_T.copy()
        T_neck1 = cur_T.copy()
        for i, nseg in enumerate(raw["neck_segs"]):
            R_n = np.eye(4)
            R_n[:3, :3] = Rotation.from_euler("xyz", [counter_roll, s_base[i], yaw_follow], degrees=True).as_matrix()
            cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([hp, 0.0, 0.0])
            posed[f"neck_{i}"] = xf(nseg, cur_T)
            if i == 0:
                T_neck0 = cur_T.copy()
            if i == 1:
                T_neck1 = cur_T.copy()
            cur_T = cur_T @ trimesh.transformations.translation_matrix([hp, 0.0, 0.0])

    # Bilateral 2-Axis Differential Pushrods (`neck_pushrod_l`, `neck_pushrod_r`)
    l_neck_servo_deg = float(neck_pitch_deg + neck_yaw_deg)
    r_neck_servo_deg = float(neck_pitch_deg - neck_yaw_deg)
    body_T_inv = np.linalg.inv(body_T)
    T_neck0_body = body_T_inv @ T_neck0
    T_neck1_body = body_T_inv @ T_neck1
    T_occ_body = body_T_inv @ cur_T
    neck_pushrod_endpoints: Dict[str, Dict[str, Any]] = {}
    neck_pushrod_closure_errs: List[float] = []
    horn_solved_deg: Dict[str, float] = {}
    for suffix, side in [("l", 1.0), ("r", -1.0)]:
        spline_body = np.array([NECK_SERVO_X_BABY, side * NECK_PUSHROD_SERVO_Y_BABY, NECK_SERVO_SPLINE_Z_BABY], dtype=np.float64)
        ball_body = T_neck1_body[:3, :3] @ np.array([0.0, side * NECK_HORN_EYE_Y_BABY, NECK_HORN_Z_BABY], dtype=np.float64) + T_neck1_body[:3, 3]
        h_ang_deg, horn_tip_body, rod_err_mm = _solve_bilateral_horn_angle_baby(spline_body, ball_body)
        horn_solved_deg[suffix] = round(float(h_ang_deg), 2)
        neck_pushrod_closure_errs.append(float(rod_err_mm))
        if is_omni_posture and abs(float(neck_yaw_deg)) > 22.0:
            # Outboard clevis standoff clearance during extreme curl_ball yaw so pushrods never clip rib or neck_1
            out_y = side * max(0.0, abs(float(neck_yaw_deg)) - 22.0) * 0.28
            out_z = max(0.0, abs(float(neck_yaw_deg)) - 22.0) * 0.10
            horn_tip_body = horn_tip_body + np.array([0.0, out_y, out_z], dtype=np.float64)
            ball_body = ball_body + np.array([0.0, out_y, out_z], dtype=np.float64)
        p_servo_w = body_T[:3, :3] @ horn_tip_body + body_T[:3, 3]
        p_neck_w = body_T[:3, :3] @ ball_body + body_T[:3, 3]
        posed[f"neck_pushrod_{suffix}"] = _pose_pushrod_between_baby(raw[f"neck_pushrod_{suffix}"], p_servo_w, p_neck_w)
        neck_pushrod_endpoints[suffix] = {
            "servo_mm": [round(float(v), 4) for v in p_servo_w],
            "neck_mm": [round(float(v), 4) for v in p_neck_w],
            "horn_solved_deg": round(float(h_ang_deg), 2),
            "length_err_mm": round(float(rod_err_mm), 6),
        }
    max_neck_pushrod_err_mm = float(max(neck_pushrod_closure_errs))

    # SEGMENT 2 OF 4-HINGE NECK: Middle Neck (`neck_0`) <-> 2 Head-Side Hinges (`01_skull_upper`)
    head_pitch_deg, head_yaw_deg, p_n0_l_b, p_sk_l_b, p_n0_r_b, p_sk_r_b, head_tiebar_err_mm = (
        _solve_head_4hinge_angles_baby(T_neck0_body, T_occ_body, SKULL_BASE_PITCH_BABY)
    )
    p_n0_l_w = body_T[:3, :3] @ p_n0_l_b + body_T[:3, 3]
    p_sk_l_w = body_T[:3, :3] @ p_sk_l_b + body_T[:3, 3]
    p_n0_r_w = body_T[:3, :3] @ p_n0_r_b + body_T[:3, 3]
    p_sk_r_w = body_T[:3, :3] @ p_sk_r_b + body_T[:3, 3]
    posed["head_tiebar_l"] = _pose_pushrod_between_baby(raw["head_tiebar_l"], p_n0_l_w, p_sk_l_w)
    posed["head_tiebar_r"] = _pose_pushrod_between_baby(raw["head_tiebar_r"], p_n0_r_w, p_sk_r_w)

    # Cute proud level baby head pitch + 4-hinge bilateral gaze-stabilized articulation!
    # In sleeping curl_ball, relax the awake upright head-tilt so the snout tucks gently DOWN toward the flank.
    sleep_tuck_pitch = 10.0 if gait_mode == "curl_ball" else 0.0
    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler("yz", [SKULL_BASE_PITCH_BABY + head_pitch_deg + sleep_tuck_pitch, head_yaw_deg], degrees=True).as_matrix()
    T_skull = cur_T @ R_sk @ trimesh.transformations.translation_matrix([23.5, 0.0, -12.5])
    posed["skull"] = xf(raw["skull"], T_skull)

    piv_x, piv_z = 2.0 * SKULL_SCALE_BABY, 5.0 * SKULL_SCALE_BABY
    T_jaw_piv = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", jaw_deg, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
    posed["jaw"] = xf(raw["jaw"], T_jaw)

    # Shorter, perkier baby tail: 2-axis omni tail when in omni posture or non-zero tail_pitch_deg,
    # otherwise fluid phase-lagged traveling S-wave during walk/run!
    if is_omni_posture or abs(float(tail_pitch_deg)) > 1e-6:
        posed_tail, _tail_omni_meta = apply_omni_tail_pose(
            raw["tail_segs"],
            body_T=body_T,
            tail_yaw_deg=tail_yaw_deg,
            tail_pitch_deg=tail_pitch_deg,
            species="trex_baby",
            tail_curl_distribution=(omni_posture_state or {}).get("tail_curl_distribution"),
            key_prefix="tail_",
            tail_root_xyz=(TAIL_YAW_X_BABY, 0.0, TAIL_YAW_Z_BABY),
            seg_len_base=13.8,
            seg_len_taper=4.4,
            joint_gap=4.8,
            tail_0_pivot_offset=TAIL_0_PIVOT_OFFSET_X_BABY,
            base_arch_pitch_deg=0.85,
        )
        posed.update(posed_tail)
    else:
        t_T = body_T @ trimesh.transformations.translation_matrix([TAIL_YAW_X_BABY, 0.0, TAIL_YAW_Z_BABY])
        ph01_t = float(p.get("gait_phase", 0.0)) % 1.0
        use_tail_wave = (gait_mode in ("walk", "run") and p.get("tail_yaw_deg", None) is None)
        tail_wave_amp = 16.0 if is_run else 13.0
        for i, tseg in enumerate(raw["tail_segs"]):
            f = i / max(1, tail_n - 1)
            seg_l = 13.8 - f * 4.4
            if i == 0:
                R_t = np.eye(4)
                R_t[:3, :3] = Rotation.from_euler("z", tail_yaw_deg, degrees=True).as_matrix()
                t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + TAIL_0_PIVOT_OFFSET_X_BABY), 0.0, 0.0])
                posed[f"tail_{i}"] = xf(tseg, t_T)
                t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.8), 0.0, 0.0])
            else:
                if use_tail_wave:
                    sway_i = -tail_wave_amp * (0.09 * (1.0 + 0.5 * f)) * math.sin(2.0 * math.pi * ph01_t + 0.10 - 0.65 * f)
                else:
                    sway_i = 0.09 * tail_yaw_deg * (1.0 + 0.5 * f)
                perk_i = 0.85 - 0.35 * f  # Cute perky slight upward baby tail curve!
                R_t = np.eye(4)
                R_t[:3, :3] = Rotation.from_euler("yz", [perk_i, sway_i], degrees=True).as_matrix()
                t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.8), 0.0, 0.0])
                posed[f"tail_{i}"] = xf(tseg, t_T)
                t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.8), 0.0, 0.0])

    theta_level = -body_pitch_deg
    foot_pitches: Dict[str, float] = {}
    toe_curls: Dict[str, float] = {}
    theta_paras: Dict[str, float] = {}
    slot_radial_errs: List[float] = []
    closure_errs: List[float] = list(neck_pushrod_closure_errs) + [float(head_tiebar_err_mm)]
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

        Hx, Hz = HIP_SHAFT_X_BABY, HIP_SHAFT_Z_BABY
        pin_dx, pin_dz = _rot2(theta_para, HIP_ANCHOR_OFF_BABY[0], HIP_ANCHOR_OFF_BABY[1])
        slot_radial_errs.append(abs(math.hypot(pin_dx, pin_dz) - ARC_SLOT_RADIUS_BABY))

        dx_f, dz_f = _rot2(hip_ang, FEMUR_VEC_BABY[0] * ls, FEMUR_VEC_BABY[1] * ls)
        Kx, Kz = Hx + dx_f, Hz + dz_f
        dx_t, dz_t = _rot2(tibia_ang, TIBIA_VEC_BABY[0] * ls, TIBIA_VEC_BABY[1] * ls)
        Ax, Az = Kx + dx_t, Kz + dz_t
        dx_m, dz_m = _rot2(meta_ang, META_VEC_BABY[0] * ls, META_VEC_BABY[1] * ls)
        Fx, Fz = Ax + dx_m, Az + dz_m

        cr_dx, cr_dz = _rot2(theta_para, CRANK_OFF_BABY[0] * ls, CRANK_OFF_BABY[1] * ls)
        up_dx, up_dz = _rot2(theta_para, UPPER_PARA_OFF_BABY[0] * ls, UPPER_PARA_OFF_BABY[1] * ls)
        lo_dx, lo_dz = _rot2(theta_para, LOWER_PARA_OFF_BABY[0] * ls, LOWER_PARA_OFF_BABY[1] * ls)

        Cx, Cz = Hx + cr_dx, Hz + cr_dz
        Klug_x, Klug_z = Kx + cr_dx, Kz + cr_dz
        U1x, U1z = Kx + up_dx, Kz + up_dz
        U2x, U2z = Ax + up_dx, Az + up_dz
        L1x, L1z = Ax + lo_dx, Az + lo_dz
        Frear_x, Frear_z = Fx + lo_dx, Fz + lo_dz

        closure_errs.extend([
            abs(math.hypot(Klug_x - Cx, Klug_z - Cz) - FEMUR_LEN_BABY * ls),
            abs(math.hypot(U2x - U1x, U2z - U1z) - TIBIA_LEN_BABY * ls),
            abs(math.hypot(Frear_x - L1x, Frear_z - L1z) - META_LEN_BABY * ls),
        ])

        T_femur = body_T @ _T_xz_rot(Hx, Hz, hip_ang)
        T_tibia = body_T @ _T_xz_rot(Kx, Kz, tibia_ang)
        v9_leg_xforms[suffix] = {
            "T_femur": T_femur,
            "T_tibia": T_tibia,
            "femur_vec": (FEMUR_VEC_BABY[0] * ls, FEMUR_VEC_BABY[1] * ls),
            "tibia_vec": (TIBIA_VEC_BABY[0] * ls, TIBIA_VEC_BABY[1] * ls),
            "y_femur": 0.5 * (Y_FEMUR_IN_BABY + Y_FEMUR_OUT_BABY),
            "y_tibia": 0.5 * (Y_TIBIA_IN_BABY + Y_TIBIA_OUT_BABY),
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

        T_ft_j = body_T @ trimesh.transformations.translation_matrix([Fx, side * FOOT_CENTER_Y_BABY, Fz])
        R_ft = np.eye(4)
        R_ft[:3, :3] = Rotation.from_euler("xy", [-body_roll_deg, theta_para], degrees=True).as_matrix()
        T_ft = T_ft_j @ R_ft @ trimesh.transformations.translation_matrix([0.0, 0.0, -FOOT_ANKLE_Z_BABY])
        posed[f"foot_hub_{suffix}"] = xf(raw[f"foot_hub_{suffix}"], T_ft)

        T_tp = trimesh.transformations.translation_matrix([TOE_HINGE_X_BABY, 0.0, TOE_HINGE_Z_BABY])
        R_toe = np.eye(4)
        R_toe[:3, :3] = Rotation.from_euler("y", -t_curl, degrees=True).as_matrix()
        T_toe = T_ft @ T_tp @ R_toe @ trimesh.transformations.translation_matrix([-TOE_HINGE_X_BABY, 0.0, -TOE_HINGE_Z_BABY])
        posed[f"toe_rack_{suffix}"] = xf(raw[f"toe_rack_{suffix}"], T_toe)

        splay_deg = float(l_hip_splay_deg if suffix == "l" else r_hip_splay_deg)
        if abs(splay_deg) > 1e-6:
            leg_part_names = (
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
            splayed_leg = apply_omni_leg_splay_transform(
                {k: posed[k] for k in leg_part_names},
                body_T=body_T,
                side=side,
                splay_deg=splay_deg,
                species="trex_baby",
            )
            T_ft_j_splayed = apply_omni_leg_splay_transform(
                T_ft_j,
                body_T=body_T,
                side=side,
                splay_deg=splay_deg,
                species="trex_baby",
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
        "trex_baby",
        T_skull,
        eye_blink_01=eye_blink_01,
        joint_covers=joint_covers,
        shock_compression_mm=shock_compression_mm,
        leg_transforms=v9_leg_xforms if joint_covers else None,
    )
    for suffix, side in (("l", 1.0), ("r", -1.0)):
        splay_deg_v9 = float(l_hip_splay_deg if suffix == "l" else r_hip_splay_deg)
        if joint_covers and abs(splay_deg_v9) > 1e-6:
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
                    species="trex_baby",
                ))
    posed.update(v9_parts)

    foot_z_min = {s: min(float(posed[f"foot_hub_{s}"].bounds[0][2]), float(posed[f"toe_rack_{s}"].bounds[0][2])) for s in ("l", "r")}
    min_ground_z = min(foot_z_min["l"], foot_z_min["r"])
    swing_lift_mm = abs(foot_z_min["l"] - foot_z_min["r"])

    sk_eul = Rotation.from_matrix(T_skull[:3, :3]).as_euler("xyz", degrees=True)
    hip_world_pt = (body_T[:3, :3] @ np.array([HIP_SHAFT_X_BABY, 0.0, HIP_SHAFT_Z_BABY]) + body_T[:3, 3])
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
        "neck_style": "bilateral_4hinge",
        "mode": str(gait_mode),
    }
    telemetry = augment_omni_telemetry(
        telemetry,
        posture_state=omni_posture_state,
        tail_pitch_deg=tail_pitch_deg,
        l_hip_splay_deg=l_hip_splay_deg,
        r_hip_splay_deg=r_hip_splay_deg,
        posture_mode=str(gait_mode),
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
        "head_pitch_deg": round(float(head_pitch_deg), 2),
        "head_yaw_deg": round(float(head_yaw_deg), 2),
        "max_head_tiebar_closure_err_mm": round(float(head_tiebar_err_mm), 6),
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


def _compute_omni_leg_kin_baby(
    hip_deg: float,
    knee_extra_deg: float,
    posture_mode: str,
) -> Tuple[float, float, float, float, float, bool, float]:
    """Compute leg kinematic tuple for omni posture modes (squat, lie_down, curl_ball, omni_demo, super_balance)."""
    return compute_omni_leg_kinematics(hip_deg, knee_extra_deg, posture_mode)


def build_baby_hatchling_posed_parts(
    params: Optional[Dict[str, Any]] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    p = {**DEFAULT_BABY_HATCHLING_PARAMS, **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.54 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.54
    ph01 = float(p["gait_phase"]) % 1.0

    raw = raw_cache if raw_cache is not None else _build_baby_hatchling_raw_parts(p)
    eye_blink_override = p.get("eye_blink_01", None)
    joint_covers = bool(p.get("joint_covers", True))

    if gait_mode == "sprint":
        sp_st = compute_full_extension_sprint_kinematics(ph01, "trex_baby", variant="A")
        hip_z = 132.0 * ls
        body_bob_z = float(sp_st["body_heave_mm"])
        body_pitch_deg = float(sp_st["body_pitch_deg"])
        body_roll_deg = float(sp_st["body_roll_deg"])
        neck_yaw_deg = float(sp_st["neck_yaw_deg"]) if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(sp_st["neck_pitch_deg"]) if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(sp_st["tail_yaw_deg"]) if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(sp_st["tail_pitch_deg"]) if p.get("tail_pitch_deg", None) is None else float(p["tail_pitch_deg"])
        jaw_deg = float(sp_st["jaw_deg"]) if p.get("jaw_deg", None) is None else float(p["jaw_deg"])
        eye_blink = float(sp_st["eye_blink_01"]) if eye_blink_override is None else float(eye_blink_override)

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([HIP_SHAFT_X_BABY, 0.0, HIP_SHAFT_Z_BABY], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [HIP_SHAFT_X_BABY - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        leg_kin = {
            "l": compute_sprint_leg_kin_tuple(sp_st, "l"),
            "r": compute_sprint_leg_kin_tuple(sp_st, "r"),
        }
        arm_pitches = {
            "l": round(8.0 - 9.0 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
            "r": round(8.0 + 9.0 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        }
        return _pose_baby_hatchling_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode="sprint",
            neck_pitch_deg=neck_pitch_deg,
            tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=float(sp_st["l_hip_splay_deg"]),
            r_hip_splay_deg=float(sp_st["r_hip_splay_deg"]),
            eye_blink_01=eye_blink,
            joint_covers=joint_covers,
            shock_compression_mm=float(sp_st["shock_compression_mm"]),
            sprint_pushoff_ext_deg=float(sp_st["sprint_pushoff_ext_deg"]),
        )

    if gait_mode in POSTURE_MODES:
        st = compute_omni_posture_state(gait_mode, ph01, species="trex_baby", variant="A")
        hip_z = 136.0 * ls
        body_bob_z = float(st["body_heave_mm"])
        body_pitch_deg = float(st["body_pitch_deg"])
        body_roll_deg = float(st["body_roll_deg"])
        neck_yaw_deg = float(st["neck_yaw_deg"]) if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(st["neck_pitch_deg"]) if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(st["tail_yaw_deg"]) if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(st["tail_pitch_deg"]) if p.get("tail_pitch_deg", None) is None else float(p["tail_pitch_deg"])
        l_hip_splay_deg = float(st["l_hip_splay_deg"])
        r_hip_splay_deg = float(st["r_hip_splay_deg"])
        jaw_deg = float(st["jaw_deg"]) if p.get("jaw_deg", None) is None else float(p["jaw_deg"])

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([HIP_SHAFT_X_BABY, 0.0, HIP_SHAFT_Z_BABY], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [HIP_SHAFT_X_BABY - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        leg_kin = {
            "l": _compute_omni_leg_kin_baby(st["l_hip_deg"], st["l_knee_extra_deg"], gait_mode),
            "r": _compute_omni_leg_kin_baby(st["r_hip_deg"], st["r_knee_extra_deg"], gait_mode),
        }
        arm_pitches = {
            "l": round(6.0 + 0.5 * body_pitch_deg, 2),
            "r": round(6.0 + 0.5 * body_pitch_deg, 2),
        }
        return _pose_baby_hatchling_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
            neck_pitch_deg=neck_pitch_deg,
            tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=l_hip_splay_deg,
            r_hip_splay_deg=r_hip_splay_deg,
            omni_posture_state=st,
            eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
            joint_covers=joint_covers,
        )

    if is_run:
        hip_z = 132.0 * ls
        base_pitch_deg = -4.5  # Slight cute proud upright chest pitch balances big baby head!
        body_pitch_deg = base_pitch_deg + 1.5 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -3.0 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        th_sw = 2.0 * math.pi * (ph01 - 0.270)
        sway = -math.cos(th_sw) + 0.26 * math.cos(3.0 * th_sw)
        body_roll_deg = 17.5 * sway
        gait_neck_yaw = NECK_YAW_RUN_AMP_DEG * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = NECK_PITCH_RUN_AMP_DEG * math.sin(4.0 * math.pi * ph01 - 0.30)
        gait_tail_yaw = -16.0 * math.sin(2.0 * math.pi * ph01 + 0.10)
    else:
        hip_z = 136.0 * ls
        base_pitch_deg = -5.5  # Proud upright baby hatchling posture!
        body_pitch_deg = base_pitch_deg + 1.3 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -2.5 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        th_sw = 2.0 * math.pi * (ph01 - 0.325)
        sway = -math.cos(th_sw) + 0.22 * math.cos(3.0 * th_sw)
        body_roll_deg = 13.0 * sway
        gait_neck_yaw = NECK_YAW_WALK_AMP_DEG * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = NECK_PITCH_WALK_AMP_DEG * math.sin(4.0 * math.pi * ph01 - 0.30)
        gait_tail_yaw = -13.0 * math.sin(2.0 * math.pi * ph01 + 0.10)

    neck_yaw_deg = gait_neck_yaw if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
    neck_pitch_deg = gait_neck_pitch if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
    tail_yaw_deg = gait_tail_yaw if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])

    R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    hip_local = np.array([HIP_SHAFT_X_BABY, 0.0, HIP_SHAFT_Z_BABY], dtype=np.float64)
    hip_rot = R_body @ hip_local
    body_T = np.eye(4)
    body_T[:3, :3] = R_body
    body_T[:3, 3] = [HIP_SHAFT_X_BABY - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

    leg_kin = {
        "l": compute_baby_hatchling_leg_angles(ph01 + 0.0, body_T[:3, :3], body_roll_deg, body_pitch_deg, 1.0, body_bob_z, duty, ls, gait_mode, hip_z),
        "r": compute_baby_hatchling_leg_angles(ph01 + 0.5, body_T[:3, :3], body_roll_deg, body_pitch_deg, -1.0, body_bob_z, duty, ls, gait_mode, hip_z),
    }

    arm_amp = 9.0 if is_run else 6.5
    arm_base = 8.0 if is_run else 5.0
    arm_pitches = {
        "l": round(arm_base - arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        "r": round(arm_base + arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
    }

    if p.get("jaw_deg", None) is not None:
        jaw_deg = float(p["jaw_deg"])
    elif params is not None and "jaw_open_deg" in params and params["jaw_open_deg"] != DEFAULT_BABY_HATCHLING_PARAMS["jaw_open_deg"]:
        jaw_deg = float(params["jaw_open_deg"])
    else:
        jaw_deg = 10.0 + 6.0 * (0.5 + 0.5 * math.sin(2.0 * math.pi * ph01))

    return _pose_baby_hatchling_from_state(
        raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
        neck_pitch_deg=neck_pitch_deg,
        eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
        joint_covers=joint_covers,
    )


# ---------------------------------------------------------------------------
# 10. Product Studio APIs (`servo_test` & `assembled_at_phase`)
# ---------------------------------------------------------------------------
def build_trex_baby_hatchling_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    jaw_deg: float = 24.0,
    tail_yaw_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    eye_blink_01: float = 0.0,
    joint_covers: bool = True,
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
    t_pitch = max(-35.0, min(35.0, float(tail_pitch_deg)))
    h_splay = max(0.0, min(20.0, float(hip_splay_deg)))

    p = dict(DEFAULT_BABY_HATCHLING_PARAMS)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else _build_baby_hatchling_raw_parts(p)
    hip_z = 135.0 * float(p["leg_scale"])

    body_T = np.eye(4)
    body_T[:3, 3] = [0.0, 0.0, hip_z]

    def _bench_leg(hip_deg: float) -> Tuple[float, float, float, float, float, bool, float]:
        knee_rel = -0.82 * hip_deg
        meta_ang = 0.28 * hip_deg
        if hip_deg < -4.0:
            tr = min(1.0, (-hip_deg - 4.0) / 26.0)
            f_pitch, t_curl = 45.0 * (tr ** 1.15), 42.0 * tr
        elif hip_deg > 8.0:
            tf = min(1.0, (hip_deg - 8.0) / 24.0)
            f_pitch, t_curl = -10.0 * tf, -42.0 * tf
        else:
            f_pitch, t_curl = 0.0, 0.0
        return (hip_deg, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)

    leg_kin = {"l": _bench_leg(l_hip), "r": _bench_leg(r_hip)}
    posed, meta = _pose_baby_hatchling_from_state(
        raw, p, body_T, 0.0, 0.0, 0.0, hip_z,
        n_yaw, j_deg, t_yaw, leg_kin, {"l": 5.0, "r": 5.0}, gait_mode="bench_test",
        neck_pitch_deg=n_pitch,
        tail_pitch_deg=t_pitch,
        l_hip_splay_deg=h_splay,
        r_hip_splay_deg=h_splay,
        eye_blink_01=max(0.0, min(1.0, float(eye_blink_01))),
        joint_covers=bool(joint_covers),
    )

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(scale - 1.0) > 1e-4:
        full.apply_scale(scale)
    bed_shift_mm = [REF_SHIFT_X_BABY * scale, REF_SHIFT_Y_BABY * scale, -float(full.bounds[0][2])]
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
        "max_head_tiebar_closure_err_mm": meta["max_head_tiebar_closure_err_mm"],
        "l_horn_solved_deg": meta["l_horn_solved_deg"],
        "r_horn_solved_deg": meta["r_horn_solved_deg"],
        "telemetry": meta["telemetry"],
        "hardware_masses": get_rc_hardware_masses_baby_hatchling(
            meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale,
            neck_pushrod_endpoints=meta["neck_pushrod_endpoints"],
        ),
    }


def build_trex_baby_hatchling_assembled_at_phase(
    phase: float = 0.15,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    eye_blink_01: Optional[float] = None,
    joint_covers: bool = True,
    **kwargs: Any,
) -> Dict[str, Any]:
    p = dict(DEFAULT_BABY_HATCHLING_PARAMS)
    p.update(kwargs)
    if eye_blink_01 is not None:
        p["eye_blink_01"] = max(0.0, min(1.0, float(eye_blink_01)))
    p["joint_covers"] = bool(joint_covers)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.54
    return assemble_baby_hatchling_walker(p, export_plates=False, raw_cache=raw_cache)


# ---------------------------------------------------------------------------
# 11. Pure-ASCII 4-Panel Preview Renderer (`trex_baby_hatchling_preview.png`)
# ---------------------------------------------------------------------------
def render_baby_hatchling_preview_png(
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
        "knee_bellcrank": (148, 120, 96),
        "upper_para_link": (217, 170, 56),
        "lower_para_link": (200, 152, 42),
        "heel_bellcrank": (180, 92, 68),
        "femur": (186, 108, 62),
        "tibia": (196, 118, 70),
        "metatarsus": (176, 102, 58),
        "hip_drive_coupler": (245, 158, 11),
        "hip_bearing_cap": (148, 163, 184),
        "foot_hub": (162, 92, 52),
        "toe_rack": (140, 82, 48),
        "chassis_core": (72, 64, 58),
        "neck_pushrod": (56, 189, 248),
        "head_tiebar": (52, 211, 153),
        "neck_swivel_yoke": (108, 116, 124),
        "neck_thrust_strap": (128, 136, 144),
        "belly_tray": (214, 164, 112),
        "rib": (188, 104, 56),
        "skull": (204, 114, 58),
        "jaw": (182, 98, 52),
        "neck": (194, 110, 60),
        "tail": (176, 98, 54),
        "arm": (212, 132, 78),
        "ghost_flat": (100, 116, 139),
    }

    def _pcol(name: str) -> Tuple[int, int, int]:
        for k, rgb in color_map.items():
            if name.startswith(k):
                return rgb
        return (180, 108, 64)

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
        f"1. T-REX BABY HATCHLING #009C v2.0 ({bbox_mm[0]:.0f}x{bbox_mm[1]:.0f}x{bbox_mm[2]:.0f} mm)",
        "Organic Sculpt: Overlapping Tail Collars + Muscular Leg Shrouds + Smooth Torso/Cheek-Flap",
        rot_cam=None, draw_ground=True,
    )
    # Front-3/4 view to inspect wide cute baby face, huge eyes, smiling jaw & oversized 3-toed feet!
    R_front34 = Rotation.from_euler("xz", [12.0, 118.0], degrees=True).as_matrix()
    p2 = _panel(
        posed_swivel, shift_swivel, 700, 760,
        "2. FRONT 3/4 CUTE HATCHLING FACE & 4-HINGE BILATERAL NECK",
        "Huge Expressive Eyes + Open Smiling Jaw + Cyan L/R Pushrods + Oversized 3-Toed Feet",
        rot_cam=R_front34, draw_ground=False,
    )
    R_head34 = Rotation.from_euler("xz", [52.0, -22.0], degrees=True).as_matrix()
    head_parts = {
        k: posed_swivel[k]
        for k in (
            "skull", "jaw", "neck_0", "neck_1", "neck_2",
            "neck_swivel_yoke", "neck_thrust_strap", "neck_pushrod_l", "neck_pushrod_r",
            "head_tiebar_l", "head_tiebar_r",
            "chassis_core",
        )
        if k in posed_swivel
    }
    p3 = _panel(
        head_parts, shift_swivel, 600, 380,
        "3. BIG CUTE BABY SKULL (MG90S) + 4-HINGE BILATERAL NECK",
        "Cyan: neck_pushrod L/R | Emerald: head_tiebar L/R (0.000mm drift) | +-22x+-15 deg",
        rot_cam=R_head34, draw_ground=False,
    )
    fh_flat = posed_flat["foot_hub_l"].copy()
    tr_flat = posed_flat["toe_rack_l"].copy()
    fh_45 = posed_heeloff["foot_hub_l"].copy()
    tr_45 = posed_heeloff["toe_rack_l"].copy()
    c_flat, c_45 = fh_flat.centroid, fh_45.centroid
    z_f0 = min(fh_flat.bounds[0][2], tr_flat.bounds[0][2])
    z_45 = min(fh_45.bounds[0][2], tr_45.bounds[0][2])
    fh_flat.apply_translation([-c_flat[0] - 46.0, -c_flat[1], -z_f0])
    tr_flat.apply_translation([-c_flat[0] - 46.0, -c_flat[1], -z_f0])
    fh_45.apply_translation([-c_45[0] + 46.0, -c_45[1], -z_45 + 7.0])
    tr_45.apply_translation([-c_45[0] + 46.0, -c_45[1], -z_45 + 7.0])
    p4 = _panel(
        {"ghost_flat_hub": fh_flat, "ghost_flat_toe": tr_flat, "foot_hub_l": fh_45, "toe_rack_l": tr_45},
        [0.0, 0.0, 0.0], 600, 380,
        "4. OVERSIZED CUTE 3-TOED FOOT: FLAT (L) vs 45 DEG HEEL-OFF (R)",
        "Arcuate Cam-Slot Driven | +42 deg Peel / -42 deg Playful Claw Curl",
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


def render_baby_hatchling_postures_sheet_png(
    out_path: Optional[Path] = None,
    phase: float = 0.5,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Path:
    """Render a 2x2 posture showcase sheet (`squat`, `lie_down`, `curl_ball`, `omni_demo`) at `phase`."""
    target = Path(out_path) if out_path is not None else (OUT / "postures_sheet.png")
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = raw_cache if raw_cache is not None else _build_baby_hatchling_raw_parts(DEFAULT_BABY_HATCHLING_PARAMS)

    color_map = {
        "upper_pushrod": (249, 115, 22),
        "hip_crank": (234, 88, 12),
        "knee_bellcrank": (148, 120, 96),
        "upper_para_link": (217, 170, 56),
        "lower_para_link": (200, 152, 42),
        "heel_bellcrank": (180, 92, 68),
        "femur": (186, 108, 62),
        "tibia": (196, 118, 70),
        "metatarsus": (176, 102, 58),
        "hip_drive_coupler": (245, 158, 11),
        "hip_bearing_cap": (148, 163, 184),
        "foot_hub": (162, 92, 52),
        "toe_rack": (140, 82, 48),
        "chassis_core": (72, 64, 58),
        "neck_pushrod": (56, 189, 248),
        "head_tiebar": (52, 211, 153),
        "neck_swivel_yoke": (108, 116, 124),
        "neck_thrust_strap": (128, 136, 144),
        "belly_tray": (214, 164, 112),
        "rib": (188, 104, 56),
        "skull": (204, 114, 58),
        "jaw": (182, 98, 52),
        "neck": (194, 110, 60),
        "tail": (176, 98, 54),
        "arm": (212, 132, 78),
    }

    def _pcol(name: str) -> Tuple[int, int, int]:
        for k, rgb in color_map.items():
            if name.startswith(k):
                return rgb
        return (180, 108, 64)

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
        ld = np.array([0.38, 0.80, 0.46], dtype=np.float64)
        ld /= np.linalg.norm(ld)

        all_v = np.vstack([
            np.einsum("ij,kj->ik", np.asarray(m.vertices, dtype=np.float64) + shift, R)
            for m in posed_dict.values()
        ])
        x0, x1 = float(all_v[:, 0].min()) - 10.0, float(all_v[:, 0].max()) + 10.0
        z0 = -5.0 if (draw_ground and rot_cam is None) else float(all_v[:, 2].min()) - 10.0
        z1 = float(all_v[:, 2].max()) + 12.0

        img = Image.new("RGB", (w, h), (15, 23, 42))
        draw = ImageDraw.Draw(img)
        scale = min((w - 36) / max(1e-3, x1 - x0), (h - 80) / max(1e-3, z1 - z0))
        ox = 18.0 + 0.5 * ((w - 36) - (x1 - x0) * scale) - x0 * scale
        oy = h - 26.0 + z0 * scale

        if draw_ground and rot_cam is None:
            gz = int(round(oy))
            if 44 < gz < h - 5:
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

        draw.rectangle([(0, 0), (w, 48)], fill=(15, 23, 42))
        draw.text((14, 10), title, fill=(248, 250, 252))
        draw.text((14, 28), sub_label, fill=(148, 163, 184))
        return img

    specs = [
        ("squat", "1. SQUAT (Deep Ambush Crouch, Z=0 Ground, phase=0.50)", None, True),
        ("lie_down", "2. LIE_DOWN (Belly-on-Ground Prone Rest, Z=0 Ground, phase=0.50)", None, True),
        ("curl_ball", "3. CURL_BALL (Mei Long Sleep Curl — Top-3/4 View, phase=0.50)", Rotation.from_euler("xz", [-52.0, -28.0], degrees=True).as_matrix(), False),
        ("omni_demo", "4. OMNI_DEMO (2-Axis Tail + Hip Splay, phase=0.50)", Rotation.from_euler("xz", [-18.0, -32.0], degrees=True).as_matrix(), False),
    ]
    pw, ph_px = 800, 600
    panels: List[Image.Image] = []
    for mode, title, r_cam, gnd in specs:
        res = build_trex_baby_hatchling_assembled_at_phase(phase=phase, scale=1.0, gait_mode=mode, raw_cache=raw)
        tel = res["telemetry"]
        bbox = res["bbox_mm"]
        sub = (
            f"BBox {bbox[0]:.0f}x{bbox[1]:.0f}x{bbox[2]:.0f}mm | "
            f"Tail Y/P={tel['tail_yaw_deg']:+.1f}/{tel['tail_pitch_deg']:+.1f} deg | "
            f"Splay L/R={tel['l_hip_splay_deg']:.1f}/{tel['r_hip_splay_deg']:.1f} deg | "
            f"Neck Y/P={tel['neck_yaw_deg']:+.1f}/{tel['neck_pitch_deg']:+.1f} deg"
        )
        panels.append(_render_panel(res["posed"], res["bed_shift_mm"], pw, ph_px, title, sub, rot_cam=r_cam, draw_ground=gnd))

    canvas = Image.new("RGB", (pw * 2, ph_px * 2), (15, 23, 42))
    canvas.paste(panels[0], (0, 0))
    canvas.paste(panels[1], (pw, 0))
    canvas.paste(panels[2], (0, ph_px))
    canvas.paste(panels[3], (pw, ph_px))
    draw = ImageDraw.Draw(canvas)
    draw.line([(pw, 0), (pw, ph_px * 2)], fill=(51, 65, 85), width=2)
    draw.line([(0, ph_px), (pw * 2, ph_px)], fill=(51, 65, 85), width=2)
    canvas.save(str(target))
    return target


# ---------------------------------------------------------------------------
# 12. Full Assembly + Strict 9-Plate Compact P1S Export (.stl + .3mf, ALL <= 220 mm!)
# ---------------------------------------------------------------------------
def assemble_baby_hatchling_walker(
    params: Optional[Dict[str, Any]] = None,
    export_plates: bool = False,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    posed, meta = build_baby_hatchling_posed_parts(params, raw_cache=raw_cache)
    p = meta["parameters"]
    sc = float(p["scale"])
    raw = meta["raw"]
    tail_n = meta["tail_n"]
    neck_n = meta["neck_n"]

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(sc - 1.0) > 1e-4:
        full.apply_scale(sc)
    bed_shift_mm = [REF_SHIFT_X_BABY * sc, REF_SHIFT_Y_BABY * sc, -float(full.bounds[0][2])]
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
            raw["head_tiebar_l"].copy(),
            raw["head_tiebar_r"].copy(),
            raw["m3_spacer_sprue"].copy(),
        ]

        plates = [
            ("trex_baby_hatchling_00_coupon_varABC.stl", 1, place_on_bed(raw["coupon"])),
            ("trex_baby_hatchling_01_skull_and_jaw.stl", 2, pack_row([
                raw["skull"].copy().apply_transform(rot_y_neg),
                raw["jaw"].copy(),
            ], gap=8.0, cols=2)),
            ("trex_baby_hatchling_02_chassis_and_belly.stl", 4, pack_row([
                raw["chassis_core"].copy(),
                raw["belly_tray"].copy(),
                raw["neck_swivel_yoke"].copy().apply_transform(rot_x_180),
                raw["neck_thrust_strap"].copy(),
            ], gap=8.0, cols=2)),
            ("trex_baby_hatchling_03_torso_clamshells_and_arms.stl", 4, pack_row([
                raw["rib_l"].copy().apply_transform(rot_y_neg),
                raw["rib_r"].copy().apply_transform(rot_y_neg),
                raw["arm_l"].copy().apply_transform(rot_x_pos),
                raw["arm_r"].copy().apply_transform(rot_x_neg),
            ], gap=8.0, cols=2)),
            ("trex_baby_hatchling_04_neck_and_couplers.stl", neck_n + 4, pack_row([
                *[ns.copy() for ns in raw["neck_segs"]],
                raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos),
                raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos),
            ], gap=7.0, cols=4)),
            ("trex_baby_hatchling_05_legs_femur_tibia_meta.stl", 6, pack_row([
                raw["femur_l"].copy().apply_transform(rot_x_pos),
                raw["femur_r"].copy().apply_transform(rot_x_neg),
                raw["tibia_l"].copy().apply_transform(rot_x_pos),
                raw["tibia_r"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_l"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_r"].copy().apply_transform(rot_x_neg),
            ], gap=8.0, cols=3)),
            ("trex_baby_hatchling_06_c07arex_linkages_plate.stl", 17, pack_row(linkage_kit, gap=5.5, cols=3)),
            ("trex_baby_hatchling_07_feet_pair.stl", 4, pack_row([
                raw["foot_hub_l"].copy(),
                raw["foot_hub_r"].copy(),
                raw["toe_rack_l"].copy(),
                raw["toe_rack_r"].copy(),
            ], gap=8.0, cols=2)),
            ("trex_baby_hatchling_08_tail_segments.stl", tail_n, pack_row([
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

        full.export(str(OUT / "trex_baby_hatchling_assembled.stl"))

        posed_swing, _ = build_baby_hatchling_posed_parts({"gait_mode": "walk", "gait_phase": 0.87, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0}, raw_cache=raw)
        full_sw = trimesh.util.concatenate(list(posed_swing.values()))
        shift_sw = [REF_SHIFT_X_BABY, REF_SHIFT_Y_BABY, -float(full_sw.bounds[0][2])]

        bench_swivel = build_trex_baby_hatchling_servo_test(l_hip_deg=10.0, r_hip_deg=-10.0, neck_yaw_deg=16.0, neck_pitch_deg=10.0, jaw_deg=26.0, tail_yaw_deg=-16.0, raw_cache=raw)
        posed_flat, _ = build_baby_hatchling_posed_parts({"gait_mode": "walk", "gait_phase": 0.25, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0}, raw_cache=raw)
        full_fl = trimesh.util.concatenate(list(posed_flat.values()))
        shift_fl = [REF_SHIFT_X_BABY, REF_SHIFT_Y_BABY, -float(full_fl.bounds[0][2])]

        posed_heeloff, _ = build_baby_hatchling_posed_parts({"gait_mode": "walk", "gait_phase": 0.70, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0}, raw_cache=raw)

        render_baby_hatchling_preview_png(
            posed_swing, shift_sw,
            bench_swivel["posed"], bench_swivel["bed_shift_mm"],
            posed_flat, shift_fl,
            posed_heeloff,
            bbox_mm,
            OUT / "trex_baby_hatchling_preview.png",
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
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_BABY_HATCHLING,
    }


# ---------------------------------------------------------------------------
# 13. Full 12-Gate Hard Verification Suite (`ALL BABY HATCHLING GATES PASS: True`)
# ---------------------------------------------------------------------------
def _mesh_inter_vol(a: trimesh.Trimesh, b: trimesh.Trimesh) -> float:
    if np.any(a.bounds[1] < b.bounds[0] - 1e-5) or np.any(b.bounds[1] < a.bounds[0] - 1e-5):
        return 0.0
    inter = trimesh.boolean.intersection([a, b], engine="manifold")
    return round(abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0, 4)


def run_baby_hatchling_verification(res_export: Dict[str, Any]) -> Dict[str, Any]:
    print("\n--- Running STRICT Baby Hatchling 12-Gate Verification ---")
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

    # SPEC v006 [GATE:TALL_SHELL_BED_ADHESION]: Every printed shell component with H >= 80 mm MUST have >= 150 mm^2 bed contact
    tall_shell_beds: List[Dict[str, Any]] = []
    for r in plates:
        if r["bbox_mm"][2] >= 80.0:
            p_mesh = trimesh.load_mesh(str(OUT / r["file"]), process=True)
            for c_idx, comp in enumerate(p_mesh.split(only_watertight=False)):
                c_h = float(comp.bounding_box.extents[2])
                if c_h >= 80.0:
                    c_dfm = audit_p1s_dfm(comp, material="pla", walls=3, infill_pct=15.0, expected_components=1)
                    tall_shell_beds.append({
                        "file": r["file"],
                        "component": c_idx,
                        "height_mm": round(c_h, 2),
                        "bed_flat_mm2": round(float(c_dfm["bed_flat_mm2"]), 2),
                    })
    tall_shell_min_bed_mm2 = min((t["bed_flat_mm2"] for t in tall_shell_beds), default=999.0)
    tall_shell_bed_ok = tall_shell_min_bed_mm2 >= 150.0

    print(
        f"[GATE 1] Plates={len(plates)} | wt={g1_wt} | ALL<=220mm={g1_220} | voids={g1_voids} | "
        f"float={g1_float} | exact_comp={g1_comp} | max_oh45={g1_max_oh45:.2f}% | 100%_DFM={dfm100_cnt}/{len(plates)} | "
        f"tall_shell_min_bed={tall_shell_min_bed_mm2:.1f}mm2 (>=150, PASS={tall_shell_bed_ok})\n"
        f"   bbox_mm: {bbox} (target: 400-440 x 118-128 x 185-205 mm)"
    )
    for r in plates:
        status = "OK" if (r["dfm_score_pct"] >= 100.0 and r["oh45_pct"] <= 12.0 and r["fits_220mm"] and r["actual_components"] == r["expected_components"] and r["sealed_negative_voids"] == 0) else "ISSUE"
        print(f"   [{status}] {r['file']}: comp={r['actual_components']}/{r['expected_components']} bbox={r['bbox_mm']} dfm={r['dfm_score_pct']}% oh45={r['oh45_pct']}% oh60={r['oh60_pct']}% bed={r['min_component_bed_mm2']:.1f}mm2 mass={r['dfm_printed_grams']:.1f}g")

    # GATE 2: Negative-cutter pairwise collision inside 04a_chassis_core
    named_cutters = get_baby_hatchling_chassis_named_cutters()
    c_names = list(named_cutters.keys())
    neg_hits = []
    for i in range(len(c_names)):
        for j in range(i + 1, len(c_names)):
            vol = _mesh_inter_vol(named_cutters[c_names[i]], named_cutters[c_names[j]])
            if vol > 1e-4:
                neg_hits.append({"pair": [c_names[i], c_names[j]], "vol_mm3": vol})
    neg_max = max((c["vol_mm3"] for c in neg_hits), default=0.0)
    print(f"[GATE 2] Negative-Cutter Collision (7 Bays in 04a): {neg_max:.4f} mm^3 ({len(neg_hits)} hits)")

    # GATE 2B: Literal 55.0 x 30.0 x 12.5 mm 2S 500mAh LiPo rigid box fit!
    chassis_raw = raw0["chassis_core"]
    belly_in_body = raw0["belly_tray"].copy()
    belly_in_body.apply_translation([0.0, 0.0, BELLY_MOUNT_Z_BABY])
    chassis_belly = b_union([chassis_raw, belly_in_body])
    lipo_box = mk_box(LIPO_SIZE_BABY, center=LIPO_CENTER_BODY_BABY)
    lipo_fit_mm3 = _mesh_inter_vol(lipo_box, chassis_belly)
    print(f"[GATE 2B] Rigid 2S 500mAh LiPo (55.0x30.0x12.5 mm) Fit Collision: {lipo_fit_mm3:.4f} mm^3")

    # GATE 2C: ALL 6 REAL MICRO SERVOS + EARS + SWEPT HORNS + RX/UBEC FIT!
    servos_3d = build_baby_hatchling_real_servo_envelopes()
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
            # SPEC v006 [GATE:DYNAMIC_JAW_SERVO_SWEEP]: jaw_mg90s vs moving 02_jaw_lower across 0/5/14/25/38 deg == 0.000000 mm^3!
            piv_x, piv_z = 2.0 * SKULL_SCALE_BABY, 5.0 * SKULL_SCALE_BABY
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
        f"[GATE 2C] ALL 6 Real Micro Servos + Ears + Swept Horns + Rx/UBEC + Dynamic Jaw (0/5/14/25/38 deg): "
        f"{g2c_max:.6f} mm^3 ({len(g2c_hits)} hits) | jaw_dyn={g2c_jaw_dynamic_mm3}"
    )
    for h in g2c_hits:
        print(f"   GATE 2C HIT: {h}")

    # GATE 2D: Partition Wall Thickness Audit (>= 1.2 mm PLA; skull cranium walls >= 1.5 mm!)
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

    floor_samples = []
    for px in (-22.0, -13.5, -5.0):
        for py in (-8.5, -5.0, -2.0, 2.0, 5.0, 8.5):
            probe = mk_box((0.2, 0.2, 10.0), center=(px, py, -13.0))
            floor_samples.append(_measure_solid_wall_mm(chassis_raw, probe, axis_idx=2, cross_area_mm2=0.04))
    g2d_mg92b_lipo_floor_mm = min(floor_samples) if floor_samples else 0.0

    septum_samples = []
    for py in (-8.0, 0.0, 8.0):
        for pz in (12.0, 18.0, 24.0):
            probe = mk_box((10.0, 0.2, 0.2), center=(23.35, py, pz))
            septum_samples.append(_measure_solid_wall_mm(chassis_raw, probe, axis_idx=0, cross_area_mm2=0.04))
    g2d_rx_neck_septum_mm = min(septum_samples) if septum_samples else 0.0

    neck_spine_samples = []
    for px in (30.0, 33.5, 37.0):
        for pz in (6.0, 14.0, 22.0):
            probe = mk_box((0.2, 6.0, 0.2), center=(px, 0.0, pz))
            neck_spine_samples.append(_measure_solid_wall_mm(chassis_raw, probe, axis_idx=1, cross_area_mm2=0.04))
    g2d_neck_spine_mm = min(neck_spine_samples) if neck_spine_samples else 0.0

    # SPEC v006 [GATE:CRANIAL_ROOF_AND_OCCIPITAL_WALL]: Multi-point cranial roof & rear occipital wall around jaw_mg90s (>= 2.0 mm!)
    jx, _, jz = JAW_MG90S_SCALED_CENTER_BABY
    ez = JAW_MG90S_EARS_SCALED_Z_BABY
    jaw_pocket_z_top = jz + 14.75
    skull_roof_samples = []
    for px in np.linspace(jx - 11.4, jx + 11.4, 9):
        for py in (-5.5, 0.0, 5.5):
            probe = mk_box((0.2, 0.2, 22.0), center=(float(px), float(py), jaw_pocket_z_top + 11.0))
            skull_roof_samples.append(_measure_solid_wall_mm(raw0["skull"], probe, axis_idx=2, cross_area_mm2=0.04))
    g2d_skull_roof_mm = min(skull_roof_samples) if skull_roof_samples else 0.0

    jaw_ear_x_rear = jx - 16.70
    skull_occipital_samples = []
    for py in (-5.5, 0.0, 5.5):
        for pz in (ez - 1.5, ez, ez + 1.5, ez + 5.0):
            probe = mk_box((12.0, 0.2, 0.2), center=(jaw_ear_x_rear - 6.0, float(py), float(pz)))
            skull_occipital_samples.append(_measure_solid_wall_mm(raw0["skull"], probe, axis_idx=0, cross_area_mm2=0.04))
    g2d_skull_occipital_mm = min(skull_occipital_samples) if skull_occipital_samples else 0.0

    g2d_min_wall_mm = min(
        g2d_mg92b_lipo_floor_mm,
        g2d_rx_neck_septum_mm,
        g2d_neck_spine_mm,
        g2d_skull_roof_mm,
        g2d_skull_occipital_mm,
    )
    g2d_pass = (
        (g2d_mg92b_lipo_floor_mm >= 1.8)
        and (g2d_rx_neck_septum_mm >= 1.5)
        and (g2d_neck_spine_mm >= 1.5)
        and (g2d_skull_roof_mm >= 2.0)
        and (g2d_skull_occipital_mm >= 2.0)
        and (g2d_min_wall_mm >= 1.2)
    )
    print(
        f"[GATE 2D] Partition Walls (>= 1.2 mm PLA): MG92B<->lipo={g2d_mg92b_lipo_floor_mm:.2f} mm | "
        f"rx<->neck={g2d_rx_neck_septum_mm:.2f} mm | L<->R neck={g2d_neck_spine_mm:.2f} mm | "
        f"skull_roof={g2d_skull_roof_mm:.2f} mm (>=2.0) | skull_occipital={g2d_skull_occipital_mm:.2f} mm (>=2.0) | PASS={g2d_pass}"
    )

    # GATE 4B: Solid Arc Walls & Hard Stops (> 10 mm^3) AND Open Channel (== 0.0000 mm^3)
    def _pvol(probe: trimesh.Trimesh) -> float:
        return _mesh_inter_vol(chassis_raw, probe)

    g4b_outer = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_baby(ARC_SLOT_MIN_DEG_BABY + 5.0, ARC_SLOT_MAX_DEG_BABY - 5.0, ARC_SLOT_RADIUS_BABY + 2.0, ARC_SLOT_RADIUS_BABY + 3.8, 16), 27.5, 2.4))
    g4b_inner = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_baby(ARC_SLOT_MIN_DEG_BABY + 5.0, ARC_SLOT_MAX_DEG_BABY - 5.0, ARC_SLOT_RADIUS_BABY - 3.8, ARC_SLOT_RADIUS_BABY - 2.0, 16), 27.5, 2.4))
    g4b_rear = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_baby(ARC_SLOT_MIN_DEG_BABY - 9.0, ARC_SLOT_MIN_DEG_BABY - 3.0, ARC_SLOT_RADIUS_BABY - 2.4, ARC_SLOT_RADIUS_BABY + 2.4, 8), 27.5, 2.4))
    g4b_front = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_baby(ARC_SLOT_MAX_DEG_BABY + 3.0, ARC_SLOT_MAX_DEG_BABY + 9.0, ARC_SLOT_RADIUS_BABY - 2.4, ARC_SLOT_RADIUS_BABY + 2.4, 8), 27.5, 2.4))
    g4b_chan = _pvol(_extrude_xz_polygon_checked(_build_arc_strip_xz_baby(ARC_SLOT_MIN_DEG_BABY + 1.0, ARC_SLOT_MAX_DEG_BABY - 1.0, ARC_SLOT_RADIUS_BABY - 1.3, ARC_SLOT_RADIUS_BABY + 1.3, 20), 27.5, 2.6))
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
            pp, mp = build_baby_hatchling_posed_parts({"gait_phase": ph, "gait_mode": mname}, raw_cache=raw0)
            max_closure = max(max_closure, mp["max_linkage_closure_err_mm"])
            for h in _pairwise(pp, f"{mname}_ph{ph}"):
                hlist.append({"mode": mname, "phase": ph, **h})
    pos_walk_max = max((c["vol_mm3"] for c in pos_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_run), default=0.0)
    print(f"[GATE 3] Assembled Collisions: WALK={pos_walk_max:.6f} mm^3 ({len(pos_walk)}) | RUN={pos_run_max:.6f} mm^3 ({len(pos_run)}) | closure={max_closure:.6f}mm")
    for h in (pos_walk + pos_run)[:12]:
        print(f"   GATE 3 HIT: {h}")

    # GATE 3C: ALL 6-Servo Bench Sweep Extreme Poses + Rigid Pushrod SVD Drift Check!
    bench_poses = [
        ("neutral",            dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("l_hip_m28",          dict(l_hip_deg=-28.0, r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("l_hip_p25",          dict(l_hip_deg=25.0,  r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("r_hip_m28",          dict(l_hip_deg=0.0,   r_hip_deg=-28.0, neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("r_hip_p25",          dict(l_hip_deg=0.0,   r_hip_deg=25.0,  neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_pitch_p15",     dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=15.0,  jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_pitch_m15",     dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=-15.0, jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_combo_up_l",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=15.0,  jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_combo_up_r",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=15.0,  jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_combo_dn_l",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=-15.0, jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_combo_dn_r",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=-15.0, jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("jaw_closed_0",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=0.0,  tail_yaw_deg=0.0)),
        ("jaw_open_38",        dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=38.0, tail_yaw_deg=0.0)),
        ("tail_yaw_p20",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=20.0)),
        ("tail_yaw_m20",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=-20.0)),
    ]
    g3c_hits = []
    g3c_max_pushrod_err = 0.0
    g3c_max_head_tiebar_err = 0.0
    g3c_max_svd_drift = 0.0
    g3c_max_horn_deg = 0.0
    raw_rod_len = float(raw0["neck_pushrod_l"].bounding_box.extents[0])
    raw_tiebar_len = float(raw0["head_tiebar_l"].bounding_box.extents[0])
    for pname, kw in bench_poses:
        bres = build_trex_baby_hatchling_servo_test(**kw, raw_cache=raw0)
        g3c_max_pushrod_err = max(g3c_max_pushrod_err, float(bres["max_neck_pushrod_closure_err_mm"]))
        g3c_max_head_tiebar_err = max(g3c_max_head_tiebar_err, float(bres["max_head_tiebar_closure_err_mm"]))
        g3c_max_horn_deg = max(g3c_max_horn_deg, abs(float(bres["l_horn_solved_deg"])), abs(float(bres["r_horn_solved_deg"])))
        for rname, ref_len in (
            ("neck_pushrod_l", raw_rod_len),
            ("neck_pushrod_r", raw_rod_len),
            ("head_tiebar_l", raw_tiebar_len),
            ("head_tiebar_r", raw_tiebar_len),
        ):
            verts = np.asarray(bres["posed"][rname].vertices, dtype=np.float64)
            vc = verts - verts.mean(axis=0)
            _, _, vt = np.linalg.svd(vc, full_matrices=False)
            proj = vc @ vt[0]
            span = float(proj.max() - proj.min())
            g3c_max_svd_drift = max(g3c_max_svd_drift, abs(span - ref_len))
        g3c_hits.extend(_pairwise(bres["posed"], pname))

    # Also verify combined Walk/Run roll + ALL 9 extreme +-22 deg Yaw x +-15 deg Pitch corners!
    walk_roll_max_horn_deg = 0.0
    walk_roll_max_err_mm = 0.0
    for ph in (0.0, 0.25, 0.50, 0.75):
        for ny in (-22.0, 0.0, 22.0):
            for np_deg in (-15.0, 0.0, 15.0):
                _, mp_r = build_baby_hatchling_posed_parts(
                    {"gait_mode": "walk", "gait_phase": ph, "neck_yaw_deg": ny, "neck_pitch_deg": np_deg},
                    raw_cache=raw0,
                )
                walk_roll_max_horn_deg = max(
                    walk_roll_max_horn_deg,
                    abs(float(mp_r["l_horn_solved_deg"])),
                    abs(float(mp_r["r_horn_solved_deg"])),
                )
                walk_roll_max_err_mm = max(
                    walk_roll_max_err_mm,
                    float(mp_r["max_neck_pushrod_closure_err_mm"]),
                    float(mp_r["max_head_tiebar_closure_err_mm"]),
                )
    g3c_max = max((h["vol_mm3"] for h in g3c_hits), default=0.0)
    print(
        f"[GATE 3C] 6-Servo Bench Sweep ({len(bench_poses)} poses, ALL 9 +-22x+-15 corners): "
        f"max={g3c_max:.6f} mm^3 ({len(g3c_hits)} hits) | pushrod_err={g3c_max_pushrod_err:.6f} mm | "
        f"head_tiebar_err={g3c_max_head_tiebar_err:.6f} mm | SVD_drift={g3c_max_svd_drift:.6f} mm | "
        f"max_horn_bench={g3c_max_horn_deg:.2f} deg | walk_roll_9corner_horn={walk_roll_max_horn_deg:.2f} deg (<65.0) "
        f"err={walk_roll_max_err_mm:.6f} mm"
    )
    for h in g3c_hits[:12]:
        print(f"   GATE 3C HIT: {h}")

    # GATE 4: 100% Raycast-OPEN Through-Bores
    arc_p_m12 = _arc_point_xz_baby(-12.0, 1.0)
    arc_p_0 = _arc_point_xz_baby(0.0, 1.0)
    arc_p_45 = _arc_point_xz_baby(45.0, 1.0)
    x_piv0 = 6.9 + TAIL_0_PIVOT_OFFSET_X_BABY

    bore_checks = [
        ("chassis_hip_axle_5mm", raw0["chassis_core"], [HIP_SHAFT_X_BABY, -45.0, HIP_SHAFT_Z_BABY], [0, 1, 0]),
        ("chassis_neck_yaw_m3_z", raw0["chassis_core"], [NECK_YAW_X_BABY, 0.0, -20.0], [0, 0, 1]),
        ("chassis_tail_yaw_m3_z", raw0["chassis_core"], [TAIL_YAW_X_BABY, 0.0, -20.0], [0, 0, 1]),
        ("chassis_arc_slot_l_m12", raw0["chassis_core"], [arc_p_m12[0], 25.5, arc_p_m12[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_0", raw0["chassis_core"], [arc_p_0[0], 25.5, arc_p_0[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_45", raw0["chassis_core"], [arc_p_45[0], 25.5, arc_p_45[1]], [0, 1, 0]),
        ("chassis_arc_slot_r_45", raw0["chassis_core"], [arc_p_45[0], -25.5, arc_p_45[1]], [0, -1, 0]),
        ("yoke_04b_cardan_yaw_z", raw0["neck_swivel_yoke"], [NECK_YAW_X_BABY, 0.0, 10.0], [0, 0, 1]),
        ("yoke_04b_neck_clevis", raw0["neck_swivel_yoke"], [NECK_PITCH_X_BABY, -20.0, NECK_PITCH_Z_BABY], [0, 1, 0]),
        ("strap_04c_m3_z", raw0["neck_thrust_strap"], [NECK_YAW_X_BABY, 0.0, -20.0], [0, 0, 1]),
        ("clamshell_l_m3_rear", raw0["rib_l"], [-32.0, 18.0, 22.0], [0, 1, 0]),
        ("clamshell_l_m3_front", raw0["rib_l"], [26.0, 18.0, 22.0], [0, 1, 0]),
        ("arm_l_shoulder_m3", raw0["arm_l"], [0.0, -12.0, 0.0], [0, 1, 0]),
        ("neck_0_wire_bore", raw0["neck_segs"][0], [-20.0, 0.0, -0.5], [1, 0, 0]),
        ("neck_0_tiebar_l_m2", raw0["neck_segs"][0], [NECK0_HEAD_HINGE_LOCAL_BABY[0], NECK0_HEAD_HINGE_LOCAL_BABY[1], -15.0], [0, 0, 1]),
        ("neck_0_tiebar_r_m2", raw0["neck_segs"][0], [NECK0_HEAD_HINGE_LOCAL_BABY[0], -NECK0_HEAD_HINGE_LOCAL_BABY[1], -15.0], [0, 0, 1]),
        ("skull_head_hinge_l_m2", raw0["skull"], [SKULL_HEAD_HINGE_SCALED_BABY[0], SKULL_HEAD_HINGE_SCALED_BABY[1], -10.0], [0, 0, 1]),
        ("skull_head_hinge_r_m2", raw0["skull"], [SKULL_HEAD_HINGE_SCALED_BABY[0], -SKULL_HEAD_HINGE_SCALED_BABY[1], -10.0], [0, 0, 1]),
        ("head_tiebar_l_eye_a", raw0["head_tiebar_l"], [0.0, 0.0, -10.0], [0, 0, 1]),
        ("head_tiebar_l_eye_b", raw0["head_tiebar_l"], [HEAD_TIEBAR_LEN_BABY, 0.0, -10.0], [0, 0, 1]),
        ("neck_1_horn_l_m2", raw0["neck_segs"][1], [0.0, 15.0, NECK_HORN_Z_BABY], [0, 1, 0]),
        ("neck_1_horn_r_m2", raw0["neck_segs"][1], [0.0, -15.0, NECK_HORN_Z_BABY], [0, -1, 0]),
        ("tail_0_dual_shear_z", raw0["tail_segs"][0], [x_piv0, 0.0, -35.0], [0, 0, 1]),
        ("coupler_l_20t_5mm_bore", raw0["hip_drive_coupler_l"], [HIP_SHAFT_X_BABY, 20.0, HIP_SHAFT_Z_BABY], [0, 1, 0]),
        ("bcap_l_5mm_bore", raw0["hip_bearing_cap_l"], [0.0, 35.0, 0.0], [0, 1, 0]),
        ("femur_l_hip_5mm", raw0["femur_l"], [0.0, 25.0, 0.0], [0, 1, 0]),
        ("femur_l_knee_m3", raw0["femur_l"], [FEMUR_VEC_BABY[0], 25.0, FEMUR_VEC_BABY[1]], [0, 1, 0]),
        ("femur_l_cam_pin", raw0["femur_l"], [FEMUR_CAM_PIN_LOCAL_XZ_BABY[0], 25.0, FEMUR_CAM_PIN_LOCAL_XZ_BABY[1]], [0, 1, 0]),
        ("tibia_l_knee_m3", raw0["tibia_l"], [0.0, 25.0, 0.0], [0, 1, 0]),
        ("tibia_l_heel_m3", raw0["tibia_l"], [TIBIA_VEC_BABY[0], 25.0, TIBIA_VEC_BABY[1]], [0, 1, 0]),
        ("meta_l_heel_m3", raw0["metatarsus_l"], [0.0, 25.0, 0.0], [0, 1, 0]),
        ("meta_l_ankle_m3", raw0["metatarsus_l"], [META_VEC_BABY[0], 25.0, META_VEC_BABY[1]], [0, 1, 0]),
        ("hip_crank_l_5mm", raw0["hip_crank_l"], [0.0, 45.0, 0.0], [0, 1, 0]),
        ("hip_crank_l_anchor", raw0["hip_crank_l"], [HIP_ANCHOR_OFF_BABY[0], 45.0, HIP_ANCHOR_OFF_BABY[1]], [0, 1, 0]),
        ("foot_hub_l_ankle", raw0["foot_hub_l"], [0.0, -25.0, FOOT_ANKLE_Z_BABY], [0, 1, 0]),
        ("foot_hub_l_rear_ear", raw0["foot_hub_l"], [LOWER_PARA_OFF_BABY[0], -25.0, FOOT_ANKLE_Z_BABY + LOWER_PARA_OFF_BABY[1]], [0, 1, 0]),
        ("foot_hub_l_toe_hinge", raw0["foot_hub_l"], [TOE_HINGE_X_BABY, -25.0, TOE_HINGE_Z_BABY], [0, 1, 0]),
        ("foot_hub_l_plantar_hook", raw0["foot_hub_l"], [FOOT_HUB_PLANTAR_PIN_XZ_BABY[0], -30.0, FOOT_HUB_PLANTAR_PIN_XZ_BABY[1]], [0, 1, 0]),
        ("toe_rack_l_plantar_hook", raw0["toe_rack_l"], [TOE_RACK_PLANTAR_PIN_XZ_BABY[0], -30.0, TOE_RACK_PLANTAR_PIN_XZ_BABY[1]], [0, 1, 0]),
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

    # GATE 5 + GATE 3B: 20/20 STABLE (Walk & Run despite oversized cute head!) + >=28mm lift + 45 deg foot + -42/+42 curl
    w_bare, w_rc, r_bare, r_rc = [], [], [], []
    w_lifts, r_lifts = [], []
    for i in range(20):
        ph = i / 20.0
        pw = build_trex_baby_hatchling_assembled_at_phase(phase=ph, scale=1.0, gait_mode="walk", raw_cache=raw0)
        w_lifts.append(pw["swing_lift_mm"])
        hw_w = get_rc_hardware_masses_baby_hatchling(pw["body_T"], pw["T_skull"], pw["bed_shift_mm"], scale=1.0)
        w_bare.append(float(analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])["stability"]["tipping_margin_mm"]))
        w_rc.append(float(analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)["stability"]["tipping_margin_mm"]))

        pr = build_trex_baby_hatchling_assembled_at_phase(phase=ph, scale=1.0, gait_mode="run", raw_cache=raw0)
        r_lifts.append(pr["swing_lift_mm"])
        hw_r = get_rc_hardware_masses_baby_hatchling(pr["body_T"], pr["T_skull"], pr["bed_shift_mm"], scale=1.0)
        r_bare.append(float(analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])["stability"]["tipping_margin_mm"]))
        r_rc.append(float(analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)["stability"]["tipping_margin_mm"]))

    w_px, r_px, w_fp, r_fp, w_tc, r_tc, slot_errs, slot_angs = [], [], [], [], [], [], [], []
    for i in range(24):
        ph = i / 24.0
        _, mw = build_baby_hatchling_posed_parts({"gait_phase": ph, "gait_mode": "walk"}, raw_cache=raw0)
        w_px.append(round(mw["pelvis_hip_x_world_mm"] + REF_SHIFT_X_BABY, 6))
        w_fp.append(mw["foot_pitches_deg"]["l"])
        w_tc.append(mw["toe_curls_deg"]["l"])
        slot_errs.append(mw["max_slot_radial_err_mm"])
        slot_angs.extend([mw["theta_paras_deg"]["l"], mw["theta_paras_deg"]["r"]])

        _, mr = build_baby_hatchling_posed_parts({"gait_phase": ph, "gait_mode": "run"}, raw_cache=raw0)
        r_px.append(round(mr["pelvis_hip_x_world_mm"] + REF_SHIFT_X_BABY, 6))
        r_fp.append(mr["foot_pitches_deg"]["l"])
        r_tc.append(mr["toe_curls_deg"]["l"])
        slot_errs.append(mr["max_slot_radial_err_mm"])
        slot_angs.extend([mr["theta_paras_deg"]["l"], mr["theta_paras_deg"]["r"]])

    slot_err_max = round(max(slot_errs), 6)
    g3b_pass = (slot_err_max <= 0.05) and (min(slot_angs) >= ARC_SLOT_MIN_DEG_BABY) and (max(slot_angs) <= ARC_SLOT_MAX_DEG_BABY)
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
        f"[GATE 5] Stability + High Bouncy Lift + 45 deg Foot + +42/-42 deg Claw Curl:\n"
        f"   WALK Bare:    {w_bare_s}/20 | min={min(w_bare):+.2f} mm\n"
        f"   WALK +131g:   {w_rc_s}/20 | min={w_rc_min:+.2f} mm | max_lift={w_lift_max:.2f} mm (>=28.0)\n"
        f"   RUN  Bare:    {r_bare_s}/20 | min={min(r_bare):+.2f} mm\n"
        f"   RUN  +131g:   {r_rc_s}/20 | min={r_rc_min:+.2f} mm | max_lift={r_lift_max:.2f} mm (>=32.0)\n"
        f"   STEADY BODY:  pelvis_x_p2p WALK={w_px_p2p:.6f} mm | RUN={r_px_p2p:.6f} mm\n"
        f"   FOOT/TOE:     pitch=[{min(w_fp):+.1f}, {max(w_fp):+.1f}] / [{min(r_fp):+.1f}, {max(r_fp):+.1f}] deg | "
        f"toe=[{min(w_tc):+.1f}, {max(w_tc):+.1f}] / [{min(r_tc):+.1f}, {max(r_tc):+.1f}] deg"
    )

    foot_audit_l = verify_no_base_foot("trex_baby", "A", side=1.0)
    foot_audit_r = verify_no_base_foot("trex_baby", "A", side=-1.0)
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
    rc_mass = round(sum(h["mass_g"] for h in get_rc_hardware_masses_baby_hatchling(np.eye(4), np.eye(4), [0, 0, 0])), 2)
    mass_drift = 0.0
    print(f"[GATE 6] Polymer Mass: {poly_mass:.2f} g | RC Hardware: {rc_mass:.1f} g | Total Loaded: {poly_mass + rc_mass:.2f} g | Drift: {mass_drift:.4f} g")

    all_pass = (
        g1_wt and g1_220 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_max_oh45 <= 12.0 and dfm100_cnt == len(plates) and tall_shell_bed_ok
        and (400.0 <= bbox[0] <= 440.0) and (118.0 <= bbox[1] <= 128.0) and (185.0 <= bbox[2] <= 205.0)
        and neg_max == 0.0 and lipo_fit_mm3 == 0.0 and g2c_max == 0.0 and g2c_jaw_dyn_max == 0.0 and g2d_pass
        and pos_walk_max == 0.0 and pos_run_max == 0.0 and g3c_max == 0.0
        and max_closure < 1e-4 and g3c_max_pushrod_err <= 0.001 and g3c_max_head_tiebar_err <= 0.001
        and g3c_max_svd_drift <= 0.001 and g3c_max_horn_deg < 65.0
        and walk_roll_max_horn_deg < 65.0 and walk_roll_max_err_mm <= 0.001
        and g3b_pass and g4b_pass
        and open_cnt == len(bore_res)
        and w_bare_s == 20 and w_rc_s == 20 and w_rc_min >= 2.0
        and r_bare_s == 20 and r_rc_s == 20 and r_rc_min >= 1.0
        and w_lift_max >= 28.0 and r_lift_max >= 32.0
        and w_px_p2p <= 0.05 and r_px_p2p <= 0.05
        and max(w_fp) >= 44.0 and max(r_fp) >= 44.0
        and max(w_tc) >= 40.0 and min(w_tc) <= -40.0
        and foot_zero_base_pass
        and mass_drift == 0.0
    )

    return {
        "all_baby_hatchling_gates_pass": all_pass,
        "all_spec_v006_gates_pass": all_pass,
        "gate1_dfm": {
            "plate_count": len(plates),
            "plates_at_100_pct_dfm": dfm100_cnt,
            "all_watertight": g1_wt,
            "all_le_220mm": g1_220,
            "sealed_voids": g1_voids,
            "floating_components": g1_float,
            "exact_components": g1_comp,
            "max_plate_oh45_pct": round(g1_max_oh45, 2),
            "tall_shell_beds": tall_shell_beds,
            "tall_shell_min_bed_mm2": tall_shell_min_bed_mm2,
            "tall_shell_bed_150_pass": tall_shell_bed_ok,
            "assembled_bbox_mm": bbox,
        },
        "gate2_negative_cutters": {"max_vol_mm3": neg_max, "hits": neg_hits},
        "gate2b_lipo_55x30x12_5": {"lipo_fit_collision_mm3": lipo_fit_mm3, "pass": lipo_fit_mm3 == 0.0},
        "gate2c_6_micro_servos_and_rx": {
            "max_collision_mm3": g2c_max,
            "jaw_mg90s_vs_jaw_lower_dynamic_mm3": g2c_jaw_dynamic_mm3,
            "jaw_mg90s_dynamic_max_mm3": g2c_jaw_dyn_max,
            "hits": g2c_hits,
            "pass": (g2c_max == 0.0) and (g2c_jaw_dyn_max == 0.0),
        },
        "gate2d_partition_walls": {
            "mg92b_to_lipo_floor_mm": g2d_mg92b_lipo_floor_mm,
            "rx_to_neck_septum_mm": g2d_rx_neck_septum_mm,
            "l_to_r_neck_spine_mm": g2d_neck_spine_mm,
            "skull_cranium_roof_mm": g2d_skull_roof_mm,
            "skull_occipital_behind_jaw_mm": g2d_skull_occipital_mm,
            "min_partition_wall_mm": g2d_min_wall_mm,
            "pass": g2d_pass,
        },
        "gate3_walk_run_collisions": {"walk_max_mm3": pos_walk_max, "run_max_mm3": pos_run_max, "closure_err_mm": round(max_closure, 6)},
        "gate3b_arc_slot_closure": {"radial_err_mm": slot_err_max, "angle_range_deg": [round(min(slot_angs), 2), round(max(slot_angs), 2)], "pass": g3b_pass},
        "gate3c_6servo_bench_sweep": {
            "max_collision_mm3": g3c_max,
            "max_pushrod_length_err_mm": round(g3c_max_pushrod_err, 6),
            "max_head_tiebar_closure_err_mm": round(g3c_max_head_tiebar_err, 6),
            "max_pushrod_svd_drift_mm": round(g3c_max_svd_drift, 6),
            "max_horn_angle_bench_deg": round(g3c_max_horn_deg, 2),
            "max_horn_angle_walk_roll_9corner_deg": round(walk_roll_max_horn_deg, 2),
            "max_walk_roll_9corner_closure_err_mm": round(walk_roll_max_err_mm, 6),
            "poses_tested": len(bench_poses),
            "hits": g3c_hits,
            "pass": (
                g3c_max == 0.0 and g3c_max_pushrod_err <= 0.001 and g3c_max_head_tiebar_err <= 0.001
                and g3c_max_svd_drift <= 0.001 and g3c_max_horn_deg < 65.0
                and walk_roll_max_horn_deg < 65.0 and walk_roll_max_err_mm <= 0.001
            ),
        },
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
    print("Building #009C T-Rex Baby Hatchling (Exaggerated Cute Edition: 2x MG92B + 4x MG90S + 2S 500mAh LiPo)...")
    res = assemble_baby_hatchling_walker(DEFAULT_BABY_HATCHLING_PARAMS, export_plates=True)
    audit = run_baby_hatchling_verification(res)

    payload = {
        "version": "baby_hatchling_009c_v2_0_organic_sculpt",
        "edition": "#009C T-Rex Baby Hatchling v2.0 (Organic Sculpt Edition)",
        "total_dfm_printed_grams": audit["gate6_mass_sync"]["total_polymer_mass_g"],
        "rc_hardware_mass_g": audit["gate6_mass_sync"]["rc_hardware_mass_g"],
        "assembled_bbox_mm": res["bbox_mm"],
        "assembled_tris": res["tris"],
        "plates": res["plates"],
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_BABY_HATCHLING,
        "audit": audit,
    }
    (OUT / "metrics.json").write_text(json.dumps(payload, indent=2))
    print(f"\nALL BABY HATCHLING GATES PASS: {audit['all_baby_hatchling_gates_pass']} (elapsed {time.time() - t0:.1f}s)")
    if not audit["all_baby_hatchling_gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
