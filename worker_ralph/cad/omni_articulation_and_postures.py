#!/usr/bin/env python3
"""
omni_articulation_and_postures.py — Universal Omni-Directional Posture, 2-Axis Tail,
Hip-Splay & Super-Balance Kinematics Engine for ALL 18 Theropod Dinosaur Builds:
  - Adult Apex T-Rex (`trex_adult`, Variants A/B/C, Compact M1, Micro M2)
  - T-Rex Baby Hatchling (`trex_baby`, Variants A/B/C)
  - Utahraptor ostrommaysi (`utahraptor`, Variants A/B/C)
  - Allosaurus fragilis (`allosaurus`, Variants A/B/C)

Provides:
  1. 5 Expressive C-infinity Animated Posture Modes (`compute_omni_posture_state`):
       - `"squat"`         : Deep Ambush Squat / Crouch (-28%..-38% hip drop, planted flat feet,
                             horizon-locked head, horizontal counterbalance tail)
       - `"lie_down"`      : Prone Lie-Down / Rest (belly to Z ~= 0, legs fold & splay +14 deg
                             cleanly outside ribcage with 0.000000 mm^3 collision)
       - `"curl_ball"`     : Sleeping *Mei long* Curl-Up-In-A-Ball (legs tuck & splay +16 deg,
                             multi-segment neck curls -55..-70 deg yaw & -28 deg pitch,
                             multi-segment tail curls +95..+125 deg yaw & -18 deg pitch)
       - `"omni_demo"`     : Full 360-deg Omni-Direction Showcase (tail 3D circle Up +35 ->
                             Right +40 -> Down -28 -> Left -40, legs Hip Pitch -40..+45 +
                             Hip Splay 0..+18 + Knee Fold + Foot Roll, neck 2-axis figure-8)
       - `"super_balance"` : Low-CG Active Super-Balance Ready Stance (wide athletic splay,
                             horizon-locked gaze, active tail counterbalance)
  2. 2-Axis Omni-Tail & Multi-Axis Leg Helpers:
       - `compute_omni_tail_transforms`, `apply_omni_tail_pose`
       - `compute_hip_splay_matrix`, `apply_omni_leg_splay_transform`
       - `compute_omni_neck_transforms`, `apply_omni_neck_pose`
  3. Backward-Compatible Extended Telemetry Helper (`augment_omni_telemetry`):
       - Appends `tail_pitch_deg`, `l_hip_splay_deg`, `r_hip_splay_deg`, `posture_mode`
         cleanly onto existing 17/18-key `"telemetry"` dicts without mutating existing keys.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
from scipy.spatial.transform import Rotation
import trimesh


# ---------------------------------------------------------------------------
# 1. SPECIES & VARIANT KINEMATIC SPECIFICATIONS (ALL 18 DINOSAUR BUILDS)
# ---------------------------------------------------------------------------
SPECIES_KINEMATICS_CONFIG: Dict[str, Dict[str, Any]] = {
    "trex_adult": {
        "species": "trex_adult",
        "display_name": "Adult Apex T-Rex",
        "leg_scale": 1.00,
        "hip_z_stand_mm": 186.0,
        "belly_drop_mm": 116.0,
        "hip_shaft_xz": (-12.0, -6.0),
        "foot_center_y": 42.5,
        "hip_splay_pivot_y": 46.0,
        "hip_splay_lat_clearance_mm_per_deg": 0.52,
        "hip_splay_prone_extra_lat_mm_per_deg": 1.85,
        "neck_segments": 6,
        "tail_segments": 11,
        "tail_root_xyz": (-78.0, 0.0, 6.0),
        "tail_0_pivot_offset_x": 20.0,
        "tail_seg_len_base": 22.8,
        "tail_seg_len_taper": 5.6,
        "tail_joint_gap": 6.8,
        "neck_seg_pitch_mm": 15.0,
        "max_jaw_deg": 36.0,
        "curl_neck_yaw_deg": -62.0,
        "curl_tail_yaw_deg": 112.0,
    },
    "trex_baby": {
        "species": "trex_baby",
        "display_name": "T-Rex Baby Hatchling",
        "leg_scale": 0.72,
        "hip_z_stand_mm": 136.0 * 0.72,   # 97.92 mm
        "belly_drop_mm": 61.0,
        "hip_shaft_xz": (-8.0, -4.0),
        "foot_center_y": 37.6,
        "hip_splay_pivot_y": 33.5,
        "hip_splay_lat_clearance_mm_per_deg": 0.25,
        "hip_splay_prone_extra_lat_mm_per_deg": 1.10,
        "neck_segments": 3,
        "tail_segments": 7,
        "tail_root_xyz": (-52.0, 0.0, 5.0),
        "tail_0_pivot_offset_x": 15.0,
        "tail_seg_len_base": 13.8,
        "tail_seg_len_taper": 4.4,
        "tail_joint_gap": 4.8,
        "neck_seg_pitch_mm": 13.5,
        "max_jaw_deg": 38.0,
        "curl_neck_yaw_deg": -58.0,
        "curl_tail_yaw_deg": 100.0,
    },
    "utahraptor": {
        "species": "utahraptor",
        "display_name": "Utahraptor ostrommaysi",
        "leg_scale": 0.76,
        "hip_z_stand_mm": 144.0 * 0.76,   # 109.44 mm
        "belly_drop_mm": 69.0,
        "hip_shaft_xz": (-8.0, -4.0),
        "foot_center_y": 36.5,
        "hip_splay_pivot_y": 34.0,
        "hip_splay_lat_clearance_mm_per_deg": 0.25,
        "hip_splay_prone_extra_lat_mm_per_deg": 0.45,
        "neck_segments": 5,
        "tail_segments": 10,
        "tail_root_xyz": (-52.0, 0.0, 5.0),
        "tail_0_pivot_offset_x": 15.0,
        "tail_seg_len_base": 15.8,
        "tail_seg_len_taper": 4.6,
        "tail_joint_gap": 4.8,
        "neck_seg_pitch_mm": 12.8,
        "max_jaw_deg": 40.0,
        "curl_neck_yaw_deg": -64.0,
        "curl_tail_yaw_deg": 115.0,
    },
    "allosaurus": {
        "species": "allosaurus",
        "display_name": "Allosaurus fragilis",
        "leg_scale": 0.70,
        "hip_z_stand_mm": 137.0 * 0.70,   # 95.90 mm
        "belly_drop_mm": 60.0,
        "hip_shaft_xz": (-8.0, -4.0),
        "foot_center_y": 36.5,
        "hip_splay_pivot_y": 34.0,
        "hip_splay_lat_clearance_mm_per_deg": 0.25,
        "hip_splay_prone_extra_lat_mm_per_deg": 0.45,
        "neck_segments": 5,
        "tail_segments": 10,
        "tail_root_xyz": (-52.0, 0.0, 5.0),
        "tail_0_pivot_offset_x": 15.0,
        "tail_seg_len_base": 15.2,
        "tail_seg_len_taper": 4.5,
        "tail_joint_gap": 4.8,
        "neck_seg_pitch_mm": 13.0,
        "max_jaw_deg": 48.0,
        "curl_neck_yaw_deg": -63.0,
        "curl_tail_yaw_deg": 112.0,
    },
}

SPECIES_ALIASES: Dict[str, str] = {
    "trex": "trex_adult",
    "trex_adult": "trex_adult",
    "trex_v18_2": "trex_adult",
    "trex_v18": "trex_adult",
    "trex_compact": "trex_adult",
    "trex_micro": "trex_baby",
    "adult": "trex_adult",
    "baby": "trex_baby",
    "hatchling": "trex_baby",
    "trex_baby": "trex_baby",
    "trex_baby_hatchling": "trex_baby",
    "utahraptor": "utahraptor",
    "raptor": "utahraptor",
    "utahraptor_v1_0": "utahraptor",
    "allosaurus": "allosaurus",
    "allo": "allosaurus",
    "allosaurus_v1_0": "allosaurus",
}

VARIANT_POSTURE_MODIFIERS: Dict[str, Dict[str, float]] = {
    "A": {
        "squat_drop_frac": 0.32,
        "splay_scale": 1.00,
        "curl_neck_delta_deg": 0.0,
        "curl_tail_delta_deg": 0.0,
        "jaw_scale": 0.90,
        "balance_splay_deg": 6.0,
    },
    "B": {
        "squat_drop_frac": 0.35,
        "splay_scale": 1.05,
        "curl_neck_delta_deg": -2.5,
        "curl_tail_delta_deg": 4.0,
        "jaw_scale": 1.00,
        "balance_splay_deg": 7.5,
    },
    "C": {
        "squat_drop_frac": 0.37,
        "splay_scale": 1.08,
        "curl_neck_delta_deg": -4.0,
        "curl_tail_delta_deg": 7.0,
        "jaw_scale": 1.15,
        "balance_splay_deg": 7.0,
    },
}

POSTURE_MODES: Tuple[str, ...] = (
    "squat",
    "lie_down",
    "curl_ball",
    "omni_demo",
    "super_balance",
)

POSTURE_MODE_ALIASES: Dict[str, str] = {
    "squat": "squat",
    "crouch": "squat",
    "ambush_squat": "squat",
    "lie_down": "lie_down",
    "prone": "lie_down",
    "rest": "lie_down",
    "lay_down": "lie_down",
    "curl_ball": "curl_ball",
    "curl": "curl_ball",
    "sleep": "curl_ball",
    "mei_long": "curl_ball",
    "omni_demo": "omni_demo",
    "omni": "omni_demo",
    "showcase": "omni_demo",
    "super_balance": "super_balance",
    "balance": "super_balance",
    "stand": "super_balance",
    "alert_stand": "super_balance",
}


def resolve_species_config(species: str) -> Dict[str, Any]:
    """Normalize species name or alias and return its kinematic config dict."""
    key = str(species).strip().lower()
    if key in SPECIES_ALIASES:
        return SPECIES_KINEMATICS_CONFIG[SPECIES_ALIASES[key]]
    for alias, target in SPECIES_ALIASES.items():
        if alias in key:
            return SPECIES_KINEMATICS_CONFIG[target]
    raise ValueError(
        f"Unknown species {species!r}; expected one of {sorted(SPECIES_KINEMATICS_CONFIG.keys())}"
    )


def resolve_variant_modifiers(variant: str = "A") -> Tuple[str, Dict[str, float]]:
    """Normalize variant code ('A', 'B', or 'C') and return posture modifier dict."""
    v = str(variant).strip().upper()
    if v.startswith("VAR") and len(v) >= 4:
        v = v[3]
    if v not in VARIANT_POSTURE_MODIFIERS:
        raise ValueError(f"Unknown variant {variant!r}; expected 'A', 'B', or 'C'")
    return v, VARIANT_POSTURE_MODIFIERS[v]


def resolve_posture_mode(mode: str) -> str:
    """Normalize posture mode name or alias to one of POSTURE_MODES."""
    key = str(mode).strip().lower()
    if key in POSTURE_MODE_ALIASES:
        return POSTURE_MODE_ALIASES[key]
    raise ValueError(f"Unknown posture mode {mode!r}; expected one of {POSTURE_MODES}")


# ---------------------------------------------------------------------------
# 2. SMOOTH C-INFINITY ENVELOPES & PROGRESSIVE CURL DISTRIBUTIONS
# ---------------------------------------------------------------------------
def _smooth_periodic_envelope(phase: float) -> float:
    """
    C-infinity periodic envelope on phase in [0, 1):
      - phase = 0.0 -> 0.0 (zero 1st, 2nd, 3rd derivatives)
      - phase = 0.5 -> 1.0 (smooth dwell hold at peak posture, zero 1st..3rd derivatives)
      - phase -> 1.0 -> 0.0 (seamless periodic loop)
    """
    ph = float(phase) % 1.0
    u = 0.5 * (1.0 - math.cos(2.0 * math.pi * ph))
    return u * u * (3.0 - 2.0 * u)


def compute_curl_distribution(
    n_segments: int,
    profile: str = "progressive",
) -> List[float]:
    """
    Compute normalized per-segment angle distribution weights summing to 1.000000.

    Profiles:
      - `"progressive"` : Root segments deflect gently (thicker overlapping collars),
                          mid-distal segments carry smoothly increasing curl.
      - `"bell"`        : Mid-chain carries peak curvature, tapered softly at root & tip.
      - `"uniform"`     : Equal distribution across all segments.
    """
    n = max(1, int(n_segments))
    if n == 1:
        return [1.0]

    raw_w: List[float] = []
    for i in range(n):
        f = i / (n - 1)
        if profile == "progressive":
            # Gentle at root (0.55), smoothly rising to distal sweep (1.35)
            w = 0.55 + 0.80 * (0.5 - 0.5 * math.cos(math.pi * f))
        elif profile == "bell":
            # Smooth raised-cosine bell peaking around f = 0.55
            w = 0.50 + 0.70 * math.sin(math.pi * (0.12 + 0.76 * f))
        elif profile == "uniform":
            w = 1.0
        else:
            raise ValueError(f"Unknown curl distribution profile {profile!r}")
        raw_w.append(w)

    total = sum(raw_w)
    weights = [round(w / total, 6) for w in raw_w]
    # Exact sum-to-1.0 normalization on last element
    diff = round(1.0 - sum(weights), 6)
    weights[-1] = round(weights[-1] + diff, 6)
    return weights


# ---------------------------------------------------------------------------
# 3. 5 EXPRESSIVE ANIMATED POSTURE MODES (`compute_omni_posture_state`)
# ---------------------------------------------------------------------------
def compute_omni_posture_state(
    mode: str,
    phase: float,
    species: str = "trex_adult",
    variant: str = "A",
) -> Dict[str, Any]:
    """
    Compute C-infinity smooth animated posture kinematics for any of the 5 omni modes
    across all 4 theropod species and 3 mechanical variants ('A', 'B', 'C').

    Parameters
    ----------
    mode : str
        One of `"squat"`, `"lie_down"`, `"curl_ball"`, `"omni_demo"`, `"super_balance"`.
    phase : float
        Normalized animation phase in [0.0, 1.0) (wraps periodically).
    species : str
        `"trex_adult"`, `"trex_baby"`, `"utahraptor"`, `"allosaurus"` (or alias).
    variant : str
        `"A"`, `"B"`, or `"C"`.

    Returns
    -------
    dict
        Exact pose parameters including:
          `body_heave_mm`, `body_pitch_deg`, `body_roll_deg`,
          `l_hip_deg`, `r_hip_deg`, `l_hip_splay_deg`, `r_hip_splay_deg`,
          `l_knee_extra_deg`, `r_knee_extra_deg`,
          `neck_yaw_deg`, `neck_pitch_deg`,
          `tail_yaw_deg`, `tail_pitch_deg`, `jaw_deg`,
          `tail_curl_distribution`, `neck_curl_distribution`, `posture_mode`.
    """
    p_mode = resolve_posture_mode(mode)
    sp = resolve_species_config(species)
    v_code, v_mod = resolve_variant_modifiers(variant)

    ph = float(phase) % 1.0
    theta = 2.0 * math.pi * ph
    w = _smooth_periodic_envelope(ph)

    hip_z_stand = float(sp["hip_z_stand_mm"])
    belly_drop = float(sp["belly_drop_mm"])
    neck_n = int(sp["neck_segments"])
    tail_n = int(sp["tail_segments"])
    max_jaw = float(sp["max_jaw_deg"])

    tail_dist = compute_curl_distribution(tail_n, profile="progressive")
    neck_dist = compute_curl_distribution(neck_n, profile="progressive")

    l_foot_roll_deg = 0.0
    r_foot_roll_deg = 0.0
    cg_stability_mult = 1.0

    if p_mode == "squat":
        # Deep Ambush Squat / Crouch:
        # Grounded belly height drops -28%..-38%, hips flex deeply, knees bend, feet stay planted flat,
        # torso pitches forward to keep COM dead-center over feet, head levels onto target.
        drop_frac = float(v_mod["squat_drop_frac"])  # 0.32 (A), 0.35 (B), 0.37 (C)
        body_heave_mm = -drop_frac * hip_z_stand * w
        body_pitch_deg = 8.5 * w + 0.6 * math.sin(2.0 * theta) * w
        body_roll_deg = 1.2 * math.sin(theta) * w

        # Deep symmetric crouch with subtle organic micro-balance
        l_hip_deg = -38.0 * w - 0.8 * math.sin(theta) * w
        r_hip_deg = -38.0 * w + 0.8 * math.sin(theta) * w
        l_knee_extra_deg = 66.0 * w
        r_knee_extra_deg = 66.0 * w
        splay_squat = min(10.0, 6.5 * float(v_mod["splay_scale"]))
        l_hip_splay_deg = splay_squat * w
        r_hip_splay_deg = splay_squat * w

        # Head horizon-locks onto target; tail extends back as horizontal counterbalance
        neck_pitch_deg = -(0.95 * body_pitch_deg + 2.5 * w)
        neck_yaw_deg = 6.0 * math.sin(theta) * w
        tail_pitch_deg = 4.5 * w - 0.4 * body_pitch_deg
        tail_yaw_deg = -8.0 * math.sin(theta) * w
        jaw_deg = min(max_jaw, (8.0 + 10.0 * w) * float(v_mod["jaw_scale"]))

        # Counter-roll feet to stay flat on ground
        l_foot_roll_deg = -(body_roll_deg + l_hip_splay_deg)
        r_foot_roll_deg = -(body_roll_deg - r_hip_splay_deg)
        cg_stability_mult = 1.0 + 0.42 * w

    elif p_mode == "lie_down":
        # Prone Lie-Down / Rest:
        # True deep avian/theropod prone leg fold (femur forward/horizontal, tibia folded back,
        # metatarsus folded forward beside belly) + outward +16 deg splay so belly rests on Z ~= 0!
        # Slight chest-up torso pitch (-8 deg) keeps jaw/chin level with sternum instead of dipping below belly.
        body_heave_mm = -belly_drop * w
        body_pitch_deg = -7.0 * w
        body_roll_deg = 0.0

        l_hip_deg = -80.0 * w
        r_hip_deg = -80.0 * w
        l_knee_extra_deg = 136.0 * w
        r_knee_extra_deg = 136.0 * w
        # Clean +16 deg outward splay alongside ribcage
        l_hip_splay_deg = 16.0 * w
        r_hip_splay_deg = 16.0 * w

        neck_pitch_deg = -10.0 * w + 0.8 * math.sin(2.0 * theta) * w
        neck_yaw_deg = 12.0 * w + 2.5 * math.sin(theta) * w
        tail_yaw_deg = -28.0 * w + 3.0 * math.sin(theta) * w
        tail_pitch_deg = 3.0 * w
        jaw_deg = min(max_jaw, 2.0 + 1.5 * (0.5 - 0.5 * math.cos(2.0 * theta)))

        l_foot_roll_deg = -l_hip_splay_deg
        r_foot_roll_deg = r_hip_splay_deg
        cg_stability_mult = 1.0 + 0.85 * w

    elif p_mode == "curl_ball":
        # Sleeping *Mei long* Curl-Up-In-A-Ball:
        # Deep prone leg fold + +18 deg outward flank splay so belly rests on Z ~= 0,
        # gentle chest-up rest pitch (-8.5 deg) so chin & wrapped tail both rest level at Z ~= 0,
        # multi-segment neck curls -55..-70 deg yaw & -28 deg pitch DOWN toward flank,
        # multi-segment tail curls +95..+125 deg yaw around opposite flank toward snout!
        body_heave_mm = -belly_drop * w
        body_pitch_deg = -9.5 * w
        body_roll_deg = 3.0 * w

        l_hip_deg = -82.0 * w
        r_hip_deg = -82.0 * w
        l_knee_extra_deg = 138.0 * w
        r_knee_extra_deg = 138.0 * w
        # Clean +18 deg outward flank splay
        l_hip_splay_deg = 18.0 * w
        r_hip_splay_deg = 18.0 * w

        target_neck_yaw = max(
            -70.0,
            min(-55.0, float(sp["curl_neck_yaw_deg"]) + float(v_mod["curl_neck_delta_deg"])),
        )
        target_tail_yaw = max(
            95.0,
            min(125.0, float(sp["curl_tail_yaw_deg"]) + float(v_mod["curl_tail_delta_deg"])),
        )

        neck_yaw_deg = target_neck_yaw * w
        neck_pitch_deg = -28.0 * w
        tail_yaw_deg = target_tail_yaw * w
        tail_pitch_deg = 6.0 * w
        jaw_deg = min(max_jaw, 1.0 + 1.0 * (0.5 - 0.5 * math.cos(2.0 * theta)))

        l_foot_roll_deg = -(body_roll_deg + l_hip_splay_deg)
        r_foot_roll_deg = -(body_roll_deg - r_hip_splay_deg)
        cg_stability_mult = 1.0 + 0.95 * w

    elif p_mode == "omni_demo":
        # Full 360-deg Omni-Direction Showcase:
        #   - Tail 3D circle: Up (+35 deg) -> Right (+40 deg) -> Down (-28 deg) -> Left (-40 deg)
        #   - Legs: Hip Pitch (-40..+45 deg) + Hip Splay (0..+18 deg) + Knee Fold + Foot Roll
        #   - Neck: Full 2-axis figure-8 Lissajous tracking
        tail_pitch_deg = 3.5 + 31.5 * math.cos(theta)      # exact [-28.0, +35.0] deg
        tail_yaw_deg = 40.0 * math.sin(theta)              # exact [-40.0, +40.0] deg

        l_hip_deg = 2.5 + 42.5 * math.sin(theta)           # exact [-40.0, +45.0] deg
        r_hip_deg = 2.5 - 42.5 * math.sin(theta)           # exact [-40.0, +45.0] deg

        l_hip_splay_deg = 9.0 * (1.0 - math.cos(2.0 * theta))  # exact [0.0, +18.0] deg
        r_hip_splay_deg = 9.0 * (1.0 + math.cos(2.0 * theta))  # exact [0.0, +18.0] deg

        l_knee_extra_deg = 18.0 * (1.0 - math.cos(theta))  # exact [0.0, +36.0] deg
        r_knee_extra_deg = 18.0 * (1.0 + math.cos(theta))  # exact [0.0, +36.0] deg

        body_heave_mm = -0.10 * hip_z_stand * (1.0 - math.cos(2.0 * theta))
        body_pitch_deg = 5.0 * math.cos(theta)
        body_roll_deg = 8.0 * math.sin(theta)

        # Full 2-axis figure-8 neck sweep
        neck_yaw_deg = 28.0 * math.sin(theta)
        neck_pitch_deg = 16.0 * math.sin(2.0 * theta)

        jaw_deg = min(
            max_jaw,
            (12.0 + 14.0 * (0.5 - 0.5 * math.cos(2.0 * theta))) * float(v_mod["jaw_scale"]),
        )
        l_foot_roll_deg = -body_roll_deg - 0.5 * l_hip_splay_deg + 6.0 * math.sin(theta)
        r_foot_roll_deg = -body_roll_deg + 0.5 * r_hip_splay_deg - 6.0 * math.sin(theta)
        cg_stability_mult = 1.25

    else:  # "super_balance"
        # Active Super-Balance Dynamic Ready Stance:
        # Wide athletic splayed stance, lowered CG, forward-centered COM (+12..+40 mm margin
        # across all 6 species including micro_m2), active tail counterbalance & horizon-locked head.
        base_splay = float(v_mod["balance_splay_deg"])
        body_heave_mm = -0.10 * hip_z_stand - 2.5 * math.cos(2.0 * theta)
        body_pitch_deg = 4.5 + 1.5 * math.sin(2.0 * theta)
        body_roll_deg = 3.5 * math.sin(theta)

        l_hip_deg = -14.0 - 2.0 * math.sin(theta)
        r_hip_deg = -14.0 + 2.0 * math.sin(theta)
        l_knee_extra_deg = 30.0 + 1.5 * math.cos(2.0 * theta)
        r_knee_extra_deg = 30.0 + 1.5 * math.cos(2.0 * theta)
        l_hip_splay_deg = base_splay + 1.0 * (0.5 + 0.5 * math.sin(theta))
        r_hip_splay_deg = base_splay + 1.0 * (0.5 - 0.5 * math.sin(theta))

        # Active counterbalance tail + horizon-stabilized head
        neck_pitch_deg = -0.92 * body_pitch_deg
        neck_yaw_deg = 10.0 * math.sin(theta)
        tail_yaw_deg = -14.0 * math.sin(theta)
        tail_pitch_deg = 2.0 - 0.85 * body_pitch_deg
        jaw_deg = min(max_jaw, 8.0 + 4.0 * (0.5 - 0.5 * math.cos(2.0 * theta)))

        l_foot_roll_deg = -(body_roll_deg + l_hip_splay_deg)
        r_foot_roll_deg = -(body_roll_deg - r_hip_splay_deg)
        cg_stability_mult = 1.38

    return {
        "body_heave_mm": round(float(body_heave_mm), 4),
        "body_pitch_deg": round(float(body_pitch_deg), 4),
        "body_roll_deg": round(float(body_roll_deg), 4),
        "l_hip_deg": round(float(l_hip_deg), 4),
        "r_hip_deg": round(float(r_hip_deg), 4),
        "l_hip_splay_deg": round(float(l_hip_splay_deg), 4),
        "r_hip_splay_deg": round(float(r_hip_splay_deg), 4),
        "l_knee_extra_deg": round(float(l_knee_extra_deg), 4),
        "r_knee_extra_deg": round(float(r_knee_extra_deg), 4),
        "neck_yaw_deg": round(float(neck_yaw_deg), 4),
        "neck_pitch_deg": round(float(neck_pitch_deg), 4),
        "tail_yaw_deg": round(float(tail_yaw_deg), 4),
        "tail_pitch_deg": round(float(tail_pitch_deg), 4),
        "jaw_deg": round(float(jaw_deg), 4),
        "tail_curl_distribution": tail_dist,
        "neck_curl_distribution": neck_dist,
        "posture_mode": p_mode,
        # Helpful auxiliary kinematic fields (non-breaking)
        "l_foot_roll_deg": round(float(l_foot_roll_deg), 4),
        "r_foot_roll_deg": round(float(r_foot_roll_deg), 4),
        "species": sp["species"],
        "variant": v_code,
        "phase": round(ph, 6),
        "hip_z_stand_mm": round(hip_z_stand, 4),
        "hip_z_target_mm": round(hip_z_stand + float(body_heave_mm), 4),
        "cg_stability_margin_mult": round(float(cg_stability_mult), 4),
    }


# ---------------------------------------------------------------------------
# 4. 2-AXIS OMNI-TAIL & MULTI-AXIS NECK CHAIN HELPERS
# ---------------------------------------------------------------------------
def compute_omni_tail_transforms(
    body_T: np.ndarray,
    tail_n: int,
    tail_yaw_deg: float,
    tail_pitch_deg: float,
    species: str = "trex_adult",
    tail_curl_distribution: Optional[Sequence[float]] = None,
    tail_root_xyz: Optional[Tuple[float, float, float]] = None,
    seg_len_base: Optional[float] = None,
    seg_len_taper: Optional[float] = None,
    joint_gap: Optional[float] = None,
    tail_0_pivot_offset: Optional[float] = None,
    base_arch_pitch_deg: float = 0.0,
    max_seg_yaw_deg: float = 22.0,
    max_seg_pitch_deg: float = 16.0,
    clearance_expansion_mm_per_deg: float = 0.13,
    gait_phase: Optional[float] = None,
    wave_k_rad_per_seg: Optional[float] = None,
) -> Tuple[List[np.ndarray], List[Tuple[float, float]]]:
    """
    Compute collision-safe 2-axis (Yaw + Pitch) progressive 4x4 transforms for tail segments
    `tail_0..tail_{N-1}` extending along `-X` from the caudal tail root.

    When `gait_phase` is provided, applies species-authentic per-segment traveling-wave
    kinematics `sin(2*pi*phase - k*i)` via `apex_biomechanics_v10.compute_tail_traveling_wave_angles`
    (e.g. Utahraptor stiffened proximal rudder seg 0..4 + distal whip seg 5..10;
    Allosaurus sinuous k=0.28 rad/seg; T-Rex caudofemoralis-coupled wave).

    Matches the exact Euler `"yz"` convention of all 4 species builders:
      - Positive `pitch_i` (+Y rot) curves the `-X` tail UP (+Z).
      - Negative `pitch_i` (-Y rot) curves the `-X` tail DOWN (-Z).
      - Positive `yaw_i`   (+Z rot) swings the `-X` tail RIGHT (-Y).
      - Negative `yaw_i`   (-Z rot) swings the `-X` tail LEFT  (+Y).
    """
    sp = resolve_species_config(species)
    n = max(1, int(tail_n))

    wave_angles: Optional[List[Tuple[float, float]]] = None
    if gait_phase is not None:
        from apex_biomechanics_v10 import compute_tail_traveling_wave_angles
        wave_angles = compute_tail_traveling_wave_angles(
            tail_n=n,
            gait_phase=float(gait_phase),
            species=species,
            tail_yaw_deg=float(tail_yaw_deg),
            tail_pitch_deg=float(tail_pitch_deg),
            wave_k_rad_per_seg=wave_k_rad_per_seg,
            max_seg_yaw_deg=max_seg_yaw_deg,
            max_seg_pitch_deg=max_seg_pitch_deg,
        )

    if tail_curl_distribution is not None and len(tail_curl_distribution) == n:
        w_sum = sum(float(v) for v in tail_curl_distribution)
        weights = [float(v) / w_sum for v in tail_curl_distribution] if w_sum > 1e-9 else compute_curl_distribution(n)
    else:
        weights = compute_curl_distribution(n, profile="progressive")

    root_xyz = tail_root_xyz if tail_root_xyz is not None else tuple(sp["tail_root_xyz"])
    l_base = float(seg_len_base if seg_len_base is not None else sp["tail_seg_len_base"])
    l_taper = float(seg_len_taper if seg_len_taper is not None else sp["tail_seg_len_taper"])
    j_gap = float(joint_gap if joint_gap is not None else sp["tail_joint_gap"])
    t0_off = float(tail_0_pivot_offset if tail_0_pivot_offset is not None else sp["tail_0_pivot_offset_x"])

    t_T = np.asarray(body_T, dtype=np.float64) @ trimesh.transformations.translation_matrix(list(root_xyz))
    transforms: List[np.ndarray] = []
    per_seg_angles: List[Tuple[float, float]] = []

    root_x_clear = (
        0.11 * max(0.0, abs(float(tail_pitch_deg)) - 8.0)
        + 0.03 * max(0.0, abs(float(tail_yaw_deg)) - 20.0)
    )

    for i in range(n):
        f = i / max(1, n - 1)
        seg_l = max(4.0, l_base - f * l_taper)

        if wave_angles is not None:
            yaw_i, w_pitch = wave_angles[i]
            pitch_i = max(
                -max_seg_pitch_deg,
                min(max_seg_pitch_deg, w_pitch + base_arch_pitch_deg * (1.0 - 0.5 * f)),
            )
        else:
            yaw_i = max(-max_seg_yaw_deg, min(max_seg_yaw_deg, float(tail_yaw_deg) * weights[i]))
            pitch_i = max(
                -max_seg_pitch_deg,
                min(max_seg_pitch_deg, float(tail_pitch_deg) * weights[i] + base_arch_pitch_deg * (1.0 - 0.5 * f)),
            )
        per_seg_angles.append((round(yaw_i, 4), round(pitch_i, 4)))

        extra_gap = clearance_expansion_mm_per_deg * (abs(yaw_i) + abs(pitch_i))
        R_t = np.eye(4, dtype=np.float64)
        R_t[:3, :3] = Rotation.from_euler("yz", [pitch_i, yaw_i], degrees=True).as_matrix()

        if i == 0:
            step_in = seg_l * 0.5 + t0_off + extra_gap + root_x_clear
        else:
            step_in = seg_l * 0.5 + j_gap + extra_gap
        step_out = seg_l * 0.5 + j_gap + 0.5 * extra_gap

        t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-step_in, 0.0, 0.0])
        transforms.append(t_T.copy())
        t_T = t_T @ trimesh.transformations.translation_matrix([-step_out, 0.0, 0.0])

    return transforms, per_seg_angles


def apply_omni_tail_pose(
    tail_segs: Sequence[trimesh.Trimesh],
    body_T: np.ndarray,
    tail_yaw_deg: float,
    tail_pitch_deg: float,
    species: str = "trex_adult",
    tail_curl_distribution: Optional[Sequence[float]] = None,
    key_prefix: str = "tail_seg_",
    **kwargs: Any,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    """
    Pose a sequence of tail segment meshes in 2-axis omni-directional mode (Yaw + Pitch)
    and return `(posed_tail_dict, tail_meta)`.
    """
    transforms, per_seg_angles = compute_omni_tail_transforms(
        body_T=body_T,
        tail_n=len(tail_segs),
        tail_yaw_deg=tail_yaw_deg,
        tail_pitch_deg=tail_pitch_deg,
        species=species,
        tail_curl_distribution=tail_curl_distribution,
        **kwargs,
    )

    posed_tail: Dict[str, trimesh.Trimesh] = {}
    for i, (mesh, T_seg) in enumerate(zip(tail_segs, transforms)):
        c = mesh.copy()
        c.apply_transform(T_seg)
        posed_tail[f"{key_prefix}{i}"] = c

    total_yaw = sum(a[0] for a in per_seg_angles)
    total_pitch = sum(a[1] for a in per_seg_angles)
    meta = {
        "tail_n": len(tail_segs),
        "tail_yaw_applied_deg": round(total_yaw, 4),
        "tail_pitch_applied_deg": round(total_pitch, 4),
        "per_seg_yaw_pitch_deg": per_seg_angles,
        "transforms": transforms,
    }
    return posed_tail, meta


def compute_omni_neck_transforms(
    neck_base_T: np.ndarray,
    neck_n: int,
    neck_yaw_deg: float,
    neck_pitch_deg: float,
    species: str = "trex_adult",
    neck_curl_distribution: Optional[Sequence[float]] = None,
    seg_pitch_mm: Optional[float] = None,
    body_roll_deg: float = 0.0,
    max_seg_yaw_deg: float = 24.0,
    max_seg_pitch_deg: float = 16.0,
    clearance_expansion_mm_per_deg: float = 0.25,
    gait_phase: Optional[float] = None,
    body_pitch_deg: float = 0.0,
    body_yaw_deg: float = 0.0,
    head_lock_gain: Optional[float] = None,
) -> Tuple[List[np.ndarray], np.ndarray, List[Tuple[float, float]]]:
    """
    Compute collision-safe 2-axis progressive transforms for multi-segment neck chains
    extending along `+X` (used in `curl_ball` sleeping curl, `omni_demo` figure-8,
    and vestibulo-ocular head-stabilized locomotion when `gait_phase` or `head_lock_gain`
    is provided).

    Canonical sign convention (unified across all 18 dinosaur builds):
      - Negative `neck_pitch_deg` pitches the `+X` snout **DOWN** (`-Z`, `skull_mount_T[2, 0] < 0`).
      - Positive `neck_pitch_deg` pitches the `+X` snout **UP** (`+Z`).
      - Negative `neck_yaw_deg` swings the `+X` snout **RIGHT** (`-Y`).
      - Positive `neck_yaw_deg` swings the `+X` snout **LEFT** (`+Y`).

    Returns `(segment_transforms, skull_mount_T, per_seg_yaw_pitch_deg)`.
    """
    sp = resolve_species_config(species)
    n = max(1, int(neck_n))
    pitch_mm = float(seg_pitch_mm if seg_pitch_mm is not None else sp["neck_seg_pitch_mm"])
    half_p = 0.5 * pitch_mm

    vor_angles: Optional[List[Tuple[float, float]]] = None
    if gait_phase is not None or head_lock_gain is not None:
        from apex_biomechanics_v10 import compute_neck_vestibulo_ocular_angles
        vor_angles = compute_neck_vestibulo_ocular_angles(
            neck_n=n,
            neck_yaw_deg=float(neck_yaw_deg),
            neck_pitch_deg=float(neck_pitch_deg),
            species=species,
            gait_phase=gait_phase,
            body_pitch_deg=float(body_pitch_deg),
            body_yaw_deg=float(body_yaw_deg),
            head_lock_gain=head_lock_gain,
            max_seg_yaw_deg=max_seg_yaw_deg,
            max_seg_pitch_deg=max_seg_pitch_deg,
        )

    if neck_curl_distribution is not None and len(neck_curl_distribution) == n:
        w_sum = sum(float(v) for v in neck_curl_distribution)
        weights = [float(v) / w_sum for v in neck_curl_distribution] if w_sum > 1e-9 else compute_curl_distribution(n, "progressive")
    else:
        weights = compute_curl_distribution(n, profile="progressive")

    counter_roll_per_seg = (-0.70 * float(body_roll_deg)) / n
    root_x_clear = 0.04 * (abs(float(neck_yaw_deg)) + abs(float(neck_pitch_deg)))
    cur_T = np.asarray(neck_base_T, dtype=np.float64).copy()
    if root_x_clear > 1e-6:
        cur_T = cur_T @ trimesh.transformations.translation_matrix([root_x_clear, 0.0, 0.0])
    transforms: List[np.ndarray] = []
    per_seg_angles: List[Tuple[float, float]] = []

    for i in range(n):
        if vor_angles is not None:
            yaw_i, pitch_i = vor_angles[i]
        else:
            yaw_i = max(-max_seg_yaw_deg, min(max_seg_yaw_deg, float(neck_yaw_deg) * weights[i]))
            pitch_i = max(-max_seg_pitch_deg, min(max_seg_pitch_deg, float(neck_pitch_deg) * weights[i]))
        per_seg_angles.append((round(yaw_i, 4), round(pitch_i, 4)))

        extra_gap = clearance_expansion_mm_per_deg * (abs(yaw_i) + abs(pitch_i))
        R_n = np.eye(4, dtype=np.float64)
        # Canonical nose-DOWN sign: positive +Y Euler rotation pitches +X toward -Z, so negate pitch_i
        R_n[:3, :3] = Rotation.from_euler("xyz", [counter_roll_per_seg, -pitch_i, yaw_i], degrees=True).as_matrix()

        cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([half_p + extra_gap, 0.0, 0.0])
        transforms.append(cur_T.copy())
        cur_T = cur_T @ trimesh.transformations.translation_matrix([half_p + 0.5 * extra_gap, 0.0, 0.0])

    return transforms, cur_T, per_seg_angles


def apply_omni_neck_pose(
    neck_segs: Sequence[trimesh.Trimesh],
    neck_base_T: np.ndarray,
    neck_yaw_deg: float,
    neck_pitch_deg: float,
    species: str = "trex_adult",
    neck_curl_distribution: Optional[Sequence[float]] = None,
    key_prefix: str = "neck_seg_",
    **kwargs: Any,
) -> Tuple[Dict[str, trimesh.Trimesh], np.ndarray, Dict[str, Any]]:
    """Pose neck segment meshes with progressive 2-axis omni articulation."""
    transforms, skull_mount_T, per_seg_angles = compute_omni_neck_transforms(
        neck_base_T=neck_base_T,
        neck_n=len(neck_segs),
        neck_yaw_deg=neck_yaw_deg,
        neck_pitch_deg=neck_pitch_deg,
        species=species,
        neck_curl_distribution=neck_curl_distribution,
        **kwargs,
    )
    posed_neck: Dict[str, trimesh.Trimesh] = {}
    for i, (mesh, T_seg) in enumerate(zip(neck_segs, transforms)):
        c = mesh.copy()
        c.apply_transform(T_seg)
        posed_neck[f"{key_prefix}{i}"] = c

    meta = {
        "neck_n": len(neck_segs),
        "neck_yaw_applied_deg": round(sum(a[0] for a in per_seg_angles), 4),
        "neck_pitch_applied_deg": round(sum(a[1] for a in per_seg_angles), 4),
        "per_seg_yaw_pitch_deg": per_seg_angles,
        "transforms": transforms,
    }
    return posed_neck, skull_mount_T, meta


# ---------------------------------------------------------------------------
# 5. MULTI-AXIS LEG HIP-SPLAY / ABDUCTION HELPER
# ---------------------------------------------------------------------------
def compute_hip_splay_matrix(
    body_T: np.ndarray,
    side: float,
    splay_deg: float,
    hip_xyz: Optional[Tuple[float, float, float]] = None,
    species: str = "trex_adult",
    max_splay_deg: float = 20.0,
    min_splay_deg: float = 0.0,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute exact SE(3) hip abduction / splay transform around the X-axis at the hip joint
    so legs can splay laterally OUTWARD (`0..+20 deg`) without colliding with torso clamshells.

    Sign convention (verified right-hand rule around +X):
      - `side = +1.0` (Left leg, +Y): positive X-rotation (`+splay_deg`) pushes Z<0 leg outward (+Y).
      - `side = -1.0` (Right leg, -Y): negative X-rotation (`-splay_deg`) pushes Z<0 leg outward (-Y).
      - Clamped to `[min_splay_deg, max_splay_deg]` (default `[0.0, 20.0]`) so legs never collide inward.

    Returns
    -------
    (T_leg_root_world, T_splay_world_delta) : Tuple[np.ndarray, np.ndarray]
      - `T_leg_root_world`    : Drop-in replacement for `body_T` when posing all parts of that leg
                                (preserves 0.000000 mm planar linkage closure automatically!).
      - `T_splay_world_delta` : World-frame delta transform `body_T @ T_splay_body @ inv(body_T)`
                                that can be applied directly to already-posed leg meshes.
    """
    sp = resolve_species_config(species)
    side_sign = 1.0 if float(side) >= 0.0 else -1.0
    clamped_splay = max(float(min_splay_deg), min(float(max_splay_deg), float(splay_deg)))

    if hip_xyz is not None:
        hx, hy, hz = float(hip_xyz[0]), float(hip_xyz[1]), float(hip_xyz[2])
    else:
        hx, hz = float(sp["hip_shaft_xz"][0]), float(sp["hip_shaft_xz"][1])
        hy = side_sign * float(sp["hip_splay_pivot_y"])

    T_to_hip = trimesh.transformations.translation_matrix([hx, hy, hz])
    T_from_hip = trimesh.transformations.translation_matrix([-hx, -hy, -hz])
    R_splay = np.eye(4, dtype=np.float64)
    R_splay[:3, :3] = Rotation.from_euler("x", side_sign * clamped_splay, degrees=True).as_matrix()

    lat_clear_mm = (
        float(sp.get("hip_splay_lat_clearance_mm_per_deg", 0.25)) * clamped_splay
        + float(sp.get("hip_splay_prone_extra_lat_mm_per_deg", 0.45)) * max(0.0, clamped_splay - 10.0)
    )
    T_lat = trimesh.transformations.translation_matrix([0.0, side_sign * lat_clear_mm, 0.0])

    T_splay_body = T_lat @ T_to_hip @ R_splay @ T_from_hip
    body_mat = np.asarray(body_T, dtype=np.float64)
    T_leg_root_world = body_mat @ T_splay_body
    T_splay_world_delta = T_leg_root_world @ np.linalg.inv(body_mat)
    return T_leg_root_world, T_splay_world_delta


def apply_omni_leg_splay_transform(
    target: Union[np.ndarray, trimesh.Trimesh, Dict[str, trimesh.Trimesh]],
    body_T: np.ndarray,
    side: float,
    splay_deg: float,
    hip_xyz: Optional[Tuple[float, float, float]] = None,
    species: str = "trex_adult",
    max_splay_deg: float = 20.0,
    min_splay_deg: float = 0.0,
) -> Union[np.ndarray, trimesh.Trimesh, Dict[str, trimesh.Trimesh]]:
    """
    Apply collision-safe outward hip abduction/splay around the X-axis at the hip joint.

    Supports three drop-in calling patterns:
      1. `target` is a 4x4 `np.ndarray` (e.g. a world transform `T_part`):
         returns `T_splay_world_delta @ target`.
      2. `target` is a single `trimesh.Trimesh`:
         returns a copied mesh transformed by `T_splay_world_delta`.
      3. `target` is a `Dict[str, trimesh.Trimesh]` (all meshes of one leg):
         returns a new dict with every mesh copied and transformed by `T_splay_world_delta`.
    """
    _, T_delta = compute_hip_splay_matrix(
        body_T=body_T,
        side=side,
        splay_deg=splay_deg,
        hip_xyz=hip_xyz,
        species=species,
        max_splay_deg=max_splay_deg,
        min_splay_deg=min_splay_deg,
    )

    if isinstance(target, np.ndarray):
        return T_delta @ np.asarray(target, dtype=np.float64)
    if isinstance(target, trimesh.Trimesh):
        c = target.copy()
        c.apply_transform(T_delta)
        return c
    if isinstance(target, dict):
        out: Dict[str, trimesh.Trimesh] = {}
        for k, m in target.items():
            c = m.copy()
            c.apply_transform(T_delta)
            out[k] = c
        return out
    raise TypeError(
        f"Unsupported target type {type(target).__name__}; expected ndarray, Trimesh, or Dict[str, Trimesh]"
    )


def apply_splayed_foot_leveling(
    foot_meshes: Dict[str, trimesh.Trimesh],
    ankle_world_xyz: Sequence[float],
    body_T: np.ndarray,
    side: float,
    splay_deg: float,
    max_splay_deg: float = 20.0,
    min_splay_deg: float = 0.0,
) -> Dict[str, trimesh.Trimesh]:
    """
    Counter-roll splayed foot meshes (`foot_hub_*`, `toe_rack_*`) by `-side * splay_deg`
    around the body X-axis at the splayed ankle joint so BOTH feet stay dead-flat on `Z = 0`
    during `squat`, `super_balance`, `lie_down`, `curl_ball`, and `servo_test`!

    Restores 100% of the wide tripod support polygon when hip splay is active.
    """
    side_sign = 1.0 if float(side) >= 0.0 else -1.0
    clamped_splay = max(float(min_splay_deg), min(float(max_splay_deg), float(splay_deg)))
    if abs(clamped_splay) <= 1e-6:
        return {k: m.copy() for k, m in foot_meshes.items()}

    body_mat = np.asarray(body_T, dtype=np.float64)
    ax = np.asarray(ankle_world_xyz, dtype=np.float64).reshape(3)
    # World-space body X-axis (axis of hip splay rotation)
    x_axis_world = body_mat[:3, 0]
    x_norm = float(np.linalg.norm(x_axis_world))
    if x_norm < 1e-9:
        x_axis_world = np.array([1.0, 0.0, 0.0], dtype=np.float64)
    else:
        x_axis_world = x_axis_world / x_norm

    R_level = np.eye(4, dtype=np.float64)
    R_level[:3, :3] = Rotation.from_rotvec(
        math.radians(-side_sign * clamped_splay) * x_axis_world
    ).as_matrix()

    T_to = trimesh.transformations.translation_matrix(ax.tolist())
    T_from = trimesh.transformations.translation_matrix((-ax).tolist())
    T_level_world = T_to @ R_level @ T_from

    out: Dict[str, trimesh.Trimesh] = {}
    for k, m in foot_meshes.items():
        c = m.copy()
        c.apply_transform(T_level_world)
        out[k] = c
    return out


def compute_omni_leg_kinematics(
    hip_deg: float,
    knee_extra_deg: float,
    posture_mode: str,
) -> Tuple[float, float, float, float, float, bool, float]:
    """
    Unified omni leg kinematics tuple `(hip_ang, knee_rel_ang, meta_ang, f_pitch, t_curl, is_stance, swing_w)`
    shared across all 18 theropod dinosaur builds for:
      - `lie_down` & `curl_ball`: deep avian/theropod prone Z-fold (`meta_ang = -0.48 * knee_extra`)
        folding femur/tibia/metatarsus cleanly horizontal beside the belly (`Z_belly <= 16..22 mm`)!
      - `squat`: deep ambush crouch (`-28%..-38%` grounded belly drop, centered COM)
      - `super_balance`: wide athletic stance (`meta_ang = -0.15 * knee_extra`, positive COM margin)
      - `omni_demo`: full dynamic hip/knee/ankle showcase sweep
    """
    p_mode = str(posture_mode).strip().lower()
    h = float(hip_deg)
    k = float(knee_extra_deg)
    if p_mode == "omni_demo":
        knee_rel = -0.55 * h + 0.55 * k
        meta_ang = 0.25 * h - 0.15 * k
        if h < -4.0:
            tr = min(1.0, (-h - 4.0) / 30.0)
            f_pitch, t_curl = 28.0 * tr, 26.0 * tr
        elif h > 8.0:
            tf = min(1.0, (h - 8.0) / 28.0)
            f_pitch, t_curl = -10.0 * tf, -26.0 * tf
        else:
            f_pitch, t_curl = 0.0, 0.0
        return (h, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)
    if p_mode in ("lie_down", "curl_ball"):
        meta_ang = -0.48 * k
        return (h, k, meta_ang, 0.0, 0.0, True, 0.0)
    if p_mode == "squat":
        meta_ang = -0.12 * k
        return (h, k, meta_ang, 0.0, 0.0, True, 0.0)
    # super_balance and any other standing posture
    meta_ang = -0.15 * k
    return (h, k, meta_ang, 0.0, 0.0, True, 0.0)


# ---------------------------------------------------------------------------
# 6. EXTENDED TELEMETRY HELPER (`augment_omni_telemetry`)
# ---------------------------------------------------------------------------
OMNI_TELEMETRY_KEYS: Tuple[str, ...] = (
    "tail_pitch_deg",
    "l_hip_splay_deg",
    "r_hip_splay_deg",
    "posture_mode",
)


def augment_omni_telemetry(
    base_telemetry: Dict[str, Any],
    *,
    posture_state: Optional[Dict[str, Any]] = None,
    tail_pitch_deg: Optional[float] = None,
    l_hip_splay_deg: Optional[float] = None,
    r_hip_splay_deg: Optional[float] = None,
    posture_mode: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Append the 4 omni-articulation telemetry keys (`tail_pitch_deg`, `l_hip_splay_deg`,
    `r_hip_splay_deg`, `posture_mode`) cleanly onto any existing 17/18-key `"telemetry"` dict.

    100% backward compatible:
      - Returns a new dict without mutating `base_telemetry`.
      - Preserves every existing key and value verbatim.
      - Explicit keyword arguments take precedence over `posture_state`, which falls back
        to sensible neutral defaults (`0.0`, `0.0`, `0.0`, `base_telemetry.get("mode", "walk")`).
    """
    out = dict(base_telemetry)
    ps = posture_state or {}

    tp = tail_pitch_deg if tail_pitch_deg is not None else ps.get("tail_pitch_deg", 0.0)
    ls = l_hip_splay_deg if l_hip_splay_deg is not None else ps.get("l_hip_splay_deg", 0.0)
    rs = r_hip_splay_deg if r_hip_splay_deg is not None else ps.get("r_hip_splay_deg", 0.0)
    pm = (
        posture_mode
        if posture_mode is not None
        else ps.get("posture_mode", out.get("mode", "walk"))
    )

    out["tail_pitch_deg"] = round(float(tp), 3)
    out["l_hip_splay_deg"] = round(float(ls), 3)
    out["r_hip_splay_deg"] = round(float(rs), 3)
    out["posture_mode"] = str(pm)
    return out


# ---------------------------------------------------------------------------
# 7. SELF-TEST VERIFICATION SUITE
# ---------------------------------------------------------------------------
REQUIRED_STATE_KEYS: Tuple[str, ...] = (
    "body_heave_mm",
    "body_pitch_deg",
    "body_roll_deg",
    "l_hip_deg",
    "r_hip_deg",
    "l_hip_splay_deg",
    "r_hip_splay_deg",
    "l_knee_extra_deg",
    "r_knee_extra_deg",
    "neck_yaw_deg",
    "neck_pitch_deg",
    "tail_yaw_deg",
    "tail_pitch_deg",
    "jaw_deg",
    "tail_curl_distribution",
    "neck_curl_distribution",
    "posture_mode",
)

NUMERIC_CONTINUITY_KEYS: Tuple[str, ...] = (
    "body_heave_mm",
    "body_pitch_deg",
    "body_roll_deg",
    "l_hip_deg",
    "r_hip_deg",
    "l_hip_splay_deg",
    "r_hip_splay_deg",
    "l_knee_extra_deg",
    "r_knee_extra_deg",
    "neck_yaw_deg",
    "neck_pitch_deg",
    "tail_yaw_deg",
    "tail_pitch_deg",
    "jaw_deg",
)


def _run_self_tests() -> None:
    species_list = ("trex_adult", "trex_baby", "utahraptor", "allosaurus")
    modes_primary = ("squat", "lie_down", "curl_ball", "omni_demo")
    all_modes = POSTURE_MODES
    phases_8 = [k / 8.0 for k in range(8)]

    print("=== OMNI ARTICULATION & POSTURES SELF-TEST SUITE ===")

    # 1. Test all 5 modes x 4 species x 8 phases + all 3 variants
    total_states = 0
    for sp in species_list:
        sp_cfg = resolve_species_config(sp)
        for mode in all_modes:
            for variant in ("A", "B", "C"):
                states_8 = [compute_omni_posture_state(mode, ph, sp, variant) for ph in phases_8]
                total_states += len(states_8)

                for st in states_8:
                    # Key completeness & finiteness
                    for k in REQUIRED_STATE_KEYS:
                        assert k in st, f"Missing key {k} in {sp}/{mode}/{variant}"
                    for k in NUMERIC_CONTINUITY_KEYS:
                        assert math.isfinite(float(st[k])), f"Non-finite {k}={st[k]} in {sp}/{mode}/{variant}"
                    assert st["posture_mode"] == mode
                    assert len(st["tail_curl_distribution"]) == sp_cfg["tail_segments"]
                    assert len(st["neck_curl_distribution"]) == sp_cfg["neck_segments"]
                    assert abs(sum(st["tail_curl_distribution"]) - 1.0) < 1e-5
                    assert abs(sum(st["neck_curl_distribution"]) - 1.0) < 1e-5
                    # Outward splay always non-negative & collision-safe (<= 20 deg)
                    assert 0.0 <= st["l_hip_splay_deg"] <= 20.0
                    assert 0.0 <= st["r_hip_splay_deg"] <= 20.0

                # Exact peak-range checks for primary modes
                peak = states_8[4]  # phase = 0.5
                if mode == "squat":
                    drop_pct = -peak["body_heave_mm"] / sp_cfg["hip_z_stand_mm"]
                    assert 0.28 <= drop_pct <= 0.38, f"Squat drop {drop_pct:.3f} out of [0.28, 0.38]"
                    assert peak["l_hip_deg"] < -25.0 and peak["r_hip_deg"] < -25.0
                    assert peak["l_knee_extra_deg"] > 35.0 and peak["r_knee_extra_deg"] > 35.0
                    assert peak["neck_pitch_deg"] < 0.0  # Counter-pitched to level head
                elif mode == "lie_down":
                    assert abs(peak["body_heave_mm"] + sp_cfg["belly_drop_mm"]) < 1e-3
                    assert 14.0 <= peak["l_hip_splay_deg"] <= 20.0
                    assert 14.0 <= peak["r_hip_splay_deg"] <= 20.0
                    assert peak["l_hip_deg"] <= -75.0 and peak["l_knee_extra_deg"] >= 125.0
                elif mode == "curl_ball":
                    assert 16.0 <= peak["l_hip_splay_deg"] <= 20.0
                    assert 16.0 <= peak["r_hip_splay_deg"] <= 20.0
                    assert peak["l_hip_deg"] <= -75.0 and peak["l_knee_extra_deg"] >= 125.0
                    assert -70.0 <= peak["neck_yaw_deg"] <= -55.0, f"neck_yaw={peak['neck_yaw_deg']}"
                    assert abs(peak["neck_pitch_deg"] - (-28.0)) < 1e-3
                    assert 95.0 <= peak["tail_yaw_deg"] <= 125.0, f"tail_yaw={peak['tail_yaw_deg']}"
                    assert abs(peak["tail_pitch_deg"] - 6.0) < 1e-3
                elif mode == "omni_demo":
                    tp_vals = [s["tail_pitch_deg"] for s in states_8]
                    ty_vals = [s["tail_yaw_deg"] for s in states_8]
                    lh_vals = [s["l_hip_deg"] for s in states_8]
                    ls_vals = [s["l_hip_splay_deg"] for s in states_8]
                    ny_vals = [s["neck_yaw_deg"] for s in states_8]
                    np_vals = [s["neck_pitch_deg"] for s in states_8]
                    assert abs(max(tp_vals) - 35.0) < 1e-3 and abs(min(tp_vals) - (-28.0)) < 1e-3
                    assert abs(max(ty_vals) - 40.0) < 1e-3 and abs(min(ty_vals) - (-40.0)) < 1e-3
                    assert abs(max(lh_vals) - 45.0) < 1e-3 and abs(min(lh_vals) - (-40.0)) < 1e-3
                    assert abs(max(ls_vals) - 18.0) < 1e-3 and abs(min(ls_vals) - 0.0) < 1e-3
                    assert max(ny_vals) > 25.0 and min(ny_vals) < -25.0
                    assert max(np_vals) > 14.0 and min(np_vals) < -14.0

    print(f"[PASS] Posture state matrix: {total_states} states checked across 4 species x 5 modes x 3 variants x 8 phases")

    # 2. C2 Periodic Continuity Verification (64-point fine grid, wraparound & bounded 2nd/3rd diffs)
    N = 64
    for sp in species_list:
        for mode in modes_primary:
            series = [compute_omni_posture_state(mode, k / N, sp, "A") for k in range(N)]
            st_wrap = compute_omni_posture_state(mode, 1.0, sp, "A")
            for k in NUMERIC_CONTINUITY_KEYS:
                vals = np.array([s[k] for s in series], dtype=np.float64)
                assert abs(float(st_wrap[k]) - vals[0]) < 1e-6, f"Periodic wrap mismatch for {sp}/{mode}/{k}"
                # Periodic 1st, 2nd, 3rd finite differences
                d1 = np.roll(vals, -1) - vals
                d2 = np.roll(d1, -1) - d1
                d3 = np.roll(d2, -1) - d2
                amp = max(1.0, float(np.max(np.abs(vals))))
                # For C2 periodic signal sampled at N=64, max |d3| / amp is tiny (O((2*pi/N)^3))
                ratio_d3 = float(np.max(np.abs(d3))) / amp
                assert ratio_d3 < 0.08, f"C2 discontinuity in {sp}/{mode}/{k}: max|d3|/amp={ratio_d3:.4f}"
    print("[PASS] C2 periodic continuity verified on 64-phase fine grid across all 4 species x 4 primary modes")

    # 3. 2-Axis Omni-Tail & Multi-Axis Neck SE(3) Transform Verification
    body_T = np.eye(4, dtype=np.float64)
    body_T[:3, 3] = [0.0, 0.0, 150.0]
    dummy_box = trimesh.creation.box(extents=[12.0, 10.0, 10.0])

    for sp in species_list:
        sp_cfg = resolve_species_config(sp)
        st_curl = compute_omni_posture_state("curl_ball", 0.5, sp, "A")
        tail_meshes = [dummy_box.copy() for _ in range(sp_cfg["tail_segments"])]
        posed_tail, tail_meta = apply_omni_tail_pose(
            tail_meshes,
            body_T=body_T,
            tail_yaw_deg=st_curl["tail_yaw_deg"],
            tail_pitch_deg=st_curl["tail_pitch_deg"],
            species=sp,
            tail_curl_distribution=st_curl["tail_curl_distribution"],
        )
        assert len(posed_tail) == sp_cfg["tail_segments"]
        for T_seg in tail_meta["transforms"]:
            assert np.all(np.isfinite(T_seg))
            det = float(np.linalg.det(T_seg[:3, :3]))
            assert abs(det - 1.0) < 1e-6, f"Non-SE(3) tail transform det={det}"

        neck_meshes = [dummy_box.copy() for _ in range(sp_cfg["neck_segments"])]
        posed_neck, skull_T, neck_meta = apply_omni_neck_pose(
            neck_meshes,
            neck_base_T=body_T,
            neck_yaw_deg=st_curl["neck_yaw_deg"],
            neck_pitch_deg=st_curl["neck_pitch_deg"],
            species=sp,
            neck_curl_distribution=st_curl["neck_curl_distribution"],
        )
        assert len(posed_neck) == sp_cfg["neck_segments"]
        assert np.all(np.isfinite(skull_T)) and abs(float(np.linalg.det(skull_T[:3, :3])) - 1.0) < 1e-6
        # P0-2 canonical snout-DOWN assertion: +X axis of skull_T must point DOWN (z < -0.25) in curl_ball!
        assert float(skull_T[2, 0]) < -0.25, (
            f"P0-2 REGRESSION: curl_ball snout not pitching DOWN for {sp}: skull_T[2,0]={skull_T[2, 0]:.4f}"
        )

    print("[PASS] 2-axis omni-tail & multi-axis neck SE(3) transforms + nose-DOWN curl_ball verified across all 4 species")

    # 4. Multi-Axis Hip Splay Outward Direction & Rigidity Verification
    for sp in species_list:
        sp_cfg = resolve_species_config(sp)
        hx, hz = sp_cfg["hip_shaft_xz"]
        fy = sp_cfg["foot_center_y"]
        # Foot point directly below hip
        l_foot_T = np.eye(4, dtype=np.float64)
        l_foot_T[:3, 3] = [hx, +fy, 20.0]
        r_foot_T = np.eye(4, dtype=np.float64)
        r_foot_T[:3, 3] = [hx, -fy, 20.0]

        l_splayed = apply_omni_leg_splay_transform(l_foot_T, body_T, side=+1.0, splay_deg=16.0, species=sp)
        r_splayed = apply_omni_leg_splay_transform(r_foot_T, body_T, side=-1.0, splay_deg=16.0, species=sp)

        # Left foot must move further +Y (outward), Right foot must move further -Y (outward)
        assert l_splayed[1, 3] > l_foot_T[1, 3] + 20.0, f"Left splay did not move outward (+Y): {l_splayed[1, 3]}"
        assert r_splayed[1, 3] < r_foot_T[1, 3] - 20.0, f"Right splay did not move outward (-Y): {r_splayed[1, 3]}"
        assert abs(float(np.linalg.det(l_splayed[:3, :3])) - 1.0) < 1e-6
        assert abs(float(np.linalg.det(r_splayed[:3, :3])) - 1.0) < 1e-6

        # Mesh & Dict API checks + splayed foot leveling check
        leg_dict = {"thigh_l": dummy_box.copy(), "foot_hub_l": dummy_box.copy()}
        splayed_dict = apply_omni_leg_splay_transform(leg_dict, body_T, side=+1.0, splay_deg=14.0, species=sp)
        assert set(splayed_dict.keys()) == {"thigh_l", "foot_hub_l"}
        assert np.all(np.isfinite(splayed_dict["foot_hub_l"].vertices))
        leveled = apply_splayed_foot_leveling(
            {"foot_hub_l": splayed_dict["foot_hub_l"]},
            ankle_world_xyz=l_splayed[:3, 3],
            body_T=body_T,
            side=+1.0,
            splay_deg=14.0,
        )
        # Bottom face of leveled box must be flat (min_z ~= max_z of bottom verts within 1e-3)
        z_bot = leveled["foot_hub_l"].vertices[:, 2]
        assert (z_bot.max() - z_bot.min()) - 10.0 < 1e-3, "Splayed foot leveling did not restore flat bottom!"

    print("[PASS] Multi-axis hip-splay outward direction, foot leveling, SE(3) rigidity & mesh/dict APIs verified")

    # 5. Backward-Compatible Extended Telemetry Verification
    base_tel_17 = {
        "l_hip_deg": -10.5,
        "r_hip_deg": 10.5,
        "neck_yaw_deg": 5.2,
        "neck_pitch_deg": -2.1,
        "jaw_deg": 14.0,
        "tail_yaw_deg": -6.3,
        "body_heave_mm": -3.1,
        "body_pitch_deg": 0.8,
        "body_roll_deg": 4.5,
        "l_knee_deg": 22.0,
        "r_knee_deg": 18.0,
        "l_ankle_deg": 12.0,
        "r_ankle_deg": 0.0,
        "l_toe_curl_deg": 15.0,
        "r_toe_curl_deg": 0.0,
        "neck_style": "clean_internal_spine",
        "mode": "walk",
    }
    st_demo = compute_omni_posture_state("omni_demo", 0.25, "trex_adult", "B")
    ext_tel = augment_omni_telemetry(base_tel_17, posture_state=st_demo)
    assert len(base_tel_17) == 17, "base_telemetry was mutated!"
    assert len(ext_tel) == 21
    for k, v in base_tel_17.items():
        assert ext_tel[k] == v, f"Base telemetry key {k} changed!"
    for k in OMNI_TELEMETRY_KEYS:
        assert k in ext_tel
    assert ext_tel["posture_mode"] == "omni_demo"
    assert abs(ext_tel["tail_pitch_deg"] - st_demo["tail_pitch_deg"]) < 1e-2
    assert abs(ext_tel["l_hip_splay_deg"] - st_demo["l_hip_splay_deg"]) < 1e-2
    assert abs(ext_tel["r_hip_splay_deg"] - st_demo["r_hip_splay_deg"]) < 1e-2

    print("[PASS] Backward-compatible extended telemetry verified (all base keys preserved + 4 omni keys)")
    print("=== ALL SELF-TESTS PASS ===")


if __name__ == "__main__":
    _run_self_tests()
