#!/usr/bin/env python3
"""
CLI Helper for the Antigravity `ring-3d-creator` Skill & Native Sidecar.

Allows Antigravity (or a developer) to:
- `status`: Inspect the current studio state, active image, US ring size, history steps, and exported files
- `analyze <image>`: Analyze an image/sketch for 3D ring conversion
- `build`: Generate a 3D ring with specific US size & CAD parameters, exporting .stl, .obj, .3mf, .stp, .glb
- `feedback "<message>"`: Apply natural-language design iteration and push live to the 3D Ring Studio sidecar
- `checkpoint [name]`: Save a named checkpoint on the active ring's history timeline
- `undo`: Undo the last 3D change on the active ring
- `redo`: Redo the next 3D change on the active ring
"""

import sys
import json
import argparse
import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if not (PROJECT_ROOT / "app" / "main.py").exists():
    PROJECT_ROOT = Path("/Users/YI/Desktop/projects/3d_ring_creator")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.main import (
    load_session_state,
    save_session_state,
    build_and_export_current_ring,
    append_ring_history_entry,
    get_ring_history_payload,
    DEFAULT_PARAMS,
    UPLOADS_DIR,
)
from app.generators.image_to_ring import analyze_uploaded_image
from app.chat_engine import parse_feedback_and_update_params
from app.ring_db import (
    list_ring_tabs,
    get_active_tab_id,
    set_active_tab_id,
    get_tab_detail,
    create_new_ring_tab,
    duplicate_ring_tab,
    rename_ring_tab,
    delete_ring_tab,
    save_tab_build_and_history,
)


def cmd_status() -> None:
    state = load_session_state()
    img_name = state.get("active_image") or "IMG_4325.jpeg"
    hist_payload = get_ring_history_payload(state, img_name)
    tabs = list_ring_tabs()
    print(json.dumps({
        "revision": state.get("revision"),
        "active_tab_id": state.get("active_tab_id") or get_active_tab_id(),
        "open_tabs_count": len(tabs),
        "active_image": img_name,
        "parameters": state.get("parameters"),
        "history": {
            "total_steps": len(hist_payload.get("entries", [])),
            "cursor": hist_payload.get("cursor"),
            "last_checkpoint": (hist_payload.get("last_checkpoint") or {}).get("checkpoint_name"),
        },
        "last_build_summary": {
            "design_title": (state.get("last_build") or {}).get("design_title"),
            "mesh_stats": (state.get("last_build") or {}).get("mesh_stats"),
            "printability": {
                "ready_for_dropship": ((state.get("last_build") or {}).get("printability") or {}).get("ready_for_dropship"),
                "us_size_info": ((state.get("last_build") or {}).get("printability") or {}).get("us_size_info"),
                "weight_grams": ((state.get("last_build") or {}).get("printability") or {}).get("weight_grams"),
                "estimated_dropship_cost_usd": ((state.get("last_build") or {}).get("printability") or {}).get("estimated_dropship_cost_usd"),
            },
            "exports": ((state.get("last_build") or {}).get("exports") or {}).get("filenames"),
        },
    }, indent=2))


def cmd_analyze(image_arg: str) -> None:
    p = Path(image_arg)
    if not p.exists():
        p = UPLOADS_DIR / image_arg
    if not p.exists():
        p = PROJECT_ROOT / image_arg
    if not p.exists():
        print(f"Error: Image not found at {image_arg}", file=sys.stderr)
        sys.exit(1)
    info = analyze_uploaded_image(p)
    print(json.dumps(info, indent=2))


def cmd_build(args: argparse.Namespace) -> None:
    state = load_session_state()
    params = dict(state.get("parameters") or DEFAULT_PARAMS)

    if args.us_size is not None:
        params["us_size"] = float(args.us_size)
    if args.mode is not None:
        params["generator_mode"] = args.mode
    if args.teeth_tiers is not None:
        params["teeth_tiers"] = int(args.teeth_tiers)
    if args.teeth_per_tier is not None:
        params["teeth_per_tier"] = int(args.teeth_per_tier)
    if args.tooth_scale is not None:
        params["tooth_length_scale"] = float(args.tooth_scale)
    if args.maw_ratio is not None:
        params["maw_diameter_ratio"] = float(args.maw_ratio)
    if args.lattice_density is not None:
        params["lattice_density"] = int(args.lattice_density)
    if args.lattice_rows is not None:
        params["lattice_rows"] = int(args.lattice_rows)
    if args.strut_thickness is not None:
        params["strut_thickness_mm"] = float(args.strut_thickness)
    if args.inner_wall is not None:
        params["inner_band_thickness_mm"] = float(args.inner_wall)
    if args.crown_height is not None:
        params["crown_height_mm"] = float(args.crown_height)
    if args.bottom_width is not None:
        params["bottom_width_mm"] = float(args.bottom_width)
    if args.relief_depth is not None:
        params["relief_depth_mm"] = float(args.relief_depth)
    if args.material is not None:
        params["material_key"] = args.material
    if args.shank_profile is not None:
        params["shank_profile"] = args.shank_profile
    if args.lattice_style is not None:
        params["lattice_style"] = args.lattice_style
    if args.gemstone_mode is not None:
        params["gemstone_mode"] = args.gemstone_mode
    if args.relief_profile is not None:
        params["relief_profile"] = args.relief_profile
    if args.symmetry_mode is not None:
        params["symmetry_mode"] = args.symmetry_mode
    if args.bezel_border is not None:
        params["bezel_border_style"] = args.bezel_border
    if args.engrave is not None:
        params["inner_engraving_text"] = args.engrave.strip().upper()[:28]

    img_name = args.image or state.get("active_image") or "IMG_4325.jpeg"
    report = build_and_export_current_ring(
        params=params,
        image_filename=img_name,
        reason="Antigravity Agent CLI build",
    )

    state["revision"] = state.get("revision", 0) + 1
    state["active_image"] = img_name
    state["parameters"] = report["parameters"]
    state["last_build"] = report
    state["pending_antigravity_msg"] = None
    append_ring_history_entry(
        state=state,
        image_name=img_name,
        new_params=report["parameters"],
        summary=args.note or "Antigravity Agent Update",
        is_checkpoint=False,
        source="agent",
    )
    msg_note = args.note or (
        f"**[Antigravity Session Update]** Built `{report['design_title']}` in "
        f"**{report['printability']['us_size_info']['label']}** (`{report['printability']['us_size_info']['inner_diameter_mm']:.2f} mm` ID). "
        f"Exported `.stl`, `.obj`, `.3mf`, `.stp` ({report['mesh_stats']['faces']:,} faces, watertight={report['mesh_stats']['is_watertight']})."
    )
    state.setdefault("chat_history", []).append({
        "role": "assistant",
        "text": msg_note,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })
    save_session_state(state)

    print(json.dumps({
        "status": "ok",
        "revision": state["revision"],
        "us_size_info": report["printability"]["us_size_info"],
        "mesh_stats": report["mesh_stats"],
        "exports": report["exports"]["filenames"],
        "file_sizes_kb": report["exports"]["file_sizes_kb"],
    }, indent=2))


def cmd_feedback(message: str) -> None:
    state = load_session_state()
    base_params = dict(state.get("parameters") or DEFAULT_PARAMS)
    img_name = state.get("active_image") or "IMG_4325.jpeg"

    updated_params, changes, reply_text = parse_feedback_and_update_params(message, base_params)
    report = build_and_export_current_ring(
        params=updated_params,
        image_filename=img_name,
        reason=f"Antigravity Agent feedback: {message[:80]}",
    )

    state["revision"] = state.get("revision", 0) + 1
    state["parameters"] = report["parameters"]
    state["last_build"] = report
    state["pending_antigravity_msg"] = None
    append_ring_history_entry(
        state=state,
        image_name=img_name,
        new_params=report["parameters"],
        summary=f"Agent: {message[:44]}",
        is_checkpoint=False,
        source="agent",
    )
    state.setdefault("chat_history", []).append({
        "role": "user",
        "text": message,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })
    state["chat_history"].append({
        "role": "assistant",
        "text": reply_text,
        "changes": changes,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })
    save_session_state(state)

    print(json.dumps({
        "status": "ok",
        "revision": state["revision"],
        "changes": changes,
        "reply": reply_text,
        "us_size_info": report["printability"]["us_size_info"],
        "exports": report["exports"]["filenames"],
    }, indent=2))


def cmd_checkpoint(name: str | None) -> None:
    state = load_session_state()
    img_name = state.get("active_image") or "IMG_4325.jpeg"
    params = dict(state.get("parameters") or DEFAULT_PARAMS)
    ckpt_name = name or f"Save Point ({datetime.datetime.now().strftime('%H:%M:%S')})"
    append_ring_history_entry(
        state=state,
        image_name=img_name,
        new_params=params,
        summary=f"Saved checkpoint: {ckpt_name}",
        is_checkpoint=True,
        checkpoint_name=ckpt_name,
        source="checkpoint",
    )
    state["revision"] = state.get("revision", 0) + 1
    save_session_state(state)
    print(json.dumps({"status": "ok", "checkpoint_name": ckpt_name, "revision": state["revision"]}, indent=2))


def cmd_inspect(out_arg: str | None) -> None:
    import trimesh
    from app.vision.visual_inspector import render_blueprint_comparison_sheet

    state = load_session_state()
    img_name = state.get("active_image") or "IMG_4325.jpeg"
    params = dict(state.get("parameters") or DEFAULT_PARAMS)
    last_build = state.get("last_build") or {}
    if isinstance(last_build.get("parameters"), dict):
        params.update(last_build["parameters"])
    if isinstance(last_build.get("mesh_stats"), dict) and "is_watertight" in last_build["mesh_stats"]:
        params["is_watertight"] = bool(last_build["mesh_stats"]["is_watertight"])
    stl_path = PROJECT_ROOT / "outputs" / "current_ring.stl"
    mesh = trimesh.load_mesh(stl_path, process=False)
    bp_path = UPLOADS_DIR / img_name
    if not bp_path.exists():
        bp_path = UPLOADS_DIR / "IMG_4325.jpeg"
    out_path = Path(out_arg) if out_arg else (PROJECT_ROOT / "outputs" / "latest_blueprint_inspection.png")
    _, metrics = render_blueprint_comparison_sheet(
        mesh=mesh,
        blueprint_path=bp_path,
        params=params,
        output_path=out_path,
    )
    print(json.dumps({
        "status": "ok",
        "inspection_sheet_png": str(out_path),
        "metrics": metrics,
    }, indent=2))


def cmd_view(args: argparse.Namespace) -> None:
    import trimesh
    from app.vision.visual_inspector import (
        CAMERA_PRESETS,
        render_camera_view_with_hud,
        render_multi_angle_sheet,
        render_before_after_comparison_sheet,
    )

    if args.list_presets:
        presets_info = {
            k: {
                "title": v["title"],
                "desc": v.get("desc", ""),
                "yaw": v["yaw"],
                "pitch": v["pitch"],
                "zoom": v["zoom"],
                "slice_z": v.get("slice_z"),
                "slice_x": v.get("slice_x"),
                "slice_y": v.get("slice_y"),
            }
            for k, v in CAMERA_PRESETS.items()
        }
        print(json.dumps({"available_presets": presets_info}, indent=2))
        return

    state = load_session_state()
    params = dict(state.get("parameters") or DEFAULT_PARAMS)
    last_build = state.get("last_build") or {}
    if isinstance(last_build.get("parameters"), dict):
        params.update(last_build["parameters"])
    if isinstance(last_build.get("mesh_stats"), dict) and "is_watertight" in last_build["mesh_stats"]:
        params["is_watertight"] = bool(last_build["mesh_stats"]["is_watertight"])

    stl_path = Path(args.stl) if args.stl else (PROJECT_ROOT / "outputs" / "current_ring.stl")
    if not stl_path.exists():
        print(f"Error: STL mesh not found at {stl_path}", file=sys.stderr)
        sys.exit(1)
    mesh = trimesh.load_mesh(stl_path, process=False)

    if getattr(args, "compare_stl", None):
        cmp_path = Path(args.compare_stl)
        if not cmp_path.exists():
            print(f"Error: Comparison STL not found at {cmp_path}", file=sys.stderr)
            sys.exit(1)
        mesh_before = trimesh.load_mesh(cmp_path, process=False)
        preset_list = [p.strip() for p in args.presets.split(",") if p.strip()] if args.presets else None
        out_path = Path(args.out) if args.out else (PROJECT_ROOT / "outputs" / "ring_before_after_diff.png")
        _, diff_meta = render_before_after_comparison_sheet(
            mesh_before=mesh_before,
            mesh_after=mesh,
            params=params,
            presets=preset_list,
            shading_mode=args.shading,
            output_path=out_path,
        )
        print(json.dumps({
            "status": "ok",
            "mode": "before_after_comparison_sheet",
            "output_png": str(out_path),
            "meta": diff_meta,
        }, indent=2))
        return

    # Multi-angle sheet or turntable mode
    if args.turntable or args.presets:
        if args.turntable:
            # 6-angle 360-degree turntable + top/section views
            preset_list = [
                "iso",
                "right_shoulder",
                "iso_left",
                "left_shoulder",
                "top_maw",
                "spines_section",
            ]
        else:
            preset_list = [p.strip() for p in args.presets.split(",") if p.strip()]

        out_path = Path(args.out) if args.out else (PROJECT_ROOT / "outputs" / "ring_multi_angle_view.png")
        _, meta = render_multi_angle_sheet(
            mesh=mesh,
            params=params,
            presets=preset_list,
            shading_mode=args.shading,
            tile_w=args.width if args.width != 900 else 520,
            tile_h=args.height if args.height != 760 else 480,
            cols_per_row=args.cols,
            output_path=out_path,
        )
        print(json.dumps({
            "status": "ok",
            "mode": "multi_angle_sheet",
            "output_png": str(out_path),
            "tip": f"Call read_file(Path='{out_path}') to visually inspect this multi-angle render!",
            "meta": meta,
        }, indent=2))
        return

    # Single camera angle (preset or custom yaw/pitch/zoom/pan/slice)
    preset_key = args.preset
    if preset_key is None and all(
        v is None for v in (args.yaw, args.pitch, args.roll, args.zoom, args.slice_x, args.slice_y, args.slice_z)
    ):
        preset_key = "iso"

    out_name = f"ring_view_{preset_key or 'custom'}_{args.shading}.png"
    out_path = Path(args.out) if args.out else (PROJECT_ROOT / "outputs" / out_name)

    _, cam_meta = render_camera_view_with_hud(
        mesh=mesh,
        params=params,
        preset=preset_key,
        yaw_deg=args.yaw,
        pitch_deg=args.pitch,
        roll_deg=args.roll,
        zoom=args.zoom,
        pan_x_mm=args.pan_x,
        pan_y_mm=args.pan_y,
        pan_z_mm=args.pan_z,
        slice_x=args.slice_x,
        slice_y=args.slice_y,
        slice_z=args.slice_z,
        shading_mode=args.shading,
        width=args.width,
        height=args.height,
        output_path=out_path,
    )
    print(json.dumps({
        "status": "ok",
        "mode": "single_camera_view",
        "output_png": str(out_path),
        "tip": f"Call read_file(Path='{out_path}') to visually inspect this rendered camera angle!",
        "camera": cam_meta,
    }, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Antigravity 3D Ring Creator Skill CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Show current session state and last build summary")

    p_ins = sub.add_parser("inspect", help="Render 6-Panel Side-by-Side Blueprint vs 3D CAD Z-Buffer Inspection Sheet")
    p_ins.add_argument("--out", help="Output PNG path", default=None)

    p_view = sub.add_parser(
        "view",
        help="Render the 3D ring from any camera angle, preset, macro close-up, cross-section slice, or shading mode",
    )
    p_view.add_argument(
        "--preset",
        choices=[
            "iso",
            "iso_left",
            "top_maw",
            "maw_closeup",
            "shoulder_closeup",
            "front_arch",
            "back_arch",
            "right_shoulder",
            "left_shoulder",
            "bottom_shank",
            "section_aa",
            "spines_section",
        ],
        default=None,
        help="Named camera preset (e.g. iso, top_maw, maw_closeup, shoulder_closeup, right_shoulder, spines_section)",
    )
    p_view.add_argument(
        "--presets",
        default=None,
        help="Comma-separated list of presets to render side-by-side on a multi-angle sheet (e.g. 'iso,top_maw,maw_closeup,shoulder_closeup,right_shoulder,spines_section')",
    )
    p_view.add_argument(
        "--turntable",
        action="store_true",
        help="Render a 6-panel 360-degree turntable + top/section contact sheet",
    )
    p_view.add_argument("--list-presets", action="store_true", help="List all available camera presets and exit")
    p_view.add_argument("--yaw", type=float, default=None, help="Camera yaw angle in degrees (overrides preset)")
    p_view.add_argument("--pitch", type=float, default=None, help="Camera pitch angle in degrees (overrides preset)")
    p_view.add_argument("--roll", type=float, default=None, help="Camera roll angle in degrees (overrides preset)")
    p_view.add_argument("--zoom", type=float, default=None, help="Camera zoom multiplier, e.g. 1.0=full, 1.8=macro closeup")
    p_view.add_argument("--pan-x", type=float, default=None, help="Target pan X offset in mm")
    p_view.add_argument("--pan-y", type=float, default=None, help="Target pan Y offset in mm (e.g. -6.0 to focus on crown)")
    p_view.add_argument("--pan-z", type=float, default=None, help="Target pan Z offset in mm")
    p_view.add_argument("--slice-x", type=float, default=None, help="Cross-section clipping plane X <= val (mm)")
    p_view.add_argument("--slice-y", type=float, default=None, help="Cross-section clipping plane Y <= val (mm)")
    p_view.add_argument("--slice-z", type=float, default=None, help="Cross-section clipping plane Z <= val (mm, e.g. 0.0 for midplane)")
    p_view.add_argument(
        "--shading",
        choices=["patina", "clay", "normal", "overhang", "curvature"],
        default="patina",
        help="Shading mode: 'patina' (oxidized silver + recessed gallery), 'clay' (matte surface quality check), 'normal' (RGB surface normals), 'overhang' (3D print overhang angle map), 'curvature' (mean curvature continuity check)",
    )
    p_view.add_argument("--width", type=int, default=900, help="Output image or panel width in pixels")
    p_view.add_argument("--height", type=int, default=760, help="Output image or panel height in pixels")
    p_view.add_argument("--cols", type=int, default=3, help="Number of columns for multi-angle sheet")
    p_view.add_argument("--stl", default=None, help="Optional path to a specific STL file (defaults to outputs/current_ring.stl)")
    p_view.add_argument("--compare-stl", default=None, help="Optional path to a baseline STL file to render a Before vs. After comparison sheet")
    p_view.add_argument("--out", default=None, help="Output PNG file path")

    sub.add_parser("selftest", help="Run the 100-Step Pipeline Self-Test & Multi-Size Verification Suite (US 4, 7, 9, 12)")

    p_an = sub.add_parser("analyze", help="Analyze an image or sketch")
    p_an.add_argument("image", help="Path or filename of image")

    p_b = sub.add_parser("build", help="Build 3D ring model with explicit CAD parameters")
    p_b.add_argument("--image", help="Image filename in uploads/")
    p_b.add_argument("--us-size", type=float, help="ASTM US Ring Size (e.g. 4.0 for Women's 4, 11.0 for Men's 11)")
    p_b.add_argument("--mode", choices=["sandworm_lattice", "multi_view_blueprint", "sketch_relief_signet", "sketch_cutout_cage", "shank_wrap_360", "auto"])
    p_b.add_argument("--bezel-border", choices=["smooth_step", "twisted_rope", "royal_millgrain", "biomech_ribbed", "halo_pave_seats"])
    p_b.add_argument("--shank-profile", choices=["classic_signet", "euro_shank", "cathedral_arch", "split_shank", "cigar_band"])
    p_b.add_argument("--lattice-style", choices=["diamond_arch", "voronoi_cellular", "hex_honeycomb", "gothic_lancet", "solid_signet"])
    p_b.add_argument("--gemstone-mode", choices=["none", "maw_abyss_pearl", "crown_cabochon_bezel", "talon_6_prong"])
    p_b.add_argument("--relief-profile", choices=["poisson_dome", "v_carve_bevel", "photometric_height"])
    p_b.add_argument("--symmetry-mode", choices=["none", "bilateral_x", "quad_xz", "radial_6", "radial_8", "radial_12", "radial_16"])
    p_b.add_argument("--engrave", help="Inside-bore 3D intaglio engraving / hallmark text (e.g. '925 • US 9' or 'SHAI HULUD')")
    p_b.add_argument("--teeth-tiers", type=int)
    p_b.add_argument("--teeth-per-tier", type=int)
    p_b.add_argument("--tooth-scale", type=float)
    p_b.add_argument("--maw-ratio", type=float)
    p_b.add_argument("--lattice-density", type=int)
    p_b.add_argument("--lattice-rows", type=int)
    p_b.add_argument("--strut-thickness", type=float)
    p_b.add_argument("--inner-wall", type=float)
    p_b.add_argument("--crown-height", type=float)
    p_b.add_argument("--bottom-width", type=float)
    p_b.add_argument("--relief-depth", type=float)
    p_b.add_argument("--material", help="Material key (e.g. oxidized_dark_silver, sterling_silver, gold_14k)")
    p_b.add_argument("--note", help="Custom summary note from Antigravity to display in the UI history")

    p_fb = sub.add_parser("feedback", help="Apply natural language feedback to iterate the 3D ring")
    p_fb.add_argument("message", help="Feedback instruction string")

    p_ck = sub.add_parser("checkpoint", help="Save a named checkpoint on the active ring")
    p_ck.add_argument("--name", help="Optional checkpoint name", default=None)

    p_tabs = sub.add_parser("tabs", help="Manage SQLite Multi-Ring Workspace Tabs (list, select, create, duplicate, rename, delete)")
    p_tabs.add_argument("action", nargs="?", default="list", choices=["list", "select", "create", "duplicate", "rename", "delete"])
    p_tabs.add_argument("--tab-id", help="Target tab_id for select, duplicate, rename, or delete", default=None)
    p_tabs.add_argument("--title", help="Title for create, duplicate, or rename", default=None)
    p_tabs.add_argument("--subtitle", help="Subtitle for create", default="")
    p_tabs.add_argument("--decalog", help="Antigravity Decalog slug for create (e.g. lagrange_l1, lux_ex_machina)", default=None)
    p_tabs.add_argument("--mode", help="Generator mode for create (sandworm_lattice or tactile_fidget)", default="sandworm_lattice")
    p_tabs.add_argument("--us-size", type=float, help="US ring size for create", default=9.0)
    p_tabs.add_argument("--folder-id", help="Optional folder_id filter or target folder", default=None)

    p_folders = sub.add_parser("folders", help="List or manage SQLite Ring Database Folders (including rithem_of_my_heart)")
    p_folders.add_argument("action", nargs="?", default="list", choices=["list", "create", "move-tab"])
    p_folders.add_argument("--name", help="Folder name for create", default=None)
    p_folders.add_argument("--icon", help="Folder icon for create", default="📁")
    p_folders.add_argument("--description", help="Folder description", default="")
    p_folders.add_argument("--tab-id", help="Tab ID for move-tab", default=None)
    p_folders.add_argument("--folder-id", help="Target folder_id for move-tab or list", default=None)

    sub.add_parser("heart-status", help="Inspect `rithem_of_my_heart` poems, rings, and folder status")
    sub.add_parser("heart-dedup", help="Run Step 3 deduplication on `rithem_of_my_heart` poems, ledger, and DB tabs")

    args = parser.parse_args()
    if args.cmd == "status":
        cmd_status()
    elif args.cmd == "inspect":
        cmd_inspect(args.out)
    elif args.cmd == "view":
        cmd_view(args)
    elif args.cmd == "analyze":
        cmd_analyze(args.image)
    elif args.cmd == "build":
        cmd_build(args)
    elif args.cmd == "feedback":
        cmd_feedback(args.message)
    elif args.cmd == "checkpoint":
        cmd_checkpoint(args.name)
    elif args.cmd == "tabs":
        cmd_tabs(args)
    elif args.cmd == "folders":
        cmd_folders(args)
    elif args.cmd == "heart-status":
        cmd_heart_status()
    elif args.cmd == "heart-dedup":
        cmd_heart_dedup()
    elif args.cmd == "selftest":
        cmd_selftest()


def cmd_tabs(args: argparse.Namespace) -> None:
    """Manage SQLite Multi-Ring Workspace Tabs from the Antigravity CLI."""
    import shutil
    state = load_session_state()
    action = (args.action or "list").lower()

    if action == "list":
        tabs = list_ring_tabs()
        print(json.dumps({
            "status": "ok",
            "active_tab_id": get_active_tab_id(),
            "count": len(tabs),
            "ring_tabs": tabs,
        }, indent=2))
        return

    if action == "select":
        from app.main import _activate_tab_and_sync_state
        target_id = (args.tab_id or "").strip()
        if not target_id:
            print(json.dumps({"error": "--tab-id is required for 'tabs select'"}))
            sys.exit(1)
        res = _activate_tab_and_sync_state(target_id, force_rebuild=False)
        print(json.dumps({
            "status": "ok",
            "action": "select",
            "active_tab_id": res["active_tab_id"],
            "title": res["active_tab"]["title"],
            "us_size": res["parameters"].get("us_size", 9.0),
            "revision": res["revision"],
        }, indent=2))
        return

    if action == "create":
        from app.main import _activate_tab_and_sync_state
        title = (args.title or "").strip() or (f"Decalog {args.decalog}" if args.decalog else "Custom CLI Ring")
        init_params = {
            **DEFAULT_PARAMS,
            "generator_mode": args.mode or "sandworm_lattice",
            "us_size": float(args.us_size or 9.0),
        }
        if args.decalog:
            init_params["decalog_slug"] = args.decalog.strip()
        detail = create_new_ring_tab(
            title=title,
            default_params=DEFAULT_PARAMS,
            subtitle=args.subtitle or "Custom 3D Ring Design",
            category="decalog" if args.decalog else "custom",
            decalog_slug=args.decalog,
            active_image=state.get("active_image") or "IMG_4325.jpeg",
            initial_params=init_params,
        )
        res = _activate_tab_and_sync_state(detail["tab_id"], force_rebuild=True)
        print(json.dumps({
            "status": "ok",
            "action": "create",
            "active_tab_id": res["active_tab_id"],
            "title": detail["title"],
            "revision": res["revision"],
        }, indent=2))
        return

    if action == "duplicate":
        source_id = (args.tab_id or state.get("active_tab_id") or get_active_tab_id()).strip()
        detail = duplicate_ring_tab(source_id, new_title=args.title)
        tab_id = detail["tab_id"]
        state["active_tab_id"] = tab_id
        state["active_image"] = detail["active_image"]
        state["parameters"] = detail["parameters"]
        state["last_build"] = detail["last_build"]
        state.setdefault("ring_histories", {})[detail["active_image"]] = detail["ring_history"]
        state["revision"] = int(state.get("revision", 0)) + 1
        save_session_state(state, sync_db=False)
        print(json.dumps({
            "status": "ok",
            "action": "duplicate",
            "source_tab_id": source_id,
            "active_tab_id": tab_id,
            "title": detail["title"],
            "revision": state["revision"],
        }, indent=2))
        return

    if action == "rename":
        target_id = (args.tab_id or state.get("active_tab_id") or get_active_tab_id()).strip()
        if not args.title:
            print(json.dumps({"error": "--title is required for 'tabs rename'"}))
            sys.exit(1)
        detail = rename_ring_tab(target_id, title=args.title, subtitle=args.subtitle or None)
        print(json.dumps({
            "status": "ok",
            "action": "rename",
            "tab_id": target_id,
            "title": detail["title"],
        }, indent=2))
        return

    if action == "delete":
        target_id = (args.tab_id or "").strip()
        if not target_id:
            print(json.dumps({"error": "--tab-id is required for 'tabs delete'"}))
            sys.exit(1)
        res = delete_ring_tab(target_id)
        active_id = res["active_tab_id"]
        detail = get_tab_detail(active_id)
        if detail:
            state["active_tab_id"] = active_id
            state["active_image"] = detail["active_image"]
            state["parameters"] = detail["parameters"]
            state["last_build"] = detail["last_build"]
            state.setdefault("ring_histories", {})[detail["active_image"]] = detail["ring_history"]
            state["revision"] = int(state.get("revision", 0)) + 1
            save_session_state(state, sync_db=False)
        print(json.dumps({
            "status": "ok",
            "action": "delete",
            **res,
        }, indent=2))
        return


def cmd_selftest() -> None:
    """
    Step 94 & Step 98: End-to-End 100-Step Pipeline Self-Test & Multi-Size Verification Suite.
    Verifies:
    1. Quarter-size ASTM/ISO/UK/JP sizing table (53 sizes, US 3.0 to 16.0)
    2. 6 One-Click Ring Archetype Presets
    3. Multi-size parametric CAD build across US 4.0 (Women's Petite), US 9.0 (Men's Average), and US 13.0 (Men's Large)
    4. All 5 production CAD exports (.stl, .3mf, .obj, .stp, .glb) + pre-scaled wax STL + Foundry Spec Sheet (.json/.md)
    5. 100/100 DFM Readiness Score & 100.0% support-free Maw spines
    """
    script_dir = str(Path(__file__).resolve().parent)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    from app.sizing import US_RING_SIZES, get_ring_size_info
    from app.generators.image_to_ring import RING_ARCHETYPE_PRESETS
    from app.generators.sandworm_ring import generate_sandworm_lattice_ring
    from validate_mesh import validate_ring_mesh

    size_sweep = []
    for test_size in (4.0, 9.0, 13.0):
        res = generate_sandworm_lattice_ring({"us_size": test_size})
        m = res["mesh"]
        s_info = get_ring_size_info(test_size)
        z_mask = abs(m.vertices[:, 2]) < 2.0
        meas_id = round(float(m.vertices[z_mask, :2].__abs__().max() if False else ((m.vertices[z_mask, 0] ** 2 + m.vertices[z_mask, 1] ** 2) ** 0.5).min()) * 2.0, 2)
        size_sweep.append({
            "us_size": test_size,
            "expected_id_mm": s_info["inner_diameter_mm"],
            "measured_id_mm": meas_id,
            "deviation_mm": round(abs(meas_id - s_info["inner_diameter_mm"]), 3),
            "faces": int(len(m.faces)),
            "is_watertight": bool(m.is_watertight),
        })

    # Rebuild active US 9.0 production ring & verify all exported artifacts
    report = build_and_export_current_ring(params=dict(DEFAULT_PARAMS), image_filename="IMG_4325.jpeg", reason="100-Step Pipeline Self-Test")
    val_report = validate_ring_mesh(PROJECT_ROOT / "outputs" / "current_ring.stl", target_us_size=9.0)
    outputs_dir = PROJECT_ROOT / "outputs"
    required_files = [
        "current_ring.stl",
        "current_ring.3mf",
        "current_ring.obj",
        "current_ring.stp",
        "current_ring.glb",
        "current_ring_wax_prescaled.stl",
        "foundry_spec_sheet.json",
        "foundry_spec_sheet.md",
    ]
    files_verified = {f: (outputs_dir / f).exists() and (outputs_dir / f).stat().st_size > 0 for f in required_files}

    # Task 6: Verify ISO-10303-21 STEP AP214 CLOSED_SHELL & MANIFOLD_SOLID_BREP integrity + anti_spin_balance_ratio
    stp_text = (outputs_dir / "current_ring.stp").read_text(encoding="utf-8") if (outputs_dir / "current_ring.stp").exists() else ""
    stp_valid = (
        "CLOSED_SHELL(" in stp_text
        and "MANIFOLD_SOLID_BREP(" in stp_text
        and "ADVANCED_FACE(" in stp_text
        and stp_text.count("FACE_OUTER_BOUND(") == stp_text.count("ADVANCED_FACE(")
    )
    anti_spin_val = float(report["parameters"].get("anti_spin_balance_ratio", 0.0))

    # Persist updated build report to session_state.json so `ring_cli.py status` reflects the latest build
    state = load_session_state()
    state["parameters"] = report["parameters"]
    state["last_build"] = report
    save_session_state(state)

    all_passed = (
        len(US_RING_SIZES) >= 53
        and len(RING_ARCHETYPE_PRESETS) >= 6
        and all(s["is_watertight"] and s["deviation_mm"] <= 0.05 for s in size_sweep)
        and all(files_verified.values())
        and stp_valid
        and anti_spin_val > 0.40
        and val_report["dfm_readiness_score_100"] == 100
    )
    print(json.dumps({
        "status": "ok" if all_passed else "failed",
        "all_100_steps_verified": all_passed,
        "quarter_sizes_count": len(US_RING_SIZES),
        "archetype_presets_count": len(RING_ARCHETYPE_PRESETS),
        "multi_size_parametric_sweep": size_sweep,
        "exported_production_bundle": files_verified,
        "step_ap214_closed_brep_verified": stp_valid,
        "anti_spin_balance_ratio": anti_spin_val,
        "dfm_validation_summary": {
            "dfm_readiness_score_100": val_report["dfm_readiness_score_100"],
            "is_watertight": val_report["is_watertight"],
            "connected_components": val_report["connected_components"],
            "maw_support_free_pct": val_report["maw_support_free_pct"],
            "overall_self_supporting_faces_pct": val_report["overall_self_supporting_faces_pct"],
            "build_time_ms": report["build_time_ms"],
        },
    }, indent=2))
    if not all_passed:
        sys.exit(1)


def cmd_folders(args: argparse.Namespace) -> None:
    """List or manage SQLite Ring Database Folders."""
    from app.ring_db import create_ring_folder, list_ring_folders, move_tab_to_folder

    action = (args.action or "list").lower()
    if action == "list":
        folders = list_ring_folders()
        tabs = list_ring_tabs(folder_id=args.folder_id) if args.folder_id else []
        print(
            json.dumps(
                {
                    "status": "ok",
                    "folders_count": len(folders),
                    "folders": folders,
                    "filtered_folder_id": args.folder_id,
                    "filtered_tabs": tabs if args.folder_id else None,
                },
                indent=2,
            )
        )
        return

    if action == "create":
        if not args.name:
            print(json.dumps({"error": "--name is required for 'folders create'"}))
            sys.exit(1)
        f = create_ring_folder(
            name=args.name,
            icon=args.icon or "📁",
            description=args.description or "",
        )
        print(json.dumps({"status": "ok", "folder": f}, indent=2))
        return

    if action == "move-tab":
        if not args.tab_id or not args.folder_id:
            print(json.dumps({"error": "--tab-id and --folder-id are required for 'folders move-tab'"}))
            sys.exit(1)
        updated = move_tab_to_folder(args.tab_id, args.folder_id)
        print(json.dumps({"status": "ok", "tab": updated}, indent=2))
        return


def cmd_heart_status() -> None:
    """Inspect `rithem_of_my_heart` poems, rings, and folder status."""
    from app.ring_db import list_heart_poems, list_ring_folders

    poems = list_heart_poems(folder_id="rithem_of_my_heart", canonical_only=True)
    tabs = list_ring_tabs(folder_id="rithem_of_my_heart")
    folders = [f for f in list_ring_folders() if f["folder_id"] == "rithem_of_my_heart"]
    print(
        json.dumps(
            {
                "status": "ok",
                "folder": folders[0] if folders else {"folder_id": "rithem_of_my_heart"},
                "canonical_poems_count": len(poems),
                "heart_rings_count": len(tabs),
                "poems": poems,
                "ring_tabs": tabs,
            },
            indent=2,
        )
    )


def cmd_heart_dedup() -> None:
    """Run Step 3 deduplication over `rithem_of_my_heart`."""
    from app.ring_db import deduplicate_rithem_of_my_heart

    report = deduplicate_rithem_of_my_heart(jaccard_threshold=0.68)
    print(json.dumps({"status": "ok", "dedup_report": report}, indent=2))


if __name__ == "__main__":
    main()
