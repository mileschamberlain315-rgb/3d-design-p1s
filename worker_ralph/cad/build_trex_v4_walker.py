#!/usr/bin/env python3
"""
build_trex_v4_walker.py — Intricate Full-Body Mechanical Walking T-Rex (v4.0)
Parametric, 100% original, Bambu Lab P1S-ready (<=240 mm) CAD engine inspired by
the user's 4-frame walking mechanical T-Rex reference (IMG_5560-5563) and grounded
in rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md (TR-01..TR-18).

Every major joint moves mechanically:
  - Articulated 3-toed feet + claws + rear hallux + double-shear ankle clevis
  - Digitigrade ankles (metatarsus) + shins (tibiotarsus) + 4-bar parallel linkage rods
  - Muscular thighs (femurs) + double-shear knee & hip clevises + DS3218MG drive horns
  - Compact horizontal barrel torso chassis (2x DS3218 hip, MG996R yaw, MG90S pitch,
    Lemon Rx LM0080, 5A UBEC, low-CG 2S LiPo bay)
  - Layered vertical ribbed flank armor + segmented dorsal spine ridge
  - Short, ultra-thick articulated neck (4 segments + gimbal yoke)
  - Blunt, powerful sculpted skull (~63% width ratio) + hinged jaw + interlocking teeth
  - Inward-facing 2-clawed forearms ("clapping" posture)
  - 10-segment tapering counterbalance tail (square base -> tall mid -> circular tip)
  - 3-variation tolerance test coupon (varA 0.20 / varB 0.30 / varC 0.40 mm)

Exports 12 watertight printable STL plates into outputs/trex_v4_walker/ PLUS an
assembled showcase mesh (and supports live parametric rebuild from ring_studio!).
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple

import numpy as np
from skimage.measure import marching_cubes
from scipy.spatial.transform import Rotation
import trimesh

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "outputs" / "trex_v4_walker"

DEFAULT_V4_PARAMS: Dict[str, Any] = {
    "scale": 1.0,                 # overall scale multiplier (0.75..1.25)
    "skull_width_ratio": 0.63,    # TR-01: 0.58..0.68
    "jaw_open_deg": 24.0,         # 0..42 deg
    "rib_count": 9,               # 6..12 vertical flank armor ribs per side
    "tail_segments": 10,          # 6..12 interlocking tail vertebrae
    "leg_scale": 1.0,             # 0.85..1.20 limb length multiplier
    "foot_width_scale": 1.0,      # 0.85..1.25 foot stability multiplier
    "neck_pitch_deg": -6.0,       # -22..+20 deg
    "neck_yaw_deg": 0.0,          # -35..+35 deg
    "gait_phase": 0.12,           # 0.0..1.0 walking stride cycle (0.78 Hz)
}


# ---------------------------------------------------------------------------
# Fast Manifold3D Boolean & Geometry Helpers (always watertight!)
# ---------------------------------------------------------------------------
def b_union(parts: List[trimesh.Trimesh]) -> trimesh.Trimesh:
    valid = [p for p in parts if p is not None and len(p.faces) > 0]
    if not valid:
        raise ValueError("Empty part list for union")
    if len(valid) == 1:
        m = valid[0].copy()
        m.fix_normals()
        return m
    m = trimesh.boolean.union(valid, engine="manifold")
    m.fix_normals()
    return m


def b_diff(a: trimesh.Trimesh, cutters: List[trimesh.Trimesh]) -> trimesh.Trimesh:
    valid = [c for c in cutters if c is not None and len(c.faces) > 0]
    if not valid:
        return a
    cut = valid[0] if len(valid) == 1 else trimesh.boolean.union(valid, engine="manifold")
    m = trimesh.boolean.difference([a, cut], engine="manifold")
    m.fix_normals()
    return m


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
        # tapered frustum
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
        r = r_base * ((1.0 - t) ** 0.65)
        if i == segs:
            r = 0.35
        center = np.asarray(base_pt, float) + d * (t * length) + cv * (t ** 2)
        for j in range(n_rad):
            a = 2.0 * np.pi * j / n_rad
            ca, sa = math.cos(a), math.sin(a)
            if d_section and ca < 0:
                ca *= 0.45
            verts.append(center + r * (ca * u + sa * v))
    verts.append(np.asarray(base_pt, float))
    verts.append(np.asarray(base_pt, float) + d * (length * 1.03) + cv * 1.06)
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


# --- SDF helpers for organic sculpted skull & jaw ---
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


def place_on_bed(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    m = mesh.copy()
    mn = m.bounds[0]
    cx = 0.5 * (m.bounds[0][0] + m.bounds[1][0])
    cy = 0.5 * (m.bounds[0][1] + m.bounds[1][1])
    m.apply_translation([-cx, -cy, -mn[2]])
    return m


# ---------------------------------------------------------------------------
# 1. Blunt, Powerful Tyrannosaur Upper Skull (v4.0 — matches IMG_5560-5563!)
# ---------------------------------------------------------------------------
def build_v4_skull_upper(params: Dict[str, Any]) -> trimesh.Trimesh:
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-26, 90, 92)
    y = np.linspace(-44 * w_scale, 44 * w_scale, 68)
    z = np.linspace(-14, 48, 52)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    # Broad deep braincase + blunt muscular snout (shorter & stockier than v3.2!)
    d = sd_ellipsoid(X, AY, Z, 4, 0, 18, 28, 30.5 * w_scale, 24)
    d = smin(d, sd_capsule(X, AY, Z, (-4, 24 * w_scale, 11), (28, 22 * w_scale, 8), 10.5, 8.5), k=6.0)
    d = smin(d, sd_capsule(X, AY, Z, (-6, 19 * w_scale, 29), (30, 16 * w_scale, 31), 9.5, 7.2), k=5.5)
    # Deep blunt snout (tyrannosaur box-power!)
    d = smin(d, sd_capsule(X, AY, Z, (22, 0, 20), (54, 0, 18), 23.0, 19.5), k=7.0)
    d = smin(d, sd_capsule(X, AY, Z, (50, 0, 18), (78, 0, 13), 19.0, 15.0), k=6.5)
    # Prominent armored brow crests & rugose nasal bridge
    d = smin(d, sd_capsule(X, AY, Z, (12, 19 * w_scale, 31), (38, 15 * w_scale, 34), 6.2, 5.2), k=3.0)
    d = smin(d, sd_capsule(X, AY, Z, (32, 0, 34), (74, 0, 24), 7.2, 5.2), k=4.0)
    # Maxillary tooth-ridge cheeks
    d = smin(d, sd_capsule(X, AY, Z, (22, 17 * w_scale, 3), (76, 10.5 * w_scale, 2), 9.8, 7.2), k=5.5)
    # Clean arched jawline underside
    jaw_line = 1.8 + 0.08 * np.maximum(0.0, 40.0 - X)
    d = smax(d, jaw_line - Z, k=2.5)
    # Forward-angled binocular orbital eye sockets (~55 deg, TR-09)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 26, 22 * w_scale, 22, 9.5, 9.2, 8.8), k=2.6)
    # Antorbital & temporal weight-relief recesses
    d = smax(d, -sd_ellipsoid(X, AY, Z, 47, 16.5 * w_scale, 15, 10.5, 6.8, 5.8), k=2.4)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 2, 28 * w_scale, 20, 8.5, 7.2, 9.5), k=2.5)
    # Nostrils
    d = smax(d, -sd_ellipsoid(X, AY, Z, 71, 8.5, 14.5, 5.5, 3.8, 3.8), k=1.8)
    # Hollow interior for MG90S jaw servo & low head inertia
    d = smax(d, -sd_capsule(X, AY, Z, (0, 0, 14), (66, 0, 10), 16.5, 7.5), k=3.0)
    # Rear neck-gimbal mount socket
    d = smax(d, -sd_ellipsoid(X, AY, Z, -17, 0, 14, 14.0, 15.0, 13.5), k=2.2)

    skull = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=3)

    # Mechanical double-shear jaw clevis + rear neck pitch/yaw yoke + dorsal ridge plates
    adds = [skull]
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.5, 6.0, center=(2.0, side * 27.5 * w_scale, 5.0), axis="y", sections=18))
    # Rear neck gimbal yoke tabs
    for side in (-1.0, 1.0):
        adds.append(mk_box((14, 4.5, 16), center=(-18, side * 12.5, 14)))
    # Dorsal armored cranial plates (signature mechanical silhouette!)
    for idx, px in enumerate([0, 14, 28, 42]):
        adds.append(mk_box((9.0, 7.5, 4.5), center=(px, 0, 34.5 + idx * 0.4), rot_euler=(0, -8, 0)))

    # Stout white osteophagous teeth (2 D-premax + 6 banana maxillary per side)
    premax = [(78.5, 2.8, 2.5, 5.4, 1.5), (76.5, 6.8, 2.4, 6.2, 1.7)]
    for tx, ty, tz, tl, tr in premax:
        for side in (-1.0, 1.0):
            adds.append(mk_claw_or_tooth([tx, side * ty, tz + 1.4], [-0.08, side * 0.03, -1.0], tl, tr, (-0.8, 0, 0), d_section=True))
    max_t = [
        (70, 9.6, 2.2, 7.8, 2.0), (61.5, 11.4, 2.0, 9.5, 2.3),
        (52.5, 12.8, 2.0, 10.2, 2.4), (43.5, 14.0, 2.2, 9.0, 2.1),
        (35.0, 15.2, 2.8, 7.4, 1.9), (27.0, 16.0, 3.5, 6.0, 1.6),
    ]
    for tx, ty, tz, tl, tr in max_t:
        for side in (-1.0, 1.0):
            adds.append(mk_claw_or_tooth([tx, side * ty * w_scale, tz + 1.5], [-0.12, side * 0.04, -1.0], tl, tr, (-1.4, 0, 0)))

    # Cut true Ø3.4 mm M3 coaxial jaw pivot bore + rear neck pivot bore!
    cutters = [
        mk_cyl(1.7, 75 * w_scale, center=(2.0, 0.0, 5.0), axis="y", sections=16),
        mk_cyl(1.7, 40.0, center=(-21.0, 0.0, 14.0), axis="y", sections=16),
    ]
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 2. Intricate Hinged Lower Mandible (Jaw + Servo Crank + Teeth)
# ---------------------------------------------------------------------------
def build_v4_jaw_lower(params: Dict[str, Any]) -> trimesh.Trimesh:
    w_scale = float(params.get("skull_width_ratio", 0.63)) / 0.63
    x = np.linspace(-18, 84, 80)
    y = np.linspace(-38 * w_scale, 38 * w_scale, 60)
    z = np.linspace(-20, 22, 38)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    d = sd_capsule(X, AY, Z, (-6, 25 * w_scale, 6), (16, 20 * w_scale, -4), 9.0, 10.2)
    d = smin(d, sd_capsule(X, AY, Z, (16, 20 * w_scale, -5), (50, 13.5 * w_scale, -6.5), 9.8, 8.0), k=5.5)
    d = smin(d, sd_capsule(X, AY, Z, (50, 13.5 * w_scale, -6.5), (76, 5.8, -4.5), 7.8, 6.2), k=5.0)
    d = smin(d, sd_ellipsoid(X, AY, Z, 75, 0, -4.5, 8.5, 9.5, 6.6), k=4.5)
    d = smax(d, Z - (3.2 + 0.22 * np.maximum(0.0, 14.0 - X)), k=2.2)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 30, 0, -2, 37.0, 10.8, 15.0), k=2.6)
    jaw = extract_sdf_mesh(d, x, y, z, pad_val=12.0, smooth_iters=3)

    adds = [jaw]
    # Coaxial inner clevis bosses at (X=2, Z=5) + jaw MG90S pushrod crank lever
    for side in (-1.0, 1.0):
        adds.append(mk_cyl(5.2, 4.8, center=(2.0, side * 22.0 * w_scale, 5.0), axis="y", sections=18))
    adds.append(mk_box((14, 4.0, 10), center=(-7, 0, 1)))  # MG90S pushrod horn

    # Interlocking lower teeth
    for tx, ty, tz, tl, tr in [
        (71, 6.4, 1.5, 6.0, 1.6), (62.5, 8.8, 1.5, 7.6, 1.9),
        (53.5, 10.6, 1.5, 8.2, 2.0), (44.5, 12.2, 1.5, 7.2, 1.8),
        (36.0, 13.8, 1.8, 6.0, 1.6), (28.0, 15.0, 2.0, 5.0, 1.4),
    ]:
        for side in (-1.0, 1.0):
            adds.append(mk_claw_or_tooth([tx, side * ty * w_scale, tz - 0.8], [-0.08, side * 0.03, 1.0], tl, tr, (-1.1, 0, 0)))

    cutters = [
        mk_cyl(1.7, 65 * w_scale, center=(2.0, 0.0, 5.0), axis="y", sections=16),
        mk_cyl(1.1, 10.0, center=(-11.0, 0.0, 3.0), axis="y", sections=12),  # linkage pin hole
    ]
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 3. Short Ultra-Thick Hunched Muscular Neck (3 interlocking collars — IMG_5560!)
# ---------------------------------------------------------------------------
def build_v4_neck_segment(idx: int, n_segs: int = 3) -> trimesh.Trimesh:
    f = idx / max(1, n_segs - 1)
    ry = 31.0 - f * 4.5
    rz = 29.0 - f * 3.5
    outer = mk_cyl(1.0, 12.0, axis="x", sections=24)
    outer.apply_scale([1.0, ry, rz])
    inner_cut = mk_cyl(1.0, 15.0, axis="x", sections=20)
    inner_cut.apply_scale([1.0, ry - 6.5, rz - 6.5])
    ring = b_diff(outer, [inner_cut])

    core = mk_box((14.0, 18.0, 18.0), center=(0, 0, 0))
    tongue = mk_box((10.0, 5.6, 12.0), center=(10.0, 0, 0))
    ear_l = mk_box((10.0, 4.0, 12.0), center=(-10.0, 5.2, 0))
    ear_r = mk_box((10.0, 4.0, 12.0), center=(-10.0, -5.2, 0))
    # Heavy crocodilian-filled dorsal hump plates (TR-04 + IMG_5560!)
    hump = mk_box((12.0, 22.0 - f * 4.0, 12.0), center=(0, 0, rz - 2.0))
    crest = mk_box((10.0, 9.0, 7.5), center=(0, 0, rz + 5.0), rot_euler=(0, -14, 0))
    adds = [ring, core, tongue, ear_l, ear_r, hump, crest]
    for side in (-1.0, 1.0):
        adds.append(mk_box((9.5, 5.0, 18.0), center=(0, side * (ry - 1.5), 0)))
    cutters = [
        mk_cyl(1.7, 24.0, center=(12.0, 0, 0), axis="y", sections=14),
        mk_cyl(1.7, 24.0, center=(-12.0, 0, 0), axis="y", sections=14),
        mk_cyl(4.0, 30.0, center=(0, 0, -4.0), axis="x", sections=14),
    ]
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 4. Internal Structural Chassis Core (2x DS3218 Hip + MG996R Yaw + Rx/UBEC/LiPo)
# ---------------------------------------------------------------------------
def build_v4_chassis_core() -> trimesh.Trimesh:
    # Compact horizontal barrel chassis matching IMG_5560-5563!
    # X: -72 (tail mount) to +74 (neck mount); Y: +-36 mm; Z: -34 to +38 mm
    main_frame = mk_box((144, 68, 66), center=(0, 0, 2))
    # Front neck collar mount block + rear tail hinge yoke
    front_yoke_l = mk_box((18, 5.0, 22), center=(76, 13.0, 10))
    front_yoke_r = mk_box((18, 5.0, 22), center=(76, -13.0, 10))
    rear_yoke_l = mk_box((20, 5.5, 22), center=(-76, 11.0, 8))
    rear_yoke_r = mk_box((20, 5.5, 22), center=(-76, -11.0, 8))
    # Heavy hip axle bosses on left/right flanks at (X=-12, Z=-6)
    hip_boss = mk_cyl(15.0, 78.0, center=(-12, 0, -6), axis="y", sections=24)
    # 4-bar parallel linkage anchor bosses above/behind hip at (X=-28, Z=14)
    link_boss = mk_cyl(6.5, 82.0, center=(-28, 0, 14), axis="y", sections=18)
    # Dorsal armored spine spine-rail
    spine_rail = mk_box((136, 18, 8), center=(0, 0, 38))

    body = b_union([main_frame, front_yoke_l, front_yoke_r, rear_yoke_l, rear_yoke_r, hip_boss, link_boss, spine_rail])

    # Cut exact servo & electronics bays!
    cutters = [
        # Main internal electronics hollow (keeps >=3.5 mm structural walls)
        mk_box((124, 54, 48), center=(4, 0, 6)),
        # Left & Right DS3218MG Hip Servo pockets (40.5 x 20.5 x 41 mm)
        mk_box((41.0, 22.0, 41.5), center=(-12, 22, -6)),
        mk_box((41.0, 22.0, 41.5), center=(-12, -22, -6)),
        # Hip main drive shaft bore (Ø8.2 mm for bearing/horn hub)
        mk_cyl(4.2, 92.0, center=(-12, 0, -6), axis="y", sections=20),
        # 4-bar linkage M3 anchor bore
        mk_cyl(1.75, 92.0, center=(-28, 0, 14), axis="y", sections=16),
        # Front MG996R neck yaw servo bay (41 x 20.2 x 43 mm)
        mk_box((21.0, 41.5, 43.0), center=(48, 0, 8)),
        # Low-CG 2S LiPo + Lemon Rx + 5A UBEC belly service bay
        mk_box((74.0, 44.0, 24.0), center=(16, 0, -18)),
        # Front/rear pivot bores
        mk_cyl(1.75, 44.0, center=(80, 0, 10), axis="y", sections=16),
        mk_cyl(2.1, 44.0, center=(-81, 0, 8), axis="y", sections=16),
        # Side weight-relief & airflow vents
        mk_box((24, 80, 18), center=(26, 0, 12)),
        mk_box((24, 80, 18), center=(-48, 0, 12)),
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 5. Intricate Arched Vertical Rib Armor & Hunched Dorsal Spine (IMG_5560!)
# ---------------------------------------------------------------------------
def build_v4_torso_rib_armor(side: float = 1.0, rib_count: int = 9) -> trimesh.Trimesh:
    parts = []
    parts.append(mk_box((136, 5.5, 7.0), center=(0, side * 37.5, 24)))
    parts.append(mk_box((112, 5.5, 6.5), center=(10, side * 34.5, -24)))
    xs = np.linspace(-62, 62, max(6, int(rib_count)))
    for i, rx in enumerate(xs):
        f = i / max(1, len(xs) - 1)
        # Signature arched predator dorsal hump peaking over hips & mid-back!
        arch = math.sin(f * math.pi)
        bulge = 1.0 + 0.30 * arch
        y_out = side * (37.0 + 10.5 * bulge)
        z_top = 31.0 + 17.5 * arch
        z_bot = -26.0 - 8.5 * math.sin(f * math.pi * 0.9)
        if -38 <= rx <= 6:
            z_bot = max(z_bot, 2.0)  # thigh wheel-well cutout!
        # Wide flat armored rib bands (industrial Technic slat look!)
        p_top = [rx, side * 14.0, z_top + 4.0]
        p_sh = [rx, y_out * 0.88, z_top - 6.0]
        p_mid = [rx, y_out, 0.5 * (z_top + z_bot)]
        p_lo = [rx, y_out * 0.88, z_bot + 4.0]
        p_bel = [rx, side * 22.0, z_bot]
        for a, b in [(p_top, p_sh), (p_sh, p_mid), (p_mid, p_lo), (p_lo, p_bel)]:
            parts.append(mk_strut(a, b, r1=4.2, r2=4.0, sections=10))
        # Continuous overlapping arched dorsal spine armor plates
        if side > 0:
            slope_deg = -18.0 + f * 36.0
            parts.append(mk_box((14.0, 24.0, 7.5), center=(rx, 0, z_top + 4.5), rot_euler=(0, slope_deg, 0)))
            parts.append(mk_box((9.0, 10.0, 6.0), center=(rx, 0, z_top + 9.5), rot_euler=(0, slope_deg, 0)))
    parts.append(mk_cyl(7.5, 9.0, center=(58, side * 38.0, -16), axis="y", sections=18))
    mesh = b_union(parts)
    cutters = [
        mk_cyl(1.75, 24.0, center=(58, side * 38.0, -16), axis="y", sections=14),
        mk_cyl(1.75, 20.0, center=(-48, side * 37.5, 24), axis="y", sections=12),
        mk_cyl(1.75, 20.0, center=(48, side * 37.5, 24), axis="y", sections=12),
    ]
    return b_diff(mesh, cutters)


# ---------------------------------------------------------------------------
# 6. Tiny Inward-Facing 2-Clawed Forearm ("Clapping", TR-06!)
# ---------------------------------------------------------------------------
def build_v4_forearm(side: float = 1.0) -> trimesh.Trimesh:
    sh = np.array([0.0, 0.0, 0.0])
    el = np.array([12.0, -side * 2.5, -18.0])
    wr = np.array([26.0, -side * 5.5, -13.0])
    parts = [
        mk_cyl(5.0, 6.0, center=sh, axis="y", sections=16),
        mk_strut(sh, el, r1=4.2, r2=3.4, sections=14),
        mk_cyl(3.8, 6.5, center=el, axis="y", sections=14),
        mk_strut(el, wr, r1=3.2, r2=2.6, sections=14),
        mk_box((6.5, 4.5, 6.5), center=wr),
    ]
    for z_off in (-2.2, 2.2):
        parts.append(mk_claw_or_tooth(
            wr + [1.5, 0, z_off],
            [0.85, -side * 0.50, -0.20],
            length=8.5, r_base=1.7, curve_vec=(-0.8, 0, -1.2)
        ))
    return b_diff(b_union(parts), [mk_cyl(1.7, 14.0, center=sh, axis="y", sections=14)])


# ---------------------------------------------------------------------------
# 7. Massive Stocky Muscular Thigh / Femur (Low Predatory Crouch!)
# ---------------------------------------------------------------------------
def build_v4_thigh(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    # Stockier, heavier, more forward-crouched femur (36, -54 mm!)
    L_x, L_z = 36.0 * leg_scale, -54.0 * leg_scale
    parts = [
        mk_cyl(21.0, 22.0, center=(0, 0, 0), axis="y", sections=24),
        mk_strut((0, 0, 0), (L_x, 0, L_z), r1=20.0, r2=14.0, sections=16),
        # Thick sculpted layered thigh armor plates (NO skinny stilts!)
        mk_box((38, 9.0, 56 * leg_scale), center=(L_x * 0.45, side * 12.0, L_z * 0.45), rot_euler=(0, -34, 0)),
        mk_box((28, 7.0, 44 * leg_scale), center=(L_x * 0.42 - 6, side * 16.0, L_z * 0.42 + 4), rot_euler=(0, -34, 0)),
        # Double-shear knee clevis ears
        mk_box((20, 5.5, 24), center=(L_x, 10.5, L_z)),
        mk_box((20, 5.5, 24), center=(L_x, -10.5, L_z)),
        mk_cyl(10.0, 5.5, center=(L_x, 10.5, L_z), axis="y", sections=18),
        mk_cyl(10.0, 5.5, center=(L_x, -10.5, L_z), axis="y", sections=18),
        mk_box((16, 14.0, 16), center=(L_x - 16, 0, L_z + 16)),
    ]
    cutters = [
        mk_cyl(3.2, 28.0, center=(0, 0, 0), axis="y", sections=18),
        mk_cyl(10.2, 6.0, center=(0, -side * 9.0, 0), axis="y", sections=24),
        mk_cyl(1.75, 36.0, center=(L_x, 0, L_z), axis="y", sections=16),
        mk_cyl(1.75, 28.0, center=(L_x - 16, 0, L_z + 16), axis="y", sections=14),
    ]
    return b_diff(b_union(parts), cutters)


# ---------------------------------------------------------------------------
# 8. Muscular Digitigrade Shin / Tibiotarsus + Calf Armor
# ---------------------------------------------------------------------------
def build_v4_shin(side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    Ax, Az = -36.0 * leg_scale, -48.0 * leg_scale
    parts = [
        mk_cyl(9.5, 14.8, center=(0, 0, 0), axis="y", sections=18),
        mk_strut((0, 0, 0), (Ax, 0, Az), r1=11.5, r2=8.5, sections=16),
        mk_strut((-10, side * 6.0, -5), (Ax - 8, side * 5.0, Az + 6), r1=5.0, r2=4.2, sections=12),
        # Thick armored mechanical calf plates
        mk_box((22, 19.0, 44 * leg_scale), center=(Ax * 0.45 + 2, 0, Az * 0.45 + 3), rot_euler=(0, 36, 0)),
        mk_cyl(8.5, 5.0, center=(Ax, 8.2, Az), axis="y", sections=18),
        mk_cyl(8.5, 5.0, center=(Ax, -8.2, Az), axis="y", sections=18),
        mk_box((16, 5.0, 18), center=(Ax + 3, 8.2, Az + 4)),
        mk_box((16, 5.0, 18), center=(Ax + 3, -8.2, Az + 4)),
        mk_box((14, 6.5, 11), center=(-11, side * 10.0, 2)),
    ]
    cutters = [
        mk_cyl(1.75, 26.0, center=(0, 0, 0), axis="y", sections=16),
        mk_cyl(1.75, 28.0, center=(Ax, 0, Az), axis="y", sections=16),
        mk_cyl(1.75, 16.0, center=(-14, side * 10.0, 2), axis="y", sections=12),
    ]
    return b_diff(b_union(parts), cutters)


def build_v4_linkage_rod(length: float = 64.0) -> trimesh.Trimesh:
    bar = mk_box((length, 5.0, 8.5), center=(length * 0.5, 0, 0))
    e1 = mk_cyl(4.8, 5.0, center=(0, 0, 0), axis="y", sections=16)
    e2 = mk_cyl(4.8, 5.0, center=(length, 0, 0), axis="y", sections=16)
    cutters = [
        mk_cyl(1.75, 10.0, center=(0, 0, 0), axis="y", sections=14),
        mk_cyl(1.75, 10.0, center=(length, 0, 0), axis="y", sections=14),
    ]
    return b_diff(b_union([bar, e1, e2]), cutters)


# ---------------------------------------------------------------------------
# 9. Reverse-Jointed Digitigrade Ankle / Metatarsus Coupler (Thick Armored!)
# ---------------------------------------------------------------------------
def build_v4_ankle(leg_scale: float = 1.0) -> trimesh.Trimesh:
    Fx, Fz = 22.0 * leg_scale, -32.0 * leg_scale
    parts = [
        mk_cyl(8.0, 11.2, center=(0, 0, 0), axis="y", sections=18),
        mk_strut((0, 0, 0), (Fx, 0, Fz), r1=8.5, r2=9.8, sections=16),
        mk_strut((0, 6.5, -2), (Fx, 8.5, Fz + 4), r1=4.2, r2=4.8, sections=12),
        mk_strut((0, -6.5, -2), (Fx, -8.5, Fz + 4), r1=4.2, r2=4.8, sections=12),
        mk_cyl(8.2, 16.4, center=(Fx, 0, Fz), axis="y", sections=18),
        mk_box((14, 12.0, 10.0), center=(-7, 0, -2)),
    ]
    cutters = [
        mk_cyl(1.75, 22.0, center=(0, 0, 0), axis="y", sections=16),
        mk_cyl(1.75, 26.0, center=(Fx, 0, Fz), axis="y", sections=16),
        mk_cyl(1.75, 18.0, center=(-10, 0, -2), axis="y", sections=12),
    ]
    return b_diff(b_union(parts), cutters)


# ---------------------------------------------------------------------------
# 10. Intricate Wide 3-Toed Foot + Curved Claws + Rear Hallux + Flat Stance Pad
# ---------------------------------------------------------------------------
def build_v4_foot(foot_width_scale: float = 1.0) -> trimesh.Trimesh:
    # Local frame: Flat bottom at Z=0! Ankle pivot at (0, 0, 18)
    fw = float(foot_width_scale)
    parts = [
        # Wide heavy flat sole hub (passive standing stability!)
        mk_box((42, 34 * fw, 10.0), center=(12, 0, 5.0)),
        # Double-shear ankle clevis pedestal on top of foot
        mk_box((22, 5.5, 22.0), center=(0, 11.2, 14.0)),
        mk_box((22, 5.5, 22.0), center=(0, -11.2, 14.0)),
        mk_cyl(8.2, 5.5, center=(0, 11.2, 19.0), axis="y", sections=18),
        mk_cyl(8.2, 5.5, center=(0, -11.2, 19.0), axis="y", sections=18),
        # Heel stabilizer pad extending behind ankle
        mk_box((24, 24 * fw, 9.0), center=(-14, 0, 4.5)),
    ]
    # 3 spreading articulated armored toes (Inner II, Long Middle III, Outer IV)
    toe_specs = [
        (0.0,   58.0, 13.0, 11.0),    # Middle Toe III (longest!)
        (26.0 * fw, 46.0, 11.0, 9.5), # Left Toe
        (-26.0 * fw, 46.0, 11.0, 9.5),# Right Toe
    ]
    for ang_deg, tlen, tw, th in toe_specs:
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        # 2 articulated phalanx segments per toe (intricate mechanical silhouette!)
        for seg_idx, (d0, d1, h_fac) in enumerate([(12.0, tlen * 0.56, 1.0), (tlen * 0.52, tlen * 0.88, 0.82)]):
            dm = 0.5 * (d0 + d1)
            dl = (d1 - d0) + 3.0
            parts.append(mk_box(
                (dl, tw * (1.0 - seg_idx * 0.14), th * h_fac),
                center=(dm * ca, dm * sa, 0.5 * th * h_fac),
                rot_euler=(0, 0, ang_deg)
            ))
            # Knuckle armor joint cylinder
            parts.append(mk_cyl(th * 0.45 * h_fac, tw * 1.05, center=(d1 * ca, d1 * sa, th * 0.45 * h_fac), axis="y", sections=14)
                         .apply_transform(trimesh.transformations.rotation_matrix(a, [0, 0, 1], [d1 * ca, d1 * sa, 0])))
        # Curved predatory claw at toe tip!
        tip_base = [tlen * 0.86 * ca, tlen * 0.86 * sa, 5.5]
        parts.append(mk_claw_or_tooth(
            tip_base,
            [ca, sa, -0.22],
            length=15.0, r_base=3.8, curve_vec=(0.0, 0.0, -3.5)
        ))
    # Rear dewclaw (hallux) on inner-rear heel
    parts.append(mk_claw_or_tooth([-18, 9 * fw, 8.5], [-0.85, 0.35, -0.35], length=11.0, r_base=2.6, curve_vec=(0, 0, -2.5)))

    # Cut M3 ankle pivot bore + flat-floor trim so Z=0 is 100% flat for P1S bed!
    body = b_union(parts)
    cutters = [
        mk_cyl(1.75, 36.0, center=(0, 0, 19.0), axis="y", sections=16),
        mk_box((200, 200, 30), center=(20, 0, -15.0)),  # razor-flat Z=0 floor trim!
    ]
    return b_diff(body, cutters)


# ---------------------------------------------------------------------------
# 11. Intricate Multi-Segment Articulated Counterbalance Tail (TR-13!)
# ---------------------------------------------------------------------------
def build_v4_tail_segment(idx: int, n_segs: int = 10) -> trimesh.Trimesh:
    # TR-13: Square/thick at base (CFL muscle!) -> tall/thin mid-tail -> circular tip!
    f = idx / max(1, n_segs - 1)
    seg_len = 22.0 - f * 8.0
    # Cross-section evolution
    w_y = 34.0 * ((1.0 - f) ** 1.15) + 6.5   # broad base -> narrow mid/tip
    h_z = 34.0 * ((1.0 - f) ** 0.78) + 6.5   # stays taller in mid-tail!
    body = mk_box((seg_len, w_y, h_z), center=(0, 0, 0))
    # Dorsal armored spine ridge tooth
    crest = mk_box((seg_len * 0.65, max(4.2, w_y * 0.34), max(3.5, 6.5 * (1.0 - f * 0.55))),
                   center=(0, 0, h_z * 0.5 + 2.0), rot_euler=(0, 12, 0))
    # Ventral chevron keel (anatomical haemal arch)
    keel = mk_box((seg_len * 0.6, max(4.0, w_y * 0.35), max(3.0, 5.0 * (1.0 - f * 0.6))),
                  center=(0, 0, -h_z * 0.5 - 1.2))
    # Front male hinge tongue (+X toward pelvis) + rear double-shear clevis (-X toward tip)
    tongue = mk_box((10.0, max(4.8, w_y * 0.28), max(6.0, h_z * 0.55)), center=(seg_len * 0.5 + 3.5, 0, 0))
    adds = [body, crest, keel, tongue]
    if idx < n_segs - 1:
        gap = max(5.4, w_y * 0.30)
        ear_t = max(2.6, w_y * 0.16)
        ear_h = max(6.0, h_z * 0.55)
        adds.append(mk_box((10.0, ear_t, ear_h), center=(-seg_len * 0.5 - 3.5, 0.5 * (gap + ear_t), 0)))
        adds.append(mk_box((10.0, ear_t, ear_h), center=(-seg_len * 0.5 - 3.5, -0.5 * (gap + ear_t), 0)))
    cutters = [
        # Vertical yaw pivot pin bore (allows smooth horizontal tail sway!)
        mk_cyl(1.65, h_z + 16.0, center=(seg_len * 0.5 + 5.5, 0, 0), axis="z", sections=14),
    ]
    if idx < n_segs - 1:
        cutters.append(mk_cyl(1.65, h_z + 16.0, center=(-seg_len * 0.5 - 5.5, 0, 0), axis="z", sections=14))
    # Internal weight-reduction / lateral tendon channels on larger base segments
    if w_y > 16.0:
        cutters.append(mk_cyl(2.0, seg_len + 12.0, center=(0, w_y * 0.34, 0), axis="x", sections=10))
        cutters.append(mk_cyl(2.0, seg_len + 12.0, center=(0, -w_y * 0.34, 0), axis="x", sections=10))
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# 12. 3-Variation Tolerance Test Coupon (varA 0.20 / varB 0.30 / varC 0.40 mm)
# ---------------------------------------------------------------------------
def build_v4_coupon_varABC() -> trimesh.Trimesh:
    base = mk_box((96, 36, 4.5), center=(0, 0, 2.25))
    adds = [base]
    cutters = []
    for idx, (cx, gap) in enumerate([(-30.0, 0.20), (0.0, 0.30), (30.0, 0.40)]):
        # Double-shear clevis pair testing exact gap around 6.0 mm tongue
        slot = 6.0 + 2.0 * gap
        adds.append(mk_box((16, 4.5, 16), center=(cx, 0.5 * (slot + 4.5), 10.0)))
        adds.append(mk_box((16, 4.5, 16), center=(cx, -0.5 * (slot + 4.5), 10.0)))
        cutters.append(mk_cyl(1.65 + gap * 0.5, 28.0, center=(cx, 0, 12.0), axis="y", sections=16))
    # Matching 6.0 mm test tongue right on the plate
    adds.append(mk_box((22, 6.0, 12.0), center=(0, -13.0, 6.0)))
    cutters.append(mk_cyl(1.75, 12.0, center=(6.0, -13.0, 6.0), axis="y", sections=14))
    return b_diff(b_union(adds), cutters)


# ---------------------------------------------------------------------------
# Full Kinematic Assembly Pose (EVERYTHING MOVING — 0.78 Hz Stride!)
# ---------------------------------------------------------------------------
def assemble_v4_walker(params: Dict[str, Any] | None = None, export_plates: bool = False) -> Dict[str, Any]:
    p = {**DEFAULT_V4_PARAMS, **(params or {})}
    sc = float(p["scale"])
    ls = float(p["leg_scale"])
    fw = float(p["foot_width_scale"])
    rib_n = max(6, min(12, int(p["rib_count"])))
    tail_n = max(6, min(12, int(p["tail_segments"])))
    phase = float(p["gait_phase"]) * 2.0 * math.pi

    skull = build_v4_skull_upper(p)
    jaw = build_v4_jaw_lower(p)
    chassis = build_v4_chassis_core()
    rib_l = build_v4_torso_rib_armor(1.0, rib_n)
    rib_r = build_v4_torso_rib_armor(-1.0, rib_n)
    arm_l = build_v4_forearm(1.0)
    arm_r = build_v4_forearm(-1.0)
    thigh_l = build_v4_thigh(1.0, ls)
    thigh_r = build_v4_thigh(-1.0, ls)
    shin_l = build_v4_shin(1.0, ls)
    shin_r = build_v4_shin(-1.0, ls)
    rod = build_v4_linkage_rod(64.0 * ls)
    ankle = build_v4_ankle(ls)
    foot = build_v4_foot(fw)
    neck_segs = [build_v4_neck_segment(i, 3) for i in range(3)]
    tail_segs = [build_v4_tail_segment(i, tail_n) for i in range(tail_n)]
    coupon = build_v4_coupon_varABC()

    # --- Pose entire walking dinosaur in realistic low crouched predatory mid-stride! ---
    hip_z = 138.0 * ls
    body_pitch_deg = -4.0 + 4.5 * math.sin(phase)
    body_bob_z = 5.0 * math.cos(2.0 * phase)
    body_T = np.eye(4)
    body_T[:3, :3] = Rotation.from_euler("y", body_pitch_deg, degrees=True).as_matrix()
    body_T[:3, 3] = [0.0, 0.0, hip_z + body_bob_z]

    def xf(m: trimesh.Trimesh, T: np.ndarray) -> trimesh.Trimesh:
        c = m.copy()
        c.apply_transform(T)
        return c

    assembled = [xf(chassis, body_T), xf(rib_l, body_T), xf(rib_r, body_T)]

    # Forearms on front-lower chest
    for arm, side in [(arm_l, 1.0), (arm_r, -1.0)]:
        T_arm = body_T @ trimesh.transformations.translation_matrix([58, side * 42.0, -16])
        assembled.append(xf(arm, T_arm))

    # Short ultra-thick muscular neck (3 overlapping collars tight to shoulders!)
    cur_T = body_T @ trimesh.transformations.translation_matrix([70, 0, 12])
    nyaw = float(p["neck_yaw_deg"]) / 3.0
    npitch = (float(p["neck_pitch_deg"]) - 4.0) / 3.0
    for i, nseg in enumerate(neck_segs):
        R_n = np.eye(4)
        R_n[:3, :3] = Rotation.from_euler("yz", [npitch - 4.0 + i * 3.5, nyaw], degrees=True).as_matrix()
        cur_T = cur_T @ R_n @ trimesh.transformations.translation_matrix([11.5, 0, 0])
        assembled.append(xf(nseg, cur_T))

    # Skull + hinged open Jaw pulled tight onto front neck gimbal!
    T_skull = cur_T @ trimesh.transformations.translation_matrix([22.0, 0, -6.0])
    R_sk = np.eye(4)
    R_sk[:3, :3] = Rotation.from_euler("y", 10.0, degrees=True).as_matrix()
    T_skull = T_skull @ R_sk
    assembled.append(xf(skull, T_skull))

    # Jaw opens around exact coaxial pivot (X=2, Z=5)!
    j_ang = float(p["jaw_open_deg"])
    T_jaw_piv = trimesh.transformations.translation_matrix([2, 0, 5])
    R_jaw = np.eye(4)
    R_jaw[:3, :3] = Rotation.from_euler("y", j_ang, degrees=True).as_matrix()
    T_jaw = T_skull @ T_jaw_piv @ R_jaw @ trimesh.transformations.translation_matrix([-2, 0, -5])
    assembled.append(xf(jaw, T_jaw))

    # 10-Segment Articulated Tail sweeping seamlessly down from arched pelvis!
    t_T = body_T @ trimesh.transformations.translation_matrix([-70, 0, 14])
    for i, tseg in enumerate(tail_segs):
        f = i / max(1, tail_n - 1)
        seg_l = 22.0 - f * 8.0
        sway = 5.5 * math.sin(phase - i * 0.45)
        droop = 3.2 - f * 3.0
        R_t = np.eye(4)
        R_t[:3, :3] = Rotation.from_euler("yz", [droop, sway], degrees=True).as_matrix()
        t_T = t_T @ R_t @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 4.0), 0, 0])
        assembled.append(xf(tseg, t_T))
        t_T = t_T @ trimesh.transformations.translation_matrix([-(seg_l * 0.5 + 1.5), 0, 0])

    # Left & Right Stocky Articulated Legs (Hip -> Thigh -> Knee -> Shin -> Ankle -> Foot!)
    for side, th_m, sh_m, ph_off in [(1.0, thigh_l, shin_l, 0.0), (-1.0, thigh_r, shin_r, math.pi)]:
        sp = phase + ph_off
        hip_ang = 16.0 * math.sin(sp)
        knee_ang = -12.0 + 14.0 * max(0.0, math.cos(sp))
        ank_ang = -(hip_ang + knee_ang) * 0.72
        foot_lvl = -(body_pitch_deg + hip_ang + knee_ang + ank_ang)

        T_hip = body_T @ trimesh.transformations.translation_matrix([-14, side * 42.0, -8])
        R_hip = np.eye(4); R_hip[:3, :3] = Rotation.from_euler("y", hip_ang, degrees=True).as_matrix()
        T_th = T_hip @ R_hip
        assembled.append(xf(th_m, T_th))

        T_knee = T_th @ trimesh.transformations.translation_matrix([36.0 * ls, 0, -54.0 * ls])
        R_kn = np.eye(4); R_kn[:3, :3] = Rotation.from_euler("y", knee_ang, degrees=True).as_matrix()
        T_sh = T_knee @ R_kn
        assembled.append(xf(sh_m, T_sh))

        T_rod = T_hip @ trimesh.transformations.translation_matrix([-16, side * 10.0, 16])
        R_rd = np.eye(4); R_rd[:3, :3] = Rotation.from_euler("y", 56.0 + hip_ang, degrees=True).as_matrix()
        assembled.append(xf(rod, T_rod @ R_rd))

        T_ank_j = T_sh @ trimesh.transformations.translation_matrix([-36.0 * ls, 0, -48.0 * ls])
        R_an = np.eye(4); R_an[:3, :3] = Rotation.from_euler("y", ank_ang, degrees=True).as_matrix()
        T_an = T_ank_j @ R_an
        assembled.append(xf(ankle, T_an))

        T_ft_j = T_an @ trimesh.transformations.translation_matrix([22.0 * ls, 0, -32.0 * ls])
        R_ft = np.eye(4); R_ft[:3, :3] = Rotation.from_euler("y", foot_lvl, degrees=True).as_matrix()
        T_ft = T_ft_j @ R_ft @ trimesh.transformations.translation_matrix([0, 0, -19.0])
        assembled.append(xf(foot, T_ft))

    full = trimesh.util.concatenate(assembled)
    if abs(sc - 1.0) > 1e-4:
        full.apply_scale(sc)
    full = place_on_bed(full)

    # --- Export all 12 watertight printable P1S plates! ---
    plate_rows = []
    if export_plates:
        OUT.mkdir(parents=True, exist_ok=True)
        # Pack multi-part plates cleanly side-by-side on flat bed (<=240 mm)
        def pack_row(meshes: List[trimesh.Trimesh], gap: float = 8.0, cols: int = 4) -> trimesh.Trimesh:
            placed = []
            x_cur = y_cur = row_max_y = 0.0
            for idx, m in enumerate(meshes):
                c = place_on_bed(m)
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

        # Orient flat-printable parts cleanly
        rot_flat_y = trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0])
        plates = [
            ("trex_v4_00_coupon_varABC.stl", place_on_bed(coupon)),
            ("trex_v4_01_skull_upper.stl", place_on_bed(skull)),
            ("trex_v4_02_jaw_lower.stl", place_on_bed(jaw)),
            ("trex_v4_03_neck_pack.stl", pack_row(neck_segs, gap=8.0, cols=2)),
            ("trex_v4_04_chassis_core.stl", place_on_bed(chassis)),
            ("trex_v4_05_torso_ribs_L_R.stl", pack_row([rib_l.copy().apply_transform(rot_flat_y), rib_r.copy().apply_transform(rot_flat_y)], gap=10.0, cols=1)),
            ("trex_v4_06_forearms_pair.stl", pack_row([arm_l.copy().apply_transform(rot_flat_y), arm_r.copy().apply_transform(rot_flat_y)], gap=10.0, cols=2)),
            ("trex_v4_07_thighs_pair.stl", pack_row([thigh_l.copy().apply_transform(rot_flat_y), thigh_r.copy().apply_transform(rot_flat_y)], gap=10.0, cols=2)),
            ("trex_v4_08_shins_linkages.stl", pack_row([shin_l.copy().apply_transform(rot_flat_y), shin_r.copy().apply_transform(rot_flat_y), rod.copy().apply_transform(rot_flat_y), rod.copy().apply_transform(rot_flat_y)], gap=8.0, cols=2)),
            ("trex_v4_09_ankles_pair.stl", pack_row([ankle.copy().apply_transform(rot_flat_y), ankle.copy().apply_transform(rot_flat_y)], gap=10.0, cols=2)),
            ("trex_v4_10_feet_pair.stl", pack_row([foot.copy(), foot.copy()], gap=10.0, cols=2)),
            ("trex_v4_11_tail_segments.stl", pack_row(tail_segs, gap=7.0, cols=4)),
        ]
        for fname, mesh_p in plates:
            if abs(sc - 1.0) > 1e-4 and fname not in ("trex_v4_03_neck_pack.stl", "trex_v4_05_torso_ribs_L_R.stl", "trex_v4_06_forearms_pair.stl", "trex_v4_07_thighs_pair.stl", "trex_v4_08_shins_linkages.stl", "trex_v4_09_ankles_pair.stl", "trex_v4_10_feet_pair.stl", "trex_v4_11_tail_segments.stl"):
                mesh_p = place_on_bed(mesh_p.copy().apply_scale(sc))
            mesh_p.export(str(OUT / fname))
            ext = [round(float(v), 2) for v in mesh_p.bounding_box.extents]
            vol = round(abs(float(mesh_p.volume)) / 1000.0, 2) if mesh_p.is_watertight else 0.0
            # Realistic 3w+15% gyroid mass factor (~0.38 * 1.24 g/cm3)
            est_g = round(vol * 1.24 * 0.38, 1)
            plate_rows.append({
                "file": fname,
                "tris": len(mesh_p.faces),
                "bbox_mm": ext,
                "volume_cm3": vol,
                "est_grams": est_g,
                "watertight": bool(mesh_p.is_watertight),
                "safe_240_margin": all(d <= 240.0 for d in ext),
            })
        full.export(str(OUT / "trex_v4_assembled_walker.stl"))
        (OUT / "metrics.json").write_text(json.dumps(plate_rows, indent=2))

    return {
        "mesh": full,
        "parameters": p,
        "plates": plate_rows,
        "bbox_mm": [round(float(v), 1) for v in full.bounding_box.extents],
        "tris": len(full.faces),
    }


def main():
    t0 = time.time()
    print("Building Intricate Full-Body Mechanical Walking T-Rex v4.0 (12 P1S Plates)...")
    res = assemble_v4_walker(DEFAULT_V4_PARAMS, export_plates=True)
    wt = sum(1 for r in res["plates"] if r["watertight"])
    sf = sum(1 for r in res["plates"] if r["safe_240_margin"])
    tot_g = round(sum(r["est_grams"] for r in res["plates"]), 1)
    print(f"\n=== DONE in {time.time() - t0:.1f}s! T-REX v4.0 FULL WALKING MECH ===")
    print(f"Assembled showcase: {res['tris']} tris | bbox={res['bbox_mm']} mm")
    print(f"Printable plates:   {wt}/{len(res['plates'])} watertight | {sf}/{len(res['plates'])} <=240mm | ~{tot_g} g (3w+15% est)")
    for r in res["plates"]:
        print(f"  {r['file']:32s} | tris={r['tris']:6d} | bbox={str(r['bbox_mm']):24s} | wt={str(r['watertight']):5s} | <=240={str(r['safe_240_margin']):5s} | ~{r['est_grams']:5.1f}g")


if __name__ == "__main__":
    main()
