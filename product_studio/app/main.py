"""
FastAPI & Native Antigravity Sidecar Backend for the 3D Ring Creator Studio.

Provides:
- Native Antigravity Sidecar HTTP Server (`ANTIGRAVITY_SIDECAR_WEB_PORT`, `/preload.js`, `/_sidecar/*` Agent API bridge)
- Source Image Viewer & Blueprint Analysis (seeded with IMG_4325.jpeg, multi-image switching & upload)
- Real-time 3D Ring CAD Generation (Manifold3D + Trimesh watertight 2-manifold CSG)
- Per-Ring Change History, Parameter Diff Tracking, Undo, Redo, Save Checkpoint, & Reset to Checkpoint
- Interactive Chat & Feedback Iteration endpoint + Antigravity Skill CLI bridge
- ASTM US Ring Size calibration (Size 3 to 16, including Women's Size 4 & Men's Size 11)
- Multi-format CAD export (.stl, .obj, .3mf, .stp, .glb) & dropshipper printability checks
"""

import os
import re
import sys
import time
import json
import base64
import shutil
import datetime
import threading
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response, JSONResponse
from pydantic import BaseModel

from app.sizing import (
    US_RING_SIZES,
    METAL_MATERIALS,
    get_ring_size_info,
    evaluate_dropship_printability,
)
from app.exporters import export_all_formats
from app.generators.image_to_ring import generate_ring_from_image, analyze_uploaded_image
from app.chat_engine import parse_feedback_and_update_params
from app.ring_db import (
    init_ring_db,
    get_active_tab_id,
    set_active_tab_id,
    list_ring_tabs,
    get_tab_detail,
    save_tab_build_and_history,
    create_new_ring_tab,
    duplicate_ring_tab,
    rename_ring_tab,
    delete_ring_tab,
)

UPLOADS_DIR = BASE_DIR / "uploads"
OUTPUTS_DIR = BASE_DIR / "outputs"
STATIC_DIR = BASE_DIR / "static"
STATE_FILE = OUTPUTS_DIR / "session_state.json"

UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_IMAGE_NAME = "IMG_4325.jpeg"
root_example = BASE_DIR / DEFAULT_IMAGE_NAME
if root_example.exists() and not (UPLOADS_DIR / DEFAULT_IMAGE_NAME).exists():
    shutil.copy2(root_example, UPLOADS_DIR / DEFAULT_IMAGE_NAME)


DEFAULT_PARAMS: Dict[str, Any] = {
    "us_size": 9.0,
    "teeth_tiers": 6,
    "teeth_per_tier": 36,
    "tooth_length_scale": 1.35,
    "lattice_density": 16,
    "lattice_rows": 4,
    "strut_thickness_mm": 1.05,
    "inner_band_thickness_mm": 1.20,
    "bottom_width_mm": 6.2,
    "crown_height_mm": 5.95,
    "maw_diameter_ratio": 1.0,
    "open_throat": False,
    "solid_core_infill": False,
    "infill_recess_depth_mm": 0.82,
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
    "bezel_border_style": "smooth_step",
    "comfort_fit_mm": 0.25,
    "inner_engraving_text": "",
    "material_key": "oxidized_dark_silver",
    "generator_mode": "trex_walking_mech",
    "product_plate": "assembled",
    "product_scale": 1.0,
    "filament_type": "pla",
    "walls_count": 3,
    "infill_pct": 15.0,
    "auto_orient_best": False,
    "skull_width_ratio": 0.63,
    "jaw_open_deg": 24.0,
    "rib_count": 9,
    "tail_segments": 10,
    "leg_scale": 1.0,
    "foot_width_scale": 1.0,
    "gait_phase": 0.15,
    "neck_pitch_deg": -6.0,
    "neck_yaw_deg": 0.0,
    "custom_stl_path": "",
}

PARAM_LABELS: Dict[str, str] = {
    "us_size": "US Ring Size",
    "teeth_tiers": "Tooth Tiers",
    "teeth_per_tier": "Teeth/Tier",
    "tooth_length_scale": "Tooth Length",
    "crown_height_mm": "Crown Height",
    "maw_diameter_ratio": "Maw Ratio",
    "lattice_density": "Lattice Density",
    "lattice_rows": "Lattice Rows",
    "strut_thickness_mm": "Strut Thickness",
    "inner_band_thickness_mm": "Inner Band Wall",
    "bottom_width_mm": "Bottom Width",
    "relief_depth_mm": "Relief Depth",
    "invert_relief": "Invert Relief",
    "relief_profile": "Relief Solver",
    "symmetry_mode": "Symmetry Lock",
    "roi_cx": "ROI Center X",
    "roi_cy": "ROI Center Y",
    "roi_scale": "ROI Radius",
    "shank_profile": "Shank Profile",
    "lattice_style": "Lattice Style",
    "gemstone_mode": "Gemstone Seat",
    "bezel_border_style": "Bezel Border",
    "comfort_fit_mm": "Comfort Fit",
    "inner_engraving_text": "Inner Engraving",
    "material_key": "Metal Finish",
    "generator_mode": "CAD Mode",
    "open_throat": "Open Throat",
    "solid_core_infill": "Solid Core Infill (No Cavity)",
    "infill_recess_depth_mm": "Lattice Relief Pocket Depth",
    "product_plate": "Active Build Plate",
    "product_scale": "Product Scale",
    "filament_type": "P1S Filament",
    "walls_count": "Shell Walls",
    "infill_pct": "Gyroid Infill",
    "auto_orient_best": "Auto-Orient P1S",
    "skull_width_ratio": "Skull Width Ratio",
    "jaw_open_deg": "Jaw Opening",
    "rib_count": "Torso Ribs",
    "tail_segments": "Tail Segments",
    "leg_scale": "Leg Scale",
    "foot_width_scale": "Foot Width Scale",
    "gait_phase": "Walk Gait Phase",
    "neck_pitch_deg": "Neck Pitch",
    "neck_yaw_deg": "Neck Yaw",
}

PARAM_UNITS: Dict[str, str] = {
    "tooth_length_scale": "x",
    "crown_height_mm": " mm",
    "maw_diameter_ratio": "x",
    "strut_thickness_mm": " mm",
    "inner_band_thickness_mm": " mm",
    "bottom_width_mm": " mm",
    "relief_depth_mm": " mm",
    "comfort_fit_mm": " mm",
    "infill_recess_depth_mm": " mm",
    "product_scale": "x",
    "infill_pct": "%",
    "jaw_open_deg": "°",
    "neck_pitch_deg": "°",
    "neck_yaw_deg": "°",
    "leg_scale": "x",
    "foot_width_scale": "x",
}


def _fmt_param_val(key: str, val: Any) -> str:
    if isinstance(val, bool):
        return "Yes" if val else "No"
    unit = PARAM_UNITS.get(key, "")
    if isinstance(val, float):
        return f"{val:g}{unit}"
    return f"{val}{unit}"


def compute_param_diffs(
    old_params: Dict[str, Any],
    new_params: Dict[str, Any],
) -> List[str]:
    """Return a list of individual parameter change strings between old_params and new_params."""
    diffs: List[str] = []
    for k, label in PARAM_LABELS.items():
        if k in new_params and k in old_params:
            v_old = old_params[k]
            v_new = new_params[k]
            if isinstance(v_old, bool) or isinstance(v_new, bool):
                if bool(v_old) != bool(v_new):
                    diffs.append(f"{label}: {_fmt_param_val(k, v_old)} → {_fmt_param_val(k, v_new)}")
            elif isinstance(v_old, (int, float)) and isinstance(v_new, (int, float)):
                if abs(float(v_old) - float(v_new)) > 1e-3:
                    diffs.append(f"{label}: {_fmt_param_val(k, v_old)} → {_fmt_param_val(k, v_new)}")
            elif v_old != v_new:
                diffs.append(f"{label}: {v_old} → {v_new}")
    return diffs


def compute_param_diff_summary(
    old_params: Dict[str, Any],
    new_params: Dict[str, Any],
    fallback_reason: str = "Updated parameters",
) -> str:
    diffs = compute_param_diffs(old_params, new_params)
    if diffs:
        return ", ".join(diffs[:3]) + (f" (+{len(diffs)-3} more)" if len(diffs) > 3 else "")
    return fallback_reason


def get_or_init_ring_history(
    state: Dict[str, Any],
    image_name: str,
    initial_params: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if initial_params is None:
        initial_params = state.get("parameters") or dict(DEFAULT_PARAMS)
    ring_histories = state.setdefault("ring_histories", {})
    if image_name not in ring_histories or not ring_histories[image_name].get("entries"):
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        init_entry = {
            "step": 1,
            "timestamp": now_iso,
            "summary": "Initial Save Point (Blueprint Default)",
            "source": "checkpoint",
            "changes": ["Initialized 3D Ring from Source Blueprint"],
            "is_checkpoint": True,
            "checkpoint_name": "Ckpt #1 (Initial)",
            "parameters": dict(initial_params),
        }
        ring_histories[image_name] = {
            "ring_id": image_name,
            "entries": [init_entry],
            "cursor": 0,
            "checkpoint_count": 1,
            "last_checkpoint": dict(init_entry),
        }
    else:
        # Ensure all entries have enriched `changes` and `source` fields for UI display
        entries = ring_histories[image_name]["entries"]
        for idx, entry in enumerate(entries):
            if "changes" not in entry or not isinstance(entry["changes"], list):
                if idx == 0:
                    entry["changes"] = ["Initial Save Point"]
                else:
                    prev_p = entries[idx - 1].get("parameters") or DEFAULT_PARAMS
                    cur_p = entry.get("parameters") or DEFAULT_PARAMS
                    computed = compute_param_diffs(prev_p, cur_p)
                    entry["changes"] = computed if computed else [entry.get("summary", "Updated 3D model")]
            if "source" not in entry:
                summary_str = str(entry.get("summary", "")).lower()
                if entry.get("is_checkpoint"):
                    entry["source"] = "checkpoint"
                elif "cli" in summary_str or "antigravity" in summary_str or "chat" in summary_str:
                    entry["source"] = "agent"
                elif "reset" in summary_str:
                    entry["source"] = "reset"
                else:
                    entry["source"] = "slider"
    return ring_histories[image_name]


get_ring_history_payload = get_or_init_ring_history


def append_ring_history_entry(
    state: Dict[str, Any],
    image_name: str,
    new_params: Dict[str, Any],
    summary: str,
    is_checkpoint: bool = False,
    checkpoint_name: Optional[str] = None,
    source: Optional[str] = None,
    changes: Optional[List[str]] = None,
) -> Dict[str, Any]:
    rec = get_or_init_ring_history(state, image_name, new_params)
    entries = rec["entries"]
    cursor = int(rec.get("cursor", len(entries) - 1))

    prev_params = entries[cursor].get("parameters", DEFAULT_PARAMS) if entries and 0 <= cursor < len(entries) else DEFAULT_PARAMS
    diff_list = changes if changes is not None else compute_param_diffs(prev_params, new_params)
    if not diff_list:
        diff_list = [summary]

    step_num = len(entries) + 1
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()

    if is_checkpoint and not checkpoint_name:
        rec["checkpoint_count"] = int(rec.get("checkpoint_count", 1)) + 1
        checkpoint_name = f"Ckpt #{rec['checkpoint_count']}"

    if not source:
        if is_checkpoint:
            source = "checkpoint"
        elif "cli" in summary.lower() or "antigravity" in summary.lower() or "chat" in summary.lower():
            source = "agent"
        else:
            source = "slider"

    entry = {
        "step": step_num,
        "timestamp": now_iso,
        "summary": summary,
        "source": source,
        "changes": diff_list,
        "is_checkpoint": bool(is_checkpoint),
        "checkpoint_name": checkpoint_name,
        "parameters": dict(new_params),
    }
    entries.append(entry)
    rec["cursor"] = len(entries) - 1
    if is_checkpoint:
        rec["last_checkpoint"] = dict(entry)
    return rec


def load_session_state() -> Dict[str, Any]:
    state: Dict[str, Any]
    if STATE_FILE.exists():
        try:
            state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            state = {}
    else:
        state = {}

    if not state:
        state = {
            "revision": 0,
            "active_image": DEFAULT_IMAGE_NAME if (UPLOADS_DIR / DEFAULT_IMAGE_NAME).exists() else None,
            "parameters": dict(DEFAULT_PARAMS),
            "chat_history": [],
            "ring_histories": {},
            "last_build": None,
        }

    init_ring_db(DEFAULT_PARAMS, state)
    active_tab_id = state.get("active_tab_id") or get_active_tab_id()
    tab_detail = get_tab_detail(active_tab_id)
    if tab_detail is None:
        active_tab_id = get_active_tab_id()
        tab_detail = get_tab_detail(active_tab_id)

    state["active_tab_id"] = active_tab_id
    img = state.get("active_image") or DEFAULT_IMAGE_NAME
    if tab_detail:
        state.setdefault("ring_histories", {})[img] = tab_detail["ring_history"]
    else:
        get_or_init_ring_history(state, img, state.get("parameters") or dict(DEFAULT_PARAMS))
    return state


def save_session_state(state: Dict[str, Any], sync_db: bool = True) -> None:
    tmp_file = STATE_FILE.with_suffix(".json.tmp")
    tmp_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
    tmp_file.replace(STATE_FILE)
    if sync_db:
        active_tab_id = state.get("active_tab_id") or get_active_tab_id()
        img = state.get("active_image") or DEFAULT_IMAGE_NAME
        ring_hist = (state.get("ring_histories") or {}).get(img)
        save_tab_build_and_history(
            tab_id=active_tab_id,
            parameters=state.get("parameters") or dict(DEFAULT_PARAMS),
            build_report=state.get("last_build") or {},
            active_image=img,
            ring_history=ring_hist,
        )


def build_and_export_current_ring(
    params: Dict[str, Any],
    image_filename: Optional[str] = None,
    reason: str = "Initial build",
) -> Dict[str, Any]:
    """Run the 3D CAD generator, evaluate dropshipper printability, and export STL/OBJ/3MF/STP/GLB."""
    t0 = time.time()
    img_path = (UPLOADS_DIR / image_filename) if image_filename else None
    if img_path and not img_path.exists():
        img_path = None

    gen_res = generate_ring_from_image(img_path, params)
    mesh = gen_res["mesh"]
    applied_params = {
        k: v
        for k, v in {**DEFAULT_PARAMS, **params, **gen_res["parameters"]}.items()
        if not str(k).startswith("_")
    }
    us_size = float(applied_params.get("us_size", params.get("us_size", 9.0)))
    mat_key = str(params.get("material_key", "oxidized_dark_silver"))

    applied_params["material_key"] = mat_key
    applied_params["generator_mode"] = gen_res.get("generator_mode", params.get("generator_mode", "sandworm_lattice"))

    size_tag = f"us{us_size:g}".replace(".", "_")
    mode_tag = applied_params["generator_mode"]
    base_name = f"ring_{mode_tag}_{size_tag}"

    exports = export_all_formats(
        mesh=mesh,
        output_dir=OUTPUTS_DIR,
        base_name=base_name,
        metadata={
            "title": gen_res["design_title"],
            "us_ring_size": us_size,
            "inner_diameter_mm": applied_params["inner_diameter_mm"],
            "material": mat_key,
        },
    )

    for ext in ("stl", "obj", "3mf", "stp", "glb"):
        src = OUTPUTS_DIR / exports["filenames"][ext]
        dst = OUTPUTS_DIR / f"current_ring.{ext}"
        if src != dst:
            shutil.copy2(src, dst)

    vol_mm3 = abs(float(mesh.volume))
    area_mm2 = float(mesh.area)
    bbox_mm = [float(x) for x in mesh.extents]
    is_product = bool(gen_res.get("physics") and gen_res.get("dfm"))

    if is_product:
        phys = gen_res["physics"]
        dfm = gen_res["dfm"]
        stab = phys["stability"]
        mass_d = phys["mass"]
        s_info = get_ring_size_info(us_size)
        # Merge P1S DFM checks + Real 3D Physics Stability & Servo Torque checks!
        combined_checks = list(dfm["checks"])
        combined_checks.append({
            "name": f"3D Physics Balance ({stab['grade']})",
            "passed": bool(stab["is_stable"]),
            "detail": (
                f"CoM={phys['center_of_mass_mm']} mm | Tipping margin={stab['tipping_margin_mm']:+.1f} mm "
                f"({stab['min_tipping_angle_deg']:+.1f}°) | Support hull={stab['support_polygon_area_mm2']:.0f} mm² "
                f"| Total mass={mass_d['total_g']:.1f} g ({mass_d['printed_g']:.1f} g print + {mass_d['hardware_g']:.1f} g HW)"
            ),
        })
        if phys.get("servos"):
            sf_min = phys.get("min_servo_safety_factor") or 0.0
            s_summary = ", ".join(f"{sv['joint'].split('(')[0].strip()}: {sv['safety_factor']}x" for sv in phys["servos"])
            combined_checks.append({
                "name": f"Servo Torque Safety Factor (Min {sf_min:.2f}x >= 2.0x)",
                "passed": all(sv["passed"] for sv in phys["servos"]),
                "detail": s_summary,
            })

        printability = {
            "us_size_info": {
                **s_info,
                "label": f"P1S {bbox_mm[0]:.0f}×{bbox_mm[1]:.0f}×{bbox_mm[2]:.0f} mm",
                "inner_diameter_mm": round(bbox_mm[0], 2),
                "inner_circumference_mm": round(bbox_mm[1], 2),
            },
            "volume_cm3": round(vol_mm3 / 1000.0, 2),
            "weight_grams": round(float(mass_d["total_g"]), 2),
            "weight_troy_oz": round(float(mass_d["total_g"]) / 31.1035, 3),
            "estimated_dropship_cost_usd": round(float(dfm["mass_and_time"]["est_filament_cost_usd"]), 2),
            "selected_material": f"{mass_d['material_name']} (P1S 0.4 mm)",
            "dfm_score_100": float(dfm["dfm_score_pct"]),
            "foundry_isotropic_scale_factor": 1.0,
            "foundry_shrinkage_compensation_pct": 0.0,
            "optimal_build_orientation": dfm["orientation_optimizer"]["recommended"]["orientation"],
            "material_estimates": {},
            "checks": combined_checks,
            "p1s_print_hours": dfm["mass_and_time"]["est_print_hours_p1s"],
            "process_summary": f"Bambu P1S FDM • ~{dfm['mass_and_time']['est_print_hours_p1s']:.1f} h • {stab['grade']}",
        }
        iso_scale = 1.0
    else:
        min_feat = min(
            float(applied_params.get("strut_thickness_mm", 1.15)),
            float(applied_params.get("inner_band_thickness_mm", 1.25)),
        )
        printability = evaluate_dropship_printability(
            volume_mm3=vol_mm3,
            Surface_area_mm2=area_mm2,
            bbox_mm=bbox_mm,
            us_size=us_size,
            min_feature_mm=min_feat,
            is_watertight=bool(mesh.is_watertight),
            material_key=mat_key,
        )
        # Step 79 & Step 95: Export pre-scaled wax casting STL & Foundry Production Spec Sheet (.json + .md)
        iso_scale = float(printability.get("foundry_isotropic_scale_factor", 1.0165))
        wax_stl_path = OUTPUTS_DIR / "current_ring_wax_prescaled.stl"
        if abs(iso_scale - 1.0) > 1e-4:
            wax_mesh = mesh.copy()
            wax_mesh.apply_scale(iso_scale)
            wax_mesh.export(str(wax_stl_path), file_type="stl")
        else:
            shutil.copy2(OUTPUTS_DIR / "current_ring.stl", wax_stl_path)

    elapsed_ms = int(round((time.time() - t0) * 1000))
    ts = int(time.time() * 1000)

    s_info = printability["us_size_info"]
    if is_product:
        foundry_manifest = {
            "is_product_mode": True,
            "printer_profile": "Bambu Lab P1S (256x256x256 mm build volume, 0.4 mm nozzle, 0.20 mm layer height)",
            "design_title": gen_res["design_title"],
            "generator_mode": applied_params["generator_mode"],
            "product_plate": applied_params.get("product_plate", "assembled"),
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "build_time_ms": elapsed_ms,
            "bounding_box_mm": [round(b, 2) for b in bbox_mm],
            "fits_p1s_bed_256mm": bool(bbox_mm[0] <= 256.0 and bbox_mm[1] <= 256.0 and bbox_mm[2] <= 256.0),
            "filament": {
                "filament_type": applied_params.get("filament_type", "pla"),
                "selected_material": printability["selected_material"],
                "walls_count": int(applied_params.get("walls_count", 3)),
                "infill_pct": float(applied_params.get("infill_pct", 15.0)),
                "est_filament_cost_usd": printability["estimated_dropship_cost_usd"],
                "est_print_hours_p1s": printability["p1s_print_hours"],
            },
            "mass_g": {
                "printed_g": round(float(mass_d["printed_g"]), 2),
                "hardware_g": round(float(mass_d["hardware_g"]), 2),
                "total_g": round(float(mass_d["total_g"]), 2),
            },
            "physics": {
                "center_of_mass_mm": phys["center_of_mass_mm"],
                "stability_grade": stab["grade"],
                "is_stable": bool(stab["is_stable"]),
                "tipping_margin_mm": stab["tipping_margin_mm"],
                "min_tipping_angle_deg": stab["min_tipping_angle_deg"],
                "support_polygon_area_mm2": stab["support_polygon_area_mm2"],
            },
            "optimal_build_orientation": printability["optimal_build_orientation"],
            "dfm_readiness_score_100": printability["dfm_score_100"],
            "checks": printability["checks"],
            "exports": {
                **exports["filenames"],
            },
        }
        md_lines = [
            f"# Bambu Lab P1S Production Spec Sheet — {gen_res['design_title']}",
            "- **Printer**: Bambu Lab P1S (`256×256×256 mm`, `0.4 mm` nozzle, `0.20 mm` layer height)",
            f"- **Build Plate / Mode**: `{applied_params.get('product_plate', 'assembled')}` (`{applied_params['generator_mode']}`)",
            f"- **Bounding Box**: `{bbox_mm[0]:.1f} × {bbox_mm[1]:.1f} × {bbox_mm[2]:.1f} mm`",
            f"- **Mesh Topology**: `{len(mesh.faces):,}` faces, `{len(mesh.vertices):,}` vertices, Watertight 2-Manifold = `{mesh.is_watertight}`",
            f"- **Filament & Slicer**: {printability['selected_material']} • `{int(applied_params.get('walls_count', 3))}` walls • `{float(applied_params.get('infill_pct', 15.0)):.0f}%` infill",
            f"- **Mass Breakdown**: `{mass_d['total_g']:.1f} g` total (`{mass_d['printed_g']:.1f} g` printed + `{mass_d['hardware_g']:.1f} g` hardware)",
            f"- **Est. Print Time & Filament Cost**: `~{printability['p1s_print_hours']:.1f} h` • `${printability['estimated_dropship_cost_usd']:.2f}`",
            f"- **3D Physics Balance**: `{stab['grade']}` • Tipping Margin `{stab['tipping_margin_mm']:+.1f} mm` (`{stab['min_tipping_angle_deg']:+.1f}°`) • CoM `{phys['center_of_mass_mm']} mm`",
            f"- **Optimal P1S Orientation**: `{printability['optimal_build_orientation']}`",
            f"- **P1S DFM Score**: `{printability['dfm_score_100']}/100`",
        ]
    else:
        foundry_manifest = {
            "design_title": gen_res["design_title"],
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "build_time_ms": elapsed_ms,
            "sizing": s_info,
            "selected_material": printability["selected_material"],
            "material_key": mat_key,
            "foundry_shrinkage_compensation_pct": printability["foundry_shrinkage_compensation_pct"],
            "foundry_isotropic_scale_factor": iso_scale,
            "optimal_build_orientation": printability["optimal_build_orientation"],
            "sprue_specification": {
                "location": "Bottom Palm Shank Center (theta = -90 deg, Z = 0.0 mm)",
                "pad_dimensions_mm": "3.5 x 5.2 mm un-perforated solid bridge pad",
                "recommended_sprue_diameter_mm": 3.2,
            },
            "finish_zones": applied_params.get("finish_zones", {
                "high_polish_collar": "Top concentric circular bezel rims & inner court comfort-fit bore",
                "satin_arch_shoulder": "Outer diamond lattice struts & front/back arch border rails",
                "oxidized_patina_recess": "Deep Sandworm Maw funnel cavity, central abyssal pit, & recessed inner gallery",
            }),
            "dfm_readiness_score_100": printability["dfm_score_100"],
            "chvorinov_solidification_modulus_mm": printability.get("chvorinov_solidification_modulus_mm", 0.439),
            "est_radial_crush_yield_load_n": printability.get("est_radial_crush_yield_load_n", 517.4),
            "exports": {
                **exports["filenames"],
                "wax_prescaled_stl": "current_ring_wax_prescaled.stl",
            },
            "material_estimates": printability["material_estimates"],
        }
        md_lines = [
            f"# Production Spec Sheet — {gen_res['design_title']}",
            f"- **Envelope / Size**: {s_info['label']}",
            f"- **Mesh Topology**: `{len(mesh.faces):,}` faces, `{len(mesh.vertices):,}` vertices, Watertight 2-Manifold = `{mesh.is_watertight}`",
            f"- **Selected Material**: {printability['selected_material']} (`{printability['weight_grams']} g`)",
            f"- **Optimal 3D Print Orientation**: `{printability['optimal_build_orientation']}`",
            f"- **DFM Score**: `{printability['dfm_score_100']}/100`",
        ]
    (OUTPUTS_DIR / "foundry_spec_sheet.json").write_text(json.dumps(foundry_manifest, indent=2), encoding="utf-8")
    (OUTPUTS_DIR / "foundry_spec_sheet.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    build_report = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "build_time_ms": elapsed_ms,
        "reason": reason,
        "design_title": gen_res["design_title"],
        "generator": gen_res["generator"],
        "generator_mode": applied_params["generator_mode"],
        "is_product_mode": is_product,
        "active_image": image_filename,
        "active_image_url": f"/uploads/{image_filename}" if image_filename else None,
        "image_analysis": gen_res.get("image_analysis"),
        "gemstone_spec": gen_res.get("gemstone_spec") or applied_params.get("gemstone_spec"),
        "parameters": applied_params,
        "physics": gen_res.get("physics"),
        "dfm": gen_res.get("dfm"),
        "available_plates": gen_res.get("available_plates", []),
        "mesh_stats": {
            "vertices": int(len(mesh.vertices)),
            "faces": int(len(mesh.faces)),
            "is_watertight": bool(mesh.is_watertight),
            "volume_mm3": round(vol_mm3, 2),
            "surface_area_mm2": round(area_mm2, 2),
            "bounding_box_mm": [round(x, 2) for x in bbox_mm],
            "bounds_min_mm": [round(float(x), 2) for x in mesh.bounds[0]],
            "bounds_max_mm": [round(float(x), 2) for x in mesh.bounds[1]],
        },
        "printability": printability,
        "exports": {
            "stl": f"{exports['stl']}?t={ts}",
            "obj": f"{exports['obj']}?t={ts}",
            "3mf": f"{exports['3mf']}?t={ts}",
            "stp": f"{exports['stp']}?t={ts}",
            "glb": f"{exports['glb']}?t={ts}",
            "filenames": exports["filenames"],
            "file_sizes_kb": exports["file_sizes_kb"],
        },
    }
    return build_report


from contextlib import asynccontextmanager


@asynccontextmanager
async def _studio_lifespan(_app: FastAPI):
    ensure_initial_build()
    yield


app = FastAPI(
    title="Antigravity 3D Product Studio Sidecar",
    description="Native Antigravity Sidecar for Bambu Lab P1S 3D Products, Physics, DFM & Rings",
    version="2.1.0",
    lifespan=_studio_lifespan,
)


@app.middleware("http")
async def sidecar_token_auth_middleware(request: Request, call_next):
    """Validate X-Sidecar-Token on POST requests when ANTIGRAVITY_SIDECAR_UI_TOKEN is set."""
    expected_token = os.environ.get("ANTIGRAVITY_SIDECAR_UI_TOKEN")
    if expected_token and request.method not in ("GET", "HEAD", "OPTIONS"):
        if request.url.path != "/preload.js":
            provided = request.headers.get("x-sidecar-token") or request.query_params.get("token")
            if provided != expected_token:
                return JSONResponse(status_code=401, content={"error": "unauthorized"})
    return await call_next(request)


app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")
app.mount("/outputs", StaticFiles(directory=str(OUTPUTS_DIR)), name="outputs")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def _run_agentapi(args: List[str], project_id: Optional[str] = None) -> Dict[str, Any]:
    """Execute Antigravity's agentapi CLI subcommand (matching sidecar_sdk/index.mjs)."""
    env = dict(os.environ)
    if project_id:
        env["ANTIGRAVITY_PROJECT_ID"] = project_id
    exe = os.environ.get("ANTIGRAVITY_AGENTAPI_EXE")
    cmd = [exe, "agentapi", *args] if exe else ["agentapi", *args]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=15)
        out = (res.stdout or "").strip()
        if res.returncode != 0:
            return {"error": (res.stderr or out or f"agentapi exited with {res.returncode}").strip()}
        return json.loads(out) if out else {}
    except Exception as exc:
        return {"error": str(exc)}


@app.get("/preload.js")
def serve_preload_js():
    local_preload = STATIC_DIR / "js" / "preload.js"
    if local_preload.exists():
        return Response(content=local_preload.read_text(encoding="utf-8"), media_type="application/javascript")
    sdk_candidates = [
        Path.home() / ".gemini" / "antigravity" / "lib" / "node_modules" / "sidecar_sdk" / "preload.js",
        Path.home() / ".gemini" / "antigravity-ide" / "lib" / "node_modules" / "sidecar_sdk" / "preload.js",
        Path.home() / ".gemini" / "config" / "node_modules" / "sidecar_sdk" / "preload.js",
    ]
    for cand in sdk_candidates:
        if cand.exists():
            return Response(content=cand.read_text(encoding="utf-8"), media_type="application/javascript")
    return Response(content="window.sidecar = window.sidecar || {};", media_type="application/javascript")


@app.post("/_sidecar/get-conversation-metadata")
async def sidecar_get_conversation_metadata(request: Request):
    data = await request.json()
    conv_id = data.get("conversationId") or os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or ""
    if not conv_id:
        return {}
    return _run_agentapi(["get-conversation-metadata", conv_id])


@app.post("/_sidecar/send-message")
async def sidecar_send_message(request: Request):
    data = await request.json()
    conv_id = data.get("conversationId") or os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or ""
    message = data.get("message") or ""
    title = data.get("title")
    project_id = data.get("projectId")
    if not conv_id or not message:
        raise HTTPException(status_code=400, detail="conversationId and message are required")
    args = ["send-message"]
    if title:
        args.extend(["--title", str(title)])
    args.extend([str(conv_id), str(message)])
    return _run_agentapi(args, project_id=project_id)


@app.post("/_sidecar/new-conversation")
async def sidecar_new_conversation(request: Request):
    data = await request.json()
    message = data.get("message") or ""
    model = data.get("model") or "flash"
    project_id = data.get("projectId")
    if not message:
        raise HTTPException(status_code=400, detail="message is required")
    return _run_agentapi(["new-conversation", "--model", str(model), str(message)], project_id=project_id)


class GenerateRequest(BaseModel):
    parameters: Dict[str, Any]
    image_filename: Optional[str] = None
    reason: Optional[str] = "Parameter update"
    source: Optional[str] = "slider"


class UploadJsonRequest(BaseModel):
    filename: str
    content_base64: Optional[str] = None
    data_base64: Optional[str] = None
    us_size: float = 9.0
    generator_mode: str = "auto"


class SelectImageRequest(BaseModel):
    image_filename: str


class ChatFeedbackRequest(BaseModel):
    message: str
    parameters: Optional[Dict[str, Any]] = None
    image_filename: Optional[str] = None
    conversation_id: Optional[str] = None


class CheckpointSaveRequest(BaseModel):
    label: Optional[str] = None
    checkpoint_name: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    image_filename: Optional[str] = None


class RestoreHistoryRequest(BaseModel):
    step: int
    image_filename: Optional[str] = None


def ensure_initial_build() -> None:
    state = load_session_state()
    img_name = state.get("active_image") or DEFAULT_IMAGE_NAME
    params = state.get("parameters") or dict(DEFAULT_PARAMS)
    get_or_init_ring_history(state, img_name, params)
    if not state.get("last_build") or not (OUTPUTS_DIR / "current_ring.stl").exists():
        build_report = build_and_export_current_ring(
            params=params,
            image_filename=img_name,
            reason="Initial Blueprint Load (IMG_4325.jpeg - Sandworm Lattice Ring)",
        )
        state["revision"] = state.get("revision", 0) + 1
        state["active_image"] = img_name
        state["parameters"] = build_report["parameters"]
        state["last_build"] = build_report
    save_session_state(state)


@app.get("/")
def serve_index():
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    css_path = STATIC_DIR / "css" / "styles.css"
    bundle_path = STATIC_DIR / "js" / "studio.bundle.js"

    if css_path.exists():
        css_text = css_path.read_text(encoding="utf-8")
        html = re.sub(
            r'<link\s+rel="stylesheet"\s+href="/static/css/styles\.css[^"]*"\s*/?>',
            lambda _: f"<style>\n{css_text}\n</style>",
            html,
        )
    preload_path = STATIC_DIR / "js" / "preload.js"
    if preload_path.exists():
        preload_text = preload_path.read_text(encoding="utf-8")
        html = html.replace(
            '<script src="/preload.js"></script>',
            f"<script>\n{preload_text}\n</script>",
        )
    if bundle_path.exists():
        bundle_text = bundle_path.read_text(encoding="utf-8")
        html = re.sub(
            r'<script\s+src="/static/js/studio\.bundle\.js[^"]*"></script>',
            lambda _: f"<script>\n{bundle_text}\n</script>",
            html,
        )
    return Response(
        content=html,
        media_type="text/html; charset=utf-8",
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
        },
    )


def _list_available_images() -> List[Dict[str, Any]]:
    images = []
    for f in sorted(UPLOADS_DIR.iterdir()):
        if f.is_file() and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
            images.append({
                "name": f.name,
                "url": f"/uploads/{f.name}",
                "size_kb": round(f.stat().st_size / 1024.0, 1),
            })
    return images


def _compute_frontend_version() -> int:
    try:
        t1 = (STATIC_DIR / "index.html").stat().st_mtime
        t2 = (STATIC_DIR / "js" / "studio.js").stat().st_mtime
        t3 = (STATIC_DIR / "js" / "studio.bundle.js").stat().st_mtime
        return int(max(t1, t2, t3))
    except Exception:
        return 1


@app.post("/api/client_telemetry")
async def post_client_telemetry(request: Request):
    try:
        payload = await request.json()
    except Exception:
        payload = {}
    telemetry_path = OUTPUTS_DIR / "sidecar_telemetry.json"
    telemetry_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return {"status": "ok"}


@app.get("/api/client_telemetry")
def get_client_telemetry():
    telemetry_path = OUTPUTS_DIR / "sidecar_telemetry.json"
    if telemetry_path.exists():
        try:
            return json.loads(telemetry_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"status": "none"}


@app.get("/api/image/relief-preview")
def get_image_relief_preview(
    image: Optional[str] = None,
    roi_cx: float = 0.71,
    roi_cy: float = 0.33,
    roi_scale: float = 0.35,
    relief_profile: str = "poisson_dome",
    symmetry_mode: str = "none",
    invert_relief: bool = False,
):
    """Render a colorized 2D->3D Heightfield + Surface Normal Map preview PNG for the Source Image Viewer."""
    from app.vision.relief_engine import render_relief_preview_png_bytes

    state = load_session_state()
    img_name = image or state.get("active_image") or DEFAULT_IMAGE_NAME
    img_path = UPLOADS_DIR / img_name
    if not img_path.exists():
        img_path = UPLOADS_DIR / DEFAULT_IMAGE_NAME
    png_bytes = render_relief_preview_png_bytes(
        image_path=img_path,
        roi_cx=float(roi_cx),
        roi_cy=float(roi_cy),
        roi_scale=float(roi_scale),
        relief_profile=str(relief_profile),
        symmetry_mode=str(symmetry_mode),
        invert_relief=bool(invert_relief),
    )
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
    )


@app.get("/api/render/blueprint-compare")
def get_blueprint_comparison_sheet():
    """Render a live 6-Panel Side-by-Side Blueprint vs. 3D CAD Z-Buffer Inspection Sheet PNG."""
    import trimesh
    from app.vision.visual_inspector import render_blueprint_comparison_sheet

    state = load_session_state()
    img_name = state.get("active_image") or DEFAULT_IMAGE_NAME
    bp_path = UPLOADS_DIR / img_name
    if not bp_path.exists():
        bp_path = UPLOADS_DIR / DEFAULT_IMAGE_NAME

    stl_path = OUTPUTS_DIR / "current_ring.stl"
    if not stl_path.exists():
        _ensure_initial_ring_generated()

    mesh = trimesh.load_mesh(stl_path, process=False)
    params = dict(state.get("parameters") or DEFAULT_PARAMS)
    last_build = state.get("last_build") or {}
    if isinstance(last_build.get("parameters"), dict):
        params.update(last_build["parameters"])
    if isinstance(last_build.get("mesh_stats"), dict) and "is_watertight" in last_build["mesh_stats"]:
        params["is_watertight"] = bool(last_build["mesh_stats"]["is_watertight"])

    out_path = OUTPUTS_DIR / "latest_blueprint_inspection.png"
    png_bytes, _ = render_blueprint_comparison_sheet(
        mesh=mesh,
        blueprint_path=bp_path,
        params=params,
        output_path=out_path,
    )
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
    )


@app.get("/api/camera-presets")
def get_camera_presets():
    """Return all available named camera presets for rendering the 3D ring."""
    from app.vision.visual_inspector import CAMERA_PRESETS

    return {"presets": CAMERA_PRESETS}


@app.get("/api/render-view")
def get_render_view(
    preset: Optional[str] = None,
    presets: Optional[str] = None,
    turntable: bool = False,
    yaw: Optional[float] = None,
    pitch: Optional[float] = None,
    roll: Optional[float] = None,
    zoom: Optional[float] = None,
    pan_x: Optional[float] = None,
    pan_y: Optional[float] = None,
    pan_z: Optional[float] = None,
    slice_x: Optional[float] = None,
    slice_y: Optional[float] = None,
    slice_z: Optional[float] = None,
    shading: str = "patina",
    width: int = 900,
    height: int = 760,
    cols: int = 3,
):
    """Render the current 3D ring from any preset, multi-angle sheet, custom camera angle, or shading mode."""
    import trimesh
    from app.vision.visual_inspector import (
        render_camera_view_with_hud,
        render_multi_angle_sheet,
    )

    stl_path = OUTPUTS_DIR / "current_ring.stl"
    if not stl_path.exists():
        _ensure_initial_ring_generated()

    mesh = trimesh.load_mesh(stl_path, process=False)
    state = load_session_state()
    params = dict(state.get("parameters") or DEFAULT_PARAMS)
    last_build = state.get("last_build") or {}
    if isinstance(last_build.get("parameters"), dict):
        params.update(last_build["parameters"])
    if isinstance(last_build.get("mesh_stats"), dict) and "is_watertight" in last_build["mesh_stats"]:
        params["is_watertight"] = bool(last_build["mesh_stats"]["is_watertight"])

    if turntable or presets:
        if turntable:
            preset_list = [
                "iso",
                "right_shoulder",
                "iso_left",
                "left_shoulder",
                "top_maw",
                "spines_section",
            ]
        else:
            preset_list = [p.strip() for p in (presets or "").split(",") if p.strip()]
        out_path = OUTPUTS_DIR / "ring_multi_angle_view.png"
        png_bytes, _ = render_multi_angle_sheet(
            mesh=mesh,
            params=params,
            presets=preset_list,
            shading_mode=shading,
            tile_w=width if width != 900 else 520,
            tile_h=height if height != 760 else 480,
            cols_per_row=cols,
            output_path=out_path,
        )
    else:
        preset_key = preset
        if preset_key is None and all(
            v is None for v in (yaw, pitch, roll, zoom, slice_x, slice_y, slice_z)
        ):
            preset_key = "iso"
        out_path = OUTPUTS_DIR / f"ring_view_{preset_key or 'custom'}_{shading}.png"
        png_bytes, _ = render_camera_view_with_hud(
            mesh=mesh,
            params=params,
            preset=preset_key,
            yaw_deg=yaw,
            pitch_deg=pitch,
            roll_deg=roll,
            zoom=zoom,
            pan_x_mm=pan_x,
            pan_y_mm=pan_y,
            pan_z_mm=pan_z,
            slice_x=slice_x,
            slice_y=slice_y,
            slice_z=slice_z,
            shading_mode=shading,
            width=width,
            height=height,
            output_path=out_path,
        )

    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
    )


@app.get("/api/state")
def get_state():
    from app.ring_db import list_heart_poems, list_ring_folders

    state = load_session_state()
    active_tab_id = state.get("active_tab_id") or get_active_tab_id()
    tabs = list_ring_tabs()
    folders = list_ring_folders()
    heart_poems = list_heart_poems()
    img_name = state.get("active_image") or DEFAULT_IMAGE_NAME
    ring_history = get_or_init_ring_history(
        state, img_name, state.get("parameters") or dict(DEFAULT_PARAMS)
    )
    available_images_meta = _list_available_images()
    available_images = [item["name"] for item in available_images_meta]
    return {
        "revision": state.get("revision", 1),
        "frontend_version": _compute_frontend_version(),
        "active_tab_id": active_tab_id,
        "ring_tabs": tabs,
        "ring_folders": folders,
        "heart_poems": heart_poems,
        "active_image": img_name,
        "available_images": available_images,
        "available_images_meta": available_images_meta,
        "parameters": state.get("parameters", DEFAULT_PARAMS),
        "chat_history": state.get("chat_history", []),
        "pending_antigravity_msg": state.get("pending_antigravity_msg"),
        "ring_history": ring_history,
        "last_build": state.get("last_build"),
        "us_ring_sizes": US_RING_SIZES,
        "materials": METAL_MATERIALS,
        "sidecar_context": {
            "is_sidecar": bool(os.environ.get("ANTIGRAVITY_SIDECAR_WEB_PORT")),
            "conversation_id": os.environ.get("ANTIGRAVITY_CONVERSATION_ID"),
            "project_id": os.environ.get("ANTIGRAVITY_PROJECT_ID"),
            "web_port": os.environ.get("ANTIGRAVITY_SIDECAR_WEB_PORT"),
        },
    }


class SelectTabRequest(BaseModel):
    tab_id: str


class CreateTabRequest(BaseModel):
    title: str
    subtitle: Optional[str] = "Custom 3D Ring Design"
    generator_mode: Optional[str] = None
    archetype_preset: Optional[str] = None
    decalog_slug: Optional[str] = None
    us_size: float = 9.0
    parameters: Optional[Dict[str, Any]] = None


class DuplicateTabRequest(BaseModel):
    tab_id: Optional[str] = None
    source_tab_id: Optional[str] = None
    title: Optional[str] = None
    new_title: Optional[str] = None


class RenameTabRequest(BaseModel):
    tab_id: str
    title: str
    subtitle: Optional[str] = None


class DeleteTabRequest(BaseModel):
    tab_id: str


def _activate_tab_and_sync_state(tab_id: str, force_rebuild: bool = False) -> Dict[str, Any]:
    """Activate `tab_id` in SQLite, restore its cached STL (or build if needed), and update session_state."""
    state = load_session_state()
    tab = get_tab_detail(tab_id)
    if not tab:
        raise HTTPException(status_code=404, detail=f"Ring tab '{tab_id}' not found.")

    set_active_tab_id(tab_id)
    stl_cache: Path = tab["stl_cache_path"]
    last_build = tab.get("last_build") or {}
    params = dict(DEFAULT_PARAMS)
    params.update(tab.get("parameters") or {})
    if tab.get("decalog_slug"):
        params["decalog_slug"] = tab["decalog_slug"]
    img_name = tab.get("active_image") or DEFAULT_IMAGE_NAME

    if not force_rebuild and stl_cache.exists() and last_build.get("mesh_stats"):
        shutil.copy2(stl_cache, OUTPUTS_DIR / "current_ring.stl")
        ts = int(time.time() * 1000)
        exports = dict(last_build.get("exports") or {})
        exports["stl"] = f"/outputs/current_ring.stl?t={ts}"
        last_build["exports"] = exports
        last_build["design_title"] = f"{tab['title']} — {tab['subtitle']}" if tab.get("subtitle") else tab["title"]
        build_report = last_build
    else:
        build_report = build_and_export_current_ring(
            params=params,
            image_filename=img_name,
            reason=f"Switched to ring tab '{tab['title']}'",
        )
        build_report["design_title"] = f"{tab['title']} — {tab['subtitle']}" if tab.get("subtitle") else tab["title"]
        params = build_report["parameters"]
        if tab.get("decalog_slug"):
            params["decalog_slug"] = tab["decalog_slug"]

    state["revision"] = state.get("revision", 0) + 1
    state["active_tab_id"] = tab_id
    state["active_image"] = img_name
    state["parameters"] = params
    state["last_build"] = build_report
    state.setdefault("ring_histories", {})[img_name] = tab["ring_history"]
    save_session_state(state, sync_db=True)

    return {
        "status": "ok",
        "revision": state["revision"],
        "active_tab_id": tab_id,
        "active_tab": tab,
        "ring_tabs": list_ring_tabs(),
        "active_image": img_name,
        "parameters": params,
        "build": build_report,
        "last_build": build_report,
        "ring_history": tab["ring_history"],
    }


@app.get("/api/tabs")
def get_tabs_endpoint():
    load_session_state()
    return {
        "status": "ok",
        "active_tab_id": get_active_tab_id(),
        "ring_tabs": list_ring_tabs(),
    }


@app.post("/api/tabs/select")
def select_tab_endpoint(req: SelectTabRequest):
    return _activate_tab_and_sync_state(req.tab_id, force_rebuild=False)


@app.post("/api/tabs/create")
def create_tab_endpoint(req: CreateTabRequest):
    from app.generators.image_to_ring import RING_ARCHETYPE_PRESETS

    load_session_state()
    init_p = dict(DEFAULT_PARAMS)
    init_p["us_size"] = float(req.us_size)
    if req.generator_mode:
        init_p["generator_mode"] = req.generator_mode
    if req.archetype_preset and req.archetype_preset in RING_ARCHETYPE_PRESETS:
        init_p.update(RING_ARCHETYPE_PRESETS[req.archetype_preset])
    if req.parameters:
        init_p.update(req.parameters)
    if req.decalog_slug:
        init_p["decalog_slug"] = req.decalog_slug

    created = create_new_ring_tab(
        title=req.title,
        default_params=DEFAULT_PARAMS,
        subtitle=req.subtitle or "Custom 3D Ring Design",
        category="decalog" if req.decalog_slug else "custom",
        decalog_slug=req.decalog_slug,
        active_image=DEFAULT_IMAGE_NAME,
        initial_params=init_p,
    )
    return _activate_tab_and_sync_state(created["tab_id"], force_rebuild=True)


@app.post("/api/tabs/duplicate")
def duplicate_tab_endpoint(req: DuplicateTabRequest):
    state = load_session_state()
    src_id = req.source_tab_id or req.tab_id or state.get("active_tab_id") or get_active_tab_id()
    cloned = duplicate_ring_tab(src_id, new_title=req.new_title or req.title)
    if not cloned:
        raise HTTPException(status_code=404, detail=f"Source tab '{src_id}' not found.")
    return _activate_tab_and_sync_state(cloned["tab_id"], force_rebuild=False)


@app.post("/api/tabs/rename")
def rename_tab_endpoint(req: RenameTabRequest):
    load_session_state()
    updated = rename_ring_tab(req.tab_id, req.title, req.subtitle)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Tab '{req.tab_id}' not found.")
    return {
        "status": "ok",
        "active_tab_id": get_active_tab_id(),
        "tab": updated,
        "ring_tabs": list_ring_tabs(),
    }


@app.post("/api/tabs/delete")
def delete_tab_endpoint(req: DeleteTabRequest):
    load_session_state()
    try:
        res = delete_ring_tab(req.tab_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return _activate_tab_and_sync_state(res["active_tab_id"], force_rebuild=False)


def _process_uploaded_image_bytes(
    filename: str,
    content: bytes,
    us_size: float = 9.0,
    generator_mode: str = "auto",
) -> Dict[str, Any]:
    safe_name = "".join(c if c.isalnum() or c in (".", "-", "_") else "_" for c in filename)
    if not safe_name:
        safe_name = f"sketch_{int(time.time())}.png"
    dest = UPLOADS_DIR / safe_name
    dest.write_bytes(content)

    state = load_session_state()
    params = dict(state.get("parameters") or DEFAULT_PARAMS)
    params["us_size"] = float(us_size)
    params["generator_mode"] = generator_mode

    analysis = analyze_uploaded_image(dest)
    if generator_mode == "auto":
        params["generator_mode"] = analysis["detected_archetype"]

    build_report = build_and_export_current_ring(
        params=params,
        image_filename=safe_name,
        reason=f"Uploaded source image {safe_name}",
    )

    state["revision"] = state.get("revision", 0) + 1
    state["active_image"] = safe_name
    state["parameters"] = build_report["parameters"]
    state["last_build"] = build_report
    ring_history = get_or_init_ring_history(state, safe_name, build_report["parameters"])

    state.setdefault("chat_history", []).append({
        "role": "assistant",
        "text": (
            f"Uploaded **`{safe_name}`** (`{analysis['width']}×{analysis['height']}`) and initialized a new "
            f"ring history log with **Ckpt #1 (Initial)** in **{build_report['printability']['us_size_info']['label']}**."
        ),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })
    save_session_state(state)
    available_images_meta = _list_available_images()
    return {
        "revision": state["revision"],
        "active_image": safe_name,
        "available_images": [item["name"] for item in available_images_meta],
        "available_images_meta": available_images_meta,
        "image_analysis": analysis,
        "build": build_report,
        "parameters": build_report["parameters"],
        "ring_history": ring_history,
        "chat_history": state["chat_history"],
    }


@app.post("/api/upload")
async def upload_image(
    file: UploadFile = File(...),
    us_size: float = Form(9.0),
    generator_mode: str = Form("auto"),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No image filename provided.")
    content = await file.read()
    return _process_uploaded_image_bytes(
        filename=file.filename,
        content=content,
        us_size=us_size,
        generator_mode=generator_mode,
    )


@app.post("/api/upload_json")
def upload_image_json(req: UploadJsonRequest):
    """JSON base64 image upload endpoint compatible with sidecar_sdk secureFetch."""
    raw_b64 = req.content_base64 or req.data_base64
    if not req.filename or not raw_b64:
        raise HTTPException(status_code=400, detail="filename and data_base64/content_base64 are required.")
    if "," in raw_b64:
        raw_b64 = raw_b64.split(",", 1)[1]
    content = base64.b64decode(raw_b64)
    return _process_uploaded_image_bytes(
        filename=req.filename,
        content=content,
        us_size=req.us_size,
        generator_mode=req.generator_mode,
    )


@app.post("/api/select_image")
def select_image_endpoint(req: SelectImageRequest):
    """Switch the active source sketch/blueprint image and load its 3D model and history."""
    target_path = UPLOADS_DIR / req.image_filename
    if not target_path.exists():
        raise HTTPException(status_code=404, detail=f"Image {req.image_filename} not found in uploads.")

    state = load_session_state()
    ring_histories = state.get("ring_histories", {})
    if req.image_filename in ring_histories and ring_histories[req.image_filename].get("entries"):
        rec = ring_histories[req.image_filename]
        cursor = int(rec.get("cursor", len(rec["entries"]) - 1))
        cursor = max(0, min(cursor, len(rec["entries"]) - 1))
        params = dict(rec["entries"][cursor]["parameters"])
    else:
        analysis = analyze_uploaded_image(target_path)
        params = dict(state.get("parameters") or DEFAULT_PARAMS)
        params["generator_mode"] = analysis["detected_archetype"]

    build_report = build_and_export_current_ring(
        params=params,
        image_filename=req.image_filename,
        reason=f"Switched source image to {req.image_filename}",
    )

    ring_history = get_or_init_ring_history(state, req.image_filename, build_report["parameters"])
    state["revision"] = state.get("revision", 0) + 1
    state["active_image"] = req.image_filename
    state["parameters"] = build_report["parameters"]
    state["last_build"] = build_report
    save_session_state(state)

    available_images_meta = _list_available_images()
    return {
        "revision": state["revision"],
        "active_image": req.image_filename,
        "available_images": [item["name"] for item in available_images_meta],
        "available_images_meta": available_images_meta,
        "build": build_report,
        "parameters": build_report["parameters"],
        "ring_history": ring_history,
    }


@app.post("/api/generate")
def generate_endpoint(req: GenerateRequest):
    state = load_session_state()
    old_params = dict(state.get("parameters") or DEFAULT_PARAMS)
    merged_params = dict(old_params)
    merged_params.update(req.parameters)
    img_name = req.image_filename or state.get("active_image") or DEFAULT_IMAGE_NAME

    diff_list = compute_param_diffs(old_params, merged_params)
    diff_summary = compute_param_diff_summary(old_params, merged_params, req.reason or "Updated CAD parameters")

    try:
        build_report = build_and_export_current_ring(
            params=merged_params,
            image_filename=img_name,
            reason=diff_summary,
        )
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=f"Invalid CAD parameter value: {exc}")

    ring_history = append_ring_history_entry(
        state=state,
        image_name=img_name,
        new_params=build_report["parameters"],
        summary=diff_summary,
        is_checkpoint=False,
        source=req.source or "slider",
        changes=diff_list if diff_list else [diff_summary],
    )

    state["revision"] = state.get("revision", 0) + 1
    state["active_image"] = img_name
    state["parameters"] = build_report["parameters"]
    state["last_build"] = build_report
    save_session_state(state)

    return {
        "revision": state["revision"],
        "build": build_report,
        "parameters": build_report["parameters"],
        "ring_history": ring_history,
    }


@app.post("/api/checkpoint")
def save_checkpoint_endpoint(req: CheckpointSaveRequest):
    """Save the current ring parameters as a named Checkpoint (Save Point) in this ring's history."""
    state = load_session_state()
    img_name = req.image_filename or state.get("active_image") or DEFAULT_IMAGE_NAME
    params = dict(state.get("parameters") or DEFAULT_PARAMS)
    if req.parameters:
        params.update(req.parameters)

    rec = get_or_init_ring_history(state, img_name, params)
    ckpt_num = int(rec.get("checkpoint_count", 1)) + 1
    rec["checkpoint_count"] = ckpt_num
    ckpt_label = (req.checkpoint_name or req.label or "").strip() or f"Ckpt #{ckpt_num}"

    from app.generators.product_studio import PRODUCT_MODES, canonicalize_product_mode

    last_build = state.get("last_build") or {}
    gen_mode = canonicalize_product_mode(str(params.get("generator_mode") or last_build.get("generator_mode") or ""))
    is_product = bool(last_build.get("is_product_mode")) or (gen_mode in PRODUCT_MODES)

    if is_product:
        bbox = (last_build.get("mesh_stats") or {}).get("bounding_box_mm") or []
        bbox_str = (
            f"{bbox[0]:.0f}×{bbox[1]:.0f}×{bbox[2]:.0f} mm"
            if len(bbox) == 3
            else f"scale {float(params.get('product_scale', 1.0)):.2f}×"
        )
        phys = last_build.get("physics") or {}
        mass_d = phys.get("mass") or {}
        stab = phys.get("stability") or {}
        dfm = last_build.get("dfm") or {}

        total_g = mass_d.get("total_g")
        printed_g = mass_d.get("printed_g")
        hw_g = mass_d.get("hardware_g")
        margin_mm = stab.get("tipping_margin_mm")
        dfm_pct = dfm.get("dfm_score_pct")

        parts = [f"P1S {bbox_str}"]
        if total_g is not None:
            parts.append(f"{float(total_g):.1f} g")
        if margin_mm is not None:
            parts.append(f"Margin {float(margin_mm):+.1f} mm")
        if dfm_pct is not None:
            parts.append(f"DFM {float(dfm_pct):.0f}%")

        summary = f"Saved Checkpoint: {ckpt_label} ({' • '.join(parts)})"
        detail_parts = [f"Bambu Lab P1S {bbox_str}"]
        if total_g is not None and printed_g is not None and hw_g is not None:
            detail_parts.append(
                f"Mass {float(total_g):.1f} g ({float(printed_g):.1f} g print + {float(hw_g):.1f} g HW)"
            )
        elif total_g is not None:
            detail_parts.append(f"Mass {float(total_g):.1f} g")
        if margin_mm is not None:
            detail_parts.append(f"Tipping Margin {float(margin_mm):+.1f} mm")
        if dfm_pct is not None:
            detail_parts.append(f"DFM {float(dfm_pct):.0f}%")
        change_detail = f"Save Point '{ckpt_label}' — {' | '.join(detail_parts)}"
    else:
        s_info = get_ring_size_info(params.get("us_size", 9.0))
        summary = f"Saved Checkpoint: {ckpt_label} ({s_info['label']})"
        change_detail = f"Save Point '{ckpt_label}' at {s_info['label']} ({s_info['inner_diameter_mm']:.2f} mm ID)"

    ring_history = append_ring_history_entry(
        state=state,
        image_name=img_name,
        new_params=params,
        summary=summary,
        is_checkpoint=True,
        checkpoint_name=ckpt_label,
        source="checkpoint",
        changes=[change_detail],
    )

    state["revision"] = state.get("revision", 0) + 1
    state["parameters"] = params
    save_session_state(state)

    return {
        "revision": state["revision"],
        "parameters": params,
        "ring_history": ring_history,
        "checkpoint": ring_history["last_checkpoint"],
    }


@app.post("/api/undo")
def undo_endpoint():
    """Step backward one entry in the current ring's history and rebuild the 3D model."""
    state = load_session_state()
    img_name = state.get("active_image") or DEFAULT_IMAGE_NAME
    rec = get_or_init_ring_history(state, img_name, state.get("parameters") or dict(DEFAULT_PARAMS))
    entries = rec["entries"]
    cursor = int(rec.get("cursor", len(entries) - 1))

    if cursor > 0:
        cursor -= 1
        rec["cursor"] = cursor

    target_entry = entries[cursor]
    restored_params = dict(target_entry["parameters"])

    build_report = build_and_export_current_ring(
        params=restored_params,
        image_filename=img_name,
        reason=f"Undo → Step #{target_entry['step']} ({target_entry['summary']})",
    )

    state["revision"] = state.get("revision", 0) + 1
    state["parameters"] = build_report["parameters"]
    state["last_build"] = build_report
    save_session_state(state)

    return {
        "revision": state["revision"],
        "parameters": build_report["parameters"],
        "build": build_report,
        "ring_history": rec,
        "restored_step": target_entry["step"],
    }


@app.post("/api/redo")
def redo_endpoint():
    """Step forward one entry in the current ring's history and rebuild the 3D model."""
    state = load_session_state()
    img_name = state.get("active_image") or DEFAULT_IMAGE_NAME
    rec = get_or_init_ring_history(state, img_name, state.get("parameters") or dict(DEFAULT_PARAMS))
    entries = rec["entries"]
    cursor = int(rec.get("cursor", len(entries) - 1))

    if cursor < len(entries) - 1:
        cursor += 1
        rec["cursor"] = cursor

    target_entry = entries[cursor]
    restored_params = dict(target_entry["parameters"])

    build_report = build_and_export_current_ring(
        params=restored_params,
        image_filename=img_name,
        reason=f"Redo → Step #{target_entry['step']} ({target_entry['summary']})",
    )

    state["revision"] = state.get("revision", 0) + 1
    state["parameters"] = build_report["parameters"]
    state["last_build"] = build_report
    save_session_state(state)

    return {
        "revision": state["revision"],
        "parameters": build_report["parameters"],
        "build": build_report,
        "ring_history": rec,
        "restored_step": target_entry["step"],
    }


@app.post("/api/reset_checkpoint")
def reset_to_checkpoint_endpoint():
    """Reset the ring back to its most recently saved Checkpoint (Save Point) and rebuild."""
    state = load_session_state()
    img_name = state.get("active_image") or DEFAULT_IMAGE_NAME
    old_params = dict(state.get("parameters") or DEFAULT_PARAMS)
    rec = get_or_init_ring_history(state, img_name, old_params)
    last_ckpt = rec.get("last_checkpoint") or rec["entries"][0]
    ckpt_params = dict(last_ckpt["parameters"])
    ckpt_name = last_ckpt.get("checkpoint_name") or f"Step #{last_ckpt['step']}"

    diff_list = compute_param_diffs(old_params, ckpt_params)
    build_report = build_and_export_current_ring(
        params=ckpt_params,
        image_filename=img_name,
        reason=f"Reset to {ckpt_name}",
    )

    ring_history = append_ring_history_entry(
        state=state,
        image_name=img_name,
        new_params=build_report["parameters"],
        summary=f"Reset to Save Point: {ckpt_name}",
        is_checkpoint=False,
        source="reset",
        changes=diff_list if diff_list else [f"Restored parameters from {ckpt_name}"],
    )

    state["revision"] = state.get("revision", 0) + 1
    state["parameters"] = build_report["parameters"]
    state["last_build"] = build_report
    save_session_state(state)

    return {
        "status": "ok",
        "revision": state["revision"],
        "parameters": build_report["parameters"],
        "build": build_report,
        "ring_history": ring_history,
        "restored_checkpoint": ckpt_name,
    }


@app.post("/api/restore_history")
def restore_history_step_endpoint(req: RestoreHistoryRequest):
    """Jump directly to any logged step in this ring's history."""
    state = load_session_state()
    img_name = req.image_filename or state.get("active_image") or DEFAULT_IMAGE_NAME
    rec = get_or_init_ring_history(state, img_name, state.get("parameters") or dict(DEFAULT_PARAMS))
    entries = rec["entries"]

    target_idx = None
    for idx, e in enumerate(entries):
        if int(e["step"]) == int(req.step):
            target_idx = idx
            break

    if target_idx is None:
        raise HTTPException(status_code=404, detail=f"History step {req.step} not found.")

    rec["cursor"] = target_idx
    target_entry = entries[target_idx]
    restored_params = dict(target_entry["parameters"])

    build_report = build_and_export_current_ring(
        params=restored_params,
        image_filename=img_name,
        reason=f"Restored Step #{target_entry['step']}",
    )

    state["revision"] = state.get("revision", 0) + 1
    state["parameters"] = build_report["parameters"]
    state["last_build"] = build_report
    save_session_state(state)

    return {
        "revision": state["revision"],
        "parameters": build_report["parameters"],
        "build": build_report,
        "ring_history": rec,
    }


@app.post("/api/chat")
def chat_feedback_endpoint(req: ChatFeedbackRequest):
    state = load_session_state()
    base_params = dict(state.get("parameters") or DEFAULT_PARAMS)
    if req.parameters:
        base_params.update(req.parameters)

    img_name = req.image_filename or state.get("active_image") or DEFAULT_IMAGE_NAME
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    msg_id = int(time.time() * 1000)

    state.setdefault("chat_history", []).append({
        "role": "user",
        "text": req.message,
        "timestamp": now_iso,
    })

    inbox_entry = {
        "id": msg_id,
        "message": req.message,
        "active_image": img_name,
        "timestamp": now_iso,
    }
    inbox_file = OUTPUTS_DIR / "antigravity_inbox.jsonl"
    with inbox_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(inbox_entry) + "\n")

    state["pending_antigravity_msg"] = inbox_entry

    updated_params, changes, reply_text = parse_feedback_and_update_params(req.message, base_params)
    if changes or not state.get("last_build"):
        build_report = build_and_export_current_ring(
            params=updated_params,
            image_filename=img_name,
            reason=f"Feedback: {req.message[:60]}",
        )
    else:
        build_report = state["last_build"]

    diff_list = compute_param_diffs(base_params, build_report["parameters"])
    ring_history = append_ring_history_entry(
        state=state,
        image_name=img_name,
        new_params=build_report["parameters"],
        summary=f"Feedback: \"{req.message[:48]}\"",
        is_checkpoint=False,
        source="agent",
        changes=diff_list if diff_list else (changes if changes else [req.message[:60]]),
    )

    state["revision"] = state.get("revision", 0) + 1
    state["active_image"] = img_name
    state["parameters"] = build_report["parameters"]
    state["last_build"] = build_report
    state["chat_history"].append({
        "role": "assistant",
        "text": reply_text,
        "changes": changes,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })
    save_session_state(state)

    return {
        "revision": state["revision"],
        "reply": reply_text,
        "changes": changes,
        "parameters": build_report["parameters"],
        "build": build_report,
        "ring_history": ring_history,
        "chat_history": state["chat_history"],
        "pending_antigravity_msg": state["pending_antigravity_msg"],
    }


class BibleJournalAddRequest(BaseModel):
    title: str
    whats_working: str = ""
    whats_not_working: str = ""
    improvement_plan: str = ""
    tab_id: str = "GLOBAL"
    entry_type: str = "working_journal"
    tier_rating: str = "Working Note"
    quality_score: float = 8.5


@app.get("/api/bible")
def get_ring_bible_endpoint(tab_id: Optional[str] = None, entry_type: Optional[str] = None):
    """Return the Ring Bible & Working Journal entries from SQLite (`ring_bible_journal`)."""
    from app.ring_db import get_ring_bible_summary, list_ring_bible_entries

    if tab_id or entry_type:
        return {
            "status": "ok",
            "entries": list_ring_bible_entries(tab_id=tab_id, entry_type=entry_type),
        }
    return {
        "status": "ok",
        **get_ring_bible_summary(),
    }


@app.post("/api/bible")
def add_ring_bible_endpoint(req: BibleJournalAddRequest):
    """Append a new entry to the Ring Bible & Working Journal in SQLite."""
    from app.ring_db import add_ring_bible_journal_entry, get_ring_bible_summary

    entry = add_ring_bible_journal_entry(
        title=req.title,
        whats_working=req.whats_working,
        whats_not_working=req.whats_not_working,
        improvement_plan=req.improvement_plan,
        tab_id=req.tab_id,
        entry_type=req.entry_type,
        tier_rating=req.tier_rating,
        quality_score=req.quality_score,
    )
    return {
        "status": "ok",
        "entry": entry,
        "summary": get_ring_bible_summary(),
    }


class CreateFolderRequest(BaseModel):
    name: str
    icon: str = "📁"
    description: str = ""
    disk_path: str = ""


class MoveTabFolderRequest(BaseModel):
    tab_id: str
    folder_id: str


class HeartPoemRingCreateRequest(BaseModel):
    slug: str
    title: str
    subtitle: str = "Contemplative 3D Signet Ring"
    interest_topic: str
    poem_title: str
    poem_text: str
    philosophy: str
    synthesis_recipe: Optional[Dict[str, Any]] = None
    base_params: Optional[Dict[str, Any]] = None


@app.get("/api/folders")
def get_folders_endpoint(folder_id: Optional[str] = None):
    """Return all ring database folders (`ring_folders`) and optionally tabs filtered by `folder_id`."""
    from app.ring_db import list_heart_poems, list_ring_folders

    return {
        "status": "ok",
        "folders": list_ring_folders(),
        "ring_tabs": list_ring_tabs(folder_id=folder_id),
        "heart_poems": list_heart_poems(),
    }


@app.post("/api/folders/create")
def create_folder_endpoint(req: CreateFolderRequest):
    from app.ring_db import create_ring_folder, list_ring_folders

    folder = create_ring_folder(
        name=req.name,
        icon=req.icon,
        description=req.description,
        disk_path=req.disk_path,
    )
    return {
        "status": "ok",
        "folder": folder,
        "folders": list_ring_folders(),
    }


@app.post("/api/folders/move-tab")
def move_tab_folder_endpoint(req: MoveTabFolderRequest):
    from app.ring_db import list_ring_folders, move_tab_to_folder

    try:
        tab = move_tab_to_folder(req.tab_id, req.folder_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not tab:
        raise HTTPException(status_code=404, detail=f"Tab '{req.tab_id}' not found.")
    return {
        "status": "ok",
        "tab": tab,
        "folders": list_ring_folders(),
        "ring_tabs": list_ring_tabs(),
    }


@app.get("/api/heart-rhythm")
def get_heart_rhythm_endpoint():
    """Return all poems, rings, and deduplication status for the `rithem_of_my_heart` folder."""
    from app.ring_db import list_heart_poems, list_ring_folders

    return {
        "status": "ok",
        "folder_id": "rithem_of_my_heart",
        "poems": list_heart_poems(),
        "ring_tabs": list_ring_tabs(folder_id="rithem_of_my_heart"),
        "folders": list_ring_folders(),
    }


@app.post("/api/heart-rhythm/create")
def create_heart_poem_and_ring_endpoint(req: HeartPoemRingCreateRequest):
    """Create a new poem in `rithem_of_my_heart`, forge its 3D ring, and sync to SQLite."""
    from app.ring_db import register_heart_poem_and_ring

    res = register_heart_poem_and_ring(
        slug=req.slug,
        title=req.title,
        subtitle=req.subtitle,
        interest_topic=req.interest_topic,
        poem_title=req.poem_title,
        poem_text=req.poem_text,
        philosophy=req.philosophy,
        synthesis_recipe=req.synthesis_recipe,
        base_params=req.base_params,
    )
    return res


@app.post("/api/heart-rhythm/deduplicate")
def deduplicate_heart_rhythm_endpoint(jaccard_threshold: float = 0.68):
    """Run Step 3 deduplication over `rithem_of_my_heart` (poems, ledger, and database tabs)."""
    from app.ring_db import deduplicate_rithem_of_my_heart

    report = deduplicate_rithem_of_my_heart(jaccard_threshold=jaccard_threshold)
    return {"status": "ok", "dedup_report": report}


@app.get("/favicon.ico")
def favicon_endpoint():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect width="64" height="64" rx="14" fill="#0f172a"/>'
        '<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        'font-size="36" fill="#f97316">◈</text></svg>'
    )
    return Response(content=svg, media_type="image/svg+xml")


@app.get("/api/product_catalog")
def get_product_catalog_endpoint():
    """Return all supported non-ring 3D product modes, P1S plates, and filament specs."""
    from app.generators.product_studio import PRODUCT_MODES, PRODUCT_PLATE_CATALOG
    from app.physics_engine import FILAMENT_SPECS

    return {
        "status": "ok",
        "product_modes": sorted(PRODUCT_MODES),
        "plates": PRODUCT_PLATE_CATALOG,
        "filaments": {
            k: {
                "name": v["name"],
                "density_g_cm3": v["density_g_cm3"],
                "cost_per_kg_usd": v["cost_per_kg_usd"],
                "nozzle_c": v["nozzle_c"],
                "bed_c": v["bed_c"],
                "chamber": v["chamber"],
                "color_hex": v["color_hex"],
            }
            for k, v in FILAMENT_SPECS.items()
        },
    }


@app.post("/api/upload_mesh")
async def upload_custom_mesh_endpoint(
    file: UploadFile = File(...),
    filament_type: str = Form("pla"),
    walls_count: int = Form(3),
    infill_pct: float = Form(15.0),
    auto_orient_best: bool = Form(False),
):
    """Upload ANY .STL, .OBJ, or .3MF mesh to inspect, physics-check, auto-orient & DFM-audit on Bambu P1S."""
    import tempfile
    import trimesh

    orig_name = file.filename or f"custom_mesh_{int(time.time())}.stl"
    ext = Path(orig_name).suffix.lower()
    if ext not in (".stl", ".obj", ".3mf"):
        raise HTTPException(status_code=400, detail="Only .stl, .obj, and .3mf meshes are supported.")

    safe_name = "".join(c if c.isalnum() or c in (".", "-", "_") else "_" for c in orig_name)
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded mesh file is empty.")

    # BUG-3 FIX: Validate mesh parseability in a temp file BEFORE writing into uploads/ (zero corrupt leaks!)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tf:
            tf.write(content)
            tmp_path = Path(tf.name)
        test_mesh = trimesh.load_mesh(str(tmp_path), force="mesh")
        if not isinstance(test_mesh, trimesh.Trimesh) or len(test_mesh.faces) == 0 or len(test_mesh.vertices) == 0:
            raise ValueError("Uploaded file contains no valid 3D triangles.")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid or corrupt 3D mesh file: {exc}")
    finally:
        if tmp_path and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)

    dest = UPLOADS_DIR / safe_name
    dest.write_bytes(content)

    state = load_session_state()
    params = dict(DEFAULT_PARAMS)
    params.update({
        "generator_mode": "custom_stl_studio",
        "custom_stl_path": str(dest),
        "product_plate": safe_name,
        "filament_type": filament_type,
        "walls_count": int(walls_count),
        "infill_pct": float(infill_pct),
        "auto_orient_best": bool(auto_orient_best),
        "product_scale": 1.0,
    })

    # BUG-2 FIX: Create a dedicated custom upload tab so we NEVER clobber seeded product/ring tabs!
    created_tab = create_new_ring_tab(
        title=f"Custom: {Path(safe_name).stem[:32]}",
        default_params=DEFAULT_PARAMS,
        subtitle=f"Uploaded {ext.upper()} Mesh",
        category="p1s_product",
        active_image=state.get("active_image") or DEFAULT_IMAGE_NAME,
        initial_params=params,
    )
    new_tab_id = created_tab["tab_id"]
    set_active_tab_id(new_tab_id)

    build_report = build_and_export_current_ring(
        params=params,
        image_filename=state.get("active_image") or DEFAULT_IMAGE_NAME,
        reason=f"Uploaded custom 3D mesh {safe_name}",
    )
    img_name = state.get("active_image") or DEFAULT_IMAGE_NAME
    state["active_tab_id"] = new_tab_id
    state["revision"] = state.get("revision", 0) + 1
    state["parameters"] = build_report["parameters"]
    state["last_build"] = build_report
    ring_history = append_ring_history_entry(
        state=state,
        image_name=img_name,
        new_params=build_report["parameters"],
        summary=f"Uploaded custom mesh: {safe_name}",
        source="upload",
        changes=[f"Loaded {safe_name} into Universal 3D Product Studio"],
    )
    save_session_state(state)
    return {
        "status": "ok",
        "revision": state["revision"],
        "active_tab_id": new_tab_id,
        "uploaded_file": safe_name,
        "parameters": build_report["parameters"],
        "build": build_report,
        "ring_history": ring_history,
        "ring_tabs": list_ring_tabs(),
    }


class PhysicsSweepRequest(BaseModel):
    steps: int = 8
    parameters: Optional[Dict[str, Any]] = None


@app.post("/api/physics_sweep")
def physics_gait_sweep_endpoint(req: PhysicsSweepRequest):
    """Run a fast multi-phase bipedal gait balance sweep on the Walking T-Rex Mech."""
    from app.generators.product_studio import generate_product_model

    state = load_session_state()
    base_p = dict(state.get("parameters") or DEFAULT_PARAMS)
    if req.parameters:
        base_p.update(req.parameters)
    active_mode = str(base_p.get("generator_mode") or "trex_walking_mech")
    if active_mode not in (
        "trex_walking_mech", "utahraptor_v1_0", "allosaurus_v1_0",
        "trex_baby_hatchling", "trex_compact_m1", "trex_micro_m2",
        *_SPEC_V007_VARIANT_BUILDERS.keys(),
    ):
        active_mode = "trex_walking_mech"
    base_p["generator_mode"] = active_mode
    base_p["product_plate"] = "assembled"
    base_p["_skip_dfm"] = True

    n_steps = max(4, min(20, int(req.steps)))
    phases = []
    for i in range(n_steps):
        ph = round(i / float(n_steps), 3)
        p_run = dict(base_p)
        p_run["gait_phase"] = ph
        res = generate_product_model(active_mode, p_run)
        phys = res["physics"]
        stab = phys["stability"]
        phases.append({
            "gait_phase": ph,
            "is_stable": stab["is_stable"],
            "grade": stab["grade"],
            "tipping_margin_mm": stab["tipping_margin_mm"],
            "min_tipping_angle_deg": stab["min_tipping_angle_deg"],
            "com_xyz_mm": phys["center_of_mass_mm"],
            "support_area_mm2": stab["support_polygon_area_mm2"],
        })

    margins = [x["tipping_margin_mm"] for x in phases]
    stable_cnt = sum(1 for x in phases if x["is_stable"])
    return {
        "status": "ok",
        "steps": n_steps,
        "stable_count": stable_cnt,
        "unstable_count": n_steps - stable_cnt,
        "min_margin_mm": round(min(margins), 2),
        "max_margin_mm": round(max(margins), 2),
        "mean_margin_mm": round(sum(margins) / len(margins), 2),
        "phases": phases,
    }


_SPEC_V007_VARIANT_SLUGS = (
    "trex_varA_tendon_apex",
    "trex_varB_intellisaurus_gimbal",
    "trex_varC_biomech_muscular",
    "baby_varA_cute_tendon",
    "baby_varB_intellisaurus_playful",
    "baby_varC_chubby_biomech",
    "utahraptor_varA_stalker_tendon",
    "utahraptor_varB_intellisaurus_sprint",
    "utahraptor_varC_sickle_biomech",
    "allosaurus_varA_jurassic_tendon",
    "allosaurus_varB_intellisaurus_hatchet",
    "allosaurus_varC_crested_biomech",
)

_SPEC_V007_VARIANT_BUILDERS: Dict[str, Any] = {
    slug: (
        f"worker_ralph.cad.variants.build_{slug}",
        "build_assembled_at_phase",
        "build_servo_test",
        "_build_raw_parts",
        "DEFAULT_PARAMS",
    )
    for slug in _SPEC_V007_VARIANT_SLUGS
}

_SPEC_V007_VARIANT_SLUG_BY_LOWER: Dict[str, str] = {
    slug.lower(): slug for slug in _SPEC_V007_VARIANT_SLUGS
}

_TREX_POSE_CACHE: Dict[str, Any] = {}
_TREX_POSE_CACHE_MAX = 144
_TREX_POSE_SLOTS = 36

_TREX_WALK_TELEM_CACHE: Dict[str, List[Dict[str, Any]]] = {}
_TREX_WALK_TELEM_CACHE_MAX = 36

_TREX_RAW_PARTS_LOCK = threading.Lock()
_TREX_RAW_PARTS_CACHE: Dict[str, Any] = {}


def _get_trex_raw_parts_cached(mod: Any, ed_key: str, ver_tag: str) -> Any:
    """Thread-safe raw-parts cache: builds manifold3d booleans ONCE per edition,
    dropping subsequent Walk 3D & Servo Bench pose latency from ~5,000 ms to ~40 ms."""
    raw_cache_key = f"{ed_key}:{ver_tag}"
    raw_parts = _TREX_RAW_PARTS_CACHE.get(raw_cache_key)
    if raw_parts is not None:
        return raw_parts
    with _TREX_RAW_PARTS_LOCK:
        raw_parts = _TREX_RAW_PARTS_CACHE.get(raw_cache_key)
        if raw_parts is not None:
            return raw_parts
        _raw_fn_map = {
            "v18.2": ("_build_v18_2_raw_parts", "DEFAULT_V18_2_PARAMS"),
            "v18.1": ("_build_v18_1_raw_parts", "DEFAULT_V18_1_PARAMS"),
            "v17.0": ("_build_v17_0_raw_parts", "DEFAULT_V17_0_PARAMS"),
            "v16.1": ("_build_v16_1_raw_parts", "DEFAULT_V16_1_PARAMS"),
            "v16.0": ("_build_v16_0_raw_parts", "DEFAULT_V16_0_PARAMS"),
            "v15.2": ("_build_v15_2_raw_parts", "DEFAULT_V15_2_PARAMS"),
            "v15.1": ("_build_v15_1_raw_parts", "DEFAULT_V15_1_PARAMS"),
            "v15.0": ("_build_v15_0_raw_parts", "DEFAULT_V15_0_PARAMS"),
            "utahraptor": ("_build_utahraptor_v1_0_raw_parts", "DEFAULT_UTAHRAPTOR_V1_0_PARAMS"),
            "allosaurus": ("_build_allosaurus_v1_0_raw_parts", "DEFAULT_ALLOSAURUS_V1_0_PARAMS"),
            "baby_hatchling": ("_build_baby_hatchling_raw_parts", "DEFAULT_BABY_HATCHLING_PARAMS"),
            "compact_m1": ("_build_compact_m1_raw_parts", "DEFAULT_COMPACT_M1_PARAMS"),
            "micro_m2": ("_build_micro_m2_raw_parts", "DEFAULT_MICRO_M2_PARAMS"),
            **{slug: (spec[3], spec[4]) for slug, spec in _SPEC_V007_VARIANT_BUILDERS.items()},
        }
        _fn_pair = _raw_fn_map.get(ver_tag)
        if _fn_pair is not None:
            _raw_fn = getattr(mod, _fn_pair[0], None)
            _def_params = getattr(mod, _fn_pair[1], None)
            if callable(_raw_fn) and isinstance(_def_params, dict):
                raw_parts = _raw_fn(dict(_def_params))
                _TREX_RAW_PARTS_CACHE[raw_cache_key] = raw_parts
        return raw_parts


def _normalize_trex_edition(edition: str) -> str:
    ed_raw = str(edition or "v18.2").strip()
    ed = ed_raw.lower()
    ed_us = ed.replace("-", "_")
    if ed_us in _SPEC_V007_VARIANT_SLUG_BY_LOWER:
        return _SPEC_V007_VARIANT_SLUG_BY_LOWER[ed_us]
    if ed in ("utahraptor", "utahraptor_v1_0", "raptor", "010"):
        return "utahraptor"
    if ed in ("allosaurus", "allosaurus_v1_0", "allo", "011"):
        return "allosaurus"
    if ed in ("baby_hatchling", "trex_baby_hatchling", "baby", "hatchling", "009c", "cute"):
        return "baby_hatchling"
    if ed in ("compact_m1", "trex_compact_m1", "m1", "m1.1", "65pct"):
        return "compact_m1"
    if ed in ("micro_m2", "trex_micro_m2", "m2", "m2.1", "48pct"):
        return "micro_m2"
    if ed in ("v18.2", "v18.1", "v18.0", "v17.0", "adult", "trex_walking_mech", ""):
        return "v18.2"
    return "v18.2"


def _resolve_trex_pose_builder(ed_key: str):
    """Resolve (pose_builder_fn, module, ver_tag) for any dinosaur edition."""
    import importlib
    import sys
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[2]
    cad_dir = repo_root / "worker_ralph" / "cad"
    for p_str in (str(repo_root), str(cad_dir)):
        if p_str not in sys.path:
            sys.path.insert(0, p_str)

    if ed_key in _SPEC_V007_VARIANT_BUILDERS:
        v_mod, v_pose_fn, _, _, _ = _SPEC_V007_VARIANT_BUILDERS[ed_key]
        _candidates = [(v_mod, v_pose_fn, ed_key)]
    elif ed_key == "utahraptor":
        _candidates = [
            ("worker_ralph.cad.build_utahraptor_v1_0", "build_utahraptor_v1_0_assembled_at_phase", "utahraptor"),
        ]
    elif ed_key == "allosaurus":
        _candidates = [
            ("worker_ralph.cad.build_allosaurus_v1_0", "build_allosaurus_v1_0_assembled_at_phase", "allosaurus"),
        ]
    elif ed_key == "baby_hatchling":
        _candidates = [
            ("worker_ralph.cad.build_trex_baby_hatchling", "build_trex_baby_hatchling_assembled_at_phase", "baby_hatchling"),
        ]
    elif ed_key == "compact_m1":
        _candidates = [
            ("worker_ralph.cad.build_trex_compact_m1_65pct", "build_trex_compact_m1_assembled_at_phase", "compact_m1"),
        ]
    elif ed_key == "micro_m2":
        _candidates = [
            ("worker_ralph.cad.build_trex_micro_m2_48pct", "build_trex_micro_m2_assembled_at_phase", "micro_m2"),
        ]
    else:
        _candidates = [
            ("worker_ralph.cad.build_trex_v18_2_organic_sculpt", "build_trex_v18_2_assembled_at_phase", "v18.2"),
            ("worker_ralph.cad.build_trex_v18_1_apex_final", "build_trex_v18_1_assembled_at_phase", "v18.1"),
            ("worker_ralph.cad.build_trex_v17_0_intellisaurus_neck", "build_trex_v17_0_assembled_at_phase", "v17.0"),
            ("worker_ralph.cad.build_trex_v16_1_adult_4hinge", "build_trex_v16_1_assembled_at_phase", "v16.1"),
            ("worker_ralph.cad.build_trex_v16_0_bilateral_2axis", "build_trex_v16_0_assembled_at_phase", "v16.0"),
            ("worker_ralph.cad.build_trex_v15_2_high_lift_curl", "build_trex_v15_2_assembled_at_phase", "v15.2"),
            ("worker_ralph.cad.build_trex_v15_1_all6_servos_verified", "build_trex_v15_1_assembled_at_phase", "v15.1"),
            ("worker_ralph.cad.build_trex_v15_0_neck_swivel_muscle", "build_trex_v15_0_assembled_at_phase", "v15.0"),
            ("worker_ralph.cad.build_trex_v14_1_real_foot45", "build_trex_v14_1_assembled_at_phase", "v14.1"),
            ("worker_ralph.cad.build_trex_v14_0_foot45_steady", "build_trex_v14_0_assembled_at_phase", "v14.0"),
            ("worker_ralph.cad.build_trex_v13_1_true_swivel", "build_trex_v13_1_assembled_at_phase", "v13.1"),
            ("worker_ralph.cad.build_trex_v13_0_functional_swivel", "build_trex_v13_0_assembled_at_phase", "v13.0"),
            ("worker_ralph.cad.build_trex_v12_1_real_arms", "build_trex_v12_1_assembled_at_phase", "v12.1"),
            ("worker_ralph.cad.build_trex_v12_0_true_balance", "build_trex_v12_0_assembled_at_phase", "v12.0"),
            ("worker_ralph.cad.build_trex_v11_1_thick_final", "build_trex_v11_1_assembled_at_phase", "v11.1"),
            ("worker_ralph.cad.build_trex_v11_0_thick_apex", "build_trex_v11_0_assembled_at_phase", "v11.0"),
            ("worker_ralph.cad.build_trex_v10_1_living_sculpted", "build_trex_v10_1_assembled_at_phase", "v10.1"),
            ("worker_ralph.cad.build_trex_v10_0_living_apex", "build_trex_v10_0_assembled_at_phase", "v10.0"),
            ("worker_ralph.cad.build_trex_v9_2_pleo_apex", "build_trex_v9_2_assembled_at_phase", "v9.2"),
            ("worker_ralph.cad.build_trex_v9_1_pleo_organic", "build_trex_v9_1_assembled_at_phase", "v9.1"),
            ("worker_ralph.cad.build_trex_v9_0_pleo_shrouded", "build_trex_v9_0_assembled_at_phase", "v9.0"),
            ("worker_ralph.cad.build_trex_v8_3_museum_fluid", "build_trex_v8_3_assembled_at_phase", "v8.3"),
            ("worker_ralph.cad.build_trex_v8_2_sculpted_fluid", "build_trex_v8_2_assembled_at_phase", "v8.2"),
            ("worker_ralph.cad.build_trex_v8_1_proportions_fluid", "build_trex_v8_1_assembled_at_phase", "v8.1"),
            ("worker_ralph.cad.build_trex_v8_c07arex_leg", "build_trex_v8_assembled_at_phase", "v8.0"),
        ]
    for _mod_name, _fn_name, _tag in _candidates:
        try:
            _mod = importlib.import_module(_mod_name)
            return getattr(_mod, _fn_name), _mod, _tag
        except Exception:
            continue
    return None, None, ed_key


_VALID_TREX_GAIT_MODES = (
    "walk",
    "run",
    "sprint",
    "squat",
    "lie_down",
    "curl_ball",
    "omni_demo",
    "super_balance",
)


def _normalize_trex_gait_mode(mode: Optional[str]) -> str:
    raw = str(mode or "walk").strip().lower()
    return raw if raw in _VALID_TREX_GAIT_MODES else "walk"


def _museum_scale_for_edition(ed_key: str) -> float:
    """Museum-grade assembled scale multiplier (individual P1S print plates stay <= 240 mm)."""
    if ed_key in ("v18.2", "v18.1") or ed_key.startswith("trex_var"):
        return 1.24
    if ed_key == "allosaurus" or ed_key.startswith("allosaurus_var"):
        return 1.50
    if ed_key == "utahraptor" or ed_key.startswith("utahraptor_var"):
        return 1.36
    return 1.0


def _compute_natural_eye_blink_01(phase: float, gait_mode: str = "walk") -> float:
    """Organic C-infinity periodic predator eyelid blink pulse across the gait cycle."""
    import math
    ph = float(phase) % 1.0
    d1 = ((ph - 0.47 + 0.5) % 1.0) - 0.5
    d2 = ((ph - 0.85 + 0.5) % 1.0) - 0.5
    primary = 0.92 * math.exp(-((d1 / 0.045) ** 2))
    nictitating = 0.36 * math.exp(-((d2 / 0.032) ** 2))
    return round(max(0.0, min(1.0, primary + nictitating)), 4)


@app.get("/api/trex_pose_stl")
def get_trex_pose_stl(
    phase: float = 0.0,
    scale: float = 1.0,
    mode: str = "walk",
    edition: str = "v18.2",
    eye_blink: Optional[float] = None,
    joint_covers: bool = True,
):
    """Return binary STL bytes + exact 1:1 CAD telemetry header for a posed Walking Dinosaur frame (36-slot LRU-cached, 8 omni-posture modes, 18-dino roster)."""
    from fastapi.responses import Response
    import inspect, io, sys
    from pathlib import Path

    gait_mode = _normalize_trex_gait_mode(mode)
    ed_key = _normalize_trex_edition(edition)

    repo_root = Path(__file__).resolve().parents[2]
    cad_dir = repo_root / "worker_ralph" / "cad"
    for p_str in (str(repo_root), str(cad_dir)):
        if p_str not in sys.path:
            sys.path.insert(0, p_str)

    import importlib

    _pose_builder = None
    _pose_mod = None
    ver_tag = ed_key
    if ed_key in _SPEC_V007_VARIANT_BUILDERS:
        v_mod, v_pose_fn, _, _, _ = _SPEC_V007_VARIANT_BUILDERS[ed_key]
        _candidates = [(v_mod, v_pose_fn, ed_key)]
    elif ed_key == "utahraptor":
        _candidates = [
            ("worker_ralph.cad.build_utahraptor_v1_0", "build_utahraptor_v1_0_assembled_at_phase", "utahraptor"),
        ]
    elif ed_key == "allosaurus":
        _candidates = [
            ("worker_ralph.cad.build_allosaurus_v1_0", "build_allosaurus_v1_0_assembled_at_phase", "allosaurus"),
        ]
    elif ed_key == "baby_hatchling":
        _candidates = [
            ("worker_ralph.cad.build_trex_baby_hatchling", "build_trex_baby_hatchling_assembled_at_phase", "baby_hatchling"),
        ]
    elif ed_key == "compact_m1":
        _candidates = [
            ("worker_ralph.cad.build_trex_compact_m1_65pct", "build_trex_compact_m1_assembled_at_phase", "compact_m1"),
        ]
    elif ed_key == "micro_m2":
        _candidates = [
            ("worker_ralph.cad.build_trex_micro_m2_48pct", "build_trex_micro_m2_assembled_at_phase", "micro_m2"),
        ]
    else:
        _candidates = [
            ("worker_ralph.cad.build_trex_v18_2_organic_sculpt", "build_trex_v18_2_assembled_at_phase", "v18.2"),
            ("worker_ralph.cad.build_trex_v18_1_apex_final", "build_trex_v18_1_assembled_at_phase", "v18.1"),
            ("worker_ralph.cad.build_trex_v17_0_intellisaurus_neck", "build_trex_v17_0_assembled_at_phase", "v17.0"),
            ("worker_ralph.cad.build_trex_v16_1_adult_4hinge", "build_trex_v16_1_assembled_at_phase", "v16.1"),
            ("worker_ralph.cad.build_trex_v16_0_bilateral_2axis", "build_trex_v16_0_assembled_at_phase", "v16.0"),
            ("worker_ralph.cad.build_trex_v15_2_high_lift_curl", "build_trex_v15_2_assembled_at_phase", "v15.2"),
            ("worker_ralph.cad.build_trex_v15_1_all6_servos_verified", "build_trex_v15_1_assembled_at_phase", "v15.1"),
            ("worker_ralph.cad.build_trex_v15_0_neck_swivel_muscle", "build_trex_v15_0_assembled_at_phase", "v15.0"),
            ("worker_ralph.cad.build_trex_v14_1_real_foot45", "build_trex_v14_1_assembled_at_phase", "v14.1"),
            ("worker_ralph.cad.build_trex_v14_0_foot45_steady", "build_trex_v14_0_assembled_at_phase", "v14.0"),
            ("worker_ralph.cad.build_trex_v13_1_true_swivel", "build_trex_v13_1_assembled_at_phase", "v13.1"),
            ("worker_ralph.cad.build_trex_v13_0_functional_swivel", "build_trex_v13_0_assembled_at_phase", "v13.0"),
            ("worker_ralph.cad.build_trex_v12_1_real_arms", "build_trex_v12_1_assembled_at_phase", "v12.1"),
            ("worker_ralph.cad.build_trex_v12_0_true_balance", "build_trex_v12_0_assembled_at_phase", "v12.0"),
            ("worker_ralph.cad.build_trex_v11_1_thick_final", "build_trex_v11_1_assembled_at_phase", "v11.1"),
            ("worker_ralph.cad.build_trex_v11_0_thick_apex", "build_trex_v11_0_assembled_at_phase", "v11.0"),
            ("worker_ralph.cad.build_trex_v10_1_living_sculpted", "build_trex_v10_1_assembled_at_phase", "v10.1"),
            ("worker_ralph.cad.build_trex_v10_0_living_apex", "build_trex_v10_0_assembled_at_phase", "v10.0"),
            ("worker_ralph.cad.build_trex_v9_2_pleo_apex", "build_trex_v9_2_assembled_at_phase", "v9.2"),
            ("worker_ralph.cad.build_trex_v9_1_pleo_organic", "build_trex_v9_1_assembled_at_phase", "v9.1"),
            ("worker_ralph.cad.build_trex_v9_0_pleo_shrouded", "build_trex_v9_0_assembled_at_phase", "v9.0"),
            ("worker_ralph.cad.build_trex_v8_3_museum_fluid", "build_trex_v8_3_assembled_at_phase", "v8.3"),
            ("worker_ralph.cad.build_trex_v8_2_sculpted_fluid", "build_trex_v8_2_assembled_at_phase", "v8.2"),
            ("worker_ralph.cad.build_trex_v8_1_proportions_fluid", "build_trex_v8_1_assembled_at_phase", "v8.1"),
            ("worker_ralph.cad.build_trex_v8_c07arex_leg", "build_trex_v8_assembled_at_phase", "v8.0"),
        ]
    for _mod_name, _fn_name, _tag in _candidates:
        try:
            _mod = importlib.import_module(_mod_name)
            _pose_builder = getattr(_mod, _fn_name)
            _pose_mod = _mod
            ver_tag = _tag
            break
        except Exception:
            continue
    if _pose_builder is None:
        raise HTTPException(status_code=500, detail=f"No T-Rex pose builder module available for edition={ed_key}")

    slot = int(round((float(phase) % 1.0) * float(_TREX_POSE_SLOTS))) % _TREX_POSE_SLOTS
    ph_slot = slot / float(_TREX_POSE_SLOTS)
    sc = round(max(0.3, min(2.0, float(scale))), 3)
    sc_eff = round(sc * _museum_scale_for_edition(ed_key), 4)
    if eye_blink is None:
        eb = _compute_natural_eye_blink_01(ph_slot, gait_mode)
        eb_key = "auto"
    else:
        eb = round(max(0.0, min(1.0, float(eye_blink))), 2)
        eb_key = f"{eb:.2f}"
    jc = bool(joint_covers)
    cache_key = f"{ed_key}:{ver_tag}:{gait_mode}:{slot}:{sc_eff}:{eb_key}:{int(jc)}"
    if cache_key in _TREX_POSE_CACHE:
        cached_raw, cached_telem = _TREX_POSE_CACHE[cache_key]
        return Response(
            content=cached_raw,
            media_type="application/octet-stream",
            headers={
                "X-Trex-Pose-Telemetry": cached_telem,
                "Access-Control-Expose-Headers": "X-Trex-Pose-Telemetry",
            },
        )

    raw_parts = _get_trex_raw_parts_cached(_pose_mod, ed_key, ver_tag) if _pose_mod is not None else None
    _sig_params = inspect.signature(_pose_builder).parameters
    _kwargs: Dict[str, Any] = {"phase": ph_slot, "scale": sc_eff}
    if "gait_mode" in _sig_params or ver_tag in ("utahraptor", "allosaurus", "baby_hatchling", "compact_m1", "micro_m2", "v18.2", "v18.1", "v17.0", "v16.1", "v16.0", "v15.2", "v15.1", "v15.0", "v14.1", "v14.0", "v13.1", "v13.0", "v12.1", "v12.0", "v11.1", "v11.0", "v10.1", "v10.0"):
        _kwargs["gait_mode"] = gait_mode
    if "eye_blink_01" in _sig_params:
        _kwargs["eye_blink_01"] = eb
    if "joint_covers" in _sig_params:
        _kwargs["joint_covers"] = jc
    if raw_parts is not None and "raw_cache" in _sig_params:
        _kwargs["raw_cache"] = raw_parts
    res = _pose_builder(**_kwargs)
    buf = io.BytesIO()
    res["mesh"].export(buf, file_type="stl")
    raw = buf.getvalue()
    telem_dict = dict(res.get("telemetry") or {})
    bs_vec = res.get("bed_shift_mm")
    if isinstance(bs_vec, (list, tuple)) and len(bs_vec) >= 3:
        telem_dict["bed_shift_z_mm"] = round(float(bs_vec[2]), 4)
    elif "bed_shift_z_mm" not in telem_dict:
        telem_dict["bed_shift_z_mm"] = 0.0
    if "heave_mm" not in telem_dict:
        telem_dict["heave_mm"] = round(float(telem_dict.get("body_heave_mm", telem_dict.get("body_bob_z_mm", 0.0))), 4)
    telem_dict["eye_blink_01"] = round(float(eb), 4)
    telemetry_json = json.dumps(telem_dict, separators=(",", ":"))
    if len(_TREX_POSE_CACHE) >= _TREX_POSE_CACHE_MAX:
        _TREX_POSE_CACHE.pop(next(iter(_TREX_POSE_CACHE)))
    _TREX_POSE_CACHE[cache_key] = (raw, telemetry_json)
    return Response(
        content=raw,
        media_type="application/octet-stream",
        headers={
            "X-Trex-Pose-Telemetry": telemetry_json,
            "Access-Control-Expose-Headers": "X-Trex-Pose-Telemetry",
        },
    )


@app.get("/api/trex_walk_telemetry")
def get_trex_walk_telemetry(
    mode: str = "walk",
    edition: str = "v18.2",
    frames: int = 36,
    eye_blink: Optional[float] = None,
):
    """Return exact 1:1 CAD gait telemetry for all N frames of any of the 8 omni-posture modes across all 18 dinosaurs."""
    import inspect

    gait_mode = _normalize_trex_gait_mode(mode)
    ed_key = _normalize_trex_edition(edition)
    n_frames = max(1, min(120, int(frames)))

    _pose_builder, _pose_mod, ver_tag = _resolve_trex_pose_builder(ed_key)
    if _pose_builder is None:
        raise HTTPException(status_code=500, detail=f"No T-Rex pose builder module available for edition={ed_key}")

    eb_key = "auto" if eye_blink is None else f"{round(max(0.0, min(1.0, float(eye_blink))), 2):.2f}"
    t_cache_key = f"{ed_key}:{ver_tag}:{gait_mode}:{n_frames}:{eb_key}"
    if t_cache_key in _TREX_WALK_TELEM_CACHE:
        return {
            "edition": ed_key,
            "mode": gait_mode,
            "frames": _TREX_WALK_TELEM_CACHE[t_cache_key],
        }

    raw_parts = _get_trex_raw_parts_cached(_pose_mod, ed_key, ver_tag) if _pose_mod is not None else None
    _sig_params = inspect.signature(_pose_builder).parameters
    telem_frames: List[Dict[str, Any]] = []
    sc_eff = round(_museum_scale_for_edition(ed_key), 4)
    for k in range(n_frames):
        ph = k / float(n_frames)
        # Fast-path reuse from _TREX_POSE_CACHE when frame aligns with 36-slot scale=1.0 cache
        if n_frames == _TREX_POSE_SLOTS:
            pk = f"{ed_key}:{ver_tag}:{gait_mode}:{k}:{sc_eff}:{eb_key}:1"
            if pk in _TREX_POSE_CACHE:
                try:
                    telem_frames.append(json.loads(_TREX_POSE_CACHE[pk][1]))
                    continue
                except Exception:
                    pass
        eb_frame = (
            _compute_natural_eye_blink_01(ph, gait_mode)
            if eye_blink is None
            else round(max(0.0, min(1.0, float(eye_blink))), 2)
        )
        _kwargs: Dict[str, Any] = {"phase": ph, "scale": sc_eff}
        if "gait_mode" in _sig_params:
            _kwargs["gait_mode"] = gait_mode
        if "eye_blink_01" in _sig_params:
            _kwargs["eye_blink_01"] = eb_frame
        if raw_parts is not None and "raw_cache" in _sig_params:
            _kwargs["raw_cache"] = raw_parts
        res = _pose_builder(**_kwargs)
        td = dict(res.get("telemetry") or {})
        bs_vec = res.get("bed_shift_mm")
        if isinstance(bs_vec, (list, tuple)) and len(bs_vec) >= 3:
            td["bed_shift_z_mm"] = round(float(bs_vec[2]), 4)
        elif "bed_shift_z_mm" not in td:
            td["bed_shift_z_mm"] = 0.0
        if "heave_mm" not in td:
            td["heave_mm"] = round(float(td.get("body_heave_mm", td.get("body_bob_z_mm", 0.0))), 4)
        td["eye_blink_01"] = round(float(eb_frame), 4)
        telem_frames.append(td)

    if len(_TREX_WALK_TELEM_CACHE) >= _TREX_WALK_TELEM_CACHE_MAX:
        _TREX_WALK_TELEM_CACHE.pop(next(iter(_TREX_WALK_TELEM_CACHE)))
    _TREX_WALK_TELEM_CACHE[t_cache_key] = telem_frames
    return {
        "edition": ed_key,
        "mode": gait_mode,
        "frames": telem_frames,
    }


_TREX_SERVO_TEST_CACHE: Dict[str, Any] = {}
_TREX_SERVO_TEST_CACHE_MAX = 96


@app.get("/api/trex_servo_test_stl")
def get_trex_servo_test_stl(
    l_hip: float = 0.0,
    r_hip: float = 0.0,
    neck_yaw: float = 0.0,
    neck_pitch: float = 0.0,
    jaw: float = 14.0,
    tail_yaw: float = 0.0,
    tail_pitch: float = 0.0,
    hip_splay: float = 0.0,
    eye_blink: float = 0.0,
    joint_covers: bool = True,
    scale: float = 1.0,
    edition: str = "v18.2",
):
    """Return binary STL bytes + exact 1:1 CAD telemetry header for an individual servo bench-test pose across all 18 dinosaur builds (1-deg LRU cached)."""
    from fastapi.responses import Response
    import importlib, inspect, io, sys
    from pathlib import Path

    ed_key = _normalize_trex_edition(edition)

    repo_root = Path(__file__).resolve().parents[2]
    cad_dir = repo_root / "worker_ralph" / "cad"
    for p_str in (str(repo_root), str(cad_dir)):
        if p_str not in sys.path:
            sys.path.insert(0, p_str)

    _servo_builder = None
    ver_tag = ed_key
    if ed_key in _SPEC_V007_VARIANT_BUILDERS:
        v_mod, _, v_servo_fn, _, _ = _SPEC_V007_VARIANT_BUILDERS[ed_key]
        _servo_candidates = ((v_mod, v_servo_fn, ed_key),)
    elif ed_key == "utahraptor":
        _servo_candidates = (
            ("worker_ralph.cad.build_utahraptor_v1_0", "build_utahraptor_v1_0_servo_test", "utahraptor"),
        )
    elif ed_key == "allosaurus":
        _servo_candidates = (
            ("worker_ralph.cad.build_allosaurus_v1_0", "build_allosaurus_v1_0_servo_test", "allosaurus"),
        )
    elif ed_key == "baby_hatchling":
        _servo_candidates = (
            ("worker_ralph.cad.build_trex_baby_hatchling", "build_trex_baby_hatchling_servo_test", "baby_hatchling"),
        )
    elif ed_key == "compact_m1":
        _servo_candidates = (
            ("worker_ralph.cad.build_trex_compact_m1_65pct", "build_trex_compact_m1_servo_test", "compact_m1"),
        )
    elif ed_key == "micro_m2":
        _servo_candidates = (
            ("worker_ralph.cad.build_trex_micro_m2_48pct", "build_trex_micro_m2_servo_test", "micro_m2"),
        )
    else:
        _servo_candidates = (
            ("worker_ralph.cad.build_trex_v18_2_organic_sculpt", "build_trex_v18_2_servo_test", "v18.2"),
            ("worker_ralph.cad.build_trex_v18_1_apex_final", "build_trex_v18_1_servo_test", "v18.1"),
            ("worker_ralph.cad.build_trex_v17_0_intellisaurus_neck", "build_trex_v17_0_servo_test", "v17.0"),
            ("worker_ralph.cad.build_trex_v16_1_adult_4hinge", "build_trex_v16_1_servo_test", "v16.1"),
            ("worker_ralph.cad.build_trex_v16_0_bilateral_2axis", "build_trex_v16_0_servo_test", "v16.0"),
            ("worker_ralph.cad.build_trex_v15_2_high_lift_curl", "build_trex_v15_2_servo_test", "v15.2"),
            ("worker_ralph.cad.build_trex_v15_1_all6_servos_verified", "build_trex_v15_1_servo_test", "v15.1"),
            ("worker_ralph.cad.build_trex_v15_0_neck_swivel_muscle", "build_trex_v15_0_servo_test", "v15.0"),
        )
    for _mod_name, _fn_name, _tag in _servo_candidates:
        try:
            _mod = importlib.import_module(_mod_name)
            _servo_builder = getattr(_mod, _fn_name)
            ver_tag = _tag
            break
        except Exception:
            continue
    if _servo_builder is None:
        raise HTTPException(status_code=500, detail=f"Servo test builder unavailable for edition={ed_key}")

    lh = int(round(max(-35.0, min(35.0, float(l_hip)))))
    rh = int(round(max(-35.0, min(35.0, float(r_hip)))))
    ny = int(round(max(-25.0, min(25.0, float(neck_yaw)))))
    np_deg = int(round(max(-18.0, min(18.0, float(neck_pitch)))))
    jaw_max = 48.0 if (ed_key == "allosaurus" or ed_key.startswith("allosaurus_var")) else 38.0
    jw = int(round(max(0.0, min(jaw_max, float(jaw)))))
    ty = int(round(max(-22.0, min(22.0, float(tail_yaw)))))
    tp = int(round(max(-28.0, min(38.0, float(tail_pitch)))))
    hs = int(round(max(0.0, min(18.0, float(hip_splay)))))
    eb = round(max(0.0, min(1.0, float(eye_blink))), 2)
    jc = bool(joint_covers)
    sc = round(max(0.3, min(2.0, float(scale))), 3)
    sc_eff = round(sc * _museum_scale_for_edition(ed_key), 4)

    cache_key = f"{ed_key}:{ver_tag}:{lh}:{rh}:{ny}:{np_deg}:{jw}:{ty}:{tp}:{hs}:{eb:.2f}:{int(jc)}:{sc_eff}"
    if cache_key in _TREX_SERVO_TEST_CACHE:
        cached_raw, cached_telem = _TREX_SERVO_TEST_CACHE[cache_key]
        return Response(
            content=cached_raw,
            media_type="application/octet-stream",
            headers={
                "X-Trex-Pose-Telemetry": cached_telem,
                "Access-Control-Expose-Headers": "X-Trex-Pose-Telemetry",
            },
        )

    raw_parts = _get_trex_raw_parts_cached(_mod, ed_key, ver_tag)
    _sig_params = inspect.signature(_servo_builder).parameters
    _servo_kwargs: Dict[str, Any] = {
        "l_hip_deg": float(lh),
        "r_hip_deg": float(rh),
        "neck_yaw_deg": float(ny),
        "neck_pitch_deg": float(np_deg),
        "jaw_deg": float(jw),
        "scale": sc_eff,
    }
    if "tail_yaw_deg" in _sig_params and ed_key != "micro_m2":
        _servo_kwargs["tail_yaw_deg"] = float(ty)
    if "tail_pitch_deg" in _sig_params:
        _servo_kwargs["tail_pitch_deg"] = float(tp)
    if "hip_splay_deg" in _sig_params:
        _servo_kwargs["hip_splay_deg"] = float(hs)
    if "eye_blink_01" in _sig_params:
        _servo_kwargs["eye_blink_01"] = eb
    if "joint_covers" in _sig_params:
        _servo_kwargs["joint_covers"] = jc
    if "raw_cache" in _sig_params:
        _servo_kwargs["raw_cache"] = raw_parts
    res = _servo_builder(**_servo_kwargs)
    buf = io.BytesIO()
    res["mesh"].export(buf, file_type="stl")
    raw = buf.getvalue()
    telem_dict = res.get("telemetry") or {}
    telemetry_json = json.dumps(telem_dict, separators=(",", ":"))
    if len(_TREX_SERVO_TEST_CACHE) >= _TREX_SERVO_TEST_CACHE_MAX:
        _TREX_SERVO_TEST_CACHE.pop(next(iter(_TREX_SERVO_TEST_CACHE)))
    _TREX_SERVO_TEST_CACHE[cache_key] = (raw, telemetry_json)
    return Response(
        content=raw,
        media_type="application/octet-stream",
        headers={
            "X-Trex-Pose-Telemetry": telemetry_json,
            "Access-Control-Expose-Headers": "X-Trex-Pose-Telemetry",
        },
    )


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("ANTIGRAVITY_SIDECAR_WEB_PORT", os.environ.get("PORT", "8000")))
    print(f"[product_studio sidecar] listening on 127.0.0.1:{port}", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")
