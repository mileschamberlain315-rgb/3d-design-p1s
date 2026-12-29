"""
General Image / Sketch / Drawing to 3D Ring Generator & Image Analyzer.

Allows any uploaded sketch, blueprint, line drawing, or photo to be converted into:
1. `sandworm_lattice`: Signature Sandworm Lattice Ring (concentric maw teeth + lattice cage)
2. `sketch_relief_signet`: High-Res Polar SDF/Poisson 3D Bas-Relief / Intaglio signet ring from the uploaded image ROI
3. `sketch_cutout_cage`: Pierced 3D Openwork Cutout Cage + Relief derived from the sketch's ink lines
4. `shank_wrap_360`: 360° Cylindrical Frieze / Band Relief Wrap around the entire ring shank + crown medallion
"""

from pathlib import Path
from typing import Dict, Any
import math
import hashlib
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage
import manifold3d as m3d

from app.sizing import get_ring_size_info
from app.generators.sandworm_ring import (
    generate_sandworm_lattice_ring,
    _build_oriented_manifold,
    _manifold_to_trimesh,
)
from app.vision.relief_engine import (
    detect_blueprint_regions,
    extract_sketch_heightfield,
    build_polar_relief_manifold,
    extract_cylindrical_shank_strip,
    build_inner_bore_engraving_cutter,
)


def analyze_uploaded_image(image_path: Path) -> Dict[str, Any]:
    """
    Inspect an uploaded image/sketch to extract visual statistics, blueprint regions,
    line density, and recommended 3D ring generation parameters.
    """
    img = Image.open(image_path).convert("RGB")
    w, h = img.size
    gray = np.asarray(ImageOps.grayscale(img), dtype=np.float32) / 255.0

    gx = ndimage.sobel(gray, axis=1)
    gy = ndimage.sobel(gray, axis=0)
    grad_mag = np.hypot(gx, gy)
    edge_density = float(np.mean(grad_mag > 0.25))

    aspect = w / max(1.0, float(h))
    file_hash = hashlib.md5(image_path.read_bytes()[:65536]).hexdigest()[:12]
    is_sandworm_blueprint = (
        "4325" in image_path.name
        or "sandworm" in image_path.name.lower()
        or (1.55 <= aspect <= 1.85 and 0.15 <= edge_density <= 0.55)
    )

    mean_lum = float(np.mean(gray))
    dark_on_light = mean_lum > 0.45
    blueprint_regions = detect_blueprint_regions(image_path)

    return {
        "filename": image_path.name,
        "width": w,
        "height": h,
        "aspect_ratio": round(aspect, 3),
        "edge_density": round(edge_density, 3),
        "mean_luminance": round(mean_lum, 3),
        "dark_on_light": dark_on_light,
        "fingerprint": file_hash,
        "blueprint_regions": blueprint_regions,
        "detected_archetype": "sandworm_lattice" if is_sandworm_blueprint else "sketch_relief_signet",
        "detected_features": (
            [
                "Circular Top Bezel / Maw Aperture",
                "Concentric Radial Teeth Tiers",
                "Outer Diamond/Voronoi Lattice Cage",
                "Solid Inner Comfort Band (Section A-A)",
            ]
            if is_sandworm_blueprint
            else [
                "SDF + Poisson 3D Dome Inflation",
                "Polar Radial Medallion Mesher (25k Tris)",
                "Parametric Shank & Lattice Shoulders",
                "Calibrated ASTM US Ring Bore",
            ]
        ),
    }


def generate_sketch_relief_ring(
    image_path: Path,
    params: Dict[str, Any] | None = None,
    mode_override: str = "sketch_relief_signet",
) -> Dict[str, Any]:
    """
    Convert any uploaded image/sketch into a watertight 3D signet/lattice/openwork/360-wrap ring
    using high-resolution Polar SDF/Poisson relief reconstruction.
    """
    p = dict(params or {})
    us_size = float(p.get("us_size", 9.0))
    size_info = get_ring_size_info(us_size)
    r_inner = size_info["inner_radius_mm"]

    relief_depth = float(p.get("relief_depth_mm", 1.6))
    invert_relief = bool(p.get("invert_relief", False))
    relief_profile = str(p.get("relief_profile", "poisson_dome")).strip().lower()
    symmetry_mode = str(p.get("symmetry_mode", "none")).strip().lower()

    # ROI coordinates (default to Top View quadrant if multi-view blueprint and user hasn't customized)
    bp_info = detect_blueprint_regions(image_path)
    default_preset = bp_info["presets"][bp_info["recommended_roi_preset"]]
    roi_cx = float(p.get("roi_cx", default_preset["cx"]))
    roi_cy = float(p.get("roi_cy", default_preset["cy"]))
    roi_scale = float(p.get("roi_scale", default_preset["scale"]))

    scale_ref = r_inner / 9.475
    maw_ratio = float(p.get("maw_diameter_ratio", 1.0))
    bezel_outer_radius = float(
        p.get("bezel_outer_radius_mm", (8.15 * (0.74 + 0.26 * scale_ref)) * maw_ratio)
    )
    crown_height = float(p.get("crown_height_mm", 6.4 * (0.75 + 0.25 * scale_ref)))
    bezel_top_y = r_inner + crown_height

    # Extract high-resolution 160x160 SDF/Poisson heightfield from the selected image ROI
    hmap = extract_sketch_heightfield(
        image_path=image_path,
        grid_res=160,
        roi_cx=roi_cx,
        roi_cy=roi_cy,
        roi_scale=roi_scale,
        relief_profile=relief_profile,
        symmetry_mode=symmetry_mode,
        invert_relief=invert_relief,
        smoothing_sigma=0.80,
    )

    base_params = dict(p)

    if mode_override == "sketch_cutout_cage":
        # Openwork Sketch-Cutout Cage: modulate lattice windows using the 2D sketch ink density
        # and sculpt a pierced openwork relief crown!
        base_params["teeth_tiers"] = max(0, min(2, int(p.get("teeth_tiers", 1))))

        def _sketch_window_mask(th: float, al: float) -> float:
            u_norm = (th % (2.0 * math.pi)) / (2.0 * math.pi)
            v_norm = np.clip((al + 0.5 * math.pi) / math.pi, 0.0, 1.0)
            iy = int(np.clip(v_norm * (hmap.shape[0] - 1), 0, hmap.shape[0] - 1))
            ix = int(np.clip(u_norm * (hmap.shape[1] - 1), 0, hmap.shape[1] - 1))
            ink_val = float(hmap[iy, ix])
            # Where sketch has strong ink (ink_val > 0.65), keep thicker metal struts (smaller window);
            # where sketch is background (ink_val < 0.35), open up larger gothic/voronoi windows!
            return float(np.clip(1.18 - 0.55 * ink_val, 0.45, 1.18))

        base_params["_custom_window_mask_fn"] = _sketch_window_mask

    elif mode_override == "shank_wrap_360":
        # 360° Cylindrical Shank Relief Wrap: emboss the image frieze around the entire ring body!
        base_params["teeth_tiers"] = max(0, min(2, int(p.get("teeth_tiers", 1))))
        strip = extract_cylindrical_shank_strip(
            image_path=image_path,
            n_theta=180,
            n_alpha=31,
            roi_cx=roi_cx,
            roi_cy=roi_cy,
            roi_scale=roi_scale,
            invert_relief=invert_relief,
        )
        base_params["_outer_displacement_strip"] = strip
    elif mode_override == "multi_view_blueprint":
        # Multi-View Blueprint Fusion:
        # 1) Top View ROI -> Polar Crown Medallion + 3 concentric teeth tiers
        # 2) Isometric View ROI -> Outer shoulder frieze displacement + organic lattice modulation
        base_params["teeth_tiers"] = max(2, min(4, int(p.get("teeth_tiers", 3))))
        iso_preset = bp_info["presets"].get("blueprint_iso_view", {"cx": 0.31, "cy": 0.60, "scale": 0.38})
        strip = extract_cylindrical_shank_strip(
            image_path=image_path,
            n_theta=180,
            n_alpha=31,
            roi_cx=float(iso_preset["cx"]),
            roi_cy=float(iso_preset["cy"]),
            roi_scale=float(iso_preset["scale"]),
            invert_relief=invert_relief,
        )
        base_params["_outer_displacement_strip"] = strip * 0.72
    else:
        # Classic `sketch_relief_signet`: 1-2 framing teeth tiers + high-res Polar Crown Medallion
        base_params["teeth_tiers"] = max(0, min(2, int(p.get("teeth_tiers", 1))))

    base_ring_res = generate_sandworm_lattice_ring({
        **base_params,
        "open_throat": False,
    })
    base_manifold = base_ring_res["manifold"]

    # Build the high-resolution Polar-Ring 3D Medallion Manifold (`n_r=68, n_phi=180` = 24,480 tris)
    r_medallion = bezel_outer_radius * 0.835
    y_base = bezel_top_y - 2.45
    y_floor = bezel_top_y - 1.15

    medallion_manifold = build_polar_relief_manifold(
        hmap=hmap,
        r_medallion=r_medallion,
        y_base=y_base,
        y_floor=y_floor,
        relief_depth=relief_depth,
        orient_fn=_build_oriented_manifold,
        n_r=68,
        n_phi=180,
    )

    if mode_override == "sketch_cutout_cage":
        # Pierce deep openwork recesses in the medallion where hmap < 0.28 so the internal lattice/throat shows through!
        recess_hmap = np.clip((0.32 - hmap) / 0.32, 0.0, 1.0)
        if float(np.max(recess_hmap)) > 0.15:
            pierce_cutter = build_polar_relief_manifold(
                hmap=recess_hmap,
                r_medallion=r_medallion * 0.88,
                y_base=y_base - 0.6,
                y_floor=y_floor - 0.2,
                relief_depth=relief_depth + 1.1,
                orient_fn=_build_oriented_manifold,
                n_r=48,
                n_phi=120,
            )
            medallion_manifold = medallion_manifold - pierce_cutter

    bore_cutter = m3d.Manifold.cylinder(
        height=bezel_outer_radius * 6.0,
        radius_low=r_inner - 0.005,
        radius_high=r_inner - 0.005,
        circular_segments=224,
        center=True,
    )
    final_manifold = (base_manifold + medallion_manifold) - bore_cutter

    inner_engraving_text = str(p.get("inner_engraving_text", "") or "").strip()[:28]
    if inner_engraving_text:
        eff_bottom_w = float(base_ring_res["parameters"].get("bottom_width_mm", 6.2))
        engrave_cutter = build_inner_bore_engraving_cutter(
            text=inner_engraving_text,
            r_inner=r_inner,
            band_half_width_z=eff_bottom_w * 0.5,
            orient_fn=_build_oriented_manifold,
            engrave_depth_mm=0.38,
        )
        if engrave_cutter is not None:
            final_manifold = final_manifold - engrave_cutter

    mesh = _manifold_to_trimesh(final_manifold)

    params_out = dict(base_ring_res["parameters"])
    params_out["teeth_tiers"] = int(p.get("teeth_tiers", 6))
    params_out["relief_depth_mm"] = round(relief_depth, 2)
    params_out["invert_relief"] = invert_relief
    params_out["relief_profile"] = relief_profile
    params_out["symmetry_mode"] = symmetry_mode
    params_out["roi_cx"] = round(roi_cx, 3)
    params_out["roi_cy"] = round(roi_cy, 3)
    params_out["roi_scale"] = round(roi_scale, 3)
    params_out["source_image"] = image_path.name

    mode_titles = {
        "sketch_relief_signet": f"3D Polar SDF Relief Signet ({image_path.name})",
        "sketch_cutout_cage": f"3D Pierced Openwork Sketch Cage ({image_path.name})",
        "shank_wrap_360": f"360° Frieze Wrap & Medallion Ring ({image_path.name})",
        "multi_view_blueprint": f"Multi-View Blueprint Fusion Ring ({image_path.name})",
    }

    return {
        "mesh": mesh,
        "manifold": final_manifold,
        "generator": mode_override,
        "design_title": mode_titles.get(mode_override, f"3D Sketch Ring ({image_path.name})"),
        "parameters": params_out,
        "gemstone_spec": base_ring_res.get("gemstone_spec"),
    }


# Step 29: Parametric Signet Archetype Library (6 one-click starting archetypes)
RING_ARCHETYPE_PRESETS: Dict[str, Dict[str, Any]] = {
    "dune_sandworm_maw": {
        "label": "Dune Sandworm Maw (Signature Blueprint)",
        "generator_mode": "sandworm_lattice",
        "shank_profile": "classic_signet",
        "lattice_style": "diamond_arch",
        "bezel_border_style": "smooth_step",
        "teeth_tiers": 6,
        "teeth_per_tier": 36,
        "tooth_length_scale": 1.25,
        "tooth_arch_curvature": 1.0,
        "vortex_swirl_deg": 6.3,
    },
    "gothic_cathedral_lattice": {
        "label": "Gothic Cathedral Lancet Signet",
        "generator_mode": "sandworm_lattice",
        "shank_profile": "cathedral_arch",
        "lattice_style": "gothic_lancet",
        "bezel_border_style": "royal_millgrain",
        "teeth_tiers": 5,
        "teeth_per_tier": 32,
        "tooth_length_scale": 1.30,
    },
    "celtic_relief_signet": {
        "label": "Celtic / Heraldic Relief Medallion Signet",
        "generator_mode": "sketch_relief_signet",
        "shank_profile": "classic_signet",
        "lattice_style": "diamond_arch",
        "bezel_border_style": "twisted_rope",
        "relief_profile": "v_carve_bevel",
        "symmetry_mode": "quad_xz",
    },
    "biomech_ribbed_band": {
        "label": "Biomechanical Ribbed Armor Band",
        "generator_mode": "sandworm_lattice",
        "shank_profile": "cigar_band",
        "lattice_style": "hex_honeycomb",
        "bezel_border_style": "biomech_ribbed",
        "teeth_tiers": 6,
        "teeth_per_tier": 40,
    },
    "voronoi_cage_solitaire": {
        "label": "Voronoi Cellular Cage Solitaire",
        "generator_mode": "sandworm_lattice",
        "shank_profile": "euro_shank",
        "lattice_style": "voronoi_cellular",
        "bezel_border_style": "halo_pave_seats",
        "gemstone_mode": "maw_abyss_pearl",
    },
    "classic_heirloom_signet": {
        "label": "Classic Solid-Shoulder Heirloom Signet",
        "generator_mode": "sandworm_lattice",
        "shank_profile": "classic_signet",
        "lattice_style": "solid_signet",
        "bezel_border_style": "smooth_step",
    },
}


def generate_ring_from_image(
    image_path: Path | None,
    params: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """
    Master dispatcher: analyzes the uploaded image (if provided) and generates
    the requested 3D ring model with exact US ring size calibration.
    """
    p = dict(params or {})
    archetype_key = str(p.get("archetype_preset", "") or "").strip().lower()
    if archetype_key in RING_ARCHETYPE_PRESETS:
        preset_defaults = dict(RING_ARCHETYPE_PRESETS[archetype_key])
        preset_defaults.update(p)
        p = preset_defaults
    mode = str(p.get("generator_mode", "auto")).strip().lower()

    image_analysis = None
    if image_path and image_path.exists():
        image_analysis = analyze_uploaded_image(image_path)
        if mode == "auto":
            mode = image_analysis["detected_archetype"]
    else:
        if mode == "auto":
            mode = "sandworm_lattice"

    heart_slug = str(p.get("heart_slug") or p.get("decalog_slug") or "").strip()
    if heart_slug:
        from app.generators.heart_rhythm_collection import (
            generate_single_heart_ring,
            load_heart_ledger_specs,
        )

        hr_specs = load_heart_ledger_specs()
        hr_match = next(
            (s for s in hr_specs if s["slug"] == heart_slug),
            None,
        )
        if hr_match is not None:
            hr_res = generate_single_heart_ring(heart_slug, override_params=p)
            hr_params = dict(hr_res["parameters"])
            hr_params["heart_slug"] = heart_slug
            hr_params["decalog_slug"] = heart_slug
            hr_params["generator_mode"] = mode
            return {
                "mesh": hr_res["mesh"],
                "generator": f"rithem_of_my_heart:{heart_slug}",
                "generator_mode": mode,
                "design_title": f"{hr_match['title']} — {hr_match.get('subtitle', '')}",
                "parameters": hr_params,
                "image_analysis": image_analysis,
                "gemstone_spec": hr_params.get("gemstone_spec"),
            }

    classical_slug = str(p.get("classical_slug") or p.get("decalog_slug") or "").strip()
    if classical_slug:
        from app.generators.classical_myth_collection import (
            CLASSICAL_MYTH_SPECS,
            generate_classical_myth_ring,
        )

        cl_match = next(
            (s for s in CLASSICAL_MYTH_SPECS if s["slug"] == classical_slug),
            None,
        )
        if cl_match is not None:
            merged_spec = dict(cl_match)
            merged_base_params = dict(cl_match["base_params"])
            merged_base_params.update(p)
            merged_spec["base_params"] = merged_base_params
            cl_res = generate_classical_myth_ring(merged_spec)
            cl_params = dict(cl_res["parameters"])
            cl_params["classical_slug"] = classical_slug
            cl_params["decalog_slug"] = classical_slug
            cl_params["generator_mode"] = mode
            return {
                "mesh": cl_res["mesh"],
                "generator": f"classical_myth_collection:{classical_slug}",
                "generator_mode": mode,
                "design_title": f"{cl_match['title']} — {cl_match['subtitle']}",
                "parameters": cl_params,
                "image_analysis": image_analysis,
                "gemstone_spec": cl_params.get("gemstone_spec"),
            }

    startrek_slug = str(p.get("startrek_slug") or p.get("decalog_slug") or "").strip()
    if startrek_slug:
        from app.generators.startrek_collection import (
            STARTREK_COLLECTION_SPECS,
            generate_startrek_ring,
        )

        st_match = next(
            (s for s in STARTREK_COLLECTION_SPECS if s["slug"] == startrek_slug),
            None,
        )
        if st_match is not None:
            merged_spec = dict(st_match)
            merged_base_params = dict(st_match["base_params"])
            merged_base_params.update(p)
            merged_spec["base_params"] = merged_base_params
            st_res = generate_startrek_ring(merged_spec)
            st_params = dict(st_res["parameters"])
            st_params["startrek_slug"] = startrek_slug
            st_params["decalog_slug"] = startrek_slug
            st_params["generator_mode"] = mode
            return {
                "mesh": st_res["mesh"],
                "generator": f"startrek_collection:{startrek_slug}",
                "generator_mode": mode,
                "design_title": f"{st_match['title']} — {st_match['subtitle']}",
                "parameters": st_params,
                "image_analysis": image_analysis,
                "gemstone_spec": st_params.get("gemstone_spec"),
            }

    decalog_slug = str(p.get("decalog_slug") or "").strip()
    if decalog_slug:
        from app.generators.antigravity_collection import (
            ANTIGRAVITY_DECALOG_SPECS,
            generate_antigravity_ring,
        )

        spec_match = next(
            (s for s in ANTIGRAVITY_DECALOG_SPECS if s["slug"] == decalog_slug),
            None,
        )
        if spec_match is not None:
            merged_spec = dict(spec_match)
            merged_base_params = dict(spec_match["base_params"])
            merged_base_params.update(p)
            merged_spec["base_params"] = merged_base_params
            dec_res = generate_antigravity_ring(merged_spec)
            dec_params = dict(dec_res["parameters"])
            dec_params["decalog_slug"] = decalog_slug
            dec_params["generator_mode"] = mode
            return {
                "mesh": dec_res["mesh"],
                "generator": f"antigravity_decalog:{decalog_slug}",
                "generator_mode": mode,
                "design_title": f"{spec_match['title']} — {spec_match['subtitle']}",
                "parameters": dec_params,
                "image_analysis": image_analysis,
                "gemstone_spec": dec_params.get("gemstone_spec"),
            }

    if mode == "trex_walking_mech":
        import sys
        cad_dir = str(Path(__file__).resolve().parents[3] / "worker_ralph" / "cad")
        if cad_dir not in sys.path:
            sys.path.insert(0, cad_dir)
        from build_trex_v4_walker import assemble_v4_walker, DEFAULT_V4_PARAMS

        # Map ring_studio sliders + explicit trex params cleanly so every slider edits the T-Rex live!
        t_params = dict(DEFAULT_V4_PARAMS)
        t_params["scale"] = float(p.get("trex_scale", max(0.75, min(1.25, float(p.get("us_size", 9.0)) / 9.0))))
        t_params["skull_width_ratio"] = float(p.get("skull_width_ratio", max(0.56, min(0.70, 0.63 * float(p.get("maw_diameter_ratio", 1.0))))))
        t_params["jaw_open_deg"] = float(p.get("jaw_open_deg", max(0.0, min(42.0, float(p.get("crown_height_mm", 5.95)) * 4.0))))
        t_params["rib_count"] = int(p.get("rib_count", max(6, min(12, int(round(float(p.get("lattice_density", 16)) * 0.56))))))
        t_params["tail_segments"] = int(p.get("tail_segments", max(6, min(12, int(round(float(p.get("teeth_tiers", 6)) * 1.6))))))
        t_params["leg_scale"] = float(p.get("leg_scale", max(0.85, min(1.20, float(p.get("tooth_length_scale", 1.35)) / 1.35))))
        t_params["foot_width_scale"] = float(p.get("foot_width_scale", max(0.85, min(1.25, float(p.get("bottom_width_mm", 6.2)) / 6.2))))
        t_params["gait_phase"] = float(p.get("gait_phase", 0.12))
        t_params["neck_pitch_deg"] = float(p.get("neck_pitch_deg", -6.0))
        t_params["neck_yaw_deg"] = float(p.get("neck_yaw_deg", 0.0))

        # Scale down 0.15x only for Three.js viewport framing compatibility? No — keep REAL mm (513 mm) so STL export is 1:1 P1S ready!
        t_res = assemble_v4_walker(t_params, export_plates=bool(p.get("export_plates", False)))
        s_info = get_ring_size_info(float(p.get("us_size", 9.0)))
        out_params = dict(p)
        out_params.update(t_params)
        out_params["inner_diameter_mm"] = s_info["inner_diameter_mm"]
        out_params["generator_mode"] = "trex_walking_mech"
        return {
            "mesh": t_res["mesh"],
            "generator": "trex_walking_mech_v4",
            "generator_mode": "trex_walking_mech",
            "design_title": "Intricate Walking Mechanical T-Rex v4.1 (Full-Body 12-Plate P1S)",
            "parameters": out_params,
            "image_analysis": {
                **(image_analysis or {}),
                "detected_archetype": "trex_walking_mech",
                "detected_features": [
                    "Articulated 3-Toed Clawed Feet + Flat Pads",
                    "Digitigrade Ankles + 4-Bar Knee/Hip Linkages",
                    "Layered Vertical Rib Armor + Hunched Spine",
                    "Short Muscular Neck + 63% Skull + Hinged Jaw",
                    "10-Segment Articulated Counterbalance Tail",
                ],
            },
        }

    if (
        mode in ("sketch_relief_signet", "sketch_cutout_cage", "shank_wrap_360", "multi_view_blueprint")
        and image_path
        and image_path.exists()
    ):
        result = generate_sketch_relief_ring(image_path, p, mode_override=mode)
    else:
        result = generate_sandworm_lattice_ring(p)

    # Remove internal manifold object before JSON serialization downstream
    result.pop("manifold", None)
    result["image_analysis"] = image_analysis
    result["generator_mode"] = mode
    result["parameters"]["generator_mode"] = mode
    return result
