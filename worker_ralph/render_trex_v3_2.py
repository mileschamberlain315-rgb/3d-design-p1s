#!/usr/bin/env python3
"""Multi-angle Z-buffer shaded renderer for T-Rex v3.2 STL inspection (incl. skull top-down flare check)."""
from pathlib import Path
import numpy as np
import trimesh
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[1]
OUT_DIR = REPO / "outputs" / "trex_v3_2_organic"
STL = OUT_DIR / "trex_v3_2_assembled_showcase.stl"
OUT_PNG = OUT_DIR / "trex_v3_2_multi_angle_sheet.png"

mesh = trimesh.load_mesh(str(STL), force="mesh")
v = mesh.vertices[mesh.faces]
big_mask = (np.linalg.norm(v[:, 1] - v[:, 0], axis=1) > 8.0) | (np.linalg.norm(v[:, 2] - v[:, 1], axis=1) > 8.0)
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
fl = np.linalg.norm(fnorm, axis=1, keepdims=True) + 1e-8
fnorm = fnorm / fl
fcent = (v0 + v1 + v2) / 3.0

def render_mesh(fcent_in, fnorm_in, scale_in, yaw_deg, pitch_deg, zoom=1.0, W=520, H=400, title=""):
    yaw = np.deg2rad(yaw_deg)
    pitch = np.deg2rad(pitch_deg)
    cz, sz = np.cos(yaw), np.sin(yaw)
    cx, sx = np.cos(pitch), np.sin(pitch)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], np.float32)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], np.float32)
    R = Rx @ Rz
    P = fcent_in @ R.T
    N = fnorm_in @ R.T
    px = (P[:, 0] / (scale_in * 0.56 / zoom)) * (W * 0.48) + W * 0.5
    py = (-P[:, 2] / (scale_in * 0.56 / zoom)) * (H * 0.62) + H * 0.52
    depth = -P[:, 1]
    order = np.argsort(depth)
    px = px[order].astype(np.int32)
    py = py[order].astype(np.int32)
    N = N[order]

    L1 = np.array([0.45, -0.78, 0.42], np.float32); L1 /= np.linalg.norm(L1)
    L2 = np.array([-0.65, -0.35, -0.25], np.float32); L2 /= np.linalg.norm(L2)
    diff = np.clip(np.abs(N @ L1), 0.0, 1.0)
    rim = np.clip(np.abs(N @ L2), 0.0, 1.0) * 0.32
    val = np.clip(0.18 + 0.68 * diff + rim, 0.0, 1.0)
    r = (val * 195 + 16).clip(0, 255).astype(np.uint8)
    g = (val * 185 + 17).clip(0, 255).astype(np.uint8)
    b = (val * 172 + 19).clip(0, 255).astype(np.uint8)

    img = np.full((H, W, 3), (18, 21, 28), dtype=np.uint8)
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

# Also load skull alone for top-down TR-01 width ratio check!
sk = trimesh.load_mesh(str(OUT_DIR / "trex_v3_2_skull_upper.stl"), force="mesh")
sv = np.asarray(sk.vertices, np.float32)
sf = np.asarray(sk.faces, np.int32)
sv = sv - (sv.min(axis=0) + sv.max(axis=0)) * 0.5
ss = np.linalg.norm(sv.max(axis=0) - sv.min(axis=0))
sv0, sv1, sv2 = sv[sf[:, 0]], sv[sf[:, 1]], sv[sf[:, 2]]
sfn = np.cross(sv1 - sv0, sv2 - sv0)
sfn /= np.linalg.norm(sfn, axis=1, keepdims=True) + 1e-8
sfc = (sv0 + sv1 + sv2) / 3.0

views = [
    render_mesh(fcent, fnorm, scale_max, 0, 4, 1.15, title="v3.2 SIDE PROFILE (S-CURVE + CASSETTE)"),
    render_mesh(fcent, fnorm, scale_max, 38, 18, 1.18, title="v3.2 3/4 HERO ISO"),
    render_mesh(fcent, fnorm, scale_max, -90, 8, 1.25, title="v3.2 FRONT ROAR (62.4% WIDE SKULL)"),
    render_mesh(sfc, sfn, ss, 0, 90, 1.15, title="v3.2 SKULL TOP-DOWN (TR-01: 87.7/140.5 = 62.4%)"),
]
sheet = Image.new("RGB", (1040, 800), (13, 15, 19))
sheet.paste(views[0], (0, 0))
sheet.paste(views[1], (520, 0))
sheet.paste(views[2], (0, 400))
sheet.paste(views[3], (520, 400))
sheet.save(str(OUT_PNG))
print(f"Saved multi-angle render -> {OUT_PNG}")
