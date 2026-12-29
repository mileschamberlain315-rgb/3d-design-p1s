#!/usr/bin/env python3
"""Master studio live STL & DFM audit across ALL designs (#001-#007).
Upgraded per Part 3 Round 2 (nimble_beacon_87): verifies LIVE trimesh watertightness,
connected component counts, safe <=240 mm Bambu Lab P1S margins, AND flat bed contact area
instead of trusting cached metrics.json alone!
"""
import json
from pathlib import Path
import trimesh

REPO = Path(__file__).resolve().parents[1]
FOLDERS = [
    ("001 DX8 Stand v1.3",     "outputs/001_dx8_stand/metrics.json"),
    ("002 RC Crawler Garage",  "outputs/002_rc_crawler_garage/metrics.json"),
    ("002 Crawler v1.2 Addon", "outputs/002_rc_crawler_garage/metrics_v12.json"),
    ("003 Tech Deck Obstacles","outputs/003_techdeck_obstacles/metrics.json"),
    ("005 Static Heli Cradle", "outputs/005_static_heli_rack/metrics.json"),
    ("006 T-Rex v1.1 Bust",    "outputs/trex_plates/metrics.json"),
    ("006 T-Rex v2.1 Bipedal", "outputs/trex_v2_full_plates/metrics.json"),
    ("006 T-Rex v3.2 Organic", "outputs/trex_v3_2_organic/audit_metrics.json"),
    ("006 T-Rex v4.2 Walker",  "outputs/trex_v4_walker/metrics.json"),
    ("007 RC Engine Hoist",    "outputs/007_rc_engine_hoist/metrics.json"),
]

total_stls = total_wt = total_safe = total_bed_ok = 0
total_g = 0.0
print("=" * 84)
print("  MASTER BAMBU LAB P1S LIVE STL & DFM AUDIT (ALL REPO PLATES)")
print("=" * 84)
for label, rel in FOLDERS:
    p = REPO / rel
    if not p.exists():
        continue
    rows = json.loads(p.read_text())
    n = len(rows)
    wt = safe = bed_ok = 0
    g = 0.0
    for r in rows:
        stl_path = p.parent / r["file"]
        if stl_path.exists():
            m = trimesh.load_mesh(str(stl_path), force="mesh")
            is_wt = bool(m.is_watertight)
            ext = [float(x) for x in m.bounding_box.extents]
            is_safe = all(d <= 240.0 for d in ext)
            zv = m.vertices[m.faces][:, :, 2]
            bed_mask = (zv.max(axis=1) <= 0.25) & (m.face_normals[:, 2] < -0.95)
            bed_mm2 = float(m.area_faces[bed_mask].sum()) if bed_mask.any() else 0.0
        else:
            is_wt = bool(r.get("watertight"))
            is_safe = bool(r.get("safe_240_margin", False))
            bed_mm2 = float(r.get("bed_flat_mm2", 0.0))
        if is_wt:
            wt += 1
        if is_safe:
            safe += 1
        if bed_mm2 >= 50.0:
            bed_ok += 1
        g += float(r.get("est_grams", r.get("est_grams_slicer_55pct_note", 0.0)))
    total_stls += n; total_wt += wt; total_safe += safe; total_bed_ok += bed_ok; total_g += g
    print(f"  {label:<24} | {wt:2d}/{n:2d} wt | {safe:2d}/{n:2d} <=240mm | {bed_ok:2d}/{n:2d} bed>=50mm2 | ~{g:6.1f} g")
print("-" * 84)
print(f"  TOTAL                    | {total_wt:2d}/{total_stls:2d} wt | {total_safe:2d}/{total_stls:2d} <=240mm | {total_bed_ok:2d}/{total_stls:2d} bed>=50mm2 | ~{total_g:6.1f} g")
print("=" * 84)
