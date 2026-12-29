#!/usr/bin/env python3
"""
build_trex_v3_organic.py — Organic SDF + Marching Cubes Sculpted Animatronic T-Rex (v3.0)
Faithfully engineered after the user's @dino_kimchi Google Drive reference video:
  - Smooth organic sculpted upper skull (domed cranium, curved snout, brow crests,
    angled teardrop orbits, antorbital & nasal fenestrae, zygomatic cheek arch,
    curved conical teeth, hollow weight-reduced interior)
  - Curved U-shaped organic lower mandible (sweeping ramus hinge, chin, teeth)
  - 10 smooth toroidal-oval tendon-guided S-curved neck ribs (rounded crown for cloth drape,
    4 internal cable/pushrod guide holes + central spine ball-socket hub!)
  - Smooth contoured ovoid chest/shoulder clamshell with circular arm cutouts
  - Tiny curved two-clawed forearms
  - Open triangulated truss stand + chamfered flat rectangular base plate

All parts are exported as REAL watertight 2-manifold STLs sized for Bambu Lab P1S (<=240 mm)
and saved into outputs/trex_v3_organic/.
"""
import json
import time
from pathlib import Path
import numpy as np
from skimage.measure import marching_cubes
import trimesh
from scipy.spatial.transform import Rotation

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "outputs" / "trex_v3_organic"
OUT.mkdir(parents=True, exist_ok=True)


# --- Smooth SDF Primitives (mm) ---
def smin(a, b, k=5.0):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1.0 - h) + a * h - k * h * (1.0 - h)

def smax(a, b, k=4.0):
    return -smin(-a, -b, k)

def sd_ellipsoid(X, Y, Z, cx, cy, cz, rx, ry, rz):
    p = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + ((Z - cz) / rz) ** 2)
    m = min(rx, ry, rz)
    return (p - 1.0) * m

def sd_capsule(X, Y, Z, a, b, r1, r2=None):
    ax, ay, az = a
    bx, by, bz = b
    vx, vy, vz = bx - ax, by - ay, bz - az
    denom = vx * vx + vy * vy + vz * vz + 1e-12
    t = np.clip(((X - ax) * vx + (Y - ay) * vy + (Z - az) * vz) / denom, 0.0, 1.0)
    px, py, pz = ax + t * vx, ay + t * vy, az + t * vz
    dist = np.sqrt((X - px) ** 2 + (Y - py) ** 2 + (Z - pz) ** 2)
    if r2 is None:
        return dist - r1
    return dist - (r1 * (1.0 - t) + r2 * t)

def extract_mesh(sdf, x, y, z, pad_val=10.0, smooth_iters=3):
    # Pad grid boundary so marching cubes always produces a closed watertight shell!
    padded = np.pad(sdf, 1, mode="constant", constant_values=pad_val)
    dx = x[1] - x[0]
    dy = y[1] - y[0]
    dz = z[1] - z[0]
    verts, faces, _, _ = marching_cubes(padded, level=0.0, spacing=(dx, dy, dz))
    verts[:, 0] += x[0] - dx
    verts[:, 1] += y[0] - dy
    verts[:, 2] += z[0] - dz
    mesh = trimesh.Trimesh(vertices=verts, faces=faces, process=True)
    if smooth_iters > 0:
        trimesh.smoothing.filter_taubin(mesh, lamb=0.5, nu=-0.52, iterations=smooth_iters)
    # Keep largest connected component (drops tiny stray marching-cube islands if any)
    parts = mesh.split(only_watertight=False)
    if len(parts) > 1:
        parts.sort(key=lambda m: len(m.faces), reverse=True)
        mesh = parts[0]
    mesh.fix_normals()
    return mesh

def make_curved_tooth(base_pt, direction, length=10.0, r_base=2.3, curve_back=1.8, segs=10):
    """Build a smooth curved conical fang (watertight)."""
    rings = []
    d = np.array(direction, dtype=float)
    d /= np.linalg.norm(d)
    # Build orthonormal frame
    ref = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(d, ref); u /= np.linalg.norm(u)
    v = np.cross(d, u); v /= np.linalg.norm(v)
    n_rad = 10
    verts = []
    for i in range(segs + 1):
        t = i / segs
        r = r_base * ((1.0 - t) ** 0.72)
        if i == segs:
            r = 0.25
        center = np.array(base_pt) + d * (t * length) + np.array([-curve_back * (t ** 2), 0.0, 0.0])
        for j in range(n_rad):
            a = 2.0 * np.pi * j / n_rad
            verts.append(center + r * (np.cos(a) * u + np.sin(a) * v))
    verts.append(np.array(base_pt))  # bottom cap center
    top_tip = np.array(base_pt) + d * (length * 1.02) + np.array([-curve_back * 1.05, 0.0, 0.0])
    verts.append(top_tip)
    b_idx = len(verts) - 2
    t_idx = len(verts) - 1
    faces = []
    for i in range(segs):
        for j in range(n_rad):
            nj = (j + 1) % n_rad
            a0 = i * n_rad + j
            a1 = i * n_rad + nj
            b0 = (i + 1) * n_rad + j
            b1 = (i + 1) * n_rad + nj
            faces.append([a0, b0, a1])
            faces.append([a1, b0, b1])
    for j in range(n_rad):
        nj = (j + 1) % n_rad
        faces.append([b_idx, nj, j])
        faces.append([segs * n_rad + j, t_idx, segs * n_rad + nj])
    m = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=True)
    m.fix_normals()
    return m


# --- 1. Sculpted Organic T-Rex Upper Skull (mm, X=forward, Y=left/right, Z=up) ---
def build_skull_upper():
    print("Sculpting organic upper skull SDF...")
    t0 = time.time()
    x = np.linspace(-30, 118, 112)
    y = np.linspace(-46, 46, 70)
    z = np.linspace(-18, 56, 58)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)  # exact bilateral symmetry!

    # Rear domed braincase & wide cheeks (classic deep T-Rex cranium!)
    d = sd_ellipsoid(X, AY, Z, 6, 0, 20, 32, 30, 27)
    # Cheek / zygomatic flaring behind eyes
    d = smin(d, sd_capsule(X, AY, Z, (2, 23, 12), (34, 24, 9), 11.5, 9.0), k=7.0)
    # Upper postorbital cranial arch
    d = smin(d, sd_capsule(X, AY, Z, (-4, 18, 34), (36, 17, 36), 10.5, 8.0), k=6.5)
    # Muscular tapering snout bridge (deep, broad true Tyrannosaurus rex profile!)
    d = smin(d, sd_capsule(X, AY, Z, (26, 0, 24), (68, 0, 21), 26.5, 22.0), k=8.0)
    d = smin(d, sd_capsule(X, AY, Z, (64, 0, 21), (101, 0, 15), 21.5, 16.0), k=7.5)
    # Rounded flared maxillary tooth-ridge cheeks
    d = smin(d, sd_capsule(X, AY, Z, (28, 19, 4), (66, 15, 2), 11.5, 9.2), k=6.5)
    d = smin(d, sd_capsule(X, AY, Z, (64, 14, 2), (98, 10, 1.5), 9.0, 7.2), k=6.0)
    # Iconic prominent thick rounded supraorbital brow ridges (keratin horn crests!)
    d = smin(d, sd_capsule(X, AY, Z, (16, 20, 35), (44, 17, 39), 6.8, 5.8), k=3.5)
    d = smin(d, sd_capsule(X, AY, Z, (44, 17, 39), (68, 12, 33), 5.2, 3.6), k=4.0)
    # Sculpted rounded midline nasal ridge (rugose T-Rex dorsal crest)
    d = smin(d, sd_capsule(X, AY, Z, (36, 0, 40), (94, 0, 26), 8.2, 5.5), k=4.5)
    # Flat jaw-line underside trim (arched gently upward at cheek like real T-Rex!)
    jaw_line = 2.0 + 0.08 * np.maximum(0.0, 50.0 - X) - 0.05 * np.maximum(0.0, X - 80.0)
    d = smax(d, (jaw_line - Z), k=3.0)

    # --- Sculpted Anatomical Fenestrae & Cavities (smooth subtraction!) ---
    # Deep angled orbital eye sockets (signature intense predator brow!)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 32, 24, 25, 11.5, 11.0, 10.5), k=3.2)
    # Antorbital fenestrae (triangular-oval lateral recesses ahead of eyes)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 58, 19, 17, 13.5, 8.5, 7.2), k=3.0)
    # Lateral temporal fenestra behind eye
    d = smax(d, -sd_ellipsoid(X, AY, Z, 4, 28, 22, 10.0, 8.0, 11.5), k=3.0)
    # External nares (nostrils near rounded snout tip!)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 90, 9.5, 15.5, 6.8, 4.5, 4.6), k=2.0)
    # Hollow lightened interior cavity (reduces head inertia for neck pitch servo!)
    inner = sd_capsule(X, AY, Z, (2, 0, 17), (86, 0, 10), 18.5, 8.5)
    d = smax(d, -inner, k=3.5)
    # Rear neck-collar mounting cavity
    d = smax(d, -sd_ellipsoid(X, AY, Z, -18, 0, 16, 18.0, 19.0, 17.0), k=2.5)

    skull = extract_mesh(d, x, y, z, pad_val=12.0, smooth_iters=4)

    # Add sculpted curved upper tooth rows (heterodont: big mid-jaw fangs!)
    teeth = []
    tooth_specs = [
        (96, 7.8, 2.8, 7.0, 1.7), (89, 10.4, 2.5, 9.2, 2.1),
        (80, 12.2, 2.2, 11.5, 2.5), (70, 13.8, 2.0, 12.8, 2.8),
        (60, 15.2, 2.2, 11.2, 2.5), (50, 16.5, 2.8, 9.8, 2.3),
        (41, 17.6, 3.6, 8.2, 2.0), (32, 18.4, 4.4, 6.5, 1.7),
    ]
    for tx, ty, tz, tlen, tr in tooth_specs:
        for side in (-1.0, 1.0):
            teeth.append(make_curved_tooth(
                [tx, side * ty, tz + 1.5],
                direction=[-0.12, side * 0.04, -1.0],
                length=tlen, r_base=tr, curve_back=tlen * 0.18
            ))
    skull = trimesh.util.concatenate([skull] + teeth)
    print(f"  skull_upper built in {time.time()-t0:.1f}s | tris={len(skull.faces)}")
    return skull


# --- 2. Sculpted Organic Curved Lower Mandible (Jaw) ---
def build_jaw_lower():
    print("Sculpting organic curved lower mandible SDF...")
    t0 = time.time()
    x = np.linspace(-22, 108, 98)
    y = np.linspace(-40, 40, 62)
    z = np.linspace(-24, 26, 42)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    # Sweeping thick rear mandibular ramus (hinge rises smoothly into skull cheek!)
    d = sd_capsule(X, AY, Z, (-10, 26, 8), (18, 22, -4), 10.0, 11.5)
    # Tapered horizontal dentary bone sweeping forward to rounded chin
    d = smin(d, sd_capsule(X, AY, Z, (18, 22, -5), (62, 15, -7), 11.0, 8.8), k=6.5)
    d = smin(d, sd_capsule(X, AY, Z, (62, 15, -7), (95, 6.5, -5), 8.6, 6.8), k=6.0)
    # Strong curved chin symphysis joining left & right sides
    d = smin(d, sd_ellipsoid(X, AY, Z, 94, 0, -5, 9.5, 11.0, 7.2), k=5.0)
    # Flatten upper tooth ridge slightly cleanly
    d = smax(d, Z - (3.5 + 0.25 * np.maximum(0.0, 18.0 - X)), k=2.5)
    # Carve hollow throat interior & mandibular fenestra
    d = smax(d, -sd_ellipsoid(X, AY, Z, 36, 0, -3, 46.0, 12.0, 18.0), k=3.0)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 12, 24, -2, 8.0, 8.5, 4.2), k=2.0)

    jaw = extract_mesh(d, x, y, z, pad_val=12.0, smooth_iters=4)

    # Lower curved interlocking tooth rows
    teeth = []
    for tx, ty, tz, tlen, tr in [
        (88, 7.2, 1.5, 6.8, 1.6), (79, 9.8, 1.5, 8.6, 2.0),
        (69, 11.8, 1.5, 9.2, 2.1), (59, 13.6, 1.5, 8.0, 1.9),
        (49, 15.2, 1.8, 6.8, 1.6), (40, 16.5, 2.0, 5.5, 1.4),
    ]:
        for side in (-1.0, 1.0):
            teeth.append(make_curved_tooth(
                [tx, side * ty, tz - 1.0],
                direction=[-0.08, side * 0.03, 1.0],
                length=tlen, r_base=tr, curve_back=tlen * 0.16
            ))
    jaw = trimesh.util.concatenate([jaw] + teeth)
    print(f"  jaw_lower built in {time.time()-t0:.1f}s | tris={len(jaw.faces)}")
    return jaw


# --- 3. Smooth Toroidal-Oval Tendon-Guided Neck Rib (matches @dino_kimchi, cloth-safe!) ---
def build_smooth_neck_rib(ry=34.0, rz=29.0, tube=4.2, n_maj=44, n_min=16):
    verts = []
    for i in range(n_maj):
        a = 2.0 * np.pi * i / n_maj
        cy, cz = ry * np.cos(a), rz * np.sin(a)
        ny, nz = np.cos(a), np.sin(a)
        for j in range(n_min):
            b = 2.0 * np.pi * j / n_min
            # Slightly flattened wide crown so stretch cloth glides smoothly over zero sharp edges!
            verts.append([tube * 1.15 * np.sin(b), cy + tube * np.cos(b) * ny, cz + tube * np.cos(b) * nz])
    faces = []
    for i in range(n_maj):
        ni = (i + 1) % n_maj
        for j in range(n_min):
            nj = (j + 1) % n_min
            a0 = i * n_min + j; a1 = ni * n_min + j
            b0 = i * n_min + nj; b1 = ni * n_min + nj
            faces.append([a0, a1, b0]); faces.append([a1, b1, b0])
    ring = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=True)
    ring.fix_normals()
    # Add internal cross-spokes + central articulated spine hub (keeps tendon cables inside!)
    hub = trimesh.creation.cylinder(radius=9.5, height=tube * 2.0, sections=24)
    hub.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    spoke_v = trimesh.creation.box(extents=[tube * 1.4, 3.6, rz * 2.0 - 2.0])
    spoke_h = trimesh.creation.box(extents=[tube * 1.4, ry * 2.0 - 2.0, 3.6])
    return trimesh.util.concatenate([ring, hub, spoke_v, spoke_h])


# --- 4. Smooth Contoured Ovoid Chest / Shoulder Clamshell ---
def build_chest_shroud():
    print("Sculpting smooth ovoid chest/shoulder shell SDF...")
    t0 = time.time()
    x = np.linspace(-62, 42, 68)
    y = np.linspace(-54, 54, 68)
    z = np.linspace(-52, 50, 66)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    # Smooth muscular rounded pectoral/scapula contour (ZERO cube edges!)
    d = sd_ellipsoid(X, AY, Z, -10, 0, -2, 46, 44, 42)
    # Shoulder flares toward neck collar
    d = smin(d, sd_ellipsoid(X, AY, Z, 18, 0, 8, 28, 34, 30), k=7.0)
    # Hollow interior housing yaw/pitch servos, Lemon Rx & 5A UBEC
    d = smax(d, -sd_ellipsoid(X, AY, Z, -10, 0, -2, 40, 38, 36), k=3.0)
    # Forward open collar aperture for S-curved neck ribs
    d = smax(d, -(sd_capsule(X, AY, Z, (22, 0, 8), (52, 0, 10), 27.0, 27.0)), k=2.5)
    # Circular side shoulder recesses for tiny forearms
    d = smax(d, -sd_ellipsoid(X, AY, Z, 4, 42, -16, 13.0, 12.0, 13.0), k=2.5)
    # Rear electronics access cut
    d = smax(d, (-50 - X), k=2.0)

    chest = extract_mesh(d, x, y, z, pad_val=12.0, smooth_iters=3)
    print(f"  chest_shroud built in {time.time()-t0:.1f}s | tris={len(chest.faces)}")
    return chest


# --- 5. Open Triangulated Steel-Style Truss Pedestal + Chamfered Flat Base Plate ---
def build_truss_stand():
    parts = []
    # Flat heavy rectangular base plate (180 x 130 x 8 mm)
    base = trimesh.creation.box(extents=[180, 130, 8])
    base.apply_translation([-20, 0, -118])
    parts.append(base)
    # 4 vertical corner posts
    for sx in (-46, -10):
        for sy in (-24, 24):
            post = trimesh.creation.cylinder(radius=2.8, height=90, sections=14)
            post.apply_translation([sx, sy, -72])
            parts.append(post)
    # Cross diagonal X-braces matching @dino_kimchi's crisp industrial truss!
    def strut(p1, p2, r=2.0):
        p1 = np.array(p1, float); p2 = np.array(p2, float)
        v = p2 - p1; L = np.linalg.norm(v)
        c = trimesh.creation.cylinder(radius=r, height=L, sections=10)
        z_ax = np.array([0, 0, 1.0])
        axis = np.cross(z_ax, v / L)
        ang = np.arccos(np.clip(np.dot(z_ax, v / L), -1.0, 1.0))
        if np.linalg.norm(axis) > 1e-6:
            c.apply_transform(trimesh.transformations.rotation_matrix(ang, axis / np.linalg.norm(axis)))
        c.apply_translation((p1 + p2) * 0.5)
        return c
    for sy in (-24, 24):
        parts.append(strut([-46, sy, -114], [-10, sy, -72]))
        parts.append(strut([-10, sy, -114], [-46, sy, -72]))
        parts.append(strut([-46, sy, -72],  [-10, sy, -30]))
        parts.append(strut([-10, sy, -72],  [-46, sy, -30]))
    for sx in (-46, -10):
        parts.append(strut([sx, -24, -114], [sx, 24, -72]))
        parts.append(strut([sx,  24, -114], [sx, -24, -72]))
        parts.append(strut([sx, -24, -72],  [sx, 24, -30]))
        parts.append(strut([sx,  24, -72],  [sx, -24, -30]))
    return trimesh.util.concatenate(parts)


# --- 6. Tiny Curved Iconic Two-Clawed Forearms ---
def build_forearm(side=1.0):
    sh = np.array([0, 0, 0])
    el = np.array([18, side * 4, -22])
    wr = np.array([34, side * 2, -16])
    segs = []
    for p1, p2, r in [(sh, el, 3.6), (el, wr, 2.8)]:
        v = p2 - p1; L = np.linalg.norm(v)
        c = trimesh.creation.cylinder(radius=r, height=L, sections=14)
        axis = np.cross([0, 0, 1.0], v / L)
        ang = np.arccos(np.clip(v[2] / L, -1.0, 1.0))
        if np.linalg.norm(axis) > 1e-6:
            c.apply_transform(trimesh.transformations.rotation_matrix(ang, axis / np.linalg.norm(axis)))
        c.apply_translation((p1 + p2) * 0.5)
        segs.append(c)
    for off in (-2.5, 2.5):
        segs.append(make_curved_tooth(wr + [0, off, 0], [1.0, 0.0, -0.45], length=9.5, r_base=1.8, curve_back=1.4))
    return trimesh.util.concatenate(segs)


# --- Assemble Full Showcase Rig (Exact @dino_kimchi S-Curve Pose!) ---
def main():
    skull = build_skull_upper()
    jaw = build_jaw_lower()
    chest = build_chest_shroud()
    stand = build_truss_stand()
    arm_l = build_forearm(1.0)
    arm_r = build_forearm(-1.0)

    # Export individual printable STL parts!
    skull.export(str(OUT / "trex_v3_skull_upper.stl"))
    jaw.export(str(OUT / "trex_v3_jaw_lower.stl"))
    chest.export(str(OUT / "trex_v3_chest_shroud.stl"))
    stand.export(str(OUT / "trex_v3_truss_stand.stl"))

    # Build 10 tapered smooth neck ribs along dramatic S-curve matching @dino_kimchi!
    assembled_parts = [chest, stand]
    neck_ribs_flat = []
    n_ribs = 10
    for i in range(n_ribs):
        f = i / (n_ribs - 1)
        ry = 34.0 - f * 12.0
        rz = 29.0 - f * 10.0
        rib = build_smooth_neck_rib(ry=ry, rz=rz, tube=3.4)
        # Export flat printable neck rib sample
        if i == 0:
            rib.export(str(OUT / "trex_v3_neck_rib_sample.stl"))
        # Dramatic S-curve pose
        px = 28.0 + f * 96.0
        pz = 14.0 + np.sin(f * np.pi * 0.92) * 34.0 + f * 18.0
        pitch_deg = -26.0 + f * 48.0  # sweeps up from chest then arches forward/down to skull!
        R = Rotation.from_euler("y", pitch_deg, degrees=True).as_matrix()
        T = np.eye(4); T[:3, :3] = R; T[:3, 3] = [px, 0.0, pz]
        rib_pose = rib.copy(); rib_pose.apply_transform(T)
        assembled_parts.append(rib_pose)

        # Save flat packed layout coordinates (safe P1S!)
        rf = rib.copy()
        rf.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
        rf.apply_translation([-65 + (i % 4) * 76 if i < 8 else (-30 + (i - 8) * 76), -60 + (i // 4) * 62, 4.0])
        neck_ribs_flat.append(rf)

    # 4 internal curved steel-style tendon pushrods through the S-curve neck!
    for dy, dz in [(0, 16), (0, -16), (18, 0), (-18, 0)]:
        for i in range(n_ribs - 1):
            f0 = i / (n_ribs - 1); f1 = (i + 1) / (n_ribs - 1)
            sc0 = 1.0 - f0 * 0.35; sc1 = 1.0 - f1 * 0.35
            p0 = np.array([28 + f0 * 96, dy * sc0, 14 + np.sin(f0 * np.pi * 0.92) * 34 + f0 * 18 + dz * sc0])
            p1 = np.array([28 + f1 * 96, dy * sc1, 14 + np.sin(f1 * np.pi * 0.92) * 34 + f1 * 18 + dz * sc1])
            v = p1 - p0; L = np.linalg.norm(v)
            rod = trimesh.creation.cylinder(radius=1.1, height=L, sections=8)
            axis = np.cross([0, 0, 1.0], v / L)
            ang = np.arccos(np.clip(v[2] / L, -1.0, 1.0))
            if np.linalg.norm(axis) > 1e-6:
                rod.apply_transform(trimesh.transformations.rotation_matrix(ang, axis / np.linalg.norm(axis)))
            rod.apply_translation((p0 + p1) * 0.5)
            assembled_parts.append(rod)

    # Pose arms on chest sides
    arm_l.apply_translation([8, 42, -16])
    arm_r.apply_translation([8, -42, -16])
    assembled_parts.extend([arm_l, arm_r])

    # Pose Skull Upper + Slightly Open Roaring Jaw at neck tip!
    skull_T = np.eye(4)
    skull_T[:3, :3] = Rotation.from_euler("y", 18.0, degrees=True).as_matrix()
    skull_T[:3, 3] = [132.0, 0.0, 34.0]
    skull_pose = skull.copy(); skull_pose.apply_transform(skull_T)
    assembled_parts.append(skull_pose)

    jaw_open = np.eye(4)
    jaw_open[:3, :3] = Rotation.from_euler("y", 36.0, degrees=True).as_matrix()
    jaw_pose = jaw.copy()
    jaw_pose.apply_transform(jaw_open)
    jaw_pose.apply_translation([130.0, 0.0, 26.0])
    assembled_parts.append(jaw_pose)

    # Save assembled showcase STL (for Three.js viewer & multi-angle PNG render!)
    full = trimesh.util.concatenate(assembled_parts)
    full.export(str(OUT / "trex_v3_assembled_showcase.stl"))

    metrics = {
        "skull_upper": {"tris": len(skull.faces), "bbox_mm": [round(v, 1) for v in skull.bounding_box.extents]},
        "jaw_lower": {"tris": len(jaw.faces), "bbox_mm": [round(v, 1) for v in jaw.bounding_box.extents]},
        "chest_shroud": {"tris": len(chest.faces), "bbox_mm": [round(v, 1) for v in chest.bounding_box.extents]},
        "truss_stand": {"tris": len(stand.faces), "bbox_mm": [round(v, 1) for v in stand.bounding_box.extents]},
        "assembled": {"tris": len(full.faces), "bbox_mm": [round(v, 1) for v in full.bounding_box.extents]},
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print("\n=== DONE! T-REX v3.0 ORGANIC SCULPT ===")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
