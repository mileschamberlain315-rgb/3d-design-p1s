"""
Bambu Lab P1S Printability & DFM Audit Engine (`app/dfm_engine.py`).

Enforces our hardened SPEC v002 `[GATE:CAD_DFM_ASSERT]` rules directly inside the 3D Product Studio:
1. Watertightness & winding consistency (`0` open/non-manifold edges)
2. Connected component audit (detects floating shells AND sealed negative-volume internal voids!)
3. Bambu Lab P1S build volume (`256 x 256 x 256 mm` hard limit, `240 x 240 x 240 mm` safe brim/purge margin)
4. Per-component flat bed contact area (`Z <= min_z + 0.25 mm`, flags `<50 mm^2` tip-over risks)
5. Overhang audit (`>45 deg` and `>60 deg` surface area %, excluding flat bed contact face)
6. 6-Cardinal-Orientation Auto-Optimizer (evaluates +Z/-Z/+X/-X/+Y/-Y down to find the best print orientation!)
7. Pure-NumPy Möller–Trumbore raycast bore verifier (zero `rtree` dependency)
8. Realistic Bambu Lab P1S print-time & filament-cost estimator
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import trimesh

from app.physics_engine import estimate_printed_mass_grams


P1S_HARD_MM = 256.0
P1S_SAFE_MM = 240.0

CARDINAL_ROTATIONS: Dict[str, np.ndarray] = {
    "as_exported (+Z up)": np.eye(4),
    "flipped (-Z up)": trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]),
    "+X down": trimesh.transformations.rotation_matrix(-math.pi / 2, [0, 1, 0]),
    "-X down": trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]),
    "+Y down": trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]),
    "-Y down": trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]),
}


def raycast_through_bore(
    mesh: trimesh.Trimesh,
    origin: Tuple[float, float, float],
    direction: Tuple[float, float, float],
    max_dist: float = 200.0,
) -> Dict[str, Any]:
    """
    Pure-NumPy Möller–Trumbore ray-triangle intersector (no `rtree` required).
    Returns hit count along the ray — an open unobstructed through-bore along its center axis returns 0 hits!
    """
    ro = np.asarray(origin, dtype=np.float64)
    rd = np.asarray(direction, dtype=np.float64)
    rd /= np.linalg.norm(rd) + 1e-12

    tris = mesh.vertices[mesh.faces].astype(np.float64)
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    e1 = v1 - v0
    e2 = v2 - v0
    h = np.cross(rd[None, :], e2)
    a = np.einsum("ij,ij->i", e1, h)
    valid = np.abs(a) > 1e-9
    f = np.zeros_like(a)
    f[valid] = 1.0 / a[valid]
    s = ro[None, :] - v0
    u = f * np.einsum("ij,ij->i", s, h)
    q = np.cross(s, e1)
    v = f * np.einsum("ij,ij->i", rd[None, :], q)
    t = f * np.einsum("ij,ij->i", e2, q)

    hit_mask = valid & (u >= 0.0) & (u <= 1.0) & (v >= 0.0) & ((u + v) <= 1.0) & (t > 1e-4) & (t < max_dist)
    hits_t = np.sort(t[hit_mask])
    return {
        "hit_count": int(len(hits_t)),
        "is_open_through_bore": len(hits_t) == 0,
        "hit_distances_mm": [round(float(x), 2) for x in hits_t[:6]],
    }


def _eval_orientation_metrics(verts: np.ndarray, faces: np.ndarray, normals: np.ndarray, areas: np.ndarray) -> Dict[str, float]:
    z_min = float(verts[:, 2].min())
    fz = verts[faces][:, :, 2]
    bed_mask = (fz.max(axis=1) <= z_min + 0.25) & (normals[:, 2] < -0.95)
    bed_mm2 = float(areas[bed_mask].sum()) if bed_mask.any() else 0.0
    non_bed = ~bed_mask
    oh45_mask = non_bed & (normals[:, 2] < -0.7071)
    oh60_mask = non_bed & (normals[:, 2] < -0.8660)
    tot_area = max(1e-6, float(areas.sum()))
    oh45_pct = 100.0 * float(areas[oh45_mask].sum()) / tot_area
    oh60_pct = 100.0 * float(areas[oh60_mask].sum()) / tot_area
    height_mm = float(verts[:, 2].max() - z_min)
    return {
        "bed_flat_mm2": round(bed_mm2, 1),
        "oh45_pct": round(oh45_pct, 2),
        "oh60_pct": round(oh60_pct, 2),
        "height_mm": round(height_mm, 1),
    }


def find_best_print_orientation(mesh: trimesh.Trimesh) -> Dict[str, Any]:
    """Evaluate all 6 cardinal print orientations to minimize >45 deg overhangs & maximize flat bed contact."""
    verts0 = np.asarray(mesh.vertices, dtype=np.float64)
    faces = np.asarray(mesh.faces, dtype=np.int32)
    norms0 = np.asarray(mesh.face_normals, dtype=np.float64)
    areas = np.asarray(mesh.area_faces, dtype=np.float64)

    candidates = []
    # Exact signed axis permutations matching CARDINAL_ROTATIONS (avoids Apple Accelerate BLAS FPU warnings)
    swizzles = {
        "as_exported (+Z up)": (0, 1, 2, 1.0, 1.0, 1.0),
        "flipped (-Z up)": (0, 1, 2, 1.0, -1.0, -1.0),
        "+X down": (2, 1, 0, -1.0, 1.0, 1.0),
        "-X down": (2, 1, 0, 1.0, 1.0, -1.0),
        "+Y down": (0, 2, 1, 1.0, -1.0, 1.0),
        "-Y down": (0, 2, 1, 1.0, 1.0, -1.0),
    }
    for label, (ix, iy, iz, sx, sy, sz) in swizzles.items():
        v = np.empty_like(verts0)
        v[:, 0] = verts0[:, ix] * sx
        v[:, 1] = verts0[:, iy] * sy
        v[:, 2] = verts0[:, iz] * sz
        n = np.empty_like(norms0)
        n[:, 0] = norms0[:, ix] * sx
        n[:, 1] = norms0[:, iy] * sy
        n[:, 2] = norms0[:, iz] * sz
        m = _eval_orientation_metrics(v, faces, n, areas)
        # Composite printability score (higher = better: low overhangs + strong bed contact + compact Z height)
        bed_bonus = min(30.0, math.log10(max(1.0, m["bed_flat_mm2"])) * 9.0)
        score = 100.0 - m["oh45_pct"] * 2.2 - m["oh60_pct"] * 1.8 + bed_bonus - m["height_mm"] * 0.04
        candidates.append({"orientation": label, "score": round(score, 1), **m})

    candidates.sort(key=lambda c: c["score"], reverse=True)
    return {
        "recommended": candidates[0],
        "as_exported": next(c for c in candidates if c["orientation"].startswith("as_exported")),
        "all_6_orientations": candidates,
    }


def audit_p1s_dfm(
    mesh: trimesh.Trimesh,
    material: str = "pla",
    walls: int = 3,
    infill_pct: float = 15.0,
    expected_components: Optional[int] = None,
    is_assembled_showcase: bool = False,
) -> Dict[str, Any]:
    """
    Full Bambu Lab P1S (256^3 mm, stock 0.4 mm stainless nozzle) DFM & Printability Audit.
    """
    ext = [round(float(x), 2) for x in mesh.bounding_box.extents]
    max_dim = max(ext)
    fits_p1s_hard = max_dim <= P1S_HARD_MM
    fits_p1s_safe = max_dim <= P1S_SAFE_MM

    is_wt = bool(mesh.is_watertight)
    is_wc = bool(mesh.is_winding_consistent)

    # Component & sealed-void check
    comps = mesh.split(only_watertight=False)
    n_comps = len(comps)
    neg_voids = 0
    floating_comps = 0
    min_comp_bed_mm2 = float("inf")
    z_global_min = float(mesh.bounds[0][2])

    for c in comps:
        if c.is_watertight and float(c.volume) < -1e-3:
            neg_voids += 1
            continue  # internal void cavity — do not double-count as floating solid or bed area
        cz_min = float(c.bounds[0][2])
        if (cz_min - z_global_min) > 0.35:
            floating_comps += 1
        zv = c.vertices[c.faces][:, :, 2]
        bmask = (zv.max(axis=1) <= z_global_min + 0.25) & (c.face_normals[:, 2] < -0.95)
        b_area = float(c.area_faces[bmask].sum()) if bmask.any() else 0.0
        if b_area < min_comp_bed_mm2:
            min_comp_bed_mm2 = b_area

    if n_comps == 0 or min_comp_bed_mm2 == float("inf"):
        min_comp_bed_mm2 = 0.0

    # Overall bed contact & overhang stats
    orient_report = find_best_print_orientation(mesh)
    cur_o = orient_report["as_exported"]
    rec_o = orient_report["recommended"]

    # Mass & P1S print time estimate (Bambu Lab P1S CoreXY ~10-14 cm^3/hr effective @ 0.16-0.20 mm)
    mass_info = estimate_printed_mass_grams(mesh, material=material, walls=walls, infill_pct=infill_pct)
    est_hours = round(max(0.15, mass_info["printed_volume_cm3"] / 14.5 + cur_o["height_mm"] * 0.004), 2)
    est_cost_usd = float(mass_info["filament_cost_usd"])

    # Hard DFM checks list (matches exact 3d_ring_creator printability card schema!)
    checks: List[Dict[str, Any]] = [
        {
            "name": "Watertight 2-Manifold Mesh",
            "passed": is_wt and neg_voids == 0,
            "detail": f"watertight={is_wt}, winding={is_wc}, sealed_voids={neg_voids}",
        },
        {
            "name": "Bambu Lab P1S Envelope (<=240 mm Safe / 256 mm Max)",
            "passed": fits_p1s_safe if not is_assembled_showcase else True,
            "detail": f"{ext[0]:.1f} × {ext[1]:.1f} × {ext[2]:.1f} mm"
            + (" (Assembled Showcase — print individual <=240 mm plates!)" if is_assembled_showcase and not fits_p1s_hard else (" ✓ Safe Margin" if fits_p1s_safe else (" ⚠ Tight Margin" if fits_p1s_hard else " ✗ Exceeds 256 mm — Split Required!"))),
        },
        {
            "name": "Connected Shells & Zero Floating Parts",
            "passed": (floating_comps == 0) if not is_assembled_showcase else True,
            "detail": f"{n_comps} shell(s)" + (f" (expected {expected_components})" if expected_components else "") + (f", floating={floating_comps}" if not is_assembled_showcase else " (assembled multi-joint rig)"),
        },
        {
            "name": "Flat Bed Adhesion (>=50 mm²/part, >=100 mm² plate)",
            "passed": (cur_o["bed_flat_mm2"] >= 100.0 and min_comp_bed_mm2 >= 50.0) if not is_assembled_showcase else (cur_o["bed_flat_mm2"] >= 100.0),
            "detail": f"plate={cur_o['bed_flat_mm2']:.1f} mm², min_part={min_comp_bed_mm2:.1f} mm²",
        },
        {
            "name": "Overhangs & Support Requirement (>45° / >60°)",
            "passed": cur_o["oh45_pct"] <= 12.0,
            "detail": f">45°={cur_o['oh45_pct']:.1f}%, >60°={cur_o['oh60_pct']:.1f}% | Best orientation: {rec_o['orientation']} ({rec_o['oh45_pct']:.1f}% OH)",
        },
        {
            "name": "Stock 0.4 mm Nozzle & Material Safety",
            "passed": material.lower() in ("pla", "pla_orange", "pla_white", "petg", "abs", "asa", "tpu"),
            "detail": f"{material.upper()} ({mass_info['printed_mass_g']:.1f} g, ~{est_hours:.1f} h, ~USD {est_cost_usd:.2f})"
            + (" — Door cracked / top glass propped <35-40°C" if "pla" in material.lower() else " — Closed P1S chamber"),
        },
    ]

    pass_count = sum(1 for c in checks if c["passed"])
    score = round(100.0 * pass_count / len(checks), 1)

    return {
        "printer": "Bambu Lab P1S (256×256×256 mm, 0.4 mm Stainless)",
        "overall_pass": all(c["passed"] for c in checks),
        "dfm_score_pct": score,
        "bbox_mm": ext,
        "fits_p1s_hard_256": fits_p1s_hard,
        "fits_p1s_safe_240": fits_p1s_safe,
        "is_watertight": is_wt,
        "is_winding_consistent": is_wc,
        "components": n_comps,
        "sealed_negative_voids": neg_voids,
        "floating_components": floating_comps,
        "bed_flat_mm2": cur_o["bed_flat_mm2"],
        "min_component_bed_mm2": round(min_comp_bed_mm2, 1),
        "oh45_pct": cur_o["oh45_pct"],
        "oh60_pct": cur_o["oh60_pct"],
        "orientation_optimizer": orient_report,
        "mass_and_time": {
            **mass_info,
            "est_print_hours_p1s": est_hours,
            "est_filament_cost_usd": est_cost_usd,
        },
        "checks": checks,
    }
