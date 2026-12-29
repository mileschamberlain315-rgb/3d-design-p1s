#!/usr/bin/env python3
"""
008_rc_crawler_flex_ramp.py — Design #008: 1/10 RC Crawler Modular Articulation Flex Ramp
& Suspension Scale Bridge (v1.0)

100% Original Scale RC Crawler Accessory for Bambu Lab P1S
  - Build Envelope: 256×256×256 mm (all printable plates <= 240 mm safe margin)
  - Nozzle: Stock 0.4 mm stainless steel nozzle
  - Filaments on hand: PLA Orange (ramp wedge + 4× locking dovetail keys)
                     + PLA White (bridge deck span + varABC clearance coupon)

Generates watertight, manifold, support-free STL plates into `outputs/008_crawler_flex_ramp/`:
  1. `008_ramp_coupon_varABC.stl`   — Dovetail snap-fit clearance coupon (0.15 / 0.25 / 0.35 mm)
  2. `008_ramp_wedge_left.stl`      — 20° articulated flex wedge + chevron traction ribs + degree notches + female dovetails
  3. `008_bridge_deck_span.stl`     — Ribbed suspension bridge span + wheel guide curbs + female/male/side-link dovetails
  4. `008_dovetail_keys_4x.stl`     — 4× angled double-ended locking dovetail keys
  5. `008_assembled_preview.stl`    — Assembled showcase preview (ramp + bridge + 4 locked/docked keys)
  6. `metrics.json`                 — Exact volumes, masses (@ PLA 1.24 g/cm³), bboxes, DFM, physics, collision audit
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import manifold3d as m3d
import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "outputs" / "008_crawler_flex_ramp"
OUT.mkdir(parents=True, exist_ok=True)

# Import studio DFM & Physics engines cleanly
STUDIO_ROOT = REPO / "product_studio"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
if str(STUDIO_ROOT) not in sys.path:
    sys.path.insert(0, str(STUDIO_ROOT))

from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics

# Reuse manifold3d helpers from studio mechanical primitives
from worker_ralph.cad.mech_primitives import _box, _to_trimesh  # type: ignore

# =============================================================================
# SHARED PARAMETRIC DIMENSIONS (Single Source of Truth, mm)
# =============================================================================
TRACK_W = 82.0          # Total module width (Y in [-41, +41]); fits 1/10 tires up to ~56 mm wide
HALF_W = TRACK_W * 0.5  # 41.0 mm
CURB_W = 9.0            # Wheel guide curb width on each side
CURB_H = 8.0            # Curb rise above deck driving surface
DECK_Z = 58.0           # Top flat driving deck height (bridge & ramp crest)
BASE_LIP_Z = 2.0        # Ramp entry lip height at X=0 (crisp 0.4 mm nozzle safe edge)

RAMP_LEN = 180.0        # Total ramp length (<= 240 mm safe margin)
RAMP_SLOPE_LEN = 154.0  # Rise 56.0 mm over 154.0 mm => exact angle 19.98° (~20.0°)
RAMP_PEAK_LEN = RAMP_LEN - RAMP_SLOPE_LEN  # 26.0 mm flat crest docking plateau

BRIDGE_LEN = 160.0      # Main bridge span body length (with 12 mm male tabs -> 172 mm <= 240 mm)
PIER_LEN = 40.0         # Solid grounded bridge pier length on each end (X in [0..40] & [120..160])
ARCH_PEAK_Z = 48.0      # Pointed self-supporting arch: vertical overhang = atan(40/48) = 39.8° (<45° => 0% OH!)

# Bow-tie locking dovetail parameters (extruded vertically along Z => 0 overhangs!)
DT_HALF_X = 14.0        # Key spans X in [-14, +14] (28 mm total length)
DT_NECK_HALF_Y = 6.0    # Neck width at seam = 12.0 mm
DT_HEAD_HALF_Y = 10.5   # Head width at tip = 21.0 mm
DT_KEY_H = 22.0         # Vertical height of locking key (sits flat on Z=0)
DT_CLEAR_NOM = 0.25     # Nominal clearance per side (varB of coupon!)
DT_Y_OFFSETS = (-21.0, 21.0)  # Pair of dovetails centered at Y = ±21.0 mm

# Male integral dovetail tab (on bridge right end X=160 for chaining additional spans)
MALE_TAB_LEN = 12.0     # Protrudes from X=160 to X=172
MALE_NECK_HALF_Y = DT_NECK_HALF_Y - DT_CLEAR_NOM
MALE_HEAD_HALF_Y = DT_HEAD_HALF_Y - DT_CLEAR_NOM - 0.6


def _place_on_bed(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    m = mesh.copy()
    cx = 0.5 * (m.bounds[0][0] + m.bounds[1][0])
    cy = 0.5 * (m.bounds[0][1] + m.bounds[1][1])
    m.apply_translation([-cx, -cy, -m.bounds[0][2]])
    return m


def _dovetail_half_poly(length_x: float, neck_hy: float, head_hy: float, clearance: float = 0.0, back_ext: float = 0.0) -> List[Tuple[float, float]]:
    """
    2D half-dovetail polygon extending from X = -back_ext to X = +length_x + clearance.
    At X = 0 (seam), half-width = neck_hy + clearance.
    At X = length_x, half-width = head_hy + clearance.
    """
    c = float(clearance)
    nh = neck_hy + c
    hh = head_hy + c
    slope = (head_hy - neck_hy) / max(1e-6, length_x)
    x0 = -float(back_ext)
    y0 = max(1.0, nh - slope * float(back_ext))
    x1 = float(length_x) + c
    y1 = hh
    return [(x0, -y0), (x1, -y1), (x1, y1), (x0, y0)]


def _bowtie_key_manifold(height: float = DT_KEY_H) -> m3d.Manifold:
    """Symmetric double-ended bow-tie locking dovetail key centered at (0, 0), Z in [0, height]."""
    pts = [
        (-DT_HALF_X, -DT_HEAD_HALF_Y),
        (0.0, -DT_NECK_HALF_Y),
        (DT_HALF_X, -DT_HEAD_HALF_Y),
        (DT_HALF_X, DT_HEAD_HALF_Y),
        (0.0, DT_NECK_HALF_Y),
        (-DT_HALF_X, DT_HEAD_HALF_Y),
    ]
    return m3d.Manifold.extrude(m3d.CrossSection([pts]), float(height))


def _dovetail_socket_cutter(height: float, clearance: float = DT_CLEAR_NOM) -> m3d.Manifold:
    """
    Vertical female half-dovetail socket cutter entering from X = 0 toward +X.
    Includes 2.0 mm overshoot at X < 0 and ±1.0 mm Z overshoot for clean manifold cuts.
    """
    pts = _dovetail_half_poly(DT_HALF_X, DT_NECK_HALF_Y, DT_HEAD_HALF_Y, clearance=clearance, back_ext=2.0)
    return m3d.Manifold.extrude(m3d.CrossSection([pts]), float(height) + 2.0).translate([0.0, 0.0, -1.0])


def _trimesh_to_manifold(mesh: trimesh.Trimesh) -> m3d.Manifold:
    """Convert a watertight trimesh to manifold3d.Manifold for exact intersection volume checks."""
    v = np.asarray(mesh.vertices, dtype=np.float32)
    f = np.asarray(mesh.faces, dtype=np.uint32)
    return m3d.Manifold(m3d.Mesh(vert_properties=v, tri_verts=f))


def _intersection_volume_mm3(a: trimesh.Trimesh, b: trimesh.Trimesh) -> float:
    """Exact boolean intersection volume (mm^3) between two watertight meshes via manifold3d."""
    ma = _trimesh_to_manifold(a)
    mb = _trimesh_to_manifold(b)
    inter = ma ^ mb
    if inter.is_empty():
        return 0.0
    return max(0.0, float(inter.volume()))


# =============================================================================
# 1. Snap-Fit Dovetail Clearance Coupon (varA=0.15 / varB=0.25 / varC=0.35 mm)
# =============================================================================
def build_coupon_varABC() -> Tuple[trimesh.Trimesh, int]:
    """
    Compact clearance test coupon:
      - Main bar with 3 female half-dovetail sockets (varA=0.15, varB=0.25, varC=0.35 mm per side)
        and 1 / 2 / 3 tactile identification notches along the back edge.
      - Matching male half-dovetail test plug seated flat beside the bar on Z=0.
    """
    bar_x, bar_y, bar_z = 104.0, 34.0, 12.0
    bar = _box((bar_x, bar_y, bar_z), center=False).translate([-bar_x * 0.5, 0.0, 0.0])

    clearances = [(-32.0, 0.15, 1), (0.0, 0.25, 2), (32.0, 0.35, 3)]
    for cx, clr, n_notches in clearances:
        # Socket opens along Y=0 toward +Y
        sock = _dovetail_socket_cutter(bar_z, clearance=clr).rotate([0.0, 0.0, 90.0]).translate([cx, 0.0, 0.0])
        bar = bar - sock
        # Tactile notches along top back edge (Y = bar_y)
        for i in range(n_notches):
            nx = cx + (i - 0.5 * (n_notches - 1)) * 4.4
            notch = _box((2.0, 4.0, 3.2), center=True).translate([nx, bar_y, bar_z])
            bar = bar - notch

    # Matching half-dovetail test plug resting flat in front of the bar with 12 mm gap
    plug_pts = _dovetail_half_poly(DT_HALF_X, DT_NECK_HALF_Y, DT_HEAD_HALF_Y, clearance=0.0, back_ext=4.0)
    plug = m3d.Manifold.extrude(m3d.CrossSection([plug_pts]), bar_z)
    plug = plug.rotate([0.0, 0.0, 90.0]).translate([0.0, -24.0, 0.0])

    m_bar = _to_trimesh(bar)
    m_plug = _to_trimesh(plug)
    return _place_on_bed(trimesh.util.concatenate([m_bar, m_plug])), 2


# =============================================================================
# 2. Main 20° Articulated Flex Ramp Wedge (`008_ramp_wedge_left.stl`, PLA Orange)
# =============================================================================
def build_ramp_wedge_left() -> trimesh.Trimesh:
    """
    20° articulation flex ramp wedge:
      - X in [0, 180 mm], Y in [-41, +41 mm], Z in [0, 58 mm] (curbs to 66 mm)
      - 11 pairs of raised chevron tire traction cleats (0% overhang!)
      - Wheel guide curbs along both edges (Y = ±36.5 mm)
      - Degree scale tick notches (5°, 10°, 15°, 20°) carved on both side walls
      - 2× female dovetail sockets at right docking seam (X = 180 mm, Y = ±21 mm)
    """
    # Base side profile in (X, Z), extruded along Y in [-HALF_W, +HALF_W]
    profile_xz = [
        (0.0, 0.0),
        (RAMP_LEN, 0.0),
        (RAMP_LEN, DECK_Z),
        (RAMP_SLOPE_LEN, DECK_Z),
        (0.0, BASE_LIP_Z),
    ]
    body = m3d.Manifold.extrude(m3d.CrossSection([profile_xz]), TRACK_W)
    body = body.rotate([90.0, 0.0, 0.0]).translate([0.0, HALF_W, 0.0])

    # Integral wheel guide curbs along Y = ±(HALF_W - CURB_W/2) following the exact ramp slope + plateau
    curb_xz = [
        (0.0, BASE_LIP_Z - 0.5),
        (RAMP_SLOPE_LEN, DECK_Z - 0.5),
        (RAMP_LEN, DECK_Z - 0.5),
        (RAMP_LEN, DECK_Z + CURB_H),
        (RAMP_SLOPE_LEN, DECK_Z + CURB_H),
        (0.0, BASE_LIP_Z + CURB_H),
    ]
    curb_raw = m3d.Manifold.extrude(m3d.CrossSection([curb_xz]), CURB_W).rotate([90.0, 0.0, 0.0])
    curb_l = curb_raw.translate([0.0, HALF_W, 0.0])
    curb_r = curb_raw.translate([0.0, -HALF_W + CURB_W, 0.0])
    body = body + curb_l + curb_r

    # Chevron tire traction cleats along the 20° inclined deck face (X in [14, 146], Y in [-31, +31])
    slope_tan = (DECK_Z - BASE_LIP_Z) / RAMP_SLOPE_LEN
    slope_deg = math.degrees(math.atan(slope_tan))  # ~19.98°
    for i in range(11):
        xc = 14.0 + i * 12.6
        zc = BASE_LIP_Z + xc * slope_tan
        for side in (-1.0, 1.0):
            # Angled V-chevron pointing forward (+X) to grip RC crawler lugged tires
            yc = side * 15.0
            rib = _box((3.2, 31.0, 3.0), center=True)
            rib = rib.rotate([0.0, 0.0, side * 24.0])
            rib = rib.rotate([0.0, -slope_deg, 0.0])
            rib = rib.translate([xc, yc, zc + 0.6])
            body = body + rib

    # Trim any tiny curb/rib protrusion past X=0, X=RAMP_LEN, or Y=±HALF_W for flush mating
    clip = _box((RAMP_LEN, TRACK_W, DECK_Z + CURB_H + 10.0), center=False).translate([0.0, -HALF_W, 0.0])
    body = body ^ clip

    # Side degree graduation notches (5°, 10°, 15°, 20° markers along both outer faces)
    deg_marks = [
        (0.25 * RAMP_SLOPE_LEN, 1),   # 5°
        (0.50 * RAMP_SLOPE_LEN, 2),   # 10°
        (0.75 * RAMP_SLOPE_LEN, 3),   # 15°
        (1.00 * RAMP_SLOPE_LEN, 4),   # 20° (crest line)
    ]
    for xm, count in deg_marks:
        zm = BASE_LIP_Z + xm * slope_tan
        for side_y in (-HALF_W, HALF_W):
            # Main deep vertical tick notch
            main_tick = _box((2.2, 3.6, min(14.0, max(5.0, zm - 1.5))), center=True).translate([xm, side_y, min(7.0, zm * 0.5 + 1.0)])
            body = body - main_tick
            # Small secondary indicator pips for 10°, 15°, 20°
            for k in range(1, count):
                pip = _box((1.4, 2.8, 3.4), center=True).translate([xm - 3.6 * k, side_y, max(3.0, zm * 0.6)])
                body = body - pip

    # 2× female dovetail sockets at right docking seam (X = RAMP_LEN, opening toward -X)
    for y_off in DT_Y_OFFSETS:
        sock = _dovetail_socket_cutter(DECK_Z + CURB_H + 2.0, clearance=DT_CLEAR_NOM)
        sock = sock.rotate([0.0, 0.0, 180.0]).translate([RAMP_LEN, y_off, 0.0])
        body = body - sock

    return _to_trimesh(body)


# =============================================================================
# 3. Modular Ribbed Bridge Deck Span (`008_bridge_deck_span.stl`, PLA White)
# =============================================================================
def build_bridge_deck_span() -> trimesh.Trimesh:
    """
    Modular ribbed suspension scale bridge span:
      - Body X in [0, 160 mm], Y in [-41, +41 mm], Z in [0, 58 mm] (curbs to 66 mm)
      - Self-supporting 42.6° gabled arch span tunnel underneath (0% overhang >45°!)
      - 12 raised transverse traction ribs across the deck
      - Wheel guide curbs along Y = ±36.5 mm matching ramp wedge flush
      - Left seam (X=0): 2× female dovetail sockets (Y=±21 mm) locked to ramp by bow-tie keys
      - Right seam (X=160): 2× integral male dovetail tabs (Y=±21 mm) for daisy-chaining spans
      - Side faces (Y=±41 mm, X=15 mm): 2× female side-link sockets for parallel dual-track locking
    """
    body = _box((BRIDGE_LEN, TRACK_W, DECK_Z), center=False).translate([0.0, -HALF_W, 0.0])

    # Wheel guide curbs along both edges (flush with ramp curbs!)
    curb_l = _box((BRIDGE_LEN, CURB_W, CURB_H + 0.5), center=False).translate([0.0, HALF_W - CURB_W, DECK_Z - 0.5])
    curb_r = _box((BRIDGE_LEN, CURB_W, CURB_H + 0.5), center=False).translate([0.0, -HALF_W, DECK_Z - 0.5])
    body = body + curb_l + curb_r

    # 12 raised transverse deck traction ribs (X in [10, 150], Y in [-31, +31])
    for i in range(12):
        xr = 11.5 + i * 12.45
        rib = _box((3.6, TRACK_W - 2.0 * CURB_W - 2.0, 2.4), center=True).translate([xr, 0.0, DECK_Z + 0.8])
        body = body + rib

    # Self-supporting gabled arch tunnel under bridge deck (slope = atan(46/50) = 42.6° < 45°!)
    arch_xz = [
        (PIER_LEN, -1.0),
        (BRIDGE_LEN - PIER_LEN, -1.0),
        (BRIDGE_LEN - PIER_LEN, 0.0),
        (BRIDGE_LEN * 0.5, ARCH_PEAK_Z),
        (PIER_LEN, 0.0),
    ]
    arch = m3d.Manifold.extrude(m3d.CrossSection([arch_xz]), TRACK_W + 4.0)
    arch = arch.rotate([90.0, 0.0, 0.0]).translate([0.0, HALF_W + 2.0, 0.0])
    body = body - arch

    # Slight decorative side truss recess ribs (vertical chamfers on piers, zero overhang)
    for px in (PIER_LEN - 4.0, BRIDGE_LEN - PIER_LEN + 4.0):
        for sy in (-HALF_W, HALF_W):
            flute = _box((2.4, 2.4, DECK_Z - 12.0), center=True).translate([px, sy, (DECK_Z - 12.0) * 0.5 + 4.0])
            body = body - flute

    # Left seam (X=0): 2× female dovetail sockets (opening toward +X)
    for y_off in DT_Y_OFFSETS:
        sock = _dovetail_socket_cutter(DECK_Z + CURB_H + 2.0, clearance=DT_CLEAR_NOM).translate([0.0, y_off, 0.0])
        body = body - sock

    # Side-link female dovetail sockets on both side piers (X=15 mm, Y=±41 mm, opening inward)
    # Wait: keep sockets inside X in [0..30] (pier zone) and avoid interfering with X=0 end sockets:
    # End socket X spans [0 .. 14.25], Y spans [21±10.75] = [10.25 .. 31.75] -> leaves 9.25 mm outer wall!
    # Side-link female dovetail sockets on the RIGHT pier at X = 142.0 mm (solid 40 mm pier [120..160], zero conflict!)
    side_sock_x = BRIDGE_LEN - 18.0  # X = 142.0 mm
    for side in (-1.0, 1.0):
        # Rotate so +X of socket points inward along -side*Y!
        rot_z = -90.0 if side > 0 else 90.0
        ssock = _dovetail_socket_cutter(DT_KEY_H + 4.0, clearance=DT_CLEAR_NOM)
        ssock = ssock.rotate([0.0, 0.0, rot_z]).translate([side_sock_x, side * HALF_W, 0.0])
        body = body - ssock

    # Right seam (X=BRIDGE_LEN): 2× integral male dovetail tabs for direct daisy-chaining
    tab_pts = _dovetail_half_poly(MALE_TAB_LEN, MALE_NECK_HALF_Y, MALE_HEAD_HALF_Y, clearance=0.0, back_ext=1.5)
    for y_off in DT_Y_OFFSETS:
        tab = m3d.Manifold.extrude(m3d.CrossSection([tab_pts]), DT_KEY_H)
        tab = tab.translate([BRIDGE_LEN, y_off, 0.0])
        body = body + tab

    return _to_trimesh(body)


# =============================================================================
# 4. Four Angled Locking Dovetail Keys (`008_dovetail_keys_4x.stl`, PLA Orange)
# =============================================================================
def build_dovetail_keys_4x() -> Tuple[trimesh.Trimesh, trimesh.Trimesh]:
    """Returns (4-up packed plate mesh, single key mesh for assembly)."""
    single = _to_trimesh(_bowtie_key_manifold(DT_KEY_H))
    gap = 10.0
    ext = single.bounding_box.extents
    placed = []
    for r in range(2):
        for c in range(2):
            k = single.copy()
            k.apply_translation([c * (ext[0] + gap), r * (ext[1] + gap), 0.0])
            placed.append(k)
    return _place_on_bed(trimesh.util.concatenate(placed)), single


# =============================================================================
# 5. Assembled Preview & Pairwise Exact Collision Verification
# =============================================================================
def build_assembled_preview(
    ramp: trimesh.Trimesh,
    bridge: trimesh.Trimesh,
    single_key: trimesh.Trimesh,
) -> Tuple[trimesh.Trimesh, List[Tuple[str, trimesh.Trimesh]], Dict[str, float]]:
    """
    Assemble:
      - ramp wedge at X = [0, 180]
      - bridge deck span mated flush at X = [180, 340] (male tabs to 352)
      - 2× locking dovetail keys seated at the ramp<->bridge seam (X=180, Y=±21)
      - 2× locking dovetail keys docked in the bridge side-link sockets (X=325, Y=±41)
    Verify exact pairwise boolean intersection volume across all 6 parts == 0.0000 mm³!
    """
    ramp_w = ramp.copy()
    bridge_w = bridge.copy()
    # Realistic 0.20 mm seam clearance prevents STL vertex welding across flush coplanar faces
    seam_gap = 0.20
    bridge_w.apply_translation([RAMP_LEN + seam_gap, 0.0, 0.0])

    named_parts: List[Tuple[str, trimesh.Trimesh]] = [
        ("ramp_wedge_left", ramp_w),
        ("bridge_deck_span", bridge_w),
    ]

    # 2 seam-locking keys centered across the ramp<->bridge seam (X=180.10 mm, Y=±21 mm)
    for idx, y_off in enumerate(DT_Y_OFFSETS):
        k = single_key.copy()
        k.apply_translation([RAMP_LEN + 0.5 * seam_gap, y_off, 0.0])
        named_parts.append((f"seam_key_{idx + 1}", k))

    # 2 side-link keys docked in the right pier sockets (X = 180.20 + 142 = 322.20 mm, Y = ±41 mm)
    side_x = RAMP_LEN + seam_gap + (BRIDGE_LEN - 18.0)
    for idx, side in enumerate((-1.0, 1.0)):
        k = single_key.copy()
        k.apply_transform(trimesh.transformations.rotation_matrix(math.pi * 0.5, [0, 0, 1]))
        k.apply_translation([side_x, side * HALF_W, 0.0])
        named_parts.append((f"side_key_{idx + 1}", k))

    # Exact pairwise collision audit (manifold3d boolean intersection volume)
    collisions: Dict[str, float] = {}
    for i in range(len(named_parts)):
        for j in range(i + 1, len(named_parts)):
            n1, m1 = named_parts[i]
            n2, m2 = named_parts[j]
            # Fast AABB overlap cull
            if np.any(m1.bounds[1] <= m2.bounds[0]) or np.any(m2.bounds[1] <= m1.bounds[0]):
                continue
            vol = _intersection_volume_mm3(m1, m2)
            if vol > 1e-6:
                collisions[f"{n1} <-> {n2}"] = round(vol, 4)

    combined = trimesh.util.concatenate([m for _, m in named_parts])
    return combined, named_parts, collisions


# =============================================================================
# 6. Load-Case Physics Stability Helper (1/10 RC Crawler Wheel / Axle Load)
# =============================================================================
def audit_loaded_stability(mesh: trimesh.Trimesh, label: str, material: str, load_cases: List[Dict]) -> Dict:
    results = {}
    for case in load_cases:
        res = analyze_mesh_physics(
            mesh,
            material=material,
            walls=3,
            infill_pct=15.0,
            hardware_masses=case["loads"],
            contact_tol_mm=1.0,
        )
        results[case["name"]] = {
            "total_mass_g": res["mass"]["total_g"],
            "printed_mass_g": res["mass"]["printed_g"],
            "com_xyz_mm": res["center_of_mass_mm"],
            "is_stable": res["stability"]["is_stable"],
            "grade": res["stability"]["grade"],
            "tipping_margin_mm": res["stability"]["tipping_margin_mm"],
            "min_tipping_angle_deg": res["stability"]["min_tipping_angle_deg"],
            "support_area_mm2": res["stability"]["support_polygon_area_mm2"],
            "directional_margins_mm": res["stability"]["directional_margins"],
        }
    return results


def main() -> None:
    coupon_m, coupon_exp = build_coupon_varABC()
    ramp_m = build_ramp_wedge_left()
    bridge_m = build_bridge_deck_span()
    keys_4x_m, single_key_m = build_dovetail_keys_4x()

    # Center each printable plate flat on Z=0 for Bambu Studio drop-in slicing
    coupon_p = _place_on_bed(coupon_m)
    ramp_p = _place_on_bed(ramp_m)
    bridge_p = _place_on_bed(bridge_m)
    keys_p = _place_on_bed(keys_4x_m)

    assembled_m, named_parts, collisions = build_assembled_preview(ramp_m, bridge_m, single_key_m)
    assembled_p = _place_on_bed(assembled_m)
    total_collision_mm3 = round(sum(collisions.values()), 4)

    plates = [
        ("008_ramp_coupon_varABC.stl", coupon_p, coupon_exp, "pla_white", False),
        ("008_ramp_wedge_left.stl", ramp_p, 1, "pla_orange", False),
        ("008_bridge_deck_span.stl", bridge_p, 1, "pla_white", False),
        ("008_dovetail_keys_4x.stl", keys_p, 4, "pla_orange", False),
        ("008_assembled_preview.stl", assembled_p, 6, "pla", True),
    ]

    plate_reports = []
    for fname, mesh_obj, exp_c, mat, is_asm in plates:
        out_path = OUT / fname
        mesh_obj.export(str(out_path))
        reloaded = trimesh.load_mesh(str(out_path), force="mesh")
        dfm = audit_p1s_dfm(
            reloaded,
            material=mat,
            walls=3,
            infill_pct=15.0,
            expected_components=exp_c,
            is_assembled_showcase=is_asm,
        )
        vol_cm3 = round(abs(float(reloaded.volume)) / 1000.0, 2) if reloaded.is_watertight else 0.0
        solid_pla_g = round(vol_cm3 * 1.24, 2)
        phys_unloaded = analyze_mesh_physics(reloaded, material=mat, walls=3, infill_pct=15.0, contact_tol_mm=1.0)
        plate_reports.append({
            "file": fname,
            "material": mat,
            "is_assembled_showcase": is_asm,
            "expected_components": exp_c,
            "actual_components": dfm["components"],
            "tris": int(len(reloaded.faces)),
            "bbox_mm": dfm["bbox_mm"],
            "max_dim_mm": round(max(dfm["bbox_mm"]), 2),
            "fits_p1s_safe_240": dfm["fits_p1s_safe_240"],
            "watertight": dfm["is_watertight"],
            "sealed_voids": dfm["sealed_negative_voids"],
            "floating_components": dfm["floating_components"],
            "bed_flat_mm2": dfm["bed_flat_mm2"],
            "min_component_bed_mm2": dfm["min_component_bed_mm2"],
            "oh45_pct": dfm["oh45_pct"],
            "oh60_pct": dfm["oh60_pct"],
            "solid_volume_cm3": vol_cm3,
            "solid_mass_g_pla_1_24": solid_pla_g,
            "printed_volume_cm3": dfm["mass_and_time"]["printed_volume_cm3"],
            "printed_mass_g": dfm["mass_and_time"]["printed_mass_g"],
            "est_print_hours_p1s": dfm["mass_and_time"]["est_print_hours_p1s"],
            "dfm_overall_pass": dfm["overall_pass"],
            "dfm_score_pct": dfm["dfm_score_pct"],
            "dfm_checks": dfm["checks"],
            "unloaded_stability": {
                "is_stable": phys_unloaded["stability"]["is_stable"],
                "grade": phys_unloaded["stability"]["grade"],
                "tipping_margin_mm": phys_unloaded["stability"]["tipping_margin_mm"],
                "min_tipping_angle_deg": phys_unloaded["stability"]["min_tipping_angle_deg"],
                "support_area_mm2": phys_unloaded["stability"]["support_polygon_area_mm2"],
            },
        })

    # Physics stability audits under 1/10 RC crawler loads (800 g corner / 1500 g axle)
    ramp_reloaded = trimesh.load_mesh(str(OUT / "008_ramp_wedge_left.stl"), force="mesh")
    bridge_reloaded = trimesh.load_mesh(str(OUT / "008_bridge_deck_span.stl"), force="mesh")
    asm_reloaded = trimesh.load_mesh(str(OUT / "008_assembled_preview.stl"), force="mesh")

    # Local coords of centered ramp_p: X in [-90, +90], crest at X=+77 (plateau +64..+90), slope mid X=0
    ramp_loads = audit_loaded_stability(ramp_reloaded, "ramp", "pla_orange", [
        {"name": "unloaded", "loads": []},
        {"name": "crawler_800g_mid_slope", "loads": [{"name": "1/10 RC wheel (800g)", "mass_g": 800.0, "pos_mm": [-13.0, 0.0, 32.0]}]},
        {"name": "crawler_800g_crest", "loads": [{"name": "1/10 RC wheel (800g)", "mass_g": 800.0, "pos_mm": [70.0, 0.0, DECK_Z + 12.0]}]},
        {"name": "crawler_1500g_axle_crest", "loads": [{"name": "1/10 RC axle (1500g)", "mass_g": 1500.0, "pos_mm": [64.0, 0.0, DECK_Z + 18.0]}]},
    ])
    bridge_loads = audit_loaded_stability(bridge_reloaded, "bridge", "pla_white", [
        {"name": "unloaded", "loads": []},
        {"name": "crawler_800g_corner_midspan", "loads": [{"name": "1/10 RC wheel (800g)", "mass_g": 800.0, "pos_mm": [-6.0, 0.0, DECK_Z + 12.0]}]},
        {"name": "crawler_1500g_axle_midspan", "loads": [{"name": "1/10 RC axle (1500g)", "mass_g": 1500.0, "pos_mm": [-6.0, 0.0, DECK_Z + 18.0]}]},
    ])
    asm_loads = audit_loaded_stability(asm_reloaded, "assembled", "pla", [
        {"name": "unloaded", "loads": []},
        {"name": "crawler_800g_wheel_seam", "loads": [{"name": "1/10 RC wheel (800g)", "mass_g": 800.0, "pos_mm": [4.0, 0.0, DECK_Z + 12.0]}]},
        {"name": "crawler_1500g_axle_bridge", "loads": [{"name": "1/10 RC axle (1500g)", "mass_g": 1500.0, "pos_mm": [84.0, 0.0, DECK_Z + 18.0]}]},
    ])

    summary = {
        "design_id": "008_rc_crawler_flex_ramp",
        "version": "v1.0",
        "printer": "Bambu Lab P1S (256x256x256 mm, 0.4 mm stainless nozzle)",
        "materials": ["PLA Orange", "PLA White"],
        "pla_density_g_cm3": 1.24,
        "collision_audit": {
            "total_collision_volume_mm3": total_collision_mm3,
            "zero_collision": total_collision_mm3 == 0.0,
            "pairwise_intersections_mm3": collisions,
        },
        "plates": plate_reports,
        "load_case_stability": {
            "008_ramp_wedge_left.stl": ramp_loads,
            "008_bridge_deck_span.stl": bridge_loads,
            "008_assembled_preview.stl": asm_loads,
        },
    }

    (OUT / "metrics.json").write_text(json.dumps(summary, indent=2))

    print("=== DONE! #008 1/10 RC CRAWLER FLEX RAMP & SUSPENSION BRIDGE (v1.0) ===")
    for p in plate_reports:
        print(
            f"  {p['file']:28s} | comp={p['actual_components']}/{p['expected_components']} "
            f"| bbox={p['bbox_mm']} | bed={p['bed_flat_mm2']:7.1f}mm² "
            f"| oh>45={p['oh45_pct']:4.2f}% | wt={p['watertight']} | voids={p['sealed_voids']} "
            f"| solid={p['solid_mass_g_pla_1_24']:6.1f}g | print={p['printed_mass_g']:5.1f}g "
            f"| DFM={p['dfm_score_pct']:5.1f}%"
        )
    print(f"  Collision volume (assembled): {total_collision_mm3:.4f} mm³ (pairs={collisions})")
    print("=== LOAD-CASE STABILITY (1/10 RC CRAWLER: 800g corner / 1500g axle) ===")
    for target, cases in summary["load_case_stability"].items():
        print(f"  [{target}]")
        for cname, cdata in cases.items():
            print(
                f"    {cname:28s} | stable={str(cdata['is_stable']):5s} | margin={cdata['tipping_margin_mm']:6.2f} mm "
                f"| tip_angle={cdata['min_tipping_angle_deg']:5.1f}° | total={cdata['total_mass_g']:6.1f} g | {cdata['grade']}"
            )


if __name__ == "__main__":
    main()
