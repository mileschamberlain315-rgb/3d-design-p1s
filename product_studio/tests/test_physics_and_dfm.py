"""
Unit test suite for app/physics_engine.py and app/dfm_engine.py.
Wave 1 Ralph Physics & DFM Audit.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest
import trimesh

# Ensure product_studio root is importable
STUDIO_ROOT = Path(__file__).resolve().parents[1]
if str(STUDIO_ROOT) not in sys.path:
    sys.path.insert(0, str(STUDIO_ROOT))

from app.physics_engine import analyze_mesh_physics, estimate_printed_mass_grams
from app.dfm_engine import audit_p1s_dfm, find_best_print_orientation, raycast_through_bore


def _make_box_on_z0(extents, center_xy=(0.0, 0.0)) -> trimesh.Trimesh:
    ext = [float(x) for x in extents]
    m = trimesh.creation.box(extents=ext)
    m.apply_translation([float(center_xy[0]), float(center_xy[1]), ext[2] * 0.5])
    return m


# ===========================================================================
# 1. app/physics_engine.py Tests
# ===========================================================================

def test_physics_centered_box_stability():
    """
    (a) Centered 40x30x20 mm box sitting on Z=0:
      - CoM == [0, 0, 10]
      - tipping_margin_mm == 15.0 (+-0.05)
      - min_tipping_angle_deg == 56.3 (+-0.2)
      - is_stable == True
    """
    box = _make_box_on_z0((40.0, 30.0, 20.0), center_xy=(0.0, 0.0))
    res = analyze_mesh_physics(box, material="pla", walls=3, infill_pct=15.0)

    com = res["center_of_mass_mm"]
    assert com[0] == pytest.approx(0.0, abs=0.05)
    assert com[1] == pytest.approx(0.0, abs=0.05)
    assert com[2] == pytest.approx(10.0, abs=0.05)

    stab = res["stability"]
    assert stab["is_stable"] is True
    assert stab["tipping_margin_mm"] == pytest.approx(15.0, abs=0.05)
    assert stab["min_tipping_angle_deg"] == pytest.approx(56.3, abs=0.2)
    assert stab["support_polygon_area_mm2"] == pytest.approx(1200.0, abs=1.0)
    assert stab["directional_margins"]["front_plus_x_mm"] == pytest.approx(20.0, abs=0.05)
    assert stab["directional_margins"]["rear_minus_x_mm"] == pytest.approx(20.0, abs=0.05)
    assert stab["directional_margins"]["left_plus_y_mm"] == pytest.approx(15.0, abs=0.05)
    assert stab["directional_margins"]["right_minus_y_mm"] == pytest.approx(15.0, abs=0.05)


def test_physics_cantilever_l_shape_unstable():
    """
    (b) Cantilever / off-center L-shape whose CoM overhangs past its base:
      - is_stable == False
      - tipping_margin_mm < 0
    """
    # Narrow base pillar on Z=0: X in [0, 10], Y in [-10, 10], Z in [0, 30]
    pillar = trimesh.creation.box(extents=[10.0, 20.0, 30.0])
    pillar.apply_translation([5.0, 0.0, 15.0])

    # Long heavy cantilever top arm overhanging in +X: X in [0, 70], Y in [-10, 10], Z in [25, 45]
    arm = trimesh.creation.box(extents=[70.0, 20.0, 20.0])
    arm.apply_translation([35.0, 0.0, 35.0])

    l_shape = trimesh.boolean.union([pillar, arm], engine="manifold")
    assert l_shape.is_watertight

    res = analyze_mesh_physics(l_shape, material="pla", walls=3, infill_pct=15.0)
    stab = res["stability"]

    # Base X max is 10.0 mm; CoM X should overhang well past +10 mm
    assert res["center_of_mass_mm"][0] > 15.0
    assert stab["is_stable"] is False
    assert stab["tipping_margin_mm"] < 0.0
    assert stab["min_tipping_angle_deg"] < 0.0
    assert "UNSTABLE" in stab["grade"]


def test_physics_hardware_mass_integration_and_parallel_axis():
    """
    (c) Hardware mass integration:
      Adding a 200 g mass at [+20, 0, 5] shifts CoM in +X and increases inertia tensor
      strictly according to the parallel axis theorem.
    """
    box = _make_box_on_z0((40.0, 30.0, 20.0), center_xy=(0.0, 0.0))
    base = analyze_mesh_physics(box, material="pla", walls=3, infill_pct=15.0)

    hw_mass_g = 200.0
    hw_pos = np.array([20.0, 0.0, 5.0], dtype=np.float64)
    with_hw = analyze_mesh_physics(
        box,
        material="pla",
        walls=3,
        infill_pct=15.0,
        hardware_masses=[{"name": "Test Ballast", "mass_g": hw_mass_g, "pos_mm": hw_pos.tolist()}],
    )

    m_mesh = base["mass"]["printed_g"]
    mesh_com = np.array(base["mesh_only_com_mm"], dtype=np.float64)
    expected_com = (mesh_com * m_mesh + hw_pos * hw_mass_g) / (m_mesh + hw_mass_g)

    assert with_hw["mass"]["hardware_g"] == pytest.approx(hw_mass_g, abs=0.01)
    assert with_hw["mass"]["total_g"] == pytest.approx(m_mesh + hw_mass_g, abs=0.05)

    # CoM shifts strongly in +X and slightly down in Z
    assert with_hw["center_of_mass_mm"][0] > base["center_of_mass_mm"][0] + 15.0
    assert with_hw["center_of_mass_mm"][0] == pytest.approx(expected_com[0], abs=0.05)
    assert with_hw["center_of_mass_mm"][1] == pytest.approx(expected_com[1], abs=0.05)
    assert with_hw["center_of_mass_mm"][2] == pytest.approx(expected_com[2], abs=0.05)

    # Parallel axis theorem analytical delta (in g*cm^2)
    d_mesh_cm = (mesh_com - expected_com) / 10.0
    d_hw_cm = (hw_pos - expected_com) / 10.0

    def pat_diag(m, d):
        # I_pat = m * (||d||^2 I - d d^T) -> diag = m * [dy^2 + dz^2, dx^2 + dz^2, dx^2 + dy^2]
        return np.array([
            m * (d[1] ** 2 + d[2] ** 2),
            m * (d[0] ** 2 + d[2] ** 2),
            m * (d[0] ** 2 + d[1] ** 2),
        ])

    delta_I = pat_diag(m_mesh, d_mesh_cm) + pat_diag(hw_mass_g, d_hw_cm)

    I0 = base["inertia_g_cm2"]
    I1 = with_hw["inertia_g_cm2"]
    assert I1["Ixx"] > I0["Ixx"]
    assert I1["Iyy"] > I0["Iyy"]
    assert I1["Izz"] > I0["Izz"]

    assert I1["Ixx"] == pytest.approx(I0["Ixx"] + delta_I[0], abs=0.3)
    assert I1["Iyy"] == pytest.approx(I0["Iyy"] + delta_I[1], abs=0.3)
    assert I1["Izz"] == pytest.approx(I0["Izz"] + delta_I[2], abs=0.3)


def test_physics_servo_torque_safety_factor():
    """
    (d) Servo torque safety factor exact check:
      - 19 kg-cm servo lifting 820 g at 64 mm lever arm -> req=5.25 kg-cm, SF=3.62x, passed=True
      - Undersized 1.0 kg-cm servo -> passed=False
    """
    box = _make_box_on_z0((40.0, 30.0, 20.0))
    res = analyze_mesh_physics(
        box,
        servo_specs=[
            {
                "joint": "Hip Pitch",
                "servo": "DS3218MG",
                "rated_kg_cm": 19.0,
                "load_mass_g": 820.0,
                "lever_arm_mm": 64.0,
            },
            {
                "joint": "Undersized Joint",
                "servo": "Micro 1kg",
                "rated_kg_cm": 1.0,
                "load_mass_g": 820.0,
                "lever_arm_mm": 64.0,
            },
        ],
    )

    s_ok, s_bad = res["servos"]
    assert s_ok["required_kg_cm"] == pytest.approx(5.25, abs=0.01)
    assert s_ok["safety_factor"] == pytest.approx(3.62, abs=0.01)
    assert s_ok["passed"] is True

    assert s_bad["required_kg_cm"] == pytest.approx(5.25, abs=0.01)
    assert s_bad["safety_factor"] == pytest.approx(0.19, abs=0.01)
    assert s_bad["passed"] is False
    assert res["min_servo_safety_factor"] == pytest.approx(0.19, abs=0.01)


# ===========================================================================
# 2. app/dfm_engine.py Tests
# ===========================================================================

def test_dfm_floating_disconnected_shell():
    """
    (a) Floating disconnected shell -> floating_components >= 1, check fails.
    """
    base_box = _make_box_on_z0((25.0, 25.0, 20.0), center_xy=(0.0, 0.0))
    floater = trimesh.creation.box(extents=[12.0, 12.0, 12.0])
    floater.apply_translation([0.0, 0.0, 35.0])  # bottom at Z=29 mm >> 0.35 mm

    combined = trimesh.util.concatenate([base_box, floater])
    report = audit_p1s_dfm(combined, is_assembled_showcase=False)

    assert report["components"] == 2
    assert report["floating_components"] >= 1
    shell_check = next(c for c in report["checks"] if "Floating" in c["name"])
    assert shell_check["passed"] is False
    assert report["overall_pass"] is False


def test_dfm_sealed_negative_volume_void():
    """
    (b) Sealed negative-volume void inside solid box -> sealed_negative_voids >= 1,
        watertight/void check fails.
    """
    outer = _make_box_on_z0((40.0, 40.0, 40.0), center_xy=(0.0, 0.0))
    inner = trimesh.creation.box(extents=[16.0, 16.0, 16.0])
    inner.apply_translation([0.0, 0.0, 20.0])

    hollow = trimesh.boolean.difference([outer, inner], engine="manifold")
    assert hollow.is_watertight

    report = audit_p1s_dfm(hollow, is_assembled_showcase=False)
    assert report["sealed_negative_voids"] >= 1
    wt_check = next(c for c in report["checks"] if "Watertight" in c["name"])
    assert wt_check["passed"] is False
    assert report["overall_pass"] is False


def test_dfm_oversized_box_exceeds_p1s_256():
    """
    (c) Oversized 270x40x40 mm box -> fits_p1s_hard_256 == False.
    """
    big_box = _make_box_on_z0((270.0, 40.0, 40.0), center_xy=(0.0, 0.0))
    report = audit_p1s_dfm(big_box, is_assembled_showcase=False)

    assert report["fits_p1s_hard_256"] is False
    assert report["fits_p1s_safe_240"] is False
    env_check = next(c for c in report["checks"] if "Envelope" in c["name"])
    assert env_check["passed"] is False
    assert report["overall_pass"] is False


def test_dfm_orientation_optimizer_upside_down_t_and_cone():
    """
    (d) Upside-down T-shape AND cone balanced on tip ->
        find_best_print_orientation() recommends flipping to flat top face with much higher score.
    """
    # 1) Upside-down T-shape: narrow stem on Z=0, wide overhanging cap at Z=[30, 40]
    stem = trimesh.creation.box(extents=[10.0, 10.0, 30.0])
    stem.apply_translation([0.0, 0.0, 15.0])
    cap = trimesh.creation.box(extents=[60.0, 60.0, 10.0])
    cap.apply_translation([0.0, 0.0, 35.0])
    inv_t = trimesh.boolean.union([stem, cap], engine="manifold")

    ori_t = find_best_print_orientation(inv_t)
    assert ori_t["recommended"]["orientation"] == "flipped (-Z up)"
    assert ori_t["recommended"]["score"] > ori_t["as_exported"]["score"] + 40.0
    assert ori_t["recommended"]["oh45_pct"] == pytest.approx(0.0, abs=0.1)
    assert ori_t["recommended"]["bed_flat_mm2"] == pytest.approx(3600.0, abs=5.0)

    # 2) Wide cone balanced on tip: apex at Z=0, flat circular base (r=40) at Z=20 (63.4 deg overhang!)
    cone = trimesh.creation.cone(radius=40.0, height=20.0, sections=48)
    # Default trimesh cone has base at Z=0, apex at Z=20 -> flip upside down so apex is at Z=0
    cone.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
    cone.apply_translation([0.0, 0.0, -cone.bounds[0][2]])

    ori_c = find_best_print_orientation(cone)
    assert ori_c["recommended"]["orientation"] == "flipped (-Z up)"
    assert ori_c["recommended"]["score"] > ori_c["as_exported"]["score"] + 150.0
    assert ori_c["recommended"]["bed_flat_mm2"] > 4900.0
    assert ori_c["as_exported"]["bed_flat_mm2"] == pytest.approx(0.0, abs=1.0)
    assert ori_c["as_exported"]["oh60_pct"] > 40.0
    assert ori_c["recommended"]["oh45_pct"] == pytest.approx(0.0, abs=0.1)


def test_dfm_raycast_through_bore_open_vs_plugged():
    """
    (e) raycast_through_bore() on open hollow tube returns is_open_through_bore=True (0 hits);
        on solid/plugged cylinder returns is_open_through_bore=False (>0 hits).
    """
    outer = trimesh.creation.cylinder(radius=12.0, height=40.0, sections=32)
    outer.apply_translation([0.0, 0.0, 20.0])
    bore_cutter = trimesh.creation.cylinder(radius=5.0, height=50.0, sections=32)
    bore_cutter.apply_translation([0.0, 0.0, 20.0])
    hollow_tube = trimesh.boolean.difference([outer, bore_cutter], engine="manifold")

    # Open through-bore along Z axis
    open_res = raycast_through_bore(hollow_tube, origin=(0.0, 0.0, -5.0), direction=(0.0, 0.0, 1.0), max_dist=60.0)
    assert open_res["is_open_through_bore"] is True
    assert open_res["hit_count"] == 0

    # Solid cylinder along Z axis
    solid_res = raycast_through_bore(outer, origin=(0.0, 0.0, -5.0), direction=(0.0, 0.0, 1.0), max_dist=60.0)
    assert solid_res["is_open_through_bore"] is False
    assert solid_res["hit_count"] > 0

    # Hollow tube with internal 3 mm plug blocking the bore at Z=20
    plug = trimesh.creation.cylinder(radius=6.0, height=3.0, sections=24)
    plug.apply_translation([0.0, 0.0, 20.0])
    plugged_tube = trimesh.boolean.union([hollow_tube, plug], engine="manifold")
    plug_res = raycast_through_bore(plugged_tube, origin=(0.0, 0.0, -5.0), direction=(0.0, 0.0, 1.0), max_dist=60.0)
    assert plug_res["is_open_through_bore"] is False
    assert plug_res["hit_count"] > 0
