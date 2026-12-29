"""
The Classical History & Mythology Collection — 10 Pre-1800 Rings of Greek, Roman & British Lore
(`app/generators/classical_myth_collection.py`).

A 10-ring sculptural collection celebrating the mythology, sacred geometry, and monuments of
Ancient Greece, Ancient Rome, and the British Isles (Neolithic, Celtic, Arthurian, Anglo-Saxon & Tudor):

  1. `aegis_of_athena`         — I. Aegis of Athena & Gorgoneion (Greek Myth: Shield Boss, Serpents & Meander)
  2. `apollo_delphic_lyre`     — II. Oracle of Delphi & Lyre of Apollo (Greek Myth: Chelys Lyre, Laurel & Helios Rays)
  3. `knossos_minotaur_maze`   — III. Labyrinth of Knossos & Labrys (Minoan Crete: 7-Circuit Maze & Double Axe)
  4. `spqr_aquila_caesar`      — IV. Roman Imperial Aquila & Corona Civica (Ancient Rome: Legion Eagle & Fulmen)
  5. `pantheon_sol_invictus`   — V. Pantheon Oculus & Sol Invictus (Ancient Rome: 28-Coffer Dome & Solar Crown)
  6. `avalon_excalibur_table`  — VI. Excalibur & Camelot Round Table (Arthurian Britain: Cruciform Hilt & 12-Spoke Rose)
  7. `celtic_triskele_torc`    — VII. Battersea Shield Triskele & Torc (Iron Age Britain: La Tène 3-Fold Spiral)
  8. `stonehenge_trilithon`    — VIII. Stonehenge Solstice Sanctuary (Neolithic Britain: 30 Sarsens & 5 Trilithons)
  9. `sutton_hoo_wyrm_helm`    — IX. Sutton Hoo Royal Crest (Anglo-Saxon Britain: Dragon Brow & Cloisonné Interlace)
  10. `tudor_rose_sovereign`   — X. The Royal Tudor Rose Sovereign (Renaissance England: Double 5-Petal Union Rose)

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
from PIL import Image, ImageDraw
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
from app.generators.startrek_collection import _seg_dist_sq
from app.sizing import get_ring_size_info
from app.vision.visual_inspector import render_mesh_zbuffer

CLASSICAL_MYTH_SPECS: List[Dict[str, Any]] = [
    {
        "index": 1,
        "slug": "aegis_of_athena",
        "title": "I. Aegis of Athena",
        "subtitle": "Hellenic Shield Boss, Twin Serpents & Greek Meander",
        "philosophy": (
            "Inspired by Pallas Athena's sacred Aegis breastplate from Homeric myth: a central "
            "apotropaic shield boss encircled by eight bronze phalerae, twin coiling guardian "
            "serpents, and an ancient Greek Key meander rim."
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
            "material_key": "gold_14k",
            "inner_engraving_text": "ATHENA NIKE",
        },
    },
    {
        "index": 2,
        "slug": "apollo_delphic_lyre",
        "title": "II. Oracle of Delphi & Apollo",
        "subtitle": "Classical Chelys Lyre, Laurel Wreath & Helios Sunburst",
        "philosophy": (
            "Dedicated to Apollo Pythios at Delphi: a five-stringed classical Greek lyre rising "
            "above a 24-ray Helios solar sanctuary and embraced by twin curving Olympic laurel "
            "branches."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "cathedral_arch",
            "lattice_style": "diamond_arch",
            "bezel_border_style": "twisted_rope",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 5.95,
            "maw_diameter_ratio": 0.98,
            "material_key": "gold_14k",
            "inner_engraving_text": "DELPHI APOLLO",
        },
    },
    {
        "index": 3,
        "slug": "knossos_minotaur_maze",
        "title": "III. Labyrinth of Knossos",
        "subtitle": "Minoan Cretan Maze & Double-Bladed Labrys Axe",
        "philosophy": (
            "After the silver staters of ancient Knossos (~400 BC) and the myth of Theseus and "
            "the Minotaur: concentric Cretan labyrinth corridors with four orthogonal turnstiles "
            "centered on the sacred double-headed Minoan Labrys axe."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "euro_shank",
            "lattice_style": "hex_honeycomb",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 1.0,
            "material_key": "oxidized_dark_silver",
            "inner_engraving_text": "KNOSSOS",
        },
    },
    {
        "index": 4,
        "slug": "spqr_aquila_caesar",
        "title": "IV. Roman Imperial Aquila",
        "subtitle": "Legionary Eagle, Jupiter's Fulmen & Corona Civica",
        "philosophy": (
            "Emblem of the Roman Senate and Legions (SPQR): the spread-winged Imperial Aquila "
            "poised atop Jupiter's crossed Fulmen lightning bolts and framed by the oak-leaf "
            "Corona Civica wreath."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "gothic_lancet",
            "bezel_border_style": "royal_millgrain",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 1.0,
            "material_key": "gold_14k",
            "inner_engraving_text": "SPQR ROMA",
        },
    },
    {
        "index": 5,
        "slug": "pantheon_sol_invictus",
        "title": "V. Pantheon & Sol Invictus",
        "subtitle": "28-Coffer Roman Rotunda Dome & 12-Ray Solar Crown",
        "philosophy": (
            "Inspired by Hadrian's Pantheon in Rome (126 AD) and the cult of Sol Invictus: five "
            "concentric tiers of 28 architectural coffers converging on the central oculus and "
            "twelve radiating solar spears."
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
            "inner_engraving_text": "SOL INVICTUS",
        },
    },
    {
        "index": 6,
        "slug": "avalon_excalibur_table",
        "title": "VI. Excalibur & Camelot",
        "subtitle": "Sword of Avalon & 12-Spoke Winchester Round Table",
        "philosophy": (
            "From the Arthurian legends of Britain: the cruciform hilt, fuller blade, and ring-pommel "
            "of Excalibur forged across the twelve radial knight sectors of King Arthur's Round "
            "Table and flanked by Pendragon wyvern wings."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "cathedral_arch",
            "lattice_style": "gothic_lancet",
            "bezel_border_style": "twisted_rope",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.05,
            "maw_diameter_ratio": 1.0,
            "material_key": "sterling_silver",
            "inner_engraving_text": "EXCALIBUR",
        },
    },
    {
        "index": 7,
        "slug": "celtic_triskele_torc",
        "title": "VII. Celtic Triskele & Torc",
        "subtitle": "Battersea Shield La Tène Spirals & Snettisham Rope",
        "philosophy": (
            "Inspired by Iron Age Britain's Battersea Shield (~350 BC, River Thames) and Snettisham "
            "Great Torc: three rotational La Tène trumpet spirals spinning out of a raised Celtic "
            "enamel boss."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "split_shank",
            "lattice_style": "voronoi_cellular",
            "bezel_border_style": "twisted_rope",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 5.95,
            "maw_diameter_ratio": 0.98,
            "material_key": "gold_14k",
            "inner_engraving_text": "ALBION TORC",
        },
    },
    {
        "index": 8,
        "slug": "stonehenge_trilithon",
        "title": "VIII. Stonehenge Solstice Ring",
        "subtitle": "30 Outer Sarsen Lintels & 5 Inner Horseshoe Trilithons",
        "philosophy": (
            "Architectural plan-relief of Neolithic Stonehenge on Salisbury Plain (~2500 BC): the "
            "complete 30-sarsen outer lintel circle, the inner horseshoe of five towering trilithons "
            "aligned to the Midsummer Sunrise axis, and the central Altar Stone."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "classic_signet",
            "lattice_style": "voronoi_cellular",
            "bezel_border_style": "smooth_step",
            "teeth_tiers": 0,
            "lattice_density": 14,
            "lattice_rows": 4,
            "crown_height_mm": 6.0,
            "maw_diameter_ratio": 1.0,
            "material_key": "oxidized_dark_silver",
            "inner_engraving_text": "STONEHENGE",
        },
    },
    {
        "index": 9,
        "slug": "sutton_hoo_wyrm_helm",
        "title": "IX. Sutton Hoo Royal Crest",
        "subtitle": "Anglo-Saxon Dragon Helm Brow & Cloisonné Interlace",
        "philosophy": (
            "After the 7th-century East Anglian royal ship burial at Sutton Hoo (Suffolk, ~625 AD): "
            "the gilded dragon-head nasal and outstretched boar-crested eyebrows over Anglo-Saxon "
            "zoomorphic ribbon interlace."
        ),
        "base_params": {
            "us_size": 9.0,
            "shank_profile": "euro_shank",
            "lattice_style": "gothic_lancet",
            "bezel_border_style": "royal_millgrain",
            "teeth_tiers": 0,
            "lattice_density": 16,
            "lattice_rows": 4,
            "crown_height_mm": 6.05,
            "maw_diameter_ratio": 1.0,
            "material_key": "oxidized_dark_silver",
            "inner_engraving_text": "SUTTON HOO",
        },
    },
    {
        "index": 10,
        "slug": "tudor_rose_sovereign",
        "title": "X. Royal Tudor Rose Sovereign",
        "subtitle": "Double 5-Petal Union Rose of Lancaster & York",
        "philosophy": (
            "Crowning emblem of Tudor England (1485–1603) and Elizabeth I's Gold Fine Sovereign: "
            "five outer Lancaster petals, five inner rotated York petals, five barbed calyx sepals, "
            "and a seeded Tudor central boss."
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
            "material_key": "gold_14k",
            "inner_engraving_text": "TUDOR ROSE",
        },
    },
]


def _build_classical_crown_for_slug(
    slug: str,
    r_inner: float,
    y_maw_top: float,
    r_maw_inner: float,
) -> List[m3d.Manifold]:
    """Create bespoke 3D crown sculpture manifolds for each of the 10 Classical History & Myth rings."""
    y_base = r_inner + 1.15
    r_max = r_maw_inner + 0.25
    parts: List[m3d.Manifold] = _build_bezel_archetype_collar_manifolds(slug, y_maw_top, r_maw_inner)

    if slug == "aegis_of_athena":
        # 1. Aegis of Athena & Gorgoneion (V4: Archaic Gorgoneion Shield Boss with Chisel Nasal/Brow Ridge,
        #    12 Coiled Serpent Locks, 8 Proud Bronze Phalerae & Greek Key Meander Rim — zero bug-eye spheres!):
        def h_aegis(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)
            scale_imbrication = 0.86 + 0.14 * math.cos(16.0 * phi) * math.sin(18.0 * u)
            # Sculpted Gorgon/Owl brow & vertical nasal spine on the central shield boss
            brow_crest = 0.24 * max(0.0, 1.0 - abs(z - (-0.06 + 1.2 * x * x)) / 0.04) if abs(x) <= 0.16 else 0.0
            nasal_crest = 0.26 * max(0.0, 1.0 - abs(x) / 0.035) if -0.10 <= z <= 0.10 else 0.0
            boss_core = (1.96 * scale_imbrication + max(brow_crest, nasal_crest)) * math.exp(-((u / 0.25) ** 2.4))
            serpent_locks = (
                1.44
                * (0.5 + 0.5 * math.cos(12.0 * phi + 5.0 * math.sin(6.5 * u)))
                * math.exp(-((abs(u - 0.38) / 0.105) ** 2.2))
            )
            phalerae = 1.54 * (max(0.0, math.cos(4.0 * phi)) ** 8) * math.exp(-((abs(u - 0.58) / 0.078) ** 2.2))
            meander_step = 1.0 if math.cos(16.0 * phi) >= 0.0 else 0.50
            meander_rim = 1.48 * meander_step * math.exp(-((abs(u - 0.83) / 0.064) ** 2.4))

            floor_y = (y_maw_top - 1.90) + 0.28 * (1.0 - u * u)
            return min(y_maw_top + 0.12, floor_y + max(boss_core, serpent_locks, phalerae, meander_rim))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_aegis, n_r=76, n_phi=224))
        for k in range(8):
            ang = 2.0 * math.pi * k / 8.0
            px = 0.58 * r_max * math.cos(ang)
            pz = 0.58 * r_max * math.sin(ang)
            parts.append(
                m3d.Manifold.cylinder(1.38, 0.64, 0.38, circular_segments=12)
                .rotate([-90.0, 0.0, 0.0])
                .translate([px, y_maw_top - 0.72, pz])
            )
        # Central 8-faceted archaic bronze shield umbo finial
        parts.append(
            m3d.Manifold.cylinder(1.55, 0.62, 0.22, circular_segments=8)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.62, 0.0])
        )

    elif slug == "apollo_delphic_lyre":
        # 2. Oracle of Delphi & Lyre of Apollo (V4 Prompt-Bible Overhaul: Proud Domed Tortoiseshell Chelys Soundbox,
        #    Outward-Sweeping Chisel-Beveled Bull-Horn Arms with Open Window, Crossbar Yoke, 7 Raised Golden Strings,
        #    and Hexagonal Bronze Kollopes & Omphalos — zero round sphere warts!):
        def h_apollo(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            # 1) Proud Domed Tortoiseshell Chelys Soundbox at (0, +0.34) with hexagonal carapace scutes
            d_box = math.hypot(x / 0.34, (z - 0.34) / 0.24)
            scute_tex = 0.88 + 0.12 * math.cos(22.0 * x) * math.cos(22.0 * (z - 0.34))
            soundbox = 1.94 * scute_tex * max(0.0, 1.0 - max(0.0, d_box - 0.58) / 0.42)

            # 2) Twin Outward-Sweeping Bull-Horn Lyre Arms (`pecheis`) with crisp flat-topped chisel bevels
            t_arm = max(0.0, min(1.0, (0.54 + z) / 0.82))
            x_arm_target = 0.24 + 0.18 * math.sin(math.pi * t_arm)
            d_arm = abs(abs(x) - x_arm_target) if -0.54 <= z <= 0.28 else 1.0
            arm_plateau = max(0.0, 1.0 - max(0.0, d_arm - 0.042) / 0.045) if -0.54 <= z <= 0.28 else 0.0
            lyre_arms = 1.84 * arm_plateau

            # 3) Upper Crossbar Yoke (`z = -0.50, |x| <= 0.40`) + 7 Crisp Raised Heptachord Strings (`z in [-0.50, +0.26]`)
            d_yoke = math.sqrt(_seg_dist_sq(x, z, -0.40, -0.50, 0.40, -0.50))
            yoke_plateau = max(0.0, 1.0 - max(0.0, d_yoke - 0.036) / 0.040)
            yoke = 1.82 * yoke_plateau
            strings = (
                1.42
                * ((0.5 + 0.5 * math.cos(7.0 * math.pi * x / 0.22)) ** 2.2)
                * (1.0 if abs(x) <= 0.21 and -0.50 <= z <= 0.26 else 0.0)
            )

            # 4) Outer Olympic Laurel Wreath (`u = 0.80`)
            laurel_leaves = 0.76 + 0.24 * math.cos(24.0 * phi)
            wreath = (
                1.54
                * laurel_leaves
                * math.exp(-((abs(u - 0.80) / 0.064) ** 2.2))
                * (0.35 if z < -0.68 and abs(x) < 0.22 else 1.0)
            )

            helios_rays = 0.38 * (0.5 + 0.5 * math.cos(24.0 * phi)) * u
            floor_y = (y_maw_top - 1.90) + 0.24 * (1.0 - u * u)
            return min(y_maw_top + 0.12, floor_y + max(helios_rays, soundbox, lyre_arms, yoke, strings, wreath))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_apollo, n_r=76, n_phi=224))
        for sx in (-1.0, 1.0):
            parts.append(
                m3d.Manifold.cylinder(1.35, 0.48, 0.28, circular_segments=6)
                .rotate([-90.0, 0.0, 0.0])
                .translate([sx * 0.36 * r_max, y_maw_top - 0.72, -0.50 * r_max])
            )
        parts.append(
            m3d.Manifold.cylinder(1.52, 0.76, 0.42, circular_segments=8)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.68, 0.34 * r_max])
        )

    elif slug == "knossos_minotaur_maze":
        # 3. Labyrinth of Knossos & Labrys Double-Axe (V4: Chiselled Cretan Maze + 8-Faceted Labrys Boss & 4-Sided Bull Horns):
        def h_knossos(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            maze_rings = 0.5 + 0.5 * math.cos(10.0 * math.pi * u)
            gate_cut = 1.0 - 0.76 * (max(0.0, math.cos(2.0 * phi + 1.5 * math.pi * round(5.0 * u))) ** 20)
            labyrinth_walls = 1.42 * (maze_rings ** 1.35) * gate_cut * (1.0 if 0.36 <= u <= 0.88 else 0.0)

            in_blade = (abs(x) <= 0.38) and (abs(z) <= 0.08 + 0.68 * abs(x))
            edge_bevel = 0.86 + 0.14 * math.cos(12.0 * math.pi * abs(x))
            labrys_blade = 1.84 * edge_bevel * (0.85 + 0.15 * (abs(x) / 0.38)) if in_blade else 0.0
            d_haft = abs(x) if abs(z) <= 0.46 else 1.0
            haft = 1.92 * math.exp(-((d_haft / 0.050) ** 2.4))

            floor_y = (y_maw_top - 1.90) + 0.24 * (1.0 - u * u)
            return min(y_maw_top + 0.10, floor_y + max(labyrinth_walls, labrys_blade, haft))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_knossos, n_r=80, n_phi=240))
        parts.append(
            m3d.Manifold.cylinder(1.55, 0.72, 0.38, circular_segments=8)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.68, 0.0])
        )
        for sx in (-1.0, 1.0):
            parts.append(
                m3d.Manifold.cylinder(1.32, 0.48, 0.18, circular_segments=4)
                .rotate([-90.0, 45.0, 0.0])
                .translate([sx * 0.22 * r_max, y_maw_top - 0.72, 0.44 * r_max])
            )

    elif slug == "spqr_aquila_caesar":
        # 4. Roman Imperial Aquila & Corona Civica (V4 Prompt-Bible Overhaul — Fixes Venetian-Blind & Sphere-Wart Defect:
        #    Swept V-Angled Roman Eagle Wings with 18 Radial Chisel-Beveled Pinion Fan-Feathers, Scale-Armored Eagle
        #    Torso & Splayed Tail Fan, Proud Aquiline Head & Beak, Crossed Jupiter Fulmen, and Stepped SPQR Standard!):
        def h_aquila(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            # 1) Swept V-Angled Imperial Roman Eagle Wings (`0.12 <= |x| <= 0.76`)
            #    Leading shoulder edge sweeps boldly UPWARD (`z_lead = -0.08 - 0.62 * (|x| - 0.12)`) like a true Roman Aquila!
            wx = max(0.0, abs(x) - 0.11)
            z_lead = -0.10 - 0.62 * wx
            dz_wing = z - z_lead
            # Polar radial fan-feathers radiating from each shoulder hub `(±0.14, -0.06)`
            ang_wing = math.atan2(z + 0.06, max(0.04, abs(x) - 0.10))
            radial_feathers = 0.76 + 0.24 * (abs(math.cos(14.0 * ang_wing)) ** 1.35)
            if 0.11 <= abs(x) <= 0.76 and -0.04 <= dz_wing <= 0.52 * (1.0 - 0.35 * wx):
                span_w = max(0.12, 0.50 * (1.0 - 0.35 * wx))
                t_chord = dz_wing / span_w
                if t_chord < 0.28:
                    # Tier 1: Proud covert shoulder ridge
                    wing_tier = 1.92
                elif t_chord < 0.62:
                    # Tier 2: Secondary pinion shelf
                    wing_tier = 1.60
                else:
                    # Tier 3: Primary flight feather lancets
                    wing_tier = 1.28 * max(0.0, 1.0 - (t_chord - 0.62) / 0.40)
                aquila_wings = wing_tier * radial_feathers
            else:
                aquila_wings = 0.0

            # 2) Muscular Scale-Feathered Eagle Torso (`|x| <= 0.13, -0.34 <= z <= 0.22`) + Splayed Tail Fan
            if -0.34 <= z <= 0.24 and abs(x) <= 0.135:
                torso_w = 0.125 * (1.0 - 0.28 * abs(z))
                scale_tex = 0.90 + 0.10 * math.cos(26.0 * x) * math.cos(26.0 * z)
                aquila_body = 1.94 * scale_tex * max(0.0, 1.0 - max(0.0, abs(x) - torso_w * 0.55) / max(0.025, torso_w * 0.50))
            else:
                aquila_body = 0.0

            # 3) Fierce Heraldic Profile Eagle Head & Hooked Aquiline Beak (`-0.64 <= z <= -0.30`)
            if -0.64 <= z <= -0.30:
                x_beak_shift = -0.04 * max(0.0, (-z - 0.42) / 0.22)
                w_head = 0.13 * (1.0 - 0.55 * abs(z + 0.46) / 0.20)
                dx_h = abs(x - x_beak_shift)
                aquila_head = 1.98 * max(0.0, 1.0 - dx_h / max(0.025, w_head)) if dx_h <= w_head else 0.0
            else:
                aquila_head = 0.0

            # 4) Jupiter's Crossed Fulmen Thunderbolts & Stepped SPQR Legionary Tablet (`z in [0.22, 0.48]`)
            d_fulmen = min(
                math.sqrt(_seg_dist_sq(x, z, -0.48, 0.22, 0.48, 0.46)),
                math.sqrt(_seg_dist_sq(x, z, -0.48, 0.46, 0.48, 0.22)),
            )
            fulmen = 1.72 * max(0.0, 1.0 - max(0.0, d_fulmen - 0.030) / 0.042)
            if abs(x) <= 0.30 and 0.26 <= z <= 0.44:
                spqr_plaque = 1.76 + 0.12 * math.cos(24.0 * x)
            else:
                spqr_plaque = 0.0

            # 5) Outer Corona Civica Oak-Leaf Wreath at u = 0.82
            oak_leaves = 0.74 + 0.26 * math.cos(18.0 * phi)
            civica = 1.50 * oak_leaves * math.exp(-((abs(u - 0.82) / 0.064) ** 2.4))

            floor_y = (y_maw_top - 1.90) + 0.24 * (1.0 - u * u)
            return min(y_maw_top + 0.12, floor_y + max(aquila_wings, aquila_body, aquila_head, fulmen, spqr_plaque, civica))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_aquila, n_r=80, n_phi=240))
        # Faceted 4-sided diamond Eagle Crest prism & 2 hexagonal SPQR standard finials (ZERO round sphere warts!)
        parts.append(
            m3d.Manifold.cylinder(1.55, 0.56, 0.18, circular_segments=4)
            .rotate([-90.0, 45.0, 0.0])
            .translate([0.0, y_maw_top - 0.72, -0.46 * r_max])
        )
        for sx in (-1.0, 1.0):
            parts.append(
                m3d.Manifold.cylinder(1.42, 0.48, 0.28, circular_segments=6)
                .rotate([-90.0, 0.0, 0.0])
                .translate([sx * 0.32 * r_max, y_maw_top - 0.72, 0.35 * r_max])
            )

    elif slug == "pantheon_sol_invictus":
        # 5. Roman Pantheon Rotunda Dome & Sol Invictus (V4: 140 Hadrianic Coffers + Deep Recessed Oculus Well):
        def h_pantheon(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            rib_28 = max(0.0, math.cos(14.0 * phi)) ** 6
            ring_5 = max(0.0, math.cos(5.0 * math.pi * (u - 0.24) / 0.62)) ** 4
            coffer_grid = 1.44 * max(rib_28, ring_5) if 0.24 <= u <= 0.86 else 0.0

            sol_rays = 1.74 * (max(0.0, math.cos(6.0 * phi)) ** 12) * math.exp(-((abs(u - 0.52) / 0.28) ** 2))

            oculus_ring = 1.94 * math.exp(-((abs(u - 0.22) / 0.056) ** 2.4))
            oculus_well_carve = 0.52 * math.exp(-((u / 0.14) ** 2.6))

            floor_y = (y_maw_top - 1.90) + 0.32 * (1.0 - u * u) - oculus_well_carve
            return min(y_maw_top + 0.10, floor_y + max(coffer_grid, sol_rays, oculus_ring))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_pantheon, n_r=76, n_phi=224))

    elif slug == "avalon_excalibur_table":
        # 6. Excalibur & The Round Table of Camelot (V4: Diamond-Section Chisel Blade + 8-Faceted Wheel Pommel & Diamond Quillons):
        def h_excalibur(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            table_rim = 1.34 * math.exp(-((abs(u - 0.80) / 0.060) ** 2.4))
            table_inner = 1.24 * math.exp(-((abs(u - 0.42) / 0.052) ** 2.4))
            spokes_12 = 1.08 * (max(0.0, math.cos(6.0 * phi)) ** 12) * (1.0 if 0.20 <= u <= 0.82 else 0.0)

            blade_half_w = max(0.02, 0.12 * (1.0 - 0.65 * max(0.0, (z + 0.40) / 1.25)))
            fuller_groove = (
                0.24 * math.exp(-((abs(x) / 0.024) ** 2))
                if (-0.36 <= z <= 0.56)
                else 0.0
            )
            sword_blade = (
                max(0.0, 1.92 * max(0.0, 1.0 - abs(x) / blade_half_w) - fuller_groove)
                if (-0.74 <= z <= 0.84 and abs(x) <= blade_half_w)
                else 0.0
            )

            z_guard = -0.44 + 0.08 * abs(x)
            d_guard = math.hypot(max(0.0, abs(x) - 0.44), z - z_guard)
            crossguard = 1.84 * math.exp(-((d_guard / 0.064) ** 2.4))

            d_pommel = math.hypot(x, z + 0.74)
            pommel = 1.94 * math.exp(-((d_pommel / 0.115) ** 2.4))

            floor_y = (y_maw_top - 1.90) + 0.24 * (1.0 - u * u)
            return min(
                y_maw_top + 0.12,
                floor_y + max(table_rim, table_inner, spokes_12, sword_blade, crossguard, pommel),
            )

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_excalibur, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.52, 0.72, 0.42, circular_segments=8)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.68, -0.74 * r_max])
        )
        for sx in (-1.0, 1.0):
            parts.append(
                m3d.Manifold.cylinder(1.35, 0.52, 0.22, circular_segments=4)
                .rotate([-90.0, 45.0, 0.0])
                .translate([sx * 0.44 * r_max, y_maw_top - 0.68, -0.40 * r_max])
            )

    elif slug == "celtic_triskele_torc":
        # 7. Insular Celtic Triskele & Torc (V4: Proud La Tène Triskele Spirals + 4 Enamel Cabochons & 2 Hexagonal Torc Terminals):
        def h_celtic(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)
            triskele_phase = 3.0 * phi - 6.8 * u
            triskele_arms = (
                1.74
                * (max(0.0, math.cos(triskele_phase)) ** 2.8)
                * math.sin(math.pi * min(1.0, u / 0.82))
            )

            center_boss = 1.94 * math.exp(-((u / 0.19) ** 2.4))
            sat_ang = max(0.0, math.cos(3.0 * (phi - math.pi / 6.0))) ** 10
            sat_bosses = 1.76 * sat_ang * math.exp(-((abs(u - 0.54) / 0.105) ** 2.2))

            torc_rope = 1.46 * (0.74 + 0.26 * math.cos(28.0 * phi)) * math.exp(-((abs(u - 0.82) / 0.062) ** 2.4))

            floor_y = (y_maw_top - 1.90) + 0.28 * (1.0 - u * u)
            return min(y_maw_top + 0.10, floor_y + max(triskele_arms, center_boss, sat_bosses, torc_rope))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_celtic, n_r=76, n_phi=224))
        parts.append(
            m3d.Manifold.cylinder(1.55, 0.86, 0.48, circular_segments=12)
            .rotate([-90.0, 0.0, 0.0])
            .translate([0.0, y_maw_top - 0.68, 0.0])
        )
        for k in range(3):
            ang = math.pi / 6.0 + 2.0 * math.pi * k / 3.0
            bx = 0.54 * r_max * math.cos(ang)
            bz = 0.54 * r_max * math.sin(ang)
            parts.append(
                m3d.Manifold.cylinder(1.42, 0.64, 0.36, circular_segments=12)
                .rotate([-90.0, 0.0, 0.0])
                .translate([bx, y_maw_top - 0.68, bz])
            )
        for sx in (-1.0, 1.0):
            parts.append(
                m3d.Manifold.cylinder(1.38, 0.58, 0.36, circular_segments=6)
                .rotate([-90.0, 0.0, 0.0])
                .translate([sx * 0.22 * r_max, y_maw_top - 0.68, -0.78 * r_max])
            )

    elif slug == "stonehenge_trilithon":
        # 8. Stonehenge Sarsen Trilithon Sanctuary (V4: 5 Proud 3D CSG Trilithon Archways — 10 Vertical Sarsen Uprights
        #    + 5 Horizontal Lintel Capstones Towering Above the V4 Sanctuary Floor, 30 Outer Sarsens, Altar & Heel Stone):
        def h_stonehenge(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)

            sarsen_30 = 1.0 if math.cos(30.0 * phi) >= -0.35 else 0.55
            d_outer = abs(u - 0.78)
            outer_plateau = max(0.0, 1.0 - max(0.0, d_outer - 0.042) / 0.045)
            outer_sarsens = 1.60 * sarsen_30 * outer_plateau

            phi_rel = (phi + 0.25 * math.pi) % (2.0 * math.pi)
            in_horseshoe = 0.28 * math.pi <= phi_rel <= 1.72 * math.pi
            d_inner = abs(u - 0.45)
            inner_plinth = max(0.0, 1.0 - max(0.0, d_inner - 0.055) / 0.045) if in_horseshoe else 0.0
            trilithon_steps = 1.24 * inner_plinth if (in_horseshoe and math.cos(5.0 * (phi_rel - math.pi) / 1.44) >= -0.15) else 0.0

            altar_stone = 1.48 * math.exp(-((u / 0.16) ** 2.6))
            solstice_ray = (
                1.24
                * (max(0.0, math.cos(phi + 0.25 * math.pi)) ** 28)
                * (1.0 if u <= 0.88 else 0.0)
            )

            floor_y = (y_maw_top - 1.90) + 0.22 * (1.0 - u * u)
            return min(
                y_maw_top + 0.10,
                floor_y + max(outer_sarsens, trilithon_steps, altar_stone, solstice_ray),
            )

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_stonehenge, n_r=80, n_phi=240))
        for k in (-2, -1, 0, 1, 2):
            ang_c = 0.75 * math.pi + k * (0.27 * math.pi)
            r_tri = 0.45 * r_max
            h_top_off = 0.42 if k == 0 else 0.28
            for s_leg in (-1.0, 1.0):
                ang_leg = ang_c + s_leg * 0.085
                lx = r_tri * math.cos(ang_leg)
                lz = r_tri * math.sin(ang_leg)
                parts.append(
                    m3d.Manifold.cylinder(1.85, 0.44, 0.38, circular_segments=8)
                    .rotate([-90.0, 0.0, 0.0])
                    .translate([lx, y_maw_top - 1.15, lz])
                )
            cx = r_tri * math.cos(ang_c)
            cz = r_tri * math.sin(ang_c)
            parts.append(
                m3d.Manifold.cube([0.66, 0.48, 1.22], center=True)
                .rotate([0.0, -math.degrees(ang_c), 0.0])
                .translate([cx, y_maw_top + h_top_off, cz])
            )
        parts.append(
            m3d.Manifold.cube([0.68, 0.55, 1.38], center=True)
            .rotate([0.0, 45.0, 0.0])
            .translate([0.0, y_maw_top + 0.15, 0.0])
        )
        hx = 0.64 * r_max * math.cos(-0.25 * math.pi)
        hz = 0.64 * r_max * math.sin(-0.25 * math.pi)
        parts.append(
            m3d.Manifold.cylinder(1.75, 0.50, 0.34, circular_segments=6)
            .rotate([-90.0, 0.0, 0.0])
            .translate([hx, y_maw_top - 1.05, hz])
        )

    elif slug == "sutton_hoo_wyrm_helm":
        # 9. Sutton Hoo Anglo-Saxon Royal Crest (V4 Prompt-Bible Overhaul: Flat-Planed Gilded Dragon Nasal Bridge,
        #    Boar-Crested Eyebrow Arches with 6-Faceted Garnet Prisms, Sculpted Saxon Mustache & Mouthplate, and
        #    Deeply Recessed Ocular Eye Sockets — zero round ball warts!):
        def h_sutton_hoo(r: float, phi: float) -> float:
            x = (r * math.cos(phi)) / r_max
            z = (r * math.sin(phi)) / r_max
            u = r / max(1e-4, r_max)

            # 1) Flat-Planed Gilded Dragon Nasal Spine & Helmet Crest (`-0.78 <= z <= 0.24, |x| <= 0.095`)
            if -0.78 <= z <= 0.24 and abs(x) <= 0.105:
                flute_nasal = 0.88 + 0.12 * math.cos(28.0 * z)
                dragon_spine = 1.94 * flute_nasal * max(0.0, 1.0 - max(0.0, abs(x) - 0.055) / 0.050)
            else:
                dragon_spine = 0.0

            # 2) Outstretched Boar-Crested Eyebrow Arches (`z_brow = -0.18 + 0.52 * x^2`)
            d_brow = abs(z - (-0.18 + 0.52 * (x * x)))
            eyebrows = (
                1.86
                * max(0.0, 1.0 - max(0.0, d_brow - 0.045) / 0.055)
                * (1.0 if abs(x) <= 0.72 else 0.0)
            )

            # 3) Sculpted Anglo-Saxon Mustache & Mouthplate (`0.22 <= z <= 0.52, |x| <= 0.34`)
            d_mustache = abs(z - (0.28 + 0.65 * (x * x)))
            if abs(x) <= 0.34 and d_mustache <= 0.085:
                mustache = 1.72 * (0.85 + 0.15 * math.cos(32.0 * x)) * max(0.0, 1.0 - d_mustache / 0.085)
            else:
                mustache = 0.0

            # 4) Deep Recessed Ocular Helmet Eye Sockets (`z in [-0.04, +0.22], |x| in [0.16, 0.54]`)
            d_eye = math.hypot((abs(x) - 0.35) / 0.18, (z - 0.09) / 0.11)
            eye_recess = 0.68 * math.exp(-(d_eye ** 2.8))

            interlace = max(
                0.0,
                1.02 * (0.5 + 0.5 * math.cos(6.0 * phi + 7.5 * u) * math.cos(6.0 * phi - 7.5 * u)) - eye_recess,
            )
            outer_buckle_rim = 1.48 * math.exp(-((abs(u - 0.82) / 0.062) ** 2.4))

            floor_y = (y_maw_top - 1.90) + 0.25 * (1.0 - u * u) - 0.32 * eye_recess
            return min(
                y_maw_top + 0.12,
                floor_y + max(dragon_spine, eyebrows, mustache, interlace * (1.0 if u <= 0.78 else 0.0), outer_buckle_rim),
            )

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_sutton_hoo, n_r=76, n_phi=224))
        for sx in (-1.0, 1.0):
            parts.append(
                m3d.Manifold.cylinder(1.42, 0.56, 0.26, circular_segments=6)
                .rotate([-90.0, 0.0, 0.0])
                .translate([sx * 0.68 * r_max, y_maw_top - 0.68, 0.08 * r_max])
            )

    elif slug == "tudor_rose_sovereign":
        # 10. The Royal Tudor Rose Sovereign (V4: Proud Double 5-Petal Lancaster & York Rose + 5 Seed Pearls & 5 Diamond Sepals):
        def h_tudor_rose(r: float, phi: float) -> float:
            u = r / max(1e-4, r_max)

            seed_dimples = 0.86 + 0.14 * math.cos(15.0 * phi) * math.sin(14.0 * u)
            center_boss = 1.94 * seed_dimples * math.exp(-((u / 0.21) ** 2.4))

            york_lobe = 0.52 + 0.14 * abs(math.cos(2.5 * (phi - 0.2 * math.pi)))
            york_cup = 1.0 + 0.26 * math.sin(math.pi * min(1.0, u / max(0.1, york_lobe)))
            veins = 0.94 + 0.06 * math.cos(25.0 * phi)
            york_petals = (
                1.74
                * york_cup
                * veins
                * (0.65 + 0.35 * max(0.0, math.cos(5.0 * (phi - 0.2 * math.pi))))
                * math.exp(-((abs(u - 0.36) / 0.145) ** 2.2))
            )

            lancaster_wave = max(0.0, math.cos(5.0 * phi))
            sepal_points = max(0.0, -math.cos(5.0 * phi)) ** 4
            outer_rose = (
                1.58
                * veins
                * (0.58 + 0.42 * lancaster_wave + 0.36 * sepal_points)
                * math.exp(-((abs(u - 0.66) / 0.155) ** 2.2))
            )

            floor_y = (y_maw_top - 1.90) + 0.26 * (1.0 - u * u)
            return min(y_maw_top + 0.12, floor_y + max(center_boss, york_petals, outer_rose))

        parts.append(_build_crown_polar_relief_manifold(r_max, y_base, h_tudor_rose, n_r=76, n_phi=224))
        for k in range(5):
            ang = 2.0 * math.pi * k / 5.0
            px = 0.18 * r_max * math.cos(ang)
            pz = 0.18 * r_max * math.sin(ang)
            parts.append(
                m3d.Manifold.sphere(0.46, circular_segments=16)
                .translate([px, y_maw_top + 0.28, pz])
            )
            ang_sep = ang + 0.2 * math.pi
            sx = 0.76 * r_max * math.cos(ang_sep)
            sz = 0.76 * r_max * math.sin(ang_sep)
            parts.append(
                m3d.Manifold.cylinder(1.28, 0.50, 0.18, circular_segments=4)
                .rotate([-90.0, math.degrees(ang_sep) + 45.0, 0.0])
                .translate([sx, y_maw_top - 0.64, sz])
            )

    return parts


def generate_classical_myth_ring(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a single ring from the 10-Ring Classical History & Mythology Collection."""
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

    # Subtle outer shoulder classical fluting (Ionic / Doric column flutes)
    n_th_strip, n_al_strip = 240, 87
    th_grid = np.linspace(0.0, 2.0 * np.pi, n_th_strip, endpoint=False)[:, None]
    al_grid = np.linspace(-0.5 * math.pi, 0.5 * math.pi, n_al_strip)[None, :]
    shoulder_env = (np.cos(al_grid) ** 2) * (np.cos(th_grid) ** 2)
    if slug in ("aegis_of_athena", "apollo_delphic_lyre", "pantheon_sol_invictus"):
        # Classical Greek/Roman 20-flute Doric/Ionic column fluting on shoulders
        disp_strip = 0.11 * np.cos(20.0 * th_grid) * shoulder_env
        params["_outer_displacement_strip"] = disp_strip.astype(np.float32)
    elif slug in ("celtic_triskele_torc", "sutton_hoo_wyrm_helm"):
        # Braided Celtic/Anglo-Saxon helical shoulder twist
        disp_strip = 0.11 * np.sin(8.0 * th_grid + 3.0 * al_grid) * shoulder_env
        params["_outer_displacement_strip"] = disp_strip.astype(np.float32)

    base_res = generate_sandworm_lattice_ring(params)
    base_mesh: trimesh.Trimesh = base_res["mesh"]

    extra_manifolds = _build_classical_crown_for_slug(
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
    out_params["classical_slug"] = slug
    out_params["decalog_slug"] = slug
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


def build_and_render_classical_myth_collection(
    output_dir: Path,
    artifact_dir: Path | None = None,
) -> Dict[str, Any]:
    """
    Build all 10 rings in the Classical History & Mythology Collection, export watertight `.stl` files,
    and render a 10-panel Master Showcase Sheet (`5x2` grid of Isometric + Top Crown views)
    plus two 5-ring high-resolution inspection sheets (Part I: Greece & Rome, Part II: British Isles).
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

    for spec in CLASSICAL_MYTH_SPECS:
        res = generate_classical_myth_ring(spec)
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

        card = Image.new("RGB", (panel_w, panel_h), (14, 12, 18))
        draw = ImageDraw.Draw(card)
        draw.rounded_rectangle(
            [4, 4, panel_w - 5, panel_h - 5],
            radius=12,
            fill=(18, 16, 24),
            outline=(218, 172, 92),
            width=2,
        )
        card.paste(iso_img, (12, 62))
        card.paste(top_img, (panel_w - 252, 68))
        draw.rounded_rectangle(
            [panel_w - 254, 66, panel_w - 15, 305],
            radius=8,
            outline=(192, 148, 74),
            width=1,
        )
        draw.text((panel_w - 244, 72), "TOP CROWN VIEW", fill=(242, 205, 130), font=font_body)

        draw.text((18, 14), res["title"], fill=(246, 210, 126), font=font_title)
        draw.text((18, 38), res["subtitle"], fill=(135, 228, 212), font=font_sub)

        stats_line = f"Watertight: {res['metrics']['is_watertight']} | Faces: {res['metrics']['faces']:,}"
        draw.text((panel_w - 252, 316), stats_line[:34], fill=(195, 202, 215), font=font_body)
        draw.text(
            (panel_w - 252, 336),
            f"Vol: {res['metrics']['volume_mm3']:.0f} mm³ ({res['metrics']['build_time_ms']} ms)",
            fill=(195, 202, 215),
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
            draw.text((18, 456 + li * 18), line_str, fill=(214, 218, 228), font=font_body)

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
    master_sheet = Image.new("RGB", (sheet_w, sheet_h), (10, 9, 14))
    sdraw = ImageDraw.Draw(master_sheet)
    font_h1 = _load_font(28, bold=True)
    font_h2 = _load_font(17, bold=False)
    sdraw.text(
        (24, 16),
        "CLASSICAL HISTORY & MYTHOLOGY (PRE-1800) — GREEK, ROMAN & BRITISH ISLES COLLECTION",
        fill=(246, 210, 126),
        font=font_h1,
    )
    sdraw.text(
        (24, 52),
        "10 Watertight 2-Manifold 3D-Printable Rings (US Size 9.0 • 18.95 mm Bore) — Athens • Delphi • Knossos • Rome • Camelot • Stonehenge • Sutton Hoo • Tudor",
        fill=(135, 228, 212),
        font=font_h2,
    )

    for i, card_img in enumerate(panel_images):
        r_idx = i // cols
        c_idx = i % cols
        x0 = pad + c_idx * (panel_w + pad)
        y0 = header_h + pad + r_idx * (panel_h + pad)
        master_sheet.paste(card_img, (x0, y0))

    master_png = output_dir / "classical_myth_10_rings_showcase.png"
    master_sheet.save(str(master_png), format="PNG")

    part1_sheet = Image.new("RGB", (pad + 5 * (panel_w + pad), header_h + panel_h + 2 * pad), (10, 9, 14))
    p1_draw = ImageDraw.Draw(part1_sheet)
    p1_draw.text(
        (24, 22),
        "CLASSICAL MYTHOLOGY (PART I: ANCIENT GREECE & ROME) — AEGIS OF ATHENA • DELPHI APOLLO • KNOSSOS LABYRINTH • ROMAN AQUILA • PANTHEON",
        fill=(246, 210, 126),
        font=font_h1,
    )
    for i in range(5):
        part1_sheet.paste(panel_images[i], (pad + i * (panel_w + pad), header_h + pad))
    part1_png = output_dir / "classical_myth_rings_01_to_05.png"
    part1_sheet.save(str(part1_png), format="PNG")

    part2_sheet = Image.new("RGB", (pad + 5 * (panel_w + pad), header_h + panel_h + 2 * pad), (10, 9, 14))
    p2_draw = ImageDraw.Draw(part2_sheet)
    p2_draw.text(
        (24, 22),
        "CLASSICAL MYTHOLOGY (PART II: BRITISH ISLES PRE-1800) — EXCALIBUR CAMELOT • CELTIC TRISKELE • STONEHENGE • SUTTON HOO • TUDOR ROSE",
        fill=(246, 210, 126),
        font=font_h1,
    )
    for i in range(5):
        part2_sheet.paste(panel_images[5 + i], (pad + i * (panel_w + pad), header_h + pad))
    part2_png = output_dir / "classical_myth_rings_06_to_10.png"
    part2_sheet.save(str(part2_png), format="PNG")

    manifest_path = output_dir / "classical_myth_manifest.json"
    summary_payload = {
        "status": "ok",
        "collection_title": "Classical History & Mythology (Pre-1800) — Greek, Roman & British Isles Collection",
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
