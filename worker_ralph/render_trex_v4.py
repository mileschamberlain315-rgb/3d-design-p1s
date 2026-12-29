#!/usr/bin/env python3
"""Multi-angle Z-buffer shaded renderer for T-Rex v4.0 Full Walking Mechanical STL."""
from pathlib import Path
import numpy as np
import trimesh
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[1]
OUT_DIR = REPO / "outputs" / "trex_v4_walker"
STL = OUT_DIR / "trex_v4_assembled_walker.stl"
OUT_PNG = OUT_DIR / "trex_v4_multi_angle_sheet.png"

mesh = trimesh.load_mesh(str(STL), force="mesh")
# Subdivide large faces on boxes/plates so splat renderer has zero gaps
v = mesh.vertices[mesh.faces]
big_mask = (np.linalg.norm(v[:, 1] - v[:, 0], axis=1) > 4.5) | (np.linalg.norm(v[:, 2] - v[:, 1], axis=1) > 4.5) | (np.linalg.norm(v[:, 0] - v[:, 2], axis=1) > 4.5)
if big_mask.any():
    big_sub = mesh.submesh([big_mask], append=True)
    for _ in range(3):
        big_sub = big_sub.subdivide()
    small_sub = mesh.submesh([~big_mask], append=True)
    mesh = trimesh.util.concatenate([small_sub, big_sub])

verts = np.asarray(mesh.vertices, dtype=np.float32)
faces = np.asarray(mesh.faces, dtype=np.int32)
center = (verts.min(axis=0) + verts.max(axis=0)) * 0.5
verts = verts - center
scale_max = np.linalg.norm(verts.max(axis=0) - verts.min(axis=0))

v0, v1, v2 = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
fnorm = np.cross(v1 - v0, v2 - v0)
fnorm /= np.linalg.norm(fnorm, axis=1, keepdims=True) + 1e-8
fcent = (v0 + v1 + v2) / 3.0

def render_view(yaw_deg, pitch_deg, zoom=1.15, W=600, H=420, title=""):
    yaw = np.deg2rad(yaw_deg)
    pitch = np.deg2rad(pitch_deg)
    cz, sz = np.cos(yaw), np.sin(yaw)
    cx, sx = np.cos(pitch), np.sin(pitch)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], np.float32)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], np.float32)
    R = Rx @ Rz
    P = fcent @ R.T
    N = fnorm @ R.T
    px = (P[:, 0] / (scale_max * 0.52 / zoom)) * (W * 0.48) + W * 0.5
    py = (-P[:, 2] / (scale_max * 0.52 / zoom)) * (H * 0.65) + H * 0.52
    depth = -P[:, 1]
    order = np.argsort(depth)
    px = px[order].astype(np.int32)
    py = py[order].astype(np.int32)
    N = N[order]

    L1 = np.array([0.45, -0.78, 0.45], np.float32); L1 /= np.linalg.norm(L1)
    L2 = np.array([-0.65, -0.35, -0.25], np.float32); L2 /= np.linalg.norm(L2)
    diff = np.clip(np.abs(N @ L1), 0.0, 1.0)
    rim = np.clip(np.abs(N @ L2), 0.0, 1.0) * 0.35
    val = np.clip(0.14 + 0.72 * diff + rim, 0.0, 1.0)
    # Matte charcoal-obsidian mechanical finish with subtle warm studio highlights
    r = (val * 188 + 18).clip(0, 255).astype(np.uint8)
    g = (val * 184 + 19).clip(0, 255).astype(np.uint8)
    b = (val * 180 + 22).clip(0, 255).astype(np.uint8)

    img = np.full((H, W, 3), (16, 19, 25), dtype=np.uint8)
    mask = (px >= 1) & (px < W - 1) & (py >= 1) & (py < H - 1)
    px, py, r, g, b = px[mask], py[mask], r[mask], g[mask], b[mask]
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            img[py + oy, px + ox, 0] = r
            img[py + oy, px + ox, 1] = g
            img[py + oy, px + ox, 2] = b
    pil = Image.fromarray(img)
    d = ImageDraw.Draw(pil)
    d.text((12, 10), title, fill=(212, 168, 83))
    return pil

views = [
    render_view(0, 4, 1.25, title="v4.0 FULL SIDE PROFILE (FOOT->ANKLE->KNEE->HIP->RIBS->TAIL)"),
    render_view(34, 18, 1.25, title="v4.0 3/4 HERO ISO (574 mm NOSE-TO-TAIL, 12 PLATES)"),
    render_view(-90, 8, 1.55, title="v4.0 FRONT STANCE (WIDE 3-TOED FEET & 63% SKULL)"),
    render_view(145, 20, 1.25, title="v4.0 REAR 3/4 (10-SEG TAIL + 4-BAR LINKAGE)"),
]
sheet = Image.new("RGB", (1200, 840), (11, 13, 18))
sheet.paste(views[0], (0, 0))
sheet.paste(views[1], (600, 0))
sheet.paste(views[2], (0, 420))
sheet.paste(views[3], (600, 420))
sheet.save(str(OUT_PNG))
print(f"Saved -> {OUT_PNG}")
