#!/usr/bin/env python3
"""
_allosaurus_variant_core.py — Shared High-Tech Variant Engine for #011 Allosaurus fragilis
(Variants A, B, C — All SPEC v007 Compliant).

Upgrades #011 Allosaurus fragilis v2.0 with:
  1. Zero-Base-Box Articulated Pes (`build_no_base_articulated_foot_pair(species="allosaurus", variant=V)`)
     with high gothic-vault instep daylight (`ArchZ >= 4.9 mm`) and wide 3-toed tripod stability.
  2. Genuine, visible, watertight 3D sculptural & joint differences (A vs B vs C):
       - Variant A (`tendon_apex`): Sleek dorsal tendon flutes, sculpted paired brow crests,
         streamlined dorsal spine, Zero-Base Pes A (`ArchZ ~ 4.9 mm`).
       - Variant B (`intellisaurus_gimbal`): Precision nested gimbal collar rings on neck & tail,
         ribbed flank actuator pods on torso, beveled outer femoral actuator ribs,
         Zero-Base Wide Traction-Pad Pes B (`ArchZ ~ 4.9 mm`).
       - Variant C (`biomech_muscular`): Pronounced dorsal neural-spine ridge & haunch armor plates,
         tall crested cervical/caudal neural spines, muscular armored thighs, bold crested brow horns,
         Zero-Base Aggressive Talon Pes C (`ArchZ ~ 5.2 mm`).
  3. Distinct `apply_variant_kinematics` motion profiles (stride, lift, neck yaw/pitch, tail whip, jaw).
  4. Full SPEC v007 verification & Bambu Lab P1S product folder export (`outputs/bambu_products/<slug>/`).
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation
import trimesh

_THIS_DIR = Path(__file__).resolve().parent
_CAD_DIR = _THIS_DIR.parent
REPO = _CAD_DIR.parents[1]
_PROD_STUDIO = REPO / "product_studio"
for _p in (str(_CAD_DIR), str(_PROD_STUDIO)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import build_allosaurus_v1_0 as base
from build_trex_v7_2_bench_ready import b_diff, b_union, mk_box, mk_cyl, mk_strut, place_on_bed
from build_trex_v10_0_living_apex import _loft_closed_rings
from build_trex_v15_0_neck_swivel_muscle import _extrude_xz_polygon_checked
from high_tech_theropod_feet_and_joints import (
    apply_variant_kinematics,
    build_no_base_articulated_foot_pair,
    get_variant_spec,
    verify_no_base_foot,
)
from omni_articulation_and_postures import (
    POSTURE_MODES,
    compute_omni_leg_kinematics,
    compute_omni_posture_state,
)
from v9_sprint_eyelids_shocks_and_covers import (
    compute_full_extension_sprint_kinematics,
    compute_sprint_leg_kin_tuple,
)
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics


# ---------------------------------------------------------------------------
# 1. VARIANT METADATA REGISTRY
# ---------------------------------------------------------------------------
ALLOSAURUS_VARIANT_META: Dict[str, Dict[str, Any]] = {
    "A": {
        "variant": "A",
        "slug": "allosaurus_varA_jurassic_tendon",
        "variant_slug": "tendon_apex",
        "title": "#011A Allosaurus fragilis — Jurassic Tendon Apex",
        "short_label": "VAR A: JURASSIC TENDON APEX",
        "subtitle": "Sculpted Paired Brow Crests | 0..48 deg Hatchet Jaw | Zero-Base Pes A (ArchZ ~4.9mm)",
        "palette": {
            "skull": (96, 138, 152),
            "jaw": (78, 114, 128),
            "rib": (84, 122, 138),
            "neck": (88, 126, 142),
            "tail": (78, 116, 132),
            "femur": (86, 120, 136),
            "tibia": (94, 130, 146),
            "metatarsus": (88, 122, 138),
            "foot_hub": (64, 124, 136),
            "toe_rack": (46, 158, 150),
            "arm": (188, 144, 84),
        },
    },
    "B": {
        "variant": "B",
        "slug": "allosaurus_varB_intellisaurus_hatchet",
        "variant_slug": "intellisaurus_gimbal",
        "title": "#011B Allosaurus fragilis — Intellisaurus Hatchet Gimbal",
        "short_label": "VAR B: INTELLISAURUS HATCHET GIMBAL",
        "subtitle": "Nested Gimbal Collars | Ribbed Flank Actuator Pods | Zero-Base Traction Pes B (ArchZ ~4.9mm)",
        "palette": {
            "skull": (78, 132, 186),
            "jaw": (62, 108, 156),
            "rib": (68, 118, 168),
            "neck": (74, 124, 174),
            "tail": (66, 112, 162),
            "femur": (72, 116, 162),
            "tibia": (80, 124, 172),
            "metatarsus": (74, 118, 164),
            "foot_hub": (54, 116, 172),
            "toe_rack": (56, 176, 212),
            "arm": (214, 156, 68),
        },
    },
    "C": {
        "variant": "C",
        "slug": "allosaurus_varC_crested_biomech",
        "variant_slug": "biomech_muscular",
        "title": "#011C Allosaurus fragilis — Crested Biomech Apex",
        "short_label": "VAR C: CRESTED BIOMECH APEX",
        "subtitle": "Dorsal Neural-Spine Ridge | Muscular Thighs | Zero-Base Talon Pes C (ArchZ ~5.2mm)",
        "palette": {
            "skull": (104, 136, 98),
            "jaw": (86, 114, 82),
            "rib": (92, 124, 88),
            "neck": (96, 128, 92),
            "tail": (88, 118, 84),
            "femur": (94, 122, 88),
            "tibia": (102, 130, 96),
            "metatarsus": (96, 124, 90),
            "foot_hub": (84, 126, 82),
            "toe_rack": (146, 168, 76),
            "arm": (196, 132, 74),
        },
    },
}


def make_default_params(variant: str) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    p = apply_variant_kinematics(base.DEFAULT_ALLOSAURUS_V1_0_PARAMS, v)
    # Keep jaw_open_deg clamped within Allosaurus 0..48 deg envelope
    p["jaw_open_deg"] = min(base.JAW_MAX_OPEN_DEG_ALLO, float(p["jaw_open_deg"]))
    return p


# ---------------------------------------------------------------------------
# 2. VARIANT-SPECIFIC 3D SCULPTURAL & JOINT ENHANCERS (100% WATERTIGHT & DFM!)
# ---------------------------------------------------------------------------
def _enhance_skull_for_variant(skull: trimesh.Trimesh, variant: str) -> trimesh.Trimesh:
    """
    Adds genuine, visible, self-supporting (+X UP print orientation) 3D skull enhancements:
      - Var A: Sleek sculpted paired lacrimal brow-crest tendon ridges & crisp nasal bridge
      - Var B: Precision beveled temporal sensor-cheek bezel & crisp faceted lacrimal brow crests
      - Var C: Bold heavy crested apex lacrimal horns & raised nasal neural keel ridge
    All additions stay strictly outside the internal MG90S bay & clear of 0..48 deg moving jaw!
    """
    v = variant.upper()
    sc = base.SKULL_SCALE_ALLO
    adds: List[trimesh.Trimesh] = [skull]

    if v == "A":
        # Sleek aerodynamic paired brow-crest ridges sweeping cleanly forward along nasal bridge
        for s in (-1.0, 1.0):
            adds.append(mk_strut(
                (15.0 * sc, s * 13.8 * sc, 29.0 * sc),
                (38.0 * sc, s * 13.2 * sc, 42.8 * sc),
                r1=2.4 * sc, r2=1.4 * sc, sections=14,
            ))
            adds.append(mk_strut(
                (38.0 * sc, s * 13.2 * sc, 42.8 * sc),
                (62.0 * sc, s * 8.6 * sc, 25.0 * sc),
                r1=1.4 * sc, r2=1.1 * sc, sections=12,
            ))
    elif v == "B":
        # Intellisaurus precision beveled brow-crest cowls & cheek gimbal sensor ridges
        for s in (-1.0, 1.0):
            adds.append(mk_strut(
                (14.0 * sc, s * 14.5 * sc, 30.0 * sc),
                (36.0 * sc, s * 14.2 * sc, 43.2 * sc),
                r1=2.6 * sc, r2=1.8 * sc, sections=14,
            ))
            # Sculpted lateral temporal sensor-rail bezel (well above jaw hinge at Z=5*sc!)
            adds.append(mk_strut(
                (-12.0 * sc, s * 22.8 * sc, 16.5 * sc),
                (16.0 * sc, s * 20.5 * sc, 17.5 * sc),
                r1=2.0 * sc, r2=1.6 * sc, sections=12,
            ))
    elif v == "C":
        # Heavy crested apex carnosaur: taller bold lacrimal brow horns + dorsal nasal keel ridge!
        for s in (-1.0, 1.0):
            adds.append(mk_strut(
                (14.0 * sc, s * 14.8 * sc, 29.5 * sc),
                (36.5 * sc, s * 14.0 * sc, 46.5 * sc),
                r1=3.2 * sc, r2=1.8 * sc, sections=14,
            ))
            adds.append(mk_strut(
                (36.5 * sc, s * 14.0 * sc, 46.5 * sc),
                (56.0 * sc, s * 10.2 * sc, 28.0 * sc),
                r1=1.8 * sc, r2=1.3 * sc, sections=12,
            ))
        # Raised dorsal midline nasal crest ridge
        adds.append(mk_strut(
            (32.0 * sc, 0.0, 31.5 * sc),
            (74.0 * sc, 0.0, 24.5 * sc),
            r1=2.2 * sc, r2=1.4 * sc, sections=12,
        ))

    return b_union(adds)


def _enhance_torso_clamshell_for_variant(
    rib: trimesh.Trimesh,
    side: float,
    variant: str,
) -> trimesh.Trimesh:
    """
    Adds genuine, visible, watertight, self-supporting (+X UP print orientation) 3D torso features:
      - Var A: Sleek paired dorsal tendon flutes running smoothly along the upper dorsal back
      - Var B: Flared Intellisaurus ribbed flank actuator pods (+3.2 mm lateral flare, Z=25..36)
      - Var C: Pronounced tall dorsal neural-spine ridge (+5.2 mm along midline) + armored haunch rib plates
    All features stay strictly outside `|Y| > 27.0` or `Z > 32.0`, strictly behind `X <= 26.0`
    (clearing neck horn notch), and strictly ahead of `X >= -46.0` (preserving flat rear bed at X=-50!).
    """
    v = variant.upper()
    s = 1.0 if side >= 0 else -1.0
    adds: List[trimesh.Trimesh] = [rib]

    if v == "A":
        # Sleek sculpted dorsal tendon ridge & subtle shoulder fairing flute
        adds.append(mk_strut((-44.0, s * 11.5, 36.5), (20.0, s * 12.5, 41.2), r1=1.8, r2=1.6, sections=12))
        adds.append(mk_strut((-38.0, s * 19.5, 33.5), (16.0, s * 20.5, 37.5), r1=1.5, r2=1.3, sections=12))
    elif v == "B":
        # Intellisaurus-inspired flared lateral flank actuator pod with 4 precision cooling/actuator ribs!
        # Positioned strictly in X in [-28, +16], Z in [26, 36] -> clears hip crank, femur, shoulder & neck horn!
        pod_rings: List[np.ndarray] = []
        for x_p, y_fl, z_lo, z_hi in [
            (-30.0, 31.2, 26.5, 34.5),
            (-22.0, 35.6, 25.5, 36.5),
            (-4.0,  36.4, 25.5, 37.2),
            (10.0,  35.4, 26.0, 36.2),
            (18.0,  31.2, 27.0, 34.2),
        ]:
            pts = [
                [x_p, s * 28.0, z_lo],
                [x_p, s * (y_fl - 1.2), z_lo + 1.0],
                [x_p, s * y_fl, 0.5 * (z_lo + z_hi)],
                [x_p, s * (y_fl - 1.2), z_hi - 1.0],
                [x_p, s * 28.0, z_hi],
            ]
            if s < 0:
                pts = list(reversed(pts))
            pod_rings.append(np.asarray(pts, dtype=np.float64))
        adds.append(_loft_closed_rings(pod_rings))
        # 4 precision sculpted actuator ribs across the pod flank (45-deg self-supporting when printed +X UP!)
        for z_rib in (27.8, 30.2, 32.6, 35.0):
            adds.append(mk_strut((-24.0, s * 35.2, z_rib), (12.0, s * 35.0, z_rib), r1=1.25, r2=1.15, sections=10))
    elif v == "C":
        # Heavy Crested Biomech: Pronounced dorsal neural-spine ridge (+6.6 mm tall!) + armored haunch ribs!
        spine_rings: List[np.ndarray] = []
        for x_p, z_base, h_fin in [
            (-34.0, 39.2, 2.2),
            (-26.0, 42.2, 5.0),
            (-14.0, 45.2, 6.4),
            (-2.0,  46.5, 6.8),
            (12.0,  45.0, 5.8),
            (24.0,  41.2, 3.4),
            (31.0,  38.2, 1.2),
        ]:
            pts = [
                [x_p, s * 0.7,  z_base - 1.5],
                [x_p, s * 4.2,  z_base - 1.5],
                [x_p, s * 2.4,  z_base + h_fin * 0.55],
                [x_p, s * 0.7,  z_base + h_fin],
            ]
            if s < 0:
                pts = list(reversed(pts))
            spine_rings.append(np.asarray(pts, dtype=np.float64))
        adds.append(_loft_closed_rings(spine_rings))
        # Sculpted armored muscular haunch & shoulder ridge plates (strictly clear of chassis & tail_0!)
        adds.append(mk_strut((-34.0, s * 30.8, 33.0), (-14.0, s * 33.2, 35.0), r1=2.2, r2=2.6, sections=12))
        adds.append(mk_strut((-14.0, s * 33.2, 35.0), (14.0, s * 32.2, 36.8), r1=2.6, r2=2.0, sections=12))

    merged = b_union(adds)
    # Organic lower belly fairing skirt cleanly shrouding the dark-gray chassis rim in side profile
    # Strictly clears chassis_core (|Y|<=29.0), belly_tray (Z<=-28.0), hip_drive_coupler (teardrop R=11.5),
    # and femur_l (|Y|>=37.3), while boosting flat rear bed contact (X=-50.0) and keeping OH45 <= 10%.
    skirt_stations = [
        (-50.0, -21.5, -17.0, 14.0, 27.2, 29.0, 30.2, 32.0),
        (-36.0, -24.5, -19.0, 22.0, 27.2, 29.0, 31.0, 32.8),
        (-31.0, -26.0, -19.8, 26.5, 27.0, 29.2, 32.5, 34.4),
        (-8.0,  -26.6, -20.0, 26.5, 26.8, 29.2, 32.5, 34.6),
        (4.0,   -26.2, -19.5, 24.5, 26.5, 29.5, 32.5, 34.8),
        (11.5,  -24.8, -18.5, 10.5, 26.5, 29.6, 30.8, 33.8),
        (22.0,  -21.8, -15.5,  7.5, 26.5, 29.6, 30.6, 33.6),
        (34.0,  -15.0, -10.5, -5.5, 26.8, 29.6, 30.6, 33.4),
    ]
    skirt_rings: List[np.ndarray] = []
    for xp, zb, zt, zhi, yib, yob, yim, yom in skirt_stations:
        pts = [
            [xp, s * yib, zb],
            [xp, s * yob, zb],
            [xp, s * yom, zt],
            [xp, s * yom, zhi],
            [xp, s * yim, zhi],
            [xp, s * yim, zt],
        ]
        if s < 0:
            pts = list(reversed(pts))
        skirt_rings.append(np.asarray(pts, dtype=np.float64))
    merged = b_union([merged, _loft_closed_rings(skirt_rings)])

    # 45-deg self-supporting hip teardrop cutout pointing toward +X (print UP direction!)
    td_pts: List[List[float]] = []
    hx, hz, hr = base.HIP_SHAFT_X_ALLO, base.HIP_SHAFT_Z_ALLO, 10.0
    for k in range(25):
        ang = math.radians(45.0 + 270.0 * k / 24.0)
        td_pts.append([hx + hr * math.cos(ang), hz + hr * math.sin(ang)])
    td_pts.append([hx + hr * math.sqrt(2.0), hz])
    y_lo, y_hi = (22.0, 42.0) if s > 0 else (-42.0, -22.0)
    hip_td = _loft_closed_rings([
        np.array([[p[0], y_lo, p[1]] for p in td_pts], dtype=np.float64),
        np.array([[p[0], y_hi, p[1]] for p in td_pts], dtype=np.float64),
    ])

    # Re-apply midline, rear bed plane, chassis interior, hip teardrop, M3 bores, and tail clearance trims!
    trims = [
        hip_td,
        mk_box((160.0, 1.2, 140.0), center=(0.0, 0.0, 15.0)),
        mk_box((20.0, 100.0, 140.0), center=(-60.0, 0.0, 15.0)),
        mk_box((130.0, 53.6, 70.0), center=(0.0, 0.0, -6.0)),
        mk_cyl(16.0, 80.0, center=(base.TAIL_YAW_X_ALLO, 0.0, 12.0), axis="z", sections=32),
        mk_cyl(1.75, 24.0, center=(-32.0, s * 28.0, 22.0), axis="y", sections=12),
        mk_cyl(1.75, 24.0, center=(26.0, s * 28.0, 22.0), axis="y", sections=12),
    ]
    return b_diff(merged, trims)


def _enhance_neck_segment_for_variant(
    nseg: trimesh.Trimesh,
    idx: int,
    n_segs: int,
    variant: str,
) -> trimesh.Trimesh:
    """
    Adds variant-specific joint/crest styling to each neck segment:
      - Var A: Sleek concealed tendon ridge (clean baseline)
      - Var B: Precision exposed nested gimbal collar rim around outer neck profile
      - Var C: Pronounced tall dorsal cervical neural-spine crest (+3.4 mm)
    """
    v = variant.upper()
    if v == "A":
        return nseg

    f = idx / max(1, n_segs - 1)
    ry = 20.6 - f * 5.0
    rz = 25.4 - f * 5.8
    pad_z_bot = -rz + 2.0
    adds: List[trimesh.Trimesh] = [nseg]

    if v == "B":
        # Precision beveled gimbal collar ring around neck mid-plane (X in [-1.8, +1.8], flat on bed!)
        # Stays well inside [-2.0, +2.0] in X so adjacent segments NEVER collide during +-22 yaw / +-15 pitch!
        pad_hy = max(9.6, ry * 0.60)
        z_mid = min(1.5, pad_z_bot + (ry - pad_hy) * math.tan(math.radians(50.0)))
        ry_g = ry + 1.5
        rz_g = rz + 1.2
        pts_yz: List[Tuple[float, float]] = [(-pad_hy, pad_z_bot), (pad_hy, pad_z_bot), (ry_g, z_mid)]
        for k in range(1, 16):
            ang = math.radians(180.0 * k / 16)
            pts_yz.append((ry_g * math.cos(ang), z_mid + (rz_g - z_mid) * math.sin(ang)))
        pts_yz.append((-ry_g, z_mid))
        collar_outer = base._extrude_yz_polygon_along_x(pts_yz, 0.0, 3.4)
        # Hollow out interior so we don't block the wire bore or inner ring cavity
        in_ry, in_rz = ry - 2.0, rz - 2.0
        inner_pts: List[Tuple[float, float]] = [(-in_ry * 0.6, pad_z_bot + 2.0), (in_ry * 0.6, pad_z_bot + 2.0), (in_ry, z_mid)]
        for k in range(1, 12):
            ang = math.radians(180.0 * k / 12)
            inner_pts.append((in_ry * math.cos(ang), z_mid + (in_rz - z_mid) * math.sin(ang)))
        inner_pts.append((-in_ry, z_mid))
        collar_ring = b_diff(collar_outer, [base._extrude_yz_polygon_along_x(inner_pts, 0.0, 8.0)])
        adds.append(collar_ring)
    elif v == "C":
        # Tall sculpted dorsal cervical neural-spine fin (+3.4 mm taller!)
        fin_h = 3.8 - f * 0.8
        adds.append(mk_strut((-3.2, 0.0, rz + 1.0), (3.0, 0.0, rz + 1.0 + fin_h), r1=2.4 - f * 0.3, r2=1.6 - f * 0.2, sections=10))
        adds.append(mk_strut((3.0, 0.0, rz + 1.0 + fin_h), (4.0, 0.0, rz - 0.5), r1=1.6 - f * 0.2, r2=1.2, sections=10))

    merged = b_union(adds)
    # Keep flat bed plane crisp at pad_z_bot
    return b_diff(merged, [mk_box((40.0, 70.0, 14.0), center=(0.0, 0.0, pad_z_bot - 7.0))])


def _enhance_tail_segment_for_variant(
    tseg: trimesh.Trimesh,
    idx: int,
    n_segs: int,
    variant: str,
) -> trimesh.Trimesh:
    """
    Adds variant-specific tail detailing while keeping 0.000000 mm^3 collision & <= 12% OH45:
      - Var A: Sleek streamlined Jurassic overlapping scale tail (clean baseline)
      - Var B: Precision exposed gimbal collar ribs on lateral/dorsal mid-band of tail_0..8
      - Var C: Tall crested dorsal caudal neural-spine blades (+3.2 mm) along tail_0..8!
    """
    v = variant.upper()
    if v == "A" or idx >= n_segs - 1:
        return tseg

    f = idx / max(1, n_segs - 1)
    seg_len = 16.4 - f * 3.8
    w_y = 24.8 * ((1.0 - f) ** 1.18) + 8.6
    h_z = 42.0 * ((1.0 - f) ** 1.46) + 12.0
    ry, rz = 0.5 * w_y, 0.5 * h_z
    bed_y = 0.74 * ry
    adds: List[trimesh.Trimesh] = [tseg]

    if v == "B":
        # Precision beveled gimbal rib band around mid-segment (-Y side & dorsal, flush with +Y bed!)
        rib = mk_box(
            (3.2, w_y * 0.92, h_z * 0.92),
            center=(0.0, -0.06 * ry, 0.0),
        )
        # Keep +Y side strictly <= bed_y so flat bed adhesion is untouched!
        rib = b_diff(rib, [mk_box((12.0, 20.0, 60.0), center=(0.0, bed_y + 10.0, 0.0))])
        adds.append(rib)
    elif v == "C":
        # Pronounced dorsal caudal neural-spine blade rising along tail crest!
        blade_h = max(2.4, 4.4 * (1.0 - f * 0.55))
        blade = mk_box(
            (seg_len * 0.76, max(2.4, w_y * 0.16), blade_h),
            center=(-0.8, 0.0, rz + 0.5 * blade_h + 0.8),
            rot_euler=(0.0, -10.0, 0.0),
        )
        adds.append(blade)

    return b_union(adds)


def _enhance_femur_for_variant(
    femur: trimesh.Trimesh,
    side: float,
    leg_scale: float,
    variant: str,
) -> trimesh.Trimesh:
    """
    Adds variant-specific outer femoral detailing strictly within `|Y| <= 48.6 mm`
    (clearing `upper_para_link` at `|Y| = 49.3 mm`, `hip_bearing_cap`, and `knee_bellcrank`!):
      - Var A: Sleek aerodynamic tendon thigh (clean baseline)
      - Var B: Exposed Intellisaurus actuator rib bars along outer thigh flank
      - Var C: Heavy muscular quadriceps/hamstring ridge swelling on upper thigh
    """
    v = variant.upper()
    if v == "A":
        return femur

    s = 1.0 if side >= 0 else -1.0
    kx, kz = base.FEMUR_VEC_ALLO[0] * leg_scale, base.FEMUR_VEC_ALLO[1] * leg_scale
    L = math.hypot(kx, kz)
    ux, uz = kx / L, kz / L
    nx, nz = -uz, ux

    def _pt(sf: float, nf: float) -> Tuple[float, float]:
        return (ux * (sf * L) + nx * nf, uz * (sf * L) + nz * nf)

    adds: List[trimesh.Trimesh] = [femur]
    if v == "B":
        # 2 precision actuator rib struts on upper-mid outer cowl (strictly clear of hip & knee!)
        p0, p1 = _pt(0.24, 11.5), _pt(0.54, 10.5)
        p2, p3 = _pt(0.26, -10.5), _pt(0.52, -9.0)
        adds.append(mk_strut((p0[0], s * 46.8, p0[1]), (p1[0], s * 46.8, p1[1]), r1=1.7, r2=1.5, sections=10))
        adds.append(mk_strut((p2[0], s * 46.8, p2[1]), (p3[0], s * 46.8, p3[1]), r1=1.7, r2=1.5, sections=10))
    elif v == "C":
        # Bold muscular quadriceps & hamstring bulge ridges on upper thigh
        p0, p1 = _pt(0.16, 13.0), _pt(0.58, 11.0)
        p2, p3 = _pt(0.18, -11.5), _pt(0.54, -9.5)
        adds.append(mk_strut((p0[0], s * 46.2, p0[1]), (p1[0], s * 46.0, p1[1]), r1=2.4, r2=2.0, sections=12))
        adds.append(mk_strut((p2[0], s * 46.2, p2[1]), (p3[0], s * 46.0, p3[1]), r1=2.2, r2=1.8, sections=12))

    merged = b_union(adds)
    # Re-apply outer Y cap at |Y| = 48.8 and hip/knee bearing clearance cuts to guarantee 0.000000 mm^3 collision!
    cutters = [
        mk_box((160.0, 20.0, 160.0), center=(0.0, s * (48.8 + 10.0), -20.0)),
        mk_cyl(10.6, 18.0, center=(0.0, s * 53.8, 0.0), axis="y", sections=24),
        mk_cyl(31.5, 18.0, center=(kx - 6.0, s * 53.8, kz + 4.0), axis="y", sections=28),
    ]
    return b_diff(merged, cutters)


# ---------------------------------------------------------------------------
# 3. RAW PART BUILDER (`build_variant_raw_parts`)
# ---------------------------------------------------------------------------
def build_variant_raw_parts(variant: str, p: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    params = {**make_default_params(v), **(p or {})}
    ls = float(params["leg_scale"])
    rib_n = max(6, min(10, int(params["rib_count"])))
    tail_n = max(6, min(12, int(params["tail_segments"])))
    neck_n = max(3, min(5, int(params.get("neck_segments", 4))))

    # Build base Allosaurus v2.0 parts
    raw = base._build_allosaurus_v1_0_raw_parts(params)

    # 1. REPLACE OLD FLAT-BASE FEET WITH ZERO-BASE-BOX ARTICULATED PES (A / B / C)!
    foot_l = build_no_base_articulated_foot_pair(species="allosaurus", variant=v, side=1.0, leg_scale=ls)
    foot_r = build_no_base_articulated_foot_pair(species="allosaurus", variant=v, side=-1.0, leg_scale=ls)
    raw["foot_hub_l"] = foot_l["foot_hub"]
    raw["foot_hub_r"] = foot_r["foot_hub"]
    raw["toe_rack_l"] = foot_l["toe_rack"]
    raw["toe_rack_r"] = foot_r["toe_rack"]

    # 2. APPLY GENUINE 3D SCULPTURAL & JOINT DIFFERENCES (A vs B vs C)!
    raw["skull"] = _enhance_skull_for_variant(raw["skull"], v)
    raw["rib_l"] = _enhance_torso_clamshell_for_variant(raw["rib_l"], 1.0, v)
    raw["rib_r"] = _enhance_torso_clamshell_for_variant(raw["rib_r"], -1.0, v)
    raw["neck_segs"] = [_enhance_neck_segment_for_variant(ns, i, neck_n, v) for i, ns in enumerate(raw["neck_segs"])]
    raw["tail_segs"] = [_enhance_tail_segment_for_variant(ts, i, tail_n, v) for i, ts in enumerate(raw["tail_segs"])]
    raw["femur_l"] = _enhance_femur_for_variant(raw["femur_l"], 1.0, ls, v)
    raw["femur_r"] = _enhance_femur_for_variant(raw["femur_r"], -1.0, ls, v)
    return raw


# ---------------------------------------------------------------------------
# 4. VARIANT-AWARE KINEMATIC POSING (`build_variant_posed_parts`, `build_variant_servo_test`)
# ---------------------------------------------------------------------------
def build_variant_posed_parts(
    variant: str,
    params: Optional[Dict[str, Any]] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    v = str(variant).strip().upper()
    vspec = get_variant_spec(v)
    kin = vspec["movement_kinematics"]

    p = {**make_default_params(v), **(params or {})}
    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.56 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.56
    ph01 = float(p["gait_phase"]) % 1.0

    raw = raw_cache if raw_cache is not None else build_variant_raw_parts(v, p)
    eye_blink_override = p.get("eye_blink_01", None)
    joint_covers = bool(p.get("joint_covers", True))

    if gait_mode == "sprint":
        sp_st = compute_full_extension_sprint_kinematics(ph01, "allosaurus", variant=v)
        hip_z = 128.0 * ls
        body_bob_z = float(sp_st["body_heave_mm"])
        body_pitch_deg = float(sp_st["body_pitch_deg"])
        body_roll_deg = float(sp_st["body_roll_deg"])
        neck_yaw_deg = float(sp_st["neck_yaw_deg"]) if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(sp_st["neck_pitch_deg"]) if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(sp_st["tail_yaw_deg"]) if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(sp_st["tail_pitch_deg"]) if p.get("tail_pitch_deg", None) is None else float(p["tail_pitch_deg"])
        jaw_deg = max(0.0, min(base.JAW_MAX_OPEN_DEG_ALLO, float(sp_st["jaw_deg"])))
        if p.get("jaw_deg", None) is not None:
            jaw_deg = max(0.0, min(base.JAW_MAX_OPEN_DEG_ALLO, float(p["jaw_deg"])))
        eye_blink = float(sp_st["eye_blink_01"]) if eye_blink_override is None else float(eye_blink_override)

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([base.HIP_SHAFT_X_ALLO, 0.0, base.HIP_SHAFT_Z_ALLO], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [base.HIP_SHAFT_X_ALLO - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        leg_kin = {
            "l": compute_sprint_leg_kin_tuple(sp_st, "l"),
            "r": compute_sprint_leg_kin_tuple(sp_st, "r"),
        }
        arm_pitches = {
            "l": round(4.0 - 10.0 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
            "r": round(4.0 + 10.0 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        }
        return base._pose_allosaurus_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode="sprint",
            neck_pitch_deg=neck_pitch_deg, tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=float(sp_st["l_hip_splay_deg"]),
            r_hip_splay_deg=float(sp_st["r_hip_splay_deg"]),
            eye_blink_01=eye_blink,
            joint_covers=joint_covers,
            shock_compression_mm=float(sp_st["shock_compression_mm"]),
            sprint_pushoff_ext_deg=float(sp_st["sprint_pushoff_ext_deg"]),
        )

    if gait_mode in POSTURE_MODES:
        pst = compute_omni_posture_state(gait_mode, ph01, species="allosaurus", variant=v)
        hip_z = 137.0 * ls
        body_bob_z = float(pst["body_heave_mm"])
        body_pitch_deg = float(pst["body_pitch_deg"])
        body_roll_deg = float(pst["body_roll_deg"])
        neck_yaw_deg = float(pst["neck_yaw_deg"]) if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(pst["neck_pitch_deg"]) if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(pst["tail_yaw_deg"]) if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(pst["tail_pitch_deg"]) if p.get("tail_pitch_deg", None) is None else float(p["tail_pitch_deg"])
        l_splay = float(pst["l_hip_splay_deg"])
        r_splay = float(pst["r_hip_splay_deg"])
        jaw_deg = max(0.0, min(base.JAW_MAX_OPEN_DEG_ALLO, float(pst["jaw_deg"])))
        if p.get("jaw_deg", None) is not None:
            jaw_deg = max(0.0, min(base.JAW_MAX_OPEN_DEG_ALLO, float(p["jaw_deg"])))

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([base.HIP_SHAFT_X_ALLO, 0.0, base.HIP_SHAFT_Z_ALLO], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [base.HIP_SHAFT_X_ALLO - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        def _omni_leg(ha: float, kr: float) -> Tuple[float, float, float, float, float, bool, float]:
            return compute_omni_leg_kinematics(ha, kr, gait_mode)

        leg_kin = {
            "l": _omni_leg(float(pst["l_hip_deg"]), float(pst["l_knee_extra_deg"])),
            "r": _omni_leg(float(pst["r_hip_deg"]), float(pst["r_knee_extra_deg"])),
        }
        arm_pitches = {"l": 6.0 if gait_mode in ("lie_down", "curl_ball") else 2.0, "r": 6.0 if gait_mode in ("lie_down", "curl_ball") else 2.0}
        return base._pose_allosaurus_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
            neck_pitch_deg=neck_pitch_deg, tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=l_splay, r_hip_splay_deg=r_splay, posture_state=pst,
            eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
            joint_covers=joint_covers,
        )

    # Apply distinct variant movement kinematics (clamped safely inside mechanical stop envelopes!)
    ny_mult = float(kin["neck_yaw_amp_mult"])
    np_mult = float(kin["neck_pitch_amp_mult"])
    tw_mult = float(kin["tail_whip_amp_mult"])
    lift_mult = float(kin["swing_lift_mult"])
    stride_mult = float(kin["stride_amp_mult"])
    stab = float(kin["head_horizon_stabilization"])

    if is_run:
        hip_z = 128.0 * ls
        base_pitch_deg = 0.4
        body_pitch_deg = base_pitch_deg + 1.5 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -2.8 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        th_sw = 2.0 * math.pi * (ph01 - (0.295 if v == "C" else 0.280))
        sway = -math.cos(th_sw) + 0.28 * math.cos(3.0 * th_sw)
        body_roll_deg = (15.8 if v == "C" else (16.5 if v == "B" else 17.5)) * sway
        gait_neck_yaw = min(21.0, base.NECK_YAW_RUN_AMP_DEG * ny_mult) * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = min(13.0, base.NECK_PITCH_RUN_AMP_DEG * np_mult) * math.sin(4.0 * math.pi * ph01 - 0.30) - 0.4 * stab * body_pitch_deg
        gait_tail_yaw = -min(19.5, 15.0 * tw_mult) * math.sin(2.0 * math.pi * ph01 + 0.10)
    else:
        hip_z = 137.0 * ls
        base_pitch_deg = -0.8
        body_pitch_deg = base_pitch_deg + 1.3 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -2.4 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        th_sw = 2.0 * math.pi * (ph01 - 0.325)
        sway = -math.cos(th_sw) + 0.22 * math.cos(3.0 * th_sw)
        body_roll_deg = (12.2 if v == "B" else 13.0) * sway
        gait_neck_yaw = min(20.0, base.NECK_YAW_WALK_AMP_DEG * ny_mult) * math.sin(2.0 * math.pi * ph01 + 0.10)
        gait_neck_pitch = min(12.0, base.NECK_PITCH_WALK_AMP_DEG * np_mult) * math.sin(4.0 * math.pi * ph01 - 0.30) - 0.4 * stab * body_pitch_deg
        gait_tail_yaw = -min(19.0, 14.0 * tw_mult) * math.sin(2.0 * math.pi * ph01 + 0.10)

    neck_yaw_deg = gait_neck_yaw if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
    neck_pitch_deg = gait_neck_pitch if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
    tail_yaw_deg = gait_tail_yaw if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])

    R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    hip_local = np.array([base.HIP_SHAFT_X_ALLO, 0.0, base.HIP_SHAFT_Z_ALLO], dtype=np.float64)
    hip_rot = R_body @ hip_local
    body_T = np.eye(4)
    body_T[:3, :3] = R_body
    body_T[:3, 3] = [base.HIP_SHAFT_X_ALLO - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

    # Variant-tuned leg kinematics (gentle stride & high-lift scaling inside collision-free range!)
    stride_eff = 1.0 + 0.35 * (stride_mult - 1.0)
    lift_eff = 1.0 + 0.35 * (lift_mult - 1.0)

    def _variant_leg(u_ph: float, side_s: float) -> Tuple[float, float, float, float, float, bool, float]:
        ha, kr, ma, fp, tc, is_st, sw = base.compute_allosaurus_leg_angles(
            u_ph, body_T[:3, :3], body_roll_deg, body_pitch_deg, side_s, body_bob_z, duty, ls, gait_mode, hip_z
        )
        # Apply subtle variant stride/lift differentiation without breaking knee/ankle clearance
        if not is_st and sw > 0.0:
            kr = min(56.0, kr + 2.5 * (lift_eff - 1.0) * math.sin(math.pi * sw))
        ha = max(-38.0, min(38.0, ha * stride_eff))
        ta = ha + kr
        ma = -0.58 * ta
        return ha, kr, ma, fp, tc, is_st, sw

    leg_kin = {
        "l": _variant_leg(ph01 + 0.0, 1.0),
        "r": _variant_leg(ph01 + 0.5, -1.0),
    }

    arm_amp = (10.0 if is_run else 7.5) * stride_eff
    arm_base = 4.0 if is_run else 1.5
    arm_pitches = {
        "l": round(arm_base - arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        "r": round(arm_base + arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
    }

    jaw_roar = float(kin["jaw_roar_amp_deg"])
    if p.get("jaw_deg", None) is not None:
        jaw_deg = max(0.0, min(base.JAW_MAX_OPEN_DEG_ALLO, float(p["jaw_deg"])))
    elif params is not None and "jaw_open_deg" in params:
        jaw_deg = max(0.0, min(base.JAW_MAX_OPEN_DEG_ALLO, float(params["jaw_open_deg"])))
    else:
        jaw_deg = min(base.JAW_MAX_OPEN_DEG_ALLO, 10.0 + 0.45 * jaw_roar * (0.5 + 0.5 * math.sin(2.0 * math.pi * ph01)))

    return base._pose_allosaurus_from_state(
        raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
        neck_pitch_deg=neck_pitch_deg,
        eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
        joint_covers=joint_covers,
    )


def build_variant_servo_test(
    variant: str,
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    jaw_deg: float = 24.0,
    tail_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    eye_blink_01: float = 0.0,
    joint_covers: bool = True,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **_extra: Any,
) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    l_hip = max(-35.0, min(35.0, float(l_hip_deg)))
    r_hip = max(-35.0, min(35.0, float(r_hip_deg)))
    n_yaw = max(-22.0, min(22.0, float(neck_yaw_deg)))
    n_pitch = max(-15.0, min(15.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(base.JAW_MAX_OPEN_DEG_ALLO, float(jaw_deg)))
    t_yaw = max(-20.0, min(20.0, float(tail_yaw_deg)))
    t_pitch = max(-35.0, min(35.0, float(tail_pitch_deg)))
    h_splay = max(0.0, min(20.0, float(hip_splay_deg)))

    p = make_default_params(v)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else build_variant_raw_parts(v, p)
    hip_z = 132.0 * float(p["leg_scale"])

    body_T = np.eye(4)
    body_T[:3, 3] = [0.0, 0.0, hip_z]

    def _bench_leg(hip_deg: float) -> Tuple[float, float, float, float, float, bool, float]:
        knee_rel = -0.82 * hip_deg
        meta_ang = 0.28 * hip_deg
        if hip_deg < -4.0:
            tr = min(1.0, (-hip_deg - 4.0) / 26.0)
            f_pitch, t_curl = 45.0 * (tr ** 1.15), 42.0 * tr
        elif hip_deg > 8.0:
            tf = min(1.0, (hip_deg - 8.0) / 24.0)
            f_pitch, t_curl = -10.0 * tf, -42.0 * tf
        else:
            f_pitch, t_curl = 0.0, 0.0
        return (hip_deg, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)

    leg_kin = {"l": _bench_leg(l_hip), "r": _bench_leg(r_hip)}
    posed, meta = base._pose_allosaurus_from_state(
        raw, p, body_T, 0.0, 0.0, 0.0, hip_z,
        n_yaw, j_deg, t_yaw, leg_kin, {"l": 2.0, "r": 2.0}, gait_mode="bench_test",
        neck_pitch_deg=n_pitch, tail_pitch_deg=t_pitch,
        l_hip_splay_deg=h_splay, r_hip_splay_deg=h_splay,
        eye_blink_01=max(0.0, min(1.0, float(eye_blink_01))),
        joint_covers=bool(joint_covers),
    )

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(scale - 1.0) > 1e-4:
        full.apply_scale(scale)
    bed_shift_mm = [base.REF_SHIFT_X_ALLO * scale, base.REF_SHIFT_Y_ALLO * scale, -float(full.bounds[0][2])]
    full.apply_translation(bed_shift_mm)

    return {
        "mesh": full,
        "posed": posed,
        "bed_shift_mm": [round(float(val), 4) for val in bed_shift_mm],
        "servo_angles_deg": {
            "l_hip_deg": l_hip,
            "r_hip_deg": r_hip,
            "neck_yaw_deg": n_yaw,
            "neck_pitch_deg": n_pitch,
            "l_neck_servo_deg": meta["l_neck_servo_deg"],
            "r_neck_servo_deg": meta["r_neck_servo_deg"],
            "jaw_deg": j_deg,
            "tail_yaw_deg": t_yaw,
            "tail_pitch_deg": t_pitch,
            "hip_splay_deg": h_splay,
        },
        "skull_world_yaw_deg": round(meta["skull_world_yaw_deg"], 2),
        "skull_world_pitch_deg": round(meta["skull_world_pitch_deg"], 2),
        "foot_pitches_deg": meta["foot_pitches_deg"],
        "toe_curls_deg": meta["toe_curls_deg"],
        "max_slot_radial_err_mm": meta["max_slot_radial_err_mm"],
        "max_linkage_closure_err_mm": meta["max_linkage_closure_err_mm"],
        "max_neck_pushrod_closure_err_mm": meta["max_neck_pushrod_closure_err_mm"],
        "l_horn_solved_deg": meta["l_horn_solved_deg"],
        "r_horn_solved_deg": meta["r_horn_solved_deg"],
        "telemetry": meta["telemetry"],
        "hardware_masses": base.get_rc_hardware_masses_allosaurus_v1_0(
            meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale,
            neck_pushrod_endpoints=meta["neck_pushrod_endpoints"],
        ),
    }


# ---------------------------------------------------------------------------
# 5. 4-PANEL PREVIEW RENDERER (SIDE + 3/4 + HEAD/TORSO + ZERO-BASE FOOT CLOSEUP!)
# ---------------------------------------------------------------------------
def render_variant_preview_png(
    variant: str,
    posed_swing: Dict[str, trimesh.Trimesh],
    shift_swing: List[float],
    posed_swivel: Dict[str, trimesh.Trimesh],
    shift_swivel: List[float],
    raw_foot_hub: trimesh.Trimesh,
    raw_toe_rack: trimesh.Trimesh,
    arch_min_z_mm: float,
    bbox_mm: List[float],
    out_path: Path,
) -> None:
    v = str(variant).strip().upper()
    vmeta = ALLOSAURUS_VARIANT_META[v]
    pal = vmeta["palette"]

    color_map = {
        "upper_pushrod": (249, 115, 22),
        "hip_crank": (234, 88, 12),
        "knee_bellcrank": (112, 138, 152),
        "upper_para_link": (217, 170, 56),
        "lower_para_link": (200, 152, 42),
        "heel_bellcrank": (180, 92, 68),
        "hip_drive_coupler": (245, 158, 11),
        "hip_bearing_cap": (148, 163, 184),
        "chassis_core": (52, 66, 78),
        "neck_pushrod": (56, 189, 248),
        "neck_swivel_yoke": (76, 108, 120),
        "neck_thrust_strap": (112, 132, 142),
        "belly_tray": (82, 114, 122),
        **pal,
    }

    def _pcol(name: str) -> Tuple[int, int, int]:
        for k, rgb in color_map.items():
            if name.startswith(k):
                return rgb
        return (96, 124, 138)

    def _panel(
        posed_dict: Dict[str, trimesh.Trimesh],
        shift_vec: List[float],
        w: int,
        h: int,
        title: str,
        sub_label: str,
        rot_cam: Optional[np.ndarray] = None,
        draw_ground: bool = True,
    ) -> Image.Image:
        shift = np.asarray(shift_vec, dtype=np.float64)
        R = np.eye(3) if rot_cam is None else rot_cam
        ld = np.array([0.38, 0.80, 0.46], dtype=np.float64)
        ld /= np.linalg.norm(ld)

        all_v = np.vstack([
            np.einsum("ij,kj->ik", np.asarray(m.vertices, dtype=np.float64) + shift, R)
            for m in posed_dict.values()
        ])
        x0, x1 = float(all_v[:, 0].min()) - 6.0, float(all_v[:, 0].max()) + 6.0
        z0 = -4.0 if (draw_ground and rot_cam is None) else float(all_v[:, 2].min()) - 6.0
        z1 = float(all_v[:, 2].max()) + 8.0

        img = Image.new("RGB", (w, h), (15, 23, 42))
        draw = ImageDraw.Draw(img)
        scale = min((w - 36) / max(1e-3, x1 - x0), (h - 80) / max(1e-3, z1 - z0))
        ox = 18.0 + 0.5 * ((w - 36) - (x1 - x0) * scale) - x0 * scale
        oy = h - 26.0 + z0 * scale

        if draw_ground and rot_cam is None:
            gz = int(round(oy))
            if 40 < gz < h - 5:
                draw.line([(12, gz), (w - 12, gz)], fill=(51, 65, 85), width=2)

        tris = []
        for pname, m in posed_dict.items():
            verts = np.einsum("ij,kj->ik", np.asarray(m.vertices, dtype=np.float64) + shift, R)
            faces = np.asarray(m.faces, dtype=np.int32)
            norms = np.einsum("ij,kj->ik", np.asarray(m.face_normals, dtype=np.float64), R)
            mask = np.isfinite(norms).all(axis=1) & (norms[:, 1] > -0.10)
            if not np.any(mask):
                continue
            fs, ns = faces[mask], np.clip(norms[mask], -1.0, 1.0)
            v0, v1, v2 = verts[fs[:, 0]], verts[fs[:, 1]], verts[fs[:, 2]]
            depth = (v0[:, 1] + v1[:, 1] + v2[:, 1]) / 3.0
            base_rgb = np.array(_pcol(pname), dtype=np.float64)
            shade = 0.30 + 0.70 * np.clip(np.einsum("ij,j->i", ns, ld), 0.0, 1.0)
            px0, py0 = ox + v0[:, 0] * scale, oy - v0[:, 2] * scale
            px1, py1 = ox + v1[:, 0] * scale, oy - v1[:, 2] * scale
            px2, py2 = ox + v2[:, 0] * scale, oy - v2[:, 2] * scale
            in_v = (
                (np.maximum.reduce([px0, px1, px2]) >= 0) & (np.minimum.reduce([px0, px1, px2]) <= w)
                & (np.maximum.reduce([py0, py1, py2]) >= 0) & (np.minimum.reduce([py0, py1, py2]) <= h)
            )
            for idx in np.where(in_v)[0]:
                rgb = tuple(int(np.clip(c, 0, 255)) for c in (base_rgb * shade[idx]))
                tris.append((float(depth[idx]), ((px0[idx], py0[idx]), (px1[idx], py1[idx]), (px2[idx], py2[idx])), rgb))
        tris.sort(key=lambda t: t[0])
        for _, poly, rgb in tris:
            draw.polygon(poly, fill=rgb)

        draw.rectangle([(0, 0), (w, 46)], fill=(15, 23, 42))
        draw.text((14, 10), title, fill=(248, 250, 252))
        draw.text((14, 27), sub_label, fill=(148, 163, 184))
        return img

    p1 = _panel(
        posed_swing, shift_swing, 700, 760,
        f"1. {vmeta['short_label']} ({bbox_mm[0]:.0f}x{bbox_mm[1]:.0f}x{bbox_mm[2]:.0f} mm)",
        vmeta["subtitle"],
        rot_cam=None, draw_ground=True,
    )
    R_top34 = Rotation.from_euler("xz", [38.0, -24.0], degrees=True).as_matrix()
    p2 = _panel(
        posed_swivel, shift_swivel, 700, 760,
        "2. 3/4 VIEW: 48 DEG HATCHET JAW + BILATERAL 2-AXIS NECK + TAIL SWAY",
        "SPEC v007 | Zero-Base Articulated Pes | 6 Real Micro Servos (2xMG92B + 4xMG90S)",
        rot_cam=R_top34, draw_ground=False,
    )
    R_head34 = Rotation.from_euler("xz", [24.0, -18.0], degrees=True).as_matrix()
    head_parts = {
        k: posed_swivel[k]
        for k in (
            "skull", "jaw", "neck_0", "neck_1", "neck_2", "neck_3",
            "neck_swivel_yoke", "neck_thrust_strap", "neck_pushrod_l", "neck_pushrod_r",
            "arm_l", "arm_r", "rib_l", "rib_r", "chassis_core",
        )
        if k in posed_swivel
    }
    p3 = _panel(
        head_parts, shift_swivel, 600, 380,
        f"3. VARIANT {v} SCULPT CLOSE-UP: SKULL, NECK & TORSO ARCHITECTURE",
        "Paired Lacrimal Brow Horns | 3-Fingered Arms | Variant Joint & Flank Sculpt",
        rot_cam=R_head34, draw_ground=False,
    )

    # Panel 4: Dedicated Close-Up of the ZERO-BASE-BOX ARTICULATED FOOT (Side Arch + 3/4 Tripod!)
    fh_side = raw_foot_hub.copy()
    tr_side = raw_toe_rack.copy()
    z0_f = min(float(fh_side.bounds[0][2]), float(tr_side.bounds[0][2]))
    fh_side.apply_translation([0.0, 0.0, -z0_f])
    tr_side.apply_translation([0.0, 0.0, -z0_f])
    p4 = _panel(
        {"foot_hub_l": fh_side, "toe_rack_l": tr_side},
        [0.0, 0.0, 0.0], 600, 380,
        f"4. ZERO-BASE-BOX ARTICULATED PES {v} CLOSE-UP (ArchZ = {arch_min_z_mm:.1f} mm)",
        "ZERO Flat Base Slab | Gothic-Vault Instep Daylight | Wide 3-Toed Tripod",
        rot_cam=None, draw_ground=True,
    )

    canvas = Image.new("RGB", (2000, 760), (15, 23, 42))
    canvas.paste(p1, (0, 0))
    canvas.paste(p2, (700, 0))
    canvas.paste(p3, (1400, 0))
    canvas.paste(p4, (1400, 380))
    draw = ImageDraw.Draw(canvas)
    draw.line([(700, 0), (700, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 0), (1400, 760)], fill=(51, 65, 85), width=2)
    draw.line([(1400, 380), (2000, 380)], fill=(51, 65, 85), width=2)
    canvas.save(str(out_path))


# ---------------------------------------------------------------------------
# 6. ASSEMBLY, P1S PLATE EXPORT & FULL SPEC v007 VERIFICATION
# ---------------------------------------------------------------------------
def assemble_variant_walker(
    variant: str,
    params: Optional[Dict[str, Any]] = None,
    export_plates: bool = False,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    vmeta = ALLOSAURUS_VARIANT_META[v]
    slug = vmeta["slug"]
    out_dir = REPO / "outputs" / "bambu_products" / slug

    posed, meta = build_variant_posed_parts(v, params, raw_cache=raw_cache)
    p = meta["parameters"]
    sc = float(p["scale"])
    raw = meta["raw"]
    tail_n = meta["tail_n"]
    neck_n = meta["neck_n"]

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(sc - 1.0) > 1e-4:
        full.apply_scale(sc)
    bed_shift_mm = [base.REF_SHIFT_X_ALLO * sc, base.REF_SHIFT_Y_ALLO * sc, -float(full.bounds[0][2])]
    full.apply_translation(bed_shift_mm)
    bbox_mm = [round(float(val), 1) for val in full.bounding_box.extents]

    plate_rows: List[Dict[str, Any]] = []
    if export_plates:
        out_dir.mkdir(parents=True, exist_ok=True)

        def pack_row(meshes: List[trimesh.Trimesh], gap: float = 6.5, cols: int = 4, flat_trim: float = 0.0) -> trimesh.Trimesh:
            placed = []
            x_cur = y_cur = row_max_y = 0.0
            for idx, m in enumerate(meshes):
                c = place_on_bed(m, flat_trim_mm=flat_trim)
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
        rot_x_180 = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])
        rot_y_neg = trimesh.transformations.rotation_matrix(-math.pi / 2, [0, 1, 0])

        linkage_kit = [
            raw["upper_pushrod_l"].copy().apply_transform(rot_x_neg),
            raw["heel_bellcrank_l"].copy().apply_transform(rot_x_neg),
            raw["hip_crank_l"].copy().apply_transform(rot_x_neg),
            raw["upper_pushrod_r"].copy().apply_transform(rot_x_pos),
            raw["heel_bellcrank_r"].copy().apply_transform(rot_x_pos),
            raw["hip_crank_r"].copy().apply_transform(rot_x_pos),
            raw["upper_para_link_l"].copy().apply_transform(rot_x_neg),
            raw["knee_bellcrank_l"].copy().apply_transform(rot_x_neg),
            raw["lower_para_link_l"].copy().apply_transform(rot_x_neg),
            raw["upper_para_link_r"].copy().apply_transform(rot_x_pos),
            raw["knee_bellcrank_r"].copy().apply_transform(rot_x_pos),
            raw["lower_para_link_r"].copy().apply_transform(rot_x_pos),
            raw["neck_pushrod_l"].copy().apply_transform(rot_x_neg),
            raw["neck_pushrod_r"].copy().apply_transform(rot_x_pos),
            raw["m3_spacer_sprue"].copy(),
        ]

        plates = [
            (f"{slug}_00_coupon_varABC.stl", 1, place_on_bed(raw["coupon"])),
            (f"{slug}_01_skull_and_jaw.stl", 2, pack_row([
                raw["skull"].copy().apply_transform(rot_y_neg),
                raw["jaw"].copy(),
            ], gap=8.0, cols=2)),
            (f"{slug}_02_chassis_and_belly.stl", 4, pack_row([
                raw["chassis_core"].copy(),
                raw["belly_tray"].copy(),
                raw["neck_swivel_yoke"].copy().apply_transform(rot_x_180),
                raw["neck_thrust_strap"].copy(),
            ], gap=8.0, cols=2)),
            (f"{slug}_03_torso_clamshells_and_arms.stl", 4, pack_row([
                raw["rib_l"].copy().apply_transform(rot_y_neg),
                raw["rib_r"].copy().apply_transform(rot_y_neg),
                raw["arm_l"].copy().apply_transform(rot_x_pos),
                raw["arm_r"].copy().apply_transform(rot_x_neg),
            ], gap=8.0, cols=2)),
            (f"{slug}_04_neck_and_couplers.stl", neck_n + 4, pack_row([
                *[ns.copy() for ns in raw["neck_segs"]],
                raw["hip_drive_coupler_l"].copy().apply_transform(rot_x_pos),
                raw["hip_drive_coupler_r"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_l"].copy().apply_transform(rot_x_neg),
                raw["hip_bearing_cap_r"].copy().apply_transform(rot_x_pos),
            ], gap=7.0, cols=4)),
            (f"{slug}_05_legs_femur_tibia_meta.stl", 6, pack_row([
                raw["femur_l"].copy().apply_transform(rot_x_pos),
                raw["femur_r"].copy().apply_transform(rot_x_neg),
                raw["tibia_l"].copy().apply_transform(rot_x_pos),
                raw["tibia_r"].copy().apply_transform(rot_x_neg),
                raw["metatarsus_l"].copy().apply_transform(rot_x_pos),
                raw["metatarsus_r"].copy().apply_transform(rot_x_neg),
            ], gap=8.0, cols=3)),
            (f"{slug}_06_c07arex_linkages_plate.stl", 15, pack_row(linkage_kit, gap=6.0, cols=4)),
            (f"{slug}_07_zero_base_feet_pair.stl", 4, pack_row([
                raw["foot_hub_l"].copy(),
                raw["foot_hub_r"].copy(),
                raw["toe_rack_l"].copy(),
                raw["toe_rack_r"].copy(),
            ], gap=8.0, cols=2)),
            (f"{slug}_08_tail_segments.stl", tail_n, pack_row([
                ts.copy().apply_transform(rot_x_neg) for ts in raw["tail_segs"]
            ], gap=5.5, cols=4, flat_trim=0.35)),
        ]

        for fname, exp_comp, mesh_p in plates:
            out_path = out_dir / fname
            mesh_p.export(str(out_path))
            mesh_p.export(str(out_path.with_suffix(".3mf")))
            reloaded = trimesh.load_mesh(str(out_path), process=True)
            dfm = audit_p1s_dfm(reloaded, material="pla", walls=3, infill_pct=15.0, expected_components=exp_comp)
            mt = dfm["mass_and_time"]
            pb = dfm["bbox_mm"]
            plate_rows.append({
                "file": fname,
                "file_3mf": out_path.with_suffix(".3mf").name,
                "expected_components": exp_comp,
                "actual_components": dfm["components"],
                "tris": len(reloaded.faces),
                "bbox_mm": pb,
                "fits_220mm": max(pb[0], pb[1], pb[2]) <= 220.0,
                "volume_cm3": round(abs(float(reloaded.volume)) / 1000.0, 2) if reloaded.is_watertight else 0.0,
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
            })

        full.export(str(out_dir / "assembled.stl"))

        # Measure ArchZ directly on raw["foot_hub_l"] for preview banner
        foot_audit = verify_no_base_foot("allosaurus", v, side=1.0)
        arch_z_mm = float(foot_audit["arch_min_z_mm"])

        posed_swing, _ = build_variant_posed_parts(
            v,
            {"gait_mode": "walk", "gait_phase": 0.87, "jaw_open_deg": 32.0, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0},
            raw_cache=raw,
        )
        full_sw = trimesh.util.concatenate(list(posed_swing.values()))
        shift_sw = [base.REF_SHIFT_X_ALLO, base.REF_SHIFT_Y_ALLO, -float(full_sw.bounds[0][2])]

        bench_swivel = build_variant_servo_test(
            v, l_hip_deg=10.0, r_hip_deg=-10.0, neck_yaw_deg=18.0, neck_pitch_deg=12.0,
            jaw_deg=48.0, tail_yaw_deg=-18.0, raw_cache=raw,
        )

        preview_path = out_dir / "preview.png"
        render_variant_preview_png(
            v,
            posed_swing, shift_sw,
            bench_swivel["posed"], bench_swivel["bed_shift_mm"],
            raw["foot_hub_l"], raw["toe_rack_l"],
            arch_z_mm,
            bbox_mm,
            preview_path,
        )
        uploads_dir = REPO / "product_studio" / "uploads"
        uploads_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(preview_path), str(uploads_dir / f"{slug}_preview.png"))

    pelvis_x_after = meta["pelvis_hip_x_world_mm"] * sc + bed_shift_mm[0]
    return {
        "mesh": full,
        "posed": posed,
        "raw": raw,
        "parameters": p,
        "variant": v,
        "slug": slug,
        "gait_mode": meta["gait_mode"],
        "plates": plate_rows,
        "bbox_mm": bbox_mm,
        "tris": len(full.faces),
        "body_T": meta["body_T"].tolist(),
        "neck_yoke_T": meta["neck_yoke_T"].tolist(),
        "T_skull": meta["T_skull"].tolist(),
        "bed_shift_mm": [round(float(val), 4) for val in bed_shift_mm],
        "pelvis_x_world_mm": round(float(pelvis_x_after), 6),
        "neck_yaw_deg": meta["neck_yaw_deg"],
        "neck_pitch_deg": meta["neck_pitch_deg"],
        "l_neck_servo_deg": meta["l_neck_servo_deg"],
        "r_neck_servo_deg": meta["r_neck_servo_deg"],
        "neck_pushrod_endpoints": meta["neck_pushrod_endpoints"],
        "tail_yaw_deg": meta["tail_yaw_deg"],
        "foot_pitches_deg": meta["foot_pitches_deg"],
        "toe_curls_deg": meta["toe_curls_deg"],
        "theta_paras_deg": meta["theta_paras_deg"],
        "max_slot_radial_err_mm": meta["max_slot_radial_err_mm"],
        "swing_lift_mm": meta["swing_lift_mm"],
        "hip_height_mm": meta["hip_height_mm"],
        "tail_drop_mm": meta["tail_drop_mm"],
        "max_linkage_closure_err_mm": meta["max_linkage_closure_err_mm"],
        "telemetry": meta["telemetry"],
        "variant_spec": get_variant_spec(v),
    }


def build_assembled_at_phase(
    variant: str = "A",
    phase: float = 0.0,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    eye_blink_01: Optional[float] = None,
    joint_covers: bool = True,
    **kwargs: Any,
) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    p = make_default_params(v)
    p.update(kwargs)
    if eye_blink_01 is not None:
        p["eye_blink_01"] = max(0.0, min(1.0, float(eye_blink_01)))
    p["joint_covers"] = bool(joint_covers)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.56
    return assemble_variant_walker(v, p, export_plates=False, raw_cache=raw_cache)


def build_servo_test(
    variant: str = "A",
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    jaw_deg: float = 24.0,
    tail_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    return build_variant_servo_test(
        variant,
        l_hip_deg=l_hip_deg,
        r_hip_deg=r_hip_deg,
        neck_yaw_deg=neck_yaw_deg,
        jaw_deg=jaw_deg,
        tail_yaw_deg=tail_yaw_deg,
        neck_pitch_deg=neck_pitch_deg,
        tail_pitch_deg=tail_pitch_deg,
        hip_splay_deg=hip_splay_deg,
        scale=scale,
        raw_cache=raw_cache,
        **kwargs,
    )


def _pairwise_collisions(posed_dict: Dict[str, trimesh.Trimesh], tag: str) -> List[Dict[str, Any]]:
    hits = []
    p_names = list(posed_dict.keys())
    bounds = {k: posed_dict[k].bounds for k in p_names}
    for i in range(len(p_names)):
        na, ba = p_names[i], bounds[p_names[i]]
        for j in range(i + 1, len(p_names)):
            nb, bb = p_names[j], bounds[p_names[j]]
            if np.any(ba[1] < bb[0] - 1e-5) or np.any(bb[1] < ba[0] - 1e-5):
                continue
            inter = trimesh.boolean.intersection([posed_dict[na], posed_dict[nb]], engine="manifold")
            vol = abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0
            if vol > 1e-4:
                hits.append({"pose": tag, "pair": [na, nb], "vol_mm3": round(vol, 6)})
    return hits


def run_variant_verification(variant: str, res_export: Dict[str, Any]) -> Dict[str, Any]:
    v = str(variant).strip().upper()
    plates = res_export["plates"]
    raw0 = res_export["raw"]
    bbox = res_export["bbox_mm"]

    # 1. Plate DFM Gate (100% watertight, <= 220 mm, <= 12% OH45, 0 voids, 0 float, exact components)
    g1_wt = all(r["watertight"] for r in plates)
    g1_220 = all(r["fits_220mm"] for r in plates)
    g1_voids = sum(r["sealed_negative_voids"] for r in plates)
    g1_float = sum(r["floating_components"] for r in plates)
    g1_comp = all(r["actual_components"] == r["expected_components"] for r in plates)
    g1_max_oh45 = max(r["oh45_pct"] for r in plates)
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)

    print(
        f"[GATE 1 - Var {v}] Plates={len(plates)} | wt={g1_wt} | <=220mm={g1_220} | "
        f"voids={g1_voids} | float={g1_float} | comp={g1_comp} | max_oh45={g1_max_oh45:.2f}% | "
        f"100%_DFM={dfm100_cnt}/{len(plates)} | bbox={bbox}"
    )
    for r in plates:
        st = "OK" if (r["dfm_score_pct"] >= 100.0 and r["oh45_pct"] <= 12.0 and r["fits_220mm"] and r["watertight"]) else "ISSUE"
        print(f"   [{st}] {r['file']}: comp={r['actual_components']}/{r['expected_components']} bbox={r['bbox_mm']} dfm={r['dfm_score_pct']}% oh45={r['oh45_pct']}% mass={r['dfm_printed_grams']:.1f}g")

    # 2. Zero-Base-Box Articulated Foot Gate (ArchZ > 3.5 mm, tripod, bores, 0.000000 mm^3 collision)
    foot_audit = verify_no_base_foot("allosaurus", v, side=1.0)
    print(
        f"[GATE FOOT - Var {v}] PASS={foot_audit['passed']} | ArchZ={foot_audit['arch_min_z_mm']:.2f}mm (>3.5) | "
        f"Tripod={foot_audit['support_width_mm']:.1f}mm ({foot_audit['width_vs_baseline']:.2f}xW, {foot_audit['area_vs_baseline']:.2f}xA) | "
        f"OH45={foot_audit['hub_oh45_pct']:.1f}%/{foot_audit['toe_oh45_pct']:.1f}% | Col={foot_audit['max_collision_mm3']:.6f}mm3 | Bores={foot_audit['open_bores']}"
    )

    # 3. Walk & Run Assembled Collisions (7 phases each!)
    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.87]
    pos_walk, pos_run = [], []
    max_closure = 0.0
    for mname, hlist in [("walk", pos_walk), ("run", pos_run)]:
        for ph in audit_phases:
            pp, mp = build_variant_posed_parts(v, {"gait_phase": ph, "gait_mode": mname}, raw_cache=raw0)
            max_closure = max(max_closure, mp["max_linkage_closure_err_mm"])
            for h in _pairwise_collisions(pp, f"{mname}_ph{ph}"):
                hlist.append({"mode": mname, "phase": ph, **h})
    pos_walk_max = max((c["vol_mm3"] for c in pos_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_run), default=0.0)
    print(f"[GATE 3 - Var {v}] Collisions: WALK={pos_walk_max:.6f} mm^3 ({len(pos_walk)}) | RUN={pos_run_max:.6f} mm^3 ({len(pos_run)}) | closure={max_closure:.6f}mm")
    for h in (pos_walk + pos_run)[:10]:
        print(f"   COLLISION HIT: {h}")

    # 4. 6-Servo Bench Test Sweep (Extreme corners + 0..48 deg hatchet jaw + telemetry 17-key check)
    bench_poses = [
        ("neutral",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("l_hip_m28",       dict(l_hip_deg=-28.0, r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("r_hip_p25",       dict(l_hip_deg=0.0,   r_hip_deg=25.0,  neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_combo_up_l", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=15.0,  jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_combo_dn_r", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=-15.0, jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("jaw_closed_0",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=0.0,  tail_yaw_deg=0.0)),
        ("jaw_open_48",     dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=48.0, tail_yaw_deg=0.0)),
        ("tail_yaw_p20",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=20.0)),
        ("tail_yaw_m20",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=-20.0)),
    ]
    g3c_hits = []
    g3c_max_pushrod_err = 0.0
    telem_keys_ok = True
    for pname, kw in bench_poses:
        bres = build_variant_servo_test(v, **kw, raw_cache=raw0)
        if len(bres["telemetry"]) < 17:
            telem_keys_ok = False
        g3c_max_pushrod_err = max(g3c_max_pushrod_err, float(bres["max_neck_pushrod_closure_err_mm"]))
        g3c_hits.extend(_pairwise_collisions(bres["posed"], pname))
    g3c_max = max((h["vol_mm3"] for h in g3c_hits), default=0.0)
    print(f"[GATE 3C - Var {v}] Bench Sweep ({len(bench_poses)} poses): max={g3c_max:.6f} mm^3 | pushrod_err={g3c_max_pushrod_err:.6f} mm | telem17={telem_keys_ok}")
    for h in g3c_hits[:8]:
        print(f"   BENCH HIT: {h}")

    # 5. Walk & Run 20-Phase Stability Audit (Bare + Loaded 131.4 g RC!)
    w_bare, w_rc, r_bare, r_rc = [], [], [], []
    w_lifts, r_lifts = [], []
    com_x_offsets_mm = []
    for i in range(20):
        ph = i / 20.0
        pw = assemble_variant_walker(v, {"gait_phase": ph, "gait_mode": "walk"}, export_plates=False, raw_cache=raw0)
        w_lifts.append(pw["swing_lift_mm"])
        hw_w = base.get_rc_hardware_masses_allosaurus_v1_0(pw["body_T"], pw["T_skull"], pw["bed_shift_mm"], scale=1.0)
        ph_w_bare = analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])
        ph_w_rc = analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)
        w_bare.append(float(ph_w_bare["stability"]["tipping_margin_mm"]))
        w_rc.append(float(ph_w_rc["stability"]["tipping_margin_mm"]))
        com_x_offsets_mm.append(float(ph_w_rc["center_of_mass_mm"][0]) - float(pw["pelvis_x_world_mm"]))

        pr = assemble_variant_walker(v, {"gait_phase": ph, "gait_mode": "run"}, export_plates=False, raw_cache=raw0)
        r_lifts.append(pr["swing_lift_mm"])
        hw_r = base.get_rc_hardware_masses_allosaurus_v1_0(pr["body_T"], pr["T_skull"], pr["bed_shift_mm"], scale=1.0)
        r_bare.append(float(analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])["stability"]["tipping_margin_mm"]))
        r_rc.append(float(analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)["stability"]["tipping_margin_mm"]))

    w_bare_s = sum(1 for m in w_bare if m > 0.0)
    w_rc_s = sum(1 for m in w_rc if m > 0.0)
    r_bare_s = sum(1 for m in r_bare if m > 0.0)
    r_rc_s = sum(1 for m in r_rc if m > 0.0)
    w_rc_min = round(min(w_rc), 2)
    r_rc_min = round(min(r_rc), 2)
    w_lift_max = round(max(w_lifts), 2)
    r_lift_max = round(max(r_lifts), 2)
    mean_com_x = round(float(np.mean(com_x_offsets_mm)), 2)

    poly_mass = round(sum(r["dfm_printed_grams"] for r in plates), 2)
    rc_mass = round(sum(h["mass_g"] for h in base.get_rc_hardware_masses_allosaurus_v1_0(np.eye(4), np.eye(4), [0, 0, 0])), 2)
    print(
        f"[GATE 5 - Var {v}] WALK Bare={w_bare_s}/20 | WALK+RC={w_rc_s}/20 (min={w_rc_min:+.2f}mm, lift={w_lift_max:.1f}mm) | "
        f"RUN Bare={r_bare_s}/20 | RUN+RC={r_rc_s}/20 (min={r_rc_min:+.2f}mm, lift={r_lift_max:.1f}mm) | "
        f"COM_x={mean_com_x:+.2f}mm | Mass={poly_mass:.1f}g+{rc_mass:.1f}g"
    )

    all_pass = bool(
        g1_wt and g1_220 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_max_oh45 <= 12.0 and dfm100_cnt == len(plates)
        and foot_audit["passed"] and foot_audit["arch_min_z_mm"] > 3.5
        and pos_walk_max == 0.0 and pos_run_max == 0.0 and g3c_max == 0.0
        and max_closure < 1e-4 and g3c_max_pushrod_err <= 0.001 and telem_keys_ok
        and w_bare_s == 20 and w_rc_s == 20 and w_rc_min > 0.0
        and r_bare_s == 20 and r_rc_s == 20 and r_rc_min > 0.0
    )

    return {
        "spec_version": "SPEC_v007",
        "all_spec_v007_gates_pass": all_pass,
        "gate1_dfm": {
            "plate_count": len(plates),
            "plates_at_100_pct_dfm": dfm100_cnt,
            "all_watertight": g1_wt,
            "all_le_220mm": g1_220,
            "sealed_voids": g1_voids,
            "floating_components": g1_float,
            "exact_components": g1_comp,
            "max_plate_oh45_pct": round(g1_max_oh45, 2),
            "assembled_bbox_mm": bbox,
        },
        "gate_zero_base_foot": foot_audit,
        "gate3_collisions": {
            "walk_max_mm3": pos_walk_max,
            "run_max_mm3": pos_run_max,
            "bench_max_mm3": g3c_max,
            "closure_err_mm": round(max_closure, 6),
            "pushrod_err_mm": round(g3c_max_pushrod_err, 6),
            "telemetry_17_keys": telem_keys_ok,
        },
        "gate5_stability": {
            "walk_bare_stable": f"{w_bare_s}/20",
            "walk_rc_stable": f"{w_rc_s}/20",
            "walk_rc_min_margin_mm": w_rc_min,
            "walk_max_swing_lift_mm": w_lift_max,
            "run_bare_stable": f"{r_bare_s}/20",
            "run_rc_stable": f"{r_rc_s}/20",
            "run_rc_min_margin_mm": r_rc_min,
            "run_max_swing_lift_mm": r_lift_max,
            "mean_com_x_offset_mm": mean_com_x,
        },
        "mass_summary": {
            "total_polymer_mass_g": poly_mass,
            "rc_hardware_mass_g": rc_mass,
            "total_loaded_mass_g": round(poly_mass + rc_mass, 2),
            "total_print_hours_p1s": round(sum(r["dfm_print_hours_p1s"] for r in plates), 2),
        },
    }


def run_variant_cli(variant: str) -> None:
    t0 = time.time()
    v = str(variant).strip().upper()
    vmeta = ALLOSAURUS_VARIANT_META[v]
    slug = vmeta["slug"]
    out_dir = REPO / "outputs" / "bambu_products" / slug

    print("=" * 92)
    print(f"BUILDING {vmeta['title']} ({slug}) — SPEC v007")
    print("=" * 92)

    res = assemble_variant_walker(v, make_default_params(v), export_plates=True)
    audit = run_variant_verification(v, res)

    payload = {
        "spec_version": "SPEC_v007",
        "status": "CAD-VERIFIED (UNTESTED)",
        "print_status": "UNTESTED",
        "species": "allosaurus",
        "variant": v,
        "variant_slug": vmeta["variant_slug"],
        "product_slug": slug,
        "title": vmeta["title"],
        "total_dfm_printed_grams": audit["mass_summary"]["total_polymer_mass_g"],
        "rc_hardware_mass_g": audit["mass_summary"]["rc_hardware_mass_g"],
        "total_loaded_mass_g": audit["mass_summary"]["total_loaded_mass_g"],
        "total_print_hours_p1s": audit["mass_summary"]["total_print_hours_p1s"],
        "assembled_bbox_mm": res["bbox_mm"],
        "assembled_tris": res["tris"],
        "variant_spec": get_variant_spec(v),
        "plates": res["plates"],
        "audit": audit,
    }
    (out_dir / "metrics.json").write_text(json.dumps(payload, indent=2))
    elapsed = round(time.time() - t0, 1)
    print(f"\n[{slug}] ALL SPEC v007 GATES PASS: {audit['all_spec_v007_gates_pass']} (elapsed {elapsed}s)")
    if not audit["all_spec_v007_gates_pass"]:
        sys.exit(1)
