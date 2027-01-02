#!/usr/bin/env python3
"""
build_v10_apex_calibration_coupons.py — SPEC v010 Bambu Lab P1S Hardware Calibration Coupons (Wave 10B).

Builds and exports 3 watertight, zero-overhang Bambu Lab P1S tolerance coupons
per `rules/PRINTING_RULES.md` (The 3-Variation Test Print Rule):
  - `coupon_v10_varA_tight.{stl,3mf}`   (-0.05 mm bore/pocket offset, 1 ID pip)
  - `coupon_v10_varB_nominal.{stl,3mf}` ( 0.00 mm bore/pocket offset, 2 ID pips)
  - `coupon_v10_varC_loose.{stl,3mf}`   (+0.08 mm bore/pocket offset, 3 ID pips)

Each compact coupon (105.0 x 62.0 x 9.0 mm, <30 g PLA, <35 min Draft print on P1S 0.4 mm nozzle)
validates all 4 critical SPEC v010 hardware interfaces in a single print:
  1. 608-2RS bearing press-fit bore (Ø22.0 mm nom + offset, 7.0 mm deep, 0.5 mm top lead-in chamfer,
     Ø12.0 mm central shaft/push-out through-bore)
  2. 6802-2RS thin-section bearing press-fit bore (Ø24.0 mm nom + offset, 5.0 mm deep, 0.5 mm top
     lead-in chamfer, Ø16.0 mm central shaft/push-out through-bore)
  3. Feetech STS3250 / STS3215 rectangular mounting through-pocket (45.22 x 24.72 mm + 0.25 mm
     nominal clearance + offset) + 4x M2.5 mounting ear pilot through-holes (Ø2.50 mm + offset)
  4. CubeMars AK60-6 M3 mounting bolt pattern arc segment (PCD Ø68.0 mm, R = 34.0 mm):
     3x M3 clearance through-bores (Ø3.40 mm + offset) + 3x M3x6 mm brass heat-set insert
     boss through-bores (Ø4.20 mm + offset, 0.5 mm top self-centering chamfer)

Runs `product_studio/app/dfm_engine.py` (`audit_p1s_dfm` + `raycast_through_bore`) on all 3 coupons
to verify 100% watertight 1-shell geometry, 0.0% overhangs >45 deg, 13/13 OPEN bores, <=125 mm XY
footprint, and <30 g PLA mass.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import manifold3d as m3d
import numpy as np
import trimesh

_CAD_DIR = Path(__file__).resolve().parent
REPO_ROOT = _CAD_DIR.parents[1]
PROD_STUDIO_DIR = REPO_ROOT / "product_studio"
for _p in (str(_CAD_DIR), str(PROD_STUDIO_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app.dfm_engine import audit_p1s_dfm, raycast_through_bore

OUT_DIR = REPO_ROOT / "outputs" / "spec_v010_coupons"

# ---------------------------------------------------------------------------
# Coupon Parametric Constants (all dimensions in mm)
# ---------------------------------------------------------------------------
PLATE_W = 105.0          # X extent (strictly <= 125 mm)
PLATE_D = 62.0           # Y extent (strictly <= 125 mm)
PLATE_H = 9.0            # Z thickness (7.0 mm 608-2RS + 2.0 mm seat, M3x6 insert + 3.0 mm clearance)
CORNER_R = 4.5           # Outer XY corner radius
BR_CHAMFER = 14.0        # Sleek bottom-right arc-conforming corner trim
CIRC_SEG = 96            # Smooth circular bore tessellation

# Feature 1: 608-2RS bearing (8 x 22 x 7 mm)
B608_XY = (-35.5, 14.5)
B608_OD_NOM = 22.0
B608_DEPTH = 7.0
B608_CHAMFER = 0.5
B608_THROUGH_D = 12.0    # Shaft clearance / press-out bore (leaves 5.0 mm radial outer-race shelf)

# Feature 2: 6802-2RS thin-section bearing (15 x 24 x 5 mm)
B6802_XY = (-35.5, -14.0)
B6802_OD_NOM = 24.0
B6802_DEPTH = 5.0
B6802_CHAMFER = 0.5
B6802_THROUGH_D = 16.0   # Shaft clearance / press-out bore (leaves 4.0 mm radial outer-race shelf)

# Feature 3: Feetech STS3250 / STS3215 rectangular mounting pocket + 4x M2.5 ear pilot holes
STS_XY = (16.5, 12.5)
STS_BODY_L = 45.22
STS_BODY_W = 24.72
STS_BASE_CLEARANCE = 0.25  # Nominal total clearance (0.125 mm/side)
STS_CORNER_R = 0.4         # Matches 0.4 mm nozzle radius so servo corners never bind
STS_EAR_DX = 26.0          # 52.0 mm c-t-c (gives ~2.0 mm wall outside 45.47 mm pocket, inside 54.5 mm flange)
STS_EAR_DY = 5.0           # 10.0 mm dual-hole ear spacing
STS_M25_D_NOM = 2.50       # M2.5 mounting ear pilot bore

# Feature 4: CubeMars AK60-6 M3 mounting bolt pattern arc segment (PCD Ø68.0 mm, R = 34.0 mm)
AK60_CENTER_XY = (17.5, 16.0)
AK60_PCD_R = 34.0
AK60_M3_CLEAR_ANGLES_DEG = (-130.0, -114.0, -98.0)   # 3x M3 clearance bores (Ø3.4 mm + offset)
AK60_M3_INSERT_ANGLES_DEG = (-82.0, -66.0, -50.0)    # 3x M3x6 brass heat-set insert bosses (Ø4.2 mm + offset)
AK60_M3_CLEAR_D_NOM = 3.40
AK60_M3_INSERT_D_NOM = 4.20
AK60_M3_CLEAR_CHAMFER = 0.30
AK60_M3_INSERT_CHAMFER = 0.50

# Variant ID pips on top face (flat upward floors -> 0.0% overhang)
ID_PIP_POSITIONS = [(-19.5, 25.5), (-14.5, 25.5), (-9.5, 25.5)]
ID_PIP_D = 3.0
ID_PIP_DEPTH = 1.2

# 3-Variation Test Print Rule (`rules/PRINTING_RULES.md`)
COUPON_VARIANTS: List[Dict[str, Any]] = [
    {
        "key": "varA_tight",
        "filename": "coupon_v10_varA_tight",
        "offset_mm": -0.05,
        "pips": 1,
        "description": "Tight press-fit / baseline (-0.05 mm bore & pocket offset)",
    },
    {
        "key": "varB_nominal",
        "filename": "coupon_v10_varB_nominal",
        "offset_mm": 0.00,
        "pips": 2,
        "description": "Nominal recommended fit (0.00 mm bore & pocket offset)",
    },
    {
        "key": "varC_loose",
        "filename": "coupon_v10_varC_loose",
        "offset_mm": 0.08,
        "pips": 3,
        "description": "Loose slip / easy-press fit (+0.08 mm bore & pocket offset)",
    },
]


def _rounded_rect_polygon(w: float, h: float, r: float, segs_per_corner: int = 12) -> List[Tuple[float, float]]:
    """Counter-clockwise 2D polygon for a centered rounded rectangle."""
    r = min(r, 0.49 * min(w, h))
    hw = 0.5 * w - r
    hh = 0.5 * h - r
    corners = [
        (hw, hh, 0.0, 0.5 * math.pi),
        (-hw, hh, 0.5 * math.pi, math.pi),
        (-hw, -hh, math.pi, 1.5 * math.pi),
        (hw, -hh, 1.5 * math.pi, 2.0 * math.pi),
    ]
    pts: List[Tuple[float, float]] = []
    for cx, cy, a0, a1 in corners:
        for i in range(segs_per_corner + 1):
            a = a0 + (a1 - a0) * (i / segs_per_corner)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _manifold_to_trimesh(man: m3d.Manifold) -> trimesh.Trimesh:
    """Convert a manifold3d.Manifold to a validated, outward-wound trimesh.Trimesh."""
    m = man.to_mesh()
    verts = np.asarray(m.vert_properties[:, :3], dtype=np.float64)
    faces = np.asarray(m.tri_verts, dtype=np.int64)
    tm = trimesh.Trimesh(vertices=verts, faces=faces, process=True)
    if not tm.is_volume:
        trimesh.repair.fix_normals(tm)
    return tm


def _cyl_cut(x: float, y: float, z0: float, z1: float, d: float, segs: int = CIRC_SEG) -> m3d.Manifold:
    """Vertical cylindrical cutter from z0 to z1 at (x, y) with diameter d."""
    r = 0.5 * d
    return m3d.Manifold.cylinder(z1 - z0, r, r, segs).translate((x, y, z0))


def _top_chamfer_cut(x: float, y: float, d_bore: float, chamfer: float, z_top: float = PLATE_H, segs: int = CIRC_SEG) -> m3d.Manifold:
    """
    45-degree upward-facing top lead-in chamfer cone cutter.
    Extends slightly above z_top (+0.5 mm) for clean boolean subtraction.
    Because its slope flares outward toward +Z, the resulting face normal points UP (+0.707 Z),
    producing 0.0% overhangs.
    """
    r_bot = 0.5 * d_bore
    ext = 0.5
    z0 = z_top - chamfer
    h = chamfer + ext
    r_top = r_bot + h
    return m3d.Manifold.cylinder(h, r_bot, r_top, segs).translate((x, y, z0))


def build_coupon_variant(variant: Dict[str, Any]) -> Tuple[trimesh.Trimesh, List[Dict[str, Any]]]:
    """
    Build one watertight SPEC v010 calibration coupon and return `(mesh, bore_specs)`.
    `bore_specs` lists every bore/pocket center and nominal diameter for Möller–Trumbore raycasting.
    """
    off = float(variant["offset_mm"])
    n_pips = int(variant["pips"])

    # 1. Base rounded plate: Z in [0.0, PLATE_H], centered in XY, with arc-conforming bottom-right trim
    plate_poly = _rounded_rect_polygon(PLATE_W, PLATE_D, CORNER_R, segs_per_corner=12)
    plate = m3d.Manifold.extrude(m3d.CrossSection([plate_poly]), PLATE_H)

    cutters: List[m3d.Manifold] = []
    # Bottom-right diagonal trim conforming to the AK60-6 bolt arc (saves dead PLA mass, 0.0% overhang)
    hx_p, hy_p = 0.5 * PLATE_W, 0.5 * PLATE_D
    br_tri = [
        (hx_p - BR_CHAMFER, -hy_p - 1.0),
        (hx_p + 1.0, -hy_p - 1.0),
        (hx_p + 1.0, -hy_p + BR_CHAMFER),
    ]
    cutters.append(m3d.Manifold.extrude(m3d.CrossSection([br_tri]), PLATE_H + 2.0).translate((0.0, 0.0, -1.0)))
    bore_specs: List[Dict[str, Any]] = []

    # 2. Feature 1: 608-2RS bearing press-fit bore (7.0 mm deep + 0.5 mm top chamfer + Ø12 through-bore)
    d608 = B608_OD_NOM + off
    x608, y608 = B608_XY
    cutters.append(_cyl_cut(x608, y608, PLATE_H - B608_DEPTH, PLATE_H + 1.0, d608))
    cutters.append(_top_chamfer_cut(x608, y608, d608, B608_CHAMFER))
    cutters.append(_cyl_cut(x608, y608, -1.0, PLATE_H + 1.0, B608_THROUGH_D))
    bore_specs.append({
        "name": "608-2RS_bearing_bore",
        "xy": (x608, y608),
        "nominal_mm": round(d608, 3),
        "depth_mm": B608_DEPTH,
        "through_mm": B608_THROUGH_D,
    })

    # 3. Feature 2: 6802-2RS bearing press-fit bore (5.0 mm deep + 0.5 mm top chamfer + Ø16 through-bore)
    d6802 = B6802_OD_NOM + off
    x6802, y6802 = B6802_XY
    cutters.append(_cyl_cut(x6802, y6802, PLATE_H - B6802_DEPTH, PLATE_H + 1.0, d6802))
    cutters.append(_top_chamfer_cut(x6802, y6802, d6802, B6802_CHAMFER))
    cutters.append(_cyl_cut(x6802, y6802, -1.0, PLATE_H + 1.0, B6802_THROUGH_D))
    bore_specs.append({
        "name": "6802-2RS_bearing_bore",
        "xy": (x6802, y6802),
        "nominal_mm": round(d6802, 3),
        "depth_mm": B6802_DEPTH,
        "through_mm": B6802_THROUGH_D,
    })

    # 4. Feature 3: Feetech STS3250 / STS3215 rectangular mounting pocket + 4x M2.5 ear pilot holes
    sts_l = STS_BODY_L + STS_BASE_CLEARANCE + off
    sts_w = STS_BODY_W + STS_BASE_CLEARANCE + off
    xsts, ysts = STS_XY
    sts_poly = _rounded_rect_polygon(sts_l, sts_w, STS_CORNER_R, segs_per_corner=6)
    sts_cut = m3d.Manifold.extrude(m3d.CrossSection([sts_poly]), PLATE_H + 2.0).translate((xsts, ysts, -1.0))
    cutters.append(sts_cut)
    bore_specs.append({
        "name": "STS3250_servo_pocket",
        "xy": (xsts, ysts),
        "nominal_mm": f"{sts_l:.2f}x{sts_w:.2f}",
        "depth_mm": PLATE_H,
        "through_mm": PLATE_H,
    })

    d_m25 = STS_M25_D_NOM + off
    ear_idx = 1
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            ex = xsts + sx * STS_EAR_DX
            ey = ysts + sy * STS_EAR_DY
            cutters.append(_cyl_cut(ex, ey, -1.0, PLATE_H + 1.0, d_m25, segs=48))
            cutters.append(_top_chamfer_cut(ex, ey, d_m25, 0.25, segs=48))
            bore_specs.append({
                "name": f"STS3250_M2.5_ear_{ear_idx}",
                "xy": (round(ex, 3), round(ey, 3)),
                "nominal_mm": round(d_m25, 3),
                "depth_mm": PLATE_H,
                "through_mm": PLATE_H,
            })
            ear_idx += 1

    # 5. Feature 4: CubeMars AK60-6 M3 bolt pattern arc segment (3x M3 clearance + 3x M3x6 brass insert bosses)
    cx_ak, cy_ak = AK60_CENTER_XY
    d_m3_clear = AK60_M3_CLEAR_D_NOM + off
    for idx, deg in enumerate(AK60_M3_CLEAR_ANGLES_DEG, start=1):
        rad = math.radians(deg)
        hx = cx_ak + AK60_PCD_R * math.cos(rad)
        hy = cy_ak + AK60_PCD_R * math.sin(rad)
        cutters.append(_cyl_cut(hx, hy, -1.0, PLATE_H + 1.0, d_m3_clear, segs=48))
        cutters.append(_top_chamfer_cut(hx, hy, d_m3_clear, AK60_M3_CLEAR_CHAMFER, segs=48))
        bore_specs.append({
            "name": f"AK60_M3_clearance_{idx}",
            "xy": (round(hx, 3), round(hy, 3)),
            "nominal_mm": round(d_m3_clear, 3),
            "depth_mm": PLATE_H,
            "through_mm": PLATE_H,
        })

    d_m3_insert = AK60_M3_INSERT_D_NOM + off
    for idx, deg in enumerate(AK60_M3_INSERT_ANGLES_DEG, start=1):
        rad = math.radians(deg)
        hx = cx_ak + AK60_PCD_R * math.cos(rad)
        hy = cy_ak + AK60_PCD_R * math.sin(rad)
        cutters.append(_cyl_cut(hx, hy, -1.0, PLATE_H + 1.0, d_m3_insert, segs=48))
        cutters.append(_top_chamfer_cut(hx, hy, d_m3_insert, AK60_M3_INSERT_CHAMFER, segs=48))
        bore_specs.append({
            "name": f"AK60_M3_insert_{idx}",
            "xy": (round(hx, 3), round(hy, 3)),
            "nominal_mm": round(d_m3_insert, 3),
            "depth_mm": PLATE_H,
            "through_mm": PLATE_H,
        })

    # 6. Variant ID pips (recessed top dimples, upward-facing flat floor -> 0.0% overhang)
    for px, py in ID_PIP_POSITIONS[:n_pips]:
        cutters.append(_cyl_cut(px, py, PLATE_H - ID_PIP_DEPTH, PLATE_H + 0.5, ID_PIP_D, segs=32))

    # Boolean subtract all features in a single manifold pass
    cut_union = cutters[0]
    for c in cutters[1:]:
        cut_union = cut_union + c
    final_man = plate - cut_union
    mesh = _manifold_to_trimesh(final_man)

    # Guarantee exact Z_min == 0.000 mm
    z_min = float(mesh.bounds[0][2])
    if abs(z_min) > 1e-6:
        mesh.apply_translation([0.0, 0.0, -z_min])

    return mesh, bore_specs


def estimate_p1s_draft_minutes(printed_vol_cm3: float, height_mm: float) -> float:
    """
    Realistic Bambu Lab P1S 0.24 mm Draft (2-3 walls, 15% gyroid, 0.4 mm nozzle) print time in minutes.
    P1S CoreXY averages ~42-48 cm^3/hr effective volumetric throughput on flat coupons + ~6 min
    bed-leveling/heating overhead.
    """
    return round(6.0 + (printed_vol_cm3 / 44.0) * 60.0 + height_mm * 0.15, 1)


def build_and_verify_all() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Any] = {}

    for var in COUPON_VARIANTS:
        key = var["key"]
        fname = var["filename"]
        mesh, bore_specs = build_coupon_variant(var)

        stl_path = OUT_DIR / f"{fname}.stl"
        threemf_path = OUT_DIR / f"{fname}.3mf"
        mesh.export(str(stl_path))
        mesh.export(str(threemf_path))

        # Re-load exported STL to audit the exact file handed to Bambu Studio
        reloaded = trimesh.load(str(stl_path), force="mesh")
        dfm = audit_p1s_dfm(reloaded, material="pla", walls=3, infill_pct=15.0, expected_components=1)

        # Raycast every single bore/pocket along +Z from Z=-5.0 mm
        raycast_results: List[Dict[str, Any]] = []
        open_count = 0
        for b in bore_specs:
            bx, by = b["xy"]
            rc = raycast_through_bore(reloaded, origin=(bx, by, -5.0), direction=(0.0, 0.0, 1.0), max_dist=30.0)
            if rc["is_open_through_bore"]:
                open_count += 1
            raycast_results.append({**b, **rc})

        ext = dfm["bbox_mm"]
        mass_g = float(dfm["mass_and_time"]["printed_mass_g"])
        vol_cm3 = float(dfm["mass_and_time"]["printed_volume_cm3"])
        draft_min = estimate_p1s_draft_minutes(vol_cm3, ext[2])

        # Hard Wave 10B gate assertions
        assertions = {
            "watertight_1_shell": bool(dfm["is_watertight"] and dfm["components"] == 1 and dfm["sealed_negative_voids"] == 0),
            "zero_overhangs_gt_45": float(dfm["oh45_pct"]) == 0.0,
            "all_bores_raycast_open": open_count == len(bore_specs),
            "xy_le_125mm": max(ext[0], ext[1]) <= 125.0,
            "pla_mass_lt_30g": mass_g < 30.0,
            "pla_mass_lt_35g": mass_g < 35.0,
            "p1s_draft_lt_35min": draft_min < 35.0,
            "dfm_overall_pass": bool(dfm["overall_pass"]),
        }

        results[key] = {
            "variant": var,
            "stl_path": str(stl_path),
            "threemf_path": str(threemf_path),
            "bbox_mm": ext,
            "is_watertight": dfm["is_watertight"],
            "is_winding_consistent": dfm["is_winding_consistent"],
            "shells": dfm["components"],
            "sealed_negative_voids": dfm["sealed_negative_voids"],
            "oh45_pct": dfm["oh45_pct"],
            "oh60_pct": dfm["oh60_pct"],
            "bed_flat_mm2": dfm["bed_flat_mm2"],
            "printed_mass_g": mass_g,
            "printed_volume_cm3": vol_cm3,
            "est_p1s_draft_min": draft_min,
            "dfm_est_fine_hours": dfm["mass_and_time"]["est_print_hours_p1s"],
            "dfm_score_pct": dfm["dfm_score_pct"],
            "bores_open": f"{open_count}/{len(bore_specs)}",
            "raycast_details": raycast_results,
            "assertions": assertions,
            "all_gates_passed": all(assertions.values()),
        }

    report_path = OUT_DIR / "v10_coupons_dfm_report.json"
    report_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    # Print crisp verification table
    print("=" * 116)
    print("SPEC v010 BAMBU LAB P1S HARDWARE CALIBRATION COUPONS — DFM & RAYCAST VERIFICATION")
    print("=" * 116)
    hdr = f"{'Coupon':<16} {'Offset':>8} {'BBox (mm)':<22} {'WT/Shell':<10} {'OH>45':>7} {'Bores':>8} {'PLA g':>7} {'Draft':>8} {'DFM':>6} {'Gate'}"
    print(hdr)
    print("-" * 116)
    all_ok = True
    for key, r in results.items():
        b = r["bbox_mm"]
        bbox_str = f"{b[0]:.1f}x{b[1]:.1f}x{b[2]:.1f}"
        wt_str = f"{'YES' if r['is_watertight'] else 'NO'}/{r['shells']}"
        gate_str = "PASS" if r["all_gates_passed"] else "FAIL"
        all_ok = all_ok and r["all_gates_passed"]
        print(
            f"{key:<16} {r['variant']['offset_mm']:>+7.2f}  {bbox_str:<22} {wt_str:<10} "
            f"{r['oh45_pct']:>6.1f}% {r['bores_open']:>8} {r['printed_mass_g']:>6.2f}g "
            f"{r['est_p1s_draft_min']:>6.1f}m {r['dfm_score_pct']:>5.0f}% {gate_str}"
        )
    print("-" * 116)
    print(f"Report saved: {report_path}")
    if not all_ok:
        for key, r in results.items():
            failed = [k for k, v in r["assertions"].items() if not v]
            if failed:
                print(f"FAILED GATES for {key}: {failed}")
        sys.exit(1)

    return results


if __name__ == "__main__":
    build_and_verify_all()
