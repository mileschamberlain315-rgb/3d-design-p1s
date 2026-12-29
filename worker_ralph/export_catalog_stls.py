#!/usr/bin/env python3
"""Reusable OpenSCAD -> STL compiler & trimesh watertightness/P1S envelope validator."""
import json
import subprocess
import sys
from pathlib import Path
import trimesh

REPO = Path(__file__).resolve().parents[1]

JOBS = {
    "001": {
        "scad": "worker_ralph/cad/001_dx8_transmitter_stand.scad",
        "out":  "outputs/001_dx8_stand",
        "parts": [
            ("coupon_varABC", "001_dx8_coupon_varABC.stl", "PLA Orange", "0.20mm Draft"),
            ("stand_body",    "001_dx8_stand_body.stl",    "PLA White",  "0.20mm Standard"),
            ("accent_rail",   "001_dx8_accent_rails.stl",  "PLA Orange", "0.16mm Optimal"),
        ],
    },
    "002": {
        "scad": "worker_ralph/cad/002_rc_crawler_garage_kit.scad",
        "out":  "outputs/002_rc_crawler_garage",
        "parts": [
            ("coupon_varABC",   "002_garage_coupon_varABC.stl",   "PLA Orange", "0.20mm Draft"),
            ("jack_stand_pack", "002_jack_stands_4x_flatpin.stl", "PLA Orange", "0.16mm Optimal"),
            ("recovery_boards", "002_recovery_boards_2x.stl",     "PLA Orange", "0.16mm Optimal"),
        ],
    },
    "003": {
        "scad": "worker_ralph/cad/003_techdeck_obstacle_pack.scad",
        "out":  "outputs/003_techdeck_obstacles",
        "parts": [
            ("coupon_varABC", "003_techdeck_coupon_varABC.stl", "PLA White",  "0.20mm Draft"),
            ("kicker_ramp",   "003_kicker_ramp.stl",            "PLA White",  "0.16mm Optimal"),
            ("manual_box",    "003_manual_box_coping.stl",      "PLA White",  "0.16mm Optimal"),
            ("dovetail_keys", "003_dovetail_keys_4x.stl",       "PLA Orange", "0.16mm Optimal"),
        ],
    },
    "005": {
        "scad": "worker_ralph/cad/005_static_heli_rack.scad",
        "out":  "outputs/005_static_heli_rack",
        "parts": [
            ("coupon_varABC",  "005_heli_coupon_varABC.stl",   "PLA Orange", "0.20mm Draft"),
            ("cradle_pair",    "005_heli_cradle_pair.stl",     "PLA White",  "0.20mm Strength"),
            ("checker_dock",   "005_lipo_checker_dock.stl",    "PLA Orange", "0.20mm Standard"),
        ],
    },
}

targets = sys.argv[1:] if len(sys.argv) > 1 else list(JOBS.keys())
for key in targets:
    job = JOBS[key]
    scad = REPO / job["scad"]
    out = REPO / job["out"]
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    print(f"\n=== Exporting Design #{key} ({scad.name}) ===")
    for part, fname, fil, prof in job["parts"]:
        stl = out / fname
        p = subprocess.run(["openscad", "-o", str(stl), "-D", f'part="{part}"', str(scad)], capture_output=True, text=True)
        if p.returncode != 0:
            print(f"  ERROR {part}: {p.stderr.strip()}")
            rows.append({"part": part, "error": p.stderr.strip()})
            continue
        m = trimesh.load_mesh(str(stl), force="mesh")
        bbox = [round(x, 2) for x in m.bounding_box.extents.tolist()]
        fits = all(x <= 256.0 for x in bbox)
        safe = all(x <= 240.0 for x in bbox)
        vol = round(float(abs(m.volume)) / 1000.0, 2) if m.is_watertight else 0.0
        g = round(vol * 1.24 * 0.55, 1)
        row = {
            "part": part, "file": fname, "filament": fil, "profile": prof,
            "watertight": bool(m.is_watertight), "triangles": int(len(m.faces)),
            "bbox_mm": bbox, "fits_p1s_256": bool(fits), "safe_240_margin": bool(safe),
            "volume_cm3": vol, "est_grams": g, "size_bytes": stl.stat().st_size,
        }
        rows.append(row)
        print(f"  OK {fname}: watertight={row['watertight']} bbox={bbox} safe240={safe} ~{g}g")
    (out / "metrics.json").write_text(json.dumps(rows, indent=2))
