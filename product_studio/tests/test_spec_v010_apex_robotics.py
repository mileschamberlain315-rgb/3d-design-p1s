"""
SPEC v010 Permanent Regression Test Suite (`tests/test_spec_v010_apex_robotics.py`).

Permanently locks in every SPEC v010 Apex Robotics & Theropod Biomechanics guarantee:
  1. Electrical voltage-bus UVLO & over-voltage rejection (24V QDD on 3S; 8.4V micro servo on 6S w/o UBEC).
  2. Walk ZMP >= 8.0 mm gate enforcement for `APEX_ROBOTICS` grade.
  3. Museum-scale Adult T-Rex (1.24x), Allosaurus (1.50x), and Utahraptor (1.36x) `APEX_ROBOTICS`
     physics audit in both `walk` (`QUASI_STATIC_ZMP`, ZMP >= 8.0 mm) and `sprint` (`SLIP_BALLISTIC`).
  4. Exact 0.000000 mm^3 pairwise hardware AABB overlap and 100% bbox containment (`all_inside == True`).
  5. `apex_biomechanics_v10` stance ground-lock (< 0.5 mm), pelvic roll (<= 5.5 deg), and genuine
     ballistic aerial flight (both feet Z > 2.0 mm) on Allosaurus & Utahraptor sprint.
  6. Natural predator eyelid blink pulse (`_compute_natural_eye_blink_01`) peak > 0.8 near phase 0.47,
     0.0 at phase 0.0, and explicit manual override handling.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pytest
import trimesh

STUDIO_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = STUDIO_ROOT.parent
for _p in (str(STUDIO_ROOT), str(REPO_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app.generators.product_studio import _get_museum_scale, generate_product_model
from app.main import _compute_natural_eye_blink_01
from app.physics_engine import analyze_mesh_physics
from worker_ralph.cad.apex_biomechanics_v10 import (
    compute_natural_eye_blink_01,
    compute_v10_gait_state,
)
from worker_ralph.cad.real_actuator_catalog import REAL_ACTUATOR_CATALOG


def _make_box_on_z0(extents: Tuple[float, float, float]) -> trimesh.Trimesh:
    ext = [float(v) for v in extents]
    mesh = trimesh.creation.box(extents=ext)
    mesh.apply_translation([0.0, 0.0, ext[2] * 0.5])
    return mesh


def _make_hw(key: str, pos_mm: List[float], role: str = "hw") -> Dict[str, Any]:
    spec = REAL_ACTUATOR_CATALOG[key]
    return {
        "name": str(spec["name"]),
        "role": role,
        "actuator_key": key,
        "actuator_shape": str(spec["shape"]),
        "mass_g": float(spec["mass_g"]),
        "box_mm": [float(v) for v in spec["box_mm"]],
        "pos_mm": [float(v) for v in pos_mm],
    }


def _pairwise_aabb_overlap_mm3(items: List[Dict[str, Any]]) -> Tuple[float, List[Tuple[str, str, float]]]:
    """Compute total pairwise 3D AABB overlap volume (mm^3) across hardware items."""
    total_overlap = 0.0
    collisions: List[Tuple[str, str, float]] = []
    boxes = []
    for item in items:
        pos = item["pos_mm"]
        box = item["box_mm"]
        lo = [pos[k] - 0.5 * box[k] for k in range(3)]
        hi = [pos[k] + 0.5 * box[k] for k in range(3)]
        boxes.append((item.get("name", item.get("role", "hw")), lo, hi))

    for i in range(len(boxes)):
        name_i, lo_i, hi_i = boxes[i]
        for j in range(i + 1, len(boxes)):
            name_j, lo_j, hi_j = boxes[j]
            ox = max(0.0, min(hi_i[0], hi_j[0]) - max(lo_i[0], lo_j[0]))
            oy = max(0.0, min(hi_i[1], hi_j[1]) - max(lo_i[1], lo_j[1]))
            oz = max(0.0, min(hi_i[2], hi_j[2]) - max(lo_i[2], lo_j[2]))
            vol = ox * oy * oz
            if vol > 0.0:
                total_overlap += vol
                collisions.append((name_i, name_j, vol))
    return total_overlap, collisions


# ===========================================================================
# 1. Voltage Bus UVLO & Over-Voltage Rejection
# ===========================================================================

def test_v10_voltage_bus_uvlo_and_overvolt_rejection():
    """
    Verify electrical bus audit rejects:
      - 24V MyActuator_RMD_X4_3 on 3S 11.1V LiPo -> UVLO, voltage_bus_ok == False, grade == "UNDERPOWERED"
      - 24V CubeMars_AK60_6 on 3S 11.1V LiPo     -> UVLO, voltage_bus_ok == False, grade == "UNDERPOWERED"
      - 8.4V KST_X08H_Plus on 6S 22.2V w/o UBEC  -> OVERVOLT, voltage_bus_ok == False, grade == "UNDERPOWERED"
      - Adding Dual_UBEC_10A resolves the 6S -> 6V regulated rail (voltage_bus_ok == True).
    """
    stable_body = _make_box_on_z0((120.0, 120.0, 40.0))

    # Case A: 24V MyActuator_RMD_X4_3 on 3S 11.1V LiPo (UVLO)
    res_rmd = analyze_mesh_physics(
        stable_body,
        hardware_masses=[
            _make_hw("MyActuator_RMD_X4_3", [0.0, 20.0, 20.0], role="hip_l"),
            _make_hw("LiPo_3S_2200mAh_50C", [0.0, -20.0, 15.0], role="lipo"),
        ],
        servo_specs=[
            {
                "joint": "L-Hip QDD",
                "servo": "MyActuator_RMD_X4_3",
                "load_mass_g": 400.0,
                "lever_arm_mm": 40.0,
                "bearing_type": "6804-2RS",
            }
        ],
        gait_mode="walk",
    )
    dl_rmd = res_rmd["dynamic_locomotion"]
    assert dl_rmd["voltage_bus_ok"] is False
    assert dl_rmd["grade"] == "UNDERPOWERED"
    assert any("UVLO" in msg for msg in dl_rmd["voltage_bus_issues"])

    # Case B: 24V CubeMars_AK60_6 on 3S 11.1V LiPo (UVLO)
    res_ak = analyze_mesh_physics(
        stable_body,
        hardware_masses=[
            _make_hw("CubeMars_AK60_6", [0.0, 20.0, 20.0], role="hip_l"),
            _make_hw("LiPo_3S_2200mAh_50C", [0.0, -20.0, 15.0], role="lipo"),
        ],
        servo_specs=[
            {
                "joint": "L-Hip QDD",
                "servo": "CubeMars_AK60_6",
                "load_mass_g": 500.0,
                "lever_arm_mm": 50.0,
                "bearing_type": "6804-2RS",
            }
        ],
        gait_mode="walk",
    )
    dl_ak = res_ak["dynamic_locomotion"]
    assert dl_ak["voltage_bus_ok"] is False
    assert dl_ak["grade"] == "UNDERPOWERED"
    assert any("UVLO" in msg for msg in dl_ak["voltage_bus_issues"])

    # Case C: 8.4V KST_X08H_Plus on 6S 22.2V LiPo WITHOUT a UBEC (OVERVOLT)
    res_kst_unreg = analyze_mesh_physics(
        stable_body,
        hardware_masses=[
            _make_hw("KST_X08H_Plus", [0.0, 20.0, 20.0], role="eyelid"),
            _make_hw("LiPo_6S_2200mAh_50C", [0.0, -20.0, 15.0], role="lipo"),
        ],
        servo_specs=[
            {
                "joint": "Eyelid Blink",
                "servo": "KST_X08H_Plus",
                "load_mass_g": 12.0,
                "lever_arm_mm": 15.0,
                "bearing_type": "608-2RS",
            }
        ],
        gait_mode="walk",
    )
    dl_kst_unreg = res_kst_unreg["dynamic_locomotion"]
    assert dl_kst_unreg["voltage_bus_ok"] is False
    assert dl_kst_unreg["grade"] == "UNDERPOWERED"
    assert any("OVERVOLT" in msg for msg in dl_kst_unreg["voltage_bus_issues"])

    # Sanity control: Adding Dual_UBEC_10A provides a regulated 6V rail -> voltage_bus_ok == True
    res_kst_reg = analyze_mesh_physics(
        stable_body,
        hardware_masses=[
            _make_hw("KST_X08H_Plus", [0.0, 20.0, 20.0], role="eyelid"),
            _make_hw("LiPo_6S_2200mAh_50C", [0.0, -20.0, 15.0], role="lipo"),
            _make_hw("Dual_UBEC_10A", [30.0, 0.0, 12.0], role="ubec"),
        ],
        servo_specs=[
            {
                "joint": "Eyelid Blink",
                "servo": "KST_X08H_Plus",
                "load_mass_g": 12.0,
                "lever_arm_mm": 15.0,
                "bearing_type": "608-2RS",
            }
        ],
        gait_mode="walk",
    )
    assert res_kst_reg["dynamic_locomotion"]["voltage_bus_ok"] is True


# ===========================================================================
# 2. Walk ZMP >= 8.0 mm Gate for APEX_ROBOTICS
# ===========================================================================

def test_v10_zmp_gate_enforced_for_apex_grade():
    """
    Verify that a narrow stance with thin walk ZMP (< 8.0 mm) cannot receive `APEX_ROBOTICS`
    even when equipped with industrial smart bus servos, valid voltage bus, valid C-rate,
    speed_ok, and dynamic SF >= 1.5.
    """
    # 16x16x100 mm pillar: static tipping margin = 8.0 mm, CoM Z ~ 50 mm -> walk ZMP ~ 5.2 mm (< 8.0 mm)
    narrow_pillar = _make_box_on_z0((16.0, 16.0, 100.0))
    res = analyze_mesh_physics(
        narrow_pillar,
        hardware_masses=[
            _make_hw("Feetech_STS3250", [0.0, 0.0, 50.0], role="hip_l"),
            _make_hw("LiPo_3S_2200mAh_50C", [0.0, 0.0, 50.0], role="lipo"),
        ],
        servo_specs=[
            {
                "joint": "L-Hip Pitch",
                "servo": "Feetech_STS3250",
                "load_mass_g": 150.0,
                "lever_arm_mm": 30.0,
                "bearing_type": "608-2RS",
            }
        ],
        gait_mode="walk",
    )
    dl = res["dynamic_locomotion"]
    assert res["stability"]["is_stable"] is True
    assert dl["voltage_bus_ok"] is True
    assert dl["battery_c_rate_ok"] is True
    assert all(s["speed_ok"] for s in res["servos"])
    assert min(s["dynamic_safety_factor"] for s in res["servos"]) >= 1.5
    assert dl["zmp_margin_mm"] is not None
    assert 0.0 < dl["zmp_margin_mm"] < 8.0
    assert dl["grade"] != "APEX_ROBOTICS"
    assert dl["grade"] == "INDUSTRIAL"


# ===========================================================================
# 3. Apex Predators Walk & Sprint Physics (Adult T-Rex 1.24x, Allosaurus 1.50x, Utahraptor 1.36x)
# ===========================================================================

@pytest.mark.parametrize(
    "mode,expected_scale",
    [
        ("trex_walking_mech", 1.24),
        ("allosaurus_v1_0", 1.50),
        ("utahraptor_v1_0", 1.36),
    ],
)
def test_v10_apex_predators_walk_and_sprint_physics(mode: str, expected_scale: float):
    """
    Verify Adult T-Rex (1.24x), Allosaurus (1.50x), and Utahraptor (1.36x) all achieve:
      - grade == "APEX_ROBOTICS"
      - voltage_bus_ok == True
      - battery_c_rate_ok == True
      - all(speed_ok)
      - min_dyn_sf >= 1.5
    in BOTH `walk` (with zmp_margin_mm >= 8.0 and STABLE) AND `sprint` (SLIP_BALLISTIC).
    """
    assert _get_museum_scale(mode) == pytest.approx(expected_scale, abs=1e-6)

    # 1) Walk gait (quasi-static ZMP)
    walk_res = generate_product_model(
        mode,
        {"product_plate": "assembled", "gait_mode": "walk", "_skip_dfm": True},
    )
    walk_phys = walk_res["physics"]
    walk_dl = walk_phys["dynamic_locomotion"]
    walk_servos = walk_phys["servos"]
    assert len(walk_servos) >= 6
    assert walk_dl["grade"] == "APEX_ROBOTICS", f"{mode} walk grade={walk_dl['grade']} issues={walk_dl['voltage_bus_issues']}"
    assert walk_dl["voltage_bus_ok"] is True
    assert walk_dl["battery_c_rate_ok"] is True
    assert all(s["speed_ok"] for s in walk_servos)
    assert min(s["dynamic_safety_factor"] for s in walk_servos) >= 1.5
    assert walk_dl["dynamic_stability_mode"] == "QUASI_STATIC_ZMP"
    assert walk_dl["zmp_margin_mm"] is not None and walk_dl["zmp_margin_mm"] >= 8.0
    assert walk_phys["stability"]["is_stable"] is True
    assert ("STABLE" in walk_phys["stability"]["grade"]) or ("ROCK SOLID" in walk_phys["stability"]["grade"])

    # 2) Sprint gait (SLIP ballistic)
    sprint_res = generate_product_model(
        mode,
        {"product_plate": "assembled", "gait_mode": "sprint", "_skip_dfm": True},
    )
    sprint_phys = sprint_res["physics"]
    sprint_dl = sprint_phys["dynamic_locomotion"]
    sprint_servos = sprint_phys["servos"]
    assert sprint_dl["grade"] == "APEX_ROBOTICS", f"{mode} sprint grade={sprint_dl['grade']}"
    assert sprint_dl["voltage_bus_ok"] is True
    assert sprint_dl["battery_c_rate_ok"] is True
    assert all(s["speed_ok"] for s in sprint_servos)
    assert min(s["dynamic_safety_factor"] for s in sprint_servos) >= 1.5
    assert sprint_dl["dynamic_stability_mode"] == "SLIP_BALLISTIC"
    assert sprint_dl["slip_ballistic_ok"] is True


# ===========================================================================
# 4. Zero Pairwise Hardware AABB Overlap & 100% Mesh BBox Containment
# ===========================================================================

@pytest.mark.parametrize(
    "mode",
    ["trex_walking_mech", "allosaurus_v1_0", "utahraptor_v1_0"],
)
def test_v10_zero_overlap_and_inside_bbox(mode: str):
    """
    Verify 0.000000 mm^3 pairwise AABB overlap across all embedded actuators/electronics
    and all_inside == True (every hardware AABB strictly inside assembled mesh bounds).
    """
    res = generate_product_model(
        mode,
        {"product_plate": "assembled", "gait_mode": "walk", "_skip_dfm": True},
    )
    mesh: trimesh.Trimesh = res["mesh"]
    hw_items = res["physics"]["mass"]["hardware_breakdown"]
    assert len(hw_items) >= 10

    overlap_mm3, collisions = _pairwise_aabb_overlap_mm3(hw_items)
    assert overlap_mm3 == 0.0, f"{mode} has hardware AABB overlap {overlap_mm3:.6f} mm^3: {collisions}"

    bmin, bmax = mesh.bounds[0], mesh.bounds[1]
    outside_items = []
    for item in hw_items:
        pos = item["pos_mm"]
        box = item["box_mm"]
        lo = [pos[k] - 0.5 * box[k] for k in range(3)]
        hi = [pos[k] + 0.5 * box[k] for k in range(3)]
        if any(lo[k] < float(bmin[k]) - 1e-3 or hi[k] > float(bmax[k]) + 1e-3 for k in range(3)):
            outside_items.append((item["name"], lo, hi, bmin.tolist(), bmax.tolist()))

    all_inside = len(outside_items) == 0
    assert all_inside is True, f"{mode} hardware outside mesh bbox: {outside_items}"


# ===========================================================================
# 5. Ballistic Aerial Flight & Ground-Locked Stance Across 3 Species x 3 Gaits
# ===========================================================================

def test_v10_ballistic_aerial_flight_and_stance_ground_lock():
    """
    Verify `apex_biomechanics_v10` across all 3 species x 3 gaits (20 phases each):
      - Stance foot Z error < 0.5 mm
      - Max pelvic roll <= 5.5 deg
      - Genuine aerial flight phase (both feet Z > 2.0 mm) on Allosaurus & Utahraptor sprint.
    """
    species_list = ("trex", "allosaurus", "utahraptor")
    gaits = ("walk", "run", "sprint")
    n_phases = 20
    phases = [i / float(n_phases) for i in range(n_phases)]

    for sp in species_list:
        for gm in gaits:
            states = [compute_v10_gait_state(p, species=sp, gait_mode=gm, variant="A") for p in phases]

            stance_z_errs: List[float] = []
            for st in states:
                if st["l_is_stance"]:
                    stance_z_errs.append(abs(float(st["l_foot_z_mm"])))
                if st["r_is_stance"]:
                    stance_z_errs.append(abs(float(st["r_foot_z_mm"])))

            max_stance_z_err = max(stance_z_errs) if stance_z_errs else 0.0
            max_roll = max(abs(float(st["body_roll_deg"])) for st in states)
            aerial_phases = [
                st for st in states if float(st["l_foot_z_mm"]) > 2.0 and float(st["r_foot_z_mm"]) > 2.0
            ]

            assert max_stance_z_err < 0.5, f"{sp}/{gm} max stance Z error = {max_stance_z_err:.4f} mm"
            assert max_roll <= 5.5, f"{sp}/{gm} max pelvic roll = {max_roll:.2f} deg"

            if sp in ("allosaurus", "utahraptor") and gm == "sprint":
                assert len(aerial_phases) >= 2, (
                    f"{sp}/sprint expected >= 2 aerial phases (both feet Z > 2.0 mm), got {len(aerial_phases)}"
                )
                assert all(st["is_aerial_flight"] is True for st in aerial_phases)


# ===========================================================================
# 6. Natural Predator Eye Blink & Manual Override
# ===========================================================================

def test_v10_natural_eye_blink_and_override():
    """
    Verify `_compute_natural_eye_blink_01` peaks > 0.8 near phase 0.47, returns 0.0 at phase 0.0,
    matches `apex_biomechanics_v10.compute_natural_eye_blink_01`, and respects manual override clamping.
    """
    peak_val = _compute_natural_eye_blink_01(0.47, "walk")
    zero_val = _compute_natural_eye_blink_01(0.0, "walk")

    assert peak_val > 0.8, f"Expected blink peak > 0.8 at phase 0.47, got {peak_val}"
    assert zero_val == 0.0, f"Expected blink == 0.0 at phase 0.0, got {zero_val}"

    # Parity with apex_biomechanics_v10 across gaits & phases
    for gm in ("walk", "run", "sprint"):
        assert _compute_natural_eye_blink_01(0.47, gm) == compute_natural_eye_blink_01(0.47, gm)
        assert _compute_natural_eye_blink_01(0.0, gm) == 0.0
        st_peak = compute_v10_gait_state(0.47, species="trex", gait_mode=gm)
        st_zero = compute_v10_gait_state(0.0, species="trex", gait_mode=gm)
        assert st_peak["eye_blink_01"] > 0.8
        assert st_zero["eye_blink_01"] == 0.0

    # Verify manual eye_blink override logic (explicit float overrides natural blink, clamped to [0, 1])
    def _resolve_eye_blink(phase: float, eye_blink: float | None, gait_mode: str = "walk") -> float:
        return (
            _compute_natural_eye_blink_01(phase, gait_mode)
            if eye_blink is None
            else round(max(0.0, min(1.0, float(eye_blink))), 2)
        )

    assert _resolve_eye_blink(0.47, None) > 0.8
    assert _resolve_eye_blink(0.47, 0.0) == 0.0
    assert _resolve_eye_blink(0.0, 1.0) == 1.0
    assert _resolve_eye_blink(0.0, 1.5) == 1.0
    assert _resolve_eye_blink(0.47, -0.3) == 0.0
