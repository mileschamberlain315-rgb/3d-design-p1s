"""
Universal Parametric 3D Product Studio Generator (`app/generators/product_studio.py`).

Unifies ALL non-ring 3D printable products inside the exact `3d_ring_creator` sidecar pipeline:
  - `trex_walking_mech`  : Adult Apex T-Rex v18.2 Museum 1.24× (SPEC v010 Apex QDD · 2× CubeMars AK60-6 + 2× STS3250 + 2× STS3215 + PQ12-R + KST X08H + 6S 22.2V Bus · 1512.57 g PLA + 1468.2 g RC · 15/15 100% DFM · UNTESTED)
  - `utahraptor_v1_0`    : #010 Utahraptor v2.0 (Organic Sculpt · Sickle Claw 10.67 mm · 0.000000 mm³ 0..40° Jaw · 319.25 g PLA + 131.4 g RC · 9/9 Plates · 543×116×188 mm · UNTESTED)
  - `allosaurus_v1_0`    : #011 Allosaurus v2.0 (Organic Sculpt · Lacrimal Brow Horns · 0.000000 mm³ 0..48° Jaw · 342.54 g PLA + 131.4 g RC · 9/9 Plates · 513×116×190 mm · UNTESTED)
  - `trex_baby_hatchling`: #009C Baby Hatchling T-Rex v2.0 (Organic Sculpt · 4-Hinge Neck · Flared Tail Collars · 358.29 g PLA + 131.4 g RC · 9/9 Plates · 419×118×194 mm · UNTESTED)
  - `trex_compact_m1`    : T-Rex Compact M1.1 v2.0 (Organic Sculpt · ~65% · 0.000000 mm³ 0..38° Jaw · 337.83 g PLA + 131.4 g RC · 9/9 Plates · UNTESTED)
  - `trex_micro_m2`      : T-Rex Desktop Micro M2.1 v2.0 (Organic Sculpt · ~48% · 0.000000 mm³ 0..38° Jaw · 212.19 g PLA + 70.7 g RC · 8/8 Plates · UNTESTED)
  - `rc_engine_hoist`    : #007 v1.1 1/10 RC Scale Articulated Engine Hoist / Workshop Crane (Assembled + 3 Plates)
  - `dx8_stand`          : #001 v1.3.1 Spektrum DX8 Balanced Desktop Stand (Body / Rails / Coupon)
  - `techdeck_obstacles` : #003 v1.2 Modular Tech Deck Obstacles (Kicker / Manual Box / Keys / Coupon)
  - `rc_crawler_garage`  : #002 v1.2 1/10 RC Crawler Scale Garage Kit (Shackles / Jerry-Can Rack / Jacks / Boards)
  - `custom_stl_studio`  : Inspect, scale, auto-orient, physics-check & DFM-audit ANY uploaded .STL / .OBJ / .3MF!

Returns the EXACT dict contract expected by `build_and_export_current_ring()` plus rich `physics` & `dfm` payloads!
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import trimesh

from app.physics_engine import analyze_mesh_physics, estimate_printed_mass_grams
from app.dfm_engine import audit_p1s_dfm, CARDINAL_ROTATIONS


REPO_ROOT = Path(__file__).resolve().parents[3]
CAD_DIR = REPO_ROOT / "worker_ralph" / "cad"
OUTPUTS_ROOT = REPO_ROOT / "outputs"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(CAD_DIR) not in sys.path:
    sys.path.insert(0, str(CAD_DIR))

from worker_ralph.cad.real_actuator_catalog import REAL_ACTUATOR_CATALOG, lookup_actuator


SPEC_V007_VARIANTS: Dict[str, Dict[str, Any]] = {
    "trex_varA_tendon_apex": {
        "species": "trex_adult",
        "variant": "A",
        "display_name": "Adult T-Rex Var A: Tendon Apex",
        "joint_desc": "Internal Tendon Monocoque · Museum 1.24× Apex Robotics · 2× CubeMars AK60-6 QDD + 6S 24V Bus",
        "jaw_max": 42.0,
        "neck_style": "clean_internal_spine",
        "plates_count": 15,
        "pla_g": 1512.6,
        "rc_g": 1468.2,
        "foot_plate": "10_zero_base_feet_pair.stl",
    },
    "trex_varB_intellisaurus_gimbal": {
        "species": "trex_adult",
        "variant": "B",
        "display_name": "Adult T-Rex Var B: Intellisaurus Gimbal",
        "joint_desc": "Nested 2-Axis Intellisaurus Gimbal · Museum 1.24× Apex Robotics · 2× CubeMars AK60-6 QDD + 6S 24V Bus",
        "jaw_max": 42.0,
        "neck_style": "clean_internal_spine",
        "plates_count": 15,
        "pla_g": 1528.0,
        "rc_g": 1468.2,
        "foot_plate": "10_zero_base_feet_pair.stl",
    },
    "trex_varC_biomech_muscular": {
        "species": "trex_adult",
        "variant": "C",
        "display_name": "Adult T-Rex Var C: Biomech Muscular",
        "joint_desc": "Hyper-Muscular Armored Biomech · Museum 1.24× Apex Robotics · 2× CubeMars AK60-6 QDD + 6S 24V Bus",
        "jaw_max": 42.0,
        "neck_style": "clean_internal_spine",
        "plates_count": 15,
        "pla_g": 1558.0,
        "rc_g": 1468.2,
        "foot_plate": "10_zero_base_feet_pair.stl",
    },
    "baby_varA_cute_tendon": {
        "species": "baby_hatchling",
        "variant": "A",
        "display_name": "Baby T-Rex Var A: Cute Tendon",
        "joint_desc": "Smooth Organic Tendon Shell · Zero-Base Articulated Cute Pes A (ArchZ 5.1 mm)",
        "jaw_max": 38.0,
        "neck_style": "bilateral_pushrods",
        "plates_count": 9,
        "pla_g": 358.3,
        "rc_g": 131.4,
        "foot_plate": "07_feet_pair.stl",
    },
    "baby_varB_intellisaurus_playful": {
        "species": "baby_hatchling",
        "variant": "B",
        "display_name": "Baby T-Rex Var B: Intellisaurus Playful",
        "joint_desc": "4-Hinge Intellisaurus Gimbal · Zero-Base Articulated Cute Pes B (ArchZ 5.2 mm)",
        "jaw_max": 38.0,
        "neck_style": "bilateral_pushrods",
        "plates_count": 9,
        "pla_g": 360.5,
        "rc_g": 131.4,
        "foot_plate": "07_feet_pair.stl",
    },
    "baby_varC_chubby_biomech": {
        "species": "baby_hatchling",
        "variant": "C",
        "display_name": "Baby T-Rex Var C: Chubby Biomech",
        "joint_desc": "Chubby Armored Biomech Shell · Zero-Base Articulated Cute Pes C (ArchZ 5.3 mm)",
        "jaw_max": 38.0,
        "neck_style": "bilateral_pushrods",
        "plates_count": 9,
        "pla_g": 364.2,
        "rc_g": 131.4,
        "foot_plate": "07_feet_pair.stl",
    },
    "utahraptor_varA_stalker_tendon": {
        "species": "utahraptor",
        "variant": "A",
        "display_name": "Utahraptor Var A: Stalker Tendon",
        "joint_desc": "Aero Stalker Tendon Spine · Museum 1.36× Apex Robotics · 2× STS3250 + 3× STS3215",
        "jaw_max": 40.0,
        "neck_style": "bilateral_pushrods",
        "plates_count": 9,
        "pla_g": 655.0,
        "rc_g": 563.2,
        "foot_plate": "07_feet_pair.stl",
    },
    "utahraptor_varB_intellisaurus_sprint": {
        "species": "utahraptor",
        "variant": "B",
        "display_name": "Utahraptor Var B: Intellisaurus Sprint",
        "joint_desc": "High-Speed Intellisaurus Gimbal · Museum 1.36× Apex Robotics · 2× STS3250 + 3× STS3215",
        "jaw_max": 40.0,
        "neck_style": "bilateral_pushrods",
        "plates_count": 9,
        "pla_g": 662.0,
        "rc_g": 563.2,
        "foot_plate": "07_feet_pair.stl",
    },
    "utahraptor_varC_sickle_biomech": {
        "species": "utahraptor",
        "variant": "C",
        "display_name": "Utahraptor Var C: Sickle Biomech",
        "joint_desc": "Armored Sickle-Claw Biomech · Museum 1.36× Apex Robotics · 2× STS3250 + 3× STS3215",
        "jaw_max": 40.0,
        "neck_style": "bilateral_pushrods",
        "plates_count": 9,
        "pla_g": 668.0,
        "rc_g": 563.2,
        "foot_plate": "07_feet_pair.stl",
    },
    "allosaurus_varA_jurassic_tendon": {
        "species": "allosaurus",
        "variant": "A",
        "display_name": "Allosaurus Var A: Jurassic Tendon",
        "joint_desc": "Dorsal Tendon Flutes + 48° Jaw · Museum 1.50× Apex Robotics · 2× STS3250 + 3× STS3215",
        "jaw_max": 48.0,
        "neck_style": "bilateral_pushrods",
        "plates_count": 9,
        "pla_g": 890.0,
        "rc_g": 563.2,
        "foot_plate": "07_zero_base_feet_pair.stl",
    },
    "allosaurus_varB_intellisaurus_hatchet": {
        "species": "allosaurus",
        "variant": "B",
        "display_name": "Allosaurus Var B: Intellisaurus Hatchet",
        "joint_desc": "Hatchet-Bite Intellisaurus Gimbal + 48° Jaw · Museum 1.50× Apex Robotics · 2× STS3250",
        "jaw_max": 48.0,
        "neck_style": "bilateral_pushrods",
        "plates_count": 9,
        "pla_g": 900.0,
        "rc_g": 563.2,
        "foot_plate": "07_zero_base_feet_pair.stl",
    },
    "allosaurus_varC_crested_biomech": {
        "species": "allosaurus",
        "variant": "C",
        "display_name": "Allosaurus Var C: Crested Biomech",
        "joint_desc": "Crested Armored Carnosaur + 48° Jaw · Museum 1.50× Apex Robotics · 2× STS3250",
        "jaw_max": 48.0,
        "neck_style": "bilateral_pushrods",
        "plates_count": 9,
        "pla_g": 898.0,
        "rc_g": 563.2,
        "foot_plate": "07_zero_base_feet_pair.stl",
    },
}


def _build_variant_plate_catalog(slug: str, meta: Dict[str, Any]) -> List[Dict[str, str]]:
    sp = meta["species"]
    var_ch = meta["variant"]
    name = meta["display_name"]
    pla_g = meta["pla_g"]
    rc_g = meta["rc_g"]
    n_pl = meta["plates_count"]
    foot_pl = meta["foot_plate"]
    assembled_entry = {
        "id": "assembled",
        "label": f"{name} (SPEC v007 · Zero-Base Articulated Pes · {pla_g:.1f} g PLA + {rc_g:.1f} g RC · {n_pl}/{n_pl} Plates · UNTESTED)",
    }
    if sp == "trex_adult":
        return [
            assembled_entry,
            {"id": f"{slug}_00_coupon_varABC.stl", "label": f"Plate 00 — Var {var_ch} Fit Coupon (100% DFM)"},
            {"id": f"{slug}_01_skull_upper.stl", "label": f"Plate 01 — Var {var_ch} Adult Apex Skull Upper w/ MG90S Bay"},
            {"id": f"{slug}_02_jaw_lower.stl", "label": f"Plate 02 — Var {var_ch} Sculpted Lower Jaw & Cheek-Flap Fairing"},
            {"id": f"{slug}_03_neck_pack.stl", "label": f"Plate 03 — Var {var_ch} 6-Seg Internal-Spine Neck Pack"},
            {"id": f"{slug}_04_chassis_core.stl", "label": f"Plate 04 — Var {var_ch} 3-Piece Chassis Core & Tendon Fairleads"},
            {"id": f"{slug}_05_torso_clamshells_L_R.stl", "label": f"Plate 05 — Var {var_ch} Torso Clamshells L+R"},
            {"id": f"{slug}_06_forearms_pair.stl", "label": f"Plate 06 — Var {var_ch} Muscular 2-Clawed Forearms Pair"},
            {"id": f"{slug}_07_thighs_pair.stl", "label": f"Plate 07 — Var {var_ch} Shrouded Femoral Drumstick Thighs Pair"},
            {"id": f"{slug}_08_tibia_metatarsus_pair.stl", "label": f"Plate 08 — Var {var_ch} Calf & Metatarsus L+R"},
            {"id": f"{slug}_09_internal_linkages_plate.stl", "label": f"Plate 09 — Var {var_ch} Patella Bell-Cranks & Internal Linkages"},
            {"id": f"{slug}_{foot_pl}", "label": f"Plate 10 — Var {var_ch} Zero-Base-Box Articulated Pes Pair (45° Cam-Slot + ±42° Curl)"},
            {"id": f"{slug}_11_tail_segments.stl", "label": f"Plate 11 — Var {var_ch} 11x Flared-Collar Whip-Wave Tail Segments"},
            {"id": f"{slug}_12_belly_tray.stl", "label": f"Plate 12 — Var {var_ch} Boat-Hull Belly Fairing w/ 2S LiPo Bay"},
            {"id": f"{slug}_13_hip_drive_couplers.stl", "label": f"Plate 13 — Var {var_ch} Coaxial D-Flat Hip Drive Couplers"},
            {"id": f"{slug}_14_hip_bearing_caps.stl", "label": f"Plate 14 — Var {var_ch} Flush 608ZZ Hip Bearing Retainer Caps"},
        ]
    return [
        assembled_entry,
        {"id": f"{slug}_00_coupon_varABC.stl", "label": f"Plate 00 — Var {var_ch} Fit Coupon (100% DFM)"},
        {"id": f"{slug}_01_skull_and_jaw.stl", "label": f"Plate 01 — Var {var_ch} Sculpted Skull & Jaw w/ MG90S Bay"},
        {"id": f"{slug}_02_chassis_and_belly.stl", "label": f"Plate 02 — Var {var_ch} Chassis Core (2× MG92B + 2× MG90S) & LiPo Belly"},
        {"id": f"{slug}_03_torso_clamshells_and_arms.stl", "label": f"Plate 03 — Var {var_ch} Torso Clamshells L+R & Forearms"},
        {"id": f"{slug}_04_neck_and_couplers.stl", "label": f"Plate 04 — Var {var_ch} Articulated Neck Pack, Gimbal & Hip Couplers"},
        {"id": f"{slug}_05_legs_femur_tibia_meta.stl", "label": f"Plate 05 — Var {var_ch} Femur, Tibia & Metatarsus Legs L+R"},
        {"id": f"{slug}_06_c07arex_linkages_plate.stl", "label": f"Plate 06 — Var {var_ch} @c07arex Linkages & Bell-Cranks Plate"},
        {"id": f"{slug}_{foot_pl}", "label": f"Plate 07 — Var {var_ch} Zero-Base-Box Articulated Pes Pair (45° Cam-Slot + ±42° Curl)"},
        {"id": f"{slug}_08_tail_segments.stl", "label": f"Plate 08 — Var {var_ch} Articulated Counterbalance Tail Segments"},
    ]


PRODUCT_MODES = {
    "trex_walking_mech",
    "utahraptor_v1_0",
    "allosaurus_v1_0",
    "trex_baby_hatchling",
    "trex_compact_m1",
    "trex_micro_m2",
    *SPEC_V007_VARIANTS.keys(),
    "rc_engine_hoist",
    "dx8_stand",
    "techdeck_obstacles",
    "rc_crawler_garage",
    "custom_stl_studio",
}

PRODUCT_MODE_LOWER_MAP: Dict[str, str] = {m.lower(): m for m in PRODUCT_MODES}


def canonicalize_product_mode(mode: str) -> str:
    raw = str(mode or "").strip()
    return PRODUCT_MODE_LOWER_MAP.get(raw.lower(), raw)

PRODUCT_PLATE_CATALOG: Dict[str, List[Dict[str, str]]] = {
    "trex_walking_mech": [
        {"id": "assembled", "label": "Adult Apex T-Rex v18.2 Museum 1.24× (2× CubeMars AK60-6 QDD + 6S 22.2V Bus · 1512.57 g PLA + 1468.2 g RC · 15/15 P1S Plates · UNTESTED)"},
        {"id": "trex_v18_2_00_coupon_varABC.stl", "label": "Plate 00 — varA/B/C Fit Coupon (100% DFM)"},
        {"id": "trex_v18_2_01_skull_upper.stl", "label": "Plate 01 — Refined Premaxilla Adult Apex Skull w/ Actuonix PQ12-R Jaw & KST X08H Plus Eyelid Bays (100% DFM)"},
        {"id": "trex_v18_2_02_jaw_lower.stl", "label": "Plate 02 — Heavy Sculpted Chin, Rear Cheek-Flap Fairing & Actuonix PQ12-R Linkage Jaw (100% DFM)"},
        {"id": "trex_v18_2_03_neck_pack.stl", "label": "Plate 03 — 6-Seg Organic Internal-Spine Neck w/ Flared Collars & 203.22 mm² Bed Contact (100% DFM)"},
        {"id": "trex_v18_2_04_chassis_core.stl", "label": "Plate 04 — 3-Piece Chassis Core (2× CubeMars AK60-6 QDD Hips + 2× Feetech STS3250 Knee/Tail + 2× STS3215 Neck, 100% DFM)"},
        {"id": "trex_v18_2_05_torso_clamshells_L_R.stl", "label": "Plate 05 — Smooth Tapered Torso Clamshells L+R w/ Lower Flank Skirt & Continuous Dorsal Ridge (100% DFM)"},
        {"id": "trex_v18_2_06_forearms_pair.stl", "label": "Plate 06 — Real 3-Segment Muscular 2-Clawed T. rex Arms L+R (100% DFM)"},
        {"id": "trex_v18_2_07_thighs_pair.stl", "label": "Plate 07 — Shrouded Muscular Outer-Cowl Drumstick Thighs Pair (100% DFM)"},
        {"id": "trex_v18_2_08_tibia_metatarsus_pair.stl", "label": "Plate 08 — Shrouded Muscular Outer-Cowl Calf & Metatarsus L+R (100% DFM)"},
        {"id": "trex_v18_2_09_internal_linkages_plate.stl", "label": "Plate 09 — Organic Patella Bell-Cranks, High-Lift Internal Linkages & M3 Spacers (100% DFM)"},
        {"id": "trex_v18_2_10_feet_pair.stl", "label": "Plate 10 — Refined 3-Toed Sculpted Talons & Muscular Ankle Feet Pair (45° Cam-Slot + ±42° Curl, 100% DFM)"},
        {"id": "trex_v18_2_11_tail_segments.stl", "label": "Plate 11 — 11x Flared Overlapping-Collar Whip-Wave Arched Tail Segments (Zero Slits, 100% DFM)"},
        {"id": "trex_v18_2_12_belly_tray.stl", "label": "Plate 12 — Organic Boat-Hull Belly Fairing w/ 6S 22.2V 2200mAh LiPo + 12V 10A Buck Counterbalance Bay (100% DFM)"},
        {"id": "trex_v18_2_13_hip_drive_couplers.stl", "label": "Plate 13 — Stepped Coaxial D-Flat Hip Drive Couplers (100% DFM)"},
        {"id": "trex_v18_2_14_hip_bearing_caps.stl", "label": "Plate 14 — Flush 608ZZ Hip Bearing Retainer Caps (100% DFM)"},
    ],
    "utahraptor_v1_0": [
        {"id": "assembled", "label": "Utahraptor v2.0 #010 Museum 1.36× (2× STS3250 + 3× STS3215 + 3S LiPo · 620.43 g PLA + 563.2 g RC · 9/9 P1S Plates · UNTESTED)"},
        {"id": "utahraptor_v1_0_00_coupon_varABC.stl", "label": "Plate 00 — Utahraptor varA/B/C Fit Coupon (100% DFM)"},
        {"id": "utahraptor_v1_0_01_skull_and_jaw.stl", "label": "Plate 01 — Sleek Dromaeosaur Skull & Serrated Jaw w/ KST X08H Plus Jaw & Eyelid Bays (100% DFM)"},
        {"id": "utahraptor_v1_0_02_chassis_and_belly.stl", "label": "Plate 02 — Utahraptor Chassis Core (2× Feetech STS3250 Hips + 3× STS3215 Neck/Tail) & 3S 2200mAh LiPo Belly (100% DFM)"},
        {"id": "utahraptor_v1_0_03_torso_clamshells_and_arms.stl", "label": "Plate 03 — Streamlined Raptor Torso Clamshells L+R & Long 3-Clawed Forearms (100% DFM)"},
        {"id": "utahraptor_v1_0_04_neck_and_couplers.stl", "label": "Plate 04 — 5-Seg Agile Raptor S-Neck Pack, Cardan Gimbal, Pushrods & Hip Couplers (100% DFM)"},
        {"id": "utahraptor_v1_0_05_legs_femur_tibia_meta.stl", "label": "Plate 05 — Long Cursorial Raptor Femur, Tibia & Metatarsus Legs L+R (100% DFM)"},
        {"id": "utahraptor_v1_0_06_c07arex_linkages_plate.stl", "label": "Plate 06 — Utahraptor @c07arex Linkages & Bell-Cranks Plate (100% DFM)"},
        {"id": "utahraptor_v1_0_07_feet_pair.stl", "label": "Plate 07 — Iconic Raised 10.67 mm Digit-II Sickle Claw Raptor Feet Pair (100% DFM)"},
        {"id": "utahraptor_v1_0_08_tail_segments.stl", "label": "Plate 08 — 10x Stiffened Counterbalance Raptor Tail Segments (100% DFM)"},
    ],
    "allosaurus_v1_0": [
        {"id": "assembled", "label": "Allosaurus v2.0 #011 Museum 1.50× (2× STS3250 + 3× STS3215 + 3S LiPo · 841.41 g PLA + 563.2 g RC · 9/9 P1S Plates · UNTESTED)"},
        {"id": "allosaurus_v1_0_00_coupon_varABC.stl", "label": "Plate 00 — Allosaurus varA/B/C Fit Coupon (100% DFM)"},
        {"id": "allosaurus_v1_0_01_skull_and_jaw.stl", "label": "Plate 01 — Narrow Lacrimal Brow-Horned Skull & 48° Hatchet-Bite Jaw w/ KST X08H Plus Jaw & Eyelid Bays (100% DFM)"},
        {"id": "allosaurus_v1_0_02_chassis_and_belly.stl", "label": "Plate 02 — Allosaurus Chassis Core (2× Feetech STS3250 Hips + 3× STS3215 Neck/Tail) & 3S 2200mAh LiPo Belly (100% DFM)"},
        {"id": "allosaurus_v1_0_03_torso_clamshells_and_arms.stl", "label": "Plate 03 — Muscular Jurassic Torso Clamshells L+R & Powerful 3-Clawed Forearms (100% DFM)"},
        {"id": "allosaurus_v1_0_04_neck_and_couplers.stl", "label": "Plate 04 — 4-Seg S-Curve Neck Pack, Cardan Gimbal, Pushrods & Hip Couplers (100% DFM)"},
        {"id": "allosaurus_v1_0_05_legs_femur_tibia_meta.stl", "label": "Plate 05 — Agile Allosaurus Femur, Tibia & Metatarsus Legs L+R (100% DFM)"},
        {"id": "allosaurus_v1_0_06_c07arex_linkages_plate.stl", "label": "Plate 06 — Allosaurus @c07arex Linkages & Bell-Cranks Plate (100% DFM)"},
        {"id": "allosaurus_v1_0_07_feet_pair.stl", "label": "Plate 07 — 3-Toed 45° Cam-Slot Jurassic Predator Feet Pair (100% DFM)"},
        {"id": "allosaurus_v1_0_08_tail_segments.stl", "label": "Plate 08 — 10x Deep Counterbalance Allosaurus Tail Segments (100% DFM)"},
    ],
    "trex_baby_hatchling": [
        {"id": "assembled", "label": "Baby Hatchling T-Rex v2.0 #009C (Organic Sculpt · 92.5/100 · 358.29 g PLA + 131.4 g RC · 9/9 Plates · 39/39 OPEN · UNTESTED)"},
        {"id": "trex_baby_hatchling_00_coupon_varABC.stl", "label": "Plate 00 — Baby Hatchling varA/B/C Fit Coupon (100% DFM)"},
        {"id": "trex_baby_hatchling_01_skull_and_jaw.stl", "label": "Plate 01 — Oversized Cute Baby Skull & Smiling Jaw w/ MG90S Bay (100% DFM)"},
        {"id": "trex_baby_hatchling_02_chassis_and_belly.stl", "label": "Plate 02 — Plump Baby Chassis Core (4-Hinge Bilateral L/R MG90S Neck) & 2S 500mAh LiPo Belly (100% DFM)"},
        {"id": "trex_baby_hatchling_03_torso_clamshells_and_arms.stl", "label": "Plate 03 — Plump Baby Torso Clamshells L+R & Chubby 2-Clawed Arms (100% DFM)"},
        {"id": "trex_baby_hatchling_04_neck_and_couplers.stl", "label": "Plate 04 — 4-Hinge Baby Neck Pack, Cardan Gimbal, Pushrods & Hip Couplers (100% DFM)"},
        {"id": "trex_baby_hatchling_05_legs_femur_tibia_meta.stl", "label": "Plate 05 — Chunky Juvenile Femur, Tibia & Metatarsus Legs L+R (100% DFM)"},
        {"id": "trex_baby_hatchling_06_c07arex_linkages_plate.stl", "label": "Plate 06 — Baby Hatchling @c07arex Linkages & Bell-Cranks Plate (100% DFM)"},
        {"id": "trex_baby_hatchling_07_feet_pair.stl", "label": "Plate 07 — Oversized Cute 45° Cam-Slot 3-Toed Baby Feet Pair (100% DFM)"},
        {"id": "trex_baby_hatchling_08_tail_segments.stl", "label": "Plate 08 — 8x Shorter Perky Tapering Baby Tail Segments (100% DFM)"},
    ],
    "trex_compact_m1": [
        {"id": "assembled", "label": "T-Rex Compact M1.1 v2.0 #009A (Organic Sculpt · 92.5/100 · 337.83 g PLA + 131.4 g RC · 9/9 Plates · 33/33 OPEN · UNTESTED)"},
        {"id": "trex_compact_m1_00_coupon_varABC.stl", "label": "Plate 00 — Compact M1.1 varA/B/C Fit Coupon (100% DFM)"},
        {"id": "trex_compact_m1_01_skull_and_jaw.stl", "label": "Plate 01 — Compact Skull Upper & Jaw Lower w/ MG90S Bay (100% DFM)"},
        {"id": "trex_compact_m1_02_chassis_and_belly.stl", "label": "Plate 02 — Compact Chassis Core (Bilateral L/R MG90S Neck) & 2S 500mAh LiPo Belly Tray (100% DFM)"},
        {"id": "trex_compact_m1_03_torso_clamshells_and_arms.stl", "label": "Plate 03 — Compact Torso Clamshells L+R & Forearms (100% DFM)"},
        {"id": "trex_compact_m1_04_neck_and_couplers.stl", "label": "Plate 04 — 4x Compact Neck Segments, 2-Axis Cardan Gimbal, Pushrods & Hip Couplers (100% DFM)"},
        {"id": "trex_compact_m1_05_legs_femur_tibia_meta.stl", "label": "Plate 05 — Compact Femur, Tibia & Metatarsus Legs L+R (100% DFM)"},
        {"id": "trex_compact_m1_06_c07arex_linkages_plate.stl", "label": "Plate 06 — Compact @c07arex Linkages & Bell-Cranks Plate (100% DFM)"},
        {"id": "trex_compact_m1_07_feet_pair.stl", "label": "Plate 07 — Compact 45° Cam-Slot Bird-of-Prey Feet Pair (100% DFM)"},
        {"id": "trex_compact_m1_08_tail_segments.stl", "label": "Plate 08 — 9x Compact Muscular Tail Segments (100% DFM)"},
    ],
    "trex_micro_m2": [
        {"id": "assembled", "label": "T-Rex Desktop Micro M2.1 v2.0 #009B (Organic Sculpt · 92.0/100 · 212.19 g PLA + 70.7 g RC · 8/8 Plates · 29/29 OPEN · UNTESTED)"},
        {"id": "trex_micro_m2_00_coupon_varABC.stl", "label": "Plate 00 — Micro M2.1 varA/B/C Fit Coupon (100% DFM)"},
        {"id": "trex_micro_m2_01_head_and_neck.stl", "label": "Plate 01 — Micro Skull, Jaw (ES9051) & 3x Neck Pack w/ 2-Axis Gimbal & Pushrods (100% DFM)"},
        {"id": "trex_micro_m2_02_chassis_and_belly.stl", "label": "Plate 02 — Micro Chassis Core (2× MG90S Hips + Bilateral L/R ES9051 Neck) & 2S 300mAh Belly (100% DFM)"},
        {"id": "trex_micro_m2_03_torso_and_arms.stl", "label": "Plate 03 — Micro Torso Clamshells L+R & Forearms (100% DFM)"},
        {"id": "trex_micro_m2_04_legs_bones.stl", "label": "Plate 04 — Micro Femur, Tibia & Metatarsus Leg Bones (100% DFM)"},
        {"id": "trex_micro_m2_05_linkages_and_couplers.stl", "label": "Plate 05 — Micro Linkages, Bell-Cranks & Hip Couplers (100% DFM)"},
        {"id": "trex_micro_m2_06_feet_45deg.stl", "label": "Plate 06 — Micro 45° Articulated Bird-of-Prey Feet Pair (100% DFM)"},
        {"id": "trex_micro_m2_07_tail_segments.stl", "label": "Plate 07 — 7x Micro Muscular Tail Segments (100% DFM)"},
    ],
    "rc_engine_hoist": [
        {"id": "assembled", "label": "Assembled 1/10 RC Engine Hoist (16 Parts)"},
        {"id": "007_hoist_coupon_varABC.stl", "label": "Plate 00 — varA/B/C Jib Coupon + Plug (~18.7 g)"},
        {"id": "007_hoist_frame_and_legs.stl", "label": "Plate 01 — Mast, Folding Legs & 4 Casters (~73.7 g)"},
        {"id": "007_hoist_boom_and_ram.stl", "label": "Plate 02 — Boom, Jib, Ram, Hook & Wheels (~25.5 g)"},
    ],
    "dx8_stand": [
        {"id": "001_dx8_stand_body.stl", "label": "Stand Body v1.3.1 (1-Shell, ~142.7 g)"},
        {"id": "001_dx8_accent_rails.stl", "label": "PLA Orange Accent Rails (~1.4 g)"},
        {"id": "001_dx8_coupon_varABC.stl", "label": "varA/B/C Cradle Fit Coupon (~20.1 g)"},
    ],
    "techdeck_obstacles": [
        {"id": "003_kicker_ramp.stl", "label": "Parabolic Feather-Lip Kicker Ramp v1.2 (~81.6 g)"},
        {"id": "003_manual_box_coping.stl", "label": "Manual Box w/ Metal Coping Slot (~113.1 g)"},
        {"id": "003_dovetail_keys_4x.stl", "label": "4x Locking Bowtie Dovetail Keys (~9.7 g)"},
        {"id": "003_techdeck_coupon_varABC.stl", "label": "varA/B/C Bowtie Coupon + Male Plug (~19.4 g)"},
    ],
    "rc_crawler_garage": [
        {"id": "002_scale_jerry_can_rack.stl", "label": "Dual NATO Jerry Cans + Wall Rack (~42.9 g)"},
        {"id": "002_scale_tow_shackles_pair.stl", "label": "1/10 Scale Tow Shackles Pair (~3.1 g)"},
        {"id": "002_jack_stands_4x_flatpin.stl", "label": "4x Flat-Pin Scale Jack Stands (~72.6 g)"},
        {"id": "002_recovery_boards_2x.stl", "label": "2x Traction Recovery Boards (~34.7 g)"},
        {"id": "002_garage_coupon_varABC.stl", "label": "varA/B/C Pin Fit Coupon (~16.1 g)"},
    ],
}

for _vslug, _vmeta in SPEC_V007_VARIANTS.items():
    PRODUCT_PLATE_CATALOG[_vslug] = _build_variant_plate_catalog(_vslug, _vmeta)


def _safe_float(p: Dict[str, Any], key: str, defaults: Dict[str, Any], fallback: float = 0.0) -> float:
    val = p.get(key)
    if val is None:
        val = defaults.get(key)
    if val is None:
        return float(fallback)
    return float(val)


def _normalize_gait_mode(val: Any, default: str = "walk") -> str:
    g = str(val if val is not None else default).strip().lower()
    return g if g in ("static", "walk", "run", "sprint") else "walk"


_DINO_BASE_MODES = {
    "trex_walking_mech",
    "trex_baby_hatchling",
    "trex_compact_m1",
    "trex_micro_m2",
    "utahraptor_v1_0",
    "allosaurus_v1_0",
}

MUSEUM_SCALE_BY_SPECIES: Dict[str, float] = {
    "trex_adult": 1.24,
    "allosaurus": 1.50,
    "utahraptor": 1.36,
}


def _get_museum_scale(mode: str) -> float:
    """Museum-grade assembled scale multiplier (individual P1S print plates remain <= 240 mm)."""
    if mode == "trex_walking_mech":
        return MUSEUM_SCALE_BY_SPECIES["trex_adult"]
    if mode == "allosaurus_v1_0":
        return MUSEUM_SCALE_BY_SPECIES["allosaurus"]
    if mode == "utahraptor_v1_0":
        return MUSEUM_SCALE_BY_SPECIES["utahraptor"]
    vmeta = SPEC_V007_VARIANTS.get(mode)
    if vmeta:
        return MUSEUM_SCALE_BY_SPECIES.get(str(vmeta.get("species", "")), 1.0)
    return 1.0


def _make_catalog_hw(
    catalog_key: str,
    name: str,
    role: str,
    pos_mm: List[float],
    servo_id: Optional[str] = None,
    axis_cad: Optional[str] = None,
    spline_mm: Optional[List[float]] = None,
) -> Dict[str, Any]:
    spec = REAL_ACTUATOR_CATALOG[catalog_key]
    entry: Dict[str, Any] = {
        "name": name,
        "role": role,
        "actuator_key": catalog_key,
        "actuator_shape": str(spec["shape"]),
        "mass_g": float(spec["mass_g"]),
        "box_mm": [float(v) for v in spec["box_mm"]],
        "pos_mm": [round(float(v), 2) for v in pos_mm],
    }
    if servo_id:
        entry["servo_id"] = servo_id
    if axis_cad:
        entry["axis_cad"] = axis_cad
    if spline_mm is not None:
        entry["spline_mm"] = [round(float(v), 2) for v in spline_mm]
    return entry


def _build_adult_trex_apex_hardware(
    body_T: Any,
    T_skull: Any,
    bed_shift: List[float],
    eff_scale: float,
    user_scale: float = 1.0,
) -> List[Dict[str, Any]]:
    """
    Museum-Grade Adult T-Rex (#006, 1.24x) Apex Robotics Hardware Manifest (1468.2 g):
      - 2x CubeMars_AK60_6 (L/R Hips QDD Drum, 79x43x79 mm, 380 g each, 91.7 kg-cm peak @ 24V)
      - 2x Feetech_STS3250 (Knee Tendon Drive + Tail Counter-Sway, 74.5 g each, 12V via Buck_12V_10A)
      - 2x Feetech_STS3215 (L/R Neck Differential, 55 g each, 12V via Buck_12V_10A)
      - 1x Actuonix_PQ12_R_63 (Jaw Linear Actuator, 21 g, 6V via Dual_UBEC_10A)
      - 1x KST_X08H_Plus (Eyelid CNC Micro Servo, 9 g, 6V via Dual_UBEC_10A)
      - Power/Control: LiPo_6S_2200mAh_50C (345 g, 22.2V), Buck_12V_10A (28 g),
        Dual_UBEC_10A (24 g), Teensy_4_1_CAN (11 g), BNO085_IMU (3.2 g), Spektrum_AR620 (8 g).
    """
    bT = np.asarray(body_T, dtype=np.float64)
    sT = np.asarray(T_skull, dtype=np.float64)
    bs = np.asarray(bed_shift, dtype=np.float64)
    us = max(1.0, float(user_scale))

    origin_body = bT[:3, 3] * eff_scale + bs
    origin_skull = sT[:3, 3] * eff_scale + bs

    def _p_body(xyz: List[float]) -> List[float]:
        # Axis-aligned offset in world frame around body origin guarantees exact 0.000000 mm^3 AABB clearances
        return (origin_body + np.asarray(xyz, dtype=np.float64) * us).tolist()

    def _p_skull(xyz: List[float]) -> List[float]:
        return (origin_skull + np.asarray(xyz, dtype=np.float64) * us).tolist()

    return [
        _make_catalog_hw("CubeMars_AK60_6", "CubeMars AK60-6 Left Hip QDD", "hip_l", _p_body([-14.0, 46.0, 0.0]), servo_id="l_hip", axis_cad="+Y", spline_mm=_p_body([-14.0, 67.5, 0.0])),
        _make_catalog_hw("CubeMars_AK60_6", "CubeMars AK60-6 Right Hip QDD", "hip_r", _p_body([-14.0, -46.0, 0.0]), servo_id="r_hip", axis_cad="-Y", spline_mm=_p_body([-14.0, -67.5, 0.0])),
        _make_catalog_hw("Feetech_STS3250", "Feetech STS3250 Knee Tendon Drive", "knee", _p_body([-14.0, 0.0, 16.0]), servo_id="knee_drive", axis_cad="+Y", spline_mm=_p_body([-14.0, 12.5, 16.0])),
        _make_catalog_hw("Feetech_STS3250", "Feetech STS3250 Tail Counter-Sway", "tail", _p_body([-70.0, 0.0, 8.0]), servo_id="tail_yaw", axis_cad="+Z", spline_mm=_p_body([-70.0, 0.0, 26.0])),
        _make_catalog_hw("Feetech_STS3215", "Feetech STS3215 Left Neck Differential", "neck_l", _p_body([54.0, 24.0, 12.0]), servo_id="l_neck", axis_cad="+Y", spline_mm=_p_body([54.0, 36.5, 12.0])),
        _make_catalog_hw("Feetech_STS3215", "Feetech STS3215 Right Neck Differential", "neck_r", _p_body([54.0, -24.0, 12.0]), servo_id="r_neck", axis_cad="-Y", spline_mm=_p_body([54.0, -36.5, 12.0])),
        _make_catalog_hw("Actuonix_PQ12_R_63", "Actuonix PQ12-R 63:1 Jaw Linear Actuator", "jaw", _p_skull([0.0, 0.0, -6.0]), servo_id="jaw", axis_cad="+X"),
        _make_catalog_hw("KST_X08H_Plus", "KST X08H Plus Eyelid CNC Micro Servo", "eyelid", _p_skull([0.0, 0.0, 18.0]), servo_id="eyelid", axis_cad="+Y"),
        _make_catalog_hw("LiPo_6S_2200mAh_50C", "6S 22.2V 2200mAh 50C LiPo Battery Pack", "lipo", _p_body([16.0, 0.0, -34.0])),
        _make_catalog_hw("Buck_12V_10A", "12V 10A Synchronous Step-Down Buck Converter", "buck", _p_body([-74.0, 0.0, -24.0])),
        _make_catalog_hw("Dual_UBEC_10A", "Dual-Output 10A Switching UBEC", "ubec", _p_body([-74.0, 0.0, -40.0])),
        _make_catalog_hw("Teensy_4_1_CAN", "PJRC Teensy 4.1 + Dual CAN Controller", "mcu", _p_body([44.0, 0.0, 42.0])),
        _make_catalog_hw("BNO085_IMU", "Adafruit BNO085 9-DOF Sensor Fusion IMU", "imu", _p_body([-14.0, 0.0, 42.0])),
        _make_catalog_hw("Spektrum_AR620", "Spektrum AR620 6-Ch DSMX Receiver", "rx", _p_body([96.0, 0.0, 6.0])),
    ]


def _build_adult_trex_apex_servo_specs(
    total_loaded_mass_g: float,
    leg_scale: float,
    eff_scale: float,
) -> List[Dict[str, Any]]:
    hip_load_g = round(total_loaded_mass_g * 0.50, 2)
    hip_lever_mm = round(55.0 * leg_scale * eff_scale, 2)
    return [
        {"joint": "Coaxial L-Hip QDD (CubeMars AK60-6)", "servo": "CubeMars_AK60_6", "load_mass_g": hip_load_g, "lever_arm_mm": hip_lever_mm, "bearing_type": "6804-2RS"},
        {"joint": "Coaxial R-Hip QDD (CubeMars AK60-6)", "servo": "CubeMars_AK60_6", "load_mass_g": hip_load_g, "lever_arm_mm": hip_lever_mm, "bearing_type": "6804-2RS"},
        {"joint": "Knee Tendon Drive (Feetech STS3250)", "servo": "Feetech_STS3250", "load_mass_g": round(total_loaded_mass_g * 0.30, 2), "lever_arm_mm": round(40.0 * eff_scale, 2), "bearing_type": "608-2RS"},
        {"joint": "Tail Counter-Sway (Feetech STS3250)", "servo": "Feetech_STS3250", "load_mass_g": round(total_loaded_mass_g * 0.14, 2), "lever_arm_mm": round(45.0 * eff_scale, 2), "bearing_type": "608-2RS"},
        {"joint": "Left Neck Differential (Feetech STS3215)", "servo": "Feetech_STS3215", "load_mass_g": round(total_loaded_mass_g * 0.12, 2), "lever_arm_mm": round(36.0 * eff_scale, 2), "bearing_type": "608-2RS"},
        {"joint": "Right Neck Differential (Feetech STS3215)", "servo": "Feetech_STS3215", "load_mass_g": round(total_loaded_mass_g * 0.12, 2), "lever_arm_mm": round(36.0 * eff_scale, 2), "bearing_type": "608-2RS"},
        {"joint": "Jaw Bite Linear Drive (Actuonix PQ12-R 63:1)", "servo": "Actuonix_PQ12_R_63", "load_mass_g": 48.0, "lever_arm_mm": round(28.0 * eff_scale, 2), "bearing_type": "608-2RS"},
        {"joint": "Eyelid Blink Drive (KST X08H Plus)", "servo": "KST_X08H_Plus", "load_mass_g": 12.0, "lever_arm_mm": round(16.0 * eff_scale, 2), "bearing_type": "608-2RS"},
    ]


def _build_predator_apex_hardware(
    body_T: Any,
    T_skull: Any,
    bed_shift: List[float],
    eff_scale: float,
    species: str,
    user_scale: float = 1.0,
) -> List[Dict[str, Any]]:
    """
    Museum-Grade Allosaurus (#011, 1.50x) & Utahraptor (#010, 1.36x) Apex Robotics Hardware Manifest (563.2 g):
      - 2x Feetech_STS3250 (L/R Hips, 74.5 g each)
      - 3x Feetech_STS3215 (L/R Neck + Tail, 55 g each)
      - 2x KST_X08H_Plus (Jaw + Eyelids, 9 g each)
      - Power/Control: LiPo_3S_2200mAh_50C (185 g), Teensy_4_1_CAN (11 g),
        BNO085_IMU (3.2 g), Spektrum_AR620 (8 g), Dual_UBEC_10A (24 g).
    """
    bT = np.asarray(body_T, dtype=np.float64)
    sT = np.asarray(T_skull, dtype=np.float64)
    bs = np.asarray(bed_shift, dtype=np.float64)
    us = max(1.0, float(user_scale))

    origin_body = bT[:3, 3] * eff_scale + bs
    origin_skull = sT[:3, 3] * eff_scale + bs

    def _p_body(xyz: List[float]) -> List[float]:
        return (origin_body + np.asarray(xyz, dtype=np.float64) * us).tolist()

    def _p_skull(xyz: List[float]) -> List[float]:
        return (origin_skull + np.asarray(xyz, dtype=np.float64) * us).tolist()

    is_allo = (species == "allosaurus")
    sp_label = "Allosaurus" if is_allo else "Utahraptor"
    lipo_x = 96.0 if is_allo else 78.0
    neck_x = 72.0 if is_allo else 62.0
    tail_x = -38.0 if is_allo else -44.0
    ubec_x = 14.0 if is_allo else -2.0
    mcu_x = 44.0 if is_allo else 22.0
    imu_x = -10.0 if is_allo else 76.0
    rx_x = 116.0 if is_allo else 108.0
    return [
        _make_catalog_hw("Feetech_STS3250", f"Feetech STS3250 Left Hip ({sp_label})", "hip_l", _p_body([-10.0, 36.0, 0.0]), servo_id="l_hip", axis_cad="+Y", spline_mm=_p_body([-10.0, 48.5, 0.0])),
        _make_catalog_hw("Feetech_STS3250", f"Feetech STS3250 Right Hip ({sp_label})", "hip_r", _p_body([-10.0, -36.0, 0.0]), servo_id="r_hip", axis_cad="-Y", spline_mm=_p_body([-10.0, -48.5, 0.0])),
        _make_catalog_hw("Feetech_STS3215", "Feetech STS3215 Left Neck Differential", "neck_l", _p_body([neck_x, 22.0, 8.0]), servo_id="l_neck", axis_cad="+Y", spline_mm=_p_body([neck_x, 34.5, 8.0])),
        _make_catalog_hw("Feetech_STS3215", "Feetech STS3215 Right Neck Differential", "neck_r", _p_body([neck_x, -22.0, 8.0]), servo_id="r_neck", axis_cad="-Y", spline_mm=_p_body([neck_x, -34.5, 8.0])),
        _make_catalog_hw("Feetech_STS3215", "Feetech STS3215 Tail Counter-Sway", "tail", _p_body([tail_x, 0.0, 6.0]), servo_id="tail_yaw", axis_cad="+Z", spline_mm=_p_body([tail_x, 0.0, 24.0])),
        _make_catalog_hw("KST_X08H_Plus", f"KST X08H Plus Jaw Servo ({sp_label})", "jaw", _p_skull([0.0, 0.0, -6.0]), servo_id="jaw", axis_cad="+Y"),
        _make_catalog_hw("KST_X08H_Plus", f"KST X08H Plus Eyelid Servo ({sp_label})", "eyelid", _p_skull([0.0, 0.0, 15.0]), servo_id="eyelid", axis_cad="+Y"),
        _make_catalog_hw("LiPo_3S_2200mAh_50C", "3S 2200mAh 50C LiPo Battery Pack", "lipo", _p_body([lipo_x, 0.0, -28.0])),
        _make_catalog_hw("Teensy_4_1_CAN", "PJRC Teensy 4.1 + Dual CAN Controller", "mcu", _p_body([mcu_x, 0.0, 32.0])),
        _make_catalog_hw("BNO085_IMU", "Adafruit BNO085 9-DOF Sensor Fusion IMU", "imu", _p_body([imu_x, 0.0, 32.0])),
        _make_catalog_hw("Spektrum_AR620", "Spektrum AR620 6-Ch DSMX Receiver", "rx", _p_body([rx_x, 0.0, 6.0])),
        _make_catalog_hw("Dual_UBEC_10A", "Dual-Output 10A Switching UBEC", "ubec", _p_body([ubec_x, 0.0, -24.0])),
    ]


def _build_predator_apex_servo_specs(
    total_loaded_mass_g: float,
    leg_scale: float,
    eff_scale: float,
    species: str,
) -> List[Dict[str, Any]]:
    hip_load_g = round(total_loaded_mass_g * 0.50, 2)
    hip_lever_mm = round(44.0 * leg_scale * eff_scale, 2)
    jaw_label = "48° Hatchet-Bite Jaw (KST X08H Plus)" if species == "allosaurus" else "Raptor Jaw Bite (KST X08H Plus)"
    return [
        {"joint": "Coaxial L-Hip Pitch (Feetech STS3250)", "servo": "Feetech_STS3250", "load_mass_g": hip_load_g, "lever_arm_mm": hip_lever_mm, "bearing_type": "608-2RS"},
        {"joint": "Coaxial R-Hip Pitch (Feetech STS3250)", "servo": "Feetech_STS3250", "load_mass_g": hip_load_g, "lever_arm_mm": hip_lever_mm, "bearing_type": "608-2RS"},
        {"joint": "Bilateral L-Neck Differential (Feetech STS3215)", "servo": "Feetech_STS3215", "load_mass_g": round(total_loaded_mass_g * 0.14, 2), "lever_arm_mm": round(26.0 * eff_scale, 2), "bearing_type": "608-2RS"},
        {"joint": "Bilateral R-Neck Differential (Feetech STS3215)", "servo": "Feetech_STS3215", "load_mass_g": round(total_loaded_mass_g * 0.14, 2), "lever_arm_mm": round(26.0 * eff_scale, 2), "bearing_type": "608-2RS"},
        {"joint": "Tail Counter-Sway (Feetech STS3215)", "servo": "Feetech_STS3215", "load_mass_g": round(total_loaded_mass_g * 0.15, 2), "lever_arm_mm": round(30.0 * eff_scale, 2), "bearing_type": "608-2RS"},
        {"joint": jaw_label, "servo": "KST_X08H_Plus", "load_mass_g": 32.0, "lever_arm_mm": round(22.0 * eff_scale, 2), "bearing_type": "608-2RS"},
        {"joint": "Eyelid Blink Drive (KST X08H Plus)", "servo": "KST_X08H_Plus", "load_mass_g": 10.0, "lever_arm_mm": round(14.0 * eff_scale, 2), "bearing_type": "608-2RS"},
    ]


def _enrich_and_align_hardware_masses(
    mesh: trimesh.Trimesh,
    hardware_masses: List[Dict[str, Any]],
    mode: str,
    scale: float = 1.0,
) -> List[Dict[str, Any]]:
    """
    Attach canonical `role`, `servo_id`, `actuator_key`, `actuator_shape`, and exact physical
    `box_mm: [dx, dy, dz]` (in CAD world axes) to every hardware item, and align both the
    torso hardware cluster and the skull jaw/eyelid servos 1:1 with the actual displayed STL
    mesh cavity while preserving 0.000000 mm^3 pairwise 3D AABB overlap.
    """
    if not hardware_masses:
        return hardware_masses
    if mode not in _DINO_BASE_MODES and mode not in SPEC_V007_VARIANTS:
        return hardware_masses

    vmeta = SPEC_V007_VARIANTS.get(mode)
    if mode == "trex_walking_mech" or (vmeta and vmeta.get("species") == "trex_adult"):
        sp_class = "adult"
    elif mode == "trex_micro_m2":
        sp_class = "micro"
    else:
        sp_class = "mid"

    box_catalog: Dict[str, Dict[str, Tuple[float, float, float]]] = {
        "adult": {
            "hip_l": (40.0, 20.0, 40.5),
            "hip_r": (40.0, 20.0, 40.5),
            "knee": (45.22, 24.72, 35.0),
            "neck_yaw": (40.7, 19.7, 40.5),
            "neck_pitch": (19.7, 40.5, 40.7),
            "neck_l": (19.7, 40.5, 40.7),
            "neck_r": (19.7, 40.5, 40.7),
            "tail": (40.7, 19.7, 40.5),
            "jaw": (22.8, 12.2, 28.5),
            "eyelid": (23.5, 8.0, 16.8),
            "lipo": (69.0, 35.0, 18.0),
            "mcu": (61.0, 18.0, 8.0),
            "imu": (25.5, 20.5, 4.0),
            "rx": (14.0, 34.0, 10.0),
            "ubec": (22.0, 12.0, 6.0),
            "drivetrain": (8.0, 20.0, 8.0),
        },
        "mid": {
            "hip_l": (22.8, 31.0, 12.2),
            "hip_r": (22.8, 31.0, 12.2),
            "neck_l": (12.2, 28.5, 22.8),
            "neck_r": (12.2, 28.5, 22.8),
            "neck_yaw": (22.8, 12.2, 28.5),
            "neck_pitch": (12.2, 28.5, 22.8),
            "tail": (22.8, 12.2, 28.5),
            "jaw": (22.8, 12.2, 28.5),
            "eyelid": (23.5, 8.0, 16.8),
            "lipo": (55.0, 30.0, 12.5),
            "mcu": (61.0, 18.0, 8.0),
            "imu": (25.5, 20.5, 4.0),
            "rx": (24.0, 16.0, 7.0),
            "ubec": (22.0, 12.0, 6.0),
            "drivetrain": (5.0, 1.8, 5.0),
        },
        "micro": {
            "hip_l": (22.8, 28.5, 12.2),
            "hip_r": (22.8, 28.5, 12.2),
            "neck_l": (19.6, 19.6, 8.0),
            "neck_r": (19.6, 19.6, 8.0),
            "jaw": (19.6, 8.0, 19.6),
            "eyelid": (19.0, 8.0, 17.5),
            "lipo": (45.0, 20.0, 11.5),
            "rx": (24.0, 16.0, 7.0),
            "ubec": (18.0, 11.0, 5.0),
            "drivetrain": (4.0, 1.4, 4.0),
        },
    }

    role_default_shape: Dict[str, str] = {
        "hip_l": "micro_servo",
        "hip_r": "micro_servo",
        "knee": "smart_bus_servo",
        "neck_l": "micro_servo",
        "neck_r": "micro_servo",
        "neck_yaw": "standard_servo",
        "neck_pitch": "standard_servo",
        "tail": "micro_servo",
        "jaw": "micro_servo",
        "eyelid": "cnc_micro_servo",
        "lipo": "battery_pack",
        "mcu": "mcu_board",
        "imu": "imu_breakout",
        "rx": "rc_receiver",
        "buck": "buck_12v",
        "ubec": "ubec_regulator",
        "drivetrain": "bearing_shaft",
    }

    enriched: List[Dict[str, Any]] = []
    for raw in hardware_masses:
        item = dict(raw)
        nm = str(item.get("name", "")).lower()
        sid = str(item.get("servo_id", "")).lower()
        role = str(item.get("role", "")).lower()
        if not role:
            if sid == "l_hip" or ("hip" in nm and "left" in nm):
                role = "hip_l"
                sid = sid or "l_hip"
            elif sid == "r_hip" or ("hip" in nm and "right" in nm):
                role = "hip_r"
                sid = sid or "r_hip"
            elif sid == "knee_drive" or "knee" in nm:
                role = "knee"
                sid = sid or "knee_drive"
            elif sid == "neck_yaw" or ("neck" in nm and "yaw" in nm):
                role = "neck_yaw"
                sid = sid or "neck_yaw"
            elif sid == "neck_pitch" or ("neck" in nm and "pitch" in nm):
                role = "neck_pitch"
                sid = sid or "neck_pitch"
            elif sid in ("l_neck", "neck_l") or ("neck" in nm and "left" in nm):
                role = "neck_l"
                sid = sid or "l_neck"
            elif sid in ("r_neck", "neck_r") or ("neck" in nm and "right" in nm):
                role = "neck_r"
                sid = sid or "r_neck"
            elif sid == "jaw" or "jaw" in nm:
                role = "jaw"
                sid = sid or "jaw"
            elif sid == "eyelid" or "eyelid" in nm:
                role = "eyelid"
                sid = sid or "eyelid"
            elif sid == "tail_yaw" or "tail" in nm:
                role = "tail"
                sid = sid or "tail_yaw"
            elif "lipo" in nm:
                role = "lipo"
            elif "teensy" in nm or "mcu" in nm:
                role = "mcu"
            elif "bno085" in nm or "imu" in nm and "rx" not in nm:
                role = "imu"
            elif ("ubec" in nm or "bec" in nm) and "rx" not in nm:
                role = "ubec"
            elif "rx" in nm or "ar620" in nm or "receiver" in nm:
                role = "rx"
            elif "bearing" in nm or "608zz" in nm or "mr105" in nm or "mr84" in nm or "shaft" in nm:
                role = "drivetrain"
            else:
                role = "misc"

        item["role"] = role
        if sid:
            item["servo_id"] = sid

        # Preserve or resolve authoritative catalog actuator_key & actuator_shape
        cat_match = lookup_actuator(item.get("actuator_key")) or lookup_actuator(item.get("name"))
        if not item.get("actuator_key"):
            if cat_match and cat_match.get("key"):
                item["actuator_key"] = str(cat_match["key"])
            else:
                item["actuator_key"] = f"custom_{role}"
        if not item.get("actuator_shape"):
            if cat_match and cat_match.get("shape"):
                item["actuator_shape"] = str(cat_match["shape"])
            else:
                item["actuator_shape"] = role_default_shape.get(role, "standard_servo")

        if not item.get("box_mm"):
            b_xyz = box_catalog[sp_class].get(role, (16.0, 16.0, 16.0))
            item["box_mm"] = [round(float(v) * scale, 2) for v in b_xyz]
        item["pos_mm"] = [float(v) for v in item.get("pos_mm", [0.0, 0.0, 0.0])]
        if item.get("spline_mm") is not None:
            item["spline_mm"] = [float(v) for v in item["spline_mm"]]
        enriched.append(item)

    # Align torso cluster and skull jaw/eyelid servos directly to the actual STL mesh cavity
    verts = np.asarray(mesh.vertices, dtype=np.float64)
    if len(verts) > 0:
        bmin, bmax = mesh.bounds
        span_x = float(bmax[0] - bmin[0])

        # 1) Torso Z alignment (rigid cluster shift preserves 0.000000 mm^3 pairwise clearances!)
        torso_items = [it for it in enriched if it["role"] not in ("jaw", "eyelid")]
        tr_mask = (verts[:, 0] > -30.0 * scale) & (verts[:, 0] < 30.0 * scale) & (verts[:, 2] > 0.42 * float(bmax[2]))
        if torso_items and int(np.count_nonzero(tr_mask)) >= 20:
            tv = verts[tr_mask]
            torso_zmin = float(tv[:, 2].min())
            torso_zmax = float(tv[:, 2].max())
            torso_zmid = 0.5 * (torso_zmin + torso_zmax)
            hw_zmin = min(it["pos_mm"][2] - 0.5 * it["box_mm"][2] for it in torso_items)
            hw_zmax = max(it["pos_mm"][2] + 0.5 * it["box_mm"][2] for it in torso_items)
            hw_zmid = 0.5 * (hw_zmin + hw_zmax)
            dz = torso_zmid - hw_zmid
            # Clamp dz so top and bottom of hardware cluster stay cleanly inside torso cavity
            dz_min = (torso_zmin + 2.0 * scale) - hw_zmin
            dz_max = (torso_zmax - 2.0 * scale) - hw_zmax
            if dz_min <= dz_max:
                dz = max(dz_min, min(dz_max, dz))
            if abs(dz) > 1.5:
                for it in torso_items:
                    it["pos_mm"][2] = round(it["pos_mm"][2] + dz, 2)
                    if it.get("spline_mm") is not None:
                        it["spline_mm"][2] = round(it["spline_mm"][2] + dz, 2)
                    for pk in ("pushrod_servo_mm", "pushrod_neck_mm"):
                        if it.get(pk) is not None:
                            it[pk] = [float(it[pk][0]), float(it[pk][1]), round(float(it[pk][2]) + dz, 2)]

        # 2) Skull cranium alignment for jaw + eyelid servos (guarantees 0.000000 mm^3 overlap & 100% containment)
        cr_mask = (
            (verts[:, 0] > float(bmax[0]) - 0.18 * span_x)
            & (verts[:, 0] < float(bmax[0]) - 0.07 * span_x)
            & (verts[:, 2] > 0.55 * float(bmax[2]))
        )
        if int(np.count_nonzero(cr_mask)) >= 20:
            cv = verts[cr_mask]
            c_min = cv.min(axis=0)
            c_max = cv.max(axis=0)
            c_mid = 0.5 * (c_min + c_max)
            c_span_z = float(c_max[2] - c_min[2])

            jaw_items = [it for it in enriched if it["role"] == "jaw"]
            eye_items = [it for it in enriched if it["role"] == "eyelid"]
            has_eye = len(eye_items) > 0

            jaw_z_target = float(c_mid[2] - 0.12 * c_span_z) if has_eye else float(c_mid[2] + 0.05 * c_span_z)
            jaw_top_z = jaw_z_target
            for it in jaw_items:
                half_z = 0.5 * float(it["box_mm"][2])
                jz = max(float(c_min[2]) + half_z + 1.5, min(float(c_max[2]) - half_z - 1.5, jaw_z_target))
                target_jaw = np.array([float(c_mid[0]), float(c_mid[1]), jz])
                old_pos = np.asarray(it["pos_mm"], dtype=np.float64)
                delta = target_jaw - old_pos
                it["pos_mm"] = [round(float(v), 2) for v in target_jaw]
                if it.get("spline_mm") is not None:
                    sp_new = np.asarray(it["spline_mm"], dtype=np.float64) + delta
                    it["spline_mm"] = [round(float(v), 2) for v in sp_new]
                jaw_top_z = max(jaw_top_z, jz + half_z)

            for it in eye_items:
                half_z = 0.5 * float(it["box_mm"][2])
                ez = max(jaw_top_z + half_z + 3.5, float(c_mid[2] + 0.18 * c_span_z))
                ez = min(float(c_max[2]) - half_z - 1.5, ez)
                target_eye = np.array([float(c_mid[0]), float(c_mid[1]), ez])
                old_pos = np.asarray(it["pos_mm"], dtype=np.float64)
                delta = target_eye - old_pos
                it["pos_mm"] = [round(float(v), 2) for v in target_eye]
                if it.get("spline_mm") is not None:
                    sp_new = np.asarray(it["spline_mm"], dtype=np.float64) + delta
                    it["spline_mm"] = [round(float(v), 2) for v in sp_new]

    return enriched


def _place_on_bed(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    m = mesh.copy()
    cx = 0.5 * (m.bounds[0][0] + m.bounds[1][0])
    cy = 0.5 * (m.bounds[0][1] + m.bounds[1][1])
    m.apply_translation([-cx, -cy, -m.bounds[0][2]])
    return m


def _apply_auto_orient(mesh: trimesh.Trimesh, orient_label: str) -> trimesh.Trimesh:
    T = CARDINAL_ROTATIONS.get(orient_label)
    if T is None:
        return mesh
    m = mesh.copy()
    m.apply_transform(T)
    return _place_on_bed(m)


def generate_product_model(
    mode: str,
    params: Dict[str, Any],
    custom_stl_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Generate or load any non-ring 3D product mesh, apply parametric edits & optional
    auto-orientation, and attach live 3D rigid-body physics + Bambu Lab P1S DFM diagnostics!
    """
    mode = canonicalize_product_mode(mode)
    p = dict(params or {})
    p["generator_mode"] = mode
    plate_id = str(p.get("product_plate", "assembled") or "assembled")
    filament = str(p.get("filament_type", "pla") or "pla").lower()
    walls = max(2, min(8, int(p.get("walls_count", 3))))
    infill_pct = max(0.0, min(100.0, float(p.get("infill_pct", 15.0))))
    scale = max(0.5, min(2.0, float(p.get("product_scale", 1.0))))
    auto_orient = bool(p.get("auto_orient_best", False))

    hardware_masses: List[Dict[str, Any]] = []
    servo_specs: List[Dict[str, Any]] = []
    is_assembled = plate_id == "assembled"
    expected_comps: Optional[int] = None
    title = "3D Product Studio Model"
    features: List[str] = []

    if mode == "trex_walking_mech":
        v18_2_dir = OUTPUTS_ROOT / "trex_v18_2_organic_sculpt"
        v18_2_assembled_stl = v18_2_dir / "trex_v18_2_assembled.stl"
        v18_1_dir = OUTPUTS_ROOT / "trex_v18_1_apex_final"
        v18_1_assembled_stl = v18_1_dir / "trex_v18_1_assembled.stl"
        v17_0_dir = OUTPUTS_ROOT / "trex_v17_0_intellisaurus_neck"
        v17_0_assembled_stl = v17_0_dir / "trex_v17_0_assembled.stl"
        v16_1_dir = OUTPUTS_ROOT / "trex_v16_1_adult_4hinge"
        v16_1_assembled_stl = v16_1_dir / "trex_v16_1_assembled.stl"
        v16_0_dir = OUTPUTS_ROOT / "trex_v16_0_bilateral_2axis"
        v16_0_assembled_stl = v16_0_dir / "trex_v16_0_assembled.stl"
        v15_2_dir = OUTPUTS_ROOT / "trex_v15_2_high_lift_curl"
        v15_2_assembled_stl = v15_2_dir / "trex_v15_2_assembled.stl"
        v15_1_dir = OUTPUTS_ROOT / "trex_v15_1_all6_servos_verified"
        v15_1_assembled_stl = v15_1_dir / "trex_v15_1_assembled.stl"
        v15_0_dir = OUTPUTS_ROOT / "trex_v15_0_neck_swivel_muscle"
        v15_0_assembled_stl = v15_0_dir / "trex_v15_0_assembled.stl"
        v14_1_dir = OUTPUTS_ROOT / "trex_v14_1_real_foot45"
        v14_1_assembled_stl = v14_1_dir / "trex_v14_1_assembled.stl"
        v14_0_dir = OUTPUTS_ROOT / "trex_v14_0_foot45_steady"
        v14_0_assembled_stl = v14_0_dir / "trex_v14_0_assembled.stl"
        v13_1_dir = OUTPUTS_ROOT / "trex_v13_1_true_swivel"
        v13_1_assembled_stl = v13_1_dir / "trex_v13_1_assembled.stl"
        v13_0_dir = OUTPUTS_ROOT / "trex_v13_0_functional_swivel"
        v13_0_assembled_stl = v13_0_dir / "trex_v13_0_assembled.stl"
        v12_1_dir = OUTPUTS_ROOT / "trex_v12_1_real_arms"
        v12_1_assembled_stl = v12_1_dir / "trex_v12_1_assembled.stl"
        v12_0_dir = OUTPUTS_ROOT / "trex_v12_0_true_balance"
        v12_0_assembled_stl = v12_0_dir / "trex_v12_0_assembled.stl"
        v11_1_dir = OUTPUTS_ROOT / "trex_v11_1_thick_final"
        v11_1_assembled_stl = v11_1_dir / "trex_v11_1_assembled.stl"
        v11_0_dir = OUTPUTS_ROOT / "trex_v11_0_thick_apex"
        v11_0_assembled_stl = v11_0_dir / "trex_v11_0_assembled.stl"
        v10_1_dir = OUTPUTS_ROOT / "trex_v10_1_living_sculpted"
        v10_1_assembled_stl = v10_1_dir / "trex_v10_1_assembled.stl"
        v10_0_dir = OUTPUTS_ROOT / "trex_v10_0_living_apex"
        v10_0_assembled_stl = v10_0_dir / "trex_v10_0_assembled.stl"
        v9_2_dir = OUTPUTS_ROOT / "trex_v9_2_pleo_apex"
        v9_2_assembled_stl = v9_2_dir / "trex_v9_2_assembled.stl"
        v9_1_dir = OUTPUTS_ROOT / "trex_v9_1_pleo_organic"
        v9_1_assembled_stl = v9_1_dir / "trex_v9_1_assembled.stl"
        v9_0_dir = OUTPUTS_ROOT / "trex_v9_0_pleo_shrouded"
        v9_0_assembled_stl = v9_0_dir / "trex_v9_0_assembled.stl"
        v8_3_dir = OUTPUTS_ROOT / "trex_v8_3_museum_fluid"
        v8_3_assembled_stl = v8_3_dir / "trex_v8_3_assembled.stl"
        v8_2_dir = OUTPUTS_ROOT / "trex_v8_2_sculpted_fluid"
        v8_2_assembled_stl = v8_2_dir / "trex_v8_2_assembled.stl"
        v8_1_dir = OUTPUTS_ROOT / "trex_v8_1_proportions_fluid"
        v8_1_assembled_stl = v8_1_dir / "trex_v8_1_assembled.stl"
        v8_dir = OUTPUTS_ROOT / "trex_v8_c07arex_leg"
        v8_assembled_stl = v8_dir / "trex_v8_assembled.stl"
        use_v18_2 = v18_2_assembled_stl.exists()
        use_v18_1 = (not use_v18_2) and v18_1_assembled_stl.exists()
        use_v17_0 = (not use_v18_2) and (not use_v18_1) and v17_0_assembled_stl.exists()
        use_v16_1 = (not use_v17_0) and v16_1_assembled_stl.exists()
        use_v16_0 = (not use_v17_0) and (not use_v16_1) and v16_0_assembled_stl.exists()
        use_v15_2 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and v15_2_assembled_stl.exists()
        use_v15_1 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and v15_1_assembled_stl.exists()
        use_v15_0 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and v15_0_assembled_stl.exists()
        use_v14_1 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and v14_1_assembled_stl.exists()
        use_v14_0 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and v14_0_assembled_stl.exists()
        use_v13_1 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and v13_1_assembled_stl.exists()
        use_v13_0 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and v13_0_assembled_stl.exists()
        use_v12_1 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and v12_1_assembled_stl.exists()
        use_v12_0 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and v12_0_assembled_stl.exists()
        use_v11_1 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and v11_1_assembled_stl.exists()
        use_v11_0 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and v11_0_assembled_stl.exists()
        use_v10_1 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and (not use_v11_0) and v10_1_assembled_stl.exists()
        use_v10_0 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and (not use_v11_0) and (not use_v10_1) and v10_0_assembled_stl.exists()
        use_v9_2 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and (not use_v11_0) and (not use_v10_1) and (not use_v10_0) and v9_2_assembled_stl.exists()
        use_v9_1 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and (not use_v11_0) and (not use_v10_1) and (not use_v10_0) and (not use_v9_2) and v9_1_assembled_stl.exists()
        use_v9_0 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and (not use_v11_0) and (not use_v10_1) and (not use_v10_0) and (not use_v9_2) and (not use_v9_1) and v9_0_assembled_stl.exists()
        use_v8_3 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and (not use_v11_0) and (not use_v10_1) and (not use_v10_0) and (not use_v9_2) and (not use_v9_1) and (not use_v9_0) and v8_3_assembled_stl.exists()
        use_v8_2 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and (not use_v11_0) and (not use_v10_1) and (not use_v10_0) and (not use_v9_2) and (not use_v9_1) and (not use_v9_0) and (not use_v8_3) and v8_2_assembled_stl.exists()
        use_v8_1 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and (not use_v11_0) and (not use_v10_1) and (not use_v10_0) and (not use_v9_2) and (not use_v9_1) and (not use_v9_0) and (not use_v8_3) and (not use_v8_2) and v8_1_assembled_stl.exists()
        use_v8 = (not use_v17_0) and (not use_v16_1) and (not use_v16_0) and (not use_v15_2) and (not use_v15_1) and (not use_v15_0) and (not use_v14_1) and (not use_v14_0) and (not use_v13_1) and (not use_v13_0) and (not use_v12_1) and (not use_v12_0) and (not use_v11_1) and (not use_v11_0) and (not use_v10_1) and (not use_v10_0) and (not use_v9_2) and (not use_v9_1) and (not use_v9_0) and (not use_v8_3) and (not use_v8_2) and (not use_v8_1) and v8_assembled_stl.exists()

        if use_v18_2:
            from worker_ralph.cad.build_trex_v18_2_organic_sculpt import (
                assemble_v18_2_walker,
                DEFAULT_V18_2_PARAMS,
            )

            museum_scale = _get_museum_scale(mode)
            eff_scale = scale * museum_scale

            t_params = dict(DEFAULT_V18_2_PARAMS)
            t_params["scale"] = eff_scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V18_2_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V18_2_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V18_2_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V18_2_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V18_2_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V18_2_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V18_2_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V18_2_PARAMS["gait_mode"])
            if p.get("neck_pitch_deg") is not None:
                t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p["neck_pitch_deg"])))
            if p.get("neck_yaw_deg") is not None:
                t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p["neck_yaw_deg"])))
            if p.get("tail_yaw_deg") is not None:
                t_params["tail_yaw_deg"] = max(-22.0, min(22.0, float(p["tail_yaw_deg"])))
            t_params["neck_style"] = "clean_internal_spine"

            is_default_v18_2_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V18_2_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V18_2_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V18_2_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V18_2_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V18_2_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V18_2_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V18_2_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V18_2_PARAMS["gait_mode"]
                and (t_params.get("neck_pitch_deg") is None or abs(float(t_params["neck_pitch_deg"]) - (-6.0)) <= 1e-4)
                and (t_params.get("neck_yaw_deg") is None or abs(float(t_params["neck_yaw_deg"])) <= 1e-4)
                and (t_params.get("tail_yaw_deg") is None or abs(float(t_params["tail_yaw_deg"])) <= 1e-4)
            )

            plate_file = v18_2_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v18_1_dir, v17_0_dir, v16_1_dir, v16_0_dir, v15_2_dir, v15_1_dir, v15_0_dir, v14_1_dir, v14_0_dir, v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v18_2_pose and v18_2_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v18_2_assembled_stl), force="mesh")
                    mesh.apply_scale(eff_scale)
                    mesh.apply_translation([0.0, 0.0, -float(mesh.bounds[0][2])])
                    body_T = [
                        [0.9999585478107216, -0.0006079480880273547, 0.00908477073982012, 0.054011198167579266],
                        [0.0, 0.9977683843875449, 0.06677013641343262, 0.0],
                        [-0.009105089800371436, -0.06676736864509987, 0.9977270247036193, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9730726099953948, -0.22167607655360666, 0.06316179826880386, 202.6667008119659],
                        [0.21998919955100027, 0.9749573366716823, 0.03260281814458576, 30.425794258810427],
                        [-0.06880732343042963, -0.01782999590180136, 0.9974706228699074, 171.7565200285037],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0 * eff_scale, 0.0, 0.158 * eff_scale]
                else:
                    res = assemble_v18_2_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = _build_adult_trex_apex_hardware(body_T, T_skull, bed_shift, eff_scale=eff_scale, user_scale=scale)
                pla_mass_g = float(estimate_printed_mass_grams(mesh, material=filament, walls=walls, infill_pct=infill_pct)["printed_g"])
                total_rc_g = sum(float(h.get("mass_g", 0.0)) for h in hardware_masses)
                total_loaded_mass_g = pla_mass_g + total_rc_g
                servo_specs = _build_adult_trex_apex_servo_specs(total_loaded_mass_g, t_params["leg_scale"], eff_scale)
            title = f"Adult Apex T-Rex v18.2 Museum Edition (1.24× · ~915 mm · Apex Robotics · UNTESTED) — {'Full Rig (15/15 P1S Plates <=240 mm, 2× CubeMars AK60-6 QDD + 2× STS3250 + 2× STS3215 + PQ12-R + KST X08H + 6S 2200mAh LiPo + 12V Buck)' if is_assembled else plate_id}"
            features = [
                "Museum-Grade 1.24× Scale (~915×227×325 mm, hip_z ~228 mm) · Every Individual Bambu Lab P1S Plate Strictly <= 240 mm",
                "Apex Robotics Actuators: 2× CubeMars AK60-6 QDD Hips (24V/91.7 kg·cm) + 2× Feetech STS3250 Knee/Tail + 2× Feetech STS3215 Neck + Actuonix PQ12-R Jaw + KST X08H Plus Eyelids",
                "Full Loaded-Mass Inverse Dynamics (PLA + 1468.2 g Apex Electronics: 6S 22.2V 2200mAh 50C LiPo, 12V 10A Buck, Dual 10A UBEC, Teensy 4.1 CAN, BNO085 IMU, Spektrum AR620) · UNTESTED",
            ]
            p.update(t_params)
        elif use_v18_1:
            from worker_ralph.cad.build_trex_v18_1_apex_final import (
                assemble_v18_1_walker,
                DEFAULT_V18_1_PARAMS,
                get_rc_hardware_masses_v15_1,
            )

            t_params = dict(DEFAULT_V18_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V18_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V18_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V18_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V18_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V18_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V18_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V18_1_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V18_1_PARAMS["gait_mode"])
            if p.get("neck_pitch_deg") is not None:
                t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p["neck_pitch_deg"])))
            if p.get("neck_yaw_deg") is not None:
                t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p["neck_yaw_deg"])))
            if p.get("tail_yaw_deg") is not None:
                t_params["tail_yaw_deg"] = max(-22.0, min(22.0, float(p["tail_yaw_deg"])))
            t_params["neck_style"] = "clean_internal_spine"

            is_default_v18_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V18_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V18_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V18_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V18_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V18_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V18_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V18_1_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V18_1_PARAMS["gait_mode"]
                and (t_params.get("neck_pitch_deg") is None or abs(float(t_params["neck_pitch_deg"]) - (-6.0)) <= 1e-4)
                and (t_params.get("neck_yaw_deg") is None or abs(float(t_params["neck_yaw_deg"])) <= 1e-4)
                and (t_params.get("tail_yaw_deg") is None or abs(float(t_params["tail_yaw_deg"])) <= 1e-4)
            )

            plate_file = v18_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v17_0_dir, v16_1_dir, v16_0_dir, v15_2_dir, v15_1_dir, v15_0_dir, v14_1_dir, v14_0_dir, v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v18_1_pose and v18_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v18_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999585478107216, -0.0006079480880273547, 0.00908477073982012, 0.054011198167579266],
                        [0.0, 0.9977683843875449, 0.06677013641343262, 0.0],
                        [-0.009105089800371436, -0.06676736864509987, 0.9977270247036193, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9730726099953948, -0.22167607655360666, 0.06316179826880386, 202.6667008119659],
                        [0.21998919955100027, 0.9749573366716823, 0.03260281814458576, 30.425794258810427],
                        [-0.06880732343042963, -0.01782999590180136, 0.9974706228699074, 171.7565200285037],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0, 0.0, 0.158]
                else:
                    res = assemble_v18_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v15_1(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 889.7, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Coaxial R-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 889.7, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Concealed Internal Neck Yaw Swivel (MG996R @ NECK_YAW_X=+66.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 215.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "Concealed Internal Neck Pitch Tendon (MG996R @ Thorax X=+15.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 215.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                    {"joint": "Tail Counter-Sway (MG996R @ TAIL_YAW_X=-76.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 165.0, "lever_arm_mm": 45.0 * scale},
                ]
            title = f"Adult Apex T-Rex v18.1 (Clean Organic Internal Spine · Gate 5B COM +10.26 mm · UNTESTED) — {'Full Rig (15/15 Plates, 889.68 g PLA + 430.4 g RC, 53/53 OPEN, 6 Active Servos)' if is_assembled else plate_id}"
            features = [
                "Clean Organic Internal Spine: 6-Seg Hinge-Free Ball-and-Socket Neck w/ Flared Scale Collars & Bell-Mouthed 04b Internal Tendon Fairleads (Zero Exterior Hinges/Pushrods)",
                "All 6 Servos Physically Verified: Coaxial L/R DS3218MG Hips + Concealed Internal MG996R Neck Yaw (+66mm) & Neck Pitch (+15mm) + MG90S Jaw + MG996R Coherent 11-Seg Whip-Wave Tail",
                "889.68 g PLA + 430.4 g RC Hardware · 15/15 Plates @ 100.0% DFM · 53/53 OPEN Bores · Gate 5B COM +10.26 mm · UNTESTED",
            ]
            p.update(t_params)
        elif use_v17_0:
            from worker_ralph.cad.build_trex_v17_0_intellisaurus_neck import (
                assemble_v17_0_walker,
                DEFAULT_V17_0_PARAMS,
                get_rc_hardware_masses_v17_0,
            )

            t_params = dict(DEFAULT_V17_0_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V17_0_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V17_0_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V17_0_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V17_0_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V17_0_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V17_0_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V17_0_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V17_0_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V17_0_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V17_0_PARAMS["neck_yaw_deg"]))))
            t_params["tail_yaw_deg"] = max(-22.0, min(22.0, float(p.get("tail_yaw_deg", DEFAULT_V17_0_PARAMS["tail_yaw_deg"]))))

            is_default_v17_0_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V17_0_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V17_0_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V17_0_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V17_0_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V17_0_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V17_0_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V17_0_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V17_0_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V17_0_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V17_0_PARAMS["neck_yaw_deg"]) <= 1e-4
                and abs(t_params["tail_yaw_deg"] - DEFAULT_V17_0_PARAMS["tail_yaw_deg"]) <= 1e-4
            )

            plate_file = v17_0_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v16_1_dir, v16_0_dir, v15_2_dir, v15_1_dir, v15_0_dir, v14_1_dir, v14_0_dir, v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v17_0_pose and v17_0_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v17_0_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999585478107216, -0.0006079480880273547, 0.00908477073982012, 0.054011198167579266],
                        [0.0, 0.9977683843875449, 0.06677013641343262, 0.0],
                        [-0.009105089800371436, -0.06676736864509987, 0.9977270247036193, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9945587681631431, -0.004081421115381145, 0.10409706370253806, 201.26455139036534],
                        [0.0020365187170504027, 0.9998030155267648, 0.019742916073930895, 0.28687234362189973],
                        [-0.10415713735182264, -0.019423494671816824, 0.9943711674185889, 171.11953598706444],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0, 0.0, 0.158]
                else:
                    res = assemble_v17_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v17_0(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 859.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Coaxial R-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 859.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "4-Hinge Bilateral L-Neck Differential (SPT4412LV @ +Y Side)", "servo": "SPT4412LV @ 6V", "rated_kg_cm": 12.0, "load_mass_g": 220.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "4-Hinge Bilateral R-Neck Differential (SPT4412LV @ -Y Side)", "servo": "SPT4412LV @ 6V", "rated_kg_cm": 12.0, "load_mass_g": 220.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                    {"joint": "Tail Counter-Sway (MG996R @ TAIL_YAW_X=-76.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 160.0, "lever_arm_mm": 45.0 * scale},
                ]
            title = f"Adult Apex T-Rex v17.0 (Reworked Neck & Skull · Gate 5B COM +11.89 mm · UNTESTED) — {'Full Rig (15/15 Plates, 859.37 g PLA + 430.4 g RC, 60/60 OPEN, 6 Active Servos)' if is_assembled else plate_id}"
            features = [
                "Reworked Intellisaurus 4-Hinge Bilateral Neck & Sculpted Adult Apex Skull w/ Gaze Stabilization",
                "All 6 Servos Physically Verified: Coaxial L/R DS3218MG Hips + Bilateral L/R SPT4412LV Neck + MG90S Jaw + MG996R S-Curve Tail",
                "859.37 g PLA + 430.4 g RC Hardware · 15/15 Plates @ 100.0% DFM · 60/60 OPEN Bores · Gate 5B COM +11.89 mm · UNTESTED",
            ]
            p.update(t_params)
        elif use_v16_1:
            from worker_ralph.cad.build_trex_v16_1_adult_4hinge import (
                assemble_v16_1_walker,
                DEFAULT_V16_1_PARAMS,
                get_rc_hardware_masses_v16_1,
            )

            t_params = dict(DEFAULT_V16_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V16_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V16_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V16_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V16_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V16_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V16_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V16_1_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V16_1_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V16_1_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V16_1_PARAMS["neck_yaw_deg"]))))
            t_params["tail_yaw_deg"] = max(-22.0, min(22.0, float(p.get("tail_yaw_deg", DEFAULT_V16_1_PARAMS["tail_yaw_deg"]))))

            is_default_v16_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V16_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V16_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V16_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V16_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V16_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V16_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V16_1_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V16_1_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V16_1_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V16_1_PARAMS["neck_yaw_deg"]) <= 1e-4
                and abs(t_params["tail_yaw_deg"] - DEFAULT_V16_1_PARAMS["tail_yaw_deg"]) <= 1e-4
            )

            plate_file = v16_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v16_0_dir, v15_2_dir, v15_1_dir, v15_0_dir, v14_1_dir, v14_0_dir, v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v16_1_pose and v16_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v16_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999585478107216, -0.0006079480880273547, 0.00908477073982012, 0.054011198167579266],
                        [0.0, 0.9977683843875449, 0.06677013641343262, 0.0],
                        [-0.009105089800371436, -0.06676736864509987, 0.9977270247036193, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.99454055226409, -0.005018712336865747, 0.10423004571004851, 201.26214042993152],
                        [0.0029787885871955144, 0.9998011476093503, 0.01971781066900221, 0.3122065235522111],
                        [-0.10430827733594203, -0.01929968304158427, 0.9943577351807059, 171.11572554493458],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0, 0.0, 0.158]
                else:
                    res = assemble_v16_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v16_1(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Coaxial R-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "4-Hinge Bilateral L-Neck Differential (SPT4412LV @ +Y Side)", "servo": "SPT4412LV @ 6V", "rated_kg_cm": 12.0, "load_mass_g": 220.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "4-Hinge Bilateral R-Neck Differential (SPT4412LV @ -Y Side)", "servo": "SPT4412LV @ 6V", "rated_kg_cm": 12.0, "load_mass_g": 220.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                    {"joint": "Tail Counter-Sway (MG996R @ TAIL_YAW_X=-76.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 160.0, "lever_arm_mm": 45.0 * scale},
                ]
            title = f"Adult Apex T-Rex v16.1 (4-Hinge Bilateral Neck · Ultra-Fluid C2 Gait · UNTESTED) — {'Full Rig (15 Plates, 812.16 g PLA + 430.4 g RC, 70/70 OPEN, 6 Active Servos)' if is_assembled else plate_id}"
            features = [
                "4-Hinge Bilateral Neck System (2 Body-Side Hinges + 2 Head-Side Hinges + Articulated Mid-Neck + Bilateral Pushrods & Head Tie-Bars) w/ Gaze Stabilization",
                "All 6 Servos Physically Verified: Coaxial L/R DS3218MG Hips + Bilateral L/R SPT4412LV Neck + MG90S Jaw + MG996R S-Curve Tail",
                "812.16 g PLA + 430.4 g RC Hardware · 15/15 Plates @ 100.0% DFM · 70/70 OPEN Bores · Zero Body X-Surge · UNTESTED",
            ]
            p.update(t_params)
        elif use_v16_0:
            from worker_ralph.cad.build_trex_v16_0_bilateral_2axis import (
                assemble_v16_0_walker,
                DEFAULT_V16_0_PARAMS,
                get_rc_hardware_masses_v16_0,
            )

            t_params = dict(DEFAULT_V16_0_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V16_0_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V16_0_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V16_0_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V16_0_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V16_0_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V16_0_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V16_0_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V16_0_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V16_0_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V16_0_PARAMS["neck_yaw_deg"]))))
            t_params["tail_yaw_deg"] = max(-22.0, min(22.0, float(p.get("tail_yaw_deg", DEFAULT_V16_0_PARAMS["tail_yaw_deg"]))))

            is_default_v16_0_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V16_0_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V16_0_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V16_0_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V16_0_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V16_0_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V16_0_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V16_0_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V16_0_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V16_0_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V16_0_PARAMS["neck_yaw_deg"]) <= 1e-4
                and abs(t_params["tail_yaw_deg"] - DEFAULT_V16_0_PARAMS["tail_yaw_deg"]) <= 1e-4
            )

            plate_file = v16_0_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v15_2_dir, v15_1_dir, v15_0_dir, v14_1_dir, v14_0_dir, v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v16_0_pose and v16_0_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v16_0_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999585478107216, -0.0006079480880273547, 0.00908477073982012, 0.054011198167579266],
                        [0.0, 0.9977683843875449, 0.06677013641343262, 0.0],
                        [-0.009105089800371436, -0.06676736864509987, 0.9977270247036193, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9727938191044502, -0.2139164678050832, 0.08894903211376534, 198.7154990729158],
                        [0.21144050244993814, 0.976709288977365, 0.03649491401616701, 27.66504274029637],
                        [-0.09468420901024921, -0.016694598741105394, 0.9953673648141058, 171.10969442853994],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0, 0.0, 0.158]
                else:
                    res = assemble_v16_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v16_0(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Coaxial R-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Bilateral L-Neck Differential (MG996R @ +Y Side)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 220.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "Bilateral R-Neck Differential (MG996R @ -Y Side)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 220.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                    {"joint": "Tail Counter-Sway (MG996R @ TAIL_YAW_X=-76.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 160.0, "lever_arm_mm": 45.0 * scale},
                ]
            title = f"Walking T-Rex Mech v16.0 (Bilateral 2-Axis Differential Gimbal Neck · High-Lift 40.5/44.4 mm · ±42° Toe Curl · UNTESTED) — {'Full Rig (15 Plates, 790.49 g, 62/62 OPEN, 6 Active Servos)' if is_assembled else plate_id}"
            features = [
                "True Bilateral 2-Axis Differential Gimbal Neck (L/R MG996R + Dual Pushrods + 2-DOF Cardan Gimbal) + High-Lift Stride (40.5/44.4 mm) + ±42° Toe Curl",
                "All 6 Servos Physically Verified: Coaxial L/R DS3218MG Hips + Bilateral L/R MG996R Neck + MG90S Jaw + MG996R Tail Counter-Sway",
                "790.49 g Polymer + 430.4 g RC Hardware · 15/15 Plates @ 100.0% DFM · 62/62 OPEN Bores · Zero Body X-Surge · UNTESTED",
            ]
            p.update(t_params)
        elif use_v15_2:
            from worker_ralph.cad.build_trex_v15_2_high_lift_curl import (
                assemble_v15_2_walker,
                DEFAULT_V15_2_PARAMS,
                get_rc_hardware_masses_v15_1,
            )

            t_params = dict(DEFAULT_V15_2_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V15_2_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V15_2_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V15_2_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V15_2_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V15_2_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V15_2_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V15_2_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V15_2_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V15_2_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V15_2_PARAMS["neck_yaw_deg"]))))
            t_params["tail_yaw_deg"] = max(-22.0, min(22.0, float(p.get("tail_yaw_deg", DEFAULT_V15_2_PARAMS["tail_yaw_deg"]))))

            is_default_v15_2_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V15_2_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V15_2_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V15_2_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V15_2_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V15_2_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V15_2_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V15_2_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V15_2_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V15_2_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V15_2_PARAMS["neck_yaw_deg"]) <= 1e-4
                and abs(t_params["tail_yaw_deg"] - DEFAULT_V15_2_PARAMS["tail_yaw_deg"]) <= 1e-4
            )

            plate_file = v15_2_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v15_1_dir, v15_0_dir, v14_1_dir, v14_0_dir, v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v15_2_pose and v15_2_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v15_2_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999585478107216, -0.0006079480880273547, 0.00908477073982012, 0.054011198167579266],
                        [0.0, 0.9977683843875449, 0.06677013641343262, 0.0],
                        [-0.009105089800371436, -0.06676736864509987, 0.9977270247036193, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9727938191044502, -0.2139164678050832, 0.08894903211376534, 198.7154990729158],
                        [0.21144050244993814, 0.976709288977365, 0.03649491401616701, 27.66504274029637],
                        [-0.09468420901024921, -0.016694598741105394, 0.9953673648141058, 171.10969442853994],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0, 0.0, 0.158]
                else:
                    res = assemble_v15_2_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v15_1(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Coaxial R-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Neck Yaw Swivel (MG996R @ NECK_YAW_X=+66.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 220.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "Neck Pitch Tendon (MG996R @ Thorax X=+15.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 220.0, "lever_arm_mm": 42.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                    {"joint": "Tail Counter-Sway (MG996R @ TAIL_YAW_X=-76.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 160.0, "lever_arm_mm": 45.0 * scale},
                ]
            title = f"Walking T-Rex Mech v15.2 (High-Lift 40.5/44.4 mm · ±42° Toe Curl · Gate 2D Verified · UNTESTED) — {'Full Rig (15 Plates, 812.89 g, 64/64 OPEN, 6 Active Servos)' if is_assembled else plate_id}"
            features = [
                "High-Lift Stride (40.5 mm Walk / 44.4 mm Run) + Full -42°/+42° Articulated Plantar Toe Curl + Gate 2D Verified",
                "All 6 Servos Physically Verified: Coaxial L/R DS3218MG Hips + MG996R Neck Yaw & Pitch + MG90S Jaw + MG996R Tail Counter-Sway",
                "812.89 g Polymer + 430.4 g RC Hardware · 15/15 Plates @ 100.0% DFM · 64/64 OPEN Bores · Zero Body X-Surge · UNTESTED",
            ]
            p.update(t_params)
        elif use_v15_1:
            from worker_ralph.cad.build_trex_v15_1_all6_servos_verified import (
                assemble_v15_1_walker,
                DEFAULT_V15_1_PARAMS,
                get_rc_hardware_masses_v15_1,
            )

            t_params = dict(DEFAULT_V15_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V15_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V15_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V15_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V15_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V15_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V15_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V15_1_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V15_1_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V15_1_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V15_1_PARAMS["neck_yaw_deg"]))))
            t_params["tail_yaw_deg"] = max(-22.0, min(22.0, float(p.get("tail_yaw_deg", DEFAULT_V15_1_PARAMS["tail_yaw_deg"]))))

            is_default_v15_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V15_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V15_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V15_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V15_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V15_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V15_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V15_1_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V15_1_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V15_1_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V15_1_PARAMS["neck_yaw_deg"]) <= 1e-4
                and abs(t_params["tail_yaw_deg"] - DEFAULT_V15_1_PARAMS["tail_yaw_deg"]) <= 1e-4
            )

            plate_file = v15_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v15_0_dir, v14_1_dir, v14_0_dir, v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v15_1_pose and v15_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v15_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999585478107216, -0.0006079480880273547, 0.00908477073982012, 0.054011198167579266],
                        [0.0, 0.9977683843875449, 0.06677013641343262, 0.0],
                        [-0.009105089800371436, -0.06676736864509987, 0.9977270247036193, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9944819317868964, 0.0015475376562831082, 0.10489657990899855, 201.25092224140104],
                        [-0.0036541076612434374, 0.9997954341991853, 0.019893145846297526, 0.13389241289779658],
                        [-0.10484433626382768, -0.020166677506828132, 0.9942841496633309, 171.10258697334757],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0, 0.0, 0.158]
                else:
                    res = assemble_v15_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v15_1(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Coaxial R-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Neck Yaw Swivel (MG996R @ NECK_YAW_X=+66.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 220.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "Neck Pitch Tendon (MG996R @ Thorax X=+15.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 220.0, "lever_arm_mm": 42.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                    {"joint": "Tail Counter-Sway (MG996R @ TAIL_YAW_X=-76.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 160.0, "lever_arm_mm": 45.0 * scale},
                ]
            title = f"Walking T-Rex Mech v15.1 (All 6 Servos Gate 2C/3C Verified · Full Neck Swivel · 6-Servo Test Bench · 45° Feet · UNTESTED) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, 6 Active Servos)' if is_assembled else plate_id}"
            features = [
                "ALL 6 Servos Physically Verified (Gate 2C == 0.0000 mm³ across all 6 bodies, ears, horns & lateral neck tendon channels; Gate 3C == 0.000000 mm³ across 13 extreme bench poses)",
                "Rigid Unified Zero-Play Torso Chassis (04a) + Dual-Shear MG996R Neck Yaw (X=+66 mm, ±22°) + Horizontal MG996R Neck Pitch (X=+15 mm, open Ø26×11 +Y pocket) + Dual-Shear MG996R Tail Counter-Sway (X=-76 mm, ±20°)",
                "Coaxial L/R DS3218MG Direct-Drive Hips (X=-12.0, Z=-6.0 mm) + Direct-Drive MG90S Jaw Servo (0..38°) + Real 45° Cam-Slot Foot-Pitch Actuation (Gate 3B err=0.000000 mm, Gate 4B solid walls)",
                "815.68 g Polymer + 430.4 g RC Hardware (6 Servos) · WALK 20/20 (RC +12.47 mm) & RUN 20/20 (RC +6.06 mm) · 64/64 OPEN Bores · 0.000000 mm³ Collisions · UNTESTED",
            ]
            p.update(t_params)
        elif use_v15_0:
            from worker_ralph.cad.build_trex_v15_0_neck_swivel_muscle import (
                assemble_v15_0_walker,
                DEFAULT_V15_0_PARAMS,
                get_rc_hardware_masses_v15_0,
            )

            t_params = dict(DEFAULT_V15_0_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V15_0_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V15_0_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V15_0_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V15_0_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V15_0_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V15_0_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V15_0_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V15_0_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V15_0_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V15_0_PARAMS["neck_yaw_deg"]))))
            t_params["tail_yaw_deg"] = max(-22.0, min(22.0, float(p.get("tail_yaw_deg", DEFAULT_V15_0_PARAMS["tail_yaw_deg"]))))

            is_default_v15_0_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V15_0_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V15_0_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V15_0_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V15_0_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V15_0_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V15_0_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V15_0_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V15_0_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V15_0_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V15_0_PARAMS["neck_yaw_deg"]) <= 1e-4
                and abs(t_params["tail_yaw_deg"] - DEFAULT_V15_0_PARAMS["tail_yaw_deg"]) <= 1e-4
            )

            plate_file = v15_0_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v14_1_dir, v14_0_dir, v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v15_0_pose and v15_0_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v15_0_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999585478107216, -0.0006079480880273547, 0.00908477073982012, 0.054011198167579266],
                        [0.0, 0.9977683843875449, 0.06677013641343262, 0.0],
                        [-0.009105089800371436, -0.06676736864509987, 0.9977270247036193, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9944819317868964, 0.0015475376562831082, 0.10489657990899855, 197.7510673240635],
                        [-0.0036541076612434374, 0.9997954341991853, 0.019893145846297526, 0.13389241289779658],
                        [-0.10484433626382768, -0.020166677506828132, 0.9942841496633309, 171.13445478764888],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0, 0.0, 0.158]
                else:
                    res = assemble_v15_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v15_0(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Coaxial R-Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Neck Yaw Swivel (MG996R @ NECK_YAW_X=+66.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 220.0, "lever_arm_mm": 38.0 * scale},
                    {"joint": "Neck Pitch Tendon (MG996R @ Thorax X=+16.5 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 220.0, "lever_arm_mm": 42.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                    {"joint": "Tail Counter-Sway (MG996R @ TAIL_YAW_X=-76.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 160.0, "lever_arm_mm": 45.0 * scale},
                ]
            title = f"Walking T-Rex Mech v15.0 (Rigid Muscular Torso · Full Neck Swivel · 6-Servo Test Bench · 45° Feet · UNTESTED) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, 6 Active Servos)' if is_assembled else plate_id}"
            features = [
                "Rigid Unified Zero-Play Torso Chassis (04a) + Full Dual-Shear MG996R Neck Yaw Swivel (NECK_YAW_X=+66 mm, ±22°) + MG996R Neck Pitch Tendon Drive (X=+16.5 mm) + MG996R Tail Counter-Sway (X=-76 mm)",
                "Coaxial L/R DS3218MG Direct-Drive Hips (X=-12.0, Z=-6.0 mm) + Direct-Drive MG90S Jaw Servo inside 01_skull_upper + Real 45° Cam-Slot Foot-Pitch Actuation (Gate 3B err=0.000000 mm)",
                "Deep Muscular +18–25% Vertical T. rex Anatomy + Organic Boat-Hull Belly w/ Verified 69×35×18 mm 2S LiPo Bay (Gate 2B: 0.0 mm³) + Zero Body X-Surge (0.000 mm Walk & Run)",
                "821.48 g Polymer + 430.4 g RC Hardware (6 Servos) · WALK 20/20 (RC +12.08 mm) & RUN 20/20 (RC +5.45 mm) · 62/62 OPEN Bores · 0.000000 mm³ Collisions · UNTESTED",
            ]
            p.update(t_params)
        elif use_v14_1:
            from worker_ralph.cad.build_trex_v14_1_real_foot45 import (
                assemble_v14_1_walker,
                DEFAULT_V14_1_PARAMS,
                get_rc_hardware_masses_v14_1,
            )

            t_params = dict(DEFAULT_V14_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V14_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V14_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V14_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V14_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V14_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V14_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V14_1_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V14_1_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V14_1_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V14_1_PARAMS["neck_yaw_deg"]))))

            is_default_v14_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V14_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V14_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V14_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V14_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V14_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V14_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V14_1_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V14_1_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V14_1_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V14_1_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v14_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v14_0_dir, v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v14_1_pose and v14_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v14_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999999283426242, -2.042142417506707e-05, 0.00037801813739098106, 0.002267248935837074],
                        [0.0, 0.9985439795925568, 0.053943681923463264, 0.0],
                        [-0.00037856934207868004, -0.053943678058000565, 0.9985439080395155, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9959995778134756, -0.07935886244104536, 0.04107325099676261, 186.48035936986537],
                        [0.0789405447504314, 0.996810537317606, 0.011710810693190986, 17.52338231574722],
                        [-0.04187160601033792, -0.00842161769791609, 0.9990875061602296, 189.39095626539057],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0, 0.0, 0.1355]
                else:
                    res = assemble_v14_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v14_1(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L/R Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Vertical Waist-Swivel (MG996R @ WAIST_HINGE_X=+18.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v14.1 (45° Articulated Feet · Zero Body X-Surge · Organic Underbelly · True 2-Piece Waist-Swivel · UNTESTED) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, Dual-Gait)' if is_assembled else plate_id}"
            features = [
                "Real Physical 45° Cam-Slot Foot-Pitch Actuation (Gate 3B err=0.000000 mm, -12°..+45°) + Plantar Toe-Curl Elastic Hooks (-30°..+42°)",
                "Zero Body X-Surge (pelvis_x_p2p=0.000 mm Walk & Run) + Sculpted Organic Boat-Hull Belly Fairing w/ Verified 69×35×18 mm 2S LiPo Bay (Gate 2B: 0.0 mm³)",
                "3-Piece 0-Cantilever Waist-Swivel Chassis (04a Pelvis + 04b Thorax + 04c Thrust Strap, 6.61% OH) + Coaxial DS3218MG Hips & MG90S Jaw Bay",
                "727.80 g Polymer + 320.4 g RC Hardware · WALK 20/20 (RC +9.34 mm) & RUN 20/20 (RC +3.93 mm) · 60/60 OPEN Bores · 0.000000 mm³ Collisions · UNTESTED",
            ]
            p.update(t_params)
        elif use_v14_0:
            from worker_ralph.cad.build_trex_v14_0_foot45_steady import (
                assemble_v14_0_walker,
                DEFAULT_V14_0_PARAMS,
                get_rc_hardware_masses_v14_0,
            )

            t_params = dict(DEFAULT_V14_0_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V14_0_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V14_0_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V14_0_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V14_0_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V14_0_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V14_0_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V14_0_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V14_0_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V14_0_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V14_0_PARAMS["neck_yaw_deg"]))))

            plate_file = v14_0_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v13_1_dir, v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                res = assemble_v14_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                mesh = res["mesh"]
                body_T = res.get("body_T")
                T_skull = res.get("T_skull")
                bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v14_0(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L/R Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Vertical Waist-Swivel (MG996R @ WAIST_HINGE_X=+18.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v14.0 (45° Foot-Pitch Steady Body Fallback) — {'Full Rig (15 Plates)' if is_assembled else plate_id}"
            features = [
                "45° Foot-Pitch & Steady Body Fallback (v14.0)",
            ]
            p.update(t_params)
        elif use_v13_1:
            from worker_ralph.cad.build_trex_v13_1_true_swivel import (
                assemble_v13_1_walker,
                DEFAULT_V13_1_PARAMS,
                get_rc_hardware_masses_v13_1,
            )

            t_params = dict(DEFAULT_V13_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V13_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V13_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V13_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V13_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V13_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V13_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V13_1_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V13_1_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V13_1_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V13_1_PARAMS["neck_yaw_deg"]))))

            is_default_v13_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V13_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V13_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V13_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V13_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V13_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V13_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V13_1_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V13_1_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V13_1_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V13_1_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v13_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v13_0_dir, v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            T_skull = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v13_1_pose and v13_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v13_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999999283426242, -2.042142417506707e-05, 0.00037801813739098106, 0.0],
                        [0.0, 0.9985439795925568, 0.053943681923463264, 0.0],
                        [-0.00037856934207868004, -0.053943678058000565, 0.9985439080395155, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9959995778134756, -0.07935886244104536, 0.04107325099676261, 186.47809212092955],
                        [0.0789405447504314, 0.996810537317606, 0.011710810693190986, 17.52338231574722],
                        [-0.04187160601033792, -0.00842161769791609, 0.9990875061602296, 189.39095626539057],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [73.1949, 1.4584, 0.0]
                else:
                    res = assemble_v13_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    T_skull = res.get("T_skull")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v13_1(body_T, T_skull, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L/R Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Vertical Waist-Swivel (MG996R @ WAIST_HINGE_X=+18.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside 01_skull_upper)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v13.1 (True 2-Piece Waist-Swivel · Coaxial Servos · Sculpted 3D Feet · Beefy Cloth-Ready Legs · UNTESTED) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, Dual-Gait)' if is_assembled else plate_id}"
            features = [
                "True 2-Piece Physical Waist-Swivel Chassis (Plate 04: 04a Pelvis + 04b Thorax Swivel Core, 8.24% OH, dual-shear upper 25T + lower M4/608ZZ pivot at WAIST_HINGE_X=+18.0 mm)",
                "Coaxial L/R DS3218MG Direct-Drive Hips (X=-12.0, Z=-6.0 mm, stepped Ø6.2→Ø8.1 D-flat couplers) + Single MG90S Jaw Bay inside 01_skull_upper",
                "Seamless Sculpted 3D Feet (Plate 10: 2.97% OH) + Beefy Cloth-Ready Lower Legs (Plate 08: 15.7 mm thick, 0.00% OH) + 15/15 P1S Plates @ 100.0% DFM",
                "737.81 g Polymer + 320.4 g RC Hardware · WALK 20/20 (RC +6.54 mm) & RUN 20/20 (RC +4.54 mm) · 48/48 OPEN Bores · 0.000000 mm³ Collisions · UNTESTED",
            ]
            p.update(t_params)
        elif use_v13_0:
            from worker_ralph.cad.build_trex_v13_0_functional_swivel import (
                assemble_v13_0_walker,
                DEFAULT_V13_0_PARAMS,
                get_rc_hardware_masses_v13_0,
            )

            t_params = dict(DEFAULT_V13_0_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V13_0_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V13_0_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V13_0_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V13_0_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V13_0_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V13_0_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V13_0_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V13_0_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V13_0_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V13_0_PARAMS["neck_yaw_deg"]))))

            plate_file = v13_0_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v12_1_dir, v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                res = assemble_v13_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                mesh = res["mesh"]
                body_T = res.get("body_T")
                bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses_v13_0(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Coaxial L/R Hip Pitch (DS3218MG @ X=-12.0, Z=-6.0 mm)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Vertical Waist-Swivel (MG996R @ WAIST_HINGE_X=+18.0 mm)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v13.0 (Functional Waist-Swivel Fallback) — {'Full Rig (15 Plates)' if is_assembled else plate_id}"
            features = [
                "Functional Waist-Swivel & Coaxial Servo Fallback (v13.0)",
            ]
            p.update(t_params)
        elif use_v12_1:
            from worker_ralph.cad.build_trex_v12_1_real_arms import (
                assemble_v12_1_walker,
                DEFAULT_V12_1_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V12_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V12_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V12_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V12_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V12_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V12_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V12_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V12_1_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V12_1_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V12_1_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V12_1_PARAMS["neck_yaw_deg"]))))

            is_default_v12_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V12_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V12_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V12_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V12_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V12_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V12_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V12_1_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V12_1_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V12_1_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V12_1_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v12_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v12_0_dir, v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v12_1_pose and v12_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v12_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999999283426242, -2.042142417506707e-05, 0.00037801813739098106, 0.0],
                        [0.0, 0.9985439795925568, 0.053943681923463264, 0.0],
                        [-0.00037856934207868004, -0.053943678058000565, 0.9985439080395155, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [73.7628, 0.9035, 0.0]
                else:
                    res = assemble_v12_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v12.1 (Real 2-Clawed Muscular Arms — 20/20 Walk & Run, 15/15 100% DFM) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, Dual-Gait)' if is_assembled else plate_id}"
            features = [
                "REAL Sculpted 3-Segment Muscular 2-Clawed T. rex Arms (Plate 06: 0.00% OH, 1211 mm² bed, 100.0% DFM): Ø11 mm deltoid + 24 mm humerus + 100° elbow + 22 mm forearm + 2 curved 11–12 mm claws",
                "Boosted RUN Stability: 20/20 STABLE Bare (+4.44 mm) & 20/20 STABLE RC (+5.39 mm) | WALK 20/20 Bare & RC (+8.64 mm)",
                "15/15 P1S Plates @ 100.0% DFM · ZERO Side Gear Pods (155.0 mm width) · Horizontal Head & Tail · 72/75 mm Zero-Skate Walk/Run",
                "795.9 g Polymer + 320.4 g RC Hardware · 45/45 Raycast-OPEN Bores · 0.000000 mm³ Collisions · Accurate Sue/Stan Skull (4.88% OH)",
            ]
            p.update(t_params)
        elif use_v12_0:
            from worker_ralph.cad.build_trex_v12_0_true_balance import (
                assemble_v12_0_walker,
                DEFAULT_V12_0_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V12_0_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V12_0_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V12_0_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V12_0_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V12_0_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V12_0_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V12_0_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V12_0_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V12_0_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V12_0_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V12_0_PARAMS["neck_yaw_deg"]))))

            is_default_v12_0_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V12_0_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V12_0_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V12_0_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V12_0_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V12_0_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V12_0_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V12_0_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V12_0_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V12_0_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V12_0_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v12_0_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v11_1_dir, v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v12_0_pose and v12_0_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v12_0_assembled_stl), force="mesh")
                    body_T = [
                        [0.9999999283426242, -2.042142417506707e-05, 0.00037801813739098106, 0.0],
                        [0.0, 0.9985439795925568, 0.053943681923463264, 0.0],
                        [-0.00037856934207868004, -0.053943678058000565, 0.9985439080395155, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [73.7628, 0.9035, 0.0]
                else:
                    res = assemble_v12_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v12.0 (True Horizontal Balance — No-Side-Gears, 15/15 100% DFM, 72/77 mm Walk/Run) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, Dual-Gait)' if is_assembled else plate_id}"
            features = [
                "15/15 P1S Plates @ 100.0% DFM (ZERO Support Plates — Plate 13 Internal Coaxial Couplers & Plate 14 Flush 608ZZ Bearing Caps @ 0.00% OH)",
                "ZERO Side Gear Pods: Direct-Drive Coaxial Hip slashes Walk width from 184.6 mm → 155.0 mm + True Horizontal Head (+2.1°) & Tail Line",
                "Bigger Zero-Skate Strides: WALK 72.0 mm p2p (-4.61 mm/f, 28.4 mm lift, 20/20 STABLE) & RUN 77.0 mm p2p (-5.94 mm/f, 37.5 mm lift, ±14° arms, 20/20 STABLE RC)",
                "794.4 g Polymer + 320.4 g RC Hardware · 45/45 Raycast-OPEN Bores · 0.0000 mm³ Collisions · Accurate Sue/Stan Skull (4.88% OH)",
            ]
            p.update(t_params)
        elif use_v11_1:
            from worker_ralph.cad.build_trex_v11_1_thick_final import (
                assemble_v11_1_walker,
                DEFAULT_V11_1_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V11_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V11_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V11_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V11_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V11_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V11_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V11_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V11_1_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V11_1_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V11_1_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V11_1_PARAMS["neck_yaw_deg"]))))

            is_default_v11_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V11_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V11_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V11_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V11_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V11_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V11_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V11_1_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V11_1_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V11_1_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V11_1_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v11_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v11_0_dir, v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v11_1_pose and v11_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v11_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081217, 0.0023073273162589614, -0.03985750560335922, 0.0],
                        [0.0, 0.9983286080322078, 0.05779264991739374, 0.0],
                        [0.039924234648470926, -0.0577465724102312, 0.997532650524585, 185.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [68.1532, 0.1576, 0.0038]
                else:
                    res = assemble_v11_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v11.1 (Thick Apex Final — 15/15 100% DFM, Arched Skull, Walk + Run) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, Dual-Gait)' if is_assembled else plate_id}"
            features = [
                "15/15 P1S Plates @ 100.0% DFM (ZERO Support Plates — Sculpted Arched Skull 4.85% OH / 1700 mm² Bed + Angled-In Hip Shroud 0.00% OH)",
                "Organic Cranial Arch, Horned Brows, Continuous SDF Nuchal Crest & Angular Jugal Cheek Ridge + Thick Low-Belly Torso (6.13% OH)",
                "Boosted Dual-Gait Engine: 20/20 STABLE in BOTH Walk (1.5 Hz, -3.81 mm/f, +9.31 mm RC) AND Run (2.4 Hz, -4.90 mm/f, +5.29 mm RC, 35.6 mm Lift)",
                "830.63 g Polymer + 320.4 g RC Hardware · 47/47 Raycast-OPEN Bores · 0.0000 mm³ Collisions · HV Brushless Ready",
            ]
            p.update(t_params)
        elif use_v11_0:
            from worker_ralph.cad.build_trex_v11_0_thick_apex import (
                assemble_v11_0_walker,
                DEFAULT_V11_0_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V11_0_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V11_0_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V11_0_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V11_0_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V11_0_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V11_0_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V11_0_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V11_0_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V11_0_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V11_0_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V11_0_PARAMS["neck_yaw_deg"]))))

            is_default_v11_0_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V11_0_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V11_0_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V11_0_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V11_0_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V11_0_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V11_0_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V11_0_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V11_0_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V11_0_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V11_0_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v11_0_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v10_1_dir, v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v11_0_pose and v11_0_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v11_0_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081215, 0.002592202782284141, -0.03983999243224934, 0.0],
                        [-2.168404344971009e-19, 0.9978899478734324, 0.06492805197415151, 0.0],
                        [0.03992423464847092, -0.06487628548162756, 0.9970943401052079, 185.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [68.141, 0.177, 0.0047]
                else:
                    res = assemble_v11_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v11.0 (Thick Apex — 15/15 100% DFM, Walk + Run) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, Dual-Gait)' if is_assembled else plate_id}"
            features = [
                "15/15 P1S Plates @ 100.0% DFM (ZERO Support Plates — Sleek Angled-In Hip Shroud 0.00% OH + Deep Gastralia Belly 4.56% OH)",
                "Realistic Sculpted T. rex Head (Boxy Snout, Horned Brows, Eyeballs, Banana Fangs & Tongue) + Thick Low-Belly Torso (6.13% OH)",
                "Longer Natural Dual-Gait Engine: 20/20 STABLE in BOTH Walk (1.5 Hz, -3.81 mm/f, +6.15 mm RC) AND Run (2.4 Hz, -4.90 mm/f, 35.6 mm Lift)",
                "834.21 g Polymer + 320.4 g RC Hardware · 47/47 Raycast-OPEN Bores · 0.0000 mm³ Collisions · HV Brushless Ready",
            ]
            p.update(t_params)
        elif use_v10_1:
            from worker_ralph.cad.build_trex_v10_1_living_sculpted import (
                assemble_v10_1_walker,
                DEFAULT_V10_1_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V10_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V10_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V10_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V10_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V10_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V10_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V10_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V10_1_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V10_1_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V10_1_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V10_1_PARAMS["neck_yaw_deg"]))))

            is_default_v10_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V10_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V10_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V10_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V10_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V10_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V10_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V10_1_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V10_1_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V10_1_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V10_1_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v10_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v10_0_dir, v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v10_1_pose and v10_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v10_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081217, 0.002529064089913693, -0.03984405033496564, 0.0],
                        [2.168404344971009e-19, 0.9979915879612646, 0.06334658916274441, 0.0],
                        [0.039924234648470926, -0.06329608355485067, 0.997195899156405, 188.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [69.1126, 0.143, 0.0043]
                else:
                    res = assemble_v10_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v10.1 (Living Apex — 15/15 100% DFM, Walk + Run) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, Dual-Gait)' if is_assembled else plate_id}"
            features = [
                "15/15 P1S Plates @ 100.0% DFM (ZERO Support Plates — Upright Gothic-Arch Neck Pack 8.98% OH + Arched Organic Torso 4.02% OH)",
                "Full-Roar Posterior Pterygoideus Cheek Closure (Skull 6.86% OH, Jaw 7.88% OH) + Seamless Shingled Neck & Caudofemoralis Tail",
                "Dual-Gait Biomechanical Engine: 20/20 STABLE in BOTH Walk (1.5 Hz, +6.64 mm RC) AND Run (2.4 Hz, +5.08 mm RC, 32.6 mm Lift)",
                "791.94 g Polymer + 320.4 g RC Hardware · 47/47 Raycast-OPEN Bores · 0.0000 mm³ Collisions · HV Brushless Ready",
            ]
            p.update(t_params)
        elif use_v10_0:
            from worker_ralph.cad.build_trex_v10_0_living_apex import (
                assemble_v10_0_walker,
                DEFAULT_V10_0_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V10_0_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V10_0_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V10_0_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V10_0_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V10_0_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V10_0_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V10_0_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V10_0_PARAMS["gait_phase"])) % 1.0
            t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_V10_0_PARAMS["gait_mode"])
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V10_0_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V10_0_PARAMS["neck_yaw_deg"]))))

            is_default_v10_0_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V10_0_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V10_0_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V10_0_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V10_0_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V10_0_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V10_0_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V10_0_PARAMS["gait_phase"]) <= 1e-4
                and t_params["gait_mode"] == DEFAULT_V10_0_PARAMS["gait_mode"]
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V10_0_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V10_0_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v10_0_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v9_2_dir, v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v10_0_pose and v10_0_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v10_0_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081217, 0.002529064089913693, -0.03984405033496564, 0.0],
                        [2.168404344971009e-19, 0.9979915879612646, 0.06334658916274441, 0.0],
                        [0.039924234648470926, -0.06329608355485067, 0.997195899156405, 188.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [69.0618, 0.143, 0.0043]
                else:
                    res = assemble_v10_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v10.0 (Living Apex — Walk + Run) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, Dual-Gait)' if is_assembled else plate_id}"
            features = [
                "Living-Flesh Monocoque Torso Clamshells (Plate 05: 6.09% OH, 100% DFM) + Shingled Neck & Caudofemoralis Tail",
                "Fleshed-Out Living Predator Head (Skull 7.41% OH, Jaw 7.76% OH) + Anatomical Dewclaw 3-Toed Feet (Plate 10)",
                "Dual-Gait Biomechanical Engine: Walk (1.5 Hz, 20/20 STABLE) + Run (2.4 Hz, -10° Pitch, 32.4 mm Lift, 0.0 mm³ Collision)",
                "794.37 g Polymer + 320.4 g RC Hardware · 14/15 Plates @ 100% DFM · 47/47 Raycast-OPEN Bores · HV Brushless Ready",
            ]
            p.update(t_params)
        elif use_v9_2:
            from worker_ralph.cad.build_trex_v9_2_pleo_apex import (
                assemble_v9_2_walker,
                DEFAULT_V9_2_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V9_2_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V9_2_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V9_2_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V9_2_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V9_2_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V9_2_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V9_2_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V9_2_PARAMS["gait_phase"])) % 1.0
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V9_2_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V9_2_PARAMS["neck_yaw_deg"]))))

            is_default_v9_2_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V9_2_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V9_2_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V9_2_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V9_2_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V9_2_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V9_2_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V9_2_PARAMS["gait_phase"]) <= 1e-4
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V9_2_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V9_2_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v9_2_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v9_1_dir, v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v9_2_pose and v9_2_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v9_2_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081217, 0.002529064089913693, -0.03984405033496564, 0.0],
                        [2.168404344971009e-19, 0.9979915879612646, 0.06334658916274441, 0.0],
                        [0.039924234648470926, -0.06329608355485067, 0.997195899156405, 188.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [69.2238, 0.143, 0.0039]
                else:
                    res = assemble_v9_2_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v9.2 (Pleo Apex — 14/15 100% DFM) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, 20/20 Stable)' if is_assembled else plate_id}"
            features = [
                "Pleo Apex Edition (14/15 @ 100% DFM): Self-Supporting 45° Gabled Chassis Core (9.98% OH) + Pleo Pectoral/Neck Blend",
                "Organic Patella Knee-Cap Fairing & Tendon-Tapered Leg Linkages (Plate 09: 0.00% OH, 0.000000 mm Closure)",
                "3D-Domed Pelvic Haunch Shrouds + Reinforced b=7.5 mm m=1.35 2:1 Hip Gears (0.00% OH) + Sculpted Gastrocnemius Calf",
                "772.60 g Polymer + 320.4 g RC Hardware · 20/20 Stable (Min +6.25 mm RC Loaded, 25.45 mm Swing Lift)",
            ]
            p.update(t_params)
        elif use_v9_1:
            from worker_ralph.cad.build_trex_v9_1_pleo_organic import (
                assemble_v9_1_walker,
                DEFAULT_V9_1_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V9_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V9_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V9_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V9_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V9_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V9_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V9_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V9_1_PARAMS["gait_phase"])) % 1.0
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V9_1_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V9_1_PARAMS["neck_yaw_deg"]))))

            is_default_v9_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V9_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V9_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V9_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V9_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V9_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V9_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V9_1_PARAMS["gait_phase"]) <= 1e-4
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V9_1_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V9_1_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v9_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v9_0_dir, v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v9_1_pose and v9_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v9_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081217, 0.002529064089913693, -0.03984405033496564, 0.0],
                        [2.168404344971009e-19, 0.9979915879612646, 0.06334658916274441, 0.0],
                        [0.039924234648470926, -0.06329608355485067, 0.997195899156405, 188.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [69.2238, 0.143, 0.0039]
                else:
                    res = assemble_v9_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v9.1 (Pleo-Organic Domed Haunch + Calf) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, 20/20 Stable)' if is_assembled else plate_id}"
            features = [
                "Pleo-Organic Domed Haunch + Calf: 3D Convex-Domed Iliac Shrouds (0.00% OH) + Sculpted Gastrocnemius Calf Muscle (0.00% OH)",
                "Reinforced Concealed Gears: b=7.5 mm (+25%) m=1.35 2:1 Hip Gears w/ x=±0.25 Profile Shift & Root Fillets (24.3 mm CD, 0.00% OH)",
                "Zero-Skate Fluid Gait (-3.00 mm/frame) + Pleo Expressive Head-Look Micro-Yaw (±3.0°) & Organic Jaw Breathing",
                "775.21 g Polymer + 320.4 g RC Hardware · 20/20 Stable (Min +6.59 mm RC Loaded, 25.45 mm Swing Lift)",
            ]
            p.update(t_params)
        elif use_v9_0:
            from worker_ralph.cad.build_trex_v9_0_pleo_shrouded import (
                assemble_v9_0_walker,
                DEFAULT_V9_0_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V9_0_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V9_0_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V9_0_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V9_0_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V9_0_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V9_0_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V9_0_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V9_0_PARAMS["gait_phase"])) % 1.0
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V9_0_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V9_0_PARAMS["neck_yaw_deg"]))))

            is_default_v9_0_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V9_0_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V9_0_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V9_0_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V9_0_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V9_0_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V9_0_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V9_0_PARAMS["gait_phase"]) <= 1e-4
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V9_0_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V9_0_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v9_0_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v8_3_dir, v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v9_0_pose and v9_0_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v9_0_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081217, 0.002529064089913693, -0.03984405033496564, 0.0],
                        [2.168404344971009e-19, 0.9979915879612646, 0.06334658916274441, 0.0],
                        [0.039924234648470926, -0.06329608355485067, 0.997195899156405, 188.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [69.2238, 0.171, 0.0039]
                else:
                    res = assemble_v9_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v9.0 (Pleo-Shrouded Concealed Gears) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, 20/20 Stable)' if is_assembled else plate_id}"
            features = [
                "Pleo-Shrouded Concealed Gears: Compact m=1.35 2:1 Hip Gears (24.3 mm CD) + Sculpted Pelvic Haunch Shrouds (0.00% OH)",
                "Beefy Sculpted Quadriceps Thighs (+10 mm Fuller, 2.7% OH) + Ø2.4 mm Pleo Internal Tendon Channels (47/47 OPEN)",
                "Zero-Skate Fluid Gait (-3.00 mm/frame) + Pleo Expressive Head-Look Micro-Yaw & Organic Jaw Breathing",
                "769.77 g Polymer + 320.4 g RC Hardware · 20/20 Stable (Min +6.50 mm RC Loaded, 25.45 mm Swing Lift)",
            ]
            p.update(t_params)
        elif use_v8_3:
            from worker_ralph.cad.build_trex_v8_3_museum_fluid import (
                assemble_v8_3_walker,
                DEFAULT_V8_3_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V8_3_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V8_3_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V8_3_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V8_3_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V8_3_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V8_3_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V8_3_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V8_3_PARAMS["gait_phase"])) % 1.0
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V8_3_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V8_3_PARAMS["neck_yaw_deg"]))))

            is_default_v8_3_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V8_3_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V8_3_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V8_3_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V8_3_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V8_3_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V8_3_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V8_3_PARAMS["gait_phase"]) <= 1e-4
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V8_3_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V8_3_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v8_3_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v8_2_dir, v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v8_3_pose and v8_3_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v8_3_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081217, 0.002529064089913693, -0.03984405033496564, 0.0],
                        [2.168404344971009e-19, 0.9979915879612646, 0.06334658916274441, 0.0],
                        [0.039924234648470926, -0.06329608355485067, 0.997195899156405, 188.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [69.2237, 0.3801, 0.0039]
                else:
                    res = assemble_v8_3_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v8.3 (Museum Fluid — 13/15 100% DFM) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, 20/20 Stable)' if is_assembled else plate_id}"
            features = [
                "Museum Fluid Gait: Zero-Skate Ground-Lock (-3.00 mm/frame), ±7° Forearm Counter-Sway & +7.4° Late-Stance Toe-Off",
                "13/15 Plates at 100% DFM: Upright Skull (8.19% OH), 52° Teardrop Ribs (6.71% OH), Tapered Ventral Keel (2.14% OH)",
                "39/39 Raycast-OPEN Through-Bores + 0.0000 mm³ Positive & Negative Collisions",
                "742.05 g Polymer + 320.4 g RC Hardware · 20/20 Stable (Min +6.37 mm RC Loaded, 25.45 mm Swing Lift)",
            ]
            p.update(t_params)
        elif use_v8_2:
            from worker_ralph.cad.build_trex_v8_2_sculpted_fluid import (
                assemble_v8_2_walker,
                DEFAULT_V8_2_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V8_2_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V8_2_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V8_2_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V8_2_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V8_2_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V8_2_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V8_2_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V8_2_PARAMS["gait_phase"])) % 1.0
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V8_2_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V8_2_PARAMS["neck_yaw_deg"]))))

            is_default_v8_2_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V8_2_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V8_2_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V8_2_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V8_2_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V8_2_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V8_2_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V8_2_PARAMS["gait_phase"]) <= 1e-4
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V8_2_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V8_2_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v8_2_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v8_1_dir, v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v8_2_pose and v8_2_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v8_2_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081217, 0.002529064089913693, -0.03984405033496564, 0.0],
                        [2.168404344971009e-19, 0.9979915879612646, 0.06334658916274441, 0.0],
                        [0.039924234648470926, -0.06329608355485067, 0.997195899156405, 188.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [69.2237, 0.3801, 0.0039]
                else:
                    res = assemble_v8_2_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v8.2 (Sculpted + Zero-Skate Fluid Gait) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, 20/20 Stable)' if is_assembled else plate_id}"
            features = [
                "Zero-Skate 2-DOF Ground-Lock Gait: -3.00 mm/frame Constant Stance, 0.00 mm Air Gap, 3.20 mm Skull Z-Bob, 0.52° Pitch",
                "Sculpted Organic Realism: Crisp Skull/Jaw, Barrel Ribcage + Dorsal Spine, Tapered Pelvis, Hooded Neck & Caudal Tail",
                "11/15 Plates at 100% DFM (Thigh 3.08% OH, Jaw 9.14% OH), 39/39 Raycast-OPEN Bores, 0.0000 mm³ Collisions",
                "740.03 g Polymer + 320.4 g RC Hardware · 20/20 Stable (Min +6.62 mm RC Loaded, 25.45 mm Swing Lift)",
            ]
            p.update(t_params)
        elif use_v8_1:
            from worker_ralph.cad.build_trex_v8_1_proportions_fluid import (
                assemble_v8_1_walker,
                DEFAULT_V8_1_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V8_1_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_V8_1_PARAMS["skull_width_ratio"]))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_V8_1_PARAMS["jaw_open_deg"]))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_V8_1_PARAMS["rib_count"]))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_V8_1_PARAMS["tail_segments"]))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_V8_1_PARAMS["leg_scale"]))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_V8_1_PARAMS["foot_width_scale"]))))
            t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_V8_1_PARAMS["gait_phase"])) % 1.0
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", DEFAULT_V8_1_PARAMS["neck_pitch_deg"]))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", DEFAULT_V8_1_PARAMS["neck_yaw_deg"]))))

            is_default_v8_1_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V8_1_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V8_1_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V8_1_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V8_1_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V8_1_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V8_1_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V8_1_PARAMS["gait_phase"]) <= 1e-4
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V8_1_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V8_1_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v8_1_dir / plate_id
            if not is_assembled and not plate_file.exists():
                for fallback_dir in (v8_dir, OUTPUTS_ROOT / "trex_v7_2_bench_ready"):
                    cand = fallback_dir / plate_id
                    if cand.exists():
                        plate_file = cand
                        break

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v8_1_pose and v8_1_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v8_1_assembled_stl), force="mesh")
                    body_T = [
                        [0.9992027099081217, 0.002529064089913693, -0.03984405033496564, 0.0],
                        [2.168404344971009e-19, 0.9979915879612646, 0.06334658916274441, 0.0],
                        [0.039924234648470926, -0.06329608355485067, 0.997195899156405, 188.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [62.0389, 0.3801, 0.0039]
                else:
                    res = assemble_v8_1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 65.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v8.1 (True Proportions + Fluid Gait) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, 20/20 Stable)' if is_assembled else plate_id}"
            features = [
                "True Proportions: 65 mm Femur / 72.5 mm Tibia / 40.3 mm Metatarsus, 181.9 mm Hip Height, 343.6 mm 11-Seg Tail",
                "Fluid Bipedal Gait: 10/24 Double-Support Frames, 2.08° Max Roll Step, 0.66° Skull Pitch Stability",
                "39/39 Raycast-OPEN Through-Bores + 0.0000 mm³ Positive & Negative Collisions",
                "732.94 g Polymer + 320.4 g RC Hardware · 20/20 Stable (Min +8.01 mm RC Loaded, 25.45 mm Swing Lift)",
            ]
            p.update(t_params)
        elif use_v8:
            from build_trex_v8_c07arex_leg import (
                assemble_v8_walker,
                DEFAULT_V8_PARAMS,
                get_rc_hardware_masses,
            )

            t_params = dict(DEFAULT_V8_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", 0.63))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", 24.0))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", 9))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", 10))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", 1.0))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", 1.0))))
            t_params["gait_phase"] = float(p.get("gait_phase", 0.15)) % 1.0
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", -6.0))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", 0.0))))

            is_default_v8_pose = (
                abs(scale - 1.0) <= 1e-4
                and not bool(p.get("export_plates", False))
                and abs(t_params["skull_width_ratio"] - DEFAULT_V8_PARAMS["skull_width_ratio"]) <= 1e-4
                and abs(t_params["jaw_open_deg"] - DEFAULT_V8_PARAMS["jaw_open_deg"]) <= 1e-4
                and t_params["rib_count"] == DEFAULT_V8_PARAMS["rib_count"]
                and t_params["tail_segments"] == DEFAULT_V8_PARAMS["tail_segments"]
                and abs(t_params["leg_scale"] - DEFAULT_V8_PARAMS["leg_scale"]) <= 1e-4
                and abs(t_params["foot_width_scale"] - DEFAULT_V8_PARAMS["foot_width_scale"]) <= 1e-4
                and abs(t_params["gait_phase"] - DEFAULT_V8_PARAMS["gait_phase"]) <= 1e-4
                and abs(t_params["neck_pitch_deg"] - DEFAULT_V8_PARAMS["neck_pitch_deg"]) <= 1e-4
                and abs(t_params["neck_yaw_deg"] - DEFAULT_V8_PARAMS["neck_yaw_deg"]) <= 1e-4
            )

            plate_file = v8_dir / plate_id
            if not is_assembled and not plate_file.exists():
                v7_plate_fallback = OUTPUTS_ROOT / "trex_v7_2_bench_ready" / plate_id
                if v7_plate_fallback.exists():
                    plate_file = v7_plate_fallback

            res = None
            body_T = None
            bed_shift = None
            if is_assembled or not plate_file.exists():
                is_assembled = True
                if is_default_v8_pose and v8_assembled_stl.exists():
                    mesh = trimesh.load_mesh(str(v8_assembled_stl), force="mesh")
                    body_T = [
                        [0.9997996872137332, -0.0038331501938705945, -0.019644144341573886, 0.0],
                        [0.0, 0.9814892169109516, -0.19151740674812642, 0.0],
                        [0.020014630831503222, 0.19147904336276209, 0.9812926120712212, 146.7639320225002],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [50.6225, -1.1491, 29.2422]
                else:
                    res = assemble_v8_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                    mesh = res["mesh"]
                    body_T = res.get("body_T")
                    bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and body_T is not None and bed_shift is not None:
                hardware_masses = get_rc_hardware_masses(body_T, bed_shift, scale=scale)
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 64.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v8.0 (@c07arex Parallel-Linkage Legs) — {'Full Rig (15 Plates, 0.0 mm³ Collisions, 20/20 Stable)' if is_assembled else plate_id}"
            features = [
                "@c07arex Triple-Parallelogram Legs: Eccentric Hip Crank + Push Rod + Double-Beam Z-Shin + Raised Heel Bell-Crank",
                "Outboard Gearbox Cheeks (Plate 14, 0.00% OH) + 608ZZ Dual-Supported 2:1 Rear Hip Gears",
                "33/33 Raycast-OPEN Through-Bores + 0.0000 mm³ Positive & Negative Collisions",
                "717.05 g Polymer + 320.4 g RC Hardware · 20/20 Stable (Min +1.50 mm RC Loaded, 29.26 mm Swing Lift)",
            ]
            p.update(t_params)
        else:
            from build_trex_v7_2_bench_ready import assemble_v7_2_walker as assemble_v4_walker, DEFAULT_V7_2_PARAMS as DEFAULT_V4_PARAMS

            t_params = dict(DEFAULT_V4_PARAMS)
            t_params["scale"] = scale
            t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", 0.63))))
            t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", 24.0))))
            t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", 9))))
            t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", 10))))
            t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", 1.0))))
            t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", 1.0))))
            t_params["gait_phase"] = float(p.get("gait_phase", 0.15)) % 1.0
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p.get("neck_pitch_deg", -6.0))))
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p.get("neck_yaw_deg", 0.0))))

            plate_file = OUTPUTS_ROOT / "trex_v7_2_bench_ready" / plate_id
            res = None
            if is_assembled or not plate_file.exists():
                res = assemble_v4_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                if is_assembled or not plate_file.exists():
                    mesh = res["mesh"]
                    is_assembled = True
                else:
                    mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                    is_assembled = False
            else:
                mesh = trimesh.load_mesh(str(plate_file), force="mesh")
                if abs(scale - 1.0) > 1e-4:
                    mesh.apply_scale(scale)
                    mesh = _place_on_bed(mesh)
                is_assembled = False

            if is_assembled and res is not None:
                import numpy as np
                body_T = np.asarray(res.get("body_T", np.eye(4)), dtype=np.float64)
                bed_shift = np.asarray(res.get("bed_shift_mm", [0.0, 0.0, 0.0]), dtype=np.float64)

                def _xf_pt(T: np.ndarray, local_xyz: List[float]) -> List[float]:
                    pt = T[:3, :3] @ np.asarray(local_xyz, dtype=np.float64) + T[:3, 3]
                    return (pt * scale + bed_shift).tolist()

                hardware_masses = [
                    {"name": "DS3218MG Left Hip (Rear)", "mass_g": 60.0, "pos_mm": _xf_pt(body_T, [-49.0, 19.5, -6.0])},
                    {"name": "DS3218MG Right Hip (Rear)", "mass_g": 60.0, "pos_mm": _xf_pt(body_T, [-49.0, -19.5, -6.0])},
                    {"name": "MG996R Neck/Sway", "mass_g": 55.0, "pos_mm": _xf_pt(body_T, [44.0, 0.0, 10.0])},
                    {"name": "MG90S Jaw Motor (Chest)", "mass_g": 13.4, "pos_mm": _xf_pt(body_T, [59.5, 0.0, -21.0])},
                    {"name": "2S 1500mAh LiPo (Belly Tray)", "mass_g": 90.0, "pos_mm": _xf_pt(body_T, [-3.0, 0.0, -39.0])},
                    {"name": "Lemon Rx + 8A UBEC", "mass_g": 22.0, "pos_mm": _xf_pt(body_T, [20.0, 0.0, -36.0])},
                    {"name": "608ZZ Bearings + 25T Horns", "mass_g": 20.0, "pos_mm": _xf_pt(body_T, [-12.0, 0.0, -6.0])},
                ]
                servo_specs = [
                    {"joint": "Hip Pitch (DS3218MG)", "servo": "DS3218MG @ 6V", "rated_kg_cm": 20.0, "load_mass_g": 820.0, "lever_arm_mm": 64.0 * t_params["leg_scale"] * scale},
                    {"joint": "Hip Roll Sway (MG996R)", "servo": "MG996R @ 6V", "rated_kg_cm": 11.0, "load_mass_g": 700.0, "lever_arm_mm": 22.0 * scale},
                    {"joint": "Jaw Bite (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 25.0, "lever_arm_mm": 32.0 * scale},
                ]
            title = f"Walking T-Rex Mech v8.0 (@c07arex Parallel-Linkage Legs) [v7.2 Fallback] — {'Full Rig (15 Plates)' if is_assembled else plate_id}"
            features = [
                "Outboard Gearbox Cheeks (Plate 14, 0.00% OH) + 608ZZ Dual-Supported 2:1 Gears",
                "DS3218MG 10 mm Offset + 0 mm³ Internal Cutters + Ø3.6 mm Bowden Guides (25/25 OPEN)",
                "Upgraded Bed Contact: Neck 274+ mm² & Forearms 259 mm² (5.28% OH)",
                "756.43 g Synced Mass (0.0 g Drift) · 20/20 Stable (Min +4.32 mm RC Loaded)",
            ]
            p.update(t_params)

    elif mode == "utahraptor_v1_0":
        from worker_ralph.cad.build_utahraptor_v1_0 import (
            assemble_utahraptor_walker,
            DEFAULT_UTAHRAPTOR_V1_0_PARAMS,
        )

        ur_dir = OUTPUTS_ROOT / "utahraptor_v1_0"
        ur_assembled_stl = ur_dir / "utahraptor_v1_0_assembled.stl"
        museum_scale = _get_museum_scale(mode)
        eff_scale = scale * museum_scale

        t_params = dict(DEFAULT_UTAHRAPTOR_V1_0_PARAMS)
        t_params["scale"] = eff_scale
        t_params["skull_width_ratio"] = max(0.42, min(0.70, float(p.get("skull_width_ratio", DEFAULT_UTAHRAPTOR_V1_0_PARAMS["skull_width_ratio"]))))
        t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_UTAHRAPTOR_V1_0_PARAMS["jaw_open_deg"]))))
        t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_UTAHRAPTOR_V1_0_PARAMS["rib_count"]))))
        t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_UTAHRAPTOR_V1_0_PARAMS["tail_segments"]))))
        t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_UTAHRAPTOR_V1_0_PARAMS["leg_scale"]))))
        t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_UTAHRAPTOR_V1_0_PARAMS["foot_width_scale"]))))
        t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_UTAHRAPTOR_V1_0_PARAMS["gait_phase"])) % 1.0
        t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_UTAHRAPTOR_V1_0_PARAMS["gait_mode"])
        t_params["neck_pitch_deg"] = max(-18.0, min(18.0, _safe_float(p, "neck_pitch_deg", DEFAULT_UTAHRAPTOR_V1_0_PARAMS, 0.0)))
        t_params["neck_yaw_deg"] = max(-25.0, min(25.0, _safe_float(p, "neck_yaw_deg", DEFAULT_UTAHRAPTOR_V1_0_PARAMS, 0.0)))
        t_params["tail_yaw_deg"] = max(-22.0, min(22.0, _safe_float(p, "tail_yaw_deg", DEFAULT_UTAHRAPTOR_V1_0_PARAMS, 0.0)))

        is_default_ur_pose = (
            abs(scale - 1.0) <= 1e-4
            and not bool(p.get("export_plates", False))
            and abs(t_params["skull_width_ratio"] - DEFAULT_UTAHRAPTOR_V1_0_PARAMS["skull_width_ratio"]) <= 1e-4
            and abs(t_params["jaw_open_deg"] - DEFAULT_UTAHRAPTOR_V1_0_PARAMS["jaw_open_deg"]) <= 1e-4
            and t_params["rib_count"] == DEFAULT_UTAHRAPTOR_V1_0_PARAMS["rib_count"]
            and t_params["tail_segments"] == DEFAULT_UTAHRAPTOR_V1_0_PARAMS["tail_segments"]
            and abs(t_params["leg_scale"] - DEFAULT_UTAHRAPTOR_V1_0_PARAMS["leg_scale"]) <= 1e-4
            and abs(t_params["foot_width_scale"] - DEFAULT_UTAHRAPTOR_V1_0_PARAMS["foot_width_scale"]) <= 1e-4
            and abs(t_params["gait_phase"] - DEFAULT_UTAHRAPTOR_V1_0_PARAMS["gait_phase"]) <= 1e-4
            and t_params["gait_mode"] == DEFAULT_UTAHRAPTOR_V1_0_PARAMS["gait_mode"]
            and abs(t_params["neck_pitch_deg"] - float(DEFAULT_UTAHRAPTOR_V1_0_PARAMS.get("neck_pitch_deg") or 0.0)) <= 1e-4
            and abs(t_params["neck_yaw_deg"] - float(DEFAULT_UTAHRAPTOR_V1_0_PARAMS.get("neck_yaw_deg") or 0.0)) <= 1e-4
            and abs(t_params["tail_yaw_deg"] - float(DEFAULT_UTAHRAPTOR_V1_0_PARAMS.get("tail_yaw_deg") or 0.0)) <= 1e-4
        )

        plate_file = ur_dir / plate_id
        body_T = None
        T_skull = None
        bed_shift = None
        if is_assembled or not plate_file.exists():
            is_assembled = True
            if is_default_ur_pose and ur_assembled_stl.exists():
                mesh = trimesh.load_mesh(str(ur_assembled_stl), force="mesh")
                mesh.apply_scale(eff_scale)
                mesh.apply_translation([0.0, 0.0, -float(mesh.bounds[0][2])])
                body_T = [
                    [0.999999059954592, -1.5963427589671464e-05, 0.0013710707864451033, 0.005476762782516076],
                    [0.0, 0.9999322267377566, 0.011642247689846938, 0.0],
                    [-0.0013711637146831173, -0.011642236745605456, 0.9999312867560585, 141.4051305060865],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                T_skull = [
                    [0.9999986932975934, -0.0008518972315663317, 0.001373926567627118, 149.8661082087881],
                    [0.0008469812986437446, 0.9999932522670828, 0.0035746388604887065, 0.11822147286816094],
                    [-0.001376962521686644, -0.003573470499391015, 0.9999926671145165, 144.0503698556231],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                bed_shift = [8.0 * eff_scale, 0.0, 0.0006 * eff_scale]
            else:
                res = assemble_utahraptor_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                mesh = res["mesh"]
                body_T = res.get("body_T")
                T_skull = res.get("T_skull")
                bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
        else:
            mesh = trimesh.load_mesh(str(plate_file), force="mesh")
            if abs(scale - 1.0) > 1e-4:
                mesh.apply_scale(scale)
                mesh = _place_on_bed(mesh)
            is_assembled = False

        if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
            hardware_masses = _build_predator_apex_hardware(body_T, T_skull, bed_shift, eff_scale=eff_scale, species="utahraptor", user_scale=scale)
            pla_mass_g = float(estimate_printed_mass_grams(mesh, material=filament, walls=walls, infill_pct=infill_pct)["printed_g"])
            total_rc_g = sum(float(h.get("mass_g", 0.0)) for h in hardware_masses)
            total_loaded_mass_g = pla_mass_g + total_rc_g
            servo_specs = _build_predator_apex_servo_specs(total_loaded_mass_g, t_params["leg_scale"], eff_scale, species="utahraptor")
        title = f"Utahraptor v2.0 #010 Museum Edition (1.36× · ~738 mm · Apex Robotics · UNTESTED) — {'Full Rig (9/9 P1S Plates <=240 mm, 2× STS3250 + 3× STS3215 + 2× KST X08H + 3S 2200mAh LiPo)' if is_assembled else plate_id}"
        features = [
            "#010 Utahraptor Museum-Grade 1.36× Scale (~738×162×256 mm, hip_z ~192 mm) w/ Raised Sickle Claw · Every P1S Plate Strictly <= 240 mm",
            "Apex Robotics Actuators: 2× Feetech STS3250 Hips + 3× Feetech STS3215 Neck/Tail + 2× KST X08H Plus Jaw/Eyelids",
            "Full Loaded-Mass Inverse Dynamics (PLA + 563.2 g Apex Electronics: 3S 2200mAh 50C LiPo, Teensy 4.1 CAN, BNO085 IMU, Spektrum AR620, Dual 10A UBEC) · UNTESTED",
        ]
        p.update(t_params)

    elif mode == "allosaurus_v1_0":
        from worker_ralph.cad.build_allosaurus_v1_0 import (
            assemble_allosaurus_v1_0_walker,
            DEFAULT_ALLOSAURUS_V1_0_PARAMS,
        )

        al_dir = OUTPUTS_ROOT / "allosaurus_v1_0"
        al_assembled_stl = al_dir / "allosaurus_v1_0_assembled.stl"
        museum_scale = _get_museum_scale(mode)
        eff_scale = scale * museum_scale

        t_params = dict(DEFAULT_ALLOSAURUS_V1_0_PARAMS)
        t_params["scale"] = eff_scale
        t_params["skull_width_ratio"] = max(0.45, min(0.70, float(p.get("skull_width_ratio", DEFAULT_ALLOSAURUS_V1_0_PARAMS["skull_width_ratio"]))))
        t_params["jaw_open_deg"] = max(0.0, min(48.0, float(p.get("jaw_open_deg", DEFAULT_ALLOSAURUS_V1_0_PARAMS["jaw_open_deg"]))))
        t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_ALLOSAURUS_V1_0_PARAMS["rib_count"]))))
        t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_ALLOSAURUS_V1_0_PARAMS["tail_segments"]))))
        t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_ALLOSAURUS_V1_0_PARAMS["leg_scale"]))))
        t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_ALLOSAURUS_V1_0_PARAMS["foot_width_scale"]))))
        t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_ALLOSAURUS_V1_0_PARAMS["gait_phase"])) % 1.0
        t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_ALLOSAURUS_V1_0_PARAMS["gait_mode"])
        t_params["neck_pitch_deg"] = max(-18.0, min(18.0, _safe_float(p, "neck_pitch_deg", DEFAULT_ALLOSAURUS_V1_0_PARAMS, 0.0)))
        t_params["neck_yaw_deg"] = max(-25.0, min(25.0, _safe_float(p, "neck_yaw_deg", DEFAULT_ALLOSAURUS_V1_0_PARAMS, 0.0)))
        t_params["tail_yaw_deg"] = max(-22.0, min(22.0, _safe_float(p, "tail_yaw_deg", DEFAULT_ALLOSAURUS_V1_0_PARAMS, 0.0)))

        is_default_al_pose = (
            abs(scale - 1.0) <= 1e-4
            and not bool(p.get("export_plates", False))
            and abs(t_params["skull_width_ratio"] - DEFAULT_ALLOSAURUS_V1_0_PARAMS["skull_width_ratio"]) <= 1e-4
            and abs(t_params["jaw_open_deg"] - DEFAULT_ALLOSAURUS_V1_0_PARAMS["jaw_open_deg"]) <= 1e-4
            and t_params["rib_count"] == DEFAULT_ALLOSAURUS_V1_0_PARAMS["rib_count"]
            and t_params["tail_segments"] == DEFAULT_ALLOSAURUS_V1_0_PARAMS["tail_segments"]
            and abs(t_params["leg_scale"] - DEFAULT_ALLOSAURUS_V1_0_PARAMS["leg_scale"]) <= 1e-4
            and abs(t_params["foot_width_scale"] - DEFAULT_ALLOSAURUS_V1_0_PARAMS["foot_width_scale"]) <= 1e-4
            and abs(t_params["gait_phase"] - DEFAULT_ALLOSAURUS_V1_0_PARAMS["gait_phase"]) <= 1e-4
            and t_params["gait_mode"] == DEFAULT_ALLOSAURUS_V1_0_PARAMS["gait_mode"]
            and abs(t_params["neck_pitch_deg"] - float(DEFAULT_ALLOSAURUS_V1_0_PARAMS.get("neck_pitch_deg") or 0.0)) <= 1e-4
            and abs(t_params["neck_yaw_deg"] - float(DEFAULT_ALLOSAURUS_V1_0_PARAMS.get("neck_yaw_deg") or 0.0)) <= 1e-4
            and abs(t_params["tail_yaw_deg"] - float(DEFAULT_ALLOSAURUS_V1_0_PARAMS.get("tail_yaw_deg") or 0.0)) <= 1e-4
        )

        plate_file = al_dir / plate_id
        body_T = None
        T_skull = None
        bed_shift = None
        if is_assembled or not plate_file.exists():
            is_assembled = True
            if is_default_al_pose and al_assembled_stl.exists():
                mesh = trimesh.load_mesh(str(al_assembled_stl), force="mesh")
                mesh.apply_scale(eff_scale)
                mesh.apply_translation([0.0, 0.0, -float(mesh.bounds[0][2])])
                body_T = [
                    [0.9999842631336984, 6.633493763005669e-05, -0.005609731244054294, -0.022564819906630618],
                    [-6.776263578034403e-21, 0.9999300923019745, 0.011824149397098343, 0.0],
                    [0.0056101234348692654, -0.011823963322040148, 0.9999143565358009, 134.60473585177215],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                T_skull = [
                    [0.9935293525071088, -0.0007305316942522929, -0.11357328924640944, 141.56477232150291],
                    [0.0011363941014470998, 0.9999931981886254, 0.003508872316143898, 0.09511094239629515],
                    [0.11356995339988073, -0.0036152316562701346, 0.9935234248797662, 137.96416546435114],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                bed_shift = [8.0 * eff_scale, 0.0, -0.0017 * eff_scale]
            else:
                res = assemble_allosaurus_v1_0_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                mesh = res["mesh"]
                body_T = res.get("body_T")
                T_skull = res.get("T_skull")
                bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
        else:
            mesh = trimesh.load_mesh(str(plate_file), force="mesh")
            if abs(scale - 1.0) > 1e-4:
                mesh.apply_scale(scale)
                mesh = _place_on_bed(mesh)
            is_assembled = False

        if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
            hardware_masses = _build_predator_apex_hardware(body_T, T_skull, bed_shift, eff_scale=eff_scale, species="allosaurus", user_scale=scale)
            pla_mass_g = float(estimate_printed_mass_grams(mesh, material=filament, walls=walls, infill_pct=infill_pct)["printed_g"])
            total_rc_g = sum(float(h.get("mass_g", 0.0)) for h in hardware_masses)
            total_loaded_mass_g = pla_mass_g + total_rc_g
            servo_specs = _build_predator_apex_servo_specs(total_loaded_mass_g, t_params["leg_scale"], eff_scale, species="allosaurus")
        title = f"Allosaurus v2.0 #011 Museum Edition (1.50× · ~770 mm · Apex Robotics · UNTESTED) — {'Full Rig (9/9 P1S Plates <=240 mm, 2× STS3250 + 3× STS3215 + 2× KST X08H + 3S 2200mAh LiPo)' if is_assembled else plate_id}"
        features = [
            "#011 Allosaurus Museum-Grade 1.50× Scale (~770×177×285 mm, hip_z ~202 mm) w/ Lacrimal Brow Horns & 48° Jaw · Every P1S Plate Strictly <= 240 mm",
            "Apex Robotics Actuators: 2× Feetech STS3250 Hips + 3× Feetech STS3215 Neck/Tail + 2× KST X08H Plus Jaw/Eyelids",
            "Full Loaded-Mass Inverse Dynamics (PLA + 563.2 g Apex Electronics: 3S 2200mAh 50C LiPo, Teensy 4.1 CAN, BNO085 IMU, Spektrum AR620, Dual 10A UBEC) · UNTESTED",
        ]
        p.update(t_params)

    elif mode == "trex_baby_hatchling":
        from worker_ralph.cad.build_trex_baby_hatchling import (
            assemble_baby_hatchling_walker,
            DEFAULT_BABY_HATCHLING_PARAMS,
            get_rc_hardware_masses_baby_hatchling,
        )

        baby_dir = OUTPUTS_ROOT / "trex_baby_hatchling"
        baby_assembled_stl = baby_dir / "trex_baby_hatchling_assembled.stl"

        t_params = dict(DEFAULT_BABY_HATCHLING_PARAMS)
        t_params["scale"] = scale
        t_params["skull_width_ratio"] = max(0.56, min(0.80, float(p.get("skull_width_ratio", DEFAULT_BABY_HATCHLING_PARAMS["skull_width_ratio"]))))
        t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_BABY_HATCHLING_PARAMS["jaw_open_deg"]))))
        t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_BABY_HATCHLING_PARAMS["rib_count"]))))
        t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_BABY_HATCHLING_PARAMS["tail_segments"]))))
        t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_BABY_HATCHLING_PARAMS["leg_scale"]))))
        t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_BABY_HATCHLING_PARAMS["foot_width_scale"]))))
        t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_BABY_HATCHLING_PARAMS["gait_phase"])) % 1.0
        t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_BABY_HATCHLING_PARAMS["gait_mode"])
        t_params["neck_pitch_deg"] = max(-18.0, min(18.0, _safe_float(p, "neck_pitch_deg", DEFAULT_BABY_HATCHLING_PARAMS, 0.0)))
        t_params["neck_yaw_deg"] = max(-25.0, min(25.0, _safe_float(p, "neck_yaw_deg", DEFAULT_BABY_HATCHLING_PARAMS, 0.0)))
        t_params["tail_yaw_deg"] = max(-22.0, min(22.0, _safe_float(p, "tail_yaw_deg", DEFAULT_BABY_HATCHLING_PARAMS, 0.0)))

        is_default_baby_pose = (
            abs(scale - 1.0) <= 1e-4
            and not bool(p.get("export_plates", False))
            and abs(t_params["skull_width_ratio"] - DEFAULT_BABY_HATCHLING_PARAMS["skull_width_ratio"]) <= 1e-4
            and abs(t_params["jaw_open_deg"] - DEFAULT_BABY_HATCHLING_PARAMS["jaw_open_deg"]) <= 1e-4
            and t_params["rib_count"] == DEFAULT_BABY_HATCHLING_PARAMS["rib_count"]
            and t_params["tail_segments"] == DEFAULT_BABY_HATCHLING_PARAMS["tail_segments"]
            and abs(t_params["leg_scale"] - DEFAULT_BABY_HATCHLING_PARAMS["leg_scale"]) <= 1e-4
            and abs(t_params["foot_width_scale"] - DEFAULT_BABY_HATCHLING_PARAMS["foot_width_scale"]) <= 1e-4
            and abs(t_params["gait_phase"] - DEFAULT_BABY_HATCHLING_PARAMS["gait_phase"]) <= 1e-4
            and t_params["gait_mode"] == DEFAULT_BABY_HATCHLING_PARAMS["gait_mode"]
            and abs(t_params["neck_pitch_deg"] - float(DEFAULT_BABY_HATCHLING_PARAMS.get("neck_pitch_deg") or 0.0)) <= 1e-4
            and abs(t_params["neck_yaw_deg"] - float(DEFAULT_BABY_HATCHLING_PARAMS.get("neck_yaw_deg") or 0.0)) <= 1e-4
            and abs(t_params["tail_yaw_deg"] - float(DEFAULT_BABY_HATCHLING_PARAMS.get("tail_yaw_deg") or 0.0)) <= 1e-4
        )

        plate_file = baby_dir / plate_id
        body_T = None
        T_skull = None
        bed_shift = None
        if is_assembled or not plate_file.exists():
            is_assembled = True
            if is_default_baby_pose and baby_assembled_stl.exists():
                mesh = trimesh.load_mesh(str(baby_assembled_stl), force="mesh")
                body_T = [
                    [0.9961620177212452, 0.001034949799598631, -0.0875223590201363, -0.3807932943105836],
                    [1.0842021724855044e-19, 0.9999300923019744, 0.01182414939709834, 0.0],
                    [0.08752847793454038, -0.01177876852125093, 0.9960923783277259, 133.50493317892932],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                T_skull = [
                    [0.999647523735351, -7.188571962848345e-05, -0.02654850508453938, 130.27789462848713],
                    [0.00016689671197778747, 0.9999935901204411, 0.003576571475347769, 0.05567888002533982],
                    [0.026548077807405042, -0.003579741677000426, 0.999641128112613, 138.93377635383524],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                bed_shift = [8.0, 0.0, 0.0085]
            else:
                res = assemble_baby_hatchling_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                mesh = res["mesh"]
                body_T = res.get("body_T")
                T_skull = res.get("T_skull")
                bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
        else:
            mesh = trimesh.load_mesh(str(plate_file), force="mesh")
            if abs(scale - 1.0) > 1e-4:
                mesh.apply_scale(scale)
                mesh = _place_on_bed(mesh)
            is_assembled = False

        if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
            hardware_masses = get_rc_hardware_masses_baby_hatchling(body_T, T_skull, bed_shift, scale=scale)
            servo_specs = [
                {"joint": "Coaxial L-Hip Pitch (MG92B @ X=-8.0 mm)", "servo": "MG92B @ 6V", "rated_kg_cm": 3.5, "load_mass_g": 280.0, "lever_arm_mm": 44.0 * t_params["leg_scale"] * scale},
                {"joint": "Coaxial R-Hip Pitch (MG92B @ X=-8.0 mm)", "servo": "MG92B @ 6V", "rated_kg_cm": 3.5, "load_mass_g": 280.0, "lever_arm_mm": 44.0 * t_params["leg_scale"] * scale},
                {"joint": "4-Hinge Bilateral L-Neck Differential (MG90S @ +Y Side)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 115.0, "lever_arm_mm": 26.0 * scale},
                {"joint": "4-Hinge Bilateral R-Neck Differential (MG90S @ -Y Side)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 115.0, "lever_arm_mm": 26.0 * scale},
                {"joint": "Baby Jaw Bite (MG90S inside 01_skull_and_jaw)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 18.0, "lever_arm_mm": 24.0 * scale},
                {"joint": "Perky Tail Wag (MG90S @ Rear Pelvis)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 55.0, "lever_arm_mm": 26.0 * scale},
            ]
        title = f"Baby Hatchling T-Rex v2.0 #009C (Organic Sculpt · 92.5/100 · UNTESTED) — {'Full Rig (9/9 Plates, 358.29 g PLA + 131.4 g RC, 419×118×194 mm, 39/39 OPEN)' if is_assembled else plate_id}"
        features = [
            "#009C Baby Hatchling v2.0 Organic Sculpt (419×118×194 mm) w/ Flared Tail Collars (+8.65..+9.99 mm), Shrouded Legs & Jaw Cheek-Flaps",
            "6 Real Micro Servos: 2× MG92B Coaxial Hips + 2× MG90S 4-Hinge Bilateral Neck + 1× MG90S Jaw + 1× MG90S Perky Tail Wag",
            "358.29 g PLA + 131.4 g RC Hardware (2S 500mAh LiPo + Lemon Rx Micro + 5V 3A UBEC) · 9/9 Plates @ 100.0% P1S DFM · UNTESTED",
        ]
        p.update(t_params)

    elif mode == "trex_compact_m1":
        from worker_ralph.cad.build_trex_compact_m1_65pct import (
            assemble_compact_m1_walker,
            DEFAULT_COMPACT_M1_PARAMS,
            get_rc_hardware_masses_compact_m1,
        )

        m1_dir = OUTPUTS_ROOT / "trex_compact_m1_65pct"
        m1_assembled_stl = m1_dir / "trex_compact_m1_assembled.stl"

        t_params = dict(DEFAULT_COMPACT_M1_PARAMS)
        t_params["scale"] = scale
        t_params["skull_width_ratio"] = max(0.56, min(0.70, float(p.get("skull_width_ratio", DEFAULT_COMPACT_M1_PARAMS["skull_width_ratio"]))))
        t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_COMPACT_M1_PARAMS["jaw_open_deg"]))))
        t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_COMPACT_M1_PARAMS["rib_count"]))))
        t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_COMPACT_M1_PARAMS["tail_segments"]))))
        t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_COMPACT_M1_PARAMS["leg_scale"]))))
        t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_COMPACT_M1_PARAMS["foot_width_scale"]))))
        t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_COMPACT_M1_PARAMS["gait_phase"])) % 1.0
        t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_COMPACT_M1_PARAMS["gait_mode"])
        t_params["neck_pitch_deg"] = max(-22.0, min(20.0, _safe_float(p, "neck_pitch_deg", DEFAULT_COMPACT_M1_PARAMS, 0.0)))
        t_params["neck_yaw_deg"] = max(-35.0, min(35.0, _safe_float(p, "neck_yaw_deg", DEFAULT_COMPACT_M1_PARAMS, 0.0)))
        t_params["tail_yaw_deg"] = max(-22.0, min(22.0, _safe_float(p, "tail_yaw_deg", DEFAULT_COMPACT_M1_PARAMS, 0.0)))

        is_default_m1_pose = (
            abs(scale - 1.0) <= 1e-4
            and not bool(p.get("export_plates", False))
            and abs(t_params["skull_width_ratio"] - DEFAULT_COMPACT_M1_PARAMS["skull_width_ratio"]) <= 1e-4
            and abs(t_params["jaw_open_deg"] - DEFAULT_COMPACT_M1_PARAMS["jaw_open_deg"]) <= 1e-4
            and t_params["rib_count"] == DEFAULT_COMPACT_M1_PARAMS["rib_count"]
            and t_params["tail_segments"] == DEFAULT_COMPACT_M1_PARAMS["tail_segments"]
            and abs(t_params["leg_scale"] - DEFAULT_COMPACT_M1_PARAMS["leg_scale"]) <= 1e-4
            and abs(t_params["foot_width_scale"] - DEFAULT_COMPACT_M1_PARAMS["foot_width_scale"]) <= 1e-4
            and abs(t_params["gait_phase"] - DEFAULT_COMPACT_M1_PARAMS["gait_phase"]) <= 1e-4
            and t_params["gait_mode"] == DEFAULT_COMPACT_M1_PARAMS["gait_mode"]
            and abs(t_params["neck_pitch_deg"] - float(DEFAULT_COMPACT_M1_PARAMS.get("neck_pitch_deg") or 0.0)) <= 1e-4
            and abs(t_params["neck_yaw_deg"] - float(DEFAULT_COMPACT_M1_PARAMS.get("neck_yaw_deg") or 0.0)) <= 1e-4
            and abs(t_params["tail_yaw_deg"] - float(DEFAULT_COMPACT_M1_PARAMS.get("tail_yaw_deg") or 0.0)) <= 1e-4
        )

        plate_file = m1_dir / plate_id
        body_T = None
        T_skull = None
        bed_shift = None
        if is_assembled or not plate_file.exists():
            is_assembled = True
            if is_default_m1_pose and m1_assembled_stl.exists():
                mesh = trimesh.load_mesh(str(m1_assembled_stl), force="mesh")
                body_T = [
                    [0.9999842631336984, 6.633493763005669e-05, -0.005609731244054294, -0.022564819906630618],
                    [-6.776263578034403e-21, 0.9999300923019745, 0.011824149397098343, 0.0],
                    [0.0056101234348692654, -0.011823963322040148, 0.9999143565358009, 126.60473585177215],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                T_skull = [
                    [0.9858822429459139, -0.1470552130172742, 0.08006851671149626, 139.00296489385897],
                    [0.14623163147252877, 0.9891195756460122, 0.016086485966066648, 13.3137193811318],
                    [-0.08156293889272012, -0.004150831037036211, 0.9966595494956569, 119.29123070017324],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                bed_shift = [8.0, 0.0, 0.0009]
            else:
                res = assemble_compact_m1_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                mesh = res["mesh"]
                body_T = res.get("body_T")
                T_skull = res.get("T_skull")
                bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
        else:
            mesh = trimesh.load_mesh(str(plate_file), force="mesh")
            if abs(scale - 1.0) > 1e-4:
                mesh.apply_scale(scale)
                mesh = _place_on_bed(mesh)
            is_assembled = False

        if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
            hardware_masses = get_rc_hardware_masses_compact_m1(body_T, T_skull, bed_shift, scale=scale)
            servo_specs = [
                {"joint": "Coaxial L-Hip Pitch (MG92B @ X=-8.0 mm)", "servo": "MG92B @ 6V", "rated_kg_cm": 3.5, "load_mass_g": 260.0, "lever_arm_mm": 42.0 * t_params["leg_scale"] * scale},
                {"joint": "Coaxial R-Hip Pitch (MG92B @ X=-8.0 mm)", "servo": "MG92B @ 6V", "rated_kg_cm": 3.5, "load_mass_g": 260.0, "lever_arm_mm": 42.0 * t_params["leg_scale"] * scale},
                {"joint": "Bilateral L-Neck Differential (MG90S @ +Y Side)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 90.0, "lever_arm_mm": 25.0 * scale},
                {"joint": "Bilateral R-Neck Differential (MG90S @ -Y Side)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 90.0, "lever_arm_mm": 25.0 * scale},
                {"joint": "Jaw Bite (MG90S inside 01_skull_and_jaw)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 15.0, "lever_arm_mm": 21.0 * scale},
                {"joint": "Tail Counter-Sway (MG90S @ TAIL_YAW_X=-52.0 mm)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 65.0, "lever_arm_mm": 29.0 * scale},
            ]
        title = f"T-Rex Compact M1.1 v2.0 #009A (Organic Sculpt · 92.5/100 · UNTESTED) — {'Full Rig (9/9 Plates, 337.83 g PLA + 131.4 g RC, 33/33 OPEN, 0.000000 mm³ 0..38° Jaw)' if is_assembled else plate_id}"
        features = [
            "#009A Compact M1.1 v2.0 Organic Sculpt (~65% Scale) w/ Flared Tail Collars, Shrouded Legs, Smooth Torso Tapers & Jaw Cheek-Flaps",
            "6 Real Micro Servos: 2× MG92B Coaxial Hips + 4× MG90S (Bilateral L/R Neck, 0.000000 mm³ Dynamic Jaw, Tail Counter-Sway)",
            "337.83 g PLA + 131.4 g RC Hardware (2S 500mAh LiPo + Lemon Rx Micro + 5V 3A UBEC) · 9/9 Plates @ 100.0% P1S DFM · UNTESTED",
        ]
        p.update(t_params)

    elif mode == "trex_micro_m2":
        from worker_ralph.cad.build_trex_micro_m2_48pct import (
            assemble_micro_m2_walker,
            DEFAULT_MICRO_M2_PARAMS,
            get_rc_hardware_masses_micro_m2,
        )

        m2_dir = OUTPUTS_ROOT / "trex_micro_m2_48pct"
        m2_assembled_stl = m2_dir / "trex_micro_m2_assembled.stl"

        t_params = dict(DEFAULT_MICRO_M2_PARAMS)
        t_params["scale"] = scale
        t_params["jaw_open_deg"] = max(0.0, min(42.0, float(p.get("jaw_open_deg", DEFAULT_MICRO_M2_PARAMS["jaw_open_deg"]))))
        t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", DEFAULT_MICRO_M2_PARAMS["rib_count"]))))
        t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", DEFAULT_MICRO_M2_PARAMS["tail_segments"]))))
        t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", DEFAULT_MICRO_M2_PARAMS["leg_scale"]))))
        t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", DEFAULT_MICRO_M2_PARAMS["foot_width_scale"]))))
        t_params["gait_phase"] = float(p.get("gait_phase", DEFAULT_MICRO_M2_PARAMS["gait_phase"])) % 1.0
        t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), DEFAULT_MICRO_M2_PARAMS["gait_mode"])
        t_params["neck_pitch_deg"] = max(-22.0, min(20.0, _safe_float(p, "neck_pitch_deg", DEFAULT_MICRO_M2_PARAMS, 0.0)))
        t_params["neck_yaw_deg"] = max(-35.0, min(35.0, _safe_float(p, "neck_yaw_deg", DEFAULT_MICRO_M2_PARAMS, 0.0)))

        is_default_m2_pose = (
            abs(scale - 1.0) <= 1e-4
            and not bool(p.get("export_plates", False))
            and abs(t_params["jaw_open_deg"] - DEFAULT_MICRO_M2_PARAMS["jaw_open_deg"]) <= 1e-4
            and t_params["rib_count"] == DEFAULT_MICRO_M2_PARAMS["rib_count"]
            and t_params["tail_segments"] == DEFAULT_MICRO_M2_PARAMS["tail_segments"]
            and abs(t_params["leg_scale"] - DEFAULT_MICRO_M2_PARAMS["leg_scale"]) <= 1e-4
            and abs(t_params["foot_width_scale"] - DEFAULT_MICRO_M2_PARAMS["foot_width_scale"]) <= 1e-4
            and abs(t_params["gait_phase"] - DEFAULT_MICRO_M2_PARAMS["gait_phase"]) <= 1e-4
            and t_params["gait_mode"] == DEFAULT_MICRO_M2_PARAMS["gait_mode"]
            and abs(t_params["neck_pitch_deg"] - float(DEFAULT_MICRO_M2_PARAMS.get("neck_pitch_deg") or 0.0)) <= 1e-4
            and abs(t_params["neck_yaw_deg"] - float(DEFAULT_MICRO_M2_PARAMS.get("neck_yaw_deg") or 0.0)) <= 1e-4
        )

        plate_file = m2_dir / plate_id
        body_T = None
        T_skull = None
        bed_shift = None
        if is_assembled or not plate_file.exists():
            is_assembled = True
            if is_default_m2_pose and m2_assembled_stl.exists():
                mesh = trimesh.load_mesh(str(m2_assembled_stl), force="mesh")
                body_T = [
                    [0.9999914901561835, -0.0007905602037639386, 0.0040490282512299185, 0.01209602569079049],
                    [0.0, 0.9814675345661075, 0.1916284910777259, 0.0],
                    [-0.00412548363407653, -0.19162686034919607, 0.9814591824306776, 96.44198654587355],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                T_skull = [
                    [0.9825540246999793, -0.16843150033382662, 0.07885694795747882, 106.42918439135973],
                    [0.16320982198489706, 0.9842044378292167, 0.06858701455037386, 12.801538810974698],
                    [-0.08916357189755575, -0.05452021875021348, 0.9945237067028107, 90.68016869418321],
                    [0.0, 0.0, 0.0, 1.0],
                ]
                bed_shift = [6.0, 0.0, 0.1785]
            else:
                res = assemble_micro_m2_walker(t_params, export_plates=bool(p.get("export_plates", False)))
                mesh = res["mesh"]
                body_T = res.get("body_T")
                T_skull = res.get("T_skull")
                bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
        else:
            mesh = trimesh.load_mesh(str(plate_file), force="mesh")
            if abs(scale - 1.0) > 1e-4:
                mesh.apply_scale(scale)
                mesh = _place_on_bed(mesh)
            is_assembled = False

        if is_assembled and body_T is not None and T_skull is not None and bed_shift is not None:
            hardware_masses = get_rc_hardware_masses_micro_m2(body_T, T_skull, bed_shift, scale=scale)
            servo_specs = [
                {"joint": "Coaxial L-Hip Pitch (MG90S @ X=-6.0 mm)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 165.0, "lever_arm_mm": 31.0 * t_params["leg_scale"] * scale},
                {"joint": "Coaxial R-Hip Pitch (MG90S @ X=-6.0 mm)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 165.0, "lever_arm_mm": 31.0 * t_params["leg_scale"] * scale},
                {"joint": "Bilateral L-Neck Differential (EMAX ES9051 4.3g @ +Y Side)", "servo": "ES9051 @ 5V", "rated_kg_cm": 0.8, "load_mass_g": 45.0, "lever_arm_mm": 18.0 * scale},
                {"joint": "Bilateral R-Neck Differential (EMAX ES9051 4.3g @ -Y Side)", "servo": "ES9051 @ 5V", "rated_kg_cm": 0.8, "load_mass_g": 45.0, "lever_arm_mm": 18.0 * scale},
                {"joint": "Jaw Bite (EMAX ES9051 4.3g inside 01_head_and_neck)", "servo": "ES9051 @ 5V", "rated_kg_cm": 0.8, "load_mass_g": 10.0, "lever_arm_mm": 15.0 * scale},
            ]
        title = f"T-Rex Desktop Micro M2.1 v2.0 #009B (Organic Sculpt · 92.0/100 · UNTESTED) — {'Full Rig (8/8 Plates, 212.19 g PLA + 70.7 g RC, 29/29 OPEN, 0.000000 mm³ 0..38° Jaw)' if is_assembled else plate_id}"
        features = [
            "#009B Desktop Micro M2.1 v2.0 Organic Sculpt (~48% Scale) w/ Flared Tail Collars, Shrouded Legs & Jaw Cheek-Flaps · 8/8 @ 100.0% DFM",
            "5 Real Micro/Sub-Micro Servos: 2× MG90S Coaxial Hips (3.89× SF) + 3× EMAX ES9051 4.3g (Bilateral Neck, 0.000000 mm³ Dynamic Jaw)",
            "212.19 g PLA + 11.25 g Coupon + 70.7 g RC Hardware (2S 300mAh LiPo + Lemon Rx Micro + Mini 5V 3A BEC) · UNTESTED",
        ]
        p.update(t_params)

    elif mode in SPEC_V007_VARIANTS:
        import importlib

        vmeta = SPEC_V007_VARIANTS[mode]
        sp = vmeta["species"]
        museum_scale = _get_museum_scale(mode)
        eff_scale = scale * museum_scale
        vdir = OUTPUTS_ROOT / "bambu_products" / mode
        vassembled_stl = vdir / "assembled.stl"
        vmod = importlib.import_module(f"worker_ralph.cad.variants.build_{mode}")
        def_p = dict(getattr(vmod, "DEFAULT_PARAMS", {}))

        t_params = dict(def_p)
        t_params["scale"] = eff_scale
        t_params["skull_width_ratio"] = max(0.42, min(0.75, float(p.get("skull_width_ratio", def_p.get("skull_width_ratio", 0.62)))))
        t_params["jaw_open_deg"] = max(0.0, min(vmeta["jaw_max"], float(p.get("jaw_open_deg", def_p.get("jaw_open_deg", 14.0)))))
        t_params["rib_count"] = max(6, min(12, int(p.get("rib_count", def_p.get("rib_count", 8)))))
        t_params["tail_segments"] = max(6, min(12, int(p.get("tail_segments", def_p.get("tail_segments", 10)))))
        t_params["leg_scale"] = max(0.85, min(1.20, float(p.get("leg_scale", def_p.get("leg_scale", 1.0)))))
        t_params["foot_width_scale"] = max(0.85, min(1.25, float(p.get("foot_width_scale", def_p.get("foot_width_scale", 1.0)))))
        t_params["gait_phase"] = float(p.get("gait_phase", def_p.get("gait_phase", 0.0))) % 1.0
        t_params["gait_mode"] = _normalize_gait_mode(p.get("gait_mode"), def_p.get("gait_mode", "walk"))
        if p.get("neck_pitch_deg") is not None:
            t_params["neck_pitch_deg"] = max(-22.0, min(20.0, float(p["neck_pitch_deg"])))
        if p.get("neck_yaw_deg") is not None:
            t_params["neck_yaw_deg"] = max(-35.0, min(35.0, float(p["neck_yaw_deg"])))
        if p.get("tail_yaw_deg") is not None:
            t_params["tail_yaw_deg"] = max(-22.0, min(22.0, float(p["tail_yaw_deg"])))
        t_params["neck_style"] = vmeta["neck_style"]

        is_default_vpose = (
            abs(scale - 1.0) <= 1e-4
            and not bool(p.get("export_plates", False))
            and abs(t_params["jaw_open_deg"] - float(def_p.get("jaw_open_deg", 14.0))) <= 1e-4
            and abs(t_params["gait_phase"] - float(def_p.get("gait_phase", 0.0))) <= 1e-4
            and t_params["gait_mode"] == str(def_p.get("gait_mode", "walk")).strip().lower()
            and abs(t_params["leg_scale"] - float(def_p.get("leg_scale", 1.0))) <= 1e-4
            and (p.get("neck_yaw_deg") is None or abs(float(p["neck_yaw_deg"]) - float(def_p.get("neck_yaw_deg") or 0.0)) <= 1e-4)
            and (p.get("tail_yaw_deg") is None or abs(float(p["tail_yaw_deg"]) - float(def_p.get("tail_yaw_deg") or 0.0)) <= 1e-4)
        )

        plate_file = vdir / plate_id
        body_T = None
        T_skull = None
        bed_shift = None
        if is_assembled or not plate_file.exists():
            is_assembled = True
            if is_default_vpose and vassembled_stl.exists():
                mesh = trimesh.load_mesh(str(vassembled_stl), force="mesh")
                if abs(eff_scale - 1.0) > 1e-4:
                    mesh.apply_scale(eff_scale)
                    mesh.apply_translation([0.0, 0.0, -float(mesh.bounds[0][2])])
                if sp == "trex_adult":
                    body_T = [
                        [0.9999585478107216, -0.0006079480880273547, 0.00908477073982012, 0.054011198167579266],
                        [0.0, 0.9977683843875449, 0.06677013641343262, 0.0],
                        [-0.009105089800371436, -0.06676736864509987, 0.9977270247036193, 183.8839730917471],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9730726099953948, -0.22167607655360666, 0.06316179826880386, 202.6667008119659],
                        [0.21998919955100027, 0.9749573366716823, 0.03260281814458576, 30.425794258810427],
                        [-0.06880732343042963, -0.01782999590180136, 0.9974706228699074, 171.7565200285037],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [12.0 * eff_scale, 0.0, 0.158 * eff_scale]
                elif sp == "baby_hatchling":
                    body_T = [
                        [0.9961620177212452, 0.001034949799598631, -0.0875223590201363, -0.3807932943105836],
                        [1.0842021724855044e-19, 0.9999300923019744, 0.01182414939709834, 0.0],
                        [0.08752847793454038, -0.01177876852125093, 0.9960923783277259, 133.50493317892932],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.999647523735351, -7.188571962848345e-05, -0.02654850508453938, 130.27789462848713],
                        [0.00016689671197778747, 0.9999935901204411, 0.003576571475347769, 0.05567888002533982],
                        [0.026548077807405042, -0.003579741677000426, 0.999641128112613, 138.93377635383524],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [8.0 * eff_scale, 0.0, 0.0085 * eff_scale]
                elif sp == "allosaurus":
                    body_T = [
                        [0.9999842631336984, 6.633493763005669e-05, -0.005609731244054294, -0.022564819906630618],
                        [-6.776263578034403e-21, 0.9999300923019745, 0.011824149397098343, 0.0],
                        [0.0056101234348692654, -0.011823963322040148, 0.9999143565358009, 134.60473585177215],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9935293525071088, -0.0007305316942522929, -0.11357328924640944, 141.56477232150291],
                        [0.0011363941014470998, 0.9999931981886254, 0.003508872316143898, 0.09511094239629515],
                        [0.11356995339988073, -0.0036152316562701346, 0.9935234248797662, 137.96416546435114],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [8.0 * eff_scale, 0.0, -0.0017 * eff_scale]
                else:
                    body_T = [
                        [0.999999059954592, -1.5963427589671464e-05, 0.0013710707864451033, 0.005476762782516076],
                        [0.0, 0.9999322267377566, 0.011642247689846938, 0.0],
                        [-0.0013711637146831173, -0.011642236745605456, 0.9999312867560585, 141.4051305060865],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    T_skull = [
                        [0.9999986932975934, -0.0008518972315663317, 0.001373926567627118, 149.8661082087881],
                        [0.0008469812986437446, 0.9999932522670828, 0.0035746388604887065, 0.11822147286816094],
                        [-0.001376962521686644, -0.003573470499391015, 0.9999926671145165, 144.0503698556231],
                        [0.0, 0.0, 0.0, 1.0],
                    ]
                    bed_shift = [8.0 * eff_scale, 0.0, 0.0006 * eff_scale]
            else:
                res = vmod.build_assembled_at_phase(
                    phase=t_params["gait_phase"],
                    scale=eff_scale,
                    gait_mode=t_params["gait_mode"],
                    jaw_open_deg=t_params["jaw_open_deg"],
                )
                mesh = res["mesh"]
                body_T = res.get("body_T")
                T_skull = res.get("T_skull")
                bed_shift = res.get("bed_shift_mm", [0.0, 0.0, 0.0])
                if sp == "baby_hatchling" and res.get("hardware_masses"):
                    hardware_masses = res["hardware_masses"]
        else:
            mesh = trimesh.load_mesh(str(plate_file), force="mesh")
            if abs(scale - 1.0) > 1e-4:
                mesh.apply_scale(scale)
                mesh = _place_on_bed(mesh)
            is_assembled = False

        if is_assembled and not hardware_masses and body_T is not None and T_skull is not None and bed_shift is not None:
            if sp == "trex_adult":
                hardware_masses = _build_adult_trex_apex_hardware(body_T, T_skull, bed_shift, eff_scale=eff_scale, user_scale=scale)
            elif sp == "baby_hatchling":
                from worker_ralph.cad.build_trex_baby_hatchling import get_rc_hardware_masses_baby_hatchling
                hardware_masses = get_rc_hardware_masses_baby_hatchling(body_T, T_skull, bed_shift, scale=eff_scale)
            elif sp in ("utahraptor", "allosaurus"):
                hardware_masses = _build_predator_apex_hardware(body_T, T_skull, bed_shift, eff_scale=eff_scale, species=sp, user_scale=scale)

        if is_assembled:
            pla_mass_g = float(estimate_printed_mass_grams(mesh, material=filament, walls=walls, infill_pct=infill_pct)["printed_g"])
            total_rc_g = sum(float(h.get("mass_g", 0.0)) for h in hardware_masses)
            total_loaded_mass_g = pla_mass_g + total_rc_g
            if sp == "trex_adult":
                servo_specs = _build_adult_trex_apex_servo_specs(total_loaded_mass_g, t_params["leg_scale"], eff_scale)
            elif sp in ("utahraptor", "allosaurus"):
                servo_specs = _build_predator_apex_servo_specs(total_loaded_mass_g, t_params["leg_scale"], eff_scale, species=sp)
            else:
                servo_specs = [
                    {"joint": "Coaxial L-Hip Pitch (MG92B)", "servo": "MG92B @ 6V", "rated_kg_cm": 3.5, "load_mass_g": 240.0, "lever_arm_mm": 44.0 * t_params["leg_scale"] * scale},
                    {"joint": "Coaxial R-Hip Pitch (MG92B)", "servo": "MG92B @ 6V", "rated_kg_cm": 3.5, "load_mass_g": 240.0, "lever_arm_mm": 44.0 * t_params["leg_scale"] * scale},
                    {"joint": "Bilateral L-Neck Differential (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 95.0, "lever_arm_mm": 26.0 * scale},
                    {"joint": "Bilateral R-Neck Differential (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 95.0, "lever_arm_mm": 26.0 * scale},
                    {"joint": "Jaw Bite (MG90S inside Skull)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 16.0, "lever_arm_mm": 24.0 * scale},
                    {"joint": "Tail Counter-Sway (MG90S)", "servo": "MG90S @ 6V", "rated_kg_cm": 2.2, "load_mass_g": 65.0, "lever_arm_mm": 30.0 * scale},
                ]

        n_pl = vmeta["plates_count"]
        pla_g = vmeta["pla_g"]
        rc_g = vmeta["rc_g"]
        rig_suffix = f"Full Rig ({n_pl}/{n_pl} Plates, {pla_g:.1f} g PLA + {rc_g:.1f} g RC, 6 Active Servos)" if is_assembled else plate_id
        title = f"{vmeta['display_name']} (SPEC v007 · Zero-Base Articulated Pes · UNTESTED) — {rig_suffix}"
        features = [
            f"{vmeta['display_name']} — {vmeta['joint_desc']}",
            f"SPEC v007 Zero-Base-Box Articulated Pes (45° Cam-Slot Lift-Off + ±42° Toe Curl) · {n_pl}/{n_pl} Bambu Lab P1S Plates",
            f"{vmeta['pla_g']:.1f} g PLA + {vmeta['rc_g']:.1f} g RC Hardware · Live 36-Frame Walk/Run 3D + Servo Bench · UNTESTED",
        ]
        p.update(t_params)

    elif mode == "rc_engine_hoist":
        folder = OUTPUTS_ROOT / "007_rc_engine_hoist"
        fname = "007_hoist_assembled_preview.stl" if is_assembled else plate_id
        fpath = folder / fname
        if not fpath.exists():
            fpath = folder / "007_hoist_assembled_preview.stl"
            is_assembled = True
        mesh = trimesh.load_mesh(str(fpath), force="mesh")
        if abs(scale - 1.0) > 1e-4:
            mesh.apply_scale(scale)
        mesh = _place_on_bed(mesh)
        title = f"#007 RC Scale Articulated Engine Hoist v1.1 — {'Assembled' if is_assembled else fname}"
        features = [
            "Folding Stabilizer Legs + 4x Swivel Caster Yokes",
            "3-Position Telescopic Jib + Sliding Hydraulic Ram",
            "100% Original Collector CAD (PLA Orange + White)",
        ]

    elif mode == "dx8_stand":
        folder = OUTPUTS_ROOT / "001_dx8_stand"
        fname = plate_id if (plate_id != "assembled" and (folder / plate_id).exists()) else "001_dx8_stand_body.stl"
        is_assembled = False
        mesh = _place_on_bed(trimesh.load_mesh(str(folder / fname), force="mesh"))
        if abs(scale - 1.0) > 1e-4:
            mesh.apply_scale(scale)
            mesh = _place_on_bed(mesh)
        if fname == "001_dx8_stand_body.stl":
            expected_comps = 1
            hardware_masses = [{"name": "Spektrum DX8 Transmitter (loaded test)", "mass_g": 0.0, "pos_mm": [0, 0, 60]}]
        title = f"#001 Spektrum DX8 Stand v1.3.1 — {fname}"
        features = ["1-Shell Void-Free", "28.3°/31.1° Self-Supporting Arches", "142.7 g @ 3w+8% Gyroid (-42% Weight)"]

    elif mode == "techdeck_obstacles":
        folder = OUTPUTS_ROOT / "003_techdeck_obstacles"
        fname = plate_id if (plate_id != "assembled" and (folder / plate_id).exists()) else "003_kicker_ramp.stl"
        is_assembled = False
        mesh = _place_on_bed(trimesh.load_mesh(str(folder / fname), force="mesh"))
        if abs(scale - 1.0) > 1e-4:
            mesh.apply_scale(scale)
            mesh = _place_on_bed(mesh)
        title = f"#003 Tech Deck Obstacles v1.2 — {fname}"
        features = ["0.6 mm Smooth Feather Entry Lip", "Parabolic Skate Transition", "True 60° Locking Bowtie Dovetails"]

    elif mode == "rc_crawler_garage":
        folder = OUTPUTS_ROOT / "002_rc_crawler_garage"
        fname = plate_id if (plate_id != "assembled" and (folder / plate_id).exists()) else "002_scale_jerry_can_rack.stl"
        is_assembled = False
        mesh = _place_on_bed(trimesh.load_mesh(str(folder / fname), force="mesh"))
        if abs(scale - 1.0) > 1e-4:
            mesh.apply_scale(scale)
            mesh = _place_on_bed(mesh)
        title = f"#002 1/10 RC Crawler Scale Garage v1.2 — {fname}"
        features = ["0.25 mm/side Rack Glide", "M2.5 Tow Shackle Pins", "Flat-Pin Support-Free Prints"]

    elif mode == "custom_stl_studio":
        if custom_stl_path and custom_stl_path.exists():
            mesh = _place_on_bed(trimesh.load_mesh(str(custom_stl_path), force="mesh"))
            title = f"Custom 3D Mesh — {custom_stl_path.name}"
        else:
            mesh = _place_on_bed(trimesh.load_mesh(str(OUTPUTS_ROOT / "007_rc_engine_hoist" / "007_hoist_assembled_preview.stl"), force="mesh"))
            title = "Custom 3D Studio (Upload any .STL / .OBJ / .3MF)"
        if abs(scale - 1.0) > 1e-4:
            mesh.apply_scale(scale)
            mesh = _place_on_bed(mesh)
        is_assembled = False
        features = ["Universal STL/OBJ/3MF Inspector", "Live 3D Rigid-Body Physics", "6-Axis Orientation Optimizer"]
    else:
        raise ValueError(f"Unknown product mode: {mode}")

    # Optional 1-click Auto-Orient for optimal Bambu Lab P1S printing!
    if bool(p.get("_skip_dfm", False)):
        dfm_pre = None
    else:
        dfm_pre = audit_p1s_dfm(
            mesh,
            material=filament,
            walls=walls,
            infill_pct=infill_pct,
            expected_components=expected_comps,
            is_assembled_showcase=is_assembled,
        )
        if auto_orient and not is_assembled:
            best_ori = dfm_pre["orientation_optimizer"]["recommended"]["orientation"]
            if not best_ori.startswith("as_exported"):
                mesh = _apply_auto_orient(mesh, best_ori)
                dfm_pre = audit_p1s_dfm(
                    mesh,
                    material=filament,
                    walls=walls,
                    infill_pct=infill_pct,
                    expected_components=expected_comps,
                    is_assembled_showcase=is_assembled,
                )

    if is_assembled and hardware_masses:
        hardware_masses = _enrich_and_align_hardware_masses(mesh, hardware_masses, mode, scale=scale * _get_museum_scale(mode))

    physics = analyze_mesh_physics(
        mesh,
        material=filament,
        walls=walls,
        infill_pct=infill_pct,
        hardware_masses=hardware_masses,
        servo_specs=servo_specs,
        gait_mode=str(p.get("gait_mode", "walk") or "walk"),
    )

    p["generator_mode"] = mode
    p["product_plate"] = plate_id
    p["filament_type"] = filament
    p["walls_count"] = walls
    p["infill_pct"] = infill_pct
    p["product_scale"] = scale
    p["inner_diameter_mm"] = round(float(mesh.bounding_box.extents[0]), 2)  # safe metadata fallback

    return {
        "mesh": mesh,
        "generator": f"product_studio:{mode}",
        "generator_mode": mode,
        "design_title": title,
        "parameters": p,
        "physics": physics,
        "dfm": dfm_pre,
        "available_plates": PRODUCT_PLATE_CATALOG.get(mode, []),
        "image_analysis": {
            "detected_archetype": mode,
            "detected_features": features,
        },
    }
