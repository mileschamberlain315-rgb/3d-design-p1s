#!/usr/bin/env python3
"""
export_trex_v12_1_3mf_plates.py — Bambu-Studio-Ready .3mf Plate Exporter for Walking T-Rex v12.1 (Real 2-Clawed Muscular Arms + Boosted Run Stability)

Converts all 15 verified printable STL plates + assembled STL in:
  outputs/trex_v12_1_real_arms/trex_v12_1_*.stl
into valid .3mf archives in:
  outputs/trex_v12_1_real_arms/3mf_plates/

Every exported .3mf is reloaded via `trimesh.load(..., force="mesh")` and verified for:
  1. Exact triangle count match vs source STL
  2. `is_watertight == True`
  3. Bambu Lab P1S safe envelope `<= 240.0 mm` on all axes (for all 15 printable plates)
  4. `0.0000 mm³` volume drift vs source STL
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import trimesh

REPO = Path(__file__).resolve().parents[2]
IN_DIR = REPO / "outputs" / "trex_v12_1_real_arms"
OUT_DIR = IN_DIR / "3mf_plates"
P1S_SAFE_ENVELOPE_MM = 240.0
VOLUME_DRIFT_TOL_MM3 = 1e-4

PLATE_PATTERN = re.compile(r"^trex_v12_1_\d{2}_.+\.stl$")


def export_and_verify_3mf(stl_path: Path, out_3mf: Path, check_p1s_envelope: bool) -> Dict[str, Any]:
    src = trimesh.load(str(stl_path), force="mesh")
    if not isinstance(src, trimesh.Trimesh):
        raise TypeError(f"Expected Trimesh for {stl_path.name}, got {type(src).__name__}")

    src_tris = int(len(src.faces))
    src_vol = float(src.volume)
    src.export(str(out_3mf), file_type="3mf")

    reloaded = trimesh.load(str(out_3mf), force="mesh")
    if not isinstance(reloaded, trimesh.Trimesh):
        raise TypeError(f"Reloaded {out_3mf.name} is not a Trimesh: {type(reloaded).__name__}")

    rel_tris = int(len(reloaded.faces))
    rel_vol = float(reloaded.volume)
    vol_drift = abs(rel_vol - src_vol)

    bbox = [round(float(v), 2) for v in reloaded.bounding_box.extents]
    max_dim = max(bbox)
    tris_match = rel_tris == src_tris
    watertight = bool(reloaded.is_watertight)
    fits_240 = (max_dim <= P1S_SAFE_ENVELOPE_MM) if check_p1s_envelope else True
    vol_match = vol_drift < VOLUME_DRIFT_TOL_MM3
    passed = tris_match and watertight and fits_240 and vol_match

    return {
        "file": out_3mf.name,
        "source_stl": stl_path.name,
        "is_plate": check_p1s_envelope,
        "source_tris": src_tris,
        "reloaded_tris": rel_tris,
        "tris_match": tris_match,
        "is_watertight": watertight,
        "source_volume_mm3": round(src_vol, 4),
        "reloaded_volume_mm3": round(rel_vol, 4),
        "volume_drift_mm3": round(vol_drift, 6),
        "volume_match": vol_match,
        "bbox_mm": bbox,
        "max_dim_mm": round(max_dim, 2),
        "fits_p1s_240mm": (max_dim <= P1S_SAFE_ENVELOPE_MM),
        "size_bytes": out_3mf.stat().st_size,
        "pass": passed,
    }


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    plate_stls = sorted(p for p in IN_DIR.glob("trex_v12_1_*.stl") if PLATE_PATTERN.match(p.name))
    assembled_stl = IN_DIR / "trex_v12_1_assembled.stl"

    if len(plate_stls) != 15:
        print(f"ERROR: Expected 15 printable plate STLs in {IN_DIR}, found {len(plate_stls)}", file=sys.stderr)
        sys.exit(1)
    if not assembled_stl.exists():
        print(f"ERROR: Missing assembled STL: {assembled_stl}", file=sys.stderr)
        sys.exit(1)

    results: List[Dict[str, Any]] = []
    print(f"Exporting 15 printable plates + assembled mesh to {OUT_DIR} ...")
    for stl_path in plate_stls:
        out_3mf = OUT_DIR / stl_path.with_suffix(".3mf").name
        row = export_and_verify_3mf(stl_path, out_3mf, check_p1s_envelope=True)
        results.append(row)

    asm_row = export_and_verify_3mf(
        assembled_stl,
        OUT_DIR / assembled_stl.with_suffix(".3mf").name,
        check_p1s_envelope=False,
    )
    results.append(asm_row)

    plate_rows = [r for r in results if r["is_plate"]]
    plates_pass = sum(1 for r in plate_rows if r["pass"])
    max_vol_drift = max(r["volume_drift_mm3"] for r in results)
    max_plate_dim = max(r["max_dim_mm"] for r in plate_rows)
    all_pass = (plates_pass == 15) and asm_row["pass"]

    manifest = {
        "version": "v12_1_real_arms",
        "output_dir": str(OUT_DIR),
        "plates_total": len(plate_rows),
        "plates_pass": plates_pass,
        "assembled_pass": asm_row["pass"],
        "max_plate_dim_mm": round(max_plate_dim, 2),
        "max_volume_drift_mm3": round(max_vol_drift, 6),
        "all_pass": all_pass,
        "files": results,
    }
    (OUT_DIR / "trex_v12_1_3mf_manifest.json").write_text(json.dumps(manifest, indent=2))

    for r in results:
        status = "PASS" if r["pass"] else "FAIL"
        env_str = f"<=240:{r['fits_p1s_240mm']}" if r["is_plate"] else "assembled"
        print(
            f"  [{status}] {r['file']:44s} | tris={r['reloaded_tris']:6d}/{r['source_tris']:6d} | "
            f"wt={str(r['is_watertight']):5s} | dV={r['volume_drift_mm3']:.4f} mm3 | "
            f"bbox={r['bbox_mm']} ({env_str}) | {r['size_bytes']/1024:.1f} KB"
        )

    print(
        f"\n=== 3MF EXPORT DONE in {time.time() - t0:.2f}s | "
        f"Plates: {plates_pass}/15 PASS (max={max_plate_dim:.2f} mm) | "
        f"Assembled: {'PASS' if asm_row['pass'] else 'FAIL'} | "
        f"Max dV: {max_vol_drift:.4f} mm3 ==="
    )
    if not all_pass:
        sys.exit(1)


if __name__ == "__main__":
    main()
