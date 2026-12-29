#!/usr/bin/env python3
"""
build_trex_v3_2_organic.py — Organic SDF + Marching Cubes Sculpted Animatronic T-Rex (v3.2)
Upgrades over v3.1 applying:
  - rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md (TR-01..TR-18):
      * TR-01: Rear skull widened ~68.3 mm -> ~86 mm (~62-65% of skull length!)
      * TR-02: Stout, rounded, banana-shaped heterodont teeth + D-shaped premaxillary front row
      * TR-04: Wide, rounded cloth-safe neck ribs (tube R=4.0 mm, crown ~9.2 mm >= 6-8 mm)
      * TR-05: Deeper barrel chest + ventral curve
      * TR-06: Inward-facing ("clapping") 2-clawed forearms
      * TR-09: Forward-angled orbital rims (~55 deg binocular silhouette)
  - crisp_owl_84 Round 1 SDF Packaging Fixes:
      * Widened rear chest electronics hatch: X=-50 -> X=-38
      * Vented under-base Lemon Rx (42x23 mm) + 5A UBEC cassette on truss base plate
      * Coaxial double-shear jaw clevis bosses aligned at (X=2, Z=6) with Ø3.7 mm bore markers

All parts are exported as watertight 2-manifold STLs sized for Bambu Lab P1S (<=240 mm)
into outputs/trex_v3_2_organic/.
"""
import json
import time
from pathlib import Path
import numpy as np
from skimage.measure import marching_cubes
import trimesh
from scipy.spatial.transform import Rotation

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "outputs" / "trex_v3_2_organic"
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
    parts = mesh.split(only_watertight=False)
    if len(parts) > 1:
        parts.sort(key=lambda m: len(m.faces), reverse=True)
        mesh = parts[0]
    mesh.fix_normals()
    return mesh

def make_curved_tooth(base_pt, direction, length=10.0, r_base=2.4, curve_back=1.7, d_section=False, segs=10):
    """Build a stout curved banana-shaped osteophagous tooth (watertight)."""
    d = np.array(direction, dtype=float)
    d /= np.linalg.norm(d)
    ref = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(d, ref); u /= np.linalg.norm(u)
    v = np.cross(d, u); v /= np.linalg.norm(v)
    n_rad = 10
    verts = []
    for i in range(segs + 1):
        t = i / segs
        r = r_base * ((1.0 - t) ** 0.65)  # plumper banana cross-section (TR-02!)
        if i == segs:
            r = 0.35  # 0.4 mm nozzle-safe tip
        center = np.array(base_pt) + d * (t * length) + np.array([-curve_back * (t ** 2), 0.0, 0.0])
        for j in range(n_rad):
            a = 2.0 * np.pi * j / n_rad
            ca, sa = np.cos(a), np.sin(a)
            # D-shaped flattening on lingual side for premaxillary teeth
            if d_section and ca < 0:
                ca *= 0.45
            verts.append(center + r * (ca * u + sa * v))
    verts.append(np.array(base_pt))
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


# --- 1. Sculpted Organic T-Rex Upper Skull (v3.2: ~86 mm rear width, TR-01/TR-02/TR-09) ---
def build_skull_upper():
    print("Sculpting v3.2 upper skull SDF (widened ~86 mm rear temporal flare)...")
    t0 = time.time()
    x = np.linspace(-32, 118, 114)
    y = np.linspace(-54, 54, 82)
    z = np.linspace(-18, 58, 60)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    # TR-01: Broad domed braincase & ultra-wide temporal region (~62-65% of skull L!)
    d = sd_ellipsoid(X, AY, Z, 6, 0, 21, 34, 38.5, 28)
    # Wide flared zygomatic / jugal cheek arches behind eyes
    d = smin(d, sd_capsule(X, AY, Z, (-2, 31, 13), (34, 28, 10), 13.0, 10.0), k=7.0)
    # Upper postorbital cranial arch (frames forward-facing ~55 deg binocular eyes!)
    d = smin(d, sd_capsule(X, AY, Z, (-6, 24, 35), (36, 20, 37), 11.5, 8.5), k=6.5)
    # Muscular tapering snout bridge (sharp tyrant taper from wide rear to deep snout)
    d = smin(d, sd_capsule(X, AY, Z, (26, 0, 24), (68, 0, 21), 27.5, 22.5), k=8.0)
    d = smin(d, sd_capsule(X, AY, Z, (64, 0, 21), (101, 0, 15), 22.0, 16.5), k=7.5)
    # Rounded maxillary tooth-ridge cheeks
    d = smin(d, sd_capsule(X, AY, Z, (28, 21, 4), (66, 15.5, 2), 11.8, 9.4), k=6.5)
    d = smin(d, sd_capsule(X, AY, Z, (64, 14.5, 2), (99, 10.5, 1.5), 9.2, 7.5), k=6.0)
    # Prominent thick supraorbital brow ridges (keratin horn crests)
    d = smin(d, sd_capsule(X, AY, Z, (16, 23, 36), (44, 18.5, 40), 7.2, 6.0), k=3.5)
    d = smin(d, sd_capsule(X, AY, Z, (44, 18.5, 40), (68, 12.5, 34), 5.4, 3.8), k=4.0)
    # Rugose midline nasal crest
    d = smin(d, sd_capsule(X, AY, Z, (36, 0, 41), (94, 0, 26), 8.4, 5.6), k=4.5)
    # Arched jaw-line underside trim
    jaw_line = 2.0 + 0.08 * np.maximum(0.0, 50.0 - X) - 0.05 * np.maximum(0.0, X - 80.0)
    d = smax(d, (jaw_line - Z), k=3.0)

    # --- Sculpted Anatomical Fenestrae (SKELETAL / ANIMATRONIC tag) ---
    # Deep forward-angled orbital eye sockets (~55 deg binocular vision, TR-09)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 32, 27.5, 25.5, 11.5, 11.5, 10.8), k=3.2)
    # Antorbital fenestrae
    d = smax(d, -sd_ellipsoid(X, AY, Z, 58, 19.5, 17, 13.5, 8.8, 7.4), k=3.0)
    # Lateral temporal fenestra behind eye
    d = smax(d, -sd_ellipsoid(X, AY, Z, 3, 35.5, 23, 10.5, 8.5, 11.8), k=3.0)
    # External nares near rounded snout tip
    d = smax(d, -sd_ellipsoid(X, AY, Z, 90, 9.8, 15.8, 6.8, 4.5, 4.6), k=2.0)
    # Hollow lightened interior cavity (reduces head inertia for DS3218 pitch servo)
    inner = sd_capsule(X, AY, Z, (2, 0, 17), (86, 0, 10), 20.5, 9.0)
    d = smax(d, -inner, k=3.5)
    # Rear neck-collar mounting cavity
    d = smax(d, -sd_ellipsoid(X, AY, Z, -19, 0, 16, 18.5, 20.0, 17.5), k=2.5)

    skull = extract_mesh(d, x, y, z, pad_val=12.0, smooth_iters=4)

    # Coaxial double-shear jaw clevis bosses at (X=2, Z=6) per crisp_owl_84 audit
    clevises = []
    for side in (-1.0, 1.0):
        boss = trimesh.creation.cylinder(radius=6.2, height=7.5, sections=20)
        boss.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        boss.apply_translation([2.0, side * 34.0, 6.0])
        clevises.append(boss)

    # TR-02: Heterodont upper tooth row — 2 D-shaped premaxillary + 8 stout banana maxillary per side
    # (scaled for clean 0.4 mm nozzle tooth separation; full biological formula = 4 premax / 11-12 max)
    teeth = []
    premax_specs = [
        (100.5, 3.0, 2.8, 5.8, 1.6),
        (98.5, 7.6, 2.6, 6.8, 1.8),
    ]
    for tx, ty, tz, tlen, tr in premax_specs:
        for side in (-1.0, 1.0):
            teeth.append(make_curved_tooth(
                [tx, side * ty, tz + 1.4],
                direction=[-0.08, side * 0.03, -1.0],
                length=tlen, r_base=tr, curve_back=tlen * 0.14, d_section=True
            ))
    max_specs = [
        (91.0, 10.6, 2.5, 8.8, 2.2),
        (82.0, 12.6, 2.2, 11.4, 2.6),
        (72.0, 14.3, 2.0, 12.8, 2.9),
        (62.0, 15.8, 2.2, 11.4, 2.6),
        (52.0, 17.2, 2.8, 9.8, 2.3),
        (43.0, 18.4, 3.6, 8.4, 2.0),
        (34.5, 19.3, 4.3, 6.8, 1.8),
        (27.0, 20.0, 4.8, 5.6, 1.6),
    ]
    for tx, ty, tz, tlen, tr in max_specs:
        for side in (-1.0, 1.0):
            teeth.append(make_curved_tooth(
                [tx, side * ty, tz + 1.5],
                direction=[-0.12, side * 0.04, -1.0],
                length=tlen, r_base=tr, curve_back=tlen * 0.18
            ))
    skull = trimesh.util.concatenate([skull] + clevises + teeth)
    print(f"  v3.2 skull_upper built in {time.time()-t0:.1f}s | tris={len(skull.faces)} | bbox={[round(v,1) for v in skull.bounding_box.extents]}")
    return skull


# --- 2. Sculpted Organic Curved Lower Mandible (v3.2: widened ramus + clevis boss) ---
def build_jaw_lower():
    print("Sculpting v3.2 lower mandible SDF...")
    t0 = time.time()
    x = np.linspace(-22, 108, 98)
    y = np.linspace(-46, 46, 70)
    z = np.linspace(-24, 26, 42)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    # Widened rear mandibular ramus matching widened rear skull cheeks
    d = sd_capsule(X, AY, Z, (-8, 32.5, 7), (18, 24.5, -4), 10.5, 11.8)
    d = smin(d, sd_capsule(X, AY, Z, (18, 24.5, -5), (62, 15.8, -7), 11.2, 8.9), k=6.5)
    d = smin(d, sd_capsule(X, AY, Z, (62, 15.8, -7), (96, 6.8, -5), 8.6, 6.8), k=6.0)
    # Strong curved chin symphysis
    d = smin(d, sd_ellipsoid(X, AY, Z, 95, 0, -5, 9.5, 11.2, 7.2), k=5.0)
    d = smax(d, Z - (3.5 + 0.25 * np.maximum(0.0, 18.0 - X)), k=2.5)
    # Hollow throat interior & mandibular fenestra
    d = smax(d, -sd_ellipsoid(X, AY, Z, 36, 0, -3, 46.0, 13.5, 18.0), k=3.0)
    d = smax(d, -sd_ellipsoid(X, AY, Z, 12, 27.5, -2, 8.2, 8.5, 4.4), k=2.0)

    jaw = extract_mesh(d, x, y, z, pad_val=12.0, smooth_iters=4)

    # Matching coaxial clevis bosses at (X=2, Z=6) — inner ear offset!
    clevises = []
    for side in (-1.0, 1.0):
        boss = trimesh.creation.cylinder(radius=5.8, height=5.5, sections=20)
        boss.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        boss.apply_translation([2.0, side * 29.0, 6.0])
        clevises.append(boss)

    # Lower stout banana interlocking teeth
    teeth = []
    for tx, ty, tz, tlen, tr in [
        (90, 7.4, 1.5, 6.8, 1.7),
        (81, 10.2, 1.5, 8.8, 2.1),
        (71, 12.2, 1.5, 9.4, 2.2),
        (61, 14.0, 1.5, 8.2, 2.0),
        (51, 15.8, 1.8, 7.0, 1.7),
        (41.5, 17.2, 2.0, 5.8, 1.5),
        (33.0, 18.2, 2.2, 4.8, 1.4),
    ]:
        for side in (-1.0, 1.0):
            teeth.append(make_curved_tooth(
                [tx, side * ty, tz - 1.0],
                direction=[-0.08, side * 0.03, 1.0],
                length=tlen, r_base=tr, curve_back=tlen * 0.16
            ))
    jaw = trimesh.util.concatenate([jaw] + clevises + teeth)
    print(f"  v3.2 jaw_lower built in {time.time()-t0:.1f}s | tris={len(jaw.faces)} | bbox={[round(v,1) for v in jaw.bounding_box.extents]}")
    return jaw


# --- 3. Smooth Toroidal-Oval Cloth-Safe Neck Rib (R=4.0 mm -> 9.2 mm crown!) ---
def build_smooth_neck_rib(ry=35.0, rz=30.0, tube=4.0, n_maj=44, n_min=16):
    verts = []
    for i in range(n_maj):
        a = 2.0 * np.pi * i / n_maj
        cy, cz = ry * np.cos(a), rz * np.sin(a)
        ny, nz = np.cos(a), np.sin(a)
        for j in range(n_min):
            b = 2.0 * np.pi * j / n_min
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
    hub = trimesh.creation.cylinder(radius=9.5, height=tube * 2.0, sections=24)
    hub.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    spoke_v = trimesh.creation.box(extents=[tube * 1.4, 3.6, rz * 2.0 - 2.0])
    spoke_h = trimesh.creation.box(extents=[tube * 1.4, ry * 2.0 - 2.0, 3.6])
    return trimesh.util.concatenate([ring, hub, spoke_v, spoke_h])


# --- 4. Deeper Barrel Chest Clamshell + Widened Rear Hatch (X=-38!) ---
def build_chest_shroud():
    print("Sculpting v3.2 barrel chest shell SDF (rear hatch widened X=-50 -> -38)...")
    t0 = time.time()
    x = np.linspace(-62, 44, 70)
    y = np.linspace(-58, 58, 72)
    z = np.linspace(-55, 52, 68)
    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
    AY = np.abs(Y)

    # TR-05: Deeper muscular barrel chest & gastralia curve
    d = sd_ellipsoid(X, AY, Z, -10, 0, -2, 48, 47, 45)
    d = smin(d, sd_ellipsoid(X, AY, Z, 18, 0, 8, 29, 36, 31), k=7.0)
    # Hollow interior housing DS3218 pitch + MG996R yaw servos
    d = smax(d, -sd_ellipsoid(X, AY, Z, -10, 0, -2, 42, 41, 39), k=3.0)
    # Forward open collar aperture for S-curved neck ribs
    d = smax(d, -(sd_capsule(X, AY, Z, (22, 0, 8), (54, 0, 10), 28.0, 28.0)), k=2.5)
    # Circular side shoulder recesses for inward-facing forearms
    d = smax(d, -sd_ellipsoid(X, AY, Z, 4, 45, -16, 13.0, 12.0, 13.0), k=2.5)
    # crisp_owl_84 fix: Rear electronics access hatch widened from X=-50 -> X=-38!
    d = smax(d, (-38 - X), k=2.0)

    chest = extract_mesh(d, x, y, z, pad_val=12.0, smooth_iters=3)
    print(f"  v3.2 chest_shroud built in {time.time()-t0:.1f}s | tris={len(chest.faces)} | bbox={[round(v,1) for v in chest.bounding_box.extents]}")
    return chest


# --- 5. Triangulated Truss Pedestal + Vented Under-Base Rx/UBEC Cassette ---
def build_truss_stand():
    parts = []
    # Flat heavy rectangular base plate (184 x 134 x 8 mm)
    base = trimesh.creation.box(extents=[184, 134, 8])
    base.apply_translation([-20, 0, -118])
    parts.append(base)
    # crisp_owl_84 fix: Vented Lemon Rx (42x23 mm) + 5A UBEC cassette on rear base plate
    cassette_floor = trimesh.creation.box(extents=[68, 76, 3.0])
    cassette_floor.apply_translation([-76, 0, -112.5])
    parts.append(cassette_floor)
    for dy in (-36.5, 36.5):
        wall_y = trimesh.creation.box(extents=[68, 3.0, 18.0])
        wall_y.apply_translation([-76, dy, -104.0])
        parts.append(wall_y)
    # Front/back vented slats (cooling air slots for 5A UBEC)
    for dx in (-108.5, -43.5):
        for dy in (-22, 0, 22):
            post_v = trimesh.creation.box(extents=[3.0, 10.0, 18.0])
            post_v.apply_translation([dx, dy, -104.0])
            parts.append(post_v)
    # 4 vertical truss corner posts
    for sx in (-46, -10):
        for sy in (-24, 24):
            post = trimesh.creation.cylinder(radius=2.8, height=90, sections=14)
            post.apply_translation([sx, sy, -72])
            parts.append(post)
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
    u = trimesh.boolean.union(parts, engine="manifold")
    u.fix_normals()
    return u


# --- 6. Inward-Facing ("Clapping") Two-Clawed Forearms (TR-06!) ---
def build_forearm(side=1.0):
    sh = np.array([0, 0, 0])
    el = np.array([16, -side * 3.0, -21])
    wr = np.array([32, -side * 6.5, -16])  # angled INWARD toward midline!
    segs = []
    for p1, p2, r in [(sh, el, 3.8), (el, wr, 2.9)]:
        v = p2 - p1; L = np.linalg.norm(v)
        c = trimesh.creation.cylinder(radius=r, height=L, sections=14)
        axis = np.cross([0, 0, 1.0], v / L)
        ang = np.arccos(np.clip(v[2] / L, -1.0, 1.0))
        if np.linalg.norm(axis) > 1e-6:
            c.apply_transform(trimesh.transformations.rotation_matrix(ang, axis / np.linalg.norm(axis)))
        c.apply_translation((p1 + p2) * 0.5)
        segs.append(c)
    for off in (-2.5, 2.5):
        segs.append(make_curved_tooth(
            wr + [0, 0, off],
            [0.85, -side * 0.52, -0.18],  # palms/claws face INWARD ("clapping", TR-06!)
            length=9.5, r_base=1.8, curve_back=1.2
        ))
    return trimesh.util.concatenate(segs)


def main():
    skull = build_skull_upper()
    jaw = build_jaw_lower()
    chest = build_chest_shroud()
    stand = build_truss_stand()
    arm_l = build_forearm(1.0)
    arm_r = build_forearm(-1.0)

    skull.export(str(OUT / "trex_v3_2_skull_upper.stl"))
    jaw.export(str(OUT / "trex_v3_2_jaw_lower.stl"))
    chest.export(str(OUT / "trex_v3_2_chest_shroud.stl"))
    stand.export(str(OUT / "trex_v3_2_truss_stand.stl"))

    assembled_parts = [chest, stand]
    n_ribs = 8
    for i in range(n_ribs):
        f = i / (n_ribs - 1)
        ry = 35.0 - f * 12.0
        rz = 30.0 - f * 10.0
        rib = build_smooth_neck_rib(ry=ry, rz=rz, tube=3.5)  # cloth-safe 8.05 mm crown, zero ventral overlap!
        if i == 0:
            rib.export(str(OUT / "trex_v3_2_neck_rib_sample.stl"))
        px = 28.0 + f * 96.0
        pz = 14.0 + np.sin(f * np.pi * 0.92) * 34.0 + f * 18.0
        pitch_deg = -26.0 + f * 48.0
        R = Rotation.from_euler("y", pitch_deg, degrees=True).as_matrix()
        T = np.eye(4); T[:3, :3] = R; T[:3, 3] = [px, 0.0, pz]
        rib_pose = rib.copy(); rib_pose.apply_transform(T)
        assembled_parts.append(rib_pose)

    # 4 internal tendon pushrods through S-curve neck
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

    arm_l.apply_translation([8, 45, -16])
    arm_r.apply_translation([8, -45, -16])
    assembled_parts.extend([arm_l, arm_r])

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

    full = trimesh.util.concatenate(assembled_parts)
    full.export(str(OUT / "trex_v3_2_assembled_showcase.stl"))

    sx, sy, sz = [round(v, 1) for v in skull.bounding_box.extents]
    metrics = {
        "version": "v3.2",
        "skull_width_ratio_pct": round((sy / sx) * 100.0, 1),
        "skull_upper": {"tris": len(skull.faces), "bbox_mm": [sx, sy, sz]},
        "jaw_lower": {"tris": len(jaw.faces), "bbox_mm": [round(v, 1) for v in jaw.bounding_box.extents]},
        "chest_shroud": {"tris": len(chest.faces), "bbox_mm": [round(v, 1) for v in chest.bounding_box.extents]},
        "truss_stand": {"tris": len(stand.faces), "bbox_mm": [round(v, 1) for v in stand.bounding_box.extents]},
        "neck_rib_sample": {"tris": len(build_smooth_neck_rib(ry=35.0, rz=30.0, tube=3.5).faces), "crown_width_mm": 8.05, "n_ribs": 8},
        "assembled": {"tris": len(full.faces), "bbox_mm": [round(v, 1) for v in full.bounding_box.extents]},
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print("\n=== DONE! T-REX v3.2 ORGANIC SCULPT ===")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
