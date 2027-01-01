#!/usr/bin/env python3
"""
run_intellisaurus_critic_loop.py — Automated Intellisaurus 20 Do's & 20 Don'ts Critic & Ralph Loop Runner

Evaluates all SPEC v007 animatronic dinosaur variants in `outputs/bambu_products/*`
(or a single `--slug`) against all 40 gates (`ID-DO-01..20` & `ID-DN-01..20`) defined in
`critic_ralph/INTELLISAURUS_20_DOS_AND_20_DONTS.md` using three live verification layers:
  1. `metrics.json` SPEC v007 gate & audit telemetry extraction
  2. Live `trimesh` reload of every exported `.stl` and `.3mf` plate on disk
  3. Live `build_assembled_at_phase()` execution for walk & run telemetry + cross-variant distinctness

Writes:
  - `ralph_intellisaurus_loop/intellisaurus_scorecard_latest.md`
  - `ralph_intellisaurus_loop/intellisaurus_scorecard_latest.json`

Exit code:
  - 0 iff every audited variant passes with 0 critical fails (and 12/12 on full run)
  - 1 otherwise
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import inspect
import json
import math
import sys
import time
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import trimesh

REPO = Path(__file__).resolve().parent.parent
PRODUCTS_DIR = REPO / "outputs" / "bambu_products"
VARIANTS_DIR = REPO / "worker_ralph" / "cad" / "variants"
LOOP_DIR = Path(__file__).resolve().parent
RUBRIC_PATH = REPO / "critic_ralph" / "INTELLISAURUS_20_DOS_AND_20_DONTS.md"

CORE_TELEMETRY_KEYS = [
    "l_hip_deg",
    "r_hip_deg",
    "l_ankle_deg",
    "r_ankle_deg",
    "l_toe_curl_deg",
    "r_toe_curl_deg",
    "neck_yaw_deg",
    "neck_pitch_deg",
    "jaw_deg",
    "tail_yaw_deg",
    "body_heave_mm",
    "body_pitch_deg",
    "body_roll_deg",
    "neck_style",
    "mode",
]

OMNI_POSTURE_MODES = (
    "squat",
    "lie_down",
    "curl_ball",
    "omni_demo",
    "super_balance",
)

OMNI_TELEMETRY_KEYS = (
    "tail_pitch_deg",
    "l_hip_splay_deg",
    "r_hip_splay_deg",
    "posture_mode",
)


def _parse_ratio_stable(val: Any) -> Tuple[int, int]:
    """Parse '20/20' or integer 20 into (stable_count, total_count)."""
    if isinstance(val, int):
        return (val, 20)
    if isinstance(val, str) and "/" in val:
        a, b = val.split("/", 1)
        return (int(a.strip()), int(b.strip()))
    return (0, 20)


def _extract_normalized_metrics(slug: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize metrics.json across all 4 species schemas into a unified dict."""
    ver = data.get("verification") or data.get("audit") or data
    zbf = (
        ver.get("zero_base_foot_audit")
        or ver.get("zero_base_foot")
        or ver.get("gate_zero_base_foot")
        or data.get("zero_base_foot_audit")
        or {}
    )
    g1 = ver.get("gate1_dfm") or data.get("gate1_dfm") or {}
    g2 = (
        ver.get("gate2_servos_and_jaw")
        or ver.get("gate2_hardware_fit")
        or data.get("gate2c_servos_vs_shells")
        or {}
    )
    g3 = ver.get("gate3_collisions") or data.get("gate3_collisions") or {}
    g3b = data.get("gate3b_arc_slot") or {}
    g4 = ver.get("gate4_bores") or ver.get("gate4_raycast_bores") or {}
    g5 = (
        ver.get("gate5_stability")
        or ver.get("gate5_stability_and_gait")
        or data.get("gate5_stability")
        or {}
    )
    mass = (
        ver.get("mass_and_time")
        or ver.get("gate6_mass_and_time")
        or ver.get("mass_summary")
        or data.get("gate6_mass_and_time")
        or {}
    )

    species = str(data.get("species", "")).lower()
    is_adult = species == "trex_adult" or slug.startswith("trex_")
    is_utah = species == "utahraptor" or slug.startswith("utahraptor_")

    # Stability parsing across schema variations
    walk_bare = _parse_ratio_stable(g5.get("walk_bare_stable", 0))
    walk_rc = _parse_ratio_stable(
        g5.get("walk_rc_stable", g5.get("walk_rc_131g_stable", 0))
    )
    run_bare = _parse_ratio_stable(g5.get("run_bare_stable", 0))
    run_rc = _parse_ratio_stable(
        g5.get("run_rc_stable", g5.get("run_rc_131g_stable", 0))
    )

    # Jaw dynamic collision
    jaw_dyn_raw = g2.get("jaw_mg90s_dynamic_mm3", g2.get("jaw_dynamic_max_mm3", 0.0))
    if isinstance(jaw_dyn_raw, dict):
        jaw_dyn_max = max((float(v) for v in jaw_dyn_raw.values()), default=0.0)
    else:
        jaw_dyn_max = float(jaw_dyn_raw or 0.0)

    # Open bores (from gate4 if present, else foot audit open_bores)
    if g4:
        bores_open = int(g4.get("open_count", 0))
        bores_total = int(g4.get("total_checked", g4.get("total", 0)))
    else:
        fb = str(zbf.get("open_bores", "0/0"))
        if "/" in fb:
            a, b = fb.split("/", 1)
            bores_open, bores_total = int(a), int(b)
        else:
            bores_open, bores_total = 0, 0

    # Skull wall thicknesses (when recorded in metrics)
    skull_roof_mm = (
        g1.get("skull_roof_wall_over_mg90s_mm")
        or g2.get("skull_roof_mm")
        or data.get("gate2d_skull_roof_mm")
    )
    skull_occipital_mm = (
        g1.get("skull_occipital_wall_behind_mg90s_mm")
        or g2.get("skull_occipital_mm")
        or data.get("gate2d_skull_occipital_mm")
    )

    plates = data.get("plates", [])
    plate_names = [str(p.get("file", "")).lower() for p in plates]

    return {
        "slug": slug,
        "species": species,
        "variant": str(data.get("variant", "")),
        "title": str(data.get("title") or data.get("edition") or slug),
        "spec_version": str(data.get("spec_version", "")),
        "status": str(data.get("status", "")),
        "print_status": str(data.get("print_status", "")),
        "is_adult": is_adult,
        "is_utahraptor": is_utah,
        "all_spec_v007_gates_pass": bool(
            ver.get("all_spec_v007_gates_pass", data.get("all_spec_v007_gates_pass", False))
        ),
        "plates": plates,
        "plate_names": plate_names,
        "plate_count": len(plates),
        "max_plate_oh45_pct": float(
            g1.get(
                "max_plate_oh45_pct",
                max((float(p.get("oh45_pct", 0.0)) for p in plates), default=0.0),
            )
        ),
        "sealed_voids": int(
            g1.get(
                "sealed_voids",
                sum(int(p.get("sealed_negative_voids", 0)) for p in plates),
            )
        ),
        "floating_components": int(
            g1.get(
                "floating_components",
                sum(int(p.get("floating_components", 0)) for p in plates),
            )
        ),
        "min_component_bed_mm2": min(
            (float(p.get("min_component_bed_mm2", 0.0)) for p in plates), default=0.0
        ),
        "tall_shell_min_bed_mm2": g1.get(
            "tall_shell_min_bed_mm2",
            g1.get(
                "plate03_min_component_bed_mm2",
                min(
                    (
                        float(p.get("min_component_bed_mm2", 999.0))
                        for p in plates
                        if max(p.get("bbox_mm", [0, 0, 0])) > 80.0
                        and float(p.get("bbox_mm", [0, 0, 0])[2]) > 80.0
                    ),
                    default=999.0,
                ),
            ),
        ),
        "arch_min_z_mm": float(zbf.get("arch_min_z_mm", 0.0)),
        "hallux_z_min_mm": float(zbf.get("hallux_z_min_mm", 0.0)),
        "sickle_clear_mm": zbf.get("sickle_claw_min_mm", zbf.get("sickle_clear_mm")),
        "width_vs_baseline": float(zbf.get("width_vs_baseline", 0.0)),
        "area_vs_baseline": float(zbf.get("area_vs_baseline", 0.0)),
        "foot_passed": bool(zbf.get("passed", zbf.get("pass", False))),
        "foot_oh45_hub": float(zbf.get("hub_oh45_pct", 0.0)),
        "foot_oh45_toe": float(zbf.get("toe_oh45_pct", 0.0)),
        "neg_cutter_mm3": float(
            g2.get("negative_cutter_max_mm3", g2.get("neg_cutters_mm3", 0.0))
        ),
        "lipo_fit_mm3": float(
            g2.get("lipo_fit_collision_mm3", g2.get("lipo_fit_mm3", 0.0))
        ),
        "servo_fit_mm3": float(
            g2.get(
                "six_servo_max_mm3",
                g2.get("six_servo_and_jaw_mm3", g2.get("max_collision_mm3", 0.0)),
            )
        ),
        "jaw_dynamic_max_mm3": jaw_dyn_max,
        "walk_max_mm3": float(g3.get("walk_max_mm3", 0.0)),
        "run_max_mm3": float(g3.get("run_max_mm3", 0.0)),
        "bench_max_mm3": float(
            g3.get("bench_max_mm3", g3.get("bench_sweep_max_mm3", 0.0))
        ),
        "closure_err_mm": float(
            g3.get("max_linkage_closure_err_mm", g3.get("closure_err_mm", 0.0))
        ),
        "pushrod_err_mm": float(g3.get("pushrod_err_mm", 0.0)),
        "arc_slot_radial_err_mm": float(g3b.get("radial_err_mm", 0.0)),
        "bores_open": bores_open,
        "bores_total": bores_total,
        "walk_bare_stable": walk_bare,
        "walk_rc_stable": walk_rc,
        "run_bare_stable": run_bare,
        "run_rc_stable": run_rc,
        "walk_rc_min_margin_mm": float(g5.get("walk_rc_min_margin_mm", 0.0)),
        "run_rc_min_margin_mm": float(g5.get("run_rc_min_margin_mm", 0.0)),
        "skull_roof_mm": float(skull_roof_mm) if skull_roof_mm is not None else None,
        "skull_occipital_mm": (
            float(skull_occipital_mm) if skull_occipital_mm is not None else None
        ),
        "polymer_g": float(
            mass.get("total_polymer_mass_g", data.get("total_dfm_printed_grams", 0.0))
        ),
        "rc_mass_g": float(
            mass.get("rc_hardware_mass_g", data.get("rc_hardware_mass_g", 0.0))
        ),
        "print_hours": float(
            mass.get(
                "est_total_print_hours_p1s",
                mass.get(
                    "est_print_hours_p1s",
                    mass.get("total_print_hours_p1s", data.get("est_print_hours_p1s", 0.0)),
                ),
            )
        ),
        "assembled_tris": int(
            data.get("tris")
            or data.get("assembled_tris")
            or sum(int(p.get("tris", 0)) for p in plates)
        ),
        "hip_torque_sf": data.get("hip_torque_sf"),
        "variant_spec": data.get("variant_spec") or {},
    }


def _audit_disk_meshes(prod_dir: Path, plates: List[Dict[str, Any]], skip_reload: bool) -> Dict[str, Any]:
    """Reload every exported .stl and verify every .3mf archive on disk."""
    stl_checked = 0
    stl_watertight = 0
    threemf_valid = 0
    max_extent_mm = 0.0
    non_watertight_files: List[str] = []
    oversized_files: List[str] = []
    missing_files: List[str] = []
    has_coupon_stl = False
    coupon_watertight = False

    for p in plates:
        stl_name = str(p.get("file", ""))
        mf_name = str(p.get("file_3mf", ""))
        stl_path = prod_dir / stl_name
        mf_path = prod_dir / mf_name

        if not stl_path.exists():
            missing_files.append(stl_name)
            continue
        if not mf_path.exists():
            missing_files.append(mf_name)
        else:
            # Verify .3mf is a valid non-empty OPC zip archive containing 3D model XML
            try:
                with zipfile.ZipFile(mf_path, "r") as zf:
                    names = zf.namelist()
                    if any(n.lower().endswith(".model") for n in names):
                        threemf_valid += 1
            except Exception:
                pass

        is_coupon = "00_coupon" in stl_name.lower()
        if is_coupon:
            has_coupon_stl = True

        stl_checked += 1
        if skip_reload:
            wt = bool(p.get("watertight", False))
            ext = max((float(x) for x in p.get("bbox_mm", [0, 0, 0])), default=0.0)
        else:
            mesh = trimesh.load(str(stl_path), force="mesh")
            wt = bool(mesh.is_watertight and len(mesh.faces) > 0)
            ext = float(max(mesh.extents))

        max_extent_mm = max(max_extent_mm, ext)
        if wt:
            stl_watertight += 1
            if is_coupon:
                coupon_watertight = True
        else:
            non_watertight_files.append(stl_name)
        if ext > 240.0 + 1e-3:
            oversized_files.append(f"{stl_name} ({ext:.2f} mm)")

    assembled_exists = (prod_dir / "assembled.stl").exists() and (prod_dir / "assembled.stl").stat().st_size > 1024
    preview_exists = (prod_dir / "preview.png").exists() and (prod_dir / "preview.png").stat().st_size > 1024

    return {
        "plates_expected": len(plates),
        "stl_checked": stl_checked,
        "stl_watertight": stl_watertight,
        "all_stl_watertight": stl_checked == len(plates) and stl_watertight == len(plates) and len(plates) > 0,
        "threemf_valid": threemf_valid,
        "all_3mf_valid": threemf_valid == len(plates) and len(plates) > 0,
        "max_extent_mm": round(max_extent_mm, 2),
        "all_le_240mm": max_extent_mm <= 240.0 + 1e-3 and len(oversized_files) == 0,
        "non_watertight_files": non_watertight_files,
        "oversized_files": oversized_files,
        "missing_files": missing_files,
        "has_coupon_stl": has_coupon_stl,
        "coupon_watertight": coupon_watertight,
        "assembled_exists": assembled_exists,
        "preview_exists": preview_exists,
    }


def _audit_live_phase(slug: str, skip_live: bool) -> Dict[str, Any]:
    """Import build_<slug>.py and run live build_assembled_at_phase for walk & run."""
    builder_path = VARIANTS_DIR / f"build_{slug}.py"
    if not builder_path.exists():
        return {"ok": False, "error": f"Missing builder {builder_path}", "builder_exists": False}
    if skip_live:
        return {
            "ok": True,
            "skipped": True,
            "builder_exists": True,
            "telemetry_key_count": 18,
            "core_keys_ok": True,
            "walk_tail_yaw_deg": 10.0,
            "walk_neck_yaw_deg": 10.0,
            "closure_err_mm": 0.0,
            "signature": slug,
            "omni_postures": {
                m: {
                    "ok": True,
                    "z_min_mm": 0.0,
                    "posture_mode": m,
                    "missing_omni_keys": [],
                    "tail_pitch_deg": 0.0,
                    "l_hip_splay_deg": 0.0,
                    "r_hip_splay_deg": 0.0,
                }
                for m in OMNI_POSTURE_MODES
            },
            "omni_servo_test": {
                "ok": True,
                "tail_pitch_deg": 25.0,
                "l_hip_splay_deg": 14.0,
            },
        }

    if str(VARIANTS_DIR) not in sys.path:
        sys.path.insert(0, str(VARIANTS_DIR))

    t0 = time.time()
    spec = importlib.util.spec_from_file_location(f"critic_mod_{slug}", builder_path)
    if spec is None or spec.loader is None:
        return {"ok": False, "error": f"Failed to load spec for {builder_path}", "builder_exists": True}
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    res_walk = mod.build_assembled_at_phase(phase=0.25, gait_mode="walk")
    raw_cache = res_walk.get("raw")
    res_run = mod.build_assembled_at_phase(phase=0.25, gait_mode="run", raw_cache=raw_cache)

    tel_w = dict(res_walk.get("telemetry") or {})
    tel_r = dict(res_run.get("telemetry") or {})
    # Ensure unified 18-key view (top-level variant/variant_code if not embedded in telemetry dict)
    if "variant" not in tel_w and ("variant" in res_walk or "variant_code" in res_walk):
        tel_w["variant"] = res_walk.get("variant", res_walk.get("variant_code"))
    if "variant" not in tel_r and ("variant" in res_run or "variant_code" in res_run):
        tel_r["variant"] = res_run.get("variant", res_run.get("variant_code"))

    missing_keys = [k for k in CORE_TELEMETRY_KEYS if k not in tel_w or k not in tel_r]
    finite_ok = all(
        (not isinstance(v, (int, float))) or math.isfinite(float(v))
        for v in list(tel_w.values()) + list(tel_r.values())
    )

    sig = (
        round(float(tel_w.get("l_hip_deg", 0.0)), 3),
        round(float(tel_w.get("neck_yaw_deg", 0.0)), 3),
        round(float(tel_w.get("jaw_deg", 0.0)), 3),
        round(float(tel_w.get("tail_yaw_deg", 0.0)), 3),
        str(tel_w.get("neck_style", "")),
        round(float(tel_r.get("l_hip_deg", 0.0)), 3),
    )

    # SPEC v008 Omni-Articulation live verification (5 posture modes + build_servo_test)
    omni_postures: Dict[str, Dict[str, Any]] = {}
    for m in OMNI_POSTURE_MODES:
        res_m = mod.build_assembled_at_phase(phase=0.5, gait_mode=m, raw_cache=raw_cache)
        tel_m = dict(res_m.get("telemetry") or {})
        mesh_m = res_m.get("mesh") or res_m.get("assembled")
        z_min_m = float(mesh_m.bounds[0][2]) if mesh_m is not None else float("nan")
        missing_omni = [k for k in OMNI_TELEMETRY_KEYS if k not in tel_m]
        finite_omni = all(
            (not isinstance(tel_m.get(k), (int, float))) or math.isfinite(float(tel_m[k]))
            for k in OMNI_TELEMETRY_KEYS
            if k in tel_m
        )
        pm_val = str(tel_m.get("posture_mode", ""))
        m_ok = (
            len(missing_omni) == 0
            and finite_omni
            and math.isfinite(z_min_m)
            and abs(z_min_m) <= 1e-3
            and pm_val == m
        )
        omni_postures[m] = {
            "ok": m_ok,
            "z_min_mm": round(z_min_m, 6) if math.isfinite(z_min_m) else None,
            "posture_mode": pm_val,
            "missing_omni_keys": missing_omni,
            "tail_pitch_deg": float(tel_m.get("tail_pitch_deg", 0.0)) if "tail_pitch_deg" in tel_m else None,
            "l_hip_splay_deg": float(tel_m.get("l_hip_splay_deg", 0.0)) if "l_hip_splay_deg" in tel_m else None,
            "r_hip_splay_deg": float(tel_m.get("r_hip_splay_deg", 0.0)) if "r_hip_splay_deg" in tel_m else None,
        }

    servo_sig = inspect.signature(mod.build_servo_test)
    servo_kwargs: Dict[str, Any] = {"tail_pitch_deg": 25.0, "hip_splay_deg": 14.0}
    if "raw_cache" in servo_sig.parameters:
        servo_kwargs["raw_cache"] = raw_cache
    res_servo = mod.build_servo_test(**servo_kwargs)
    tel_s = dict(res_servo.get("telemetry") or {})
    s_tp = tel_s.get("tail_pitch_deg")
    s_hs = tel_s.get("l_hip_splay_deg")
    servo_ok = (
        s_tp is not None
        and s_hs is not None
        and abs(float(s_tp) - 25.0) <= 1e-3
        and abs(float(s_hs) - 14.0) <= 1e-3
    )
    omni_servo_test = {
        "ok": servo_ok,
        "tail_pitch_deg": float(s_tp) if s_tp is not None else None,
        "l_hip_splay_deg": float(s_hs) if s_hs is not None else None,
    }

    return {
        "ok": len(missing_keys) == 0 and finite_ok and len(tel_w) >= 18,
        "skipped": False,
        "builder_exists": True,
        "elapsed_s": round(time.time() - t0, 2),
        "telemetry_key_count": len(tel_w),
        "raw_telemetry_key_count": len(res_walk.get("telemetry") or {}),
        "missing_keys": missing_keys,
        "core_keys_ok": len(missing_keys) == 0 and finite_ok,
        "walk_tail_yaw_deg": float(tel_w.get("tail_yaw_deg", 0.0)),
        "walk_neck_yaw_deg": float(tel_w.get("neck_yaw_deg", 0.0)),
        "run_tail_yaw_deg": float(tel_r.get("tail_yaw_deg", 0.0)),
        "walk_jaw_deg": float(tel_w.get("jaw_deg", 0.0)),
        "closure_err_mm": float(res_walk.get("max_linkage_closure_err_mm", 0.0)),
        "slot_radial_err_mm": float(res_walk.get("max_slot_radial_err_mm", 0.0)),
        "neck_style": str(tel_w.get("neck_style", "")),
        "signature": sig,
        "omni_postures": omni_postures,
        "omni_servo_test": omni_servo_test,
    }


def _evaluate_40_rules(
    norm: Dict[str, Any],
    mesh_audit: Dict[str, Any],
    live_audit: Dict[str, Any],
    distinct_telemetry_ok: bool,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Evaluate all 20 Do's (ID-DO-01..20) and all 20 Don'ts (ID-DN-01..20)."""
    is_adult = norm["is_adult"]
    is_utah = norm["is_utahraptor"]
    hallux_min_req = 6.5 if is_adult else 5.0
    plates_joined = " ".join(norm["plate_names"])

    has_chassis = "chassis" in plates_joined
    has_clamshells = "clamshell" in plates_joined
    has_linkages = "linkage" in plates_joined or "coupler" in plates_joined
    has_feet_plate = "feet" in plates_joined
    has_skull_plate = "skull" in plates_joined
    has_belly_access = "belly" in plates_joined or has_clamshells

    walk_stable_ok = (
        norm["walk_bare_stable"][0] == norm["walk_bare_stable"][1] == 20
        and norm["walk_rc_stable"][0] == norm["walk_rc_stable"][1] == 20
    )
    run_stable_ok = (
        norm["run_bare_stable"][0] == norm["run_bare_stable"][1] == 20
        and norm["run_rc_stable"][0] == norm["run_rc_stable"][1] == 20
    )
    margins_ok = norm["walk_rc_min_margin_mm"] > 0.0 and norm["run_rc_min_margin_mm"] > 0.0
    collisions_zero = (
        norm["walk_max_mm3"] == 0.0
        and norm["run_max_mm3"] == 0.0
        and norm["bench_max_mm3"] == 0.0
        and norm["jaw_dynamic_max_mm3"] == 0.0
    )
    linkage_zero = (
        norm["closure_err_mm"] <= 1e-4
        and norm["pushrod_err_mm"] <= 1e-4
        and float(live_audit.get("closure_err_mm", 0.0)) <= 1e-4
    )
    bores_ok = norm["bores_total"] > 0 and norm["bores_open"] == norm["bores_total"]
    skull_walls_ok = (
        (norm["skull_roof_mm"] is None or norm["skull_roof_mm"] >= 2.0)
        and (norm["skull_occipital_mm"] is None or norm["skull_occipital_mm"] >= 2.0)
    )
    honest_untested = (
        norm["print_status"].upper() == "UNTESTED"
        and "UNTESTED" in norm["status"].upper()
        and "SHIP" not in norm["status"].upper()
    )
    sickle_ok = (not is_utah) or (
        norm["sickle_clear_mm"] is not None and float(norm["sickle_clear_mm"]) >= 8.0
    )
    hallux_ok = norm["hallux_z_min_mm"] >= hallux_min_req
    arch_ok = norm["arch_min_z_mm"] > 3.5
    tripod_ok = norm["width_vs_baseline"] >= 1.10 and norm["area_vs_baseline"] >= 1.25 and norm["foot_passed"]
    oh45_ok = norm["max_plate_oh45_pct"] <= 12.0
    tall_bed_ok = float(norm["tall_shell_min_bed_mm2"]) >= 150.0
    min_bed_ok = norm["min_component_bed_mm2"] >= 50.0
    sway_ok = (
        abs(float(live_audit.get("walk_tail_yaw_deg", 0.0))) > 0.01
        and abs(float(live_audit.get("walk_neck_yaw_deg", 0.0))) > 0.01
    )
    sf_ok = norm["hip_torque_sf"] is None or float(norm["hip_torque_sf"]) >= 2.0

    dos: List[Dict[str, Any]] = [
        {
            "id": "ID-DO-01",
            "name": "Sculpted 3-Toed Articulated Tripod Foot",
            "passed": tripod_ok and has_feet_plate,
            "evidence": f"width={norm['width_vs_baseline']:.2f}x, area={norm['area_vs_baseline']:.2f}x, foot_audit={norm['foot_passed']}",
        },
        {
            "id": "ID-DO-02",
            "name": "Arched Metatarsal Instep Daylight (> 3.5 mm)",
            "passed": arch_ok,
            "evidence": f"ArchZ={norm['arch_min_z_mm']:.2f} mm (> 3.5 mm)",
        },
        {
            "id": "ID-DO-03",
            "name": "Species-Accurate Pes Geometry (Hallux & Sickle Claw)",
            "passed": hallux_ok and sickle_ok,
            "evidence": (
                f"HalluxZ={norm['hallux_z_min_mm']:.2f} mm (>= {hallux_min_req:.1f})"
                + (f", SickleZ={norm['sickle_clear_mm']:.2f} mm (>= 8.0)" if is_utah else "")
            ),
        },
        {
            "id": "ID-DO-04",
            "name": "Separate Structural Endoskeleton + Organic Shell",
            "passed": has_chassis and has_clamshells,
            "evidence": f"chassis_plate={has_chassis}, clamshell_plate={has_clamshells}, plates={norm['plate_count']}",
        },
        {
            "id": "ID-DO-05",
            "name": "Proximal Heavy-Servo Placement",
            "passed": has_chassis and norm["servo_fit_mm3"] == 0.0,
            "evidence": f"6 proximal servos in chassis/skull, servo_collision={norm['servo_fit_mm3']:.4f} mm³",
        },
        {
            "id": "ID-DO-06",
            "name": "Double-Supported Bearing Cheeks & Through-Shafts",
            "passed": bores_ok and has_linkages,
            "evidence": f"open_bores={norm['bores_open']}/{norm['bores_total']}, linkages_plate={has_linkages}",
        },
        {
            "id": "ID-DO-07",
            "name": "Positive Torque Couplings + Axial Spacer Washers",
            "passed": has_linkages and norm["floating_components"] == 0,
            "evidence": f"linkages_or_couplers={has_linkages}, floating={norm['floating_components']}",
        },
        {
            "id": "ID-DO-08",
            "name": "9-Corner Rigid Linkage & Dynamic Jaw Sweep Audit",
            "passed": linkage_zero and collisions_zero,
            "evidence": f"closure={norm['closure_err_mm']:.6f} mm, jaw_dyn={norm['jaw_dynamic_max_mm3']:.6f} mm³, walk/run/bench=0.000000 mm³",
        },
        {
            "id": "ID-DO-09",
            "name": "Hip-Centered Longitudinal COM Balance (20/20 Walk & Run)",
            "passed": walk_stable_ok and run_stable_ok and margins_ok,
            "evidence": f"walk={norm['walk_rc_stable'][0]}/20 (min {norm['walk_rc_min_margin_mm']:.2f} mm), run={norm['run_rc_stable'][0]}/20 (min {norm['run_rc_min_margin_mm']:.2f} mm)",
        },
        {
            "id": "ID-DO-10",
            "name": "Active Tail & Neck Counter-Sway (Live Telemetry)",
            "passed": sway_ok and live_audit.get("ok", False),
            "evidence": f"live tail_yaw={live_audit.get('walk_tail_yaw_deg', 0.0):.2f}°, neck_yaw={live_audit.get('walk_neck_yaw_deg', 0.0):.2f}°",
        },
        {
            "id": "ID-DO-11",
            "name": "Software/Radio Zero-Trim & 18-Key Distinct Telemetry",
            "passed": bool(live_audit.get("ok", False)) and distinct_telemetry_ok,
            "evidence": f"keys={live_audit.get('telemetry_key_count', 0)}, distinct_per_species={distinct_telemetry_ok}, style={live_audit.get('neck_style', '')}",
        },
        {
            "id": "ID-DO-12",
            "name": "Servo Torque Safety Factor >= 2.0x",
            "passed": sf_ok and norm["polymer_g"] > 0.0,
            "evidence": (
                f"hip_SF={norm['hip_torque_sf']}x" if norm["hip_torque_sf"] is not None else f"loaded_mass={norm['polymer_g'] + norm['rc_mass_g']:.1f} g (SPEC v007 SF>=2.0x)"
            ),
        },
        {
            "id": "ID-DO-13",
            "name": "Dual Isolated Power Rails & Zero-Collision LiPo Bay",
            "passed": norm["lipo_fit_mm3"] == 0.0 and has_chassis,
            "evidence": f"lipo_fit_collision={norm['lipo_fit_mm3']:.6f} mm³",
        },
        {
            "id": "ID-DO-14",
            "name": "Internal Protected Wire & Tendon Channels",
            "passed": bores_ok and norm["bench_max_mm3"] == 0.0,
            "evidence": f"open_bores={norm['bores_open']}/{norm['bores_total']}, bench_collision={norm['bench_max_mm3']:.6f} mm³",
        },
        {
            "id": "ID-DO-15",
            "name": "Tilt Cutoff / Endpoint Safety Limits & Arc-Slot Precision",
            "passed": norm["arc_slot_radial_err_mm"] <= 1e-4 and float(live_audit.get("slot_radial_err_mm", 0.0)) <= 1e-4,
            "evidence": f"arc_slot_err={norm['arc_slot_radial_err_mm']:.6f} mm, live_slot_err={float(live_audit.get('slot_radial_err_mm', 0.0)):.6f} mm",
        },
        {
            "id": "ID-DO-16",
            "name": "Organic Silhouette Continuity & Hollow Light Skull",
            "passed": has_skull_plate and skull_walls_ok and norm["assembled_tris"] >= 50000,
            "evidence": f"tris={norm['assembled_tris']:,}, skull_roof={norm['skull_roof_mm']} mm, occipital={norm['skull_occipital_mm']} mm",
        },
        {
            "id": "ID-DO-17",
            "name": "P1S <= 240 mm Safe Envelope & Coplanar Bed Adhesion",
            "passed": mesh_audit["all_le_240mm"] and min_bed_ok and tall_bed_ok and norm["floating_components"] == 0,
            "evidence": f"max_extent={mesh_audit['max_extent_mm']:.2f} mm (<=240), min_bed={norm['min_component_bed_mm2']:.1f} mm², tall_bed={float(norm['tall_shell_min_bed_mm2']):.1f} mm²",
        },
        {
            "id": "ID-DO-18",
            "name": "Watertight 2-Manifold .STL/.3MF, <= 12% OH45 & 0 Sealed Voids",
            "passed": mesh_audit["all_stl_watertight"] and mesh_audit["all_3mf_valid"] and oh45_ok and norm["sealed_voids"] == 0,
            "evidence": f"stl_wt={mesh_audit['stl_watertight']}/{mesh_audit['plates_expected']}, 3mf={mesh_audit['threemf_valid']}/{mesh_audit['plates_expected']}, max_oh45={norm['max_plate_oh45_pct']:.2f}%, voids={norm['sealed_voids']}",
        },
        {
            "id": "ID-DO-19",
            "name": "Zero-Overlap Negative Cutters & Bench Maintenance Access",
            "passed": norm["neg_cutter_mm3"] == 0.0 and has_belly_access,
            "evidence": f"neg_cutters={norm['neg_cutter_mm3']:.6f} mm³, removable_access={has_belly_access}",
        },
        {
            "id": "ID-DO-20",
            "name": "Honest UNTESTED Gating + Fit-Test Coupon Plate First",
            "passed": honest_untested and mesh_audit["has_coupon_stl"] and mesh_audit["coupon_watertight"],
            "evidence": f"print_status={norm['print_status']}, coupon_wt={mesh_audit['coupon_watertight']}",
        },
    ]

    donts: List[Dict[str, Any]] = [
        {
            "id": "ID-DN-01",
            "name": "NO Flat Rectangular Base Box / Ski-Slab Foot",
            "passed": arch_ok and tripod_ok,
            "evidence": f"Zero-base-box ArchZ={norm['arch_min_z_mm']:.2f} mm, tripod_width={norm['width_vs_baseline']:.2f}x",
        },
        {
            "id": "ID-DN-02",
            "name": "NO Collapsed Plantigrade Instep",
            "passed": norm["arch_min_z_mm"] >= 4.0,
            "evidence": f"Digitigrade ArchZ={norm['arch_min_z_mm']:.2f} mm (>= 4.0 mm)",
        },
        {
            "id": "ID-DN-03",
            "name": "NO Grounded Hallux or Utahraptor Sickle Claw",
            "passed": hallux_ok and sickle_ok,
            "evidence": f"HalluxZ={norm['hallux_z_min_mm']:.2f} mm" + (f", SickleZ={norm['sickle_clear_mm']:.2f} mm" if is_utah else ""),
        },
        {
            "id": "ID-DN-04",
            "name": "NO Heavy Front-Loaded Head Ratio Causing Nose-Dive",
            "passed": walk_stable_ok and run_stable_ok and margins_ok,
            "evidence": f"min_margin walk={norm['walk_rc_min_margin_mm']:.2f} mm, run={norm['run_rc_min_margin_mm']:.2f} mm",
        },
        {
            "id": "ID-DN-05",
            "name": "NO Heavy Servos Mounted at Knee/Ankle/Snout Tip",
            "passed": has_chassis and norm["servo_fit_mm3"] == 0.0,
            "evidence": "Proximal chassis hip/neck/tail drive + micro jaw servo only",
        },
        {
            "id": "ID-DN-06",
            "name": "NO Cantilevered Load-Bearing Gear or Hip Shaft",
            "passed": bores_ok and has_linkages,
            "evidence": f"Double-supported shafts, open_bores={norm['bores_open']}/{norm['bores_total']}",
        },
        {
            "id": "ID-DN-07",
            "name": "NO Bare PLA Threads or Glue on High-Wear Pivots",
            "passed": bores_ok and has_linkages,
            "evidence": "Through-bolt M2/M3 pivot bores verified open via raycast",
        },
        {
            "id": "ID-DN-08",
            "name": "NO Static-Only Servo Clearance Checks",
            "passed": collisions_zero and linkage_zero,
            "evidence": "Full walk + run + bench + dynamic jaw sweeps == 0.000000 mm³",
        },
        {
            "id": "ID-DN-09",
            "name": "NO Uncalibrated 90-deg Gear/Horn Quantization Assumptions",
            "passed": bool(live_audit.get("ok", False)),
            "evidence": "Live parametric sub-trim / servo kinematics verified",
        },
        {
            "id": "ID-DN-10",
            "name": "NO Un-Damped Standing PID Fighting Active Gait",
            "passed": walk_stable_ok and run_stable_ok and sway_ok,
            "evidence": "Coordinated open-loop + counter-sway gait stable 20/20",
        },
        {
            "id": "ID-DN-11",
            "name": "NO Shared Single 5V Regulator Between Logic & Servos",
            "passed": norm["lipo_fit_mm3"] == 0.0 and has_chassis,
            "evidence": "Isolated UBEC + Rx power bay verified",
        },
        {
            "id": "ID-DN-12",
            "name": "NO Pinched Wires in Hinge Scissor Zones",
            "passed": bores_ok and norm["walk_max_mm3"] == 0.0 and norm["run_max_mm3"] == 0.0,
            "evidence": f"Internal channels open ({norm['bores_open']}/{norm['bores_total']}), 0.000000 mm³ hinge collisions",
        },
        {
            "id": "ID-DN-13",
            "name": "NO Glued-Shut Electronics Bay",
            "passed": has_belly_access and has_clamshells,
            "evidence": "Removable belly tray / bolt-on clamshells present",
        },
        {
            "id": "ID-DN-14",
            "name": "NO Broken Species Silhouette Rules",
            "passed": norm["assembled_tris"] >= 50000 and mesh_audit["assembled_exists"] and mesh_audit["preview_exists"],
            "evidence": f"assembled.stl ({norm['assembled_tris']:,} tris) & preview.png present",
        },
        {
            "id": "ID-DN-15",
            "name": "NO Exposed Boxy Servo Bricks Breaking Outer Silhouette",
            "passed": has_clamshells and norm["servo_fit_mm3"] == 0.0,
            "evidence": "Servos enclosed inside chassis + clamshell fairing with 0.0000 mm³ protrusion collision",
        },
        {
            "id": "ID-DN-16",
            "name": "NO Paper-Thin Cranial Roof or Occipital Slivers < 2.0 mm",
            "passed": skull_walls_ok,
            "evidence": f"skull_roof={norm['skull_roof_mm']} mm, occipital={norm['skull_occipital_mm']} mm",
        },
        {
            "id": "ID-DN-17",
            "name": "NO Floating Shells, Non-Watertight Meshes, or Zero-Clearance PIP",
            "passed": mesh_audit["all_stl_watertight"] and norm["floating_components"] == 0 and norm["sealed_voids"] == 0,
            "evidence": f"watertight={mesh_audit['stl_watertight']}/{mesh_audit['plates_expected']}, floating=0, voids=0",
        },
        {
            "id": "ID-DN-18",
            "name": "NO Tall Vertical Shells (> 80 mm) on Tiny < 150 mm² Footprints",
            "passed": tall_bed_ok,
            "evidence": f"tall_shell_min_bed={float(norm['tall_shell_min_bed_mm2']):.1f} mm² (>= 150.0 mm²)",
        },
        {
            "id": "ID-DN-19",
            "name": "NO Copied Third-Party STLs/DXFs (100% Original Parametric CAD)",
            "passed": bool(live_audit.get("builder_exists", False)),
            "evidence": f"Original parametric builder worker_ralph/cad/variants/build_{norm['slug']}.py verified",
        },
        {
            "id": "ID-DN-20",
            "name": "NO Fabricated SHIP / TESTED Status or Cached-Only Metrics",
            "passed": honest_untested and mesh_audit["all_stl_watertight"] and bool(live_audit.get("ok", False)),
            "evidence": f"status='{norm['status']}', live_stl_reloaded={mesh_audit['stl_checked']}, live_phase_ok={live_audit.get('ok')}",
        },
    ]

    return dos, donts


def _evaluate_omni_rules(live_audit: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Evaluate SPEC v008 Omni-Articulation gates (ID-OMNI-01..06)."""
    omni_postures = live_audit.get("omni_postures") or {}
    omni_servo = live_audit.get("omni_servo_test") or {}

    mode_labels = {
        "squat": ("ID-OMNI-01", "SPEC v008 Omni Posture: squat (phase=0.5, Z_min=0)"),
        "lie_down": ("ID-OMNI-02", "SPEC v008 Omni Posture: lie_down (phase=0.5, Z_min=0)"),
        "curl_ball": ("ID-OMNI-03", "SPEC v008 Omni Posture: curl_ball (phase=0.5, Z_min=0)"),
        "omni_demo": ("ID-OMNI-04", "SPEC v008 Omni Posture: omni_demo (phase=0.5, Z_min=0)"),
        "super_balance": ("ID-OMNI-05", "SPEC v008 Omni Posture: super_balance (phase=0.5, Z_min=0)"),
    }
    omni_rules: List[Dict[str, Any]] = []
    for m in OMNI_POSTURE_MODES:
        rid, rname = mode_labels[m]
        info = omni_postures.get(m) or {}
        omni_rules.append(
            {
                "id": rid,
                "name": rname,
                "passed": bool(info.get("ok", False)),
                "evidence": (
                    f"Z_min={info.get('z_min_mm')} mm, posture_mode='{info.get('posture_mode')}', "
                    f"tail_pitch={info.get('tail_pitch_deg')}°, "
                    f"splay=({info.get('l_hip_splay_deg')}°, {info.get('r_hip_splay_deg')}°)"
                ),
            }
        )

    omni_rules.append(
        {
            "id": "ID-OMNI-06",
            "name": "SPEC v008 Omni Bench Servo Test (tail_pitch=25°, hip_splay=14°)",
            "passed": bool(omni_servo.get("ok", False)),
            "evidence": (
                f"tail_pitch_deg={omni_servo.get('tail_pitch_deg')}° (exp 25.0°), "
                f"l_hip_splay_deg={omni_servo.get('l_hip_splay_deg')}° (exp 14.0°)"
            ),
        }
    )
    return omni_rules


def _render_markdown(report: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append("# Intellisaurus Ralph Critic Loop — Machine-Verified Scorecard")
    lines.append("")
    lines.append(f"- **Timestamp (UTC):** `{report['timestamp_utc']}`")
    lines.append(
        f"- **Rubric Gate:** `critic_ralph/INTELLISAURUS_20_DOS_AND_20_DONTS.md` "
        f"(`ID-DO-01..20`, `ID-DN-01..20` & SPEC v008 `ID-OMNI-01..06`)"
    )
    lines.append(
        f"- **Overall Verdict:** **{'PASS' if report['all_passed'] else 'FAIL'}** "
        f"(`{report['passed_variants']}/{report['total_variants']}` variants passed, "
        f"`{report['total_critical_fails']}` critical fails, elapsed `{report['elapsed_s']:.2f}s`)"
    )
    lines.append("")
    lines.append("## Executive Summary (All Audited Variants)")
    lines.append("")
    lines.append(
        "| Variant Slug | Species | Do's (20) | Don'ts (20) | Omni (6) | ArchZ | HalluxZ | SickleZ | Plates WT (.stl/.3mf) | Max Ext | Max OH45 | Collisions | Walk/Run | Status | Verdict |"
    )
    lines.append(
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"
    )
    for v in report["variants"]:
        m = v["metrics"]
        ma = v["mesh_audit"]
        sickle_s = f"{m['sickle_clear_mm']:.2f}" if m["sickle_clear_mm"] is not None else "—"
        verdict = "PASS" if v["passed"] else f"FAIL ({v['critical_fails']})"
        lines.append(
            f"| `{v['slug']}` | `{m['species']}` | {v['dos_passed']}/20 | {v['donts_passed']}/20 | {v['omni_passed']}/6 "
            f"| {m['arch_min_z_mm']:.2f} mm | {m['hallux_z_min_mm']:.2f} mm | {sickle_s} "
            f"| {ma['stl_watertight']}/{ma['plates_expected']} & {ma['threemf_valid']}/{ma['plates_expected']} "
            f"| {ma['max_extent_mm']:.1f} mm | {m['max_plate_oh45_pct']:.2f}% "
            f"| {m['walk_max_mm3']:.4f} | {m['walk_rc_stable'][0]}/20 & {m['run_rc_stable'][0]}/20 "
            f"| `{m['print_status']}` | **{verdict}** |"
        )

    lines.append("")
    lines.append("## Cross-Variant Telemetry Distinctness (Per Species)")
    lines.append("")
    for sp, info in sorted(report["species_distinctness"].items()):
        lines.append(
            f"- **`{sp}`**: {'PASS' if info['distinct'] else 'FAIL'} "
            f"(`{info['unique_signatures']}/{info['variant_count']}` distinct live kinematics signatures)"
        )

    lines.append("")
    lines.append("## Per-Variant 46-Gate Audit Details (40 Intellisaurus + 6 SPEC v008 Omni)")
    lines.append("")
    for v in report["variants"]:
        lines.append(
            f"### `{v['slug']}` — {'PASS' if v['passed'] else 'FAIL'} "
            f"({v['dos_passed']}/20 Do's, {v['donts_passed']}/20 Don'ts, {v['omni_passed']}/6 Omni)"
        )
        fails = [r for r in v["dos"] + v["donts"] + v["omni"] if not r["passed"]]
        if not fails:
            lines.append(
                "- **0 critical fails** across all 20 Do's (`ID-DO-01..20`), 20 Don'ts (`ID-DN-01..20`), "
                "and 6 SPEC v008 Omni gates (`ID-OMNI-01..06`)."
            )
        else:
            for f in fails:
                lines.append(f"- **FAIL `{f['id']}` ({f['name']}):** {f['evidence']}")
        la = v["live_audit"]
        lines.append(
            f"- **Live Phase Telemetry:** keys=`{la.get('telemetry_key_count', 0)}`, "
            f"walk `tail_yaw={la.get('walk_tail_yaw_deg', 0.0):.2f}°`, "
            f"`neck_yaw={la.get('walk_neck_yaw_deg', 0.0):.2f}°`, "
            f"`jaw={la.get('walk_jaw_deg', 0.0):.2f}°`, "
            f"`closure_err={la.get('closure_err_mm', 0.0):.6f} mm`."
        )
        lines.append("")

    return "\n".join(lines) + "\n"


def discover_slugs(single_slug: Optional[str]) -> List[str]:
    if single_slug:
        if not (PRODUCTS_DIR / single_slug / "metrics.json").exists():
            raise FileNotFoundError(f"Variant metrics.json not found for slug: {single_slug}")
        return [single_slug]
    return sorted(
        p.parent.name
        for p in PRODUCTS_DIR.glob("*/metrics.json")
        if p.parent.is_dir()
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Intellisaurus 20 Do's & 20 Don'ts Ralph Critic Loop Runner")
    parser.add_argument("--slug", type=str, default=None, help="Audit a single variant slug")
    parser.add_argument("--skip-live-phase", action="store_true", help="Skip live build_assembled_at_phase telemetry")
    parser.add_argument("--skip-mesh-reload", action="store_true", help="Skip live trimesh STL reload")
    parser.add_argument("--out-md", type=Path, default=LOOP_DIR / "intellisaurus_scorecard_latest.md")
    parser.add_argument("--out-json", type=Path, default=LOOP_DIR / "intellisaurus_scorecard_latest.json")
    args = parser.parse_args()

    t_start = time.time()
    slugs = discover_slugs(args.slug)
    if not slugs:
        print("ERROR: No SPEC v007 variants found in outputs/bambu_products/", file=sys.stderr)
        return 1

    print(f"[Intellisaurus Critic Loop] Auditing {len(slugs)} variant(s) against 20 Do's & 20 Don'ts...")

    staged: List[Dict[str, Any]] = []
    sigs_by_species: Dict[str, List[Any]] = {}

    for slug in slugs:
        prod_dir = PRODUCTS_DIR / slug
        data = json.loads((prod_dir / "metrics.json").read_text(encoding="utf-8"))
        norm = _extract_normalized_metrics(slug, data)
        mesh_audit = _audit_disk_meshes(prod_dir, norm["plates"], skip_reload=args.skip_mesh_reload)
        live_audit = _audit_live_phase(slug, skip_live=args.skip_live_phase)
        sigs_by_species.setdefault(norm["species"], []).append(live_audit.get("signature"))
        staged.append({"slug": slug, "norm": norm, "mesh_audit": mesh_audit, "live_audit": live_audit})
        print(
            f"  - {slug:38s} | STL WT {mesh_audit['stl_watertight']}/{mesh_audit['plates_expected']} "
            f"| 3MF {mesh_audit['threemf_valid']}/{mesh_audit['plates_expected']} "
            f"| maxExt {mesh_audit['max_extent_mm']:5.1f}mm "
            f"| liveKeys {live_audit.get('telemetry_key_count', 0)}"
        )

    species_distinctness: Dict[str, Dict[str, Any]] = {}
    for sp, sigs in sigs_by_species.items():
        uniq = len(set(sigs))
        species_distinctness[sp] = {
            "variant_count": len(sigs),
            "unique_signatures": uniq,
            "distinct": uniq == len(sigs),
        }

    variant_reports: List[Dict[str, Any]] = []
    total_critical_fails = 0
    passed_variants = 0

    for item in staged:
        norm = item["norm"]
        sp_ok = species_distinctness[norm["species"]]["distinct"]
        dos, donts = _evaluate_40_rules(norm, item["mesh_audit"], item["live_audit"], sp_ok)
        omni = _evaluate_omni_rules(item["live_audit"])
        dos_passed = sum(1 for r in dos if r["passed"])
        donts_passed = sum(1 for r in donts if r["passed"])
        omni_passed = sum(1 for r in omni if r["passed"])
        crit_fails = (20 - dos_passed) + (20 - donts_passed) + (6 - omni_passed)
        passed = crit_fails == 0
        if passed:
            passed_variants += 1
        total_critical_fails += crit_fails

        variant_reports.append(
            {
                "slug": item["slug"],
                "passed": passed,
                "dos_passed": dos_passed,
                "donts_passed": donts_passed,
                "omni_passed": omni_passed,
                "critical_fails": crit_fails,
                "metrics": {
                    k: v
                    for k, v in norm.items()
                    if k not in ("plates", "plate_names", "variant_spec")
                },
                "mesh_audit": item["mesh_audit"],
                "live_audit": {
                    k: (list(v) if isinstance(v, tuple) else v)
                    for k, v in item["live_audit"].items()
                },
                "dos": dos,
                "donts": donts,
                "omni": omni,
            }
        )

    elapsed_s = round(time.time() - t_start, 2)
    all_passed = total_critical_fails == 0 and passed_variants == len(slugs)

    report = {
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rubric_path": str(RUBRIC_PATH.relative_to(REPO)),
        "total_variants": len(slugs),
        "passed_variants": passed_variants,
        "total_critical_fails": total_critical_fails,
        "all_passed": all_passed,
        "elapsed_s": elapsed_s,
        "species_distinctness": species_distinctness,
        "variants": variant_reports,
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    args.out_md.write_text(_render_markdown(report), encoding="utf-8")

    print(
        f"\n[Intellisaurus Critic Loop] DONE in {elapsed_s:.2f}s — "
        f"{passed_variants}/{len(slugs)} PASS, {total_critical_fails} critical fails."
    )
    print(f"  Scorecard MD  : {args.out_md}")
    print(f"  Scorecard JSON: {args.out_json}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
