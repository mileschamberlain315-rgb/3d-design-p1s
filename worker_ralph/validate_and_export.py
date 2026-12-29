#!/usr/bin/env python3
"""Compile parametric OpenSCAD T-Rex parts to STL, validate watertightness with trimesh,
check Bambu Lab P1S 256x256x256 mm build-volume envelope, and save metrics.json."""
import json
import subprocess
from pathlib import Path
import trimesh

REPO = Path(__file__).resolve().parents[1]
SCAD = REPO / "worker_ralph" / "cad" / "trex_animatronic_dx8.scad"
OUT_DIR = REPO / "outputs" / "trex_plates"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PARTS = [
    ("coupon_varABC",   "trex_01_coupon_varABC.stl",   "PLA Orange", 1.24, "0.20mm Draft"),
    ("neck_rib_pack",   "trex_02_neck_rib_pack.stl",   "PLA Orange", 1.24, "0.20mm Standard"),
    ("skull_collar",    "trex_03_skull_collar.stl",    "PLA White",  1.24, "0.16mm Optimal"),
    ("jaw_lower",       "trex_04_jaw_lower.stl",       "PLA White",  1.24, "0.16mm Optimal"),
    ("servo_tray_dx8",  "trex_05_servo_tray_dx8.stl",  "PLA Orange", 1.24, "0.20mm Strength"),
    ("pedestal_base",   "trex_06_pedestal_base.stl",   "PLA White",  1.24, "0.20mm Strength"),
    ("skull_upper",     "trex_07_skull_upper.stl",     "PLA White",  1.24, "0.16mm Optimal"),
]

results = []
for part_name, filename, filament, density_g_cm3, profile in PARTS:
    stl_path = OUT_DIR / filename
    cmd = ["openscad", "-o", str(stl_path), "-D", f'part="{part_name}"', str(SCAD)]
    print(f"Rendering {part_name} -> {filename}...")
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"ERROR rendering {part_name}: {proc.stderr}")
        results.append({"part": part_name, "error": proc.stderr.strip()})
        continue
    mesh = trimesh.load_mesh(str(stl_path), force="mesh")
    bbox = mesh.bounding_box.extents.tolist()
    fits_p1s = all(dim <= 256.0 for dim in bbox)
    vol_cm3 = float(abs(mesh.volume)) / 1000.0 if mesh.is_watertight else 0.0
    # Solid volume * ~0.55 effective print density factor (walls + 20-25% gyroid infill)
    est_grams = round(vol_cm3 * density_g_cm3 * 0.55, 1)
    est_minutes = round(max(18.0, est_grams * 2.1), 0)
    entry = {
        "part": part_name,
        "file": filename,
        "filament": filament,
        "profile": profile,
        "watertight": bool(mesh.is_watertight),
        "triangles": int(len(mesh.faces)),
        "bbox_mm": [round(x, 2) for x in bbox],
        "fits_p1s_256": bool(fits_p1s),
        "volume_cm3": round(vol_cm3, 2),
        "est_grams": est_grams,
        "est_minutes": int(est_minutes),
        "size_bytes": stl_path.stat().st_size,
    }
    results.append(entry)
    print(f"  OK watertight={entry['watertight']} bbox={entry['bbox_mm']}mm fits_p1s={fits_p1s} vol={vol_cm3:.1f}cm3 ~{est_grams}g")

metrics_path = OUT_DIR / "metrics.json"
metrics_path.write_text(json.dumps(results, indent=2))
print(f"\nSaved metrics -> {metrics_path}")
