#!/usr/bin/env python3
"""
_trex_adult_variant_engine.py — Shared SPEC v007 Engine for the 3 Distinct High-Tech
Adult Apex T-Rex Variants (A: Tendon Apex, B: Intellisaurus Gimbal, C: Biomech Muscular).

Combines:
  - `high_tech_theropod_feet_and_joints.py`: Zero-Base-Box Articulated Pes (`ArchZ > 3.5 mm`,
    1.24x..1.34x wider tripod, ZERO flat base box, 45/48/50 deg lift-off, +-42/44/46 deg curl)
    and `apply_variant_kinematics` motion profiles.
  - Genuine, visible, watertight 3D sculptural & joint differences across A / B / C on:
    skull, torso clamshells, 6-segment neck spine, thighs/hips, 11-segment tail, and feet.
  - Full Bambu Lab P1S 15-plate export (.stl + .3mf), assembled.stl, multi-angle preview.png
    (with dedicated Zero-Base Articulated Foot close-up!), and SPEC v007 verification suite.
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation
import trimesh

_VARIANTS_DIR = Path(__file__).resolve().parent
_CAD_DIR = _VARIANTS_DIR.parent
REPO = _CAD_DIR.parents[1]
_PROD_STUDIO = REPO / "product_studio"
for _p in (str(_VARIANTS_DIR), str(_CAD_DIR), str(_PROD_STUDIO)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from high_tech_theropod_feet_and_joints import (
    VARIANT_SPECS,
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
from build_trex_v7_2_bench_ready import (
    BULL_PCD_RADIUS_MM,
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
from build_trex_v9_1_pleo_organic import _catmull_rom_closed
from build_trex_v9_2_pleo_apex import build_v9_2_knee_bellcrank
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
    build_v13_0_lower_para_link,
    build_v13_0_upper_para_link,
    build_v13_0_upper_pushrod,
)
from build_trex_v13_1_true_swivel import build_v13_1_hip_drive_coupler
from build_trex_v14_1_real_foot45 import (
    ARC_SLOT_MAX_DEG,
    ARC_SLOT_MIN_DEG,
    ARC_SLOT_RADIUS_MM,
    BELLY_MOUNT_Z_V14_1,
    FEMUR_CAM_PIN_LOCAL_XZ,
    LIPO_CENTER_BODY_MM,
    LIPO_SIZE_MM,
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
)
from build_trex_v15_1_all6_servos_verified import (
    NECK_PITCH_SERVO_CENTER_XYZ_V15_1,
    NECK_PITCH_X_V15_1,
    NECK_PITCH_Z_V15_1,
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
from build_trex_v17_0_intellisaurus_neck import compute_v17_0_leg_angles
from build_trex_v18_0_clean_organic import (
    NECK_SEG_COUNT_V18,
    NECK_SEG_HALF_PITCH_V18,
    NECK_SEG_PITCH_MM_V18,
    SKULL_BASE_PITCH_RUN_V18,
    SKULL_BASE_PITCH_WALK_V18,
    TAIL_SEG_COUNT_V18,
    _extrude_yz_ccw,
    _measure_skull_roof_wall_mm,
    _mesh_inter_vol,
)
from build_trex_v18_2_organic_sculpt import (
    DEFAULT_V18_2_PARAMS,
    DRIVETRAIN_BENCH_STATUS_V18_2,
    NECK_TENDON_END_SEG0_XZ,
    NECK_TENDON_END_SEG0_Y,
    NECK_TENDON_START_04A_XZ,
    NECK_TENDON_START_04A_Y,
    build_v18_2_jaw_lower,
    build_v18_2_metatarsus,
    build_v18_2_neck_swivel_yoke,
    build_v18_2_skull_upper,
    build_v18_2_tibia,
)
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics


def make_variant_default_params(variant: str) -> Dict[str, Any]:
    """Return DEFAULT_PARAMS with apply_variant_kinematics applied cleanly."""
    v = str(variant).strip().upper()
    p = apply_variant_kinematics(DEFAULT_V18_2_PARAMS, v)
    # Keep neutral gait jaw opening crisp while storing full variant roar amplitude
    p["jaw_open_deg"] = 14.0 if v == "A" else (16.0 if v == "B" else 20.0)
    p["neck_yaw_deg"] = None
    p["neck_pitch_deg"] = None
    p["tail_yaw_deg"] = None
    return p


# ---------------------------------------------------------------------------
# 1. VARIANT-DISTINCT 3D SCULPTURAL & JOINT BUILDERS (A vs B vs C)
# ---------------------------------------------------------------------------
def build_variant_skull_upper(params: Dict[str, Any], variant: str) -> trimesh.Trimesh:
    """
    Variant-distinct Adult T-Rex Upper Skull (all preserve >= 2.0 mm cranial roof/occipital
    walls and 0.000000 mm^3 dynamic jaw sweep):
      - Var A (tendon_apex): Sleek museum-grade hunting skull with streamlined dorsal groove.
      - Var B (intellisaurus_gimbal): Precision brow sensor bezel & lateral occipital gimbal accent.
      - Var C (biomech_muscular): Bolder lacrimal/postorbital horn crests & deeper nasal osteoderms.
    """
    v = str(variant).strip().upper()
    base = build_v18_2_skull_upper(params)
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63

    if v == "A":
        # Sleek streamlined bilateral dorsal tendon trim rails along upper cranium-to-snout
        adds = [base]
        for side in (-1.0, 1.0):
            adds.append(mk_strut(
                (-12.0, side * 11.0 * w_scale, 44.5),
                (56.0, side * 9.0 * w_scale, 40.5),
                r1=1.55, r2=1.20, sections=12,
            ))
        return b_union(adds)

    if v == "B":
        # Crisp Intellisaurus precision brow bezel ridge & temporal gimbal boss ring
        adds = [base]
        for side in (-1.0, 1.0):
            adds.append(mk_strut(
                (14.0, side * 24.5 * w_scale, 42.0),
                (37.0, side * 21.8 * w_scale, 51.2),
                r1=2.4, r2=1.8, sections=12,
            ))
            adds.append(mk_cyl(4.8, 2.2, center=(-16.0, side * 29.0 * w_scale, 28.0), axis="y", sections=20))
        return b_union(adds)

    # Var C: Bolder osteoderm lacrimal/postorbital horn crests & elevated nasal osteoderm scutes
    adds = [base]
    for side in (-1.0, 1.0):
        adds.append(mk_strut(
            (18.0, side * 24.2 * w_scale, 44.0),
            (34.5, side * 22.8 * w_scale, 55.2),
            r1=4.2, r2=2.2, sections=14,
        ))
        adds.append(mk_strut(
            (6.0, side * 28.2 * w_scale, 38.0),
            (18.0, side * 27.6 * w_scale, 47.0),
            r1=3.8, r2=2.0, sections=12,
        ))
    for nx_r, nz_r, nr_r in [(42.0, 48.2, 3.0), (52.0, 46.2, 2.8), (62.0, 43.8, 2.5)]:
        adds.append(mk_strut((nx_r - 3.5, 0.0, nz_r - 1.5), (nx_r + 3.5, 0.0, nz_r + 0.8), r1=nr_r, r2=nr_r * 0.72, sections=12))
    return b_union(adds)


def build_variant_torso_clamshell(
    side: float = 1.0,
    rib_count: int = 9,
    variant: str = "A",
) -> trimesh.Trimesh:
    """
    Variant-distinct Torso Clamshell (`05_torso_clamshells_L_R.stl`, printed on rear X=-68 bed):
      - Var A (`tendon_apex`): Sleek organic monocoque with streamlined bilateral dorsal tendon grooves.
      - Var B (`intellisaurus_gimbal`): Wider low-slung animatronic flank + 4 sculpted self-supporting
        ribbed flank actuator pods + exposed precision shoulder/neck-root gimbal bezel ring.
      - Var C (`biomech_muscular`): Deeper muscular chest/haunch armor + bolder osteoderm dorsal
        spine crests (+3.8 mm taller undulating armor keel + twin paravertebral armor ridges).
    """
    v = str(variant).strip().upper()
    s = 1.0 if side >= 0 else -1.0
    xs = np.linspace(-68.0, 76.0, 48)

    def _profile_at_x(x: float) -> Tuple[float, float, float, float]:
        f = (x + 68.0) / 144.0
        arch = math.sin(f * math.pi)
        pec_swell = 3.0 * math.exp(-((x - 36.0) / 22.0) ** 2)
        mid_swell = 2.2 * math.exp(-((x - 2.0) / 26.0) ** 2)
        haunch_swell = 2.8 * math.exp(-((x + 36.0) / 18.0) ** 2)

        y_flank = 44.0 + 3.6 * arch + pec_swell + mid_swell + haunch_swell
        if v == "A":
            # Sleek streamlined monocoque waist
            y_flank -= 1.2 * math.sin(f * math.pi)
        elif v == "B":
            # Wider low-slung Intellisaurus animatronic actuator pod flare
            y_flank += 2.6 * math.exp(-((x - 6.0) / 36.0) ** 2)
        elif v == "C":
            # Heavy muscular haunch & deep-chested biomech armor swell
            y_flank += 2.4 * math.exp(-((x + 34.0) / 20.0) ** 2) + 2.0 * math.exp(-((x - 30.0) / 24.0) ** 2)

        if x > 48.0:
            t = (x - 48.0) / 28.0
            y_flank -= 10.5 * (t ** 1.35)
        elif x < -42.0:
            t = (-42.0 - x) / 26.0
            y_flank -= 11.5 * (t ** 1.30)

        u_back = (x - 2.0) / 72.0
        z_top = 75.5 - 20.0 * (u_back * u_back)
        if v == "B":
            z_top -= 1.8 * arch  # Sleeker low-slung animatronic back
        elif v == "C":
            z_top += 1.4 * arch  # Deeper muscular dorsal crown (keeps 2-shell plate <= 240 mm!)

        if x > 36.0:
            tn = (x - 36.0) / 40.0
            z_top -= 5.0 * (tn ** 1.6)
        elif x < -34.0:
            tr = (-34.0 - x) / 34.0
            z_top -= 6.5 * (tr ** 1.5)
        z_top = max(50.5, z_top)

        env = math.sin(max(0.0, min(1.0, (x + 64.0) / 132.0)) * math.pi) ** 1.2
        if v == "A":
            ridge_h = 2.4 * env
        elif v == "B":
            ridge_h = 1.6 * env
        else:
            # Var C: Bolder undulating osteoderm dorsal spine crests!
            crest_wave = 0.78 + 0.22 * math.cos(2.0 * math.pi * (x + 60.0) / 22.0)
            ridge_h = 4.6 * env * crest_wave

        # Preserve exact hip-arch clearance over thigh_l/r (0.000000 mm^3 in Walk & Run!)
        hip_x_lo = -48.0 if v == "C" else -46.0
        hip_x_hi = 18.0 if v == "C" else 14.0
        hip_z_base = 34.4 if v == "C" else 31.4
        if hip_x_lo <= x <= hip_x_hi:
            u_hip = (x - (-16.0)) / (34.0 if v == "C" else 30.0)
            z_bot = hip_z_base + 2.2 * (1.0 - min(1.0, u_hip * u_hip))
        elif x > hip_x_hi:
            if x <= 56.0:
                t = (x - hip_x_hi) / (56.0 - hip_x_hi)
                z_bot = hip_z_base * (1.0 - t) + (-33.5) * t - 2.0 * math.sin(math.pi * t)
            else:
                tf = (x - 56.0) / 20.0
                z_bot = -33.5 + 31.0 * (tf ** 1.25)
        else:
            tr_b = min(1.0, (hip_x_lo - x) / (68.0 + hip_x_lo))
            z_bot = hip_z_base * (1.0 - tr_b) + (-8.0) * tr_b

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
    adds.append(mk_box((5.0, 12.0, 26.0), center=(-65.5, s * 36.0, 36.0)))
    adds.append(mk_box((68.0, 11.5, 9.5), center=(-20.0, s * 40.8, 32.0)))
    adds.append(mk_cyl(6.0, 10.5, center=(SHOULDER_MOUNT_X_V15, s * 40.2, SHOULDER_MOUNT_Z_V15), axis="y", sections=20))
    adds.append(mk_box((14.0, 9.5, 14.0), center=(SHOULDER_MOUNT_X_V15 - 2.0, s * 40.0, 12.0)))

    # Variant-specific sculptural/joint features on torso (all self-supporting on X=-68 bed!)
    variant_cutters: List[trimesh.Trimesh] = []
    if v == "A":
        # Streamlined bilateral dorsal tendon groove along upper flank (shallow 1.1 mm, preserves wall!)
        p_g0 = (-46.0, s * 11.5, 67.5)
        p_g1 = (2.0, s * 12.8, 75.5)
        p_g2 = (46.0, s * 11.5, 65.5)
        variant_cutters.append(mk_strut(p_g0, p_g1, r1=1.4, r2=1.4, sections=12))
        variant_cutters.append(mk_strut(p_g1, p_g2, r1=1.4, r2=1.3, sections=12))
    elif v == "B":
        # Ribbed flank actuator pods (self-supporting lofted ribs along X so <= 8% OH45 on X=-68 bed!)
        for rx in (-26.0, -8.0, 10.0, 28.0):
            y_fl, z_tp, _, _ = _profile_at_x(rx)
            # Tapered pod rib along X: ramps smoothly from -X (bed side) to peak, zero flat overhang!
            pod_rings = []
            for dx, y_add, z_span in [(-4.2, 0.0, 8.5), (-1.2, 3.0, 7.8), (1.8, 3.0, 7.8), (4.2, 0.0, 8.5)]:
                y_in = y_fl - 1.2
                y_out = y_fl + y_add
                zc = 47.0
                pod_rings.append(np.array([
                    [rx + dx, s * y_in, zc - z_span],
                    [rx + dx, s * y_out, zc - z_span * 0.65],
                    [rx + dx, s * y_out, zc + z_span * 0.65],
                    [rx + dx, s * y_in, zc + z_span],
                ], dtype=np.float64))
            adds.append(_loft_closed_rings(pod_rings))
        # Precision shoulder gimbal bezel collar around shoulder mount
        adds.append(mk_cyl(8.2, 3.0, center=(SHOULDER_MOUNT_X_V15, s * 44.5, SHOULDER_MOUNT_Z_V15), axis="y", sections=24))
    elif v == "C":
        # Twin paravertebral muscular osteoderm armor ridges + heavy muscular iliac haunch crest (strictly above femur!)
        adds.append(mk_strut((-48.0, s * 13.0, 66.0), (2.0, s * 15.5, 75.5), r1=2.8, r2=3.4, sections=14))
        adds.append(mk_strut((2.0, s * 15.5, 75.5), (48.0, s * 13.0, 65.0), r1=3.4, r2=2.6, sections=14))
        adds.append(mk_strut((-44.0, s * 45.0, 48.0), (-14.0, s * 47.0, 53.0), r1=3.4, r2=3.8, sections=14))

    body = b_union(adds)
    cutters = [
        mk_cyl(1.75, 28.0, center=(SHOULDER_MOUNT_X_V15, s * 40.2, SHOULDER_MOUNT_Z_V15), axis="y", sections=14),
        mk_cyl(1.75, 24.0, center=(-48.0, s * 38.0, 32.0), axis="y", sections=12),
        mk_cyl(1.75, 24.0, center=(44.0, s * 38.0, 32.0), axis="y", sections=12),
        mk_box((20.0, 140.0, 160.0), center=(-78.0, 0.0, 20.0)),
        mk_box((180.0, 70.8, 100.0), center=(0.0, 0.0, -7.5)),
        mk_box((64.0, 86.0, 70.0), center=(-13.0, 0.0, -7.0)),
        mk_box((60.0, 70.8, 100.0), center=(-74.0, 0.0, -7.0)),
        mk_cyl(23.5, 110.0, center=(TAIL_YAW_X_V15, 0.0, 14.0), axis="z", sections=36),
        mk_cyl(29.0, 105.0, center=(NECK_YAW_X_V15, 0.0, 18.0), axis="z", sections=36),
        mk_box((40.0, 140.0, 160.0), center=(96.0, 0.0, 15.0)),
        mk_box((215.0, 1.4, 160.0), center=(0.0, 0.0, 20.0)),
        *variant_cutters,
    ]
    return b_diff(body, cutters)


def build_variant_neck_segment(
    idx: int,
    n_segs: int = NECK_SEG_COUNT_V18,
    variant: str = "A",
) -> trimesh.Trimesh:
    """
    Variant-distinct 6-Segment Organic Neck (`03_neck_pack.stl`, >= 185 mm^2 bed, <= 12% OH45):
      - Var A (`tendon_apex`): Sleek internal-tendon monocoque scale collars + bilateral dorsal tendon grooves.
      - Var B (`intellisaurus_gimbal`): Distinct nested gimbal collar rings (stepped bezel on front collar
        lip + lateral gimbal actuator boss rings, 0.000000 mm^3 collision at +-22 yaw x +-16 pitch!).
      - Var C (`biomech_muscular`): Heavier muscular neck armor (+1.5 mm outer sternomastoid flare +
        bolder +3.0 mm osteoderm dorsal spine crests).
    """
    v = str(variant).strip().upper()
    f = idx / max(1, n_segs - 1)
    ry_add = (1.5 if v == "C" else (0.5 if v == "B" else 0.0)) if idx < n_segs - 1 else 0.0
    ry = 35.5 - f * 10.0 + ry_add
    rz_top = 48.0 - f * 13.5 if idx < n_segs - 1 else 33.5
    rz_bot = 39.5 - f * 12.0
    pad_z_bot = -rz_bot + 2.6
    seg_len = 10.8

    def _neck_outer_yz(ry_u: float, rz_top_u: float, pad_z_u: float) -> List[Tuple[float, float]]:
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

    in_ry = (35.5 - f * 10.0) - 4.8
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

    skirt_parts: List[trimesh.Trimesh] = []
    skirt_cutters: List[trimesh.Trimesh] = []
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        ry_next = 35.5 - f_next * 10.0 + ry_add
        rz_top_next = 48.0 - f_next * 13.5 if (idx + 1) < n_segs - 1 else 33.5
        rz_bot_next = 39.5 - f_next * 12.0

        sk_in_ry = ry_next + 2.60
        sk_in_rz_top = rz_top_next + 4.35
        sk_in_pad_z = (-rz_bot_next + 2.6) - 2.60

        sk_out_ry = max(ry + 0.8, sk_in_ry + 2.35)
        sk_out_rz_top = max(rz_top + 1.2, sk_in_rz_top + 2.35)

        x_sk_0 = 0.5 * seg_len - 1.6
        x_sk_1 = 0.5 * seg_len + 3.95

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
        skirt_cutters.append(collar_inner)

        # Var B: Distinct stepped nested gimbal collar ring around the front collar lip!
        if v == "B":
            gimbal_ring = _loft_closed_rings([
                _collar_ring_3d(0.5 * seg_len - 0.4, sk_out_ry - 0.1, sk_out_rz_top - 0.1, pad_z_bot),
                _collar_ring_3d(0.5 * seg_len + 1.2, sk_out_ry + 1.45, sk_out_rz_top + 1.35, pad_z_bot),
                _collar_ring_3d(0.5 * seg_len + 2.6, sk_out_ry + 1.45, sk_out_rz_top + 1.35, pad_z_bot),
                _collar_ring_3d(0.5 * seg_len + 3.4, sk_out_ry - 0.2, sk_out_rz_top - 0.3, pad_z_bot + 0.1),
            ])
            skirt_parts.append(gimbal_ring)

    core_x_max = 2.6 if idx < n_segs - 1 else 2.2
    core_x_min = -2.6
    core = _mk_vkeel_box_x(
        core_x_max - core_x_min, 16.4, -7.4, 9.8,
        center_x=0.5 * (core_x_min + core_x_max), center_y=0.0, keel_slope_deg=50.0,
    )
    sp_hy = ry - 1.4
    spoke_h_pts = [(0.0, -8.8), (sp_hy, -2.0), (sp_hy, 2.8), (-sp_hy, 2.8), (-sp_hy, -2.0)]
    spoke_h = _extrude_yz_ccw(spoke_h_pts, 0.5 * (core_x_min + core_x_max), core_x_max - core_x_min)
    spoke_v = mk_box(
        (core_x_max - core_x_min, 4.8, (rz_top - 3.6) - (pad_z_bot + 4.4)),
        center=(0.5 * (core_x_min + core_x_max), 0.0, 0.5 * ((pad_z_bot + 4.4) + (rz_top - 3.6))),
    )

    ball_neck = _mk_vkeel_box_x(5.2, 5.0, -3.6, 3.6, center_x=4.6, center_y=0.0, keel_slope_deg=50.0)
    ball_boss = mk_cyl(3.6, 5.0, center=(NECK_SEG_HALF_PITCH_V18, 0.0, 0.0), axis="y", sections=20)
    ear_l = _mk_vkeel_box_x(5.2, 3.6, -3.6, 3.6, center_x=-4.6, center_y=4.9, keel_slope_deg=50.0)
    ear_r = _mk_vkeel_box_x(5.2, 3.6, -3.6, 3.6, center_x=-4.6, center_y=-4.9, keel_slope_deg=50.0)
    ear_boss_l = mk_cyl(3.6, 3.6, center=(-NECK_SEG_HALF_PITCH_V18, 4.9, 0.0), axis="y", sections=18)
    ear_boss_r = mk_cyl(3.6, 3.6, center=(-NECK_SEG_HALF_PITCH_V18, -4.9, 0.0), axis="y", sections=18)

    bowden_boss = _mk_diamond_boss_x(3.0, 8.6, 0.0, 0.0, NECK_BOWDEN_Z, slope_deg=50.0)
    tendon_boss_l = _mk_diamond_boss_x(2.4, 8.6, 0.0, PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, slope_deg=50.0)
    tendon_boss_r = _mk_diamond_boss_x(2.4, 8.6, 0.0, -PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, slope_deg=50.0)

    if idx < n_segs - 1:
        x_base_front = 0.5 * seg_len
        x_hood_tip = 0.5 * seg_len + 2.4
        z_hood_base = rz_top - 2.6
        z_hood_tip = rz_top + (3.4 if v == "C" else 1.0)
    else:
        x_base_front = -1.6
        x_hood_tip = -0.8
        z_hood_base = rz_top - 3.6
        z_hood_tip = rz_top + (2.4 if v == "C" else 0.4)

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
    crest_extra = 2.6 if v == "C" else 0.0
    hood = _loft_closed_rings([
        _hood_ring(hood_x_rear, rz_top - 5.4, rz_top + 0.7 + crest_extra, hood_hw_rear),
        _hood_ring(x_base_front, z_hood_base - 1.8, rz_top + 1.5 + crest_extra, hood_hw_rear * 0.90),
        _hood_ring(x_hood_tip, z_hood_tip - 1.8, z_hood_tip + 0.7, hood_hw_tip),
    ])
    crest = mk_strut(
        (hood_x_rear + 0.6, 0.0, rz_top + 0.5 + crest_extra),
        (x_hood_tip - 0.9, 0.0, z_hood_tip + 0.2),
        r1=(2.5 if v == "C" else 1.7) - f * 0.25,
        r2=(2.0 if v == "C" else 1.4) - f * 0.20,
        sections=12,
    )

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

    # Var B: Lateral precision gimbal actuator boss rings on seg 0..4 (seg 5 nests inside skull occiput!)
    if v == "B" and idx < n_segs - 1:
        for side in (-1.0, 1.0):
            adds.append(mk_cyl(4.2, 2.4, center=(0.0, side * (ry - 0.2), 2.0), axis="y", sections=18))

    cutters = [
        mk_cyl(1.7, 24.0, center=(NECK_SEG_HALF_PITCH_V18, 0.0, 0.0), axis="y", sections=14),
        mk_cyl(1.7, 24.0, center=(-NECK_SEG_HALF_PITCH_V18, 0.0, 0.0), axis="y", sections=14),
        _mk_teardrop_bore_x(4.8, 30.0, 0.0, 0.0, -1.0, apex_cap_z=5.6, sections=22),
        _mk_teardrop_bore_x(NECK_BOWDEN_BORE_MM * 0.5, 30.0, 0.0, 0.0, NECK_BOWDEN_Z, sections=18),
        _mk_teardrop_bore_x(PLEO_TENDON_BORE_MM * 0.5, 30.0, 0.0, PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, sections=14),
        _mk_teardrop_bore_x(PLEO_TENDON_BORE_MM * 0.5, 30.0, 0.0, -PLEO_NECK_TENDON_Y, PLEO_NECK_TENDON_Z, sections=14),
        mk_box((12.0, 108.0, 22.0), center=(-11.2, 0.0, -rz_bot + 1.8), rot_euler=(0.0, 26.0, 0.0)),
        mk_box((13.0, 108.0, 24.0), center=(-12.6, 0.0, rz_top + 3.2), rot_euler=(0.0, -24.0, 0.0)),
        mk_box((48.0, 110.0, 20.0), center=(2.0, 0.0, pad_z_bot - 10.0)),
    ]
    if v == "A":
        # Var A: Streamlined bilateral dorsal tendon grooves flanking the dorsal nuchal ridge
        for side in (-1.0, 1.0):
            cutters.append(mk_strut((-4.0, side * (ry * 0.34), rz_top - 1.2), (6.0, side * (ry * 0.34), rz_top - 1.2), r1=1.2, r2=1.2, sections=10))
    if idx == n_segs - 1:
        cutters.append(mk_box((12.0, 100.0, 26.0), center=(7.2, 0.0, 28.0), rot_euler=(0.0, 24.0, 0.0)))

    seg = b_diff(b_union(adds), cutters)
    assert len(seg.faces) > 0, f"Empty mesh on neck_seg_{idx}"
    return seg


def build_variant_femur(
    side: float = 1.0,
    leg_scale: float = 1.0,
    variant: str = "A",
) -> trimesh.Trimesh:
    """
    Variant-distinct Sculpted Muscular T-Rex Thigh (`07_thighs_pair.stl`):
      - Var A (`tendon_apex`): Sleek aerodynamic femoral cowl with sculpted diagonal tendon groove.
      - Var B (`intellisaurus_gimbal`): Distinct nested gimbal collar ring around outer hip boss!
      - Var C (`biomech_muscular`): Heavier muscular caudofemoralis thigh cowl (+2.6 mm deeper
        sculpted muscular flare + lateral muscle tendon ridge, zero collision vs linkages/caps!).
    """
    v = str(variant).strip().upper()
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

    m_mult = 1.04 if v == "C" else (0.98 if v == "B" else 1.00)
    # Keep upper gluteal dome (s_frac <= 0.10) strictly within torso hip-arch clearance!
    ctrl_xz = [
        _pt(-0.32, 0.0),
        _pt(-0.18, 20.5),
        _pt(0.08, 30.8),
        _pt(0.36, 30.2 * m_mult),
        _pt(0.64, 23.0 * m_mult),
        _pt(0.84, 15.2),
        _pt(0.95, 8.6),
        _pt(0.95, -8.6),
        _pt(0.80, -13.8),
        _pt(0.54, -24.5 * m_mult),
        _pt(0.24, -30.5 * m_mult),
        _pt(-0.04, -26.5),
        _pt(-0.20, -18.5),
    ]
    base_poly = _catmull_rom_closed(ctrl_xz, samples_per_seg=6)
    drumstick = _extrude_xz_polygon_checked(base_poly, y_center=y_hub_mid, y_thick=y_hub_t)

    c_xz = np.mean(base_poly, axis=0)
    # Keep outer cowl strictly <= 66.2 mm so upper_pushrod_l (|Y| >= 66.7 mm) has 0.000000 mm^3 collision!
    cowl_y_top = 66.2
    cowl_rings = []
    for y_abs, sc_p in [(57.6, 0.96), (61.8, 0.92 if v == "C" else 0.90), (cowl_y_top, 0.84 if v == "C" else 0.78)]:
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

    if v == "B":
        # Distinct nested gimbal collar ring framing the outer hip boss (R=16.5..21.2, strictly <= 66.2 mm!)
        parts.append(mk_cyl(21.2, 2.4, center=(0.0, s * 64.9, 0.0), axis="y", sections=32))
    elif v == "C":
        # Sculpted lateral caudofemoralis muscle ridge running diagonally along outer thigh (strictly <= 66.1 mm!)
        p_m0 = _pt(0.16, -10.0)
        p_m1 = _pt(0.60, 8.0)
        parts.append(mk_strut((p_m0[0], s * 64.6, p_m0[1]), (p_m1[0], s * 64.6, p_m1[1]), r1=1.5, r2=1.2, sections=14))

    body = b_union(parts)

    y_slot_mid = s * 0.5 * (Y_FEMUR_CLEV_IN[1] + Y_FEMUR_CLEV_OUT[0])
    y_slot_w = Y_FEMUR_CLEV_OUT[0] - Y_FEMUR_CLEV_IN[1]
    y_608_center = s * (Y_FEMUR_IN + 3.6 - 0.5)
    cutters = [
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, 56.0, center=(0.0, y_hub_mid, 0.0), axis="y", sections=24),
        mk_cyl(11.125, 8.2, center=(0.0, y_608_center, 0.0), axis="y", sections=28),
        mk_cyl(M3_BORE_R, 56.0, center=(Lx, y_hub_mid, Lz), axis="y", sections=16),
        mk_cyl(16.0, y_slot_w, center=(Lx, y_slot_mid, Lz), axis="y", sections=24),
        mk_box((36.0, y_slot_w, 32.0), center=(Lx - 3.0, y_slot_mid, Lz - 10.0)),
        mk_cyl(22.5, y_slot_w, center=(Lx - 15.0, y_slot_mid, Lz - 4.0), axis="y", sections=24),
        mk_cyl(1.45, 56.0, center=(FEMUR_CAM_PIN_LOCAL_XZ[0], y_hub_mid, FEMUR_CAM_PIN_LOCAL_XZ[1]), axis="y", sections=14),
        mk_cyl(16.2, 24.0, center=(0.0, s * 70.0, 0.0), axis="y", sections=28),
        mk_cyl(31.0, 24.0, center=(Lx, s * 70.0, Lz), axis="y", sections=28),
    ]
    if v == "A":
        # Sleek sculpted outer tendon groove
        p_t0 = _pt(0.10, 10.0)
        p_t1 = _pt(0.68, 4.0)
        cutters.append(mk_strut((p_t0[0], s * 66.2, p_t0[1]), (p_t1[0], s * 66.2, p_t1[1]), r1=1.6, r2=1.4, sections=12))

    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        cutters.append(
            mk_cyl(1.6, 56.0, center=(BULL_PCD_RADIUS_MM * math.cos(a), y_hub_mid, BULL_PCD_RADIUS_MM * math.sin(a)), axis="y", sections=12)
        )
    return b_diff(body, cutters)


def build_variant_tail_segment(
    idx: int,
    n_segs: int = TAIL_SEG_COUNT_V18,
    variant: str = "A",
) -> trimesh.Trimesh:
    """
    Variant-distinct 11-Segment Tail (`11_tail_segments.stl`, <= 12% OH45 on +Y bed):
      - Var A (`tendon_apex`): Sleek overlapping organic scale collars.
      - Var B (`intellisaurus_gimbal`): Precision clevis gimbal collar bands on proximal segments.
      - Var C (`biomech_muscular`): Bolder osteoderm dorsal spine crests (+40% crest height) &
        muscular proximal tail cross-section.
    """
    v = str(variant).strip().upper()
    f = idx / max(1, n_segs - 1)
    seg_len = 22.8 - f * 5.6
    w_y = 40.0 * ((1.0 - f) ** 1.18) + 12.6
    h_z = (72.5 if v == "C" else 69.5) * ((1.0 - f) ** 1.50) + 17.6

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

    if idx == 0:
        stations = [(x_front, 0.90, False), (0.32 * seg_len, 0.99, False), (-0.26 * seg_len, 1.00, False), (x_rear, 0.92, False)]
    elif idx == n_segs - 1:
        stations = [(x_front, 0.58, True), (0.28 * seg_len, 0.96, False), (-0.26 * seg_len, 1.00, False), (x_rear, 0.88, False)]
    else:
        stations = [(x_front, 0.72, True), (0.34 * seg_len, 0.98, False), (-0.26 * seg_len, 1.00, False), (x_rear, 0.92, False)]
    rings = [_tail_ring_pts(xp, ry, bed_y, rz, sr, sb) for (xp, sr, sb) in stations]
    body = _loft_closed_rings(rings)

    pad_x0 = -0.48 * seg_len
    pad_x1 = 0.48 * seg_len if idx == 0 else 0.34 * seg_len
    bed_pad = mk_box(
        (pad_x1 - pad_x0, max(2.2, 0.18 * ry), max(12.2, h_z * 0.66)),
        center=(0.5 * (pad_x0 + pad_x1), bed_y - 0.09 * ry, 0.0),
    )

    crest_mult = 1.42 if v == "C" else (0.90 if v == "B" else 1.00)
    spine_h = max(3.6, 6.8 * crest_mult * (1.0 - f * 0.48))
    crest_len = seg_len * 0.96 if idx < n_segs - 1 else seg_len * 0.82
    crest_cx = -2.2 if idx < n_segs - 1 else -0.8
    crest = mk_box(
        (crest_len, max(4.6, w_y * (0.28 if v == "C" else 0.24)), spine_h),
        center=(crest_cx, 0.0, rz + (1.2 if v == "C" else 0.4)),
        rot_euler=(0.0, -11.0, 0.0),
    )

    t_h = min(13.0, max(6.4, h_z * 0.36))
    t_w = max(6.6, min(18.0, w_y * 0.38))
    x_piv0 = seg_len * 0.5 + TAIL_0_PIVOT_OFFSET_X_V15_1

    skirt_mesh: Optional[trimesh.Trimesh] = None
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 40.0 * ((1.0 - f_next) ** 1.18) + 12.6
        h_next = (72.5 if v == "C" else 69.5) * ((1.0 - f_next) ** 1.50) + 17.6
        ry_next = 0.5 * w_next
        rz_next = 0.5 * h_next
        bed_y_next = 0.74 * ry_next

        wall_t = 1.80 - 0.45 * f
        sk_in_rz_0 = rz_next * 0.88 + 1.15
        sk_in_rz_1 = rz_next * 0.96 + 1.65
        sk_in_ry_0 = ry_next * 0.88 + 1.35
        sk_in_ry_1 = ry_next * 0.96 + 2.05
        sk_in_ypos_0 = min(bed_y - max(1.05, wall_t * 0.70), bed_y_next * 0.80 + 0.90)
        sk_in_ypos_1 = min(bed_y - max(0.95, wall_t * 0.62), bed_y_next * 0.90 + 1.25)

        sk_out_rz = max(rz * 0.96, sk_in_rz_1 + wall_t)
        sk_out_ry = max(ry * 0.96, sk_in_ry_1 + wall_t)
        sk_out_ypos = bed_y

        x_sk_0 = -(0.5 * seg_len - 0.8)
        x_sk_mid = -(0.5 * seg_len + 6.8)
        x_sk_1 = -(0.5 * seg_len + (14.4 if idx < n_segs - 2 else 13.4))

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

    # Var B: Precision clevis gimbal collar band around mid-segment on proximal tail 0..5
    if v == "B" and idx <= 5:
        band = _loft_closed_rings([
            _tail_ring_pts(-2.6, ry * 0.99, bed_y, rz * 0.99, 1.0, False),
            _tail_ring_pts(-1.2, ry + 1.3, bed_y, rz + 1.2, 1.0, False),
            _tail_ring_pts(1.2, ry + 1.3, bed_y, rz + 1.2, 1.0, False),
            _tail_ring_pts(2.6, ry * 0.99, bed_y, rz * 0.99, 1.0, False),
        ])
        core_adds.append(band)

    gap_z = 8.0
    t_w_next = 8.8
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        w_next = 40.0 * ((1.0 - f_next) ** 1.18) + 12.6
        h_next = (72.5 if v == "C" else 69.5) * ((1.0 - f_next) ** 1.50) + 17.6
        gap_z = min(13.5, max(6.4, h_next * 0.36)) + 0.8
        t_w_next = max(6.6, min(20.0, w_next * 0.40))
        ear_t = max(3.4, min(6.4, h_z * 0.14))
        ear_w = max(9.0, min(21.0, w_y * 0.42))
        core_adds.append(mk_box((11.5, ear_w, ear_t), center=(-seg_len * 0.5 - 3.8, 0, 0.5 * (gap_z + ear_t))))
        core_adds.append(mk_box((11.5, ear_w, ear_t), center=(-seg_len * 0.5 - 3.8, 0, -0.5 * (gap_z + ear_t))))

    core_body = b_union(core_adds)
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
        r_lite = min(5.4, max(2.2, w_y * 0.135))
        for sy in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                diam = mk_cyl(r_lite, seg_len + 18.0, center=(0.0, 0.0, 0.0), axis="x", sections=4)
                diam.apply_scale([1.0, 1.15, 0.88])
                diam.apply_translation([0.0, sy * w_y * 0.24, sz * rz * 0.26])
                cutters.append(diam)

    cutters.append(mk_box((seg_len + 50.0, 20.0, h_z + 40.0), center=(-4.0, bed_y + 10.0, 0.0)))
    return b_diff(combined, cutters)


# ---------------------------------------------------------------------------
# 2. RAW PARTS BUILDER (REPLACES FLAT-BASE FOOT WITH ZERO-BASE ARTICULATED PES!)
# ---------------------------------------------------------------------------
def build_variant_raw_parts(variant: str, p: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    params = make_variant_default_params(v)
    if p:
        params.update(p)
    ls = float(params["leg_scale"])
    rib_n = max(6, min(12, int(params["rib_count"])))
    tail_n = max(6, min(13, int(params.get("tail_segments", TAIL_SEG_COUNT_V18))))
    neck_n = max(4, min(8, int(params.get("neck_segments", NECK_SEG_COUNT_V18))))

    skull_m = build_variant_skull_upper(params, v)
    skull_m.apply_scale(SKULL_SCALE)
    jaw_m = build_v18_2_jaw_lower(params)
    jaw_m.apply_scale(SKULL_SCALE)

    # STRICT SPEC v007: ZERO-BASE-BOX ARTICULATED PES (ArchZ > 3.5 mm, ZERO flat base box!)
    foot_l = build_no_base_articulated_foot_pair(species="trex_adult", variant=v, side=1.0, leg_scale=ls)
    foot_r = build_no_base_articulated_foot_pair(species="trex_adult", variant=v, side=-1.0, leg_scale=ls)
    toe_l = foot_l["toe_rack"]
    toe_r = foot_r["toe_rack"]
    if v == "C":
        # Keep 0.5 mm midline air gap between wide-splayed 1.34x medial Digit II claw tips at neutral stance
        toe_l = b_diff(toe_l, [mk_box((220.0, 20.0, 60.0), center=(50.0, -(FOOT_CENTER_Y - 0.5) - 10.0, 20.0))])
        toe_r = b_diff(toe_r, [mk_box((220.0, 20.0, 60.0), center=(50.0, +(FOOT_CENTER_Y - 0.5) + 10.0, 20.0))])

    return {
        "skull_upper": skull_m,
        "jaw_lower": jaw_m,
        "chassis_core": build_v15_2_chassis_core(),
        "neck_swivel_yoke": build_v18_2_neck_swivel_yoke(),
        "neck_thrust_strap": build_v15_1_neck_thrust_strap(),
        "belly_tray": build_v14_1_organic_belly_fairing(),
        "torso_left": build_variant_torso_clamshell(1.0, rib_n, v),
        "torso_right": build_variant_torso_clamshell(-1.0, rib_n, v),
        "arm_l": build_v12_1_forearm(1.0),
        "arm_r": build_v12_1_forearm(-1.0),
        "thigh_l": build_variant_femur(1.0, ls, v),
        "thigh_r": build_variant_femur(-1.0, ls, v),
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
        "toe_rack_l": toe_l,
        "toe_rack_r": toe_r,
        "neck_segs": [build_variant_neck_segment(i, neck_n, v) for i in range(neck_n)],
        "tail_segs": [build_variant_tail_segment(i, tail_n, v) for i in range(tail_n)],
        "hip_drive_coupler_l": build_v13_1_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": build_v13_1_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": build_v12_0_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": build_v12_0_hip_bearing_cap(-1.0),
        "coupon": build_v7_2_coupon_varABC(),
    }


# ---------------------------------------------------------------------------
# 3. VARIANT-DISTINCT KINEMATIC POSING ENGINE (`apply_variant_kinematics`)
# ---------------------------------------------------------------------------
def _pose_variant_from_state(
    variant: str,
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
    v = str(variant).strip().upper()
    vspec = get_variant_spec(v)
    kin = vspec["movement_kinematics"]
    jarch = vspec["joint_architecture"]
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

    # Variant-specific neck S-curve & head-horizon stabilization (or 2-axis omni neck curl)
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
        if v == "A":
            s_base = [-1.8, -0.4, +0.8, +1.8, +2.4, +1.8] if not is_run else [-1.2, 0.0, +0.8, +1.5, +2.0, +1.4]
        elif v == "B":
            # Intellisaurus low predatory forward-tracking neck poise
            s_base = [-0.6, +0.4, +1.0, +1.4, +1.2, +0.6] if not is_run else [-0.4, +0.4, +1.0, +1.2, +1.0, +0.4]
        else:
            # Var C: Proud arched muscular apex neck
            s_base = [-2.4, -0.8, +0.8, +2.2, +2.8, +2.0] if not is_run else [-1.6, -0.4, +0.8, +1.8, +2.4, +1.6]
        if neck_n != 6:
            s_base = list(np.linspace(s_base[0], s_base[-1], neck_n))

        pitch_per_seg = neck_pitch_deg / neck_n
        horiz_stab = float(kin["head_horizon_stabilization"])
        counter_roll_per_seg = ((-0.75 if is_run else -0.70) * body_roll_deg * horiz_stab) / neck_n
        yaw_follow_per_seg = (0.18 * neck_yaw_deg) / neck_n

        wave_pitch_sum = 0.0
        wave_yaw_sum = 0.0
        ny_mult = min(1.18, float(kin["neck_yaw_amp_mult"]))
        np_mult = min(1.15, float(kin["neck_pitch_amp_mult"]))
        for i, nseg in enumerate(raw["neck_segs"]):
            f_n = i / max(1, neck_n - 1)
            if is_gait:
                w_yaw_amp = (1.5 if is_run else 1.15) * ny_mult * (0.55 + 0.45 * f_n)
                w_pit_amp = (1.05 if is_run else 0.78) * np_mult * (0.60 + 0.40 * f_n)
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

        head_stab_pitch = -0.65 * horiz_stab * wave_pitch_sum if is_gait else 0.0
        head_stab_yaw = -0.40 * horiz_stab * wave_yaw_sum if is_gait else 0.0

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

    # Variant-distinct 11-segment tail traveling whip wave & dorsal arch camber (or 2-axis omni tail)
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
        tw_mult = min(1.22, float(kin["tail_whip_amp_mult"]))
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
                if v == "C":
                    # Higher muscular arched apex tail
                    base_arch_pitch = 0.85 * math.cos(math.pi * f) - 0.85
                elif v == "B":
                    # Sleek horizontal precision counterbalance tail
                    base_arch_pitch = 0.30 * math.cos(math.pi * f) - 0.30
                else:
                    base_arch_pitch = 0.55 * math.cos(math.pi * f) - 0.55

                if is_gait:
                    wave_amp_y = (3.0 if is_run else 2.3) * tw_mult * (0.45 + 0.55 * f)
                    wave_amp_z = (0.58 if is_run else 0.42) * tw_mult * (0.40 + 0.60 * f)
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

    # Shrouded 2-DOF Legs + Zero-Base-Box Articulated Feet + Omni Hip Splay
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
                v9_parts.update(apply_omni_leg_splay_transform(
                    {k: v9_parts[k] for k in v9_lkeys},
                    body_T=body_T,
                    side=side,
                    splay_deg=splay_map[suffix],
                    species="trex_adult",
                ))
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

    # Exact 22-key omni-augmented telemetry dict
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
        "neck_style": jarch["neck_joint_style"],
        "mode": str(gait_mode),
        "variant": v,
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
        "variant": v,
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
        "foot_air_mm": {k: round(v_a, 2) for k, v_a in air_mm_map.items()},
        "foot_x_mm": {k: round(v_x, 2) for k, v_x in foot_x_world.items()},
        "swing_lift_mm": round(swing_lift_mm, 2),
        "max_linkage_closure_err_mm": float(max(linkage_closure_errors_mm)),
        "telemetry": telemetry,
    }
    return posed, meta


def pose_variant_trex(
    variant: str,
    params: Optional[Dict[str, Any]] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    v = str(variant).strip().upper()
    vspec = get_variant_spec(v)
    kin = vspec["movement_kinematics"]
    p = {**make_variant_default_params(v), **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.54 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.54
    ph01 = float(p["gait_phase"]) % 1.0

    raw = raw_cache if raw_cache is not None else build_variant_raw_parts(v, p)
    eye_blink_override = p.get("eye_blink_01", None)
    joint_covers = bool(p.get("joint_covers", True))

    if gait_mode == "sprint":
        sp_st = compute_full_extension_sprint_kinematics(ph01, "trex_adult", variant=v)
        hip_z = 179.0 * ls
        body_bob_z = float(sp_st["body_heave_mm"]) * ls
        body_pitch_deg = float(sp_st["body_pitch_deg"])
        body_roll_deg = float(sp_st["body_roll_deg"])
        neck_yaw_deg = float(sp_st["neck_yaw_deg"]) if p.get("neck_yaw_deg") is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(sp_st["neck_pitch_deg"]) if p.get("neck_pitch_deg") is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(sp_st["tail_yaw_deg"]) if p.get("tail_yaw_deg") is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(sp_st["tail_pitch_deg"]) if p.get("tail_pitch_deg") is None else float(p["tail_pitch_deg"])
        jaw_deg = max(0.0, min(37.5, float(sp_st["jaw_deg"])))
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
        return _pose_variant_from_state(
            v, raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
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
        omni_state = compute_omni_posture_state(gait_mode, ph01, species="trex_adult", variant=v)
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
        return _pose_variant_from_state(
            v, raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, neck_pitch_deg, jaw_deg, tail_yaw_deg,
            leg_kin, arm_pitches, gait_mode=gait_mode, ph01=ph01,
            tail_pitch_deg=tail_pitch_deg, l_hip_splay_deg=l_splay, r_hip_splay_deg=r_splay,
            omni_state=omni_state,
            eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
            joint_covers=joint_covers,
        )

    ny_mult = float(kin["neck_yaw_amp_mult"])
    tw_mult = min(1.22, float(kin["tail_whip_amp_mult"]))
    if is_run:
        hip_z = 179.0 * ls
        base_pitch_deg = 1.5
        body_pitch_deg = base_pitch_deg + 1.8 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -4.2 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        sway = -math.cos(2.0 * math.pi * (ph01 - 0.272))
        body_roll_deg = (14.4 if v == "C" else 15.2) * sway
        gait_neck_yaw = min(21.5, NECK_YAW_RUN_AMP_DEG * ny_mult) * math.sin(2.0 * math.pi * ph01 + 0.12)
        gait_tail_yaw = -min(19.5, 15.5 * tw_mult) * math.sin(2.0 * math.pi * ph01 + 0.12)
    else:
        hip_z = 186.0 * ls
        base_pitch_deg = -1.0
        body_pitch_deg = base_pitch_deg + 1.6 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -3.6 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        sway = -math.cos(2.0 * math.pi * (ph01 - 0.340))
        body_roll_deg = 10.4 * sway
        gait_neck_yaw = min(20.5, NECK_YAW_WALK_AMP_DEG * ny_mult) * math.sin(2.0 * math.pi * ph01 + 0.12)
        gait_tail_yaw = -min(18.0, 12.5 * tw_mult) * math.sin(2.0 * math.pi * ph01 + 0.12)

    neck_yaw_deg = gait_neck_yaw if p.get("neck_yaw_deg") is None else float(p["neck_yaw_deg"])
    tail_yaw_deg = gait_tail_yaw if p.get("tail_yaw_deg") is None else float(p["tail_yaw_deg"])
    neck_pitch_deg = (
        -0.90 * float(kin["neck_pitch_amp_mult"]) * (body_pitch_deg - base_pitch_deg)
        if p.get("neck_pitch_deg") is None
        else float(p["neck_pitch_deg"])
    )

    R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    hip_local = np.array([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z], dtype=np.float64)
    hip_rot = R_body @ hip_local
    body_T = np.eye(4)
    body_T[:3, :3] = R_body
    body_T[:3, 3] = [HIP_SHAFT_X - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

    leg_kin: Dict[str, Tuple[float, float, float, float, float, bool, float]] = {
        "l": compute_v17_0_leg_angles(
            ph01 + 0.0, body_T[:3, :3], body_roll_deg, body_pitch_deg, 1.0, body_bob_z, duty, ls, gait_mode, hip_z
        ),
        "r": compute_v17_0_leg_angles(
            ph01 + 0.5, body_T[:3, :3], body_roll_deg, body_pitch_deg, -1.0, body_bob_z, duty, ls, gait_mode, hip_z
        ),
    }

    arm_amp = 10.0 if is_run else 7.0
    arm_base_pitch = 6.0 if is_run else 2.0
    arm_pitches = {
        "l": round(arm_base_pitch - 1.0 * arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        "r": round(arm_base_pitch + 1.0 * arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
    }

    roar_amp = float(kin["jaw_roar_amp_deg"])
    base_jaw = float(p["jaw_open_deg"]) + (6.0 if is_run else 0.0)
    jaw_wave = (3.5 if v == "C" else (2.8 if v == "B" else 2.2)) * math.sin(4.0 * math.pi * ph01 - 1.5)
    jaw_deg = max(0.0, min(37.5, min(roar_amp, base_jaw + jaw_wave + 0.8 * math.sin(2.0 * math.pi * ph01))))

    return _pose_variant_from_state(
        v, raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, neck_pitch_deg, jaw_deg, tail_yaw_deg,
        leg_kin, arm_pitches, gait_mode=gait_mode, ph01=ph01,
        eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
        joint_covers=joint_covers,
    )


def build_variant_servo_test(
    variant: str,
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
    v = str(variant).strip().upper()
    l_hip = max(-35.0, min(35.0, float(l_hip_deg)))
    r_hip = max(-35.0, min(35.0, float(r_hip_deg)))
    n_yaw = max(-22.0, min(22.0, float(neck_yaw_deg)))
    n_pitch = max(-16.0, min(16.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(38.0, float(jaw_deg)))
    t_yaw = max(-20.0, min(20.0, float(tail_yaw_deg)))
    t_pitch = max(-28.0, min(38.0, float(tail_pitch_deg)))
    h_splay = max(0.0, min(18.0, float(hip_splay_deg)))

    p = make_variant_default_params(v)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else build_variant_raw_parts(v, p)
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
            t_curl = 42.0 * t_rear
        elif hip_deg > 8.0:
            t_fwd = min(1.0, (hip_deg - 8.0) / 17.0)
            f_pitch = -12.0 * t_fwd
            t_curl = -42.0 * t_fwd
        else:
            f_pitch = 0.0
            t_curl = 0.0
        return (hip_deg, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)

    leg_kin = {"l": _bench_leg_kin(l_hip), "r": _bench_leg_kin(r_hip)}
    arm_pitches = {"l": 2.0, "r": 2.0}

    posed, meta = _pose_variant_from_state(
        v, raw, p, body_T, 0.0, 0.0, 0.0, hip_z,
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
        "variant": v,
        "bed_shift_mm": [round(float(val), 4) for val in bed_shift_mm],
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


def build_variant_assembled_at_phase(
    variant: str,
    phase: float = 0.0,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    eye_blink_01: Optional[float] = None,
    joint_covers: bool = True,
    **kwargs: Any,
) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    p = make_variant_default_params(v)
    p.update(kwargs)
    if eye_blink_01 is not None:
        p["eye_blink_01"] = max(0.0, min(1.0, float(eye_blink_01)))
    p["joint_covers"] = bool(joint_covers)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.54
    return assemble_variant_walker(v, p, export_plates=False, raw_cache=raw_cache)


# ---------------------------------------------------------------------------
# 4. MULTI-ANGLE PREVIEW RENDERER (SIDE + 3/4 + ZERO-BASE FOOT CLOSE-UP + GAIT)
# ---------------------------------------------------------------------------
def render_variant_preview_png(
    variant: str,
    title_short: str,
    foot_audit: Dict[str, Any],
    posed_side: Dict[str, trimesh.Trimesh],
    shift_side: List[float],
    lift_mm_label: float,
    posed_34: Dict[str, trimesh.Trimesh],
    shift_34: List[float],
    raw_foot_hub: trimesh.Trimesh,
    raw_toe_rack: trimesh.Trimesh,
    posed_gait_seq: List[Tuple[str, Dict[str, trimesh.Trimesh], List[float]]],
    out_path: Path,
) -> None:
    v = str(variant).strip().upper()
    palettes = {
        "A": {
            "torso": (92, 128, 96),
            "skull_upper": (110, 144, 108),
            "jaw_lower": (86, 118, 88),
            "neck_seg": (100, 134, 100),
            "tail_seg": (88, 120, 90),
            "thigh": (98, 132, 98),
            "foot_hub": (76, 136, 112),
            "toe_rack": (58, 162, 124),
        },
        "B": {
            "torso": (76, 116, 142),
            "skull_upper": (92, 134, 162),
            "jaw_lower": (68, 104, 128),
            "neck_seg": (84, 124, 150),
            "tail_seg": (72, 108, 134),
            "thigh": (86, 126, 154),
            "foot_hub": (64, 142, 168),
            "toe_rack": (46, 168, 196),
        },
        "C": {
            "torso": (128, 94, 78),
            "skull_upper": (146, 108, 88),
            "jaw_lower": (116, 84, 70),
            "neck_seg": (136, 100, 82),
            "tail_seg": (120, 88, 72),
            "thigh": (138, 102, 84),
            "foot_hub": (156, 106, 72),
            "toe_rack": (182, 124, 76),
        },
    }
    base_map = {
        "neck_swivel_yoke": (96, 110, 118),
        "neck_thrust_strap": (82, 96, 104),
        "upper_pushrod": (128, 136, 140),
        "hip_crank": (120, 130, 136),
        "knee_bellcrank": (114, 124, 132),
        "upper_para_link": (122, 132, 138),
        "lower_para_link": (118, 128, 134),
        "heel_bellcrank": (112, 122, 128),
        "shin": (110, 124, 114),
        "metatarsus": (104, 118, 108),
        "hip_drive_coupler": (154, 162, 148),
        "hip_bearing_cap": (134, 146, 138),
        "chassis_core": (64, 74, 82),
        "belly_tray": (92, 108, 98),
        "arm": (132, 148, 128),
        **palettes[v],
    }

    def _part_color(name: str) -> Tuple[int, int, int]:
        for k, rgb in base_map.items():
            if name.startswith(k):
                return rgb
        return (110, 125, 115)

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
        x0, x1 = float(all_v[:, 0].min()) - 8.0, float(all_v[:, 0].max()) + 8.0
        z0 = -5.0 if (draw_ground and rot_cam is None) else float(all_v[:, 2].min()) - 8.0
        z1 = float(all_v[:, 2].max()) + 10.0

        img = Image.new("RGB", (w, h), (15, 23, 42))
        draw = ImageDraw.Draw(img)
        scale = min((w - 32) / max(1e-3, x1 - x0), (h - 74) / max(1e-3, z1 - z0))
        ox = 16.0 + 0.5 * ((w - 32) - (x1 - x0) * scale) - x0 * scale
        oy = h - 24.0 + z0 * scale

        if draw_ground and rot_cam is None:
            gz = int(round(oy - 0.0 * scale))
            if 44 < gz < h - 4:
                draw.line([(10, gz), (w - 10, gz)], fill=(56, 189, 248), width=2)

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
        posed_side, shift_side, 740, 520,
        f"1. SIDE PROFILE: {title_short} (+{lift_mm_label:.1f} MM HIGH-LIFT)",
        f"Zero-Base Pes ArchZ={foot_audit['arch_min_z_mm']:.1f}mm | Tripod={foot_audit['support_width_mm']:.1f}mm ({foot_audit['width_vs_baseline']:.2f}x W)",
        rot_cam=None, draw_ground=True,
    )
    R_34 = Rotation.from_euler("xz", [-32.0, -28.0], degrees=True).as_matrix()
    p_34 = _render_panel(
        posed_34, shift_34, 740, 520,
        f"2. 3/4 HERO VIEW: VARIANT {v} JOINTS & SCULPT",
        f"SPEC v007 | Neck={VARIANT_SPECS[v]['joint_architecture']['neck_joint_style']} | 0.000mm3 Col",
        rot_cam=R_34, draw_ground=False,
    )

    # 3. Dedicated Close-Up Panel of Zero-Base Articulated Foot (Top: 3/4 view, Bottom: True Side Profile showing ArchZ daylight!)
    foot_dict = {"foot_hub_l": raw_foot_hub, "toe_rack_l": raw_toe_rack}
    R_foot_34 = Rotation.from_euler("xz", [-26.0, -34.0], degrees=True).as_matrix()
    p_foot_top = _render_panel(
        foot_dict, [0.0, 0.0, 0.0], 520, 260,
        f"3A. ZERO-BASE ARTICULATED PES {v} (3/4)",
        f"3-Toed Splay {VARIANT_SPECS[v]['foot_spec']['toe_splay_deg']:.0f} deg | Scale {VARIANT_SPECS[v]['foot_spec']['scale_foot']:.2f}x | ZERO Flat Base",
        rot_cam=R_foot_34, draw_ground=False,
    )
    p_foot_side = _render_panel(
        foot_dict, [0.0, 0.0, 0.0], 520, 260,
        f"3B. FOOT SIDE ARCH CLOSE-UP (ArchZ={foot_audit['arch_min_z_mm']:.1f} mm)",
        f"Open Gothic Vault >3.5mm | Lift {VARIANT_SPECS[v]['foot_spec']['lift_off_deg']:.0f} deg | Curl +-{VARIANT_SPECS[v]['foot_spec']['toe_curl_max_deg']:.0f} deg",
        rot_cam=None, draw_ground=True,
    )

    seq_w = 500
    seq_h = 320
    seq_panels = []
    for label, g_posed, g_shift in posed_gait_seq:
        seq_panels.append(
            _render_panel(
                g_posed, g_shift, seq_w, seq_h,
                f"GAIT ({v}): {label}",
                f"{VARIANT_SPECS[v]['movement_kinematics']['gait_character']}",
                rot_cam=None, draw_ground=True,
            )
        )

    canvas = Image.new("RGB", (2000, 840), (15, 23, 42))
    canvas.paste(p_side, (0, 0))
    canvas.paste(p_34, (740, 0))
    canvas.paste(p_foot_top, (1480, 0))
    canvas.paste(p_foot_side, (1480, 260))
    for k, sp in enumerate(seq_panels[:4]):
        canvas.paste(sp, (k * seq_w, 520))

    draw = ImageDraw.Draw(canvas)
    draw.line([(740, 0), (740, 520)], fill=(51, 65, 85), width=2)
    draw.line([(1480, 0), (1480, 520)], fill=(51, 65, 85), width=2)
    draw.line([(1480, 260), (2000, 260)], fill=(51, 65, 85), width=2)
    draw.line([(0, 520), (2000, 520)], fill=(51, 65, 85), width=2)
    for k in range(1, 4):
        draw.line([(k * seq_w, 520), (k * seq_w, 840)], fill=(51, 65, 85), width=2)
    canvas.save(str(out_path))


# ---------------------------------------------------------------------------
# 5. FULL ASSEMBLY + 15-PLATE P1S EXPORT (.stl + .3mf) + SPEC v007 AUDIT
# ---------------------------------------------------------------------------
def assemble_variant_walker(
    variant: str,
    params: Optional[Dict[str, Any]] = None,
    export_plates: bool = False,
    out_dir: Optional[Path] = None,
    slug: Optional[str] = None,
    title_short: Optional[str] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    vspec = get_variant_spec(v)
    posed, meta = pose_variant_trex(v, params, raw_cache=raw_cache)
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
    foot_audit: Optional[Dict[str, Any]] = None

    if export_plates:
        assert out_dir is not None and slug is not None
        out_dir.mkdir(parents=True, exist_ok=True)
        foot_audit = verify_no_base_foot("trex_adult", v, side=1.0)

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
            (f"{slug}_00_coupon_varABC.stl",           1, place_on_bed(raw["coupon"])),
            (f"{slug}_01_skull_upper.stl",             1, place_on_bed(raw["skull_upper"].copy().apply_transform(rot_y_neg), flat_trim_mm=0.0)),
            (f"{slug}_02_jaw_lower.stl",               1, place_on_bed(raw["jaw_lower"], flat_trim_mm=0.0)),
            (f"{slug}_03_neck_pack.stl",               neck_n, pack_row([ns.copy() for ns in raw["neck_segs"]], gap=8.0, cols=3, flat_trim=0.0)),
            (f"{slug}_04_chassis_core.stl",            3, pack_row([
                raw["chassis_core"].copy(),
                raw["neck_swivel_yoke"].copy().apply_transform(rot_x_180),
                raw["neck_thrust_strap"].copy(),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            (f"{slug}_05_torso_clamshells_L_R.stl",    2, pack_row([
                raw["torso_left"].copy().apply_transform(rot_y_neg),
                raw["torso_right"].copy().apply_transform(rot_y_neg),
            ], gap=5.0, cols=2, flat_trim=0.0)),
            (f"{slug}_06_forearms_pair.stl",           2, pack_row([
                raw["arm_l"].copy().apply_transform(rot_x_neg),
                raw["arm_r"].copy().apply_transform(rot_x_pos),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            (f"{slug}_07_thighs_pair.stl",             2, pack_row([
                raw["thigh_l"].copy().apply_transform(rot_x_pos),
                raw["thigh_r"].copy().apply_transform(rot_x_neg),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            (f"{slug}_08_tibia_metatarsus_pair.stl",   4, pack_row([
                raw["shin_l"].copy().apply_transform(rot_x_pos),
                raw["shin_r"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_l"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_r"].copy().apply_transform(rot_x_neg),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            (f"{slug}_09_internal_linkages_plate.stl", 13, pack_row(linkage_kit_meshes, gap=7.0, cols=3, flat_trim=0.0)),
            (f"{slug}_10_zero_base_feet_pair.stl",     4, pack_row([
                raw["foot_hub_l"].copy(),
                raw["foot_hub_r"].copy(),
                raw["toe_rack_l"].copy(),
                raw["toe_rack_r"].copy(),
            ], gap=8.0, cols=2, flat_trim=0.0)),
            (f"{slug}_11_tail_segments.stl",           tail_n, pack_row([ts.copy().apply_transform(rot_x_neg) for ts in raw["tail_segs"]], gap=6.0, cols=4, flat_trim=0.4)),
            (f"{slug}_12_belly_tray.stl",              1, place_on_bed(raw["belly_tray"].copy(), flat_trim_mm=0.0)),
            (f"{slug}_13_hip_drive_couplers.stl",      2, pack_row([
                raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos),
                raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg),
            ], gap=10.0, cols=2, flat_trim=0.0)),
            (f"{slug}_14_hip_bearing_caps.stl",        2, pack_row([
                raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos),
            ], gap=10.0, cols=2, flat_trim=0.0)),
        ]

        for fname, exp_comp, mesh_p in plates:
            if abs(sc - 1.0) > 1e-4 and exp_comp == 1:
                mesh_p = place_on_bed(mesh_p.copy().apply_scale(sc))
            out_path = out_dir / fname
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

        full.export(str(out_dir / "assembled.stl"))

        posed_lift, meta_lift = pose_variant_trex(
            v, {"gait_mode": "walk", "gait_phase": 0.835, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0},
            raw_cache=raw,
        )
        full_lift = trimesh.util.concatenate(list(posed_lift.values()))
        shift_lift = [REF_SHIFT_X_V15, REF_SHIFT_Y_V15, -float(full_lift.bounds[0][2])]

        bench_34 = build_variant_servo_test(
            v, l_hip_deg=12.0, r_hip_deg=-12.0,
            neck_yaw_deg=20.0, neck_pitch_deg=10.0, jaw_deg=22.0, tail_yaw_deg=-18.0,
            raw_cache=raw,
        )

        gait_seq = []
        for g_label, g_ph in [("STANCE ph=0.00", 0.00), ("PUSH-OFF ph=0.25", 0.25), ("CROSSOVER ph=0.50", 0.50), ("HIGH-LIFT ph=0.835", 0.835)]:
            gp, _ = pose_variant_trex(v, {"gait_mode": "walk", "gait_phase": g_ph}, raw_cache=raw)
            gf = trimesh.util.concatenate(list(gp.values()))
            gs = [REF_SHIFT_X_V15, REF_SHIFT_Y_V15, -float(gf.bounds[0][2])]
            gait_seq.append((g_label, gp, gs))

        render_variant_preview_png(
            v,
            title_short or f"T-REX VAR {v}",
            foot_audit,
            posed_lift, shift_lift, float(meta_lift["swing_lift_mm"]),
            bench_34["posed"], bench_34["bed_shift_mm"],
            raw["foot_hub_l"], raw["toe_rack_l"],
            gait_seq,
            out_dir / "preview.png",
        )

    pelvis_x_after_shift = meta["pelvis_hip_x_world_mm"] * sc + bed_shift_mm[0]
    return {
        "mesh": full,
        "posed": posed,
        "raw": raw,
        "variant": v,
        "variant_spec": vspec,
        "parameters": p,
        "gait_mode": meta["gait_mode"],
        "telemetry": meta["telemetry"],
        "plates": plate_rows,
        "foot_audit": foot_audit,
        "bbox_mm": [round(float(val), 1) for val in full.bounding_box.extents],
        "tris": len(full.faces),
        "body_T": meta["body_T"].tolist(),
        "neck_yoke_T": meta["neck_yoke_T"].tolist(),
        "T_skull": meta["T_skull"].tolist(),
        "bed_shift_mm": [round(float(val), 4) for val in bed_shift_mm],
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


def run_spec_v007_verification(
    variant: str,
    res_export: Dict[str, Any],
    out_dir: Path,
) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    vspec = get_variant_spec(v)
    cfg_foot = get_species_foot_config("trex_adult")
    plates = res_export["plates"]
    raw0 = res_export["raw"]
    p0 = res_export["parameters"]
    ls = float(p0["leg_scale"])

    print(f"\n--- Running STRICT SPEC v007 VERIFICATION for Adult T-Rex Variant {v} ({vspec['slug']}) ---")

    # 1. Zero-Base-Box Articulated Foot Gate
    foot_audit = res_export["foot_audit"] or verify_no_base_foot("trex_adult", v, side=1.0)
    foot_gate_pass = bool(
        foot_audit["passed"]
        and foot_audit["arch_min_z_mm"] > 3.5
        and foot_audit["max_collision_mm3"] == 0.0
        and foot_audit["watertight"]
    )
    print(
        f"[GATE 0 ZERO-BASE FOOT] ArchZ={foot_audit['arch_min_z_mm']:.2f}mm (>3.5) | "
        f"Tripod={foot_audit['support_width_mm']:.1f}mm ({foot_audit['width_vs_baseline']:.2f}x W, {foot_audit['area_vs_baseline']:.2f}x A) | "
        f"OH45={foot_audit['hub_oh45_pct']:.2f}%/{foot_audit['toe_oh45_pct']:.2f}% | "
        f"Col={foot_audit['max_collision_mm3']:.6f}mm3 | Bores={foot_audit['open_bores']} | PASS={foot_gate_pass}"
    )

    # 2. Gate 1: All 15 P1S Plates DFM / Watertight / <=240mm / OH45 <= 12%
    g1_wt = all(r["watertight"] for r in plates)
    g1_240 = all(r["safe_240_margin"] for r in plates)
    g1_voids = sum(r["sealed_negative_voids"] for r in plates)
    g1_float = sum(r["floating_components"] for r in plates)
    g1_comp = all(r["actual_components"] == r["expected_components"] for r in plates)
    g1_bed = min(r["min_component_bed_mm2"] for r in plates)
    g1_max_oh45 = max(r["oh45_pct"] for r in plates)
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)

    def _measure_solid_wall_mm(mesh_obj: trimesh.Trimesh, probe_box: trimesh.Trimesh, axis_idx: int, cross_area_mm2: float = 0.04) -> float:
        inter = trimesh.boolean.intersection([mesh_obj, probe_box], engine="manifold")
        if len(inter.faces) == 0:
            return 0.0
        span = float(inter.bounds[1][axis_idx] - inter.bounds[0][axis_idx])
        vol_thick = abs(float(inter.volume)) / cross_area_mm2
        return round(min(span, vol_thick), 4)

    skull_unscaled = build_variant_skull_upper(p0, v)
    skull_roof_wall_mm = _measure_skull_roof_wall_mm(skull_unscaled)
    skull_scaled = raw0["skull_upper"]
    jaw_pocket_z_top_s = 35.25 * SKULL_SCALE
    jaw_ear_x_rear_s = -20.5 * SKULL_SCALE
    jaw_ear_z_s = 28.0 * SKULL_SCALE
    roof_grid_samples = []
    for px in np.linspace(-15.4 * SKULL_SCALE, 7.4 * SKULL_SCALE, 9):
        for py in (-5.5, 0.0, 5.5):
            probe = mk_box((0.2, 0.2, 22.0), center=(float(px), float(py), jaw_pocket_z_top_s + 11.0))
            roof_grid_samples.append(_measure_solid_wall_mm(skull_scaled, probe, axis_idx=2))
    skull_roof_grid_min_mm = min(roof_grid_samples) if roof_grid_samples else 0.0

    occ_grid_samples = []
    for py in (-5.5, 0.0, 5.5):
        for pz in (jaw_ear_z_s - 1.5, jaw_ear_z_s, jaw_ear_z_s + 1.5, jaw_ear_z_s + 5.0):
            probe = mk_box((12.0, 0.2, 0.2), center=(jaw_ear_x_rear_s - 6.0, float(py), float(pz)))
            occ_grid_samples.append(_measure_solid_wall_mm(skull_scaled, probe, axis_idx=0))
    skull_occipital_behind_jaw_mm = min(occ_grid_samples) if occ_grid_samples else 0.0
    skull_roof_ok = (skull_roof_wall_mm >= 2.0) and (skull_roof_grid_min_mm >= 2.0) and (skull_occipital_behind_jaw_mm >= 2.0)

    tall_shell_beds: List[Dict[str, Any]] = []
    for r in plates:
        if r["bbox_mm"][2] >= 80.0:
            p_mesh = trimesh.load_mesh(str(out_dir / r["file"]), process=True)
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
        f"[GATE 1 DFM] Plates={len(plates)} | wt={g1_wt} | <=240mm={g1_240} | voids={g1_voids} | "
        f"float={g1_float} | comp={g1_comp} | max_oh45={g1_max_oh45:.2f}% (<=12%) | 100%_DFM={dfm100_cnt}/{len(plates)} | "
        f"skull_roof={skull_roof_grid_min_mm:.2f}mm | tall_bed={tall_shell_min_bed_mm2:.1f}mm2"
    )
    for r in plates:
        if not r["dfm_overall_pass"] or r["oh45_pct"] > 12.0 or not r["watertight"] or not r["safe_240_margin"]:
            print(f"   PLATE ISSUE: {r['file']} wt={r['watertight']} 240={r['safe_240_margin']} oh45={r['oh45_pct']} bed={r['min_component_bed_mm2']} comp={r['actual_components']}/{r['expected_components']}")

    # 3. Gate 2: Negative Cutters, LiPo Fit, 6-Servo Dynamic Jaw & Extreme Yaw Clearance
    named_cutters = get_v15_2_chassis_core_named_cutters()
    c_names = list(named_cutters.keys())
    neg_max_mm3 = 0.0
    for i in range(len(c_names)):
        for j in range(i + 1, len(c_names)):
            neg_max_mm3 = max(neg_max_mm3, _mesh_inter_vol(named_cutters[c_names[i]], named_cutters[c_names[j]]))

    chassis_raw = raw0["chassis_core"]
    belly_in_body = raw0["belly_tray"].copy()
    belly_in_body.apply_translation([0.0, 0.0, BELLY_MOUNT_Z_V14_1])
    lipo_fit_collision_mm3 = _mesh_inter_vol(mk_box(LIPO_SIZE_MM, center=LIPO_CENTER_BODY_MM), b_union([chassis_raw, belly_in_body]))

    servos_3d = build_v15_1_real_servo_envelopes()
    body_shells_all = {
        "04a_chassis_core": raw0["chassis_core"],
        "04b_neck_swivel_yoke": raw0["neck_swivel_yoke"],
        "04c_neck_thrust_strap": raw0["neck_thrust_strap"],
        "05_torso_left": raw0["torso_left"],
        "05_torso_right": raw0["torso_right"],
    }
    body_shells_no_04b = {k: val for k, val in body_shells_all.items() if k != "04b_neck_swivel_yoke"}
    gate2c_hits: List[Dict[str, Any]] = []
    g2c_jaw_dynamic_mm3: Dict[str, float] = {}
    for sname, sdict in servos_3d.items():
        if sname == "jaw_mg90s":
            vol = _mesh_inter_vol(sdict["body_ears"], raw0["skull_upper"])
            if vol > 1e-4:
                gate2c_hits.append({"servo": sname, "target": "skull_upper", "vol_mm3": vol})
            piv_x_s, piv_z_s = 2.0 * SKULL_SCALE, 5.0 * SKULL_SCALE
            T_jp = trimesh.transformations.translation_matrix([piv_x_s, 0.0, piv_z_s])
            T_jn = trimesh.transformations.translation_matrix([-piv_x_s, 0.0, -piv_z_s])
            for j_ang in (0.0, 14.0, 26.0, 38.0):
                R_j = np.eye(4)
                R_j[:3, :3] = Rotation.from_euler("y", j_ang, degrees=True).as_matrix()
                jaw_rot = raw0["jaw_lower"].copy()
                jaw_rot.apply_transform(T_jp @ R_j @ T_jn)
                j_vol = _mesh_inter_vol(sdict["body_ears"], jaw_rot)
                g2c_jaw_dynamic_mm3[f"{int(j_ang)}deg"] = round(j_vol, 6)
                if j_vol > 1e-4:
                    gate2c_hits.append({"servo": sname, "target": f"jaw_{int(j_ang)}deg", "vol_mm3": j_vol})
            continue
        for sh_name, sh_mesh in body_shells_all.items():
            vol = _mesh_inter_vol(sdict["body_ears"], sh_mesh)
            if vol > 1e-4:
                gate2c_hits.append({"servo": sname, "target": sh_name, "vol_mm3": vol})
        if "horn" in sdict:
            horn_targets = body_shells_no_04b if sname == "neck_yaw_mg996r" else body_shells_all
            for sh_name, sh_mesh in horn_targets.items():
                vol = _mesh_inter_vol(sdict["horn"], sh_mesh)
                if vol > 1e-4:
                    gate2c_hits.append({"servo": sname, "part": "horn", "target": sh_name, "vol_mm3": vol})
    g2c_jaw_dyn_max = max(g2c_jaw_dynamic_mm3.values(), default=0.0)
    gate2c_max_mm3 = max((h["vol_mm3"] for h in gate2c_hits), default=0.0)
    gate2c_pass = (gate2c_max_mm3 == 0.0) and (g2c_jaw_dyn_max == 0.0)
    print(f"[GATE 2 SERVOS/JAW] neg={neg_max_mm3:.6f} | lipo={lipo_fit_collision_mm3:.6f} | 6servo_max={gate2c_max_mm3:.6f} | jaw_dyn={g2c_jaw_dynamic_mm3} | PASS={gate2c_pass}")

    # 4. Gate 3: Positive Assembled Collisions (8 Walk + 8 Run + Bench Sweep)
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

    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.835, 0.92]
    pos_collisions_walk: List[Dict[str, Any]] = []
    pos_collisions_run: List[Dict[str, Any]] = []
    max_closure_err = 0.0
    for mode_name, hit_list in [("walk", pos_collisions_walk), ("run", pos_collisions_run)]:
        for ph in audit_phases:
            posed_p, meta_p = pose_variant_trex(v, {"gait_phase": ph, "gait_mode": mode_name}, raw_cache=raw0)
            max_closure_err = max(max_closure_err, meta_p["max_linkage_closure_err_mm"])
            hit_list.extend(_pairwise_collisions(posed_p, f"{mode_name}_ph{ph}"))
    pos_walk_max = max((c["vol_mm3"] for c in pos_collisions_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_collisions_run), default=0.0)

    bench_poses = [
        ("neutral_jaw14",        dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_m28",            dict(l_hip_deg=-28.0, r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("l_hip_p25",            dict(l_hip_deg=25.0,  r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_p22_pit_p16", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=16.0,  jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("neck_yaw_m22_pit_m16", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=-16.0, jaw_deg=14.0, tail_yaw_deg=0.0)),
        ("jaw_open_38",          dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=38.0, tail_yaw_deg=0.0)),
        ("tail_yaw_p20",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=20.0)),
        ("tail_yaw_m20",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=14.0, tail_yaw_deg=-20.0)),
    ]
    gate3c_hits: List[Dict[str, Any]] = []
    for pose_name, kw in bench_poses:
        b_res = build_variant_servo_test(v, **kw, raw_cache=raw0)
        gate3c_hits.extend(_pairwise_collisions(b_res["posed"], pose_name))
    gate3c_max_mm3 = max((h["vol_mm3"] for h in gate3c_hits), default=0.0)
    print(f"[GATE 3 COLLISION] Walk={pos_walk_max:.6f} ({len(pos_collisions_walk)} hits) | Run={pos_run_max:.6f} ({len(pos_collisions_run)} hits) | Bench={gate3c_max_mm3:.6f} ({len(gate3c_hits)} hits)")
    for h in (pos_collisions_walk + pos_collisions_run + gate3c_hits)[:10]:
        print(f"   COLLISION HIT: {h}")

    # 5. Telemetry 17-key + variant check
    bench_pos = build_variant_servo_test(v, l_hip_deg=-25.0, r_hip_deg=20.0, neck_yaw_deg=22.0, neck_pitch_deg=16.0, jaw_deg=32.0, tail_yaw_deg=-20.0, raw_cache=raw0)
    required_telem_keys = {
        "l_hip_deg", "r_hip_deg", "neck_yaw_deg", "neck_pitch_deg", "jaw_deg", "tail_yaw_deg",
        "body_heave_mm", "body_pitch_deg", "body_roll_deg",
        "l_knee_deg", "r_knee_deg", "l_ankle_deg", "r_ankle_deg", "l_toe_curl_deg", "r_toe_curl_deg",
        "neck_style", "mode", "variant",
    }
    telem_ok = (
        required_telem_keys.issubset(set(res_export["telemetry"].keys()))
        and required_telem_keys.issubset(set(bench_pos["telemetry"].keys()))
        and res_export["telemetry"]["variant"] == v
        and bench_pos["telemetry"]["variant"] == v
    )

    # 6. Gate 4: Raycast Through-Bores (scaled cleanly by ls!)
    p0_l = np.array([NECK_TENDON_START_04A_XZ[0], +NECK_TENDON_START_04A_Y, NECK_TENDON_START_04A_XZ[1]], dtype=np.float64)
    p1_l = np.array([NECK_TENDON_END_SEG0_XZ[0], +NECK_TENDON_END_SEG0_Y, NECK_TENDON_END_SEG0_XZ[1]], dtype=np.float64)
    d_l = (p1_l - p0_l) / np.linalg.norm(p1_l - p0_l)
    p0_r = np.array([NECK_TENDON_START_04A_XZ[0], -NECK_TENDON_START_04A_Y, NECK_TENDON_START_04A_XZ[1]], dtype=np.float64)
    p1_r = np.array([NECK_TENDON_END_SEG0_XZ[0], -NECK_TENDON_END_SEG0_Y, NECK_TENDON_END_SEG0_XZ[1]], dtype=np.float64)
    d_r = (p1_r - p0_r) / np.linalg.norm(p1_r - p0_r)
    bore_checks = [
        ("chassis_hip_axle_coaxial", raw0["chassis_core"], [HIP_SHAFT_X, -60.0, HIP_SHAFT_Z], [0, 1, 0]),
        ("yoke_04b_tendon_fairlead_l", raw0["neck_swivel_yoke"], p0_l.tolist(), d_l.tolist()),
        ("yoke_04b_tendon_fairlead_r", raw0["neck_swivel_yoke"], p0_r.tolist(), d_r.tolist()),
        ("thigh_l_hip_bore", raw0["thigh_l"], [0.0, 20.0, 0.0], [0, 1, 0]),
        ("thigh_l_knee_bore", raw0["thigh_l"], [FEMUR_VEC[0] * ls, 20.0, FEMUR_VEC[1] * ls], [0, 1, 0]),
        ("foot_hub_l_front_ankle", raw0["foot_hub_l"], [0.0, -30.0, FOOT_ANKLE_Z], [0, 1, 0]),
        ("foot_hub_l_rear_ear", raw0["foot_hub_l"], [LOWER_PARA_OFF[0] * ls, -30.0, FOOT_ANKLE_Z + LOWER_PARA_OFF[1] * ls], [0, 1, 0]),
        ("foot_hub_l_toe_hinge", raw0["foot_hub_l"], [TOE_HINGE_X, -30.0, TOE_HINGE_Z], [0, 1, 0]),
        ("foot_hub_l_plantar_hook", raw0["foot_hub_l"], [cfg_foot["hub_pin_xz"][0], -40.0, cfg_foot["hub_pin_xz"][1]], [0, 1, 0]),
        ("toe_rack_l_plantar_hook", raw0["toe_rack_l"], [cfg_foot["toe_pin_xz"][0], -40.0, cfg_foot["toe_pin_xz"][1]], [0, 1, 0]),
    ]
    bore_results = [{"bore": bn, "hits": _ray_hits_mesh(bm, np.array(bo, float), np.array(bd, float))} for bn, bm, bo, bd in bore_checks]
    open_cnt = sum(1 for b in bore_results if b["hits"] == 0)
    bores_ok = open_cnt == len(bore_results)
    print(f"[GATE 4 BORES] {open_cnt}/{len(bore_results)} OPEN | PASS={bores_ok}")

    # 7. Gate 5: 20/20 Walk & Run Stability + Swing Lift + Kinematics
    walk_bare_margins, walk_rc_margins, run_bare_margins, run_rc_margins = [], [], [], []
    walk_lifts, run_lifts = [], []
    com_x_offsets_mm = []
    for i in range(20):
        ph = i / 20.0
        pose_w = build_variant_assembled_at_phase(v, phase=ph, scale=1.0, gait_mode="walk", raw_cache=raw0)
        phys_wb = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_w = get_rc_hardware_masses_v15_1(pose_w["body_T"], pose_w["T_skull"], pose_w["bed_shift_mm"], scale=1.0)
        phys_wr = analyze_mesh_physics(pose_w["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)
        walk_bare_margins.append(float(phys_wb["stability"]["tipping_margin_mm"]))
        walk_rc_margins.append(float(phys_wr["stability"]["tipping_margin_mm"]))
        walk_lifts.append(float(pose_w["swing_lift_mm"]))
        body_T_w = np.asarray(pose_w["body_T"], dtype=np.float64)
        hip_world_x_w = float((body_T_w[:3, :3] @ np.array([HIP_SHAFT_X, 0.0, HIP_SHAFT_Z]) + body_T_w[:3, 3])[0]) + float(pose_w["bed_shift_mm"][0])
        com_x_offsets_mm.append(abs(float(phys_wr["center_of_mass_mm"][0]) - hip_world_x_w))

        pose_r = build_variant_assembled_at_phase(v, phase=ph, scale=1.0, gait_mode="run", raw_cache=raw0)
        phys_rb = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        hw_r = get_rc_hardware_masses_v15_1(pose_r["body_T"], pose_r["T_skull"], pose_r["bed_shift_mm"], scale=1.0)
        phys_rr = analyze_mesh_physics(pose_r["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)
        run_bare_margins.append(float(phys_rb["stability"]["tipping_margin_mm"]))
        run_rc_margins.append(float(phys_rr["stability"]["tipping_margin_mm"]))
        run_lifts.append(float(pose_r["swing_lift_mm"]))

    walk_bare_stable = sum(1 for m in walk_bare_margins if m > 0.0)
    walk_rc_stable = sum(1 for m in walk_rc_margins if m > 0.0)
    run_bare_stable = sum(1 for m in run_bare_margins if m > 0.0)
    run_rc_stable = sum(1 for m in run_rc_margins if m > 0.0)
    walk_rc_min = round(min(walk_rc_margins), 2)
    run_rc_min = round(min(run_rc_margins), 2)
    walk_max_lift = round(max(walk_lifts), 2)
    run_max_lift = round(max(run_lifts), 2)
    stability_ok = (walk_bare_stable == 20 and walk_rc_stable == 20 and run_bare_stable == 20 and run_rc_stable == 20)

    total_polymer_g = round(sum(float(r["dfm_printed_grams"]) for r in plates if "00_coupon" not in r["file"]), 2)
    total_print_h = round(sum(float(r["dfm_print_hours_p1s"]) for r in plates if "00_coupon" not in r["file"]), 2)
    com_x_offset_mm = round(float(np.mean(com_x_offsets_mm)), 2)
    # DS3218MG 20.0 kg.cm @ 6V single-leg stance hip torque safety factor
    total_loaded_kg = (total_polymer_g + 430.4) / 1000.0
    femur_lever_cm = abs(float(FEMUR_VEC[0]) * ls) / 10.0
    hip_torque_sf = round(20.0 / max(1e-6, total_loaded_kg * femur_lever_cm), 2)

    print(
        f"[GATE 5 STABILITY] Walk Bare={walk_bare_stable}/20, RC={walk_rc_stable}/20 (min={walk_rc_min}mm, lift={walk_max_lift}mm, COM_off={com_x_offset_mm:.2f}mm, hip_SF={hip_torque_sf:.2f}x) | "
        f"Run Bare={run_bare_stable}/20, RC={run_rc_stable}/20 (min={run_rc_min}mm, lift={run_max_lift}mm) | "
        f"Polymer={total_polymer_g}g ({total_print_h}h P1S)"
    )

    all_pass = bool(
        foot_gate_pass
        and g1_wt and g1_240 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_max_oh45 <= 12.0
        and skull_roof_ok and tall_shell_bed_ok
        and neg_max_mm3 == 0.0 and lipo_fit_collision_mm3 == 0.0
        and gate2c_pass
        and pos_walk_max == 0.0 and pos_run_max == 0.0 and gate3c_max_mm3 == 0.0
        and max_closure_err < 1e-4
        and telem_ok and bores_ok and stability_ok
    )

    return {
        "all_spec_v007_gates_pass": all_pass,
        "variant": v,
        "variant_slug": vspec["slug"],
        "variant_name": vspec["name"],
        "zero_base_foot_audit": foot_audit,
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
            "tall_shell_min_bed_mm2": tall_shell_min_bed_mm2,
            "tall_shell_bed_150_pass": tall_shell_bed_ok,
        },
        "gate2_servos_and_jaw": {
            "negative_cutter_max_mm3": neg_max_mm3,
            "lipo_fit_collision_mm3": lipo_fit_collision_mm3,
            "six_servo_max_mm3": gate2c_max_mm3,
            "jaw_mg90s_dynamic_mm3": g2c_jaw_dynamic_mm3,
            "pass": gate2c_pass,
        },
        "gate3_collisions": {
            "walk_max_mm3": pos_walk_max,
            "run_max_mm3": pos_run_max,
            "bench_max_mm3": gate3c_max_mm3,
            "max_linkage_closure_err_mm": round(max_closure_err, 6),
        },
        "gate4_bores": {
            "open_count": open_cnt,
            "total_checked": len(bore_results),
            "pass": bores_ok,
        },
        "gate5_stability": {
            "walk_bare_stable": walk_bare_stable,
            "walk_rc_stable": walk_rc_stable,
            "walk_rc_min_margin_mm": walk_rc_min,
            "walk_max_swing_lift_mm": walk_max_lift,
            "run_bare_stable": run_bare_stable,
            "run_rc_stable": run_rc_stable,
            "run_rc_min_margin_mm": run_rc_min,
            "run_max_swing_lift_mm": run_max_lift,
            "com_x_offset_mm": com_x_offset_mm,
            "hip_torque_sf": hip_torque_sf,
            "pass": stability_ok,
        },
        "telemetry_ok": telem_ok,
        "mass_and_time": {
            "total_polymer_mass_g": total_polymer_g,
            "rc_hardware_mass_g": 430.4,
            "total_ready_to_walk_mass_g": round(total_polymer_g + 430.4, 2),
            "est_total_print_hours_p1s": total_print_h,
        },
    }


def run_variant_cli(
    variant: str,
    slug: str,
    title: str,
    title_short: str,
    out_dir: Path,
) -> None:
    t0 = time.time()
    v = str(variant).strip().upper()
    print("=" * 96)
    print(f"BUILDING {title} -> {out_dir}")
    print("=" * 96)
    params = make_variant_default_params(v)
    res = assemble_variant_walker(
        v, params, export_plates=True, out_dir=out_dir, slug=slug, title_short=title_short,
    )
    verif = run_spec_v007_verification(v, res, out_dir)
    elapsed = round(time.time() - t0, 2)

    # Copy preview.png -> product_studio/uploads/<slug>_preview.png
    uploads_dir = REPO / "product_studio" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    preview_src = out_dir / "preview.png"
    preview_dst = uploads_dir / f"{slug}_preview.png"
    shutil.copy2(str(preview_src), str(preview_dst))

    metrics_doc = {
        "spec_version": "SPEC_v007",
        "status": "CAD-VERIFIED (UNTESTED)",
        "print_status": "UNTESTED",
        "species": "trex_adult",
        "slug": slug,
        "variant": v,
        "title": title,
        "gate2d_skull_roof_mm": verif["gate1_dfm"]["skull_roof_wall_over_mg90s_mm"],
        "gate2d_skull_occipital_mm": verif["gate1_dfm"]["skull_occipital_wall_behind_mg90s_mm"],
        "com_x_offset_mm": verif["gate5_stability"]["com_x_offset_mm"],
        "hip_torque_sf": verif["gate5_stability"]["hip_torque_sf"],
        "variant_spec": get_variant_spec(v),
        "elapsed_s": elapsed,
        "bbox_mm": res["bbox_mm"],
        "tris": res["tris"],
        "telemetry_sample": res["telemetry"],
        "plates": res["plates"],
        "verification": verif,
        "artifacts": {
            "assembled_stl": str(out_dir / "assembled.stl"),
            "preview_png": str(preview_src),
            "studio_upload_preview_png": str(preview_dst),
        },
    }
    metrics_path = out_dir / "metrics.json"
    metrics_path.write_text(json.dumps(metrics_doc, indent=2), encoding="utf-8")

    print("=" * 96)
    print(f"DONE {slug} in {elapsed:.2f}s | ALL SPEC v007 GATES PASS = {verif['all_spec_v007_gates_pass']}")
    print(f"Metrics: {metrics_path}")
    print(f"Preview: {preview_dst}")
    print("=" * 96)
    if not verif["all_spec_v007_gates_pass"]:
        sys.exit(1)
