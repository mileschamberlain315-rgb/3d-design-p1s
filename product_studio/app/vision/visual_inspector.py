"""
High-Precision Z-Buffer 3D Visual Inspector & Side-by-Side Blueprint Comparator
for the Antigravity 3D Ring Studio.

Provides:
1. True Per-Pixel Barycentric Z-Buffer Rasterizer (`render_mesh_zbuffer`) with:
   - Smooth vertex normal interpolation (Phong/Blinn-Phong shading)
   - Analytical Oxidized Dark Silver cavity patina (darkened maw abyss, tooth crevices, and lattice recesses;
     bright satin silver highlights on outer lattice ribs, bezel rim, and tooth tips)
   - Cross-section clipping (`slice_z` or `slice_x`) with hatched/highlighted cut-plane cross-section faces
     matching technical jewelry blueprints (`SECTION A-A`).
2. `render_blueprint_comparison_sheet()`:
   - Generates a 6-panel side-by-side comparison PNG matching the exact 3 views of `IMG_4325.jpeg`:
     * Top Row: Blueprint `ISOMETRIC VIEW` | Blueprint `TOP VIEW (PLAN VIEW)` | Blueprint `SECTION A-A`
     * Bottom Row: 3D CAD `ISOMETRIC VIEW` | 3D CAD `TOP VIEW (PLAN VIEW)` | 3D CAD `SECTION A-A`
3. `compute_blueprint_fidelity_metrics()`:
   - Quantitative geometric audit of the 3D ring mesh against the Sandworm Lattice Ring blueprint specs.
"""

from __future__ import annotations

import io
import math
from pathlib import Path
from typing import Dict, Any, Tuple, Optional

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont


def _compute_smooth_vertex_normals(verts: np.ndarray, faces: np.ndarray) -> np.ndarray:
    """Compute area-weighted smooth vertex normals for a triangle mesh, welding duplicate STL vertices."""
    v0 = verts[faces[:, 0]]
    v1 = verts[faces[:, 1]]
    v2 = verts[faces[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)
    raw_v = np.ascontiguousarray(np.round(verts, 4), dtype=np.float32)
    v_bytes = raw_v.view(np.dtype((np.void, raw_v.dtype.itemsize * 3))).ravel()
    _, u_idx, inv_idx = np.unique(v_bytes, return_index=True, return_inverse=True)
    vn_u = np.zeros((len(u_idx), 3), dtype=np.float32)
    f_w = inv_idx[faces]
    np.add.at(vn_u, f_w[:, 0], fn)
    np.add.at(vn_u, f_w[:, 1], fn)
    np.add.at(vn_u, f_w[:, 2], fn)
    norms = np.linalg.norm(vn_u, axis=1, keepdims=True) + 1e-8
    vn_u = (vn_u / norms).astype(np.float32)
    return vn_u[inv_idx]


def _compute_oxidized_patina_vertex_factors(
    verts: np.ndarray,
    v_normals: Optional[np.ndarray] = None,
    r_inner: float = 9.475,
) -> np.ndarray:
    """
    Compute per-vertex brightness/patina factor in `[0.04, 1.18]` mimicking Matte Oxidized Dark Silver:
    - Deep Maw vortex throat & central abyss: pitch-dark charcoal patina (`0.04 - 0.35`)
    - Tooth tips & dorsal ridges: bright burnished silver (`0.78 - 1.08`)
    - Inner gallery & lattice window walls: dark oxidized recess (`0.26 - 0.46`)
    - Outer lattice ribs, arch rims, & top bezel collar: satin silver (`0.94 - 1.15`)
    """
    x, y, z = verts[:, 0], verts[:, 1], verts[:, 2]
    r_xy = np.hypot(x, y)
    r_xz = np.hypot(x, z)
    bezel_top_y = float(np.max(y))
    # Calibrated Maw Bezel outer/inner radii for US Size 9 reference
    r_maw_outer = float(r_inner * (10.15 / 9.475))
    r_maw_inner = r_maw_outer * 0.835
    maw_bottom_y = r_inner - 0.02

    patina = np.ones(len(verts), dtype=np.float32)

    # 1. Inside the Maw Funnel & Throat Cavity (strictly inside `r_xz < r_maw_inner` and above the inner bore roof)
    on_comfort_bore = (r_xy < r_inner + 0.62) & ~((r_xz < 1.85) & (y > r_inner + 0.85))
    in_maw = (y > maw_bottom_y) & (r_xz < r_maw_inner) & (~on_comfort_bore)
    depth_t = np.clip((y - maw_bottom_y) / max(1.0, bezel_top_y - maw_bottom_y), 0.0, 1.0)
    radial_t = np.clip(r_xz / max(1.0, r_maw_inner), 0.0, 1.0)
    # Compute protrusion distance from the curved funnel wall `r_wall(y)` so root creases & central throat are dark charcoal
    y_throat_top = r_inner + 1.80
    tf_wall = np.clip((y - y_throat_top) / max(1.0, (bezel_top_y - 0.16) - y_throat_top), 0.0, 1.0)
    r_wall_y = 0.54 + (r_maw_inner - 0.54) * (tf_wall ** 0.62)
    protrude_mm = np.maximum(0.0, r_wall_y - r_xz)
    crevice_factor = 0.16 + 0.84 * np.clip((protrude_mm - 0.04) / 0.18, 0.0, 1.0)
    raw_throat_ao = np.clip((r_xz - 0.22) / 1.35, 0.04, 1.0) ** 0.62
    deep_throat_w = np.clip((0.56 - depth_t) / 0.22, 0.0, 1.0)
    throat_abyss_ao = 1.0 - deep_throat_w * (1.0 - raw_throat_ao)
    slot_ao = np.ones(len(verts), dtype=np.float32)
    upward_highlight = np.zeros(len(verts), dtype=np.float32)
    if v_normals is not None:
        n_tan = np.abs(-z * v_normals[:, 0] + x * v_normals[:, 2]) / np.maximum(1e-4, r_xz)
        underside = np.clip(-v_normals[:, 1], 0.0, 1.0)
        slot_ao = (1.0 - 0.52 * (n_tan ** 1.35)) * (1.0 - 0.45 * (underside ** 1.2))
        upward_highlight = 0.24 * np.clip(v_normals[:, 1], 0.0, 1.0) * np.clip((depth_t - 0.52) / 0.35, 0.0, 1.0)
    # Deep central abyss is pitch-black vortex; protruding tooth arches & proud crown reliefs catch bright satin silver light
    maw_patina = (
        (0.03 + 0.66 * (depth_t ** 0.76) * (0.38 + 0.62 * (radial_t ** 0.46)) + 0.42 * (radial_t ** 0.70))
        * crevice_factor
        * slot_ao
        * throat_abyss_ao
        + upward_highlight
    )
    patina = np.where(in_maw, maw_patina, patina)

    # 2. Recessed hollow gallery OR Solid Core Infill recessed diamond pockets
    above_inner_bore = np.clip((r_xy - (r_inner + 0.92)) / 0.22, 0.0, 1.0)
    inward_facing = np.zeros(len(verts), dtype=np.float32)
    if v_normals is not None:
        rad_dot = (x * v_normals[:, 0] + y * v_normals[:, 1] + z * v_normals[:, 2]) / np.maximum(1e-4, np.sqrt(x * x + y * y + z * z))
        inward_facing = np.clip((-0.05 - rad_dot) / 0.35, 0.0, 1.0) * np.clip((r_xy - (r_inner + 1.25)) / 0.20, 0.0, 1.0)

    # Compute exact radial depth below the outer signet dome (`dome_depth = r_dome - r_xy`)
    th_arr = np.arctan2(y, x)
    s_arr = np.maximum(0.0, 0.5 * (1.0 + np.sin(th_arr)))
    bottom_w = 6.2 * (r_inner / 9.475)
    top_w = max(bottom_w + 3.4, r_maw_outer * 2.15)
    base_hw = 0.5 * (bottom_w + (top_w - bottom_w) * (s_arr ** 1.38))
    web_saddle = 0.16 * (np.cos(th_arr) ** 4) * np.maximum(0.0, 1.0 - np.abs(np.sin(th_arr)) * 1.4)
    hw_arr = np.maximum(2.2, base_hw - web_saddle)

    s_th = np.sin(th_arr)
    c_th = np.abs(np.cos(th_arr))
    x_eq = r_inner + 1.90 + 0.65
    r_bot = r_inner + 1.90
    x_rim = r_maw_outer + 0.06
    r_rim = math.hypot(x_rim, bezel_top_y)
    s_rim = bezel_top_y / max(1e-4, r_rim)
    u_sh = s_th / max(0.25, s_rim)
    r_upper = np.where(
        u_sh <= 1.0,
        x_eq + (r_rim - x_eq) * (np.maximum(0.0, u_sh) ** 1.46),
        r_rim + 1.46 * (r_rim - x_eq) * (np.maximum(0.0, u_sh - 1.0) / (1.0 + 1.2 * np.maximum(0.0, u_sh - 1.0))),
    )
    r_lower = r_bot + (x_eq - r_bot) * (c_th ** 1.38) + 0.34 * (np.abs(s_th) ** 1.15) * (np.sin(2.0 * th_arr) ** 2)
    base_lift = np.where(s_th <= 0.0, r_lower - r_inner, r_upper - r_inner)
    c_lift = base_lift - 1.20
    c0_d = 0.012 ** 0.27
    s0_d = 0.008 ** 0.32
    sa_s = np.clip(np.abs(z) / np.maximum(0.4, hw_arr), 0.0, 1.0)
    sa2 = np.clip(((sa_s * (1.0 - s0_d) + s0_d) ** (1.0 / 0.32)) - 0.008, 0.0, 1.0)
    ca2 = np.maximum(0.0, 1.0 - sa2)
    ca_s = (((ca2 + 0.012) ** 0.27) - c0_d) / (1.0 - c0_d)
    r_dome_arr = (r_inner + 1.20) + np.maximum(0.2, c_lift) * ca_s
    dome_depth = r_dome_arr - r_xy
    pocket_recess_w = (
        above_inner_bore
        * np.clip((dome_depth - 0.20) / 0.32, 0.0, 1.0)
        * np.clip(((hw_arr - 0.16) - np.abs(z)) / 0.22, 0.0, 1.0)
        * np.clip(((bezel_top_y - 0.38) - y) / 0.25, 0.0, 1.0)
    )

    band_gallery_w = (
        above_inner_bore
        * np.clip(((r_inner + 2.25) - r_xy) / 0.35, 0.0, 1.0)
        * np.clip((9.6 - np.abs(z)) / 0.45, 0.0, 1.0)
    )
    funnel_back_w = (
        np.clip(y / 1.5, 0.0, 1.0)
        * np.clip(((bezel_top_y - 0.55) - y) / 0.40, 0.0, 1.0)
        * np.clip(((r_maw_inner + 0.85) - r_xz) / 0.55, 0.0, 1.0)
        * above_inner_bore
    )
    gallery_weight = np.where(
        in_maw,
        0.0,
        np.maximum(np.maximum(np.maximum(band_gallery_w, funnel_back_w), inward_facing), pocket_recess_w * 0.78),
    )
    outer_crest_patina = np.where((r_xy >= r_inner + 1.65) & (y < bezel_top_y - 0.28), 1.06, patina)
    patina = np.where(in_maw, patina, (1.0 - gallery_weight) * outer_crest_patina + gallery_weight * 0.20)

    # 3. Highlight top bezel collar & darken concentric bezel engraved grooves
    on_bezel_top = (y >= bezel_top_y - 0.08) & (r_xz >= r_maw_inner - 0.12) & (r_xz <= r_maw_outer + 0.35)
    patina = np.where(on_bezel_top, 1.12, patina)
    in_bezel_groove = (y >= bezel_top_y - 0.28) & (y < bezel_top_y - 0.08) & (r_xz >= r_maw_inner + 0.15) & (r_xz <= r_maw_outer - 0.15)
    patina = np.where(in_bezel_groove, 0.32, patina)

    return np.clip(patina, 0.04, 1.18)


def _clip_mesh_at_axis(
    verts: np.ndarray, faces: np.ndarray, axis: int, slice_val: float
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Clip triangle mesh against the plane `verts[:, axis] <= slice_val`, splitting any straddling
    triangles exactly along the plane so cross-section views (`slice_x`, `slice_y`, `slice_z`)
    have razor-sharp cut edges.
    """
    coord = verts[:, axis]
    f_c = coord[faces]  # (F, 3)
    all_in = np.all(f_c <= slice_val, axis=1)
    all_out = np.all(f_c > slice_val, axis=1)
    kept_faces = faces[all_in]
    straddle_faces = faces[~all_in & ~all_out]

    if len(straddle_faces) == 0:
        return verts, kept_faces

    new_verts = list(verts)
    new_faces = list(kept_faces)
    base_n = len(verts)

    for tri in straddle_faces:
        pts = [verts[tri[0]], verts[tri[1]], verts[tri[2]]]
        cs = [float(pts[0][axis]), float(pts[1][axis]), float(pts[2][axis])]
        poly = []
        for i in range(3):
            j = (i + 1) % 3
            p1, p2 = pts[i], pts[j]
            c1, c2 = cs[i], cs[j]
            in1 = c1 <= slice_val
            in2 = c2 <= slice_val
            if in1:
                poly.append(p1)
            if in1 != in2:
                t = (slice_val - c1) / (c2 - c1 + 1e-12)
                p_int = p1 + t * (p2 - p1)
                p_int[axis] = slice_val
                poly.append(p_int)
        if len(poly) == 3:
            idx0 = base_n
            new_verts.extend(poly)
            new_faces.append([idx0, idx0 + 1, idx0 + 2])
            base_n += 3
        elif len(poly) == 4:
            idx0 = base_n
            new_verts.extend(poly)
            new_faces.append([idx0, idx0 + 1, idx0 + 2])
            new_faces.append([idx0, idx0 + 2, idx0 + 3])
            base_n += 4

    return np.asarray(new_verts, dtype=np.float32), np.asarray(new_faces, dtype=np.int32)


def _clip_mesh_at_z(
    verts: np.ndarray, faces: np.ndarray, slice_z: float
) -> Tuple[np.ndarray, np.ndarray]:
    """Clip triangle mesh against the plane `z <= slice_z`."""
    return _clip_mesh_at_axis(verts, faces, 2, slice_z)


CAMERA_PRESETS: Dict[str, Dict[str, Any]] = {
    "iso": {
        "label": "ISOMETRIC 3/4 (FRONT-RIGHT)",
        "description": "Classic 3/4 isometric overview showing the Maw aperture, bezel, and right shoulder lattice",
        "yaw_deg": -36.0,
        "pitch_deg": 28.0,
        "roll_deg": 0.0,
        "zoom": 1.0,
        "pan_x_mm": 0.0,
        "pan_y_mm": 0.0,
        "pan_z_mm": 0.0,
    },
    "iso_left": {
        "label": "ISOMETRIC 3/4 (FRONT-LEFT)",
        "description": "Opposite 3/4 isometric overview inspecting the left signet shoulder and front arch",
        "yaw_deg": 36.0,
        "pitch_deg": 28.0,
        "roll_deg": 0.0,
        "zoom": 1.0,
        "pan_x_mm": 0.0,
        "pan_y_mm": 0.0,
        "pan_z_mm": 0.0,
    },
    "top_maw": {
        "label": "TOP PLAN VIEW (MAW APERTURE)",
        "description": "Direct overhead plan view looking straight down into the radial baleen spines and stepped bezel",
        "yaw_deg": 0.0,
        "pitch_deg": 90.0,
        "roll_deg": 0.0,
        "zoom": 1.08,
        "pan_x_mm": 0.0,
        "pan_y_mm": 0.0,
        "pan_z_mm": 0.0,
    },
    "maw_closeup": {
        "label": "MAW SPINES MACRO CLOSE-UP",
        "description": "High-magnification oblique macro view into the Sandworm mouth spines and central vortex throat",
        "yaw_deg": -22.0,
        "pitch_deg": 56.0,
        "roll_deg": 0.0,
        "zoom": 1.75,
        "pan_x_mm": 0.0,
        "pan_y_mm": 6.2,
        "pan_z_mm": 0.0,
    },
    "shoulder_closeup": {
        "label": "SHOULDER & BEZEL MACRO CLOSE-UP",
        "description": "High-magnification close-up of the bezel-to-shoulder transition, arch rim, and diamond lattice struts",
        "yaw_deg": -36.0,
        "pitch_deg": 28.0,
        "roll_deg": 0.0,
        "zoom": 1.45,
        "pan_x_mm": 0.0,
        "pan_y_mm": 1.2,
        "pan_z_mm": 0.0,
    },
    "front_arch": {
        "label": "FRONT ARCH ELEVATION",
        "description": "Direct front elevation showing the inner bore, comfort-fit rim, and signet shoulder silhouette",
        "yaw_deg": 0.0,
        "pitch_deg": 6.0,
        "roll_deg": 0.0,
        "zoom": 1.05,
        "pan_x_mm": 0.0,
        "pan_y_mm": 0.0,
        "pan_z_mm": 0.0,
    },
    "back_arch": {
        "label": "BACK ARCH ELEVATION",
        "description": "Direct rear elevation of the ring arch and rear shoulder symmetry",
        "yaw_deg": 180.0,
        "pitch_deg": 6.0,
        "roll_deg": 0.0,
        "zoom": 1.05,
        "pan_x_mm": 0.0,
        "pan_y_mm": 0.0,
        "pan_z_mm": 0.0,
    },
    "right_shoulder": {
        "label": "RIGHT SHOULDER PROFILE (+X)",
        "description": "Direct side view of the right signet shoulder diamond lattice cage and top-to-bottom taper",
        "yaw_deg": -90.0,
        "pitch_deg": 8.0,
        "roll_deg": 0.0,
        "zoom": 1.08,
        "pan_x_mm": 0.0,
        "pan_y_mm": 0.0,
        "pan_z_mm": 0.0,
    },
    "left_shoulder": {
        "label": "LEFT SHOULDER PROFILE (-X)",
        "description": "Direct side view of the left signet shoulder diamond lattice cage and top-to-bottom taper",
        "yaw_deg": 90.0,
        "pitch_deg": 8.0,
        "roll_deg": 0.0,
        "zoom": 1.08,
        "pan_x_mm": 0.0,
        "pan_y_mm": 0.0,
        "pan_z_mm": 0.0,
    },
    "bottom_shank": {
        "label": "BOTTOM SHANK & PALM VIEW (-Y)",
        "description": "Underside view inspecting the lower shank lattice convergence and palm band thickness",
        "yaw_deg": -25.0,
        "pitch_deg": -68.0,
        "roll_deg": 0.0,
        "zoom": 1.12,
        "pan_x_mm": 0.0,
        "pan_y_mm": -3.0,
        "pan_z_mm": 0.0,
    },
    "section_aa": {
        "label": "SECTION A-A (DUAL-WALL CUT Z=0)",
        "description": "Full cross-section at Z=0 revealing the 1.2mm inner solid band, hollow gallery, and Maw funnel",
        "yaw_deg": 0.0,
        "pitch_deg": 8.0,
        "roll_deg": 0.0,
        "zoom": 1.05,
        "pan_x_mm": 0.0,
        "pan_y_mm": 0.0,
        "pan_z_mm": 0.0,
        "slice_z": 0.0,
    },
    "spines_section": {
        "label": "SPINES & FUNNEL SECTION MACRO",
        "description": "Zoomed Z=0 cross-section directly through the Maw funnel verifying 100% bottom-connected spines",
        "yaw_deg": 0.0,
        "pitch_deg": 18.0,
        "roll_deg": 0.0,
        "zoom": 1.88,
        "pan_x_mm": 0.0,
        "pan_y_mm": 8.8,
        "pan_z_mm": 0.0,
        "slice_z": 0.0,
    },
}


def render_mesh_zbuffer(
    mesh: trimesh.Trimesh,
    width: int = 520,
    height: int = 520,
    yaw_deg: float = -36.0,
    pitch_deg: float = 28.0,
    roll_deg: float = 0.0,
    slice_z: Optional[float] = None,
    slice_x: Optional[float] = None,
    slice_y: Optional[float] = None,
    pan_x_mm: float = 0.0,
    pan_y_mm: float = 0.0,
    pan_z_mm: float = 0.0,
    zoom: float = 1.0,
    shading_mode: str = "patina",
    fov_extent_mm: float = 31.0,
    base_rgb: Tuple[float, float, float] = (182.0, 192.0, 206.0),
) -> Image.Image:
    """
    Fast, pixel-accurate Barycentric Z-Buffer software rasterizer in pure NumPy.
    Supports full camera orbit (`yaw_deg`, `pitch_deg`, `roll_deg`), target panning (`pan_x/y/z_mm`),
    zoom magnification (`zoom`), arbitrary axis cross-section clipping (`slice_x`, `slice_y`, `slice_z`),
    and diagnostic shading modes (`patina`, `clay`, `normal`, `overhang`).
    """
    verts = np.asarray(mesh.vertices, dtype=np.float32).copy()
    faces = np.asarray(mesh.faces, dtype=np.int32).copy()

    if slice_x is not None:
        verts, faces = _clip_mesh_at_axis(verts, faces, 0, float(slice_x))
    if slice_y is not None:
        verts, faces = _clip_mesh_at_axis(verts, faces, 1, float(slice_y))
    if slice_z is not None:
        verts, faces = _clip_mesh_at_axis(verts, faces, 2, float(slice_z))

    if len(faces) == 0:
        return Image.new("RGB", (width, height), (14, 17, 24))

    v_normals = _compute_smooth_vertex_normals(verts, faces)
    v_patina = _compute_oxidized_patina_vertex_factors(verts, v_normals=v_normals)

    # Apply world-space camera target pan before rotation
    verts_panned = verts.copy()
    verts_panned[:, 0] -= float(pan_x_mm)
    verts_panned[:, 1] -= float(pan_y_mm)
    verts_panned[:, 2] -= float(pan_z_mm)

    # Build rotation matrix: Yaw (Y) -> Pitch (X) -> Roll (Z)
    yw, pt, rl = math.radians(yaw_deg), math.radians(pitch_deg), math.radians(roll_deg)
    cy, sy = math.cos(yw), math.sin(yw)
    cp, sp = math.cos(pt), math.sin(pt)
    cr, sr = math.cos(rl), math.sin(rl)

    Ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float32)
    Rx = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]], dtype=np.float32)
    Rz = np.array([[cr, -sr, 0.0], [sr, cr, 0.0], [0.0, 0.0, 1.0]], dtype=np.float32)
    R = Rz @ Rx @ Ry

    v_cam = verts_panned @ R.T
    vn_cam = v_normals @ R.T

    # Center vertically around ring visual centroid (y ~ +1.55 mm when unpanned)
    v_cam[:, 1] -= 1.55

    tris = v_cam[faces]  # (F, 3, 3)
    e1 = tris[:, 1] - tris[:, 0]
    e2 = tris[:, 2] - tris[:, 0]
    f_normals = np.cross(e1, e2)
    fn_len = np.linalg.norm(f_normals, axis=1, keepdims=True) + 1e-8
    f_normals = f_normals / fn_len

    # World-space face normals for overhang analysis
    tris_w = verts[faces]
    fn_w = np.cross(tris_w[:, 1] - tris_w[:, 0], tris_w[:, 2] - tris_w[:, 0])
    fn_w /= np.linalg.norm(fn_w, axis=1, keepdims=True) + 1e-8

    # Crease-aware Phong normal blending: only blend vertex normals within 35° (cos >= 0.82)
    # of the face normal so 90° window side walls never bleed sawtooth shading onto the outer dome!
    vn_tri_3 = vn_cam[faces]  # (F, 3, 3)
    dots = np.sum(vn_tri_3 * f_normals[:, None, :], axis=2, keepdims=True)
    vn_creased = np.where(dots >= 0.82, vn_tri_3, f_normals[:, None, :])
    vn_creased /= np.linalg.norm(vn_creased, axis=2, keepdims=True) + 1e-8
    vn_tri = vn_creased.mean(axis=1)
    vn_tri /= np.linalg.norm(vn_tri, axis=1, keepdims=True) + 1e-8
    n_blend = 0.15 * f_normals + 0.85 * vn_tri
    n_blend /= np.linalg.norm(n_blend, axis=1, keepdims=True) + 1e-8

    # Ensure two-sided lighting for cross-sections, but detect backfaces on sliced cuts
    is_backface = f_normals[:, 2] < 0.0
    n_oriented = np.where(is_backface[:, None], -n_blend, n_blend)
    vn_oriented_3 = np.where(is_backface[:, None, None], -vn_creased, vn_creased)

    # Studio 3-point lighting + Blinn-Phong metallic specular
    key_dir = np.array([-0.38, 0.58, 0.72], dtype=np.float32)
    key_dir /= np.linalg.norm(key_dir)
    fill_dir = np.array([0.62, -0.22, 0.75], dtype=np.float32)
    fill_dir /= np.linalg.norm(fill_dir)
    rim_dir = np.array([0.0, 0.85, -0.52], dtype=np.float32)
    rim_dir /= np.linalg.norm(rim_dir)
    view_dir = np.array([0.0, 0.0, 1.0], dtype=np.float32)

    half_vec = key_dir + view_dir
    half_vec /= np.linalg.norm(half_vec)

    diff_key = np.clip(np.sum(n_oriented * key_dir, axis=1), 0.0, 1.0)
    diff_fill = np.clip(np.sum(n_oriented * fill_dir, axis=1), 0.0, 1.0)
    diff_rim = np.clip(np.sum(n_oriented * rim_dir, axis=1), 0.0, 1.0)
    spec = np.clip(np.sum(n_oriented * half_vec, axis=1), 0.0, 1.0) ** 26.0
    fresnel = (1.0 - np.clip(np.abs(n_oriented[:, 2]), 0.0, 1.0)) ** 2.4

    # Per-corner lighting for smooth barycentric Gouraud/Phong interpolation (Iteration #2 Task 4)
    v_diff_key = np.clip(np.sum(vn_oriented_3 * key_dir, axis=2), 0.0, 1.0)
    v_diff_fill = np.clip(np.sum(vn_oriented_3 * fill_dir, axis=2), 0.0, 1.0)
    v_diff_rim = np.clip(np.sum(vn_oriented_3 * rim_dir, axis=2), 0.0, 1.0)
    v_spec = np.clip(np.sum(vn_oriented_3 * half_vec, axis=2), 0.0, 1.0) ** 26.0
    v_fresnel = (1.0 - np.clip(np.abs(vn_oriented_3[:, :, 2]), 0.0, 1.0)) ** 2.4

    mode = (shading_mode or "patina").strip().lower()
    tri_vert_colors = None
    if mode == "normal":
        # RGB surface normal diagnostic map (Step 54)
        r_col = np.clip((n_oriented[:, 0] * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
        g_col = np.clip((n_oriented[:, 1] * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
        b_col = np.clip((n_oriented[:, 2] * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    elif mode == "curvature":
        # Step 40: Local Surface Curvature Continuity ($H / K$) Diagnostic Shader
        curv_raw = np.linalg.norm(vn_tri_3 - f_normals[:, None, :], axis=2).mean(axis=1)
        curv_norm = np.clip(curv_raw / 0.38, 0.0, 1.0)
        base_lit = 0.32 + 0.56 * diff_key + 0.22 * diff_fill
        r_col = np.clip((38.0 + 210.0 * (curv_norm ** 0.85)) * base_lit + 18.0 * spec, 10, 255).astype(np.uint8)
        g_col = np.clip((165.0 + 55.0 * np.sin(np.pi * curv_norm) - 65.0 * (curv_norm ** 2)) * base_lit + 18.0 * spec, 10, 255).astype(np.uint8)
        b_col = np.clip((225.0 * (1.0 - 0.78 * curv_norm)) * base_lit + 18.0 * spec, 10, 255).astype(np.uint8)
    elif mode == "clay":
        # High-contrast warm sculptural clay with per-vertex barycentric Gouraud interpolation
        r_xz_v = np.hypot(tris_w[:, :, 0], tris_w[:, :, 2])
        in_deep_throat_v = (tris_w[:, :, 1] > 9.60) & (r_xz_v < 1.55) & (fn_w[:, 1:2] > -0.65)
        clay_throat_ao_v = np.where(in_deep_throat_v, np.clip((r_xz_v - 0.15) / 1.40, 0.24, 1.0) ** 0.7, 1.0)
        clay_shade_v = (0.22 + 0.66 * v_diff_key + 0.24 * v_diff_fill + 0.14 * v_diff_rim + 0.10 * v_fresnel) * clay_throat_ao_v
        clay_spec_v = 22.0 * (v_spec ** 0.7) * clay_throat_ao_v
        vr = np.clip(218.0 * clay_shade_v + clay_spec_v, 12.0, 255.0)
        vg = np.clip(208.0 * clay_shade_v + clay_spec_v, 12.0, 255.0)
        vb = np.clip(196.0 * clay_shade_v + clay_spec_v, 12.0, 255.0)
        tri_vert_colors = np.stack([vr, vg, vb], axis=-1).astype(np.float32)
        r_col = vr.mean(axis=1).astype(np.uint8)
        g_col = vg.mean(axis=1).astype(np.uint8)
        b_col = vb.mean(axis=1).astype(np.uint8)
    elif mode == "overhang":
        # 3D-Printing Overhang DFM Diagnostic Map (+Y build orientation):
        # Emerald green: upward/self-supporting; Amber: moderate 45-60° slope; Red: steep downward overhang
        ny_w = fn_w[:, 1]
        base_lit = 0.28 + 0.58 * diff_key + 0.22 * diff_fill
        overhang_Red = ny_w < -0.72
        overhang_Amber = (ny_w >= -0.72) & (ny_w < -0.45)
        cr = np.where(overhang_Red, 239.0, np.where(overhang_Amber, 245.0, 34.0))
        cg = np.where(overhang_Red, 68.0, np.where(overhang_Amber, 158.0, 197.0))
        cb = np.where(overhang_Red, 68.0, np.where(overhang_Amber, 11.0, 124.0))
        r_col = np.clip(cr * base_lit + 18.0 * spec, 8, 255).astype(np.uint8)
        g_col = np.clip(cg * base_lit + 18.0 * spec, 8, 255).astype(np.uint8)
        b_col = np.clip(cb * base_lit + 18.0 * spec, 8, 255).astype(np.uint8)
    else:
        # Default `patina`: Matte Oxidized Dark Silver with per-vertex barycentric Gouraud interpolation
        v_pat_3 = v_patina[faces]
        shade_v = (0.18 + 0.68 * v_diff_key + 0.26 * v_diff_fill + 0.18 * v_diff_rim + 0.16 * v_fresnel) * v_pat_3
        spec_boost_v = 58.0 * v_spec * (0.4 + 0.6 * v_pat_3)
        vr = np.clip(base_rgb[0] * shade_v + spec_boost_v, 8.0, 255.0)
        vg = np.clip(base_rgb[1] * shade_v + spec_boost_v, 10.0, 255.0)
        vb = np.clip(base_rgb[2] * shade_v + spec_boost_v, 14.0, 255.0)
        tri_vert_colors = np.stack([vr, vg, vb], axis=-1).astype(np.float32)
        r_col = vr.mean(axis=1).astype(np.uint8)
        g_col = vg.mean(axis=1).astype(np.uint8)
        b_col = vb.mean(axis=1).astype(np.uint8)

    if slice_z is not None or slice_x is not None or slice_y is not None:
        # Tint sliced interior cut-plane backfaces warm gold/bronze so cross-section wall thickness stands out!
        cut_mask = is_backface
        if slice_z is not None:
            cut_mask = cut_mask & (verts[faces][:, :, 2].max(axis=1) > slice_z - 1.2)
        r_col = np.where(cut_mask, np.clip(r_col * 1.15 + 35, 0, 255), r_col).astype(np.uint8)
        g_col = np.where(cut_mask, np.clip(g_col * 1.05 + 22, 0, 255), g_col).astype(np.uint8)
        b_col = np.where(cut_mask, np.clip(b_col * 0.85, 0, 255), b_col).astype(np.uint8)
        if tri_vert_colors is not None:
            tri_vert_colors[cut_mask, :, 0] = np.clip(tri_vert_colors[cut_mask, :, 0] * 1.15 + 35.0, 0.0, 255.0)
            tri_vert_colors[cut_mask, :, 1] = np.clip(tri_vert_colors[cut_mask, :, 1] * 1.05 + 22.0, 0.0, 255.0)
            tri_vert_colors[cut_mask, :, 2] = np.clip(tri_vert_colors[cut_mask, :, 2] * 0.85, 0.0, 255.0)

    tri_colors = np.stack([r_col, g_col, b_col], axis=-1)  # (F, 3)

    # Step 51: 1.5x Supersampled Z-Buffer Anti-Aliasing (SSAA) for razor-sharp diagonal spine & bezel edges
    out_w, out_h = int(width), int(height)
    ss_w, ss_h = int(round(out_w * 1.5)), int(round(out_h * 1.5))

    # Project to screen coordinates with zoom magnification
    eff_fov = max(2.5, float(fov_extent_mm) / max(0.15, float(zoom)))
    scale = min(ss_w, ss_h) / eff_fov
    cx, cy = ss_w * 0.5, ss_h * 0.5
    sx = cx + tris[:, :, 0] * scale
    sy_scr = cy - tris[:, :, 1] * scale
    sz = tris[:, :, 2]

    # Sort front-to-back or back-to-front, and rasterize into Z-buffer
    z_buf = np.full((ss_h, ss_w), -1e9, dtype=np.float32)
    img_buf = np.zeros((ss_h, ss_w, 3), dtype=np.uint8)
    # Dark studio gradient background
    yy_bg, xx_bg = np.ogrid[:ss_h, :ss_w]
    rad_bg = np.sqrt((xx_bg - cx) ** 2 + (yy_bg - cy) ** 2) / (min(cx, cy) * 1.2)
    bg_val = np.clip(24.0 - 12.0 * rad_bg, 10.0, 26.0).astype(np.uint8)
    img_buf[:, :, 0] = bg_val
    img_buf[:, :, 1] = bg_val + 3
    img_buf[:, :, 2] = bg_val + 8

    # Bounding boxes per triangle
    x_min = np.clip(np.floor(sx.min(axis=1)).astype(np.int32), 0, ss_w - 1)
    x_max = np.clip(np.ceil(sx.max(axis=1)).astype(np.int32), 0, ss_w - 1)
    y_min = np.clip(np.floor(sy_scr.min(axis=1)).astype(np.int32), 0, ss_h - 1)
    y_max = np.clip(np.ceil(sy_scr.max(axis=1)).astype(np.int32), 0, ss_h - 1)

    x0, y0, z0 = sx[:, 0], sy_scr[:, 0], sz[:, 0]
    x1, y1, z1 = sx[:, 1], sy_scr[:, 1], sz[:, 1]
    x2, y2, z2 = sx[:, 2], sy_scr[:, 2], sz[:, 2]

    denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    valid = np.abs(denom) > 1e-4
    valid_indices = np.nonzero(valid)[0]

    for idx in valid_indices:
        xmin_i, xmax_i = int(x_min[idx]), int(x_max[idx])
        ymin_i, ymax_i = int(y_min[idx]), int(y_max[idx])
        if xmin_i > xmax_i or ymin_i > ymax_i:
            continue

        inv_d = 1.0 / float(denom[idx])
        vx0, vy0, vz0 = float(x0[idx]), float(y0[idx]), float(z0[idx])
        vx1, vy1, vz1 = float(x1[idx]), float(y1[idx]), float(z1[idx])
        vx2, vy2, vz2 = float(x2[idx]), float(y2[idx]), float(z2[idx])

        px = np.arange(xmin_i, xmax_i + 1, dtype=np.float32)[None, :] + 0.5
        py = np.arange(ymin_i, ymax_i + 1, dtype=np.float32)[:, None] + 0.5

        w0 = ((vy1 - vy2) * (px - vx2) + (vx2 - vx1) * (py - vy2)) * inv_d
        w1 = ((vy2 - vy0) * (px - vx2) + (vx0 - vx2) * (py - vy2)) * inv_d
        w2 = 1.0 - w0 - w1

        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not np.any(inside):
            continue

        pz = w0 * vz0 + w1 * vz1 + w2 * vz2
        sub_z = z_buf[ymin_i : ymax_i + 1, xmin_i : xmax_i + 1]
        closer = inside & (pz > sub_z)
        if np.any(closer):
            sub_z[closer] = pz[closer]
            sub_img = img_buf[ymin_i : ymax_i + 1, xmin_i : xmax_i + 1]
            if tri_vert_colors is not None:
                vc = tri_vert_colors[idx]
                sub_img[closer] = (
                    w0[closer, None] * vc[0] + w1[closer, None] * vc[1] + w2[closer, None] * vc[2]
                ).astype(np.uint8)
            else:
                sub_img[closer] = tri_colors[idx]

    # Step 52: Multi-Radius Screen-Space Cavity & Ambient Occlusion (SSAO) in Z-Buffer
    if mode in ("patina", "clay"):
        fg_mask = z_buf > -1e8
        if np.any(fg_mask):
            from scipy import ndimage as _ndi
            z_median = float(np.median(z_buf[fg_mask]))
            z_clean = np.where(fg_mask, z_buf, z_median)
            z_blur_fine = _ndi.gaussian_filter(z_clean, sigma=3.0)
            z_blur_wide = _ndi.gaussian_filter(z_clean, sigma=9.0)
            cavity_depth = 0.55 * np.maximum(0.0, z_blur_fine - z_clean) + 0.45 * np.maximum(0.0, z_blur_wide - z_clean)
            ssao = np.where(fg_mask, np.clip(1.0 - 0.25 * np.tanh(cavity_depth / 0.72), 0.72, 1.0), 1.0)
            img_buf = np.clip(img_buf.astype(np.float32) * ssao[:, :, None], 0, 255).astype(np.uint8)

    return Image.fromarray(img_buf, mode="RGB").resize((out_w, out_h), Image.Resampling.LANCZOS)


def compute_blueprint_fidelity_metrics(mesh: trimesh.Trimesh, params: Dict[str, Any]) -> Dict[str, Any]:
    """Compute quantitative blueprint alignment and structural metrics for the Sandworm Ring."""
    ext = mesh.extents
    top_aspect_xz = float(ext[0] / max(ext[2], 1e-5))
    r_inner = float(params.get("inner_diameter_mm", 18.95)) * 0.5
    verts = np.asarray(mesh.vertices)
    top_mask = verts[:, 1] >= (float(np.max(verts[:, 1])) - 0.35)
    est_bezel_od = float(np.max(np.hypot(verts[top_mask, 0], verts[top_mask, 2])) * 2.0) if np.any(top_mask) else 20.5
    bezel_od = float(params.get("bezel_outer_diameter_mm", est_bezel_od))
    maw_top_coverage = float(bezel_od / max(ext[0], 1e-5))
    watertight = bool(params.get("is_watertight", mesh.is_watertight))

    # Step 28: Quantitative Blueprint Silhouette & Dimensional Alignment Scoring (vs IMG_4325.jpeg targets)
    aspect_err = abs(top_aspect_xz - 1.195) / 1.195
    bezel_err = abs(maw_top_coverage - 0.778) / 0.778
    aspect_score = round(max(0.0, 100.0 * (1.0 - aspect_err * 1.5)), 1)
    bezel_score = round(max(0.0, 100.0 * (1.0 - bezel_err * 1.5)), 1)
    overall_fidelity = round(0.5 * aspect_score + 0.5 * bezel_score, 1)

    return {
        "faces": int(len(mesh.faces)),
        "vertices": int(len(mesh.vertices)),
        "is_watertight": watertight,
        "extents_xyz_mm": [round(float(x), 2) for x in ext],
        "top_plan_aspect_ratio_x_over_z": round(top_aspect_xz, 3),
        "maw_bezel_to_width_ratio": round(maw_top_coverage, 3),
        "inner_bore_diameter_mm": round(r_inner * 2.0, 2),
        "bezel_outer_diameter_mm": round(bezel_od, 2),
        "aspect_ratio_score": aspect_score,
        "bezel_ratio_score": bezel_score,
        "overall_blueprint_fidelity_pct": overall_fidelity,
    }


def render_blueprint_comparison_sheet(
    mesh: trimesh.Trimesh,
    blueprint_path: Path,
    params: Dict[str, Any],
    output_path: Optional[Path] = None,
) -> Tuple[bytes, Dict[str, Any]]:
    """
    Render a 6-panel side-by-side visual inspection sheet comparing:
    - Top Row: Blueprint Isometric View | Blueprint Top View | Blueprint Section A-A
    - Bottom Row: 3D CAD Isometric View | 3D CAD Top View | 3D CAD Section A-A
    Returns `(png_bytes, fidelity_metrics)`.
    """
    bp_img = Image.open(blueprint_path).convert("RGB")
    bw, bh = bp_img.size

    # Crop the 3 technical views from IMG_4325.jpeg
    bp_iso = bp_img.crop((int(bw * 0.04), int(bh * 0.14), int(bw * 0.51), int(bh * 0.93)))
    bp_top = bp_img.crop((int(bw * 0.54), int(bh * 0.05), int(bw * 0.97), int(bh * 0.54)))
    bp_sec = bp_img.crop((int(bw * 0.52), int(bh * 0.54), int(bw * 0.97), int(bh * 0.95)))

    tile_w, tile_h = 460, 420

    def fit_crop(im: Image.Image) -> Image.Image:
        bg = Image.new("RGB", (tile_w, tile_h), (235, 226, 210))
        im_copy = im.copy()
        im_copy.thumbnail((tile_w - 12, tile_h - 12), Image.Resampling.LANCZOS)
        ox = (tile_w - im_copy.width) // 2
        oy = (tile_h - im_copy.height) // 2
        bg.paste(im_copy, (ox, oy))
        return bg

    crop_iso = fit_crop(bp_iso)
    crop_top = fit_crop(bp_top)
    crop_sec = fit_crop(bp_sec)

    max_ext = max(float(mesh.extents[0]), float(mesh.extents[1]), float(mesh.extents[2])) * 1.12

    # Render matching 3D Z-buffer views
    cad_iso = render_mesh_zbuffer(
        mesh, width=tile_w, height=tile_h, yaw_deg=-35.0, pitch_deg=30.0, fov_extent_mm=max_ext
    )
    cad_top = render_mesh_zbuffer(
        mesh, width=tile_w, height=tile_h, yaw_deg=0.0, pitch_deg=90.0, fov_extent_mm=max_ext * 0.92
    )
    cad_sec = render_mesh_zbuffer(
        mesh, width=tile_w, height=tile_h, yaw_deg=0.0, pitch_deg=6.0, slice_z=0.0, fov_extent_mm=max_ext * 0.96
    )

    metrics = compute_blueprint_fidelity_metrics(mesh, params)

    sheet_w = tile_w * 3 + 80
    sheet_h = tile_h * 2 + 165
    sheet = Image.new("RGB", (sheet_w, sheet_h), (11, 13, 18))
    draw = ImageDraw.Draw(sheet)

    try:
        f_head = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 19)
        f_title = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 15)
        f_meta = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 13)
    except Exception:
        f_head = ImageFont.load_default()
        f_title = f_head
        f_meta = f_head

    draw.text(
        (24, 14),
        "ANTIGRAVITY 3D RING STUDIO — BLUEPRINT vs. 3D CAD Z-BUFFER INSPECTION SHEET",
        fill=(240, 198, 116),
        font=f_head,
    )
    meta_str = (
        f"Mode: {params.get('generator_mode', 'sandworm_lattice')}  |  "
        f"US Size: {params.get('us_size', 9.0)} (ID {metrics['inner_bore_diameter_mm']} mm)  |  "
        f"Faces: {metrics['faces']:,}  |  Watertight: {metrics['is_watertight']}  |  "
        f"BBox: {metrics['extents_xyz_mm'][0]}×{metrics['extents_xyz_mm'][1]}×{metrics['extents_xyz_mm'][2]} mm  |  "
        f"Top Plan Aspect (X/Z): {metrics['top_plan_aspect_ratio_x_over_z']}"
    )
    draw.text((24, 40), meta_str, fill=(76, 212, 192), font=f_meta)

    cols = [
        (20, "1. ISOMETRIC VIEW (3/4 OVERVIEW)", crop_iso, cad_iso),
        (20 + tile_w + 20, "2. TOP VIEW (PLAN VIEW — MAW APERTURE)", crop_top, cad_top),
        (20 + (tile_w + 20) * 2, "3. SECTION A-A (DUAL-WALL & MAW THROAT)", crop_sec, cad_sec),
    ]

    for x0, col_title, top_im, bot_im in cols:
        y_top = 72
        draw.rounded_rectangle(
            [x0 - 3, y_top - 3, x0 + tile_w + 3, y_top + tile_h + 28],
            radius=8,
            fill=(20, 24, 34),
            outline=(55, 65, 85),
            width=2,
        )
        draw.text((x0 + 8, y_top + 3), f"BLUEPRINT REF: {col_title}", fill=(212, 168, 83), font=f_title)
        sheet.paste(top_im, (x0, y_top + 25))

        y_bot = y_top + tile_h + 44
        draw.rounded_rectangle(
            [x0 - 3, y_bot - 3, x0 + tile_w + 3, y_bot + tile_h + 28],
            radius=8,
            fill=(16, 20, 28),
            outline=(76, 212, 192),
            width=2,
        )
        draw.text((x0 + 8, y_bot + 3), f"LIVE 3D CAD: {col_title}", fill=(76, 212, 192), font=f_title)
        sheet.paste(bot_im, (x0, y_bot + 25))

    buf = io.BytesIO()
    sheet.save(buf, format="PNG")
    png_bytes = buf.getvalue()

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(png_bytes)

    return png_bytes, metrics


def render_camera_view_with_hud(
    mesh: trimesh.Trimesh,
    params: Dict[str, Any],
    preset: Optional[str] = None,
    yaw_deg: Optional[float] = None,
    pitch_deg: Optional[float] = None,
    roll_deg: Optional[float] = None,
    zoom: Optional[float] = None,
    pan_x_mm: Optional[float] = None,
    pan_y_mm: Optional[float] = None,
    pan_z_mm: Optional[float] = None,
    slice_x: Optional[float] = None,
    slice_y: Optional[float] = None,
    slice_z: Optional[float] = None,
    shading_mode: str = "patina",
    width: int = 760,
    height: int = 760,
    output_path: Optional[Path] = None,
) -> Tuple[bytes, Dict[str, Any]]:
    """
    Render a single high-resolution camera view (from a named preset or custom camera controls)
    with a studio HUD header showing camera angles, zoom, slice plane, shading mode, and mesh metrics.
    """
    cfg = dict(CAMERA_PRESETS.get((preset or "iso").strip().lower(), CAMERA_PRESETS["iso"]))
    eff_yaw = float(yaw_deg if yaw_deg is not None else cfg.get("yaw_deg", -36.0))
    eff_pitch = float(pitch_deg if pitch_deg is not None else cfg.get("pitch_deg", 28.0))
    eff_roll = float(roll_deg if roll_deg is not None else cfg.get("roll_deg", 0.0))
    eff_zoom = float(zoom if zoom is not None else cfg.get("zoom", 1.0))
    eff_pan_x = float(pan_x_mm if pan_x_mm is not None else cfg.get("pan_x_mm", 0.0))
    eff_pan_y = float(pan_y_mm if pan_y_mm is not None else cfg.get("pan_y_mm", 0.0))
    eff_pan_z = float(pan_z_mm if pan_z_mm is not None else cfg.get("pan_z_mm", 0.0))
    eff_slice_x = slice_x if slice_x is not None else cfg.get("slice_x")
    eff_slice_y = slice_y if slice_y is not None else cfg.get("slice_y")
    eff_slice_z = slice_z if slice_z is not None else cfg.get("slice_z")

    max_ext = max(float(mesh.extents[0]), float(mesh.extents[1]), float(mesh.extents[2])) * 1.12
    im = render_mesh_zbuffer(
        mesh=mesh,
        width=width,
        height=height - 58,
        yaw_deg=eff_yaw,
        pitch_deg=eff_pitch,
        roll_deg=eff_roll,
        slice_x=eff_slice_x,
        slice_y=eff_slice_y,
        slice_z=eff_slice_z,
        pan_x_mm=eff_pan_x,
        pan_y_mm=eff_pan_y,
        pan_z_mm=eff_pan_z,
        zoom=eff_zoom,
        shading_mode=shading_mode,
        fov_extent_mm=max_ext,
    )

    metrics = compute_blueprint_fidelity_metrics(mesh, params)
    canvas = Image.new("RGB", (width, height), (11, 13, 18))
    draw = ImageDraw.Draw(canvas)
    try:
        f_title = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 15)
        f_meta = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 12)
    except Exception:
        f_title = ImageFont.load_default()
        f_meta = f_title

    label = cfg.get("label", "CUSTOM CAMERA VIEW") if preset else "CUSTOM CAMERA VIEW"
    draw.text(
        (14, 10),
        f"3D RING STUDIO CAMERA — {label}  [{shading_mode.upper()}]",
        fill=(240, 198, 116),
        font=f_title,
    )
    slice_tags = []
    if eff_slice_x is not None:
        slice_tags.append(f"X≤{eff_slice_x:.1f}")
    if eff_slice_y is not None:
        slice_tags.append(f"Y≤{eff_slice_y:.1f}")
    if eff_slice_z is not None:
        slice_tags.append(f"Z≤{eff_slice_z:.1f}")
    slice_info = f" | Slice: {','.join(slice_tags)}" if slice_tags else ""
    cam_str = (
        f"Yaw:{eff_yaw:+.0f}° Pitch:{eff_pitch:+.0f}° Roll:{eff_roll:+.0f}° | "
        f"Zoom:{eff_zoom:.2f}x | Pan:({eff_pan_x:+.1f},{eff_pan_y:+.1f},{eff_pan_z:+.1f})mm{slice_info} | "
        f"Watertight:{metrics['is_watertight']}"
    )
    draw.text((14, 32), cam_str, fill=(76, 212, 192), font=f_meta)
    canvas.paste(im, (0, 56))

    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    png_bytes = buf.getvalue()
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(png_bytes)

    return png_bytes, {
        "preset": preset or "custom",
        "camera": {
            "yaw_deg": eff_yaw,
            "pitch_deg": eff_pitch,
            "roll_deg": eff_roll,
            "zoom": eff_zoom,
            "pan_xyz_mm": [eff_pan_x, eff_pan_y, eff_pan_z],
            "slice_xyz": [eff_slice_x, eff_slice_y, eff_slice_z],
            "shading_mode": shading_mode,
        },
        "metrics": metrics,
    }


def render_multi_angle_sheet(
    mesh: trimesh.Trimesh,
    params: Dict[str, Any],
    presets: Optional[ list ] = None,
    shading_mode: str = "patina",
    tile_w: int = 440,
    tile_h: int = 420,
    cols_per_row: int = 3,
    output_path: Optional[Path] = None,
) -> Tuple[bytes, Dict[str, Any]]:
    """
    Render a multi-angle camera inspection contact sheet (e.g., 6-angle studio inspection or 360° turntable).
    Each panel includes its camera angle badge, zoom/slice details, and high-res Z-buffer render.
    """
    view_list = presets or [
        "iso",
        "top_maw",
        "shoulder_closeup",
        "right_shoulder",
        "spines_section",
        "bottom_shank",
    ]
    n_views = len(view_list)
    cols = max(1, min(cols_per_row, n_views))
    rows = int(math.ceil(n_views / float(cols)))

    max_ext = max(float(mesh.extents[0]), float(mesh.extents[1]), float(mesh.extents[2])) * 1.12
    metrics = compute_blueprint_fidelity_metrics(mesh, params)

    sheet_w = cols * (tile_w + 20) + 20
    sheet_h = rows * (tile_h + 42) + 84
    sheet = Image.new("RGB", (sheet_w, sheet_h), (11, 13, 18))
    draw = ImageDraw.Draw(sheet)

    try:
        f_head = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
        f_title = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 14)
        f_meta = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 12)
    except Exception:
        f_head = ImageFont.load_default()
        f_title = f_head
        f_meta = f_head

    draw.text(
        (20, 12),
        f"ANTIGRAVITY 3D RING STUDIO — MULTI-ANGLE CAMERA INSPECTION SHEET  [{shading_mode.upper()}]",
        fill=(240, 198, 116),
        font=f_head,
    )
    meta_str = (
        f"Mode: {params.get('generator_mode', 'sandworm_lattice')}  |  "
        f"US Size: {params.get('us_size', 9.0)} (ID {metrics['inner_bore_diameter_mm']} mm)  |  "
        f"Faces: {metrics['faces']:,}  |  Watertight: {metrics['is_watertight']}  |  "
        f"BBox: {metrics['extents_xyz_mm'][0]}×{metrics['extents_xyz_mm'][1]}×{metrics['extents_xyz_mm'][2]} mm"
    )
    draw.text((20, 38), meta_str, fill=(76, 212, 192), font=f_meta)

    rendered_views_meta = []
    for idx, item in enumerate(view_list):
        r_idx = idx // cols
        c_idx = idx % cols
        x0 = 20 + c_idx * (tile_w + 20)
        y0 = 70 + r_idx * (tile_h + 42)

        if isinstance(item, dict):
            cfg = item
            p_name = cfg.get("name", f"angle_{idx+1}")
        else:
            p_name = str(item).strip().lower()
            cfg = CAMERA_PRESETS.get(p_name, CAMERA_PRESETS["iso"])

        yw = float(cfg.get("yaw_deg", -36.0))
        pt = float(cfg.get("pitch_deg", 28.0))
        rl = float(cfg.get("roll_deg", 0.0))
        zm = float(cfg.get("zoom", 1.0))
        px = float(cfg.get("pan_x_mm", 0.0))
        py = float(cfg.get("pan_y_mm", 0.0))
        pz = float(cfg.get("pan_z_mm", 0.0))
        sx = cfg.get("slice_x")
        sy = cfg.get("slice_y")
        sz = cfg.get("slice_z")
        sh = str(cfg.get("shading_mode", shading_mode))

        tile_im = render_mesh_zbuffer(
            mesh=mesh,
            width=tile_w,
            height=tile_h,
            yaw_deg=yw,
            pitch_deg=pt,
            roll_deg=rl,
            slice_x=sx,
            slice_y=sy,
            slice_z=sz,
            pan_x_mm=px,
            pan_y_mm=py,
            pan_z_mm=pz,
            zoom=zm,
            shading_mode=sh,
            fov_extent_mm=max_ext,
        )

        draw.rounded_rectangle(
            [x0 - 3, y0 - 3, x0 + tile_w + 3, y0 + tile_h + 28],
            radius=8,
            fill=(16, 20, 28),
            outline=(76, 212, 192),
            width=2,
        )
        title_txt = f"{idx+1}. {cfg.get('label', p_name.upper())}  (Y:{yw:+.0f}° P:{pt:+.0f}° {zm:.2f}x)"
        draw.text((x0 + 8, y0 + 4), title_txt, fill=(76, 212, 192), font=f_title)
        sheet.paste(tile_im, (x0, y0 + 25))
        rendered_views_meta.append({
            "index": idx + 1,
            "preset": p_name,
            "label": cfg.get("label", p_name),
            "yaw_deg": yw,
            "pitch_deg": pt,
            "zoom": zm,
        })

    buf = io.BytesIO()
    sheet.save(buf, format="PNG")
    png_bytes = buf.getvalue()
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(png_bytes)

    return png_bytes, {
        "views": rendered_views_meta,
        "shading_mode": shading_mode,
        "metrics": metrics,
    }


def render_before_after_comparison_sheet(
    mesh_before: trimesh.Trimesh,
    mesh_after: trimesh.Trimesh,
    params: Dict[str, Any],
    presets: Optional[List[str]] = None,
    shading_mode: str = "patina",
    output_path: Optional[Path] = None,
) -> Tuple[bytes, Dict[str, Any]]:
    """
    Step 59 & Step 96: Render a side-by-side Before vs. After visual comparison diff sheet
    across key camera presets (`top_maw`, `maw_closeup`, `iso`, `section_aa`) to verify
    iterative CAD improvements.
    """
    cmp_presets = presets or ["top_maw", "maw_closeup", "iso", "section_aa"]
    tile_w, tile_h = 460, 420
    cols = len(cmp_presets)
    sheet_w = cols * (tile_w + 18) + 22
    sheet_h = 2 * (tile_h + 38) + 84
    sheet = Image.new("RGB", (sheet_w, sheet_h), (11, 14, 20))
    draw = ImageDraw.Draw(sheet)

    try:
        f_head = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 19)
        f_title = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 13)
    except Exception:
        f_head = ImageFont.load_default()
        f_title = ImageFont.load_default()

    draw.text(
        (20, 14),
        f"ANTIGRAVITY 3D RING STUDIO — BEFORE (TOP ROW) vs. AFTER (BOTTOM ROW) VISUAL DIFF  [{shading_mode.upper()}]",
        fill=(240, 198, 116),
        font=f_head,
    )
    m_before = compute_blueprint_fidelity_metrics(mesh_before, params)
    m_after = compute_blueprint_fidelity_metrics(mesh_after, params)
    draw.text(
        (20, 40),
        f"Before Faces: {m_before['faces']:,}  ->  After Faces: {m_after['faces']:,}  |  Watertight: {m_after['is_watertight']}  |  Fidelity: {m_after['overall_blueprint_fidelity_pct']}%",
        fill=(76, 212, 192),
        font=f_title,
    )

    for c_idx, p_name in enumerate(cmp_presets):
        cfg = CAMERA_PRESETS.get(p_name, CAMERA_PRESETS["iso"])
        x0 = 20 + c_idx * (tile_w + 18)
        for r_idx, (lbl_prefix, m_obj, border_col) in enumerate([
            ("BEFORE", mesh_before, (148, 163, 184)),
            ("AFTER", mesh_after, (76, 212, 192)),
        ]):
            y0 = 72 + r_idx * (tile_h + 38)
            im = render_mesh_zbuffer(
                mesh=m_obj,
                width=tile_w,
                height=tile_h,
                yaw_deg=float(cfg.get("yaw_deg", -36.0)),
                pitch_deg=float(cfg.get("pitch_deg", 28.0)),
                roll_deg=float(cfg.get("roll_deg", 0.0)),
                slice_z=cfg.get("slice_z"),
                pan_x_mm=float(cfg.get("pan_x_mm", 0.0)),
                pan_y_mm=float(cfg.get("pan_y_mm", 0.0)),
                pan_z_mm=float(cfg.get("pan_z_mm", 0.0)),
                zoom=float(cfg.get("zoom", 1.0)),
                shading_mode=shading_mode,
            )
            draw.rounded_rectangle([x0 - 2, y0 - 2, x0 + tile_w + 2, y0 + tile_h + 24], radius=6, fill=(16, 20, 28), outline=border_col, width=2)
            draw.text((x0 + 8, y0 + 4), f"[{lbl_prefix}] {cfg.get('label', p_name.upper())}", fill=border_col, font=f_title)
            sheet.paste(im, (x0, y0 + 22))

    buf = io.BytesIO()
    sheet.save(buf, format="PNG")
    png_bytes = buf.getvalue()
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(png_bytes)

    return png_bytes, {"before_metrics": m_before, "after_metrics": m_after, "presets": cmp_presets}
