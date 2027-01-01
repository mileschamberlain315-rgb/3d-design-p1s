"""
Real 3D Rigid-Body Physics & Stability Engine (`app/physics_engine.py`).

Computes real engineering physics directly on any watertight 3D mesh (Z-up CAD frame, mm units):
  1. FDM Printed Mass Estimator (`estimate_printed_mass_grams`): shell-perimeter + gyroid infill model
     calibrated for Bambu Lab P1S (`0.4 mm` nozzle, PLA/PETG/ABS/ASA/TPU densities & spool pricing).
  2. Exact 3D Center of Mass (CoM) & Moments of Inertia (diagonal + full tensor) combining
     printed polymer mesh + optional embedded hardware masses (servos, LiPo battery, UBEC, screws).
  3. Ground Support Polygon via `scipy.spatial.ConvexHull` over vertices contacting the bed
     (`Z <= z_min + contact_tol_mm`), with automatic degenerate-hull fallback.
  4. Signed Horizontal Tipping Margin (`mm`) — positive inside support hull, negative outside — plus
     minimum tipping angle `atan2(margin, com_z)` and directional tipping margins (+X, -X, +Y, -Y).
  5. Servo Joint Torque Safety Factor (`rated_kg_cm / required_kg_cm`) for articulated/animatronic rigs.
  6. Three.js 3D Overlay Coordinates (CoM point, ground plumb-line projection, ordered hull loop).
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import trimesh
from scipy.spatial import ConvexHull

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from worker_ralph.cad.real_actuator_catalog import (
    GRAVITY_M_S2,
    REAL_ACTUATOR_CATALOG,
    compute_inverse_dynamics_joint,
    lookup_actuator,
)


FILAMENT_SPECS: Dict[str, Dict[str, Any]] = {
    "pla": {
        "name": "Bambu PLA Basic (Orange / White)",
        "density_g_cm3": 1.24,
        "cost_per_kg_usd": 19.99,
        "nozzle_c": 220,
        "bed_c": 55,
        "chamber": "Door / Top Glass OPEN (prevent heat creep)",
        "yield_mpa": 50.0,
        "color_hex": "#f97316",
    },
    "pla_white": {
        "name": "Bambu PLA Basic (Jade White)",
        "density_g_cm3": 1.24,
        "cost_per_kg_usd": 19.99,
        "nozzle_c": 220,
        "bed_c": 55,
        "chamber": "Door / Top Glass OPEN (prevent heat creep)",
        "yield_mpa": 50.0,
        "color_hex": "#f1f5f9",
    },
    "petg": {
        "name": "Bambu PETG HF (Tough / Outdoor)",
        "density_g_cm3": 1.27,
        "cost_per_kg_usd": 22.99,
        "nozzle_c": 245,
        "bed_c": 70,
        "chamber": "Door cracked or closed",
        "yield_mpa": 45.0,
        "color_hex": "#38bdf8",
    },
    "abs": {
        "name": "Bambu ABS (High-Temp / Car Interior)",
        "density_g_cm3": 1.05,
        "cost_per_kg_usd": 24.99,
        "nozzle_c": 265,
        "bed_c": 95,
        "chamber": "Door CLOSED, 15 min preheat",
        "yield_mpa": 40.0,
        "color_hex": "#94a3b8",
    },
    "asa": {
        "name": "Bambu ASA (UV / Ski & Outdoor)",
        "density_g_cm3": 1.07,
        "cost_per_kg_usd": 29.99,
        "nozzle_c": 265,
        "bed_c": 100,
        "chamber": "Door CLOSED, 15 min preheat",
        "yield_mpa": 42.0,
        "color_hex": "#cbd5e1",
    },
    "tpu": {
        "name": "Bambu TPU 95A HF (Flexible Tires / Pads)",
        "density_g_cm3": 1.21,
        "cost_per_kg_usd": 35.99,
        "nozzle_c": 230,
        "bed_c": 45,
        "chamber": "External spool (NOT AMS), Door OPEN",
        "yield_mpa": 26.0,
        "color_hex": "#334155",
    },
}


def estimate_printed_mass_grams(
    mesh_or_volume: Any,
    surface_area_mm2: Optional[float] = None,
    material: str = "pla",
    walls: int = 3,
    infill_pct: float = 15.0,
    nozzle_mm: float = 0.4,
) -> Dict[str, Any]:
    """
    Estimate realistic FDM printed mass by partitioning part volume into:
      - solid perimeter/top/bottom shell volume ≈ min(V, surface_area * shell_thickness * 0.82)
      - sparse interior infill volume = max(0, V - shell_vol) * (infill_pct / 100)
    Accepts either a `trimesh.Trimesh` as first arg OR `(volume_mm3, surface_area_mm2)`.
    """
    if isinstance(mesh_or_volume, trimesh.Trimesh):
        vol = abs(float(mesh_or_volume.volume))
        area = float(mesh_or_volume.area)
    else:
        vol = max(0.0, float(mesh_or_volume))
        area = max(0.0, float(surface_area_mm2 or 0.0))

    mat_key = (material or "pla").lower().strip()
    if mat_key == "pla_orange":
        mat_key = "pla"
    spec = FILAMENT_SPECS.get(mat_key, FILAMENT_SPECS["pla"])
    w_count = max(1, int(walls))
    infill_frac = max(0.0, min(1.0, float(infill_pct) / 100.0))

    # Effective shell thickness accounts for wall line width (~0.42 mm) and corner overlap (0.82)
    shell_t = w_count * (nozzle_mm * 1.05)
    shell_vol = min(vol, area * shell_t * 0.82)
    core_vol = max(0.0, vol - shell_vol)
    effective_vol_mm3 = shell_vol + core_vol * infill_frac
    effective_vol_cm3 = effective_vol_mm3 / 1000.0
    solid_vol_cm3 = vol / 1000.0

    density = float(spec["density_g_cm3"])
    printed_g = effective_vol_cm3 * density
    solid_g = solid_vol_cm3 * density
    cost_usd = (printed_g / 1000.0) * float(spec["cost_per_kg_usd"])
    eff_fill_ratio = (effective_vol_mm3 / vol) if vol > 1e-6 else 1.0

    return {
        "material_key": mat_key if mat_key in FILAMENT_SPECS else "pla",
        "material_name": spec["name"],
        "density_g_cm3": density,
        "printed_g": round(printed_g, 2),
        "printed_mass_g": round(printed_g, 2),
        "printed_volume_cm3": round(effective_vol_cm3, 2),
        "solid_volume_cm3": round(solid_vol_cm3, 2),
        "solid_g": round(solid_g, 2),
        "effective_fill_pct": round(eff_fill_ratio * 100.0, 1),
        "filament_cost_usd": round(cost_usd, 2),
        "filament_length_m": round(effective_vol_mm3 / (math.pi * (1.75 / 2.0) ** 2) / 1000.0, 2),
        "spec": spec,
    }


def _signed_distance_to_convex_polygon_2d(
    pt: Tuple[float, float],
    hull_pts: np.ndarray,
) -> Tuple[float, Dict[str, float]]:
    """
    Compute exact signed distance from 2D point `pt = (px, py)` to a CCW convex polygon `hull_pts` (N x 2).
    Positive = strictly inside hull (stable margin in mm); Negative = outside hull (will tip!).
    Also computes directional clearance to hull boundary along +X, -X, +Y, -Y.
    """
    px, py = float(pt[0]), float(pt[1])
    n = len(hull_pts)
    if n < 3:
        # Degenerate support (line or single point): zero or negative margin
        dists = np.linalg.norm(hull_pts - np.array([[px, py]]), axis=1)
        return -float(dists.min()) if len(dists) else -999.0, {
            "front_plus_x_mm": 0.0,
            "rear_minus_x_mm": 0.0,
            "left_plus_y_mm": 0.0,
            "right_minus_y_mm": 0.0,
        }

    # Ensure CCW ordering
    x = hull_pts[:, 0]
    y = hull_pts[:, 1]
    area2 = float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    pts = hull_pts if area2 >= 0 else hull_pts[::-1]

    # For CCW polygon, inward normal of edge A->B = (-dy, dx) / len
    signed_edge_dists = []
    min_abs_dist_to_seg = float("inf")
    inside = True
    p_vec = np.array([px, py], dtype=np.float64)

    for i in range(n):
        a = pts[i]
        b = pts[(i + 1) % n]
        ab = b - a
        ab_len = float(np.linalg.norm(ab))
        if ab_len < 1e-9:
            continue
        # Left-hand side signed distance (positive inside CCW polygon)
        ap = p_vec - a
        cross_z = float(ab[0] * ap[1] - ab[1] * ap[0])
        sd = cross_z / ab_len
        signed_edge_dists.append(sd)
        if sd < -1e-9:
            inside = False

        # Exact segment distance for outside points
        t = max(0.0, min(1.0, float(np.dot(ap, ab)) / (ab_len * ab_len)))
        proj = a + t * ab
        d_seg = float(np.linalg.norm(p_vec - proj))
        if d_seg < min_abs_dist_to_seg:
            min_abs_dist_to_seg = d_seg

    signed_margin = float(min(signed_edge_dists)) if inside else -min_abs_dist_to_seg

    # Ray-polygon distance along +X, -X, +Y, -Y from CoM (px, py)
    # When CoM is inside hull, t >= 0 is exact clearance to boundary in that direction.
    # When CoM is outside hull, clamp negative directional projections to the signed margin (no ray-blowup!).
    dir_margins: Dict[str, float] = {}
    for name, dx, dy in (
        ("front_plus_x_mm", 1.0, 0.0),
        ("rear_minus_x_mm", -1.0, 0.0),
        ("left_plus_y_mm", 0.0, 1.0),
        ("right_minus_y_mm", 0.0, -1.0),
    ):
        if not inside:
            # Projected signed slack to hull bounding box along (dx, dy)
            proj_hull = hull_pts[:, 0] * dx + hull_pts[:, 1] * dy
            proj_p = px * dx + py * dy
            dir_margins[name] = round(float(proj_hull.max() - proj_p), 2)
            continue
        best_t = float("inf")
        for i in range(n):
            a = pts[i]
            b = pts[(i + 1) % n]
            ab = b - a
            ab_len = float(np.linalg.norm(ab))
            if ab_len < 1e-9:
                continue
            nx, ny = ab[1] / ab_len, -ab[0] / ab_len
            denom = dx * nx + dy * ny
            if denom > 1e-9:
                num = (a[0] - px) * nx + (a[1] - py) * ny
                t_val = num / denom
                if t_val < best_t:
                    best_t = t_val
        dir_margins[name] = round(float(best_t if best_t < 1e6 else 0.0), 2)

    return signed_margin, dir_margins


def _infer_battery_max_continuous_a(hardware_masses: List[Dict[str, Any]]) -> Tuple[float, str]:
    """Infer continuous discharge limit (Amps) from hardware_masses battery entry if present."""
    for hw in hardware_masses:
        key_or_name = str(hw.get("actuator_key") or hw.get("name") or "")
        name = str(hw.get("name", ""))
        matched = lookup_actuator(key_or_name) or lookup_actuator(name)
        if matched and matched.get("actuator_type") == "battery" and matched.get("max_continuous_a"):
            return float(matched["max_continuous_a"]), str(matched["key"])
        # Parse generic LiPo labels like '2S 500mAh LiPo' or '3S 2200mAh 50C'
        low = name.lower()
        if "lipo" in low or "battery" in low or "mah" in low:
            m_cap = re.search(r"(\d+(?:\.\d+)?)\s*mah", low)
            m_c = re.search(r"(\d+(?:\.\d+)?)\s*c\b", low)
            cap_ah = float(m_cap.group(1)) / 1000.0 if m_cap else 1.5
            c_rate = float(m_c.group(1)) if m_c else 25.0
            return round(max(1.0, cap_ah * c_rate), 2), name
    # Default pack capability when no battery is explicitly listed in hardware_masses
    default_pack = REAL_ACTUATOR_CATALOG["LiPo_2S_1500mAh_35C"]
    return float(default_pack["max_continuous_a"]), "LiPo_2S_1500mAh_35C (default)"


def _audit_voltage_bus(
    hardware_masses: List[Dict[str, Any]],
    servo_specs: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[bool, float, List[float], List[str]]:
    """
    Verify electrical power-bus compatibility:
      1. Battery nominal voltage must be >= every actuator's `min_voltage_v` (no UVLO).
      2. If battery voltage exceeds an actuator's max safe rail (`1.25 * nominal_v`),
         a matching step-down regulator (`Buck_12V_10A`, `Dual_UBEC_10A`, etc.) must be present.
    """
    battery_voltage_v: Optional[float] = None
    regulated_rails_v: List[float] = []

    for hw in hardware_masses:
        key_or_name = str(hw.get("actuator_key") or hw.get("name") or "")
        name = str(hw.get("name", ""))
        low = name.lower()
        matched = lookup_actuator(key_or_name) or lookup_actuator(name)
        if matched:
            atype = matched.get("actuator_type")
            if atype == "battery" and matched.get("voltage_v") is not None:
                battery_voltage_v = float(matched["voltage_v"])
            elif atype in ("buck_regulator", "ubec") and matched.get("voltage_v") is not None:
                regulated_rails_v.append(float(matched["voltage_v"]))
            continue

        # Fallback parsing for generic/legacy hardware names
        if "lipo" in low or "battery" in low or "mah" in low:
            m_s = re.search(r"\b(\d+)\s*s\b", low)
            m_v = re.search(r"(\d+(?:\.\d+)?)\s*v\b", low)
            if m_s:
                battery_voltage_v = round(int(m_s.group(1)) * 3.7, 2)
            elif m_v:
                battery_voltage_v = float(m_v.group(1))
        if "buck" in low:
            m_v = re.search(r"(\d+(?:\.\d+)?)\s*v\b", low)
            regulated_rails_v.append(float(m_v.group(1)) if m_v else 12.0)
        elif "ubec" in low or "bec" in low:
            m_v = re.search(r"(\d+(?:\.\d+)?)\s*v\b", low)
            regulated_rails_v.append(float(m_v.group(1)) if m_v else 6.0)

    if battery_voltage_v is None:
        battery_voltage_v = float(REAL_ACTUATOR_CATALOG["LiPo_2S_1500mAh_35C"]["voltage_v"])

    # Collect unique actuators to audit from both servo_specs and hardware_masses
    actuators_to_check: List[Tuple[str, Dict[str, Any]]] = []
    seen_keys = set()
    for s in (servo_specs or []):
        label = str(s.get("servo") or s.get("joint") or "")
        matched = lookup_actuator(label) or lookup_actuator(str(s.get("joint", "")))
        if matched and matched.get("category") == "actuator":
            k = str(matched.get("key", label))
            if k not in seen_keys:
                seen_keys.add(k)
                actuators_to_check.append((k, matched))
    for hw in hardware_masses:
        key_or_name = str(hw.get("actuator_key") or hw.get("name") or "")
        matched = lookup_actuator(key_or_name) or lookup_actuator(str(hw.get("name", "")))
        if matched and matched.get("category") == "actuator":
            k = str(matched.get("key", key_or_name))
            if k not in seen_keys:
                seen_keys.add(k)
                actuators_to_check.append((k, matched))

    issues: List[str] = []
    for key, spec in actuators_to_check:
        nom_v = float(spec.get("voltage_v", 6.0))
        min_v = float(
            spec["min_voltage_v"]
            if spec.get("min_voltage_v") is not None
            else max(4.8, nom_v * 0.75)
        )
        max_v = nom_v * 1.25

        if battery_voltage_v < min_v - 1e-6:
            issues.append(
                f"UVLO: {key} requires >= {min_v:.1f}V (battery bus is {battery_voltage_v:.1f}V)"
            )
            continue

        if battery_voltage_v > max_v + 1e-6:
            has_reg = any((min_v - 1e-6) <= r <= (max_v + 1e-6) for r in regulated_rails_v)
            if not has_reg:
                issues.append(
                    f"OVERVOLT: {key} ({nom_v:.1f}V) on {battery_voltage_v:.1f}V battery lacks step-down rail"
                )

    unique_rails = sorted({round(r, 2) for r in regulated_rails_v})
    return (len(issues) == 0), round(float(battery_voltage_v), 2), unique_rails, issues


def analyze_mesh_physics(
    mesh: trimesh.Trimesh,
    material: str = "pla",
    walls: int = 3,
    infill_pct: float = 15.0,
    hardware_masses: Optional[List[Dict[str, Any]]] = None,
    servo_specs: Optional[List[Dict[str, Any]]] = None,
    contact_tol_mm: float = 1.2,
    gait_mode: str = "walk",
) -> Dict[str, Any]:
    """
    Run full rigid-body physics, Center of Mass, ConvexHull support stability,
    tipping angles, inertia tensor, and servo torque safety factor analysis on a Z-up mesh.
    """
    verts = np.asarray(mesh.vertices, dtype=np.float64)
    vol_mm3 = abs(float(mesh.volume))
    area_mm2 = float(mesh.area)
    z_min = float(verts[:, 2].min())
    z_max = float(verts[:, 2].max())

    mass_info = estimate_printed_mass_grams(
        mesh,
        material=material,
        walls=walls,
        infill_pct=infill_pct,
    )
    printed_mass_g = float(mass_info["printed_g"])

    # Mesh Center of Mass (fallback to vertex centroid if non-watertight / degenerate)
    try:
        mesh_com = np.asarray(mesh.center_mass, dtype=np.float64)
        if not np.all(np.isfinite(mesh_com)):
            raise ValueError("non-finite CoM")
    except Exception:
        mesh_com = verts.mean(axis=0)

    # Combine printed polymer CoM + discrete hardware masses (servos, LiPo, UBEC, screws)
    hw_list = list(hardware_masses or [])
    hw_total_g = 0.0
    weighted_sum = mesh_com * printed_mass_g
    hw_breakdown = []
    for hw in hw_list:
        m_g = max(0.0, float(hw.get("mass_g", 0.0)))
        pos = np.asarray(hw.get("pos_mm", [0.0, 0.0, z_min]), dtype=np.float64)
        hw_total_g += m_g
        weighted_sum = weighted_sum + pos * m_g
        entry: Dict[str, Any] = {
            "name": str(hw.get("name", "Hardware")),
            "mass_g": round(m_g, 2),
            "pos_mm": [round(float(x), 2) for x in pos],
        }
        if hw.get("role"):
            entry["role"] = str(hw["role"])
        if hw.get("servo_id"):
            entry["servo_id"] = str(hw["servo_id"])
        if hw.get("actuator_key"):
            entry["actuator_key"] = str(hw["actuator_key"])
        if hw.get("actuator_shape"):
            entry["actuator_shape"] = str(hw["actuator_shape"])
        if hw.get("axis_cad"):
            entry["axis_cad"] = str(hw["axis_cad"])
        if isinstance(hw.get("box_mm"), (list, tuple)) and len(hw["box_mm"]) >= 3:
            entry["box_mm"] = [round(float(x), 2) for x in hw["box_mm"][:3]]
        if isinstance(hw.get("spline_mm"), (list, tuple)) and len(hw["spline_mm"]) >= 3:
            entry["spline_mm"] = [round(float(x), 2) for x in hw["spline_mm"][:3]]
        if isinstance(hw.get("pushrod_servo_mm"), (list, tuple)) and len(hw["pushrod_servo_mm"]) >= 3:
            entry["pushrod_servo_mm"] = [round(float(x), 2) for x in hw["pushrod_servo_mm"][:3]]
        if isinstance(hw.get("pushrod_neck_mm"), (list, tuple)) and len(hw["pushrod_neck_mm"]) >= 3:
            entry["pushrod_neck_mm"] = [round(float(x), 2) for x in hw["pushrod_neck_mm"][:3]]
        hw_breakdown.append(entry)

    total_mass_g = max(1e-6, printed_mass_g + hw_total_g)
    total_com = weighted_sum / total_mass_g
    com_height_mm = max(0.1, float(total_com[2] - z_min))

    # Moments of inertia (g * cm^2) scaled to actual printed mass + parallel-axis shift for hardware
    try:
        I_raw = np.asarray(mesh.moment_inertia, dtype=np.float64)
        if vol_mm3 > 1e-6 and np.all(np.isfinite(I_raw)):
            # Preserve signs of off-diagonal products of inertia (flip only if mesh volume was inverted)
            vol_sign = -1.0 if float(mesh.volume) < 0 else 1.0
            scale_g_cm2 = (printed_mass_g / vol_mm3) / 100.0
            I_mesh = (I_raw * vol_sign) * scale_g_cm2
            d = (mesh_com - total_com) / 10.0  # cm
            I_total = I_mesh + printed_mass_g * (np.dot(d, d) * np.eye(3) - np.outer(d, d))
        else:
            I_total = np.zeros((3, 3), dtype=np.float64)
    except Exception:
        I_total = np.zeros((3, 3), dtype=np.float64)

    for hw in hw_list:
        m_g = max(0.0, float(hw.get("mass_g", 0.0)))
        if m_g <= 0:
            continue
        pos = np.asarray(hw.get("pos_mm", [0.0, 0.0, z_min]), dtype=np.float64)
        d = (pos - total_com) / 10.0  # cm
        I_total = I_total + m_g * (np.dot(d, d) * np.eye(3) - np.outer(d, d))

    # Ground Support Polygon (ConvexHull of vertices touching bed within contact_tol_mm)
    contact_mask = verts[:, 2] <= (z_min + float(contact_tol_mm))
    contact_xy = verts[contact_mask][:, :2]
    if len(contact_xy) < 3:
        # Fallback: take lowest 5% of vertices so thin curved bottoms still yield a polygon
        idx_low = np.argsort(verts[:, 2])[: max(3, min(200, len(verts) // 20))]
        contact_xy = verts[idx_low][:, :2]

    hull_pts = np.zeros((0, 2), dtype=np.float64)
    hull_area_mm2 = 0.0
    try:
        # Deduplicate rounded points to prevent Qhull coplanar degeneracy
        uniq_xy = np.unique(np.round(contact_xy, 3), axis=0)
        if len(uniq_xy) >= 3:
            hull = ConvexHull(uniq_xy)
            hull_pts = uniq_xy[hull.vertices]
            hull_area_mm2 = float(hull.volume)  # In 2D scipy ConvexHull, .volume is polygon area!
        else:
            hull_pts = uniq_xy
    except Exception:
        hull_pts = contact_xy[: min(len(contact_xy), 16)]

    signed_margin_mm, dir_margins = _signed_distance_to_convex_polygon_2d(
        (float(total_com[0]), float(total_com[1])),
        hull_pts,
    )
    is_stable = bool(signed_margin_mm > 0.0)
    tipping_angle_deg = math.degrees(math.atan2(signed_margin_mm, com_height_mm))

    # Servo joint torque safety factors (static + full inverse-dynamics audit via real_actuator_catalog)
    gait_key = (gait_mode or "walk").strip().lower()
    if gait_key not in ("static", "walk", "run", "sprint"):
        gait_key = "walk"

    servo_results = []
    min_servo_sf: Optional[float] = None
    min_dynamic_sf: Optional[float] = None
    total_peak_current_a = 0.0
    has_industrial_actuator = False
    all_speeds_ok = True

    for s in (servo_specs or []):
        servo_label = str(s.get("servo", "Servo"))
        joint_label = str(s.get("joint", "Joint"))
        matched_spec = lookup_actuator(servo_label) or lookup_actuator(joint_label)

        explicit_rated = s.get("rated_kg_cm")
        if explicit_rated is not None:
            rated = max(0.01, float(explicit_rated))
        elif matched_spec and matched_spec.get("stall_kg_cm") is not None:
            rated = max(0.01, float(matched_spec["stall_kg_cm"]))
        else:
            rated = 10.0

        load_g = max(0.0, float(s.get("load_mass_g", total_mass_g)))
        lever_mm = max(0.1, float(s.get("lever_arm_mm", 30.0)))
        req_kg_cm = (load_g / 1000.0) * (lever_mm / 10.0)
        sf = rated / max(1e-6, req_kg_cm)
        if min_servo_sf is None or sf < min_servo_sf:
            min_servo_sf = sf

        # Infer joint-appropriate gait mode if not specified (non-locomotion joints like jaw/eyelid use static GRF=1.0)
        j_low = joint_label.lower()
        default_joint_gait = "static" if any(k in j_low for k in ("jaw", "eyelid", "neck", "head", "tail", "arm")) else gait_key
        joint_gait = str(s.get("gait_mode", default_joint_gait))

        inv_dyn = compute_inverse_dynamics_joint(
            load_mass_g=load_g,
            lever_arm_mm=lever_mm,
            actuator=matched_spec if matched_spec is not None else servo_label,
            gait_mode=joint_gait,
            grf_mult=s.get("grf_mult"),
            limb_inertia_kg_m2=s.get("limb_inertia_kg_m2"),
            alpha_peak_rad_s2=s.get("alpha_peak_rad_s2"),
            req_speed_deg_s=s.get("req_speed_deg_s"),
            bearing_type=str(s.get("bearing_type", "608-2RS")),
            friction_coeff=s.get("friction_coeff"),
            stall_kg_cm_override=rated,
        )

        dyn_sf = float(inv_dyn["dynamic_safety_factor"])
        if min_dynamic_sf is None or dyn_sf < min_dynamic_sf:
            min_dynamic_sf = dyn_sf
        total_peak_current_a += float(inv_dyn["peak_current_a"])
        if not inv_dyn["speed_ok"]:
            all_speeds_ok = False
        if inv_dyn["actuator_type"] in ("qdd_planetary", "smart_bus_servo", "cnc_micro_servo", "linear_actuator"):
            has_industrial_actuator = True

        servo_results.append({
            "joint": joint_label,
            "servo": servo_label,
            "rated_kg_cm": round(rated, 2),
            "required_kg_cm": round(req_kg_cm, 2),
            "safety_factor": round(sf, 2),
            "passed": sf >= 2.0,
            "dynamic_req_kg_cm": inv_dyn["dynamic_req_kg_cm"],
            "dynamic_safety_factor": inv_dyn["dynamic_safety_factor"],
            "loaded_speed_deg_s": inv_dyn["loaded_speed_deg_s"],
            "req_speed_deg_s": inv_dyn["req_speed_deg_s"],
            "speed_ok": inv_dyn["speed_ok"],
            "peak_current_a": inv_dyn["peak_current_a"],
            "actuator_type": inv_dyn["actuator_type"],
            "actuator_shape": inv_dyn["actuator_shape"],
        })

    # Dynamic Locomotion & SLIP / ZMP / Power Budget Assessment
    # ZMP horizontal shift: delta_zmp = (z_com / g) * sqrt(a_x^2 + a_y^2)
    _zmp_accel_map = {
        "static": (0.0, 0.0),
        "walk": (0.45, 0.30),
        "run": (1.40, 0.60),
        "sprint": (2.40, 0.80),
    }
    ax_m_s2, ay_m_s2 = _zmp_accel_map[gait_key]
    a_horiz_m_s2 = math.hypot(ax_m_s2, ay_m_s2)
    zmp_shift_mm = com_height_mm * (a_horiz_m_s2 / GRAVITY_M_S2)
    zmp_margin_mm = round(float(signed_margin_mm - zmp_shift_mm), 2)

    walk_ax, walk_ay = _zmp_accel_map["walk"]
    walk_zmp_shift_mm = com_height_mm * (math.hypot(walk_ax, walk_ay) / GRAVITY_M_S2)
    walk_zmp_margin_mm = round(float(signed_margin_mm - walk_zmp_shift_mm), 2)
    is_ballistic = gait_key in ("run", "sprint")
    dynamic_stability_mode = "SLIP_BALLISTIC" if is_ballistic else "QUASI_STATIC_ZMP"
    zmp_apex_ok = True if is_ballistic else bool(zmp_margin_mm >= 8.0)

    # SLIP (Spring-Loaded Inverted Pendulum) leg stiffness & natural frequency
    # Dimensionless biological leg stiffness k_tilde = k * L_0 / (m * g) ~= 12.0
    total_mass_kg = max(1e-6, total_mass_g / 1000.0)
    eff_leg_len_m = max(0.05, com_height_mm / 1000.0)
    slip_leg_stiffness_n_m = round(12.0 * total_mass_kg * GRAVITY_M_S2 / eff_leg_len_m, 2)
    slip_natural_freq_hz = round(
        (1.0 / (2.0 * math.pi)) * math.sqrt(slip_leg_stiffness_n_m / total_mass_kg),
        2,
    )

    # Add small logic/receiver quiescent draw (0.30 A) when actuators are present
    if servo_results:
        total_peak_current_a = round(total_peak_current_a + 0.30, 2)
    else:
        total_peak_current_a = 0.0

    battery_max_a, battery_source = _infer_battery_max_continuous_a(hw_list)
    battery_c_rate_ok = bool(total_peak_current_a <= battery_max_a)
    voltage_bus_ok, battery_voltage_v, regulated_rails_v, voltage_bus_issues = _audit_voltage_bus(
        hw_list, servo_specs=servo_specs
    )

    # Dynamic locomotion grade (enforces voltage bus, C-rate, torque SF, speed, and ZMP margin)
    # Note: In ballistic run/sprint (SLIP_BALLISTIC), single-foot/flight poses naturally have CoM
    # outside the static footprint, so static-polygon is_stable/ZMP is enforced in static/walk modes.
    if not servo_results:
        if (not is_ballistic and not is_stable) or not voltage_bus_ok:
            loco_grade = "UNDERPOWERED"
        elif zmp_apex_ok and (is_ballistic or zmp_margin_mm >= 10.0):
            loco_grade = "APEX_ROBOTICS"
        elif is_ballistic or zmp_margin_mm >= 3.0:
            loco_grade = "INDUSTRIAL"
        else:
            loco_grade = "HOBBY"
    else:
        eff_min_dyn_sf = min_dynamic_sf if min_dynamic_sf is not None else 0.0
        if (not is_ballistic and not is_stable) or eff_min_dyn_sf < 1.0 or not battery_c_rate_ok or not voltage_bus_ok:
            loco_grade = "UNDERPOWERED"
        elif (
            eff_min_dyn_sf >= 1.5
            and all_speeds_ok
            and zmp_apex_ok
            and (has_industrial_actuator or eff_min_dyn_sf >= 2.5)
        ):
            loco_grade = "APEX_ROBOTICS"
        elif eff_min_dyn_sf >= 1.5 and all_speeds_ok:
            loco_grade = "INDUSTRIAL"
        else:
            loco_grade = "HOBBY"

    dynamic_locomotion = {
        "gait_mode": gait_key,
        "dynamic_stability_mode": dynamic_stability_mode,
        "zmp_margin_mm": None if is_ballistic else zmp_margin_mm,
        "walk_zmp_margin_mm": walk_zmp_margin_mm,
        "zmp_shift_mm": round(float(zmp_shift_mm), 2),
        "slip_ballistic_ok": bool(
            is_ballistic
            and voltage_bus_ok
            and battery_c_rate_ok
            and all_speeds_ok
            and (min_dynamic_sf is None or min_dynamic_sf >= 1.5)
        ),
        "slip_leg_stiffness_n_m": slip_leg_stiffness_n_m,
        "slip_natural_freq_hz": slip_natural_freq_hz,
        "total_peak_current_a": total_peak_current_a,
        "battery_max_continuous_a": round(float(battery_max_a), 2),
        "battery_source": battery_source,
        "battery_c_rate_ok": battery_c_rate_ok,
        "battery_voltage_v": battery_voltage_v,
        "regulated_rails_v": regulated_rails_v,
        "voltage_bus_ok": voltage_bus_ok,
        "voltage_bus_issues": voltage_bus_issues,
        "grade": loco_grade,
    }

    # Physics verdict grade
    if is_ballistic and loco_grade in ("APEX_ROBOTICS", "INDUSTRIAL"):
        stability_grade = "SLIP BALLISTIC (DYNAMIC)"
    elif not is_stable:
        stability_grade = "UNSTABLE (WILL TIP)"
    elif tipping_angle_deg < 6.0 or signed_margin_mm < 4.0:
        stability_grade = "MARGINAL (NARROW STANCE)"
    elif tipping_angle_deg < 15.0:
        stability_grade = "STABLE (BALANCED)"
    else:
        stability_grade = "ROCK SOLID"

    return {
        "mass": {
            "printed_g": round(printed_mass_g, 2),
            "hardware_g": round(hw_total_g, 2),
            "total_g": round(total_mass_g, 2),
            "solid_equivalent_g": mass_info["solid_g"],
            "effective_fill_pct": mass_info["effective_fill_pct"],
            "filament_cost_usd": mass_info["filament_cost_usd"],
            "filament_length_m": mass_info["filament_length_m"],
            "material_key": mass_info["material_key"],
            "material_name": mass_info["material_name"],
            "hardware_breakdown": hw_breakdown,
        },
        "center_of_mass_mm": [round(float(x), 2) for x in total_com],
        "mesh_only_com_mm": [round(float(x), 2) for x in mesh_com],
        "com_height_above_bed_mm": round(com_height_mm, 2),
        "inertia_g_cm2": {
            "Ixx": round(float(I_total[0, 0]), 1),
            "Iyy": round(float(I_total[1, 1]), 1),
            "Izz": round(float(I_total[2, 2]), 1),
        },
        "stability": {
            "is_stable": is_stable,
            "grade": stability_grade,
            "tipping_margin_mm": round(float(signed_margin_mm), 2),
            "min_tipping_angle_deg": round(float(tipping_angle_deg), 1),
            "support_polygon_area_mm2": round(float(hull_area_mm2), 1),
            "support_vertex_count": int(len(hull_pts)),
            "directional_margins": dir_margins,
        },
        "servos": servo_results,
        "torque_checks": servo_results,
        "min_servo_safety_factor": round(min_servo_sf, 2) if min_servo_sf is not None else None,
        "dynamic_locomotion": dynamic_locomotion,
        "overlay_3d": {
            "bed_z_mm": round(z_min, 3),
            "com_xyz_mm": [round(float(x), 2) for x in total_com],
            "plumb_ground_xyz_mm": [round(float(total_com[0]), 2), round(float(total_com[1]), 2), round(z_min, 3)],
            "support_hull_xy_mm": [[round(float(p[0]), 2), round(float(p[1]), 2)] for p in hull_pts],
        },
    }
