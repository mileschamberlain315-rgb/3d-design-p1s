"""
Unit & DFM/Physics Audit Test Suite for Reusable Mechanical CAD Primitives
(`worker_ralph/cad/mech_primitives.py`).

Wave 2 Ralph Mech Primitives & Master STL Auditor:
Audits all 6 mechanical primitives with BOTH:
  - `product_studio/app/dfm_engine.py` (`audit_p1s_dfm` + `raycast_through_bore`)
  - `product_studio/app/physics_engine.py` (`analyze_mesh_physics`)
"""
from __future__ import annotations

import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np
import pytest
import trimesh

# Ensure repo root and product_studio root are importable
STUDIO_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = STUDIO_ROOT.parent
for p in (str(REPO_ROOT), str(STUDIO_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.dfm_engine import audit_p1s_dfm, raycast_through_bore
from app.physics_engine import analyze_mesh_physics
from worker_ralph.cad.mech_primitives import (
    make_double_shear_clevis,
    make_involute_spur_gear,
    make_m3_heatset_boss,
    make_nozzle_safe_claw,
    make_pip_hinge_pair,
    make_snap_ball_socket,
)


def _mesh_to_manifold(mesh: trimesh.Trimesh) -> m3d.Manifold:
    return m3d.Manifold(
        m3d.Mesh(
            vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
            tri_verts=np.asarray(mesh.faces, dtype=np.uint32),
        )
    )


def _assert_full_dfm_and_physics(
    mesh: trimesh.Trimesh,
    expected_components: int = 1,
    material: str = "pla",
) -> tuple[dict, dict]:
    """Run both DFM and Rigid-Body Physics gates on a primitive mesh."""
    dfm = audit_p1s_dfm(
        mesh,
        material=material,
        expected_components=expected_components,
        is_assembled_showcase=False,
    )
    phys = analyze_mesh_physics(mesh, material=material, walls=3, infill_pct=15.0)

    # 1. DFM assertions (Bambu Lab P1S 240 mm safe / 0.4 mm nozzle)
    assert dfm["is_watertight"] is True, f"Mesh not watertight: {dfm}"
    assert dfm["is_winding_consistent"] is True, f"Inconsistent winding: {dfm}"
    assert dfm["sealed_negative_voids"] == 0, f"Sealed voids found: {dfm}"
    assert dfm["floating_components"] == 0, f"Floating shells found: {dfm}"
    assert dfm["components"] == expected_components, (
        f"Expected {expected_components} shell(s), got {dfm['components']}"
    )
    assert dfm["fits_p1s_safe_240"] is True, f"Exceeds 240 mm P1S safe envelope: {dfm['bbox_mm']}"
    assert max(dfm["bbox_mm"]) <= 240.0
    assert dfm["min_component_bed_mm2"] >= 50.0, (
        f"Per-component bed contact {dfm['min_component_bed_mm2']} < 50 mm^2"
    )
    assert dfm["bed_flat_mm2"] >= 100.0, (
        f"Plate bed contact {dfm['bed_flat_mm2']} < 100 mm^2"
    )
    assert dfm["oh45_pct"] <= 12.0, f"Overhang >45 deg too high: {dfm['oh45_pct']}%"
    assert dfm["overall_pass"] is True, f"DFM checks failed: {dfm['checks']}"
    assert dfm["dfm_score_pct"] == 100.0

    # 2. Physics assertions (positive tipping margin & stable stance)
    stab = phys["stability"]
    assert stab["is_stable"] is True, f"Primitive unstable: {stab}"
    assert stab["tipping_margin_mm"] > 0.0, f"Non-positive tipping margin: {stab}"
    assert stab["min_tipping_angle_deg"] > 0.0

    # 3. Per-component checks for multi-shell assemblies
    if expected_components > 1:
        comps = mesh.split(only_watertight=False)
        assert len(comps) == expected_components
        for idx, comp in enumerate(comps):
            assert comp.is_watertight, f"Component {idx} not watertight"
            c_dfm = audit_p1s_dfm(comp, material=material, is_assembled_showcase=False)
            c_phys = analyze_mesh_physics(comp, material=material, walls=3, infill_pct=15.0)
            assert c_dfm["bed_flat_mm2"] >= 50.0, (
                f"Component {idx} bed contact {c_dfm['bed_flat_mm2']} < 50 mm^2"
            )
            assert c_phys["stability"]["is_stable"] is True, (
                f"Component {idx} unstable: {c_phys['stability']}"
            )
            assert c_phys["stability"]["tipping_margin_mm"] > 0.0

    return dfm, phys


# ===========================================================================
# 1. Involute Spur Gear
# ===========================================================================

def test_primitive_involute_spur_gear_dfm_physics_and_bore():
    gear = make_involute_spur_gear(
        teeth=18,
        module_mm=1.5,
        thickness_mm=6.0,
        bore_diameter_mm=3.4,
    )
    dfm, phys = _assert_full_dfm_and_physics(gear, expected_components=1)

    # Dimensional sanity: pitch dia = 27.0 mm, outer dia = 27 + 2*0.95*1.5 = 29.85 mm, height = 6.0 mm
    assert dfm["bbox_mm"][0] == pytest.approx(29.85, abs=0.25)
    assert dfm["bbox_mm"][2] == pytest.approx(6.0, abs=0.05)
    assert dfm["oh45_pct"] == pytest.approx(0.0, abs=0.1)
    assert phys["stability"]["tipping_margin_mm"] > 10.0

    # Raycast through-bore along Z axis at (0, 0) must be unobstructed (0 hits)
    bore_ray = raycast_through_bore(gear, origin=(0.0, 0.0, -5.0), direction=(0.0, 0.0, 1.0), max_dist=50.0)
    assert bore_ray["is_open_through_bore"] is True
    assert bore_ray["hit_count"] == 0

    # Off-center ray at r=6 mm (inside solid gear web) must intersect top & bottom faces
    web_ray = raycast_through_bore(gear, origin=(6.0, 0.0, -5.0), direction=(0.0, 0.0, 1.0), max_dist=50.0)
    assert web_ray["is_open_through_bore"] is False
    assert web_ray["hit_count"] == 2


# ===========================================================================
# 2. Double-Shear Clevis Fork
# ===========================================================================

def test_primitive_double_shear_clevis_dfm_physics_and_bore():
    clevis = make_double_shear_clevis()
    dfm, phys = _assert_full_dfm_and_physics(clevis, expected_components=1)

    # Pin bore axis is along Y at X = max_x - ear_radius (8.5 mm), Z = ear_radius (8.5 mm)
    ear_r = 8.5
    pin_x = float(clevis.bounds[1][0]) - ear_r
    pin_z = ear_r

    bore_ray = raycast_through_bore(
        clevis,
        origin=(pin_x, -50.0, pin_z),
        direction=(0.0, 1.0, 0.0),
        max_dist=100.0,
    )
    assert bore_ray["is_open_through_bore"] is True, f"Clevis pin bore obstructed: {bore_ray}"
    assert bore_ray["hit_count"] == 0

    # Ray shifted +5 mm in Z (through both solid clevis ears, away from 3.4 mm bore) must hit 4 faces (2 ears x 2 faces)
    ear_ray = raycast_through_bore(
        clevis,
        origin=(pin_x, -50.0, pin_z + 5.0),
        direction=(0.0, 1.0, 0.0),
        max_dist=100.0,
    )
    assert ear_ray["is_open_through_bore"] is False
    assert ear_ray["hit_count"] == 4


# ===========================================================================
# 3. Reinforced M3 Heat-Set Insert Boss
# ===========================================================================

def test_primitive_m3_heatset_boss_dfm_physics_and_bore():
    boss = make_m3_heatset_boss()
    dfm, phys = _assert_full_dfm_and_physics(boss, expected_components=1)

    assert dfm["bbox_mm"][0] == pytest.approx(18.0, abs=0.1)
    assert dfm["bbox_mm"][2] == pytest.approx(10.0, abs=0.1)
    assert dfm["oh45_pct"] == pytest.approx(0.0, abs=0.1)

    # Raycast through M3 brass insert bore (Ø 4.7 mm) along Z at (0, 0)
    bore_ray = raycast_through_bore(boss, origin=(0.0, 0.0, -5.0), direction=(0.0, 0.0, 1.0), max_dist=50.0)
    assert bore_ray["is_open_through_bore"] is True
    assert bore_ray["hit_count"] == 0

    # Off-axis ray at r≈4.0 mm (inside 3.05 mm radial pillar wall, off triangulation seam) must hit solid
    wall_ray = raycast_through_bore(boss, origin=(3.7, 1.5, -5.0), direction=(0.0, 0.0, 1.0), max_dist=50.0)
    assert wall_ray["is_open_through_bore"] is False
    assert wall_ray["hit_count"] >= 2


# ===========================================================================
# 4. Print-in-Place Barrel Hinge Pair
# ===========================================================================

def test_primitive_pip_hinge_pair_dfm_physics_and_non_collision():
    hinge = make_pip_hinge_pair()
    dfm, phys = _assert_full_dfm_and_physics(hinge, expected_components=2)

    # Verify the two hinge leaves do NOT intersect/fuse in 3D (true print-in-place clearance!)
    comps = hinge.split(only_watertight=False)
    m0 = _mesh_to_manifold(comps[0])
    m1 = _mesh_to_manifold(comps[1])
    inter_vol = float((m0 ^ m1).volume())
    assert inter_vol == pytest.approx(0.0, abs=1e-4), (
        f"PiP hinge leaves collide/fuse with overlap volume {inter_vol:.3f} mm^3!"
    )
    assert len((m0 + m1).decompose()) == 2, "PiP hinge leaves fused into 1 shell on union!"

    # Verify the center knuckle bore on Leaf B is an open through-bore along Y
    # Identify the center-knuckle component (smaller volume) and raycast its barrel centerline
    leaf_b = min(comps, key=lambda c: abs(float(c.volume)))
    barrel_z = 4.5 - round(4.5 * (1.0 - np.cos(np.radians(45.0))), 3)
    knuckle_ray = raycast_through_bore(
        leaf_b,
        origin=(0.0, -30.0, barrel_z),
        direction=(0.0, 1.0, 0.0),
        max_dist=60.0,
    )
    assert knuckle_ray["is_open_through_bore"] is True, f"Leaf B pivot bore blocked: {knuckle_ray}"


# ===========================================================================
# 5. Slotted 3-Petal Snap-Fit Ball Socket Joint
# ===========================================================================

def test_primitive_snap_ball_socket_dfm_physics_and_separation():
    joint = make_snap_ball_socket()
    dfm, phys = _assert_full_dfm_and_physics(joint, expected_components=2)

    # Verify socket and ball stud are physically separated with zero overlap
    comps = joint.split(only_watertight=False)
    m0 = _mesh_to_manifold(comps[0])
    m1 = _mesh_to_manifold(comps[1])
    assert float((m0 ^ m1).volume()) == pytest.approx(0.0, abs=1e-4)
    assert len((m0 + m1).decompose()) == 2


# ===========================================================================
# 6. Nozzle-Safe Collector Claw / Tooth
# ===========================================================================

def test_primitive_nozzle_safe_claw_dfm_and_physics():
    claw = make_nozzle_safe_claw()
    dfm, phys = _assert_full_dfm_and_physics(claw, expected_components=1)

    assert dfm["bed_flat_mm2"] >= 100.0
    assert dfm["oh45_pct"] <= 5.0
    assert phys["stability"]["tipping_margin_mm"] >= 4.0
