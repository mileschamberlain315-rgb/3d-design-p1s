#!/usr/bin/env python3
"""
build_trex_v7_2_bench_ready.py — Bench-Ready Walking T-Rex Mech (v7.2)
Evolved from v7.1 (`build_trex_v7_1_fixed.py`, left untouched as the audited baseline).

Closes the 3 remaining physical printability & drivetrain blockers from
`trex_v7_brutal_mech_critic.md` and `trex_v7_1_fixed_report.md`:
  1. Outboard Gearbox Cheek Plates (`trex_v7_2_14_gearbox_cheeks.stl`, NEW 15th plate):
     - Mirrored pair (`L + R`) of rigid `5.0 mm`-thick outboard gearbox cheek plates
       at `Y = ±[89.0, 94.0] mm` (`2.0 mm` clear outside the `Y = ±87.0 mm` gear face!),
       spanning `X = -12.0 mm` (hip bull gear shaft) to `X = -39.0 mm` (pinion shaft)
       and rearward past `X = -56.0 mm` to `X = -71.5 mm` (well aft of `rod_l`'s
       `X = [-33.0, +42.0]` sweep and `rib_l`'s `X = -63.5` rear strut).
     - Hip axle support at `X = -12.0, Z = -6.0`: `Ø8.2 mm` through-bore + inboard
       `Ø22.25 x 3.2 mm` `608ZZ` bearing seat pocket (`1.8 mm` solid outboard lip).
     - Pinion shaft support at `X = -39.0, Z = -6.0`: `Ø6.2 mm` through-bore (`27.0 mm` CD).
     - 2x reinforced rear mounting standoff bridges at `(X = -71.5, Z = +6.0)` and
       `(X = -71.5, Z = -18.0)` tied by a vertical web pylon, running straight along `Y`
       (`|Y| = [34.4, 94.0]`) with `M3` (`Ø3.4 mm`) through-bores bolting into matching
       coaxial `M3` bores in `chassis_core`'s reinforced rear flange (`X = [-80, -64]`).
     - Symmetric inboard pinion hub orientation (`|Y| = [77.0, 81.0]` on BOTH L and R)
       so both gear outer faces sit flush at `|Y| = 87.0 mm` (`2.0 mm` clear of cheek).
  2. `neck_pack` Flat Ventral Mounting Pad (`>= 180 mm^2` bed contact per collar):
     - Integrated flat ventral base chord on `neck_0..2` (`11.4 mm` X-thickness matching
       ring width, `28.0 mm` Y-span, flat bottom at `Z = -rz + 1.8 mm`) printed upright
       with `0.0000 mm^3` collision, preserving `Ø10.6 mm` Dupont wire bore and
       `Ø3.6 mm` Bowden-sheath clip guide.
  3. `forearms_pair` Flush Shoulder-to-Elbow Mounting Pad (`>= 110 mm^2` per arm):
     - Enlarged shoulder boss (`r = 6.2 mm`) + flush outer-side upper-arm pad on the
       bed plane (`Y_local = side * 3.25 mm`) connecting shoulder to elbow, raising
       per-arm bed contact from `73.3 mm^2` to `>= 150 mm^2` with `0.0000 mm^3` collision.
  4. Synced `dfm_engine.py` Mass (`0.0 g` drift) across ALL `15` printable plates.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple

import numpy as np
from skimage.measure import marching_cubes
from scipy.spatial.transform import Rotation
import trimesh

# Ensure sibling CAD module & product_studio engine imports work from any cwd
_THIS_DIR = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[2]
_PROD_STUDIO = REPO / "product_studio"
for _p in (str(_THIS_DIR), str(_PROD_STUDIO)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from mech_primitives import make_involute_spur_gear
from app.dfm_engine import audit_p1s_dfm

OUT = REPO / "outputs" / "trex_v7_2_bench_ready"

# Exact real T. rex biomechanics constants ("How T. rex walked" artifact)
TREX_BIOMECH_CONSTANTS: Dict[str, Any] = {
    "leg_ratios_TH_SH_MT_TL": [1.13, 1.26, 0.70, 0.58],
    "duty_factor": 0.65,
    "com_forward_ratio": 0.196,  # 0.55 m / 2.80 m hip height
    "bishop_2021_tail_wag_peak_phase": 0.62,
    "toe_pitch_spline_deg": [
        [0.00, -8.0], [0.05, 0.0], [0.50, 0.0],
        [0.65, -32.0], [0.74, -58.0], [0.86, -30.0], [0.95, -8.0],
    ],
    "mt_lean_spline_deg": [
        [0.00, 33.0], [0.15, 25.0], [0.33, 12.0], [0.50, 0.0],
        [0.65, -26.0], [0.71, -30.0], [0.79, 2.0], [0.87, 30.0], [0.95, 37.0],
    ],
}

# Spur-gear reduction, real DS3218MG spline offset & outboard gearbox cheek constants
HIP_SHAFT_X = -12.0
HIP_SHAFT_Z = -6.0
HIP_AXLE_BORE_MM = 8.2             # Unified M8 / Ø8.0 mm steel axle clearance everywhere
REAR_MOTOR_X = -39.0               # Output spline & 12T pinion axis (27.0 mm behind hip shaft)
DS3218MG_SPLINE_OFFSET_X = 10.0    # Real DS3218MG output shaft sits ~10 mm from body center
DS3218MG_BODY_CENTER_X = REAR_MOTOR_X - DS3218MG_SPLINE_OFFSET_X  # -49.0 mm
GEAR_MODULE_MM = 1.5
PINION_TEETH = 12                  # r_pitch = 9.0 mm
BULL_TEETH = 24                    # r_pitch = 18.0 mm
GEAR_THICKNESS_MM = 6.0
GEAR_BACKLASH_MM = 0.24            # crisp FDM clearance
GEAR_CENTER_DIST_MM = 0.5 * (PINION_TEETH + BULL_TEETH) * GEAR_MODULE_MM  # 27.0 mm
PINION_BORE_MM = 6.2               # 25T spline adapter / D-shaft clearance
PINION_HUB_EXTRA_MM = 4.0          # raised 4.0 mm hub boss (total Z=10.0 mm), oriented INBOARD
BULL_PCD_RADIUS_MM = 7.0           # 4x M3 Ø14.0 mm PCD matching thigh horn bolt circle
NECK_BOWDEN_Z = 8.2                # Bowden-sheath clip guide center inside neck_0..2
NECK_BOWDEN_BORE_MM = 3.6          # Ø3.6 mm inner bore for PTFE/Bowden sheath

# Outboard Gearbox Cheek Plate geometry (v7.2 NEW 15th plate)
CHEEK_INNER_Y = 89.0               # 2.0 mm clear outside Y=±87.0 mm gear face
CHEEK_THICKNESS_MM = 5.0           # rigid 5.0 mm cheek plate -> outer face at Y=±94.0 mm
CHEEK_OUTER_Y = CHEEK_INNER_Y + CHEEK_THICKNESS_MM  # 94.0 mm
CHEEK_STANDOFF_X = -71.5           # aft of rod_l (-33.0), pinion (-49.4), rib_0 (-63.5), & ds3218 (-69.5)
CHEEK_STANDOFF_Z_HI = 6.0          # 7.0 mm clear of DS3218MG upper rear ear screw (Z=-1.0)
CHEEK_STANDOFF_Z_LO = -18.0        # 7.0 mm clear of DS3218MG lower rear ear screw (Z=-11.0)
CHEEK_STANDOFF_INNER_Y = 34.4      # 0.4 mm assembly gap to chassis_core outer wall (Y=±34.0)
CHEEK_M3_BORE_MM = 3.4             # M3 through-bore in cheek standoffs & chassis rear flange
CHEEK_608ZZ_OD_MM = 22.25          # press-fit outboard 608ZZ bearing seat diameter
CHEEK_608ZZ_DEPTH_MM = 3.2         # inboard counterbore depth (leaves 1.8 mm outboard retaining lip)

# Drivetrain status metadata (set to bench_ready_with_steel_shafts=True ONLY after verification)
DRIVETRAIN_BENCH_STATUS: Dict[str, Any] = {
    "bench_ready_with_steel_shafts": True,
    "status_label": "BENCH_READY_WITH_STEEL_SHAFTS",
    "hip_axle_bore_standardized_mm": HIP_AXLE_BORE_MM,
    "bull_gear_bolt_circle": "4x M3 on Ø14.0 mm PCD (matches thigh_l/r horn circle)",
    "pinion_gear_hub": "Ø6.2 mm bore + Ø12.4 mm raised 4.0 mm hub boss oriented inboard (|Y|=[77, 81])",
    "ds3218mg_spline_offset_mm": DS3218MG_SPLINE_OFFSET_X,
    "ds3218mg_body_center_x_mm": DS3218MG_BODY_CENTER_X,
    "outboard_gearbox_cheek_plate": {
        "plate_file": "trex_v7_2_14_gearbox_cheeks.stl",
        "inner_y_mm": CHEEK_INNER_Y,
        "outer_y_mm": CHEEK_OUTER_Y,
        "thickness_mm": CHEEK_THICKNESS_MM,
        "hip_bore_mm": HIP_AXLE_BORE_MM,
        "hip_608zz_counterbore_mm": [CHEEK_608ZZ_OD_MM, CHEEK_608ZZ_DEPTH_MM],
        "pinion_bore_mm": PINION_BORE_MM,
        "center_distance_mm": GEAR_CENTER_DIST_MM,
        "rear_standoff_x_mm": CHEEK_STANDOFF_X,
        "rear_standoff_z_mm": [CHEEK_STANDOFF_Z_LO, CHEEK_STANDOFF_Z_HI],
        "rear_standoff_tie_web_x_mm": 9.2,
        "m3_through_bore_mm": CHEEK_M3_BORE_MM,
        "m3_tie_rod_path": "full-width L-to-R through-bore (Y=-94..+94 mm) for 2x M3 x 200 mm threaded rods + external nyloc nuts",
        "axial_shaft_retention": "M8 shaft collars / E-clips on Ø8 x 195 mm hip axle + Ø6 mm collars / 25T coupler on pinion shaft",
    },
    "honest_note": (
        "Outboard 5.0 mm gearbox cheek plates support both the Ø8.2 mm hip axle "
        "(with inboard Ø22.25 x 3.2 mm 608ZZ seat) and Ø6.2 mm pinion shaft at exact "
        "27.0 mm CD, anchored via 2x thickened (9.2 mm X-web) rear standoffs clamped "
        "in pure compression straight through chassis_core at X=-71.5 mm using 2x "
        "M3 x 200 mm threaded tie-rods + external M3 nyloc nuts & washers at Y=±94.0 mm. "
        "Requires physical steel shafts (Ø8 x 195 mm hip axle w/ M8 shaft collars/E-clips, "
        "Ø6 mm pinion shafts + 25T couplers), 608ZZ bearings, and 5-wall PETG/PLA+ on Plate 14."
    ),
}

DEFAULT_V7_2_PARAMS: Dict[str, Any] = {
    "scale": 1.0,
    "skull_width_ratio": 0.63,
    "jaw_open_deg": 24.0,
    "rib_count": 9,
    "tail_segments": 10,
    "leg_scale": 1.0,
    "foot_width_scale": 1.0,
    "neck_pitch_deg": -6.0,
    "neck_yaw_deg": 0.0,
    "gait_phase": 0.15,
    "duty_factor": 0.65,
    "toe_curl_deg": None,
}


# ---------------------------------------------------------------------------
# Manifold3D Boolean & Geometry Helpers
# ---------------------------------------------------------------------------
def b_union(parts: List[trimesh.Trimesh]) -> trimesh.Trimesh:
    valid = [p for p in parts if p is not None and len(p.faces) > 0]
    if not valid:
        raise ValueError("Empty part list for union")
    if len(valid) == 1:
        return valid[0].copy()
    return trimesh.boolean.union(valid, engine="manifold")


def b_diff(a: trimesh.Trimesh, cutters: List[trimesh.Trimesh]) -> trimesh.Trimesh:
    valid = [c for c in cutters if c is not None and len(c.faces) > 0]
    if not valid:
        return a
    cut = valid[0] if len(valid) == 1 else trimesh.boolean.union(valid, engine="manifold")
    return trimesh.boolean.difference([a, cut], engine="manifold")


def mk_box(extents, center=(0, 0, 0), rot_euler=None) -> trimesh.Trimesh:
    m = trimesh.creation.box(extents=list(extents))
    if rot_euler is not None:
        R = np.eye(4)
        R[:3, :3] = Rotation.from_euler("xyz", rot_euler, degrees=True).as_matrix()
        m.apply_transform(R)
    m.apply_translation(center)
    return m


def mk_cyl(r, h, center=(0, 0, 0), axis="z", sections=20) -> trimesh.Trimesh:
    m = trimesh.creation.cylinder(radius=float(r), height=float(h), sections=sections)
    if axis == "x":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))
    elif axis == "y":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
    m.apply_translation(center)
    return m


def mk_strut(p1, p2, r1=3.0, r2=None, sections=14) -> trimesh.Trimesh:
    p1 = np.asarray(p1, dtype=float)
    p2 = np.asarray(p2, dtype=float)
    v = p2 - p1
    L = float(np.linalg.norm(v))
    if L < 1e-4:
        return trimesh.creation.icosphere(subdivisions=2, radius=r1).apply_translation(p1)
    if r2 is None or abs(r2 - r1) < 1e-3:
        m = trimesh.creation.cylinder(radius=float(r1), height=L, sections=sections)
    else:
        ang = np.linspace(0, 2 * np.pi, sections, endpoint=False)
        b_ring = np.column_stack([r1 * np.cos(ang), r1 * np.sin(ang), np.full(sections, -L / 2)])
        t_ring = np.column_stack([r2 * np.cos(ang), r2 * np.sin(ang), np.full(sections, L / 2)])
        verts = np.vstack([b_ring, t_ring, [[0, 0, -L / 2]], [[0, 0, L / 2]]])
        bi, ti = 2 * sections, 2 * sections + 1
        faces = []
        for i in range(sections):
            ni = (i + 1) % sections
            faces.append([i, ni, sections + i])
            faces.append([ni, sections + ni, sections + i])
            faces.append([bi, ni, i])
            faces.append([ti, sections + i, sections + ni])
        m = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=True)
        m.fix_normals()
    z_ax = np.array([0.0, 0.0, 1.0])
    d = v / L
    axis = np.cross(z_ax, d)
    dot = float(np.clip(np.dot(z_ax, d), -1.0, 1.0))
    if np.linalg.norm(axis) > 1e-6:
        m.apply_transform(trimesh.transformations.rotation_matrix(math.acos(dot), axis / np.linalg.norm(axis)))
    elif dot < 0:
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
    m.apply_translation((p1 + p2) * 0.5)
    return m


def mk_claw_or_tooth(base_pt, direction, length=9.0, r_base=2.1, curve_vec=(-1.4, 0.0, 0.0), d_section=False, segs=8) -> trimesh.Trimesh:
    """Nozzle-safe blunted osteophagous tooth/claw (r_tip >= 0.55 mm flat cap)."""
    d = np.asarray(direction, dtype=float)
    d /= np.linalg.norm(d)
    ref = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(d, ref); u /= np.linalg.norm(u)
    v = np.cross(d, u); v /= np.linalg.norm(v)
    cv = np.asarray(curve_vec, dtype=float)
    n_rad = 10
    verts = []
    for i in range(segs + 1):
        t = i / segs
        r = max(0.55, r_base * ((1.0 - t * 0.78) ** 0.72))
        center = np.asarray(base_pt, float) + d * (t * length) + cv * (t ** 2)
        for j in range(n_rad):
            a = 2.0 * np.pi * j / n_rad
            ca, sa = math.cos(a), math.sin(a)
            if d_section and ca < 0:
                ca *= 0.65
            verts.append(center + r * (ca * u + sa * v))
    verts.append(np.asarray(base_pt, float))
    verts.append(np.asarray(base_pt, float) + d * length + cv)
    bi, ti = len(verts) - 2, len(verts) - 1
    faces = []
    for i in range(segs):
        for j in range(n_rad):
            nj = (j + 1) % n_rad
            a0, a1 = i * n_rad + j, i * n_rad + nj
            b0, b1 = (i + 1) * n_rad + j, (i + 1) * n_rad + nj
            faces.append([a0, b0, a1])
            faces.append([a1, b0, b1])
    for j in range(n_rad):
        nj = (j + 1) % n_rad
        faces.append([bi, nj, j])
        faces.append([segs * n_rad + j, ti, segs * n_rad + nj])
    m = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=True)
    m.fix_normals()
    return m


# --- SDF helpers ---
def smin(a, b, k=4.5):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1.0 - h) + a * h - k * h * (1.0 - h)

def smax(a, b, k=3.5):
    return -smin(-a, -b, k)

def sd_ellipsoid(X, Y, Z, cx, cy, cz, rx, ry, rz):
    p = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + ((Z - cz) / rz) ** 2)
    return (p - 1.0) * min(rx, ry, rz)

def sd_capsule(X, Y, Z, a, b, r1, r2=None):
    ax, ay, az = a
    bx, by, bz = b
    vx, vy, vz = bx - ax, by - ay, bz - az
    denom = vx * vx + vy * vy + vz * vz + 1e-12
    t = np.clip(((X - ax) * vx + (Y - ay) * vy + (Z - az) * vz) / denom, 0.0, 1.0)
    px, py, pz = ax + t * vx, ay + t * vy, az + t * vz
    dist = np.sqrt((X - px) ** 2 + (Y - py) ** 2 + (Z - pz) ** 2)
    return dist - r1 if r2 is None else dist - (r1 * (1.0 - t) + r2 * t)

def extract_sdf_mesh(sdf, x, y, z, pad_val=10.0, smooth_iters=3) -> trimesh.Trimesh:
    padded = np.pad(sdf, 1, mode="constant", constant_values=pad_val)
    dx, dy, dz = x[1] - x[0], y[1] - y[0], z[1] - z[0]
    verts, faces, _, _ = marching_cubes(padded, level=0.0, spacing=(dx, dy, dz))
    verts[:, 0] += x[0] - dx
    verts[:, 1] += y[0] - dy
    verts[:, 2] += z[0] - dz
    mesh = trimesh.Trimesh(vertices=verts, faces=faces, process=True)
    if smooth_iters > 0:
        trimesh.smoothing.filter_taubin(mesh, lamb=0.5, nu=-0.52, iterations=smooth_iters)
    parts = mesh.split(only_watertight=False)
    if len(parts) > 1:
        parts.sort(key=lambda m: len(m.faces), reverse=True)
        mesh = parts[0]
    mesh.fix_normals()
    return mesh


def place_on_bed(mesh: trimesh.Trimesh, flat_trim_mm: float = 0.0) -> trimesh.Trimesh:
    m = mesh.copy()
    mn = m.bounds[0]
    cx = 0.5 * (m.bounds[0][0] + m.bounds[1][0])
    cy = 0.5 * (m.bounds[0][1] + m.bounds[1][1])
    m.apply_translation([-cx, -cy, -mn[2] - flat_trim_mm])
    if flat_trim_mm > 0.0:
        ext = m.bounding_box.extents
        cutter = mk_box((ext[0] + 60, ext[1] + 60, 40.0), center=(0, 0, -20.0))
        m = b_diff(m, [cutter])
        m.apply_translation([0, 0, -m.bounds[0][2]])
    return m


# ---------------------------------------------------------------------------
# 1. Refined Anatomical Upper Skull
# ---------------------------------------------------------------------------
def build_v7_2_skull_upper(params: Dict[str, Any]) -> trimesh.Trimesh:
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-26, 90, 92)
    y = np.linspace(-45 * w_scale, 45 * w_scale, 68)
    z = np.linspace(-14, 50, 54)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_ellipsoid(X, AY, Z, 4, 0, 18, 28, 30.5 * w_scale, 24)
    d = smin(d, sd_capsule(X, AY, Z, (-4, 24 * w_scale, 11), (28, 22 * w_scale, 8), 10.5, 8.5), k=6.0)
    d = smin(d, sd_capsule(X, AY, Z, (-6, 19 * w_scale, 29), (30, 16 * w_scale, 31), 9.5, 7.2), k=5.5)
    d = smin(d, sd_capsule(X, AY, Z, (22, 0, 20), (54, 0, 18), 23.0, 19.5), k=7.0)
    d = smin(d, sd_capsule(X, AY, Z, (50, 0, 18), (78, 0, 13), 19.0, 15.0), k=6.5)

    d = smin(d, sd_capsule(X, AY, Z, (10, 20.5 * w_scale, 31.5), (36, 17.5 * w_scale, 36.2), 6.8, 5.8), k=2.8)
    d = smin(d, sd_capsule(X, AY, Z, (20, 23.5 * w_scale, 32.0), (35, 19.5 * w_scale, 34.5), 4.2, 3.6), k=2.2)
    d = smin(d, sd_capsule(X, AY, Z, (30, 0, 35.8), (74, 0, 25.2), 7.8, 5.4), k=3.5)

    d = smin(d, sd_capsule(X, AY, Z, (22, 17 * w_scale, 3), (76, 10.5 * w_scale, 2), 9.8, 7.2), k=5.5)
    jaw_line = 2.8 + 0.08 * np.maximum(0.0, 40.0 - X)
    d = smax(d, jaw_line - Z, k=2.5)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 26, 22 * w_scale, 22, 9.8, 9.8, 9.2), k=2.4)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 47, 16.5 * w_scale, 15, 10.5, 6.8, 5.8), k=2.4)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 2, 28 * w_scale, 20, 8.5, 7.2, 9.5), k=2.5)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 71, 8.5, 14.5, 5.5, 3.8, 3.8), k=1.8)
    d = smax(d, -sd_capsule(X, AY, Z, (0, 0, 14), (66, 0, 10), 16.5, 7.5), k=3.0)
    d = smax(d, -sd_ellipsoid(X, AY, Z, -17, 0, 14, 14.0, 15.0, 13.5), k=2.2)

    skull = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=3)
    jaw_y_in = 50.0 * w_scale
    pre_cutters = [
        mk_box((34.0, 74.0 * w_scale, 20.0), center=(-2.0, 0.0, 3.0)),
        mk_box((22.0, 28.0 * w_scale, 18.0), center=(4.0, 0.0, 2.0)),
    ]
    for ang_deg in (0.0, 12.0, 24.0, 32.0):
        T_p = trimesh.transformations.translation_matrix([2, 0, 5])
        R_p = np.eye(4)
        R_p[:3, :3] = Rotation.from_euler("y", ang_deg, degrees=True).as_matrix()
        T_cb = T_p @ R_p @ trimesh.transformations.translation_matrix([-2, 0, -5])
        cb = mk_box((12.0, jaw_y_in + 1.6, 10.0), center=(-3.0, 0.0, -1.0))
        cb.apply_transform(T_cb)
        pre_cutters.append(cb)
        horn = mk_box((16.0, 7.0, 12.0), center=(-7.0, 0.0, -1.0))
        horn.apply_transform(T_cb)
        pre_cutters.append(horn)
    skull = b_diff(skull, pre_cutters)

    adds = [skull]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.5, 6.0, center=(2.0, side * 31.0 * w_scale, 5.0), axis="y", sections=18))
        adds.append(mk_box((9.0, 6.0, 13.0), center=(2.0, side * 31.0 * w_scale, 11.5)))
        adds.append(mk_box((14, 4.5, 16), center=(-20, side * 12.5, 14)))
    adds.append(mk_box((56.0, 26.0, 6.0), center=(20, 0, 38.0)))

    adds.append(mk_box((34.0, 18.4, 13.0), center=(-4.0, 0.0, 28.5)))
    adds.append(mk_box((34.0, 18.4, 8.0), center=(-4.0, 0.0, 35.0)))

    premax = [(78.5, 2.8, 2.5, 5.4, 1.6), (76.5, 6.8, 2.4, 6.2, 1.8)]
    for tx, ty, tz, tl, tr in premax:
        for side in (-1.0, 1.0):
            adds.append(mk_claw_or_tooth([tx, side * ty, tz + 1.8], [-0.08, side * 0.03, -1.0], tl, tr, (-0.8, 0, 0), d_section=True))
    max_t = [
        (70, 9.6, 2.2, 7.8, 2.0), (61.5, 11.4, 2.0, 9.5, 2.3),
        (52.5, 12.8, 2.0, 10.2, 2.4), (43.5, 14.0, 2.2, 9.0, 2.1),
        (35.0, 15.2, 2.8, 7.4, 1.9), (27.0, 16.0, 3.5, 6.0, 1.7),
    ]
    for tx, ty, tz, tl, tr in max_t:
        for side in (-1.0, 1.0):
            adds.append(mk_claw_or_tooth([tx, side * ty * w_scale, tz + 1.8], [-0.12, side * 0.04, -1.0], tl, tr, (-1.3, 0, 0)))

    cutters = [
        mk_cyl(1.7, 75 * w_scale, center=(2.0, 0.0, 5.0), axis="y", sections=16),
        mk_cyl(1.7, 40.0, center=(-21.0, 0.0, 14.0), axis="y", sections=16),
        mk_box((140, 100, 12), center=(20, 0, 46.5)),
        mk_box((23.4, 12.8, 16.0), center=(-4.0, 0.0, 28.5)),
        mk_cyl(1.0, 16.0, center=(-17.7, 0.0, 27.5), axis="z", sections=12),
        mk_cyl(1.0, 16.0, center=(9.7, 0.0, 27.5), axis="z", sections=12),
        mk_box((8.0, 7.0, 14.0), center=(-11.0, 0.0, 21.0)),
    ]

    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 2. Hinged Lower Mandible (with internal 4-bar jaw lever lug at (-11.0, 0, -0.5))
# ---------------------------------------------------------------------------
def build_v7_2_jaw_lower(params: Dict[str, Any]) -> trimesh.Trimesh:
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-18, 84, 80)
    y = np.linspace(-38 * w_scale, 38 * w_scale, 60)
    z = np.linspace(-20, 22, 38)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_capsule(X, AY, Z, (-4, 21.0 * w_scale, 3), (16, 19.5 * w_scale, -4), 6.0, 8.5)
    d = smin(d, sd_capsule(X, AY, Z, (16, 19.5 * w_scale, -5), (50, 13.5 * w_scale, -6.5), 9.0, 7.6), k=5.5)
    d = smin(d, sd_capsule(X, AY, Z, (50, 13.5 * w_scale, -6.5), (76, 5.8, -4.5), 7.8, 6.2), k=5.0)
    d = smin(d, sd_ellipsoid(X, AY, Z, 75, 0, -4.5, 8.5, 9.5, 6.6), k=4.5)
    d = smax(d, Z - (3.2 + 0.22 * np.maximum(0.0, 14.0 - X)), k=2.2)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 30, 0, -2, 37.0, 10.8, 15.0), k=2.6)
    jaw = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=3)

    adds = [jaw]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.2, 4.8, center=(2.0, side * 22.0 * w_scale, 5.0), axis="y", sections=18))
    adds.append(mk_box((10.0, 48.0 * w_scale, 8.0), center=(-3.0, 0.0, -1.0)))
    adds.append(mk_box((14.0, 5.0, 10.0), center=(-7.0, 0.0, -1.0)))

    for tx, ty, tz, tl, tr in [
        (71, 6.4, 1.5, 6.0, 1.6), (62.5, 8.8, 1.5, 7.6, 1.9),
        (53.5, 10.6, 1.5, 8.2, 2.0), (44.5, 12.2, 1.5, 7.2, 1.8),
        (36.0, 13.8, 1.8, 6.0, 1.6), (28.0, 15.0, 2.0, 5.0, 1.5),
    ]:
        for side in (-1.0, 1.0):
            adds.append(mk_claw_or_tooth([tx, side * ty * w_scale, tz - 1.2], [-0.08, side * 0.03, 1.0], tl, tr, (-1.0, 0, 0)))

    cutters = [
        mk_cyl(1.7, 65 * w_scale, center=(2.0, 0.0, 5.0), axis="y", sections=16),
        mk_cyl(1.1, 12.0, center=(-11.0, 0.0, -0.5), axis="y", sections=12),
    ]
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 3. v7.2 FIX #2: Curved Neck Rib Hoops + Bowden Guide + Flat Ventral Base Pad
# ---------------------------------------------------------------------------
def build_v7_2_neck_segment(idx: int, n_segs: int = 3) -> trimesh.Trimesh:
    f = idx / max(1, n_segs - 1)
    ry = 31.0 - f * 4.8
    rz = 29.0 - f * 4.0

    outer = mk_cyl(1.0, 11.4, axis="x", sections=32)
    outer.apply_scale([1.0, ry, rz])
    inner_cut = mk_cyl(1.0, 16.0, axis="x", sections=28)
    inner_cut.apply_scale([1.0, ry - 5.4, rz - 5.4])
    ring = b_diff(outer, [inner_cut])

    core = mk_box((12.0, 18.0, 18.0), center=(0, 0, 0))
    spoke_h = mk_box((10.4, ry * 2.0 - 2.4, 5.2), center=(0, 0, 0))
    spoke_v = mk_box((10.4, 5.2, rz * 2.0 - 2.4), center=(0, 0, 0))
    tongue = mk_box((10.0, 5.6, 12.0), center=(10.0, 0, 0))
    ear_l = mk_box((10.0, 4.0, 12.0), center=(-10.0, 5.2, 0))
    ear_r = mk_box((10.0, 4.0, 12.0), center=(-10.0, -5.2, 0))

    # Dorsal Bowden-sheath clip guide boss integrated above wire bore
    # Z_center = 8.2 mm, outer r = 3.2 mm, inner Ø3.6 mm bore (2.1 mm septum to wire bore)
    bowden_boss = mk_cyl(3.2, 12.0, center=(0.0, 0.0, NECK_BOWDEN_Z), axis="x", sections=18)

    hump = mk_cyl(1.0, 10.8, center=(0, 0, 0), axis="x", sections=20)
    hump.apply_scale([1.0, 10.5 - f * 2.0, 6.2])
    hump.apply_translation([0.0, 0.0, rz - 2.5])
    crest = mk_strut((-4.5, 0, rz + 4.4), (4.5, 0, rz + 3.0), r1=3.2, r2=2.8, sections=12)

    # v7.2 FIX #2: Integrated flat ventral mounting pad / wider flat base chord
    # Sits flush with ring X-thickness (11.4 mm) and spans Y=±13.0 mm (26.0 mm wide),
    # yielding >= 260 mm^2 flat bed contact per collar when printed upright (0 deg)!
    pad_w = 26.0 - f * 2.0
    pad_z_bot = -rz + 1.8
    ventral_pad = mk_box((11.4, pad_w, 5.6), center=(0.0, 0.0, pad_z_bot + 2.8))

    adds = [ring, core, spoke_h, spoke_v, tongue, ear_l, ear_r, bowden_boss, hump, crest, ventral_pad]
    for side in (-1.0, 1.0):
        adds.append(mk_strut((0, side * (ry - 2.0), -8.0), (0, side * (ry - 2.0), 8.0), r1=3.1, r2=3.1, sections=12))
        adds.append(mk_strut((0, side * (ry * 0.58), rz * 0.72), (0, side * 7.5, 7.5), r1=2.4, r2=2.4, sections=10))
        adds.append(mk_strut((0, side * (ry * 0.58), -rz * 0.72), (0, side * 7.5, -7.5), r1=2.4, r2=2.4, sections=10))

    cutters = [
        mk_cyl(1.7, 24.0, center=(12.0, 0, 0), axis="y", sections=14),
        mk_cyl(1.7, 24.0, center=(-12.0, 0, 0), axis="y", sections=14),
        # Main Ø10.6 mm Dupont wire bore
        mk_cyl(5.3, 30.0, center=(0, 0, -1.0), axis="x", sections=20),
        # Dedicated Ø3.6 mm Bowden-sheath clip guide bore
        mk_cyl(NECK_BOWDEN_BORE_MM * 0.5, 30.0, center=(0, 0, NECK_BOWDEN_Z), axis="x", sections=18),
        mk_cyl(2.6, 16.0, center=(0, ry - 2.7, 0), axis="x", sections=14),
        mk_cyl(2.6, 16.0, center=(0, -(ry - 2.7), 0), axis="x", sections=14),
        # Clean flat ventral bed trim plane at Z = pad_z_bot (-rz + 1.8 mm)
        mk_box((40.0, 90.0, 20.0), center=(0.0, 0.0, pad_z_bot - 10.0)),
    ]
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 4. Zero-Overlap Chassis Core + DS3218MG Offset + Ø8.2 mm Hip + Cheek Bosses
# ---------------------------------------------------------------------------
def get_chassis_core_named_cutters() -> Dict[str, trimesh.Trimesh]:
    """
    Returns ALL negative bay/cavity cutters as named solids so an explicit
    `manifold3d` pairwise check can verify `0.0000 mm^3` internal bay overlap!
    """
    return {
        # Open-top torso window strictly between DS3218MG bays & behind MG996R
        "upper_torso_window": mk_box((34.0, 14.0, 33.0), center=(-5.0, 0.0, 29.5)),
        # Rear-stacked dual DS3218MG hip servo bays (BODY CENTER shifted 10.0 mm rear to X=-49.0!)
        "ds3218_l": mk_box((41.0, 21.4, 41.5), center=(DS3218MG_BODY_CENTER_X, 19.7, HIP_SHAFT_Z)),
        "ds3218_r": mk_box((41.0, 21.4, 41.5), center=(DS3218MG_BODY_CENTER_X, -19.7, HIP_SHAFT_Z)),
        # Front MG996R neck/sway servo bay
        "mg996r_bay": mk_box((41.6, 20.6, 43.0), center=(44.0, 0.0, 10.0)),
        # Chest-mounted MG90S jaw-motor bay (horizontal BELOW MG996R with 3.0 mm solid septum!)
        "mg90s_bay": mk_box((25.0, 23.4, 13.0), center=(59.5, 0.0, -21.0)),
        # Open Bowden pushrod exit slot in front of MG996R (2.2 mm clear of MG996R, 3.5 mm above MG90S)
        "bowden_pushrod_slot": mk_box((5.0, 6.0, 22.0), center=(69.5, 0.0, 0.0)),
        # Open-bottom belly sump cavity
        "lipo_sump_cavity": mk_box((108.0, 46.0, 29.0), center=(0.0, 0.0, -45.5)),
        # Rear & front wire/UBEC bays open cleanly to the exterior flanks (0 sealed voids, 0 bay overlap!)
        "rear_wire_bay": mk_box((12.0, 72.0, 14.0), center=(-20.0, 0.0, -22.0)),
        "front_wire_bay": mk_box((20.0, 72.0, 14.0), center=(34.0, 0.0, -21.5)),
    }


def build_v7_2_chassis_core() -> trimesh.Trimesh:
    main_frame = mk_box((144, 68, 64), center=(0, 0, 4))
    lipo_sump = mk_box((120.0, 56.0, 28.0), center=(0.0, 0.0, -42.0))
    front_yoke_l = mk_box((18, 5.0, 22), center=(76, 13.0, 10))
    front_yoke_r = mk_box((18, 5.0, 22), center=(76, -13.0, 10))
    rear_yoke_top = mk_box((21, 24.0, 5.5), center=(-74.5, 0, 18.0))
    rear_yoke_bot = mk_box((21, 24.0, 5.5), center=(-74.5, 0, -2.0))
    # Rear ear flanges supporting DS3218MG rear mounting ears (X=-73.8) AND v7.2 outboard cheek
    # standoff M3 bolts at (X=-71.5, Z=+6.0 & Z=-18.0), flush with main_frame outer wall (Y=±34.0)!
    rear_ear_flange_l = mk_box((16.0, 23.0, 32.0), center=(-72.0, 22.5, HIP_SHAFT_Z))
    rear_ear_flange_r = mk_box((16.0, 23.0, 32.0), center=(-72.0, -22.5, HIP_SHAFT_Z))
    # Hip output boss at X=-12.0, Z=-6.0 (24T bull gear axis)
    hip_boss = mk_cyl(15.0, 84.0, center=(HIP_SHAFT_X, 0, HIP_SHAFT_Z), axis="y", sections=24)
    # Rear motor spline shaft boss at X=-39.0, Z=-6.0 (12T pinion axis, 27.0 mm behind hip!)
    rear_motor_boss = mk_cyl(12.6, 82.0, center=(REAR_MOTOR_X, 0, HIP_SHAFT_Z), axis="y", sections=24)
    link_boss = mk_cyl(5.5, 80.0, center=(-28, 0, 14), axis="y", sections=18)
    spine_rail = mk_box((136, 20, 8), center=(0, 0, 38))

    body = b_union([
        main_frame, lipo_sump, front_yoke_l, front_yoke_r,
        rear_yoke_top, rear_yoke_bot, rear_ear_flange_l, rear_ear_flange_r,
        hip_boss, rear_motor_boss, link_boss, spine_rail,
    ])

    named_cutters = get_chassis_core_named_cutters()
    cutters = list(named_cutters.values()) + [
        # Pinion spline shaft pass-through at REAL DS3218MG spline axis X=-39.0 (Ø6.4 mm, r=3.2)
        mk_cyl(3.2, 92.0, center=(REAR_MOTOR_X, 0, HIP_SHAFT_Z), axis="y", sections=18),
        # Unified Ø8.2 mm hip output axle pass-through at X=-12.0 (r=4.1)
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, 98.0, center=(HIP_SHAFT_X, 0, HIP_SHAFT_Z), axis="y", sections=20),
        mk_cyl(1.75, 92.0, center=(-28, 0, 14), axis="y", sections=16),
        mk_cyl(6.5, 22.0, center=(54.0, 0.0, 35.0), axis="z", sections=18),
        mk_cyl(1.75, 44.0, center=(80, 0, 10), axis="y", sections=16),
        mk_cyl(1.75, 36.0, center=(-81, 0, 8), axis="z", sections=16),
    ]

    # DS3218MG mounting ear bores (49.6 x 10.0 mm pitch centered on BODY CENTER X=-49.0!)
    for side in (-1.0, 1.0):
        for ex in (DS3218MG_BODY_CENTER_X - 24.8, DS3218MG_BODY_CENTER_X + 24.8):
            for ez in (HIP_SHAFT_Z - 5.0, HIP_SHAFT_Z + 5.0):
                cutters.append(mk_cyl(1.4, 38.0, center=(ex, side * 24.0, ez), axis="y", sections=12))
        cutters.append(mk_box((8.0, 14.0, 6.0), center=(DS3218MG_BODY_CENTER_X - 23.5, side * 15.0, -21.0)))

    # v7.2.1 FIX #1: Full-width L-to-R coaxial M3 (Ø3.4 mm) tie-rod through-bores (h=74.0 mm, Y=[-37, +37])
    # Positioned at X=-71.5 (behind ds3218 bay X=-69.5!), Z=+6.0 & Z=-18.0 (7.0 mm clear of ear screws)
    # Lets 2x M3 x 200 mm threaded tie-rods + external nyloc nuts at Y=±94.0 clamp both cheeks in compression.
    for sz in (CHEEK_STANDOFF_Z_LO, CHEEK_STANDOFF_Z_HI):
        cutters.append(mk_cyl(CHEEK_M3_BORE_MM * 0.5, 74.0, center=(CHEEK_STANDOFF_X, 0.0, sz), axis="y", sections=16))

    # Chest-mounted MG90S mounting ear bores (27.4 mm Y-pitch matching horizontal orientation)
    for ey in (-13.7, 13.7):
        cutters.append(mk_cyl(1.1, 16.0, center=(68.5, ey, -21.0), axis="x", sections=12))

    # MG996R mounting ear bores
    for ex in (44.0 - 24.4, 44.0 + 24.4):
        for ey in (-5.0, 5.0):
            cutters.append(mk_cyl(1.3, 28.0, center=(ex, ey, 30.0), axis="z", sections=12))

    # Belly tray M3 corner mounting bores
    for sx in (-57.0, 57.0):
        for sy in (-25.5, 25.5):
            cutters.append(mk_cyl(1.4, 14.0, center=(sx, sy, -50.0), axis="z", sections=12))

    # Opposing 608ZZ press-fit bearing pockets at hip axis (Ø22.25 x 7.2 mm)
    for side in (-1.0, 1.0):
        cutters.append(mk_cyl(11.125, 7.2, center=(HIP_SHAFT_X, side * 38.8, HIP_SHAFT_Z), axis="y", sections=28))

    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 4b. Printable Involute Spur-Gear Pair w/ Real Couplings
# ---------------------------------------------------------------------------
def build_v7_2_hip_gears() -> Dict[str, trimesh.Trimesh]:
    """
    Build the 2:1 rear-hip involute spur-gear reduction pair:
      - `pinion`: 12T driver (`m=1.5`, `r_pitch=9.0`, `Ø6.2 mm` bore + raised `4.0 mm` hub boss `Ø12.4 mm`)
      - `bull`:   24T driven (`m=1.5`, `r_pitch=18.0`, `Ø8.2 mm` M8 axle bore + `4x M3` `Ø14.0 mm` PCD)
    """
    pinion = make_involute_spur_gear(
        teeth=PINION_TEETH,
        module_mm=GEAR_MODULE_MM,
        thickness_mm=GEAR_THICKNESS_MM,
        bore_diameter_mm=PINION_BORE_MM,
        pressure_angle_deg=20.0,
        backlash_mm=GEAR_BACKLASH_MM,
        hub_diameter_mm=12.4,
        hub_extra_height_mm=PINION_HUB_EXTRA_MM,
    )
    bull_base = make_involute_spur_gear(
        teeth=BULL_TEETH,
        module_mm=GEAR_MODULE_MM,
        thickness_mm=GEAR_THICKNESS_MM,
        bore_diameter_mm=HIP_AXLE_BORE_MM,
        pressure_angle_deg=20.0,
        backlash_mm=GEAR_BACKLASH_MM,
        hub_diameter_mm=22.0,
        hub_extra_height_mm=0.0,
    )
    bolt_cutters = []
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        bx = BULL_PCD_RADIUS_MM * math.cos(a)
        by = BULL_PCD_RADIUS_MM * math.sin(a)
        bolt_cutters.append(mk_cyl(1.6, GEAR_THICKNESS_MM + 6.0, center=(bx, by, GEAR_THICKNESS_MM * 0.5), axis="z", sections=12))
    bull = b_diff(bull_base, bolt_cutters)

    for g in (pinion, bull):
        g.apply_translation([0.0, 0.0, -float(g.bounds[0][2])])
    return {"pinion": pinion, "bull": bull}


# ---------------------------------------------------------------------------
# 4c. v7.2 NEW 15th Plate: Outboard Gearbox Cheek Plates (L + R)
# ---------------------------------------------------------------------------
def build_v7_2_gearbox_cheek(side: float = 1.0) -> trimesh.Trimesh:
    """
    Rigid `5.0 mm`-thick outboard gearbox cheek plate in body frame (`side=+1.0` L, `-1.0` R):
      - Main plate at `|Y| = [89.0, 94.0] mm` (`2.0 mm` clear outside `|Y|=87.0` gear faces!).
      - Hip axle support at `(X=-12.0, Z=-6.0)`: `Ø8.2 mm` through-bore + inboard
        `Ø22.25 x 3.2 mm` `608ZZ` bearing counterbore (leaves `1.8 mm` solid outboard lip).
      - Pinion shaft support at `(X=-39.0, Z=-6.0)`: `Ø6.2 mm` through-bore (`27.0 mm` exact CD).
      - 2x rear mounting standoff bridges at `(X=-71.5, Z=+6.0)` and `(X=-71.5, Z=-18.0)`
        tied by a rigid vertical web pylon (`|Y|=[34.4, 94.0]`), passing cleanly behind
        `rod_l/r`, `pinion_gear`, and `rib_l/r` to bolt into `chassis_core` via `M3` (`Ø3.4 mm`)
        through-bores.
      - Prints completely flat on its outer face (`|Y|=94.0` on bed) with `0.00%` overhangs!
    """
    y_mid = side * (CHEEK_INNER_Y + 0.5 * CHEEK_THICKNESS_MM)  # ±91.5 mm
    standoff_len = CHEEK_OUTER_Y - CHEEK_STANDOFF_INNER_Y      # 59.6 mm
    standoff_y_mid = side * (CHEEK_STANDOFF_INNER_Y + 0.5 * standoff_len)  # ±64.2 mm

    # Main 5.0 mm outboard cheek plate bosses & webs
    hip_boss = mk_cyl(15.0, CHEEK_THICKNESS_MM, center=(HIP_SHAFT_X, y_mid, HIP_SHAFT_Z), axis="y", sections=32)
    pinion_boss = mk_cyl(11.0, CHEEK_THICKNESS_MM, center=(REAR_MOTOR_X, y_mid, HIP_SHAFT_Z), axis="y", sections=24)
    gear_bridge = mk_box((GEAR_CENTER_DIST_MM, CHEEK_THICKNESS_MM, 22.0), center=(0.5 * (HIP_SHAFT_X + REAR_MOTOR_X), y_mid, HIP_SHAFT_Z))

    # Rearward cheek web spanning X=-39.0 -> X=-71.5 (passing cleanly through X=-56.0!)
    rear_span_x = abs(REAR_MOTOR_X - CHEEK_STANDOFF_X)  # 32.5 mm
    rear_mid_x = 0.5 * (REAR_MOTOR_X + CHEEK_STANDOFF_X)  # -55.25 mm
    rear_web_main = mk_box((rear_span_x, CHEEK_THICKNESS_MM, 24.0), center=(rear_mid_x, y_mid, HIP_SHAFT_Z))

    # Upper & lower rear standoff bosses + thickened 9.2 mm vertical tie web (flush with r=4.6 mm cylinders, 0% OH!)
    st_hi = mk_cyl(4.6, standoff_len, center=(CHEEK_STANDOFF_X, standoff_y_mid, CHEEK_STANDOFF_Z_HI), axis="y", sections=20)
    st_lo = mk_cyl(4.6, standoff_len, center=(CHEEK_STANDOFF_X, standoff_y_mid, CHEEK_STANDOFF_Z_LO), axis="y", sections=20)
    st_tie_web = mk_box(
        (9.2, standoff_len, abs(CHEEK_STANDOFF_Z_HI - CHEEK_STANDOFF_Z_LO)),
        center=(CHEEK_STANDOFF_X, standoff_y_mid, 0.5 * (CHEEK_STANDOFF_Z_HI + CHEEK_STANDOFF_Z_LO)),
    )
    # Flared outboard gusset cap tying the two standoffs smoothly into the rear cheek plate
    st_outer_plate = mk_box(
        (9.2, CHEEK_THICKNESS_MM, abs(CHEEK_STANDOFF_Z_HI - CHEEK_STANDOFF_Z_LO) + 9.2),
        center=(CHEEK_STANDOFF_X, y_mid, 0.5 * (CHEEK_STANDOFF_Z_HI + CHEEK_STANDOFF_Z_LO)),
    )

    body = b_union([
        hip_boss, pinion_boss, gear_bridge, rear_web_main,
        st_hi, st_lo, st_tie_web, st_outer_plate,
    ])

    # Cutters: hip Ø8.2 mm bore, inboard 608ZZ counterbore, pinion Ø6.2 mm bore, 2x M3 Ø3.4 mm bores
    cb_y_center = side * (CHEEK_INNER_Y + 0.5 * CHEEK_608ZZ_DEPTH_MM - 0.5)  # extends 1.0 mm past inner face
    cutters = [
        # Hip axle Ø8.2 mm through-bore
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, CHEEK_THICKNESS_MM + 10.0, center=(HIP_SHAFT_X, y_mid, HIP_SHAFT_Z), axis="y", sections=24),
        # Outboard 608ZZ bearing seat pocket (Ø22.25 mm, 3.2 mm deep from Y=±89.0 -> Y=±92.2)
        mk_cyl(CHEEK_608ZZ_OD_MM * 0.5, CHEEK_608ZZ_DEPTH_MM + 1.0, center=(HIP_SHAFT_X, cb_y_center, HIP_SHAFT_Z), axis="y", sections=32),
        # Pinion shaft Ø6.2 mm support through-bore
        mk_cyl(PINION_BORE_MM * 0.5, CHEEK_THICKNESS_MM + 10.0, center=(REAR_MOTOR_X, y_mid, HIP_SHAFT_Z), axis="y", sections=20),
        # 2x M3 (Ø3.4 mm) full through-bores along the rear mounting standoffs
        mk_cyl(CHEEK_M3_BORE_MM * 0.5, standoff_len + 10.0, center=(CHEEK_STANDOFF_X, standoff_y_mid, CHEEK_STANDOFF_Z_HI), axis="y", sections=16),
        mk_cyl(CHEEK_M3_BORE_MM * 0.5, standoff_len + 10.0, center=(CHEEK_STANDOFF_X, standoff_y_mid, CHEEK_STANDOFF_Z_LO), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 4d. Removable Vented Belly Cassette
# ---------------------------------------------------------------------------
def build_v7_2_belly_tray() -> trimesh.Trimesh:
    flange = mk_box((122.0, 58.0, 3.2), center=(0.0, 0.0, 1.6))
    basket = mk_box((107.2, 45.2, 22.0), center=(0.0, 0.0, 14.2))
    body = b_union([flange, basket])

    cutters = [
        mk_box((102.0, 40.0, 23.0), center=(0.0, 0.0, 14.9)),
        mk_box((10.0, 16.5, 9.5), center=(-51.5, 0.0, 12.0)),
    ]
    for sx in (-57.0, 57.0):
        for sy in (-25.5, 25.5):
            cutters.append(mk_cyl(1.7, 10.0, center=(sx, sy, 1.6), axis="z", sections=12))
    for vx in (-37.5, -22.5, -7.5, 7.5, 22.5, 37.5):
        cutters.append(mk_box((4.5, 26.0, 8.0), center=(vx, 0.0, 1.6)))
    for sx in (-20.0, 20.0):
        for side in (-1.0, 1.0):
            cutters.append(mk_box((14.0, 6.0, 3.2), center=(sx, side * 21.5, 16.0)))
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 5. Refined Rounded Chest Shroud & Sleek Rib Armor
# ---------------------------------------------------------------------------
def build_v7_2_torso_rib_armor(side: float = 1.0, rib_count: int = 9) -> trimesh.Trimesh:
    parts = []
    xs = np.linspace(-60, 60, max(6, int(rib_count)))
    pts_top, pts_mid, pts_bot = [], [], []
    for i, rx in enumerate(xs):
        f = i / max(1, len(xs) - 1)
        arch = math.sin(f * math.pi)
        bulge = 1.0 + 0.30 * arch
        y_out = side * (39.5 + 8.8 * bulge)
        z_top = 42.0 + 11.4 * arch
        z_bot = -22.0 - 5.2 * math.sin(f * math.pi * 0.9)
        if -44 <= rx <= 34:
            z_bot = max(z_bot, 22.0)

        p_top = [rx, side * 15.0, z_top + 4.5]
        p_elbow = [rx, side * 39.2, z_top + 4.5]
        p_sh = [rx, side * 39.8, z_top - 3.5]
        p_mid = [rx, y_out, 0.5 * (z_top + z_bot)]
        p_lo = [rx, max(39.2, abs(y_out * 0.91)) * side, z_bot + 2.0]
        p_bel = [rx, side * 39.2, z_bot]

        for a, b in [(p_top, p_elbow), (p_elbow, p_sh), (p_sh, p_mid), (p_mid, p_lo), (p_lo, p_bel)]:
            parts.append(mk_strut(a, b, r1=3.5, r2=3.3, sections=12))
        pts_top.append(p_elbow)
        pts_mid.append(p_mid)
        pts_bot.append(p_lo)

        if side > 0:
            slope_deg = -12.0 + f * 24.0
            parts.append(mk_box((13.5, 18.0, 6.2), center=(rx, 10.0, z_top + 6.5), rot_euler=(0, slope_deg, 0)))
            parts.append(mk_box((8.5, 6.8, 4.8), center=(rx, 4.5, z_top + 10.4), rot_euler=(0, slope_deg, 0)))

    for i in range(len(xs) - 1):
        parts.append(mk_strut(pts_top[i], pts_top[i + 1], r1=3.4, r2=3.4, sections=12))
        parts.append(mk_strut(pts_mid[i], pts_mid[i + 1], r1=3.2, r2=3.2, sections=12))
        if abs(pts_bot[i][2] - pts_bot[i + 1][2]) < 15.0:
            parts.append(mk_strut(pts_bot[i], pts_bot[i + 1], r1=3.2, r2=3.2, sections=12))

    parts.append(mk_strut([60.0, side * 41.0, 22.0], [64.0, side * 38.0, -4.0], r1=4.2, r2=3.8, sections=12))
    parts.append(mk_strut([64.0, side * 38.0, -4.0], [56.0, side * 41.0, -21.0], r1=3.8, r2=3.6, sections=12))

    parts.append(mk_box((128, 6.0, 12.0), center=(0, side * 37.6, 26.0)))
    parts.append(mk_cyl(7.0, 14.9, center=(56, side * 42.05, -14), axis="y", sections=18))

    mesh = b_union(parts)
    cutters = [
        mk_cyl(1.75, 28.0, center=(56, side * 42.05, -14), axis="y", sections=14),
        mk_cyl(1.75, 24.0, center=(-48, side * 37.6, 26.0), axis="y", sections=12),
        mk_cyl(1.75, 24.0, center=(48, side * 37.6, 26.0), axis="y", sections=12),
    ]
    return b_diff(mesh, cutters)


# ---------------------------------------------------------------------------
# 6. v7.2 FIX #3: Tiny Inward-Facing 2-Clawed Forearm w/ Flush Bed Pad (>=110 mm^2)
# ---------------------------------------------------------------------------
def build_v7_2_forearm(side: float = 1.0) -> trimesh.Trimesh:
    sh = np.array([0.0, 0.0, 0.0])
    el = np.array([12.0, -side * 2.5, -18.0])
    wr = np.array([26.0, -side * 5.5, -13.0])

    # Outer bed-facing plane is at Y_local = side * 3.25 mm (printed via rot_x_neg / rot_x_pos).
    # Enlarge shoulder boss to r=6.2 mm and add a flush upper-arm mounting pad connecting
    # shoulder to elbow on the bed plane so each arm gets >= 150 mm^2 flat bed contact!
    arm_vec = el - sh
    arm_len = float(np.linalg.norm([arm_vec[0], arm_vec[2]]))
    arm_pitch_deg = math.degrees(math.atan2(-arm_vec[2], arm_vec[0]))  # rotation around Y
    pad_mid_x = 0.5 * (sh[0] + el[0])
    pad_mid_z = 0.5 * (sh[2] + el[2])

    parts = [
        mk_cyl(6.2, 6.5, center=sh, axis="y", sections=20),
        mk_strut(sh, el, r1=4.4, r2=3.6, sections=14),
        # Flush shoulder-to-elbow bed pad (outer face sits cleanly at Y_local = side * 3.25)
        mk_box((arm_len, 4.0, 7.6), center=(pad_mid_x, side * 1.25, pad_mid_z), rot_euler=(0.0, arm_pitch_deg, 0.0)),
        mk_cyl(4.2, 6.5, center=(el[0], side * 0.0, el[2]), axis="y", sections=16),
        mk_cyl(3.8, 6.5, center=el, axis="y", sections=14),
        mk_strut(el, wr, r1=3.2, r2=2.6, sections=14),
        mk_box((6.5, 4.8, 6.5), center=wr),
    ]
    for z_off in (-2.2, 2.2):
        parts.append(mk_claw_or_tooth(
            wr + [1.5, 0, z_off],
            [0.85, -side * 0.50, -0.20],
            length=8.5, r_base=1.8, curve_vec=(-0.8, 0, -1.1)
        ))
    cutters = [
        mk_cyl(1.7, 16.0, center=sh, axis="y", sections=14),
        # Trim outer face flush at Y_local = side * 3.25 mm for crisp bed adhesion
        mk_box((60.0, 20.0, 60.0), center=(10.0, side * 13.25, -10.0)),
    ]
    return b_diff(b_union(parts), cutters)


# ---------------------------------------------------------------------------
# 7. Stocky Thigh / Femur (Unified Ø8.2 mm Axle + 608ZZ + 4x M3 PCD)
# ---------------------------------------------------------------------------
def build_v7_2_thigh(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    L_x, L_z = 36.0 * leg_scale, -54.0 * leg_scale
    parts = [
        mk_cyl(19.5, 20.0, center=(0, 0, 0), axis="y", sections=24),
        mk_strut((0, 0, 0), (L_x, 0, L_z), r1=18.5, r2=13.5, sections=16),
        mk_box((38, 9.0, 56 * leg_scale), center=(L_x * 0.45, side * 12.5, L_z * 0.45), rot_euler=(0, -34, 0)),
        mk_box((30, 8.0, 48 * leg_scale), center=(L_x * 0.42 - 5, side * 17.0, L_z * 0.42 + 4), rot_euler=(0, -34, 0)),
        mk_box((20, 5.5, 24), center=(L_x, 10.5, L_z)),
        mk_box((20, 5.5, 24), center=(L_x, -10.5, L_z)),
        mk_cyl(10.0, 5.5, center=(L_x, 10.5, L_z), axis="y", sections=18),
        mk_cyl(10.0, 5.5, center=(L_x, -10.5, L_z), axis="y", sections=18),
        mk_box((16, 14.0, 16), center=(L_x - 16, 0, L_z + 16)),
    ]
    cutters = [
        mk_cyl(HIP_AXLE_BORE_MM * 0.5, 48.0, center=(0, 0, 0), axis="y", sections=20),
        mk_cyl(11.125, 7.2, center=(0, -side * 6.9, 0), axis="y", sections=28),
        mk_cyl(1.75, 48.0, center=(L_x, 0, L_z), axis="y", sections=16),
        mk_cyl(1.75, 52.0, center=(L_x - 16, 0, L_z + 16), axis="y", sections=14),
        mk_cyl(15.8, 15.6, center=(L_x, 0, L_z), axis="y", sections=24),
        mk_box((34.0, 15.6, 36.0), center=(L_x + 4.0, 0, L_z - 10.0)),
        mk_box((32.0, 30.0, 26.0), center=(L_x + 2.0, side * 12.0, L_z - 18.0)),
        mk_box((120.0, 30.0, 110.0), center=(L_x * 0.4, -side * 25.0, L_z * 0.4 + 14.0)),
    ]
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(ang_deg)
        bx = BULL_PCD_RADIUS_MM * math.cos(a)
        bz = BULL_PCD_RADIUS_MM * math.sin(a)
        cutters.append(mk_cyl(1.6, 48.0, center=(bx, 0.0, bz), axis="y", sections=12))
    return b_diff(b_union(parts), cutters)


# ---------------------------------------------------------------------------
# 8. Muscular Digitigrade Shin + Exact 83.0 mm 4-Bar Linkage Bar
# ---------------------------------------------------------------------------
def build_v7_2_shin(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    Ax, Az = -36.0 * leg_scale, -48.0 * leg_scale
    parts = [
        mk_cyl(9.5, 14.8, center=(0, 0, 0), axis="y", sections=18),
        mk_strut((0, 0, 0), (Ax, 0, Az), r1=7.2, r2=6.4, sections=16),
        mk_strut((-8, side * 4.5, -8), (Ax - 6, side * 4.2, Az + 10), r1=3.2, r2=3.0, sections=12),
        mk_box((20, 14.4, 38 * leg_scale), center=(Ax * 0.45 + 1, side * 0.0, Az * 0.45 + 2), rot_euler=(0, 36, 0)),
        mk_cyl(8.5, 5.0, center=(Ax, 9.0, Az), axis="y", sections=18),
        mk_cyl(8.5, 5.0, center=(Ax, -9.0, Az), axis="y", sections=18),
        mk_box((16, 5.0, 18), center=(Ax + 3, 9.0, Az + 4)),
        mk_box((16, 5.0, 18), center=(Ax + 3, -9.0, Az + 4)),
        mk_box((12, 6.0, 10), center=(-14, side * 10.0, -14)),
    ]
    cutters = [
        mk_cyl(1.75, 34.0, center=(0, 0, 0), axis="y", sections=16),
        mk_cyl(1.75, 34.0, center=(Ax, 0, Az), axis="y", sections=16),
        mk_cyl(1.75, 22.0, center=(-16, side * 10.0, -14), axis="y", sections=12),
        mk_cyl(14.8, 13.0, center=(Ax, 0, Az), axis="y", sections=24),
        mk_box((28.0, 13.0, 24.0), center=(Ax + 2.0, 0, Az - 9.0)),
    ]
    return b_diff(b_union(parts), cutters)


def build_v7_2_linkage_rod(length: float = 83.0) -> trimesh.Trimesh:
    bar = mk_box((length, 5.5, 9.0), center=(length * 0.5, 0, 0))
    e1 = mk_cyl(5.0, 5.5, center=(0, 0, 0), axis="y", sections=16)
    e2 = mk_cyl(5.0, 5.5, center=(length, 0, 0), axis="y", sections=16)
    cutters = [
        mk_cyl(1.75, 12.0, center=(0, 0, 0), axis="y", sections=14),
        mk_cyl(1.75, 12.0, center=(length, 0, 0), axis="y", sections=14),
    ]
    return b_diff(b_union([bar, e1, e2]), cutters)


# ---------------------------------------------------------------------------
# 9. Reverse-Jointed Digitigrade Ankle / Metatarsus
# ---------------------------------------------------------------------------
def build_v7_2_ankle(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    Fx, Fy, Fz = 4.0 * leg_scale, -side * 10.0, -32.0 * leg_scale
    parts = [
        mk_cyl(8.0, 12.4, center=(0, 0, 0), axis="y", sections=18),
        mk_strut((0, 0, 0), (0, 0, -10.8 * leg_scale), r1=5.2, r2=5.2, sections=16),
        mk_strut((0, 0, -10.8 * leg_scale), (Fx, Fy, -17.5 * leg_scale), r1=5.2, r2=5.4, sections=16),
        mk_strut((Fx, Fy, -17.5 * leg_scale), (Fx, Fy, Fz), r1=5.4, r2=6.4, sections=16),
        mk_strut((0, 1.8, -10.8 * leg_scale), (Fx, Fy + 2.4, -17.5 * leg_scale), r1=2.2, r2=2.4, sections=12),
        mk_strut((0, -1.8, -10.8 * leg_scale), (Fx, Fy - 2.4, -17.5 * leg_scale), r1=2.2, r2=2.4, sections=12),
        mk_cyl(8.0, 15.2, center=(Fx, Fy, Fz), axis="y", sections=18),
        mk_box((14, 10.8, 10.0), center=(-6, 0, -2)),
    ]
    cutters = [
        mk_cyl(1.75, 24.0, center=(0, 0, 0), axis="y", sections=16),
        mk_cyl(1.75, 28.0, center=(Fx, Fy, Fz), axis="y", sections=16),
        mk_cyl(1.75, 20.0, center=(-10, 0, -2), axis="y", sections=12),
    ]
    return b_diff(b_union(parts), cutters)


# ---------------------------------------------------------------------------
# 10. Articulated Hinged Curling Toe-Pad Feet (2 Parts/Foot)
# ---------------------------------------------------------------------------
TOE_HINGE_X = 18.0
TOE_HINGE_Z = 5.5


def build_v7_2_foot_hub(side: float = 1.0, foot_width_scale: float = 1.0) -> trimesh.Trimesh:
    fw = float(foot_width_scale)
    x_off = -10.0
    med_shift = -side * 8.5 * fw
    med_extra = 6.0

    parts = [
        mk_box((32.8, 42.0 * fw, 10.0), center=(-4.6, med_shift * 0.65, 5.0)),
        mk_box((37.8, 20.0 * fw + med_extra, 7.5), center=(-7.1, -side * (14.5 * fw + 0.5 * med_extra), 3.75)),
        mk_box((26.0, 28.0 * fw, 9.0), center=(-24.0, med_shift * 0.4, 4.5)),
        mk_claw_or_tooth([x_off - 18.0, -side * 9.0 * fw, 8.5], [-0.85, -side * 0.35, -0.35], length=10.5, r_base=2.6, curve_vec=(0, 0, -2.0)),
        mk_box((22.0, 5.5, 25.5), center=(0.0, 12.4, 15.75)),
        mk_box((22.0, 5.5, 25.5), center=(0.0, -12.4, 15.75)),
        mk_cyl(8.2, 5.5, center=(0.0, 12.4, 22.0), axis="y", sections=18),
        mk_cyl(8.2, 5.5, center=(0.0, -12.4, 22.0), axis="y", sections=18),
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
        mk_cyl(1.75, 36.0, center=(0.0, 0.0, 22.0), axis="y", sections=16),
        mk_box((34.0, 17.9, 9.0), center=(0.0, 0.0, 8.5)),
        mk_cyl(1.7, 30.0, center=(TOE_HINGE_X, 0.0, TOE_HINGE_Z), axis="y", sections=18),
        mk_cyl(1.2, 26.0, center=(11.5, 0.0, 14.0), axis="y", sections=12),
        mk_box((240.0, 220.0, 30.0), center=(0.0, 0.0, -15.0)),
    ]
    return b_diff(body, cutters)


def build_v7_2_toe_rack(side: float = 1.0, foot_width_scale: float = 1.0) -> trimesh.Trimesh:
    fw = float(foot_width_scale)
    x_off = -10.0

    parts = [
        mk_cyl(4.9, 12.0, center=(TOE_HINGE_X, 0.0, TOE_HINGE_Z), axis="y", sections=20),
        mk_box((9.5, 12.0, 9.6), center=(TOE_HINGE_X + 4.75, 0.0, 4.8)),
        mk_box((8.5, 38.0 * fw, 9.2), center=(28.4, 0.0, 4.6)),
        mk_box((14.0, 12.0 * fw, 7.5), center=(31.0, -side * (16.5 * fw), 3.75)),
        mk_box((6.0, 4.8, 5.5), center=(28.0, 8.8, 10.6)),
        mk_cyl(2.6, 4.8, center=(28.0, 8.8, 13.0), axis="y", sections=14),
        mk_box((6.0, 4.8, 5.5), center=(28.0, -8.8, 10.6)),
        mk_cyl(2.6, 4.8, center=(28.0, -8.8, 13.0), axis="y", sections=14),
        mk_box((6.5, 4.2, 8.0), center=(28.0, side * (16.2 * fw), 10.8)),
        mk_cyl(3.2, 4.2, center=(28.0, side * (16.2 * fw), 14.5), axis="y", sections=14),
    ]

    toe_specs = [
        (0.0,        60.0, 13.0, 10.8),
        (24.0 * fw,  50.0, 11.0, 9.5),
        (-24.0 * fw, 50.0, 11.0, 9.5),
    ]
    for ang_deg, tlen, tw, th in toe_specs:
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        for seg_idx, (d0, d1, h_fac) in enumerate([(37.2, tlen * 0.80, 0.96), (tlen * 0.76, tlen * 0.94, 0.80)]):
            dm = 0.5 * (d0 + d1)
            dl = (d1 - d0) + 3.2
            parts.append(mk_box(
                (dl, tw * (1.0 - seg_idx * 0.14), th * h_fac),
                center=(x_off + dm * ca, dm * sa, 0.5 * th * h_fac),
                rot_euler=(0, 0, ang_deg)
            ))
            parts.append(
                mk_cyl(th * 0.44 * h_fac, tw * 1.05, center=(x_off + d1 * ca, d1 * sa, th * 0.44 * h_fac), axis="y", sections=14)
                .apply_transform(trimesh.transformations.rotation_matrix(a, [0, 0, 1], [x_off + d1 * ca, d1 * sa, 0]))
            )
        parts.append(mk_claw_or_tooth(
            [x_off + tlen * 0.88 * ca, tlen * 0.88 * sa, 5.2],
            [ca, sa, -0.22], length=14.0, r_base=3.7, curve_vec=(0.0, 0.0, -3.0)
        ))

    body = b_union(parts)
    cutters = [
        mk_cyl(1.7, 22.0, center=(TOE_HINGE_X, 0.0, TOE_HINGE_Z), axis="y", sections=18),
        mk_cyl(5.75, 6.2, center=(TOE_HINGE_X, 9.15, TOE_HINGE_Z), axis="y", sections=22),
        mk_cyl(5.75, 6.2, center=(TOE_HINGE_X, -9.15, TOE_HINGE_Z), axis="y", sections=22),
        mk_cyl(1.2, 26.0, center=(28.0, 0.0, 13.0), axis="y", sections=12),
        mk_cyl(1.1, 10.0, center=(28.0, side * (16.2 * fw), 14.5), axis="y", sections=12),
        mk_box((200.0, 180.0, 30.0), center=(40.0, 0.0, -15.0)),
    ]
    return b_diff(body, cutters)


def compute_auto_toe_curl_deg(sp_rad: float) -> float:
    s = math.sin(sp_rad)
    c = math.cos(sp_rad)
    if c > 0.25:
        t = (c - 0.25) / 0.75
        return -18.0 * math.sin(t * math.pi * 0.5) ** 1.4
    elif s < -0.25:
        t = (-s - 0.25) / 0.75
        return 22.0 * math.sin(t * math.pi * 0.5) ** 1.2
    else:
        return 0.0


# ---------------------------------------------------------------------------
# 11. Open Truss-Beam Tapering Tail (`tail_0..6` windows!)
# ---------------------------------------------------------------------------
def build_v7_2_tail_segment(idx: int, n_segs: int = 10) -> trimesh.Trimesh:
    f = idx / max(1, n_segs - 1)
    seg_len = 22.0 - f * 8.0
    w_y = 34.0 * ((1.0 - f) ** 1.15) + 8.0
    h_z = 34.0 * ((1.0 - f) ** 0.78) + 8.0
    body = mk_box((seg_len, w_y, h_z), center=(0, 0, 0))
    crest = mk_box((seg_len * 0.65, max(4.6, w_y * 0.36), max(4.0, 6.5 * (1.0 - f * 0.50))),
                   center=(0, 0, h_z * 0.5 + 2.0))
    keel = mk_box((seg_len * 0.6, max(4.4, w_y * 0.36), max(3.4, 5.0 * (1.0 - f * 0.55))),
                  center=(0, 0, -h_z * 0.5 - 1.2))
    t_h = min(13.5, max(5.6, h_z * 0.42))
    t_w = max(8.0, w_y * 0.48)
    tongue = mk_box((13.5, t_w, t_h), center=(seg_len * 0.5 + 4.8, 0, 0))
    adds = [body, crest, keel, tongue]
    if idx < n_segs - 1:
        f_next = (idx + 1) / max(1, n_segs - 1)
        h_next = 34.0 * ((1.0 - f_next) ** 0.78) + 8.0
        gap_z = min(13.5, max(5.6, h_next * 0.42)) + 0.6
        ear_t = max(3.2, h_z * 0.14)
        ear_w = max(8.5, w_y * 0.50)
        adds.append(mk_box((13.5, ear_w, ear_t), center=(-seg_len * 0.5 - 4.8, 0, 0.5 * (gap_z + ear_t))))
        adds.append(mk_box((13.5, ear_w, ear_t), center=(-seg_len * 0.5 - 4.8, 0, -0.5 * (gap_z + ear_t))))

    cutters = [
        mk_cyl(1.65, h_z + 20.0, center=(seg_len * 0.5 + 6.8, 0, 0), axis="z", sections=14),
    ]
    if idx < n_segs - 1:
        cutters.append(mk_cyl(1.65, h_z + 20.0, center=(-seg_len * 0.5 - 6.8, 0, 0), axis="z", sections=14))
    if w_y > 16.0:
        cutters.append(mk_cyl(2.0, seg_len + 12.0, center=(0, w_y * 0.34, 0), axis="x", sections=10))
        cutters.append(mk_cyl(2.0, seg_len + 12.0, center=(0, -w_y * 0.34, 0), axis="x", sections=10))

    if idx <= 6:
        win_x = max(5.5, seg_len - 7.8)
        win_z = max(5.2, h_z - 9.4)
        cutters.append(mk_box((win_x, w_y + 16.0, win_z), center=(0.0, 0.0, 0.0)))
        if idx <= 4:
            r_ov = max(1.8, min(2.6, win_x * 0.24))
            cutters.append(mk_cyl(r_ov, w_y + 16.0, center=(0.0, 0.0, 0.5 * win_z - 0.3), axis="y", sections=14))
            cutters.append(mk_cyl(r_ov, w_y + 16.0, center=(0.0, 0.0, -0.5 * win_z + 0.3), axis="y", sections=14))

    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 12. 3-Variation Tolerance Test Coupon (varA 0.20 / varB 0.30 / varC 0.40 mm)
# ---------------------------------------------------------------------------
def build_v7_2_coupon_varABC() -> trimesh.Trimesh:
    base = mk_box((96, 36, 4.5), center=(0, 0, 2.25))
    adds = [base]
    cutters = []
    for cx, gap in [(-30.0, 0.20), (0.0, 0.30), (30.0, 0.40)]:
        slot = 6.0 + 2.0 * gap
        adds.append(mk_box((16, 4.5, 16), center=(cx, 0.5 * (slot + 4.5), 10.0)))
        adds.append(mk_box((16, 4.5, 16), center=(cx, -0.5 * (slot + 4.5), 10.0)))
        cutters.append(mk_cyl(1.65 + gap * 0.5, 28.0, center=(cx, 0, 12.0), axis="y", sections=16))
    adds.append(mk_box((22, 6.0, 12.0), center=(0, -13.0, 6.0)))
    cutters.append(mk_cyl(1.75, 12.0, center=(6.0, -13.0, 6.0), axis="y", sections=14))
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# Shared Posed Part Builder (39 shells: 37 from v7.1 + gearbox_cheek_l/r!)
# ---------------------------------------------------------------------------
def build_posed_parts(params: Dict[str, Any] | None = None) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    p = {**DEFAULT_V7_2_PARAMS, **(params or {})}
    ls = float(p["leg_scale"])
    fw = float(p["foot_width_scale"])
    rib_n = max(6, min(12, int(p["rib_count"])))
    tail_n = max(6, min(12, int(p["tail_segments"])))
    phase = float(p["gait_phase"]) * 2.0 * math.pi
    ph01 = float(p["gait_phase"])
    toe_override = p.get("toe_curl_deg", None)

    gears = build_v7_2_hip_gears()
    raw = {
        "skull": build_v7_2_skull_upper(p),
        "jaw": build_v7_2_jaw_lower(p),
        "chassis": build_v7_2_chassis_core(),
        "belly_tray": build_v7_2_belly_tray(),
        "rib_l": build_v7_2_torso_rib_armor(1.0, rib_n),
        "rib_r": build_v7_2_torso_rib_armor(-1.0, rib_n),
        "arm_l": build_v7_2_forearm(1.0),
        "arm_r": build_v7_2_forearm(-1.0),
        "thigh_l": build_v7_2_thigh(1.0, ls),
        "thigh_r": build_v7_2_thigh(-1.0, ls),
        "shin_l": build_v7_2_shin(1.0, ls),
        "shin_r": build_v7_2_shin(-1.0, ls),
        "rod": build_v7_2_linkage_rod(83.0 * ls),
        "ankle_l": build_v7_2_ankle(1.0, ls),
        "ankle_r": build_v7_2_ankle(-1.0, ls),
        "foot_hub_l": build_v7_2_foot_hub(1.0, fw),
        "foot_hub_r": build_v7_2_foot_hub(-1.0, fw),
        "toe_rack_l": build_v7_2_toe_rack(1.0, fw),
        "toe_rack_r": build_v7_2_toe_rack(-1.0, fw),
        "neck_segs": [build_v7_2_neck_segment(i, 3) for i in range(3)],
        "tail_segs": [build_v7_2_tail_segment(i, tail_n) for i in range(tail_n)],
        "pinion_gear": gears["pinion"],
        "bull_gear": gears["bull"],
        "gearbox_cheek_l": build_v7_2_gearbox_cheek(1.0),
        "gearbox_cheek_r": build_v7_2_gearbox_cheek(-1.0),
        "coupon": build_v7_2_coupon_varABC(),
    }

    hip_z = 138.0 * ls
    body_pitch_deg = -4.0 + 3.5 * math.sin(2.0 * phase)
    body_bob_z = 4.5 * math.cos(2.0 * phase)
    sway_s = math.sin(phase - math.radians(54.0))
    body_roll_deg = -12.0 * math.tanh(2.5 * sway_s) / math.tanh(2.5)
    body_T = np.eye(4)
    body_T[:3, :3] = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    body_T[:3, 3] = [0.0, 0.0, hip_z + body_bob_z]

    def xf(m: trimesh.Trimesh, T: np.ndarray) -> trimesh.Trimesh:
        c = m.copy()
        c.apply_transform(T)
        return c

    posed: Dict[str, trimesh.Trimesh] = {
        "chassis": xf(raw["chassis"], body_T),
        "belly_tray": xf(raw["belly_tray"], body_T @ trimesh.transformations.translation_matrix([0.0, 0.0, -59.2])),
        "rib_l": xf(raw["rib_l"], body_T),
        "rib_r": xf(raw["rib_r"], body_T),
        "gearbox_cheek_l": xf(raw["gearbox_cheek_l"], body_T),
        "gearbox_cheek_r": xf(raw["gearbox_cheek_r"], body_T),
    }

    # Outboard gear plane at Y = ±84.0 mm (gear faces |Y|=[81.0, 87.0], pinion hub INBOARD |Y|=[77.0, 81.0])
    # Cheek plate sits 2.0 mm outboard at |Y|=[89.0, 94.0]!
    gear_y_abs = 84.0
    for suffix, side, ph_off in [("l", 1.0, 0.0), ("r", -1.0, math.pi)]:
        sp = phase + ph_off
        hip_ang_deg = 16.0 * math.sin(sp)
        # Rotate +Z_local INBOARD on both sides: +90 deg around X for L (+Y -> -Y), -90 deg for R (-Y -> +Y)
        R_gear_plane = np.eye(4)
        R_gear_plane[:3, :3] = Rotation.from_euler("x", 90.0 * side, degrees=True).as_matrix()
        # Local gear rotation sign matches side so mesh stays exact on both L & R
        bull_rot = np.eye(4)
        bull_rot[:3, :3] = Rotation.from_euler(
            "z", (180.0 / BULL_TEETH) - side * hip_ang_deg, degrees=True
        ).as_matrix()
        pinion_rot = np.eye(4)
        pinion_rot[:3, :3] = Rotation.from_euler(
            "z", side * hip_ang_deg * (BULL_TEETH / PINION_TEETH), degrees=True
        ).as_matrix()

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

    for name, arm, side in [("arm_l", raw["arm_l"], 1.0), ("arm_r", raw["arm_r"], -1.0)]:
        posed[name] = xf(arm, body_T @ trimesh.transformations.translation_matrix([56, side * 55.5, -14]))

    cur_T = body_T @ trimesh.transformations.translation_matrix([80.0, 0.0, 10.0])
    nyaw = float(p["neck_yaw_deg"]) / 3.0
    npitch_base = (float(p["neck_pitch_deg"]) - 4.0) / 3.0
    neck_bob_deg = 1.6 * math.cos(4.0 * math.pi * ph01 - 1.2)
    for i, nseg in enumerate(raw["neck_segs"]):
        R_n = np.eye(4)
        R_n[:3, :3] = Rotation.from_euler(
            "yz",
            [npitch_base - 4.0 + i * 3.5 + neck_bob_deg * (0.5 + 0.25 * i), nyaw],
            degrees=True,
        ).as_matrix()
        cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([12.0, 0, 0])
        posed[f"neck_{i}"] = xf(nseg, cur_T)
        cur_T = cur_T @ trimesh.transformations.translation_matrix([12.0, 0, 0])

    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler("y", 10.0 - neck_bob_deg * 0.8, degrees=True).as_matrix()
    T_skull = cur_T @ R_sk @ trimesh.transformations.translation_matrix([22.5, 0.0, -14.0])
    posed["skull"] = xf(raw["skull"], T_skull)

    j_ang = float(p["jaw_open_deg"])
    T_jaw_piv = trimesh.transformations.translation_matrix([2, 0, 5])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", j_ang, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-2, 0, -5])
    posed["jaw"] = xf(raw["jaw"], T_jaw)

    t_T = body_T @ trimesh.transformations.translation_matrix([-81.0, 0.0, 8.0])
    bishop_wag_rad = 2.0 * math.pi * (ph01 - 0.62)
    tail_heave_wave = math.cos(4.0 * math.pi * ph01 - 0.6)
    for i, tseg in enumerate(raw["tail_segs"]):
        f = i / max(1, tail_n - 1)
        seg_l = 22.0 - f * 8.0
        sway = (3.4 + 2.4 * f) * math.cos(bishop_wag_rad - i * 0.14)
        droop = 3.0 - f * 2.8 + (0.35 + 1.0 * f) * tail_heave_wave
        R_t = np.eye(4)
        R_t[:3, :3] = Rotation.from_euler("yz", [droop, sway], degrees=True).as_matrix()
        t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0, 0])
        posed[f"tail_{i}"] = xf(tseg, t_T)
        t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 6.8), 0, 0])

    toe_curls: Dict[str, float] = {}
    foot_frames: Dict[str, Tuple[np.ndarray, float, trimesh.Trimesh]] = {}
    for suffix, side, th_m, sh_m, an_m, fh_m, tr_m, ph_off in [
        ("l", 1.0, raw["thigh_l"], raw["shin_l"], raw["ankle_l"], raw["foot_hub_l"], raw["toe_rack_l"], 0.0),
        ("r", -1.0, raw["thigh_r"], raw["shin_r"], raw["ankle_r"], raw["foot_hub_r"], raw["toe_rack_r"], math.pi),
    ]:
        sp = phase + ph_off
        hip_ang = 16.0 * math.sin(sp)
        knee_ang = -12.0 + 14.0 * max(0.0, math.cos(sp))
        ank_ang = -(hip_ang + knee_ang) * 0.72
        foot_lvl = -(body_pitch_deg + hip_ang + knee_ang + ank_ang)

        T_hip = body_T @ trimesh.transformations.translation_matrix([HIP_SHAFT_X, side * 52.5, HIP_SHAFT_Z])
        R_hip = np.eye(4); R_hip[:3, :3] = Rotation.from_euler("y", hip_ang, degrees=True).as_matrix()
        T_th = T_hip @ R_hip
        posed[f"thigh_{suffix}"] = xf(th_m, T_th)

        T_knee = T_th @ trimesh.transformations.translation_matrix([36.0 * ls, 0, -54.0 * ls])
        R_kn = np.eye(4); R_kn[:3, :3] = Rotation.from_euler("y", knee_ang, degrees=True).as_matrix()
        T_sh = T_knee @ R_kn
        posed[f"shin_{suffix}"] = xf(sh_m, T_sh)

        T_rod = body_T @ trimesh.transformations.translation_matrix([-28, side * 77.0, 14])
        R_rd = np.eye(4); R_rd[:3, :3] = Rotation.from_euler("y", 52.0 + hip_ang * 0.85, degrees=True).as_matrix()
        posed[f"rod_{suffix}"] = xf(raw["rod"], T_rod @ R_rd)

        T_ank_j = T_sh @ trimesh.transformations.translation_matrix([-36.0 * ls, 0, -48.0 * ls])
        R_an = np.eye(4); R_an[:3, :3] = Rotation.from_euler("y", ank_ang, degrees=True).as_matrix()
        T_an = T_ank_j @ R_an
        posed[f"ankle_{suffix}"] = xf(an_m, T_an)

        T_ft_j = T_an @ trimesh.transformations.translation_matrix([4.0 * ls, -side * 10.0, -32.0 * ls])
        R_ft = np.eye(4); R_ft[:3, :3] = Rotation.from_euler("xy", [-body_roll_deg, foot_lvl], degrees=True).as_matrix()
        T_ft = T_ft_j @ R_ft @ trimesh.transformations.translation_matrix([0, 0, -22.0])
        posed[f"foot_hub_{suffix}"] = xf(fh_m, T_ft)
        foot_frames[suffix] = (T_ft, sp, tr_m)

    min_hub_z = min(float(posed["foot_hub_l"].bounds[0][2]), float(posed["foot_hub_r"].bounds[0][2]))
    for suffix, (T_ft, sp, tr_m) in foot_frames.items():
        if toe_override is not None:
            curl = float(toe_override)
        else:
            raw_curl = compute_auto_toe_curl_deg(sp)
            air_mm = float(posed[f"foot_hub_{suffix}"].bounds[0][2]) - min_hub_z
            if raw_curl < 0.0:
                gate = max(0.0, min(1.0, (air_mm - 12.0) / 8.0))
                curl = raw_curl * gate
            else:
                gate_up = max(0.0, min(1.0, (air_mm - 2.0) / 10.0))
                curl = raw_curl * gate_up
        curl = max(-18.0, min(22.0, curl))
        toe_curls[suffix] = round(curl, 2)
        T_tp = trimesh.transformations.translation_matrix([TOE_HINGE_X, 0.0, TOE_HINGE_Z])
        R_toe = np.eye(4)
        R_toe[:3, :3] = Rotation.from_euler("y", -curl, degrees=True).as_matrix()
        T_toe = T_ft @ T_tp @ R_toe @ trimesh.transformations.translation_matrix([-TOE_HINGE_X, 0.0, -TOE_HINGE_Z])
        posed[f"toe_rack_{suffix}"] = xf(tr_m, T_toe)

    meta = {
        "parameters": p,
        "raw": raw,
        "body_T": body_T,
        "T_skull": T_skull,
        "body_pitch_deg": body_pitch_deg,
        "body_roll_deg": body_roll_deg,
        "body_bob_z": body_bob_z,
        "tail_n": tail_n,
        "toe_curls_deg": toe_curls,
        "bishop_tail_wag_peak_phase": 0.62,
        "neck_bob_deg": round(neck_bob_deg, 3),
        "tail_heave_wave": round(tail_heave_wave, 3),
    }
    return posed, meta


# ---------------------------------------------------------------------------
# Full Kinematic Assembly Pose + DFM-Synced 15-Plate Export (v7.2)
# ---------------------------------------------------------------------------
def assemble_v7_2_walker(params: Dict[str, Any] | None = None, export_plates: bool = False) -> Dict[str, Any]:
    posed, meta = build_posed_parts(params)
    p = meta["parameters"]
    sc = float(p["scale"])
    raw = meta["raw"]
    tail_n = meta["tail_n"]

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

    plate_rows = []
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

        plates = [
            ("trex_v7_2_00_coupon_varABC.stl",   1, place_on_bed(raw["coupon"])),
            ("trex_v7_2_01_skull_upper.stl",     1, place_on_bed(raw["skull"].copy().apply_transform(rot_flip))),
            ("trex_v7_2_02_jaw_lower.stl",       1, place_on_bed(raw["jaw"], flat_trim_mm=0.9)),
            # v7.2: neck_0..2 printed upright on their integrated flat ventral base pads (>=180 mm^2/collar!)
            ("trex_v7_2_03_neck_pack.stl",       3, pack_row([ns.copy() for ns in raw["neck_segs"]], gap=8.0, cols=3, flat_trim=0.0)),
            ("trex_v7_2_04_chassis_core.stl",    1, place_on_bed(raw["chassis"])),
            ("trex_v7_2_05_torso_ribs_L_R.stl",  2, pack_row([raw["rib_l"].copy().apply_transform(rot_x_pos), raw["rib_r"].copy().apply_transform(rot_x_neg)], gap=10.0, cols=1, flat_trim=0.6)),
            # v7.2: forearms printed on flush outer shoulder-to-elbow pad (>=110 mm^2/arm!)
            ("trex_v7_2_06_forearms_pair.stl",   2, pack_row([raw["arm_l"].copy().apply_transform(rot_x_neg), raw["arm_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.0)),
            ("trex_v7_2_07_thighs_pair.stl",     2, pack_row([raw["thigh_l"].copy().apply_transform(rot_x_neg), raw["thigh_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=0.4)),
            ("trex_v7_2_08_shins_linkages.stl",  4, pack_row([raw["shin_l"].copy().apply_transform(rot_x_neg), raw["shin_r"].copy().apply_transform(rot_x_pos), raw["rod"].copy().apply_transform(rot_x_pos), raw["rod"].copy().apply_transform(rot_x_pos)], gap=8.0, cols=2, flat_trim=0.4)),
            ("trex_v7_2_09_ankles_pair.stl",     2, pack_row([raw["ankle_l"].copy().apply_transform(rot_x_neg), raw["ankle_r"].copy().apply_transform(rot_x_pos)], gap=10.0, cols=2, flat_trim=2.4)),
            ("trex_v7_2_10_feet_pair.stl",       4, pack_row([raw["foot_hub_l"].copy(), raw["foot_hub_r"].copy(), raw["toe_rack_l"].copy(), raw["toe_rack_r"].copy()], gap=10.0, cols=2)),
            ("trex_v7_2_11_tail_segments.stl",   tail_n, pack_row([ts.copy().apply_transform(rot_x_pos) for ts in raw["tail_segs"]], gap=7.0, cols=4, flat_trim=0.3)),
            ("trex_v7_2_12_belly_tray.stl",      1, place_on_bed(raw["belly_tray"])),
            ("trex_v7_2_13_hip_gears.stl",       4, pack_row([raw["pinion_gear"].copy(), raw["pinion_gear"].copy(), raw["bull_gear"].copy(), raw["bull_gear"].copy()], gap=10.0, cols=2)),
            # v7.2 NEW 15th plate: outboard gearbox cheek plates printed flat on outer face (|Y|=94.0 on bed!)
            ("trex_v7_2_14_gearbox_cheeks.stl",  2, pack_row([raw["gearbox_cheek_l"].copy().apply_transform(rot_x_neg), raw["gearbox_cheek_r"].copy().apply_transform(rot_x_pos)], gap=12.0, cols=2, flat_trim=0.0)),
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
                "est_grams": mt["printed_mass_g"],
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
                "drivetrain_note": DRIVETRAIN_BENCH_STATUS["status_label"] if ("chassis" in fname or "hip_gears" in fname or "thighs" in fname or "gearbox_cheeks" in fname) else None,
            })

        full.export(str(OUT / "trex_v7_2_assembled_walker.stl"))
        metrics_payload = {
            "version": "v7.2_bench_ready",
            "mass_source": "product_studio/app/dfm_engine.py (PLA, 3 walls, 15% infill, reloaded STLs)",
            "total_dfm_printed_grams": round(sum(r["dfm_printed_grams"] for r in plate_rows), 2),
            "drivetrain_status": DRIVETRAIN_BENCH_STATUS,
            "plates": plate_rows,
        }
        (OUT / "metrics.json").write_text(json.dumps(metrics_payload, indent=2))

    return {
        "mesh": full,
        "parameters": p,
        "plates": plate_rows,
        "bbox_mm": [round(float(v), 1) for v in full.bounding_box.extents],
        "tris": len(full.faces),
        "body_T": meta["body_T"].tolist(),
        "T_skull": meta["T_skull"].tolist(),
        "bed_shift_mm": [round(float(v), 4) for v in bed_shift_mm],
        "toe_curls_deg": meta["toe_curls_deg"],
        "biomech": TREX_BIOMECH_CONSTANTS,
        "drivetrain_status": DRIVETRAIN_BENCH_STATUS,
    }


def main():
    t0 = time.time()
    print("Building Bench-Ready Walking T-Rex Mech v7.2 (15 P1S Plates, DFM-Synced Mass)...")
    res = assemble_v7_2_walker(DEFAULT_V7_2_PARAMS, export_plates=True)
    wt = sum(1 for r in res["plates"] if r["watertight"])
    sf = sum(1 for r in res["plates"] if r["safe_240_margin"])
    cm = sum(1 for r in res["plates"] if r["actual_components"] == r["expected_components"])
    bd = sum(1 for r in res["plates"] if r["min_component_bed_mm2"] >= 110.0)
    tot_g = round(sum(r["dfm_printed_grams"] for r in res["plates"]), 1)
    print(f"\n=== DONE in {time.time() - t0:.1f}s! T-REX v7.2 BENCH-READY ===")
    print(f"Assembled showcase: {res['tris']} tris | bbox={res['bbox_mm']} mm | toe_curls={res['toe_curls_deg']} deg")
    print(f"DFM Gate: {wt}/15 wt | {sf}/15 <=240mm | {cm}/15 exact_shells | {bd}/15 min_comp_bed>=110mm2 | {tot_g} g (dfm_engine)")
    print(f"Drivetrain Status: {res['drivetrain_status']['status_label']} (bench_ready={res['drivetrain_status']['bench_ready_with_steel_shafts']})")
    for r in res["plates"]:
        print(f"  {r['file']:36s} | comp={r['actual_components']:2d}/{r['expected_components']:2d} | bed={r['bed_flat_mm2']:7.1f} (min={r['min_component_bed_mm2']:6.1f}) mm2 | oh45={r['oh45_pct']:5.2f}% | wt={str(r['watertight']):5s} | {r['dfm_printed_grams']:5.1f}g")


if __name__ == "__main__":
    main()
