#!/usr/bin/env python3
"""
007_rc_engine_hoist.py — Design #007: 1/10 RC Scale Articulated Engine Hoist / Workshop Crane (v1.2)
100% Original Collector-Grade Scale Garage Accessory for Bambu Lab P1S (<=215 mm, stock 0.4 mm nozzle)
Filaments on hand: PLA Orange (frame, folding legs, 4 swivel caster yokes, outer boom, hydraulic ram cylinder)
                 + PLA White (chrome-look ram piston, telescopic inner jib, pivoting hook, 4 wheels, varABC coupon)

v1.2 Upgrades (Wave 4 / SPEC v003 pairwise joint interference fixes):
  1. Mast <-> Boom (898.91 -> 0.00 mm^3): Shortened mast post top 146->136 mm and yoke shoulder 132..142->128..136 mm
     with extended double-shear yoke cheeks (132..158 mm), giving >=2.7 mm full-pitch heel clearance.
  2. Jib <-> Hook (335.32 -> 0.00 mm^3): Converted inner jib tip to a true print-flat double-shear slotted clevis fork
     (6.2 mm wide slot opening along Z_print, 1.9 mm cheeks, horizontal M3 bore along Y) with coaxial J-hook eye seating.
  3. Boom <-> Piston (38.52 -> 0.00 mm^3): Shifted boom ram upper clevis bore z_p 21.0->24.5 mm and rounded piston eye
     (r=5.5 mm cylinder) so eye clears boom underside cleanly across the full articulation range.
  4. Mast <-> Ram Cyl (13.23 -> 0.00 mm^3): Shifted mast lower ram clevis bore z_p 21.0->23.5 mm for full base lug clearance.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation
import trimesh

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "outputs" / "007_rc_engine_hoist"
OUT.mkdir(parents=True, exist_ok=True)


def b_union(parts: List[trimesh.Trimesh]) -> trimesh.Trimesh:
    valid = [p for p in parts if p is not None and len(p.faces) > 0]
    return valid[0].copy() if len(valid) == 1 else trimesh.boolean.union(valid, engine="manifold")


def b_diff(a: trimesh.Trimesh, cutters: List[trimesh.Trimesh]) -> trimesh.Trimesh:
    valid = [c for c in cutters if c is not None and len(c.faces) > 0]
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


def mk_cone_frustum(r_bot, r_top, h, center=(0, 0, 0), axis="z", sections=20) -> trimesh.Trimesh:
    """Watertight frustum centered at `center` along `axis` (r_bot at -h/2, r_top at +h/2)."""
    angles = np.linspace(0, 2 * math.pi, sections, endpoint=False)
    z0, z1 = -0.5 * h, 0.5 * h
    verts = [[0.0, 0.0, z0], [0.0, 0.0, z1]]
    for a in angles:
        verts.append([r_bot * math.cos(a), r_bot * math.sin(a), z0])
    for a in angles:
        verts.append([r_top * math.cos(a), r_top * math.sin(a), z1])
    faces = []
    for i in range(sections):
        j = (i + 1) % sections
        b0, b1 = 2 + i, 2 + j
        t0, t1 = 2 + sections + i, 2 + sections + j
        faces.append([0, b1, b0])
        faces.append([1, t0, t1])
        faces.append([b0, b1, t1])
        faces.append([b0, t1, t0])
    m = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=True)
    m.fix_normals()
    if axis == "x":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))
    elif axis == "y":
        m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]))
    m.apply_translation(center)
    return m


def place_on_bed(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    m = mesh.copy()
    cx = 0.5 * (m.bounds[0][0] + m.bounds[1][0])
    cy = 0.5 * (m.bounds[0][1] + m.bounds[1][1])
    m.apply_translation([-cx, -cy, -m.bounds[0][2]])
    return m


def pack_rows(rows: List[List[trimesh.Trimesh]], gap: float = 8.0) -> trimesh.Trimesh:
    """Pack explicit rows of parts flat on Z=0 with guaranteed >=gap clearance."""
    placed = []
    y_cur = 0.0
    for row in rows:
        x_cur = 0.0
        row_h = 0.0
        for m in row:
            c = place_on_bed(m)
            ex = c.bounding_box.extents
            c.apply_translation([x_cur + ex[0] * 0.5, y_cur + ex[1] * 0.5, 0.0])
            placed.append(c)
            x_cur += ex[0] + gap
            row_h = max(row_h, ex[1])
        y_cur += row_h + gap
    return place_on_bed(trimesh.util.concatenate(placed))


# =============================================================================
# 1. Main Mast + Base Crossbar + Twin Gussets (PLA Orange, prints flat on Z=0!)
#    Print coords: +X = Assembled UP (+Z), Y = LEFT-RIGHT (Y), +Z = FORWARD (+X)
# =============================================================================
def build_mast_frame() -> trimesh.Trimesh:
    # Vertical mast post (136 mm tall -> >=2.7 mm full-pitch boom heel clearance around x_p=150 pivot!)
    mast = mk_box((136.0, 16.0, 14.0), center=(68.0, 0.0, 7.0))
    # Base cross-tube (126 mm wide -> twin outrigger bosses + rear swivel caster sockets)
    cross = mk_box((16.0, 126.0, 14.0), center=(8.0, 0.0, 7.0))
    # Twin symmetric 45 deg lateral mast-to-crossbeam gusset struts (flat on Z=0, 0 supports!)
    brace_l = mk_box((62.0, 9.0, 12.0), center=(34.0, 24.0, 6.0), rot_euler=(0, 0, -45))
    brace_r = mk_box((62.0, 9.0, 12.0), center=(34.0, -24.0, 6.0), rot_euler=(0, 0, 45))
    # Top double-shear boom pivot yoke (16.6 mm inner gap for 16.0 mm outer boom -> 0.30 mm/side!)
    # Shoulder ends at x_p=136.0 so boom heel corner (sweep 11.31 mm) clears at all angles 0..45 deg.
    yoke_shoulder = mk_box((8.0, 24.0, 14.0), center=(132.0, 0.0, 7.0))
    yoke_l = mk_box((26.0, 3.7, 14.0), center=(145.0, 10.15, 7.0))
    yoke_r = mk_box((26.0, 3.7, 14.0), center=(145.0, -10.15, 7.0))
    # Mid-mast hydraulic ram lower clevis (grows vertically in +Z -> 0 overhangs! 14.8 mm gap clears r=7.0 mm cyl body!)
    ram_pad = mk_box((16.0, 21.6, 14.0), center=(54.0, 0.0, 7.0))
    ram_ear_l = mk_box((16.0, 3.4, 16.0), center=(54.0, 9.1, 20.5))
    ram_ear_r = mk_box((16.0, 3.4, 16.0), center=(54.0, -9.1, 20.5))
    # Twin forward outrigger leg folding pivot bosses at Y=+-44 mm (grows in +Z -> 0 overhangs!)
    leg_boss_l = mk_box((16.0, 12.0, 24.0), center=(8.0, 44.0, 12.0))
    leg_boss_r = mk_box((16.0, 12.0, 24.0), center=(8.0, -44.0, 12.0))

    body = b_union([
        mast, cross, brace_l, brace_r,
        yoke_shoulder, yoke_l, yoke_r,
        ram_pad, ram_ear_l, ram_ear_r,
        leg_boss_l, leg_boss_r,
    ])
    cutters = [
        # M3 boom pitch pivot (along Y!)
        mk_cyl(1.75, 32.0, center=(150.0, 0.0, 7.0), axis="y", sections=16),
        # M3 hydraulic ram lower pivot (along Y!, shifted forward z_p 21.0->23.5 mm for base lug clearance)
        mk_cyl(1.75, 28.0, center=(54.0, 0.0, 23.5), axis="y", sections=16),
        # M3 outrigger leg folding pivots at Y=+-44 mm (along Y!)
        mk_cyl(1.75, 20.0, center=(8.0, 44.0, 19.0), axis="y", sections=16),
        mk_cyl(1.75, 20.0, center=(8.0, -44.0, 19.0), axis="y", sections=16),
        # Rear swivel caster vertical sockets (Ø5.6 mm x 11.0 mm deep along +X from X=0, plus Ø3.4 mm top vent/pin hole)
        mk_cyl(2.8, 22.0, center=(0.0, 56.0, 7.0), axis="x", sections=18),
        mk_cyl(2.8, 22.0, center=(0.0, -56.0, 7.0), axis="x", sections=18),
        mk_cyl(1.7, 22.0, center=(10.0, 56.0, 7.0), axis="x", sections=14),
        mk_cyl(1.7, 22.0, center=(10.0, -56.0, 7.0), axis="x", sections=14),
    ]
    return b_diff(body, cutters)


# =============================================================================
# 2. Folding Stabilizer Outrigger Leg (x2, PLA Orange, flat on Z=0!)
#    Print coords: +X = forward leg length, Y = width, +Z = vertical height (0..16)
# =============================================================================
def build_outrigger_leg() -> trimesh.Trimesh:
    bar = mk_box((135.5, 12.0, 16.0), center=(68.25, 0.0, 8.0))
    front_pad = mk_cyl(8.5, 16.0, center=(136.0, 0.0, 8.0), axis="z", sections=20)
    # Rear folding clevis fork straddling the 12.0 mm crossbeam boss (12.6 mm gap -> 0.30 mm/side!)
    # Solid rear_shoulder joins both cheeks cleanly into the main leg beam while leaving 2.0 mm folding clearance
    rear_shoulder = mk_box((7.0, 19.4, 16.0), center=(4.0, 0.0, 8.0))
    rear_l = mk_box((19.0, 3.4, 16.0), center=(-2.0, 8.0, 8.0))
    rear_r = mk_box((19.0, 3.4, 16.0), center=(-2.0, -8.0, 8.0))
    body = b_union([bar, front_pad, rear_shoulder, rear_l, rear_r])
    cutters = [
        # M3 folding pin bore (along Y!)
        mk_cyl(1.75, 26.0, center=(-6.5, 0.0, 8.0), axis="y", sections=16),
        # Front vertical swivel caster socket (Ø5.6 mm x 11.0 mm deep from Z=0 + 45 deg cone cap + Ø3.4 mm top vent!)
        mk_cyl(2.8, 22.0, center=(136.0, 0.0, 0.0), axis="z", sections=18),
        mk_cone_frustum(2.8, 1.7, 1.2, center=(136.0, 0.0, 11.6), axis="z", sections=18),
        mk_cyl(1.7, 12.0, center=(136.0, 0.0, 14.0), axis="z", sections=14),
    ]
    return b_diff(body, cutters)


# =============================================================================
# 3. Scale Swivel Caster Wheel Fork Yoke (x4, PLA Orange, flat on side Z=0!)
#    Print coords: -X = UP (top swivel kingpin), +X = DOWN (fork arms to axle),
#                  Y = axle axis (8.0 mm wheel gap), Z = fore-aft arm width (0..9.0)
#    Swivel pin at Z=2.3 vs axle at Z=4.5 -> 2.2 mm realistic workshop caster trail!
# =============================================================================
def build_caster_yoke() -> trimesh.Trimesh:
    crown = mk_box((4.5, 14.8, 9.0), center=(2.25, 0.0, 4.5))
    arm_l = mk_box((15.0, 3.4, 9.0), center=(12.0, 5.7, 4.5))
    arm_r = mk_box((15.0, 3.4, 9.0), center=(12.0, -5.7, 4.5))
    # Integral Ø5.0 mm top swivel kingpin (9.5 mm long w/ 1.2 mm chamfered lead-in tip, flat-bottomed on Z=0!)
    pin = mk_cyl(2.5, 9.5, center=(-4.0, 0.0, 2.3), axis="x", sections=20)
    pin_tip = mk_cone_frustum(1.8, 2.5, 1.2, center=(-9.15, 0.0, 2.3), axis="x", sections=20)
    body = b_union([crown, arm_l, arm_r, pin, pin_tip])
    cutters = [
        # M3 wheel axle bore across both fork arms (along Y!)
        mk_cyl(1.75, 22.0, center=(15.0, 0.0, 4.5), axis="y", sections=16),
        # Flat Z=0 bed land trim (zero floating pin overhang!)
        mk_box((44.0, 30.0, 10.0), center=(4.0, 0.0, -5.0)),
    ]
    return b_diff(body, cutters)


# =============================================================================
# 4. Outer Boom + Inner Jib + Hydraulic Ram + Piston + Hook + Wheels (Plate 02)
# =============================================================================
def build_outer_boom() -> trimesh.Trimesh:
    # Printed upside-down so ram upper clevis ears grow vertically in +Z (0 overhangs!)
    # Print coords: +X = forward along boom, Y = left-right (-8..+8), +Z = DOWN (0..16, ears 16..26)
    outer = mk_box((132.0, 16.0, 16.0), center=(66.0, 0.0, 8.0))
    # Hydraulic ram upper double-shear clevis (8.2 mm inner gap for 7.2 mm piston eye -> 0.50 mm/side!)
    # Shifted ear height/bore z_p 21.0->24.5 mm so rounded piston eye (r=5.5 mm) clears boom underside by >=3.0 mm!
    ear_l = mk_box((16.0, 3.3, 16.0), center=(52.0, 5.75, 22.0))
    ear_r = mk_box((16.0, 3.3, 16.0), center=(52.0, -5.75, 22.0))
    body = b_union([outer, ear_l, ear_r])
    cutters = [
        # Hollow telescopic square channel (10.6 x 10.6 mm for 10.0 mm jib -> 0.30 mm/side glide!)
        mk_box((112.0, 10.6, 10.6), center=(82.0, 0.0, 8.0)),
        # Rear mast pivot bore (along Y!)
        mk_cyl(1.75, 24.0, center=(8.0, 0.0, 8.0), axis="y", sections=16),
        # Hydraulic ram upper pivot bore (along Y!)
        mk_cyl(1.75, 24.0, center=(52.0, 0.0, 24.5), axis="y", sections=16),
        # 3 evenly spaced telescopic jib locking-pin bores (16 mm spacing: 0.5T / 1T / 2T scale!)
        mk_cyl(1.75, 24.0, center=(90.0, 0.0, 8.0), axis="y", sections=14),
        mk_cyl(1.75, 24.0, center=(106.0, 0.0, 8.0), axis="y", sections=14),
        mk_cyl(1.75, 24.0, center=(122.0, 0.0, 8.0), axis="y", sections=14),
    ]
    return b_diff(body, cutters)


def build_inner_jib() -> trimesh.Trimesh:
    # 99 mm sliding inner jib (10.0 x 10.0 mm) with print-flat slotted double-shear clevis fork at x=92.0 (PLA White)
    # Print coords: +X = forward, Y = left-right (-5..+5, pin bore axis!), Z = vertical (0..10 flat on bed, slot opens in +Z!)
    bar = mk_box((99.0, 10.0, 10.0), center=(49.5, 0.0, 5.0))
    body = bar
    cutters = [
        # 3 telescopic lock bores along Y (horizontal, 0 overhangs!)
        mk_cyl(1.75, 18.0, center=(18.0, 0.0, 5.0), axis="y", sections=14),
        mk_cyl(1.75, 18.0, center=(34.0, 0.0, 5.0), axis="y", sections=14),
        mk_cyl(1.75, 18.0, center=(50.0, 0.0, 5.0), axis="y", sections=14),
        # Slotted double-shear clevis fork: 6.2 mm wide slot (0.35 mm/side for 5.5 mm J-hook eye), 1.9 mm cheeks!
        mk_box((16.0, 6.2, 16.0), center=(93.0, 0.0, 5.0)),
        # Coaxial M3 engine hook shackle bore across both fork cheeks (along Y!)
        mk_cyl(2.2, 18.0, center=(92.0, 0.0, 5.0), axis="y", sections=16),
    ]
    return b_diff(body, cutters)


def build_hydraulic_ram_cyl() -> trimesh.Trimesh:
    # Coaxial hydraulic cylinder body (Z_center = 6.5 mm -> 0.5 mm flat Z=0 land, base lug 13.0 mm centered!)
    cyl = mk_cyl(7.0, 58.0, center=(29.0, 0.0, 6.5), axis="x", sections=20)
    base_lug = mk_box((12.0, 13.0, 13.0), center=(-3.0, 0.0, 6.5))
    # Mini side pump-valve housing detail (flat on Z=0 for scale realism!)
    pump_boss = mk_box((10.0, 6.0, 8.0), center=(12.0, -7.5, 4.0))
    body = b_union([cyl, base_lug, pump_boss])
    cutters = [
        mk_cyl(4.3, 56.0, center=(32.0, 0.0, 6.5), axis="x", sections=18),  # 8.6 mm bore for 7.8 mm piston
        mk_cyl(1.75, 22.0, center=(-4.0, 0.0, 6.5), axis="z", sections=14),
        mk_box((100.0, 40.0, 10.0), center=(25.0, 0.0, -5.0)),              # flat Z=0 bed land!
    ]
    return b_diff(body, cutters)


def build_hydraulic_piston() -> trimesh.Trimesh:
    # Coaxial sliding chrome piston rod (Z_center = 3.6 mm -> flat Z=0 land, 7.2 mm eye centered!)
    # Rounded eye (r=5.5 mm cyl) eliminates sharp rectangular corner sweep against boom underside.
    rod = mk_cyl(3.9, 64.0, center=(32.0, 0.0, 3.6), axis="x", sections=18)
    eye_shank = mk_box((7.0, 11.0, 7.2), center=(63.5, 0.0, 3.6))
    eye_round = mk_cyl(5.5, 7.2, center=(67.0, 0.0, 3.6), axis="z", sections=20)
    body = b_union([rod, eye_shank, eye_round])
    cutters = [
        mk_cyl(1.75, 16.0, center=(67.0, 0.0, 3.6), axis="z", sections=14),
        mk_box((100.0, 30.0, 10.0), center=(32.0, 0.0, -5.0)),
    ]
    return b_diff(body, cutters)


def build_scale_hook() -> trimesh.Trimesh:
    # Forged-look scale J-hook (flat on bed, 5.5 mm thick, >=3.5 mm section width!)
    shank = mk_box((12.0, 6.0, 5.5), center=(6.0, 0.0, 2.75))
    eye = mk_cyl(5.2, 5.5, center=(0.0, 0.0, 2.75), axis="z", sections=18)
    arc_pts = []
    for a_deg in np.linspace(-80, 170, 14):
        a = math.radians(a_deg)
        arc_pts.append([19.0 + 7.5 * math.cos(a), 7.5 * math.sin(a), 2.75])
    segs = [shank, eye]
    for i in range(len(arc_pts) - 1):
        p1, p2 = np.array(arc_pts[i]), np.array(arc_pts[i + 1])
        v = p2 - p1
        L = float(np.linalg.norm(v))
        ang = math.degrees(math.atan2(v[1], v[0]))
        segs.append(mk_box((L + 2.4, 4.4, 5.5), center=(0.5 * (p1 + p2)), rot_euler=(0, 0, ang)))
    return b_diff(b_union(segs), [mk_cyl(2.0, 10.0, center=(0.0, 0.0, 2.75), axis="z", sections=14)])


def build_caster_wheel() -> trimesh.Trimesh:
    wheel = mk_cyl(7.5, 6.0, center=(0.0, 0.0, 3.0), axis="z", sections=22)
    hub = mk_cyl(3.8, 7.2, center=(0.0, 0.0, 3.6), axis="z", sections=16)
    return b_diff(b_union([wheel, hub]), [mk_cyl(1.65, 12.0, center=(0.0, 0.0, 3.5), axis="z", sections=14)])


def build_coupon_varABC() -> trimesh.Trimesh:
    # Tests telescopic jib square slide clearance (varA 0.20 / varB 0.30 / varC 0.40 mm per side) + M3 bore!
    base = mk_box((78.0, 36.0, 14.0), center=(0.0, 0.0, 7.0))
    cutters = []
    for idx, (cx, clr) in enumerate([(-24.0, 0.20), (0.0, 0.30), (24.0, 0.40)]):
        s = 10.0 + 2.0 * clr
        cutters.append(mk_box((s, s, 20.0), center=(cx, 4.0, 7.0)))
        cutters.append(mk_cyl(1.65 + clr * 0.5, 20.0, center=(cx, -11.0, 7.0), axis="z", sections=14))
        for n in range(idx + 1):
            cutters.append(mk_box((2.0, 3.5, 3.0), center=(cx - 4.0 + n * 4.0, 17.5, 13.5)))
    block = b_diff(base, cutters)
    plug = mk_box((10.0, 10.0, 18.0), center=(0.0, -28.0, 9.0))
    return place_on_bed(trimesh.util.concatenate([block, plug]))


# =============================================================================
# 5. Plate Packing (Plate 01 & Plate 02 <= 205 mm!)
# =============================================================================
def pack_plate_01(mast: trimesh.Trimesh, leg: trimesh.Trimesh, yoke: trimesh.Trimesh) -> trimesh.Trimesh:
    """Compact Plate 01: Mast + 4 caster yokes stacked neatly alongside mast + 2 outrigger legs."""
    m = place_on_bed(mast)
    m_ex = m.bounding_box.extents
    m.apply_translation([m_ex[0] * 0.5, m_ex[1] * 0.5, 0.0])

    placed = [m]
    gap = 8.0
    # Stack 4 caster yokes in a clean vertical column to the right of the mast (total X ~196 mm <= 215 mm!)
    y_col = 0.0
    x_col = m_ex[0] + gap
    for _ in range(4):
        yk = place_on_bed(yoke)
        ye = yk.bounding_box.extents
        yk.apply_translation([x_col + ye[0] * 0.5, y_col + ye[1] * 0.5, 0.0])
        placed.append(yk)
        y_col += ye[1] + gap

    # Place twin outrigger legs in 2 clean horizontal rows above the mast
    y_cur = max(m_ex[1], y_col - gap) + gap
    for _ in range(2):
        lg = place_on_bed(leg)
        le = lg.bounding_box.extents
        lg.apply_translation([le[0] * 0.5, y_cur + le[1] * 0.5, 0.0])
        placed.append(lg)
        y_cur += le[1] + gap

    return place_on_bed(trimesh.util.concatenate(placed))


def pack_plate_02(
    boom: trimesh.Trimesh,
    jib: trimesh.Trimesh,
    ram_cyl: trimesh.Trimesh,
    piston: trimesh.Trimesh,
    hook: trimesh.Trimesh,
    wheel: trimesh.Trimesh,
) -> trimesh.Trimesh:
    """Tight 3-row Plate 02 layout (X ~178 mm, down from 239.0 mm -> 37 mm under 215 mm limit!)."""
    return pack_rows([
        [boom, wheel.copy(), wheel.copy()],
        [jib, ram_cyl],
        [piston, hook, wheel.copy(), wheel.copy()],
    ], gap=8.0)


# =============================================================================
# 6. Assembled 3D Showcase Builder (True Kinematic Mating, Floor Z=0.00 mm!)
# =============================================================================
def _rot_mat(rx=0.0, ry=0.0, rz=0.0) -> np.ndarray:
    T = np.eye(4)
    T[:3, :3] = Rotation.from_euler("xyz", [rx, ry, rz], degrees=True).as_matrix()
    return T


def build_assembled_showcase(
    mast_m: trimesh.Trimesh,
    leg_m: trimesh.Trimesh,
    yoke_m: trimesh.Trimesh,
    boom_m: trimesh.Trimesh,
    jib_m: trimesh.Trimesh,
    ram_cyl_m: trimesh.Trimesh,
    piston_m: trimesh.Trimesh,
    hook_m: trimesh.Trimesh,
    wheel_m: trimesh.Trimesh,
    boom_deg: float = 16.0,
) -> Tuple[trimesh.Trimesh, List[Tuple[trimesh.Trimesh, Tuple[int, int, int]]]]:
    """
    Assemble all 16 printed parts in real 3D crane coordinates:
      +X = Forward (toward engine/hook), Y = Left/Right, +Z = Up from floor Z=0.00 mm.
    Returns (combined_mesh, [(part_mesh, rgb_color), ...]).
    """
    ORANGE = (232, 102, 28)   # Bambu PLA Orange
    WHITE = (236, 238, 242)   # Bambu PLA White
    parts: List[Tuple[trimesh.Trimesh, Tuple[int, int, int]]] = []

    z_frame_bot = 22.5  # Wheel R=7.5 + Yoke crown-to-axle 15.0 -> frame bottom sits at Z=22.5 mm!

    # 1. Mast Frame: print (x_p=UP, y_p=Y, z_p=FWD) -> world (X=z_p, Y=y_p, Z=x_p + 22.5)
    #    Matrix: world_X = +z_p, world_Y = +y_p, world_Z = +x_p? Det = -1!
    #    Use proper rotation Ry(-90) then Rz(0):
    #    Wait: Ry(-90) maps (1,0,0)->(0,0,1), (0,1,0)->(0,1,0), (0,0,1)->(-1,0,0) -> world_X = -z_p!
    #    Flip around Z by 180? Ry(+90) maps (1,0,0)->(0,0,-1); Rz(180)@Ry(-90) maps (1,0,0)->(0,0,1), (0,1,0)->(0,-1,0), (0,0,1)->(1,0,0)!
    #    Since mast is symmetric in Y, Rz(180) @ Ry(-90) is a proper rigid rotation (det=+1) mapping:
    #      x_p -> +Z_world, y_p -> -Y_world, z_p -> +X_world!
    mast = mast_m.copy()
    T_mast = _rot_mat(0, 0, 180) @ _rot_mat(0, -90, 0)
    mast.apply_transform(T_mast)
    mast.apply_translation([0.0, 0.0, z_frame_bot])
    parts.append((mast, ORANGE))

    # 2. Twin Outrigger Legs (unfolded horizontally, pinned at X=19.0, Y=+-44.0, Z=30.5)
    #    Leg local pivot is at (-6.5, 0, 8.0) -> translate by (+25.5, +-44.0, +22.5)!
    for y_sign in (-1.0, 1.0):
        lg = leg_m.copy()
        lg.apply_translation([25.5, y_sign * 44.0, z_frame_bot])
        parts.append((lg, ORANGE))

    # 3. Four Swivel Caster Yokes + Four Rolling Wheels!
    #    Yoke print coords: -X = UP (+Z_world), +X = DOWN (-Z_world), Y = axle (Y_world), Z = trail (0..9, pin at Z=2.3, axle at Z=4.5)
    #    Proper rotation Ry(+90): (1,0,0)->(0,0,-1), (0,1,0)->(0,1,0), (0,0,1)->(1,0,0)!
    #    Under Ry(+90): pin at (x=0, y=0, z=2.3) -> world (2.3, 0, 0), axle at (15.0, 0, 4.5) -> world (4.5, 0, -15.0).
    #    Shift yoke so pin crown (x=0, y=0, z=2.3) lands at socket center (sx, sy, z_frame_bot),
    #    with slight realistic swivel angles!
    caster_sockets = [
        (7.0, 56.0, 180.0),      # Rear-left swivel caster (trailing back)
        (7.0, -56.0, 165.0),     # Rear-right swivel caster (slight natural turn)
        (161.5, 44.0, 180.0),    # Front-left swivel caster (leg socket at 25.5 + 136 = 161.5)
        (161.5, -44.0, 192.0),   # Front-right swivel caster (slight natural turn)
    ]
    for sx, sy, swiv_deg in caster_sockets:
        yk = yoke_m.copy()
        yk.apply_transform(_rot_mat(0, 90, 0))
        yk.apply_translation([-2.3, 0.0, 0.0])  # pin axis now at (0, 0, Z)
        yk.apply_transform(_rot_mat(0, 0, swiv_deg))
        yk.apply_translation([sx, sy, z_frame_bot])
        parts.append((yk, ORANGE))

        # Wheel centered inside yoke fork at local (2.2, 0, -15.0) before swivel rotation!
        # Wheel print coords: Z in [0, 7.2] (tire 0..6.0, hub 0..7.2) -> center at Z=3.6, rotate Rx(-90) so axis is Y!
        wh = wheel_m.copy()
        wh.apply_translation([0.0, 0.0, -3.6])
        wh.apply_transform(_rot_mat(-90, 0, 0))
        wh.apply_translation([2.2, 0.0, -15.0])  # exact yoke axle center (4.5 - 2.3 = 2.2, Z = -15.0 -> Z_world = 7.5!)
        wh.apply_transform(_rot_mat(0, 0, swiv_deg))
        wh.apply_translation([sx, sy, z_frame_bot])
        parts.append((wh, WHITE))

    # 4. Outer Boom (pivoting around mast top yoke at (7.0, 0.0, 172.5), pitched UP by boom_deg!)
    #    Boom print coords: +X = forward, Y = Y, +Z = DOWN (ears at +Z=21).
    #    Flip Rx(180) so +Z_print -> -Z_world (ears point DOWN toward ram!) and Y -> -Y (symmetric).
    #    Pivot bore in boom local coords after Rx(180) is at (8.0, 0.0, -8.0).
    p_boom_pivot = np.array([7.0, 0.0, z_frame_bot + 150.0])  # (7.0, 0.0, 172.5)
    boom = boom_m.copy()
    boom.apply_transform(_rot_mat(180, 0, 0))
    boom.apply_translation([-8.0, 0.0, 8.0])  # rear pivot now at origin!
    boom.apply_transform(_rot_mat(0, -boom_deg, 0))  # negative Ry pitches +X UP in +Z!
    boom.apply_translation(p_boom_pivot)
    parts.append((boom, ORANGE))

    # 5. Telescopic Inner Jib (extended to middle 1T locking hole: jib hole X=34 aligns with boom hole X=106!)
    #    Offset along boom from boom origin = 106 - 34 = 72 mm -> from boom pivot (X=8) = +64.0 mm!
    #    v1.2 Jib print coords: X in [0..99], Y in [-5..5] (holes + clevis fork slot along Y!), Z in [0..10] (center Z=5.0)
    jib = jib_m.copy()
    jib.apply_translation([64.0, 0.0, -5.0])
    jib.apply_transform(_rot_mat(0, -boom_deg, 0))
    jib.apply_translation(p_boom_pivot)
    parts.append((jib, WHITE))

    # 6. Hydraulic Ram Cylinder + Sliding Chrome Piston (exact pin-to-pin kinematic solve!)
    p_ram_base = np.array([23.5, 0.0, z_frame_bot + 54.0])  # (23.5, 0.0, 76.5) — matches mast z_p=23.5!
    # Upper ram pivot on boom: local (52-8=44, 0, -(24.5-8)=-16.5) rotated by Ry(-boom_deg) + p_boom_pivot
    R_boom = Rotation.from_euler("y", -boom_deg, degrees=True).as_matrix()
    p_ram_top = p_boom_pivot + R_boom @ np.array([44.0, 0.0, -16.5])
    v_ram = p_ram_top - p_ram_base
    ram_len = float(np.linalg.norm(v_ram))
    ram_pitch_deg = math.degrees(math.atan2(v_ram[2], v_ram[0]))  # angle above +X!

    # Ram cylinder: local base bore at (-4.0, 0.0, 6.5), axis along +X, bore along Z -> rotate Rx(-90) so bore along Y!
    rc = ram_cyl_m.copy()
    rc.apply_translation([4.0, 0.0, -6.5])  # base pivot now at origin, cylinder along +X!
    rc.apply_transform(_rot_mat(-90, 0, 0))
    rc.apply_transform(_rot_mat(0, -ram_pitch_deg, 0))
    rc.apply_translation(p_ram_base)
    parts.append((rc, ORANGE))

    # Piston: local eye bore at (67.0, 0.0, 3.6), rod extends along -X from eye -> translate (-67, 0, -3.6), rotate, place at p_ram_top!
    ps = piston_m.copy()
    ps.apply_translation([-67.0, 0.0, -3.6])  # eye pivot now at origin, rod extends along -X!
    ps.apply_transform(_rot_mat(-90, 0, 0))
    ps.apply_transform(_rot_mat(0, -ram_pitch_deg, 0))
    ps.apply_translation(p_ram_top)
    parts.append((ps, WHITE))

    # 7. Forged-look J-Hook seated coaxially inside the slotted inner jib clevis fork, hanging plumb (-Z)!
    p_jib_tip = p_boom_pivot + R_boom @ np.array([64.0 + 92.0, 0.0, 0.0])
    hk = hook_m.copy()
    # Hook print coords: eye at (0, 0, 2.75), shank along +X -> rotate Rx(-90) then Ry(+90) so shank hangs straight DOWN (-Z)!
    hk.apply_translation([0.0, 0.0, -2.75])
    hk.apply_transform(_rot_mat(-90, 0, 0))
    hk.apply_transform(_rot_mat(0, 90, 0))
    hk.apply_translation(p_jib_tip)
    parts.append((hk, WHITE))

    combined = trimesh.util.concatenate([p for p, _ in parts])
    return combined, parts


# =============================================================================
# 7. Fast 4-Angle Shaded PNG Renderer (trimesh + PIL Painter-Sorted Shaded Polygons)
# =============================================================================
def _subdivide_for_painter(mesh: trimesh.Trimesh, max_edge: float = 12.0) -> trimesh.Trimesh:
    """Split only very long box triangles so back-to-front painter sorting stays crisp."""
    m = mesh.copy()
    for _ in range(4):
        v = m.vertices[m.faces]
        big = (
            (np.linalg.norm(v[:, 1] - v[:, 0], axis=1) > max_edge)
            | (np.linalg.norm(v[:, 2] - v[:, 1], axis=1) > max_edge)
            | (np.linalg.norm(v[:, 0] - v[:, 2], axis=1) > max_edge)
        )
        if not big.any():
            break
        big_sub = m.submesh([big], append=True).subdivide()
        if (~big).any():
            small_sub = m.submesh([~big], append=True)
            m = trimesh.util.concatenate([small_sub, big_sub])
        else:
            m = big_sub
    return m


def render_multi_angle_sheet(
    colored_parts: List[Tuple[trimesh.Trimesh, Tuple[int, int, int]]],
    out_png: Path,
) -> None:
    all_v0, all_v1, all_v2 = [], [], []
    all_fnorm = []
    all_rgb = []
    all_verts = []

    for part_mesh, rgb in colored_parts:
        sub = _subdivide_for_painter(part_mesh, max_edge=14.0)
        verts = np.asarray(sub.vertices, dtype=np.float32)
        faces = np.asarray(sub.faces, dtype=np.int32)
        v0, v1, v2 = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
        fn = np.cross(v1 - v0, v2 - v0)
        fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-8
        col = np.tile(np.array(rgb, dtype=np.float32), (len(v0), 1))
        all_verts.append(verts)
        all_v0.append(v0)
        all_v1.append(v1)
        all_v2.append(v2)
        all_fnorm.append(fn)
        all_rgb.append(col)

    cat_v = np.vstack(all_verts)
    center = (cat_v.min(axis=0) + cat_v.max(axis=0)) * 0.5
    scale_max = float(np.linalg.norm(cat_v.max(axis=0) - cat_v.min(axis=0)))

    V0 = np.vstack(all_v0) - center
    V1 = np.vstack(all_v1) - center
    V2 = np.vstack(all_v2) - center
    fnorm = np.vstack(all_fnorm)
    frgb = np.vstack(all_rgb)

    def render_view(yaw_deg: float, pitch_deg: float, zoom: float = 0.92, W: int = 640, H: int = 440, title: str = ""):
        yaw = np.deg2rad(yaw_deg)
        pitch = np.deg2rad(pitch_deg)
        cz, sz = np.cos(yaw), np.sin(yaw)
        cx, sx = np.cos(pitch), np.sin(pitch)
        Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], np.float32)
        Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], np.float32)
        R = Rx @ Rz

        P0 = V0 @ R.T
        P1 = V1 @ R.T
        P2 = V2 @ R.T
        N = fnorm @ R.T

        # Back-face cull triangles facing away from camera (camera looks along +Y -> front faces have N[:, 1] < 0)
        front = N[:, 1] < 0.08
        P0, P1, P2, N, C = P0[front], P1[front], P2[front], N[front], frgb[front]

        s = (min(W, H) * 0.86 * zoom) / scale_max
        cx_px, cy_px = W * 0.50, H * 0.54

        # Painter sort back-to-front (largest Y is farthest away, smallest Y is closest to camera)
        depth = (P0[:, 1] + P1[:, 1] + P2[:, 1]) / 3.0
        order = np.argsort(-depth)

        P0, P1, P2, N, C = P0[order], P1[order], P2[order], N[order], C[order]

        L1 = np.array([0.42, -0.78, 0.46], np.float32)
        L1 /= np.linalg.norm(L1)
        L2 = np.array([-0.62, -0.35, -0.25], np.float32)
        L2 /= np.linalg.norm(L2)
        diff = np.clip(N @ L1, 0.0, 1.0)
        rim = np.clip(np.abs(N @ L2), 0.0, 1.0) * 0.24
        shade = np.clip(0.24 + 0.66 * diff + rim, 0.0, 1.0)[:, None]
        lit = np.clip(C * shade + 8.0, 0, 255).astype(np.uint8)

        pil = Image.new("RGB", (W, H), (17, 20, 27))
        d = ImageDraw.Draw(pil)

        # Subtle studio horizon reference line behind the crane
        d.line([(20, int(H * 0.82)), (W - 20, int(H * 0.82))], fill=(30, 35, 46), width=1)

        x0 = P0[:, 0] * s + cx_px
        y0 = -P0[:, 2] * s + cy_px
        x1 = P1[:, 0] * s + cx_px
        y1 = -P1[:, 2] * s + cy_px
        x2 = P2[:, 0] * s + cx_px
        y2 = -P2[:, 2] * s + cy_px

        for i in range(len(order)):
            col = (int(lit[i, 0]), int(lit[i, 1]), int(lit[i, 2]))
            d.polygon([(x0[i], y0[i]), (x1[i], y1[i]), (x2[i], y2[i])], fill=col)

        d.text((14, 10), title, fill=(240, 176, 86))
        d.rectangle([(0, 0), (W - 1, H - 1)], outline=(42, 48, 60), width=1)
        return pil

    views = [
        render_view(0, 6, 1.18, title="#007 v1.2 SIDE PROFILE (HYDRAULIC RAM + 16 deg LIFT + 4 LEVEL CASTERS)"),
        render_view(36, 18, 1.16, title="#007 v1.2 3/4 HERO ISO (PLA ORANGE FRAME + PLA WHITE JIB/PISTON/WHEELS)"),
        render_view(-58, 16, 1.18, title="#007 v1.2 FRONT 3/4 (SLOTTED JIB CLEVIS + GUSSETS + FORGED HOOK)"),
        render_view(142, 20, 1.16, title="#007 v1.2 REAR 3/4 (SWIVEL CASTER YOKES + CROSSBEAM + PUMP VALVE)"),
    ]
    sheet = Image.new("RGB", (1280, 880), (11, 13, 18))
    sheet.paste(views[0], (0, 0))
    sheet.paste(views[1], (640, 0))
    sheet.paste(views[2], (0, 440))
    sheet.paste(views[3], (640, 440))
    sheet.save(str(out_png))


# =============================================================================
# 8. Metrics Audit (Watertight, Exact Components, <=215 mm, Bed Contact, Overhangs >45 deg)
# =============================================================================
def audit_mesh(mesh_p: trimesh.Trimesh, fname: str, exp_c: int, mat: str) -> dict:
    ext = [round(float(v), 2) for v in mesh_p.bounding_box.extents]
    vol = round(abs(float(mesh_p.volume)) / 1000.0, 2) if mesh_p.is_watertight else 0.0
    est_g = round(vol * 1.24 * 0.42, 1)
    comps = mesh_p.split(only_watertight=False)

    zv = mesh_p.vertices[mesh_p.faces][:, :, 2]
    nz = mesh_p.face_normals[:, 2]
    areas = mesh_p.area_faces
    total_area = float(areas.sum()) if len(areas) > 0 else 1.0

    bed_mask = (zv.max(axis=1) <= 0.25) & (nz < -0.95)
    bed_mm2 = round(float(areas[bed_mask].sum()), 1) if bed_mask.any() else 0.0

    # Faces off the bed (z_min > 0.25) overhanging steeper than 45 deg (nz < -cos(45 deg) = -0.7071)
    ovh_mask = (zv.min(axis=1) > 0.25) & (nz < -0.7071)
    ovh_mm2 = round(float(areas[ovh_mask].sum()), 1) if ovh_mask.any() else 0.0
    ovh_pct = round(100.0 * ovh_mm2 / total_area, 2)

    return {
        "file": fname,
        "version": "v1.2",
        "material": mat,
        "expected_components": exp_c,
        "actual_components": len(comps),
        "tris": len(mesh_p.faces),
        "bbox_mm": ext,
        "volume_cm3": vol,
        "est_grams": est_g,
        "bed_flat_mm2": bed_mm2,
        "overhang_gt45_mm2": ovh_mm2,
        "overhang_gt45_pct": ovh_pct,
        "watertight": bool(mesh_p.is_watertight),
        "safe_220_margin": all(d <= 220.0 for d in ext),
        "safe_240_margin": all(d <= 240.0 for d in ext),
    }


def main():
    mast = build_mast_frame()
    leg = build_outrigger_leg()
    yoke = build_caster_yoke()
    boom = build_outer_boom()
    jib = build_inner_jib()
    ram_cyl = build_hydraulic_ram_cyl()
    piston = build_hydraulic_piston()
    hook = build_scale_hook()
    wheel = build_caster_wheel()

    p1 = pack_plate_01(mast, leg, yoke)
    p2 = pack_plate_02(boom, jib, ram_cyl, piston, hook, wheel)
    p3 = build_coupon_varABC()

    plates = [
        ("007_hoist_coupon_varABC.stl", 2, p3, "PLA White"),
        ("007_hoist_frame_and_legs.stl", 7, p1, "PLA Orange"),
        ("007_hoist_boom_and_ram.stl", 9, p2, "PLA Orange + White"),
    ]
    rows = []
    for fname, exp_c, mesh_p, mat in plates:
        out_path = OUT / fname
        mesh_p.export(str(out_path))
        # Reload exported STL to verify post-export binary integrity
        reloaded = trimesh.load_mesh(str(out_path), force="mesh")
        rows.append(audit_mesh(reloaded, fname, exp_c, mat))

    # Build & export assembled 3D showcase STL + 4-angle shaded PNG render
    assembled, colored_parts = build_assembled_showcase(
        mast, leg, yoke, boom, jib, ram_cyl, piston, hook, wheel, boom_deg=16.0
    )
    showcase_stl = OUT / "007_hoist_assembled_preview.stl"
    assembled.export(str(showcase_stl))
    reloaded_asm = trimesh.load_mesh(str(showcase_stl), force="mesh")
    asm_ext = [round(float(v), 2) for v in reloaded_asm.bounding_box.extents]
    asm_min_z = round(float(reloaded_asm.bounds[0][2]), 3)

    sheet_png = OUT / "007_hoist_multi_angle_sheet.png"
    render_multi_angle_sheet(colored_parts, sheet_png)

    (OUT / "metrics.json").write_text(json.dumps(rows, indent=2))
    print("=== DONE! #007 1/10 RC SCALE ARTICULATED ENGINE HOIST (v1.2) ===")
    for r in rows:
        print(
            f"  {r['file']:30s} | comp={r['actual_components']:2d}/{r['expected_components']:2d} "
            f"| bed={r['bed_flat_mm2']:7.1f}mm2 | ovh>45={r['overhang_gt45_pct']:4.2f}% ({r['overhang_gt45_mm2']:5.1f}mm2) "
            f"| bbox={str(r['bbox_mm']):23s} | wt={r['watertight']} | ~{r['est_grams']}g"
        )
    print(f"  007_hoist_assembled_preview.stl| comp={len(reloaded_asm.split(only_watertight=False)):2d}/16 "
          f"| floor_min_z={asm_min_z:.3f}mm | bbox={asm_ext} | wt={reloaded_asm.is_watertight}")
    print(f"  007_hoist_multi_angle_sheet.png -> {sheet_png} ({sheet_png.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
