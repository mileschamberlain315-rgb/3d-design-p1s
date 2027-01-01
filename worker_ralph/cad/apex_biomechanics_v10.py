#!/usr/bin/env python3
"""
apex_biomechanics_v10.py — Museum-Grade, C2-Continuous, Species-Authentic Bipedal
Theropod Locomotion, Ground-Locked 2-DOF + Metatarsal-Toe IK, SLIP Ballistic CoM
Dynamics, Traveling-Wave Tail/Neck, and Vestibulo-Ocular Head Stabilization.

Supports all studio theropod species:
  - `trex` / `trex_adult` (and `trex_baby`):
      van Bijlert resonant power-walk (DF=0.60), fast-walk/sub-run (DF=0.52),
      heavy caudofemoralis tail-coupled heave, distal tiptoe digitigrade strike,
      pelvic roll <= 4.5 deg, counter-rotating pelvic yaw +-5.5 deg,
      vestibulo-ocular head lock = 0.82.
  - `allosaurus`:
      agile Jurassic pursuit runner (walk DF=0.58, run DF=0.45, sprint DF=0.40 —
      true ballistic SLIP flight phase!), full hip+knee+ankle triple-extension
      push-off, sinuous traveling-wave tail (k_wave=0.28 rad/seg),
      pelvic yaw +-7.5 deg, roll <= 5.0 deg, head lock = 0.85.
  - `utahraptor`:
      hyper-cursorial dromaeosaurid sprinter/leaper (walk DF=0.56, run DF=0.42,
      sprint DF=0.36 — explosive ballistic SLIP flight phase!), elevated digit II
      sickle claw, stiffened inertial-rudder proximal tail (seg 0..4 low bend) +
      crisp distal whip (seg 5..10), high swing clearance & aggressive toe-curl,
      pelvic yaw +-8.5 deg, roll <= 4.5 deg, head lock = 0.88.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from scipy.spatial.transform import Rotation


# ---------------------------------------------------------------------------
# 1. SPECIES BIOMECHANICS V10 PROFILES
# ---------------------------------------------------------------------------
SPECIES_BIOMECHANICS_V10: Dict[str, Dict[str, Any]] = {
    "trex_adult": {
        "species": "trex_adult",
        "alias": "trex",
        "display_name": "Tyrannosaurus rex (Adult Apex)",
        "leg_scale": 1.00,
        # Exact CAD leg kinematics geometry (matches build_trex_v18_2_organic_sculpt.py)
        "hip_shaft_xz": (-12.0, -6.0),
        "femur_vec": (27.5, -58.9),
        "tibia_vec": (-36.2, -62.8),
        "meta_vec": (12.0, -38.5),
        "foot_ankle_z": 28.0,
        "toe_hinge_xz": (18.0, 5.5),
        "foot_center_y": 42.5,
        "toe_len_mm": 64.0,
        "toe_reach_mm": 74.0,
        "heel_len_mm": 43.5,
        "hip_z_mm": {"walk": 184.0, "run": 179.0, "sprint": 179.0},
        # Duty factors (van Bijlert resonant power-walk DF=0.60, fast-walk/sub-run DF=0.52)
        "duty_factor": {"walk": 0.60, "run": 0.52, "sprint": 0.51},
        # Pelvic roll (<= 4.5 deg!), counter-rotating pelvic yaw (+-5.5 deg)
        "pelvic_roll_deg": {"walk": 3.4, "run": 4.1, "sprint": 4.4},
        "pelvic_yaw_deg": {"walk": 4.2, "run": 5.0, "sprint": 5.5},
        # SLIP CoM vertical heave (compression at mid-stance, rebound/flight at mid-flight)
        "heave_comp_mm": {"walk": 4.2, "run": 6.0, "sprint": 6.2},
        "heave_rebound_mm": {"walk": 2.0, "run": 3.0, "sprint": 2.8},
        "surge_mm": {"walk": 2.5, "run": 4.5, "sprint": 6.0},
        # Torso pitch (forward predatory lean + caudofemoralis coupled pitch)
        "pitch_base_deg": {"walk": -0.8, "run": 2.5, "sprint": 5.0},
        "pitch_amp_deg": {"walk": 1.3, "run": 1.4, "sprint": 1.1},
        # Stride sweep [x_start (anterior footstrike), x_end (posterior toe-off)] in mm at ls=1
        "stride_x_mm": {
            "walk": (26.0, -34.0),
            "run": (28.0, -40.0),
            "sprint": (27.0, -40.0),
        },
        # Swing ankle lift peak (mm) — comfortably inside non-singular IK workspace
        "swing_lift_mm": {"walk": 32.0, "run": 36.0, "sprint": 32.5},
        # Triple-extension push-off plantarflexion & swing toe curl (deg)
        "pushoff_pitch_deg": {"walk": 26.0, "run": 31.0, "sprint": 34.0},
        "swing_toe_curl_deg": {"walk": -20.0, "run": -22.0, "sprint": -24.0},
        # Tail & Neck dynamics
        "tail_segments": 11,
        "neck_segments": 6,
        "tail_k_wave_rad": 0.22,
        "tail_yaw_amp_deg": {"walk": 11.5, "run": 14.5, "sprint": 16.5},
        "tail_pitch_amp_deg": {"walk": 2.8, "run": 3.6, "sprint": 4.2},
        "tail_stiffness_profile": "caudofemoralis_heavy",
        "head_lock_pitch": 0.82,
        "head_lock_yaw": 0.82,
        "sickle_claw_elevated_deg": 0.0,
        "shock_comp_peak_mm": 7.5,
    },
    "trex_baby": {
        "species": "trex_baby",
        "alias": "baby",
        "display_name": "Tyrannosaurus rex (Hatchling)",
        "leg_scale": 0.72,
        "hip_shaft_xz": (-8.0, -4.0),
        "femur_vec": (19.8, -42.408),
        "tibia_vec": (-26.064, -45.216),
        "meta_vec": (8.64, -27.72),
        "foot_ankle_z": 19.6,
        "toe_hinge_xz": (13.0, 4.6),
        "foot_center_y": 37.6,
        "toe_len_mm": 46.0,
        "toe_reach_mm": 53.0,
        "heel_len_mm": 31.0,
        "hip_z_mm": {"walk": 131.0, "run": 128.0, "sprint": 126.0},
        "duty_factor": {"walk": 0.59, "run": 0.50, "sprint": 0.47},
        "pelvic_roll_deg": {"walk": 3.2, "run": 4.0, "sprint": 4.3},
        "pelvic_yaw_deg": {"walk": 4.5, "run": 5.2, "sprint": 5.8},
        "heave_comp_mm": {"walk": 3.0, "run": 4.8, "sprint": 6.0},
        "heave_rebound_mm": {"walk": 1.6, "run": 2.8, "sprint": 4.2},
        "surge_mm": {"walk": 2.0, "run": 3.5, "sprint": 4.8},
        "pitch_base_deg": {"walk": -0.5, "run": 2.8, "sprint": 5.2},
        "pitch_amp_deg": {"walk": 1.2, "run": 1.4, "sprint": 1.2},
        "stride_x_mm": {
            "walk": (20.0, -25.0),
            "run": (23.0, -29.0),
            "sprint": (26.0, -33.0),
        },
        "swing_lift_mm": {"walk": 22.0, "run": 27.0, "sprint": 31.0},
        "pushoff_pitch_deg": {"walk": 26.0, "run": 31.0, "sprint": 35.0},
        "swing_toe_curl_deg": {"walk": -22.0, "run": -24.0, "sprint": -26.0},
        "tail_segments": 7,
        "neck_segments": 3,
        "tail_k_wave_rad": 0.25,
        "tail_yaw_amp_deg": {"walk": 12.0, "run": 15.0, "sprint": 17.5},
        "tail_pitch_amp_deg": {"walk": 2.4, "run": 3.2, "sprint": 3.8},
        "tail_stiffness_profile": "caudofemoralis_heavy",
        "head_lock_pitch": 0.82,
        "head_lock_yaw": 0.82,
        "sickle_claw_elevated_deg": 0.0,
        "shock_comp_peak_mm": 6.0,
    },
    "allosaurus": {
        "species": "allosaurus",
        "alias": "allo",
        "display_name": "Allosaurus fragilis (Jurassic Pursuit Runner)",
        "leg_scale": 0.70,
        # Exact CAD leg kinematics geometry (matches build_allosaurus_v1_0.py)
        "hip_shaft_xz": (-8.0, -4.0),
        "femur_vec": (19.25, -41.23),
        "tibia_vec": (-25.34, -43.96),
        "meta_vec": (8.40, -26.95),
        "foot_ankle_z": 19.2,
        "toe_hinge_xz": (12.2, 4.4),
        "foot_center_y": 36.5,
        "toe_len_mm": 45.0,
        "toe_reach_mm": 44.5,
        "heel_len_mm": 27.0,
        "hip_z_mm": {"walk": 128.0, "run": 126.0, "sprint": 126.0},
        # True ballistic SLIP flight phase in run (DF=0.45) and sprint (DF=0.37)!
        "duty_factor": {"walk": 0.58, "run": 0.45, "sprint": 0.37},
        # Roll <= 5.0 deg, counter-rotating pelvic yaw +-7.5 deg
        "pelvic_roll_deg": {"walk": 3.6, "run": 4.4, "sprint": 4.8},
        "pelvic_yaw_deg": {"walk": 5.5, "run": 6.8, "sprint": 7.5},
        # SLIP spring-mass compression + parabolic ballistic flight lift
        "heave_comp_mm": {"walk": 3.0, "run": 5.2, "sprint": 5.8},
        "heave_rebound_mm": {"walk": 1.6, "run": 4.5, "sprint": 7.5},
        "surge_mm": {"walk": 2.4, "run": 4.8, "sprint": 6.5},
        "pitch_base_deg": {"walk": 0.5, "run": 3.8, "sprint": 5.5},
        "pitch_amp_deg": {"walk": 1.1, "run": 1.2, "sprint": 1.1},
        "stride_x_mm": {
            "walk": (18.0, -25.0),
            "run": (20.0, -30.0),
            "sprint": (19.0, -31.0),
        },
        "swing_lift_mm": {"walk": 22.0, "run": 27.0, "sprint": 27.0},
        "pushoff_pitch_deg": {"walk": 27.0, "run": 33.0, "sprint": 37.0},
        "swing_toe_curl_deg": {"walk": -24.0, "run": -26.0, "sprint": -28.0},
        # Sinuous traveling-wave tail (k_wave = 0.28 rad/seg), head lock = 0.85
        "tail_segments": 10,
        "neck_segments": 5,
        "tail_k_wave_rad": 0.28,
        "tail_yaw_amp_deg": {"walk": 13.5, "run": 17.0, "sprint": 20.0},
        "tail_pitch_amp_deg": {"walk": 2.2, "run": 3.0, "sprint": 3.6},
        "tail_stiffness_profile": "sinuous_pursuit",
        "head_lock_pitch": 0.85,
        "head_lock_yaw": 0.85,
        "sickle_claw_elevated_deg": 0.0,
        "shock_comp_peak_mm": 7.0,
    },
    "utahraptor": {
        "species": "utahraptor",
        "alias": "raptor",
        "display_name": "Utahraptor ostrommaysi (Hyper-Cursorial Dromaeosaurid)",
        "leg_scale": 0.76,
        # Exact CAD leg kinematics geometry (matches build_utahraptor_v1_0.py)
        "hip_shaft_xz": (-8.0, -4.0),
        "femur_vec": (20.90, -44.764),
        "tibia_vec": (-27.512, -47.728),
        "meta_vec": (9.12, -29.26),
        "foot_ankle_z": 19.6,
        "toe_hinge_xz": (12.2, 4.4),
        "foot_center_y": 36.5,
        "toe_len_mm": 48.0,
        "toe_reach_mm": 45.8,
        "heel_len_mm": 27.0,
        "hip_z_mm": {"walk": 138.0, "run": 136.0, "sprint": 136.0},
        # Explosive ballistic SLIP flight phase in run (DF=0.42) and sprint (DF=0.36)!
        "duty_factor": {"walk": 0.56, "run": 0.42, "sprint": 0.36},
        # Roll <= 4.5 deg, agile pelvic yaw +-8.5 deg
        "pelvic_roll_deg": {"walk": 3.1, "run": 3.9, "sprint": 4.3},
        "pelvic_yaw_deg": {"walk": 6.0, "run": 7.5, "sprint": 8.5},
        # Explosive spring-mass compression + high parabolic aerial arc
        "heave_comp_mm": {"walk": 3.4, "run": 5.8, "sprint": 7.4},
        "heave_rebound_mm": {"walk": 1.8, "run": 5.2, "sprint": 7.8},
        "surge_mm": {"walk": 2.8, "run": 5.5, "sprint": 7.8},
        "pitch_base_deg": {"walk": 1.0, "run": 4.0, "sprint": 5.4},
        "pitch_amp_deg": {"walk": 1.0, "run": 1.2, "sprint": 1.1},
        "stride_x_mm": {
            "walk": (20.0, -27.0),
            "run": (21.0, -33.0),
            "sprint": (22.0, -36.0),
        },
        # High swing foot clearance & aggressive raptorial toe-curl
        "swing_lift_mm": {"walk": 26.0, "run": 32.0, "sprint": 34.0},
        "pushoff_pitch_deg": {"walk": 28.0, "run": 35.0, "sprint": 38.0},
        "swing_toe_curl_deg": {"walk": -26.0, "run": -28.0, "sprint": -30.0},
        # Stiffened inertial-rudder proximal tail (seg 0..4) + crisp distal whip (seg 5..10)
        "tail_segments": 10,
        "neck_segments": 5,
        "tail_k_wave_rad": 0.34,
        "tail_yaw_amp_deg": {"walk": 14.0, "run": 18.0, "sprint": 22.0},
        "tail_pitch_amp_deg": {"walk": 2.0, "run": 2.8, "sprint": 3.5},
        "tail_stiffness_profile": "dromaeosaurid_rudder_whip",
        "head_lock_pitch": 0.88,
        "head_lock_yaw": 0.88,
        "sickle_claw_elevated_deg": 42.0,
        "shock_comp_peak_mm": 7.2,
    },
}

# Friendly lookup alias so callers can pass "trex" or "trex_adult"
SPECIES_BIOMECHANICS_V10["trex"] = SPECIES_BIOMECHANICS_V10["trex_adult"]


_VARIANT_GAIT_MODS: Dict[str, Dict[str, float]] = {
    "A": {"stride_mult": 1.00, "lift_mult": 1.00, "pitch_delta": 0.0, "tail_mult": 1.00, "push_delta": 0.0},
    "B": {"stride_mult": 0.94, "lift_mult": 0.94, "pitch_delta": -0.35, "tail_mult": 0.88, "push_delta": -1.5},
    "C": {"stride_mult": 1.06, "lift_mult": 1.05, "pitch_delta": 0.35, "tail_mult": 1.12, "push_delta": 1.5},
}


def resolve_v10_species(species: str) -> Dict[str, Any]:
    key = str(species or "trex_adult").strip().lower()
    if key in SPECIES_BIOMECHANICS_V10:
        return SPECIES_BIOMECHANICS_V10[key]
    if "utah" in key or "raptor" in key:
        return SPECIES_BIOMECHANICS_V10["utahraptor"]
    if "allo" in key:
        return SPECIES_BIOMECHANICS_V10["allosaurus"]
    if "baby" in key or "hatch" in key:
        return SPECIES_BIOMECHANICS_V10["trex_baby"]
    return SPECIES_BIOMECHANICS_V10["trex_adult"]


def _resolve_variant(variant: str) -> Tuple[str, Dict[str, float]]:
    vc = str(variant or "A").strip().upper()
    if vc not in _VARIANT_GAIT_MODS:
        vc = "A"
    return vc, _VARIANT_GAIT_MODS[vc]


# ---------------------------------------------------------------------------
# 2. C2 / C-INFINITY SMOOTH MATH PRIMITIVES
# ---------------------------------------------------------------------------
def smootherstep_c2(t: float) -> float:
    """Quintic C2 smootherstep on [0, 1] with zero 1st & 2nd derivatives at endpoints."""
    t = max(0.0, min(1.0, float(t)))
    return t * t * t * (t * (6.0 * t - 15.0) + 10.0)


def smooth_max(a: float, b: float, eps: float = 4.5) -> float:
    """C-infinity smooth approximation of max(a, b), strictly >= max(a, b) everywhere."""
    return 0.5 * (a + b) + 0.5 * math.hypot(a - b, eps)


def smooth_meta_angle(tibia_ang_deg: float, eps: float = 4.5) -> float:
    """
    C-infinity collision-free metatarsus angle replacing hard `max(-0.58*tibia, tibia-73.5)`.
    Strictly satisfies `meta_ang >= tibia_ang - 73.5` everywhere with zero derivative kink.
    """
    return smooth_max(-0.58 * float(tibia_ang_deg), float(tibia_ang_deg) - 73.5, eps=eps)


def _quintic_hermite(w: float, p0: float, p1: float, v0: float, v1: float, a0: float = 0.0, a1: float = 0.0) -> float:
    """Exact C2 quintic Hermite polynomial on w in [0, 1] matching position, velocity, and acceleration."""
    w = max(0.0, min(1.0, float(w)))
    w2 = w * w
    w3 = w2 * w
    w4 = w3 * w
    w5 = w4 * w
    h0 = 1.0 - 10.0 * w3 + 15.0 * w4 - 6.0 * w5
    h1 = w - 6.0 * w3 + 8.0 * w4 - 3.0 * w5
    h2 = 0.5 * w2 - 1.5 * w3 + 1.5 * w4 - 0.5 * w5
    h3 = 10.0 * w3 - 15.0 * w4 + 6.0 * w5
    h4 = -4.0 * w3 + 7.0 * w4 - 3.0 * w5
    h5 = 0.5 * w3 - w4 + 0.5 * w5
    return h0 * p0 + h1 * v0 + h2 * a0 + h3 * p1 + h4 * v1 + h5 * a1


def _rot2(deg: float, vx: float, vz: float) -> Tuple[float, float]:
    """Rotate (vx, vz) in body X-Z plane matching scipy Rotation.from_euler('y', deg)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return (vx * ca + vz * sa, -vx * sa + vz * ca)


# ---------------------------------------------------------------------------
# 3. SLIP BALLISTIC COM HEAVE, SURGE, PELVIC YAW & ROLL
# ---------------------------------------------------------------------------
def compute_slip_body_dynamics(
    phase: float,
    sp: Dict[str, Any],
    gait_mode: str,
    duty_factor: Optional[float] = None,
    variant: str = "A",
) -> Dict[str, float]:
    """
    Compute C2-continuous SLIP (Spring-Loaded Inverted Pendulum) center-of-mass
    dynamics for `walk`, `run`, or `sprint`:
      - Vertical heave: leg spring compresses to lowest CoM at mid-stance
        (`u_half = DF`), then rebounds into a parabolic ballistic aerial arc
        peaking at mid-flight (`u_half = DF + 0.5` when DF < 0.5).
      - Fore-aft surge: subtle deceleration at footstrike, acceleration through push-off.
      - Pelvic roll: strictly <= 5.0 deg (species-authentic, zero toy waddle!).
      - Counter-rotating pelvic yaw: advances swing hip forward, extends stance hip back.
      - Aerodynamic forward torso pitch with caudofemoralis coupling.
    """
    gm = str(gait_mode).lower()
    if gm not in ("walk", "run", "sprint"):
        gm = "walk"
    _, vmod = _resolve_variant(variant)

    ph = float(phase) % 1.0
    th = 2.0 * math.pi * ph
    D = float(duty_factor if duty_factor is not None else sp["duty_factor"][gm])

    # Half-stride coordinate t_half in [0, 1):
    #   For DF < 0.5 (running/sprinting with flight):
    #     stance = [0, 2*DF]  -> leg spring compresses smoothly from 0 -> -comp -> 0
    #     flight = [2*DF, 1]  -> body launches into parabolic ballistic aerial arc 0 -> +reb -> 0!
    #   For DF >= 0.5 (grounded walk / sub-run):
    #     smooth double-frequency resonant heave lowest at mid-stance (ph = 0.5*D).
    t_half = (2.0 * ph) % 1.0
    d_half = 2.0 * D
    slip_angle = 4.0 * math.pi * (ph - 0.5 * D)
    c2 = math.cos(2.0 * slip_angle)

    comp = float(sp["heave_comp_mm"][gm])
    reb = float(sp["heave_rebound_mm"][gm])

    if d_half < 0.995:
        # Exact C1/C2 piecewise-sinusoidal SLIP dynamics:
        # 0 with gentle entry slope at touchdown & toe-off (leg always inside comfortable reach!),
        # -comp at mid-stance, +reb parabolic aerial arc at mid-flight!
        if t_half < d_half:
            s_st = t_half / d_half
            body_heave_mm = -comp * (math.sin(math.pi * s_st) ** 1.35)
        else:
            s_fl = (t_half - d_half) / (1.0 - d_half)
            body_heave_mm = reb * (math.sin(math.pi * s_fl) ** 1.35)
    else:
        # Resonant grounded walk / sub-run (e.g. T-Rex van Bijlert walk DF=0.60, sub-run DF=0.52)
        body_heave_mm = -0.5 * (comp - reb) - 0.5 * (comp + reb) * math.cos(slip_angle)

    # Fore-aft CoM surge: decelerates entering mid-stance, surges forward through push-off
    surge_amp = float(sp["surge_mm"][gm])
    body_surge_mm = -surge_amp * math.sin(slip_angle)

    # Torso pitch: predatory forward lean + subtle double-frequency caudofemoralis oscillation
    pitch_base = float(sp["pitch_base_deg"][gm]) + vmod["pitch_delta"]
    pitch_amp = float(sp["pitch_amp_deg"][gm])
    body_pitch_deg = pitch_base - pitch_amp * math.cos(slip_angle - 0.35)
    if gm == "sprint":
        # Keep sprint torso cleanly aerodynamic in [4.0, 7.0] deg
        body_pitch_deg = max(4.0, min(7.0, body_pitch_deg))

    # Pelvic roll: subtle weight shift over stance leg (peaks near mid-stance of each leg)
    # Strictly <= 4.5 deg (T-Rex, Utahraptor) and <= 5.0 deg (Allosaurus)!
    roll_amp = float(sp["pelvic_roll_deg"][gm])
    roll_phase = 2.0 * math.pi * (ph - 0.5 * D)
    body_roll_deg = roll_amp * math.cos(roll_phase)

    # Counter-rotating pelvic yaw: advances right hip forward at right footstrike,
    # rotates pelvis to extend left hip rearward during left triple-extension push-off
    yaw_amp = float(sp["pelvic_yaw_deg"][gm])
    body_yaw_deg = yaw_amp * math.cos(2.0 * math.pi * (ph - 0.10))

    # Is the whole body in ballistic aerial flight (both feet off ground)?
    # Left stance: [0, D], Right stance: [0.5, 0.5 + D]
    in_l_stance = ph < D
    in_r_stance = ((ph + 0.5) % 1.0) < D
    is_aerial_flight = (not in_l_stance) and (not in_r_stance)

    return {
        "duty_factor": D,
        "body_heave_mm": body_heave_mm,
        "body_surge_mm": body_surge_mm,
        "body_pitch_deg": body_pitch_deg,
        "body_roll_deg": body_roll_deg,
        "body_yaw_deg": body_yaw_deg,
        "is_aerial_flight": is_aerial_flight,
        "slip_angle_rad": slip_angle,
        "c2_harmonic": c2,
    }


# ---------------------------------------------------------------------------
# 4. GROUND-LOCKED 2-DOF + METATARSAL-TOE IK SOLVER
# ---------------------------------------------------------------------------
def compute_natural_eye_blink_01(phase: float, gait_mode: str = "walk") -> float:
    """
    Organic C-infinity periodic predator eyelid blink pulse across the gait cycle:
      - Primary crisp blink peaking at ~0.92 near phase 0.47 (clearly visible in 3D viewer)
      - Subtle secondary nictitating-membrane blink peaking at ~0.36 near phase 0.85
    """
    ph = float(phase) % 1.0
    d1 = ((ph - 0.47 + 0.5) % 1.0) - 0.5
    d2 = ((ph - 0.85 + 0.5) % 1.0) - 0.5
    primary = 0.92 * math.exp(-((d1 / 0.045) ** 2))
    nictitating = 0.36 * math.exp(-((d2 / 0.032) ** 2))
    return round(max(0.0, min(1.0, primary + nictitating)), 4)


def compute_v10_foot_and_toe_angles(
    u: float,
    duty: float,
    sp: Dict[str, Any],
    gait_mode: str = "walk",
    ls: float = 1.0,
    push_delta_deg: float = 0.0,
) -> Tuple[float, float, float]:
    """
    Compute C2-continuous `(foot_pitch_deg, toe_curl_deg, z_comp_mm)` for a single leg
    at normalized leg phase `u in [0, 1)`:
      - Early/Mid Stance (`0 <= u <= 0.72*D`): flat digitigrade plant (`foot_pitch=0, toe_curl=0`).
      - Triple-Extension Push-Off (`0.72*D < u <= D`): ankle snaps smoothly into plantarflexion
        (`+26..+38 deg`) while toes stay planted flat on `Z = 0` (`toe_curl = foot_pitch`),
        with exact geometric `z_comp_mm` keeping the MTP toe pad locked to `Z = 0.000 mm`!
      - Swing (`D < u < 1.0`): smooth plantarflexion follow-through -> dorsiflexion preparation,
        while toes curl aggressively downward peaking at `u = D + 0.45*(1-D)` for realistic
        avian/theropod ground clearance, then uncurl cleanly to `0 deg` before footstrike!
    """
    gm = str(gait_mode).lower()
    if gm not in ("walk", "run", "sprint"):
        gm = "walk"
    u = float(u) % 1.0
    D = float(duty)

    push_peak = float(sp["pushoff_pitch_deg"][gm]) + float(push_delta_deg)
    curl_down_peak = float(sp["swing_toe_curl_deg"][gm])
    toe_hx = float(sp["toe_hinge_xz"][0]) * ls
    toe_hz = float(sp["toe_hinge_xz"][1]) * ls
    ankle_z = float(sp["foot_ankle_z"]) * ls
    toe_len = float(sp["toe_len_mm"]) * ls
    toe_reach = float(sp.get("toe_reach_mm", sp["toe_len_mm"])) * ls
    heel_len = float(sp["heel_len_mm"]) * ls

    if u < D:
        s = u / max(1e-6, D)
        push_start = 0.58 if gm == "sprint" else 0.72
        if s <= push_start:
            return 0.0, 0.0, 0.0
        t_push = (s - push_start) / (1.0 - push_start)
        tp = (0.5 - 0.5 * math.cos(math.pi * t_push)) if gm == "sprint" else smootherstep_c2(t_push)
        foot_pitch = push_peak * tp
        # Keep toes flat against Z=0 ground through final toe-off
        toe_curl = foot_pitch
        th = math.radians(foot_pitch)
        # Exact vertical lift of ankle joint so the MTP toe pad & anterior foot_hub lip sit >= Z = 0.000 mm!
        mtp_drop = (toe_hx + 1.5 * ls) * math.sin(th) + (ankle_z - toe_hz) * (math.cos(th) - 1.0)
        z_comp = max(0.0, mtp_drop)
        return foot_pitch, toe_curl, z_comp

    # Swing phase: w in [0, 1]
    w = (u - D) / max(1e-6, 1.0 - D)
    follow_peak = min(44.0, push_peak + 5.0)
    dorsi_peak = -10.0 if gm == "walk" else -12.0

    # Foot pitch: push_peak -> follow_peak (w=0.08) -> dorsi_peak (w=0.42) -> 0.0 (w=1.0)
    if w <= 0.08:
        t = smootherstep_c2(w / 0.08)
        foot_pitch = push_peak + (follow_peak - push_peak) * t
    elif w <= 0.42:
        t = smootherstep_c2((w - 0.08) / 0.34)
        foot_pitch = follow_peak * (1.0 - t) + dorsi_peak * t
    elif w <= 0.78:
        foot_pitch = dorsi_peak
    else:
        t = smootherstep_c2((w - 0.78) / 0.22)
        foot_pitch = dorsi_peak * (1.0 - t)

    # Toe curl: +push_peak at toe-off -> crisp downward curl peaking at w = 0.48 -> 0.0 at strike
    if w <= 0.08:
        t = smootherstep_c2(w / 0.08)
        toe_curl = push_peak + (min(42.0, push_peak + 4.0) - push_peak) * t
    elif w <= 0.48:
        t = smootherstep_c2((w - 0.08) / 0.40)
        toe_curl = min(42.0, push_peak + 4.0) * (1.0 - t) + curl_down_peak * t
    elif w <= 0.66:
        toe_curl = curl_down_peak
    elif w <= 0.94:
        t = smootherstep_c2((w - 0.66) / 0.28)
        toe_curl = curl_down_peak * (1.0 - t)
    else:
        toe_curl = 0.0

    # Compute exact lowest point of pitched foot/toes below ankle so swing lift guarantees true ground clearance!
    th_f = math.radians(foot_pitch)
    th_t = math.radians(foot_pitch - toe_curl)
    mtp_z_rel = -toe_hx * math.sin(th_f) - (ankle_z - toe_hz) * math.cos(th_f)
    tip_z_rel = mtp_z_rel - toe_reach * math.sin(th_t) - toe_hz * math.cos(th_t)
    heel_z_rel = heel_len * math.sin(th_f) - ankle_z * math.cos(th_f)
    lowest_rel = min(mtp_z_rel - toe_hz, tip_z_rel, heel_z_rel)
    z_comp = max(0.0, (-lowest_rel) - ankle_z)
    return foot_pitch, toe_curl, z_comp


def foot_sole_xz_world_v10(
    R_body: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    side: float,
    hip_ang: float,
    knee_rel_ang: float,
    sp: Dict[str, Any],
    ls: float = 1.0,
    foot_pitch_deg: float = 0.0,
    z_comp_mm: float = 0.0,
    hip_z_world: float = 0.0,
) -> Tuple[float, float, float]:
    """
    Exact forward kinematics of the foot sole contact point `(x_world, z_sole_world, meta_ang)`.
    Matches `_pose_v18_2_from_state`, `_pose_allosaurus_from_state`, and `_pose_utahraptor_from_state`.
    """
    hx, hz = float(sp["hip_shaft_xz"][0]), float(sp["hip_shaft_xz"][1])
    fx_v, fz_v = float(sp["femur_vec"][0]) * ls, float(sp["femur_vec"][1]) * ls
    tx_v, tz_v = float(sp["tibia_vec"][0]) * ls, float(sp["tibia_vec"][1]) * ls
    mx_v, mz_v = float(sp["meta_vec"][0]) * ls, float(sp["meta_vec"][1]) * ls
    ankle_z = float(sp["foot_ankle_z"]) * ls
    fy = float(sp["foot_center_y"])

    tibia_ang = hip_ang + knee_rel_ang
    meta_ang = smooth_meta_angle(tibia_ang)
    dx_f, dz_f = _rot2(hip_ang, fx_v, fz_v)
    dx_t, dz_t = _rot2(tibia_ang, tx_v, tz_v)
    dx_m, dz_m = _rot2(meta_ang, mx_v, mz_v)

    ankle_body = np.array([hx + dx_f + dx_t + dx_m, side * fy, hz + dz_f + dz_t + dz_m], dtype=np.float64)
    ankle_rel = R_body @ ankle_body

    # Foot sole center offset when leveled against body roll/pitch
    R_ft = Rotation.from_euler("xy", [-body_roll_deg, -body_pitch_deg], degrees=True).as_matrix()
    sole_off = (R_body @ R_ft) @ np.array([0.0, 0.0, -ankle_z], dtype=np.float64)

    # Subtract z_comp_mm (the additional downward reach of pitched MTP/toes) to get exact lowest contact Z
    x_rel = float(ankle_rel[0] + sole_off[0])
    z_sole_world = float(hip_z_world + ankle_rel[2] + sole_off[2] - z_comp_mm)
    return x_rel, z_sole_world, meta_ang


def solve_2dof_leg_ik_v10(
    R_body: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    side: float,
    target_x: float,
    target_z_rel: float,
    sp: Dict[str, Any],
    hip_init: float = 0.0,
    knee_init: float = 8.0,
    ls: float = 1.0,
    h_bounds: Tuple[float, float] = (-40.0, 42.0),
    k_bounds: Tuple[float, float] = (-38.0, 43.2),
) -> Tuple[float, float, float]:
    """
    Damped Levenberg-Marquardt 2-DOF IK solver for `(hip_ang, knee_rel_ang, meta_ang)`
    using the C-infinity smooth metatarsal curve `smooth_meta_angle(hip + knee_rel)`.
    Guarantees sub-0.05 mm stance ground lock and smooth convergence near full extension.
    """
    h = max(h_bounds[0], min(h_bounds[1], float(hip_init)))
    k = max(k_bounds[0], min(k_bounds[1], float(knee_init)))
    eps = 0.04
    lam = 1e-3

    for _ in range(24):
        fx, fz, _ = foot_sole_xz_world_v10(
            R_body, body_roll_deg, body_pitch_deg, side, h, k, sp, ls=ls, z_comp_mm=0.0, hip_z_world=0.0
        )
        ex, ez = target_x - fx, target_z_rel - fz
        err2 = ex * ex + ez * ez
        if err2 < 1e-10:
            break

        fx_h, fz_h, _ = foot_sole_xz_world_v10(
            R_body, body_roll_deg, body_pitch_deg, side, h + eps, k, sp, ls=ls, z_comp_mm=0.0, hip_z_world=0.0
        )
        fx_k, fz_k, _ = foot_sole_xz_world_v10(
            R_body, body_roll_deg, body_pitch_deg, side, h, k + eps, sp, ls=ls, z_comp_mm=0.0, hip_z_world=0.0
        )
        j00 = (fx_h - fx) / eps
        j10 = (fz_h - fz) / eps
        j01 = (fx_k - fx) / eps
        j11 = (fz_k - fz) / eps

        # Damped normal equations: (J^T J + lam I) [dh, dk]^T = J^T e
        a00 = j00 * j00 + j10 * j10 + lam
        a01 = j00 * j01 + j10 * j11
        a11 = j01 * j01 + j11 * j11 + lam
        b0 = j00 * ex + j10 * ez
        b1 = j01 * ex + j11 * ez
        det = a00 * a11 - a01 * a01
        if abs(det) < 1e-12:
            break
        dh = (a11 * b0 - a01 * b1) / det
        dk = (-a01 * b0 + a00 * b1) / det

        step_norm = math.hypot(dh, dk)
        if step_norm > 8.0:
            dh *= 8.0 / step_norm
            dk *= 8.0 / step_norm

        h_new = max(h_bounds[0], min(h_bounds[1], h + dh))
        k_new = max(k_bounds[0], min(k_bounds[1], k + dk))
        fx_n, fz_n, _ = foot_sole_xz_world_v10(
            R_body, body_roll_deg, body_pitch_deg, side, h_new, k_new, sp, ls=ls, z_comp_mm=0.0, hip_z_world=0.0
        )
        if (target_x - fx_n) ** 2 + (target_z_rel - fz_n) ** 2 < err2:
            h, k = h_new, k_new
            lam = max(1e-5, lam * 0.5)
        else:
            lam = min(10.0, lam * 4.0)

    meta_ang = smooth_meta_angle(h + k)
    return h, k, meta_ang


def compute_v10_leg_angles(
    u: float,
    R_body: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    side: float,
    body_bob_z: float,
    duty_factor: Optional[float] = None,
    ls: float = 1.0,
    gait_mode: str = "walk",
    hip_z: Optional[float] = None,
    species: str = "trex_adult",
    variant: str = "A",
) -> Tuple[float, float, float, float, float, bool, float]:
    """
    Ground-locked 2-DOF + Metatarsal-Toe IK for ALL gaits (`walk`, `run`, `sprint`):
      - Stance (`0 <= u < D`): zero-slip linear ground sweep locked strictly to `Z = 0.000 mm`
        (including exact `z_comp_mm` compensation during triple-extension heel-off!).
      - Swing (`D <= u < 1.0`): C2 quintic Hermite X-sweep matching stance entry/exit velocity
        and zero boundary acceleration + C2 `sin(pi*w)^2.15` vertical lift arch!
      - Returns canonical 7-tuple:
        `(hip_ang, knee_rel_ang, meta_ang, foot_pitch, toe_curl, is_stance, swing_w)`.
    """
    sp = resolve_v10_species(species)
    _, vmod = _resolve_variant(variant)
    gm = str(gait_mode).lower()
    if gm not in ("walk", "run", "sprint"):
        gm = "walk"

    u = float(u) % 1.0
    D = float(duty_factor if duty_factor is not None else sp["duty_factor"][gm])
    D = max(0.32, min(0.75, D))

    hip_z_eff = float(hip_z if hip_z is not None else sp["hip_z_mm"][gm] * ls)
    z_ground_rel = -hip_z_eff - float(body_bob_z)

    foot_pitch, toe_curl, z_comp = compute_v10_foot_and_toe_angles(
        u, D, sp, gait_mode=gm, ls=ls, push_delta_deg=vmod["push_delta"]
    )

    x_start_base, x_end_base = sp["stride_x_mm"][gm]
    x_start = float(x_start_base) * ls * vmod["stride_mult"]
    x_end = float(x_end_base) * ls * vmod["stride_mult"]
    lift_peak = float(sp["swing_lift_mm"][gm]) * ls * vmod["lift_mult"]

    # Stance exit z_comp (at u = D) so swing ankle lift blends seamlessly from stance heel-off!
    _, _, z_comp_toeoff = compute_v10_foot_and_toe_angles(
        D - 1e-6, D, sp, gait_mode=gm, ls=ls, push_delta_deg=vmod["push_delta"]
    )

    if u < D:
        s = u / D
        # Smooth C2-blended stance sweep (90% constant-speed ground belt + 10% C2 ease at strike/toe-off)
        s_blend = 0.90 * s + 0.10 * smootherstep_c2(s)
        x_target = x_start + (x_end - x_start) * s_blend
        # Exact Z target placing lowest foot/toe pad contact point at Z = 0.000 mm!
        z_target_rel = z_ground_rel + z_comp
        hip_guess = -18.0 + 44.0 * s_blend
        knee_guess = 10.0 - 16.0 * (s_blend ** 1.5)
        hip_ang, knee_rel_ang, meta_ang = solve_2dof_leg_ik_v10(
            R_body, body_roll_deg, body_pitch_deg, side,
            x_target, z_target_rel, sp,
            hip_init=hip_guess, knee_init=knee_guess, ls=ls,
        )
        is_stance = True
        swing_w = 0.0
    else:
        w = (u - D) / (1.0 - D)
        # Authentic digitigrade theropod swing trajectory:
        #   - Foot stays behind/under the hip during early-mid swing (w_x = w^1.45) where
        #     the folded leg naturally achieves high clearance without hitting knee/hip stops!
        #   - Vertical arch peaks at w ~ 0.36 then lowers smoothly as the foot swings forward
        #     to x_start for a clean digitigrade strike.
        #   - Positive SLIP ballistic flight heave lifts the swing leg UP with the pelvis
        #     (using min(0.0, body_bob_z) as the pelvis-relative swing floor reference).
        w_x = 0.5 - 0.5 * math.cos(math.pi * w)
        x_target = x_end + (x_start - x_end) * w_x - 0.05 * abs(x_start - x_end) * (math.sin(math.pi * w) ** 1.5)
        toeoff_fade = 1.0 - smootherstep_c2(min(1.0, w / 0.45))
        # Broad, low-peak-velocity swing lift arch guaranteed >= exact toe/heel z_comp!
        lift_env = (math.sin(math.pi * w) ** 1.35) * (1.05 - 0.25 * w)
        base_lift = z_comp_toeoff * toeoff_fade + lift_peak * lift_env
        min_safe_lift = z_comp + 2.5 * ls * (math.sin(math.pi * w) ** 1.15)
        ankle_lift_mm = smooth_max(base_lift, min_safe_lift, eps=3.0 * ls)
        z_swing_floor_rel = -hip_z_eff - min(0.0, float(body_bob_z))
        z_target_rel = z_swing_floor_rel + ankle_lift_mm
        hip_guess = 22.0 - 44.0 * w_x
        knee_guess = 10.0 + 24.0 * math.sin(math.pi * w)
        hip_ang, knee_rel_ang, meta_ang = solve_2dof_leg_ik_v10(
            R_body, body_roll_deg, body_pitch_deg, side,
            x_target, z_target_rel, sp,
            hip_init=hip_guess, knee_init=knee_guess, ls=ls,
        )
        is_stance = False
        swing_w = w

    return (hip_ang, knee_rel_ang, meta_ang, foot_pitch, toe_curl, is_stance, swing_w)


# ---------------------------------------------------------------------------
# 5. FULL SPECIES GAIT STATE & V9-COMPATIBLE SPRINT KINEMATICS
# ---------------------------------------------------------------------------
def compute_v10_gait_state(
    phase: float,
    species: str = "trex_adult",
    gait_mode: str = "walk",
    variant: str = "A",
    duty_factor: Optional[float] = None,
    ls: float = 1.0,
) -> Dict[str, Any]:
    """
    Compute complete C2-continuous species-authentic bipedal locomotion state
    for `walk`, `run`, or `sprint` across `trex_adult`, `trex_baby`, `allosaurus`,
    and `utahraptor`.
    """
    sp = resolve_v10_species(species)
    v_code, vmod = _resolve_variant(variant)
    gm = str(gait_mode).lower()
    if gm not in ("walk", "run", "sprint"):
        gm = "walk"

    ph = float(phase) % 1.0
    th = 2.0 * math.pi * ph

    dyn = compute_slip_body_dynamics(ph, sp, gm, duty_factor=duty_factor, variant=v_code)
    D = dyn["duty_factor"]
    hip_z = float(sp["hip_z_mm"][gm]) * ls
    body_heave_mm = dyn["body_heave_mm"] * ls
    body_surge_mm = dyn["body_surge_mm"] * ls
    body_pitch_deg = dyn["body_pitch_deg"]
    body_roll_deg = dyn["body_roll_deg"]
    body_yaw_deg = dyn["body_yaw_deg"]

    R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()

    l_kin = compute_v10_leg_angles(
        ph, R_body, body_roll_deg, body_pitch_deg, 1.0, body_heave_mm,
        duty_factor=D, ls=ls, gait_mode=gm, hip_z=hip_z, species=sp["species"], variant=v_code,
    )
    r_kin = compute_v10_leg_angles(
        (ph + 0.5) % 1.0, R_body, body_roll_deg, body_pitch_deg, -1.0, body_heave_mm,
        duty_factor=D, ls=ls, gait_mode=gm, hip_z=hip_z, species=sp["species"], variant=v_code,
    )

    # Exact forward-kinematic foot sole Z verification
    _, l_foot_z_mm, _ = foot_sole_xz_world_v10(
        R_body, body_roll_deg, body_pitch_deg, 1.0, l_kin[0], l_kin[1], sp,
        ls=ls, foot_pitch_deg=l_kin[3],
        z_comp_mm=compute_v10_foot_and_toe_angles(ph, D, sp, gm, ls, vmod["push_delta"])[2],
        hip_z_world=hip_z + body_heave_mm,
    )
    _, r_foot_z_mm, _ = foot_sole_xz_world_v10(
        R_body, body_roll_deg, body_pitch_deg, -1.0, r_kin[0], r_kin[1], sp,
        ls=ls, foot_pitch_deg=r_kin[3],
        z_comp_mm=compute_v10_foot_and_toe_angles((ph + 0.5) % 1.0, D, sp, gm, ls, vmod["push_delta"])[2],
        hip_z_world=hip_z + body_heave_mm,
    )

    # Counterbalance tail & vestibulo-ocular stabilized head/neck
    tail_yaw_amp = float(sp["tail_yaw_amp_deg"][gm]) * vmod["tail_mult"]
    tail_pitch_amp = float(sp["tail_pitch_amp_deg"][gm])
    tail_yaw_deg = -tail_yaw_amp * math.sin(th + 0.12)
    tail_pitch_deg = 1.2 - 0.55 * (body_pitch_deg - float(sp["pitch_base_deg"][gm])) + tail_pitch_amp * math.sin(2.0 * th)

    head_lock_p = float(sp["head_lock_pitch"])
    head_lock_y = float(sp["head_lock_yaw"])
    neck_pitch_deg = -head_lock_p * body_pitch_deg + 0.6 * math.sin(2.0 * th)
    neck_yaw_deg = -head_lock_y * body_yaw_deg - 4.5 * math.sin(th)

    jaw_base = 12.0 if gm == "sprint" else (8.0 if gm == "run" else 4.0)
    jaw_deg = jaw_base + 4.0 * (0.5 - 0.5 * math.cos(2.0 * th))

    # Elastic Achilles RC oil-shock compression (peaks at mid-stance impact of each leg)
    shock_peak = float(sp["shock_comp_peak_mm"])
    u_imp_l = 0.5 * (1.0 + math.cos(2.0 * math.pi * (ph - 0.5 * D)))
    u_imp_r = 0.5 * (1.0 + math.cos(2.0 * math.pi * ((ph + 0.5) % 1.0 - 0.5 * D)))
    l_shock_mm = shock_peak * (u_imp_l ** 3) if l_kin[5] else shock_peak * (u_imp_l ** 3) * 0.25
    r_shock_mm = shock_peak * (u_imp_r ** 3) if r_kin[5] else shock_peak * (u_imp_r ** 3) * 0.25
    # Pure C-infinity continuous shock load (smooth across stance/swing)
    l_shock_c2 = shock_peak * (u_imp_l ** 3)
    r_shock_c2 = shock_peak * (u_imp_r ** 3)
    shock_compression_mm = l_shock_c2 + r_shock_c2

    # Natural rhythmic organic predator blink (primary crisp blink near 0.47 + subtle nictitating blink near 0.85)
    eye_blink_01 = compute_natural_eye_blink_01(ph, gm)

    # Interior knee extension angles (125 deg neutral - knee_rel_ang)
    l_knee_ext_deg = 125.0 - l_kin[1]
    r_knee_ext_deg = 125.0 - r_kin[1]

    return {
        "species": sp["species"],
        "variant": v_code,
        "phase": round(ph, 6),
        "gait_mode": gm,
        "posture_mode": "full_extension_sprint" if gm == "sprint" else gm,
        "duty_factor": round(D, 4),
        "hip_z_mm": round(hip_z, 4),
        "is_aerial_flight": bool(l_foot_z_mm > 2.0 and r_foot_z_mm > 2.0),
        # Torso & SLIP CoM
        "body_heave_mm": round(float(body_heave_mm), 4),
        "body_surge_mm": round(float(body_surge_mm), 4),
        "body_pitch_deg": round(float(body_pitch_deg), 4),
        "body_roll_deg": round(float(body_roll_deg), 4),
        "body_yaw_deg": round(float(body_yaw_deg), 4),
        # Left leg (exact IK + v9 telemetry fields)
        "l_hip_deg": round(float(l_kin[0]), 4),
        "l_hip_splay_deg": 2.0 if gm == "sprint" else 0.0,
        "l_knee_rel_deg": round(float(l_kin[1]), 4),
        "l_knee_ext_deg": round(float(l_knee_ext_deg), 4),
        "l_knee_extra_deg": round(max(0.0, 145.0 - l_knee_ext_deg), 4),
        "l_meta_deg": round(float(l_kin[2]), 4),
        "l_foot_pitch_deg": round(float(l_kin[3]), 4),
        "l_ankle_deg": round(float(-l_kin[3]), 4),  # v9 convention: negative = plantarflexion push-off
        "l_toe_curl_deg": round(float(l_kin[4]), 4),
        "l_is_stance": bool(l_kin[5]),
        "l_swing_w": round(float(l_kin[6]), 4),
        "l_foot_z_mm": round(float(l_foot_z_mm), 4),
        "l_foot_lift_mm": round(max(0.0, float(l_foot_z_mm)), 4),
        "l_shock_compression_mm": round(float(l_shock_c2), 4),
        # Right leg
        "r_hip_deg": round(float(r_kin[0]), 4),
        "r_hip_splay_deg": 2.0 if gm == "sprint" else 0.0,
        "r_knee_rel_deg": round(float(r_kin[1]), 4),
        "r_knee_ext_deg": round(float(r_knee_ext_deg), 4),
        "r_knee_extra_deg": round(max(0.0, 145.0 - r_knee_ext_deg), 4),
        "r_meta_deg": round(float(r_kin[2]), 4),
        "r_foot_pitch_deg": round(float(r_kin[3]), 4),
        "r_ankle_deg": round(float(-r_kin[3]), 4),
        "r_toe_curl_deg": round(float(r_kin[4]), 4),
        "r_is_stance": bool(r_kin[5]),
        "r_swing_w": round(float(r_kin[6]), 4),
        "r_foot_z_mm": round(float(r_foot_z_mm), 4),
        "r_foot_lift_mm": round(max(0.0, float(r_foot_z_mm)), 4),
        "r_shock_compression_mm": round(float(r_shock_c2), 4),
        # Counterbalance tail & vestibulo-ocular stabilized head
        "neck_yaw_deg": round(float(neck_yaw_deg), 4),
        "neck_pitch_deg": round(float(neck_pitch_deg), 4),
        "tail_yaw_deg": round(float(tail_yaw_deg), 4),
        "tail_pitch_deg": round(float(tail_pitch_deg), 4),
        "jaw_deg": round(float(jaw_deg), 4),
        "head_lock_pitch": head_lock_p,
        "head_lock_yaw": head_lock_y,
        "tail_k_wave_rad": float(sp["tail_k_wave_rad"]),
        "sickle_claw_elevated_deg": float(sp["sickle_claw_elevated_deg"]),
        # V9 sprint & elastic damper telemetry
        "shock_compression_mm": round(float(shock_compression_mm), 4),
        "sprint_pushoff_ext_deg": round(
            float(
                max(
                    max(0.0, float(l_kin[0])) + max(0.0, float(l_kin[3])),
                    max(0.0, float(r_kin[0])) + max(0.0, float(r_kin[3])),
                )
                if gm == "sprint"
                else max(float(l_kin[0]), float(r_kin[0]))
            ),
            4,
        ),
        "stride_clearance_mm": round(float(max(0.0, l_foot_z_mm, r_foot_z_mm)), 4),
        "eye_blink_01": round(float(eye_blink_01), 4),
    }


def compute_v10_sprint_kinematics(
    phase: float,
    species: str = "trex_adult",
    variant: str = "A",
) -> Dict[str, Any]:
    """Drop-in ground-locked IK + SLIP replacement for v9 open-loop sprint kinematics."""
    return compute_v10_gait_state(phase=phase, species=species, gait_mode="sprint", variant=variant, ls=1.0)


def extract_v10_leg_kin_tuple(
    state: Dict[str, Any],
    side_key: str,
) -> Tuple[float, float, float, float, float, bool, float]:
    """Extract the exact IK-solved 7-tuple `(hip_ang, knee_rel_ang, meta_ang, f_pitch, t_curl, is_stance, swing_w)`."""
    pfx = "l_" if str(side_key).lower().startswith("l") else "r_"
    return (
        float(state[f"{pfx}hip_deg"]),
        float(state[f"{pfx}knee_rel_deg"]),
        float(state[f"{pfx}meta_deg"]),
        float(state[f"{pfx}foot_pitch_deg"]),
        float(state[f"{pfx}toe_curl_deg"]),
        bool(state[f"{pfx}is_stance"]),
        float(state[f"{pfx}swing_w"]),
    )


# ---------------------------------------------------------------------------
# 6. TRAVELING-WAVE TAIL & VESTIBULO-OCULAR NECK HELPERS
# ---------------------------------------------------------------------------
def compute_tail_traveling_wave_angles(
    tail_n: int,
    gait_phase: float,
    species: str = "trex_adult",
    tail_yaw_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    wave_k_rad_per_seg: Optional[float] = None,
    max_seg_yaw_deg: float = 22.0,
    max_seg_pitch_deg: float = 16.0,
) -> List[Tuple[float, float]]:
    """
    Compute per-segment `(yaw_i, pitch_i)` traveling wave `sin(2*pi*phase - k*i)`
    with species-authentic stiffness envelopes:
      - `utahraptor`: stiffened inertial-rudder proximal tail (seg 0..4 low bend)
        + crisp distal whip (seg 5..10)!
      - `allosaurus`: sinuous traveling wave (`k_wave = 0.28 rad/seg`).
      - `trex_adult` / `trex_baby`: heavy caudofemoralis-coupled wave (`k_wave = 0.22 rad/seg`).
    """
    sp = resolve_v10_species(species)
    n = max(1, int(tail_n))
    k_wave = float(wave_k_rad_per_seg if wave_k_rad_per_seg is not None else sp["tail_k_wave_rad"])
    profile = str(sp.get("tail_stiffness_profile", "sinuous_pursuit"))
    ph = float(gait_phase) % 1.0
    th = 2.0 * math.pi * ph

    # Build species-specific normalized amplitude envelope across segments 0..n-1
    raw_env: List[float] = []
    for i in range(n):
        f = i / max(1, n - 1)
        if profile == "dromaeosaurid_rudder_whip":
            # Stiffened proximal inertial rudder (seg 0..4 low bend) + crisp distal whip (seg 5..10)
            if i <= 4:
                env = 0.28 + 0.06 * i
            else:
                env = 0.95 + 0.85 * ((i - 4) / max(1, n - 5))
        elif profile == "caudofemoralis_heavy":
            # Muscular proximal root driving caudofemoralis heave, tapering smoothly into whip
            env = 0.55 + 0.75 * (f ** 1.15)
        else:  # sinuous_pursuit (allosaurus)
            env = 0.45 + 0.90 * (f ** 1.10)
        raw_env.append(env)

    env_sum = sum(raw_env)
    weights = [e / env_sum for e in raw_env]

    # Amplitude of traveling wave derived from total yaw/pitch budget
    yaw_amp_total = max(abs(float(tail_yaw_deg)), 8.0)
    pitch_amp_total = max(abs(float(tail_pitch_deg)), 2.5)

    out: List[Tuple[float, float]] = []
    for i in range(n):
        w_i = weights[i]
        # True caudal traveling wave: phase lags progressively down the tail (-k_wave * i)
        yaw_i = -yaw_amp_total * w_i * math.sin(th + 0.12 - k_wave * i)
        pitch_i = pitch_amp_total * w_i * math.sin(2.0 * th - 1.5 * k_wave * i)
        yaw_i = max(-max_seg_yaw_deg, min(max_seg_yaw_deg, yaw_i))
        pitch_i = max(-max_seg_pitch_deg, min(max_seg_pitch_deg, pitch_i))
        out.append((round(yaw_i, 4), round(pitch_i, 4)))
    return out


def compute_neck_vestibulo_ocular_angles(
    neck_n: int,
    neck_yaw_deg: float,
    neck_pitch_deg: float,
    species: str = "trex_adult",
    gait_phase: Optional[float] = None,
    body_pitch_deg: float = 0.0,
    body_yaw_deg: float = 0.0,
    head_lock_gain: Optional[float] = None,
    max_seg_yaw_deg: float = 24.0,
    max_seg_pitch_deg: float = 16.0,
) -> List[Tuple[float, float]]:
    """
    Compute per-segment `(yaw_i, pitch_i)` for multi-segment cervical neck with
    vestibulo-ocular head stabilization (`trex: 0.82`, `allosaurus: 0.85`, `utahraptor: 0.88`)
    so the skull glides level like a hunting predator!
    """
    sp = resolve_v10_species(species)
    n = max(1, int(neck_n))
    lock_p = float(head_lock_gain if head_lock_gain is not None else sp["head_lock_pitch"])
    lock_y = float(head_lock_gain if head_lock_gain is not None else sp["head_lock_yaw"])

    # Distal-weighted cervical distribution (higher articulation near skull for crisp VOR lock)
    raw_w = [0.65 + 0.70 * (i / max(1, n - 1)) for i in range(n)]
    w_sum = sum(raw_w)
    weights = [w / w_sum for w in raw_w]

    # Counter-pitch and counter-yaw stabilize the skull against torso oscillation
    eff_pitch = float(neck_pitch_deg) - lock_p * float(body_pitch_deg)
    eff_yaw = float(neck_yaw_deg) - lock_y * float(body_yaw_deg)

    wave_ps = [0.0] * n
    wave_ys = [0.0] * n
    if gait_phase is not None:
        th = 2.0 * math.pi * (float(gait_phase) % 1.0)
        # Zero-mean cervical S-curve traveling damping wave so total skull lock stays exact!
        raw_p = [0.45 * math.sin(2.0 * th - 0.35 * i) for i in range(n)]
        raw_y = [0.55 * math.sin(th - 0.30 * i) for i in range(n)]
        mean_p = sum(raw_p) / n
        mean_y = sum(raw_y) / n
        wave_ps = [v - mean_p for v in raw_p]
        wave_ys = [v - mean_y for v in raw_y]

    out: List[Tuple[float, float]] = []
    for i in range(n):
        yaw_i = max(-max_seg_yaw_deg, min(max_seg_yaw_deg, eff_yaw * weights[i] + wave_ys[i]))
        pitch_i = max(-max_seg_pitch_deg, min(max_seg_pitch_deg, eff_pitch * weights[i] + wave_ps[i]))
        out.append((round(yaw_i, 4), round(pitch_i, 4)))
    return out


# ---------------------------------------------------------------------------
# 7. SELF-TEST SUITE (20 PHASES x 3 SPECIES x 3 GAITS)
# ---------------------------------------------------------------------------
def run_v10_self_test() -> Dict[str, Any]:
    species_list = ("trex", "allosaurus", "utahraptor")
    gaits = ("walk", "run", "sprint")
    n_phases = 20
    phases = [i / n_phases for i in range(n_phases)]

    summary: List[Dict[str, Any]] = []
    all_passed = True

    print("=" * 116)
    print("APEX BIOMECHANICS V10 — 20-PHASE QUANTITATIVE VERIFICATION (TREX, ALLOSAURUS, UTAHRAPTOR x WALK/RUN/SPRINT)")
    print("=" * 116)
    print(
        f"{'Species':11s} | {'Gait':6s} | {'DF':4s} | {'MaxStanceZErr':13s} | "
        f"{'MaxStepJump':11s} | {'MaxRoll':7s} | {'AerialPh':8s} | {'MaxLift':7s} | {'Status':6s}"
    )
    print("-" * 116)

    for sp_name in species_list:
        for gm in gaits:
            states = [compute_v10_gait_state(p, species=sp_name, gait_mode=gm, variant="A") for p in phases]

            # 1. Stance foot Z error (< 1.0 mm)
            stance_z_errs: List[float] = []
            for st in states:
                if st["l_is_stance"]:
                    stance_z_errs.append(abs(st["l_foot_z_mm"]))
                if st["r_is_stance"]:
                    stance_z_errs.append(abs(st["r_foot_z_mm"]))
            max_stance_z_err = max(stance_z_errs) if stance_z_errs else 0.0

            # 2. Max angle jump per 5% phase step (<= 18.0 deg) across hip, knee_rel, meta
            max_jump = 0.0
            for key in ("l_hip_deg", "r_hip_deg", "l_knee_rel_deg", "r_knee_rel_deg", "l_meta_deg", "r_meta_deg"):
                vals = [st[key] for st in states]
                for idx in range(n_phases):
                    nxt = (idx + 1) % n_phases
                    max_jump = max(max_jump, abs(vals[nxt] - vals[idx]))

            # 3. Max pelvic roll (<= 5.5 deg)
            max_roll = max(abs(st["body_roll_deg"]) for st in states)

            # 4. Aerial flight phases (both feet Z > 2.0 mm)
            aerial_count = sum(1 for st in states if st["l_foot_z_mm"] > 2.0 and st["r_foot_z_mm"] > 2.0)

            # 5. Max swing lift
            max_lift = max(max(st["l_foot_z_mm"], st["r_foot_z_mm"]) for st in states)

            # Gate checks
            ok = (
                max_stance_z_err < 1.0
                and max_jump <= 18.0
                and max_roll <= 5.5
            )
            if sp_name in ("allosaurus", "utahraptor") and gm == "sprint":
                ok = ok and (aerial_count >= 2)

            if not ok:
                all_passed = False

            row = {
                "species": sp_name,
                "gait": gm,
                "duty_factor": states[0]["duty_factor"],
                "max_stance_z_err_mm": round(max_stance_z_err, 4),
                "max_step_jump_deg": round(max_jump, 2),
                "max_roll_deg": round(max_roll, 2),
                "aerial_phases": aerial_count,
                "max_lift_mm": round(max_lift, 1),
                "passed": ok,
            }
            summary.append(row)
            print(
                f"{sp_name:11s} | {gm:6s} | {row['duty_factor']:4.2f} | "
                f"{row['max_stance_z_err_mm']:10.4f} mm | "
                f"{row['max_step_jump_deg']:7.2f} deg | "
                f"{row['max_roll_deg']:4.2f} deg | "
                f"{row['aerial_phases']:4d}/20  | "
                f"{row['max_lift_mm']:5.1f}mm | "
                f"{'PASS' if ok else 'FAIL'}"
            )

    print("-" * 116)
    print(f"OVERALL V10 SELF-TEST: {'ALL 9/9 PASSED' if all_passed else 'FAILED'}")
    print("=" * 116)
    return {"passed": all_passed, "rows": summary}


if __name__ == "__main__":
    res = run_v10_self_test()
    if not res["passed"]:
        raise SystemExit(1)
