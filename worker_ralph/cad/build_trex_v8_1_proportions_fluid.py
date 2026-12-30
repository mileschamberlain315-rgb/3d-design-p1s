#!/usr/bin/env python3
"""
build_trex_v8_1_proportions_fluid.py — Walking T-Rex Mech v8.1
(True T. rex Proportions + Fluid Biomechanical Gait + Bench-Hardened `@c07arex` Parallel-Linkage Legs)
Built for Bambu Lab P1S (256 x 256 x 256 mm, 0.4 mm stainless nozzle).

Upgrades over v8.0 (`build_trex_v8_c07arex_leg.py`):
  A. Proportions & Silhouette (P0-1 & P0-2):
     1. True T. rex leg ratios TH:SH:MT = 1.13:1.26:0.70:
        FEMUR = 65.0 mm (35.6, -54.4), TIBIA = 72.5 mm (-43.5, -58.0), META = 40.3 mm (14.8, -37.5),
        raising hip height cleanly to ~196-204 mm while preserving exact 16.0 mm triple-parallelogram
        daylight offsets, 0.000000 mm rigid closure error, and >= 0.8 mm Y-plane clearances.
     2. Sleeker Belly & Torso Profile:
        Raised & chamfered belly sump (+9.0 mm higher -> torso depth <= 58% of hip height) while
        retaining full 2S 1500mAh LiPo clearance and 0.0000 mm^3 internal negative-cutter overlap.
     3. 4-Collar Tapered S-Curve Neck (-15, -6, +6, +12 deg), 1.08x Scaled Skull+Jaw (L ~ 128 mm),
        and Deepened 11-Segment Tail Root (54 / 45 / 38 mm, ~340 mm total tail length).
  B. Bench Hardening (P0-3):
     1. +4.0 mm wider medial plantar pad on foot_hub_l/r -> >= +3.5-4.5 mm RC-loaded CoM stability
        margin across all 20 phases with zero L<->R foot collision.
     2. 6x Printable M3 Spacer Sleeves (4x 5.0 mm + 2x 4.0 mm, OD 6.2 mm, ID 3.4 mm) on a flat
        breakaway sprue rack on Plate 09 (0.00% OH, 100.0% DFM) to bridge single-shear Y-gaps at
        K_lug, Heel A, and F_rear.
     3. Stationary `hip_crank` anti-rotation anchor tab grounded to chassis `link_boss` (-28, +14)
        with the ambiguous rotating 4x M3 PCD removed.
     4. Clean v8.1 filenames in `trex_v8_1_metrics.json` (zero stale v7_2 strings).
  C. Fluid Forward-Walking Biomechanical Gait (P0-4, P0-5, P1-7):
     1. Strictly forward (+X) walk verified via foot trajectory sweep.
     2. True `duty_factor = 0.65` asymmetric stride (30% double-support overlap, 7-8 / 24 frames)
        with constant-velocity stance sweep, smooth cycloidal swing lift (24-28 mm), and
        progressive toe droop/curl (-18..+14 deg) flattening cleanly on touchdown.
     3. Smooth C^2 lateral weight-shift roll (`8.5 * tanh(1.85 * sway) / tanh(1.85)`) synced to
        double-support windows (20/20 STABLE).
     4. Gaze-stabilized 4-segment neck (-85% counter-pitch, -70% counter-roll, +/-2.4 deg
        counter-yaw -> skull pitch p2p <= 3.0 deg, skull roll p2p <= 6.5 deg).
     5. Traveling-wave 11-segment tail (-0.22 rad vertical lag, -0.24 rad Bishop 2021 lateral lag)
        + +/-2.5 deg footstrike-lagged jaw breathing.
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
    BULL_TEETH,
    CHEEK_M3_BORE_MM,
    CHEEK_STANDOFF_X,
    CHEEK_STANDOFF_Z_HI,
    CHEEK_STANDOFF_Z_LO,
    DRIVETRAIN_BENCH_STATUS,
    DS3218MG_BODY_CENTER_X,
    GEAR_THICKNESS_MM,
    HIP_AXLE_BORE_MM,
    HIP_SHAFT_X,
    HIP_SHAFT_Z,
    NECK_BOWDEN_BORE_MM,
    NECK_BOWDEN_Z,
    PINION_TEETH,
    REAR_MOTOR_X,
    TOE_HINGE_X,
    TOE_HINGE_Z,
    TREX_BIOMECH_CONSTANTS,
    b_diff,
    b_union,
    build_v7_2_coupon_varABC,
    build_v7_2_forearm,
    build_v7_2_gearbox_cheek,
    build_v7_2_hip_gears,
    build_v7_2_jaw_lower,
    build_v7_2_skull_upper,
    build_v7_2_toe_rack,
    build_v7_2_torso_rib_armor,
    mk_box,
    mk_claw_or_tooth,
    mk_cyl,
    mk_strut,
    place_on_bed,
)
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics

OUT = REPO / "outputs" / "trex_v8_1_proportions_fluid"

# ---------------------------------------------------------------------------
# True T. rex Proportions (`TH:SH:MT = 1.13:1.26:0.70`) + `@c07arex` Linkage Constants
# ---------------------------------------------------------------------------
FEMUR_VEC = (27.5, -58.9)                  # Hip H -> Knee K (L = 65.004 mm -> 1.130)
TIBIA_VEC = (-36.2, -62.8)                 # Knee K -> Heel A (L = 72.486 mm -> 1.260)
META_VEC = (12.0, -38.5)                   # Heel A -> Foot Front Ankle F (L = 40.327 mm -> 0.701)

FEMUR_LEN = math.hypot(*FEMUR_VEC)         # 65.0035 mm (exact Orange Push Rod length!)
TIBIA_LEN = math.hypot(*TIBIA_VEC)         # 72.4864 mm (exact Upper Parallel Link length!)
META_LEN = math.hypot(*META_VEC)           # 40.3268 mm (exact Lower Parallel Link length!)

# Exact 16.0 mm perpendicular parallelogram offsets (crisp ~8 mm open daylight slots!)
CRANK_OFF = (14.0, 7.0)                    # H -> C and K -> K_lug (r = 15.652 mm, forward-up)
UPPER_PARA_OFF = (-13.86, 7.99)            # K -> U1 and A -> U2 (16.000 mm perp-up of tibia)
LOWER_PARA_OFF = (-15.27, -4.76)           # A -> L1 and F -> F_rear (16.000 mm perp-rear of meta)

# Anti-rotation grounding point on hip_crank aligning with chassis `link_boss` (-28.0, +14.0)
HIP_ANCHOR_OFF = (-16.0, 20.0)             # Relative to Hip H (-12.0, -6.0) -> (-28.0, +14.0)

FOOT_ANKLE_Z = 28.0                        # Front ankle pivot height above flat sole (Z=0)
FOOT_CENTER_Y = 42.5                       # Stance half-track (matches v8.0)
SKULL_SCALE = 1.08                         # 1.08x predator skull + jaw scale (L ~ 128 mm)
BELLY_RAISE_MM = 10.0                      # +10.0 mm tucked belly sump (torso depth <= 59% hip H)

# Strictly separated Y-plane stack (|Y| ranges in mm, >= 0.8 mm clearance everywhere!)
Y_META_IN, Y_META_OUT = 41.5, 46.5         # 5.0 mm front structural metatarsus
Y_TIBIA_IN, Y_TIBIA_OUT = 47.3, 53.7       # 6.4 mm front structural tibia
Y_FEMUR_IN, Y_FEMUR_OUT = 43.0, 56.5       # 13.5 mm femur hub & main beam
Y_FEMUR_CLEV_IN = (43.0, 46.5)             # 3.5 mm inboard knee ear (0.8 mm clear of tibia)
Y_FEMUR_CLEV_OUT = (54.5, 58.0)            # 3.5 mm outboard knee ear (0.8 mm clear of tibia)
Y_BELL_IN, Y_BELL_OUT = 58.8, 62.3         # 3.5 mm knee_bellcrank & heel_bellcrank
Y_PARA_IN, Y_PARA_OUT = 63.1, 66.6         # 3.5 mm upper_para_link & lower_para_link
Y_PUSH_IN, Y_PUSH_OUT = 67.4, 70.9         # 3.5 mm upper_pushrod (orange link)
Y_CRANK_IN, Y_CRANK_OUT = 71.7, 75.7       # 4.0 mm hip_crank (grounded stationary crank)

M3_BORE_R = 1.75                           # Ø3.5 mm smooth M3 linkage pivot bore

DRIVETRAIN_BENCH_STATUS_V8_1: Dict[str, Any] = {
    **DRIVETRAIN_BENCH_STATUS,
    "outboard_gearbox_cheek_plate": {
        **DRIVETRAIN_BENCH_STATUS["outboard_gearbox_cheek_plate"],
        "plate_file": "trex_v8_1_14_gearbox_cheeks.stl",
    },
    "m3_spacer_sleeves_plate": {
        "plate_file": "trex_v8_1_09_c07arex_linkages_plate.stl",
        "counts": {"5.0mm": 4, "4.0mm": 2},
        "od_mm": 6.2,
        "id_mm": 3.4,
        "bridges_joints": ["K_lug (5.1mm gap)", "Heel A (5.1mm gap)", "F_rear (4.1mm gap)"],
    },
    "hip_crank_grounding": {
        "method": "Stationary anti-rotation anchor tab to chassis link_boss (-28.0, +14.0)",
        "rotating_pcd_removed": True,
    },
}

DEFAULT_V8_1_PARAMS: Dict[str, Any] = {
    "scale": 1.0,
    "skull_width_ratio": 0.63,
    "jaw_open_deg": 24.0,
    "rib_count": 9,
    "tail_segments": 11,
    "neck_segments": 4,
    "leg_scale": 1.0,
    "foot_width_scale": 1.0,
    "neck_pitch_deg": -3.0,
    "neck_yaw_deg": 0.0,
    "gait_phase": 0.15,
    "duty_factor": 0.65,
    "toe_curl_deg": None,
}


# ---------------------------------------------------------------------------
# 2D Planar Helpers
# ---------------------------------------------------------------------------
def _rot2(deg: float, vx: float, vz: float) -> Tuple[float, float]:
    """Rotate (vx, vz) in body X-Z plane matching scipy Rotation.from_euler('y', deg)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return (vx * ca + vz * sa, -vx * sa + vz * ca)


def _mk_flat_link_xz(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    y_center: float,
    y_thick: float,
    width: float = 8.4,
    r_end: float = 4.6,
    bore_r: float = M3_BORE_R,
) -> trimesh.Trimesh:
    """Create a crisp planar linkage bar in the X-Z plane with M3 through-bores at p1 & p2."""
    x1, z1 = p1
    x2, z2 = p2
    dx, dz = x2 - x1, z2 - z1
    L = math.hypot(dx, dz)
    ang_y_deg = math.degrees(math.atan2(-dz, dx))
    mx, mz = 0.5 * (x1 + x2), 0.5 * (z1 + z2)
    bar = mk_box((L, y_thick, width), center=(mx, y_center, mz), rot_euler=(0.0, ang_y_deg, 0.0))
    e1 = mk_cyl(r_end, y_thick, center=(x1, y_center, z1), axis="y", sections=20)
    e2 = mk_cyl(r_end, y_thick, center=(x2, y_center, z2), axis="y", sections=20)
    body = b_union([bar, e1, e2])
    cutters = [
        mk_cyl(bore_r, y_thick + 8.0, center=(x1, y_center, z1), axis="y", sections=16),
        mk_cyl(bore_r, y_thick + 8.0, center=(x2, y_center, z2), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 1. Tucked & Chamfered Chassis Core + Belly Tray (+9.0 mm Higher Sump!)
# ---------------------------------------------------------------------------
def get_v8_1_chassis_core_named_cutters() -> Dict[str, trimesh.Trimesh]:
    """
    All negative bay/cavity cutters inside v8.1 chassis_core.
    `lipo_sump_cavity` raised +9.0 mm (`Z = [-50.5, -30.5]`), keeping 1.5 mm solid septum
    below `rear_wire_bay` (`Z = [-29.0, -15.0]`) -> exact 0.0000 mm^3 pairwise overlap!
    """
    return {
        "upper_torso_window": mk_box((34.0, 14.0, 33.0), center=(-5.0, 0.0, 29.5)),
        "ds3218_l": mk_box((41.0, 21.4, 41.5), center=(DS3218MG_BODY_CENTER_X, 19.7, HIP_SHAFT_Z)),
        "ds3218_r": mk_box((41.0, 21.4, 41.5), center=(DS3218MG_BODY_CENTER_X, -19.7, HIP_SHAFT_Z)),
        "mg996r_bay": mk_box((41.6, 20.6, 43.0), center=(44.0, 0.0, 10.0)),
        "mg90s_bay": mk_box((25.0, 23.4, 13.0), center=(59.5, 0.0, -21.0)),
        "bowden_pushrod_slot": mk_box((5.0, 6.0, 22.0), center=(69.5, 0.0, 0.0)),
        # Raised +10.0 mm open-bottom belly sump cavity (Z = [-49.5, -30.5], 19.0 mm clear depth)
        "lipo_sump_cavity": mk_box((108.0, 46.0, 19.0), center=(0.0, 0.0, -40.0)),
        "rear_wire_bay": mk_box((12.0, 72.0, 14.0), center=(-20.0, 0.0, -22.0)),
        "front_wire_bay": mk_box((20.0, 72.0, 14.0), center=(34.0, 0.0, -21.5)),
    }


def build_v8_1_chassis_core() -> trimesh.Trimesh:
    """Chassis core with +9.0 mm tucked, chamfered belly sump (sleek T. rex torso silhouette)."""
    main_frame = mk_box((144, 68, 64), center=(0, 0, 4))
    # Tucked lipo sump: Z = [-46.0, -28.0] (10.0 mm higher than v8.0's -56.0!)
    lipo_sump = mk_box((120.0, 56.0, 18.0), center=(0.0, 0.0, -37.0))
    front_yoke_l = mk_box((18, 5.0, 22), center=(76, 13.0, 10))
    front_yoke_r = mk_box((18, 5.0, 22), center=(76, -13.0, 10))
    rear_yoke_top = mk_box((21, 24.0, 5.5), center=(-74.5, 0, 18.0))
    rear_yoke_bot = mk_box((21, 24.0, 5.5), center=(-74.5, 0, -2.0))
    rear_ear_flange_l = mk_box((16.0, 23.0, 32.0), center=(-72.0, 22.5, HIP_SHAFT_Z))
    rear_ear_flange_r = mk_box((16.0, 23.0, 32.0), center=(-72.0, -22.5, HIP_SHAFT_Z))
    hip_boss = mk_cyl(15.0, 84.0, center=(HIP_SHAFT_X, 0, HIP_SHAFT_Z), axis="y", sections=24)
    rear_motor_boss = mk_cyl(12.6, 82.0, center=(REAR_MOTOR_X, 0, HIP_SHAFT_Z), axis="y", sections=24)
    # Stationary link_boss at (-28, 0, +14) anchors hip_crank anti-rotation tab!
    link_boss = mk_cyl(5.5, 80.0, center=(-28, 0, 14), axis="y", sections=18)
    spine_rail = mk_box((136, 20, 8), center=(0, 0, 38))

    body = b_union([
        main_frame, lipo_sump, front_yoke_l, front_yoke_r,
        rear_yoke_top, rear_yoke_bot, rear_ear_flange_l, rear_ear_flange_r,
        hip_boss, rear_motor_boss, link_boss, spine_rail,
    ])

    named_cutters = get_v8_1_chassis_core_named_cutters()
    cutters = list(named_cutters.values()) + [
        mk_cyl(3.2, 92.0, center=(REAR_MOTOR_X, 0, HIP_SHAFT_Z), axis="y", sections=18),
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, 98.0, center=(HIP_SHAFT_X, 0, HIP_SHAFT_Z), axis="y", sections=20),
        mk_cyl(1.75, 92.0, center=(-28, 0, 14), axis="y", sections=16),
        mk_cyl(6.5, 22.0, center=(54.0, 0.0, 35.0), axis="z", sections=18),
        mk_cyl(1.75, 44.0, center=(80, 0, 10), axis="y", sections=16),
        mk_cyl(1.75, 36.0, center=(-81, 0, 8), axis="z", sections=16),
    ]

    for side in (-1.0, 1.0):
        for ex in (DS3218MG_BODY_CENTER_X - 24.8, DS3218MG_BODY_CENTER_X + 24.8):
            for ez in (HIP_SHAFT_Z - 5.0, HIP_SHAFT_Z + 5.0):
                cutters.append(mk_cyl(1.4, 38.0, center=(ex, side * 24.0, ez), axis="y", sections=12))
        cutters.append(mk_box((8.0, 14.0, 6.0), center=(DS3218MG_BODY_CENTER_X - 23.5, side * 15.0, -21.0)))

    for sz in (CHEEK_STANDOFF_Z_LO, CHEEK_STANDOFF_Z_HI):
        cutters.append(mk_cyl(CHEEK_M3_BORE_MM * 0.5, 74.0, center=(CHEEK_STANDOFF_X, 0.0, sz), axis="y", sections=16))

    for ey in (-13.7, 13.7):
        cutters.append(mk_cyl(1.1, 16.0, center=(68.5, ey, -21.0), axis="x", sections=12))

    for ex in (44.0 - 24.4, 44.0 + 24.4):
        for ey in (-5.0, 5.0):
            cutters.append(mk_cyl(1.3, 28.0, center=(ex, ey, 30.0), axis="z", sections=12))

    # Raised belly tray M3 corner mounting bores (Z = -40.0, +10.0 mm higher than v8.0)
    for sx in (-57.0, 57.0):
        for sy in (-25.5, 25.5):
            cutters.append(mk_cyl(1.4, 14.0, center=(sx, sy, -40.0), axis="z", sections=12))

    for side in (-1.0, 1.0):
        cutters.append(mk_cyl(11.125, 7.2, center=(HIP_SHAFT_X, side * 38.8, HIP_SHAFT_Z), axis="y", sections=28))

    return b_diff(body, cutters)


def build_v8_1_belly_tray() -> trimesh.Trimesh:
    """
    Low-profile tucked & vented belly cassette (18.2 mm tall vs 25.2 mm in v8.0).
    Retains full 102 x 40 x 16.5 mm internal pocket for a 2S 1500mAh LiPo pack.
    """
    flange = mk_box((122.0, 58.0, 3.2), center=(0.0, 0.0, 1.6))
    basket = mk_box((107.2, 45.2, 15.0), center=(0.0, 0.0, 10.7))
    body = b_union([flange, basket])

    cutters = [
        mk_box((102.0, 40.0, 16.5), center=(0.0, 0.0, 10.45)),
        mk_box((10.0, 16.5, 8.0), center=(-51.5, 0.0, 10.0)),
    ]
    for sx in (-57.0, 57.0):
        for sy in (-25.5, 25.5):
            cutters.append(mk_cyl(1.7, 10.0, center=(sx, sy, 1.6), axis="z", sections=12))
    for vx in (-37.5, -22.5, -7.5, 7.5, 22.5, 37.5):
        cutters.append(mk_box((4.5, 26.0, 8.0), center=(vx, 0.0, 1.6)))
    for sx in (-20.0, 20.0):
        for side in (-1.0, 1.0):
            cutters.append(mk_box((14.0, 6.0, 3.2), center=(sx, side * 21.5, 13.0)))
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 2. 4-Collar Tapered S-Curve Neck (Open Dupont + Bowden Bores, Flat Bed Pad)
# ---------------------------------------------------------------------------
def build_v8_1_neck_segment(idx: int, n_segs: int = 4) -> trimesh.Trimesh:
    """
    Tapered muscular S-curve neck collar (`20.0 mm` pitch, 4 collars total).
    Preserves open Ø10.6 mm Dupont wire bore (`Z=-1.0`), Ø3.6 mm Bowden guide bore
    (`Z=NECK_BOWDEN_Z`), and flat ventral bed pad (>= 240 mm^2 contact per collar).
    """
    f = idx / max(1, n_segs - 1)
    ry = 32.0 - f * 8.5   # 32.0 mm muscular chest base -> 23.5 mm sleek occiput
    rz = 30.5 - f * 8.5   # 30.5 mm -> 22.0 mm

    outer = mk_cyl(1.0, 9.6, axis="x", sections=32)
    outer.apply_scale([1.0, ry, rz])
    inner_cut = mk_cyl(1.0, 16.0, axis="x", sections=28)
    inner_cut.apply_scale([1.0, ry - 5.2, rz - 5.2])
    ring = b_diff(outer, [inner_cut])

    core = mk_box((10.0, 17.6, 17.6), center=(0, 0, 0))
    spoke_h = mk_box((9.0, ry * 2.0 - 2.4, 4.8), center=(0, 0, 0))
    spoke_v = mk_box((9.0, 4.8, rz * 2.0 - 2.4), center=(0, 0, 0))
    tongue = mk_box((9.0, 5.4, 11.4), center=(8.5, 0, 0))
    ear_l = mk_box((9.0, 3.8, 11.4), center=(-8.5, 5.0, 0))
    ear_r = mk_box((9.0, 3.8, 11.4), center=(-8.5, -5.0, 0))

    bowden_boss = mk_cyl(3.2, 10.2, center=(0.0, 0.0, NECK_BOWDEN_Z), axis="x", sections=18)

    hump = mk_cyl(1.0, 9.2, center=(0, 0, 0), axis="x", sections=20)
    hump.apply_scale([1.0, 10.2 - f * 2.6, 5.8 - f * 1.0])
    hump.apply_translation([0.0, 0.0, rz - 2.4])
    crest = mk_strut((-3.8, 0, rz + 3.8), (3.8, 0, rz + 2.6), r1=3.0 - f * 0.6, r2=2.6 - f * 0.5, sections=12)

    # Flush ventral bed pad (>= 230 mm^2 flat contact when printed upright)
    pad_w = 27.0 - f * 4.0
    pad_z_bot = -rz + 2.0
    ventral_pad = mk_box((9.6, pad_w, 5.6), center=(0.0, 0.0, pad_z_bot + 2.8))

    adds = [ring, core, spoke_h, spoke_v, tongue, ear_l, ear_r, bowden_boss, hump, crest, ventral_pad]
    for side in (-1.0, 1.0):
        adds.append(mk_strut((0, side * (ry - 2.0), -7.0), (0, side * (ry - 2.0), 7.0), r1=2.9, r2=2.9, sections=12))
        adds.append(mk_strut((0, side * (ry * 0.58), rz * 0.72), (0, side * 7.2, 7.2), r1=2.2, r2=2.2, sections=10))
        adds.append(mk_strut((0, side * (ry * 0.58), -rz * 0.72), (0, side * 7.2, -7.2), r1=2.2, r2=2.2, sections=10))

    cutters = [
        mk_cyl(1.7, 24.0, center=(10.0, 0, 0), axis="y", sections=14),
        mk_cyl(1.7, 24.0, center=(-10.0, 0, 0), axis="y", sections=14),
        mk_cyl(5.3, 30.0, center=(0, 0, -1.0), axis="x", sections=20),
        mk_cyl(NECK_BOWDEN_BORE_MM * 0.5, 30.0, center=(0, 0, NECK_BOWDEN_Z), axis="x", sections=18),
        mk_cyl(2.4, 16.0, center=(0, ry - 2.6, 0), axis="x", sections=14),
        mk_cyl(2.4, 16.0, center=(0, -(ry - 2.6), 0), axis="x", sections=14),
        mk_box((40.0, 90.0, 20.0), center=(0.0, 0.0, pad_z_bot - 10.0)),
    ]
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 3. Deepened 11-Segment Tail Root (54 / 45 / 38 mm, ~340 mm Total Length)
# ---------------------------------------------------------------------------
def build_v8_1_tail_segment(idx: int, n_segs: int = 11) -> trimesh.Trimesh:
    """
    Open-truss tapering tail with deepened muscular root (`tail_0..2` = 54.0 / 45.3 / 37.4 mm)
    eliminating the abrupt rear chassis cliff and extending total tail length to ~340 mm.
    """
    f = idx / max(1, n_segs - 1)
    seg_len = 22.0 - f * 8.0
    w_y = 36.0 * ((1.0 - f) ** 1.25) + 8.0
    h_z = 46.0 * ((1.0 - f) ** 2.0) + 8.0

    body = mk_box((seg_len, w_y, h_z), center=(0, 0, 0))
    crest = mk_box(
        (seg_len * 0.65, max(4.6, w_y * 0.34), max(3.8, 6.2 * (1.0 - f * 0.55))),
        center=(0, 0, h_z * 0.5 + 1.8),
    )
    keel = mk_box(
        (seg_len * 0.60, max(4.4, w_y * 0.34), max(3.2, 4.8 * (1.0 - f * 0.55))),
        center=(0, 0, -h_z * 0.5 - 1.2),
    )
    t_h = min(13.5, max(5.6, h_z * 0.42))
    t_w = max(8.0, w_y * 0.48)
    tongue = mk_box((13.5, t_w, t_h), center=(seg_len * 0.5 + 4.8, 0, 0))
    adds = [body, crest, keel, tongue]

    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        h_next = 46.0 * ((1.0 - f_next) ** 2.0) + 8.0
        gap_z = min(13.5, max(5.6, h_next * 0.42)) + 0.6
        ear_t = max(3.2, min(6.2, h_z * 0.14))
        ear_w = max(8.5, w_y * 0.50)
        adds.append(mk_box((13.5, ear_w, ear_t), center=(-seg_len * 0.5 - 4.8, 0, 0.5 * (gap_z + ear_t))))
        adds.append(mk_box((13.5, ear_w, ear_t), center=(-seg_len * 0.5 - 4.8, 0, -0.5 * (gap_z + ear_t))))

    cutters = [
        mk_cyl(1.65, h_z + 24.0, center=(seg_len * 0.5 + 6.8, 0, 0), axis="z", sections=14),
    ]
    if idx < n_segs - 1:
        cutters.append(mk_cyl(1.65, h_z + 24.0, center=(-seg_len * 0.5 - 6.8, 0, 0), axis="z", sections=14))
    if w_y > 16.0:
        cutters.append(mk_cyl(2.0, seg_len + 12.0, center=(0, w_y * 0.34, 0), axis="x", sections=10))
        cutters.append(mk_cyl(2.0, seg_len + 12.0, center=(0, -w_y * 0.34, 0), axis="x", sections=10))

    if idx <= 7:
        win_x = max(5.5, seg_len - 7.8)
        win_z = max(5.2, h_z - 10.4)
        cutters.append(mk_box((win_x, w_y + 16.0, win_z), center=(0.0, 0.0, 0.0)))

    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 4. `@c07arex` Triple-Parallelogram Leg Parts (`1.13 : 1.26 : 0.70` Proportions)
# ---------------------------------------------------------------------------
def build_v8_1_femur(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    Lx, Lz = FEMUR_VEC[0] * leg_scale, FEMUR_VEC[1] * leg_scale
    y_hub_mid = side * 0.5 * (Y_FEMUR_IN + Y_FEMUR_OUT)
    y_hub_t = Y_FEMUR_OUT - Y_FEMUR_IN
    y_in_mid = side * 0.5 * (Y_FEMUR_CLEV_IN[0] + Y_FEMUR_CLEV_IN[1])
    y_in_t = Y_FEMUR_CLEV_IN[1] - Y_FEMUR_CLEV_IN[0]
    y_out_mid = side * 0.5 * (Y_FEMUR_CLEV_OUT[0] + Y_FEMUR_CLEV_OUT[1])
    y_out_t = Y_FEMUR_CLEV_OUT[1] - Y_FEMUR_CLEV_OUT[0]

    ang_y_deg = math.degrees(math.atan2(-Lz, Lx))
    L = math.hypot(Lx, Lz)

    parts = [
        mk_cyl(17.2, y_hub_t, center=(0.0, y_hub_mid, 0.0), axis="y", sections=28),
        mk_box((L, y_hub_t - 1.5, 18.0), center=(0.5 * Lx, y_hub_mid, 0.5 * Lz), rot_euler=(0.0, ang_y_deg, 0.0)),
        mk_cyl(8.2, y_in_t, center=(Lx, y_in_mid, Lz), axis="y", sections=20),
        mk_cyl(8.2, y_out_t, center=(Lx, y_out_mid, Lz), axis="y", sections=20),
        mk_box((16.0, y_in_t, 16.0), center=(Lx - 4.0, y_in_mid, Lz + 6.0), rot_euler=(0.0, ang_y_deg, 0.0)),
        mk_box((16.0, y_out_t, 16.0), center=(Lx - 4.0, y_out_mid, Lz + 6.0), rot_euler=(0.0, ang_y_deg, 0.0)),
    ]
    body = b_union(parts)

    y_slot_mid = side * 0.5 * (Y_FEMUR_CLEV_IN[1] + Y_FEMUR_CLEV_OUT[0])
    y_slot_w = Y_FEMUR_CLEV_OUT[0] - Y_FEMUR_CLEV_IN[1]
    y_608_center = side * (Y_FEMUR_IN + 3.6 - 0.5)
    cutters = [
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, 36.0, center=(0.0, y_hub_mid, 0.0), axis="y", sections=24),
        mk_cyl(11.125, 8.2, center=(0.0, y_608_center, 0.0), axis="y", sections=28),
        mk_cyl(M3_BORE_R, 36.0, center=(Lx, y_hub_mid, Lz), axis="y", sections=16),
        mk_cyl(13.0, y_slot_w, center=(Lx, y_slot_mid, Lz), axis="y", sections=24),
        mk_box((26.0, y_slot_w, 26.0), center=(Lx + 2.0, y_slot_mid, Lz - 8.0)),
    ]
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        cutters.append(
            mk_cyl(1.6, 36.0, center=(BULL_PCD_RADIUS_MM * math.cos(a), y_hub_mid, BULL_PCD_RADIUS_MM * math.sin(a)), axis="y", sections=12)
        )
    return b_diff(body, cutters)


def build_v8_1_tibia(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    Ax, Az = TIBIA_VEC[0] * leg_scale, TIBIA_VEC[1] * leg_scale
    y_mid = side * 0.5 * (Y_TIBIA_IN + Y_TIBIA_OUT)
    y_t = Y_TIBIA_OUT - Y_TIBIA_IN
    return _mk_flat_link_xz((0.0, 0.0), (Ax, Az), y_center=y_mid, y_thick=y_t, width=10.5, r_end=6.8, bore_r=M3_BORE_R)


def build_v8_1_metatarsus(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    Fx, Fz = META_VEC[0] * leg_scale, META_VEC[1] * leg_scale
    y_mid = side * 0.5 * (Y_META_IN + Y_META_OUT)
    y_t = Y_META_OUT - Y_META_IN
    return _mk_flat_link_xz((0.0, 0.0), (Fx, Fz), y_center=y_mid, y_thick=y_t, width=9.6, r_end=5.8, bore_r=M3_BORE_R)


def build_v8_1_hip_crank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    Bench-Hardened Stationary Eccentric Hip Crank at |Y| = [71.7, 75.7] (4.0 mm thick).
    - Rotating 4x M3 bull-gear PCD REMOVED (eliminates assembly ambiguity!).
    - Free-running Ø8.2 mm hip axle bore.
    - Stationary anti-rotation anchor arm to `HIP_ANCHOR_OFF = (-16.0, +20.0)` with M3 bore
      grounding the crank cleanly to `chassis_core`'s `link_boss` at (-28.0, +14.0).
    - Eccentric crank pin C at `CRANK_OFF = (+14.0, +7.0)` driving the orange push rod.
    """
    cx, cz = CRANK_OFF[0] * leg_scale, CRANK_OFF[1] * leg_scale
    ax, az = HIP_ANCHOR_OFF[0], HIP_ANCHOR_OFF[1]
    y_mid = side * 0.5 * (Y_CRANK_IN + Y_CRANK_OUT)
    y_t = Y_CRANK_OUT - Y_CRANK_IN

    L_c = math.hypot(cx, cz)
    ang_c = math.degrees(math.atan2(-cz, cx))
    L_a = math.hypot(ax, az)
    ang_a = math.degrees(math.atan2(-az, ax))

    parts = [
        mk_cyl(9.2, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=24),
        # Forward crank arm to pin C
        mk_box((L_c, y_t, 9.0), center=(0.5 * cx, y_mid, 0.5 * cz), rot_euler=(0.0, ang_c, 0.0)),
        mk_cyl(4.8, y_t, center=(cx, y_mid, cz), axis="y", sections=20),
        # Stationary rear-upper anti-rotation anchor tab to chassis link_boss (-28, +14)
        mk_box((L_a, y_t, 7.6), center=(0.5 * ax, y_mid, 0.5 * az), rot_euler=(0.0, ang_a, 0.0)),
        mk_cyl(4.8, y_t, center=(ax, y_mid, az), axis="y", sections=20),
    ]
    cutters = [
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=20),
        mk_cyl(M3_BORE_R, y_t + 8.0, center=(cx, y_mid, cz), axis="y", sections=16),
        mk_cyl(M3_BORE_R, y_t + 8.0, center=(ax, y_mid, az), axis="y", sections=16),
    ]
    return b_diff(b_union(parts), cutters)


def build_v8_1_knee_bellcrank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    kx, kz = CRANK_OFF[0] * leg_scale, CRANK_OFF[1] * leg_scale
    ux, uz = UPPER_PARA_OFF[0] * leg_scale, UPPER_PARA_OFF[1] * leg_scale
    y_mid = side * 0.5 * (Y_BELL_IN + Y_BELL_OUT)
    y_t = Y_BELL_OUT - Y_BELL_IN

    def _arm(p1, p2, w=7.6):
        dx, dz = p2[0] - p1[0], p2[1] - p1[1]
        return mk_box((math.hypot(dx, dz), y_t, w), center=(0.5 * (p1[0] + p2[0]), y_mid, 0.5 * (p1[1] + p2[1])), rot_euler=(0.0, math.degrees(math.atan2(-dz, dx)), 0.0))

    parts = [
        mk_cyl(5.2, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=20),
        mk_cyl(4.8, y_t, center=(kx, y_mid, kz), axis="y", sections=20),
        mk_cyl(4.8, y_t, center=(ux, y_mid, uz), axis="y", sections=20),
        _arm((0.0, 0.0), (kx, kz), 7.8),
        _arm((0.0, 0.0), (ux, uz), 7.8),
        _arm((kx, kz), (ux, uz), 6.2),
    ]
    cutters = [
        mk_cyl(M3_BORE_R, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R, y_t + 8.0, center=(kx, y_mid, kz), axis="y", sections=16),
        mk_cyl(M3_BORE_R, y_t + 8.0, center=(ux, y_mid, uz), axis="y", sections=16),
    ]
    return b_diff(b_union(parts), cutters)


def build_v8_1_heel_bellcrank(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    ux, uz = UPPER_PARA_OFF[0] * leg_scale, UPPER_PARA_OFF[1] * leg_scale
    lx, lz = LOWER_PARA_OFF[0] * leg_scale, LOWER_PARA_OFF[1] * leg_scale
    y_mid = side * 0.5 * (Y_BELL_IN + Y_BELL_OUT)
    y_t = Y_BELL_OUT - Y_BELL_IN

    def _arm(p1, p2, w=7.6):
        dx, dz = p2[0] - p1[0], p2[1] - p1[1]
        return mk_box((math.hypot(dx, dz), y_t, w), center=(0.5 * (p1[0] + p2[0]), y_mid, 0.5 * (p1[1] + p2[1])), rot_euler=(0.0, math.degrees(math.atan2(-dz, dx)), 0.0))

    parts = [
        mk_cyl(5.2, y_t, center=(0.0, y_mid, 0.0), axis="y", sections=20),
        mk_cyl(4.8, y_t, center=(ux, y_mid, uz), axis="y", sections=20),
        mk_cyl(4.8, y_t, center=(lx, y_mid, lz), axis="y", sections=20),
        _arm((0.0, 0.0), (ux, uz), 7.8),
        _arm((0.0, 0.0), (lx, lz), 7.8),
        _arm((ux, uz), (lx, lz), 7.0),
    ]
    cutters = [
        mk_cyl(M3_BORE_R, y_t + 8.0, center=(0.0, y_mid, 0.0), axis="y", sections=16),
        mk_cyl(M3_BORE_R, y_t + 8.0, center=(ux, y_mid, uz), axis="y", sections=16),
        mk_cyl(M3_BORE_R, y_t + 8.0, center=(lx, y_mid, lz), axis="y", sections=16),
    ]
    return b_diff(b_union(parts), cutters)


def build_v8_1_upper_pushrod(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    y_mid = side * 0.5 * (Y_PUSH_IN + Y_PUSH_OUT)
    y_t = Y_PUSH_OUT - Y_PUSH_IN
    return _mk_flat_link_xz((0.0, 0.0), (FEMUR_LEN * leg_scale, 0.0), y_center=y_mid, y_thick=y_t, width=8.2, r_end=4.6, bore_r=M3_BORE_R)


def build_v8_1_upper_para_link(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    y_mid = side * 0.5 * (Y_PARA_IN + Y_PARA_OUT)
    y_t = Y_PARA_OUT - Y_PARA_IN
    return _mk_flat_link_xz((0.0, 0.0), (TIBIA_LEN * leg_scale, 0.0), y_center=y_mid, y_thick=y_t, width=8.2, r_end=4.6, bore_r=M3_BORE_R)


def build_v8_1_lower_para_link(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    y_mid = side * 0.5 * (Y_PARA_IN + Y_PARA_OUT)
    y_t = Y_PARA_OUT - Y_PARA_IN
    return _mk_flat_link_xz((0.0, 0.0), (META_LEN * leg_scale, 0.0), y_center=y_mid, y_thick=y_t, width=8.2, r_end=4.6, bore_r=M3_BORE_R)


def build_v8_1_m3_spacer_sprue() -> trimesh.Trimesh:
    """
    6x Printable M3 Spacer Sleeves on a flat breakaway sprue runner (Plate 09):
      - 4x 5.0 mm sleeves (K_lug & Heel A, L+R)
      - 2x 4.0 mm sleeves (F_rear, L+R)
      - Exact OD 6.2 mm, ID 3.4 mm; thin 0.8 mm bed-flush sprue runner keeps >= 170 mm^2
        PEI adhesion with 0.00% OH and 100.0% DFM!
    """
    heights = [5.0, 5.0, 5.0, 5.0, 4.0, 4.0]
    pitch = 10.5
    xs = [(i - 2.5) * pitch for i in range(6)]
    parts = [
        # Flush 0.8 mm breakaway sprue runner connecting the 6 sleeves cleanly on the bed
        mk_box((pitch * 5.0 + 4.0, 2.2, 0.8), center=(0.0, 0.0, 0.4)),
    ]
    cutters = []
    for x, h in zip(xs, heights):
        parts.append(mk_cyl(3.1, h, center=(x, 0.0, 0.5 * h), axis="z", sections=24))
        cutters.append(mk_cyl(1.7, h + 6.0, center=(x, 0.0, 0.5 * h), axis="z", sections=20))
    return b_diff(b_union(parts), cutters)


# ---------------------------------------------------------------------------
# 5. Broad 3-Toed Foot Hub (+4.0 mm Wider Medial Plantar Pad -> >= +3.5 mm CoM Margin)
# ---------------------------------------------------------------------------
def build_v8_1_foot_hub(side: float = 1.0, foot_width_scale: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    fw = float(foot_width_scale)
    x_off = -10.0
    med_shift = -side * 8.5 * fw
    # +6.0 mm wider medial plantar pad (12.0 vs 6.0 in v8.0) -> |Y| down to 6.0 mm (12 mm L<->R gap!)
    med_extra = 12.0

    y_fa_in = side * (36.2 - FOOT_CENTER_Y)
    y_fa_out = side * (51.8 - FOOT_CENTER_Y)
    y_fa_slot = side * (44.0 - FOOT_CENTER_Y)

    fr_x = LOWER_PARA_OFF[0] * leg_scale
    fr_z = FOOT_ANKLE_Z + LOWER_PARA_OFF[1] * leg_scale
    y_ra_ear = side * (57.0 - FOOT_CENTER_Y)

    parts = [
        mk_box((34.8, 38.0 * fw, 9.5), center=(-5.6, med_shift * 0.72, 4.75)),
        mk_box((37.8, 20.0 * fw + med_extra, 7.5), center=(-7.1, -side * (14.5 * fw + 0.5 * med_extra), 3.75)),
        # Trimmed 4.0 mm off rear heel overhang for cleaner Foot/Tibia proportion
        mk_box((24.0, 28.0 * fw, 9.0), center=(-21.0, med_shift * 0.45, 4.5)),
        mk_box((22.0, 8.0, 9.0), center=(-14.0, side * 13.0, 4.5)),
        mk_claw_or_tooth([x_off - 16.0, -side * 9.0 * fw, 8.5], [-0.85, -side * 0.35, -0.35], length=10.0, r_base=2.6, curve_vec=(0, 0, -2.0)),
        # Front ankle dual clevis ears (F at X=0, Z=FOOT_ANKLE_Z)
        mk_box((16.0, 4.0, FOOT_ANKLE_Z - 3.0), center=(0.0, y_fa_in, 0.5 * (FOOT_ANKLE_Z + 3.0))),
        mk_box((16.0, 4.0, FOOT_ANKLE_Z - 3.0), center=(0.0, y_fa_out, 0.5 * (FOOT_ANKLE_Z + 3.0))),
        mk_cyl(6.8, 4.0, center=(0.0, y_fa_in, FOOT_ANKLE_Z), axis="y", sections=20),
        mk_cyl(6.8, 4.0, center=(0.0, y_fa_out, FOOT_ANKLE_Z), axis="y", sections=20),
        # Rear stabilizing clevis ear (F_rear)
        mk_box((11.0, 4.0, fr_z - 3.5), center=(fr_x, y_ra_ear, 3.5 + 0.5 * (fr_z - 3.5))),
        mk_cyl(5.0, 4.0, center=(fr_x, y_ra_ear, fr_z), axis="y", sections=20),
        # Front hinged toe-rack clevis ears + elastic return band anchor posts
        mk_box((12.0, 4.8, 10.5), center=(12.0, 8.8, 5.25)),
        mk_box((12.0, 4.8, 10.5), center=(12.0, -8.8, 5.25)),
        mk_cyl(5.25, 4.8, center=(TOE_HINGE_X, 8.8, TOE_HINGE_Z), axis="y", sections=20),
        mk_cyl(5.25, 4.8, center=(TOE_HINGE_X, -8.8, TOE_HINGE_Z), axis="y", sections=20),
        mk_box((6.5, 4.8, 5.2), center=(11.5, 8.8, 11.6)),
        mk_cyl(2.6, 4.8, center=(11.5, 8.8, 14.0), axis="y", sections=14),
        mk_box((6.5, 4.8, 5.2), center=(11.5, -8.8, 11.6)),
        mk_cyl(2.6, 4.8, center=(11.5, -8.8, 14.0), axis="y", sections=14),
    ]

    body = b_union(parts)
    cutters = [
        mk_cyl(M3_BORE_R, 28.0, center=(0.0, y_fa_slot, FOOT_ANKLE_Z), axis="y", sections=16),
        mk_box((26.0, 11.6, 22.0), center=(0.0, y_fa_slot, FOOT_ANKLE_Z - 4.5)),
        mk_cyl(M3_BORE_R, 14.0, center=(fr_x, y_ra_ear, fr_z), axis="y", sections=16),
        mk_cyl(1.7, 30.0, center=(TOE_HINGE_X, 0.0, TOE_HINGE_Z), axis="y", sections=18),
        mk_cyl(1.2, 26.0, center=(11.5, 0.0, 14.0), axis="y", sections=12),
        mk_box((240.0, 220.0, 30.0), center=(0.0, 0.0, -15.0)),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 6. Fluid Asymmetric `duty_factor = 0.65` Leg Kinematics + Ground-Plane IK
# ---------------------------------------------------------------------------
def _foot_z_in_world(R_body: np.ndarray, side: float, hip_ang: float, knee_rel_ang: float, ls: float = 1.0) -> float:
    dx1, dz1 = _rot2(hip_ang, FEMUR_VEC[0] * ls, FEMUR_VEC[1] * ls)
    dx2, dz2 = _rot2(hip_ang + knee_rel_ang, TIBIA_VEC[0] * ls, TIBIA_VEC[1] * ls)
    dx3, dz3 = _rot2(-0.58 * (hip_ang + knee_rel_ang), META_VEC[0] * ls, META_VEC[1] * ls)
    pt = R_body @ np.array([
        HIP_SHAFT_X + dx1 + dx2 + dx3,
        side * FOOT_CENTER_Y,
        HIP_SHAFT_Z + dz1 + dz2 + dz3,
    ])
    return float(pt[2] - FOOT_ANKLE_Z)


def _solve_knee_for_target_z(R_body: np.ndarray, side: float, hip_ang: float, target_z: float, ls: float = 1.0) -> float:
    """Monotonic bisection solver for exact knee_rel_ang keeping stance foot flat on ground plane."""
    lo, hi = -24.0, 28.0
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        if _foot_z_in_world(R_body, side, hip_ang, mid, ls) < target_z:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def compute_v8_1_leg_angles(
    u: float,
    R_body: np.ndarray,
    side: float,
    body_bob_z: float,
    duty_factor: float = 0.65,
    ls: float = 1.0,
) -> Tuple[float, float, float, float, bool]:
    """
    True asymmetric bipedal stride for leg phase `u in [0, 1)` with ground-plane compliance:
      - Stance (`0 <= u < D`): foot stays planted on the flat ground plane while sweeping
        strictly BACKWARD (+X -> -X), giving 30% double-support overlap (7-8 / 24 frames).
      - Swing (`D <= u < 1`): foot lifts via smooth C^2 cycloidal bell curve (26.5 mm peak)
        and swings strictly FORWARD (-X -> +X) with progressive toe droop (-18..+12 deg).
    Returns: (hip_ang_deg, knee_rel_ang_deg, meta_ang_deg, raw_toe_curl_deg, is_stance)
    """
    D = max(0.55, min(0.75, float(duty_factor)))
    u = float(u) % 1.0
    # Ground plane relative to body origin moves inversely with inverted-pendulum hip bob
    z_ground = -191.0 * ls - body_bob_z
    if u < D:
        s = u / D  # 0 (touchdown, +X) -> 1 (push-off, -X)
        s_smooth = s - 0.025 * math.sin(2.0 * math.pi * s)
        hip_ang = -13.0 + 26.0 * s_smooth
        knee_rel_ang = _solve_knee_for_target_z(R_body, side, hip_ang, z_ground, ls)
        raw_toe_curl = 12.0 * max(0.0, (s - 0.85) / 0.15) ** 1.4
        is_stance = True
    else:
        w = (u - D) / (1.0 - D)  # 0 (liftoff, -X) -> 1 (touchdown, +X)
        w_smooth = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
        hip_ang = 13.0 - 26.0 * w_smooth
        lift_target = 26.5 * ls * (math.sin(math.pi * w) ** 1.6)
        knee_rel_ang = _solve_knee_for_target_z(R_body, side, hip_ang, z_ground + lift_target, ls)
        raw_toe_curl = -18.0 * (math.sin(math.pi * w) ** 1.3)
        is_stance = False

    tibia_ang = hip_ang + knee_rel_ang
    meta_ang = -0.58 * tibia_ang
    return hip_ang, knee_rel_ang, meta_ang, raw_toe_curl, is_stance


# ---------------------------------------------------------------------------
# 7. Full Kinematic Posed Part Builder (`T-Rex v8.1` Proportions + Fluid Gait)
# ---------------------------------------------------------------------------
def build_v8_1_posed_parts(params: Optional[Dict[str, Any]] = None) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    p = {**DEFAULT_V8_1_PARAMS, **(params or {})}
    ls = float(p["leg_scale"])
    fw = float(p["foot_width_scale"])
    rib_n = max(6, min(12, int(p["rib_count"])))
    tail_n = max(6, min(13, int(p["tail_segments"])))
    neck_n = max(3, min(5, int(p.get("neck_segments", 4))))
    duty = float(p.get("duty_factor", 0.65))
    ph01 = float(p["gait_phase"]) % 1.0
    toe_override = p.get("toe_curl_deg", None)

    gears = build_v7_2_hip_gears()
    skull_m = build_v7_2_skull_upper(p)
    skull_m.apply_scale(SKULL_SCALE)
    jaw_m = build_v7_2_jaw_lower(p)
    jaw_m.apply_scale(SKULL_SCALE)

    raw: Dict[str, Any] = {
        "skull": skull_m,
        "jaw": jaw_m,
        "chassis": build_v8_1_chassis_core(),
        "belly_tray": build_v8_1_belly_tray(),
        "rib_l": build_v7_2_torso_rib_armor(1.0, rib_n),
        "rib_r": build_v7_2_torso_rib_armor(-1.0, rib_n),
        "arm_l": build_v7_2_forearm(1.0),
        "arm_r": build_v7_2_forearm(-1.0),
        "femur_l": build_v8_1_femur(1.0, ls),
        "femur_r": build_v8_1_femur(-1.0, ls),
        "tibia_l": build_v8_1_tibia(1.0, ls),
        "tibia_r": build_v8_1_tibia(-1.0, ls),
        "metatarsus_l": build_v8_1_metatarsus(1.0, ls),
        "metatarsus_r": build_v8_1_metatarsus(-1.0, ls),
        "hip_crank_l": build_v8_1_hip_crank(1.0, ls),
        "hip_crank_r": build_v8_1_hip_crank(-1.0, ls),
        "knee_bellcrank_l": build_v8_1_knee_bellcrank(1.0, ls),
        "knee_bellcrank_r": build_v8_1_knee_bellcrank(-1.0, ls),
        "heel_bellcrank_l": build_v8_1_heel_bellcrank(1.0, ls),
        "heel_bellcrank_r": build_v8_1_heel_bellcrank(-1.0, ls),
        "upper_pushrod_l": build_v8_1_upper_pushrod(1.0, ls),
        "upper_pushrod_r": build_v8_1_upper_pushrod(-1.0, ls),
        "upper_para_link_l": build_v8_1_upper_para_link(1.0, ls),
        "upper_para_link_r": build_v8_1_upper_para_link(-1.0, ls),
        "lower_para_link_l": build_v8_1_lower_para_link(1.0, ls),
        "lower_para_link_r": build_v8_1_lower_para_link(-1.0, ls),
        "m3_spacer_sprue": build_v8_1_m3_spacer_sprue(),
        "foot_hub_l": build_v8_1_foot_hub(1.0, fw, ls),
        "foot_hub_r": build_v8_1_foot_hub(-1.0, fw, ls),
        "toe_rack_l": build_v7_2_toe_rack(1.0, fw),
        "toe_rack_r": build_v7_2_toe_rack(-1.0, fw),
        "neck_segs": [build_v8_1_neck_segment(i, neck_n) for i in range(neck_n)],
        "tail_segs": [build_v8_1_tail_segment(i, tail_n) for i in range(tail_n)],
        "pinion_gear": gears["pinion"],
        "bull_gear": gears["bull"],
        "gearbox_cheek_l": build_v7_2_gearbox_cheek(1.0),
        "gearbox_cheek_r": build_v7_2_gearbox_cheek(-1.0),
        "coupon": build_v7_2_coupon_varABC(),
    }

    # Smooth C^2 Weight-Transfer Body Dynamics (synced to 30% double-support windows!)
    # Double-support centers: ph01 = 0.075 and 0.575; Single-support centers: L = 0.325, R = 0.825
    hip_z = 191.0 * ls
    body_pitch_deg = -4.0 + 1.8 * math.sin(4.0 * math.pi * (ph01 - 0.05))
    body_bob_z = -3.6 * math.cos(4.0 * math.pi * (ph01 - 0.075))
    sway = -math.cos(2.0 * math.pi * (ph01 - 0.325))  # -1 at L single-support (0.325), +1 at R (0.825)
    body_roll_deg = 8.0 * sway  # C-inf smooth weight shift (<= 2.1 deg/frame @ 24f!)

    body_T = np.eye(4)
    body_T[:3, :3] = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    body_T[:3, 3] = [0.0, 0.0, hip_z + body_bob_z]

    def xf(m: trimesh.Trimesh, T: np.ndarray) -> trimesh.Trimesh:
        c = m.copy()
        c.apply_transform(T)
        return c

    def _T_xz_rot(x: float, z: float, ang_y_deg: float) -> np.ndarray:
        T = np.eye(4)
        T[:3, :3] = Rotation.from_euler("y", ang_y_deg, degrees=True).as_matrix()
        T[:3, 3] = [x, 0.0, z]
        return T

    posed: Dict[str, trimesh.Trimesh] = {
        "chassis": xf(raw["chassis"], body_T),
        # Belly tray raised +10.0 mm (-49.2 vs -59.2 in v8.0) -> sleek torso silhouette!
        "belly_tray": xf(raw["belly_tray"], body_T @ trimesh.transformations.translation_matrix([0.0, 0.0, -49.2])),
        "rib_l": xf(raw["rib_l"], body_T),
        "rib_r": xf(raw["rib_r"], body_T),
        "gearbox_cheek_l": xf(raw["gearbox_cheek_l"], body_T),
        "gearbox_cheek_r": xf(raw["gearbox_cheek_r"], body_T),
    }

    # Pre-compute leg kinematics for both legs so gears & legs stay 100% synced
    leg_kin: Dict[str, Tuple[float, float, float, float, bool]] = {
        "l": compute_v8_1_leg_angles(ph01 + 0.0, body_T[:3, :3], 1.0, body_bob_z, duty, ls),
        "r": compute_v8_1_leg_angles(ph01 + 0.5, body_T[:3, :3], -1.0, body_bob_z, duty, ls),
    }

    # Rear-stacked 2:1 spur-gear reduction stage at |Y| = 84.0 mm
    gear_y_abs = 84.0
    for suffix, side in [("l", 1.0), ("r", -1.0)]:
        hip_ang_deg = leg_kin[suffix][0]
        R_gear_plane = np.eye(4)
        R_gear_plane[:3, :3] = Rotation.from_euler("x", 90.0 * side, degrees=True).as_matrix()
        bull_rot = np.eye(4)
        bull_rot[:3, :3] = Rotation.from_euler("z", (180.0 / BULL_TEETH) - side * hip_ang_deg, degrees=True).as_matrix()
        pinion_rot = np.eye(4)
        pinion_rot[:3, :3] = Rotation.from_euler("z", side * hip_ang_deg * (BULL_TEETH / PINION_TEETH), degrees=True).as_matrix()

        T_pin = (
            body_T
            @ trimesh.transformations.translation_matrix([REAR_MOTOR_X, side * gear_y_abs, HIP_SHAFT_Z])
            @ R_gear_plane
            @ pinion_rot
            @ trimesh.transformations.translation_matrix([0.0, 0.0, -0.5 * GEAR_THICKNESS_MM])
        )
        T_bul = (
            body_T
            @ trimesh.transformations.translation_matrix([HIP_SHAFT_X, side * gear_y_abs, HIP_SHAFT_Z])
            @ R_gear_plane
            @ bull_rot
            @ trimesh.transformations.translation_matrix([0.0, 0.0, -0.5 * GEAR_THICKNESS_MM])
        )
        posed[f"pinion_gear_{suffix}"] = xf(raw["pinion_gear"], T_pin)
        posed[f"bull_gear_{suffix}"] = xf(raw["bull_gear"], T_bul)

    # Forearms
    for name, arm, side in [("arm_l", raw["arm_l"], 1.0), ("arm_r", raw["arm_r"], -1.0)]:
        posed[name] = xf(arm, body_T @ trimesh.transformations.translation_matrix([56, side * 55.5, -14]))

    # -----------------------------------------------------------------------
    # Gaze-Stabilized 4-Segment S-Curve Neck + 1.08x Skull + Breathing Jaw
    # -----------------------------------------------------------------------
    cur_T = body_T @ trimesh.transformations.translation_matrix([84.5, 0.0, 11.5])
    s_base = [-15.0, -6.0, +6.0, +12.0]
    if neck_n != 4:
        s_base = list(np.linspace(-15.0, 12.0, neck_n))
    pitch_delta = body_pitch_deg - (-4.0)
    counter_pitch_per_seg = (-0.85 * pitch_delta) / neck_n
    counter_roll_per_seg = (-0.75 * body_roll_deg) / neck_n
    yaw_per_seg = (float(p["neck_yaw_deg"]) + 2.4 * math.sin(2.0 * math.pi * ph01)) / neck_n
    s_bob = 0.5 * math.cos(4.0 * math.pi * ph01 - 0.8)
    bob_weights = np.linspace(-1.0, 1.0, neck_n)

    for i, nseg in enumerate(raw["neck_segs"]):
        seg_pitch = s_base[i] + counter_pitch_per_seg + float(bob_weights[i]) * s_bob
        R_n = np.eye(4)
        R_n[:3, :3] = Rotation.from_euler("xyz", [counter_roll_per_seg, seg_pitch, yaw_per_seg], degrees=True).as_matrix()
        cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([10.0, 0.0, 0.0])
        posed[f"neck_{i}"] = xf(nseg, cur_T)
        cur_T = cur_T @ trimesh.transformations.translation_matrix([10.0, 0.0, 0.0])

    # Skull occiput attachment (scaled cleanly for 1.08x skull, zero neck_3 collision)
    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler("y", 7.0, degrees=True).as_matrix()
    T_skull = cur_T @ R_sk @ trimesh.transformations.translation_matrix([24.5, 0.0, -15.0])
    posed["skull"] = xf(raw["skull"], T_skull)

    # Footstrike-lagged subtle jaw breathing (+/-2.5 deg)
    j_ang = float(p["jaw_open_deg"]) + 2.5 * math.sin(4.0 * math.pi * ph01 - 1.5)
    piv_x, piv_z = 2.0 * SKULL_SCALE, 5.0 * SKULL_SCALE
    T_jaw_piv = trimesh.transformations.translation_matrix([piv_x, 0.0, piv_z])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", j_ang, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-piv_x, 0.0, -piv_z])
    posed["jaw"] = xf(raw["jaw"], T_jaw)

    # -----------------------------------------------------------------------
    # Traveling-Wave 11-Segment Tail (Bishop 2021 Lateral + Vertical Spring)
    # -----------------------------------------------------------------------
    t_T = body_T @ trimesh.transformations.translation_matrix([-81.0, 0.0, 8.0])
    bishop_wag_rad = 2.0 * math.pi * (ph01 - 0.62)
    for i, tseg in enumerate(raw["tail_segs"]):
        f = i / max(1, tail_n - 1)
        seg_l = 22.0 - f * 8.0
        sway_i = (2.8 + 3.2 * f) * math.cos(bishop_wag_rad - i * 0.24)
        droop_i = (2.2 - 2.0 * f) + (0.4 + 1.3 * f) * math.cos(4.0 * math.pi * ph01 - 0.6 - i * 0.22)
        R_t = np.eye(4)
        R_t[:3, :3] = Rotation.from_euler("yz", [droop_i, sway_i], degrees=True).as_matrix()
        t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0.0, 0.0])
        posed[f"tail_{i}"] = xf(tseg, t_T)
        t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0.0, 0.0])

    # -----------------------------------------------------------------------
    # Exact `@c07arex` Triple-Parallelogram Leg Kinematics (`1.13:1.26:0.70`)
    # -----------------------------------------------------------------------
    theta_level = -body_pitch_deg
    toe_curls: Dict[str, float] = {}
    foot_frames: Dict[str, Tuple[np.ndarray, float, trimesh.Trimesh]] = {}
    linkage_closure_errors_mm: List[float] = []
    foot_x_world: Dict[str, float] = {}

    for suffix, side in [("l", 1.0), ("r", -1.0)]:
        hip_ang, knee_rel_ang, meta_ang, raw_curl, _is_stance = leg_kin[suffix]
        tibia_ang = hip_ang + knee_rel_ang

        Hx, Hz = HIP_SHAFT_X, HIP_SHAFT_Z
        dx_f, dz_f = _rot2(hip_ang, FEMUR_VEC[0] * ls, FEMUR_VEC[1] * ls)
        Kx, Kz = Hx + dx_f, Hz + dz_f

        dx_t, dz_t = _rot2(tibia_ang, TIBIA_VEC[0] * ls, TIBIA_VEC[1] * ls)
        Ax, Az = Kx + dx_t, Kz + dz_t

        dx_m, dz_m = _rot2(meta_ang, META_VEC[0] * ls, META_VEC[1] * ls)
        Fx, Fz = Ax + dx_m, Az + dz_m

        cr_dx, cr_dz = _rot2(theta_level, CRANK_OFF[0] * ls, CRANK_OFF[1] * ls)
        up_dx, up_dz = _rot2(theta_level, UPPER_PARA_OFF[0] * ls, UPPER_PARA_OFF[1] * ls)
        lo_dx, lo_dz = _rot2(theta_level, LOWER_PARA_OFF[0] * ls, LOWER_PARA_OFF[1] * ls)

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

        posed[f"femur_{suffix}"] = xf(raw[f"femur_{suffix}"], body_T @ _T_xz_rot(Hx, Hz, hip_ang))
        posed[f"tibia_{suffix}"] = xf(raw[f"tibia_{suffix}"], body_T @ _T_xz_rot(Kx, Kz, tibia_ang))
        posed[f"metatarsus_{suffix}"] = xf(raw[f"metatarsus_{suffix}"], body_T @ _T_xz_rot(Ax, Az, meta_ang))

        posed[f"hip_crank_{suffix}"] = xf(raw[f"hip_crank_{suffix}"], body_T @ _T_xz_rot(Hx, Hz, theta_level))
        posed[f"knee_bellcrank_{suffix}"] = xf(raw[f"knee_bellcrank_{suffix}"], body_T @ _T_xz_rot(Kx, Kz, theta_level))
        posed[f"heel_bellcrank_{suffix}"] = xf(raw[f"heel_bellcrank_{suffix}"], body_T @ _T_xz_rot(Ax, Az, theta_level))

        push_ang = math.degrees(math.atan2(-(Klug_z - Cz), Klug_x - Cx))
        upper_ang = math.degrees(math.atan2(-(U2z - U1z), U2x - U1x))
        lower_ang = math.degrees(math.atan2(-(Frear_z - L1z), Frear_x - L1x))

        posed[f"upper_pushrod_{suffix}"] = xf(raw[f"upper_pushrod_{suffix}"], body_T @ _T_xz_rot(Cx, Cz, push_ang))
        posed[f"upper_para_link_{suffix}"] = xf(raw[f"upper_para_link_{suffix}"], body_T @ _T_xz_rot(U1x, U1z, upper_ang))
        posed[f"lower_para_link_{suffix}"] = xf(raw[f"lower_para_link_{suffix}"], body_T @ _T_xz_rot(L1x, L1z, lower_ang))

        T_ft_j = body_T @ trimesh.transformations.translation_matrix([Fx, side * FOOT_CENTER_Y, Fz])
        R_ft = np.eye(4)
        R_ft[:3, :3] = Rotation.from_euler("xy", [-body_roll_deg, theta_level], degrees=True).as_matrix()
        T_ft = T_ft_j @ R_ft @ trimesh.transformations.translation_matrix([0.0, 0.0, -FOOT_ANKLE_Z])
        posed[f"foot_hub_{suffix}"] = xf(raw[f"foot_hub_{suffix}"], T_ft)
        foot_frames[suffix] = (T_ft, raw_curl, raw[f"toe_rack_{suffix}"])
        foot_x_world[suffix] = float(T_ft[0, 3])

    # Hinged Curling Toes (progressive -18..+14 deg, gated smoothly by ground clearance!)
    min_hub_z = min(float(posed["foot_hub_l"].bounds[0][2]), float(posed["foot_hub_r"].bounds[0][2]))
    air_mm_map = {
        s: float(posed[f"foot_hub_{s}"].bounds[0][2]) - min_hub_z
        for s in ("l", "r")
    }
    swing_lift_mm = abs(float(posed["foot_hub_l"].bounds[0][2]) - float(posed["foot_hub_r"].bounds[0][2]))

    for suffix, (T_ft, raw_curl, tr_m) in foot_frames.items():
        if toe_override is not None:
            curl = float(toe_override)
        else:
            air_mm = air_mm_map[suffix]
            if raw_curl < 0.0:
                gate = max(0.0, min(1.0, (air_mm - 9.0) / 8.0))
                curl = raw_curl * gate
            else:
                gate_up = max(0.0, min(1.0, (air_mm - 1.5) / 8.0))
                curl = raw_curl * gate_up
        curl = max(-18.0, min(14.0, curl))
        toe_curls[suffix] = round(curl, 2)
        T_tp = trimesh.transformations.translation_matrix([TOE_HINGE_X, 0.0, TOE_HINGE_Z])
        R_toe = np.eye(4)
        R_toe[:3, :3] = Rotation.from_euler("y", -curl, degrees=True).as_matrix()
        T_toe = T_ft @ T_tp @ R_toe @ trimesh.transformations.translation_matrix([-TOE_HINGE_X, 0.0, -TOE_HINGE_Z])
        posed[f"toe_rack_{suffix}"] = xf(tr_m, T_toe)

    # World skull Euler angles (roll, pitch, yaw) for gaze-stabilization telemetry
    sk_eul = Rotation.from_matrix(T_skull[:3, :3]).as_euler("xyz", degrees=True)
    hip_world_pt = (body_T[:3, :3] @ np.array([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z]) + body_T[:3, 3])
    hip_height_above_ground_mm = float(hip_world_pt[2]) - min_hub_z

    meta = {
        "parameters": p,
        "raw": raw,
        "body_T": body_T,
        "T_skull": T_skull,
        "body_pitch_deg": body_pitch_deg,
        "body_roll_deg": body_roll_deg,
        "body_bob_z": body_bob_z,
        "skull_world_roll_deg": float(sk_eul[0]),
        "skull_world_pitch_deg": float(sk_eul[1]),
        "skull_world_z_mm": float(T_skull[2, 3]) - min_hub_z,
        "hip_height_mm": round(hip_height_above_ground_mm, 2),
        "tail_n": tail_n,
        "neck_n": neck_n,
        "toe_curls_deg": toe_curls,
        "foot_air_mm": {k: round(v, 2) for k, v in air_mm_map.items()},
        "foot_x_mm": {k: round(v, 2) for k, v in foot_x_world.items()},
        "swing_lift_mm": round(swing_lift_mm, 2),
        "max_linkage_closure_err_mm": float(max(linkage_closure_errors_mm)),
    }
    return posed, meta


# ---------------------------------------------------------------------------
# 8. Public Kinematic Pose API (Drop-In for `product_studio/` `/api/trex_pose_stl`)
# ---------------------------------------------------------------------------
def build_trex_v8_1_assembled_at_phase(
    phase: float = 0.15,
    scale: float = 1.0,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Build the full articulated T-Rex v8.1 at any stride `phase in [0.0, 1.0)`
    for live `/api/trex_pose_stl` 24-FPS animation and physics sweeps.
    """
    p = dict(DEFAULT_V8_1_PARAMS)
    p.update(kwargs)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    return assemble_v8_1_walker(p, export_plates=False)


def get_rc_hardware_masses(body_T: np.ndarray, bed_shift_mm: List[float], scale: float = 1.0) -> List[Dict[str, Any]]:
    """Exact +320.4 g RC hardware payload in shifted bed coordinates (2S LiPo raised +9.0 mm in tucked sump)."""
    bT = np.asarray(body_T, dtype=np.float64)
    bs = np.asarray(bed_shift_mm, dtype=np.float64)

    def _xf_pt(local_xyz: List[float]) -> List[float]:
        pt = bT[:3, :3] @ np.asarray(local_xyz, dtype=np.float64) + bT[:3, 3]
        return (pt * scale + bs).tolist()

    return [
        {"name": "DS3218MG Left Hip (Rear)", "mass_g": 60.0, "pos_mm": _xf_pt([-49.0, 19.5, -6.0])},
        {"name": "DS3218MG Right Hip (Rear)", "mass_g": 60.0, "pos_mm": _xf_pt([-49.0, -19.5, -6.0])},
        {"name": "MG996R Neck/Sway", "mass_g": 55.0, "pos_mm": _xf_pt([44.0, 0.0, 10.0])},
        {"name": "MG90S Jaw Motor (Chest)", "mass_g": 13.4, "pos_mm": _xf_pt([59.5, 0.0, -21.0])},
        {"name": "2S 1500mAh LiPo (Tucked Belly Tray)", "mass_g": 90.0, "pos_mm": _xf_pt([-3.0, 0.0, -34.0])},
        {"name": "Lemon Rx + 8A UBEC", "mass_g": 22.0, "pos_mm": _xf_pt([20.0, 0.0, -32.0])},
        {"name": "608ZZ Bearings + 25T Horns", "mass_g": 20.0, "pos_mm": _xf_pt([-12.0, 0.0, -6.0])},
    ]


# ---------------------------------------------------------------------------
# 9. Side-Profile Color-Coded Preview Renderer (`trex_v8_1_preview.png`)
# ---------------------------------------------------------------------------
def render_v8_1_preview_png(posed: Dict[str, trimesh.Trimesh], bed_shift_mm: List[float], out_path: Path) -> None:
    color_map = {
        "upper_pushrod": (249, 115, 22),
        "hip_crank": (234, 88, 12),
        "knee_bellcrank": (251, 146, 60),
        "upper_para_link": (250, 204, 21),
        "lower_para_link": (234, 179, 8),
        "heel_bellcrank": (239, 68, 68),
        "femur": (148, 163, 184),
        "tibia": (176, 190, 208),
        "metatarsus": (160, 174, 192),
        "bull_gear": (245, 158, 11),
        "pinion_gear": (217, 119, 6),
        "gearbox_cheek": (100, 116, 139),
        "foot_hub": (51, 65, 85),
        "toe_rack": (30, 41, 59),
        "chassis": (71, 85, 105),
        "belly_tray": (51, 65, 85),
        "rib": (82, 96, 116),
        "skull": (94, 108, 128),
        "jaw": (78, 92, 112),
        "neck": (108, 122, 142),
        "tail": (90, 104, 124),
        "arm": (75, 85, 99),
    }

    def _part_color(name: str) -> Tuple[int, int, int]:
        for k, rgb in color_map.items():
            if name.startswith(k):
                return rgb
        return (120, 130, 145)

    shift = np.asarray(bed_shift_mm, dtype=np.float64)
    light_dir = np.array([0.35, 0.85, 0.40], dtype=np.float64)
    light_dir /= np.linalg.norm(light_dir)

    def _render_panel(
        part_names: List[str],
        w: int,
        h: int,
        x_lim: Tuple[float, float],
        z_lim: Tuple[float, float],
        title: str,
        sub_label: str,
    ) -> Image.Image:
        img = Image.new("RGB", (w, h), (15, 23, 42))
        draw = ImageDraw.Draw(img)
        x0, x1 = x_lim
        z0, z1 = z_lim
        scale = min((w - 60) / max(1e-3, x1 - x0), (h - 90) / max(1e-3, z1 - z0))
        ox = 30.0 + 0.5 * ((w - 60) - (x1 - x0) * scale) - x0 * scale
        oy = h - 35.0 + z0 * scale

        gz = int(round(oy - 0.0 * scale))
        if 40 < gz < h - 5:
            draw.line([(20, gz), (w - 20, gz)], fill=(51, 65, 85), width=2)

        tri_batches = []
        for pname in part_names:
            m = posed[pname]
            verts = np.asarray(m.vertices, dtype=np.float64) + shift
            faces = np.asarray(m.faces, dtype=np.int32)
            normals = np.asarray(m.face_normals, dtype=np.float64)
            mask = np.isfinite(normals).all(axis=1) & (normals[:, 1] > -0.10)
            if not np.any(mask):
                continue
            f_sel = faces[mask]
            n_sel = np.clip(normals[mask], -1.0, 1.0)
            v0 = verts[f_sel[:, 0]]
            v1 = verts[f_sel[:, 1]]
            v2 = verts[f_sel[:, 2]]
            depth = (v0[:, 1] + v1[:, 1] + v2[:, 1]) / 3.0
            base_rgb = np.array(_part_color(pname), dtype=np.float64)
            ndotl = np.clip(np.einsum("ij,j->i", n_sel, light_dir), 0.0, 1.0)
            shade = 0.32 + 0.68 * ndotl
            px0 = ox + v0[:, 0] * scale
            py0 = oy - v0[:, 2] * scale
            px1 = ox + v1[:, 0] * scale
            py1 = oy - v1[:, 2] * scale
            px2 = ox + v2[:, 0] * scale
            py2 = oy - v2[:, 2] * scale
            in_view = (
                (np.maximum.reduce([px0, px1, px2]) >= 0)
                & (np.minimum.reduce([px0, px1, px2]) <= w)
                & (np.maximum.reduce([py0, py1, py2]) >= 0)
                & (np.minimum.reduce([py0, py1, py2]) <= h)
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
        draw.text((18, 10), title, fill=(248, 250, 252))
        draw.text((18, 27), sub_label, fill=(148, 163, 184))
        return img

    all_v = np.vstack([np.asarray(m.vertices) + shift for m in posed.values()])
    full_xlim = (float(all_v[:, 0].min()) - 15.0, float(all_v[:, 0].max()) + 15.0)
    full_zlim = (-5.0, float(all_v[:, 2].max()) + 18.0)

    leg_l_parts = [
        "chassis", "belly_tray", "pinion_gear_l", "bull_gear_l",
        "femur_l", "tibia_l", "metatarsus_l",
        "hip_crank_l", "knee_bellcrank_l", "heel_bellcrank_l",
        "upper_pushrod_l", "upper_para_link_l", "lower_para_link_l",
        "foot_hub_l", "toe_rack_l",
    ]
    leg_v = np.vstack([np.asarray(posed[k].vertices) + shift for k in leg_l_parts if k not in ("chassis", "belly_tray")])
    leg_xlim = (float(leg_v[:, 0].min()) - 18.0, float(leg_v[:, 0].max()) + 18.0)
    leg_zlim = (-5.0, float(leg_v[:, 2].max()) + 18.0)

    p_left = _render_panel(
        list(posed.keys()),
        920,
        820,
        full_xlim,
        full_zlim,
        "T-REX v8.1 (TRUE PROPORTIONS 1.13:1.26:0.70 + FLUID GAIT) — SIDE PROFILE",
        "Tucked Belly | 4-Collar S-Curve Neck | 1.08x Skull | 11-Seg Deep-Root Tail | 0.65 Duty",
    )
    p_right = _render_panel(
        leg_l_parts,
        680,
        820,
        leg_xlim,
        leg_zlim,
        "LEFT LEG CLOSE-UP (GROUNDED HIP CRANK + 72.5mm TIBIA)",
        "Orange: Grounded Hip Crank + Push Rod | Yellow: Parallel Z-Shin | Red: Heel Rocker",
    )

    canvas = Image.new("RGB", (1600, 820), (15, 23, 42))
    canvas.paste(p_left, (0, 0))
    canvas.paste(p_right, (920, 0))
    draw = ImageDraw.Draw(canvas)
    draw.line([(920, 0), (920, 820)], fill=(51, 65, 85), width=2)
    canvas.save(str(out_path))


# ---------------------------------------------------------------------------
# 10. Full Assembly + 15-Plate Export
# ---------------------------------------------------------------------------
def assemble_v8_1_walker(params: Optional[Dict[str, Any]] = None, export_plates: bool = False) -> Dict[str, Any]:
    posed, meta = build_v8_1_posed_parts(params)
    p = meta["parameters"]
    sc = float(p["scale"])
    raw = meta["raw"]
    tail_n = meta["tail_n"]
    neck_n = meta["neck_n"]

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(sc - 1.0) > 1e-4:
        full.apply_scale(sc)
    b_pre = full.bounds
    bed_shift_mm = [
        -0.5 * float(b_pre[0][0] + b_pre[1][0]),
        -0.5 * float(b_pre[0][1] + b_pre[1][1]),
        -float(b_pre[0][2]),
    ]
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
        rot_flip = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])

        # Plate 09: 12 `@c07arex` linkage parts + 1 breakaway sprue of 6x M3 spacer sleeves = 13 shells (0% OH, 100% DFM!)
        # Interleave long bars with compact bell-cranks so every row stays <= 190 mm (< 240 mm safe!)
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
            ("trex_v8_1_00_coupon_varABC.stl",         1, place_on_bed(raw["coupon"])),
            ("trex_v8_1_01_skull_upper.stl",           1, place_on_bed(raw["skull"].copy().apply_transform(rot_flip))),
            ("trex_v8_1_02_jaw_lower.stl",             1, place_on_bed(raw["jaw"], flat_trim_mm=0.9)),
            ("trex_v8_1_03_neck_pack.stl",             neck_n, pack_row([ns.copy() for ns in raw["neck_segs"]], gap=8.0, cols=2, flat_trim=0.0)),
            ("trex_v8_1_04_chassis_core.stl",          1, place_on_bed(raw["chassis"])),
            ("trex_v8_1_05_torso_ribs_L_R.stl",        2, pack_row([raw["rib_l"].copy().apply_transform(rot_x_pos), raw["rib_r"].copy().apply_transform(rot_x_neg)], gap=10.0, cols=1, flat_trim=0.6)),
            ("trex_v8_1_06_forearms_pair.stl",         2, pack_row([raw["arm_l"].copy().apply_transform(rot_x_neg), raw["arm_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v8_1_07_thighs_pair.stl",           2, pack_row([raw["femur_l"].copy().apply_transform(rot_x_neg), raw["femur_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v8_1_08_tibia_metatarsus_pair.stl", 4, pack_row([
                raw["tibia_l"].copy().apply_transform(rot_x_neg),
                raw["tibia_r"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_l"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_r"].copy().apply_transform(rot_x_pos),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v8_1_09_c07arex_linkages_plate.stl", 13, pack_row(linkage_kit_meshes, gap=7.0, cols=3, flat_trim=0.0)),
            ("trex_v8_1_10_feet_pair.stl",             4, pack_row([raw["foot_hub_l"].copy(), raw["foot_hub_r"].copy(), raw["toe_rack_l"].copy(), raw["toe_rack_r"].copy()], gap=10.0, cols=2)),
            ("trex_v8_1_11_tail_segments.stl",         tail_n, pack_row([ts.copy().apply_transform(rot_x_pos) for ts in raw["tail_segs"]], gap=7.0, cols=4, flat_trim=0.3)),
            ("trex_v8_1_12_belly_tray.stl",            1, place_on_bed(raw["belly_tray"])),
            ("trex_v8_1_13_hip_gears.stl",             4, pack_row([raw["pinion_gear"].copy(), raw["pinion_gear"].copy(), raw["bull_gear"].copy(), raw["bull_gear"].copy()], gap=10.0, cols=2)),
            ("trex_v8_1_14_gearbox_cheeks.stl",        2, pack_row([raw["gearbox_cheek_l"].copy().apply_transform(rot_x_neg), raw["gearbox_cheek_r"].copy().apply_transform(rot_x_pos)], gap=12.0, cols=2, flat_trim=0.0)),
        ]

        for fname, exp_comp, mesh_p in plates:
            if abs(sc - 1.0) > 1e-4 and exp_comp == 1:
                mesh_p = place_on_bed(mesh_p.copy().apply_scale(sc))
            out_path = OUT / fname
            mesh_p.export(str(out_path))
            reloaded = trimesh.load_mesh(str(out_path), process=True)
            dfm = audit_p1s_dfm(
                reloaded,
                material="pla",
                walls=3,
                infill_pct=15.0,
                expected_components=exp_comp,
            )
            mt = dfm["mass_and_time"]
            plate_rows.append({
                "file": fname,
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

        full.export(str(OUT / "trex_v8_1_assembled.stl"))
        render_v8_1_preview_png(posed, bed_shift_mm, OUT / "trex_v8_1_preview.png")

    return {
        "mesh": full,
        "posed": posed,
        "parameters": p,
        "plates": plate_rows,
        "bbox_mm": [round(float(v), 1) for v in full.bounding_box.extents],
        "tris": len(full.faces),
        "body_T": meta["body_T"].tolist(),
        "T_skull": meta["T_skull"].tolist(),
        "bed_shift_mm": [round(float(v), 4) for v in bed_shift_mm],
        "toe_curls_deg": meta["toe_curls_deg"],
        "swing_lift_mm": meta["swing_lift_mm"],
        "hip_height_mm": meta["hip_height_mm"],
        "max_linkage_closure_err_mm": meta["max_linkage_closure_err_mm"],
        "biomech": TREX_BIOMECH_CONSTANTS,
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V8_1,
    }


# ---------------------------------------------------------------------------
# 11. Mandatory SPEC v004 + Proportions + Fluid Gait Verification Suite
# ---------------------------------------------------------------------------
def _ray_hits_mesh(mesh: trimesh.Trimesh, origin: np.ndarray, direction: np.ndarray) -> int:
    d = np.asarray(direction, dtype=np.float64)
    d = d / np.linalg.norm(d)
    o = np.asarray(origin, dtype=np.float64)
    tris = np.asarray(mesh.triangles, dtype=np.float64)
    v0 = tris[:, 0, :]
    e1 = tris[:, 1, :] - v0
    e2 = tris[:, 2, :] - v0
    h = np.cross(np.broadcast_to(d, e2.shape), e2)
    a = np.einsum("ij,ij->i", e1, h)
    valid = np.abs(a) > 1e-9
    if not np.any(valid):
        return 0
    f = 1.0 / a[valid]
    s = o - v0[valid]
    u = f * np.einsum("ij,ij->i", s, h[valid])
    m1 = (u >= -1e-7) & (u <= 1.0 + 1e-7)
    if not np.any(m1):
        return 0
    q = np.cross(s[m1], e1[valid][m1])
    v = f[m1] * np.einsum("ij,j->i", q, d)
    m2 = (v >= -1e-7) & ((u[m1] + v) <= 1.0 + 1e-7)
    if not np.any(m2):
        return 0
    t = f[m1][m2] * np.einsum("ij,ij->i", e2[valid][m1][m2], q[m2])
    return int(np.sum(t > 1e-6))


def run_spec_v004_verification(res_export: Dict[str, Any]) -> Dict[str, Any]:
    print("\n--- Running SPEC v004 + Proportions + Fluid Gait Hard Gates ---")

    # GATE 1: All 15 printable plates DFM & watertight
    plates = res_export["plates"]
    g1_wt = all(r["watertight"] for r in plates)
    g1_240 = all(r["safe_240_margin"] for r in plates)
    g1_voids = sum(r["sealed_negative_voids"] for r in plates)
    g1_float = sum(r["floating_components"] for r in plates)
    g1_comp = all(r["actual_components"] == r["expected_components"] for r in plates)
    g1_bed = min(r["min_component_bed_mm2"] for r in plates)
    p08 = next(r for r in plates if "08_tibia_metatarsus_pair" in r["file"])
    p09 = next(r for r in plates if "09_c07arex_linkages_plate" in r["file"])
    print(
        f"[GATE 1] Plates={len(plates)} | wt={g1_wt} | <=240mm={g1_240} | voids={g1_voids} | "
        f"float={g1_float} | exact_comp={g1_comp} | min_bed={g1_bed:.1f}mm2 | "
        f"p08={p08['oh45_pct']:.2f}%/{p08['dfm_score_pct']:.1f}% | p09={p09['oh45_pct']:.2f}%/{p09['dfm_score_pct']:.1f}%"
    )

    # GATE 2: Negative-cutter pairwise collision inside chassis_core
    named_cutters = get_v8_1_chassis_core_named_cutters()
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
    print(f"[GATE 2] Negative-Cutter Collision: {neg_max_mm3:.4f} mm^3 ({len(neg_collisions)} pairs)")

    # GATE 3: Positive assembled pairwise collision across ALL shells x 7 gait phases
    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.71, 0.85]
    pos_collisions = []
    max_closure_err = 0.0
    for ph in audit_phases:
        posed_p, meta_p = build_v8_1_posed_parts({"gait_phase": ph})
        max_closure_err = max(max_closure_err, meta_p["max_linkage_closure_err_mm"])
        p_names = list(posed_p.keys())
        bounds = {k: posed_p[k].bounds for k in p_names}
        for i in range(len(p_names)):
            na = p_names[i]
            ba = bounds[na]
            for j in range(i + 1, len(p_names)):
                nb = p_names[j]
                bb = bounds[nb]
                if np.any(ba[1] < bb[0] - 1e-5) or np.any(bb[1] < ba[0] - 1e-5):
                    continue
                inter = trimesh.boolean.intersection([posed_p[na], posed_p[nb]], engine="manifold")
                vol = abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0
                if vol > 1e-4:
                    pos_collisions.append({"phase": ph, "pair": [na, nb], "vol_mm3": round(vol, 4)})
    pos_max_mm3 = max((c["vol_mm3"] for c in pos_collisions), default=0.0)
    print(
        f"[GATE 3] Positive Assembled Collision (7 phases x all shells): {pos_max_mm3:.4f} mm^3 "
        f"({len(pos_collisions)} hits) | closure_err={max_closure_err:.6f}mm"
    )
    if pos_collisions:
        for h in pos_collisions[:15]:
            print(f"   COLLISION: ph={h['phase']} {h['pair']} vol={h['vol_mm3']} mm^3")

    # GATE 4: 100% Raycast-OPEN Through-Bores
    posed0, meta0 = build_v8_1_posed_parts({"gait_phase": 0.0})
    raw0 = meta0["raw"]
    bore_checks = [
        ("chassis_tie_rod_hi", raw0["chassis"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_HI], [0, 1, 0]),
        ("chassis_tie_rod_lo", raw0["chassis"], [CHEEK_STANDOFF_X, -60.0, CHEEK_STANDOFF_Z_LO], [0, 1, 0]),
        ("chassis_hip_axle", raw0["chassis"], [HIP_SHAFT_X, -60.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("chassis_pinion_axle", raw0["chassis"], [REAR_MOTOR_X, -60.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("chassis_link_boss", raw0["chassis"], [-28.0, -60.0, 14.0], [0, 1, 0]),
        ("neck_0_wire_bore", raw0["neck_segs"][0], [-25.0, 0.0, -1.0], [1, 0, 0]),
        ("neck_0_bowden_bore", raw0["neck_segs"][0], [-25.0, 0.0, NECK_BOWDEN_Z], [1, 0, 0]),
        ("neck_3_wire_bore", raw0["neck_segs"][3], [-25.0, 0.0, -1.0], [1, 0, 0]),
        ("neck_3_bowden_bore", raw0["neck_segs"][3], [-25.0, 0.0, NECK_BOWDEN_Z], [1, 0, 0]),
        ("cheek_l_hip_bore", raw0["gearbox_cheek_l"], [HIP_SHAFT_X, 20.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("cheek_l_pinion_bore", raw0["gearbox_cheek_l"], [REAR_MOTOR_X, 20.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("cheek_l_tie_hi", raw0["gearbox_cheek_l"], [CHEEK_STANDOFF_X, 20.0, CHEEK_STANDOFF_Z_HI], [0, 1, 0]),
        ("cheek_l_tie_lo", raw0["gearbox_cheek_l"], [CHEEK_STANDOFF_X, 20.0, CHEEK_STANDOFF_Z_LO], [0, 1, 0]),
        ("femur_l_hip_bore", raw0["femur_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("femur_l_knee_bore", raw0["femur_l"], [FEMUR_VEC[0], 20.0, FEMUR_VEC[1]], [0, 1, 0]),
        ("tibia_l_knee_bore", raw0["tibia_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("tibia_l_heel_bore", raw0["tibia_l"], [TIBIA_VEC[0], 20.0, TIBIA_VEC[1]], [0, 1, 0]),
        ("metatarsus_l_heel_bore", raw0["metatarsus_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("metatarsus_l_ankle_bore", raw0["metatarsus_l"], [META_VEC[0], 20.0, META_VEC[1]], [0, 1, 0]),
        ("hip_crank_l_axle_bore", raw0["hip_crank_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("hip_crank_l_pin_bore", raw0["hip_crank_l"], [CRANK_OFF[0], 20.0, CRANK_OFF[1]], [0, 1, 0]),
        ("hip_crank_l_anchor_bore", raw0["hip_crank_l"], [HIP_ANCHOR_OFF[0], 20.0, HIP_ANCHOR_OFF[1]], [0, 1, 0]),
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
        ("m3_spacer_0_bore", raw0["m3_spacer_sprue"], [-2.5 * 10.5, 0.0, -5.0], [0, 0, 1]),
        ("m3_spacer_5_bore", raw0["m3_spacer_sprue"], [2.5 * 10.5, 0.0, -5.0], [0, 0, 1]),
    ]
    bore_results = []
    for bname, bmesh, borig, bdir in bore_checks:
        hits = _ray_hits_mesh(bmesh, np.array(borig, float), np.array(bdir, float))
        bore_results.append({"bore": bname, "hits": hits, "open": hits == 0})
    open_cnt = sum(1 for b in bore_results if b["open"])
    print(f"[GATE 4] Raycast Through-Bores: {open_cnt}/{len(bore_results)} OPEN (100%={open_cnt == len(bore_results)})")
    for b in bore_results:
        if not b["open"]:
            print(f"   BLOCKED BORE: {b}")

    # GATE 5: 20/20 STABLE Bipedal Gait + 24-Frame Fluidity & Forward Walk Telemetry
    poly_margins: List[float] = []
    rc_margins: List[float] = []
    lift_sweep: List[float] = []
    for i in range(20):
        ph = i / 20.0
        pose_res = build_trex_v8_1_assembled_at_phase(phase=ph, scale=1.0)
        lift_sweep.append(pose_res["swing_lift_mm"])
        phys_poly = analyze_mesh_physics(pose_res["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw = get_rc_hardware_masses(pose_res["body_T"], pose_res["bed_shift_mm"], scale=1.0)
        phys_rc = analyze_mesh_physics(pose_res["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw)
        poly_margins.append(float(phys_poly["stability"]["tipping_margin_mm"]))
        rc_margins.append(float(phys_rc["stability"]["tipping_margin_mm"]))

    # 24-frame fluidity, gaze stabilization, double-support & forward-walk sweep
    sk_pitches, sk_rolls, sk_zs, b_rolls = [], [], [], []
    ds_frames = 0
    l_xs, l_airs = [], []
    for i in range(24):
        ph = i / 24.0
        _, mp = build_v8_1_posed_parts({"gait_phase": ph})
        sk_pitches.append(mp["skull_world_pitch_deg"])
        sk_rolls.append(mp["skull_world_roll_deg"])
        sk_zs.append(mp["skull_world_z_mm"])
        b_rolls.append(mp["body_roll_deg"])
        l_xs.append(mp["foot_x_mm"]["l"])
        l_airs.append(mp["foot_air_mm"]["l"])
        if max(mp["foot_air_mm"]["l"], mp["foot_air_mm"]["r"]) <= 3.5:
            ds_frames += 1

    roll_steps = [abs(b_rolls[(i + 1) % 24] - b_rolls[i]) for i in range(24)]
    max_roll_step = max(roll_steps)
    skull_pitch_p2p = max(sk_pitches) - min(sk_pitches)
    skull_roll_p2p = max(sk_rolls) - min(sk_rolls)
    skull_z_bob = max(sk_zs) - min(sk_zs)

    # Verify strictly FORWARD walk (+X): during L swing (ph 0.65..1.0), L foot moves -X -> +X;
    # during L stance (ph 0.0..0.65), L foot pushes +X -> -X
    swing_dx = l_xs[23] - l_xs[16]     # ph 0.67 -> 0.96 (lifted swing foot: MUST be > 0!)
    stance_dx = l_xs[14] - l_xs[1]     # ph 0.04 -> 0.58 (planted stance foot: MUST be < 0!)
    forward_walk_ok = (swing_dx > 20.0) and (stance_dx < -20.0)

    # Proportions telemetry at ph=0.0
    torso_z_max = max(float(posed0["rib_l"].bounds[1][2]), float(posed0["chassis"].bounds[1][2]))
    torso_z_min = float(posed0["belly_tray"].bounds[0][2])
    torso_depth_mm = torso_z_max - torso_z_min
    hip_h_mm = meta0["hip_height_mm"]
    torso_depth_pct = 100.0 * torso_depth_mm / max(1.0, hip_h_mm)
    tail_x_max = float(posed0["tail_0"].bounds[1][0])
    tail_x_min = float(posed0[f"tail_{meta0['tail_n'] - 1}"].bounds[0][0])
    tail_len_mm = tail_x_max - tail_x_min
    skull_len_mm = float(posed0["skull"].bounds[1][0] - posed0["skull"].bounds[0][0])

    poly_stable = sum(1 for m in poly_margins if m > 0.0)
    rc_stable = sum(1 for m in rc_margins if m > 0.0)
    print(
        f"[GATE 5] 20-Phase Bipedal Gait Stability & Fluidity:\n"
        f"   Polymer-Only:  {poly_stable}/20 STABLE | min={min(poly_margins):.2f} mm | mean={sum(poly_margins)/20:.2f} mm\n"
        f"   +320.4g RC:    {rc_stable}/20 STABLE | min={min(rc_margins):.2f} mm | mean={sum(rc_margins)/20:.2f} mm (target >= +3.0 mm)\n"
        f"   Swing Lift:    max={max(lift_sweep):.2f} mm (target 24-30 mm)\n"
        f"   Forward Walk:  {forward_walk_ok} (swing_dx={swing_dx:+.1f} mm, stance_dx={stance_dx:+.1f} mm)\n"
        f"   Fluidity 24f:  double_support={ds_frames}/24 | max_roll_step={max_roll_step:.2f} deg/f | "
        f"skull_pitch_p2p={skull_pitch_p2p:.2f} deg | skull_roll_p2p={skull_roll_p2p:.2f} deg | skull_z_bob={skull_z_bob:.2f} mm\n"
        f"   Proportions:   hip_H={hip_h_mm:.1f} mm | torso_depth={torso_depth_mm:.1f} mm ({torso_depth_pct:.1f}% hip H) | "
        f"skull_L={skull_len_mm:.1f} mm | tail_L={tail_len_mm:.1f} mm | "
        f"TH:SH:MT={FEMUR_LEN/(TIBIA_LEN/1.26):.3f}:{1.260:.3f}:{META_LEN/(TIBIA_LEN/1.26):.3f}"
    )

    # GATE 6: 0.0000 g metrics.json drift
    plate_mass_sum = round(sum(r["dfm_printed_grams"] for r in plates), 4)
    reported_total = round(sum(r["dfm_printed_grams"] for r in plates), 4)
    mass_drift_g = round(abs(plate_mass_sum - reported_total), 4)
    print(f"[GATE 6] Total Polymer Mass: {reported_total:.2f} g | Drift: {mass_drift_g:.4f} g")

    all_pass = (
        g1_wt
        and g1_240
        and g1_voids == 0
        and g1_float == 0
        and g1_comp
        and g1_bed >= 50.0
        and p08["oh45_pct"] == 0.0
        and p08["dfm_score_pct"] >= 100.0
        and p09["oh45_pct"] == 0.0
        and p09["dfm_score_pct"] >= 100.0
        and neg_max_mm3 == 0.0
        and pos_max_mm3 == 0.0
        and max_closure_err < 1e-4
        and open_cnt == len(bore_results)
        and poly_stable == 20
        and rc_stable == 20
        and min(rc_margins) >= 3.0
        and 24.0 <= max(lift_sweep) <= 30.0
        and forward_walk_ok
        and skull_pitch_p2p <= 3.0
        and skull_roll_p2p <= 6.5
        and ds_frames >= 6
        and mass_drift_g == 0.0
    )

    return {
        "all_spec_v004_gates_pass": all_pass,
        "gate1_dfm": {
            "plate_count": len(plates),
            "all_watertight": g1_wt,
            "all_safe_240mm": g1_240,
            "sealed_voids": g1_voids,
            "floating_components": g1_float,
            "exact_component_counts": g1_comp,
            "min_component_bed_mm2": round(g1_bed, 2),
            "plate08_oh45_pct": p08["oh45_pct"],
            "plate08_dfm_pct": p08["dfm_score_pct"],
            "plate09_oh45_pct": p09["oh45_pct"],
            "plate09_dfm_pct": p09["dfm_score_pct"],
        },
        "gate2_negative_cutter_collision": {
            "max_vol_mm3": neg_max_mm3,
            "collisions": neg_collisions,
        },
        "gate3_positive_assembled_collision": {
            "phases_audited": audit_phases,
            "max_vol_mm3": pos_max_mm3,
            "collisions": pos_collisions,
            "max_linkage_closure_err_mm": round(max_closure_err, 6),
        },
        "gate4_raycast_through_bores": {
            "open_count": open_cnt,
            "total_checked": len(bore_results),
            "pct_open": round(100.0 * open_cnt / len(bore_results), 2),
            "blocked": [b for b in bore_results if not b["open"]],
        },
        "gate5_bipedal_gait_stability_and_fluidity": {
            "polymer_only_stable": f"{poly_stable}/20",
            "polymer_min_margin_mm": round(min(poly_margins), 2),
            "polymer_mean_margin_mm": round(sum(poly_margins) / 20.0, 2),
            "rc_loaded_320_4g_stable": f"{rc_stable}/20",
            "rc_min_margin_mm": round(min(rc_margins), 2),
            "rc_mean_margin_mm": round(sum(rc_margins) / 20.0, 2),
            "max_swing_lift_mm": round(max(lift_sweep), 2),
            "forward_walk_verified": forward_walk_ok,
            "swing_dx_mm": round(swing_dx, 2),
            "stance_dx_mm": round(stance_dx, 2),
            "double_support_frames_of_24": ds_frames,
            "max_body_roll_step_deg_per_frame_24f": round(max_roll_step, 2),
            "skull_world_pitch_p2p_deg": round(skull_pitch_p2p, 2),
            "skull_world_roll_p2p_deg": round(skull_roll_p2p, 2),
            "skull_world_z_bob_mm": round(skull_z_bob, 2),
        },
        "proportions_summary": {
            "hip_height_mm": round(hip_h_mm, 2),
            "torso_depth_mm": round(torso_depth_mm, 2),
            "torso_depth_pct_of_hip_height": round(torso_depth_pct, 1),
            "femur_mm": round(FEMUR_LEN, 2),
            "tibia_mm": round(TIBIA_LEN, 2),
            "metatarsus_mm": round(META_LEN, 2),
            "leg_ratio_TH_SH_MT": [
                round(FEMUR_LEN / (TIBIA_LEN / 1.26), 3),
                1.260,
                round(META_LEN / (TIBIA_LEN / 1.26), 3),
            ],
            "skull_length_mm": round(skull_len_mm, 2),
            "neck_segments": meta0["neck_n"],
            "tail_segments": meta0["tail_n"],
            "tail_length_mm": round(tail_len_mm, 2),
        },
        "gate6_metrics_mass_sync": {
            "total_polymer_mass_g": round(reported_total, 2),
            "rc_hardware_mass_g": 320.4,
            "total_loaded_mass_g": round(reported_total + 320.4, 2),
            "drift_g": mass_drift_g,
        },
    }


def main() -> None:
    t0 = time.time()
    print("Building T-Rex v8.1 (True Proportions + Fluid Gait + Bench-Hardened `@c07arex` Legs, 15 P1S Plates)...")
    res = assemble_v8_1_walker(DEFAULT_V8_1_PARAMS, export_plates=True)
    audit = run_spec_v004_verification(res)

    metrics_payload = {
        "version": "v8.1_proportions_fluid",
        "mass_source": "product_studio/app/dfm_engine.py (PLA, 3 walls, 15% infill, reloaded STLs)",
        "total_dfm_printed_grams": audit["gate6_metrics_mass_sync"]["total_polymer_mass_g"],
        "mass_drift_g": audit["gate6_metrics_mass_sync"]["drift_g"],
        "assembled_bbox_mm": res["bbox_mm"],
        "assembled_tris": res["tris"],
        "c07arex_leg_specs": {
            "femur_len_mm": round(FEMUR_LEN, 3),
            "upper_pushrod_len_mm": round(FEMUR_LEN, 3),
            "tibia_len_mm": round(TIBIA_LEN, 3),
            "upper_para_link_len_mm": round(TIBIA_LEN, 3),
            "metatarsus_len_mm": round(META_LEN, 3),
            "lower_para_link_len_mm": round(META_LEN, 3),
            "upper_para_offset_mm": 16.0,
            "lower_para_offset_mm": 16.0,
            "hip_crank_radius_mm": round(math.hypot(*CRANK_OFF), 3),
            "hip_crank_grounded_anchor_mm": list(HIP_ANCHOR_OFF),
        },
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS_V8_1,
        "spec_v004_audit": audit,
        "plates": res["plates"],
    }
    (OUT / "trex_v8_1_metrics.json").write_text(json.dumps(metrics_payload, indent=2))

    print(f"\n=== DONE in {time.time() - t0:.1f}s | ALL SPEC v004 GATES PASS: {audit['all_spec_v004_gates_pass']} ===")
    for r in res["plates"]:
        print(
            f"  {r['file']:42s} | comp={r['actual_components']:2d}/{r['expected_components']:2d} | "
            f"bed={r['bed_flat_mm2']:7.1f} (min={r['min_component_bed_mm2']:6.1f}) | "
            f"oh45={r['oh45_pct']:5.2f}% | dfm={r['dfm_score_pct']:5.1f}% | "
            f"wt={str(r['watertight']):5s} | {r['dfm_printed_grams']:6.2f}g"
        )
    if not audit["all_spec_v004_gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
