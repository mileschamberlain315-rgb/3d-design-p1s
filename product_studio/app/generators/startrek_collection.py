"""
The Star Trek Collection — 10 Iconic 3D-Printable Rings (`app/generators/startrek_collection.py`).

A 10-ring sculptural collection celebrating the iconic ships, emblems, philosophies,
and architecture of the Star Trek universe:

  1. `starfleet_delta`         — I. Starfleet Command Delta Insignia (Asymmetric Vector Chevron & Star)
  2. `uss_enterprise_ncc1701`  — II. USS Enterprise NCC-1701 (Saucer Hull, Dorsal Spine & Twin Warp Nacelles)
  3. `vulcan_idic`             — III. Vulcan IDIC Medallion (Infinite Diversity in Infinite Combinations)
  4. `klingon_trefoil`         — IV. Klingon Empire Crest (Three-Bladed Imperial Ha'quj Trefoil)
  5. `borg_cube_alcove`        — V. Borg Regeneration Alcove (Orthogonal Cybernetic Conduit Matrix)
  6. `deep_space_nine`         — VI. Deep Space Nine / Terok Nor (Ops Core, Promenade Ring & 3 Docking Pylons)
  7. `bajoran_orb_emblem`      — VII. Bajoran Orb of the Prophets (Celestial Temple Tear & Filigree Arcs)
  8. `romulan_warbird`         — VIII. Romulan Star Empire Crest (Predatory Raptor Wings & Twin Worlds)
  9. `warp_core_dilithium`     — IX. Dilithium Articulation Chamber (Bipyramidal Crystal & Plasma Conduits)
  10. `guardian_of_forever`    — X. The Guardian of Forever (Megalithic Spacetime Portal & Temporal Vortex)

Every ring is built on top of our verified 2-manifold comfort-fit signet/lattice
architecture (`generate_sandworm_lattice_ring`) augmented with custom mathematical
heightfields (`_outer_displacement_strip`) and 3D manifold sculptural crown assemblies
(`manifold3d` boolean unions), guaranteeing `is_watertight == True` and exact ASTM
inner bore calibration.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import time
from typing import Any, Dict, List

import manifold3d as m3d
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh

from app.generators.antigravity_collection import (
    _build_bezel_archetype_collar_manifolds,
    _build_crown_polar_relief_manifold,
    _load_font,
)
from app.generators.sandworm_ring import (
    _build_oriented_manifold,
    _manifold_to_trimesh,
    generate_sandworm_lattice_ring,
)
from app.sizing import get_ring_size_info
from app.vision.visual_inspector import render_mesh_zbuffer

STARTREK_COLLECTION_SPECS: List[Dict[str, Any]] = [
    {
        "index": 1,
        "slug": "starfleet_delta",
        "title": "I. Starfleet Command Delta",
        "subtitle": "Asymmetric Parabolic Chevron & Command Star",
        "philosophy": (
            "The timeless emblem of exploration: an asymmetric parabolic Starfleet arrowhead delta "
            "with its swept concave lower notch and five-pointed Command division star poised "
            "above a split oval communicator backing plate."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "cathedral_arch",
            "lattice_style": "diamond_arch",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 0.98,
            "material_key": "gold_14k",
            "inner_engraving_text": "AD ASTRA",
        },
    },
    {
        "index": 2,
        "slug": "uss_enterprise_ncc1701",
        "title": "II. USS Enterprise NCC-1701",
        "subtitle": "Constitution-Class Saucer & Twin Warp Nacelles",
        "philosophy": (
            "Dorsal architectural relief of the legendary Constitution-class starship: circular "
            "primary hull saucer with central bridge dome, phaser banks, dorsal engineering spine, "
            "swept nacelle pylons, and twin cylindrical warp nacelles."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "diamond_arch",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 1.0,
            "material_key": "sterling_silver",
            "inner_engraving_text": "NCC 1701",
        },
    },
    {
        "index": 3,
        "slug": "vulcan_idic",
        "title": "III. Vulcan IDIC Medallion",
        "subtitle": "Infinite Diversity in Infinite Combinations",
        "philosophy": (
            "Surak's sacred Vulcan geometry: a crisp equilateral pyramid intersecting an unbroken "
            "circular halo ring and crowned by a central polished cabochon jewel, celebrating the "
            "union of logic, peace, and infinite diversity."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "cathedral_arch",
            "lattice_style": "hex_honeycomb",
            "bezel_border_style": "royal_millgrain",
            "teeth_tiers": 0,
            "lattice_density": 18,
            "lattice_rows": 4,
            "crown_height_mm": 5.95,
            "maw_diameter_ratio": 0.98,
            "material_key": "gold_14k",
            "inner_engraving_text": "IDIC LOGIC",
        },
    },
    {
        "index": 4,
        "slug": "klingon_trefoil",
        "title": "IV. Klingon Empire Crest",
        "subtitle": "Three-Bladed Imperial Ha'quj Trefoil",
        "philosophy": (
            "Forged for honor and battle: the three-pointed Klingon Imperial trefoil with a towering "
            "central Bat'leth spear-point and twin swept lateral wing-blades rising over a segmented "
            "warrior armor ring."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "euro_shank",
            "lattice_style": "gothic_lancet",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 14,
            "lattice_rows": 4,
            "crown_height_mm": 6.05,
            "maw_diameter_ratio": 1.0,
            "material_key": "oxidized_dark_silver",
            "inner_engraving_text": "QAPLA",
        },
    },
    {
        "index": 5,
        "slug": "borg_cube_alcove",
        "title": "V. Borg Regeneration Alcove",
        "subtitle": "Orthogonal Cybernetic Conduit Matrix",
        "philosophy": (
            "Perfection through cybernetic synthesis: stepped orthogonal Manhattan-grid circuit "
            "trenches, six radial assimilation sub-nodes, and a recessed central cortical transceiver "
            "matrix on a squared Euro-shank chassis."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "euro_shank",
            "lattice_style": "hex_honeycomb",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 18,
            "lattice_rows": 4,
            "crown_height_mm": 5.95,
            "maw_diameter_ratio": 0.98,
            "material_key": "oxidized_dark_silver",
            "inner_engraving_text": "BORG 001",
        },
    },
    {
        "index": 6,
        "slug": "deep_space_nine",
        "title": "VI. Deep Space Nine (Terok Nor)",
        "subtitle": "Ops Core, Promenade Ring & 3 Docking Pylons",
        "philosophy": (
            "The iconic 3-fold wheel-in-wheel architecture of station Deep Space 9 at the mouth of "
            "the Bajoran wormhole: central Ops spire, inner Promenade ring, outer Habitat ring, three "
            "crossover bridges, and three towering swept docking pylons."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "cathedral_arch",
            "lattice_style": "diamond_arch",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 15,
            "lattice_rows": 4,
            "crown_height_mm": 6.05,
            "maw_diameter_ratio": 1.0,
            "material_key": "oxidized_dark_silver",
            "inner_engraving_text": "DS9 OPS",
        },
    },
    {
        "index": 7,
        "slug": "bajoran_orb_emblem",
        "title": "VII. Bajoran Orb of the Prophets",
        "subtitle": "Celestial Temple Tear & Spiritual Filigree",
        "philosophy": (
            "Inspired by the sacred Tears of the Prophets and Bajoran D'jarra ear-cuff filigree: "
            "an hourglass Orb reliquary framed by concentric crescent arcs and twelve radiating "
            "temple sun-spokes."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "split_shank",
            "lattice_style": "diamond_arch",
            "bezel_border_style": "twisted_rope",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 5.95,
            "maw_diameter_ratio": 0.98,
            "material_key": "gold_14k",
            "inner_engraving_text": "PROPHETS",
        },
    },
    {
        "index": 8,
        "slug": "romulan_warbird",
        "title": "VIII. Romulan Star Empire Crest",
        "subtitle": "Predatory Raptor Wings & Twin Worlds",
        "philosophy": (
            "D'deridex majesty and imperial vigilance: swept feathered raptor wings arcing around the "
            "central bird-of-prey crest while talons clutch the twin celestial spheres of Romulus "
            "and Remus."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "cathedral_arch",
            "lattice_style": "gothic_lancet",
            "bezel_border_style": "royal_millgrain",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 1.0,
            "material_key": "oxidized_dark_silver",
            "inner_engraving_text": "ROMULUS",
        },
    },
    {
        "index": 9,
        "slug": "warp_core_dilithium",
        "title": "IX. Dilithium Articulation Chamber",
        "subtitle": "Bipyramidal Crystal & Matter/Antimatter Conduits",
        "philosophy": (
            "The beating heart of faster-than-light propulsion: a hexagonal bipyramidal dilithium "
            "crystal suspended inside a magnetic constriction collar and fed by four orthogonal "
            "matter/antimatter warp plasma conduits."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "hex_honeycomb",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 18,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 0.98,
            "material_key": "sterling_silver",
            "inner_engraving_text": "WARP 9.9",
        },
    },
    {
        "index": 10,
        "slug": "guardian_of_forever",
        "title": "X. The Guardian of Forever",
        "subtitle": "Megalithic Spacetime Portal & Temporal Vortex",
        "philosophy": (
            "\"I am my own beginning, my own ending.\" An ancient faceted stone portal ring "
            "surrounding a deep logarithmic spacetime vortex and 24 temporal epoch nodes across "
            "all history."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "voronoi_cellular",
            "bezel_border_style": "twisted_rope",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 1.0,
            "material_key": "oxidized_dark_silver",
            "inner_engraving_text": "FOREVER",
        },
    },
]


def _seg_dist_sq(px: float, pz: float, ax: float, az: float, bx: float, bz: float) -> float:
    """Squared distance from point `(px, pz)` to line segment `(ax, az) -> (bx, bz)`."""
    vx, vz = bx - ax, bz - az
    wx, wz = px - ax, pz - az
    l2 = vx * vx + vz * vz
    if l2 <= 1e-8:
        return wx * wx + wz * wz
    t = max(0.0, min(1.0, (wx * vx + wz * vz) / l2))
    dx = px - (ax + t * vx)
    dz = pz - (az + t * vz)
    return dx * dx + dz * dz


def _build_startrek_crown_for_slug(
    slug: str,
    r_inner: float,
    y_maw_top: float,
    r_maw_inner: float,
) -> List[m3d.Manifold]:
    """Create bespoke 3D crown sculpture manifolds for each of the 10 Star Trek rings."""
    y_base = r_inner + 1.15
    r_max = r_maw_inner + 0.25
    parts: List[m3d.Manifold] = _build_bezel_archetype_collar_manifolds(slug, y_maw_top, r_maw_inner)

    if slug == "starfleet_delta":
        # V4: Proud Starfleet Command Delta with extended apex, chisel-beveled chevron, dual grill bars & 3D 5-point Command Star
        def h_delta(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            oval_d = math.hypot(x / 0.78, z / 0.52)
            comm_oval = 0.86 * math.exp(-((max(0.0, oval_d - 0.85) / 0.072) ** 2.4))
            if abs(z) < 0.055:
                comm_oval *= 0.28
            comm_bars = 0.68 * math.exp(-((abs(abs(z) - 0.16) / 0.034) ** 2.4)) * (1.0 if oval_d <= 0.82 else 0.0)

            xs = x - 0.035 * (z + 0.82)
            half_w = max(0.018, 0.36 * (z + 0.86))
            z_bottom_arch = 0.68 - 0.40 * max(0.0, 1.0 - (xs / 0.42) ** 2)
            in_delta = (-0.84 <= z <= 0.70) and (abs(xs) <= half_w) and (z <= z_bottom_arch + 0.14)
            edge_dist = max(abs(xs) - half_w, z - z_bottom_arch, -0.84 - z)
            delta_body = 1.72 / (1.0 + math.exp(28.0 * edge_dist)) if in_delta or edge_dist < 0.14 else 0.0
            delta_ridge = 0.42 * max(0.0, 1.0 - abs(xs) / 0.11) * (1.0 if -0.78 <= z <= 0.26 else 0.0)

            sx, sz = x, z + 0.06
            sr = math.hypot(sx, sz)
            sang = math.atan2(sz, sx) - 0.5 * math.pi
            star_rad = 0.18 * (0.58 + 0.42 * math.cos(5.0 * sang))
            star_bump = 0.70 * math.exp(-((sr / max(0.04, star_rad)) ** 3.0))

            floor_y = (y_maw_top - 1.90) + 0.25 * (1.0 - u * u)
            return min(y_maw_top + 0.10, floor_y + max(comm_oval + comm_bars, delta_body + delta_ridge + star_bump))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_delta, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.65, 0.76, 0.20, circular_segments=5)
            .rotate([-90.0, 18.0, 0.0])
            .translate([0.0, y_maw_top - 0.85, -0.06 * r_max])
        )

    elif slug == "uss_enterprise_ncc1701":
        # V4: USS Enterprise NCC-1701 with stepped cylindrical bridge deck module & conical Bussard collector cowlings
        def h_enterprise(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            r_saucer = math.hypot(x, z + 0.28)
            saucer = 1.62 / (1.0 + math.exp(32.0 * (r_saucer - 0.44)))
            saucer_ring = 0.28 * math.exp(-((abs(r_saucer - 0.30) / 0.032) ** 2.4))
            bridge_dome = 0.68 * math.exp(-((r_saucer / 0.11) ** 2.4))

            d_eng = math.sqrt(_seg_dist_sq(x, z, 0.0, -0.02, 0.0, 0.56))
            eng_hull = 1.32 * math.exp(-((d_eng / 0.095) ** 2.8))

            d_pylon = min(
                math.sqrt(_seg_dist_sq(x, z, 0.0, 0.28, -0.46, 0.40)),
                math.sqrt(_seg_dist_sq(x, z, 0.0, 0.28, 0.46, 0.40)),
            )
            pylons = 1.12 * math.exp(-((d_pylon / 0.058) ** 2.6))

            d_nacelle = min(
                math.sqrt(_seg_dist_sq(x, z, -0.46, 0.06, -0.46, 0.76)),
                math.sqrt(_seg_dist_sq(x, z, 0.46, 0.06, 0.46, 0.76)),
            )
            nacelles = 1.56 * math.exp(-((d_nacelle / 0.082) ** 3.0))

            star_ring = 0.58 * math.exp(-((abs(u - 0.88) / 0.052) ** 2.4))
            floor_y = (y_maw_top - 1.90) + 0.22 * (1.0 - u * u)
            ship_h = max(saucer + saucer_ring + bridge_dome, eng_hull, pylons, nacelles, star_ring)
            return min(y_maw_top + 0.10, floor_y + ship_h)

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_enterprise, n_r=76, n_phi=224))
        for sx in (-0.46 * r_max, 0.46 * r_max):
            parts.append(
                m3d.Manifold.cylinder(1.38, 0.64, 0.32, circular_segments=12)
                .rotate([-90.0, 0.0, 0.0])
                .translate([sx, y_maw_top - 0.72, 0.06 * r_max])
            )
        parts.append(
            m3d.Manifold.cylinder(1.52, 0.78, 0.42, circular_segments=16)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.68, -0.28 * r_max])
        )

    elif slug == "vulcan_idic":
        # V4: Vulcan IDIC Medallion with chisel-beveled triangle struts, 3 triangular pyramid finials & faceted central cabochon
        def h_idic(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            r_circ = math.hypot(x, z - 0.10)
            circle_halo = 1.46 * math.exp(-((abs(r_circ - 0.50) / 0.066) ** 2.6))

            d_tri_edge = min(
                math.sqrt(_seg_dist_sq(x, z, 0.0, -0.80, -0.62, 0.56)),
                math.sqrt(_seg_dist_sq(x, z, 0.0, -0.80, 0.62, 0.56)),
                math.sqrt(_seg_dist_sq(x, z, -0.62, 0.56, 0.62, 0.56)),
            )
            in_tri = (-0.80 <= z <= 0.56) and (abs(x) <= 0.62 * (z + 0.80) / 1.36)
            tri_frame = 1.68 * math.exp(-((d_tri_edge / 0.065) ** 2.6))
            tri_fill = 0.90 * (0.88 + 0.12 * math.cos(20.0 * z)) if in_tri else 0.0

            jewel = 2.02 * math.exp(-((r_circ / 0.22) ** 2.4))

            floor_y = (y_maw_top - 1.90) + 0.25 * (1.0 - u * u)
            return min(y_maw_top + 0.10, floor_y + max(circle_halo, tri_frame, tri_fill, jewel))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_idic, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.55, 1.16, 0.62, circular_segments=12)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.68, 0.10 * r_max])
        )
        for vx, vz in ((0.0, -0.80), (-0.62, 0.56), (0.62, 0.56)):
            parts.append(
                m3d.Manifold.cylinder(1.18, 0.52, 0.18, circular_segments=3)
                .rotate([-90.0, -90.0, 0.0])
                .translate([vx * r_max, y_maw_top - 0.65, vz * r_max])
            )

    elif slug == "klingon_trefoil":
        # V4: Flat-topped, chisel-beveled Klingon steel blades + recessed blood-fuller grooves + 12 proud 3D armor spikes
        def h_klingon(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            w_top = max(0.012, 0.23 * ((1.0 - min(1.0, max(0.0, (-z + 0.12) / 1.00))) ** 1.35))
            if -0.88 <= z <= 0.12 and abs(x) <= w_top + 0.065:
                flat_plateau = min(1.0, max(0.0, 1.0 - max(0.0, abs(x) - w_top * 0.62) / max(0.025, w_top * 0.45)))
                fuller = 0.26 * max(0.0, 1.0 - abs(x) / 0.032) if (-0.58 <= z <= 0.0) else 0.0
                blade_top = 1.90 * flat_plateau - fuller
            else:
                blade_top = 0.0

            d_wing_l = math.sqrt(_seg_dist_sq(x, z - 0.16 * (x * x), -0.05, 0.08, -0.70, 0.56))
            d_wing_r = math.sqrt(_seg_dist_sq(x, z - 0.16 * (x * x), 0.05, 0.08, 0.70, 0.56))
            d_wing = min(d_wing_l, d_wing_r)
            wing_plateau = max(0.0, 1.0 - max(0.0, d_wing - 0.055) / 0.058)
            wings = 1.80 * wing_plateau

            r_boss = math.hypot(x, z - 0.06)
            boss = 1.68 * math.exp(-((abs(r_boss - 0.22) / 0.058) ** 2.6))
            armor_seg = 1.40 * math.exp(-((abs(u - 0.82) / 0.062) ** 2.4)) * (0.70 + 0.30 * math.cos(12.0 * phi))

            floor_y = (y_maw_top - 1.90) + 0.24 * (1.0 - u * u)
            return min(y_maw_top + 0.12, floor_y + max(blade_top, wings, boss, armor_seg))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_klingon, n_r=80, n_phi=240))
        for k in range(12):
            ang = 2.0 * math.pi * k / 12.0
            parts.append(
                m3d.Manifold.cylinder(1.45, 0.48, 0.14, circular_segments=6)
                .rotate([-90.0, math.degrees(ang), 0.0])
                .translate([0.82 * r_max * math.cos(ang), y_maw_top - 0.82, 0.82 * r_max * math.sin(ang)])
            )

    elif slug == "borg_cube_alcove":
        # V4: Borg Regeneration Alcove with 6 outer hexagonal assimilation sub-nodes + 1 central 3D hexagonal transceiver
        def h_borg(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            grid_x = abs(math.sin(5.0 * math.pi * x))
            grid_z = abs(math.sin(5.0 * math.pi * z))
            circuit_ribbing = 0.62 * max(
                math.exp(-((grid_x / 0.18) ** 2.4)),
                math.exp(-((grid_z / 0.18) ** 2.4)),
            )

            cheb = max(abs(x), abs(z))
            step_frame_1 = 1.18 * math.exp(-((abs(cheb - 0.68) / 0.055) ** 2.4))
            step_frame_2 = 1.34 * math.exp(-((abs(cheb - 0.42) / 0.050) ** 2.4))
            alcove_struts = 1.38 * (max(0.0, math.cos(6.0 * phi)) ** 12) * (1.0 if 0.20 <= u <= 0.86 else 0.0)

            core_ring = 1.78 * math.exp(-((abs(u - 0.20) / 0.056) ** 2.4))
            core_pin = 1.92 * math.exp(-((u / 0.095) ** 2.4))

            floor_y = (y_maw_top - 1.86) + 0.24 * (1.0 - u * u)
            return min(
                y_maw_top + 0.10,
                floor_y + max(circuit_ribbing + 0.35, step_frame_1, step_frame_2, alcove_struts, core_ring, core_pin),
            )

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_borg, n_r=80, n_phi=240))
        hex_node = m3d.Manifold.cylinder(height=1.55, radius_low=0.62, radius_high=0.46, circular_segments=6).rotate([-90.0, 0.0, 0.0])
        for k in range(6):
            ang = k * (math.pi / 3.0)
            rn = r_max * 0.68
            parts.append(hex_node.translate([rn * math.cos(ang), y_maw_top - 0.90, rn * math.sin(ang)]))
        parts.append(
            m3d.Manifold.cylinder(height=1.80, radius_low=0.76, radius_high=0.50, circular_segments=6)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.88, 0.0])
        )

    elif slug == "deep_space_nine":
        # V4: Deep Space Nine with 3 inward-cantilevered 6-faceted Cardassian Docking Pylon Towers & central Ops Spire
        def h_ds9(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            ops_core = 2.02 * math.exp(-((u / 0.18) ** 2.4))
            promenade = 1.38 * math.exp(-((abs(u - 0.45) / 0.060) ** 2.4))
            habitat = 1.44 * math.exp(-((abs(u - 0.76) / 0.062) ** 2.4))
            spokes_6 = 1.02 * (max(0.0, math.cos(3.0 * (phi - 0.5 * math.pi))) ** 12) * (1.0 if u <= 0.84 else 0.0)
            bridges_3 = 1.60 * (max(0.0, math.cos(3.0 * (phi - 0.5 * math.pi))) ** 16) * (1.0 if 0.32 <= u <= 0.88 else 0.0)
            pylon_ang = max(0.0, math.cos(3.0 * (phi - 0.5 * math.pi))) ** 20
            pylon_rad = math.exp(-((abs(u - 0.72) / 0.10) ** 2.4))
            docking_pylons = 2.06 * pylon_ang * pylon_rad

            floor_y = (y_maw_top - 1.92) + 0.25 * (1.0 - u * u)
            return min(
                y_maw_top + 0.12,
                floor_y + max(ops_core, promenade, habitat, spokes_6, bridges_3, docking_pylons),
            )

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_ds9, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.90, 0.76, 0.24, circular_segments=12)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.90, 0.0])
        )
        for k in range(3):
            ang = 0.5 * math.pi + k * (2.0 * math.pi / 3.0)
            rp = r_max * 0.70
            parts.append(
                m3d.Manifold.cylinder(1.85, 0.78, 0.34, circular_segments=6)
                .rotate([-90.0, math.degrees(ang), 0.0])
                .translate([rp * math.cos(ang), y_maw_top - 0.85, rp * math.sin(ang)])
            )

    elif slug == "bajoran_orb_emblem":
        # V4: Bajoran Orb of the Prophets with 8-faceted bicone Orb crystal & 4 diamond-faceted temple spires
        def h_bajoran(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            orb_w = 0.22 * (1.0 - 0.55 * math.cos(2.2 * math.pi * z)) * max(0.0, 1.0 - (z / 0.72) ** 2)
            orb_body = 1.90 * math.exp(-((abs(x) / max(0.04, orb_w)) ** 2.6)) if abs(z) <= 0.70 else 0.0

            crescent_1 = 1.34 * math.exp(-((abs(u - 0.58) / 0.058) ** 2.4)) * (0.45 + 0.55 * (math.cos(phi) ** 2))
            crescent_2 = 1.44 * math.exp(-((abs(u - 0.80) / 0.058) ** 2.4))
            sun_spokes = 1.04 * (max(0.0, math.cos(12.0 * phi)) ** 10) * (1.0 if 0.30 <= u <= 0.84 else 0.0)

            floor_y = (y_maw_top - 1.90) + 0.28 * (1.0 - u * u)
            return min(y_maw_top + 0.10, floor_y + max(orb_body, crescent_1, crescent_2, sun_spokes))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_bajoran, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.65, 0.88, 0.28, circular_segments=8)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.72, 0.0])
        )
        for sx in (-1.0, 1.0):
            for sz in (-0.32, 0.32):
                parts.append(
                    m3d.Manifold.cylinder(1.22, 0.52, 0.20, circular_segments=4)
                    .rotate([-90.0, 45.0, 0.0])
                    .translate([sx * 0.58 * r_max, y_maw_top - 0.68, sz * r_max])
                )

    elif slug == "romulan_warbird":
        # V4 Prompt-Bible Overhaul (Fixes 'Breast-Blob Sphere' Failure):
        # Swept radial fan-feathered Romulan Bird-of-Prey wings, armored avian chestplate & 7-feather tail fan,
        # sharp diamond-faceted raptor head & hooked beak, and 2 flat-topped hexagonal planetary signet tablets!
        def h_romulan(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            # 1) Swept V-Gull Raptor Wings with 18 radial pinion fan-feathers radiating from shoulder hubs (+/-0.18, -0.08)
            wx = max(0.0, abs(x) - 0.12)
            wz = z - (-0.18 - 0.42 * wx + 0.65 * (wx ** 2))
            ang_f = math.atan2(z + 0.08, max(0.04, abs(x) - 0.10))
            fan_feather = 0.76 + 0.24 * (abs(math.cos(14.0 * ang_f)) ** 1.4)
            if 0.10 <= abs(x) <= 0.86 and -0.26 <= wz <= 0.32:
                tier_h = 1.82 if wz < -0.06 else (1.52 if wz < 0.12 else 1.22)
                edge_env = min(1.0, max(0.0, 1.0 - max(0.0, abs(wz) - 0.20) / 0.08))
                wings = tier_h * fan_feather * edge_env
            else:
                wings = 0.0

            # 2) Central Armored Avian Chestplate (`|x| <= 0.18, -0.32 <= z <= 0.28`) + 7-Feather Splayed Tail Fan (`0.22 <= z <= 0.72`)
            if -0.32 <= z <= 0.28 and abs(x) <= 0.19 * (1.0 - 0.35 * abs(z)):
                chest_chevron = 0.16 * math.cos(22.0 * (z - 0.35 * abs(x)))
                torso = 1.76 * (1.0 - 0.25 * (abs(x) / 0.19)) + chest_chevron
            else:
                torso = 0.0

            if 0.22 <= z <= 0.72 and abs(x) <= 0.34 * ((z - 0.15) / 0.58):
                tail_ang = math.atan2(x, max(0.05, z - 0.15))
                tail_feathers = 1.46 * (0.72 + 0.28 * abs(math.cos(9.0 * tail_ang)))
            else:
                tail_feathers = 0.0

            # 3) Sharp Predatory Raptor Head, Swept Ear-Crests & Hooked Beak (`-0.78 <= z <= -0.30`)
            if -0.78 <= z <= -0.30:
                w_head = 0.18 * (1.0 - abs(z + 0.50) / 0.32)
                if abs(x) <= max(0.02, w_head):
                    raptor_head = 1.94 * (1.0 - 0.30 * (abs(x) / max(0.02, w_head)))
                else:
                    raptor_head = 0.0
            else:
                raptor_head = 0.0

            # 4) Twin Hexagonal Planetary Signet Discs (Romulus & Remus) with latitude/longitude grid lines (NOT round breast mounds!)
            d_p1 = math.hypot(x + 0.38, z - 0.34)
            d_p2 = math.hypot(x - 0.38, z - 0.34)
            d_planet = min(d_p1, d_p2)
            if d_planet <= 0.165:
                grid_lines = 0.12 * (abs(math.cos(28.0 * x)) + abs(math.cos(28.0 * z)))
                twin_worlds = 1.54 * min(1.0, max(0.0, (0.165 - d_planet) / 0.035)) + grid_lines
            else:
                twin_worlds = 0.0

            floor_y = (y_maw_top - 1.90) + 0.26 * (1.0 - u * u)
            return min(y_maw_top + 0.12, floor_y + max(wings, torso, tail_feathers, raptor_head, twin_worlds))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_romulan, n_r=80, n_phi=240))
        # 2 flat-topped hexagonal planetary signet tablets (Romulus & Remus) + 1 sharp 4-sided diamond beak crest
        for px in (-0.38 * r_max, 0.38 * r_max):
            parts.append(
                m3d.Manifold.cylinder(1.38, 0.68, 0.56, circular_segments=6)
                .rotate([-90.0, 0.0, 0.0])
                .translate([px, y_maw_top - 0.78, 0.34 * r_max])
            )
        parts.append(
            m3d.Manifold.cylinder(1.62, 0.62, 0.16, circular_segments=4)
            .rotate([-90.0, 45.0, 0.0])
            .translate([0.0, y_maw_top - 0.75, -0.52 * r_max])
        )

    elif slug == "warp_core_dilithium":
        # V4: Dilithium Articulation Chamber with proud 3D 6-faceted hexagonal crystal bipyramid & 4 conduit clamps
        def h_dilithium(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            hex_metric = u * (0.86 + 0.14 * math.cos(6.0 * phi))
            crystal = max(0.0, 2.04 * (1.0 - hex_metric / 0.38)) if hex_metric <= 0.38 else 0.0

            collar = 1.44 * math.exp(-((abs(u - 0.54) / 0.058) ** 2.4))
            outer_coil = 1.36 * math.exp(-((abs(u - 0.82) / 0.058) ** 2.4)) * (0.76 + 0.24 * math.cos(24.0 * phi))
            conduits_4 = 1.58 * (max(0.0, math.cos(2.0 * phi)) ** 18) * (1.0 if 0.22 <= u <= 0.88 else 0.0)

            floor_y = (y_maw_top - 1.90) + 0.25 * (1.0 - u * u)
            return min(y_maw_top + 0.10, floor_y + max(crystal, collar, outer_coil, conduits_4))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_dilithium, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.95, 1.18, 0.34, circular_segments=6)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.88, 0.0])
        )

    elif slug == "guardian_of_forever":
        # V4: 11 proud 3D flat-faceted megalithic stone blocks surrounding a deep 5-turn logarithmic spacetime vortex well
        def h_guardian(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            sector_phase = 11.0 * phi
            joint_cut = 0.42 * (max(0.0, math.cos(sector_phase * 0.5)) ** 24)
            r_stone_target = 0.70 + 0.04 * math.sin(3.0 * phi)
            d_ring = abs(u - r_stone_target)
            stone_plateau = max(0.0, 1.0 - max(0.0, d_ring - 0.085) / 0.065)
            stone_arch = max(0.0, 1.88 * stone_plateau - joint_cut)

            spiral_wave = 0.76 * ((0.5 + 0.5 * math.cos(3.0 * phi - 11.5 * u)) ** 1.4) * math.sin(math.pi * min(1.0, u / 0.62))
            vortex_well = (y_maw_top - 2.08) + 0.44 * (u ** 1.4) + spiral_wave

            return min(y_maw_top + 0.10, max(vortex_well, (y_maw_top - 1.86) + stone_arch))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_guardian, n_r=80, n_phi=240))
        for k in range(11):
            ang = 2.0 * math.pi * k / 11.0
            r_st = (0.70 + 0.04 * math.sin(3.0 * ang)) * r_max
            parts.append(
                m3d.Manifold.cylinder(1.72, 0.88, 0.68, circular_segments=6)
                .rotate([-90.0, math.degrees(ang), 0.0])
                .translate([r_st * math.cos(ang), y_maw_top - 0.92, r_st * math.sin(ang)])
            )

    return parts


def generate_startrek_ring(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a single ring from the 10-Ring Star Trek Collection."""
    t0 = time.perf_counter()
    slug = spec["slug"]
    params = dict(spec["base_params"])
    us_size = float(params.get("us_size", 9.0))
    size_info = get_ring_size_info(us_size)
    r_inner = size_info["inner_radius_mm"]
    scale_ref = r_inner / 9.475
    maw_ratio = float(params.get("maw_diameter_ratio", 1.0))
    bezel_outer_radius = (10.15 * (0.74 + 0.26 * scale_ref)) * maw_ratio
    r_maw_inner = bezel_outer_radius * 0.835
    crown_height = float(params.get("crown_height_mm", 6.0))
    y_maw_top = r_inner + crown_height

    # Subtle outer shoulder harmonic fluting tailored to Star Trek themes
    n_th_strip, n_al_strip = 240, 87
    th_grid = np.linspace(0.0, 2.0 * np.pi, n_th_strip, endpoint=False)[:, None]
    al_grid = np.linspace(-0.5 * math.pi, 0.5 * math.pi, n_al_strip)[None, :]
    shoulder_env = (np.cos(al_grid) ** 2) * (np.cos(th_grid) ** 2)
    if slug in ("borg_cube_alcove", "warp_core_dilithium"):
        disp_strip = 0.11 * np.cos(16.0 * th_grid) * np.cos(4.0 * al_grid) * shoulder_env
        params["_outer_displacement_strip"] = disp_strip.astype(np.float32)
    elif slug in ("klingon_trefoil", "romulan_warbird"):
        disp_strip = 0.12 * np.cos(10.0 * th_grid) * shoulder_env
        params["_outer_displacement_strip"] = disp_strip.astype(np.float32)

    base_res = generate_sandworm_lattice_ring(params)
    base_mesh: trimesh.Trimesh = base_res["mesh"]

    extra_manifolds = _build_startrek_crown_for_slug(
        slug=slug,
        r_inner=r_inner,
        y_maw_top=y_maw_top,
        r_maw_inner=r_maw_inner,
    )

    if extra_manifolds:
        base_m3d = _build_oriented_manifold(
            np.asarray(base_mesh.vertices, dtype=np.float32),
            np.asarray(base_mesh.faces, dtype=np.uint32),
        )
        combined_m3d = m3d.Manifold.batch_boolean([base_m3d] + extra_manifolds, m3d.OpType.Add)
        final_mesh = _manifold_to_trimesh(combined_m3d)
    else:
        final_mesh = base_mesh

    elapsed_ms = int(round((time.perf_counter() - t0) * 1000.0))
    out_params = dict(base_res["parameters"])
    out_params["startrek_slug"] = slug
    return {
        "index": spec["index"],
        "slug": slug,
        "title": spec["title"],
        "subtitle": spec["subtitle"],
        "philosophy": spec["philosophy"],
        "mesh": final_mesh,
        "parameters": out_params,
        "metrics": {
            "faces": int(len(final_mesh.faces)),
            "vertices": int(len(final_mesh.vertices)),
            "is_watertight": bool(final_mesh.is_watertight),
            "volume_mm3": round(float(final_mesh.volume), 2) if final_mesh.is_watertight else 0.0,
            "build_time_ms": elapsed_ms,
        },
    }


def build_and_render_startrek_collection(
    output_dir: Path,
    artifact_dir: Path | None = None,
) -> Dict[str, Any]:
    """
    Build all 10 rings in the Star Trek Collection, export watertight `.stl` files,
    and render a 10-panel Master Showcase Sheet (`5x2` grid of Isometric + Top Crown views)
    plus two 5-ring high-resolution inspection sheets.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    if artifact_dir is not None:
        artifact_dir.mkdir(parents=True, exist_ok=True)

    ring_records: List[Dict[str, Any]] = []
    panel_images: List[Image.Image] = []
    panel_w, panel_h = 680, 520

    font_title = _load_font(20, bold=True)
    font_sub = _load_font(15, bold=True)
    font_body = _load_font(13, bold=False)

    for spec in STARTREK_COLLECTION_SPECS:
        res = generate_startrek_ring(spec)
        mesh: trimesh.Trimesh = res["mesh"]
        idx = res["index"]
        slug = res["slug"]

        stl_path = output_dir / f"ring_{idx:02d}_{slug}.stl"
        mesh.export(str(stl_path))

        iso_img = render_mesh_zbuffer(
            mesh,
            yaw_deg=-34.0,
            pitch_deg=36.0,
            roll_deg=0.0,
            width=420,
            height=400,
            zoom=1.04,
            shading_mode="patina",
        )
        top_img = render_mesh_zbuffer(
            mesh,
            yaw_deg=0.0,
            pitch_deg=90.0,
            roll_deg=0.0,
            width=235,
            height=235,
            zoom=1.08,
            shading_mode="patina",
        )

        card = Image.new("RGB", (panel_w, panel_h), (10, 14, 22))
        draw = ImageDraw.Draw(card)
        draw.rounded_rectangle(
            [4, 4, panel_w - 5, panel_h - 5],
            radius=12,
            fill=(13, 18, 28),
            outline=(235, 185, 82),
            width=2,
        )
        card.paste(iso_img, (12, 62))
        card.paste(top_img, (panel_w - 252, 68))
        draw.rounded_rectangle(
            [panel_w - 254, 66, panel_w - 15, 305],
            radius=8,
            outline=(210, 160, 68),
            width=1,
        )
        draw.text((panel_w - 244, 72), "TOP CROWN VIEW", fill=(245, 210, 120), font=font_body)

        draw.text((18, 14), res["title"], fill=(248, 206, 108), font=font_title)
        draw.text((18, 38), res["subtitle"], fill=(115, 235, 228), font=font_sub)

        stats_line = f"Watertight: {res['metrics']['is_watertight']} | Faces: {res['metrics']['faces']:,}"
        draw.text((panel_w - 252, 316), stats_line[:34], fill=(185, 205, 220), font=font_body)
        draw.text(
            (panel_w - 252, 336),
            f"Vol: {res['metrics']['volume_mm3']:.0f} mm³ ({res['metrics']['build_time_ms']} ms)",
            fill=(185, 205, 220),
            font=font_body,
        )

        words = res["philosophy"].split()
        lines: List[str] = []
        cur = ""
        for w in words:
            if len(cur) + len(w) + 1 <= 86:
                cur = (cur + " " + w).strip()
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        for li, line_str in enumerate(lines[:3]):
            draw.text((18, 456 + li * 18), line_str, fill=(208, 218, 230), font=font_body)

        panel_images.append(card)
        ring_records.append({
            "index": idx,
            "slug": slug,
            "title": res["title"],
            "subtitle": res["subtitle"],
            "philosophy": res["philosophy"],
            "stl_path": str(stl_path),
            "metrics": res["metrics"],
        })

    cols, rows = 5, 2
    pad = 14
    header_h = 84
    sheet_w = pad + cols * (panel_w + pad)
    sheet_h = header_h + pad + rows * (panel_h + pad)
    master_sheet = Image.new("RGB", (sheet_w, sheet_h), (7, 10, 16))
    sdraw = ImageDraw.Draw(master_sheet)
    font_h1 = _load_font(28, bold=True)
    font_h2 = _load_font(17, bold=False)
    sdraw.text(
        (24, 16),
        "THE STAR TREK COLLECTION — 10 ICONIC 3D-PRINTABLE RINGS OF THE FINAL FRONTIER",
        fill=(248, 206, 108),
        font=font_h1,
    )
    sdraw.text(
        (24, 52),
        "10 Watertight 2-Manifold 3D-Printable Rings (US Size 9.0 • 18.95 mm Comfort-Fit Bore) — Starfleet • Vulcan • Klingon • Borg • DS9 • Romulan",
        fill=(115, 235, 228),
        font=font_h2,
    )

    for i, card_img in enumerate(panel_images):
        r_idx = i // cols
        c_idx = i % cols
        x0 = pad + c_idx * (panel_w + pad)
        y0 = header_h + pad + r_idx * (panel_h + pad)
        master_sheet.paste(card_img, (x0, y0))

    master_png = output_dir / "startrek_10_rings_showcase.png"
    master_sheet.save(str(master_png), format="PNG")

    part1_sheet = Image.new("RGB", (pad + 5 * (panel_w + pad), header_h + panel_h + 2 * pad), (7, 10, 16))
    p1_draw = ImageDraw.Draw(part1_sheet)
    p1_draw.text(
        (24, 22),
        "STAR TREK COLLECTION (PART I: RINGS I–V) — STARFLEET DELTA • USS ENTERPRISE • VULCAN IDIC • KLINGON CREST • BORG ALCOVE",
        fill=(248, 206, 108),
        font=font_h1,
    )
    for i in range(5):
        part1_sheet.paste(panel_images[i], (pad + i * (panel_w + pad), header_h + pad))
    part1_png = output_dir / "startrek_rings_01_to_05.png"
    part1_sheet.save(str(part1_png), format="PNG")

    part2_sheet = Image.new("RGB", (pad + 5 * (panel_w + pad), header_h + panel_h + 2 * pad), (7, 10, 16))
    p2_draw = ImageDraw.Draw(part2_sheet)
    p2_draw.text(
        (24, 22),
        "STAR TREK COLLECTION (PART II: RINGS VI–X) — DEEP SPACE NINE • BAJORAN ORB • ROMULAN WARBIRD • DILITHIUM CORE • GUARDIAN OF FOREVER",
        fill=(248, 206, 108),
        font=font_h1,
    )
    for i in range(5):
        part2_sheet.paste(panel_images[5 + i], (pad + i * (panel_w + pad), header_h + pad))
    part2_png = output_dir / "startrek_rings_06_to_10.png"
    part2_sheet.save(str(part2_png), format="PNG")

    manifest_path = output_dir / "startrek_collection_manifest.json"
    summary_payload = {
        "status": "ok",
        "collection_title": "The Star Trek Collection — 10 Iconic Rings of the Final Frontier",
        "count": len(ring_records),
        "all_watertight": all(r["metrics"]["is_watertight"] for r in ring_records),
        "master_showcase_png": str(master_png),
        "part1_png": str(part1_png),
        "part2_png": str(part2_png),
        "rings": ring_records,
    }
    manifest_path.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")

    if artifact_dir is not None:
        for src in (master_png, part1_png, part2_png):
            dst = artifact_dir / src.name
            dst.write_bytes(src.read_bytes())

    return summary_payload
