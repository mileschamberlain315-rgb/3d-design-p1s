#!/usr/bin/env python3
"""
_baby_variant_engine.py — Shared High-Tech 3-Variant Builder, Kinematics, P1S Exporter
& SPEC v007 Verifier for #009C Cute Baby Hatchling T-Rex Variants (A, B, C).

Replaces the legacy flat-base foot with `build_no_base_articulated_foot_pair(species="trex_baby", variant=...)`
(`ArchZ > 3.5 mm`, ZERO flat base box!) and applies genuine, watertight, collision-free 3D sculptural
and joint-architecture differences + distinct `apply_variant_kinematics` motion profiles across:
  - Variant A (`baby_varA_cute_tendon` / `tendon_apex`)
  - Variant B (`baby_varB_intellisaurus_playful` / `intellisaurus_gimbal`)
  - Variant C (`baby_varC_chubby_biomech` / `biomech_muscular`)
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

_VARIANTS_DIR = Path(__file__).resolve().parent
_CAD_DIR = _VARIANTS_DIR.parent
REPO = Path(__file__).resolve().parents[3]
_PROD_STUDIO = REPO / "product_studio"
for _p in (str(_CAD_DIR), str(_VARIANTS_DIR), str(_PROD_STUDIO)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from build_trex_v7_2_bench_ready import (
    TREX_BIOMECH_CONSTANTS,
    b_diff,
    b_union,
    mk_box,
    mk_cyl,
    mk_strut,
    place_on_bed,
)
from build_trex_v8_1_proportions_fluid import _ray_hits_mesh, _rot2
from build_trex_v9_1_pleo_organic import _catmull_rom_closed
from build_trex_v9_2_pleo_apex import _extrude_yz_polygon_along_x
from build_trex_v10_0_living_apex import _loft_closed_rings
from build_trex_v15_0_neck_swivel_muscle import _extrude_xz_polygon_checked

import build_trex_baby_hatchling as base
from high_tech_theropod_feet_and_joints import (
    apply_variant_kinematics,
    build_no_base_articulated_foot_pair,
    get_variant_spec,
    verify_no_base_foot,
)
from omni_articulation_and_postures import (
    POSTURE_MODES,
    compute_omni_posture_state,
)
from v9_sprint_eyelids_shocks_and_covers import (
    compute_full_extension_sprint_kinematics,
    compute_sprint_leg_kin_tuple,
)
from app.dfm_engine import audit_p1s_dfm
from app.physics_engine import analyze_mesh_physics


VARIANT_METADATA: Dict[str, Dict[str, Any]] = {
    "A": {
        "code": "A",
        "product_slug": "baby_varA_cute_tendon",
        "neck_style": "bilateral_4hinge_tendon",
        "title": "#009C Baby Hatchling - Variant A (Cute Tendon Apex)",
        "short_label": "VAR A: CUTE TENDON APEX",
        "subtitle": "Smooth Organic Shell + Zero-Base Cute Pes A (45 deg / +-42 deg) + Bouncy Curious Stalk",
        "palette": {
            "skull": (212, 126, 72),
            "jaw": (190, 108, 60),
            "rib": (198, 114, 66),
            "neck": (204, 120, 70),
            "tail": (184, 104, 58),
            "femur": (192, 112, 66),
            "tibia": (202, 122, 74),
            "metatarsus": (182, 106, 62),
            "foot_hub": (166, 94, 54),
            "toe_rack": (146, 82, 46),
            "belly_tray": (222, 174, 122),
            "arm": (216, 138, 86),
        },
    },
    "B": {
        "code": "B",
        "product_slug": "baby_varB_intellisaurus_playful",
        "neck_style": "bilateral_4hinge_gimbal",
        "title": "#009C Baby Hatchling - Variant B (Intellisaurus Playful Gimbal)",
        "short_label": "VAR B: INTELLISAURUS GIMBAL",
        "subtitle": "Nested Gimbal Rings & Side Actuator Pods + Wide Traction Pes B (48 deg / +-44 deg) + Head-Track Sweep",
        "palette": {
            "skull": (56, 168, 188),
            "jaw": (42, 140, 162),
            "rib": (48, 152, 174),
            "neck": (64, 178, 198),
            "tail": (44, 138, 158),
            "femur": (52, 156, 178),
            "tibia": (62, 168, 188),
            "metatarsus": (48, 144, 166),
            "foot_hub": (38, 126, 148),
            "toe_rack": (32, 108, 130),
            "belly_tray": (180, 212, 224),
            "arm": (72, 184, 204),
        },
    },
    "C": {
        "code": "C",
        "product_slug": "baby_varC_chubby_biomech",
        "neck_style": "bilateral_4hinge_biomech",
        "title": "#009C Baby Hatchling - Variant C (Chubby Armored Biomech)",
        "short_label": "VAR C: CHUBBY BIOMECH",
        "subtitle": "Cute Dorsal Ridge Crests & Beefy Thighs/Tail + Talon Pes C (50 deg / +-46 deg) + Sprint & Happy Wag",
        "palette": {
            "skull": (118, 158, 82),
            "jaw": (98, 136, 68),
            "rib": (106, 146, 74),
            "neck": (114, 154, 80),
            "tail": (96, 134, 66),
            "femur": (110, 150, 76),
            "tibia": (120, 160, 86),
            "metatarsus": (102, 140, 70),
            "foot_hub": (88, 124, 60),
            "toe_rack": (76, 108, 52),
            "belly_tray": (196, 206, 142),
            "arm": (128, 168, 92),
        },
    },
}


def make_default_params(variant_code: str) -> Dict[str, Any]:
    """Return DEFAULT_PARAMS with apply_variant_kinematics applied cleanly."""
    v = str(variant_code).strip().upper()
    p = apply_variant_kinematics(base.DEFAULT_BABY_HATCHLING_PARAMS, v)
    vspec = get_variant_spec(v)
    p["product_slug"] = VARIANT_METADATA[v]["product_slug"]
    p["foot_lift_off_deg"] = float(vspec["foot_spec"]["lift_off_deg"])
    p["foot_toe_curl_max_deg"] = float(vspec["foot_spec"]["toe_curl_max_deg"])
    return p


# ---------------------------------------------------------------------------
# 1. GENUINE 3D SCULPTURAL & JOINT-ARCHITECTURE VARIANT BUILDERS (A vs B vs C)
# ---------------------------------------------------------------------------
def _make_hip_teardrop_cutter(hx: float, hz: float, r: float, y_lo: float, y_hi: float) -> trimesh.Trimesh:
    """45-deg self-supporting teardrop cutout pointing toward +X (print UP direction on bed)."""
    pts: List[List[float]] = []
    for k in range(25):
        ang = math.radians(45.0 + 270.0 * k / 24.0)
        pts.append([hx + r * math.cos(ang), hz + r * math.sin(ang)])
    pts.append([hx + r * math.sqrt(2.0), hz])
    v_lo = np.array([[p[0], y_lo, p[1]] for p in pts], dtype=np.float64)
    v_hi = np.array([[p[0], y_hi, p[1]] for p in pts], dtype=np.float64)
    return _loft_closed_rings([v_lo, v_hi])


def _apply_organic_belly_fairing_skirt(
    rib: trimesh.Trimesh,
    side: float,
    x_rear: float = -49.5,
    y_out_mid: float = 33.0,
    z_top_overlap: float = 26.5,
) -> trimesh.Trimesh:
    """
    Extends the lower flank of the torso clamshell smoothly downward into a contoured
    organic belly fairing skirt that cleanly shrouds the dark-gray chassis core in side profile.
    Strictly clears chassis_core (|Y|<=29.0), belly_tray (Z<=-28.0), hip_drive_coupler (teardrop R=11.5),
    and femur_l (|Y|>=37.3), while boosting flat rear bed contact and keeping OH45 <= 10%.
    """
    s = 1.0 if side >= 0 else -1.0
    stations = [
        # (x,       z_bot, z_tuck, z_top,  y_in_b, y_out_b, y_in_m, y_out_m)
        (x_rear,    -22.5, -17.0,  14.0,   26.5,   29.0,    29.6,   32.0),
        (-36.0,     -25.0, -19.0,  22.0,   26.5,   29.2,    30.5,   33.0),
        (-31.0,     -26.2, -19.8,  26.5,   26.5,   29.5,    32.5,   34.8),
        (-8.0,      -26.8, -20.0,  26.5,   26.5,   29.5,    32.5,   34.8),
        (4.0,       -26.2, -19.5,  24.5,   26.5,   29.5,    32.5,   34.8),
        (11.5,      -24.8, -18.5,  10.5,   26.5,   29.4,    30.8,   33.4),
        (22.0,      -21.5, -15.5,   7.5,   26.5,   29.2,    30.6,   33.0),
        (34.0,      -14.5, -10.5,  -5.5,   26.8,   29.2,    30.6,   32.6),
    ]
    rings: List[np.ndarray] = []
    for xp, zb, zt, zhi, yib, yob, yim, yom in stations:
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
        rings.append(np.asarray(pts, dtype=np.float64))
    skirt = _loft_closed_rings(rings)
    merged = b_union([rib, skirt])
    y_lo, y_hi = (22.0, 42.0) if s > 0 else (-42.0, -22.0)
    td = _make_hip_teardrop_cutter(base.HIP_SHAFT_X_BABY, base.HIP_SHAFT_Z_BABY, 10.0, y_lo, y_hi)
    cutters = [
        td,
        mk_box((20.0, 100.0, 140.0), center=(x_rear - 10.0, 0.0, 10.0)),
        mk_box((160.0, 1.2, 140.0), center=(0.0, 0.0, 10.0)),
        mk_cyl(1.75, 24.0, center=(-32.0, s * 28.0, 22.0), axis="y", sections=12),
        mk_cyl(1.75, 24.0, center=(26.0, s * 28.0, 22.0), axis="y", sections=12),
    ]
    return b_diff(merged, cutters)


def build_variant_torso_clamshell(variant_code: str, side: float = 1.0, rib_count: int = 7) -> trimesh.Trimesh:
    """
    Variant-sculpted Baby Torso Clamshell (printed flat on rear face X = -49.5 mm -> <= 9% OH45):
      - A (`tendon_apex`): Smooth rounded organic hatchling shell with subtle sleek flank tendon channel.
      - B (`intellisaurus_gimbal`): Sculpted side actuator pods (+3.2 mm lateral flare with >=52 deg
        self-supporting chamfers) + precision gimbal collar bezel molding along upper shoulder/back.
      - C (`biomech_muscular`): Chubby armored hatchling with fuller muscular flank swell + 4 cute
        sculpted rounded dorsal ridge crests along the spine (self-supporting along +X).
    """
    v = str(variant_code).strip().upper()
    s = 1.0 if side >= 0 else -1.0
    shell = base.build_baby_hatchling_torso_clamshell(side=s, rib_count=rib_count)

    if v == "A":
        # Sleek organic contour: subtle aerodynamic tendon groove along upper dorsal flank
        groove = mk_strut(
            (-36.0, s * 22.0, 41.5),
            (18.0, s * 22.0, 42.5),
            r1=1.35, r2=1.15, sections=12,
        )
        return _apply_organic_belly_fairing_skirt(b_diff(shell, [groove]), side=s)

    if v == "B":
        # Intellisaurus-style sculpted side actuator pod (strictly above hip arch Z>=26, aft of neck horn X<=5.5!)
        # Lofted along X so print-bed growth (+X -> +Z) has gentle <=38 deg slope (0% extra OH45!)
        pod_stations = [
            (-36.0, 30.5, 31.2, 35.0, 3.2),
            (-26.0, 30.5, 38.0, 35.5, 6.4),
            (-12.0, 31.0, 38.8, 36.0, 6.6),
            (-1.0,  31.0, 37.6, 35.5, 5.8),
            (5.5,   30.5, 31.0, 34.5, 3.0),
        ]
        pod_rings: List[np.ndarray] = []
        for xp, y_in, y_out, zc, hz in pod_stations:
            pts = [
                [xp, s * y_in,  zc - hz],
                [xp, s * y_out, zc - hz * 0.62],
                [xp, s * y_out, zc + hz * 0.62],
                [xp, s * y_in,  zc + hz],
            ]
            if s < 0:
                pts = list(reversed(pts))
            pod_rings.append(np.asarray(pts, dtype=np.float64))
        side_pod = _loft_closed_rings(pod_rings)

        # Precision raised expo actuator rib bars firmly embedded into side pod
        rib1 = mk_strut((-24.0, s * 37.4, 38.0), (-2.0, s * 37.4, 38.0), r1=1.4, r2=1.4, sections=12)
        rib2 = mk_strut((-24.0, s * 37.4, 33.2), (-2.0, s * 37.4, 33.2), r1=1.4, r2=1.4, sections=12)

        # Nested gimbal collar rib framing the upper dorsal-to-flank transition (firmly embedded in shell!)
        rear_collar = mk_strut((-32.0, s * 6.0, 42.2), (-32.0, s * 28.0, 35.8), r1=2.2, r2=2.0, sections=12)

        horn_clr_cyl = mk_cyl(
            base.NECK_SERVO_HORN_R_BABY + 3.8, 24.0,
            center=(base.NECK_SERVO_X_BABY, s * 40.5, base.NECK_SERVO_SPLINE_Z_BABY),
            axis="y", sections=32,
        )
        horn_clr_mask = mk_box((60.0, 26.0, 34.0), center=(base.NECK_SERVO_X_BABY, s * 40.5, 31.0))
        horn_clr_notch = trimesh.boolean.intersection([horn_clr_cyl, horn_clr_mask], engine="manifold")

        added = b_union([shell, side_pod, rib1, rib2, rear_collar])
        res_b = b_diff(added, [
            mk_box((16.0, 100.0, 120.0), center=(-57.5, 0.0, 15.0)),
            mk_box((140.0, 1.2, 120.0), center=(0.0, 0.0, 15.0)),
            mk_box((52.0, 30.0, 40.0), center=(40.5, s * 42.5, 34.0)),
            horn_clr_notch,
        ])
        return _apply_organic_belly_fairing_skirt(res_b, side=s)

    if v == "C":
        # Chubby armored hatchling: 4 cute rounded dorsal ridge crests along the spine + muscular haunch armor swell
        adds = [shell]
        crest_specs = [
            (-36.0, 44.2, 11.5, 3.4),
            (-19.0, 49.4, 13.0, 4.0),
            (-1.0,  51.4, 13.5, 4.2),
            (17.0,  49.2, 12.0, 3.6),
        ]
        for cx, cz, clen, ch in crest_specs:
            # Self-supporting sloped ridge crest along X (front & rear bevels <=38 deg from X!)
            c_rings = []
            for dx, wy, hz in [
                (-0.5 * clen, 1.0, 0.0),
                (-0.22 * clen, 2.8, ch * 0.85),
                (0.05 * clen, 3.1, ch),
                (0.32 * clen, 2.6, ch * 0.72),
                (0.5 * clen, 1.0, 0.0),
            ]:
                pts = [
                    [cx + dx, s * 0.7,  cz - 2.4],
                    [cx + dx, s * (0.7 + wy), cz - 2.4],
                    [cx + dx, s * (0.7 + wy * 0.65), cz + hz],
                    [cx + dx, s * 0.7,  cz + hz + 0.4],
                ]
                if s < 0:
                    pts = list(reversed(pts))
                c_rings.append(np.asarray(pts, dtype=np.float64))
            adds.append(_loft_closed_rings(c_rings))

        # Chubby muscular haunch/rib bolster along upper-mid flank (strictly aft of neck horn X<=5.0!)
        bolster_rings = []
        for xp, y_in, y_out, zc, hz in [
            (-39.0, 30.0, 31.2, 34.5, 4.5),
            (-26.0, 30.5, 37.0, 35.5, 7.4),
            (-12.0, 31.0, 37.6, 36.2, 7.6),
            (-1.0,  30.8, 35.6, 35.5, 6.0),
            (5.0,   30.2, 31.0, 34.5, 3.8),
        ]:
            pts = [
                [xp, s * y_in,  zc - hz],
                [xp, s * y_out, zc - hz * 0.45],
                [xp, s * (y_out - 0.6), zc + hz * 0.55],
                [xp, s * y_in,  zc + hz],
            ]
            if s < 0:
                pts = list(reversed(pts))
            bolster_rings.append(np.asarray(pts, dtype=np.float64))
        adds.append(_loft_closed_rings(bolster_rings))

        horn_clr_cyl = mk_cyl(
            base.NECK_SERVO_HORN_R_BABY + 3.8, 24.0,
            center=(base.NECK_SERVO_X_BABY, s * 40.5, base.NECK_SERVO_SPLINE_Z_BABY),
            axis="y", sections=32,
        )
        horn_clr_mask = mk_box((60.0, 26.0, 34.0), center=(base.NECK_SERVO_X_BABY, s * 40.5, 31.0))
        horn_clr_notch = trimesh.boolean.intersection([horn_clr_cyl, horn_clr_mask], engine="manifold")

        added = b_union(adds)
        res_c = b_diff(added, [
            mk_box((16.0, 100.0, 120.0), center=(-57.5, 0.0, 15.0)),
            mk_box((140.0, 1.2, 120.0), center=(0.0, 0.0, 15.0)),
            mk_box((52.0, 30.0, 40.0), center=(40.5, s * 42.5, 34.0)),
            horn_clr_notch,
        ])
        return _apply_organic_belly_fairing_skirt(res_c, side=s)

    return _apply_organic_belly_fairing_skirt(shell, side=s)


def build_variant_neck_segment(variant_code: str, idx: int, n_segs: int = 3) -> trimesh.Trimesh:
    """
    Variant-sculpted Baby Neck Segment (printed upright on Z=pad_z_bot):
      - A: Smooth organic sleek baby neck ring.
      - B: Precision exposed nested gimbal collar ring (beveled radial halo rib around X in [-2.6..+2.6],
        strictly inside seg_len so 0.000000 mm^3 collision across all 9 +-22x+-15 corners!).
      - C: Cute taller armored dorsal ridge crest (+2.8 mm) along the neck spine.
    """
    v = str(variant_code).strip().upper()
    seg = base.build_baby_hatchling_neck_segment(idx=idx, n_segs=n_segs)
    f = idx / max(1, n_segs - 1)
    ry = 23.2 - f * 3.8
    rz = 27.0 - f * 4.5
    pad_z_bot = -rz + 2.0

    if v == "B":
        # Exposed nested gimbal collar halo ring around center plane (self-supporting 50 deg bottom!)
        r_out_y = ry + 1.6
        r_out_z = rz + 1.3
        pad_hy = max(10.0, r_out_y * 0.60)
        z_mid = min(1.5, pad_z_bot + (r_out_y - pad_hy) * math.tan(math.radians(50.0)))
        pts: List[Tuple[float, float]] = [(-pad_hy, pad_z_bot), (pad_hy, pad_z_bot), (r_out_y, z_mid)]
        for k in range(1, 16):
            ang = math.radians(180.0 * k / 16)
            pts.append((r_out_y * math.cos(ang), z_mid + (r_out_z - z_mid) * math.sin(ang)))
        pts.append((-r_out_y, z_mid))
        collar_outer = _extrude_yz_polygon_along_x(pts, x_center=0.0, x_len=3.4)

        in_ry, in_rz = ry - 3.6, rz - 3.8
        in_z_bot = pad_z_bot + 3.4
        z_sp = in_rz * 0.22
        g_apex = z_sp + in_ry * math.tan(math.radians(49.0))
        m_apex = rz - 3.6
        inner_pts: List[Tuple[float, float]] = [(-in_ry * 0.62, in_z_bot), (in_ry * 0.62, in_z_bot), (in_ry, z_sp)]
        if g_apex > m_apex:
            dy_c = (g_apex - m_apex) / math.tan(math.radians(49.0))
            inner_pts.extend([(dy_c, m_apex), (-dy_c, m_apex)])
        else:
            inner_pts.append((0.0, g_apex))
        inner_pts.append((-in_ry, z_sp))
        collar_ring = b_diff(collar_outer, [_extrude_yz_polygon_along_x(inner_pts, 0.0, 12.0)])
        body = b_union([seg, collar_ring])
        return b_diff(body, [mk_box((40.0, 74.0, 14.0), center=(0.0, 0.0, pad_z_bot - 7.0))])

    if v == "C":
        # Cute sculpted armored dorsal ridge crest on top of each neck ring (strictly inside X in [-3.4..+3.4]!)
        crest_tall = mk_strut((-3.0, 0.0, rz + 1.4), (2.6, 0.0, rz + 3.6 - 0.5 * f), r1=2.6 - 0.3 * f, r2=1.9 - 0.2 * f, sections=12)
        return b_union([seg, crest_tall])

    return seg


def build_variant_femur(variant_code: str, side: float = 1.0, leg_scale: float = 1.0) -> trimesh.Trimesh:
    """
    Variant-sculpted Baby Femur (printed flat on inner face |Y|=37.3 mm):
      - A: Sleek organic contoured baby thigh.
      - B: Intellisaurus-style sculpted diagonal actuator rib fairing on outer thigh cowl.
      - C: Beefy chubby muscular quadriceps & hamstring bolster (fuller XZ contour + fuller outer cowl),
        strictly clearing `hip_bearing_cap`, `knee_bellcrank`, and `upper_para_link` (`0.000000 mm^3`!).
    """
    v = str(variant_code).strip().upper()
    s = 1.0 if side >= 0 else -1.0
    fem = base.build_baby_hatchling_femur(side=s, leg_scale=leg_scale)
    kx, kz = base.FEMUR_VEC_BABY[0] * leg_scale, base.FEMUR_VEC_BABY[1] * leg_scale

    if v == "B":
        # Sculpted precision expo actuator rib bar along mid-femur outer cowl (|Y| = 44.5..48.6 mm, clear of caps!)
        rib = mk_strut(
            (0.28 * kx + 4.0, s * 46.8, 0.28 * kz + 3.5),
            (0.68 * kx + 3.0, s * 46.8, 0.68 * kz + 3.0),
            r1=2.1, r2=1.9, sections=12,
        )
        rib_back = mk_strut(
            (0.25 * kx - 5.5, s * 46.8, 0.25 * kz - 2.5),
            (0.65 * kx - 4.5, s * 46.8, 0.65 * kz - 1.5),
            r1=2.0, r2=1.8, sections=12,
        )
        body = b_union([fem, rib, rib_back])
        cutters = [
            mk_cyl(10.8, 22.0, center=(0.0, s * 56.0, 0.0), axis="y", sections=24),
            mk_cyl(18.0, 22.0, center=(kx, s * 56.9, kz), axis="y", sections=28),
            mk_box((140.0, 12.0, 140.0), center=(0.5 * kx, s * (48.9 + 6.0), 0.5 * kz)),
        ]
        return b_diff(body, cutters)

    if v == "C":
        # Beefy chubby muscular quadriceps & hamstring contour along mid-femur (strictly inside |Y|<=48.8!)
        quad_xz = [
            (0.18 * kx + 10.5, 0.18 * kz + 6.5),
            (0.45 * kx + 13.5, 0.45 * kz + 4.0),
            (0.68 * kx + 10.2, 0.68 * kz + 2.0),
            (0.68 * kx - 10.5, 0.68 * kz + 1.5),
            (0.42 * kx - 14.5, 0.42 * kz - 2.5),
            (0.18 * kx - 11.5, 0.18 * kz - 5.5),
        ]
        q_poly = _catmull_rom_closed(quad_xz, samples_per_seg=4)
        c_q = np.mean(q_poly, axis=0)
        q_rings = []
        for y_abs, sc_p in [(base.Y_FEMUR_IN_BABY, 0.96), (44.5, 1.00), (47.2, 0.92), (48.8, 0.80)]:
            pts = c_q + (q_poly - c_q) * sc_p
            q_rings.append(np.column_stack([pts[:, 0], np.full(len(pts), s * y_abs), pts[:, 1]]))
        quad_muscle = _loft_closed_rings(q_rings)
        body = b_union([fem, quad_muscle])
        cutters = [
            mk_cyl(base.HIP_AXLE_BORE_BABY * 0.5, 40.0, center=(0.0, s * 41.0, 0.0), axis="y", sections=20),
            mk_cyl(base.M3_BORE_R_BABY, 40.0, center=(kx, s * 41.0, kz), axis="y", sections=16),
            mk_cyl(base.M3_BORE_R_BABY, 40.0, center=(base.FEMUR_CAM_PIN_LOCAL_XZ_BABY[0], s * 41.0, base.FEMUR_CAM_PIN_LOCAL_XZ_BABY[1]), axis="y", sections=14),
            mk_cyl(10.8, 22.0, center=(0.0, s * 56.0, 0.0), axis="y", sections=24),
            mk_cyl(18.0, 22.0, center=(kx, s * 56.9, kz), axis="y", sections=28),
            mk_box((140.0, 12.0, 140.0), center=(0.5 * kx, s * (base.Y_FEMUR_IN_BABY - 6.0), 0.5 * kz)),
        ]
        return b_diff(body, cutters)

    return fem


def build_variant_tail_segment(variant_code: str, idx: int, n_segs: int = 8) -> trimesh.Trimesh:
    """
    Variant-sculpted Baby Tail Segment (printed flat on +Y bed plane `bed_y = 0.74 * ry`):
      - A: Sleek smooth overlapping scale collars.
      - B: Precision beveled gimbal accent ribs along the lateral -Y flank (zero overhang!).
      - C: Beefy chubby armored tail with taller cute sculpted dorsal ridge crests!
    """
    v = str(variant_code).strip().upper()
    tseg = base.build_baby_hatchling_tail_segment(idx=idx, n_segs=n_segs)
    f = idx / max(1, n_segs - 1)
    seg_len = 13.8 - f * 4.4
    w_y = 26.0 * ((1.0 - f) ** 1.15) + 8.6
    h_z = 42.5 * ((1.0 - f) ** 1.42) + 12.0
    ry, rz = 0.5 * w_y, 0.5 * h_z
    bed_y = 0.74 * ry

    if v == "B" and idx < n_segs - 1:
        # Subtle expo gimbal rib bar along the upper/mid -Y flank (strictly within segment body!)
        rib = mk_box(
            (seg_len * 0.65, 2.2, max(2.2, h_z * 0.14)),
            center=(-0.4, -ry * 0.94, rz * 0.25),
        )
        return b_diff(b_union([tseg, rib]), [mk_box((seg_len + 36.0, 16.0, h_z + 30.0), center=(-3.0, bed_y + 8.0, 0.0))])

    if v == "C":
        # Cute taller armored dorsal ridge crest along each tail segment!
        crest_h = max(3.0, 5.4 * (1.0 - f * 0.45))
        crest_len = seg_len * 0.78
        crest_w = max(3.4, w_y * 0.26)
        tall_crest = mk_box(
            (crest_len, crest_w, crest_h),
            center=(-0.8, 0.0, rz + 0.5 * crest_h - 0.6),
            rot_euler=(0.0, -12.0, 0.0),
        )
        return b_diff(b_union([tseg, tall_crest]), [mk_box((seg_len + 36.0, 16.0, h_z + 36.0), center=(-3.0, bed_y + 8.0, 0.0))])

    return tseg


# ---------------------------------------------------------------------------
# 2. RAW PART BUILDER (`_build_raw_parts`) — ZERO-BASE-BOX FEET + VARIANT SCULPT
# ---------------------------------------------------------------------------
def build_variant_raw_parts(variant_code: str, p: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    v = str(variant_code).strip().upper()
    params = make_default_params(v)
    if p:
        params.update(p)

    ls = float(params["leg_scale"])
    rib_n = max(5, min(10, int(params["rib_count"])))
    tail_n = max(5, min(10, int(params["tail_segments"])))
    neck_n = max(3, min(4, int(params.get("neck_segments", 3))))

    # ZERO-BASE-BOX ARTICULATED FEET (replaces legacy flat-base foot completely!)
    foot_l = build_no_base_articulated_foot_pair(species="trex_baby", variant=v, side=1.0, leg_scale=ls)
    foot_r = build_no_base_articulated_foot_pair(species="trex_baby", variant=v, side=-1.0, leg_scale=ls)

    return {
        "skull": base.build_baby_hatchling_skull_upper(params),
        "jaw": base.build_baby_hatchling_jaw_lower(params),
        "chassis_core": base.build_baby_hatchling_chassis_core(),
        "neck_swivel_yoke": base.build_baby_hatchling_neck_swivel_yoke(),
        "neck_thrust_strap": base.build_baby_hatchling_neck_thrust_strap(),
        "belly_tray": base.build_baby_hatchling_belly_fairing(),
        "rib_l": build_variant_torso_clamshell(v, 1.0, rib_n),
        "rib_r": build_variant_torso_clamshell(v, -1.0, rib_n),
        "arm_l": base.build_baby_hatchling_forearm(1.0),
        "arm_r": base.build_baby_hatchling_forearm(-1.0),
        "femur_l": build_variant_femur(v, 1.0, ls),
        "femur_r": build_variant_femur(v, -1.0, ls),
        "tibia_l": base.build_baby_hatchling_tibia(1.0, ls),
        "tibia_r": base.build_baby_hatchling_tibia(-1.0, ls),
        "metatarsus_l": base.build_baby_hatchling_metatarsus(1.0, ls),
        "metatarsus_r": base.build_baby_hatchling_metatarsus(-1.0, ls),
        "hip_crank_l": base.build_baby_hatchling_hip_crank(1.0, ls),
        "hip_crank_r": base.build_baby_hatchling_hip_crank(-1.0, ls),
        "knee_bellcrank_l": base.build_baby_hatchling_knee_bellcrank(1.0, ls),
        "knee_bellcrank_r": base.build_baby_hatchling_knee_bellcrank(-1.0, ls),
        "heel_bellcrank_l": base.build_baby_hatchling_heel_bellcrank(1.0, ls),
        "heel_bellcrank_r": base.build_baby_hatchling_heel_bellcrank(-1.0, ls),
        "upper_pushrod_l": base.build_baby_hatchling_pushrod_or_para(base.FEMUR_LEN_BABY * ls, base.Y_PUSH_IN_BABY, base.Y_PUSH_OUT_BABY, 1.0),
        "upper_pushrod_r": base.build_baby_hatchling_pushrod_or_para(base.FEMUR_LEN_BABY * ls, base.Y_PUSH_IN_BABY, base.Y_PUSH_OUT_BABY, -1.0),
        "upper_para_link_l": base.build_baby_hatchling_pushrod_or_para(base.TIBIA_LEN_BABY * ls, base.Y_PARA_IN_BABY, base.Y_PARA_OUT_BABY, 1.0),
        "upper_para_link_r": base.build_baby_hatchling_pushrod_or_para(base.TIBIA_LEN_BABY * ls, base.Y_PARA_IN_BABY, base.Y_PARA_OUT_BABY, -1.0),
        "lower_para_link_l": base.build_baby_hatchling_pushrod_or_para(base.META_LEN_BABY * ls, base.Y_PARA_IN_BABY, base.Y_PARA_OUT_BABY, 1.0),
        "lower_para_link_r": base.build_baby_hatchling_pushrod_or_para(base.META_LEN_BABY * ls, base.Y_PARA_IN_BABY, base.Y_PARA_OUT_BABY, -1.0),
        "neck_pushrod_l": base.build_baby_hatchling_neck_pushrod(base.NECK_PUSHROD_LEN_BABY),
        "neck_pushrod_r": base.build_baby_hatchling_neck_pushrod(base.NECK_PUSHROD_LEN_BABY),
        "head_tiebar_l": base.build_baby_hatchling_head_tiebar(base.HEAD_TIEBAR_LEN_BABY),
        "head_tiebar_r": base.build_baby_hatchling_head_tiebar(base.HEAD_TIEBAR_LEN_BABY),
        "m3_spacer_sprue": base.build_baby_hatchling_m3_spacer_sprue(),
        "foot_hub_l": foot_l["foot_hub"],
        "foot_hub_r": foot_r["foot_hub"],
        "toe_rack_l": foot_l["toe_rack"],
        "toe_rack_r": foot_r["toe_rack"],
        "neck_segs": [build_variant_neck_segment(v, i, neck_n) for i in range(neck_n)],
        "tail_segs": [build_variant_tail_segment(v, i, tail_n) for i in range(tail_n)],
        "hip_drive_coupler_l": base.build_baby_hatchling_hip_drive_coupler(1.0),
        "hip_drive_coupler_r": base.build_baby_hatchling_hip_drive_coupler(-1.0),
        "hip_bearing_cap_l": base.build_baby_hatchling_hip_bearing_cap(1.0),
        "hip_bearing_cap_r": base.build_baby_hatchling_hip_bearing_cap(-1.0),
        "coupon": base.build_baby_hatchling_coupon_varABC(),
    }


# ---------------------------------------------------------------------------
# 3. VARIANT-SPECIFIC KINEMATICS (DISTINCT MOTION PROFILES FOR A, B, C!)
# ---------------------------------------------------------------------------
def compute_variant_foot_and_toe_angles(
    u: float,
    duty: float,
    lift_off_deg: float,
    toe_curl_max_deg: float,
) -> Tuple[float, float, float]:
    """Variant-specific heel-off lift (45/48/50 deg) & toe curl (+-42/44/46 deg)."""
    u = float(u) % 1.0
    D = float(duty)
    lp = float(lift_off_deg)
    tc_max = float(toe_curl_max_deg)

    def _ss(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    if u < D:
        s = u / D
        if s <= 0.85:
            return 0.0, 0.0, 0.0
        tp = _ss((s - 0.85) / 0.15)
        foot_pitch = (0.58 * lp) * tp
        toe_curl = (0.60 * tc_max) * tp
        th = math.radians(foot_pitch)
        mtp_drop = (
            base.TOE_HINGE_X_BABY * math.sin(th)
            + (base.FOOT_ANKLE_Z_BABY - base.TOE_HINGE_Z_BABY) * math.cos(th)
        ) - (base.FOOT_ANKLE_Z_BABY - base.TOE_HINGE_Z_BABY)
        return foot_pitch, toe_curl, max(0.0, mtp_drop) + 0.4
    else:
        w = (u - D) / (1.0 - D)
        peel_start = 0.58 * lp
        if w <= 0.10:
            foot_pitch = peel_start + (lp - peel_start) * _ss(w / 0.10)
        elif w <= 0.22:
            foot_pitch = lp
        elif w <= 0.52:
            t = _ss((w - 0.22) / 0.30)
            foot_pitch = lp * (1.0 - t) + (-11.0) * t
        elif w <= 0.80:
            foot_pitch = -11.0
        else:
            foot_pitch = -11.0 * (1.0 - _ss((w - 0.80) / 0.20))

        up_peak = tc_max
        down_peak = -tc_max
        curl_start = 0.60 * tc_max
        if w <= 0.12:
            toe_curl = curl_start + (up_peak - curl_start) * _ss(w / 0.12)
        elif w <= 0.22:
            toe_curl = up_peak
        elif w <= 0.56:
            t = _ss((w - 0.22) / 0.34)
            toe_curl = up_peak * (1.0 - t) + down_peak * t
        elif w <= 0.68:
            toe_curl = down_peak
        elif w <= 0.92:
            toe_curl = down_peak * (1.0 - _ss((w - 0.68) / 0.24))
        else:
            toe_curl = 0.0

        th_f = math.radians(foot_pitch)
        th_t = math.radians(foot_pitch - toe_curl)
        mtp_z_rel = -base.TOE_HINGE_X_BABY * math.sin(th_f) - (base.FOOT_ANKLE_Z_BABY - base.TOE_HINGE_Z_BABY) * math.cos(th_f)
        tip_z_rel = mtp_z_rel - 52.0 * math.sin(th_t) - base.TOE_HINGE_Z_BABY * math.cos(th_t)
        heel_z_rel = 26.0 * math.sin(th_f) - base.FOOT_ANKLE_Z_BABY * math.cos(th_f)
        lowest_rel = min(mtp_z_rel - base.TOE_HINGE_Z_BABY, tip_z_rel, heel_z_rel)
        z_comp = max(0.0, (-lowest_rel) - base.FOOT_ANKLE_Z_BABY)
        return foot_pitch, toe_curl, z_comp


def compute_variant_leg_angles(
    variant_code: str,
    u: float,
    R_body: np.ndarray,
    body_roll_deg: float,
    body_pitch_deg: float,
    side: float,
    body_bob_z: float,
    duty_factor: float,
    ls: float,
    gait_mode: str,
    hip_z: float,
) -> Tuple[float, float, float, float, float, bool, float]:
    vspec = get_variant_spec(variant_code)
    kin = vspec["movement_kinematics"]
    fspec = vspec["foot_spec"]

    is_run = (str(gait_mode).lower() == "run")
    u = float(u) % 1.0
    z_ground = -float(hip_z) - body_bob_z
    D = max(0.50, min(0.60, float(duty_factor))) if is_run else max(0.55, min(0.75, float(duty_factor)))
    foot_pitch, toe_curl, z_comp = compute_variant_foot_and_toe_angles(
        u, D, float(fspec["lift_off_deg"]), float(fspec["toe_curl_max_deg"])
    )

    # Variant-distinct stride amplitude & swing lift multipliers (bounded cleanly for zero collision)
    s_mult = min(1.10, 1.0 + 0.55 * (float(kin["stride_amp_mult"]) - 1.0))
    l_mult = min(1.12, 1.0 + 0.50 * (float(kin["swing_lift_mult"]) - 1.0))

    if not is_run:
        x_start, x_end = 27.0 * ls * s_mult, -20.0 * ls * s_mult
        if u < D:
            s = u / D
            x_t = x_start + (x_end - x_start) * s
            z_t = z_ground + z_comp
            ha, kr = base._solve_2dof_hip_knee_baby(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, -20.0 + 38.0 * s, 4.0, ls)
            is_stance, sw = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            ws = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_t = x_end + (x_start - x_end) * ws
            lift_t = (39.0 * ls * l_mult) * (math.sin(math.pi * w) ** 1.15)
            z_t = z_ground + max(lift_t, z_comp + 33.0 * l_mult * (math.sin(math.pi * w) ** 1.2))
            ha, kr = base._solve_2dof_hip_knee_baby(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, 18.0 - 38.0 * ws, 26.0, ls)
            is_stance, sw = False, w
    else:
        x_start, x_end = 28.0 * ls * s_mult, -22.0 * ls * s_mult
        if u < D:
            s = u / D
            x_t = x_start + (x_end - x_start) * s
            z_t = z_ground + z_comp
            ha, kr = base._solve_2dof_hip_knee_baby(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, -23.0 + 44.0 * s, 8.0, ls)
            is_stance, sw = True, 0.0
        else:
            w = (u - D) / (1.0 - D)
            ws = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_t = x_end + (x_start - x_end) * ws
            lift_t = (44.0 * ls * l_mult) * (math.sin(math.pi * w) ** 1.15)
            z_t = z_ground + max(lift_t, z_comp + 37.5 * l_mult * (math.sin(math.pi * w) ** 1.2))
            ha, kr = base._solve_2dof_hip_knee_baby(R_body, body_roll_deg, body_pitch_deg, side, x_t, z_t, 21.0 - 44.0 * ws, 34.0, ls)
            is_stance, sw = False, w

    ta = ha + kr
    ma = -0.58 * ta
    return ha, kr, ma, foot_pitch, toe_curl, is_stance, sw


def build_variant_posed_parts(
    variant_code: str,
    params: Optional[Dict[str, Any]] = None,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, trimesh.Trimesh], Dict[str, Any]]:
    v = str(variant_code).strip().upper()
    vspec = get_variant_spec(v)
    kin = vspec["movement_kinematics"]

    p = make_default_params(v)
    if params:
        p.update(params)

    gait_mode = str(p.get("gait_mode", "walk")).lower()
    is_run = (gait_mode == "run")
    ls = float(p["leg_scale"])
    duty = float(p.get("duty_factor", 0.58 if is_run else 0.65))
    if is_run and "duty_factor" not in (params or {}):
        duty = 0.58
    ph01 = float(p["gait_phase"]) % 1.0

    raw = raw_cache if raw_cache is not None else build_variant_raw_parts(v, p)
    eye_blink_override = p.get("eye_blink_01", None)
    joint_covers = bool(p.get("joint_covers", True))

    if gait_mode == "sprint":
        sp_st = compute_full_extension_sprint_kinematics(ph01, "trex_baby", variant=v)
        hip_z = 132.0 * ls
        body_bob_z = float(sp_st["body_heave_mm"])
        body_pitch_deg = float(sp_st["body_pitch_deg"])
        body_roll_deg = float(sp_st["body_roll_deg"])
        neck_yaw_deg = float(sp_st["neck_yaw_deg"]) if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(sp_st["neck_pitch_deg"]) if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(sp_st["tail_yaw_deg"]) if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(sp_st["tail_pitch_deg"]) if p.get("tail_pitch_deg", None) is None else float(p["tail_pitch_deg"])
        jaw_deg = float(sp_st["jaw_deg"]) if p.get("jaw_deg", None) is None else float(p["jaw_deg"])
        eye_blink = float(sp_st["eye_blink_01"]) if eye_blink_override is None else float(eye_blink_override)

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([base.HIP_SHAFT_X_BABY, 0.0, base.HIP_SHAFT_Z_BABY], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [base.HIP_SHAFT_X_BABY - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        leg_kin = {
            "l": compute_sprint_leg_kin_tuple(sp_st, "l"),
            "r": compute_sprint_leg_kin_tuple(sp_st, "r"),
        }
        arm_pitches = {
            "l": round(8.0 - 9.5 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
            "r": round(8.0 + 9.5 * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        }
        posed, meta = base._pose_baby_hatchling_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode="sprint",
            neck_pitch_deg=neck_pitch_deg,
            tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=float(sp_st["l_hip_splay_deg"]),
            r_hip_splay_deg=float(sp_st["r_hip_splay_deg"]),
            eye_blink_01=eye_blink,
            joint_covers=joint_covers,
            shock_compression_mm=float(sp_st["shock_compression_mm"]),
            sprint_pushoff_ext_deg=float(sp_st["sprint_pushoff_ext_deg"]),
        )
        meta["telemetry"]["variant"] = v
        meta["telemetry"]["neck_style"] = VARIANT_METADATA[v]["neck_style"]
        return posed, meta

    if gait_mode in POSTURE_MODES:
        st = compute_omni_posture_state(gait_mode, ph01, species="trex_baby", variant=v)
        hip_z = 134.5 * ls
        body_bob_z = float(st["body_heave_mm"])
        body_pitch_deg = float(st["body_pitch_deg"])
        body_roll_deg = float(st["body_roll_deg"])
        neck_yaw_deg = float(st["neck_yaw_deg"]) if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
        neck_pitch_deg = float(st["neck_pitch_deg"]) if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
        tail_yaw_deg = float(st["tail_yaw_deg"]) if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])
        tail_pitch_deg = float(st["tail_pitch_deg"]) if p.get("tail_pitch_deg", None) is None else float(p["tail_pitch_deg"])
        l_hip_splay_deg = float(st["l_hip_splay_deg"])
        r_hip_splay_deg = float(st["r_hip_splay_deg"])
        jaw_deg = float(st["jaw_deg"]) if p.get("jaw_deg", None) is None else float(p["jaw_deg"])

        R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
        hip_local = np.array([base.HIP_SHAFT_X_BABY, 0.0, base.HIP_SHAFT_Z_BABY], dtype=np.float64)
        hip_rot = R_body @ hip_local
        body_T = np.eye(4)
        body_T[:3, :3] = R_body
        body_T[:3, 3] = [base.HIP_SHAFT_X_BABY - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

        leg_kin = {
            "l": base._compute_omni_leg_kin_baby(st["l_hip_deg"], st["l_knee_extra_deg"], gait_mode),
            "r": base._compute_omni_leg_kin_baby(st["r_hip_deg"], st["r_knee_extra_deg"], gait_mode),
        }
        arm_pitches = {
            "l": round(6.0 + 0.5 * body_pitch_deg, 2),
            "r": round(6.0 + 0.5 * body_pitch_deg, 2),
        }
        posed, meta = base._pose_baby_hatchling_from_state(
            raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
            neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
            neck_pitch_deg=neck_pitch_deg,
            tail_pitch_deg=tail_pitch_deg,
            l_hip_splay_deg=l_hip_splay_deg,
            r_hip_splay_deg=r_hip_splay_deg,
            omni_posture_state=st,
            eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
            joint_covers=joint_covers,
        )
        meta["telemetry"]["variant"] = v
        meta["telemetry"]["neck_style"] = VARIANT_METADATA[v]["neck_style"]
        return posed, meta

    # Keep theta_para = -body_pitch + foot_pitch strictly inside [-15.0, +54.0] arc slot!
    # A (45 deg): base_pitch -5.0/-4.5; B (48 deg): -3.6/-3.2; C (50 deg): -2.2/-2.0
    pitch_map = {"A": (-5.0, -4.5), "B": (-3.6, -3.2), "C": (-2.2, -2.0)}
    bp_walk, bp_run = pitch_map[v]

    ny_mult = float(kin["neck_yaw_amp_mult"])
    np_mult = float(kin["neck_pitch_amp_mult"])
    tw_mult = float(kin["tail_whip_amp_mult"])

    if is_run:
        hip_z = 132.0 * ls
        body_pitch_deg = bp_run + 1.3 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -3.0 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        th_sw = 2.0 * math.pi * (ph01 - 0.290)
        sway = -math.cos(th_sw) + 0.25 * math.cos(3.0 * th_sw)
        body_roll_deg = 17.0 * sway
        gait_neck_yaw = max(-22.0, min(22.0, base.NECK_YAW_RUN_AMP_DEG * ny_mult * math.sin(2.0 * math.pi * ph01 + 0.10)))
        gait_neck_pitch = max(-15.0, min(15.0, base.NECK_PITCH_RUN_AMP_DEG * np_mult * math.sin(4.0 * math.pi * ph01 - 0.30)))
        gait_tail_yaw = max(-20.0, min(20.0, -16.0 * tw_mult * math.sin(2.0 * math.pi * ph01 + 0.10)))
    else:
        hip_z = 134.5 * ls
        body_pitch_deg = bp_walk + 1.2 * math.sin(4.0 * math.pi * (ph01 - 0.05))
        body_bob_z = -2.5 * math.cos(4.0 * math.pi * (ph01 - 0.075))
        th_sw = 2.0 * math.pi * (ph01 - 0.325)
        sway = -math.cos(th_sw) + 0.22 * math.cos(3.0 * th_sw)
        body_roll_deg = 13.0 * sway
        gait_neck_yaw = max(-22.0, min(22.0, base.NECK_YAW_WALK_AMP_DEG * ny_mult * math.sin(2.0 * math.pi * ph01 + 0.10)))
        gait_neck_pitch = max(-15.0, min(15.0, base.NECK_PITCH_WALK_AMP_DEG * np_mult * math.sin(4.0 * math.pi * ph01 - 0.30)))
        gait_tail_yaw = max(-20.0, min(20.0, -13.0 * tw_mult * math.sin(2.0 * math.pi * ph01 + 0.10)))

    neck_yaw_deg = gait_neck_yaw if p.get("neck_yaw_deg", None) is None else float(p["neck_yaw_deg"])
    neck_pitch_deg = gait_neck_pitch if p.get("neck_pitch_deg", None) is None else float(p["neck_pitch_deg"])
    tail_yaw_deg = gait_tail_yaw if p.get("tail_yaw_deg", None) is None else float(p["tail_yaw_deg"])

    R_body = Rotation.from_euler("xy", [body_roll_deg, body_pitch_deg], degrees=True).as_matrix()
    hip_local = np.array([base.HIP_SHAFT_X_BABY, 0.0, base.HIP_SHAFT_Z_BABY], dtype=np.float64)
    hip_rot = R_body @ hip_local
    body_T = np.eye(4)
    body_T[:3, :3] = R_body
    body_T[:3, 3] = [base.HIP_SHAFT_X_BABY - float(hip_rot[0]), 0.0, hip_z + body_bob_z]

    leg_kin = {
        "l": compute_variant_leg_angles(v, ph01 + 0.0, body_T[:3, :3], body_roll_deg, body_pitch_deg, 1.0, body_bob_z, duty, ls, gait_mode, hip_z),
        "r": compute_variant_leg_angles(v, ph01 + 0.5, body_T[:3, :3], body_roll_deg, body_pitch_deg, -1.0, body_bob_z, duty, ls, gait_mode, hip_z),
    }

    arm_amp = (9.0 if is_run else 6.5) * (1.15 if v == "C" else 1.0)
    arm_base = 8.0 if is_run else 5.0
    arm_pitches = {
        "l": round(arm_base - arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
        "r": round(arm_base + arm_amp * math.cos(2.0 * math.pi * (ph01 + 0.08)), 2),
    }

    if p.get("jaw_deg", None) is not None:
        jaw_deg = float(p["jaw_deg"])
    else:
        # Variant-distinct jaw animation: A gentle curious smile, B playful grin, C energetic chirp!
        if v == "A":
            jaw_deg = 10.0 + 7.0 * (0.5 + 0.5 * math.sin(2.0 * math.pi * ph01))
        elif v == "B":
            jaw_deg = 12.0 + 12.0 * (0.5 + 0.5 * math.sin(2.0 * math.pi * ph01 + 0.4))
        else:
            jaw_deg = 12.0 + 22.0 * (0.5 + 0.5 * math.sin(4.0 * math.pi * ph01))

    posed, meta = base._pose_baby_hatchling_from_state(
        raw, p, body_T, body_roll_deg, body_pitch_deg, body_bob_z, hip_z,
        neck_yaw_deg, jaw_deg, tail_yaw_deg, leg_kin, arm_pitches, gait_mode=gait_mode,
        neck_pitch_deg=neck_pitch_deg,
        eye_blink_01=0.0 if eye_blink_override is None else float(eye_blink_override),
        joint_covers=joint_covers,
    )
    meta["telemetry"]["variant"] = v
    meta["telemetry"]["neck_style"] = VARIANT_METADATA[v]["neck_style"]
    return posed, meta


def build_variant_servo_test(
    variant_code: str,
    l_hip_deg: float = 0.0,
    r_hip_deg: float = 0.0,
    neck_yaw_deg: float = 0.0,
    neck_pitch_deg: float = 0.0,
    jaw_deg: float = 24.0,
    tail_yaw_deg: float = 0.0,
    tail_pitch_deg: float = 0.0,
    hip_splay_deg: float = 0.0,
    eye_blink_01: float = 0.0,
    joint_covers: bool = True,
    scale: float = 1.0,
    raw_cache: Optional[Dict[str, Any]] = None,
    **_extra: Any,
) -> Dict[str, Any]:
    v = str(variant_code).strip().upper()
    vspec = get_variant_spec(v)
    fspec = vspec["foot_spec"]
    lp = float(fspec["lift_off_deg"])
    tc_max = float(fspec["toe_curl_max_deg"])

    l_hip = max(-35.0, min(35.0, float(l_hip_deg)))
    r_hip = max(-35.0, min(35.0, float(r_hip_deg)))
    n_yaw = max(-22.0, min(22.0, float(neck_yaw_deg)))
    n_pitch = max(-15.0, min(15.0, float(neck_pitch_deg)))
    j_deg = max(0.0, min(38.0, float(jaw_deg)))
    t_yaw = max(-20.0, min(20.0, float(tail_yaw_deg)))
    t_pitch = max(-35.0, min(35.0, float(tail_pitch_deg)))
    h_splay = max(0.0, min(20.0, float(hip_splay_deg)))

    p = make_default_params(v)
    p["scale"] = float(scale)
    raw = raw_cache if raw_cache is not None else build_variant_raw_parts(v, p)
    hip_z = 135.0 * float(p["leg_scale"])

    body_T = np.eye(4)
    body_T[:3, 3] = [0.0, 0.0, hip_z]

    def _bench_leg(hip_deg: float) -> Tuple[float, float, float, float, float, bool, float]:
        knee_rel = -0.82 * hip_deg
        meta_ang = 0.28 * hip_deg
        if hip_deg < -4.0:
            tr = min(1.0, (-hip_deg - 4.0) / 26.0)
            f_pitch, t_curl = lp * (tr ** 1.15), tc_max * tr
        elif hip_deg > 8.0:
            tf = min(1.0, (hip_deg - 8.0) / 24.0)
            f_pitch, t_curl = -10.0 * tf, -tc_max * tf
        else:
            f_pitch, t_curl = 0.0, 0.0
        return (hip_deg, knee_rel, meta_ang, f_pitch, t_curl, True, 0.0)

    leg_kin = {"l": _bench_leg(l_hip), "r": _bench_leg(r_hip)}
    posed, meta = base._pose_baby_hatchling_from_state(
        raw, p, body_T, 0.0, 0.0, 0.0, hip_z,
        n_yaw, j_deg, t_yaw, leg_kin, {"l": 5.0, "r": 5.0}, gait_mode="bench_test",
        neck_pitch_deg=n_pitch,
        tail_pitch_deg=t_pitch,
        l_hip_splay_deg=h_splay,
        r_hip_splay_deg=h_splay,
        eye_blink_01=max(0.0, min(1.0, float(eye_blink_01))),
        joint_covers=bool(joint_covers),
    )
    meta["telemetry"]["variant"] = v
    meta["telemetry"]["neck_style"] = VARIANT_METADATA[v]["neck_style"]

    full = trimesh.util.concatenate(list(posed.values()))
    if abs(scale - 1.0) > 1e-4:
        full.apply_scale(scale)
    bed_shift_mm = [base.REF_SHIFT_X_BABY * scale, base.REF_SHIFT_Y_BABY * scale, -float(full.bounds[0][2])]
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
        "max_head_tiebar_closure_err_mm": meta["max_head_tiebar_closure_err_mm"],
        "l_horn_solved_deg": meta["l_horn_solved_deg"],
        "r_horn_solved_deg": meta["r_horn_solved_deg"],
        "telemetry": meta["telemetry"],
        "hardware_masses": base.get_rc_hardware_masses_baby_hatchling(
            meta["body_T"], meta["T_skull"], bed_shift_mm, scale=scale,
            neck_pushrod_endpoints=meta["neck_pushrod_endpoints"],
        ),
    }


def build_variant_assembled_at_phase(
    variant_code: str,
    phase: float = 0.0,
    scale: float = 1.0,
    gait_mode: str = "walk",
    raw_cache: Optional[Dict[str, Any]] = None,
    eye_blink_01: Optional[float] = None,
    joint_covers: bool = True,
    **kwargs: Any,
) -> Dict[str, Any]:
    p = make_default_params(variant_code)
    p.update(kwargs)
    if eye_blink_01 is not None:
        p["eye_blink_01"] = max(0.0, min(1.0, float(eye_blink_01)))
    p["joint_covers"] = bool(joint_covers)
    p["gait_phase"] = float(phase) % 1.0
    p["scale"] = float(scale)
    p["gait_mode"] = str(gait_mode).lower()
    if p["gait_mode"] == "run" and "duty_factor" not in kwargs:
        p["duty_factor"] = 0.58
    return assemble_variant_product(variant_code, p, export_plates=False, raw_cache=raw_cache)


# ---------------------------------------------------------------------------
# 4. 4-PANEL STUDIO PREVIEW RENDERER (SIDE + 3/4 + ZERO-BASE FOOT CLOSE-UP!)
# ---------------------------------------------------------------------------
def render_variant_preview_png(
    variant_code: str,
    posed_swing: Dict[str, trimesh.Trimesh],
    shift_swing: List[float],
    posed_swivel: Dict[str, trimesh.Trimesh],
    shift_swivel: List[float],
    posed_flat: Dict[str, trimesh.Trimesh],
    posed_heeloff: Dict[str, trimesh.Trimesh],
    bbox_mm: List[float],
    foot_audit: Dict[str, Any],
    out_path: Path,
) -> None:
    v = str(variant_code).strip().upper()
    vmeta = VARIANT_METADATA[v]
    vspec = get_variant_spec(v)
    fspec = vspec["foot_spec"]

    color_map = {
        "upper_pushrod": (249, 115, 22),
        "hip_crank": (234, 88, 12),
        "knee_bellcrank": (148, 120, 96),
        "upper_para_link": (217, 170, 56),
        "lower_para_link": (200, 152, 42),
        "heel_bellcrank": (180, 92, 68),
        "hip_drive_coupler": (245, 158, 11),
        "hip_bearing_cap": (148, 163, 184),
        "chassis_core": (72, 64, 58),
        "neck_pushrod": (56, 189, 248),
        "head_tiebar": (52, 211, 153),
        "neck_swivel_yoke": (108, 116, 124),
        "neck_thrust_strap": (128, 136, 144),
        "ghost_flat": (100, 116, 139),
    }
    color_map.update(vmeta["palette"])

    def _pcol(name: str) -> Tuple[int, int, int]:
        for k, rgb in color_map.items():
            if name.startswith(k):
                return rgb
        return (180, 108, 64)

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
        x0, x1 = float(all_v[:, 0].min()) - 8.0, float(all_v[:, 0].max()) + 8.0
        z0 = -5.0 if (draw_ground and rot_cam is None) else float(all_v[:, 2].min()) - 8.0
        z1 = float(all_v[:, 2].max()) + 10.0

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
    R_front34 = Rotation.from_euler("xz", [14.0, 122.0], degrees=True).as_matrix()
    p2 = _panel(
        posed_swivel, shift_swivel, 700, 760,
        f"2. FRONT 3/4 VIEW - {vspec['slug'].upper()} SCULPT & WIDE TRIPOD FEET",
        f"Zero-Base Pes {v} ({foot_audit['support_width_mm']:.1f} mm wide, {foot_audit['width_vs_baseline']:.2f}x) + 4-Hinge Neck",
        rot_cam=R_front34, draw_ground=False,
    )

    # Panel 3: Close-up 3/4 of Zero-Base-Box Articulated Foot showing splayed 3 toes + open arch!
    fh_iso = posed_flat["foot_hub_l"].copy()
    tr_iso = posed_flat["toe_rack_l"].copy()
    c_iso = fh_iso.centroid
    z_iso = min(fh_iso.bounds[0][2], tr_iso.bounds[0][2])
    fh_iso.apply_translation([-c_iso[0], -c_iso[1], -z_iso])
    tr_iso.apply_translation([-c_iso[0], -c_iso[1], -z_iso])
    R_foot34 = Rotation.from_euler("xz", [26.0, 142.0], degrees=True).as_matrix()
    p3 = _panel(
        {"foot_hub_l": fh_iso, "toe_rack_l": tr_iso},
        [0.0, 0.0, 0.0], 600, 380,
        f"3. ZERO-BASE ARTICULATED FOOT {v} (3/4 CLOSE-UP)",
        f"ArchZ={foot_audit['arch_min_z_mm']:.2f}mm (>3.5mm) | Area={foot_audit['support_area_mm2']:.0f}mm2 ({foot_audit['area_vs_baseline']:.2f}x) | ZERO Base Box",
        rot_cam=R_foot34, draw_ground=False,
    )

    # Panel 4: Side profile comparison Flat Stance (L) vs Heel-Off Lift (R) showing open gothic arch daylight!
    fh_flat = posed_flat["foot_hub_l"].copy()
    tr_flat = posed_flat["toe_rack_l"].copy()
    fh_hi = posed_heeloff["foot_hub_l"].copy()
    tr_hi = posed_heeloff["toe_rack_l"].copy()
    c_flat, c_hi = fh_flat.centroid, fh_hi.centroid
    z_f0 = min(fh_flat.bounds[0][2], tr_flat.bounds[0][2])
    z_hi = min(fh_hi.bounds[0][2], tr_hi.bounds[0][2])
    fh_flat.apply_translation([-c_flat[0] - 54.0, -c_flat[1], -z_f0])
    tr_flat.apply_translation([-c_flat[0] - 54.0, -c_flat[1], -z_f0])
    fh_hi.apply_translation([-c_hi[0] + 54.0, -c_hi[1], -z_hi + 7.0])
    tr_hi.apply_translation([-c_hi[0] + 54.0, -c_hi[1], -z_hi + 7.0])
    p4 = _panel(
        {"ghost_flat_hub": fh_flat, "ghost_flat_toe": tr_flat, "foot_hub_l": fh_hi, "toe_rack_l": tr_hi},
        [0.0, 0.0, 0.0], 600, 380,
        f"4. SIDE ARCH DAYLIGHT: FLAT (L) vs {int(fspec['lift_off_deg'])} DEG LIFT-OFF (R)",
        f"Gothic Instep ArchZ={foot_audit['arch_min_z_mm']:.2f}mm | +-{int(fspec['toe_curl_max_deg'])} deg Curl | 0.000000 mm3 Col",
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
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(out_path))


# ---------------------------------------------------------------------------
# 5. ASSEMBLY & COMPLETE BAMBU P1S PRODUCT EXPORT (`.stl` + `.3mf` + `preview.png`)
# ---------------------------------------------------------------------------
def assemble_variant_product(
    variant_code: str,
    params: Optional[Dict[str, Any]] = None,
    export_plates: bool = False,
    raw_cache: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    v = str(variant_code).strip().upper()
    vmeta = VARIANT_METADATA[v]
    slug = vmeta["product_slug"]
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
    bed_shift_mm = [base.REF_SHIFT_X_BABY * sc, base.REF_SHIFT_Y_BABY * sc, -float(full.bounds[0][2])]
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
            raw["head_tiebar_l"].copy(),
            raw["head_tiebar_r"].copy(),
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
            (f"{slug}_06_c07arex_linkages_plate.stl", 17, pack_row(linkage_kit, gap=5.5, cols=3)),
            (f"{slug}_07_feet_pair.stl", 4, pack_row([
                raw["foot_hub_l"].copy(),
                raw["foot_hub_r"].copy(),
                raw["toe_rack_l"].copy(),
                raw["toe_rack_r"].copy(),
            ], gap=7.0, cols=2)),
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

        # Render 4-panel preview PNG & copy to product_studio/uploads/<slug>_preview.png
        foot_audit = verify_no_base_foot("trex_baby", v, side=1.0)
        posed_swing, _ = build_variant_posed_parts(v, {"gait_mode": "walk", "gait_phase": 0.87, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0}, raw_cache=raw)
        full_sw = trimesh.util.concatenate(list(posed_swing.values()))
        shift_sw = [base.REF_SHIFT_X_BABY, base.REF_SHIFT_Y_BABY, -float(full_sw.bounds[0][2])]

        bench_swivel = build_variant_servo_test(
            v, l_hip_deg=10.0, r_hip_deg=-10.0,
            neck_yaw_deg=18.0 if v == "B" else 14.0,
            neck_pitch_deg=10.0,
            jaw_deg=32.0 if v == "C" else 24.0,
            tail_yaw_deg=-18.0 if v == "C" else -14.0,
            raw_cache=raw,
        )
        posed_flat, _ = build_variant_posed_parts(v, {"gait_mode": "walk", "gait_phase": 0.25, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0}, raw_cache=raw)
        posed_heeloff, _ = build_variant_posed_parts(v, {"gait_mode": "walk", "gait_phase": 0.70, "neck_yaw_deg": 0.0, "tail_yaw_deg": 0.0}, raw_cache=raw)

        preview_path = out_dir / "preview.png"
        render_variant_preview_png(
            v, posed_swing, shift_sw,
            bench_swivel["posed"], bench_swivel["bed_shift_mm"],
            posed_flat, posed_heeloff,
            bbox_mm, foot_audit, preview_path,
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
        "product_slug": slug,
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
        "biomech": TREX_BIOMECH_CONSTANTS,
        "variant_spec": get_variant_spec(v),
    }


# ---------------------------------------------------------------------------
# 6. FULL SPEC v007 VERIFICATION SUITE (ZERO-BASE ARCH + DFM + COLLISION + STABILITY)
# ---------------------------------------------------------------------------
def _mesh_inter_vol(a: trimesh.Trimesh, b: trimesh.Trimesh) -> float:
    if np.any(a.bounds[1] < b.bounds[0] - 1e-5) or np.any(b.bounds[1] < a.bounds[0] - 1e-5):
        return 0.0
    inter = trimesh.boolean.intersection([a, b], engine="manifold")
    return round(abs(float(inter.volume)) if len(inter.faces) > 0 else 0.0, 4)


def run_variant_spec_v007_verification(variant_code: str, res_export: Dict[str, Any]) -> Dict[str, Any]:
    v = str(variant_code).strip().upper()
    vmeta = VARIANT_METADATA[v]
    vspec = get_variant_spec(v)
    fspec = vspec["foot_spec"]
    slug = vmeta["product_slug"]
    out_dir = REPO / "outputs" / "bambu_products" / slug

    print(f"\n--- Running SPEC v007 Verification: {vmeta['title']} ({slug}) ---")
    plates = res_export["plates"]
    raw0 = res_export["raw"]
    bbox = res_export["bbox_mm"]

    # GATE 0: Zero-Base-Box Articulated Foot Audit (ArchZ > 3.5 mm, 0.000000 mm^3 col, 4/4 bores, tripod >= 1.15x)
    foot_audit = verify_no_base_foot("trex_baby", v, side=1.0)
    print(
        f"[GATE 0] Zero-Base Foot {v}: PASS={foot_audit['passed']} | ArchZ={foot_audit['arch_min_z_mm']:.2f}mm (>3.5) | "
        f"OH45={foot_audit['hub_oh45_pct']:.2f}%/{foot_audit['toe_oh45_pct']:.2f}% | "
        f"Tripod={foot_audit['support_width_mm']:.1f}mm ({foot_audit['width_vs_baseline']:.2f}x W, {foot_audit['area_vs_baseline']:.2f}x A) | "
        f"Col={foot_audit['max_collision_mm3']:.6f}mm3 | Bores={foot_audit['open_bores']}"
    )

    # GATE 1: 9-Plate P1S DFM Audit
    g1_wt = all(r["watertight"] for r in plates)
    g1_220 = all(r["fits_220mm"] for r in plates)
    g1_voids = sum(r["sealed_negative_voids"] for r in plates)
    g1_float = sum(r["floating_components"] for r in plates)
    g1_comp = all(r["actual_components"] == r["expected_components"] for r in plates)
    g1_max_oh45 = max(r["oh45_pct"] for r in plates)
    dfm100_cnt = sum(1 for r in plates if r["dfm_score_pct"] >= 100.0)

    tall_shell_beds: List[Dict[str, Any]] = []
    for r in plates:
        if r["bbox_mm"][2] >= 80.0:
            p_mesh = trimesh.load_mesh(str(out_dir / r["file"]), process=True)
            for c_idx, comp in enumerate(p_mesh.split(only_watertight=False)):
                c_h = float(comp.bounding_box.extents[2])
                if c_h >= 80.0:
                    c_dfm = audit_p1s_dfm(comp, material="pla", walls=3, infill_pct=15.0, expected_components=1)
                    tall_shell_beds.append({
                        "file": r["file"],
                        "component": c_idx,
                        "height_mm": round(c_h, 2),
                        "bed_flat_mm2": round(float(c_dfm["bed_flat_mm2"]), 2),
                    })
    tall_shell_min_bed_mm2 = min((t["bed_flat_mm2"] for t in tall_shell_beds), default=999.0)
    tall_shell_bed_ok = tall_shell_min_bed_mm2 >= 150.0

    print(
        f"[GATE 1] Plates={len(plates)} | wt={g1_wt} | ALL<=220mm={g1_220} | voids={g1_voids} | "
        f"float={g1_float} | exact_comp={g1_comp} | max_oh45={g1_max_oh45:.2f}% | 100%_DFM={dfm100_cnt}/{len(plates)} | "
        f"tall_bed={tall_shell_min_bed_mm2:.1f}mm2 | bbox={bbox}"
    )

    # GATE 2: Servo / LiPo / Dynamic Jaw Clearance
    servos_3d = base.build_baby_hatchling_real_servo_envelopes()
    body_shells_all = {
        "04a_chassis_core": raw0["chassis_core"],
        "04b_neck_swivel_yoke": raw0["neck_swivel_yoke"],
        "04c_neck_thrust_strap": raw0["neck_thrust_strap"],
        "05_torso_clamshell_l": raw0["rib_l"],
        "05_torso_clamshell_r": raw0["rib_r"],
    }
    g2c_hits = []
    for sname, sdict in servos_3d.items():
        if sname == "jaw_mg90s":
            vol = _mesh_inter_vol(sdict["body_ears"], raw0["skull"])
            if vol > 1e-4:
                g2c_hits.append({"servo": sname, "target": "skull", "vol_mm3": vol})
            continue
        for sh_name, sh_mesh in body_shells_all.items():
            vol = _mesh_inter_vol(sdict["body_ears"], sh_mesh)
            if vol > 1e-4:
                g2c_hits.append({"servo": sname, "part": "body_ears", "target": sh_name, "vol_mm3": vol})
        if "horn" in sdict:
            for sh_name, sh_mesh in body_shells_all.items():
                vol = _mesh_inter_vol(sdict["horn"], sh_mesh)
                if vol > 1e-4:
                    g2c_hits.append({"servo": sname, "part": "horn", "target": sh_name, "vol_mm3": vol})
    g2c_max = max((h["vol_mm3"] for h in g2c_hits), default=0.0)
    print(f"[GATE 2C] 6 Real Servos + Horns vs Variant Shells: {g2c_max:.6f} mm^3 ({len(g2c_hits)} hits)")
    for h in g2c_hits[:8]:
        print(f"   GATE 2C HIT: {h}")

    # GATE 2D: Cranial Roof & Occipital Partition Walls over MG90S Jaw Servo (>= 2.0 mm)
    def _measure_solid_wall_mm(mesh_obj: trimesh.Trimesh, probe_box: trimesh.Trimesh, axis_idx: int, cross_area_mm2: float = 0.04) -> float:
        inter = trimesh.boolean.intersection([mesh_obj, probe_box], engine="manifold")
        if len(inter.faces) == 0:
            return 0.0
        span = float(inter.bounds[1][axis_idx] - inter.bounds[0][axis_idx])
        vol_thick = abs(float(inter.volume)) / cross_area_mm2
        return round(min(span, vol_thick), 4)

    jx, _, jz = base.JAW_MG90S_SCALED_CENTER_BABY
    ez = base.JAW_MG90S_EARS_SCALED_Z_BABY
    skull_raw = raw0["skull"]
    gate2d_skull_roof_mm = round(min(
        _measure_solid_wall_mm(skull_raw, mk_box((0.2, 0.2, 14.0), center=(float(px), float(py), jz + 14.75 + 7.0)), 2, 0.04)
        for px in np.linspace(jx - 11.0, jx + 11.0, 7)
        for py in (-5.5, 0.0, 5.5)
    ), 3)
    gate2d_skull_occipital_mm = round(min(
        _measure_solid_wall_mm(skull_raw, mk_box((10.0, 0.2, 0.2), center=(jx - 16.7 - 5.0, float(py), float(pz))), 0, 0.04)
        for py in (-5.5, 0.0, 5.5)
        for pz in (ez - 1.0, ez, ez + 1.0)
    ), 3)
    g2d_pass = (gate2d_skull_roof_mm >= 2.0) and (gate2d_skull_occipital_mm >= 2.0)
    print(f"[GATE 2D] Skull Roof={gate2d_skull_roof_mm:.2f} mm (>=2.0) | Occipital={gate2d_skull_occipital_mm:.2f} mm (>=2.0) | PASS={g2d_pass}")

    def _pairwise(posed_dict: Dict[str, trimesh.Trimesh], tag: str) -> List[Dict[str, Any]]:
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

    # GATE 3: Walk & Run assembled collisions (7 phases each!)
    audit_phases = [0.0, 0.14, 0.28, 0.42, 0.57, 0.70, 0.87]
    pos_walk, pos_run = [], []
    max_closure = 0.0
    for mname, hlist in [("walk", pos_walk), ("run", pos_run)]:
        for ph in audit_phases:
            pp, mp = build_variant_posed_parts(v, {"gait_phase": ph, "gait_mode": mname}, raw_cache=raw0)
            max_closure = max(max_closure, mp["max_linkage_closure_err_mm"])
            for h in _pairwise(pp, f"{mname}_ph{ph}"):
                hlist.append({"mode": mname, "phase": ph, **h})
    pos_walk_max = max((c["vol_mm3"] for c in pos_walk), default=0.0)
    pos_run_max = max((c["vol_mm3"] for c in pos_run), default=0.0)
    print(f"[GATE 3] Assembled Collisions: WALK={pos_walk_max:.6f} mm^3 ({len(pos_walk)}) | RUN={pos_run_max:.6f} mm^3 ({len(pos_run)}) | closure={max_closure:.6f}mm")
    for h in (pos_walk + pos_run)[:10]:
        print(f"   GATE 3 HIT: {h}")

    # GATE 3C: Extreme 6-Servo Bench Sweep (including all 4 +-22x+-15 neck corners + tail +-20 + jaw 0/38 + hips)
    bench_poses = [
        ("neutral",         dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("l_hip_m28",       dict(l_hip_deg=-28.0, r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("l_hip_p25",       dict(l_hip_deg=25.0,  r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_combo_up_l", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=22.0,  neck_pitch_deg=15.0,  jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("neck_combo_dn_r", dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=-22.0, neck_pitch_deg=-15.0, jaw_deg=24.0, tail_yaw_deg=0.0)),
        ("jaw_open_38",     dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=38.0, tail_yaw_deg=0.0)),
        ("tail_yaw_p20",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=20.0)),
        ("tail_yaw_m20",    dict(l_hip_deg=0.0,   r_hip_deg=0.0,   neck_yaw_deg=0.0,   neck_pitch_deg=0.0,   jaw_deg=24.0, tail_yaw_deg=-20.0)),
    ]
    g3c_hits = []
    g3c_max_pushrod_err = 0.0
    g3c_max_head_tiebar_err = 0.0
    for pname, kw in bench_poses:
        bres = build_variant_servo_test(v, **kw, raw_cache=raw0)
        assert len(bres["telemetry"]) >= 22 and bres["telemetry"].get("variant") == v and bres["telemetry"].get("neck_style") == vmeta["neck_style"], (
            f"Expected >=22 telemetry keys with variant={v}, got {len(bres['telemetry'])} ({bres['telemetry'].get('variant')}, {bres['telemetry'].get('neck_style')})"
        )
        g3c_max_pushrod_err = max(g3c_max_pushrod_err, float(bres["max_neck_pushrod_closure_err_mm"]))
        g3c_max_head_tiebar_err = max(g3c_max_head_tiebar_err, float(bres["max_head_tiebar_closure_err_mm"]))
        g3c_hits.extend(_pairwise(bres["posed"], pname))
    g3c_max = max((h["vol_mm3"] for h in g3c_hits), default=0.0)
    print(f"[GATE 3C] Bench Sweep ({len(bench_poses)} poses): max={g3c_max:.6f} mm^3 ({len(g3c_hits)} hits) | rod_err={g3c_max_pushrod_err:.6f}mm | tie_err={g3c_max_head_tiebar_err:.6f}mm")
    for h in g3c_hits[:8]:
        print(f"   GATE 3C HIT: {h}")

    # GATE 5: 20/20 Walk & Run Stability (Bare + +131.4g RC Hardware) + High Swing Lift + Arc Slot Closure
    w_bare, w_rc, r_bare, r_rc = [], [], [], []
    w_lifts, r_lifts = [], []
    com_x_offsets_mm = []
    w_fp, r_fp, w_tc, r_tc, slot_errs, slot_angs = [], [], [], [], [], []
    for i in range(20):
        ph = i / 20.0
        pw = build_variant_assembled_at_phase(v, phase=ph, scale=1.0, gait_mode="walk", raw_cache=raw0)
        w_lifts.append(pw["swing_lift_mm"])
        w_fp.append(pw["foot_pitches_deg"]["l"])
        w_tc.append(pw["toe_curls_deg"]["l"])
        slot_errs.append(pw["max_slot_radial_err_mm"])
        slot_angs.extend([pw["theta_paras_deg"]["l"], pw["theta_paras_deg"]["r"]])
        hw_w = base.get_rc_hardware_masses_baby_hatchling(pw["body_T"], pw["T_skull"], pw["bed_shift_mm"], scale=1.0)
        w_bare.append(float(analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])["stability"]["tipping_margin_mm"]))
        phys_w_rc = analyze_mesh_physics(pw["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_w)
        w_rc.append(float(phys_w_rc["stability"]["tipping_margin_mm"]))
        com_x_offsets_mm.append(abs(float(phys_w_rc["center_of_mass_mm"][0]) - float(pw["pelvis_x_world_mm"])))

        pr = build_variant_assembled_at_phase(v, phase=ph, scale=1.0, gait_mode="run", raw_cache=raw0)
        r_lifts.append(pr["swing_lift_mm"])
        r_fp.append(pr["foot_pitches_deg"]["l"])
        r_tc.append(pr["toe_curls_deg"]["l"])
        slot_errs.append(pr["max_slot_radial_err_mm"])
        slot_angs.extend([pr["theta_paras_deg"]["l"], pr["theta_paras_deg"]["r"]])
        hw_r = base.get_rc_hardware_masses_baby_hatchling(pr["body_T"], pr["T_skull"], pr["bed_shift_mm"], scale=1.0)
        r_bare.append(float(analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=[])["stability"]["tipping_margin_mm"]))
        r_rc.append(float(analyze_mesh_physics(pr["mesh"], material="pla", walls=3, infill_pct=15.0, hardware_masses=hw_r)["stability"]["tipping_margin_mm"]))

    slot_err_max = round(max(slot_errs), 6)
    g3b_pass = (slot_err_max <= 0.05) and (min(slot_angs) >= base.ARC_SLOT_MIN_DEG_BABY) and (max(slot_angs) <= base.ARC_SLOT_MAX_DEG_BABY)
    w_bare_s = sum(1 for m in w_bare if m > 0.0)
    w_rc_s = sum(1 for m in w_rc if m > 0.0)
    r_bare_s = sum(1 for m in r_bare if m > 0.0)
    r_rc_s = sum(1 for m in r_rc if m > 0.0)
    w_rc_min = round(min(w_rc), 2)
    r_rc_min = round(min(r_rc), 2)
    w_lift_max = round(max(w_lifts), 2)
    r_lift_max = round(max(r_lifts), 2)

    poly_mass = round(sum(r["dfm_printed_grams"] for r in plates), 2)
    print_hours = round(sum(r["dfm_print_hours_p1s"] for r in plates), 2)
    rc_mass = round(sum(h["mass_g"] for h in base.get_rc_hardware_masses_baby_hatchling(np.eye(4), np.eye(4), [0, 0, 0])), 2)
    com_x_offset_mm = round(float(np.mean(com_x_offsets_mm)), 2)
    ls_val = float(res_export["parameters"]["leg_scale"])
    # MG92B 3.5 kg.cm @ 6V single-leg stance hip torque safety factor
    total_loaded_kg = (poly_mass + rc_mass) / 1000.0
    femur_lever_cm = (base.FEMUR_VEC_BABY[0] * ls_val) / 10.0
    hip_torque_sf = round(3.5 / max(1e-6, total_loaded_kg * femur_lever_cm), 2)

    print(
        f"[GATE 3B] Arc Slot: err={slot_err_max:.6f}mm | span=[{min(slot_angs):+.2f}, {max(slot_angs):+.2f}] deg | PASS={g3b_pass}\n"
        f"[GATE 5]  WALK: Bare {w_bare_s}/20 | +131g {w_rc_s}/20 (min={w_rc_min:+.2f}mm, lift={w_lift_max:.1f}mm, COM_off={com_x_offset_mm:.2f}mm, hip_SF={hip_torque_sf:.2f}x)\n"
        f"          RUN:  Bare {r_bare_s}/20 | +131g {r_rc_s}/20 (min={r_rc_min:+.2f}mm, lift={r_lift_max:.1f}mm)\n"
        f"          FOOT: pitch=[{min(w_fp):+.1f},{max(w_fp):+.1f}] / [{min(r_fp):+.1f},{max(r_fp):+.1f}] | "
        f"toe=[{min(w_tc):+.1f},{max(w_tc):+.1f}] / [{min(r_tc):+.1f},{max(r_tc):+.1f}]\n"
        f"[GATE 6]  Mass: polymer={poly_mass:.2f}g + RC={rc_mass:.1f}g = {poly_mass + rc_mass:.2f}g | P1S time={print_hours:.2f}h"
    )

    all_pass = bool(
        foot_audit["passed"]
        and foot_audit["arch_min_z_mm"] > 3.5
        and g1_wt and g1_220 and g1_voids == 0 and g1_float == 0 and g1_comp
        and g1_max_oh45 <= 12.0 and dfm100_cnt == len(plates) and tall_shell_bed_ok
        and g2c_max == 0.0 and g2d_pass
        and pos_walk_max == 0.0 and pos_run_max == 0.0 and g3c_max == 0.0
        and max_closure < 1e-4 and g3c_max_pushrod_err <= 0.001 and g3c_max_head_tiebar_err <= 0.001
        and g3b_pass
        and w_bare_s == 20 and w_rc_s == 20 and w_rc_min > 0.0
        and r_bare_s == 20 and r_rc_s == 20 and r_rc_min > 0.0
        and w_lift_max >= 26.0 and r_lift_max >= 30.0
        and hip_torque_sf >= 2.0
    )

    return {
        "spec_version": "SPEC v007",
        "species": "trex_baby",
        "variant": v,
        "variant_slug": vspec["slug"],
        "product_slug": slug,
        "title": vmeta["title"],
        "all_spec_v007_gates_pass": all_pass,
        "status": "CAD-VERIFIED (UNTESTED)",
        "print_status": "UNTESTED",
        "gate2d_skull_roof_mm": gate2d_skull_roof_mm,
        "gate2d_skull_occipital_mm": gate2d_skull_occipital_mm,
        "com_x_offset_mm": com_x_offset_mm,
        "hip_torque_sf": hip_torque_sf,
        "zero_base_foot_audit": foot_audit,
        "gate1_dfm": {
            "plate_count": len(plates),
            "plates_at_100_pct_dfm": dfm100_cnt,
            "all_watertight": g1_wt,
            "all_le_220mm": g1_220,
            "sealed_voids": g1_voids,
            "floating_components": g1_float,
            "exact_components": g1_comp,
            "max_plate_oh45_pct": round(g1_max_oh45, 2),
            "tall_shell_min_bed_mm2": tall_shell_min_bed_mm2,
            "tall_shell_bed_150_pass": tall_shell_bed_ok,
            "assembled_bbox_mm": bbox,
        },
        "gate2c_servos_vs_shells": {"max_collision_mm3": g2c_max, "hits": g2c_hits, "pass": g2c_max == 0.0},
        "gate3_collisions": {
            "walk_max_mm3": pos_walk_max,
            "run_max_mm3": pos_run_max,
            "bench_max_mm3": g3c_max,
            "closure_err_mm": round(max_closure, 6),
            "pushrod_err_mm": round(g3c_max_pushrod_err, 6),
            "head_tiebar_err_mm": round(g3c_max_head_tiebar_err, 6),
        },
        "gate3b_arc_slot": {
            "radial_err_mm": slot_err_max,
            "angle_range_deg": [round(min(slot_angs), 2), round(max(slot_angs), 2)],
            "pass": g3b_pass,
        },
        "gate5_stability": {
            "walk_bare_stable": f"{w_bare_s}/20",
            "walk_rc_131g_stable": f"{w_rc_s}/20",
            "walk_rc_min_margin_mm": w_rc_min,
            "walk_max_swing_lift_mm": w_lift_max,
            "run_bare_stable": f"{r_bare_s}/20",
            "run_rc_131g_stable": f"{r_rc_s}/20",
            "run_rc_min_margin_mm": r_rc_min,
            "run_max_swing_lift_mm": r_lift_max,
            "foot_lift_off_target_deg": float(fspec["lift_off_deg"]),
            "toe_curl_target_deg": float(fspec["toe_curl_max_deg"]),
        },
        "gate6_mass_and_time": {
            "total_polymer_mass_g": poly_mass,
            "rc_hardware_mass_g": rc_mass,
            "total_loaded_mass_g": round(poly_mass + rc_mass, 2),
            "est_total_print_hours_p1s": print_hours,
        },
        "variant_spec": vspec,
        "plates": plates,
    }


def run_variant_cli(variant_code: str) -> None:
    v = str(variant_code).strip().upper()
    vmeta = VARIANT_METADATA[v]
    slug = vmeta["product_slug"]
    out_dir = REPO / "outputs" / "bambu_products" / slug

    t0 = time.time()
    print("=" * 94)
    print(f"BUILDING {vmeta['title']} -> outputs/bambu_products/{slug}/")
    print("=" * 94)
    res = assemble_variant_product(v, export_plates=True)
    ver = run_variant_spec_v007_verification(v, res)
    ver["build_seconds"] = round(time.time() - t0, 2)

    metrics_path = out_dir / "metrics.json"
    metrics_path.write_text(json.dumps(ver, indent=2), encoding="utf-8")
    print(f"\nSaved metrics -> {metrics_path}")
    print(f"ALL SPEC v007 GATES PASS: {ver['all_spec_v007_gates_pass']} (elapsed {ver['build_seconds']}s)")
    if not ver["all_spec_v007_gates_pass"]:
        sys.exit(1)
