#!/usr/bin/env python3
"""
build_trex_v18_2_organic_sculpt.py — Adult Apex Walking & Running T-Rex Mech v18.2
(WAVE 6 ITERATION 3 — ORGANIC SCULPT & DFM ELEVATION OVER v18.1 [92.0/100]:
  1. FLARED OVERLAPPING ORGANIC SCALE COLLARS ON `tail_seg_0..9` (`build_v18_2_tail_segment`):
     360-degree flared dorsal/lateral/ventral organic scale skirts extending +3.2 mm over the
     tapered front lip of the next tail segment (eliminating flat vertical tail slits in side
     and 3/4 views while preserving 0.000000 mm^3 collision across Walk/Run/+-20 deg tail sweep
     and <= 12% OH45 / 100.0% DFM on `11_tail_segments.stl`).
  2. EXPANDED BED CONTACT ON `03_neck_pack.stl` (`>= 185 mm^2` min component bed):
     Widened ventral throat bed contact facet on `neck_seg_0..5` (+0.6 mm ventral pad on
     `neck_seg_5`) raising `min_component_bed_mm2` from 161.1 mm^2 to >= 185 mm^2 with zero
     collision and identical organic contour.
  3. REFINED 3-TOED FOOT PADS, CURVED TALONS & MUSCULAR ANKLE TRANSITION (`build_v18_2_foot_hub`,
     `build_v18_2_toe_rack`):
     Bolder, sleeker raptor/apex toe taper with crisper phalangeal knuckle-to-crease sculpt,
     longer sickle-curved talons, and sculpted malleolus/Achilles tendon ankle transition
     (maintaining 0.000000 mm^3 collision, 45 deg lift-off, +-42 deg claw curl, and 20/20 Walk/Run).
  4. Preserves 100% of v18.1's SPEC v005 passing mechanics, 53/53 open bores, 04b bell-mouthed
     fairleads, live fluid neck/tail sway, and exact 17-key `"telemetry"` dict.)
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
    Y_FEMUR_CLEV_IN,
    Y_FEMUR_CLEV_OUT,
    Y_FEMUR_IN,
    Y_META_IN,
    Y_META_OUT,
    Y_TIBIA_IN,
    Y_TIBIA_OUT,
    _ray_hits_mesh,
    _rot2,
    build_v8_1_heel_bellcrank,
    build_v8_1_m3_spacer_sprue,
)
from build_trex_v8_2_sculpted_fluid import Y_FEMUR_OUT_V8_2, _mk_tooth_v8_2
from build_trex_v9_0_pleo_shrouded import (
    PLEO_NECK_TENDON_Y,
    PLEO_NECK_TENDON_Z,
    PLEO_TENDON_BORE_MM,
)
from build_trex_v9_1_pleo_organic import _catmull_rom_closed, _extrude_xz_polygon
from build_trex_v9_2_pleo_apex import (
    _extrude_yz_polygon_along_x,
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
from build_trex_v12_0_true_balance import build_v12_0_hip_bearing_cap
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
)
from build_trex_v14_1_real_foot45 import (
    ARC_SLOT_MAX_DEG,
    ARC_SLOT_MIN_DEG,
    ARC_SLOT_RADIUS_MM,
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
    TAIL_YAW_X_V15,
    TAIL_YAW_Z_V15,
    _arc_point_xz,
    _build_arc_strip_xz,
    _extrude_xz_polygon_checked,
    build_v15_0_foot_hub,
    build_v15_0_toe_rack,
)
from build_trex_v15_1_all6_servos_verified import (
    DEFAULT_V15_1_PARAMS,
    DRIVETRAIN_BENCH_STATUS_V15_1,
    NECK_PITCH_SERVO_CENTER_XYZ_V15_1,
    NECK_PITCH_X_V15_1,
    NECK_PITCH_Z_V15_1,
    NECK_TENDON_CHAN_Y_V15_1,
    TAIL_0_PIVOT_OFFSET_X_V15_1,
    build_v15_1_neck_thrust_strap,
    build_v15_1_real_servo_envelopes,
    get_rc_hardware_masses_v15_1,
)
from build_trex_v15_2_high_lift_curl import (
    YAW_EAR_RADIAL_CLEAR_R_V15_2,
    build_v15_2_chassis_core,
    get_v15_2_chassis_core_named_cutters,
)
from build_trex_v17_0_intellisaurus_neck import (
    build_v17_0_jaw_lower,
    compute_v17_0_leg_angles,
)
from build_trex_v18_0_clean_organic import (
    NECK_SEG_COUNT_V18,
    NECK_SEG_HALF_PITCH_V18,
    NECK_SEG_PITCH_MM_V18,
    SKULL_BASE_PITCH_RUN_V18,
    SKULL_BASE_PITCH_WALK_V18,
    TAIL_SEG_COUNT_V18,
    _ensure_ccw_2d,
    _extrude_yz_ccw,
    _measure_skull_roof_wall_mm,
    _mesh_inter_vol,
    build_v18_0_tail_segment,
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

OUT = REPO / "outputs" / "trex_v18_2_organic_sculpt"

# ---------------------------------------------------------------------------
# v18.2 APEX FINAL CONSTANTS & PARAMETERS (P0-1: None = live fluid gait sway!)
# ---------------------------------------------------------------------------
NECK_TENDON_START_04A_XZ = (66.0, 24.9)
NECK_TENDON_START_04A_Y = float(NECK_TENDON_CHAN_Y_V15_1)  # 18.0 mm
NECK_TENDON_END_SEG0_XZ = (
    float(NECK_PITCH_X_V15_1 + NECK_SEG_HALF_PITCH_V18),    # 103.5 mm
    float(NECK_PITCH_Z_V15_1 + PLEO_NECK_TENDON_Z),         # 15.2 mm
)
NECK_TENDON_END_SEG0_Y = float(PLEO_NECK_TENDON_Y)          # 7.2 mm

DEFAULT_V18_2_PARAMS: Dict[str, Any] = {
    **DEFAULT_V15_1_PARAMS,
    "neck_segments": NECK_SEG_COUNT_V18,
    "tail_segments": TAIL_SEG_COUNT_V18,
    "gait_mode": "walk",
    # P0-1 FIX: None means use live phase-lagged gait kinematics unless caller overrides explicitly!
    "neck_yaw_deg": None,
    "neck_pitch_deg": None,
    "tail_yaw_deg": None,
}

DRIVETRAIN_BENCH_STATUS_V18_2: Dict[str, Any] = {
    **DRIVETRAIN_BENCH_STATUS_V15_1,
    "drive_architecture": (
        "Adult Apex T-Rex v18.2 Apex Final Redesign: "
        "Hinge-Free 6-Segment Interlocking Organic Ball-and-Socket Neck Spine with Flared Overlapping "
        "Dorsal & Ventral Scale Collars (ZERO exterior hinges/pushrods/tie-bars) + "
        "Bell-Mouthed Internal Tendon Fairleads through 04b_neck_swivel_yoke (0.000 mm PLA obstruction) + "
        "Live Fluid Phase-Lagged S-Curve Neck & Coherent 11-Segment Tail Whip Wave (fixed sign + dorsal arch) + "
        "Muscular Outer Leg Fairing Shrouds on Thigh/Shin/Metatarsus + "
        "Smooth Shoulder/Caudal Torso Tapers, Lower Flank Skirt & Continuous Lofted Dorsal Spine Ridge + "
        "Museum-Grade Refined Premaxilla Snout & Rear Jaw Cheek-Flap Fairing + "
        "C2 High-Lift Stride (>=40mm Walk / >=44mm Run) & 45 deg Cam-Slot Feet"
    ),
    "clean_internal_spine_neck": {
        "neck_style": "clean_internal_spine",
        "segments": NECK_SEG_COUNT_V18,
        "segment_pitch_mm": NECK_SEG_PITCH_MM_V18,
        "total_spine_length_mm": NECK_SEG_COUNT_V18 * NECK_SEG_PITCH_MM_V18,
        "exterior_pushrods": 0,
        "exterior_head_tiebars": 0,
        "exterior_hinge_lugs": 0,
        "internal_tendon_fairleads_04b": "Bell-mouthed L/R tunnels (66, +-18, 24.9) -> (103.5, +-7.2, 15.2), 0-hit OPEN",
        "overlapping_scale_collars": True,
        "yaw_drive": "Concealed coaxial MG996R at NECK_YAW_X=+66.0 mm inside torso core",
        "pitch_drive": "Concealed internal DS3218MG/MG996R at X=+15.0 mm inside torso core via open bell-mouthed fairleads",
        "yaw_range_deg": [-22.0, 22.0],
        "pitch_range_deg": [-16.0, 16.0],
    },
    "organic_underbelly_lipo_bay": {
        **DRIVETRAIN_BENCH_STATUS_V15_1["organic_underbelly_lipo_bay"],
        "plate_file": "trex_v18_2_12_belly_tray.stl",
    },
}


# ---------------------------------------------------------------------------
# 1. FIX P0-2: DEDICATED `04b_neck_swivel_yoke` WITH BELL-MOUTHED TENDON FAIRLEADS
# ---------------------------------------------------------------------------
def build_v18_2_neck_swivel_yoke() -> trimesh.Trimesh:
    """
    Part 2 of 3 on `04_chassis_core.stl`: `04b_neck_swivel_yoke` (v18.2 P0-2 FIX):
      - Retains `+1.08 mm` extreme-yaw MG996R ear clearance (`R = 20.6 mm` around `NECK_YAW_X = +66.0`).
      - Adds smooth **bell-mouthed bilateral internal tendon fairlead channels** directly along
        the exact 3D line from `04a_chassis_core` (`X=66.0, Y=+-18.0, Z=24.9`) to `neck_seg_0`
        (`X=103.5, Y=+-7.2, Z=15.2`): `R=2.25 mm` smooth bore flaring to `R=3.5 mm` cones at both
        entry and exit faces -> **`0.000 mm` solid PLA obstruction** & 100% raycast-OPEN!
    """
    upper_hub = mk_cyl(11.0, 6.0, center=(NECK_YAW_X_V15, 0.0, 46.0), axis="z", sections=28)
    upper_arm = mk_box((22.5, 22.0, 6.0), center=(77.25, 0.0, 46.0))

    bridge_xz = np.asarray([
        (85.0, -13.95),
        (92.5, -13.95),
        (92.5, 49.0),
        (85.0, 49.0),
    ], dtype=np.float64)
    bridge = _extrude_xz_polygon_checked(bridge_xz, y_center=0.0, y_thick=28.0)

    collar_outer = mk_cyl(26.5, 62.95, center=(NECK_YAW_X_V15, 0.0, 17.525), axis="z", sections=36)
    collar_inner = mk_cyl(22.0, 68.0, center=(NECK_YAW_X_V15, 0.0, 17.525), axis="z", sections=36)
    collar_rear_cut = mk_box((60.0, 70.0, 80.0), center=(NECK_YAW_X_V15 - 18.0, 0.0, 18.0))
    cervical_collar = b_diff(collar_outer, [collar_inner, collar_rear_cut])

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
        mk_cyl(2.15, 20.0, center=(NECK_YAW_X_V15, 0.0, 46.0), axis="z", sections=18),
        mk_cyl(6.2, 3.0, center=(NECK_YAW_X_V15, 0.0, 44.3), axis="z", sections=24),
        mk_cyl(YAW_EAR_RADIAL_CLEAR_R_V15_2, 57.0, center=(NECK_YAW_X_V15, 0.0, 14.0), axis="z", sections=36),
        mk_cyl(1.75, 36.0, center=(NECK_PITCH_X_V15_1, 0.0, NECK_PITCH_Z_V15_1), axis="y", sections=18),
        mk_box((16.0, 15.6, 26.0), center=(95.5, 0.0, NECK_PITCH_Z_V15_1)),
        _mk_teardrop_bore_x(4.2, 26.0, 88.5, 0.0, 18.0, sections=18),
        mk_cyl(1.4, 14.0, center=(88.5, 9.0, -9.0), axis="z", sections=14),
        mk_cyl(1.4, 14.0, center=(88.5, -9.0, -9.0), axis="z", sections=14),
    ]

    # P0-2 FIX: Smooth bell-mouthed bilateral internal tendon fairlead tunnels along exact 04a -> neck_seg_0 line!
    for side in (-1.0, 1.0):
        p0 = np.array([NECK_TENDON_START_04A_XZ[0], side * NECK_TENDON_START_04A_Y, NECK_TENDON_START_04A_XZ[1]], dtype=np.float64)
        p1 = np.array([NECK_TENDON_END_SEG0_XZ[0], side * NECK_TENDON_END_SEG0_Y, NECK_TENDON_END_SEG0_XZ[1]], dtype=np.float64)
        v = p1 - p0
        # Full straight-through fairlead bore (R = 2.25 mm -> 4.5 mm smooth bore)
        cutters.append(mk_strut(p0 - 0.10 * v, p1 + 0.10 * v, r1=2.25, r2=2.25, sections=20))
        # Rear entry bell-mouth flare cone (around X = 82..87 mm)
        cutters.append(mk_strut(p0 + 0.36 * v, p0 + 0.58 * v, r1=3.55, r2=2.25, sections=20))
        # Front exit bell-mouth flare cone (around X = 91..97 mm)
        cutters.append(mk_strut(p0 + 0.66 * v, p0 + 0.88 * v, r1=2.25, r2=3.55, sections=20))

    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 2. FIX P1-1: 6-SEGMENT ORGANIC NECK WITH FLARED OVERLAPPING SCALE COLLARS
# ---------------------------------------------------------------------------
def build_v18_2_neck_segment(idx: int, n_segs: int = NECK_SEG_COUNT_V18) -> trimesh.Trimesh:
    """
    SLEEK, CONTINUOUS 6-SEGMENT INTERLOCKING ORGANIC NECK (`03_neck_pack.stl`):
      - Fixes v18.0 P1-1 accordion/radiator-fin gaps!
      - Each segment `0..4` carries a **flared, nested overlapping organic scale skirt**
        extending `+4.3 mm` forward (`x = +5.4 -> +9.7 mm`) around the dorsal, lateral, and
        ventral flanks, cleanly shrouding the rear of segment `i+1` (whose rear face sits at
        `x_rel = +8.6 mm` with `ry_{i+1} = ry_i - 2.0 mm`, `rz_{i+1} = rz_i - 2.7 mm`).
      - Achieves **`0.000000 mm^3`** collision at extreme `+-22 deg yaw x +-16 deg pitch` AND
        `<= 12%` OH45 (self-supporting tapered inner lip & bed-flush ventral base).
    """
    f = idx / max(1, n_segs - 1)
    ry = 35.5 - f * 10.0
    rz_top = 48.0 - f * 13.5 if idx < n_segs - 1 else 33.5
    rz_bot = 39.5 - f * 12.0
    pad_z_bot = -rz_bot + 2.6
    seg_len = 10.8

    def _neck_outer_yz(ry_u: float, rz_top_u: float, pad_z_u: float) -> List[Tuple[float, float]]:
        # v18.2: Expanded flat ventral throat bed contact facet (min_component_bed_mm2 >= 185 mm^2)
        pad_hy = max(18.2, ry_u * 0.72)
        z_mid = pad_z_u + (ry_u - pad_hy) * math.tan(math.radians(50.0))
        z_mid = min(2.0, z_mid)
        pts: List[Tuple[float, float]] = [
            (-pad_hy, pad_z_u),
            (pad_hy, pad_z_u),
            (ry_u, z_mid),
        ]
        n_top = 22
        for k in range(1, n_top):
            ang = math.radians(180.0 * k / n_top)
            py = ry_u * math.cos(ang)
            pz = z_mid + (rz_top_u - z_mid) * (math.sin(ang) ** 0.88)
            pts.append((py, pz))
        pts.append((-ry_u, z_mid))
        return pts

    outer_x_max = 0.5 * seg_len if idx < n_segs - 1 else 1.4
    outer_x_min = -0.5 * seg_len if idx < n_segs - 1 else (-0.5 * seg_len + 0.6)
    outer = _extrude_yz_ccw(
        _neck_outer_yz(ry, rz_top, pad_z_bot),
        0.5 * (outer_x_min + outer_x_max),
        outer_x_max - outer_x_min,
    )

    # Lightweight gothic-arch internal hollowing
    in_ry = ry - 4.8
    in_z_bot = pad_z_bot + 4.4
    z_spring = rz_top * 0.16
    gothic_apex = z_spring + in_ry * math.tan(math.radians(49.0))
    max_apex = rz_top - 4.4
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
    inner_cut = _extrude_yz_ccw(inner_pts, 0.0, 26.0)
    ring = b_diff(outer, [inner_cut])

    # P1-1 FIX: Flared overlapping organic scale collar on segments 0..4 (closes accordion gaps!)
    skirt_parts: List[trimesh.Trimesh] = []
    skirt_cutters: List[trimesh.Trimesh] = []
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        ry_next = 35.5 - f_next * 10.0
        rz_top_next = 48.0 - f_next * 13.5 if (idx + 1) < n_segs - 1 else 33.5
        rz_bot_next = 39.5 - f_next * 12.0

        # Nested radial clearance outside next segment (clears seg_{i+1} + extreme +-22 yaw x +-16 pitch!)
        sk_in_ry = ry_next + 2.60
        sk_in_rz_top = rz_top_next + 4.35
        sk_in_pad_z = (-rz_bot_next + 2.6) - 2.60

        # Outer flared organic scale profile (wall ~2.3..2.5 mm, strictly encloses collar_inner -> 1 component!)
        sk_out_ry = max(ry + 0.8, sk_in_ry + 2.35)
        sk_out_rz_top = max(rz_top + 1.2, sk_in_rz_top + 2.35)

        x_sk_0 = 0.5 * seg_len - 1.6      # +3.8 mm (blends solidly into main ring)
        x_sk_1 = 0.5 * seg_len + 3.95     # +9.35 mm (+0.75 mm clean overlap over seg_{i+1} rear at +8.6 mm!)

        def _collar_ring_3d(x_pos: float, ry_c: float, rz_top_c: float, z_bot_c: float) -> np.ndarray:
            pts2 = _neck_outer_yz(ry_c, rz_top_c, z_bot_c)
            return np.array([[x_pos, py, pz] for (py, pz) in pts2], dtype=np.float64)

        collar_outer = _loft_closed_rings([
            _collar_ring_3d(x_sk_0, max(ry, sk_out_ry - 0.3), max(rz_top, sk_out_rz_top - 0.3), pad_z_bot),
            _collar_ring_3d(0.5 * seg_len + 0.4, sk_out_ry, sk_out_rz_top, pad_z_bot),
            _collar_ring_3d(x_sk_1, sk_out_ry - 0.35, sk_out_rz_top - 0.45, pad_z_bot + 0.2),
        ])
        collar_inner = _loft_closed_rings([
            _collar_ring_3d(x_sk_0 - 1.2, sk_in_ry - 1.0, sk_in_rz_top - 1.0, sk_in_pad_z + 1.0),
            _collar_ring_3d(0.5 * seg_len + 0.2, sk_in_ry, sk_in_rz_top, sk_in_pad_z),
            _collar_ring_3d(x_sk_1 + 1.5, sk_in_ry + 1.45, sk_in_rz_top + 1.55, sk_in_pad_z - 1.0),
        ])
        skirt_parts.append(collar_outer)
        # Subtract collar_inner only from the outer ring+hood+collar shell (not ball_boss!), preventing trapped voids!
        skirt_cutters.append(collar_inner)

    # Central spinal vertebra core
    core_x_max = 2.6 if idx < n_segs - 1 else 2.2
    core_x_min = -2.6
    core = _mk_vkeel_box_x(
        core_x_max - core_x_min,
        16.4,
        -7.4,
        9.8,
        center_x=0.5 * (core_x_min + core_x_max),
        center_y=0.0,
        keel_slope_deg=50.0,
    )
    sp_hy = ry - 1.4
    spoke_h_pts = [
        (0.0, -8.8),
        (sp_hy, -2.0),
        (sp_hy, 2.8),
        (-sp_hy, 2.8),
        (-sp_hy, -2.0),
    ]
    spoke_h = _extrude_yz_ccw(
        spoke_h_pts,
        0.5 * (core_x_min + core_x_max),
        core_x_max - core_x_min,
    )
    spoke_v = mk_box(
        (core_x_max - core_x_min, 4.8, (rz_top - 3.6) - (pad_z_bot + 4.4)),
        center=(0.5 * (core_x_min + core_x_max), 0.0, 0.5 * ((pad_z_bot + 4.4) + (rz_top - 3.6))),
    )

    # Interlocking organic ball-and-socket articulation
    ball_neck = _mk_vkeel_box_x(5.2, 5.0, -3.6, 3.6, center_x=4.6, center_y=0.0, keel_slope_deg=50.0)
    ball_boss = mk_cyl(3.6, 5.0, center=(NECK_SEG_HALF_PITCH_V18, 0.0, 0.0), axis="y", sections=20)
    ear_l = _mk_vkeel_box_x(5.2, 3.6, -3.6, 3.6, center_x=-4.6, center_y=4.9, keel_slope_deg=50.0)
    ear_r = _mk_vkeel_box_x(5.2, 3.6, -3.6, 3.6, center_x=-4.6, center_y=-4.9, keel_slope_deg=50.0)
    ear_boss_l = mk_cyl(3.6, 3.6, center=(-NECK_SEG_HALF_PITCH_V18, 4.9, 0.0), axis="y", sections=18)
    ear_boss_r = mk_cyl(3.6, 3.6, center=(-NECK_SEG_HALF_PITCH_V18, -4.9, 0.0), axis="y", sections=18)

    # Internal tendon & Bowden conduit bosses
    bowden_boss = _mk_diamond_boss_x(3.0, 8.6, 0.0, 0.0, NECK_BOWDEN_Z, slope_deg=50.0)
    tendon_boss_l = _mk_diamond_boss_x(2.4, 8.6, 0.0, PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, slope_deg=50.0)
    tendon_boss_r = _mk_diamond_boss_x(2.4, 8.6, 0.0, -PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, slope_deg=50.0)

    # Smooth overlapping dorsal nuchal scute ridge flowing over the flared scale collar
    if idx < n_segs - 1:
        x_base_front = 0.5 * seg_len + 0.0
        x_hood_tip = 0.5 * seg_len + 2.4
        z_hood_base = rz_top - 2.6
        z_hood_tip = rz_top + 1.0
    else:
        x_base_front = -1.6
        x_hood_tip = -0.8
        z_hood_base = rz_top - 3.6
        z_hood_tip = rz_top + 0.4

    def _hood_ring(x_pos: float, z_bot_h: float, z_top_h: float, half_w: float) -> np.ndarray:
        return np.array([
            [x_pos, -half_w, z_bot_h],
            [x_pos, -half_w * 0.60, z_top_h - 1.0],
            [x_pos, 0.0, z_top_h],
            [x_pos, half_w * 0.60, z_top_h - 1.0],
            [x_pos, half_w, z_bot_h],
            [x_pos, half_w * 0.55, z_bot_h - 0.8],
            [x_pos, 0.0, z_bot_h - 1.0],
            [x_pos, -half_w * 0.55, z_bot_h - 0.8],
        ], dtype=np.float64)

    hood_hw_rear = ry * 0.56
    hood_hw_tip = ry * 0.42
    hood_x_rear = 0.05 * seg_len if idx > 0 else -0.35 * seg_len
    hood = _loft_closed_rings([
        _hood_ring(hood_x_rear, rz_top - 5.4, rz_top + 0.7, hood_hw_rear),
        _hood_ring(x_base_front, z_hood_base - 1.8, rz_top + 1.5, hood_hw_rear * 0.90),
        _hood_ring(x_hood_tip, z_hood_tip - 1.8, z_hood_tip + 0.7, hood_hw_tip),
    ])
    assert len(hood.faces) > 0, f"Empty neck hood loft on neck_seg_{idx}"

    crest = mk_strut(
        (hood_x_rear + 0.6, 0.0, rz_top + 0.5),
        (x_hood_tip - 0.9, 0.0, z_hood_tip + 0.2),
        r1=1.7 - f * 0.25,
        r2=1.4 - f * 0.20,
        sections=12,
    )

    # Merge outer shell + flared collar + dorsal hood FIRST, then cut collar_inner so zero microscopic pockets can form!
    outer_shell_combined = b_union([ring, *skirt_parts, hood, crest])
    if skirt_cutters:
        outer_shell_combined = b_diff(outer_shell_combined, skirt_cutters)

    adds = [
        outer_shell_combined, core, spoke_h, spoke_v,
        ball_neck, ball_boss, ear_l, ear_r, ear_boss_l, ear_boss_r,
        bowden_boss, tendon_boss_l, tendon_boss_r,
    ]
    for side in (-1.0, 1.0):
        adds.append(mk_strut((0, side * (ry * 0.58), rz_top * 0.62), (0, side * 6.8, 6.8), r1=2.0, r2=2.0, sections=10))
        adds.append(mk_strut((0, side * (ry * 0.58), -rz_bot * 0.62), (0, side * 6.8, -6.8), r1=2.0, r2=2.0, sections=10))

    cutters = [
        mk_cyl(1.7, 24.0, center=(NECK_SEG_HALF_PITCH_V18, 0.0, 0.0), axis="y", sections=14),
        mk_cyl(1.7, 24.0, center=(-NECK_SEG_HALF_PITCH_V18, 0.0, 0.0), axis="y", sections=14),
        _mk_teardrop_bore_x(4.8, 30.0, 0.0, 0.0, -1.0, apex_cap_z=5.6, sections=22),
        _mk_teardrop_bore_x(NECK_BOWDEN_BORE_MM * 0.5, 30.0, 0.0, 0.0, NECK_BOWDEN_Z, sections=18),
        _mk_teardrop_bore_x(PLEO_TENDON_BORE_MM * 0.5, 30.0, 0.0, PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, sections=14),
        _mk_teardrop_bore_x(PLEO_TENDON_BORE_MM * 0.5, 30.0, 0.0, -PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, sections=14),
        # Rear articulation bevels ONLY (front is now a nested overlapping flared scale collar!)
        mk_box((12.0, 108.0, 22.0), center=(-11.2, 0.0, -rz_bot + 1.8), rot_euler=(0.0, 26.0, 0.0)),
        mk_box((13.0, 108.0, 24.0), center=(-12.6, 0.0, rz_top + 3.2), rot_euler=(0.0, -24.0, 0.0)),
        # Flat print-bed bottom trim
        mk_box((48.0, 110.0, 20.0), center=(2.0, 0.0, pad_z_bot - 10.0)),
    ]

    if idx == n_segs - 1:
        cutters.append(mk_box((12.0, 100.0, 26.0), center=(7.2, 0.0, 28.0), rot_euler=(0.0, 24.0, 0.0)))

    seg = b_diff(b_union(adds), cutters)
    assert len(seg.faces) > 0, f"Empty mesh on neck_seg_{idx}"
    return seg


# ---------------------------------------------------------------------------
# 3. FIX P2-1: REFINED PREMAXILLA SNOUT & REAR JAW CHEEK-FLAP SKULL
# ---------------------------------------------------------------------------
def build_v18_2_skull_upper(params: Dict[str, Any]) -> trimesh.Trimesh:
    """
    MUSEUM-GRADE ADULT *TYRANNOSAURUS REX* UPPER SKULL (`01_skull_upper.stl` @ <=8.5% OH):
      - Fixes v18.0 P2-1: Smoothed front premaxilla-to-nasal contour (eliminates center vertical
        bulge in Front View) + subtle sculpted jugal/quadratojugal rear cheek-flap shrouding the
        jaw hinge gap (`0.000000 mm^3` collision through `0..38 deg` bite!).
      - Verified `>= 2.0 mm` solid cranial roof wall above internal `MG90S` bay.
    """
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-30, 92, 118)
    y = np.linspace(-48 * w_scale, 48 * w_scale, 78)
    z = np.linspace(-14, 66, 74)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    # 1. Broad bone-crushing rear cranium & flared temporal cheeks
    d = sd_ellipsoid(X, AY, Z, 0.0, 0, 25.0, 30.0, 33.4 * w_scale, 27.0)
    d = smin(d, sd_capsule(X, AY, Z, (-26.5, 0.0, 38.0), (14.0, 0.0, 42.0), 13.0, 12.2), k=3.8)
    d = smin(d, sd_capsule(X, AY, Z, (-26.5, 14.5 * w_scale, 37.0), (10.0, 19.5 * w_scale, 40.5), 11.2, 10.2), k=3.4)
    d = smin(d, sd_capsule(X, AY, Z, (-27.0, 21.0 * w_scale, 28.0), (-26.0, 26.0 * w_scale, 13.5), 11.0, 11.4), k=3.2)
    d = smin(d, sd_capsule(X, AY, Z, (-26.5, 26.5 * w_scale, 13.0), (-1.0, 31.8 * w_scale, 12.0), 11.2, 10.8), k=3.0)
    d = smin(d, sd_capsule(X, AY, Z, (-14.0, 31.0 * w_scale, 11.5), (7.0, 33.5 * w_scale, 7.6), 9.0, 7.6), k=2.2)
    # P2-1 FIX: Subtle sculpted rear cheek-flap / jugal-quadratojugal fairing shrouding jaw hinge gap (outside |Y|>29.5*w_scale!)
    d = smin(d, sd_capsule(X, AY, Z, (-14.0, 32.0 * w_scale, 5.4), (6.5, 32.8 * w_scale, 4.0), 5.2, 4.6), k=2.0)
    d = smin(d, sd_capsule(X, AY, Z, (-3.0, 31.5 * w_scale, 12.0), (28.0, 26.5 * w_scale, 9.0), 8.2, 6.6), k=1.8)
    d = smin(d, sd_capsule(X, AY, Z, (8.0, 28.5 * w_scale, 11.2), (41.0, 22.5 * w_scale, 11.0), 6.2, 5.0), k=1.4)
    d = smin(d, sd_capsule(X, AY, Z, (-6.0, 27.5 * w_scale, 33.0), (22.0, 22.5 * w_scale, 40.0), 8.2, 7.0), k=2.0)

    # 2. P2-1 FIX: Refined, chiseled blunt boxy adult T. rex snout & premaxilla (smooth front profile, zero center egg-bulge!)
    d = smin(d, sd_capsule(X, AY, Z, (20.0, 0.0, 26.0), (55.0, 0.0, 24.8), 23.8, 20.6), k=4.2)
    d = smin(d, sd_capsule(X, AY, Z, (50.0, 0.0, 23.8), (76.0, 0.0, 21.0), 19.6, 15.6), k=3.8)
    d = smin(d, sd_capsule(X, AY, Z, (64.0, 8.2 * w_scale, 14.2), (80.5, 7.4 * w_scale, 13.8), 9.6, 8.4), k=3.0)
    d = smin(d, sd_capsule(X, AY, Z, (64.0, 6.8 * w_scale, 23.2), (79.5, 6.2 * w_scale, 21.8), 9.2, 8.0), k=2.8)
    d = smin(d, sd_capsule(X, AY, Z, (26.0, 14.8 * w_scale, 27.0), (75.5, 10.2 * w_scale, 23.6), 11.0, 8.4), k=3.4)

    # 3. Pronounced Sue/Stan Lacrimal & Postorbital Brow Ridges
    d = smin(d, sd_capsule(X, AY, Z, (10.0, 23.8 * w_scale, 39.5), (37.5, 21.0 * w_scale, 50.5), 7.6, 5.2), k=0.9)
    d = smin(d, sd_capsule(X, AY, Z, (22.0, 27.6 * w_scale, 42.0), (36.5, 24.0 * w_scale, 51.8), 5.6, 3.6), k=0.6)
    d = smin(d, sd_capsule(X, AY, Z, (4.0, 29.0 * w_scale, 34.0), (17.5, 28.0 * w_scale, 42.5), 6.2, 4.4), k=0.9)

    # 4. Sculpted Rugose Nasal Ridge (tapers smoothly into premaxilla tip)
    d = smin(d, sd_capsule(X, AY, Z, (34.0, 4.4 * w_scale, 45.4), (75.0, 3.8 * w_scale, 36.2), 6.0, 4.2), k=1.4)
    for nx_r, nz_r, nr_r in [(40, 45.8, 4.5), (49, 44.0, 4.3), (58, 42.0, 4.0), (67, 39.6, 3.6), (73, 37.2, 3.1)]:
        d = smin(d, sd_ellipsoid(X, AY, Z, nx_r, 4.4 * w_scale, nz_r, 4.2, 3.2, nr_r), k=0.9)

    # Nostril rim & deep maxillary tooth-row lip
    d = smin(d, sd_capsule(X, AY, Z, (67.5, 11.8 * w_scale, 27.2), (79.5, 9.6 * w_scale, 24.4), 4.4, 3.2), k=0.9)
    d = smin(d, sd_capsule(X, AY, Z, (22.0, 18.6 * w_scale, 4.2), (81.0, 11.2 * w_scale, 3.4), 10.4, 7.6), k=3.0)
    notch = 2.6 * np.exp(-((X - 73.5) / 3.5) ** 2)
    jaw_line = 3.2 + 0.08 * np.maximum(0.0, 44.0 - X) + notch
    # Keep rear cheek-flap slightly lower only outside the maxillary jaw arch (X < 10, AY > 27*w_scale)
    cheek_drop = 4.2 * np.exp(-((X + 3.0) / 11.0) ** 2) * (1.0 / (1.0 + np.exp(-(AY - 28.0 * w_scale) * 1.4)))
    d = smax(d, (jaw_line - cheek_drop) - Z, k=1.4)

    # Crisp blunt rounded boxy snout front face & temporal fossa depression
    d = smax(d, (X - 84.6) + 0.09 * np.maximum(0.0, Z - 20.0), k=3.0)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 5.5, 34.0 * w_scale, 25.5, 11.8, 5.8 * w_scale, 7.2), k=1.6)

    # 5. Recessed Binocular Orbital Sockets w/ Sculpted Eyelids & Eyeball Domes
    d = smax(d, -sd_ellipsoid(X, AY, Z, 26.8, 25.5 * w_scale, 29.0, 10.8, 10.6, 10.2), k=0.9)
    d = smin(d, sd_ellipsoid(X, AY, Z, 26.6, 21.2 * w_scale, 29.0, 6.4, 6.2, 6.2), k=0.6)
    d = smin(d, sd_capsule(X, AY, Z, (20.2, 24.4 * w_scale, 34.6), (32.8, 22.0 * w_scale, 33.8), 3.0, 2.6), k=0.7)
    d = smin(d, sd_capsule(X, AY, Z, (20.8, 24.4 * w_scale, 23.4), (32.8, 21.8 * w_scale, 23.8), 2.6, 2.3), k=0.7)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 28.8, 26.4 * w_scale, 29.0, 1.9, 1.9, 3.2), k=0.4)

    # Antorbital fenestra sculptural hollow & high-set nares
    d = smax(d, -sd_ellipsoid(X, AY, Z, 50.5, 22.6 * w_scale, 21.5, 11.5, 5.0, 6.8), k=1.6)
    d = smax(d, -sd_capsule(X, AY, Z, (71.5, 10.4 * w_scale, 24.4), (79.0, 8.8 * w_scale, 22.0), 3.8, 3.0), k=0.8)

    # Lightweight internal palate & cranial cavity (keeps >= 2.0 mm solid roof above MG90S pocket!)
    d = smax(d, -sd_capsule(X, AY, Z, (0.0, 0.0, 17.0), (70.0, 0.0, 15.0), 19.5, 11.5), k=2.4)
    d = smax(d, -sd_ellipsoid(X, AY, Z, -17.0, 0.0, 18.0, 16.5, 16.0, 16.0), k=2.2)

    skull = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=2)

    jaw_y_in = 53.0 * w_scale
    pre_cutters = [
        mk_box((34.0, 55.0 * w_scale, 24.0), center=(-2.0, 0.0, 4.0)),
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
    adds.append(mk_box((39.5, 18.0, 13.0), center=(-7.25, 0.0, 28.5)))
    adds.append(mk_box((39.5, 18.0, 9.0), center=(-7.25, 0.0, 38.5)))

    premax = [(82.5, 4.4, 3.2, 6.4, 1.85), (79.5, 8.6, 3.0, 7.6, 2.05)]
    for tx, ty, tz, tl, tr in premax:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty, tz + 1.8], [-0.12, side * 0.04, -1.0], tl, tr, (-1.0, 0, 0), d_section=True))
    max_t = [
        (71.5, 13.2, 3.2, 10.4, 2.40),
        (63.0, 15.2, 3.0, 13.0, 2.75),
        (54.0, 17.2, 3.0, 13.4, 2.85),
        (45.0, 18.4, 3.2, 11.2, 2.50),
        (36.5, 18.8, 3.6, 9.0, 2.20),
        (28.5, 19.0, 4.2, 7.2, 1.95),
    ]
    for tx, ty, tz, tl, tr in max_t:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty * w_scale, tz + 3.2], [-0.16, side * 0.05, -1.0], tl + 1.4, tr, (-2.0, 0, 0), d_section=True))

    cutters = [
        mk_cyl(1.7, 78 * w_scale, center=(2.0, 0.0, 5.0), axis="y", sections=16),
        mk_cyl(1.7, 40.0, center=(-21.0, 0.0, 14.0), axis="y", sections=16),
        mk_box((23.6, 13.0, 29.5), center=(-4.0, 0.0, 20.5)),
        mk_box((33.0, 13.0, 4.0), center=(-4.0, 0.0, 28.0)),
        mk_cyl(1.0, 16.0, center=(-17.7, 0.0, 27.5), axis="z", sections=12),
        mk_cyl(1.0, 16.0, center=(9.7, 0.0, 27.5), axis="z", sections=12),
        mk_box((8.0, 7.0, 14.0), center=(-11.0, 0.0, 21.0)),
        mk_box((18.0, 20.4, 20.0), center=(-20.0, 0.0, 14.0)),
        mk_box((24.0, 114.0, 112.0), center=(-39.0, 0.0, 22.0)),
    ]
    return b_diff(b_union(adds), cutters)


def build_v18_2_jaw_lower(params: Dict[str, Any]) -> trimesh.Trimesh:
    """
    SPEC v006 HARDENED ADULT MANDIBLE (`02_jaw_lower.stl` @ <=8.5% OH / 100% DFM):
      - Relieved low-slung rear crossbar & compact lever horn achieving 0.000000 mm^3 dynamic
        collision against internal `jaw_mg90s` across the full `0..38 deg` bite sweep!
      - Preserves 100% of v17.0/v18.2 adult mandible sculpt, deep pterygoideus cheeks, blunt
        chin, interlocking fangs, and flat print-bed bottom cut at `Z = -14.0`.
    """
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-18, 90, 96)
    y = np.linspace(-40 * w_scale, 40 * w_scale, 66)
    z = np.linspace(-24, 22, 48)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_capsule(X, AY, Z, (-4.0, 19.8 * w_scale, 1.2), (17.0, 18.0 * w_scale, -8.5), 6.8, 10.2)
    d = smin(d, sd_capsule(X, AY, Z, (3.5, 16.5 * w_scale, 3.2), (22.0, 14.8 * w_scale, 0.6), 4.6, 4.4), k=2.2)
    d = smin(d, sd_ellipsoid(X, AY, Z, 20.0, 17.5 * w_scale, -11.5, 15.8, 7.2 * w_scale, 6.8), k=2.2)
    d = smin(d, sd_capsule(X, AY, Z, (16.0, 14.2 * w_scale, -9.2), (55.0, 8.2 * w_scale, -9.0), 7.8, 6.8), k=2.6)
    d = smin(d, sd_capsule(X, AY, Z, (55.0, 8.4 * w_scale, -8.8), (75.0, 3.6, -8.8), 7.0, 6.2), k=2.4)
    d = smin(d, sd_ellipsoid(X, AY, Z, 74.5, 0.0, -9.6, 8.8, 8.2, 7.2), k=2.2)
    top_cap = -1.6 + 3.2 * np.clip((16.0 - X) / 12.0, 0.0, 1.0)
    d = smax(d, Z - top_cap, k=1.4)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 35.0, 0.0, -2.5, 38.0, 7.6, 13.5), k=1.6)
    d = smin(d, sd_capsule(X, AY, Z, (18.0, 0.0, -7.2), (58.0, 0.0, -6.2), 5.8, 4.0), k=1.5)
    d = smin(d, sd_ellipsoid(X, AY, Z, 42.0, 0.0, -6.6, 20.0, 6.0, 3.6), k=1.6)

    jaw = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=2)

    adds = [jaw]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.2, 4.8, center=(2.0, side * 22.0 * w_scale, 5.0), axis="y", sections=18))
    # SPEC v006: Relieved low-slung rear crossbar & compact lever horn (0.000000 mm^3 vs jaw_mg90s across 0..38 deg!)
    adds.append(mk_box((7.5, 48.0 * w_scale, 5.8), center=(-0.75, 0.0, -6.3)))
    adds.append(mk_box((7.0, 5.4, 5.8), center=(-3.5, 0.0, -6.3)))
    adds.append(mk_box((56.0, 20.0, 5.6), center=(48.0, 0.0, -13.2)))

    for tx, ty, tz, tl, tr in [
        (71.5, 3.6, -2.2, 4.8, 1.50),
        (64.5, 5.4, -2.2, 6.8, 1.85),
        (56.5, 7.0, -2.2, 7.8, 1.95),
        (48.0, 8.4, -2.2, 7.0, 1.80),
        (39.5, 9.6, -2.0, 6.0, 1.65),
        (31.5, 10.8, -1.8, 5.0, 1.50),
    ]:
        for side in (-1.0, 1.0):
            adds.append(_mk_tooth_v8_2([tx, side * ty * w_scale, tz - 1.6], [-0.12, side * 0.02, 1.0], tl, tr, (-1.4, 0, 0), d_section=True))

    cutters = [
        mk_cyl(1.7, 65 * w_scale, center=(2.0, 0.0, 5.0), axis="y", sections=16),
        mk_cyl(1.1, 12.0, center=(-5.0, 0.0, -6.3), axis="y", sections=12),
        mk_box((140.0, 100.0, 22.0), center=(38.0, 0.0, -25.0)),
    ]
    return b_diff(b_union(adds), cutters)
# ---------------------------------------------------------------------------
def build_v18_2_torso_clamshell(side: float = 1.0, rib_count: int = 9) -> trimesh.Trimesh:
    """
    SLEEK TAPERED MUSCULAR *T. REX* TORSO CLAMSHELL (`05_torso_clamshells_L_R.stl` @ <=8.5% OH):
      - Fixes v18.0 P1-4 completely:
        1. Front shoulder cowl tapers smoothly down to `Z ~ 54.0 mm` at `X = +76 mm` to meet
           `neck_seg_0` seamlessly (eliminates the `15.33 mm` vertical cliff!).
        2. Rear caudal/hip fairing extends smoothly back to `X = -75.0 mm` tapering down to
           `Z ~ 50.5 mm` & wrapping around `tail_seg_0` (eliminates the `25.58 mm` vertical cliff
           while maintaining cylindrical `R = 23.0 mm` clearance around `TAIL_YAW_X_V15 = -76.0`!).
        3. Extended lower ribcage/flank skirt drops smoothly around the lower `04a_chassis_core`
           both anteriorly (`Z = -34.0 mm`) and posteriorly behind the hip (`Z = -18.0 mm`) with
           a curved muscular iliac hip arch (`Z = +24.5 mm`) over the femur dome!
        4. Smooth, continuous lofted dorsal spine ridge replaces the boxy `scute_xs` tick blocks!
    """
    s = 1.0 if side >= 0 else -1.0
    xs = np.linspace(-68.0, 76.0, 44)

    def _profile_at_x(x: float) -> Tuple[float, float, float, float]:
        f = (x + 68.0) / 144.0
        arch = math.sin(f * math.pi)
        pec_swell = 3.0 * math.exp(-((x - 36.0) / 22.0) ** 2)
        mid_swell = 2.2 * math.exp(-((x - 2.0) / 26.0) ** 2)
        haunch_swell = 2.8 * math.exp(-((x + 36.0) / 18.0) ** 2)
        y_flank = 44.0 + 3.6 * arch + pec_swell + mid_swell + haunch_swell
        if x > 48.0:
            t = (x - 48.0) / 28.0
            y_flank -= 10.5 * (t ** 1.35)
        elif x < -42.0:
            t = (-42.0 - x) / 26.0
            y_flank -= 11.5 * (t ** 1.30)

        # Smooth athletic dorsal profile tapering cleanly into neck_seg_0 (front) & tail_seg_0 (rear)
        u_back = (x - 2.0) / 72.0
        z_top = 75.5 - 20.0 * (u_back * u_back)
        if x > 36.0:
            tn = (x - 36.0) / 40.0
            z_top -= 5.0 * (tn ** 1.6)
        elif x < -34.0:
            tr = (-34.0 - x) / 34.0
            z_top -= 6.5 * (tr ** 1.5)
        z_top = max(50.5, z_top)

        # Smooth continuous dorsal spine ridge height (replaces boxy scute_xs blocks!)
        ridge_h = 2.4 * (math.sin(max(0.0, min(1.0, (x + 64.0) / 132.0)) * math.pi) ** 1.2)

        # Lower ribcage/flank skirt concealing boxy 04a_chassis_core while clearing thigh_l at all poses!
        if -46.0 <= x <= 14.0:
            # Curved muscular iliac hip arch strictly clearing femur gluteal dome (0.000000 mm^3 in Walk & Run!)
            u_hip = (x - (-16.0)) / 30.0
            z_bot = 31.4 + 2.2 * (1.0 - min(1.0, u_hip * u_hip))
        elif x > 14.0:
            if x <= 56.0:
                t = (x - 14.0) / 42.0
                z_bot = 31.4 * (1.0 - t) + (-33.5) * t - 2.0 * math.sin(math.pi * t)
            else:
                tf = (x - 56.0) / 20.0
                z_bot = -33.5 + 31.0 * (tf ** 1.25)
        else:
            # Rear pelvic/caudal flank skirt wrapping smoothly down behind femur sweep!
            tr_b = min(1.0, (-46.0 - x) / 22.0)
            z_bot = 31.4 * (1.0 - tr_b) + (-8.0) * tr_b

        return y_flank, z_top, z_bot, ridge_h

    def _clamshell_solid(inset_mm: float = 0.0) -> trimesh.Trimesh:
        rings: List[np.ndarray] = []
        xs_use = xs if inset_mm <= 0.01 else np.linspace(-63.5, 72.0, 38)
        for x in xs_use:
            y_flank, z_top, z_bot, ridge_h = _profile_at_x(float(x))
            y_midline = 0.8
            y_in_flank = 35.8
            if x < -50.0:
                t_in = min(1.0, (-50.0 - x) / 18.0)
                y_in_flank = 35.8 - 6.0 * t_in
            y_out_max = max(y_in_flank + 3.4, y_flank - inset_mm)
            y_dorsal_shoulder = max(14.0, y_out_max - 15.0)

            if x >= 44.0:
                ta = min(1.0, (x - 44.0) / 16.0)
                y_out_bot = max(y_in_flank + 2.6, min(42.2 - 0.5 * inset_mm, (y_flank - 4.0 - 5.0 * ta) - inset_mm))
            else:
                y_out_bot = max(y_in_flank + 2.6, (y_flank - 3.4) - inset_mm)

            z_top_eff = z_top - (inset_mm * 1.05 if inset_mm > 0 else 0.0)
            z_ridge = z_top_eff + (ridge_h if inset_mm <= 0.01 else 0.0)
            z_bot_eff = z_bot + (inset_mm * 0.85 if inset_mm > 0 else 0.0)
            z_shoulder = z_top_eff - 0.28 * max(6.0, z_top_eff - 43.0)
            z_upper_mid = max(43.0, z_top_eff - 0.62 * max(6.0, z_top_eff - 43.0))
            z_mid = 0.5 * (43.0 + z_bot_eff)

            if inset_mm <= 0.01:
                pts_yz = [
                    (y_midline, z_ridge),
                    (y_midline + 3.2, z_top_eff),
                    (y_dorsal_shoulder * 0.58, z_top_eff - 0.8),
                    (y_dorsal_shoulder, z_top_eff - 3.0),
                    (y_dorsal_shoulder + 0.58 * (y_out_max - y_dorsal_shoulder), z_shoulder),
                    (y_out_max - 0.5, z_upper_mid),
                    (y_out_max, max(z_bot_eff + 3.5, z_mid)),
                    (y_out_bot, z_bot_eff),
                    (y_in_flank, z_bot_eff),
                    (y_in_flank, 43.0),
                    (15.5, 48.0),
                    (y_midline, 48.5),
                ]
            else:
                y_cav_ridge = max(12.5, y_dorsal_shoulder - 2.0)
                y_cav_out = max(y_in_flank + 0.8, y_out_max - 0.4)
                z_cav_top = max(49.2, z_top_eff)
                pts_yz = [
                    (y_midline + 2.6, min(z_cav_top, max(49.5, z_cav_top - 0.4))),
                    (y_midline + 5.0, min(z_cav_top, max(49.4, z_cav_top - 0.6))),
                    (y_cav_ridge * 0.65, min(z_cav_top, max(49.2, z_cav_top - 1.0))),
                    (y_cav_ridge, max(48.6, z_cav_top - 2.8)),
                    (y_cav_ridge + 0.55 * (y_cav_out - y_cav_ridge), max(44.0, z_shoulder - 1.5)),
                    (y_cav_out - 0.4, max(43.0, z_upper_mid - 1.0)),
                    (y_cav_out, max(z_bot_eff + 3.2, z_mid)),
                    (max(y_in_flank + 0.2, y_out_bot - 0.6), z_bot_eff + 1.2),
                    (y_in_flank - 4.0, z_bot_eff + 1.2),
                    (y_in_flank - 4.0, 41.5),
                    (15.0, 47.0),
                    (y_midline + 2.6, 47.5),
                ]
            ring = np.array([[x, s * y, z] for (y, z) in pts_yz], dtype=np.float64)
            rings.append(ring)
        loft = _loft_closed_rings(rings)
        assert len(loft.faces) > 0, "Empty torso clamshell loft"
        return loft

    outer_shell = _clamshell_solid(inset_mm=0.0)
    inner_cav = _clamshell_solid(inset_mm=3.2)
    shell = b_diff(outer_shell, [inner_cav])

    adds = [shell]
    # Structural mounting pads + solid flat rear bed foot at X = -68.0 (guarantees >= 200 mm^2 bed contact!)
    adds.append(mk_box((5.0, 12.0, 26.0), center=(-65.5, s * 36.0, 36.0)))
    adds.append(mk_box((68.0, 11.5, 9.5), center=(-20.0, s * 40.8, 32.0)))
    adds.append(mk_cyl(6.0, 10.5, center=(SHOULDER_MOUNT_X_V15, s * 40.2, SHOULDER_MOUNT_Z_V15), axis="y", sections=20))
    adds.append(mk_box((14.0, 9.5, 14.0), center=(SHOULDER_MOUNT_X_V15 - 2.0, s * 40.0, 12.0)))

    body = b_union(adds)
    cutters = [
        mk_cyl(1.75, 28.0, center=(SHOULDER_MOUNT_X_V15, s * 40.2, SHOULDER_MOUNT_Z_V15), axis="y", sections=14),
        mk_cyl(1.75, 24.0, center=(-48.0, s * 38.0, 32.0), axis="y", sections=12),
        mk_cyl(1.75, 24.0, center=(44.0, s * 38.0, 32.0), axis="y", sections=12),
        # Crisp flat rear bed plane at X = -68.0 mm
        mk_box((20.0, 140.0, 160.0), center=(-78.0, 0.0, 20.0)),
        # Keep interior strictly clear of 04a_chassis_core (|Y| <= 35.3, Z <= 42.5) AND rear chassis flanks
        mk_box((180.0, 70.8, 100.0), center=(0.0, 0.0, -7.5)),
        # Keep clear of chassis hip/cam-slot flange (|Y| <= 42.6, X in [-44, 18], Z <= 28.0)
        mk_box((64.0, 86.0, 70.0), center=(-13.0, 0.0, -7.0)),
        # Keep clear of chassis rear tail-yaw housing (|Y| <= 34.0, X <= -44, Z <= 43.0)
        mk_box((60.0, 70.8, 100.0), center=(-74.0, 0.0, -7.0)),
        # Cylindrical clearance around TAIL_YAW_X_V15 = -76.0 (clears tail_seg_0 at +-20 deg yaw!)
        mk_cyl(23.5, 110.0, center=(TAIL_YAW_X_V15, 0.0, 14.0), axis="z", sections=36),
        # Cylindrical swivel clearance around NECK_YAW_X_V15 = +66.0 (clears 04b collar R=26.5 at +-25 deg!)
        mk_cyl(29.0, 105.0, center=(NECK_YAW_X_V15, 0.0, 18.0), axis="z", sections=36),
        mk_box((40.0, 140.0, 160.0), center=(96.0, 0.0, 15.0)),
        mk_box((215.0, 1.4, 160.0), center=(0.0, 0.0, 20.0)),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 5. FIX P1-3: MUSCULAR OUTER LEG FAIRING SHROUDING (`femur`, `tibia`, `metatarsus`)
# ---------------------------------------------------------------------------
def build_v18_2_femur(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    SCULPTED MUSCULAR *T. REX* THIGH WITH OUTER QUADRICEPS & HAMSTRING FAIRING COWL (`07_thighs_pair.stl`):
      - Fixes v18.0 P1-3: Adds a sculpted muscular outer femoral fairing extending smoothly from
        `|Y| = 58.0 -> 66.2 mm` (flush with `hip_bearing_cap_l` & `upper_para_link_l`, cutting
        `hip_crank_l` protrusion from +13.84 mm to +9.5 mm and `upper_pushrod_l` from +11.83 mm to +4.7 mm!).
      - Clean cylindrical relief pockets clear `hip_bearing_cap` (`R=16.0` at hip) and
        `knee_bellcrank` (`R=22.5` at knee) for `0.000000 mm^3` collision across all Walk/Run/bench poses!
    """
    s = 1.0 if side >= 0 else -1.0
    Lx, Lz = FEMUR_VEC[0] * leg_scale, FEMUR_VEC[1] * leg_scale
    y_hub_mid = s * 0.5 * (Y_FEMUR_IN + Y_FEMUR_OUT_V8_2)
    y_hub_t = Y_FEMUR_OUT_V8_2 - Y_FEMUR_IN
    y_in_mid = s * 0.5 * (Y_FEMUR_CLEV_IN[0] + Y_FEMUR_CLEV_IN[1])
    y_in_t = Y_FEMUR_CLEV_IN[1] - Y_FEMUR_CLEV_IN[0]
    y_out_mid = s * 0.5 * (Y_FEMUR_CLEV_OUT[0] + Y_FEMUR_CLEV_OUT[1])
    y_out_t = Y_FEMUR_CLEV_OUT[1] - Y_FEMUR_CLEV_OUT[0]

    ang_y_deg = math.degrees(math.atan2(-Lz, Lx))
    L = math.hypot(Lx, Lz)
    ux, uz = Lx / L, Lz / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    ctrl_xz = [
        _pt(-0.32, 0.0),
        _pt(-0.18, 20.5),
        _pt(0.08, 30.8),
        _pt(0.36, 30.2),
        _pt(0.64, 23.0),
        _pt(0.84, 15.2),
        _pt(0.95, 8.6),
        _pt(0.95, -8.6),
        _pt(0.80, -13.8),
        _pt(0.54, -24.5),
        _pt(0.24, -30.5),
        _pt(-0.04, -26.5),
        _pt(-0.20, -18.5),
    ]
    base_poly = _catmull_rom_closed(ctrl_xz, samples_per_seg=6)
    drumstick = _extrude_xz_polygon_checked(base_poly, y_center=y_hub_mid, y_thick=y_hub_t)

    # P1-3 FIX: Tapered muscular outer femoral fairing cowl (|Y| = 58.0 -> 66.2 mm, 45 deg self-supporting!)
    c_xz = np.mean(base_poly, axis=0)
    cowl_rings = []
    for y_abs, sc_p in [(57.6, 0.96), (61.5, 0.90), (66.2, 0.78)]:
        pts = c_xz + (base_poly - c_xz) * sc_p
        ring = np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]])
        cowl_rings.append(ring)
    outer_cowl = _loft_closed_rings(cowl_rings)

    parts = [
        drumstick,
        outer_cowl,
        mk_cyl(21.5, y_hub_t, center=(0.0, y_hub_mid, 0.0), axis="y", sections=32),
        mk_cyl(9.2, y_in_t, center=(Lx, y_in_mid, Lz), axis="y", sections=20),
        mk_cyl(9.2, y_out_t, center=(Lx, y_out_mid, Lz), axis="y", sections=20),
        mk_box((19.0, y_in_t, 18.0), center=(Lx - 6.0 * ux, y_in_mid, Lz - 6.0 * uz), rot_euler=(0.0, ang_y_deg, 0.0)),
        mk_box((19.0, y_out_t, 18.0), center=(Lx - 6.0 * ux, y_out_mid, Lz - 6.0 * uz), rot_euler=(0.0, ang_y_deg, 0.0)),
    ]
    body = b_union(parts)

    y_slot_mid = s * 0.5 * (Y_FEMUR_CLEV_IN[1] + Y_FEMUR_CLEV_OUT[0])
    y_slot_w = Y_FEMUR_CLEV_OUT[0] - Y_FEMUR_CLEV_IN[1]
    y_608_center = s * (Y_FEMUR_IN + 3.6 - 0.5)
    cutters = [
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, 52.0, center=(0.0, y_hub_mid, 0.0), axis="y", sections=24),
        mk_cyl(11.125, 8.2, center=(0.0, y_608_center, 0.0), axis="y", sections=28),
        mk_cyl(M3_BORE_R, 52.0, center=(Lx, y_hub_mid, Lz), axis="y", sections=16),
        mk_cyl(16.0, y_slot_w, center=(Lx, y_slot_mid, Lz), axis="y", sections=24),
        mk_box((36.0, y_slot_w, 32.0), center=(Lx - 3.0, y_slot_mid, Lz - 10.0)),
        mk_cyl(22.5, y_slot_w, center=(Lx - 15.0, y_slot_mid, Lz - 4.0), axis="y", sections=24),
        mk_cyl(1.45, 52.0, center=(FEMUR_CAM_PIN_LOCAL_XZ[0], y_hub_mid, FEMUR_CAM_PIN_LOCAL_XZ[1]), axis="y", sections=14),
        # Relief pockets in outer cowl (|Y| > 58.0) so hip_bearing_cap, knee_bellcrank & upper_para_link clear 0.000000 mm^3!
        mk_cyl(16.2, 22.0, center=(0.0, s * 69.0, 0.0), axis="y", sections=28),
        mk_cyl(31.0, 22.0, center=(Lx, s * 69.0, Lz), axis="y", sections=28),
    ]
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        cutters.append(
            mk_cyl(1.6, 52.0, center=(BULL_PCD_RADIUS_MM * math.cos(a), y_hub_mid, BULL_PCD_RADIUS_MM * math.sin(a)), axis="y", sections=12)
        )
    return b_diff(body, cutters)


def build_v18_2_tibia(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    SCULPTED MUSCULAR GASTROCNEMIUS CALF TIBIA WITH OUTER FAIRING SHROUD (`08_tibia_metatarsus_pair.stl`):
      - Fixes v18.0 P1-3: Extends muscular gastrocnemius calf & anterior shin fairing smoothly
        from `|Y| = 53.7 -> 57.8 mm` (base) and anterior/calf crest out to `|Y| = 64.5 mm`
        (cutting `upper_para_link_l` lateral protrusion from `+11.81 mm` down to `<= 2.1 mm`!).
      - Cleanly clears `knee_bellcrank`, `heel_bellcrank`, and `upper_para_link` (`0.000000 mm^3`).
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
        _pt(0.28, 13.0),
        _pt(0.55, 9.6),
        _pt(0.82, 7.0),
        _pt(0.96, 6.8),
        _pt(1.095, 0.0),
        _pt(0.96, -6.8),
        _pt(0.80, -7.8),
        _pt(0.58, -16.4),
        _pt(0.38, -21.0),
        _pt(0.20, -10.8),
        _pt(0.05, -6.2),
        _pt(-0.045, -5.8),
    ]
    calf_blade = _extrude_xz_polygon_checked(_catmull_rom_closed(ctrl_xz, samples_per_seg=6), y_center=y_mid, y_thick=y_t)

    # P1-3 FIX: Muscular outer gastrocnemius & shin fairing shroud (|Y| = 41.5 -> 57.6 mm base, tapering to 64.5 mm!)
    shroud_xz = [
        _pt(0.28, 8.8),
        _pt(0.45, 11.4),
        _pt(0.64, 8.0),
        _pt(0.73, 5.4),
        _pt(0.73, -5.8),
        _pt(0.56, -15.2),
        _pt(0.40, -19.8),
        _pt(0.28, -10.5),
    ]
    shroud_poly = _catmull_rom_closed(shroud_xz, samples_per_seg=5)
    shroud_base = _extrude_xz_polygon_checked(shroud_poly, y_center=s * 49.55, y_thick=16.1)

    # Outer lateral calf cowl dome (|Y| = 57.6 -> 64.5 mm, focused on anterior shin crest clear of rear upper_para_link!)
    crest_xz = [
        _pt(0.32, 1.5),
        _pt(0.44, 10.6),
        _pt(0.64, 7.6),
        _pt(0.75, 1.5),
        _pt(0.58, -3.0),
        _pt(0.40, -3.0),
    ]
    crest_poly = _catmull_rom_closed(crest_xz, samples_per_seg=5)
    c_cr = np.mean(crest_poly, axis=0)
    crest_rings = []
    for y_abs, sc_p in [(57.2, 1.00), (61.0, 0.88), (64.5, 0.70)]:
        pts = c_cr + (crest_poly - c_cr) * sc_p
        crest_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    outer_calf_cowl = _loft_closed_rings(crest_rings)

    knee_boss = mk_cyl(6.8, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=24)
    heel_boss = mk_cyl(7.4, y_t, center=(Ax, y_mid, Az), axis="y", sections=24)
    body = b_union([calf_blade, shroud_base, outer_calf_cowl, knee_boss, heel_boss])
    cutters = [
        mk_cyl(M3_BORE_R, 36.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R, 36.0, center=(Ax, y_mid, Az), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_v18_2_metatarsus(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    MUSCULAR SHROUDED METATARSUS & ANKLE SHELL (`08_tibia_metatarsus_pair.stl`):
      - Fixes v18.0 P1-3: Extends sculpted muscular metatarsal fairing outward from `|Y| = 46.5`
        to `|Y| = 57.6 mm` (with an anterior sculpted tendon ridge to `|Y| = 61.5 mm` clear of
        `lower_para_link`), cutting `lower_para_link_l` protrusion from `+20.24 mm` down to `<= 5.1 mm`!
    """
    s = 1.0 if side >= 0 else -1.0
    Fx, Fz = META_VEC[0] * leg_scale, META_VEC[1] * leg_scale
    y_mid = s * 0.5 * (Y_META_IN + Y_META_OUT)
    y_t = Y_META_OUT - Y_META_IN

    L = math.hypot(Fx, Fz)
    ux, uz = Fx / L, Fz / L
    nx, nz = -uz, ux

    def _pt(s_frac: float, n_off: float) -> Tuple[float, float]:
        return (ux * (s_frac * L) + nx * n_off, uz * (s_frac * L) + nz * n_off)

    ctrl_xz = [
        _pt(-0.14, 0.0),
        _pt(-0.04, 7.2),
        _pt(0.22, 9.0),
        _pt(0.55, 7.6),
        _pt(0.84, 7.4),
        _pt(1.04, 6.8),
        _pt(1.14, 0.0),
        _pt(1.04, -6.8),
        _pt(0.78, -7.2),
        _pt(0.48, -7.2),
        _pt(0.18, -9.2),
        _pt(-0.04, -7.2),
    ]
    meta_core = _extrude_xz_polygon(_catmull_rom_closed(ctrl_xz, samples_per_seg=6), y_center=y_mid, y_thick=y_t)

    # Full medial-to-lateral muscular metatarsal fairing (|Y| = 41.5 -> 57.6 mm, clears shin heel & foot_hub!)
    shroud_xz = [
        _pt(0.32, 0.0),
        _pt(0.38, 8.4),
        _pt(0.51, 7.4),
        _pt(0.58, 0.0),
        _pt(0.51, -6.8),
        _pt(0.38, -8.0),
    ]
    shroud_poly = _catmull_rom_closed(shroud_xz, samples_per_seg=5)
    c_xz = np.mean(shroud_poly, axis=0)
    shroud_rings = []
    for y_abs, sc_p in [(41.5, 1.00), (46.5, 1.00), (52.5, 0.94), (57.6, 0.82)]:
        pts = c_xz + (shroud_poly - c_xz) * sc_p
        shroud_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    meta_shroud = _loft_closed_rings(shroud_rings)

    # Sculpted anterior outer ankle crest (|Y| = 56.8 -> 61.5 mm, clear of rear lower_para_link & foot_hub!)
    ant_xz = [
        _pt(0.34, 1.0),
        _pt(0.42, 7.2),
        _pt(0.50, 6.2),
        _pt(0.56, 1.0),
        _pt(0.44, -1.2),
    ]
    ant_poly = _catmull_rom_closed(ant_xz, samples_per_seg=4)
    c_ant = np.mean(ant_poly, axis=0)
    ant_rings = []
    for y_abs, sc_p in [(56.8, 1.00), (59.5, 0.86), (61.5, 0.68)]:
        pts = c_ant + (ant_poly - c_ant) * sc_p
        ant_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
    ant_cowl = _loft_closed_rings(ant_rings)

    heel_boss = mk_cyl(7.2, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=22)
    ankle_boss = mk_cyl(7.0, y_t, center=(Fx, y_mid, Fz), axis="y", sections=22)
    body = b_union([meta_core, meta_shroud, ant_cowl, heel_boss, ankle_boss])
    cutters = [
        mk_cyl(M3_BORE_R, 28.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R, 28.0, center=(Fx, y_mid, Fz), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 5B. v18.2 UPGRADE 1: FLARED OVERLAPPING ORGANIC SCALE COLLARS ON `tail_seg_0..9`
# ---------------------------------------------------------------------------
def build_v18_2_tail_segment(idx: int, n_segs: int = TAIL_SEG_COUNT_V18) -> trimesh.Trimesh:
    """
    CONTINUOUS MUSCULAR CAUDOFEMORALIS 11-SEGMENT TAIL WITH FLARED OVERLAPPING SCALE COLLARS
    (`11_tail_segments.stl` @ <=12% OH45, 100% DFM, 0.000000 mm^3 collision):
      - Eliminates flat vertical tail slits in side & 3/4 views!
      - Each segment `0..9` carries a **flared overlapping dorsal/lateral/ventral organic scale
        skirt** extending rearward to `-(0.5 * seg_len + 14.8 mm)` (+3.2 mm clean nested overlap
        over `tail_seg_{i+1}`'s tapered front lip at `-(0.5 * seg_len + 11.6 mm)`).
      - Printed lying on its flat `+Y` flank (`bed_y = 0.74 * ry`) with a self-supporting inner
        taper on the `-Y` ceiling so OH45 stays <= 12% and bed contact stays huge!
    """
    f = idx / max(1, n_segs - 1)
    seg_len = 22.8 - f * 5.6
    w_y = 40.0 * ((1.0 - f) ** 1.18) + 12.6
    h_z = 69.5 * ((1.0 - f) ** 1.50) + 17.6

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
            cy = math.cos(a)
            sz = math.sin(a)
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

    x_front = 0.5 * seg_len + (0.6 if idx == 0 else 2.0)
    x_rear = -(0.5 * seg_len + (3.0 if idx < n_segs - 1 else 0.55))

    # Taper front lip of seg 1..10 cleanly (including +Y) so it nests inside seg_{i-1}'s flared scale skirt!
    if idx == 0:
        stations = [
            (x_front, 0.90, False),
            (0.32 * seg_len, 0.99, False),
            (-0.26 * seg_len, 1.00, False),
            (x_rear, 0.92, False),
        ]
    elif idx == n_segs - 1:
        stations = [
            (x_front, 0.58, True),
            (0.28 * seg_len, 0.96, False),
            (-0.26 * seg_len, 1.00, False),
            (x_rear, 0.88, False),
        ]
    else:
        stations = [
            (x_front, 0.72, True),
            (0.34 * seg_len, 0.98, False),
            (-0.26 * seg_len, 1.00, False),
            (x_rear, 0.92, False),
        ]
    rings = [_tail_ring_pts(xp, ry, bed_y, rz, sr, sb) for (xp, sr, sb) in stations]
    body = _loft_closed_rings(rings)
    assert len(body.faces) > 0, f"Empty tail loft on tail_seg_{idx}"

    # Flat bed pad sits cleanly behind the tapered front lip (and extends into the rear skirt on seg 0..9!)
    pad_x0 = -0.48 * seg_len
    pad_x1 = 0.48 * seg_len if idx == 0 else 0.34 * seg_len
    bed_pad = mk_box(
        (pad_x1 - pad_x0, max(2.2, 0.18 * ry), max(12.2, h_z * 0.66)),
        center=(0.5 * (pad_x0 + pad_x1), bed_y - 0.09 * ry, 0.0),
    )

    # Smooth overlapping dorsal ridge flowing rearward over the flared scale collar
    spine_h = max(3.6, 6.8 * (1.0 - f * 0.48))
    crest_len = seg_len * 0.96 if idx < n_segs - 1 else seg_len * 0.82
    crest_cx = -2.2 if idx < n_segs - 1 else -0.8
    crest = mk_box(
        (crest_len, max(4.6, w_y * 0.24), spine_h),
        center=(crest_cx, 0.0, rz + 0.4),
        rot_euler=(0.0, -11.0, 0.0),
    )

    t_h = min(13.0, max(6.4, h_z * 0.36))
    t_w = max(6.6, min(18.0, w_y * 0.38))
    x_piv0 = seg_len * 0.5 + TAIL_0_PIVOT_OFFSET_X_V15_1

    # Flared overlapping dorsal/lateral/ventral organic scale skirt on tail_seg_0..9
    skirt_mesh: Optional[trimesh.Trimesh] = None
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 40.0 * ((1.0 - f_next) ** 1.18) + 12.6
        h_next = 69.5 * ((1.0 - f_next) ** 1.50) + 17.6
        ry_next = 0.5 * w_next
        rz_next = 0.5 * h_next
        bed_y_next = 0.74 * ry_next

        # Nested inner clearance outside tail_seg_{i+1}'s tapered front lip (+tapered flare for +-3.5 deg sway!)
        # At x_sk_1 = -(0.5*seg_len + 14.5), tail_seg_{i+1} is ~2.9 mm past its front lip.
        wall_t = 1.80 - 0.45 * f  # 1.80 mm proximal -> 1.35 mm distal (lean & crisp)
        sk_in_rz_0 = rz_next * 0.88 + 1.15
        sk_in_rz_1 = rz_next * 0.96 + 1.65
        sk_in_ry_0 = ry_next * 0.88 + 1.35
        sk_in_ry_1 = ry_next * 0.96 + 2.05
        # +Y bed-facing inner wall clears tapered front lip while outer stays flush at bed_y!
        sk_in_ypos_0 = min(bed_y - max(1.05, wall_t * 0.70), bed_y_next * 0.80 + 0.90)
        sk_in_ypos_1 = min(bed_y - max(0.95, wall_t * 0.62), bed_y_next * 0.90 + 1.25)

        sk_out_rz = max(rz * 0.96, sk_in_rz_1 + wall_t)
        sk_out_ry = max(ry * 0.96, sk_in_ry_1 + wall_t)
        sk_out_ypos = bed_y  # Dead-flush with build plate!

        x_sk_0 = -(0.5 * seg_len - 0.8)
        x_sk_mid = -(0.5 * seg_len + 6.8)
        x_sk_1 = -(0.5 * seg_len + (14.4 if idx < n_segs - 2 else 13.4))  # Clean nested overlap!

        skirt_outer = _loft_closed_rings([
            _tail_ring_pts(x_sk_0, max(ry * 0.98, sk_out_ry - 0.4), sk_out_ypos, max(rz * 0.98, sk_out_rz - 0.4), 1.0, False),
            _tail_ring_pts(x_sk_mid, sk_out_ry, sk_out_ypos, sk_out_rz, 1.0, False),
            _tail_ring_pts(x_sk_1, sk_out_ry - 0.35, sk_out_ypos, sk_out_rz - 0.35, 1.0, False),
        ])
        skirt_inner = _loft_closed_rings([
            _tail_ring_pts(x_sk_0 + 1.0, max(3.0, sk_in_ry_0 - 1.2), max(2.0, sk_in_ypos_0 - 0.8), max(3.5, sk_in_rz_0 - 1.2), 1.0, False),
            _tail_ring_pts(x_sk_mid, sk_in_ry_0, sk_in_ypos_0, sk_in_rz_0, 1.0, False),
            _tail_ring_pts(x_sk_1 - 1.6, sk_in_ry_1 + 0.8, sk_in_ypos_1 + 0.5, sk_in_rz_1 + 0.8, 1.0, False),
        ])
        skirt_mesh = b_diff(skirt_outer, [skirt_inner])

    # Build central body + clevis structure
    if idx == 0:
        z_up_mid = 38.0
        z_lo_mid = -19.5
        arm_len = TAIL_0_PIVOT_OFFSET_X_V15_1 + 4.0
        arm_cx = seg_len * 0.5 - 2.0 + 0.5 * arm_len
        upper_arm = mk_box((arm_len, 18.0, 6.0), center=(arm_cx, 0.0, z_up_mid))
        upper_hub = mk_cyl(9.5, 6.0, center=(x_piv0, 0.0, z_up_mid), axis="z", sections=24)
        lower_arm = mk_box((arm_len, 18.0, 6.0), center=(arm_cx, 0.0, z_lo_mid))
        lower_hub = mk_cyl(9.5, 6.0, center=(x_piv0, 0.0, z_lo_mid), axis="z", sections=24)
        core_adds = [body, bed_pad, crest, upper_arm, upper_hub, lower_arm, lower_hub]
    else:
        tongue = mk_box((13.5, t_w, t_h), center=(seg_len * 0.5 + 4.8, 0, 0))
        core_adds = [body, bed_pad, crest, tongue]

    gap_z = 8.0
    t_w_next = 8.8
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 40.0 * ((1.0 - f_next) ** 1.18) + 12.6
        h_next = 69.5 * ((1.0 - f_next) ** 1.50) + 17.6
        gap_z = min(13.5, max(6.4, h_next * 0.36)) + 0.8
        t_w_next = max(6.6, min(20.0, w_next * 0.40))
        ear_t = max(3.4, min(6.4, h_z * 0.14))
        ear_w = max(9.0, min(21.0, w_y * 0.42))
        core_adds.append(mk_box((11.5, ear_w, ear_t), center=(-seg_len * 0.5 - 3.8, 0, 0.5 * (gap_z + ear_t))))
        core_adds.append(mk_box((11.5, ear_w, ear_t), center=(-seg_len * 0.5 - 3.8, 0, -0.5 * (gap_z + ear_t))))

    core_body = b_union(core_adds)
    # Cut clevis tongue slot into core_body BEFORE uniting outer flared scale skirt so lateral skirt walls stay 100% intact!
    if idx < n_segs - 1:
        clevis_slot_cut = mk_box(
            (12.0, t_w_next + 4.8, gap_z + 1.2),
            center=(-(0.5 * seg_len + 6.45), 0.0, 0.0),
        )
        core_body = b_diff(core_body, [clevis_slot_cut])

    combined = b_union([core_body, skirt_mesh]) if skirt_mesh is not None else core_body

    tz_tendon = _tail_tendon_z_offset_v10(idx, n_segs)
    if idx == 0:
        cutters = [
            mk_cyl(2.15, h_z + 30.0, center=(x_piv0, 0.0, 10.0), axis="z", sections=18),
            mk_cyl(6.2, 3.0, center=(x_piv0, 0.0, 36.3), axis="z", sections=22),
            mk_cyl(YAW_EAR_RADIAL_CLEAR_R_V15_2, 50.0, center=(x_piv0, 0.0, 9.5), axis="z", sections=36),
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
        cutters.append(mk_cyl(1.65, h_z + 28.0, center=(-seg_len * 0.5 - 6.8, 0, 0), axis="z", sections=14))
    if w_y > 18.0:
        # Self-supporting 50-deg gothic-diamond longitudinal lightening bores along X (0% OH45 on +Y bed!)
        r_lite = min(5.4, max(2.2, w_y * 0.135))
        for sy in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                diam = mk_cyl(r_lite, seg_len + 18.0, center=(0.0, 0.0, 0.0), axis="x", sections=4)
                diam.apply_scale([1.0, 1.15, 0.88])
                diam.apply_translation([0.0, sy * w_y * 0.24, sz * rz * 0.26])
                cutters.append(diam)

    # Crisp flat print-bed plane trim at Y = bed_y
    cutters.append(mk_box((seg_len + 50.0, 20.0, h_z + 40.0), center=(-4.0, bed_y + 10.0, 0.0)))

    return b_diff(combined, cutters)


# ---------------------------------------------------------------------------
# 5C. v18.2 UPGRADE 3: REFINED 3-TOED FOOT PADS, CURVED TALONS & MUSCULAR ANKLE
# ---------------------------------------------------------------------------
def _build_sculpted_3d_toe_v18_2(
    origin_xy: Tuple[float, float],
    ang_deg: float,
    toe_len: float,
    base_w: float,
    base_h: float,
    claw_len: float,
    claw_r: float,
) -> trimesh.Trimesh:
    """
    v18.2 Apex Theropod Digit:
      - Bolder, sleeker raptor/apex phalangeal taper with pronounced knuckle-to-crease sculpt,
        broader flat plantar cushion pads for 20/20 Walk/Run grip, and sleeker sickle-curved talon!
    """
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca
    ox, oy = origin_xy

    stations = [
        (0.00, 0.96, 0.98),
        (0.16, 1.12, 1.16),  # Bold proximal phalangeal knuckle swell
        (0.32, 0.84, 0.86),  # Crisp interphalangeal crease 1
        (0.52, 1.02, 1.06),  # Mid phalangeal knuckle swell
        (0.68, 0.78, 0.80),  # Crisp interphalangeal crease 2
        (0.82, 0.86, 0.88),  # Distal knuckle & claw sheath collar
        (0.94, 0.48, 0.52),  # Sleek apex taper into talon root
    ]
    # Broad flat plantar pad (-0.88..+0.88 at Z=0) tapering into a muscular ridged dorsal crest
    profile_unit = [
        (-0.88, 0.00),
        (0.88,  0.00),
        (0.98,  0.20),
        (0.96,  0.44),
        (0.80,  0.72),
        (0.50,  0.90),
        (0.18,  0.99),
        (0.00,  1.02),
        (-0.18, 0.99),
        (-0.50, 0.90),
        (-0.80, 0.72),
        (-0.96, 0.44),
        (-0.98, 0.20),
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

    # Bolder, sleeker sickle-curved raptorial talon (keeps tip cleanly at Z >= 0.0!)
    claw_root = [ox + toe_len * 0.86 * ca, oy + toe_len * 0.86 * sa, base_h * 0.48]
    talon = mk_claw_or_tooth(
        claw_root,
        [ca, sa, -0.14],
        length=claw_len,
        r_base=claw_r * 0.94,
        curve_vec=(0.0, 0.0, -5.0),
    )
    return b_union([toe_flesh, talon])


def build_v18_2_foot_hub(side: float = 1.0, foot_width_scale: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    Zero-Base-Box Arched Metatarsal Articulated Adult *T. rex* Foot Hub (`10_feet_pair.stl`, <=12% OH45):
      - Powered by `high_tech_theropod_feet_and_joints.build_no_base_articulated_foot_pair("trex_adult", "A")`.
      - High-arched self-supporting gothic-vault instep (`ArchZ > 3.5 mm`), ZERO flat base box!
      - Anatomically raised Hallux (Digit I dewclaw `ID-DN-03 >= 6.5 mm`) + twin rear calcaneal tripod pads!
    """
    return build_no_base_articulated_foot_pair(
        species="trex_adult", variant="A", side=side, leg_scale=leg_scale
    )["foot_hub"]


def build_v18_2_toe_rack(side: float = 1.0, foot_width_scale: float = 1.0) -> trimesh.Trimesh:
    """
    Zero-Base-Box Wide-Splayed 3-Toed Adult *T. rex* Forefoot (`10_feet_pair.stl`, <=12% OH45):
      - Powered by `high_tech_theropod_feet_and_joints.build_no_base_articulated_foot_pair("trex_adult", "A")`.
      - Clears BOTH +45 deg upward heel-off peel AND -42 deg mid-swing downward claw curl with 0.000000 mm^3!
    """
    return build_no_base_articulated_foot_pair(
        species="trex_adult", variant="A", side=side, leg_scale=1.0
    )["toe_rack"]


# ---------------------------------------------------------------------------
# 6. RAW PART CACHE (`_build_v18_2_raw_parts`) & KINEMATIC POSING ENGINE
# ---------------------------------------------------------------------------
def _build_v18_2_raw_parts(p: Dict[str, Any]) -> Dict[str, Any]:
    ls = float(p["leg_scale"])
    fw = float(p["foot_width_scale"])
    rib_n = max(6, min(12, int(p["rib_count"])))
    tail_n = max(6, min(13, int(p.get("tail_segments", TAIL_SEG_COUNT_V18))))
    neck_n = max(4, min(8, int(p.get("neck_segments", NECK_SEG_COUNT_V18))))

    skull_m = build_v18_2_skull_upper(p)
    skull_m.apply_scale(SKULL_SCALE)
    jaw_m = build_v18_2_jaw_lower(p)
    jaw_m.apply_scale(SKULL_SCALE)

    foot_l = build_no_base_articulated_foot_pair(species="trex_adult", variant="A", side=1.0, leg_scale=ls)
    foot_r = build_no_base_articulated_foot_pair(species="trex_adult", variant="A", side=-1.0, leg_scale=ls)

    return {
        "skull_upper": skull_m,
        "jaw_lower": jaw_m,
        "chassis_core": build_v15_2_chassis_core(),
        "neck_swivel_yoke": build_v18_2_neck_swivel_yoke(),
        "neck_thrust_strap": build_v15_1_neck_thrust_strap(),
        "belly_tray": build_v14_1_organic_belly_fairing(),
        "torso_left": build_v18_2_torso_clamshell(1.0, rib_n),
        "torso_right": build_v18_2_torso_clamshell(-1.0, rib_n),
        "arm_l": build_v12_1_forearm(1.0),
        "arm_r": build_v12_1_forearm(-1.0),
        "thigh_l": build_v18_2_femur(1.0, ls),
        "thigh_r": build_v18_2_femur(-1.0, ls),
        "shin_l": build_v18_2_tibia(1.0, ls),
        "shin_r": build_v18_2_tibia(-1.0, ls),
        "metatarsus_l": build_v18_2_metatarsus(1.0, ls),
        "metatarsus_r": build_v18_2_metatarsus(-1.0, ls),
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
        "foot_hub_l": foot_l["foot_hub"],
        "foot_hub_r": foot_r["foot_hub"],
        "toe_rack_l": foot_l["toe_rack"],
        "toe_rack_r": foot_r["toe_rack"],
        "neck_segs": [build_v18_2_neck_segment(i, neck_n) for i in range(neck_n)],
        "tail_segs": [build_v18_2_tail_segment(i, tail_n) for i in range(tail_n)],
        "hip_drive_coupler_l": build_v13_1_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": build_v13_1_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": build_v12_0_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": build_v12_0_hip_bearing_cap(-1.0),
        "coupon": build_v7_2_coupon_varABC(),
    }


def _pose_v18_2_from_state(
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
    tail_pitch_deg: float = 0.0,
    l_hip_splay_deg: float = 0.0,
    r_hip_splay_deg: float = 0.0,
    omni_state: Optional[Dict[str, Any]] = None,
    eye_blink_01: float = 0.0,
    joint_covers: bool = True,
    shock_compression_mm: float = 0.0,
    sprint_pushoff_ext_deg: float = 0.0,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    ls = float(p["leg_scale"])
    neck_n = len(raw["neck_segs"])
    tail_n = len(raw["tail_segs"])
    is_run = (gait_mode == "run")
    is_gait = gait_mode in ("walk", "run")
    is_omni = (gait_mode in POSTURE_MODES) or (omni_state is not None)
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
    T_ny_p = trimesh.transformations.translation_matrix([NECK_YAW_X_V15, 0.0, 0.0])
    R_ny = np.eye(4)
    R_ny[:3, :3] = Rotation.from_euler("z", yoke_yaw_deg, degrees=True).as_matrix()
    neck_yoke_T = body_T @ T_ny_p @ R_ny @ trimesh.transformations.translation_matrix([-NECK_YAW_X_V15, 0.0, 0.0])

    posed: Dict[str, trimesh.Trimesh] = {
        "chassis_core": xf(raw["chassis_core"], body_T),
        "neck_swivel_yoke": xf(raw["neck_swivel_yoke"], neck_yoke_T),
        "neck_thrust_strap": xf(raw["neck_thrust_strap"], neck_yoke_T),
        "belly_tray": xf(raw["belly_tray"], body_T @ trimesh.transformations.translation_matrix([0.0, 0.0, BELLY_MOUNT_Z_V14_1])),
        "torso_left": xf(raw["torso_left"], body_T),
        "torso_right": xf(raw["torso_right"], body_T),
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

    # 6-SEGMENT ORGANIC BALL-AND-SOCKET SPINE WITH FLARED OVERLAPPING SCALE COLLARS
    cur_T = neck_yoke_T @ trimesh.transformations.translation_matrix([NECK_PITCH_X_V15_1, 0.0, NECK_PITCH_Z_V15_1])
    skull_base_pitch = SKULL_BASE_PITCH_WALK_V18 if not is_run else SKULL_BASE_PITCH_RUN_V18
    if is_omni:
        neck_dist = omni_state.get("neck_curl_distribution") if omni_state else None
        posed_neck, cur_T, _neck_omni_meta = apply_omni_neck_pose(
            raw["neck_segs"],
            neck_base_T=cur_T,
            neck_yaw_deg=neck_yaw_deg,
            neck_pitch_deg=neck_pitch_deg,
            species="trex_adult",
            neck_curl_distribution=neck_dist,
            seg_pitch_mm=NECK_SEG_PITCH_MM_V18,
            body_roll_deg=body_roll_deg,
        )
        posed.update(posed_neck)
        head_stab_pitch = 0.0
        head_stab_yaw = 0.0
    else:
        s_base = [-1.8, -0.4, +0.8, +1.8, +2.4, +1.8] if not is_run else [-1.2, 0.0, +0.8, +1.5, +2.0, +1.4]
        if neck_n != 6:
            s_base = list(np.linspace(s_base[0], s_base[-1], neck_n))

        pitch_per_seg = neck_pitch_deg / neck_n
        counter_roll_per_seg = ((-0.75 if is_run else -0.70) * body_roll_deg) / neck_n
        yaw_follow_per_seg = (0.18 * neck_yaw_deg) / neck_n

        wave_pitch_sum = 0.0
        wave_yaw_sum = 0.0
        for i, nseg in enumerate(raw["neck_segs"]):
            f_n = i / max(1, neck_n - 1)
            if is_gait:
                w_yaw_amp = (1.6 if is_run else 1.2) * (0.55 + 0.45 * f_n)
                w_pit_amp = (1.1 if is_run else 0.8) * (0.60 + 0.40 * f_n)
                seg_yaw_wave = w_yaw_amp * math.sin(2.0 * math.pi * ph01 + 0.14 - 0.38 * i)
                seg_pit_wave = w_pit_amp * math.sin(4.0 * math.pi * ph01 - 0.42 * i)
            else:
                seg_yaw_wave = 0.0
                seg_pit_wave = 0.0

            seg_pitch = s_base[i] + pitch_per_seg + seg_pit_wave
            seg_yaw = yaw_follow_per_seg + seg_yaw_wave
            wave_pitch_sum += seg_pit_wave
            wave_yaw_sum += seg_yaw_wave

            R_n = np.eye(4)
            R_n[:3, :3] = Rotation.from_euler("xyz", [counter_roll_per_seg, seg_pitch, seg_yaw], degrees=True).as_matrix()
            cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([NECK_SEG_HALF_PITCH_V18, 0.0, 0.0])
            posed[f"neck_seg_{i}"] = xf(nseg, cur_T)
            cur_T = cur_T @ trimesh.transformations.translation_matrix([NECK_SEG_HALF_PITCH_V18, 0.0, 0.0])

        head_stab_pitch = -0.55 * wave_pitch_sum if is_gait else 0.0
        head_stab_yaw = -0.35 * wave_yaw_sum if is_gait else 0.0

    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler(
        "yz", [skull_base_pitch + head_stab_pitch, head_stab_yaw], degrees=True
    ).as_matrix()
    T_skull = cur_T @ R_sk @ trimesh.transformations.translation_matrix([26.5, 0.0, -14.5])
    posed["skull_upper"] = xf(raw["skull_upper"], T_skull)

    piv_x, piv_z = 2.0 * SKULL_SCALE, 5.0 * SKULL_SCALE
    T_jaw_piv = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", jaw_deg, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
    posed["jaw_lower"] = xf(raw["jaw_lower"], T_jaw)

    # -----------------------------------------------------------------------
    # FIX P1-2: COHERENT 11-SEGMENT TAIL TRAVELING WHIP WAVE + 2-AXIS OMNI CURL
    # -----------------------------------------------------------------------
    use_omni_tail = is_omni or (abs(float(tail_pitch_deg)) > 1e-6)
    if use_omni_tail:
        tail_dist = omni_state.get("tail_curl_distribution") if omni_state else None
        posed_tail, _tail_omni_meta = apply_omni_tail_pose(
            raw["tail_segs"],
            body_T=body_T,
            tail_yaw_deg=tail_yaw_deg,
            tail_pitch_deg=tail_pitch_deg,
            species="trex_adult",
            tail_curl_distribution=tail_dist,
            tail_root_xyz=(TAIL_YAW_X_V15, 0.0, TAIL_YAW_Z_V15),
            tail_0_pivot_offset=TAIL_0_PIVOT_OFFSET_X_V15_1,
            seg_len_base=22.8,
            seg_len_taper=5.6,
            joint_gap=6.8,
        )
        posed.update(posed_tail)
    else:
        t_T = body_T @ trimesh.transformations.translation_matrix([TAIL_YAW_X_V15, 0.0, TAIL_YAW_Z_V15])
        for i, tseg in enumerate(raw["tail_segs"]):
            f = i / max(1, tail_n - 1)
            seg_l = 22.8 - f * 5.6
            if i == 0:
                R_t = np.eye(4)
                R_t[:3, :3] = Rotation.from_euler("z", tail_yaw_deg, degrees=True).as_matrix()
                t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + TAIL_0_PIVOT_OFFSET_X_V15_1), 0.0, 0.0])
                posed[f"tail_seg_{i}"] = xf(tseg, t_T)
                t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0.0, 0.0])
            else:
                # Subtle natural predator dorsal arch camber (gently arched proximal root -> sleek whip tip)
                base_arch_pitch = 0.55 * math.cos(math.pi * f) - 0.55
                if is_gait:
                    wave_amp_y = (3.1 if is_run else 2.4) * (0.45 + 0.55 * f)
                    wave_amp_z = (0.60 if is_run else 0.42) * (0.40 + 0.60 * f)
                    # P1-2 FIX: Negative sine matching tail_seg_0 with progressive phase lag `-0.16 * i`!
                    sway_i = -wave_amp_y * math.sin(2.0 * math.pi * ph01 + 0.12 - 0.16 * i)
                    pitch_i = base_arch_pitch + wave_amp_z * math.sin(4.0 * math.pi * ph01 - 0.36 * i)
                else:
                    sway_i = 0.09 * tail_yaw_deg * (1.0 + 0.45 * f)
                    pitch_i = base_arch_pitch
                R_t = np.eye(4)
                R_t[:3, :3] = Rotation.from_euler("yz", [pitch_i, sway_i], degrees=True).as_matrix()
                t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0.0, 0.0])
                posed[f"tail_seg_{i}"] = xf(tseg, t_T)
                t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0.0, 0.0])

    # SHROUDED 2-DOF LEGS + 45 DEG CAM-SLOT FEET + OMNI HIP SPLAY
    theta_level = -body_pitch_deg
    foot_pitches: Dict[str, float] = {}
    toe_curls: Dict[str, float] = {}
    theta_paras: Dict[str, float] = {}
    slot_radial_errors_mm: List[float] = []
    linkage_closure_errors_mm: List[float] = []
    foot_x_world: Dict[str, float] = {}
    splay_map = {"l": float(l_hip_splay_deg), "r": float(r_hip_splay_deg)}
    v9_leg_xforms: Dict[str, Dict[str, Any]] = {}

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

        leg_splay = splay_map[suffix]
        leg_parts: Dict[str, trimesh.Trimesh] = {}

        T_femur = body_T @ _T_xz_rot(Hx, Hz, hip_ang)
        T_tibia = body_T @ _T_xz_rot(Kx, Kz, tibia_ang)
        v9_leg_xforms[suffix] = {
            "T_femur": T_femur,
            "T_tibia": T_tibia,
            "femur_vec": (FEMUR_VEC[0] * ls, FEMUR_VEC[1] * ls),
            "tibia_vec": (TIBIA_VEC[0] * ls, TIBIA_VEC[1] * ls),
            "y_femur": 0.5 * (Y_FEMUR_IN + Y_FEMUR_OUT_V8_2),
            "y_tibia": 0.5 * (Y_TIBIA_IN + Y_TIBIA_OUT),
        }
        leg_parts[f"thigh_{suffix}"] = xf(raw[f"thigh_{suffix}"], T_femur)
        leg_parts[f"hip_bearing_cap_{suffix}"] = xf(raw[f"hip_bearing_cap_{suffix}"], T_femur)
        leg_parts[f"shin_{suffix}"] = xf(raw[f"shin_{suffix}"], T_tibia)
        leg_parts[f"metatarsus_{suffix}"] = xf(raw[f"metatarsus_{suffix}"], body_T @ _T_xz_rot(Ax, Az, meta_ang))

        leg_parts[f"hip_crank_{suffix}"] = xf(raw[f"hip_crank_{suffix}"], body_T @ _T_xz_rot(Hx, Hz, theta_para))
        leg_parts[f"knee_bellcrank_{suffix}"] = xf(raw[f"knee_bellcrank_{suffix}"], body_T @ _T_xz_rot(Kx, Kz, theta_para))
        leg_parts[f"heel_bellcrank_{suffix}"] = xf(raw[f"heel_bellcrank_{suffix}"], body_T @ _T_xz_rot(Ax, Az, theta_para))

        push_ang = math.degrees(math.atan2(-(Klug_z - Cz), Klug_x - Cx))
        upper_ang = math.degrees(math.atan2(-(U2z - U1z), U2x - U1x))
        lower_ang = math.degrees(math.atan2(-(Frear_z - L1z), Frear_x - L1x))

        leg_parts[f"upper_pushrod_{suffix}"] = xf(raw[f"upper_pushrod_{suffix}"], body_T @ _T_xz_rot(Cx, Cz, push_ang))
        leg_parts[f"upper_para_link_{suffix}"] = xf(raw[f"upper_para_link_{suffix}"], body_T @ _T_xz_rot(U1x, U1z, upper_ang))
        leg_parts[f"lower_para_link_{suffix}"] = xf(raw[f"lower_para_link_{suffix}"], body_T @ _T_xz_rot(L1x, L1z, lower_ang))

        T_ft_j = body_T @ trimesh.transformations.translation_matrix([Fx, side * FOOT_CENTER_Y, Fz])
        R_ft = np.eye(4)
        R_ft[:3, :3] = Rotation.from_euler("xy", [-body_roll_deg, theta_para], degrees=True).as_matrix()
        T_ft = T_ft_j @ R_ft @ trimesh.transformations.translation_matrix([0.0, 0.0, -FOOT_ANKLE_Z])
        leg_parts[f"foot_hub_{suffix}"] = xf(raw[f"foot_hub_{suffix}"], T_ft)

        T_tp = trimesh.transformations.translation_matrix([TOE_HINGE_X, 0.0, TOE_HINGE_Z])
        R_toe = np.eye(4)
        R_toe[:3, :3] = Rotation.from_euler("y", -t_curl, degrees=True).as_matrix()
        T_toe = T_ft @ T_tp @ R_toe @ trimesh.transformations.translation_matrix([-TOE_HINGE_X, 0.0, -TOE_HINGE_Z])
        leg_parts[f"toe_rack_{suffix}"] = xf(raw[f"toe_rack_{suffix}"], T_toe)

        if abs(leg_splay) > 1e-6:
            leg_parts = apply_omni_leg_splay_transform(
                leg_parts,
                body_T=body_T,
                side=side,
                splay_deg=leg_splay,
                species="trex_adult",
            )
            T_ft_j_splayed = apply_omni_leg_splay_transform(
                T_ft_j,
                body_T=body_T,
                side=side,
                splay_deg=leg_splay,
                species="trex_adult",
            )
            leveled_foot = apply_splayed_foot_leveling(
                {f"foot_hub_{suffix}": leg_parts[f"foot_hub_{suffix}"], f"toe_rack_{suffix}": leg_parts[f"toe_rack_{suffix}"]},
                ankle_world_xyz=T_ft_j_splayed[:3, 3],
                body_T=body_T,
                side=side,
                splay_deg=leg_splay,
            )
            leg_parts.update(leveled_foot)
            foot_x_world[suffix] = float(T_ft_j_splayed[0, 3])
        else:
            foot_x_world[suffix] = float(T_ft[0, 3])

        posed.update(leg_parts)

    # SPEC v009: Articulated blinking eyelids + zero-restriction snap-on joint covers & RC oil-shock dampers
    v9_parts = attach_v9_eyelids_and_covers(
        "trex_adult",
        T_skull,
        eye_blink_01=eye_blink_01,
        joint_covers=joint_covers,
        shock_compression_mm=shock_compression_mm,
        leg_transforms=v9_leg_xforms if joint_covers else None,
    )
    for suffix, side in (("l", 1.0), ("r", -1.0)):
        if joint_covers and abs(splay_map[suffix]) > 1e-6:
            v9_lkeys = [k for k in (
                f"v9_hip_thigh_cover_{suffix}",
                f"v9_knee_ankle_cover_{suffix}",
                f"v9_shock_body_{suffix}",
                f"v9_shock_piston_{suffix}",
            ) if k in v9_parts]
            if v9_lkeys:
                splayed_v9 = apply_omni_leg_splay_transform(
                    {k: v9_parts[k] for k in v9_lkeys},
                    body_T=body_T,
                    side=side,
                    splay_deg=splay_map[suffix],
                    species="trex_adult",
                )
                v9_parts.update(splayed_v9)
    posed.update(v9_parts)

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
    tail0_z = float(posed["tail_seg_0"].centroid[2]) - min_ground_z
    tail_end_z = float(posed[f"tail_seg_{tail_n - 1}"].centroid[2]) - min_ground_z

    l_hip_val, l_knee_val, l_meta_val, _, _, _, _ = leg_kin["l"]
    r_hip_val, r_knee_val, r_meta_val, _, _, _, _ = leg_kin["r"]
    base_telemetry = {
        "l_hip_deg": round(float(l_hip_val), 3),
        "r_hip_deg": round(float(r_hip_val), 3),
        "neck_yaw_deg": round(float(neck_yaw_deg), 3),
        "neck_pitch_deg": round(float(neck_pitch_deg), 3),
        "jaw_deg": round(float(jaw_deg), 3),
        "tail_yaw_deg": round(float(tail_yaw_deg), 3),
        "body_heave_mm": round(float(body_bob_z), 3),
        "body_pitch_deg": round(float(body_pitch_deg), 3),
        "body_roll_deg": round(float(body_roll_deg), 3),
        "l_knee_deg": round(float(l_knee_val), 3),
        "r_knee_deg": round(float(r_knee_val), 3),
        "l_ankle_deg": round(float(l_meta_val), 3),
        "r_ankle_deg": round(float(r_meta_val), 3),
        "l_toe_curl_deg": round(float(toe_curls["l"]), 3),
        "r_toe_curl_deg": round(float(toe_curls["r"]), 3),
        "neck_style": "clean_internal_spine",
        "mode": str(gait_mode),
        "variant": "A",
    }
    telemetry = augment_omni_telemetry(
        base_telemetry,
        posture_state=omni_state,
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
        "telemetry": telemetry,
    }
    return posed, meta


def pose_trex_v18_2(
    params: Optional[Dict[str, Any]] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    """Primary v18.2 Apex Final kinematic posing entry point (walk, run, & 5 omni posture modes)."""
    p = {**DEFAULT_V18_2_PARAMS, **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.54 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.54
    ph01 = float(p["gait_phase"]) % 1.0

    raw = raw_cache if raw_cache is not None else _build_v18_2_raw_parts(p)
    eye_blink_override = p.get("eye_blink_01", None)
    joint_covers = bool(p.get("joint_covers", True))

    if gait_mode == "sprint":
        sp_st = compute_full_extension_sprint_kinematics(ph01, "trex_adult", variant="A")
        hip_z = float(sp_st["hip_z_mm"]) * ls
        body_bob_z = float(sp_st["body_heave_mm"]) * ls
        body_pitch_deg = float(sp_st["body_pitch_deg"])
        body_roll_deg = float(sp_st["body_roll_deg"])
        neck_yaw_deg = float(sp_st["neck_yaw_deg"]) if p.get("neck_yaw_deg") is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(sp_st["neck_pitch_deg"]) if p.get("neck_pitch_deg") is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(sp_st["tail_yaw_deg"]) if p.get("tail_yaw_deg") is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(sp_st["tail_pitch_deg"]) if p.get("tail_pitch_deg") is None else float(p["tail_pitch_deg"])
        jaw_deg = float(sp_st["jaw_deg"])
        eye_blink = float(sp_st["eye_blink_01"]) if eye_blink_override is None else float(eye_blink_override)

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [HIP_SHAFT_X - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        leg_kin = {
            "l": compute_sprint_leg_kin_tuple(sp_st, "l"),
            "r": compute_sprint_leg_kin_tuple(sp_st, "r"),
        }
        arm_pitches = {
            "l": round(8.0 - 11.0 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
            "r": round(8.0 + 11.0 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        }
        return _pose_v18_2_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, neck_pitch_deg, jaw_deg, tail_yaw_deg,
            leg_kin, arm_pitches, gait_mode="sprint", ph01=ph01,
            tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=float(sp_st["l_hip_splay_deg"]),
            r_hip_splay_deg=float(sp_st["r_hip_splay_deg"]),
            eye_blink_01=eye_blink,
            joint_covers=joint_covers,
            shock_compression_mm=float(sp_st["shock_compression_mm"]),
            sprint_pushoff_ext_deg=float(sp_st["sprint_pushoff_ext_deg"]),
        )

    if gait_mode in POSTURE_MODES:
        omni_state = compute_omni_posture_state(gait_mode, ph01, species="trex_adult", variant="A")
        hip_z = 186.0 * ls
        body_bob_z = float(omni_state["body_heave_mm"]) * ls
        body_pitch_deg = float(omni_state["body_pitch_deg"])
        body_roll_deg = float(omni_state["body_roll_deg"])
        neck_yaw_deg = float(omni_state["neck_yaw_deg"]) if p.get("neck_yaw_deg") is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(omni_state["neck_pitch_deg"]) if p.get("neck_pitch_deg") is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(omni_state["tail_yaw_deg"]) if p.get("tail_yaw_deg") is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(omni_state["tail_pitch_deg"]) if p.get("tail_pitch_deg") is None else float(p["tail_pitch_deg"])
        jaw_deg = float(omni_state["jaw_deg"])
        l_splay = float(omni_state["l_hip_splay_deg"])
        r_splay = float(omni_state["r_hip_splay_deg"])

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [HIP_SHAFT_X - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        def _omni_leg_kin(hip_deg: float, knee_extra: float) -> Tuple[float, float, float, float, float, bool, float]:
            return compute_omni_leg_kinematics(hip_deg, knee_extra, gait_mode)

        leg_kin = {
            "l": _omni_leg_kin(float(omni_state["l_hip_deg"]), float(omni_state["l_knee_extra_deg"])),
            "r": _omni_leg_kin(float(omni_state["r_hip_deg"]), float(omni_state["r_knee_extra_deg"])),
        }
        arm_pitches = {
            "l": round(2.0 + 6.0 * math.sin(2.0 * math.pi * ph01), 2),
            "r": round(2.0 - 6.0 * math.sin(2.0 * math.pi * ph01), 2),
        }
        return _pose_v18_2_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, neck_pitch_deg, jaw_deg, tail_yaw_deg,
            leg_kin, arm_pitches, gait_mode=gait_mode, ph01=ph01,
            tail_pitch_deg=tail_pitch_deg, l_hip_splay_deg=l_splay, r_hip_splay_deg=r_splay,
            omni_state=omni_state,
            eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
            joint_covers=joint_covers,
        )

    from apex_biomechanics_v10 import compute_v10_gait_state, extract_v10_leg_kin_tuple

    v10_mode = "run" if is_run else "walk"
    v10_duty = None if "duty_factor" not in (params or {}) else duty
    v10_st = compute_v10_gait_state(
        phase=ph01,
        species="trex_adult",
        gait_mode=v10_mode,
        variant="A",
        duty_factor=v10_duty,
        ls=ls,
    )
    hip_z = float(v10_st["hip_z_mm"])
    body_pitch_deg = float(v10_st["body_pitch_deg"])
    body_bob_z = float(v10_st["body_heave_mm"])
    body_roll_deg = float(v10_st["body_roll_deg"])
    gait_neck_yaw = float(v10_st["neck_yaw_deg"])
    gait_tail_yaw = float(v10_st["tail_yaw_deg"])
    gait_neck_pitch = float(v10_st["neck_pitch_deg"])
    gait_tail_pitch = float(v10_st["tail_pitch_deg"])

    # P0-1 FIX: Check `is None` so build_trex_v18_2_assembled_at_phase ALWAYS drives live fluid neck & tail!
    neck_yaw_deg = gait_neck_yaw if p.get("neck_yaw_deg") is None else float(p["neck_yaw_deg"])
    tail_yaw_deg = gait_tail_yaw if p.get("tail_yaw_deg") is None else float(p["tail_yaw_deg"])
    neck_pitch_deg = gait_neck_pitch if p.get("neck_pitch_deg") is None else float(p["neck_pitch_deg"])
    tail_pitch_deg = gait_tail_pitch if p.get("tail_pitch_deg") is None else float(p["tail_pitch_deg"])

    R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    hip_local = np.array([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z], dtype=np.float64)
    hip_rot = R_body @ hip_local
    body_T = np.eye(4)
    body_T[:3, :3] = R_body
    body_T[:3, 3] = [HIP_SHAFT_X - float(hip_rot[0]) + float(v10_st["body_surge_mm"]), 0.0, hip_z + body_bob_z]

    leg_kin: Dict[str, Tuple[float, float, float, float, float, bool, float]] = {
        "l": extract_v10_leg_kin_tuple(v10_st, "l"),
        "r": extract_v10_leg_kin_tuple(v10_st, "r"),
    }

    arm_amp = 10.0 if is_run else 7.0
    arm_base_pitch = 6.0 if is_run else 2.0
    arm_pitches = {
        "l": round(arm_base_pitch - 1.0 * arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        "r": round(arm_base_pitch + 1.0 * arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
    }

    base_jaw = float(p["jaw_open_deg"]) + (5.0 if is_run else 0.0)
    jaw_deg = base_jaw + 2.5 * math.sin(4.0 * math.pi * ph01 - 1.5) + 0.8 * math.sin(2.0 * math.pi * ph01)

    return _pose_v18_2_from_state(
        raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, neck_pitch_deg, jaw_deg, tail_yaw_deg,
        leg_kin, arm_pitches, gait_mode=gait_mode, ph01=ph01,
        tail_pitch_deg=tail_pitch_deg,
        eye_blink_01=float(v10_st["eye_blink_01"]) if eye_blink_override is None else float(eye_blink_override),
        joint_covers=joint_covers,
    )


build_v18_2_posed_parts = pose_trex_v18_2


# ---------------------------------------------------------------------------
# 7. INDIVIDUAL 6-SERVO BENCH TEST API (`build_trex_v18_2_servo_test`)
# ---------------------------------------------------------------------------
def build_trex_v18_2_servo_test(
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    jaw_deg: float = 14.0,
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
    n_pitch = max(-16.0, min(16.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(38.0, float(jaw_deg)))
    t_yaw = max(-20.0, min(20.0, float(tail_yaw_deg)))
    t_pitch = max(-28.0, min(38.0, float(tail_pitch_deg)))
    h_splay = max(0.0, min(18.0, float(hip_splay_deg)))

    p = dict(DEFAULT_V18_2_PARAMS)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else _build_v18_2_raw_parts(p)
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

    posed, meta = _pose_v18_2_from_state(
        raw, p, body_T, 0.0, 0.0, 0.0, hip_z,
        n_yaw, n_pitch, j_deg, t_yaw,
        leg_kin, arm_pitches, gait_mode="bench_test", ph01=0.0,
        tail_pitch_deg=t_pitch, l_hip_splay_deg=h_splay, r_hip_splay_deg=h_splay,
        eye_blink_01=max(0.0, min(1.0, float(eye_blink_01))),
        joint_covers=bool(joint_covers),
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
        "telemetry": meta["telemetry"],
        "servo_angles_deg": {
            "l_hip_deg": l_hip,
            "r_hip_deg": r_hip,
            "neck_yaw_deg": n_yaw,
            "neck_pitch_deg": n_pitch,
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
        "hardware_masses": get_rc_hardware_masses_v15_1(
            meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale
        ),
    }


def build_trex_v18_2_assembled_at_phase(
    phase: float = 0.15,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    eye_blink_01: Optional[float] = None,
    joint_covers: bool = True,
    **kwargs: Any,
) -> Dict[str, Any]:
    p = dict(DEFAULT_V18_2_PARAMS)
    p.update(kwargs)
    if eye_blink_01 is not None:
        p["eye_blink_01"] = max(0.0, min(1.0, float(eye_blink_01)))
    p["joint_covers"] = bool(joint_covers)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.54
    return assemble_v18_2_walker(p, export_plates=False, raw_cache=raw_cache)


# ---------------------------------------------------------------------------
# 8. MULTI-ANGLE PREVIEW RENDERER (`outputs/trex_v18_2_organic_sculpt/preview.png`)
# ---------------------------------------------------------------------------
def render_v18_2_preview_png(
    posed_side: Dict[str, trimesh.Trimesh],
    shift_side: List[float],
    lift_mm_label: float,
    posed_34: Dict[str, trimesh.Trimesh],
    shift_34: List[float],
    posed_gait_seq: List[Tuple[str, Dict[str, trimesh.Trimesh], List[float]]],
    out_path: Path,
) -> None:
    color_map_organic = {
        "neck_swivel_yoke": (88, 110, 84),
        "neck_thrust_strap": (76, 96, 72),
        "upper_pushrod": (118, 134, 102),
        "hip_crank": (112, 128, 96),
        "knee_bellcrank": (106, 124, 96),
        "upper_para_link": (114, 130, 98),
        "lower_para_link": (110, 126, 96),
        "heel_bellcrank": (104, 120, 92),
        "thigh": (106, 128, 98),
        "shin": (114, 136, 106),
        "metatarsus": (108, 126, 100),
        "hip_drive_coupler": (148, 158, 134),
        "hip_bearing_cap": (124, 140, 118),
        "foot_hub": (92, 118, 90),
        "toe_rack": (72, 138, 102),
        "chassis_core": (62, 76, 62),
        "belly_tray": (96, 118, 88),
        "torso": (102, 126, 94),
        "skull_upper": (116, 138, 104),
        "jaw_lower": (94, 114, 84),
        "neck_seg": (106, 130, 98),
        "tail_seg": (96, 116, 88),
        "arm": (132, 156, 118),
    }

    def _part_color(name: str) -> Tuple[int, int, int]:
        for k, rgb in color_map_organic.items():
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

        all_v = np.vstack([
            np.einsum("ij,kj->ik", np.asarray(m.vertices, dtype=np.float64) + shift, R)
            for m in posed_dict.values()
        ])
        x0, x1 = float(all_v[:, 0].min()) - 10.0, float(all_v[:, 0].max()) + 10.0
        z0 = -6.0 if (draw_ground and rot_cam is None) else float(all_v[:, 2].min()) - 10.0
        z1 = float(all_v[:, 2].max()) + 14.0

        img = Image.new("RGB", (w, h), (15, 23, 42))
        draw = ImageDraw.Draw(img)
        scale = min((w - 36) / max(1e-3, x1 - x0), (h - 78) / max(1e-3, z1 - z0))
        ox = 18.0 + 0.5 * ((w - 36) - (x1 - x0) * scale) - x0 * scale
        oy = h - 26.0 + z0 * scale

        if draw_ground and rot_cam is None:
            gz = int(round(oy - 0.0 * scale))
            if 40 < gz < h - 5:
                draw.line([(12, gz), (w - 12, gz)], fill=(51, 65, 85), width=2)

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

        draw.rectangle([(0, 0), (w, 44)], fill=(15, 23, 42))
        draw.text((12, 8), title, fill=(248, 250, 252))
        draw.text((12, 25), sub_label, fill=(148, 163, 184))
        return img

    p_side = _render_panel(
        posed_side, shift_side, 760, 520,
        f"1. SIDE PROFILE: T-REX v18.2 ORGANIC SCULPT (+{lift_mm_label:.1f} MM HIGH-LIFT STRIDE)",
        "Flared Overlapping Tail & Neck Scale Collars | Refined 3-Toed Talons & Muscular Ankle",
        rot_cam=None, draw_ground=True,
    )
    R_34 = Rotation.from_euler("xz", [-32.0, -28.0], degrees=True).as_matrix()
    p_34 = _render_panel(
        posed_34, shift_34, 760, 520,
        "2. 3/4 VIEW: CONTINUOUS TAIL COLLARS + LIVE FLUID NECK (+20 YAW, +10 PITCH)",
        "Zero Tail Slits | >=185 mm2 Neck Bed | Bell-Mouthed 04b Fairleads | Shrouded Legs",
        rot_cam=R_34, draw_ground=False,
    )
    R_front = Rotation.from_euler("z", 90.0, degrees=True).as_matrix()
    p_front = _render_panel(
        posed_side, shift_side, 480, 520,
        "3. FRONT VIEW: APEX PROFILE",
        "Chiseled Premaxilla Snout | Shrouded Legs | <=165 mm Y",
        rot_cam=R_front, draw_ground=False,
    )

    seq_w = 500
    seq_h = 320
    seq_panels = []
    for label, g_posed, g_shift in posed_gait_seq:
        seq_panels.append(
            _render_panel(
                g_posed, g_shift, seq_w, seq_h,
                f"GAIT SEQUENCE: {label}",
                "Live Neck/Tail Sway | Coherent Tail Whip Wave | 0.000 mm Surge",
                rot_cam=None, draw_ground=True,
            )
        )

    canvas = Image.new("RGB", (2000, 840), (15, 23, 42))
    canvas.paste(p_side, (0, 0))
    canvas.paste(p_34, (760, 0))
    canvas.paste(p_front, (1520, 0))
    for k, sp in enumerate(seq_panels[:4]):
        canvas.paste(sp, (k * seq_w, 520))

    draw = ImageDraw.Draw(canvas)
    draw.line([(760, 0), (760, 520)], fill=(51, 65, 85), width=2)
    draw.line([(1520, 0), (1520, 520)], fill=(51, 65, 85), width=2)
    draw.line([(0, 520), (2000, 520)], fill=(51, 65, 85), width=2)
    for k in range(1, 4):
        draw.line([(k * seq_w, 520), (k * seq_w, 840)], fill=(51, 65, 85), width=2)
    canvas.save(str(out_path))


# ---------------------------------------------------------------------------
# 9. FULL ASSEMBLY + STRICT 15-PLATE EXPORT (.stl + .3mf)
# ---------------------------------------------------------------------------
def assemble_v18_2_walker(
    params: Optional[Dict[str, Any]] = None,
    export_plates: bool = False,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    posed, meta = pose_trex_v18_2(params, raw_cache=raw_cache)
    p = meta["parameters"]
    sc = float(p["scale"])
    raw = meta["raw"]
    tail_n = meta["tail_n"]
    neck_n = meta["neck_n"]

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(sc - 1.0) > 1e-4:
        full.apply_scale(sc)
    b_pre = full.bounds
    pre_min_z = float(b_pre[0][2])
    gm_norm = str(p.get("gait_mode", "walk")).lower()
    is_dynamic_gait = (gm_norm in ("walk", "run", "sprint")) and (not export_plates) and (not bool(p.get("bed_snap", False)))
    bed_shift_z = (-pre_min_z if pre_min_z < 0.0 else 0.0) if is_dynamic_gait else (-pre_min_z)
    bed_shift_mm = [REF_SHIFT_X_V15 * sc, REF_SHIFT_Y_V15 * sc, bed_shift_z]
    full.apply_translation(bed_shift_mm)
    if isinstance(meta.get("telemetry"), dict):
        meta["telemetry"]["bed_shift_z_mm"] = round(float(bed_shift_z), 4)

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
            ("trex_v18_2_00_coupon_varABC.stl",           1, place_on_bed(raw["coupon"])),
            ("trex_v18_2_01_skull_upper.stl",             1, place_on_bed(raw["skull_upper"].copy().apply_transform(rot_y_neg), flat_trim_mm=0.0)),
            ("trex_v18_2_02_jaw_lower.stl",               1, place_on_bed(raw["jaw_lower"], flat_trim_mm=0.0)),
            ("trex_v18_2_03_neck_pack.stl",               neck_n, pack_row([ns.copy() for ns in raw["neck_segs"]], gap=8.0, cols=3, flat_trim=0.0)),
            ("trex_v18_2_04_chassis_core.stl",            3, pack_row([
                raw["chassis_core"].copy(),
                raw["neck_swivel_yoke"].copy().apply_transform(rot_x_180),
                raw["neck_thrust_strap"].copy(),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v18_2_05_torso_clamshells_L_R.stl",    2, pack_row([
                raw["torso_left"].copy().apply_transform(rot_y_neg),
                raw["torso_right"].copy().apply_transform(rot_y_neg),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v18_2_06_forearms_pair.stl",           2, pack_row([
                raw["arm_l"].copy().apply_transform(rot_x_neg),
                raw["arm_r"].copy().apply_transform(rot_x_pos),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            # Print thighs, tibiae & metatarsi flat on their medial faces so sculpted outer muscular cowls build upward with 0% OH45!
            ("trex_v18_2_07_thighs_pair.stl",             2, pack_row([
                raw["thigh_l"].copy().apply_transform(rot_x_pos),
                raw["thigh_r"].copy().apply_transform(rot_x_neg),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v18_2_08_tibia_metatarsus_pair.stl",   4, pack_row([
                raw["shin_l"].copy().apply_transform(rot_x_pos),
                raw["shin_r"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_l"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_r"].copy().apply_transform(rot_x_neg),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v18_2_09_internal_linkages_plate.stl", 13, pack_row(linkage_kit_meshes, gap=7.0, cols=3, flat_trim=0.0)),
            ("trex_v18_2_10_feet_pair.stl",               4, pack_row([
                raw["foot_hub_l"].copy(),
                raw["foot_hub_r"].copy(),
                raw["toe_rack_l"].copy(),
                raw["toe_rack_r"].copy(),
            ], gap=10.0, cols=2)),
            ("trex_v18_2_11_tail_segments.stl",           tail_n, pack_row([ts.copy().apply_transform(rot_x_neg) for ts in raw["tail_segs"]], gap=6.0, cols=4, flat_trim=0.4)),
            ("trex_v18_2_12_belly_tray.stl",              1, place_on_bed(raw["belly_tray"].copy(), flat_trim_mm=0.0)),
            ("trex_v18_2_13_hip_drive_couplers.stl",      2, pack_row([
                raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos),
                raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v18_2_14_hip_bearing_caps.stl",        2, pack_row([
                raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos),
            ], gap=10.0, cols=2, flat_trim=0.0)),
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

        full.export(str(OUT / "trex_v18_2_assembled.stl"))

        posed_lift, meta_lift = pose_trex_v18_2(
            {"gait_mode": "walk", "gait_phase": 0.835, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0},
            raw_cache=raw,
        )
        full_lift = trimesh.util.concatenate(list(posed_lift.values()))
        shift_lift = [REF_SHIFT_X_V15, REF_SHIFT_Y_V15, -float(full_lift.bounds[0][2])]

        bench_34 = build_trex_v18_2_servo_test(
            l_hip_deg=12.0, r_hip_deg=-12.0,
            neck_yaw_deg=20.0, neck_pitch_deg=10.0, jaw_deg=20.0, tail_yaw_deg=-18.0,
            raw_cache=raw,
        )

        gait_seq = []
        for g_label, g_ph in [("WALK ph=0.00 (STANCE)", 0.00), ("WALK ph=0.25 (PUSH-OFF)", 0.25), ("WALK ph=0.50 (CROSSOVER)", 0.50), ("WALK ph=0.835 (HIGH-LIFT)", 0.835)]:
            gp, _ = pose_trex_v18_2({"gait_mode": "walk", "gait_phase": g_ph}, raw_cache=raw)
            gf = trimesh.util.concatenate(list(gp.values()))
            gs = [REF_SHIFT_X_V15, REF_SHIFT_Y_V15, -float(gf.bounds[0][2])]
            gait_seq.append((g_label, gp, gs))

        render_v18_2_preview_png(
            posed_lift, shift_lift, float(meta_lift["swing_lift_mm"]),
            bench_34["posed"], bench_34["bed_shift_mm"],
            gait_seq,
            OUT / "preview.png",
        )

    pelvis_x_after_shift = meta["pelvis_hip_x_world_mm"] * sc + bed_shift_mm[0]
    return {
        "mesh": full,
        "posed": posed,
        "raw": raw,
        "parameters": p,
        "gait_mode": meta["gait_mode"],
        "telemetry": meta["telemetry"],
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
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V18_2,
    }


# ---------------------------------------------------------------------------
# 10. STRICT SPEC v005 HARD-GATE VERIFICATION SUITE (INCL. P0-1 & P0-2 GATES!)
# ---------------------------------------------------------------------------
def run_spec_v005_verification(res_export: Dict[str, Any]) -> Dict[str, Any]:
    print("\n--- Running STRICT v18.2 SPEC v005 VERIFICATION (ALL HARD GATES + P0-1/P0-2/P1-1..4) ---")

    plates = res_export["plates"]
    raw0 = res_export["raw"]
    g1_wt = all(r["watertight"] for r in plates)
    g1_240 = all(r["safe_240_margin"] for r in plates)
    g1_voids = sum(r["sealed_negative_voids"] for r in plates)
    g1_float = sum(r["floating_components"] for r in plates)
    g1_comp = all(r["actual_components"] == r["expected_components"] for r in plates)
    g1_bed = min(r["min_component_bed_mm2"] for r in plates)
    g1_max_oh45 = max(r["oh45_pct"] for r in plates)
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)

    p01 = next(r for r in plates if "01_skull_upper" in r["file"])
    p02 = next(r for r in plates if "02_jaw_lower" in r["file"])
    p03 = next(r for r in plates if "03_neck_pack" in r["file"])
    p04 = next(r for r in plates if "04_chassis_core" in r["file"])
    p05 = next(r for r in plates if "05_torso_clamshells" in r["file"])
    p07 = next(r for r in plates if "07_thighs_pair" in r["file"])
    p08 = next(r for r in plates if "08_tibia_metatarsus" in r["file"])
    p09 = next(r for r in plates if "09_internal_linkages" in r["file"])
    p10 = next(r for r in plates if "10_feet_pair" in r["file"])
    p11 = next(r for r in plates if "11_tail_segments" in r["file"])
    p12 = next(r for r in plates if "12_belly_tray" in r["file"])
    p13 = next(r for r in plates if "13_hip_drive_couplers" in r["file"])
    p14 = next(r for r in plates if "14_hip_bearing_caps" in r["file"])

    skull_unscaled = build_v18_2_skull_upper(DEFAULT_V18_2_PARAMS)
    skull_roof_wall_mm = _measure_skull_roof_wall_mm(skull_unscaled)

    # SPEC v006 [GATE:CRANIAL_ROOF_AND_OCCIPITAL_WALL]: Multi-point probe grid on scaled skull_upper
    def _measure_solid_wall_mm_v18(
        mesh_obj: trimesh.Trimesh,
        probe_box: trimesh.Trimesh,
        axis_idx: int,
        cross_area_mm2: float = 0.04,
    ) -> float:
        inter = trimesh.boolean.intersection([mesh_obj, probe_box], engine="manifold")
        if len(inter.faces) == 0:
            return 0.0
        span = float(inter.bounds[1][axis_idx] - inter.bounds[0][axis_idx])
        vol_thick = abs(float(inter.volume)) / cross_area_mm2
        return round(min(span, vol_thick), 4)

    skull_scaled = raw0["skull_upper"]
    jaw_pocket_z_top_s = 35.25 * SKULL_SCALE
    jaw_ear_x_rear_s = -20.5 * SKULL_SCALE
    jaw_ear_z_s = 28.0 * SKULL_SCALE
    roof_grid_samples = []
    for px in np.linspace(-15.4 * SKULL_SCALE, 7.4 * SKULL_SCALE, 9):
        for py in (-5.5, 0.0, 5.5):
            probe = mk_box((0.2, 0.2, 22.0), center=(float(px), float(py), jaw_pocket_z_top_s + 11.0))
            roof_grid_samples.append(_measure_solid_wall_mm_v18(skull_scaled, probe, axis_idx=2))
    skull_roof_grid_min_mm = min(roof_grid_samples) if roof_grid_samples else 0.0

    occ_grid_samples = []
    for py in (-5.5, 0.0, 5.5):
        for pz in (jaw_ear_z_s - 1.5, jaw_ear_z_s, jaw_ear_z_s + 1.5, jaw_ear_z_s + 5.0):
            probe = mk_box((12.0, 0.2, 0.2), center=(jaw_ear_x_rear_s - 6.0, float(py), float(pz)))
            occ_grid_samples.append(_measure_solid_wall_mm_v18(skull_scaled, probe, axis_idx=0))
    skull_occipital_behind_jaw_mm = min(occ_grid_samples) if occ_grid_samples else 0.0
    skull_roof_ok = (skull_roof_wall_mm >= 2.0) and (skull_roof_grid_min_mm >= 2.0) and (skull_occipital_behind_jaw_mm >= 2.0)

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

    # Measure true standing neutral assembled lateral width (zero body roll, straight neck & tail)
    neutral_stand = build_trex_v18_2_servo_test(raw_cache=raw0)
    assembled_width_y_mm = round(float(neutral_stand["mesh"].bounding_box.extents[1]), 1)
    print(
        f"[GATE 1] Plates={len(plates)} | wt={g1_wt} | <=240mm={g1_240} | voids={g1_voids} | "
        f"float={g1_float} | exact_comp={g1_comp} | min_bed={g1_bed:.1f}mm2 | max_oh45={g1_max_oh45:.2f}% (<=12%) | 100%_DFM={dfm100_cnt}/15\n"
        f"   p01_skull:    oh45={p01['oh45_pct']:.2f}% | mass={p01['dfm_printed_grams']:.1f}g | roof_over_MG90S={skull_roof_grid_min_mm:.2f}mm (>=2.0) | occipital={skull_occipital_behind_jaw_mm:.2f}mm (>=2.0) | dfm={p01['dfm_score_pct']:.1f}%\n"
        f"   tall_shells:  count={len(tall_shell_beds)} | min_bed={tall_shell_min_bed_mm2:.1f}mm2 (>=150.0) | PASS={tall_shell_bed_ok}\n"
        f"   p03_neck6:    comp={p03['actual_components']}/{p03['expected_components']} | min_bed={p03['min_component_bed_mm2']:.1f}mm2 (>=185) | oh45={p03['oh45_pct']:.2f}% | mass={p03['dfm_printed_grams']:.1f}g | dfm={p03['dfm_score_pct']:.1f}%\n"
        f"   p04_3piece:   comp={p04['actual_components']}/{p04['expected_components']} | min_bed={p04['min_component_bed_mm2']:.1f}mm2 | oh45={p04['oh45_pct']:.2f}%\n"
        f"   p05_torso:    min_bed={p05['min_component_bed_mm2']:.1f}mm2 | oh45={p05['oh45_pct']:.2f}% | dfm={p05['dfm_score_pct']:.1f}%\n"
        f"   p07_thighs:   oh45={p07['oh45_pct']:.2f}% | dfm={p07['dfm_score_pct']:.1f}%\n"
        f"   p08_tib_meta: oh45={p08['oh45_pct']:.2f}% | dfm={p08['dfm_score_pct']:.1f}%\n"
        f"   p11_tail11:   oh45={p11['oh45_pct']:.2f}% | mass={p11['dfm_printed_grams']:.1f}g | dfm={p11['dfm_score_pct']:.1f}%\n"
        f"   bbox_mm:      {res_export['bbox_mm']} (lateral_Y={assembled_width_y_mm:.1f} mm <= 165.0 mm)"
    )

    # P0-1 VERIFICATION: Live Fluid Neck & Tail in `build_trex_v18_2_assembled_at_phase` (Walk & Run!)
    live_sway_check: Dict[str, Any] = {}
    for mode_chk in ("walk", "run"):
        ny_vals, np_vals, ty_vals, jw_vals = [], [], [], []
        for k in range(12):
            r_k = build_trex_v18_2_assembled_at_phase(phase=k / 12.0, scale=1.0, gait_mode=mode_chk, raw_cache=raw0)
            t_k = r_k["telemetry"]
            ny_vals.append(t_k["neck_yaw_deg"])
            np_vals.append(t_k["neck_pitch_deg"])
            ty_vals.append(t_k["tail_yaw_deg"])
            jw_vals.append(t_k["jaw_deg"])
        live_sway_check[mode_chk] = {
            "neck_yaw_range": [round(min(ny_vals), 3), round(max(ny_vals), 3)],
            "neck_pitch_range": [round(min(np_vals), 3), round(max(np_vals), 3)],
            "tail_yaw_range": [round(min(ty_vals), 3), round(max(ty_vals), 3)],
            "jaw_range": [round(min(jw_vals), 3), round(max(jw_vals), 3)],
        }
    p0_1_live_sway_pass = all(
        (max(abs(v) for v in live_sway_check[m]["neck_yaw_range"]) >= 10.0)
        and (max(abs(v) for v in live_sway_check[m]["neck_pitch_range"]) >= 1.0)
        and (max(abs(v) for v in live_sway_check[m]["tail_yaw_range"]) >= 10.0)
        for m in ("walk", "run")
    )
    print(f"[P0-1 LIVE SWAY] Walk={live_sway_check['walk']} | Run={live_sway_check['run']} | PASS={p0_1_live_sway_pass}")

    # GATE 2: Negative-cutter pairwise collision inside 04a_chassis_core (ALL 7 bays!)
    named_cutters = get_v15_2_chassis_core_named_cutters()
    c_names = list(named_cutters.keys())
    neg_collisions = []
    for i in range(len(c_names)):
        for j in range(i + 1, len(c_names)):
            vol = _mesh_inter_vol(named_cutters[c_names[i]], named_cutters[c_names[j]])
            if vol > 1e-4:
                neg_collisions.append({"pair": [c_names[i], c_names[j]], "vol_mm3": vol})
    neg_max_mm3 = max((c["vol_mm3"] for c in neg_collisions), default=0.0)
    print(f"[GATE 2] Negative-Cutter Collision (7 Bays in 04a): {neg_max_mm3:.6f} mm^3 ({len(neg_collisions)} pairs)")

    # GATE 2B: Literal 69.0 x 35.0 x 18.0 mm rigid 2S 1500mAh LiPo box collision test
    chassis_raw = raw0["chassis_core"]
    belly_in_body = raw0["belly_tray"].copy()
    belly_in_body.apply_translation([0.0, 0.0, BELLY_MOUNT_Z_V14_1])
    chassis_belly_union = b_union([chassis_raw, belly_in_body])
    lipo_test_box = mk_box(LIPO_SIZE_MM, center=LIPO_CENTER_BODY_MM)
    lipo_fit_collision_mm3 = _mesh_inter_vol(lipo_test_box, chassis_belly_union)
    print(f"[GATE 2B] Rigid 2S 1500mAh LiPo (69x35x18mm) Fit Collision: {lipo_fit_collision_mm3:.6f} mm^3")

    # GATE 2C: AUTOMATED 6-SERVO PHYSICAL FIT + 4x SOLID NECK PITCH BORES + EXTREME YAW CLEARANCE
    servos_3d = build_v15_1_real_servo_envelopes()
    body_shells_all = {
        "04a_chassis_core": raw0["chassis_core"],
        "04b_neck_swivel_yoke": raw0["neck_swivel_yoke"],
        "04c_neck_thrust_strap": raw0["neck_thrust_strap"],
        "05_torso_left": raw0["torso_left"],
        "05_torso_right": raw0["torso_right"],
    }
    body_shells_no_04b = {k: v for k, v in body_shells_all.items() if k != "04b_neck_swivel_yoke"}

    gate2c_hits: List[Dict[str, Any]] = []
    g2c_jaw_dynamic_mm3: Dict[str, float] = {}
    for sname, sdict in servos_3d.items():
        if sname == "jaw_mg90s":
            vol = _mesh_inter_vol(sdict["body_ears"], raw0["skull_upper"])
            if vol > 1e-4:
                gate2c_hits.append({"servo": sname, "part": "body_ears", "target": "01_skull_upper", "vol_mm3": vol})
            # SPEC v006 [GATE:DYNAMIC_JAW_SERVO_SWEEP]: jaw_mg90s vs moving 02_jaw_lower across 0/5/14/25/38 deg == 0.000000 mm^3!
            piv_x_s, piv_z_s = 2.0 * SKULL_SCALE, 5.0 * SKULL_SCALE
            T_jp = trimesh.transformations.translation_matrix([piv_x_s, 0.0, piv_z_s])
            T_jn = trimesh.transformations.translation_matrix([-piv_x_s, 0.0, -piv_z_s])
            for j_ang in (0.0, 5.0, 14.0, 25.0, 38.0):
                R_j = np.eye(4)
                R_j[:3, :3] = Rotation.from_euler("y", j_ang, degrees=True).as_matrix()
                jaw_rot = raw0["jaw_lower"].copy()
                jaw_rot.apply_transform(T_jp @ R_j @ T_jn)
                j_vol = _mesh_inter_vol(sdict["body_ears"], jaw_rot)
                g2c_jaw_dynamic_mm3[f"{int(j_ang)}deg"] = round(j_vol, 6)
                if j_vol > 1e-4:
                    gate2c_hits.append({"servo": sname, "part": "body_ears", "target": f"02_jaw_lower_{int(j_ang)}deg", "vol_mm3": j_vol})
            continue
        for sh_name, sh_mesh in body_shells_all.items():
            vol = _mesh_inter_vol(sdict["body_ears"], sh_mesh)
            if vol > 1e-4:
                gate2c_hits.append({"servo": sname, "part": "body_ears", "target": sh_name, "vol_mm3": vol})
        if "horn" in sdict:
            horn_targets = body_shells_no_04b if sname == "neck_yaw_mg996r" else body_shells_all
            for sh_name, sh_mesh in horn_targets.items():
                vol = _mesh_inter_vol(sdict["horn"], sh_mesh)
                if vol > 1e-4:
                    gate2c_hits.append({"servo": sname, "part": "horn", "target": sh_name, "vol_mm3": vol})
        if "tendons" in sdict:
            vol_t = _mesh_inter_vol(sdict["tendons"], servos_3d["neck_yaw_mg996r"]["body_ears"])
            if vol_t > 1e-4:
                gate2c_hits.append({"servo": sname, "part": "tendons", "target": "neck_yaw_mg996r", "vol_mm3": vol_t})

    extreme_yaw_ear_checks: Dict[str, float] = {}
    for ang_deg in (-22.0, 22.0):
        T_p = trimesh.transformations.translation_matrix([NECK_YAW_X_V15, 0.0, 0.0])
        R_p = np.eye(4)
        R_p[:3, :3] = Rotation.from_euler("z", ang_deg, degrees=True).as_matrix()
        T_y = T_p @ R_p @ trimesh.transformations.translation_matrix([-NECK_YAW_X_V15, 0.0, 0.0])
        yoke_rot = raw0["neck_swivel_yoke"].copy()
        yoke_rot.apply_transform(T_y)
        vol_y = _mesh_inter_vol(yoke_rot, servos_3d["neck_yaw_mg996r"]["body_ears"])
        extreme_yaw_ear_checks[f"04b_yaw_{ang_deg:+.0f}_vs_neck_yaw_mg996r"] = vol_y
        if vol_y > 1e-6:
            gate2c_hits.append({"servo": "neck_yaw_mg996r", "part": f"04b_yaw_{ang_deg:+.0f}", "target": "body_ears", "vol_mm3": vol_y})

    for ang_deg in (-20.0, 20.0):
        T_tp = trimesh.transformations.translation_matrix([TAIL_YAW_X_V15, 0.0, TAIL_YAW_Z_V15])
        R_tp = np.eye(4)
        R_tp[:3, :3] = Rotation.from_euler("z", ang_deg, degrees=True).as_matrix()
        T_t0 = T_tp @ R_tp @ trimesh.transformations.translation_matrix([-(11.4 + TAIL_0_PIVOT_OFFSET_X_V15_1), 0.0, 0.0])
        t0_rot = raw0["tail_segs"][0].copy()
        t0_rot.apply_transform(T_t0)
        vol_t0 = _mesh_inter_vol(t0_rot, servos_3d["tail_yaw_mg996r"]["body_ears"])
        extreme_yaw_ear_checks[f"tail0_yaw_{ang_deg:+.0f}_vs_tail_yaw_mg996r"] = vol_t0
        if vol_t0 > 1e-6:
            gate2c_hits.append({"servo": "tail_yaw_mg996r", "part": f"tail0_yaw_{ang_deg:+.0f}", "target": "body_ears", "vol_mm3": vol_t0})

    np_x, _, np_z = NECK_PITCH_SERVO_CENTER_XYZ_V15_1
    neck_pitch_4x_bores_mm3: Dict[str, float] = {}
    for x_tag, ex in [("rear", np_x - 5.0), ("front", np_x + 5.0)]:
        for z_tag, ez in [("lo", np_z - 24.4), ("hi", np_z + 24.4)]:
            ann_out = mk_cyl(4.2, 6.0, center=(ex, 8.0, ez), axis="y", sections=24)
            ann_in = mk_cyl(1.3, 7.0, center=(ex, 8.0, ez), axis="y", sections=18)
            annulus = b_diff(ann_out, [ann_in])
            neck_pitch_4x_bores_mm3[f"neck_pitch_{x_tag}_{z_tag}"] = round(_mesh_inter_vol(chassis_raw, annulus), 2)

    bores_4x_pass = all(v >= 80.0 for v in neck_pitch_4x_bores_mm3.values())
    yaw_ear_pass = all(v == 0.0 for v in extreme_yaw_ear_checks.values())
    g2c_jaw_dyn_max = max(g2c_jaw_dynamic_mm3.values(), default=0.0)
    gate2c_max_mm3 = max((h["vol_mm3"] for h in gate2c_hits), default=0.0)
    gate2c_pass = (gate2c_max_mm3 == 0.0) and (g2c_jaw_dyn_max == 0.0) and bores_4x_pass and yaw_ear_pass
    print(
        f"[GATE 2C] 6-Servo Physical Fit + Dynamic Jaw (0/5/14/25/38 deg): max={gate2c_max_mm3:.6f} mm^3 ({len(gate2c_hits)} hits) | jaw_dyn={g2c_jaw_dynamic_mm3} | PASS={gate2c_pass}\n"
        f"   Neck-Pitch 4x M2.5 Solid PLA (>=80mm3): min={min(neck_pitch_4x_bores_mm3.values()):.1f} mm^3 | PASS={bores_4x_pass}\n"
        f"   Extreme-Yaw Clearance (0.000000):       max={max(extreme_yaw_ear_checks.values()):.6f} mm^3 | PASS={yaw_ear_pass}"
    )

    # GATE 2D: Swept Servo Insertion-Path Check
    sweep_steps_mm = [round(float(d), 3) for d in np.linspace(0.0, 70.0, 12)]
    gate2d_step_vols: Dict[str, float] = {}
    for d in sweep_steps_mm:
        s_np = servos_3d["neck_pitch_mg996r"]["body_ears"].copy()
        s_np.apply_translation([0.0, +d, 0.0])
        gate2d_step_vols[f"neck_pitch_dy_+{d:05.2f}mm"] = _mesh_inter_vol(s_np, chassis_raw)
        s_ny = servos_3d["neck_yaw_mg996r"]["body_ears"].copy()
        s_ny.apply_translation([0.0, 0.0, +d])
        gate2d_step_vols[f"neck_yaw_dz_+{d:05.2f}mm"] = _mesh_inter_vol(s_ny, chassis_raw)
        s_ty = servos_3d["tail_yaw_mg996r"]["body_ears"].copy()
        s_ty.apply_translation([0.0, 0.0, +d])
        gate2d_step_vols[f"tail_yaw_dz_+{d:05.2f}mm"] = _mesh_inter_vol(s_ty, chassis_raw)
    gate2d_max_mm3 = max(gate2d_step_vols.values()) if gate2d_step_vols else 0.0
    gate2d_pass = (gate2d_max_mm3 == 0.0)
    print(f"[GATE 2D] Swept Servo Insertion: max={gate2d_max_mm3:.6f} mm^3 | PASS={gate2d_pass}")

    # GATE 4B: Solid Arc Walls & Open Slot Channel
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
    print(f"[GATE 4B] Arc Slot Solid Walls & Open Channel: PASS={gate4b_pass}")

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

    # GATE 3: Positive assembled pairwise collision across ALL shells (8 Walk + 8 Run phases)
    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.835, 0.92]
    pos_collisions_walk = []
    pos_collisions_run = []
    max_closure_err = 0.0
    for mode_name, hit_list in [("walk", pos_collisions_walk), ("run", pos_collisions_run)]:
        for ph in audit_phases:
            posed_p, meta_p = pose_trex_v18_2({"gait_phase": ph, "gait_mode": mode_name}, raw_cache=raw0)
            max_closure_err = max(max_closure_err, meta_p["max_linkage_closure_err_mm"])
            for h in _pairwise_collisions(posed_p, f"{mode_name}_ph{ph}"):
                hit_list.append({"mode": mode_name, "phase": ph, "pair": h["pair"], "vol_mm3": h["vol_mm3"]})
    pos_walk_max = max((c["vol_mm3"] for c in pos_collisions_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_collisions_run), default=0.0)
    print(
        f"[GATE 3] Positive Assembled Collision (8 phases x all shells):\n"
        f"   WALK: {pos_walk_max:.6f} mm^3 ({len(pos_collisions_walk)} hits)\n"
        f"   RUN:  {pos_run_max:.6f} mm^3 ({len(pos_collisions_run)} hits) | closure_err={max_closure_err:.6f}mm"
    )
    for h in (pos_collisions_walk + pos_collisions_run)[:15]:
        print(f"   COLLISION [{h['mode']}]: ph={h['phase']} {h['pair']} vol={h['vol_mm3']} mm^3")

    # GATE 3C: AUTOMATED 6-SERVO BENCH SWEEP COLLISION CHECK (17 EXTREME POSES: +-22 YAW x +-16 PITCH!)
    bench_poses = [
        ("neutral_jaw14",        dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_m28",            dict(l_hip_deg=-28.0, r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_p25",            dict(l_hip_deg=25.0,  r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("r_hip_m28",            dict(l_hip_deg=0.0,   r_hip_deg=-28.0, neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("r_hip_p25",            dict(l_hip_deg=0.0,   r_hip_deg=25.0,  neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_pitch_p16",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=16.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_pitch_m16",       dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=-16.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22_pit_p16", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=16.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22_pit_p16", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=16.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22_pit_m16", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=-16.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22_pit_m16", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=-16.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("jaw_closed_0",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=0.0,  tail_yaw_deg=0.0)),
        ("jaw_open_38",          dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=38.0, tail_yaw_deg=0.0)),
        ("tail_yaw_p20",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=20.0)),
        ("tail_yaw_m20",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=-20.0)),
    ]
    gate3c_hits: List[Dict[str, Any]] = []
    for pose_name, kw in bench_poses:
        b_res = build_trex_v18_2_servo_test(**kw, raw_cache=raw0)
        gate3c_hits.extend(_pairwise_collisions(b_res["posed"], pose_name))
    gate3c_max_mm3 = max((h["vol_mm3"] for h in gate3c_hits), default=0.0)
    gate3c_pass = (gate3c_max_mm3 == 0.0)
    print(f"[GATE 3C] 6-Servo Bench Sweep Collisions ({len(bench_poses)} extreme poses): max={gate3c_max_mm3:.6f} mm^3 ({len(gate3c_hits)} hits) | PASS={gate3c_pass}")
    for h in gate3c_hits[:15]:
        print(f"   GATE 3C HIT: {h}")

    bench_pos = build_trex_v18_2_servo_test(l_hip_deg=-25.0, r_hip_deg=20.0, neck_yaw_deg=22.0, neck_pitch_deg=16.0, jaw_deg=32.0, tail_yaw_deg=-20.0, raw_cache=raw0)
    bench_neg = build_trex_v18_2_servo_test(l_hip_deg=20.0, r_hip_deg=-25.0, neck_yaw_deg=-22.0, neck_pitch_deg=-16.0, jaw_deg=0.0, tail_yaw_deg=20.0, raw_cache=raw0)
    required_telem_keys = {
        "l_hip_deg", "r_hip_deg", "neck_yaw_deg", "neck_pitch_deg", "jaw_deg", "tail_yaw_deg",
        "body_heave_mm", "body_pitch_deg", "body_roll_deg",
        "l_knee_deg", "r_knee_deg", "l_ankle_deg", "r_ankle_deg", "l_toe_curl_deg", "r_toe_curl_deg",
        "neck_style", "mode",
    }
    telem_ok = (
        required_telem_keys.issubset(set(res_export["telemetry"].keys()))
        and required_telem_keys.issubset(set(bench_pos["telemetry"].keys()))
        and res_export["telemetry"]["neck_style"] == "clean_internal_spine"
        and bench_pos["telemetry"]["neck_style"] == "clean_internal_spine"
    )
    bench_neck_yaw_span = round(bench_pos["skull_world_yaw_deg"] - bench_neg["skull_world_yaw_deg"], 2)
    bench_ok = (bench_neck_yaw_span >= 42.0) and (bench_pos["foot_pitches_deg"]["l"] >= 30.0) and telem_ok
    print(f"[BENCH & TELEMETRY] SkullWorldYaw span={bench_neck_yaw_span:.1f} deg | Telemetry17Keys={telem_ok} | PASS={bench_ok}")

    # GATE 4: 100.0% Raycast-OPEN Through-Bores (INCL. P0-2 L/R BELL-MOUTHED 04b TENDON FAIRLEADS!)
    tz0 = _tail_tendon_z_offset_v10(0, len(raw0["tail_segs"]))
    tz10 = _tail_tendon_z_offset_v10(len(raw0["tail_segs"]) - 1, len(raw0["tail_segs"]))
    arc_p_m12 = _arc_point_xz(-12.0, 1.0)
    arc_p_0 = _arc_point_xz(0.0, 1.0)
    arc_p_22 = _arc_point_xz(22.0, 1.0)
    arc_p_45 = _arc_point_xz(45.0, 1.0)
    x_piv0 = 11.4 + TAIL_0_PIVOT_OFFSET_X_V15_1

    p0_l = np.array([NECK_TENDON_START_04A_XZ[0], +NECK_TENDON_START_04A_Y, NECK_TENDON_START_04A_XZ[1]], dtype=np.float64)
    p1_l = np.array([NECK_TENDON_END_SEG0_XZ[0], +NECK_TENDON_END_SEG0_Y, NECK_TENDON_END_SEG0_XZ[1]], dtype=np.float64)
    d_l = (p1_l - p0_l) / np.linalg.norm(p1_l - p0_l)

    p0_r = np.array([NECK_TENDON_START_04A_XZ[0], -NECK_TENDON_START_04A_Y, NECK_TENDON_START_04A_XZ[1]], dtype=np.float64)
    p1_r = np.array([NECK_TENDON_END_SEG0_XZ[0], -NECK_TENDON_END_SEG0_Y, NECK_TENDON_END_SEG0_XZ[1]], dtype=np.float64)
    d_r = (p1_r - p0_r) / np.linalg.norm(p1_r - p0_r)

    bore_checks = [
        ("chassis_tie_rod_hi", raw0["chassis_core"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_HI], [0, 1, 0]),
        ("chassis_tie_rod_lo", raw0["chassis_core"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_LO], [0, 1, 0]),
        ("chassis_hip_axle_coaxial", raw0["chassis_core"], [HIP_SHAFT_X, -60.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("chassis_neck_yaw_m4_z", raw0["chassis_core"], [NECK_YAW_X_V15, 0.0, -30.0], [0, 0, 1]),
        ("chassis_tail_yaw_m4_z", raw0["chassis_core"], [TAIL_YAW_X_V15, 0.0, -25.0], [0, 0, 1]),
        ("chassis_arc_slot_l_m12deg", raw0["chassis_core"], [arc_p_m12[0], 35.6, arc_p_m12[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_0deg", raw0["chassis_core"], [arc_p_0[0], 35.6, arc_p_0[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_22deg", raw0["chassis_core"], [arc_p_22[0], 35.6, arc_p_22[1]], [0, 1, 0]),
        ("chassis_arc_slot_l_45deg", raw0["chassis_core"], [arc_p_45[0], 35.6, arc_p_45[1]], [0, 1, 0]),
        ("chassis_arc_slot_r_45deg", raw0["chassis_core"], [arc_p_45[0], -35.6, arc_p_45[1]], [0, -1, 0]),
        ("yoke_04b_m4_z", raw0["neck_swivel_yoke"], [NECK_YAW_X_V15, 0.0, 25.0], [0, 0, 1]),
        ("yoke_04b_pitch_clevis", raw0["neck_swivel_yoke"], [NECK_PITCH_X_V15_1, -30.0, NECK_PITCH_Z_V15_1], [0, 1, 0]),
        # P0-2 GATE 4 RAYCAST ASSERTIONS: BOTH L/R bell-mouthed internal tendon fairleads through 04b MUST BE 100% OPEN!
        ("yoke_04b_tendon_fairlead_l", raw0["neck_swivel_yoke"], p0_l.tolist(), d_l.tolist()),
        ("yoke_04b_tendon_fairlead_r", raw0["neck_swivel_yoke"], p0_r.tolist(), d_r.tolist()),
        ("strap_04c_neck_m4_z", raw0["neck_thrust_strap"], [NECK_YAW_X_V15, 0.0, -30.0], [0, 0, 1]),
        ("strap_04c_m3_bolt_l", raw0["neck_thrust_strap"], [88.5, 9.0, -30.0], [0, 0, 1]),
        ("strap_04c_m3_bolt_r", raw0["neck_thrust_strap"], [88.5, -9.0, -30.0], [0, 0, 1]),
        ("torso_left_m3_rear", raw0["torso_left"], [-48.0, 25.0, 32.0], [0, 1, 0]),
        ("torso_left_m3_front", raw0["torso_left"], [44.0, 25.0, 32.0], [0, 1, 0]),
        ("neck_seg_0_wire_bore", raw0["neck_segs"][0], [-20.0, 0.0, -1.0], [1, 0, 0]),
        ("neck_seg_0_bowden_bore", raw0["neck_segs"][0], [-20.0, 0.0, NECK_BOWDEN_Z], [1, 0, 0]),
        ("neck_seg_0_tendon_l", raw0["neck_segs"][0], [-20.0, PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z], [1, 0, 0]),
        ("neck_seg_0_tendon_r", raw0["neck_segs"][0], [-20.0, -PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z], [1, 0, 0]),
        ("neck_seg_5_wire_bore", raw0["neck_segs"][-1], [-20.0, 0.0, -1.0], [1, 0, 0]),
        ("neck_seg_5_bowden_bore", raw0["neck_segs"][-1], [-20.0, 0.0, NECK_BOWDEN_Z], [1, 0, 0]),
        ("neck_seg_5_front_pivot", raw0["neck_segs"][-1], [NECK_SEG_HALF_PITCH_V18, -20.0, 0.0], [0, 1, 0]),
        ("tail_seg_0_coaxial_z", raw0["tail_segs"][0], [x_piv0, 0.0, -50.0], [0, 0, 1]),
        ("tail_seg_0_tendon_top", raw0["tail_segs"][0], [-30.0, 0.0, tz0], [1, 0, 0]),
        ("tail_seg_0_tendon_bot", raw0["tail_segs"][0], [-30.0, 0.0, -tz0], [1, 0, 0]),
        ("tail_seg_10_tendon_top", raw0["tail_segs"][-1], [-30.0, 0.0, tz10], [1, 0, 0]),
        ("tail_seg_10_tendon_bot", raw0["tail_segs"][-1], [-30.0, 0.0, -tz10], [1, 0, 0]),
        ("coupler_l_coaxial_bore", raw0["hip_drive_coupler_l"], [HIP_SHAFT_X, 5.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("bearing_cap_l_axle_bore", raw0["hip_bearing_cap_l"], [0.0, 40.0, 0.0], [0, 1, 0]),
        ("thigh_l_hip_bore", raw0["thigh_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("thigh_l_knee_bore", raw0["thigh_l"], [FEMUR_VEC[0], 20.0, FEMUR_VEC[1]], [0, 1, 0]),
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
    print(f"[GATE 4] Raycast Through-Bores (incl. P0-2 04b L/R tendon fairleads): {open_cnt}/{len(bore_results)} OPEN (arm_M3_bore_open={arm_bore_open})")
    for b in bore_results:
        if not b["open"]:
            print(f"   BLOCKED BORE: {b}")

    # GATE 5 + GATE 3B: 20/20 STABLE WITH LIVE NECK & TAIL SWAY ACTIVE!
    poly_margins: List[float] = []
    rc_margins: List[float] = []
    run_bare_margins: List[float] = []
    run_rc_margins: List[float] = []
    for i in range(20):
        ph = i / 20.0
        pose_w = build_trex_v18_2_assembled_at_phase(phase=ph, scale=1.0, gait_mode="walk", raw_cache=raw0)
        phys_poly = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_w = get_rc_hardware_masses_v15_1(pose_w["body_T"], pose_w["T_skull"], pose_w["bed_shift_mm"], scale=1.0)
        phys_rc = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)
        poly_margins.append(float(phys_poly["stability"]["tipping_margin_mm"]))
        rc_margins.append(float(phys_rc["stability"]["tipping_margin_mm"]))

        pose_r = build_trex_v18_2_assembled_at_phase(phase=ph, scale=1.0, gait_mode="run", raw_cache=raw0)
        phys_run_bare = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_r = get_rc_hardware_masses_v15_1(pose_r["body_T"], pose_r["T_skull"], pose_r["bed_shift_mm"], scale=1.0)
        phys_run = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)
        run_bare_margins.append(float(phys_run_bare["stability"]["tipping_margin_mm"]))
        run_rc_margins.append(float(phys_run["stability"]["tipping_margin_mm"]))

    walk_pelvis_xs, run_pelvis_xs = [], []
    walk_foot_pitches, run_foot_pitches = [], []
    walk_toe_curls, run_toe_curls = [], []
    walk_swing_lifts, run_swing_lifts = [], []
    all_slot_radial_errs: List[float] = []
    all_slot_angles: List[float] = []
    for i in range(40):
        ph = i / 40.0
        _, mp = pose_trex_v18_2({"gait_phase": ph, "gait_mode": "walk"}, raw_cache=raw0)
        walk_pelvis_xs.append(round(mp["pelvis_hip_x_world_mm"] + REF_SHIFT_X_V15, 6))
        walk_foot_pitches.append(mp["foot_pitches_deg"]["l"])
        walk_toe_curls.append(mp["toe_curls_deg"]["l"])
        walk_swing_lifts.append(mp["swing_lift_mm"])
        all_slot_radial_errs.append(mp["max_slot_radial_err_mm"])
        all_slot_angles.extend([mp["theta_paras_deg"]["l"], mp["theta_paras_deg"]["r"]])

        _, mr = pose_trex_v18_2({"gait_phase": ph, "gait_mode": "run"}, raw_cache=raw0)
        run_pelvis_xs.append(round(mr["pelvis_hip_x_world_mm"] + REF_SHIFT_X_V15, 6))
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
        and (walk_max_swing_lift >= 40.0)
        and (run_max_swing_lift >= 44.0)
    )

    poly_stable = sum(1 for m in poly_margins if m > 0.0)
    rc_stable = sum(1 for m in rc_margins if m > 0.0)
    run_bare_stable = sum(1 for m in run_bare_margins if m > 0.0)
    run_rc_stable = sum(1 for m in run_rc_margins if m > 0.0)
    walk_rc_min = round(min(rc_margins), 2)
    run_rc_min = round(min(run_rc_margins), 2)

    print(
        f"[GATE 5] Stability (WITH LIVE NECK & TAIL SWAY!):\n"
        f"   WALK Bare:       {poly_stable}/20 STABLE | min={min(poly_margins):.2f} mm | mean={sum(poly_margins)/20:.2f} mm\n"
        f"   WALK +430.4g:    {rc_stable}/20 STABLE | min={walk_rc_min:.2f} mm (>=+12.0) | mean={sum(rc_margins)/20:.2f} mm\n"
        f"   RUN  Bare:       {run_bare_stable}/20 STABLE | min={min(run_bare_margins):.2f} mm | mean={sum(run_bare_margins)/20:.2f} mm\n"
        f"   RUN  +430.4g:    {run_rc_stable}/20 STABLE | min={run_rc_min:.2f} mm (>=+6.0) | mean={sum(run_rc_margins)/20:.2f} mm\n"
        f"   HIGH-LIFT SWING: WALK max={walk_max_swing_lift:.2f} mm (>=40.0) | RUN max={run_max_swing_lift:.2f} mm (>=44.0)\n"
        f"   STEADY BODY:     pelvis_x_p2p WALK={walk_pelvis_x_p2p:.6f} mm | RUN={run_pelvis_x_p2p:.6f} mm"
    )

    # GATE 6 & GATE 5B: Mass Truth + Mass-Moment COM Balance around HIP_SHAFT_X = -12.0 mm
    reported_total = round(sum(r["dfm_printed_grams"] for r in plates), 4)
    neutral_pose = build_trex_v18_2_assembled_at_phase(
        phase=0.25, scale=1.0, gait_mode="walk", neck_yaw_deg=0.0, tail_yaw_deg=0.0, raw_cache=raw0
    )
    hip_x_world = float(neutral_pose["pelvis_x_world_mm"])
    bed_shift_x = float(neutral_pose["bed_shift_mm"][0])
    coupon_g = next(r["dfm_printed_grams"] for r in plates if "00_coupon" in r["file"])
    walker_polymer_g = reported_total - coupon_g
    part_vols = {k: max(0.0, abs(float(m.volume))) for k, m in neutral_pose["posed"].items()}
    total_vol = max(1e-9, sum(part_vols.values()))

    anterior_moment_g_mm = 0.0
    tail_moment_g_mm = 0.0
    total_mass_g = 0.0
    for pname, pmesh in neutral_pose["posed"].items():
        m_g = walker_polymer_g * (part_vols[pname] / total_vol)
        x_w = float(pmesh.center_mass[0]) + bed_shift_x
        dx = x_w - hip_x_world
        total_mass_g += m_g
        if dx >= 0.0:
            anterior_moment_g_mm += m_g * dx
        else:
            tail_moment_g_mm += m_g * (-dx)

    hw_neutral = get_rc_hardware_masses_v15_1(
        neutral_pose["body_T"], neutral_pose["T_skull"], neutral_pose["bed_shift_mm"], scale=1.0
    )
    for hw in hw_neutral:
        m_g = float(hw["mass_g"])
        x_w = float(hw["pos_mm"][0])
        dx = x_w - hip_x_world
        total_mass_g += m_g
        if dx >= 0.0:
            anterior_moment_g_mm += m_g * dx
        else:
            tail_moment_g_mm += m_g * (-dx)

    net_moment_g_mm = anterior_moment_g_mm - tail_moment_g_mm
    com_x_offset_from_hip_mm = round(net_moment_g_mm / max(1e-9, total_mass_g), 3)
    moment_balance_ratio = round(tail_moment_g_mm / max(1e-9, anterior_moment_g_mm), 4)
    gate5b_pass = abs(com_x_offset_from_hip_mm) <= 18.0
    print(
        f"[GATE 5B] Mass-Moment & ZMP Counterbalance Audit:\n"
        f"   COM_x Offset:     {com_x_offset_from_hip_mm:+.3f} mm (|offset| <= 18.0 mm) | PASS={gate5b_pass}\n"
        f"[GATE 6] Mass Truth: {reported_total:.2f} g polymer + 430.4 g RC = {reported_total + 430.4:.2f} g ready-to-walk"
    )

    # Quantitative P1-3 leg linkage lateral protrusion summary
    thigh_y_max = float(raw0["thigh_l"].bounds[1][1])
    shin_y_max = float(raw0["shin_l"].bounds[1][1])
    meta_y_max = float(raw0["metatarsus_l"].bounds[1][1])
    leg_protrusion_mm = {
        "hip_crank_over_thigh_mm": round(float(raw0["hip_crank_l"].bounds[1][1]) - thigh_y_max, 2),
        "upper_pushrod_over_thigh_mm": round(float(raw0["upper_pushrod_l"].bounds[1][1]) - thigh_y_max, 2),
        "upper_para_over_shin_mm": round(float(raw0["upper_para_link_l"].bounds[1][1]) - shin_y_max, 2),
        "lower_para_over_meta_mm": round(float(raw0["lower_para_link_l"].bounds[1][1]) - meta_y_max, 2),
    }
    print(f"[P1-3 LEG SHROUDING] Lateral linkage protrusion: {leg_protrusion_mm}")

    foot_audit_l = verify_no_base_foot("trex_adult", "A", side=1.0)
    foot_audit_r = verify_no_base_foot("trex_adult", "A", side=-1.0)
    foot_zero_base_pass = bool(
        foot_audit_l["passed"]
        and foot_audit_r["passed"]
        and min(foot_audit_l["arch_min_z_mm"], foot_audit_r["arch_min_z_mm"]) > 3.5
        and min(foot_audit_l["hallux_z_min_mm"], foot_audit_r["hallux_z_min_mm"]) >= 6.5
    )
    print(
        f"[GATE 5C] Zero-Base-Box Articulated Pes: ArchZ={foot_audit_l['arch_min_z_mm']:.2f}/{foot_audit_r['arch_min_z_mm']:.2f} mm (>3.5) | "
        f"HalluxZ={foot_audit_l['hallux_z_min_mm']:.2f}/{foot_audit_r['hallux_z_min_mm']:.2f} mm (>=6.5) | "
        f"Tripod={foot_audit_l['support_width_mm']:.1f} mm ({foot_audit_l['width_vs_baseline']:.2f}xW,{foot_audit_l['area_vs_baseline']:.2f}xA) | "
        f"PASS={foot_zero_base_pass}"
    )

    neck_bed_ok = p03["min_component_bed_mm2"] >= 185.0
    all_pass = (
        g1_wt and g1_240 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_max_oh45 <= 12.0 and dfm100_cnt == len(plates)
        and neck_bed_ok and tall_shell_bed_ok
        and skull_roof_ok and assembled_width_y_mm <= 165.0
        and p0_1_live_sway_pass
        and neg_max_mm3 == 0.0 and lipo_fit_collision_mm3 == 0.0
        and gate2c_pass and gate2d_pass
        and pos_walk_max == 0.0 and pos_run_max == 0.0 and max_closure_err < 1e-4
        and gate3b_pass and gate3c_pass and bench_ok
        and open_cnt == len(bore_results) and arm_bore_open and gate4b_pass
        and poly_stable == 20 and rc_stable == 20 and walk_rc_min >= 12.0
        and run_bare_stable == 20 and run_rc_stable == 20 and run_rc_min >= 6.0
        and foot45_ok and steady_body_ok and gate5b_pass and foot_zero_base_pass
    )

    return {
        "all_spec_v005_gates_pass": all_pass,
        "all_spec_v006_gates_pass": all_pass,
        "p0_1_live_sway_audit": {
            "pass": p0_1_live_sway_pass,
            **live_sway_check,
        },
        "p1_3_leg_protrusion_mm": leg_protrusion_mm,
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
            "skull_roof_wall_over_mg90s_mm": skull_roof_grid_min_mm,
            "skull_occipital_wall_behind_mg90s_mm": skull_occipital_behind_jaw_mm,
            "skull_roof_wall_pass": skull_roof_ok,
            "tall_shell_beds": tall_shell_beds,
            "tall_shell_min_bed_mm2": tall_shell_min_bed_mm2,
            "tall_shell_bed_150_pass": tall_shell_bed_ok,
            "assembled_lateral_width_y_mm": assembled_width_y_mm,
            "plate01_skull_oh45_pct": p01["oh45_pct"],
            "plate02_jaw_oh45_pct": p02["oh45_pct"],
            "plate03_neck6_oh45_pct": p03["oh45_pct"],
            "plate03_neck6_min_bed_mm2": p03["min_component_bed_mm2"],
            "plate03_neck6_bed_185_pass": neck_bed_ok,
            "plate04_3piece_chassis_oh45_pct": p04["oh45_pct"],
            "plate05_torso_oh45_pct": p05["oh45_pct"],
            "plate07_thighs_oh45_pct": p07["oh45_pct"],
            "plate08_tibia_meta_oh45_pct": p08["oh45_pct"],
            "plate09_linkages_components": p09["actual_components"],
            "plate10_45deg_feet_oh45_pct": p10["oh45_pct"],
            "plate11_tail11_oh45_pct": p11["oh45_pct"],
            "plate12_organic_belly_oh45_pct": p12["oh45_pct"],
            "plate13_couplers_oh45_pct": p13["oh45_pct"],
            "plate14_bearing_caps_oh45_pct": p14["oh45_pct"],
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
            "jaw_mg90s_vs_jaw_lower_dynamic_mm3": g2c_jaw_dynamic_mm3,
            "jaw_mg90s_dynamic_max_mm3": g2c_jaw_dyn_max,
            "hit_count": len(gate2c_hits),
            "hits": gate2c_hits,
            "neck_pitch_4x_m25_solid_pla_mm3": neck_pitch_4x_bores_mm3,
            "bores_4x_pass": bores_4x_pass,
            "extreme_yaw_clearance_mm3": extreme_yaw_ear_checks,
            "yaw_ear_pass": yaw_ear_pass,
            "pass": gate2c_pass,
        },
        "gate2d_swept_servo_insertion": {
            "axes": ["neck_pitch (+Y)", "neck_yaw (+Z)", "tail_yaw (+Z)"],
            "steps_mm": sweep_steps_mm,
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
            "telemetry_17_keys_pass": telem_ok,
            "foot45_ok": foot45_ok,
            "steady_body_ok": steady_body_ok,
        },
        "gate5b_mass_moment_com_audit": {
            "hip_shaft_x_body_mm": HIP_SHAFT_X,
            "anterior_moment_g_mm": round(anterior_moment_g_mm, 2),
            "tail_moment_g_mm": round(tail_moment_g_mm, 2),
            "net_moment_g_mm": round(net_moment_g_mm, 2),
            "moment_balance_ratio": moment_balance_ratio,
            "com_x_offset_from_hip_mm": com_x_offset_from_hip_mm,
            "limit_mm": 18.0,
            "pass": gate5b_pass,
        },
        "gate5c_zero_base_foot": {
            "arch_min_z_l_mm": foot_audit_l["arch_min_z_mm"],
            "arch_min_z_r_mm": foot_audit_r["arch_min_z_mm"],
            "hallux_z_min_l_mm": foot_audit_l["hallux_z_min_mm"],
            "hallux_z_min_r_mm": foot_audit_r["hallux_z_min_mm"],
            "support_width_mm": foot_audit_l["support_width_mm"],
            "support_area_mm2": foot_audit_l["support_area_mm2"],
            "pass": foot_zero_base_pass,
        },
        "gate6_mass_truth": {
            "total_polymer_mass_g": reported_total,
            "rc_hardware_mass_g": 430.4,
            "total_ready_to_walk_mass_g": round(reported_total + 430.4, 2),
        },
    }


def main() -> None:
    t0 = time.time()
    print("=== Building #006 Adult Apex Walking & Running T-Rex v18.2 (ORGANIC SCULPT — Flared Tail Collars, >=185mm2 Neck Bed, Refined Foot/Talons) ===")
    res = assemble_v18_2_walker(DEFAULT_V18_2_PARAMS, export_plates=True)
    verif = run_spec_v005_verification(res)
    elapsed = round(time.time() - t0, 2)

    audit_doc = {
        "version": "v18.2",
        "title": "Adult Apex Walking & Running T-Rex v18.2 — Organic Sculpt (Flared Tail Scale Collars, >=185mm2 Neck Bed, Refined 3-Toed Talons & Ankle)",
        "elapsed_s": elapsed,
        "bbox_mm": res["bbox_mm"],
        "tris": res["tris"],
        "telemetry_sample": res["telemetry"],
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V18_2,
        "plates": res["plates"],
        "verification": verif,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    audit_path = OUT / "audit_v18_2.json"
    audit_path.write_text(json.dumps(audit_doc, indent=2), encoding="utf-8")
    print(f"\n=== DONE in {elapsed:.2f}s | ALL SPEC v005 GATES PASS = {verif['all_spec_v005_gates_pass']} ===")
    print(f"Audit JSON: {audit_path}")
    print(f"Preview:    {OUT / 'preview.png'}")
    if not verif["all_spec_v005_gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
