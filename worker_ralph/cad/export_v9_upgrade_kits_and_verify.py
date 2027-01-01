#!/usr/bin/env python3
"""
export_v9_upgrade_kits_and_verify.py — SPEC v009 Fleet Exporter, 4-Panel Showcase Renderer
& End-to-End Verification Suite for ALL 4 Dinosaur Species + Sample Variants.

Outputs:
  - outputs/v9_upgrade_kits/trex_adult_v9_eyelids_shocks_covers.{stl,3mf}
  - outputs/v9_upgrade_kits/trex_baby_v9_eyelids_shocks_covers.{stl,3mf}
  - outputs/v9_upgrade_kits/utahraptor_v9_eyelids_shocks_covers.{stl,3mf}
  - outputs/v9_upgrade_kits/allosaurus_v9_eyelids_shocks_covers.{stl,3mf}
  - outputs/v9_upgrade_kits/v9_sprint_eyelids_covers_showcase.png
  - product_studio/uploads/v9_sprint_eyelids_covers_showcase.png
  - outputs/v9_upgrade_kits/v9_verification_report.json
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation
import trimesh

_CAD_DIR = Path(__file__).resolve().parent
_VAR_DIR = _CAD_DIR / "variants"
REPO = _CAD_DIR.parents[1]
_PROD_STUDIO = REPO / "product_studio"
for _p in (str(_CAD_DIR), str(_VAR_DIR), str(_PROD_STUDIO)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from v9_sprint_eyelids_shocks_and_covers import (
    ALL_SPECIES,
    V9_TELEMETRY_KEYS,
    _mesh_intersection_volume_mm3,
    build_articulated_eyelid_assembly,
    get_v9_print_parts,
)
from app.dfm_engine import audit_p1s_dfm

import build_trex_v18_2_organic_sculpt as m_trex
import build_trex_baby_hatchling as m_baby
import build_utahraptor_v1_0 as m_raptor
import build_allosaurus_v1_0 as m_allo

import build_trex_varA_tendon_apex as m_trex_varA
import build_baby_varB_intellisaurus_playful as m_baby_varB
import build_utahraptor_varC_sickle_biomech as m_raptor_varC
import build_allosaurus_varA_jurassic_tendon as m_allo_varA

OUT_DIR = REPO / "outputs" / "v9_upgrade_kits"
UPLOADS_DIR = REPO / "product_studio" / "uploads"


# ---------------------------------------------------------------------------
# 1. PACK & EXPORT 4 PRINTABLE BAMBU LAB P1S UPGRADE KIT PLATES (<= 220 mm)
# ---------------------------------------------------------------------------
def _pack_plate_rows(
    items: List[Tuple[str, trimesh.Trimesh]],
    max_row_w: float = 195.0,
    gap_mm: float = 7.0,
) -> Tuple[trimesh.Trimesh, Dict[str, trimesh.Trimesh]]:
    """Deterministic shelf-packer placing every part cleanly on Z = 0.000 mm."""
    placed: Dict[str, trimesh.Trimesh] = {}
    cur_x = 0.0
    cur_y = 0.0
    row_h = 0.0

    for name, mesh in items:
        m = mesh.copy()
        b = m.bounds
        dx = float(b[1][0] - b[0][0])
        dy = float(b[1][1] - b[0][1])
        # Shift local origin to (0, 0, 0)
        m.apply_translation([-float(b[0][0]), -float(b[0][1]), -float(b[0][2])])

        if cur_x > 0.0 and (cur_x + dx) > max_row_w:
            cur_x = 0.0
            cur_y += row_h + gap_mm
            row_h = 0.0

        m.apply_translation([cur_x, cur_y, 0.0])
        placed[name] = m
        cur_x += dx + gap_mm
        row_h = max(row_h, dy)

    combined = trimesh.util.concatenate(list(placed.values()))
    # Center XY around (0, 0), keep Z_min == 0.000 mm
    cb = combined.bounds
    cx = 0.5 * float(cb[0][0] + cb[1][0])
    cy = 0.5 * float(cb[0][1] + cb[1][1])
    z0 = float(cb[0][2])
    shift = np.array([-cx, -cy, -z0], dtype=np.float64)
    combined.apply_translation(shift)
    for k in placed:
        placed[k].apply_translation(shift)
    return combined, placed


def export_all_p1s_upgrade_kits() -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, trimesh.Trimesh]]]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    plate_stats: Dict[str, Dict[str, Any]] = {}
    plate_parts_map: Dict[str, Dict[str, trimesh.Trimesh]] = {}

    for sp in ALL_SPECIES:
        pp = get_v9_print_parts(sp)
        # Full bilateral upgrade kit (17 parts: 2x eyes/lids/cranks + 1x ES9051 mount + 2x covers + 2x RC shocks)
        kit_items: List[Tuple[str, trimesh.Trimesh]] = [
            ("hip_thigh_cover_L", pp["hip_thigh_cover"]),
            ("hip_thigh_cover_R", pp["hip_thigh_cover"]),
            ("knee_ankle_cover_L", pp["knee_ankle_cover"]),
            ("knee_ankle_cover_R", pp["knee_ankle_cover"]),
            ("shock_body_L", pp["shock_body"]),
            ("shock_body_R", pp["shock_body"]),
            ("shock_piston_L", pp["shock_piston"]),
            ("shock_piston_R", pp["shock_piston"]),
            ("es9051_servo_mount", pp["es9051_servo_mount"]),
            ("crank_linkage_L", pp["crank_linkage"]),
            ("crank_linkage_R", pp["crank_linkage"]),
            ("upper_eyelid_L", pp["upper_eyelid"]),
            ("upper_eyelid_R", pp["upper_eyelid"]),
            ("lower_eyelid_L", pp["lower_eyelid"]),
            ("lower_eyelid_R", pp["lower_eyelid"]),
            ("eyeball_L", pp["eyeball"]),
            ("eyeball_R", pp["eyeball"]),
        ]
        plate_mesh, placed_dict = _pack_plate_rows(kit_items, max_row_w=195.0, gap_mm=7.0)
        dfm = audit_p1s_dfm(plate_mesh)
        ext = [round(float(v), 2) for v in plate_mesh.extents]
        z_min = round(float(plate_mesh.bounds[0][2]), 4)

        assert plate_mesh.is_watertight, f"{sp} upgrade kit plate not watertight!"
        assert max(ext) <= 220.0, f"{sp} upgrade kit plate exceeds 220 mm: {ext}"
        assert float(dfm["oh45_pct"]) <= 12.0, f"{sp} upgrade kit OH45={dfm['oh45_pct']}% > 12%"
        assert abs(z_min) <= 1e-3, f"{sp} upgrade kit Z_min={z_min} != 0"

        stem = f"{sp}_v9_eyelids_shocks_covers"
        stl_path = OUT_DIR / f"{stem}.stl"
        tmf_path = OUT_DIR / f"{stem}.3mf"
        plate_mesh.export(str(stl_path))
        plate_mesh.export(str(tmf_path))

        plate_stats[sp] = {
            "stl": str(stl_path.relative_to(REPO)),
            "3mf": str(tmf_path.relative_to(REPO)),
            "parts_count": len(kit_items),
            "extents_mm": ext,
            "z_min_mm": z_min,
            "watertight": bool(plate_mesh.is_watertight),
            "oh45_pct": round(float(dfm["oh45_pct"]), 2),
            "stl_kb": round(stl_path.stat().st_size / 1024.0, 1),
        }
        plate_parts_map[sp] = placed_dict
        print(
            f"[PLATE] {stem:40s} | Parts={len(kit_items):2d} | "
            f"Size={ext[0]:5.1f}x{ext[1]:5.1f}x{ext[2]:4.1f}mm | "
            f"OH45={dfm['oh45_pct']:4.2f}% | WT={plate_mesh.is_watertight} | Zmin={z_min:.3f}mm"
        )
    return plate_stats, plate_parts_map


# ---------------------------------------------------------------------------
# 2. CRISP 4-PANEL VISUAL SHOWCASE RENDERER (PIL PAINTER'S SHADED MESHES)
# ---------------------------------------------------------------------------
def _render_mesh_panel(
    posed_dict: Dict[str, trimesh.Trimesh],
    color_fn,
    w: int,
    h: int,
    title: str,
    subtitle: str,
    rot_cam: Optional[np.ndarray] = None,
    draw_ground: bool = True,
    pad_frac: float = 0.08,
    bg_rgb: Tuple[int, int, int] = (15, 23, 42),
) -> Image.Image:
    R = np.eye(3, dtype=np.float64) if rot_cam is None else np.asarray(rot_cam, dtype=np.float64)
    light_dir = np.array([0.36, 0.78, 0.50], dtype=np.float64)
    light_dir /= np.linalg.norm(light_dir)

    all_v = np.vstack([
        np.asarray(m.vertices, dtype=np.float64) @ R.T
        for m in posed_dict.values()
        if len(m.faces) > 0
    ])
    x0, x1 = float(all_v[:, 0].min()), float(all_v[:, 0].max())
    z0, z1 = float(all_v[:, 2].min()), float(all_v[:, 2].max())
    dx = max(1e-3, x1 - x0)
    dz = max(1e-3, z1 - z0)
    x0 -= pad_frac * dx
    x1 += pad_frac * dx
    z0 = (-0.06 * dz) if (draw_ground and rot_cam is None and z0 >= -2.0) else (z0 - pad_frac * dz)
    z1 += pad_frac * dz

    img = Image.new("RGB", (w, h), bg_rgb)
    draw = ImageDraw.Draw(img)

    top_margin = 54
    bot_margin = 20
    side_margin = 24
    scale = min((w - 2 * side_margin) / max(1e-3, x1 - x0), (h - top_margin - bot_margin) / max(1e-3, z1 - z0))
    ox = side_margin + 0.5 * ((w - 2 * side_margin) - (x1 - x0) * scale) - x0 * scale
    oy = (h - bot_margin) + z0 * scale

    if draw_ground and rot_cam is None:
        gy = int(round(oy))
        draw.line([(16, gy), (w - 16, gy)], fill=(71, 85, 105), width=2)
        for gx_mm in range(-400, 500, 50):
            gx = int(round(ox + gx_mm * scale))
            if 20 <= gx <= w - 20:
                draw.line([(gx, gy), (gx, gy + 5)], fill=(71, 85, 105), width=1)

    # Collect triangles for painter's depth sort (far -> near along +Y camera view)
    tris: List[Tuple[float, Tuple[int, int, int], List[Tuple[float, float]]]] = []
    for name, mesh in posed_dict.items():
        if len(mesh.faces) == 0:
            continue
        base_col = np.asarray(color_fn(name), dtype=np.float64)
        V = np.asarray(mesh.vertices, dtype=np.float64) @ R.T
        F = np.asarray(mesh.faces, dtype=np.int64)
        v0 = V[F[:, 0]]
        v1 = V[F[:, 1]]
        v2 = V[F[:, 2]]
        normals = np.cross(v1 - v0, v2 - v0)
        nlen = np.linalg.norm(normals, axis=1, keepdims=True)
        valid = (nlen[:, 0] > 1e-9)
        v0, v1, v2, normals, nlen = v0[valid], v1[valid], v2[valid], normals[valid], nlen[valid]
        normals = normals / nlen
        # Backface cull: camera looks from +Y toward -Y, so visible faces have normal_y > -0.15
        vis = normals[:, 1] > -0.15
        v0, v1, v2, normals = v0[vis], v1[vis], v2[vis], normals[vis]
        if len(v0) == 0:
            continue
        depths = (v0[:, 1] + v1[:, 1] + v2[:, 1]) / 3.0
        ndotl = np.clip(normals @ light_dir, 0.0, 1.0)
        shade = 0.28 + 0.72 * ndotl
        px0 = ox + v0[:, 0] * scale
        py0 = oy - v0[:, 2] * scale
        px1 = ox + v1[:, 0] * scale
        py1 = oy - v1[:, 2] * scale
        px2 = ox + v2[:, 0] * scale
        py2 = oy - v2[:, 2] * scale
        for i in range(len(depths)):
            s = float(shade[i])
            col = (
                int(min(255, base_col[0] * s)),
                int(min(255, base_col[1] * s)),
                int(min(255, base_col[2] * s)),
            )
            tris.append((float(depths[i]), col, [(float(px0[i]), float(py0[i])), (float(px1[i]), float(py1[i])), (float(px2[i]), float(py2[i]))]))

    tris.sort(key=lambda t: t[0])
    for _, col, pts in tris:
        draw.polygon(pts, fill=col)

    # Header bar
    draw.rectangle([(0, 0), (w, 46)], fill=(10, 15, 28))
    draw.line([(0, 46), (w, 46)], fill=(51, 65, 85), width=1)
    draw.text((14, 7), title, fill=(248, 250, 252))
    draw.text((14, 25), subtitle, fill=(148, 163, 184))
    return img


def render_v9_showcase_png(
    allo_sprint: Dict[str, Any],
    trex_sprint: Dict[str, Any],
    plate_parts_trex: Dict[str, trimesh.Trimesh],
) -> Path:
    pw, ph = 720, 460

    def _dino_color(name: str, body_rgb: Tuple[int, int, int]) -> Tuple[int, int, int]:
        if name.startswith("v9_hip_thigh_cover") or name.startswith("v9_knee_ankle_cover"):
            return (56, 189, 248)   # Bright Cyan-Blue snap-on joint covers!
        if name.startswith("v9_shock_body"):
            return (249, 115, 22)   # Vibrant Orange RC oil-shock cylinder + coil ribs!
        if name.startswith("v9_shock_piston"):
            return (226, 232, 240)  # Polished Steel shock piston rod!
        if name.startswith("v9_upper_eyelid") or name.startswith("v9_lower_eyelid"):
            return (250, 204, 21)   # Golden articulated eyelids!
        if name.startswith("v9_eyeball"):
            return (248, 250, 252)  # Glossy White eyeball dome!
        if "chassis" in name or "yoke" in name or "strap" in name:
            return (71, 85, 105)
        if "pushrod" in name or "para_link" in name or "crank" in name:
            return (148, 163, 184)
        if "foot_hub" in name or "toe_rack" in name:
            return (82, 136, 128)
        return body_rgb

    # Shift posed dicts onto Z = 0 using their bed_shift_mm
    def _shift_dict(posed: Dict[str, trimesh.Trimesh], shift: List[float]) -> Dict[str, trimesh.Trimesh]:
        s = np.asarray(shift, dtype=np.float64)
        out = {}
        for k, m in posed.items():
            c = m.copy()
            c.apply_translation(s)
            out[k] = c
        return out

    # Panel 1: Allosaurus Full-Extension Push-Off Sprint (side profile matching BBC Allosaurus GIF!)
    allo_posed = _shift_dict(allo_sprint["posed"], allo_sprint["bed_shift_mm"])
    allo_tel = allo_sprint["telemetry"]
    p1 = _render_mesh_panel(
        allo_posed,
        lambda n: _dino_color(n, (94, 134, 148)),
        pw, ph,
        "1. ALLOSAURUS FULL-EXTENSION PUSH-OFF SPRINT (SPEC v009)",
        f"Phase=0.25 | HipExt=+{allo_tel['sprint_pushoff_ext_deg']:.1f} deg | Pitch=+{allo_tel['body_pitch_deg']:.1f} deg | Shock={allo_tel['shock_compression_mm']:.1f}mm",
        rot_cam=None,
        draw_ground=True,
    )

    # Panel 2: Adult T-Rex Full-Extension Sprint w/ Snap-On Joint Covers & RC Oil-Shock Achilles Dampers
    trex_posed = _shift_dict(trex_sprint["posed"], trex_sprint["bed_shift_mm"])
    trex_tel = trex_sprint["telemetry"]
    R_34 = Rotation.from_euler("xz", [8.0, -18.0], degrees=True).as_matrix()
    p2 = _render_mesh_panel(
        trex_posed,
        lambda n: _dino_color(n, (102, 132, 98)),
        pw, ph,
        "2. ADULT T-REX SPRINT + SNAP-ON COVERS (CYAN) & RC SHOCKS (ORANGE)",
        f"Phase=0.25 | HipExt=+{trex_tel['sprint_pushoff_ext_deg']:.1f} deg | Covers=ON | 0.000000 mm^3 Collision",
        rot_cam=R_34,
        draw_ground=False,
    )

    # Panel 3: Close-Up of Articulated Blinking Eyelids (0% Open vs 100% Closed)
    eye_open = build_articulated_eyelid_assembly("trex_adult", blink_01=0.0)["parts"]
    eye_closed = build_articulated_eyelid_assembly("trex_adult", blink_01=1.0)["parts"]
    eye_scene: Dict[str, trimesh.Trimesh] = {}
    for label, asm, x_off in (("open", eye_open, -18.0), ("closed", eye_closed, +18.0)):
        for k in ("eyeball_l", "upper_eyelid_l", "lower_eyelid_l"):
            m = asm[k].copy()
            # Center around eye origin then offset left/right for clean side-by-side comparison
            ex, ey, ez = 26.6, 21.8, 29.0
            m.apply_translation([-ex + x_off, -ey, -ez])
            eye_scene[f"{label}_{k}"] = m

    def _eye_col(n: str) -> Tuple[int, int, int]:
        if "eyeball" in n:
            return (241, 245, 249)
        if "upper_eyelid" in n:
            return (250, 204, 21)
        if "lower_eyelid" in n:
            return (56, 189, 248)
        return (148, 163, 184)

    R_eye = Rotation.from_euler("xz", [12.0, -24.0], degrees=True).as_matrix()
    p3 = _render_mesh_panel(
        eye_scene,
        _eye_col,
        pw, ph,
        "3. ARTICULATED BLINKING EYELIDS CLOSE-UP (ES9051 MICRO-SERVO)",
        "LEFT: 0% Open (72 deg Aperture)  |  RIGHT: 100% Closed (5 deg Seam Gap, 0.000000 mm^3 Col)",
        rot_cam=R_eye,
        draw_ground=False,
        pad_frac=0.18,
    )
    d3 = ImageDraw.Draw(p3)
    d3.text((130, ph - 28), "0% OPEN (ALERT)", fill=(250, 204, 21))
    d3.text((pw - 285, ph - 28), "100% CLOSED (BLINK)", fill=(56, 189, 248))

    # Panel 4: Printable Bambu Lab P1S Upgrade Kit Plate Layout (Top-Down Isometric)
    def _plate_col(n: str) -> Tuple[int, int, int]:
        if "cover" in n:
            return (56, 189, 248)
        if "shock_body" in n:
            return (249, 115, 22)
        if "shock_piston" in n:
            return (226, 232, 240)
        if "eyelid" in n:
            return (250, 204, 21)
        if "eyeball" in n:
            return (248, 250, 252)
        if "es9051" in n:
            return (168, 85, 247)
        return (74, 222, 128)

    # Rotate so +Z (bed height) tilts cleanly toward viewer (+Y cam looks along -Y -> rotate X by -58 deg)
    R_plate = Rotation.from_euler("xz", [-58.0, 22.0], degrees=True).as_matrix()
    p4 = _render_mesh_panel(
        plate_parts_trex,
        _plate_col,
        pw, ph,
        "4. PRINTABLE BAMBU LAB P1S UPGRADE KIT PLATE (17 PARTS, <=220mm)",
        "Eyelids + ES9051 Mount + Snap-On Joint Covers + RC Oil-Shock Mounts | 100% Watertight, <=12% OH45",
        rot_cam=R_plate,
        draw_ground=False,
        pad_frac=0.10,
    )

    canvas = Image.new("RGB", (pw * 2, ph * 2), (10, 15, 28))
    canvas.paste(p1, (0, 0))
    canvas.paste(p2, (pw, 0))
    canvas.paste(p3, (0, ph))
    canvas.paste(p4, (pw, ph))

    out_png = OUT_DIR / "v9_sprint_eyelids_covers_showcase.png"
    canvas.save(str(out_png))
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(str(out_png), str(UPLOADS_DIR / "v9_sprint_eyelids_covers_showcase.png"))
    print(f"[SHOWCASE] Saved {out_png.relative_to(REPO)} & copied to product_studio/uploads/")
    return out_png


# ---------------------------------------------------------------------------
# 3. END-TO-END FLEET VERIFICATION (4 CORE SPECIES + 4 SAMPLE VARIANTS)
# ---------------------------------------------------------------------------
def _verify_v9_collisions(posed: Dict[str, trimesh.Trimesh]) -> Tuple[float, float, float, Dict[str, float]]:
    """
    Exhaustive manifold3d collision check across:
      1. Eyelid assemblies (upper/lower lid <-> eyeball, upper <-> lower) on L & R.
      2. ALL pairwise combinations among (v9_hip_thigh_cover_*, v9_knee_ankle_cover_*,
         v9_shock_body_*, v9_shock_piston_*) on each side AND cross-side.
      3. Every cover & shock mesh against ALL posed dinosaur leg, linkage & torso meshes
         (thigh/femur, shin/tibia, metatarsus, foot_hub, upper_para_link, lower_para_link,
         upper_pushrod, torso/chassis/rib/belly_tray).
    Returns `(max_eye_col, max_cov_self_col, max_cov_body_col, worst_hits)`.
    """
    max_eye_col = 0.0
    max_cov_self_col = 0.0
    max_cov_body_col = 0.0
    worst_hits: Dict[str, float] = {}

    for sfx in ("l", "r"):
        eb = posed[f"v9_eyeball_{sfx}"]
        ul = posed[f"v9_upper_eyelid_{sfx}"]
        ll = posed[f"v9_lower_eyelid_{sfx}"]
        for m1, m2 in ((ul, eb), (ll, eb), (ul, ll)):
            max_eye_col = max(max_eye_col, _mesh_intersection_volume_mm3(m1, m2))

    v9_leg_keys = [
        k for k in sorted(posed.keys())
        if k.startswith(("v9_hip_thigh_cover_", "v9_knee_ankle_cover_", "v9_shock_body_", "v9_shock_piston_"))
    ]
    body_tokens = (
        "thigh", "femur", "shin", "tibia", "metatarsus", "foot_hub",
        "torso", "chassis", "belly_tray", "rib_",
        "upper_para_link", "lower_para_link", "upper_pushrod",
    )
    body_keys = [
        k for k in sorted(posed.keys())
        if (not k.startswith("v9_")) and any(tok in k for tok in body_tokens)
    ]

    # 1. ALL pairwise cover/shock self-collision pairs (including hc <-> sb, hc <-> sp, kc <-> sp!)
    for i in range(len(v9_leg_keys)):
        k1 = v9_leg_keys[i]
        m1 = posed[k1]
        for j in range(i + 1, len(v9_leg_keys)):
            k2 = v9_leg_keys[j]
            vol = _mesh_intersection_volume_mm3(m1, posed[k2])
            if vol > max_cov_self_col:
                max_cov_self_col = vol
            if vol > 1e-6:
                worst_hits[f"{k1}<->{k2}"] = round(vol, 6)

    # 2. ALL cover/shock vs posed dinosaur leg/linkage/torso meshes
    for vk in v9_leg_keys:
        vm = posed[vk]
        for bk in body_keys:
            vol = _mesh_intersection_volume_mm3(vm, posed[bk])
            if vol > max_cov_body_col:
                max_cov_body_col = vol
            if vol > 1e-6:
                worst_hits[f"{vk}<->{bk}"] = round(vol, 6)

    return max_eye_col, max_cov_self_col, max_cov_body_col, worst_hits


def run_end_to_end_verification() -> Dict[str, Any]:
    print("=" * 108)
    print("SPEC v009 FLEET EXPORT + END-TO-END VERIFICATION")
    print("=" * 108)

    plate_stats, plate_parts_map = export_all_p1s_upgrade_kits()
    print("-" * 108)

    targets = [
        ("trex_adult (core)", m_trex.build_trex_v18_2_assembled_at_phase, m_trex.build_trex_v18_2_servo_test),
        ("trex_baby (core)", m_baby.build_trex_baby_hatchling_assembled_at_phase, m_baby.build_trex_baby_hatchling_servo_test),
        ("utahraptor (core)", m_raptor.build_utahraptor_v1_0_assembled_at_phase, m_raptor.build_utahraptor_v1_0_servo_test),
        ("allosaurus (core)", m_allo.build_allosaurus_v1_0_assembled_at_phase, m_allo.build_allosaurus_v1_0_servo_test),
        ("trex_varA", m_trex_varA.build_assembled_at_phase, m_trex_varA.build_servo_test),
        ("baby_varB", m_baby_varB.build_assembled_at_phase, m_baby_varB.build_servo_test),
        ("utahraptor_varC", m_raptor_varC.build_assembled_at_phase, m_raptor_varC.build_servo_test),
        ("allosaurus_varA", m_allo_varA.build_assembled_at_phase, m_allo_varA.build_servo_test),
    ]

    results: Dict[str, Any] = {}
    cached_for_render: Dict[str, Dict[str, Any]] = {}

    for label, fn_phase, fn_servo in targets:
        # 1. Sprint at phase=0.25 (peak full-extension push-off!)
        res_sprint = fn_phase(phase=0.25, gait_mode="sprint", joint_covers=True)
        z_min_sprint = float(res_sprint["mesh"].bounds[0][2])
        tel_s = res_sprint["telemetry"]
        eye_col_s, cov_self_s, cov_body_s, hits_s = _verify_v9_collisions(res_sprint["posed"])

        assert abs(z_min_sprint) <= 1e-3, f"{label} sprint Z_min={z_min_sprint}"
        assert eye_col_s <= 1e-6, f"{label} sprint eyelid collision={eye_col_s}"
        assert cov_self_s <= 1e-6, f"{label} sprint cover/shock self-collision={cov_self_s} hits={hits_s}"
        assert cov_body_s <= 1e-6, f"{label} sprint cover/shock vs leg/torso collision={cov_body_s} hits={hits_s}"
        for k in V9_TELEMETRY_KEYS:
            assert k in tel_s, f"{label} sprint missing telemetry key {k}"
        assert tel_s["sprint_pushoff_ext_deg"] >= 34.0, f"{label} sprint_pushoff_ext_deg={tel_s['sprint_pushoff_ext_deg']}"
        assert tel_s["joint_covers_active"] is True

        # 2. Servo test with eye_blink_01=0.85 & joint_covers=True
        res_servo = fn_servo(eye_blink_01=0.85, joint_covers=True)
        z_min_servo = float(res_servo["mesh"].bounds[0][2])
        tel_v = res_servo["telemetry"]
        eye_col_v, cov_self_v, cov_body_v, hits_v = _verify_v9_collisions(res_servo["posed"])

        assert abs(z_min_servo) <= 1e-3, f"{label} servo_test Z_min={z_min_servo}"
        assert eye_col_v <= 1e-6, f"{label} servo_test eyelid collision={eye_col_v}"
        assert cov_self_v <= 1e-6, f"{label} servo_test cover/shock self-collision={cov_self_v} hits={hits_v}"
        assert cov_body_v <= 1e-6, f"{label} servo_test cover/shock vs leg/torso collision={cov_body_v} hits={hits_v}"
        assert abs(float(tel_v["eye_blink_01"]) - 0.85) < 1e-4, f"{label} servo_test eye_blink_01={tel_v['eye_blink_01']}"
        assert tel_v["joint_covers_active"] is True

        # 3. Quick check joint_covers=False cleanly omits covers
        res_nocov = fn_servo(eye_blink_01=0.20, joint_covers=False)
        assert "v9_hip_thigh_cover_l" not in res_nocov["posed"]
        assert res_nocov["telemetry"]["joint_covers_active"] is False

        results[label] = {
            "sprint_z_min_mm": round(z_min_sprint, 4),
            "sprint_pushoff_ext_deg": tel_s["sprint_pushoff_ext_deg"],
            "sprint_body_pitch_deg": tel_s["body_pitch_deg"],
            "sprint_shock_comp_mm": tel_s["shock_compression_mm"],
            "sprint_eye_col_mm3": round(eye_col_s, 6),
            "sprint_cov_self_col_mm3": round(cov_self_s, 6),
            "sprint_cov_body_col_mm3": round(cov_body_s, 6),
            "servo_z_min_mm": round(z_min_servo, 4),
            "servo_eye_blink_01": tel_v["eye_blink_01"],
            "servo_eye_col_mm3": round(eye_col_v, 6),
            "servo_cov_self_col_mm3": round(cov_self_v, 6),
            "servo_cov_body_col_mm3": round(cov_body_v, 6),
            "nocov_verified": True,
        }
        if label in ("allosaurus (core)", "trex_adult (core)"):
            cached_for_render[label] = res_sprint

        print(
            f"[PASS] {label:18s} | SprintZ={z_min_sprint:.3f}mm | Ext=+{tel_s['sprint_pushoff_ext_deg']:4.1f}deg | "
            f"EyeCol={max(eye_col_s, eye_col_v):.6f} | CovSelf={max(cov_self_s, cov_self_v):.6f} | "
            f"CovBody={max(cov_body_s, cov_body_v):.6f} mm^3"
        )

    print("-" * 108)
    showcase_path = render_v9_showcase_png(
        allo_sprint=cached_for_render["allosaurus (core)"],
        trex_sprint=cached_for_render["trex_adult (core)"],
        plate_parts_trex=plate_parts_map["trex_adult"],
    )

    report = {
        "spec": "SPEC v009",
        "plates": plate_stats,
        "fleet_verification": results,
        "showcase_png": str(showcase_path.relative_to(REPO)),
        "all_passed": True,
    }
    report_path = OUT_DIR / "v9_verification_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("=" * 108)
    print(f"ALL SPEC v009 FLEET CHECKS & P1S EXPORTS PASSED! Report -> {report_path.relative_to(REPO)}")
    print("=" * 108)
    return report


if __name__ == "__main__":
    run_end_to_end_verification()
