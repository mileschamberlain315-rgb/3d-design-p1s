"""
Interactive Chat & Design Iteration Engine for Antigravity 3D Ring Creator.

Parses natural-language design feedback (sizing, mouth opening / maw aperture,
spines/teeth tiers & geometry, flush-carved lattice vs pipes, strut thickness,
metal material, relief mode) to immediately iterate the 3D model.
Also flags custom architectural requests in `outputs/session_state.json` so the
live Antigravity agent watcher wakes up and can modify the Python CAD generator directly.
"""

from typing import Dict, Any, Tuple, List
import re
from app.sizing import get_ring_size_info, METAL_MATERIALS


def parse_feedback_and_update_params(
    message: str,
    current_params: Dict[str, Any],
) -> Tuple[Dict[str, Any], List[str], str]:
    """
    Interpret user feedback message, update ring CAD parameters, and return:
    (updated_params, list_of_applied_changes, assistant_response_markdown)
    """
    params = dict(current_params)
    msg_lower = message.lower().strip()
    changes: List[str] = []

    # 0. Product Studio & Physics NLP commands (T-Rex, Engine Hoist, DX8 Stand, Tech Deck, Crawler Garage, Custom STL)
    product_modes = {
        "trex_walking_mech", "utahraptor_v1_0", "allosaurus_v1_0",
        "trex_baby_hatchling", "trex_compact_m1", "trex_micro_m2",
        "trex_varA_tendon_apex", "trex_varB_intellisaurus_gimbal", "trex_varC_biomech_muscular",
        "baby_varA_cute_tendon", "baby_varB_intellisaurus_playful", "baby_varC_chubby_biomech",
        "utahraptor_varA_stalker_tendon", "utahraptor_varB_intellisaurus_sprint", "utahraptor_varC_sickle_biomech",
        "allosaurus_varA_jurassic_tendon", "allosaurus_varB_intellisaurus_hatchet", "allosaurus_varC_crested_biomech",
        "rc_engine_hoist", "dx8_stand",
        "techdeck_obstacles", "rc_crawler_garage", "custom_stl_studio",
    }
    if any(k in msg_lower for k in ["utahraptor", "raptor", "sickle claw", "#010"]):
        if params.get("generator_mode") != "utahraptor_v1_0":
            params["generator_mode"] = "utahraptor_v1_0"
            params["product_plate"] = "assembled"
            changes.append("Switched active 3D Product to **Utahraptor v1.0 #010** (Sickle Claw · 6 Servos, Assembled)")
    elif any(k in msg_lower for k in ["allosaurus", "brow horn", "brow horns", "#011"]):
        if params.get("generator_mode") != "allosaurus_v1_0":
            params["generator_mode"] = "allosaurus_v1_0"
            params["product_plate"] = "assembled"
            changes.append("Switched active 3D Product to **Allosaurus v1.0 #011** (Brow Horns · 48° Jaw, Assembled)")
    elif any(k in msg_lower for k in ["baby hatchling", "baby t-rex", "baby trex", "hatchling", "cute dino", "009c"]):
        if params.get("generator_mode") != "trex_baby_hatchling":
            params["generator_mode"] = "trex_baby_hatchling"
            params["product_plate"] = "assembled"
            changes.append("Switched active 3D Product to **Baby Hatchling T-Rex #009C** (~420mm Cute Edition, Assembled)")
    elif any(k in msg_lower for k in ["t-rex", "trex", "dinosaur", "dino", "walking mech"]):
        if params.get("generator_mode") != "trex_walking_mech":
            params["generator_mode"] = "trex_walking_mech"
            params["product_plate"] = "assembled"
            changes.append("Switched active 3D Product to **Adult Apex T-Rex v18.2** (Organic Sculpt Spine, Assembled)")
    elif any(k in msg_lower for k in ["engine hoist", "shop crane", "hoist"]):
        params["generator_mode"] = "rc_engine_hoist"
        params["product_plate"] = "assembled"
        changes.append("Switched active 3D Product to **#007 RC Scale Articulated Engine Hoist v1.1**")
    elif any(k in msg_lower for k in ["dx8", "transmitter stand"]):
        params["generator_mode"] = "dx8_stand"
        params["product_plate"] = "001_dx8_stand_body.stl"
        changes.append("Switched active 3D Product to **#001 Spektrum DX8 Stand v1.3.1**")
    elif any(k in msg_lower for k in ["tech deck", "fingerboard", "kicker ramp", "manual box"]):
        params["generator_mode"] = "techdeck_obstacles"
        params["product_plate"] = "003_manual_box_coping.stl" if "manual" in msg_lower else "003_kicker_ramp.stl"
        changes.append("Switched active 3D Product to **#003 Tech Deck Obstacles v1.2**")
    elif any(k in msg_lower for k in ["crawler garage", "jerry can", "jack stand", "tow shackle"]):
        params["generator_mode"] = "rc_crawler_garage"
        changes.append("Switched active 3D Product to **#002 1/10 RC Crawler Scale Garage v1.2**")

    if params.get("generator_mode") in product_modes:
        jaw_m = re.search(r"jaw\s*(?:open|angle|to)?\s*(\d+(?:\.\d+)?)\s*(?:deg|°)?", msg_lower)
        if jaw_m:
            jaw_cap = 48.0 if params.get("generator_mode") == "allosaurus_v1_0" else 42.0
            v = round(max(0.0, min(jaw_cap, float(jaw_m.group(1)))), 1)
            params["jaw_open_deg"] = v
            changes.append(f"Set hinged jaw opening angle to **{v}°**")
        elif "open jaw" in msg_lower or "roar" in msg_lower:
            params["jaw_open_deg"] = 38.0
            changes.append("Opened T-Rex jaw to full **38° roar pose**")
        elif "close jaw" in msg_lower or "shut mouth" in msg_lower:
            params["jaw_open_deg"] = 4.0
            changes.append("Closed T-Rex jaw to **4° resting pose**")

        skull_m = re.search(r"skull\s*(?:width|ratio)?\s*(\d+(?:\.\d+)?)\s*%?", msg_lower)
        if skull_m:
            raw = float(skull_m.group(1))
            val = raw / 100.0 if raw > 1.5 else raw
            val = round(max(0.56, min(0.70, val)), 2)
            params["skull_width_ratio"] = val
            changes.append(f"Set TR-01 skull width ratio to **{val*100:.0f}%**")
        elif "wider skull" in msg_lower or "broader head" in msg_lower:
            params["skull_width_ratio"] = round(min(0.70, float(params.get("skull_width_ratio", 0.63)) + 0.04), 2)
            changes.append(f"Widened skull ratio to **{params['skull_width_ratio']*100:.0f}%**")

        gait_m = re.search(r"(?:gait|walk|stride|phase)\s*(?:to|at)?\s*(\d+(?:\.\d+)?)\s*%?", msg_lower)
        if gait_m:
            raw = float(gait_m.group(1))
            val = (raw / 100.0 if raw > 1.0 else raw) % 1.0
            params["gait_phase"] = round(val, 2)
            changes.append(f"Stepped bipedal walking gait cycle to phase **{params['gait_phase']:.2f}**")

        ribs_m = re.search(r"(\d+)\s*ribs?", msg_lower)
        if ribs_m:
            v = max(6, min(12, int(ribs_m.group(1))))
            params["rib_count"] = v
            changes.append(f"Set torso rib armor count to **{v} vertical ribs**")

        tail_m = re.search(r"(\d+)\s*tail\s*(?:seg|segments?|vertebrae)", msg_lower)
        if tail_m:
            v = max(6, min(12, int(tail_m.group(1))))
            params["tail_segments"] = v
            changes.append(f"Set counterbalance tail to **{v} articulated segments**")

        foot_m = re.search(r"(?:wider|bigger)\s*f(?:ee|oo)t", msg_lower)
        if foot_m:
            params["foot_width_scale"] = round(min(1.25, float(params.get("foot_width_scale", 1.0)) + 0.10), 2)
            changes.append(f"Widened 3-toed medial support feet to **{params['foot_width_scale']:.2f}x** for higher bipedal tipping margin")

        scale_m = re.search(r"scale\s*(?:to|by)?\s*(\d+(?:\.\d+)?)\s*(?:%|x)?", msg_lower)
        if scale_m:
            raw = float(scale_m.group(1))
            sc = raw / 100.0 if raw > 3.0 else raw
            sc = round(max(0.5, min(2.0, sc)), 2)
            params["product_scale"] = sc
            changes.append(f"Scaled 3D product to **{sc:.2f}x**")

        infill_m = re.search(r"(\d+(?:\.\d+)?)\s*%?\s*infill", msg_lower) or re.search(
            r"infill\s*(?:to|at|=|:)?\s*(\d+(?:\.\d+)?)\s*%?", msg_lower
        )
        if infill_m:
            inf = round(max(0.0, min(100.0, float(infill_m.group(1)))), 1)
            params["infill_pct"] = inf
            changes.append(f"Updated P1S gyroid infill density to **{inf:.0f}%** (recomputing physics CoM & mass)")

        walls_m = re.search(r"(\d+)\s*walls?\b", msg_lower) or re.search(r"walls?\s*(?:to|at|=)?\s*(\d+)\b", msg_lower)
        if walls_m:
            w = max(2, min(8, int(walls_m.group(1))))
            params["walls_count"] = w
            changes.append(f"Set P1S perimeter shell walls to **{w} walls**")

        if "auto-orient" in msg_lower or "auto orient" in msg_lower or "best orientation" in msg_lower:
            params["auto_orient_best"] = True
            changes.append("Enabled **6-Axis P1S Auto-Orientation Optimizer** (minimizing >45° overhangs & maximizing bed area)")
        if re.search(r"\bpetg\b", msg_lower):
            params["filament_type"] = "petg"
            changes.append("Switched P1S filament profile to **Bambu PETG HF** (`1.27 g/cm³`, 245°C/70°C)")
        elif re.search(r"\babs\b", msg_lower):
            params["filament_type"] = "abs"
            changes.append("Switched P1S filament profile to **Bambu ABS** (`1.05 g/cm³`, enclosed chamber)")
        elif re.search(r"\basa\b", msg_lower):
            params["filament_type"] = "asa"
            changes.append("Switched P1S filament profile to **Bambu ASA** (`1.07 g/cm³`, UV outdoor)")
        elif re.search(r"\btpu\b", msg_lower):
            params["filament_type"] = "tpu"
            changes.append("Switched P1S filament profile to **Bambu TPU 95A HF** (external spool)")
        elif re.search(r"\b(?:pla\s+white|white\s+pla)\b", msg_lower):
            params["filament_type"] = "pla_white"
            changes.append("Switched P1S filament profile to **Bambu PLA Basic (Jade White)**")
        elif re.search(r"\b(?:pla|pla\s+orange|orange\s+pla)\b", msg_lower):
            params["filament_type"] = "pla"
            changes.append("Switched P1S filament profile to **Bambu PLA Basic (Orange)**")

        if changes:
            reply = "### Product Studio CAD & Physics Updated\n" + "\n".join(f"- {c}" for c in changes)
            return params, changes, reply

    # 1. Detect US Ring Size requests (e.g. "women's size 4", "men's size 11", "us size 7.5", "size 6")
    size_match = re.search(r"(?:us\s*|women'?s?\s*|men'?s?\s*)?size\s*(\d+(?:\.\d+)?)", msg_lower)
    if not size_match:
        size_match = re.search(r"\bus\s+(\d+(?:\.\d+)?)\b", msg_lower)
    if size_match:
        new_size = float(size_match.group(1))
        if 2.0 <= new_size <= 18.0:
            params["us_size"] = new_size
            s_info = get_ring_size_info(new_size)
            changes.append(
                f"Calibrated inner bore to **{s_info['label']}** (`{s_info['inner_diameter_mm']:.2f} mm` inner diameter / `{s_info['inner_circumference_mm']:.1f} mm` circumference)"
            )

    # Direct inner diameter in mm (e.g., "18.5mm inner diameter")
    dia_match = re.search(r"(\d+(?:\.\d+)?)\s*mm\s*(?:inner|bore|diameter|id)", msg_lower)
    if dia_match:
        target_dia = float(dia_match.group(1))
        if 11.0 <= target_dia <= 26.0:
            computed_us = round(((target_dia - 11.63) / 0.8128) * 2.0) / 2.0
            params["us_size"] = computed_us
            s_info = get_ring_size_info(computed_us)
            changes.append(
                f"Matched `{target_dia:.2f} mm` bore -> **{s_info['label']}** (`{s_info['inner_diameter_mm']:.2f} mm`)"
            )

    # 2. Detect "pipes / tubes / clutter along edges or mouth opening" critiques
    if any(k in msg_lower for k in ["pipe", "pipes", "tube", "tubes", "ridges", "get rid of", "clean up", "smooth edge"]):
        params["clean_bezel_rim"] = True
        params["show_funnel_ridges"] = False
        changes.append(
            "Eliminated tubular pipe features along the edges and mouth opening — switched to **flush CSG-carved signet shell** with a **smooth circular top bezel collar** and **sculpted lancet teeth**"
        )

    # 3. Teeth / Spines tiers, count, and sharpness
    tiers_match = re.search(r"(\d+)\s*(?:tiers?|rows?|rings?)\s*(?:of\s*)?(?:teeth|spines?)", msg_lower)
    if tiers_match:
        t_val = max(1, min(9, int(tiers_match.group(1))))
        params["teeth_tiers"] = t_val
        changes.append(f"Set concentric Sandworm tooth/spine tiers to **{t_val} rings**")
    elif any(k in msg_lower for k in ["more teeth", "more spines", "extra teeth", "denser teeth", "add teeth", "add spines"]):
        params["teeth_tiers"] = min(8, int(params.get("teeth_tiers", 5)) + 1)
        params["teeth_per_tier"] = min(44, int(params.get("teeth_per_tier", 28)) + 6)
        changes.append(
            f"Increased concentric teeth/spines to **{params['teeth_tiers']} tiers** × **{params['teeth_per_tier']} per tier**"
        )
    elif any(k in msg_lower for k in ["fewer teeth", "fewer spines", "less teeth", "less spines", "simpler teeth", "simpler mouth"]):
        params["teeth_tiers"] = max(2, int(params.get("teeth_tiers", 5)) - 1)
        params["teeth_per_tier"] = max(14, int(params.get("teeth_per_tier", 28)) - 6)
        changes.append(
            f"Reduced concentric teeth/spines to **{params['teeth_tiers']} tiers** × **{params['teeth_per_tier']} per tier**"
        )

    if any(k in msg_lower for k in ["sharper", "longer teeth", "longer spines", "bigger teeth", "fiercer", "aggressive"]):
        params["tooth_length_scale"] = round(min(1.65, float(params.get("tooth_length_scale", 1.0)) + 0.25), 2)
        changes.append(f"Extended inward spine/tooth projection scale to **{params['tooth_length_scale']}x**")
    elif any(k in msg_lower for k in ["shorter teeth", "shorter spines", "smaller teeth", "smaller spines", "subtle", "blunter"]):
        params["tooth_length_scale"] = round(max(0.55, float(params.get("tooth_length_scale", 1.0)) - 0.25), 2)
        changes.append(f"Shortened spine/tooth projection scale to **{params['tooth_length_scale']}x**")

    # 4. Mouth / Maw aperture size, depth, and throat
    if any(k in msg_lower for k in ["wider maw", "wider mouth", "bigger maw", "bigger mouth", "larger bezel", "bigger opening", "wider opening"]):
        params["maw_diameter_ratio"] = round(min(1.30, float(params.get("maw_diameter_ratio", 1.0)) + 0.12), 2)
        changes.append(f"Expanded top mouth/maw bezel aperture ratio to **{params['maw_diameter_ratio']}x**")
    elif any(k in msg_lower for k in ["smaller maw", "smaller mouth", "narrower maw", "narrower mouth", "smaller bezel", "smaller opening"]):
        params["maw_diameter_ratio"] = round(max(0.75, float(params.get("maw_diameter_ratio", 1.0)) - 0.12), 2)
        changes.append(f"Reduced top mouth/maw bezel aperture ratio to **{params['maw_diameter_ratio']}x**")

    if any(k in msg_lower for k in ["deeper maw", "deeper mouth", "deeper funnel", "taller crown", "higher bezel", "deeper"]):
        params["crown_height_mm"] = round(min(9.5, float(params.get("crown_height_mm", 6.2)) + 1.1), 2)
        changes.append(f"Increased mouth funnel depth / crown height to **{params['crown_height_mm']} mm**")
    elif any(k in msg_lower for k in ["shallower maw", "shallower mouth", "lower profile", "flatter", "lower crown", "sleeker"]):
        params["crown_height_mm"] = round(max(3.8, float(params.get("crown_height_mm", 6.2)) - 1.0), 2)
        changes.append(f"Lowered crown profile height to **{params['crown_height_mm']} mm**")

    if any(k in msg_lower for k in ["open throat", "hole through", "hollow throat", "see through"]):
        params["open_throat"] = True
        changes.append("Opened the central mouth throat aperture all the way through the inner band")
    elif any(k in msg_lower for k in ["closed throat", "solid inner band", "solid floor", "close throat"]):
        params["open_throat"] = False
        changes.append("Sealed the inner solid band floor beneath the mouth throat for comfort wear")

    # 5. Lattice density & strut thickness
    if any(k in msg_lower for k in ["denser lattice", "more lattice", "finer lattice", "intricate lattice", "more holes", "more windows"]):
        params["lattice_density"] = min(22, int(params.get("lattice_density", 14)) + 3)
        params["lattice_rows"] = min(5, int(params.get("lattice_rows", 3)) + 1)
        changes.append(
            f"Increased carved lattice window density to **{params['lattice_density']} radial divisions × {params['lattice_rows']} axial tiers**"
        )
    elif any(k in msg_lower for k in ["sparser lattice", "fewer lattice", "larger cutouts", "open lattice", "wider windows"]):
        params["lattice_density"] = max(8, int(params.get("lattice_density", 14)) - 3)
        changes.append(f"Opened up larger diamond lattice windows (**{params['lattice_density']} radial divisions**)")

    if any(k in msg_lower for k in ["thicker strut", "stronger", "thicker wall", "heavier", "beefier", "sturdier", "thicker rib"]):
        params["strut_thickness_mm"] = round(min(1.8, float(params.get("strut_thickness_mm", 1.15)) + 0.2), 2)
        params["inner_band_thickness_mm"] = round(min(2.0, float(params.get("inner_band_thickness_mm", 1.25)) + 0.15), 2)
        changes.append(
            f"Reinforced lattice ribs to **{params['strut_thickness_mm']} mm** and inner solid band to **{params['inner_band_thickness_mm']} mm** for heavy metal casting"
        )
    elif any(k in msg_lower for k in ["thinner strut", "delicate", "lighter", "slimmer strut", "thinner rib"]):
        params["strut_thickness_mm"] = round(max(0.85, float(params.get("strut_thickness_mm", 1.15)) - 0.15), 2)
        changes.append(
            f"Slimmed lattice ribs to **{params['strut_thickness_mm']} mm** (maintaining >= 0.8mm casting safety)"
        )

    # 6. Band width adjustments
    if any(k in msg_lower for k in ["wider band", "thicker shank", "wider bottom"]):
        params["bottom_width_mm"] = round(min(11.0, float(params.get("bottom_width_mm", 6.2)) + 1.2), 2)
        changes.append(f"Widened bottom band shank to **{params['bottom_width_mm']} mm**")
    elif any(k in msg_lower for k in ["narrower band", "tapered band", "slimmer band", "thinner band"]):
        params["bottom_width_mm"] = round(max(4.0, float(params.get("bottom_width_mm", 6.2)) - 1.0), 2)
        changes.append(f"Tapered bottom band shank to **{params['bottom_width_mm']} mm**")

    # 7. Material / Finish selection
    if "gold" in msg_lower:
        params["material_key"] = "gold_14k"
        changes.append(f"Switched material finish & dropship quote to **{METAL_MATERIALS['gold_14k']['name']}**")
    elif "bronze" in msg_lower or "brass" in msg_lower:
        params["material_key"] = "antique_bronze"
        changes.append(f"Switched material finish & dropship quote to **{METAL_MATERIALS['antique_bronze']['name']}**")
    elif "titanium" in msg_lower:
        params["material_key"] = "titanium_ti64"
        changes.append(f"Switched material finish & dropship quote to **{METAL_MATERIALS['titanium_ti64']['name']}**")
    elif "steel" in msg_lower:
        params["material_key"] = "steel_316l"
        changes.append(f"Switched material finish & dropship quote to **{METAL_MATERIALS['steel_316l']['name']}**")
    elif "oxidized" in msg_lower or "dark" in msg_lower or "black" in msg_lower:
        params["material_key"] = "oxidized_dark_silver"
        changes.append(
            f"Switched material finish & dropship quote to **{METAL_MATERIALS['oxidized_dark_silver']['name']}**"
        )
    elif "silver" in msg_lower or "polished" in msg_lower:
        params["material_key"] = "sterling_silver"
        changes.append(f"Switched material finish & dropship quote to **{METAL_MATERIALS['sterling_silver']['name']}**")

    # 8. Generator mode, Lattice Style, Shank Profile, Gemstone Seat, Bezel Border, Engraving & Symmetry
    engrave_match = re.search(r'(?:engrave|inscription|hallmark)\s+["\']?([A-Za-z0-9\s\-\•\.]+)["\']?', message, re.IGNORECASE)
    if engrave_match:
        eng_txt = engrave_match.group(1).strip().upper()[:28]
        params["inner_engraving_text"] = eng_txt
        changes.append(f"Carved 3D intaglio inside-bore engraving: **`\"{eng_txt}\"`**")

    if any(k in msg_lower for k in ["multi view", "multi-view", "fuse views", "all views"]):
        params["generator_mode"] = "multi_view_blueprint"
        changes.append("Switched CAD mode to **Multi-View Blueprint Fusion (Top + Isometric + Section)**")
    elif any(k in msg_lower for k in ["cutout", "openwork", "pierced"]):
        params["generator_mode"] = "sketch_cutout_cage"
        changes.append("Switched CAD mode to **3D Pierced Openwork Sketch Cutout Cage**")
    elif any(k in msg_lower for k in ["360", "wrap", "frieze", "continuous band"]):
        params["generator_mode"] = "shank_wrap_360"
        changes.append("Switched CAD mode to **360° Cylindrical Frieze Shank Wrap**")
    elif any(k in msg_lower for k in ["relief", "signet", "emboss", "heightmap", "poisson"]):
        params["generator_mode"] = "sketch_relief_signet"
        changes.append("Switched top bezel to **3D Polar SDF/Poisson Bas-Relief Signet Sculpting**")
    elif any(k in msg_lower for k in ["sandworm", "maw", "concentric teeth"]):
        params["generator_mode"] = "sandworm_lattice"
        changes.append("Switched architecture to **Sandworm Maw & Lattice Cage**")

    if "rope" in msg_lower or "cable" in msg_lower or "twisted" in msg_lower:
        params["bezel_border_style"] = "twisted_rope"
        changes.append("Sculpted **Helical Twisted Rope Border** around the top bezel collar")
    elif "millgrain" in msg_lower or "beaded" in msg_lower:
        params["bezel_border_style"] = "royal_millgrain"
        changes.append("Sculpted **64-Bead Royal Millgrain Border** around the top bezel collar")
    elif "halo" in msg_lower or "pave" in msg_lower or "pavé" in msg_lower:
        params["bezel_border_style"] = "halo_pave_seats"
        changes.append("Sculpted **24-Stone Micro-Pavé Halo Setting** around the bezel rim")
    elif "biomech" in msg_lower or "ribbed border" in msg_lower or "vertebrae" in msg_lower:
        params["bezel_border_style"] = "biomech_ribbed"
        changes.append("Sculpted **Biomechanical Vertebrae Ribbed Border** around the bezel collar")
    elif "smooth border" in msg_lower or "plain border" in msg_lower:
        params["bezel_border_style"] = "smooth_step"
        changes.append("Restored **Smooth Stepped Architectural Bezel Collar**")

    if "voronoi" in msg_lower or "cellular" in msg_lower or "bone" in msg_lower:
        params["lattice_style"] = "voronoi_cellular"
        changes.append("Switched shoulder cage to **Biomechanical Voronoi Cellular Lattice**")
    elif "honeycomb" in msg_lower or "hex" in msg_lower:
        params["lattice_style"] = "hex_honeycomb"
        changes.append("Switched shoulder cage to **Hexagonal Honeycomb Lattice**")
    elif "lancet" in msg_lower or "gothic" in msg_lower:
        params["lattice_style"] = "gothic_lancet"
        changes.append("Switched shoulder cage to **Cathedral Gothic Lancet Arch Lattice**")
    elif "solid shoulder" in msg_lower or "solid signet" in msg_lower or "no lattice" in msg_lower:
        params["lattice_style"] = "solid_signet"
        changes.append("Switched shoulders to **Solid Heirloom Signet Body**")
    elif "diamond" in msg_lower:
        params["lattice_style"] = "diamond_arch"
        changes.append("Switched shoulder cage to **Classic Gothic Diamond Lattice**")

    if "euro" in msg_lower or "anti-spin" in msg_lower or "square bottom" in msg_lower:
        params["shank_profile"] = "euro_shank"
        changes.append("Switched shank silhouette to **Euro-Shank (Squared Anti-Spin Base)**")
    elif "cathedral" in msg_lower:
        params["shank_profile"] = "cathedral_arch"
        changes.append("Switched shank silhouette to **Cathedral Gallery Arch**")
    elif "split" in msg_lower or "twin rib" in msg_lower:
        params["shank_profile"] = "split_shank"
        changes.append("Switched shank silhouette to **Twin-Rib Split-Shank**")
    elif "cigar" in msg_lower or "barrel" in msg_lower:
        params["shank_profile"] = "cigar_band"
        changes.append("Switched shank silhouette to **Wide Barrel Cigar Band**")

    if any(k in msg_lower for k in ["talon", "prong", "claw"]):
        params["gemstone_mode"] = "talon_6_prong"
        changes.append("Added **6-Claw Biomechanical Talon Gemstone Setting**")
    elif any(k in msg_lower for k in ["abyss pearl", "throat stone", "maw sphere", "spice amber"]):
        params["gemstone_mode"] = "maw_abyss_pearl"
        changes.append("Added **Deep Maw Abyss Sphere Collet Setting**")
    elif any(k in msg_lower for k in ["cabochon", "bezel stone", "ruby", "gemstone", "center stone"]):
        params["gemstone_mode"] = "crown_cabochon_bezel"
        changes.append("Added **Crown Bezel Cabochon Collet Setting**")
    elif any(k in msg_lower for k in ["no stone", "remove stone", "no gem"]):
        params["gemstone_mode"] = "none"
        changes.append("Removed centerpiece gemstone setting")

    if "radial" in msg_lower or "mandala" in msg_lower or "kaleidoscope" in msg_lower:
        params["symmetry_mode"] = "radial_8"
        changes.append("Enabled **8-Fold Radial Polar Symmetry Lock** on source image relief")
    elif "quad" in msg_lower or "4-way" in msg_lower:
        params["symmetry_mode"] = "quad_xz"
        changes.append("Enabled **4-Way Quad Signet Symmetry Lock** on source image relief")
    elif "bilateral" in msg_lower or "mirror" in msg_lower:
        params["symmetry_mode"] = "bilateral_x"
        changes.append("Enabled **Bilateral X-Mirror Symmetry Lock** on source image relief")

    # 9. Reset / Default
    if "reset" in msg_lower or "default" in msg_lower:
        params = {
            "us_size": 9.0,
            "teeth_tiers": 6,
            "teeth_per_tier": 36,
            "tooth_length_scale": 1.15,
            "lattice_density": 16,
            "lattice_rows": 4,
            "strut_thickness_mm": 1.05,
            "inner_band_thickness_mm": 1.20,
            "bottom_width_mm": 6.2,
            "crown_height_mm": 6.4,
            "maw_diameter_ratio": 1.0,
            "open_throat": False,
            "relief_depth_mm": 1.6,
            "invert_relief": False,
            "relief_profile": "poisson_dome",
            "symmetry_mode": "none",
            "roi_cx": 0.71,
            "roi_cy": 0.33,
            "roi_scale": 0.35,
            "shank_profile": "classic_signet",
            "lattice_style": "diamond_arch",
            "gemstone_mode": "none",
            "material_key": "oxidized_dark_silver",
            "generator_mode": "sandworm_lattice",
        }
        changes.append("Reset all CAD parameters to perfected Sandworm blueprint defaults")

    if not changes:
        params["pending_antigravity_code_request"] = message
        s_info = get_ring_size_info(params.get("us_size", 9.0))
        reply = (
            f"Queued your custom architectural request (`\"{message}\"`) for **Antigravity Live Code Iteration** "
            f"on the **{s_info['label']}** model (`{s_info['inner_diameter_mm']:.2f} mm` inner bore). "
            "Antigravity has been notified to update the procedural CAD generator in `app/generators/sandworm_ring.py`!"
        )
    else:
        params.pop("pending_antigravity_code_request", None)
        bullets = "\n".join(f"- {c}" for c in changes)
        reply = f"Updated the 3D ring CAD model and re-exported `.stl`, `.obj`, `.3mf`, and `.stp`:\n{bullets}"

    return params, changes, reply
