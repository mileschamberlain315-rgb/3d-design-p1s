#!/usr/bin/env python3
"""Export all 7 full bipedal T-Rex v2.0 OpenSCAD plates to STL and validate watertightness + P1S 256mm fit."""
import json
import subprocess
from pathlib import Path
import trimesh

REPO = Path(__file__).resolve().parents[1]
SCAD = REPO / "worker_ralph" / "cad" / "trex_full_bipedal_v2.scad"
OUT = REPO / "outputs" / "trex_v2_full_plates"
OUT.mkdir(parents=True, exist_ok=True)

PARTS = [
    ("coupon_varABC", "trex_v2_00_coupon_varABC.stl", "PLA Orange", "0.20mm Draft"),
    ("skull_jaw",     "trex_v2_01_skull_jaw.stl",     "PLA White",  "0.16mm Optimal"),
    ("pelvis_torso",  "trex_v2_02_pelvis_torso.stl",  "PLA Orange", "0.20mm Strength"),
    ("neck_ribs",     "trex_v2_03_neck_ribs.stl",     "PLA Orange", "0.20mm Standard"),
    ("leg_pair",      "trex_v2_04_leg_pair.stl",      "PLA White",  "0.20mm Strength"),
    ("tail_pack",     "trex_v2_05_tail_pack.stl",     "PLA Orange", "0.20mm Standard"),
    ("forearms",      "trex_v2_06_forearms.stl",      "PLA White",  "0.16mm Optimal"),
]

metrics = []
for part, fname, fil, profile in PARTS:
    stl = OUT / fname
    print(f"Exporting {part} -> {fname}...")
    p = subprocess.run(["openscad", "-o", str(stl), "-D", f'part="{part}"', str(SCAD)], capture_output=True, text=True)
    if p.returncode != 0:
        print(f"  ERROR: {p.stderr}")
        metrics.append({"part": part, "error": p.stderr.strip()})
        continue
    m = trimesh.load_mesh(str(stl), force="mesh")
    bbox = [round(x, 2) for x in m.bounding_box.extents.tolist()]
    fits = all(x <= 256.0 for x in bbox)
    safe = all(x <= 240.0 for x in bbox)
    vol = round(float(abs(m.volume)) / 1000.0, 2) if m.is_watertight else 0.0
    g = round(vol * 1.24 * 0.55, 1)
    row = {
        "part": part, "file": fname, "filament": fil, "profile": profile,
        "watertight": bool(m.is_watertight), "triangles": int(len(m.faces)),
        "bbox_mm": bbox, "fits_p1s_256": bool(fits), "safe_240_margin": bool(safe),
        "volume_cm3": vol, "est_grams": g, "size_bytes": stl.stat().st_size,
    }
    metrics.append(row)
    print(f"  OK watertight={row['watertight']} bbox={bbox} safe240={safe} ~{g}g")

(OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
print(f"\nSaved {OUT / 'metrics.json'}")
