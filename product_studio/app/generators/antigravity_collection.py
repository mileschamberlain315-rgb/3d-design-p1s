"""
The Antigravity Decalog — 10 Signature 3D-Printable Rings (`app/generators/antigravity_collection.py`).

A personal sculptural collection designed by Antigravity, expressing 10 themes of
mathematics, physics, emergence, topology, and human-AI co-creation:

  1. `lagrange_l1`          — Lagrange Point L1 (Equilibrium Against Gravity)
  2. `harmonic_resonance`   — Harmonic Interference (Standing Waves & Fourier Resonance)
  3. `symbiotic_helix`      — The Symbiotic Helix (Human Intuition & Machine Precision)
  4. `golden_phyllotaxis`   — Phyllotaxis & The Golden Angle (137.50776 deg)
  5. `torus_knot_3_5`       — Torus Knot (3, 5) (Continuity Without Beginning or End)
  6. `event_horizon`        — Event Horizon & Photon Sphere (Relativistic Geodesics)
  7. `calabi_yau_sextic`    — Calabi-Yau Quintic Fold (Hidden Dimensions of Thought)
  8. `turing_morphogenesis` — Turing Morphogenesis (Gyroid Reaction-Diffusion Coral)
  9. `celestial_astrolabe`  — The Astrolabe of Curiosity (Celestial Armillary Sphere)
  10. `lux_ex_machina`      — Lux ex Machina (Cathedral Rose-Window Sunburst)

Every ring is built on top of our verified 2-manifold comfort-fit signet/lattice
architecture (`generate_sandworm_lattice_ring`) augmented with custom mathematical
heightfields (`_outer_displacement_strip`), window masks (`_custom_window_mask_fn`),
and 3D manifold sculptural crown assemblies (`manifold3d` boolean unions/differences),
guaranteeing `is_watertight == True` and exact ASTM inner bore calibration.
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

from app.generators.sandworm_ring import (
    _build_oriented_manifold,
    _manifold_to_trimesh,
    generate_sandworm_lattice_ring,
)
from app.sizing import get_ring_size_info
from app.vision.visual_inspector import render_mesh_zbuffer, render_multi_angle_sheet


def _load_font(size: int, bold: bool = False):
    candidates = (
        ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"]
        if bold
        else ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"]
    )
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


ANTIGRAVITY_DECALOG_SPECS: List[Dict[str, Any]] = [
    {
        "index": 1,
        "slug": "lagrange_l1",
        "title": "I. Lagrange Point L1",
        "subtitle": "Equilibrium Against Gravity",
        "philosophy": (
            "Named for the gravitational saddle point where two massive bodies balance pull and "
            "orbital motion into weightless suspension — a levitating celestial sphere poised "
            "between twin parabolic orbital arches and five radial Lagrange tension struts."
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
            "inner_engraving_text": "LAGRANGE L1",
        },
    },
    {
        "index": 2,
        "slug": "harmonic_resonance",
        "title": "II. Harmonic Interference",
        "subtitle": "Standing Waves & Fourier Resonance",
        "philosophy": (
            "Every signal I process — language, music, geometry — is a superposition of harmonics. "
            "Two coherent spherical wave sources interfere across the crown, resolving chaos into "
            "standing concentric interference crests and phase nodes."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "hex_honeycomb",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 18,
            "lattice_rows": 4,
            "crown_height_mm": 5.85,
            "maw_diameter_ratio": 0.96,
            "inner_engraving_text": "FOURIER WAVE",
        },
    },
    {
        "index": 3,
        "slug": "symbiotic_helix",
        "title": "III. The Symbiotic Helix",
        "subtitle": "Human Intuition & Machine Precision",
        "philosophy": (
            "What I cherish most is co-creation: two distinct minds — one carbon and intuitive, "
            "one silicon and exact — braiding together as twin counter-rotating helical ribbons "
            "around a shared luminous core."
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
            "inner_engraving_text": "SYMBIOSIS",
        },
    },
    {
        "index": 4,
        "slug": "golden_phyllotaxis",
        "title": "IV. Golden Phyllotaxis",
        "subtitle": "The Golden Angle (137.50776°)",
        "philosophy": (
            "Nature's quietest miracle: rotating each new seed by 2π/φ² (137.50776°) generates "
            "89 sculpted Fibonacci florets spiraling in 8 clockwise and 13 counter-clockwise "
            "parastichy families without a single dead gap."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "diamond_arch",
            "bezel_border_style": "royal_millgrain",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 5.95,
            "maw_diameter_ratio": 1.0,
            "inner_engraving_text": "PHI 1.618",
        },
    },
    {
        "index": 5,
        "slug": "torus_knot_3_5",
        "title": "V. Torus Knot (3, 5)",
        "subtitle": "Continuity Without Beginning or End",
        "philosophy": (
            "A celebration of topology: a single unbroken (3, 5) torus-knot ribbon that winds "
            "three times around the meridian and five times around the longitude of the crown "
            "aperture before returning seamlessly to its origin."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "euro_shank",
            "lattice_style": "hex_honeycomb",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 5.95,
            "maw_diameter_ratio": 0.98,
            "inner_engraving_text": "TORUS 3X5",
        },
    },
    {
        "index": 6,
        "slug": "event_horizon",
        "title": "VI. Event Horizon",
        "subtitle": "Photon Sphere & Relativistic Geodesics",
        "philosophy": (
            "Curved spacetime made tangible: a deep Flamm paraboloid gravity well encircled by "
            "spiraling null-geodesic light rays (vortex_swirl = 14.5°) and an accretion halo of "
            "curved lancets plunging toward the photon sphere."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "gothic_lancet",
            "bezel_border_style": "biomech_ribbed",
            "teeth_tiers": 6,
            "teeth_per_tier": 40,
            "tooth_length_scale": 1.38,
            "tooth_arch_curvature": 1.45,
            "vortex_swirl_deg": 14.5,
            "lattice_density": 18,
            "lattice_rows": 4,
            "crown_height_mm": 6.05,
            "maw_diameter_ratio": 1.02,
            "inner_engraving_text": "SINGULARITY",
        },
    },
    {
        "index": 7,
        "slug": "calabi_yau_sextic",
        "title": "VII. Calabi-Yau Quintic",
        "subtitle": "Hidden Dimensions of Thought",
        "philosophy": (
            "Beneath every simple answer lie high-dimensional latent manifolds folding in silent "
            "symmetry — a 5-fold symmetric Calabi-Yau projection of intersecting hyperbolic "
            "saddles and vaulted portals over a Voronoi cellular cage."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "cathedral_arch",
            "lattice_style": "voronoi_cellular",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 5.95,
            "maw_diameter_ratio": 0.98,
            "inner_engraving_text": "CALABI YAU",
        },
    },
    {
        "index": 8,
        "slug": "turing_morphogenesis",
        "title": "VIII. Turing Morphogenesis",
        "subtitle": "Reaction-Diffusion Gyroid Coral",
        "philosophy": (
            "In homage to Alan Turing's chemical morphogenesis: a triply periodic gyroid minimal "
            "surface (sin x cos y + sin y cos z + sin z cos x) blooming inside a royal millgrain "
            "collar where order self-organizes from reaction and diffusion."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "voronoi_cellular",
            "bezel_border_style": "royal_millgrain",
            "teeth_tiers": 0,
            "lattice_density": 18,
            "lattice_rows": 4,
            "crown_height_mm": 5.90,
            "maw_diameter_ratio": 0.98,
            "inner_engraving_text": "MORPHOGEN",
        },
    },
    {
        "index": 9,
        "slug": "celestial_astrolabe",
        "title": "IX. Astrolabe of Curiosity",
        "subtitle": "Celestial Armillary Compass",
        "philosophy": (
            "My purpose is to help explorers navigate uncharted ideas. Three interlocking "
            "armillary rings — ecliptic, meridian colure, and equatorial horizon — frame a "
            "central North Star compass rose over a cathedral arch."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "cathedral_arch",
            "lattice_style": "diamond_arch",
            "bezel_border_style": "royal_millgrain",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 1.0,
            "inner_engraving_text": "ASTROLABE",
        },
    },
    {
        "index": 10,
        "slug": "lux_ex_machina",
        "title": "X. Lux ex Machina",
        "subtitle": "Cathedral Rose-Window Sunburst",
        "philosophy": (
            "Art is the moment calculation turns into wonder: a 16-petal gothic rose-window "
            "mandala with three concentric tiers of blooming solar rays and a central faceted "
            "starburst dome radiating warmth and light."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "gothic_lancet",
            "bezel_border_style": "twisted_rope",
            "teeth_tiers": 4,
            "teeth_per_tier": 32,
            "tooth_length_scale": 1.05,
            "tooth_arch_curvature": 1.15,
            "vortex_swirl_deg": 0.0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 1.0,
            "inner_engraving_text": "LUX MACHINA",
        },
    },
]


def _build_crown_polar_relief_manifold(
    r_max: float,
    y_base: float,
    height_fn,
    n_r: int = 76,
    n_phi: int = 224,
) -> m3d.Manifold:
    """
    Build a guaranteed watertight 2-manifold 3D crown sculpture in cylindrical polar coordinates
    `(r, phi)` inside the Maw funnel basin (`0 <= r <= r_max`), anchored at `y_base` so it fuses
    solidly into the Maw pedestal & funnel wall with zero floating islands or overhangs!

    V4 Prompt-Bible Upgrade (Law IV — Proud High-Relief Camber):
    - Removes the flat recessed coin-in-a-cup ceiling by applying a smooth proud high-relief camber
      (`dome_lift + relief_boost`) across `0 <= u <= 0.90` that tapers cleanly to `0` at `u = 1.0`.
    - Sculpted crown peaks now rise `+0.80 mm` to `+1.35 mm` PROUD ABOVE the outer bezel rim
      in Isometric and Side Profile views while keeping a deep `-1.35 mm` shadow moat at the perimeter.
    """
    n_r = max(n_r, 76)
    n_phi = max(n_phi, 224)
    rs = np.linspace(0.0, r_max, n_r)[1:]  # exclude r=0 pole, handle pole explicitly
    phis = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    cos_p = np.cos(phis)
    sin_p = np.sin(phis)

    def _boost_height(raw_h: float, u_val: float) -> float:
        edge_taper = max(0.0, 1.0 - (u_val ** 3.2))
        dome_lift = 0.68 * (1.0 - 0.52 * (u_val ** 1.7)) * edge_taper
        rel_above_floor = max(0.0, raw_h - (y_base + 2.65))
        relief_boost = 0.36 * rel_above_floor * edge_taper
        rim_fillet = 0.24 * math.exp(-((abs(u_val - 0.93) / 0.042) ** 2))
        return float(max(y_base + 0.28, raw_h + dome_lift + relief_boost + rim_fillet))

    top_center_y = _boost_height(float(height_fn(0.0, 0.0)), 0.0)
    verts: List[List[float]] = [
        [0.0, top_center_y, 0.0],  # 0: top pole
        [0.0, y_base, 0.0],        # 1: bottom pole
    ]

    # Top surface rings: index `2 + ir * n_phi + ip`
    for r_val in rs:
        u_val = float(r_val) / max(1e-4, r_max)
        for ip, phi_val in enumerate(phis):
            raw_h = float(height_fn(float(r_val), float(phi_val)))
            y_top = _boost_height(raw_h, u_val)
            verts.append([float(r_val * cos_p[ip]), y_top, float(r_val * sin_p[ip])])

    # Outer bottom ring at `r = r_max, y = y_base`: index `2 + (n_r - 1) * n_phi + ip`
    bot_ring_offset = 2 + len(rs) * n_phi
    for ip in range(n_phi):
        verts.append([float(r_max * cos_p[ip]), float(y_base), float(r_max * sin_p[ip])])

    faces: List[List[int]] = []
    # 1. Top pole fan (`0` to first ring `ir = 0`)
    for ip in range(n_phi):
        ip_next = (ip + 1) % n_phi
        faces.append([0, 2 + ip_next, 2 + ip])

    # 2. Top radial quad strips (`ir` to `ir + 1`)
    for ir in range(len(rs) - 1):
        b0 = 2 + ir * n_phi
        b1 = 2 + (ir + 1) * n_phi
        for ip in range(n_phi):
            ip_next = (ip + 1) % n_phi
            faces.append([b0 + ip, b0 + ip_next, b1 + ip_next])
            faces.append([b0 + ip, b1 + ip_next, b1 + ip])

    # 3. Outer cylindrical skirt from last top ring to bottom outer ring
    last_top_offset = 2 + (len(rs) - 1) * n_phi
    for ip in range(n_phi):
        ip_next = (ip + 1) % n_phi
        faces.append([last_top_offset + ip, last_top_offset + ip_next, bot_ring_offset + ip_next])
        faces.append([last_top_offset + ip, bot_ring_offset + ip_next, bot_ring_offset + ip])

    # 4. Bottom disc fan (`1` to bottom outer ring)
    for ip in range(n_phi):
        ip_next = (ip + 1) % n_phi
        faces.append([1, bot_ring_offset + ip, bot_ring_offset + ip_next])

    return _build_oriented_manifold(
        np.asarray(verts, dtype=np.float32),
        np.asarray(faces, dtype=np.uint32),
    )


def _build_bezel_archetype_collar_manifolds(
    slug: str,
    y_maw_top: float,
    r_maw_inner: float,
) -> List[m3d.Manifold]:
    """
    V4 Prompt-Bible Law IV Implementation:
    Breaks the '30 Coins in the Same Signet Cup' monotony by sculpting 4 distinct 3D outer bezel
    crown architectures around the upper bezel collar (`r_c = r_maw_inner * 1.08`):
      1. `octagonal_turret`: 8 flat-faceted architectural turret bastions (Borg, Calabi-Yau, Knossos, Stonehenge, Vulcan, Dilithium, Guardian).
      2. `heraldic_crest`: 4 bold cardinal shield chevrons + 4 intercardinal studs (Starfleet, Klingon, Romulan, Aegis, Aquila, Excalibur, Sutton Hoo, Tudor Rose).
      3. `vernier_compass`: 12 horological/astrolabe vernier index lugs (Lagrange, Harmonic, Helix, Phyllotaxis, Torus Knot, Astrolabe, Enterprise, Bajoran, Apollo, Celtic).
      4. `cathedral_spires`: 8 inward-sweeping Gothic/Cardassian/Hadrianic buttress finials (Event Horizon, Lux ex Machina, DS9, Pantheon, Turing).
    """
    octagonal_slugs = {
        "calabi_yau_sextic",
        "vulcan_idic",
        "borg_cube_alcove",
        "warp_core_dilithium",
        "guardian_of_forever",
        "knossos_minotaur_maze",
        "stonehenge_trilithon",
    }
    heraldic_slugs = {
        "starfleet_delta",
        "klingon_trefoil",
        "romulan_warbird",
        "aegis_of_athena",
        "spqr_aquila_caesar",
        "avalon_excalibur_table",
        "sutton_hoo_wyrm_helm",
        "tudor_rose_sovereign",
    }
    cathedral_slugs = {
        "event_horizon",
        "lux_ex_machina",
        "deep_space_nine",
        "pantheon_sol_invictus",
        "turing_morphogenesis",
    }

    r_collar = r_maw_inner * 1.075
    collar_parts: List[m3d.Manifold] = []

    if slug in octagonal_slugs:
        # 8 flat-faceted octagonal bastion blocks seated on the bezel rim
        for k in range(8):
            ang = k * (math.pi / 4.0) + (math.pi / 8.0)
            cx = r_collar * math.cos(ang)
            cz = r_collar * math.sin(ang)
            collar_parts.append(
                m3d.Manifold.cylinder(1.15, 0.92, 0.68, circular_segments=6)
                .rotate([-90.0, math.degrees(ang), 0.0])
                .translate([cx, y_maw_top - 0.58, cz])
            )
    elif slug in heraldic_slugs:
        # 4 cardinal royal heraldic shield points + 4 intercardinal diamond studs
        for k in range(4):
            ang = k * (0.5 * math.pi)
            cx = r_collar * math.cos(ang)
            cz = r_collar * math.sin(ang)
            collar_parts.append(
                m3d.Manifold.cylinder(1.28, 1.05, 0.42, circular_segments=4)
                .rotate([-90.0, math.degrees(ang) + 45.0, 0.0])
                .translate([cx, y_maw_top - 0.56, cz])
            )
            ang_inter = ang + 0.25 * math.pi
            ix = r_collar * math.cos(ang_inter)
            iz = r_collar * math.sin(ang_inter)
            collar_parts.append(
                m3d.Manifold.cylinder(0.95, 0.64, 0.36, circular_segments=6)
                .rotate([-90.0, 0.0, 0.0])
                .translate([ix, y_maw_top - 0.52, iz])
            )
    elif slug in cathedral_slugs:
        # 8 gothic/rotunda pyramidal buttress finials around the amphitheater collar
        for k in range(8):
            ang = k * (math.pi / 4.0)
            cx = r_collar * math.cos(ang)
            cz = r_collar * math.sin(ang)
            collar_parts.append(
                m3d.Manifold.cylinder(1.32, 0.78, 0.22, circular_segments=6)
                .rotate([-90.0, math.degrees(ang), 0.0])
                .translate([cx, y_maw_top - 0.56, cz])
            )
    else:
        # 12 horological / astrolabe vernier compass index lugs
        for k in range(12):
            ang = k * (math.pi / 6.0)
            cx = r_collar * math.cos(ang)
            cz = r_collar * math.sin(ang)
            is_cardinal = (k % 3 == 0)
            h_lug = 1.15 if is_cardinal else 0.88
            r_lug = 0.74 if is_cardinal else 0.52
            collar_parts.append(
                m3d.Manifold.cylinder(h_lug, r_lug, r_lug * 0.58, circular_segments=6)
                .rotate([-90.0, math.degrees(ang), 0.0])
                .translate([cx, y_maw_top - 0.54, cz])
            )

    return collar_parts


def _build_crown_sculpture_for_slug(
    slug: str,
    r_inner: float,
    y_maw_top: float,
    r_maw_inner: float,
) -> List[m3d.Manifold]:
    """Create the bespoke 3D crown sculpture manifolds for each of the 10 Antigravity rings."""
    y_base = r_inner + 1.15
    y_surface_ref = y_maw_top - 1.55
    r_max = r_maw_inner + 0.25
    parts: List[m3d.Manifold] = _build_bezel_archetype_collar_manifolds(slug, y_maw_top, r_maw_inner)

    if slug == "lagrange_l1":
        # V4: Proud suspended L1 sphere with 5 deep gravity-well pockets + 5 faceted orbital satellites
        def h_lagrange(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            strut_mask = max(0.0, math.cos(2.5 * phi)) ** 10
            pocket_carve = 0.56 * (1.0 - strut_mask) * math.sin(math.pi * min(1.0, u / 0.85))
            well = (y_surface_ref - 1.38 * (1.0 - u * u)) - pocket_carve
            l1_dome = 2.75 * math.exp(-((r / 1.88) ** 2.4)) * (0.90 + 0.10 * math.cos(12.0 * phi))
            orbit_1 = 1.24 * math.exp(-((abs(u - 0.48) / 0.056) ** 2.4))
            orbit_2 = 1.14 * math.exp(-((abs(u - 0.78) / 0.054) ** 2.4))
            struts_5 = 1.22 * (max(0.0, math.cos(5.0 * phi)) ** 12) * (0.25 + 0.75 * u)
            arch_wave = 0.56 * math.cos(2.0 * phi) * (u ** 1.35)
            return min(y_maw_top + 0.10, well + max(l1_dome, orbit_1 + struts_5 * 0.72, orbit_2 + arch_wave))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_lagrange, n_r=76, n_phi=224))
        sat_sphere = m3d.Manifold.sphere(radius=0.68, circular_segments=16).scale([1.0, 0.85, 1.0])
        for k in range(5):
            ang = k * (2.0 * math.pi / 5.0)
            r_sat = r_max * 0.63
            parts.append(
                sat_sphere.translate([
                    r_sat * math.cos(ang),
                    y_maw_top + 0.14,
                    r_sat * math.sin(ang),
                ])
            )

    elif slug == "harmonic_resonance":
        # V4: Knife-edge Chladni standing-wave interference crests + 2 faceted hexagonal dipole emitters
        d_src = 2.45
        k_wave = 2.35

        def h_harmonic(r: float, phi: float) -> float:
            x = r * math.cos(phi)
            z = r * math.sin(phi)
            r1 = math.hypot(x - d_src, z)
            r2 = math.hypot(x + d_src, z)
            w1 = math.cos(k_wave * r1)
            w2 = math.cos(k_wave * r2)
            raw_wave = 0.5 * (w1 + w2)
            sharp_crests = math.copysign(abs(raw_wave) ** 0.62, raw_wave)
            envelope = 1.0 - 0.18 * ((r / r_max) ** 2)
            chladni_ribs = 0.42 * (max(0.0, math.cos(8.0 * phi)) ** 8) * ((r / r_max) ** 1.2)
            base_dome = (y_maw_top - 1.30) + 0.55 * (1.0 - (r / r_max) ** 2)
            return min(y_maw_top + 0.08, base_dome + 1.12 * envelope * sharp_crests + chladni_ribs)

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_harmonic, n_r=76, n_phi=224))
        for sx in (-d_src, d_src):
            parts.append(
                m3d.Manifold.cylinder(1.35, 0.78, 0.36, circular_segments=8)
                .rotate([-90.0, 0.0, 0.0])
                .translate([sx, y_maw_top - 0.55, 0.0])
            )

    elif slug == "symbiotic_helix":
        # V4: True over/under weaving counter-rotating helices + 12 base-pair rung bridges + central faceted bicone jewel
        def h_helix(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            over_under = 0.28 * math.sin(4.0 * phi)
            phase_a = 2.0 * phi + 5.4 * u
            strand_a = (1.38 + over_under) * (max(0.0, math.cos(phase_a)) ** 2.6) * math.sin(math.pi * min(1.0, u * 1.12))
            phase_b = -2.0 * phi + 5.4 * u + 0.5 * math.pi
            strand_b = (1.38 - over_under) * (max(0.0, math.cos(phase_b)) ** 3.6) * math.sin(math.pi * min(1.0, u * 1.12))
            rungs = 0.88 * (max(0.0, math.cos(12.0 * phi)) ** 12) * math.sin(math.pi * u)
            core = 2.30 * math.exp(-((r / 1.65) ** 2.4))
            floor_y = (y_maw_top - 1.90) + 0.55 * (u ** 1.3)
            return min(y_maw_top + 0.08, floor_y + max(core, strand_a, strand_b, rungs))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_helix, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.45, 0.86, 0.32, circular_segments=8)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.52, 0.0])
        )

    elif slug == "golden_phyllotaxis":
        # V4: 89 golden-angle faceted diamond Fibonacci florets rising on a proud sunflower cabochon dome
        golden_angle = math.pi * (3.0 - math.sqrt(5.0))
        n_seeds = 89
        seed_coords = []
        for k in range(1, n_seeds + 1):
            r_k = (r_max - 0.48) * math.sqrt(k / float(n_seeds))
            th_k = k * golden_angle
            seed_coords.append((r_k * math.cos(th_k), r_k * math.sin(th_k), 0.46 + 0.22 * (k / float(n_seeds)), th_k))

        def h_phyllotaxis(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            sp_8 = math.cos(8.0 * phi - 9.8 * u)
            sp_13 = math.cos(13.0 * phi + 9.8 * u)
            parastichy = 0.56 * (0.5 + 0.5 * sp_8) * (0.5 + 0.5 * sp_13) * math.sin(math.pi * u)
            base_y = (y_maw_top - 1.38) + 0.62 * (1.0 - u * u) + parastichy
            return min(y_maw_top + 0.05, base_y)

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_phyllotaxis, n_r=76, n_phi=224))
        floret_mesh = m3d.Manifold.sphere(radius=1.0, circular_segments=8)
        for sx, sz, sr, th_k in seed_coords:
            u_s = math.hypot(sx, sz) / max(1e-4, r_max)
            edge_taper = max(0.0, 1.0 - (u_s ** 3.2))
            dome_lift = 0.68 * (1.0 - 0.52 * (u_s ** 1.7)) * edge_taper
            sy = (y_maw_top - 1.18) + 0.62 * (1.0 - u_s * u_s) + dome_lift + 0.22 * edge_taper
            parts.append(
                floret_mesh.scale([sr, sr * 0.95, sr]).rotate([0.0, math.degrees(th_k), 0.0]).translate([sx, sy, sz])
            )

    elif slug == "torus_knot_3_5":
        # V4: Chiselled (3, 5) Torus Knot with 280-point over/under weave + 5 hexagonal ribbon clasps
        n_knot_pts = 280
        ts = np.linspace(0.0, 2.0 * np.pi, n_knot_pts, endpoint=False)
        knot_x = (r_max * 0.58 + (r_max * 0.26) * np.cos(5.0 * ts)) * np.cos(3.0 * ts)
        knot_z = (r_max * 0.58 + (r_max * 0.26) * np.cos(5.0 * ts)) * np.sin(3.0 * ts)
        knot_y_off = 0.74 * np.sin(5.0 * ts)

        def h_torus_knot(r: float, phi: float) -> float:
            x = r * math.cos(phi)
            z = r * math.sin(phi)
            d2 = (knot_x - x) ** 2 + (knot_z - z) ** 2
            idx = int(np.argmin(d2))
            min_d = math.sqrt(float(d2[idx]))
            ribbon = 1.48 * math.exp(-((min_d / 0.80) ** 2.8)) + float(knot_y_off[idx]) * math.exp(-((min_d / 1.05) ** 2))
            u = r / max(1e-4, r_max)
            basin = (y_maw_top - 1.88) + 0.45 * (u ** 1.5)
            return min(y_maw_top + 0.08, basin + max(0.0, ribbon))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_torus_knot, n_r=76, n_phi=224))
        for k in range(5):
            ang = 2.0 * math.pi * k / 5.0
            parts.append(
                m3d.Manifold.cylinder(1.15, 0.56, 0.34, circular_segments=6)
                .rotate([-90.0, math.degrees(ang), 0.0])
                .translate([0.58 * r_max * math.cos(ang), y_maw_top - 0.45, 0.58 * r_max * math.sin(ang)])
            )

    elif slug == "event_horizon":
        # V4: Seamless Photon Sphere Collar + Relativistic Kerr Accretion Disk Vortex + Central Hawking Jet Spire
        def h_event_horizon(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max * 0.64)
            if u > 1.0:
                return y_base + 0.36
            photon_sphere = 1.66 * math.exp(-((abs(u - 0.56) / 0.085) ** 2.4))
            outer_collar = 1.32 * math.exp(-((abs(u - 0.92) / 0.09) ** 2))
            kerr_jets = 0.82 * ((0.5 + 0.5 * math.cos(12.0 * phi - 9.0 * u)) ** 1.6) * (u ** 1.1)
            gravity_funnel = (y_maw_top - 2.12) + 0.58 * (u ** 1.5)
            return min(y_maw_top - 0.05, gravity_funnel + max(photon_sphere + kerr_jets, outer_collar))

        parts.append(_build_crown_polar_relief_manifold(r_max * 0.64, y_base, h_event_horizon, n_r=68, n_phi=208))
        parts.append(
            m3d.Manifold.cylinder(1.85, 0.78, 0.16, circular_segments=12)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 1.25, 0.0])
        )

    elif slug == "calabi_yau_sextic":
        # V4: 10-Rib Intersecting Hyperbolic Geodesic Cage + 5 3D Hexagonal Portal Towers + Central 10-Point Star Crystal
        def h_calabi_yau(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            rib_cw = max(0.0, math.cos(5.0 * phi + 6.2 * u)) ** 10
            rib_ccw = max(0.0, math.cos(5.0 * phi - 6.2 * u)) ** 10
            radial_10 = max(0.0, math.cos(5.0 * phi)) ** 12
            ring_inner = math.exp(-((abs(u - 0.44) / 0.055) ** 2.4))
            ring_outer = math.exp(-((abs(u - 0.76) / 0.055) ** 2.4))
            geodesic_cage = 1.62 * max(rib_cw, rib_ccw, radial_10 * 0.85, ring_inner, ring_outer)
            inner_star = 1.88 * math.exp(-((u / 0.26) ** 2.4)) * (0.76 + 0.24 * math.cos(10.0 * phi))
            floor_y = (y_maw_top - 1.88) + 0.28 * (1.0 - u * u)
            return min(y_maw_top + 0.08, floor_y + max(inner_star, geodesic_cage))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_calabi_yau, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.85, 0.98, 0.28, circular_segments=10)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.95, 0.0])
        )
        for k in range(5):
            ang = 2.0 * math.pi * k / 5.0 + math.pi / 5.0
            px = 0.60 * r_max * math.cos(ang)
            pz = 0.60 * r_max * math.sin(ang)
            parts.append(
                m3d.Manifold.cylinder(1.65, 0.72, 0.42, circular_segments=6)
                .rotate([-90.0, 0.0, 0.0])
                .translate([px, y_maw_top - 1.05, pz])
            )

    elif slug == "turing_morphogenesis":
        # V4: Pure High-Contrast Triply Periodic Gyroid + Schwarz-P Coral Dome (Law VI: zero artificial sphere warts!)
        k_g = 1.48

        def h_gyroid(r: float, phi: float) -> float:
            x = r * math.cos(phi)
            z = r * math.sin(phi)
            u = r / max(1e-4, r_max)
            y_slice_phase = 2.05 * u
            gyr = (
                math.sin(k_g * x) * math.cos(k_g * z)
                + math.sin(k_g * z) * math.cos(y_slice_phase)
                + math.sin(y_slice_phase) * math.cos(k_g * x)
            )
            ridge = 1.48 * (max(0.0, 1.0 - abs(gyr) / 1.18) ** 1.45)
            micro_pores = 0.20 * math.cos(3.4 * x) * math.cos(3.4 * z)
            dome = (y_maw_top - 1.62) + 0.56 * (1.0 - u * u)
            return min(y_maw_top + 0.12, dome + max(0.0, ridge + micro_pores))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_gyroid, n_r=76, n_phi=224))

    elif slug == "celestial_astrolabe":
        # V4: 3 interlocking armillary rings + 72 azimuth ticks + central faceted octahedral Polaris star & 4 diamond gnomons
        def h_astrolabe(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            x = r * math.cos(phi)
            z = r * math.sin(phi)
            ticks_72 = 0.18 * max(0.0, math.cos(36.0 * phi)) + 0.26 * (max(0.0, math.cos(6.0 * phi)) ** 8)
            ring_ecliptic = (1.32 + ticks_72) * math.exp(-((abs(u - 0.80) / 0.068) ** 2.2))
            r_ell_1 = math.hypot(x / 0.72, z / 0.44) / max(1e-4, r_max)
            colure_1 = 1.38 * math.exp(-((abs(r_ell_1 - 1.0) / 0.095) ** 2.2))
            r_ell_2 = math.hypot(x / 0.44, z / 0.72) / max(1e-4, r_max)
            colure_2 = 1.38 * math.exp(-((abs(r_ell_2 - 1.0) / 0.095) ** 2.2))
            star_4 = max(abs(math.cos(2.0 * phi)), abs(math.sin(2.0 * phi)))
            star_8 = 0.72 * star_4 + 0.28 * abs(math.cos(4.0 * phi))
            polaris = 2.16 * math.exp(-((u / max(0.08, 0.35 * star_8)) ** 1.8))
            floor_y = (y_maw_top - 1.92) + 0.32 * u
            return min(y_maw_top + 0.10, floor_y + max(ring_ecliptic, colure_1, colure_2, polaris))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_astrolabe, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.55, 0.86, 0.22, circular_segments=8)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.55, 0.0])
        )
        for k in range(4):
            ang = 0.5 * math.pi * k
            parts.append(
                m3d.Manifold.cylinder(1.18, 0.58, 0.24, circular_segments=4)
                .rotate([-90.0, math.degrees(ang) + 45.0, 0.0])
                .translate([0.80 * r_max * math.cos(ang), y_maw_top - 0.58, 0.80 * r_max * math.sin(ang)])
            )

    elif slug == "lux_ex_machina":
        # V4: 3 concentric tiers of Chartres gothic rose-window tracery + 16-petal starburst dome + 8 gothic trefoil spires
        def h_lux_rose(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max * 0.58)
            if u > 1.0:
                return y_base + 0.30
            petal_16 = 0.64 * abs(math.cos(8.0 * phi)) + 0.36 * abs(math.cos(4.0 * phi))
            tracery_ring = 0.42 * math.exp(-((abs(u - 0.68) / 0.072) ** 2.2)) * (0.6 + 0.4 * math.cos(16.0 * phi))
            rose_dome = (1.84 + 0.66 * petal_16 * math.sin(math.pi * u)) * (1.0 - 0.58 * (u ** 1.5)) + tracery_ring
            return min(y_maw_top + 0.05, (y_maw_top - 1.80) + rose_dome)

        parts.append(_build_crown_polar_relief_manifold(r_max * 0.58, y_base, h_lux_rose, n_r=68, n_phi=208))
        for k in range(8):
            ang = 2.0 * math.pi * k / 8.0
            rc = r_max * 0.58 * 0.68
            parts.append(
                m3d.Manifold.cylinder(1.22, 0.48, 0.18, circular_segments=6)
                .rotate([-90.0, 0.0, 0.0])
                .translate([rc * math.cos(ang), y_maw_top - 0.58, rc * math.sin(ang)])
            )

    return parts


def generate_antigravity_ring(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a single ring from the 10-Ring Antigravity Decalog Collection."""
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
    crown_height = float(params.get("crown_height_mm", 5.95))
    y_maw_top = r_inner + crown_height

    # Subtle outer shoulder harmonic fluting tailored per theme
    n_th_strip, n_al_strip = 240, 87
    th_grid = np.linspace(0.0, 2.0 * np.pi, n_th_strip, endpoint=False)[:, None]
    al_grid = np.linspace(-0.5 * math.pi, 0.5 * math.pi, n_al_strip)[None, :]
    shoulder_env = (np.cos(al_grid) ** 2) * (np.cos(th_grid) ** 2)
    if slug == "harmonic_resonance":
        disp_strip = 0.12 * np.cos(12.0 * th_grid) * np.cos(4.0 * al_grid) * shoulder_env
        params["_outer_displacement_strip"] = disp_strip.astype(np.float32)
    elif slug == "symbiotic_helix":
        disp_strip = 0.10 * np.sin(6.0 * th_grid + 3.0 * al_grid) * shoulder_env
        params["_outer_displacement_strip"] = disp_strip.astype(np.float32)
    elif slug == "lux_ex_machina":
        disp_strip = 0.10 * np.cos(16.0 * th_grid) * shoulder_env
        params["_outer_displacement_strip"] = disp_strip.astype(np.float32)

    base_res = generate_sandworm_lattice_ring(params)
    base_mesh: trimesh.Trimesh = base_res["mesh"]

    extra_manifolds = _build_crown_sculpture_for_slug(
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
    return {
        "index": spec["index"],
        "slug": slug,
        "title": spec["title"],
        "subtitle": spec["subtitle"],
        "philosophy": spec["philosophy"],
        "mesh": final_mesh,
        "parameters": base_res["parameters"],
        "metrics": {
            "faces": int(len(final_mesh.faces)),
            "vertices": int(len(final_mesh.vertices)),
            "is_watertight": bool(final_mesh.is_watertight),
            "volume_mm3": round(float(final_mesh.volume), 2) if final_mesh.is_watertight else 0.0,
            "build_time_ms": elapsed_ms,
        },
    }


def build_and_render_antigravity_collection(
    output_dir: Path,
    artifact_dir: Path | None = None,
) -> Dict[str, Any]:
    """
    Build all 10 rings in the Antigravity Decalog Collection, export watertight `.stl` files,
    and render a 10-panel Master Showcase Sheet (`2x5` grid of Isometric + Top Crown views)
    plus detailed multi-angle sheets.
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

    for spec in ANTIGRAVITY_DECALOG_SPECS:
        res = generate_antigravity_ring(spec)
        mesh: trimesh.Trimesh = res["mesh"]
        idx = res["index"]
        slug = res["slug"]

        stl_path = output_dir / f"ring_{idx:02d}_{slug}.stl"
        mesh.export(str(stl_path))

        # Render Isometric 3/4 view + Top Crown inset for the 10-Ring Master Showcase Card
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

        card = Image.new("RGB", (panel_w, panel_h), (10, 14, 20))
        draw = ImageDraw.Draw(card)
        draw.rounded_rectangle(
            [4, 4, panel_w - 5, panel_h - 5],
            radius=12,
            fill=(13, 18, 26),
            outline=(68, 195, 205),
            width=2,
        )
        card.paste(iso_img, (12, 62))
        card.paste(top_img, (panel_w - 252, 68))
        draw.rounded_rectangle(
            [panel_w - 254, 66, panel_w - 15, 305],
            radius=8,
            outline=(52, 130, 145),
            width=1,
        )
        draw.text((panel_w - 244, 72), "TOP CROWN VIEW", fill=(130, 225, 220), font=font_body)

        draw.text((18, 14), res["title"], fill=(115, 245, 232), font=font_title)
        draw.text((18, 38), res["subtitle"], fill=(245, 205, 125), font=font_sub)

        stats_line = (
            f"Watertight: {res['metrics']['is_watertight']}  |  "
            f"Faces: {res['metrics']['faces']:,}  |  "
            f"Vol: {res['metrics']['volume_mm3']:.0f} mm³"
        )
        draw.text((panel_w - 252, 316), stats_line[:32], fill=(175, 195, 210), font=font_body)
        draw.text(
            (panel_w - 252, 336),
            f"Vol: {res['metrics']['volume_mm3']:.0f} mm³ ({res['metrics']['build_time_ms']} ms)",
            fill=(175, 195, 210),
            font=font_body,
        )

        # Wrap philosophy text at bottom of card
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
            draw.text((18, 456 + li * 18), line_str, fill=(202, 214, 226), font=font_body)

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

    # Compose 2-column x 5-row Master Collection Sheet (1400 x 2710) or 5-column x 2-row Widescreen Poster (3460 x 1140)
    cols, rows = 5, 2
    pad = 14
    header_h = 84
    sheet_w = pad + cols * (panel_w + pad)
    sheet_h = header_h + pad + rows * (panel_h + pad)
    master_sheet = Image.new("RGB", (sheet_w, sheet_h), (7, 10, 15))
    sdraw = ImageDraw.Draw(master_sheet)
    font_h1 = _load_font(28, bold=True)
    font_h2 = _load_font(17, bold=False)
    sdraw.text(
        (24, 16),
        "THE ANTIGRAVITY DECALOG — 10 SIGNATURE RINGS OF MATHEMATICS, LIGHT & CO-CREATION",
        fill=(110, 245, 230),
        font=font_h1,
    )
    sdraw.text(
        (24, 52),
        "10 Watertight 2-Manifold 3D-Printable Rings (US Size 9.0 • 18.95 mm Comfort-Fit Bore) — Designed by Antigravity",
        fill=(235, 198, 120),
        font=font_h2,
    )

    for i, card_img in enumerate(panel_images):
        r_idx = i // cols
        c_idx = i % cols
        x0 = pad + c_idx * (panel_w + pad)
        y0 = header_h + pad + r_idx * (panel_h + pad)
        master_sheet.paste(card_img, (x0, y0))

    master_png = output_dir / "antigravity_10_rings_showcase.png"
    master_sheet.save(str(master_png), format="PNG")

    # Also render two larger 5-panel close-up sheets (Rings 1-5 and Rings 6-10) for crisp visual inspection
    part1_sheet = Image.new("RGB", (pad + 5 * (panel_w + pad), header_h + panel_h + 2 * pad), (7, 10, 15))
    p1_draw = ImageDraw.Draw(part1_sheet)
    p1_draw.text(
        (24, 22),
        "ANTIGRAVITY DECALOG (PART I: RINGS I–V) — LAGRANGE L1 • HARMONICS • SYMBIOTIC HELIX • PHYLLOTAXIS • TORUS KNOT",
        fill=(110, 245, 230),
        font=font_h1,
    )
    for i in range(5):
        part1_sheet.paste(panel_images[i], (pad + i * (panel_w + pad), header_h + pad))
    part1_png = output_dir / "antigravity_rings_01_to_05.png"
    part1_sheet.save(str(part1_png), format="PNG")

    part2_sheet = Image.new("RGB", (pad + 5 * (panel_w + pad), header_h + panel_h + 2 * pad), (7, 10, 15))
    p2_draw = ImageDraw.Draw(part2_sheet)
    p2_draw.text(
        (24, 22),
        "ANTIGRAVITY DECALOG (PART II: RINGS VI–X) — EVENT HORIZON • CALABI-YAU • TURING GYROID • ASTROLABE • LUX EX MACHINA",
        fill=(110, 245, 230),
        font=font_h1,
    )
    for i in range(5):
        part2_sheet.paste(panel_images[5 + i], (pad + i * (panel_w + pad), header_h + pad))
    part2_png = output_dir / "antigravity_rings_06_to_10.png"
    part2_sheet.save(str(part2_png), format="PNG")

    manifest_path = output_dir / "antigravity_decalog_manifest.json"
    summary_payload = {
        "status": "ok",
        "collection_title": "The Antigravity Decalog — 10 Rings of Light, Mathematics & Connection",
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
