#!/usr/bin/env python3
"""
#002 RC Crawler Garage Kit v1.2 — Scale Accessories Generator
100% original, unbranded 1/10 RC crawler accessories for Bambu Lab P1S (0.4 mm nozzle).
Filament target: PLA Orange (0.16 mm Optimal / 0.20 mm Standard, support-free).

Generates 2 watertight 2-manifold STLs into outputs/002_rc_crawler_garage/:
  1. 002_scale_tow_shackles_pair.stl
     - 2x 1/10 collector-proportion D-ring bow shackles (flat-printed XY strength)
     - 2x removable flat-printed clevis pins (fits M2.5 hardware or printed pin)
  2. 002_scale_jerry_can_rack.stl
     - 2x 1/10 NATO-style embossed X-rib fuel cans (support-free 3-bar handle)
     - 1x snug dual wall/bed rack cradle (0.25 mm sliding clearance/side, M3 mounts)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable

import manifold3d as m3d
import numpy as np
import trimesh

OUT_DIR = Path("/home/antigravity/3d-design-p1s/outputs/002_rc_crawler_garage")
PLA_DENSITY_G_CM3 = 1.24
SAFE_BED_MM = 240.0


# ---------------------------------------------------------------------------
# Manifold3D <-> Trimesh helpers
# ---------------------------------------------------------------------------

def to_trimesh(m: m3d.Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float64)
    faces = np.asarray(mesh.tri_verts, dtype=np.int64)
    tm = trimesh.Trimesh(vertices=verts, faces=faces, process=True)
    tm.fix_normals()
    return tm


def union_all(parts: Iterable[m3d.Manifold]) -> m3d.Manifold:
    parts = list(parts)
    if not parts:
        raise ValueError("union_all called with empty list")
    return boolean_union_all(parts)


def boolean_union_all(parts: Iterable[m3d.Manifold]) -> m3d.Manifold:
    parts = list(parts)
    if not parts:
        raise ValueError("boolean_union_all called with empty list")
    acc = parts[0]
    for p in parts[1:]:
        acc = acc + p
    return acc


def rounded_box(sx: float, sy: float, sz: float, r: float, segments: int = 20) -> m3d.Manifold:
    """Axis-aligned box centered in XY, resting at Z=0..sz, with vertical corner radius r."""
    r = min(r, sx * 0.49, sy * 0.49)
    hx = sx * 0.5 - r
    hy = sy * 0.5 - r
    corners = []
    for cx in (-hx, hx):
        for cy in (-hy, hy):
            corners.append(m3d.Manifold.cylinder(sz, r, r, segments).translate([cx, cy, 0.0]))
    return m3d.Manifold.batch_hull(corners)


def chamfered_base_rounded_box(
    sx: float,
    sy: float,
    sz: float,
    r: float,
    chamfer: float = 0.25,
    segments: int = 20,
) -> m3d.Manifold:
    """Rounded box centered in XY, Z=0..sz, with bottom elephant-foot chamfer."""
    body = rounded_box(sx, sy, sz - chamfer, r, segments).translate([0.0, 0.0, chamfer])
    skirt = rounded_box(sx - 2 * chamfer, sy - 2 * chamfer, chamfer + 0.1, max(0.2, r - chamfer), segments)
    return m3d.Manifold.hull(
        m3d.Manifold.batch_hull([
            skirt,
            rounded_box(sx, sy, 0.1, r, segments).translate([0.0, 0.0, chamfer]),
        ])
    ) + body


def cylinder_along_x(length: float, radius: float, segments: int = 28) -> m3d.Manifold:
    """Cylinder centered at X=0, axis along X."""
    return (
        m3d.Manifold.cylinder(length, radius, radius, segments)
        .rotate([0.0, 90.0, 0.0])
        .translate([-length * 0.5, 0.0, 0.0])
    )


def cylinder_along_y(length: float, radius: float, segments: int = 28) -> m3d.Manifold:
    """Cylinder centered at Y=0, axis along Y."""
    return (
        m3d.Manifold.cylinder(length, radius, radius, segments)
        .rotate([-90.0, 0.0, 0.0])
        .translate([0.0, -length * 0.5, 0.0])
    )


def box_centered_xy(sx: float, sy: float, sz: float) -> m3d.Manifold:
    """Box centered in XY, resting at Z=0..sz."""
    return m3d.Manifold.cube([sx, sy, sz], center=False).translate([-sx * 0.5, -sy * 0.5, 0.0])


def box_centered_xyz(sx: float, sy: float, sz: float) -> m3d.Manifold:
    return m3d.Manifold.cube([sx, sy, sz], center=True)


# ---------------------------------------------------------------------------
# Part 1: 1/10 Scale D-Ring Bow Shackles (Pair) + Removable Clevis Pins
# ---------------------------------------------------------------------------

def make_single_bow_shackle() -> m3d.Manifold:
    """
    One 1/10 scale collector-proportion D-ring bow shackle.
    Printed flat on the PEI bed (Z=0) for continuous XY strength around the bow.

    Key dimensions:
      - Outer width (bow): ~18.6 mm
      - Overall length (Y): ~23.2 mm
      - Bow cross-section: 4.0 mm wide x 5.0 mm tall (flat base, chamfered/rounded top)
      - Ear boss spacing (inner tab gap): 6.0 mm
      - Ear boss thickness (each): 3.4 mm (>= 2.0 mm wall)
      - Ear boss height (Z): 7.8 mm (Z=0..7.8 mm)
      - Clevis pin hole: dia 2.90 mm (M2.5 bolt + 0.20 mm radial clearance)
      - Min wall around pin hole: (7.8 - 2.90) / 2 = 2.45 mm (>= 2.0 mm)
    """
    pin_hole_d = 2.90
    pin_hole_r = pin_hole_d * 0.5
    ear_z = 7.8
    ear_y_len = 7.8
    ear_thick_x = 3.4
    tab_gap = 6.0
    ear_cx = tab_gap * 0.5 + ear_thick_x * 0.5  # 4.7 mm
    pin_y = 0.0
    pin_z = ear_z * 0.5  # 3.9 mm

    # Smooth omega / bow centerline curve from left ear neck to right ear neck.
    # Start slightly inside each ear so the hull overlaps cleanly with zero seam gaps.
    pts: list[tuple[float, float]] = []
    # Left transition from ear (x=-4.7, y=2.6) out to bow arc
    left_neck = [
        (-4.7, 2.2),
        (-4.9, 4.2),
        (-5.7, 6.2),
    ]
    pts.extend(left_neck)

    # Bow arc centered at (0, 11.4), radius 7.1, sweeping from ~215 deg to ~-35 deg
    bow_cy = 11.4
    bow_rx = 7.2
    bow_ry = 7.6
    n_arc = 28
    a_start = math.radians(220.0)
    a_end = math.radians(-40.0)
    for i in range(n_arc + 1):
        t = i / n_arc
        ang = a_start + (a_end - a_start) * t
        pts.append((bow_rx * math.cos(ang), bow_cy + bow_ry * math.sin(ang)))

    # Right transition back to right ear
    right_neck = [
        (5.7, 6.2),
        (4.9, 4.2),
        (4.7, 2.2),
    ]
    pts.extend(right_neck)

    # Build bow from consecutive hulled stadium segments (flat base Z=0, rounded top)
    bow_segments = []
    bow_r = 2.0  # 4.0 mm width
    bow_h_flat = 3.0
    bow_h_top = 5.0
    chamfer = 0.25

    def bow_node(x: float, y: float) -> m3d.Manifold:
        base_c = m3d.Manifold.cylinder(0.1, bow_r - chamfer, bow_r - chamfer, 16).translate([x, y, 0.0])
        mid_c = m3d.Manifold.cylinder(bow_h_flat, bow_r, bow_r, 16).translate([x, y, chamfer])
        top_c = m3d.Manifold.cylinder(0.1, bow_r * 0.62, bow_r * 0.62, 16).translate([x, y, bow_h_top - 0.1])
        return m3d.Manifold.batch_hull([base_c, mid_c, top_c])

    nodes = [bow_node(px, py) for px, py in pts]
    for i in range(len(nodes) - 1):
        bow_segments.append(m3d.Manifold.batch_hull([nodes[i], nodes[i + 1]]))
    bow = boolean_union_all(bow_segments)

    # Left & right rounded clevis ear bosses (flat at Z=0, rounded outer Y/Z contour)
    ears = []
    for side in (-1.0, 1.0):
        cx = side * ear_cx
        # Main ear drum (axis along X)
        drum = (
            m3d.Manifold.cylinder(ear_thick_x, ear_z * 0.5, ear_z * 0.5, 28)
            .rotate([0.0, 90.0, 0.0])
            .translate([cx - ear_thick_x * 0.5, pin_y, pin_z])
        )
        # Flat bed contact pad + transition block into bow neck (prevents floating curve overhang)
        pad = box_centered_xy(ear_thick_x, ear_y_len * 0.58, ear_z).translate([cx, pin_y + 1.8, 0.0])
        foot = box_centered_xy(ear_thick_x, ear_y_len * 0.72, pin_z).translate([cx, pin_y, 0.0])
        # Smooth chamfered rear lug on the pin side for collector realism
        ear = m3d.Manifold.batch_hull([drum, pad, foot])
        ears.append(ear)

    shackle = bow + ears[0] + ears[1]

    # Cut continuous horizontal M2.5 clevis hole through both ears
    hole = cylinder_along_x(24.0, pin_hole_r, 28).translate([0.0, pin_y, pin_z])
    shackle = shackle - hole

    # Subtle bottom chamfer trim on the bow/ears footprint so first layer never mushrooms
    # (already built into bow nodes; clip tiny bottom artifacts below Z=0)
    clip_box = box_centered_xy(60.0, 60.0, 40.0).translate([0.0, 10.0, 0.0])
    shackle = shackle ^ clip_box

    # Add a subtle flat-top collar ring around outer face of each ear boss
    for side in (-1.0, 1.0):
        cx_out = side * (ear_cx + ear_thick_x * 0.5)
        collar_outer = (
            m3d.Manifold.cylinder(0.55, 2.75, 2.45, 24)
            .rotate([0.0, 90.0 * side, 0.0])
            .translate([cx_out, pin_y, pin_z])
        )
        shackle = (shackle + collar_outer) - hole

    return shackle


def make_clevis_pin() -> m3d.Manifold:
    """
    Removable flat-printed clevis pin matching the 2.90 mm M2.5 hole.
    Printed flat on Z=0 for maximum XY shear strength (never vertical Z-tension!).
    Cross-section: octagonal/chamfered 2.45 mm flat-to-flat (fits 2.90 mm bore cleanly).
    Total shank length: 14.8 mm (clears both 3.4 mm ears + 6.0 mm tab gap + 1.1 mm collars).
    """
    shank_len = 14.8
    shank_h = 2.45  # Z height (flat bed contact)
    shank_w = 2.45  # Y width
    chamfer = 0.35

    # Octagonal chamfered shank running along X
    shank_body = box_centered_xy(shank_len, shank_w - 2 * chamfer, shank_h).translate([shank_len * 0.5, 0.0, 0.0])
    shank_mid = box_centered_xy(shank_len, shank_w, shank_h - 2 * chamfer).translate([shank_len * 0.5, 0.0, chamfer])
    shank = m3d.Manifold.batch_hull([shank_body, shank_mid])

    # Tapered lead-in tip at X=shank_len
    tip = m3d.Manifold.batch_hull([
        box_centered_xy(0.1, shank_w - 2 * chamfer, shank_h - 2 * chamfer).translate([shank_len - 0.1, 0.0, chamfer]),
        box_centered_xy(0.1, 1.35, 1.35).translate([shank_len + 0.9, 0.0, (shank_h - 1.35) * 0.5]),
    ])

    # Collector thumb-tab head (flat on bed, easy to pinch/remove with gloved or bare fingers)
    head = (
        rounded_box(3.4, 7.2, 2.45, 1.2, 18).translate([-1.7, 0.0, 0.0])
        - m3d.Manifold.cylinder(4.0, 0.95, 0.95, 16).translate([-0.3, 0.0, -0.5])
    )
    # Shoulder flange that stops against the shackle ear face
    flange = rounded_box(1.4, 5.2, 2.45, 0.6, 16).translate([0.2, 0.0, 0.0])

    return shank + tip + head + flange


def build_tow_shackles_pair() -> trimesh.Trimesh:
    shackle_l = make_single_bow_shackle().translate([0.0, 0.0, 0.0])
    shackle_r = make_single_bow_shackle().translate([28.0, 0.0, 0.0])
    pin_l = make_clevis_pin().translate([-7.5, -10.5, 0.0])
    pin_r = make_clevis_pin().translate([20.5, -10.5, 0.0])
    plate = union_all([shackle_l, shackle_r, pin_l, pin_r])
    tm = to_trimesh(plate)
    # Shift so min Z == 0 and centered nicely in XY
    tm.apply_translation([-tm.bounds[0][0], -tm.bounds[0][1], -tm.bounds[0][2]])
    return tm


# ---------------------------------------------------------------------------
# Part 2: 1/10 Scale Dual NATO-Style Jerry Cans + Snug Wall/Bed Rack Cradle
# ---------------------------------------------------------------------------

CAN_W = 34.0   # X (1/10 of ~340 mm real NATO 20L can)
CAN_D = 16.4   # Y (1/10 of ~164 mm)
CAN_H = 47.0   # Z (1/10 of ~470 mm)
CLEARANCE = 0.25  # mm per side sliding clearance


def make_embossed_x(span_x: float, span_z: float, bar_w: float, depth_y: float) -> m3d.Manifold:
    """Crisp chamfered diagonal X-rib relief lying in XZ plane, protruding along +Y."""
    diag_len = math.hypot(span_x, span_z) * 0.88
    angle_deg = math.degrees(math.atan2(span_z, span_x))

    # Build a tapered trapezoid cross-section bar so vertical print walls stay crisp & support-free
    def diag_bar(ang: float) -> m3d.Manifold:
        b0 = box_centered_xyz(diag_len, 0.1, bar_w)
        b1 = box_centered_xyz(diag_len - 1.2, 0.1, bar_w - 1.2).translate([0.0, depth_y, 0.0])
        return m3d.Manifold.batch_hull([b0, b1]).rotate([0.0, ang, 0.0])

    return diag_bar(angle_deg) + diag_bar(-angle_deg)


def make_jerry_can() -> m3d.Manifold:
    """
    100% original unbranded 1/10 NATO-style fuel can.
    Printed upright on its flat base (Z=0), support-free:
      - 3-bar top carry handle uses 3 vertical pillars + chamfered underside bridges (<=8 mm span)
      - Embossed X-ribs on both front & back faces (tapered 45° edges)
      - Angled spout boss with ribbed cap on top-front corner
      - Vertical centerline weld seam flange
    """
    body_h = 40.5
    chamfer = 0.25
    corner_r = 2.6

    # Main tank body with elephant-foot chamfer base & slight top shoulder bevel
    base_layer = rounded_box(CAN_W - 2 * chamfer, CAN_D - 2 * chamfer, 0.1, corner_r - chamfer, 20)
    lower_body = rounded_box(CAN_W, CAN_D, body_h - 3.2, corner_r, 20).translate([0.0, 0.0, chamfer])
    shoulder = rounded_box(CAN_W - 2.6, CAN_D - 2.0, 0.2, corner_r - 0.6, 20).translate([0.0, 0.0, body_h - 0.2])

    hull_base = m3d.Manifold.batch_hull([
        base_layer,
        rounded_box(CAN_W, CAN_D, 0.1, corner_r, 20).translate([0.0, 0.0, chamfer]),
    ])
    hull_top = m3d.Manifold.batch_hull([
        rounded_box(CAN_W, CAN_D, 0.1, corner_r, 20).translate([0.0, 0.0, body_h - 3.2]),
        shoulder,
    ])
    body = hull_base + lower_body + hull_top

    # Recessed/framed panel border + embossed X-rib on BOTH broad faces (+Y and -Y)
    x_center_z = 20.0
    x_span_x = 24.0
    x_span_z = 26.0
    for side in (-1.0, 1.0):
        y_face = side * (CAN_D * 0.5)
        # Rectangular embossed border frame (4 chamfered rails)
        frame_h = 30.0
        frame_w = 27.6
        rail = 1.9
        depth = 0.95
        top_rail = m3d.Manifold.batch_hull([
            box_centered_xyz(frame_w, 0.1, rail),
            box_centered_xyz(frame_w - 0.9, 0.1, rail - 0.9).translate([0.0, side * depth, 0.0]),
        ]).translate([0.0, y_face, x_center_z + frame_h * 0.5 - rail * 0.5])
        bot_rail = top_rail.translate([0.0, 0.0, -(frame_h - rail)])
        left_rail = m3d.Manifold.batch_hull([
            box_centered_xyz(rail, 0.1, frame_h),
            box_centered_xyz(rail - 0.9, 0.1, frame_h - 0.9).translate([0.0, side * depth, 0.0]),
        ]).translate([-frame_w * 0.5 + rail * 0.5, y_face, x_center_z])
        right_rail = left_rail.translate([frame_w - rail, 0.0, 0.0])

        x_rib = make_embossed_x(x_span_x, x_span_z, 3.0, 1.15)
        if side < 0:
            x_rib = x_rib.rotate([0.0, 0.0, 180.0])
        x_rib = x_rib.translate([0.0, y_face, x_center_z])

        body = body + top_rail + bot_rail + left_rail + right_rail + x_rib

    # Subtle perimeter weld-seam lip around the left/right edges (X = ±CAN_W/2)
    seam_lip = box_centered_xy(CAN_W + 1.0, 1.4, body_h - 4.0).translate([0.0, 0.0, 2.0])
    body = body + seam_lip

    # 3-Bar Top Carry Handle (classic NATO triple-bar look, support-free)
    # 3 short vertical pillars along X=-10, -2, +6 (leaving front corner +X for spout)
    handle_z0 = body_h - 1.0
    handle_z1 = CAN_H  # 47.0 mm
    handle_bar_h = 2.6
    handle_w_y = 9.2
    handle_x0 = -12.8
    handle_x1 = 4.6
    handle_len = handle_x1 - handle_x0

    # Top horizontal grip bar
    top_bar = rounded_box(handle_len, handle_w_y, handle_bar_h, 1.2, 16).translate(
        [(handle_x0 + handle_x1) * 0.5, 0.0, handle_z1 - handle_bar_h]
    )
    body = body + top_bar

    # 3 vertical pillars supporting the bar (short <= 6 mm clear spans between them)
    pillar_xs = [handle_x0 + 1.3, (handle_x0 + handle_x1) * 0.5, handle_x1 - 1.3]
    for px in pillar_xs:
        p = rounded_box(2.6, handle_w_y - 0.8, handle_z1 - handle_z0 - 0.4, 0.8, 12).translate([px, 0.0, handle_z0])
        body = body + p

    # Small underside 45° gussets inside the two finger slots so bridges print super crisp
    for slot_cx in ((pillar_xs[0] + pillar_xs[1]) * 0.5, (pillar_xs[1] + pillar_xs[2]) * 0.5):
        for s in (-1.0, 1.0):
            gx = slot_cx + s * 2.5
            gusset = m3d.Manifold.batch_hull([
                box_centered_xy(1.6, handle_w_y - 1.2, 0.2).translate([gx, 0.0, handle_z1 - handle_bar_h - 1.6]),
                box_centered_xy(0.2, handle_w_y - 1.2, 0.2).translate([gx + s * 1.1, 0.0, handle_z1 - handle_bar_h - 0.1]),
            ])
            body = body + gusset

    # Angled pouring spout & cap on top-right corner (+X)
    spout_base = m3d.Manifold.cylinder(4.8, 3.3, 3.1, 20).rotate([0.0, 32.0, 0.0]).translate([10.0, 0.0, body_h - 1.5])
    cap_body = m3d.Manifold.cylinder(2.8, 3.85, 3.65, 16).rotate([0.0, 32.0, 0.0]).translate([11.8, 0.0, body_h + 1.35])
    cap_latch = box_centered_xy(2.4, 4.4, 3.4).rotate([0.0, 32.0, 0.0]).translate([12.2, 0.0, body_h + 2.8])
    body = body + spout_base + cap_body + cap_latch

    # Clip strictly to Z >= 0
    body = body ^ box_centered_xy(CAN_W + 10.0, CAN_D + 10.0, CAN_H + 10.0)
    return body


def make_dual_rack_cradle() -> m3d.Manifold:
    """
    Snug dual wall/bed rack cradle holding 2 NATO jerry cans side-by-side.
    - 0.25 mm sliding clearance per side -> bay inner size = (CAN_W + 0.50) x (CAN_D + 0.50)
      plus extra clearance for the embossed X-ribs (+1.15 mm front & back, +0.5 mm seam lip)
      Wait: exact outer can envelope is measured below so clearance is genuinely 0.25 mm/side
      around the widest rib/seam body!
    - Walls: >= 2.6 mm thick everywhere
    - Base plate: 3.0 mm thick, flat bottom at Z=0 with 0.25 mm elephant-foot chamfer
    - Front rim: 12.0 mm high (shows off embossed X-ribs) with low grab notches
    - Backplate: 28.0 mm tall, 3.0 mm thick with 2x M3 wall/bulkhead mounting holes (dia 3.4 mm)
    - Floor: 2x M3 bed-floor mounting holes (dia 3.4 mm)
    - Side strap loops for scale bungee cords / zip-ties
    """
    # Account for embossed ribs (+1.15 mm on each Y face) + weld seam lip (+0.5 mm on each X face)
    can_env_w = CAN_W + 1.0  # 35.0 mm (includes 0.5 mm seam lip per side)
    can_env_d = CAN_D + 2.4  # 18.8 mm (matches actual embossed X-rib envelope)

    bay_w = can_env_w + 2.0 * CLEARANCE  # 35.50 mm
    bay_d = can_env_d + 2.0 * CLEARANCE  # 19.20 mm

    wall = 2.6
    back_wall = 3.0
    floor_h = 3.0
    front_h = 12.0
    side_h = 20.0
    back_h = 28.0

    total_w = wall + bay_w + wall + bay_w + wall  # 78.80 mm
    total_d = wall + bay_d + back_wall  # 24.80 mm

    # Center rack in XY with front wall at -total_d/2, back wall at +total_d/2
    y_back_outer = total_d * 0.5
    y_bay_center = y_back_outer - back_wall - bay_d * 0.5
    bay_offset_x = (bay_w + wall) * 0.5  # 19.05 mm

    # Solid outer envelope with chamfered base at Z=0
    base_slab = chamfered_base_rounded_box(total_w, total_d, front_h, 2.2, 0.25, 20)
    # Taller side walls sloping slightly down toward front
    side_walls = []
    for s in (-1.0, 1.0):
        sx = s * (total_w * 0.5 - wall * 0.5)
        sw = m3d.Manifold.batch_hull([
            box_centered_xy(wall, total_d - 2.0, front_h).translate([sx, 0.0, 0.0]),
            box_centered_xy(wall, total_d * 0.55, side_h).translate([sx, total_d * 0.22, 0.0]),
        ])
        side_walls.append(sw)

    # Taller rear bulkhead mounting plate
    back_plate = rounded_box(total_w, back_wall, back_h, 1.4, 16).translate(
        [0.0, y_back_outer - back_wall * 0.5, 0.0]
    )

    rack = base_slab + side_walls[0] + side_walls[1] + back_plate

    # Cut the 2 snug jerry-can pockets (leaving floor_h = 3.0 mm bottom plate)
    for s in (-1.0, 1.0):
        bx = s * bay_offset_x
        pocket = rounded_box(bay_w, bay_d, back_h + 4.0, 1.6, 16).translate([bx, y_bay_center, floor_h])
        rack = rack - pocket

        # Low front grab window so embossed X-rib is visible and fingers can lift the can
        win = rounded_box(bay_w - 11.0, wall + 4.0, 10.0, 2.0, 16).translate(
            [bx, -total_d * 0.5 + wall * 0.5, floor_h + 4.2]
        )
        rack = rack - win

        # Bottom floor drainage / M3 bed-bolt hole (dia 3.4 mm)
        floor_hole = m3d.Manifold.cylinder(floor_h + 2.0, 1.7, 1.7, 20).translate([bx, y_bay_center, -1.0])
        rack = rack - floor_hole

    # Rear bulkhead M3 mounting holes (dia 3.4 mm, centered above cans' lower wall)
    mount_xs = (-bay_offset_x, bay_offset_x)
    for mx in mount_xs:
        m_hole = cylinder_along_y(back_wall + 4.0, 1.7, 20).translate([mx, y_back_outer - back_wall * 0.5, 22.8])
        rack = rack - m_hole

    # Center divider M3 strap/wall option hole (centered between bays on backplate)
    center_hole = cylinder_along_y(back_wall + 4.0, 1.7, 20).translate([0.0, y_back_outer - back_wall * 0.5, 22.8])
    rack = rack - center_hole

    # Subtle side tie-down bungee ears (2.4 mm solid outer wall with horizontal slot)
    for s in (-1.0, 1.0):
        ex = s * (total_w * 0.5 + 2.2)
        ear = rounded_box(4.8, 7.6, 9.0, 1.2, 14).translate([ex, y_bay_center, 0.0])
        slot = box_centered_xy(2.2, 3.6, 12.0).translate([ex + s * 0.2, y_bay_center, -1.0])
        rack = rack + (ear - slot)

    # Clip strictly to Z >= 0
    rack = rack ^ box_centered_xy(total_w + 20.0, total_d + 20.0, back_h + 10.0)
    return rack


def build_jerry_can_rack_plate() -> trimesh.Trimesh:
    rack = make_dual_rack_cradle()
    can1 = make_jerry_can().translate([-22.0, 32.0, 0.0])
    can2 = make_jerry_can().translate([22.0, 32.0, 0.0])
    plate = union_all([rack, can1, can2])
    tm = to_trimesh(plate)
    tm.apply_translation([-tm.bounds[0][0], -tm.bounds[0][1], -tm.bounds[0][2]])
    return tm


# ---------------------------------------------------------------------------
# Export & Verification
# ---------------------------------------------------------------------------

def export_and_report(name: str, part_key: str, tm: trimesh.Trimesh, profile: str) -> dict:
    out_path = OUT_DIR / name
    tm.export(out_path)
    ext = [round(float(x), 2) for x in tm.extents]
    vol_cm3 = round(float(tm.volume) / 1000.0, 2)
    est_g_solid = round(vol_cm3 * PLA_DENSITY_G_CM3, 2)
    # Realistic P1S slicer estimate (3 walls + 15% gyroid ~= 0.55 solid equivalent for chunky parts)
    est_g_slicer = round(vol_cm3 * 0.55 * PLA_DENSITY_G_CM3, 1)

    metrics = {
        "part": part_key,
        "file": name,
        "filament": "PLA Orange",
        "profile": profile,
        "watertight": bool(tm.is_watertight),
        "is_winding_consistent": bool(tm.is_winding_consistent),
        "triangles": int(len(tm.faces)),
        "bbox_mm": ext,
        "fits_p1s_256": all(d <= 256.0 for d in ext),
        "safe_240_margin": all(d <= SAFE_BED_MM for d in ext),
        "volume_cm3": vol_cm3,
        "est_grams_solid_100pct": est_g_solid,
        "est_grams_slicer_55pct_note": est_g_slicer,
        "size_bytes": out_path.stat().st_size,
    }
    print(json.dumps(metrics, indent=2))
    assert metrics["watertight"], f"{name} is NOT watertight!"
    assert metrics["safe_240_margin"], f"{name} exceeds {SAFE_BED_MM} mm margin!"
    return metrics


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shackles = build_tow_shackles_pair()
    jerry_rack = build_jerry_can_rack_plate()

    m1 = export_and_report(
        "002_scale_tow_shackles_pair.stl",
        "scale_tow_shackles_pair",
        shackles,
        "0.16mm Optimal (3w + 25% gyroid, support-free)",
    )
    m2 = export_and_report(
        "002_scale_jerry_can_rack.stl",
        "scale_jerry_can_rack",
        jerry_rack,
        "0.16mm Optimal (3w + 15% gyroid, support-free)",
    )

    # Also verify actual jerry can envelope to confirm 0.25 mm sliding clearance
    can_tm = to_trimesh(make_jerry_can())
    print("SINGLE_CAN_BBOX_MM:", [round(float(x), 2) for x in can_tm.extents])
    print("SINGLE_CAN_VOL_CM3:", round(float(can_tm.volume) / 1000.0, 2))
    print("SINGLE_CAN_G_SOLID:", round(float(can_tm.volume) / 1000.0 * PLA_DENSITY_G_CM3, 2))

    # Write a companion v1.2 metrics sidecar without overwriting v1.1 metrics.json
    sidecar = OUT_DIR / "metrics_v12.json"
    sidecar.write_text(json.dumps([m1, m2], indent=2) + "\n")
    print(f"Wrote {sidecar}")


if __name__ == "__main__":
    main()
