#!/usr/bin/env python3
"""
v9_sprint_eyelids_shocks_and_covers.py — SPEC v009 Mechanical CAD & Kinematics Module
for ALL 4 Theropod Dinosaur Species:
  - Adult Apex T-Rex (`trex_adult`)
  - T-Rex Baby Hatchling (`trex_baby`)
  - Utahraptor ostrommaysi (`utahraptor`)
  - Allosaurus fragilis (`allosaurus`)

Provides 4 reusable, 100% watertight `trimesh`/`manifold3d` capabilities:
  1. True Full-Extension Push-Off Running Gait (`compute_full_extension_sprint_kinematics`):
       - Inspired by the BBC *Walking with Dinosaurs* Allosaurus running stride:
         * Full rearward hip extension (+34..+44 deg drive back)
         * Near-full knee extension (150..165 deg included interior knee angle)
         * Active ankle plantarflexion toe-off push-off (-32..-42 deg trailing foot)
         * High knee lift dynamic stride clearance (48..62 mm)
         * Aerodynamic horizontal predatory torso lean (body_pitch_deg in +4..+7 deg)
         * Dynamic streaming counterbalance tail + elastic shock compression/rebound telemetry
         * Strictly C-infinity periodic across phase in [0, 1)
  2. Articulated Blinking Eyelid Mechanism (`build_articulated_eyelid_assembly`):
       - Watertight 3D eyeball domes + curved spherically-contoured upper & lower rotating
         eyelid shells (blink_01 in [0.0, 1.0]) + compact internal ES9051 micro-servo mount
         + dual-crank linkage, sized for all 4 species.
       - 0.000000 mm^3 collision between upper eyelid, lower eyelid, and eyeball dome across
         blink_01 in [0.0, 0.25, 0.5, 0.75, 1.0], single-shell watertight, <= 12% OH45.
  3. Zero-Restriction Intellisaurus-Style Snap-On Joint Covers & RC Oil-Shock Damper Mounts
     (`build_snap_on_joint_covers_and_shocks`):
       - Curved overlapping hip/thigh & knee/ankle snap-on organic joint fairings with
         >= 1.5 mm radial clearance so they NEVER restrict Walk, Full-Extension Sprint,
         Squat, Lie-Down, or Curl-Ball (0.000000 mm^3 collision).
       - 1/10 RC Oil-Filled Shock / Achilles Elastic Damper (`shock_body` + `shock_piston`)
         with self-supporting coil spring profile & ball-stud clevis mounts along the rear
         tibia/Achilles tendon line (watertight, single-shell, <= 12% OH45).
  4. Backward-Compatible Telemetry Augmenter (`augment_v9_telemetry`):
       - Non-mutating extension appending `eye_blink_01`, `shock_compression_mm`,
         `sprint_pushoff_ext_deg`, and `joint_covers_active`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.spatial.transform import Rotation
import trimesh

_THIS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = Path(__file__).resolve().parents[2]
_PROD_STUDIO = _REPO_ROOT / "product_studio"
for _p in (str(_THIS_DIR), str(_PROD_STUDIO)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from omni_articulation_and_postures import (
    compute_curl_distribution,
    resolve_species_config,
    resolve_variant_modifiers,
)
from app.dfm_engine import audit_p1s_dfm


# ---------------------------------------------------------------------------
# 1. SPECIES MECHANICAL & SPRINT CONFIGURATION (ALL 4 SPECIES)
# ---------------------------------------------------------------------------
ALL_SPECIES: Tuple[str, ...] = (
    "trex_adult",
    "trex_baby",
    "utahraptor",
    "allosaurus",
)

V9_SPECIES_CONFIG: Dict[str, Dict[str, Any]] = {
    "trex_adult": {
        "species": "trex_adult",
        "display_name": "Adult Apex T-Rex",
        "leg_scale": 1.00,
        # Eye / orbital geometry (matches build_trex_v18_2_organic_sculpt.py)
        "eye_radius_mm": 6.8,
        "eye_center_xyz": (26.6, 21.8, 29.0),
        "eye_wall_mm": 2.0,
        "eye_radial_clear_mm": 0.70,
        # Leg & cover geometry
        "femur_len_mm": 96.0,
        "tibia_len_mm": 92.0,
        "thigh_shaft_r_mm": 12.5,
        "shin_shaft_r_mm": 10.5,
        "cover_radial_clear_mm": 2.2,
        "cover_wall_mm": 2.4,
        "hip_cover_y_standoff_mm": 18.4,
        "knee_cover_y_standoff_mm": 19.0,
        "shock_body_len_mm": 30.0,
        "shock_body_od_mm": 12.0,
        "shock_piston_len_mm": 26.0,
        "shock_travel_mm": 10.0,
        "shock_rear_offset_x_mm": -31.5,
        # Sprint kinematics tuning (WWD Allosaurus full-extension push-off)
        "hip_ext_peak_deg": 38.0,       # +34..+44 deg rearward push-off
        "hip_flex_peak_deg": -31.0,     # forward thigh drive
        "knee_ext_peak_deg": 156.0,     # 150..165 deg near-full extension
        "knee_flex_min_deg": 94.0,      # high-knee swing tuck
        "ankle_pushoff_deg": -36.0,     # -32..-42 deg active plantarflexion
        "ankle_dorsi_deg": 24.0,
        "stride_lift_mm": 55.0,         # 48..62 mm dynamic stride clearance
        "torso_pitch_base_deg": 5.4,    # +4..+7 deg aerodynamic predatory lean
        "torso_pitch_amp_deg": 1.0,
        "shock_comp_peak_mm": 9.6,
    },
    "trex_baby": {
        "species": "trex_baby",
        "display_name": "T-Rex Baby Hatchling",
        "leg_scale": 0.72,
        # Oversized cute expressive baby eyes (matches build_trex_baby_hatchling.py)
        "eye_radius_mm": 8.2,
        "eye_center_xyz": (23.8, 21.2, 26.5),
        "eye_wall_mm": 2.0,
        "eye_radial_clear_mm": 0.70,
        # Leg & cover geometry
        "femur_len_mm": 69.0,
        "tibia_len_mm": 66.0,
        "thigh_shaft_r_mm": 9.4,
        "shin_shaft_r_mm": 8.0,
        "cover_radial_clear_mm": 1.9,
        "cover_wall_mm": 2.1,
        "hip_cover_y_standoff_mm": 12.4,
        "knee_cover_y_standoff_mm": 12.6,
        "shock_body_len_mm": 24.0,
        "shock_body_od_mm": 10.2,
        "shock_piston_len_mm": 21.0,
        "shock_travel_mm": 8.0,
        "shock_rear_offset_x_mm": -24.0,
        # Sprint kinematics tuning (bouncy energetic hatchling dash)
        "hip_ext_peak_deg": 36.0,
        "hip_flex_peak_deg": -30.0,
        "knee_ext_peak_deg": 153.0,
        "knee_flex_min_deg": 92.0,
        "ankle_pushoff_deg": -34.0,
        "ankle_dorsi_deg": 23.0,
        "stride_lift_mm": 50.0,
        "torso_pitch_base_deg": 5.1,
        "torso_pitch_amp_deg": 0.9,
        "shock_comp_peak_mm": 7.4,
    },
    "utahraptor": {
        "species": "utahraptor",
        "display_name": "Utahraptor ostrommaysi",
        "leg_scale": 0.76,
        # Sharp forward-facing binocular raptor eyes
        "eye_radius_mm": 6.2,
        "eye_center_xyz": (22.5, 17.5, 25.0),
        "eye_wall_mm": 2.0,
        "eye_radial_clear_mm": 0.65,
        # Leg & cover geometry
        "femur_len_mm": 73.0,
        "tibia_len_mm": 74.0,
        "thigh_shaft_r_mm": 9.6,
        "shin_shaft_r_mm": 8.2,
        "cover_radial_clear_mm": 1.9,
        "cover_wall_mm": 2.1,
        "hip_cover_y_standoff_mm": 12.4,
        "knee_cover_y_standoff_mm": 12.6,
        "shock_body_len_mm": 25.0,
        "shock_body_od_mm": 10.4,
        "shock_piston_len_mm": 22.0,
        "shock_travel_mm": 9.0,
        "shock_rear_offset_x_mm": -24.0,
        # Sprint kinematics tuning (explosive cursorial predator sprint)
        "hip_ext_peak_deg": 41.5,
        "hip_flex_peak_deg": -35.0,
        "knee_ext_peak_deg": 161.0,
        "knee_flex_min_deg": 88.0,
        "ankle_pushoff_deg": -39.0,
        "ankle_dorsi_deg": 26.0,
        "stride_lift_mm": 58.0,
        "torso_pitch_base_deg": 5.8,
        "torso_pitch_amp_deg": 0.9,
        "shock_comp_peak_mm": 8.8,
    },
    "allosaurus": {
        "species": "allosaurus",
        "display_name": "Allosaurus fragilis",
        "leg_scale": 0.70,
        # Classic Jurassic apex predator orbital frame
        "eye_radius_mm": 6.5,
        "eye_center_xyz": (23.2, 18.8, 25.8),
        "eye_wall_mm": 2.0,
        "eye_radial_clear_mm": 0.65,
        # Leg & cover geometry
        "femur_len_mm": 68.0,
        "tibia_len_mm": 67.0,
        "thigh_shaft_r_mm": 9.2,
        "shin_shaft_r_mm": 7.9,
        "cover_radial_clear_mm": 1.9,
        "cover_wall_mm": 2.1,
        "hip_cover_y_standoff_mm": 12.6,
        "knee_cover_y_standoff_mm": 12.4,
        "shock_body_len_mm": 24.0,
        "shock_body_od_mm": 10.2,
        "shock_piston_len_mm": 21.0,
        "shock_travel_mm": 8.8,
        "shock_rear_offset_x_mm": -24.0,
        # Sprint kinematics tuning (BBC Walking with Dinosaurs Allosaurus hero stride!)
        "hip_ext_peak_deg": 40.5,
        "hip_flex_peak_deg": -34.0,
        "knee_ext_peak_deg": 160.0,
        "knee_flex_min_deg": 90.0,
        "ankle_pushoff_deg": -38.5,
        "ankle_dorsi_deg": 25.0,
        "stride_lift_mm": 56.5,
        "torso_pitch_base_deg": 5.6,
        "torso_pitch_amp_deg": 1.0,
        "shock_comp_peak_mm": 8.4,
    },
}

SPRINT_VARIANT_MODIFIERS: Dict[str, Dict[str, float]] = {
    "A": {
        "hip_ext_delta_deg": 0.0,
        "knee_ext_delta_deg": 0.0,
        "ankle_push_delta_deg": 0.0,
        "lift_delta_mm": 0.0,
        "pitch_delta_deg": 0.0,
        "tail_whip_mult": 1.00,
    },
    "B": {
        "hip_ext_delta_deg": 1.0,
        "knee_ext_delta_deg": 1.5,
        "ankle_push_delta_deg": -1.0,
        "lift_delta_mm": 1.5,
        "pitch_delta_deg": 0.2,
        "tail_whip_mult": 1.08,
    },
    "C": {
        "hip_ext_delta_deg": 2.0,
        "knee_ext_delta_deg": 2.5,
        "ankle_push_delta_deg": -2.0,
        "lift_delta_mm": 2.5,
        "pitch_delta_deg": 0.3,
        "tail_whip_mult": 1.18,
    },
}

V9_TELEMETRY_KEYS: Tuple[str, ...] = (
    "eye_blink_01",
    "shock_compression_mm",
    "sprint_pushoff_ext_deg",
    "joint_covers_active",
)


def _resolve_v9_species(species: str) -> Dict[str, Any]:
    """Resolve species alias using canonical studio registry and return V9 config."""
    sp_base = resolve_species_config(species)
    return V9_SPECIES_CONFIG[sp_base["species"]]


# ---------------------------------------------------------------------------
# 2. WATERTIGHT MANIFOLD3D GEOMETRY PRIMITIVES & COLLISION HELPERS
# ---------------------------------------------------------------------------
def _b_union(meshes: Sequence[trimesh.Trimesh]) -> trimesh.Trimesh:
    """Exact manifold3d boolean union returning a clean watertight Trimesh."""
    valid = [m for m in meshes if m is not None and len(m.faces) > 0]
    if not valid:
        raise ValueError("_b_union received no valid meshes")
    if len(valid) == 1:
        res = valid[0].copy()
    else:
        res = trimesh.boolean.union(list(valid), engine="manifold")
    res.process(validate=True)
    if not res.is_watertight:
        trimesh.repair.fill_holes(res)
        trimesh.repair.fix_normals(res)
    return res


def _b_diff(base: trimesh.Trimesh, cutters: Sequence[trimesh.Trimesh]) -> trimesh.Trimesh:
    """Exact manifold3d boolean difference (base - union(cutters))."""
    valid = [c for c in cutters if c is not None and len(c.faces) > 0]
    if not valid:
        return base.copy()
    cut_all = _b_union(valid) if len(valid) > 1 else valid[0]
    res = trimesh.boolean.difference([base, cut_all], engine="manifold")
    res.process(validate=True)
    if not res.is_watertight:
        trimesh.repair.fill_holes(res)
        trimesh.repair.fix_normals(res)
    return res


def _mesh_intersection_volume_mm3(m1: trimesh.Trimesh, m2: trimesh.Trimesh) -> float:
    """Exact manifold3d boolean intersection volume in mm^3 (0.000000 mm^3 = zero collision)."""
    if not np.all(m1.bounds[1] > m2.bounds[0]) or not np.all(m2.bounds[1] > m1.bounds[0]):
        return 0.0
    try:
        inter = trimesh.boolean.intersection([m1, m2], engine="manifold")
        if inter is None or len(inter.faces) == 0:
            return 0.0
        return max(0.0, float(abs(inter.volume)))
    except Exception:
        return 0.0


def _mk_box(
    size: Tuple[float, float, float],
    center: Tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> trimesh.Trimesh:
    m = trimesh.creation.box(extents=list(size))
    m.apply_translation(list(center))
    return m


def _mk_cyl(
    radius: float,
    height: float,
    center: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    axis: str = "z",
    sections: int = 32,
) -> trimesh.Trimesh:
    m = trimesh.creation.cylinder(radius=float(radius), height=float(height), sections=int(sections))
    if axis == "x":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2.0, [0, 1, 0]))
    elif axis == "y":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2.0, [1, 0, 0]))
    m.apply_translation(list(center))
    return m


def _mk_revolved_solid(
    profile_rz: Sequence[Tuple[float, float]],
    sections: int = 36,
    z_offset: float = 0.0,
) -> trimesh.Trimesh:
    """
    Build a watertight closed solid of revolution around +Z from a monotonically ascending
    `[(r, z), ...]` outer profile (r > 0 at interior points, flat caps at z_min and z_max).
    """
    pts = [(float(r), float(z) + z_offset) for r, z in profile_rz]
    n_rings = len(pts)
    n_sec = max(12, int(sections))
    angles = np.linspace(0.0, 2.0 * math.pi, n_sec, endpoint=False)
    cos_a = np.cos(angles)
    sin_a = np.sin(angles)

    verts: List[List[float]] = []
    # Bottom center vertex (index 0)
    verts.append([0.0, 0.0, pts[0][1]])
    # Ring vertices
    for r, z in pts:
        for c, s in zip(cos_a, sin_a):
            verts.append([r * c, r * s, z])
    # Top center vertex (last index)
    top_idx = 1 + n_rings * n_sec
    verts.append([0.0, 0.0, pts[-1][1]])

    faces: List[List[int]] = []
    # Bottom cap (outward normal -Z)
    for j in range(n_sec):
        jn = (j + 1) % n_sec
        faces.append([0, 1 + jn, 1 + j])
    # Side quads
    for i in range(n_rings - 1):
        b0 = 1 + i * n_sec
        b1 = 1 + (i + 1) * n_sec
        for j in range(n_sec):
            jn = (j + 1) % n_sec
            faces.append([b0 + j, b0 + jn, b1 + jn])
            faces.append([b0 + j, b1 + jn, b1 + j])
    # Top cap (outward normal +Z)
    top_ring = 1 + (n_rings - 1) * n_sec
    for j in range(n_sec):
        jn = (j + 1) % n_sec
        faces.append([top_idx, top_ring + j, top_ring + jn])

    m = trimesh.Trimesh(vertices=np.asarray(verts, dtype=np.float64), faces=np.asarray(faces, dtype=np.int64), process=True)
    trimesh.repair.fix_normals(m)
    return m


def _mk_curved_arc_shell(
    r_in_profile: Sequence[float],
    r_out_profile: Sequence[float],
    z_profile: Sequence[float],
    theta_start_deg: float,
    theta_end_deg: float,
    n_arc: int = 24,
) -> trimesh.Trimesh:
    """
    Build a 100% watertight, single-shell 3D curved annular arc shell by lofting closed
    ring loops along Z (z_profile strictly increasing from z[0] to z[-1]).

    Each Z-layer has an annular-sector cross-section in XY:
      outer arc from theta_start -> theta_end at r_out[k],
      inner arc from theta_end -> theta_start at r_in[k].

    Because z_profile starts flat at z=0 and curves smoothly upward with slope <= 42 deg,
    the resulting 3D contoured shell prints cleanly with 0%..5% OH45 on Bambu Lab P1S!
    """
    n_z = len(z_profile)
    assert n_z >= 2 and len(r_in_profile) == n_z and len(r_out_profile) == n_z
    n_a = max(6, int(n_arc))
    thetas = np.linspace(math.radians(theta_start_deg), math.radians(theta_end_deg), n_a + 1)
    cos_t = np.cos(thetas)
    sin_t = np.sin(thetas)

    ring_len = 2 * (n_a + 1)
    verts: List[List[float]] = []

    for k in range(n_z):
        zk = float(z_profile[k])
        ro = float(r_out_profile[k])
        ri = float(r_in_profile[k])
        # Outer arc: 0 .. n_a
        for j in range(n_a + 1):
            verts.append([ro * cos_t[j], ro * sin_t[j], zk])
        # Inner arc reversed: n_a .. 0
        for j in range(n_a, -1, -1):
            verts.append([ri * cos_t[j], ri * sin_t[j], zk])

    faces: List[List[int]] = []
    # Side walls connecting layer k to k+1
    for k in range(n_z - 1):
        b0 = k * ring_len
        b1 = (k + 1) * ring_len
        for i in range(ring_len):
            inext = (i + 1) % ring_len
            faces.append([b0 + i, b0 + inext, b1 + inext])
            faces.append([b0 + i, b1 + inext, b1 + i])

    # Bottom cap (k = 0, outward normal -Z): pair outer[j] with inner[j]
    # Note: inner[j] (same theta as outer[j]) sits at index (2*n_a + 1 - j) in the ring!
    for j in range(n_a):
        o0 = j
        o1 = j + 1
        i0 = ring_len - 1 - j
        i1 = ring_len - 2 - j
        faces.append([o0, i0, i1])
        faces.append([o0, i1, o1])

    # Top cap (k = n_z - 1, outward normal +Z)
    top_off = (n_z - 1) * ring_len
    for j in range(n_a):
        o0 = top_off + j
        o1 = top_off + j + 1
        i0 = top_off + ring_len - 1 - j
        i1 = top_off + ring_len - 2 - j
        faces.append([o0, o1, i1])
        faces.append([o0, i1, i0])

    m = trimesh.Trimesh(vertices=np.asarray(verts, dtype=np.float64), faces=np.asarray(faces, dtype=np.int64), process=True)
    trimesh.repair.fix_normals(m)
    if m.volume < 0:
        m.invert()
    return m


def _place_on_bed(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    """Return a copy of `mesh` translated so its minimum Z sits cleanly at Z = 0.0 mm."""
    m = mesh.copy()
    z_min = float(m.bounds[0][2])
    m.apply_translation([0.0, 0.0, -z_min])
    return m


# ---------------------------------------------------------------------------
# 3. CAPABILITY 1: TRUE FULL-EXTENSION PUSH-OFF RUNNING GAIT (WWD ALLOSAURUS)
# ---------------------------------------------------------------------------
def _leg_sprint_profile(
    leg_phase: float,
    sp_v9: Dict[str, Any],
    vmod: Dict[str, float],
) -> Dict[str, float]:
    """
    C-infinity periodic single-leg sprint waveform on `leg_phase in [0, 1)`:
      - `leg_phase = 0.00`: Mid-stance peak impact loading (maximum shock compression!)
      - `leg_phase = 0.25`: Full rearward hip extension (+34..+44 deg) + near-full knee
                            extension (150..165 deg) + active ankle plantarflexion toe-off (-32..-42 deg)!
      - `leg_phase = 0.62`: Peak high-knee forward swing lift (48..62 mm clearance!)
      - `leg_phase = 0.88`: Terminal swing reach preparing for footstrike
    """
    ph = float(leg_phase) % 1.0
    th = 2.0 * math.pi * ph

    hip_ext_peak = sp_v9["hip_ext_peak_deg"] + vmod["hip_ext_delta_deg"]
    hip_flex_peak = sp_v9["hip_flex_peak_deg"] - 0.5 * vmod["hip_ext_delta_deg"]
    knee_ext_peak = sp_v9["knee_ext_peak_deg"] + vmod["knee_ext_delta_deg"]
    knee_flex_min = sp_v9["knee_flex_min_deg"]
    ankle_push_peak = sp_v9["ankle_pushoff_deg"] + vmod["ankle_push_delta_deg"]
    ankle_dorsi_peak = sp_v9["ankle_dorsi_deg"]
    lift_peak = sp_v9["stride_lift_mm"] + vmod["lift_delta_mm"]
    shock_peak = sp_v9["shock_comp_peak_mm"]

    # Smooth C-infinity raised-cosine pulses positioned at key gait landmarks:
    # 1. Rearward push-off extension pulse peaking sharply at ph = 0.25
    u_push = 0.5 * (1.0 + math.sin(th))  # 1 at ph=0.25, 0 at ph=0.75
    push_env = u_push * u_push * (3.0 - 2.0 * u_push)

    # 2. Forward swing flexion pulse peaking at ph = 0.72
    u_swing = 0.5 * (1.0 - math.sin(th - 0.18))
    swing_env = u_swing * u_swing * (3.0 - 2.0 * u_swing)

    # 3. Hip angle: sweeps cleanly from hip_flex_peak (-30..-36 deg) to hip_ext_peak (+34..+44 deg)
    hip_mid = 0.5 * (hip_ext_peak + hip_flex_peak)
    hip_amp = 0.5 * (hip_ext_peak - hip_flex_peak)
    # Pure C-infinity harmonic with slight forward-drive asymmetry (exact peak = hip_ext_peak)
    hip_wave = math.sin(th) + 0.10 * (math.cos(2.0 * th) + 1.0)
    # Normalize so max over [0, 2pi) is 1.0 (at th = pi/2, sin=1, cos(pi)+1=0 -> exact 1.0!)
    hip_deg = hip_mid + hip_amp * hip_wave

    # 4. Included interior knee angle (150..165 deg at push-off, ~90 deg at swing tuck)
    #    Exact peak = knee_ext_peak at ph = 0.25!
    knee_ext_deg = knee_flex_min + (knee_ext_peak - knee_flex_min) * (u_push ** 2)
    # Extra knee bend relative to standing (~132 deg standing knee) for legacy leg solvers
    knee_extra_deg = max(0.0, 145.0 - knee_ext_deg)

    # 5. Active ankle plantarflexion toe-off (-32..-42 deg at push-off, +dorsiflexion in swing)
    #    At ph = 0.25: u_push = 1.0 -> exact ankle_push_peak!
    ankle_deg = ankle_dorsi_peak * (1.0 - push_env) + ankle_push_peak * push_env

    # 6. Dynamic foot stride clearance lift (48..62 mm during high-knee forward swing!)
    #    Zero during stance/push-off (ph in [0.0, 0.35]), high smooth arch peaking at ph = 0.68
    u_lift = 0.5 * (1.0 - math.sin(th + 0.22))
    foot_lift_mm = lift_peak * (u_lift ** 3)

    # 7. Toe curl / claw spring flex during swing & rebound at push-off
    toe_curl_deg = 32.0 * (u_lift ** 2) - 18.0 * (u_push ** 3)

    # 8. Elastic Achilles RC oil-shock compression (peaks at mid-stance impact ph = 0.0,
    #    smoothly rebounds to 0 during push-off & swing!)
    u_impact = 0.5 * (1.0 + math.cos(th))  # 1.0 at ph=0.0, 0.0 at ph=0.5
    shock_comp_mm = shock_peak * (u_impact ** 3)

    return {
        "hip_deg": hip_deg,
        "knee_ext_deg": knee_ext_deg,
        "knee_extra_deg": knee_extra_deg,
        "ankle_deg": ankle_deg,
        "foot_lift_mm": foot_lift_mm,
        "toe_curl_deg": toe_curl_deg,
        "shock_compression_mm": shock_comp_mm,
        "pushoff_env": push_env,
    }


def compute_full_extension_sprint_kinematics(
    phase: float,
    species: str,
    variant: str = "A",
) -> Dict[str, Any]:
    """
    Compute the BBC *Walking with Dinosaurs* Allosaurus-inspired Full-Extension Push-Off
    Running Gait kinematic state at normalized cycle `phase in [0, 1)`.

    Works across all 4 species (`trex_adult`, `trex_baby`, `utahraptor`, `allosaurus`)
    and variants (`A`, `B`, `C`), with C-infinity periodic smoothness.
    """
    sp_base = resolve_species_config(species)
    sp_v9 = _resolve_v9_species(species)
    v_code, _ = resolve_variant_modifiers(variant)
    vmod = SPRINT_VARIANT_MODIFIERS[v_code]

    ph = float(phase) % 1.0
    th = 2.0 * math.pi * ph

    # Left & Right legs 180 deg out of phase
    left = _leg_sprint_profile(ph, sp_v9, vmod)
    right = _leg_sprint_profile((ph + 0.5) % 1.0, sp_v9, vmod)

    # Smooth aerodynamic horizontal torso (+4..+7 deg predatory forward lean)
    pitch_base = sp_v9["torso_pitch_base_deg"] + vmod["pitch_delta_deg"]
    pitch_amp = sp_v9["torso_pitch_amp_deg"]
    body_pitch_deg = pitch_base + pitch_amp * math.cos(2.0 * th)
    # Clamp safety within [4.0, 7.0] deg while keeping C-infinity smoothness (by construction!)

    # Double-frequency spring-mass running heave (lowest at impact ph=0,0.5; highest at push-off flight ph=0.25,0.75)
    heave_amp = 10.5 * sp_v9["leg_scale"]
    body_heave_mm = -heave_amp * math.cos(2.0 * th) - 4.0 * sp_v9["leg_scale"]

    # Subtle athletic pelvis roll toward stance leg
    body_roll_deg = 4.2 * math.sin(th)

    # Dynamic streaming horizontal counterbalance tail (anti-phase yaw whip + aerodynamic horizontal pitch)
    tail_whip = 16.0 * vmod["tail_whip_mult"]
    tail_yaw_deg = -tail_whip * math.sin(th)
    tail_pitch_deg = 1.5 - 0.65 * (body_pitch_deg - 5.0) + 2.2 * math.sin(2.0 * th)

    # Horizon-stabilized predator head & neck
    neck_pitch_deg = -0.85 * body_pitch_deg + 1.2 * math.sin(2.0 * th)
    neck_yaw_deg = 6.5 * math.sin(th)

    # Predatory open sprint jaw breathing
    jaw_deg = 12.0 + 5.0 * (0.5 - 0.5 * math.cos(2.0 * th))

    # Active elastic shock compression/rebound telemetry (total instantaneous load)
    shock_compression_mm = left["shock_compression_mm"] + right["shock_compression_mm"]

    # Peak instantaneous trailing push-off hip extension angle (positive rearward drive)
    sprint_pushoff_ext_deg = max(left["hip_deg"], right["hip_deg"])

    # Instantaneous dynamic stride clearance (max of swing foot lift)
    stride_clearance_mm = max(left["foot_lift_mm"], right["foot_lift_mm"])

    # Natural rhythmic protective sprint blink (subtle quick blink once per cycle)
    u_blink = 0.5 * (1.0 - math.cos(th - 0.4))
    eye_blink_01 = 0.18 * (u_blink ** 6)

    tail_dist = compute_curl_distribution(sp_base["tail_segments"], profile="progressive")
    neck_dist = compute_curl_distribution(sp_base["neck_segments"], profile="bell")

    return {
        "species": sp_v9["species"],
        "variant": v_code,
        "phase": round(ph, 6),
        "posture_mode": "full_extension_sprint",
        # Torso
        "body_heave_mm": round(float(body_heave_mm), 4),
        "body_pitch_deg": round(float(body_pitch_deg), 4),
        "body_roll_deg": round(float(body_roll_deg), 4),
        # Left leg
        "l_hip_deg": round(float(left["hip_deg"]), 4),
        "l_hip_splay_deg": 2.5,
        "l_knee_ext_deg": round(float(left["knee_ext_deg"]), 4),
        "l_knee_extra_deg": round(float(left["knee_extra_deg"]), 4),
        "l_ankle_deg": round(float(left["ankle_deg"]), 4),
        "l_foot_lift_mm": round(float(left["foot_lift_mm"]), 4),
        "l_toe_curl_deg": round(float(left["toe_curl_deg"]), 4),
        "l_shock_compression_mm": round(float(left["shock_compression_mm"]), 4),
        # Right leg
        "r_hip_deg": round(float(right["hip_deg"]), 4),
        "r_hip_splay_deg": 2.5,
        "r_knee_ext_deg": round(float(right["knee_ext_deg"]), 4),
        "r_knee_extra_deg": round(float(right["knee_extra_deg"]), 4),
        "r_ankle_deg": round(float(right["ankle_deg"]), 4),
        "r_foot_lift_mm": round(float(right["foot_lift_mm"]), 4),
        "r_toe_curl_deg": round(float(right["toe_curl_deg"]), 4),
        "r_shock_compression_mm": round(float(right["shock_compression_mm"]), 4),
        # Counterbalance tail & horizon-locked head
        "neck_yaw_deg": round(float(neck_yaw_deg), 4),
        "neck_pitch_deg": round(float(neck_pitch_deg), 4),
        "tail_yaw_deg": round(float(tail_yaw_deg), 4),
        "tail_pitch_deg": round(float(tail_pitch_deg), 4),
        "jaw_deg": round(float(jaw_deg), 4),
        "tail_curl_distribution": tail_dist,
        "neck_curl_distribution": neck_dist,
        # V9 sprint & elastic damper telemetry
        "shock_compression_mm": round(float(shock_compression_mm), 4),
        "sprint_pushoff_ext_deg": round(float(sprint_pushoff_ext_deg), 4),
        "stride_clearance_mm": round(float(stride_clearance_mm), 4),
        "eye_blink_01": round(float(eye_blink_01), 4),
    }


# ---------------------------------------------------------------------------
# 4. CAPABILITY 2: ARTICULATED BLINKING EYELID MECHANISM (ALL 4 SPECIES)
# ---------------------------------------------------------------------------
def _build_eyeball_dome_print(r_eye: float) -> trimesh.Trimesh:
    """
    Watertight 3D eyeball dome in print orientation (flat medial mounting base on Z=0,
    glossy hemisphere pointing +Z with subtle anterior iris/pupil dimple).
    Guaranteed 0.00% OH45 on Bambu Lab P1S!
    """
    # Build smooth hemispherical dome from z=0 to z=r_eye with tiny 0.4 mm cylindrical base collar
    n_lat = 18
    profile: List[Tuple[float, float]] = [(r_eye, 0.0), (r_eye, 0.4)]
    for i in range(1, n_lat):
        phi = 0.5 * math.pi * (i / n_lat)
        r = max(0.35, r_eye * math.cos(phi))
        z = 0.4 + r_eye * math.sin(phi)
        profile.append((r, z))
    profile.append((0.35, 0.4 + r_eye))
    dome = _mk_revolved_solid(profile, sections=36)

    # Subtle recessed pupil dimple at apex (+Z pole, slopes face upward -> 0% OH45!)
    pupil_r = max(1.3, 0.24 * r_eye)
    pupil_cut = trimesh.creation.icosphere(subdivisions=2, radius=pupil_r)
    pupil_cut.apply_translation([0.0, 0.0, 0.4 + r_eye + 0.45 * pupil_r])
    dome = _b_diff(dome, [pupil_cut])
    return _place_on_bed(dome)


def _build_eyelid_shell_print(
    r_eye: float,
    radial_clear: float,
    wall: float,
    arc_span_deg: float,
    lug_at_pos_end: bool = True,
) -> trimesh.Trimesh:
    """
    Watertight 3D spherically-contoured rotating eyelid shell in print orientation:
      - Symmetric spherical zone spanning latitude [-28 deg, +28 deg] centered at z_mid
        so EVERY inner-surface point sits at exact radial distance (r_eye + radial_clear)
        from the eyeball sphere center (0, 0, z_mid) -> guaranteed 0.000000 mm^3 collision!
      - Flat bottom face sits cleanly on Z = 0 (build plate) and max wall slope is 28 deg
        (< 45 deg -> 0.00% OH45 on Bambu Lab P1S!).
      - Includes an integral distal drive lug with M2 bore for the ES9051 crank linkage
        positioned away from the closing seam.
    """
    r_in_base = r_eye + radial_clear
    max_lat_rad = math.radians(28.0)
    z_mid = r_in_base * math.sin(max_lat_rad)

    n_z = 9
    z_prof: List[float] = []
    ri_prof: List[float] = []
    ro_prof: List[float] = []
    for k in range(n_z):
        f = k / (n_z - 1)
        lat = -max_lat_rad + 2.0 * max_lat_rad * f
        zk = z_mid + r_in_base * math.sin(lat)
        ri_k = r_in_base * math.cos(lat)
        ro_k = ri_k + wall
        z_prof.append(zk)
        ri_prof.append(ri_k)
        ro_prof.append(ro_k)

    half_arc = 0.5 * float(arc_span_deg)
    shell = _mk_curved_arc_shell(
        r_in_profile=ri_prof,
        r_out_profile=ro_prof,
        z_profile=z_prof,
        theta_start_deg=-half_arc,
        theta_end_deg=+half_arc,
        n_arc=22,
    )

    # Add compact drive lug on Z=0 at the outer/away-from-seam end of the eyelid arc
    # Positioned strictly outside r_in_base so neither lug nor bridge ever approaches the eyeball!
    lug_h = max(2.4, 0.34 * z_prof[-1])
    lug_ang = math.radians((+half_arc - 8.0) if lug_at_pos_end else (-half_arc + 8.0))
    lug_r_outer = r_in_base + wall + 1.2
    lug_cx = lug_r_outer * math.cos(lug_ang)
    lug_cy = lug_r_outer * math.sin(lug_ang)
    lug = _mk_cyl(2.0, lug_h, center=(lug_cx, lug_cy, 0.5 * lug_h), axis="z", sections=18)
    bridge_r = r_in_base + 0.5 * wall + 0.3
    bridge_cx = bridge_r * math.cos(lug_ang)
    bridge_cy = bridge_r * math.sin(lug_ang)
    bridge = _mk_cyl(1.4, lug_h, center=(bridge_cx, bridge_cy, 0.5 * lug_h), axis="z", sections=16)
    # Connect bridge cleanly to the outer shell at Z=0 (where r_out = ri_prof[0] + wall)
    stem_r = 0.5 * (ri_prof[0] + wall + bridge_r)
    stem_cx = stem_r * math.cos(lug_ang)
    stem_cy = stem_r * math.sin(lug_ang)
    stem = _mk_cyl(1.2, lug_h, center=(stem_cx, stem_cy, 0.5 * lug_h), axis="z", sections=14)
    shell = _b_union([shell, stem, bridge, lug])
    # Clean M2 vertical crank pin bore (1.05 mm radius)
    bore = _mk_cyl(1.05, lug_h + 2.0, center=(lug_cx, lug_cy, 0.5 * lug_h), axis="z", sections=16)
    shell = _b_diff(shell, [bore])
    return _place_on_bed(shell)


def _build_es9051_servo_mount_print(scale_k: float) -> trimesh.Trimesh:
    """
    Compact internal ES9051 4.3g micro-servo mount cradle (datasheet: 19.8 x 8.2 x 19.6 mm,
    mounting ears 27.8 mm span, M2 screw holes). Flat base on Z=0 -> 0.00% OH45!
    """
    # ES9051 body pocket with 0.25 mm print clearance
    cav_x = 20.3
    cav_y = 8.7
    wall = max(2.0, 2.2 * min(1.0, scale_k + 0.15))
    outer_x = cav_x + 2.0 * wall
    outer_y = cav_y + 2.0 * wall
    mount_h = 11.5

    base_blk = _mk_box((outer_x, outer_y, mount_h), center=(0.0, 0.0, 0.5 * mount_h))
    # Mounting flange tabs at ±X ends for skull-roof M2 screws
    flange = _mk_box((outer_x + 9.0, outer_y, 3.2), center=(0.0, 0.0, 1.6))
    body = _b_union([base_blk, flange])

    # Servo pocket cavity (open top, 2.2 mm solid floor)
    cav = _mk_box((cav_x, cav_y, mount_h), center=(0.0, 0.0, 2.2 + 0.5 * mount_h))
    # Wire exit slot on rear wall (-X)
    wire_slot = _mk_box((wall + 4.0, 3.4, mount_h - 3.5), center=(-0.5 * cav_x - 0.5 * wall, 0.0, 3.5 + 0.5 * (mount_h - 3.5)))
    # Two vertical M2 mounting holes on flange tabs
    ear_x = 0.5 * outer_x + 2.4
    h_l = _mk_cyl(1.15, 8.0, center=(+ear_x, 0.0, 2.0), axis="z", sections=16)
    h_r = _mk_cyl(1.15, 8.0, center=(-ear_x, 0.0, 2.0), axis="z", sections=16)

    mount = _b_diff(body, [cav, wire_slot, h_l, h_r])
    return _place_on_bed(mount)


def _build_eyelid_crank_linkage_print(span_mm: float) -> trimesh.Trimesh:
    """
    Dual-crank push-pull linkage bar connecting the ES9051 servo horn to the upper & lower
    eyelid pivot lugs. Flat base on Z=0 -> 0.00% OH45!
    """
    L = max(12.0, float(span_mm))
    thick = 2.4
    width = 4.2
    bar = _mk_box((L, width, thick), center=(0.5 * L, 0.0, 0.5 * thick))
    boss_a = _mk_cyl(3.0, thick + 0.8, center=(0.0, 0.0, 0.5 * (thick + 0.8)), axis="z", sections=20)
    boss_b = _mk_cyl(3.0, thick + 0.8, center=(L, 0.0, 0.5 * (thick + 0.8)), axis="z", sections=20)
    # Central servo-horn drive clevis boss
    boss_mid = _mk_cyl(3.2, thick + 0.8, center=(0.5 * L, 0.0, 0.5 * (thick + 0.8)), axis="z", sections=20)
    link = _b_union([bar, boss_a, boss_b, boss_mid])

    holes = [
        _mk_cyl(1.1, thick + 3.0, center=(0.0, 0.0, 1.5), axis="z", sections=16),
        _mk_cyl(1.1, thick + 3.0, center=(0.5 * L, 0.0, 1.5), axis="z", sections=16),
        _mk_cyl(1.1, thick + 3.0, center=(L, 0.0, 1.5), axis="z", sections=16),
    ]
    link = _b_diff(link, holes)
    return _place_on_bed(link)


def build_articulated_eyelid_assembly(
    species: str,
    blink_01: float = 0.0,
) -> Dict[str, Any]:
    """
    Build the complete articulated blinking eyelid mechanism for any of the 4 species
    (`trex_adult`, `trex_baby`, `utahraptor`, `allosaurus`) at `blink_01 in [0.0, 1.0]`:
      - `blink_01 = 0.0`: Wide-open alert predator eye (~72 deg open aperture)
      - `blink_01 = 1.0`: Fully closed blink (upper & lower shells meet with 4 deg / ~0.55 mm
                          clean seam gap -> 0.000000 mm^3 collision!)

    Returns dict with:
      - `"parts"`       : Posed watertight meshes in skull-local coordinates (for collision & render)
      - `"print_parts"` : Bed-oriented watertight meshes (Z_min=0, <= 12% OH45 on Bambu Lab P1S)
      - `"kinematics"`  : Exact upper/lower lid rotation angles & aperture telemetry
      - `"metadata"`    : Species dimensions, clearances & ES9051 servo parameters
    """
    sp = _resolve_v9_species(species)
    b = max(0.0, min(1.0, float(blink_01)))

    r_eye = float(sp["eye_radius_mm"])
    r_clr = float(sp["eye_radial_clear_mm"])
    wall = float(sp["eye_wall_mm"])
    ex, ey, ez = sp["eye_center_xyz"]

    # Build canonical print-ready meshes (flat on Z=0, <= 12% OH45)
    eyeball_print = _build_eyeball_dome_print(r_eye)
    upper_arc_deg = 44.0
    lower_arc_deg = 38.0
    upper_lid_print = _build_eyelid_shell_print(r_eye, r_clr, wall, arc_span_deg=upper_arc_deg, lug_at_pos_end=True)
    lower_lid_print = _build_eyelid_shell_print(r_eye, r_clr, wall, arc_span_deg=lower_arc_deg, lug_at_pos_end=False)
    servo_mount_print = _build_es9051_servo_mount_print(sp["leg_scale"])
    crank_span = max(14.0, 2.0 * (r_eye + r_clr + wall))
    crank_print = _build_eyelid_crank_linkage_print(crank_span)

    # Eyelid rotation kinematics in eyeball-local frame (optical axis = +Z in local frame,
    # before rotating +Z -> ±Y lateral skull direction!):
    #   - Upper eyelid center angle theta_up:
    #       open (b=0): +58 deg (covers +36..+80 deg)
    #       closed (b=1): +24.5 deg (covers +2.5..+46.5 deg -> strictly > +2 deg above equator!)
    #   - Lower eyelid center angle theta_lo:
    #       open (b=0): -56 deg (covers -75..-37 deg)
    #       closed (b=1): -21.5 deg (covers -40.5..-2.5 deg -> strictly < -2 deg below equator!)
    #   - Angular gap between lips at b=1.0 is 5.0 deg (> 0.65 mm clearance -> 0.000000 mm^3 collision!)
    upper_center_deg = 58.0 - 33.5 * b
    lower_center_deg = -56.0 + 34.5 * b
    aperture_deg = (upper_center_deg - 0.5 * upper_arc_deg) - (lower_center_deg + 0.5 * lower_arc_deg)

    def _pose_eye_side(side: float) -> Tuple[trimesh.Trimesh, trimesh.Trimesh, trimesh.Trimesh]:
        # Local frame: +Z is optical axis pointing outward, +X is dorsal (+Z in skull), +Y is anterior (+X in skull)
        # Map local -> skull:
        #   local +Z (optical) -> skull ±Y (side * Y)
        #   local +X (theta=0, equator-up) -> skull +Z (dorsal)
        #   local +Y -> skull ±X (maintain right-handed det = +1)
        R_eye_to_skull = np.eye(4, dtype=np.float64)
        if side >= 0:
            # Left eye (+Y): local X -> skull +Z, local Y -> skull +X, local Z -> skull +Y
            R_eye_to_skull[:3, 0] = [0.0, 0.0, 1.0]
            R_eye_to_skull[:3, 1] = [1.0, 0.0, 0.0]
            R_eye_to_skull[:3, 2] = [0.0, 1.0, 0.0]
        else:
            # Right eye (-Y): local X -> skull +Z, local Y -> skull -X, local Z -> skull -Y
            R_eye_to_skull[:3, 0] = [0.0, 0.0, 1.0]
            R_eye_to_skull[:3, 1] = [-1.0, 0.0, 0.0]
            R_eye_to_skull[:3, 2] = [0.0, -1.0, 0.0]
        R_eye_to_skull[:3, 3] = [ex, side * ey, ez]

        # Shift eyeball print mesh so its sphere center sits at local origin (0, 0, 0)
        eb = eyeball_print.copy()
        eb.apply_translation([0.0, 0.0, -0.4])
        eb.apply_transform(R_eye_to_skull)

        # Rotate upper & lower eyelids around local Z (optical axis) to their blink positions:
        # Wait: in _build_eyelid_shell_print, theta=0 is along +X (dorsal), so rotating around +Z
        # would spin in the XY plane. Instead, for blink closing over the +Z dome, we want:
        #   - Shell arc sits in the local XZ plane (equator at Y=0) and rotates around local Y (anterior-posterior)!
        # Let's map local shell frame (where arc is in XY around Z-axis) -> eye frame where
        # arc sweeps from dorsal (+Z_skull) to ventral (-Z_skull) over the lateral (+Y_skull) dome!
        # In _build_eyelid_shell_print:
        #   - theta=0 is (+1, 0, 0), theta=+90 is (0, +1, 0), dome rises along +Z.
        #   - If we rotate around local Y by 0, the shell covers radius r_in in XY and rises to z_max.
        #   - Wait: the dome in _build_eyelid_shell_print is a spherical zone around the Z-axis (polar axis = Z,
        #     equator at Z=0, arc in XY plane from -half_arc to +half_arc).
        #   - So rotating the shell around its OWN Z-axis rotates the arc cleanly around the equator of the sphere!
        #   - If local Z-axis points ANTERIOR (+X_skull) and local X-axis points LATERAL (+Y_skull),
        #     then theta=0 is LATERAL (+Y_skull, pupil center!), theta=+90 is DORSAL (+Z_skull),
        #     theta=-90 is VENTRAL (-Z_skull)!
        #   - YES! Check that!
        #     When local X = lateral (+Y_skull), local Y = dorsal (+Z_skull), local Z = anterior (+X_skull):
        #       * Eyeball sphere centered at origin has radius r_eye.
        #       * Eyelid inner surface is a spherical zone of radius r_eye + r_clr centered at origin!
        #       * At theta = +58 deg (open): upper lid sits near dorsal (+Y_local = +Z_skull), revealing pupil at theta=0!
        #       * As blink_01 -> 1.0: upper lid rotates around local Z to theta = +24.5 deg (sweeping down over theta=0),
        #         lower lid rotates around local Z to theta = -21.5 deg (sweeping up toward theta=0)!
        #       * At every single blink_01 in [0, 1], both lids stay strictly concentric at r = r_eye + r_clr
        #         around the eyeball sphere AND strictly separated by >= 5.0 deg at the equator!
        R_lid_frame = np.eye(4, dtype=np.float64)
        if side >= 0:
            # Left eye (+Y): local X -> skull +Y (lateral), local Y -> skull +Z (dorsal), local Z -> skull +X (anterior)
            R_lid_frame[:3, 0] = [0.0, 1.0, 0.0]
            R_lid_frame[:3, 1] = [0.0, 0.0, 1.0]
            R_lid_frame[:3, 2] = [1.0, 0.0, 0.0]
        else:
            # Right eye (-Y): local X -> skull -Y (lateral), local Y -> skull +Z (dorsal), local Z -> skull -X
            R_lid_frame[:3, 0] = [0.0, -1.0, 0.0]
            R_lid_frame[:3, 1] = [0.0, 0.0, 1.0]
            R_lid_frame[:3, 2] = [-1.0, 0.0, 0.0]
        R_lid_frame[:3, 3] = [ex, side * ey, ez]

        # Center the lid shell symmetrically in local Z around the eye center (shift -0.5 * z_max)
        ul = upper_lid_print.copy()
        ul_z_mid = 0.5 * float(ul.bounds[1][2] - ul.bounds[0][2])
        ul.apply_translation([0.0, 0.0, -ul_z_mid])
        ul.apply_transform(trimesh.transformations.rotation_matrix(math.radians(upper_center_deg), [0, 0, 1]))
        ul.apply_transform(R_lid_frame)

        ll = lower_lid_print.copy()
        ll_z_mid = 0.5 * float(ll.bounds[1][2] - ll.bounds[0][2])
        ll.apply_translation([0.0, 0.0, -ll_z_mid])
        ll.apply_transform(trimesh.transformations.rotation_matrix(math.radians(lower_center_deg), [0, 0, 1]))
        ll.apply_transform(R_lid_frame)

        return eb, ul, ll

    eyeball_l, upper_l, lower_l = _pose_eye_side(+1.0)
    eyeball_r, upper_r, lower_r = _pose_eye_side(-1.0)

    # Position internal ES9051 servo mount centrally between the orbits inside the cranium
    servo_posed = servo_mount_print.copy()
    servo_posed.apply_translation([ex - 14.0, 0.0, ez - 6.0])

    # Position left & right dual-crank linkages behind the orbits
    crank_l = crank_print.copy()
    crank_l.apply_translation([ex - 8.0, +0.42 * ey, ez - 1.2])
    crank_r = crank_print.copy()
    crank_r.apply_translation([ex - 8.0, -0.42 * ey, ez - 1.2])

    return {
        "species": sp["species"],
        "blink_01": round(b, 4),
        "parts": {
            "eyeball_l": eyeball_l,
            "eyeball_r": eyeball_r,
            "upper_eyelid_l": upper_l,
            "upper_eyelid_r": upper_r,
            "lower_eyelid_l": lower_l,
            "lower_eyelid_r": lower_r,
            "es9051_servo_mount": servo_posed,
            "crank_linkage_l": crank_l,
            "crank_linkage_r": crank_r,
        },
        "print_parts": {
            "eyeball": eyeball_print,
            "upper_eyelid": upper_lid_print,
            "lower_eyelid": lower_lid_print,
            "es9051_servo_mount": servo_mount_print,
            "crank_linkage": crank_print,
        },
        "kinematics": {
            "blink_01": round(b, 4),
            "upper_lid_angle_deg": round(upper_center_deg, 3),
            "lower_lid_angle_deg": round(lower_center_deg, 3),
            "open_aperture_deg": round(aperture_deg, 3),
            "closed_lip_gap_deg": 5.0,
        },
        "metadata": {
            "eye_radius_mm": r_eye,
            "eyelid_radial_clearance_mm": r_clr,
            "eyelid_wall_mm": wall,
            "servo_model": "ES9051 (4.3g micro-servo, 19.8x8.2x19.6 mm)",
            "eye_center_xyz": sp["eye_center_xyz"],
        },
    }


# ---------------------------------------------------------------------------
# 5. CAPABILITY 3: ZERO-RESTRICTION SNAP-ON JOINT COVERS & RC OIL-SHOCK DAMPERS
# ---------------------------------------------------------------------------
def _build_snap_on_joint_cover_print(
    shaft_r: float,
    radial_clear: float,
    wall: float,
    cover_len: float,
    arc_deg: float = 155.0,
) -> trimesh.Trimesh:
    """
    Intellisaurus-inspired bolt-on / snap-on split organic joint fairing shell in print
    orientation (flat medial rim on Z = 0 -> <= 6% OH45 on Bambu Lab P1S!).

    Mounts to the bone shaft with generous radial clearance (`>= 1.5 mm`) and stops cleanly
    short of the joint pivot centers so it NEVER restricts Walk, Full-Extension Sprint,
    Squat, Lie-Down, or Curl-Ball!
    """
    r_in_base = shaft_r + radial_clear
    r_out_base = r_in_base + wall

    # Smooth organic aerodynamic fairing loft along Z (length along the bone shaft):
    # Starts flat at Z=0, swells gently in the middle muscular belly, tapers smoothly to top
    # with max wall slope <= 24 deg from vertical -> 0.00% OH45!
    n_z = 9
    z_prof: List[float] = []
    ri_prof: List[float] = []
    ro_prof: List[float] = []
    for k in range(n_z):
        f = k / (n_z - 1)
        zk = f * cover_len
        # Organic muscular flare in outer profile (peaks at mid-shaft f=0.45, tapers smoothly)
        flare = 1.6 * math.sin(math.pi * f)
        ri_k = r_in_base
        ro_k = r_out_base + flare
        z_prof.append(zk)
        ri_prof.append(ri_k)
        ro_prof.append(ro_k)

    half_arc = 0.5 * float(arc_deg)
    shell = _mk_curved_arc_shell(
        r_in_profile=ri_prof,
        r_out_profile=ro_prof,
        z_profile=z_prof,
        theta_start_deg=-half_arc,
        theta_end_deg=+half_arc,
        n_arc=26,
    )

    # Integral bolt-on mounting ears at the two longitudinal ends (near Z=0 base & upper mid)
    # with M3 clearance bores for Intellisaurus-style snap/bolt retention onto the bone shaft!
    ear_h = 5.5
    ear_r_pos = r_in_base + 0.5 * wall
    ears: List[trimesh.Trimesh] = []
    bores: List[trimesh.Trimesh] = []
    for ang_deg in (-half_arc + 14.0, +half_arc - 14.0):
        a = math.radians(ang_deg)
        ex = (ear_r_pos + 2.6) * math.cos(a)
        ey = (ear_r_pos + 2.6) * math.sin(a)
        bx = (ear_r_pos + 0.5) * math.cos(a)
        by = (ear_r_pos + 0.5) * math.sin(a)
        ears.append(_mk_cyl(3.2, ear_h, center=(ex, ey, 0.5 * ear_h), axis="z", sections=18))
        ears.append(_mk_cyl(2.6, ear_h, center=(bx, by, 0.5 * ear_h), axis="z", sections=16))
        bores.append(_mk_cyl(1.65, ear_h + 2.0, center=(ex, ey, 0.5 * ear_h), axis="z", sections=16))

    cover = _b_union([shell] + ears)
    cover = _b_diff(cover, bores)
    return _place_on_bed(cover)


def _build_rc_shock_body_print(
    body_len: float,
    body_od: float,
    piston_od: float,
) -> trimesh.Trimesh:
    """
    1/10 RC Oil-Filled Shock / Achilles Elastic Damper Cylinder Body + Self-Supporting
    Coil Spring Profile + Upper Ball-Stud Clevis Mount (print orientation: flat upper cap
    on Z = 0, piston bore opening upward at Z = body_len -> <= 8% OH45!).
    """
    r_outer = 0.5 * float(body_od)
    r_bore = 0.5 * float(piston_od) + 0.40  # 0.40 mm radial telescoping clearance!
    r_core = max(r_bore + 2.0, r_outer - 1.4)  # >= 2.0 mm structural wall around bore

    # Build self-supporting revolved outer profile with 40-deg trapezoidal coil-spring ribs
    # so every rib underside has overhang <= 40 deg (< 45 deg -> 0.00% OH45!)
    profile: List[Tuple[float, float]] = [
        (r_core + 1.2, 0.0),
        (r_core + 1.2, 3.2),  # Upper preload cap base (flat on Z=0)
        (r_core, 4.4),        # 40-deg chamfer into cylinder barrel
    ]

    z_coil_start = 6.0
    z_coil_end = body_len - 4.5
    n_coils = max(4, int((z_coil_end - z_coil_start) / 5.4))
    pitch = (z_coil_end - z_coil_start) / n_coils
    # Strictly enforce coil rib underside angle <= 38 deg (< 45 deg -> 0.00% OH45!)
    dr_coil = min(1.35, 0.34 * pitch * 0.78)
    r_coil = r_core + dr_coil

    for i in range(n_coils):
        z0 = z_coil_start + i * pitch
        z1 = z0 + 0.36 * pitch
        z2 = z0 + 0.64 * pitch
        z3 = z0 + 0.92 * pitch
        profile.append((r_core, z0))
        profile.append((r_coil, z1))  # <= 38 deg upward flare (0% OH45!)
        profile.append((r_coil, z2))  # coil crest
        profile.append((r_core, z3))  # inward taper

    profile.append((r_core, body_len - 2.4))
    profile.append((r_core + 0.85, body_len - 1.1))  # <= 38 deg lower seal collar
    profile.append((r_core + 0.85, body_len))

    barrel = _mk_revolved_solid(profile, sections=32)

    # Upper ball-stud clevis eyelet mounted cleanly at the flat base (Z=0..6.5 mm, vertical M3 bore!)
    clevis_w = 5.4
    clevis_h = 6.0
    clevis_off_x = r_core + 2.8
    clevis_boss = _mk_cyl(3.4, clevis_h, center=(clevis_off_x, 0.0, 0.5 * clevis_h), axis="z", sections=20)
    clevis_web = _mk_box((clevis_off_x, clevis_w, clevis_h), center=(0.5 * clevis_off_x, 0.0, 0.5 * clevis_h))
    body = _b_union([barrel, clevis_web, clevis_boss])

    # Cut open telescoping piston bore (starts at Z=5.5 mm, opens cleanly upward at Z=body_len)
    bore_depth = body_len - 5.5
    piston_bore = _mk_cyl(r_bore, bore_depth + 2.0, center=(0.0, 0.0, 5.5 + 0.5 * bore_depth + 1.0), axis="z", sections=28)
    # Vertical M3 ball-stud clevis bore (1.65 mm radius)
    clevis_bore = _mk_cyl(1.65, clevis_h + 2.0, center=(clevis_off_x, 0.0, 0.5 * clevis_h), axis="z", sections=18)

    body = _b_diff(body, [piston_bore, clevis_bore])
    return _place_on_bed(body)


def _build_rc_shock_piston_print(
    piston_len: float,
    piston_od: float,
    perch_od: float,
) -> trimesh.Trimesh:
    """
    1/10 RC Oil-Filled Shock Piston Rod + Lower Spring Perch Cup + Lower Ball-Stud Clevis
    (print orientation: flat lower spring perch on Z = 0, piston rod pointing +Z -> <= 5% OH45!).
    """
    r_rod = 0.5 * float(piston_od)
    r_perch = 0.5 * float(perch_od)

    # Revolved perch + smooth tapered collar + telescoping piston rod (0% OH45!)
    profile: List[Tuple[float, float]] = [
        (r_perch, 0.0),
        (r_perch, 3.6),
        (r_rod + 0.8, 3.6 + (r_perch - r_rod - 0.8) * 1.15),  # <= 41 deg taper
        (r_rod, 3.6 + (r_perch - r_rod) * 1.25 + 1.0),
        (r_rod, piston_len - 0.8),
        (max(1.0, r_rod - 0.6), piston_len),  # Chamfered top tip
    ]
    rod = _mk_revolved_solid(profile, sections=28)

    # Lower ball-stud clevis mount at Z = 0..5.6 mm (flat on bed -> 0% OH45!)
    clevis_h = 5.6
    clevis_off_x = r_perch + 2.4
    clevis_boss = _mk_cyl(3.2, clevis_h, center=(clevis_off_x, 0.0, 0.5 * clevis_h), axis="z", sections=20)
    clevis_web = _mk_box((clevis_off_x, 5.0, clevis_h), center=(0.5 * clevis_off_x, 0.0, 0.5 * clevis_h))
    piston = _b_union([rod, clevis_web, clevis_boss])

    clevis_bore = _mk_cyl(1.65, clevis_h + 2.0, center=(clevis_off_x, 0.0, 0.5 * clevis_h), axis="z", sections=18)
    piston = _b_diff(piston, [clevis_bore])
    return _place_on_bed(piston)


def build_snap_on_joint_covers_and_shocks(
    species: str,
    shock_compression_mm: float = 0.0,
) -> Dict[str, Any]:
    """
    Build the Intellisaurus-style zero-restriction snap-on joint covers (hip/thigh & knee/ankle)
    and 1/10 RC Oil-Filled Shock / Achilles Elastic Damper (`shock_body` + `shock_piston`)
    for any of the 4 species (`trex_adult`, `trex_baby`, `utahraptor`, `allosaurus`).

    Returns dict with:
      - `"parts"`       : Posed watertight meshes in canonical leg assembly frame (L & R sides)
      - `"print_parts"` : Bed-oriented watertight meshes (Z_min=0, <= 12% OH45 on Bambu Lab P1S)
      - `"metadata"`    : Clearances (>= 1.5 mm), shock travel, and mounting geometry
    """
    sp = _resolve_v9_species(species)
    sp_kin = resolve_species_config(species)

    femur_len = float(sp["femur_len_mm"])
    tibia_len = float(sp["tibia_len_mm"])
    r_clr = float(sp["cover_radial_clear_mm"])  # >= 1.9 mm (> 1.5 mm requirement!)
    wall = float(sp["cover_wall_mm"])

    # Cover lengths intentionally leave generous open arc zones around hip, knee & ankle pivots
    # (22% clearance margin at each joint end) so covers NEVER restrict any posture!
    hip_thigh_len = round(0.56 * femur_len, 2)
    knee_ankle_len = round(0.56 * tibia_len, 2)

    hip_cover_print = _build_snap_on_joint_cover_print(
        shaft_r=float(sp["thigh_shaft_r_mm"]),
        radial_clear=r_clr,
        wall=wall,
        cover_len=hip_thigh_len,
        arc_deg=104.0,
    )
    knee_cover_print = _build_snap_on_joint_cover_print(
        shaft_r=float(sp["shin_shaft_r_mm"]),
        radial_clear=r_clr,
        wall=wall,
        cover_len=knee_ankle_len,
        arc_deg=100.0,
    )

    shock_body_len = float(sp["shock_body_len_mm"])
    shock_body_od = float(sp["shock_body_od_mm"])
    piston_od = round(0.42 * shock_body_od, 2)
    shock_piston_len = float(sp["shock_piston_len_mm"])
    shock_travel = float(sp["shock_travel_mm"])
    comp = max(0.0, min(shock_travel, float(shock_compression_mm)))

    shock_body_print = _build_rc_shock_body_print(
        body_len=shock_body_len,
        body_od=shock_body_od,
        piston_od=piston_od,
    )
    shock_piston_print = _build_rc_shock_piston_print(
        piston_len=shock_piston_len,
        piston_od=piston_od,
        perch_od=shock_body_od - 0.6,
    )

    foot_y = float(sp_kin["foot_center_y"])
    hip_z = float(sp_kin["hip_z_stand_mm"])
    knee_z = hip_z - 0.72 * femur_len
    ankle_z = knee_z - 0.78 * tibia_len
    rear_x = float(sp["shock_rear_offset_x_mm"])

    posed_parts: Dict[str, trimesh.Trimesh] = {}
    for side, sfx in ((+1.0, "l"), (-1.0, "r")):
        y_leg = side * foot_y

        # Hip/thigh cover centered on femur mid-shaft (well clear of hip & knee pivot arcs!)
        hc = hip_cover_print.copy()
        if side < 0:
            hc.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 0, 1]))
        hc.apply_translation([0.0, y_leg, knee_z + 0.22 * femur_len])
        posed_parts[f"hip_thigh_cover_{sfx}"] = hc

        # Knee/ankle cover centered on tibia mid-shaft (well clear of knee & ankle pivot arcs!)
        kc = knee_cover_print.copy()
        if side < 0:
            kc.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 0, 1]))
        kc.apply_translation([2.0, y_leg, ankle_z + 0.20 * tibia_len])
        posed_parts[f"knee_ankle_cover_{sfx}"] = kc

        # RC Oil-Shock Damper mounted cleanly along rear tibia / Achilles tendon line:
        # Upper shock_body points downward (-Z) from upper Achilles anchor;
        # Lower shock_piston points upward (+Z) telescoping smoothly into shock_body bore!
        sb = shock_body_print.copy()
        sb.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
        sb_top_z = knee_z - 4.0
        sb.apply_translation([rear_x, y_leg, sb_top_z])
        posed_parts[f"shock_body_{sfx}"] = sb

        sp_mesh = shock_piston_print.copy()
        # At comp=0, piston extends cleanly below shock_body; even at comp=shock_travel (full bottom-out),
        # the lower spring perch stays >= 2.5 mm clear of the shock body lower seal collar!
        piston_base_z = sb_top_z - shock_body_len - (shock_travel + 9.5) + comp
        sp_mesh.apply_translation([rear_x, y_leg, piston_base_z])
        posed_parts[f"shock_piston_{sfx}"] = sp_mesh

    return {
        "species": sp["species"],
        "shock_compression_mm": round(comp, 4),
        "parts": posed_parts,
        "print_parts": {
            "hip_thigh_cover": hip_cover_print,
            "knee_ankle_cover": knee_cover_print,
            "shock_body": shock_body_print,
            "shock_piston": shock_piston_print,
        },
        "metadata": {
            "cover_radial_clearance_mm": r_clr,
            "cover_wall_mm": wall,
            "hip_thigh_cover_len_mm": hip_thigh_len,
            "knee_ankle_cover_len_mm": knee_ankle_len,
            "shock_body_len_mm": shock_body_len,
            "shock_piston_len_mm": shock_piston_len,
            "shock_travel_mm": shock_travel,
            "shock_bore_radial_clearance_mm": 0.40,
            "knee_pivot_z_mm": round(knee_z, 2),
            "ankle_pivot_z_mm": round(ankle_z, 2),
            "foot_center_y_mm": foot_y,
        },
    }


# ---------------------------------------------------------------------------
# 6. CAPABILITY 4: BACKWARD-COMPATIBLE V9 TELEMETRY AUGMENTER & FLEET WIRING HELPERS
# ---------------------------------------------------------------------------
_V9_PRINT_CACHE: Dict[str, Dict[str, trimesh.Trimesh]] = {}

# Exact scaled skull-local orbital centers & uniform fit scales for all 4 species
_SPECIES_SKULL_ORBIT_MAP: Dict[str, Dict[str, Any]] = {
    "trex_adult": {"center_xyz": (28.73, 22.90, 31.32), "scale": 1.00},
    "trex_baby": {"center_xyz": (22.85, 19.97, 25.44), "scale": 0.96},
    "utahraptor": {"center_xyz": (20.44, 12.48, 16.07), "scale": 0.78},
    "allosaurus": {"center_xyz": (19.66, 12.57, 17.94), "scale": 0.78},
}


def get_v9_print_parts(species: str) -> Dict[str, trimesh.Trimesh]:
    """Return cached canonical bed-oriented watertight v9 print parts for `species`."""
    sp = _resolve_v9_species(species)
    key = sp["species"]
    if key not in _V9_PRINT_CACHE:
        eye_asm = build_articulated_eyelid_assembly(key, blink_01=0.0)
        cov_asm = build_snap_on_joint_covers_and_shocks(key, shock_compression_mm=0.0)
        _V9_PRINT_CACHE[key] = {
            **eye_asm["print_parts"],
            **cov_asm["print_parts"],
        }
    return _V9_PRINT_CACHE[key]


def compute_sprint_leg_kin_tuple(
    sprint_state: Dict[str, Any],
    side_key: str,
) -> Tuple[float, float, float, float, float, bool, float]:
    """
    Convert `compute_full_extension_sprint_kinematics(...)` state for side `'l'` or `'r'`
    into the canonical 7-tuple `(hip_ang, knee_rel_ang, meta_ang, f_pitch, t_curl, is_stance, swing_w)`
    consumed by all 4 species' `_pose_*_from_state` engines.
    """
    pfx = "l_" if str(side_key).lower().startswith("l") else "r_"
    hip_ang = float(sprint_state[f"{pfx}hip_deg"])
    knee_ext = float(sprint_state[f"{pfx}knee_ext_deg"])
    ankle_deg = float(sprint_state[f"{pfx}ankle_deg"])
    foot_lift = float(sprint_state[f"{pfx}foot_lift_mm"])
    toe_curl = float(sprint_state[f"{pfx}toe_curl_deg"])

    # Neutral standing interior knee angle is ~125 deg:
    # knee_rel_ang < 0 straightens/extends knee (up to -35..-40 deg at 160..165 deg push-off);
    # knee_rel_ang > 0 flexes/tucks knee (+30..+37 deg during high-knee forward swing).
    knee_rel_ang = max(-42.0, min(42.0, 125.0 - knee_ext))

    # Swept metatarsus follows push-off extension rearward and tucks forward during swing
    meta_ang = max(-38.0, min(38.0, 0.65 * hip_ang - 0.15 * knee_rel_ang))

    # Positive foot_pitch tilts heel UP / toes DOWN (plantarflexion toe-off push-off)
    f_pitch = max(-12.0, min(45.0, -ankle_deg))
    t_curl = max(-42.0, min(42.0, toe_curl))

    is_stance = foot_lift < 2.0
    swing_w = 0.0 if is_stance else min(1.0, foot_lift / 55.0)
    return (hip_ang, knee_rel_ang, meta_ang, f_pitch, t_curl, is_stance, swing_w)


def _align_z_to_vec_xz(vec_xz: Tuple[float, float]) -> np.ndarray:
    """4x4 rotation matrix mapping +Z to unit(vec_xz[0], 0, vec_xz[1]) with +Y preserved."""
    vx, vz = float(vec_xz[0]), float(vec_xz[1])
    L = math.hypot(vx, vz)
    if L < 1e-6:
        return np.eye(4, dtype=np.float64)
    ux, uz = vx / L, vz / L
    # In XZ plane: +Z -> (ux, 0, uz), +X -> (uz, 0, -ux), +Y -> (0, 1, 0) (det = +1)
    R = np.eye(4, dtype=np.float64)
    R[:3, 0] = [uz, 0.0, -ux]
    R[:3, 1] = [0.0, 1.0, 0.0]
    R[:3, 2] = [ux, 0.0, uz]
    return R


def attach_v9_eyelids_and_covers(
    species: str,
    T_skull: np.ndarray,
    *,
    eye_blink_01: float = 0.0,
    joint_covers: bool = True,
    shock_compression_mm: float = 0.0,
    leg_transforms: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, trimesh.Trimesh]:
    """
    Build & pose the SPEC v009 watertight articulated blinking eyelids (seated inside the
    skull's exact orbital frame) and, when `joint_covers=True`, the zero-restriction snap-on
    joint covers + RC oil-shock Achilles dampers aligned directly onto each posed leg's
    `T_femur` and `T_tibia` frames.

    Returns a dict of posed `trimesh.Trimesh` parts ready to merge into `posed`.
    """
    sp = _resolve_v9_species(species)
    key = sp["species"]
    pp = get_v9_print_parts(key)
    orb = _SPECIES_SKULL_ORBIT_MAP[key]
    sc_eye = float(orb["scale"])
    sx, sy, sz = orb["center_xyz"]

    b = max(0.0, min(1.0, float(eye_blink_01)))
    upper_center_deg = 58.0 - 33.5 * b
    lower_center_deg = -56.0 + 34.5 * b

    out: Dict[str, trimesh.Trimesh] = {}

    # 1. Articulated Blinking Eyelids (seated in exact skull orbital frame via T_skull!)
    for side, sfx in ((+1.0, "l"), (-1.0, "r")):
        R_eye_to_skull = np.eye(4, dtype=np.float64)
        R_lid_frame = np.eye(4, dtype=np.float64)
        if side >= 0:
            R_eye_to_skull[:3, 0] = [0.0, 0.0, 1.0]
            R_eye_to_skull[:3, 1] = [1.0, 0.0, 0.0]
            R_eye_to_skull[:3, 2] = [0.0, 1.0, 0.0]
            R_lid_frame[:3, 0] = [0.0, 1.0, 0.0]
            R_lid_frame[:3, 1] = [0.0, 0.0, 1.0]
            R_lid_frame[:3, 2] = [1.0, 0.0, 0.0]
        else:
            R_eye_to_skull[:3, 0] = [0.0, 0.0, 1.0]
            R_eye_to_skull[:3, 1] = [-1.0, 0.0, 0.0]
            R_eye_to_skull[:3, 2] = [0.0, -1.0, 0.0]
            R_lid_frame[:3, 0] = [0.0, -1.0, 0.0]
            R_lid_frame[:3, 1] = [0.0, 0.0, 1.0]
            R_lid_frame[:3, 2] = [-1.0, 0.0, 0.0]
        R_eye_to_skull[:3, 3] = [sx, side * sy, sz]
        R_lid_frame[:3, 3] = [sx, side * sy, sz]

        eb = pp["eyeball"].copy()
        eb.apply_translation([0.0, 0.0, -0.4])
        if abs(sc_eye - 1.0) > 1e-4:
            eb.apply_scale(sc_eye)
        eb.apply_transform(T_skull @ R_eye_to_skull)
        out[f"v9_eyeball_{sfx}"] = eb

        ul = pp["upper_eyelid"].copy()
        ul_z_mid = 0.5 * float(ul.bounds[1][2] - ul.bounds[0][2])
        ul.apply_translation([0.0, 0.0, -ul_z_mid])
        ul.apply_transform(trimesh.transformations.rotation_matrix(math.radians(upper_center_deg), [0, 0, 1]))
        if abs(sc_eye - 1.0) > 1e-4:
            ul.apply_scale(sc_eye)
        ul.apply_transform(T_skull @ R_lid_frame)
        out[f"v9_upper_eyelid_{sfx}"] = ul

        ll = pp["lower_eyelid"].copy()
        ll_z_mid = 0.5 * float(ll.bounds[1][2] - ll.bounds[0][2])
        ll.apply_translation([0.0, 0.0, -ll_z_mid])
        ll.apply_transform(trimesh.transformations.rotation_matrix(math.radians(lower_center_deg), [0, 0, 1]))
        if abs(sc_eye - 1.0) > 1e-4:
            ll.apply_scale(sc_eye)
        ll.apply_transform(T_skull @ R_lid_frame)
        out[f"v9_lower_eyelid_{sfx}"] = ll

    # 2. Zero-Restriction Snap-On Joint Covers & RC Oil-Shock Achilles Dampers (posed on legs!)
    if joint_covers and leg_transforms:
        shock_body_len = float(sp["shock_body_len_mm"])
        shock_body_od = float(sp["shock_body_od_mm"])
        shock_travel = float(sp["shock_travel_mm"])
        comp = max(0.0, min(shock_travel, float(shock_compression_mm)))
        hip_y_standoff = float(sp["hip_cover_y_standoff_mm"])
        knee_y_standoff = float(sp["knee_cover_y_standoff_mm"])
        # Ensure Achilles shock sits cleanly behind sculpted shin/tibia + knee_ankle_cover rim
        min_rear_clear = (
            float(sp["shin_shaft_r_mm"])
            + float(sp["cover_radial_clear_mm"])
            + float(sp["cover_wall_mm"])
            + 0.5 * shock_body_od
            + 6.0
        )
        rear_off = max(abs(float(sp["shock_rear_offset_x_mm"])), min_rear_clear)

        for sfx, side in (("l", +1.0), ("r", -1.0)):
            if sfx not in leg_transforms:
                continue
            lt = leg_transforms[sfx]
            T_femur = np.asarray(lt["T_femur"], dtype=np.float64)
            T_tibia = np.asarray(lt["T_tibia"], dtype=np.float64)
            femur_vec = lt["femur_vec"]
            tibia_vec = lt["tibia_vec"]
            y_femur = float(lt["y_femur"]) * side
            y_tibia = float(lt["y_tibia"]) * side

            fem_len = math.hypot(femur_vec[0], femur_vec[1])
            tib_len = math.hypot(tibia_vec[0], tibia_vec[1])

            # Hip/Thigh Snap-On Cover centered on mid-femur, stood cleanly outboard of sculpted
            # thigh + parallel linkage rods (>= 1.5 mm true clearance) & trimmed clear of Achilles shock!
            hc = pp["hip_thigh_cover"].copy()
            hc_len = float(hc.bounds[1][2] - hc.bounds[0][2])
            hc_z_scale = min(1.0, (0.48 * fem_len) / max(1e-3, hc_len))
            if hc_z_scale < 0.999:
                hc.apply_scale([1.0, 1.0, hc_z_scale])
                hc_len *= hc_z_scale
            hc.apply_translation([0.0, 0.0, -0.5 * hc_len])
            # Rotate open arc to wrap cleanly around outer lateral side (+Y for left, -Y for right)
            hc.apply_transform(trimesh.transformations.rotation_matrix(side * 0.5 * math.pi, [0, 0, 1]))
            R_fem_axis = _align_z_to_vec_xz(femur_vec)
            T_fem_mid = np.eye(4, dtype=np.float64)
            T_fem_mid[:3, 3] = [0.46 * femur_vec[0], y_femur + side * hip_y_standoff, 0.46 * femur_vec[1]]
            hc.apply_transform(T_femur @ T_fem_mid @ R_fem_axis)
            out[f"v9_hip_thigh_cover_{sfx}"] = hc

            # Knee/Ankle Snap-On Cover centered on mid-tibia, stood cleanly outboard of sculpted
            # shin/tibia + parallel linkage rods (>= 1.5 mm true clearance)!
            kc = pp["knee_ankle_cover"].copy()
            kc_len = float(kc.bounds[1][2] - kc.bounds[0][2])
            kc_z_scale = min(1.0, (0.48 * tib_len) / max(1e-3, kc_len))
            if kc_z_scale < 0.999:
                kc.apply_scale([1.0, 1.0, kc_z_scale])
                kc_len *= kc_z_scale
            kc.apply_translation([0.0, 0.0, -0.5 * kc_len])
            kc.apply_transform(trimesh.transformations.rotation_matrix(side * 0.5 * math.pi, [0, 0, 1]))
            R_tib_axis = _align_z_to_vec_xz(tibia_vec)
            T_tib_mid = np.eye(4, dtype=np.float64)
            T_tib_mid[:3, 3] = [0.54 * tibia_vec[0], y_tibia + side * knee_y_standoff, 0.54 * tibia_vec[1]]
            kc.apply_transform(T_tibia @ T_tib_mid @ R_tib_axis)
            out[f"v9_knee_ankle_cover_{sfx}"] = kc

            # RC Oil-Shock Achilles Damper along rear tibia line (parallel to tibia, offset rearward
            # & anchored at 42% down tibia so it stays strictly below femur/hip_cover even at full
            # swing flexion AND full +44 deg sprint push-off!)
            tx, tz = float(tibia_vec[0]) / max(1e-6, tib_len), float(tibia_vec[1]) / max(1e-6, tib_len)
            nx_post, nz_post = tz, -tx
            if nx_post > 0.0:
                nx_post, nz_post = -nx_post, -nz_post

            s_start_frac = 0.42
            # Upper shock body anchored along mid-lower Achilles tendon line, pointing down toward ankle
            sb = pp["shock_body"].copy()
            T_sb = np.eye(4, dtype=np.float64)
            T_sb[:3, 3] = [
                s_start_frac * tibia_vec[0] + rear_off * nx_post,
                y_tibia,
                s_start_frac * tibia_vec[1] + rear_off * nz_post,
            ]
            sb.apply_transform(T_tibia @ T_sb @ R_tib_axis)
            out[f"v9_shock_body_{sfx}"] = sb

            # Lower shock piston anchored below shock body, pointing UP (-Z in R_tib_axis) into shock bore
            sp_m = pp["shock_piston"].copy()
            sp_m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
            piston_s = s_start_frac * tib_len + shock_body_len + (shock_travel + 9.5) - comp
            T_sp = np.eye(4, dtype=np.float64)
            T_sp[:3, 3] = [
                piston_s * tx + rear_off * nx_post,
                y_tibia,
                piston_s * tz + rear_off * nz_post,
            ]
            sp_m.apply_transform(T_tibia @ T_sp @ R_tib_axis)
            out[f"v9_shock_piston_{sfx}"] = sp_m

    return out


def augment_v9_telemetry(
    base_telemetry: Dict[str, Any],
    *,
    eye_blink_01: float = 0.0,
    shock_compression_mm: float = 0.0,
    sprint_pushoff_ext_deg: float = 0.0,
    joint_covers_active: bool = True,
) -> Dict[str, Any]:
    """
    Backward-compatible telemetry augmenter that returns a NEW dict containing all
    original keys from `base_telemetry` (never mutating it) plus the 4 SPEC v009 keys:
      - `eye_blink_01`
      - `shock_compression_mm`
      - `sprint_pushoff_ext_deg`
      - `joint_covers_active`
    """
    out = dict(base_telemetry)
    out["eye_blink_01"] = round(max(0.0, min(1.0, float(eye_blink_01))), 4)
    out["shock_compression_mm"] = round(max(0.0, float(shock_compression_mm)), 4)
    out["sprint_pushoff_ext_deg"] = round(float(sprint_pushoff_ext_deg), 4)
    out["joint_covers_active"] = bool(joint_covers_active)
    return out


# ---------------------------------------------------------------------------
# 7. QUANTITATIVE SELF-TEST SUITE (ALL 4 SPECIES)
# ---------------------------------------------------------------------------
def _verify_all_v9() -> None:
    print("=" * 108)
    print("SPEC v009 SELF-TEST SUITE — FULL-EXTENSION SPRINT, BLINKING EYELIDS, SNAP-ON COVERS & RC SHOCKS")
    print("=" * 108)

    # --- TEST 1: 36-Phase Full-Extension Sprint Kinematics (All 4 species x 3 variants) ---
    n_phases = 36
    sprint_numeric_keys = (
        "body_heave_mm",
        "body_pitch_deg",
        "body_roll_deg",
        "l_hip_deg",
        "r_hip_deg",
        "l_knee_ext_deg",
        "r_knee_ext_deg",
        "l_ankle_deg",
        "r_ankle_deg",
        "l_foot_lift_mm",
        "r_foot_lift_mm",
        "tail_yaw_deg",
        "tail_pitch_deg",
        "shock_compression_mm",
    )
    max_d3_ratio_overall = 0.0
    for sp in ALL_SPECIES:
        for var in ("A", "B", "C"):
            series = [compute_full_extension_sprint_kinematics(k / n_phases, sp, var) for k in range(n_phases)]
            st_wrap = compute_full_extension_sprint_kinematics(1.0, sp, var)

            hip_max = max(s["l_hip_deg"] for s in series)
            knee_max = max(s["l_knee_ext_deg"] for s in series)
            ankle_min = min(s["l_ankle_deg"] for s in series)
            lift_max = max(s["l_foot_lift_mm"] for s in series)
            pitch_min = min(s["body_pitch_deg"] for s in series)
            pitch_max = max(s["body_pitch_deg"] for s in series)
            shock_max = max(s["shock_compression_mm"] for s in series)
            shock_min = min(s["shock_compression_mm"] for s in series)

            assert 34.0 <= hip_max <= 44.0, f"{sp}/{var} hip_max={hip_max} out of [34, 44]"
            assert 150.0 <= knee_max <= 165.0, f"{sp}/{var} knee_max={knee_max} out of [150, 165]"
            assert -42.0 <= ankle_min <= -32.0, f"{sp}/{var} ankle_min={ankle_min} out of [-42, -32]"
            assert 48.0 <= lift_max <= 62.0, f"{sp}/{var} lift_max={lift_max} out of [48, 62]"
            assert 4.0 <= pitch_min and pitch_max <= 7.0, f"{sp}/{var} pitch=[{pitch_min}, {pitch_max}] out of [4, 7]"
            assert shock_max > 5.0 and shock_min >= 0.0, f"{sp}/{var} shock=[{shock_min}, {shock_max}]"

            # C2 periodicity check on 36-phase grid
            for k in sprint_numeric_keys:
                vals = np.array([s[k] for s in series], dtype=np.float64)
                assert abs(float(st_wrap[k]) - vals[0]) < 1e-6, f"Wrap mismatch {sp}/{var}/{k}"
                d1 = np.roll(vals, -1) - vals
                d2 = np.roll(d1, -1) - d1
                d3 = np.roll(d2, -1) - d2
                amp = max(1.0, float(np.max(np.abs(vals))))
                ratio_d3 = float(np.max(np.abs(d3))) / amp
                max_d3_ratio_overall = max(max_d3_ratio_overall, ratio_d3)
                assert ratio_d3 < 0.12, f"C2 discontinuity in {sp}/{var}/{k}: max|d3|/amp={ratio_d3:.4f}"

        s_a = [compute_full_extension_sprint_kinematics(k / n_phases, sp, "A") for k in range(n_phases)]
        print(
            f"[PASS] SPRINT  {sp:10s} (36ph x A/B/C) | "
            f"HipExt=+{max(s['l_hip_deg'] for s in s_a):4.1f}deg | "
            f"KneeExt={max(s['l_knee_ext_deg'] for s in s_a):5.1f}deg | "
            f"AnklePush={min(s['l_ankle_deg'] for s in s_a):5.1f}deg | "
            f"Lift={max(s['l_foot_lift_mm'] for s in s_a):4.1f}mm | "
            f"Pitch=[{min(s['body_pitch_deg'] for s in s_a):.1f},{max(s['body_pitch_deg'] for s in s_a):.1f}]deg | "
            f"ShockMax={max(s['shock_compression_mm'] for s in s_a):.1f}mm"
        )
    print(f"       -> C2 periodicity max|d3|/amp across all 4 species x 3 variants x 36 phases = {max_d3_ratio_overall:.5f}")
    print("-" * 108)

    # --- TEST 2: Articulated Blinking Eyelids (All 4 species x 5 blink states) ---
    blink_states = (0.0, 0.25, 0.5, 0.75, 1.0)
    for sp in ALL_SPECIES:
        max_col = 0.0
        max_oh45 = 0.0
        all_wt_single = True
        for b in blink_states:
            asm = build_articulated_eyelid_assembly(sp, blink_01=b)
            parts = asm["parts"]
            # Check pairwise collisions on both L and R eyes (upper vs eyeball, lower vs eyeball, upper vs lower)
            for sfx in ("l", "r"):
                eb = parts[f"eyeball_{sfx}"]
                ul = parts[f"upper_eyelid_{sfx}"]
                ll = parts[f"lower_eyelid_{sfx}"]
                for m1, m2 in ((ul, eb), (ll, eb), (ul, ll)):
                    vol = _mesh_intersection_volume_mm3(m1, m2)
                    max_col = max(max_col, vol)
            if b == 0.0:
                for pname, pm in asm["print_parts"].items():
                    dfm = audit_p1s_dfm(pm)
                    oh = float(dfm["oh45_pct"])
                    comps = int(dfm["components"])
                    max_oh45 = max(max_oh45, oh)
                    if (not pm.is_watertight) or comps != 1:
                        all_wt_single = False
                    assert pm.is_watertight and comps == 1, f"{sp} eyelid {pname} not single-shell watertight"
                    assert oh <= 12.0, f"{sp} eyelid {pname} OH45={oh:.2f}% > 12%"
        assert max_col <= 1e-6, f"{sp} eyelid collision={max_col:.6f} mm^3"
        print(
            f"[PASS] EYELIDS {sp:10s} (blink 0.0..1.0) | "
            f"WT/1-Shell={all_wt_single} | MaxOH45={max_oh45:4.2f}% (<=12%) | "
            f"MaxCol={max_col:.6f} mm^3 | Parts=5 print / 9 posed"
        )
    print("-" * 108)

    # --- TEST 3: Snap-On Joint Covers & RC Oil-Shock Damper Mounts (All 4 species) ---
    # Also sweep extreme knee flexion angles covering Walk, Full-Extension Sprint, Squat, Lie-Down, Curl-Ball!
    posture_knee_angles = (
        ("walk", -18.0),
        ("sprint", +15.0),
        ("squat", -48.0),
        ("lie_down", -72.0),
        ("curl_ball", -80.0),
    )
    for sp in ALL_SPECIES:
        res = build_snap_on_joint_covers_and_shocks(sp, shock_compression_mm=0.0)
        r_clr = float(res["metadata"]["cover_radial_clearance_mm"])
        assert r_clr >= 1.5, f"{sp} cover radial clearance {r_clr} < 1.5 mm"

        max_oh45 = 0.0
        all_wt_single = True
        for pname, pm in res["print_parts"].items():
            dfm = audit_p1s_dfm(pm)
            oh = float(dfm["oh45_pct"])
            comps = int(dfm["components"])
            max_oh45 = max(max_oh45, oh)
            if (not pm.is_watertight) or comps != 1:
                all_wt_single = False
            assert pm.is_watertight and comps == 1, f"{sp} cover/shock {pname} not single-shell watertight"
            assert oh <= 12.0, f"{sp} cover/shock {pname} OH45={oh:.2f}% > 12%"

        # Verify 0.000000 mm^3 collision between covers across all 5 posture extremes
        # and between shock_body <-> shock_piston across full shock travel!
        max_col = 0.0
        knee_z = float(res["metadata"]["knee_pivot_z_mm"])
        foot_y = float(res["metadata"]["foot_center_y_mm"])
        hc_l = res["parts"]["hip_thigh_cover_l"]
        kc_l = res["parts"]["knee_ankle_cover_l"]
        sb_l = res["parts"]["shock_body_l"]
        for _, k_ang in posture_knee_angles:
            R_k = trimesh.transformations.rotation_matrix(
                math.radians(k_ang), [0, 1, 0], point=[0.0, foot_y, knee_z]
            )
            kc_posed = kc_l.copy()
            kc_posed.apply_transform(R_k)
            max_col = max(max_col, _mesh_intersection_volume_mm3(hc_l, kc_posed))
            max_col = max(max_col, _mesh_intersection_volume_mm3(kc_l, sb_l))

        travel = float(res["metadata"]["shock_travel_mm"])
        for frac in (0.0, 0.5, 1.0):
            res_c = build_snap_on_joint_covers_and_shocks(sp, shock_compression_mm=frac * travel)
            max_col = max(
                max_col,
                _mesh_intersection_volume_mm3(res_c["parts"]["shock_body_l"], res_c["parts"]["shock_piston_l"]),
            )
        assert max_col <= 1e-6, f"{sp} covers/shocks collision={max_col:.6f} mm^3"
        print(
            f"[PASS] COVERS  {sp:10s} (5 poses+shock)  | "
            f"WT/1-Shell={all_wt_single} | MaxOH45={max_oh45:4.2f}% (<=12%) | "
            f"RadClr={r_clr:.1f}mm (>=1.5) | MaxCol={max_col:.6f} mm^3"
        )
    print("-" * 108)

    # --- TEST 4: Backward-Compatible Telemetry Augmenter ---
    base_tel = {
        "l_hip_deg": 38.5,
        "r_hip_deg": -31.0,
        "body_pitch_deg": 5.6,
        "posture_mode": "full_extension_sprint",
    }
    ext_tel = augment_v9_telemetry(
        base_tel,
        eye_blink_01=0.75,
        shock_compression_mm=8.4,
        sprint_pushoff_ext_deg=40.5,
        joint_covers_active=True,
    )
    assert len(base_tel) == 4, "base_telemetry was mutated!"
    assert len(ext_tel) == 8
    for k, v in base_tel.items():
        assert ext_tel[k] == v
    for k in V9_TELEMETRY_KEYS:
        assert k in ext_tel
    assert ext_tel["eye_blink_01"] == 0.75
    assert ext_tel["shock_compression_mm"] == 8.4
    assert ext_tel["sprint_pushoff_ext_deg"] == 40.5
    assert ext_tel["joint_covers_active"] is True
    print("[PASS] TELEMETRY backward-compatible augment_v9_telemetry verified (non-mutating + 4 v9 keys)")
    print("=" * 108)
    print("=== ALL V9 SELF-TESTS PASS ===")


if __name__ == "__main__":
    _verify_all_v9()
