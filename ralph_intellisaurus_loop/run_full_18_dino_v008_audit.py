#!/usr/bin/env python3
"""
run_full_18_dino_v008_audit.py — Full-Fleet SPEC v008 Omni-Articulation Verification Audit

Programmatically audits ALL 18 dinosaur builds in `3d-design-p1s`:
  - 6 Base Flagships:
      trex_v18_2, trex_baby_hatchling, trex_compact_m1, trex_micro_m2,
      utahraptor_v1_0, allosaurus_v1_0
  - 12 SPEC v007/v008 Variants:
      trex_varA/B/C, baby_varA/B/C, utahraptor_varA/B/C, allosaurus_varA/B/C

For every single one of the 18 builds, verifies:
  1. All 7 animated modes (`walk`, `run`, `squat`, `lie_down`, `curl_ball`,
     `omni_demo`, `super_balance`) at `phase=0.5` build clean finite meshes seated
     at `Z_min == 0.000 mm` with `posture_mode == mode` and `>= 21` telemetry keys
     including `tail_pitch_deg`, `l_hip_splay_deg`, `r_hip_splay_deg`, `posture_mode`.
  2. `curl_ball` compacts total X-length (`bbox_x_curl < bbox_x_walk`) AND widens
     Y-wrap (`bbox_y_curl > bbox_y_walk`).
  3. `lie_down` lowers total Z-height substantially (`bbox_z_lie < bbox_z_walk`).
  4. `build_*_servo_test(..., tail_pitch_deg=28.0, hip_splay_deg=15.0)` returns a
     clean finite mesh seated at `Z_min == 0.000 mm` with `tail_pitch_deg == 28.0`
     and `l_hip_splay_deg == 15.0`.
  5. Writes:
       - `ralph_intellisaurus_loop/full_18_dino_v008_scorecard.md`
       - `ralph_intellisaurus_loop/full_18_dino_v008_scorecard.json`
     and exits `0` iff **18 / 18 PASS** (or all selected builds PASS with `--slug`).
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib
import inspect
import json
import math
import sys
import time
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

REPO = Path(__file__).resolve().parent.parent
CAD_DIR = REPO / "worker_ralph" / "cad"
VARIANTS_DIR = CAD_DIR / "variants"
LOOP_DIR = Path(__file__).resolve().parent

SCORECARD_MD = LOOP_DIR / "full_18_dino_v008_scorecard.md"
SCORECARD_JSON = LOOP_DIR / "full_18_dino_v008_scorecard.json"

ALL_7_MODES: Tuple[str, ...] = (
    "walk",
    "run",
    "squat",
    "lie_down",
    "curl_ball",
    "omni_demo",
    "super_balance",
)

REQUIRED_OMNI_KEYS: Tuple[str, ...] = (
    "tail_pitch_deg",
    "l_hip_splay_deg",
    "r_hip_splay_deg",
    "posture_mode",
)

MIN_TELEMETRY_KEYS = 21
Z_MIN_TOL_MM = 1e-3
SERVO_TAIL_PITCH_TARGET = 28.0
SERVO_HIP_SPLAY_TARGET = 15.0
SERVO_ANGLE_TOL_DEG = 1e-3


@dataclass(frozen=True)
class DinoSpec:
    build_id: str
    group: str
    module_name: str
    pose_fn: str
    servo_fn: str
    raw_fn: Optional[str] = None
    default_params_attr: Optional[str] = None


FLEET_18: Tuple[DinoSpec, ...] = (
    # --- 6 Base Flagships ---
    DinoSpec(
        build_id="trex_v18_2",
        group="Base Flagship",
        module_name="worker_ralph.cad.build_trex_v18_2_organic_sculpt",
        pose_fn="build_trex_v18_2_assembled_at_phase",
        servo_fn="build_trex_v18_2_servo_test",
        raw_fn="_build_v18_2_raw_parts",
        default_params_attr="DEFAULT_V18_2_PARAMS",
    ),
    DinoSpec(
        build_id="trex_baby_hatchling",
        group="Base Flagship",
        module_name="worker_ralph.cad.build_trex_baby_hatchling",
        pose_fn="build_trex_baby_hatchling_assembled_at_phase",
        servo_fn="build_trex_baby_hatchling_servo_test",
        raw_fn="_build_baby_hatchling_raw_parts",
        default_params_attr="DEFAULT_BABY_HATCHLING_PARAMS",
    ),
    DinoSpec(
        build_id="trex_compact_m1",
        group="Base Flagship",
        module_name="worker_ralph.cad.build_trex_compact_m1_65pct",
        pose_fn="build_trex_compact_m1_assembled_at_phase",
        servo_fn="build_trex_compact_m1_servo_test",
        raw_fn="_build_compact_m1_raw_parts",
        default_params_attr="DEFAULT_COMPACT_M1_PARAMS",
    ),
    DinoSpec(
        build_id="trex_micro_m2",
        group="Base Flagship",
        module_name="worker_ralph.cad.build_trex_micro_m2_48pct",
        pose_fn="build_trex_micro_m2_assembled_at_phase",
        servo_fn="build_trex_micro_m2_servo_test",
        raw_fn="_build_micro_m2_raw_parts",
        default_params_attr="DEFAULT_MICRO_M2_PARAMS",
    ),
    DinoSpec(
        build_id="utahraptor_v1_0",
        group="Base Flagship",
        module_name="worker_ralph.cad.build_utahraptor_v1_0",
        pose_fn="build_utahraptor_v1_0_assembled_at_phase",
        servo_fn="build_utahraptor_v1_0_servo_test",
        raw_fn="_build_utahraptor_v1_0_raw_parts",
        default_params_attr="DEFAULT_UTAHRAPTOR_V1_0_PARAMS",
    ),
    DinoSpec(
        build_id="allosaurus_v1_0",
        group="Base Flagship",
        module_name="worker_ralph.cad.build_allosaurus_v1_0",
        pose_fn="build_allosaurus_v1_0_assembled_at_phase",
        servo_fn="build_allosaurus_v1_0_servo_test",
        raw_fn="_build_allosaurus_v1_0_raw_parts",
        default_params_attr="DEFAULT_ALLOSAURUS_V1_0_PARAMS",
    ),
    # --- 12 SPEC v007/v008 Variants ---
    *(
        DinoSpec(
            build_id=slug,
            group="SPEC v007/v008 Variant",
            module_name=f"worker_ralph.cad.variants.build_{slug}",
            pose_fn="build_assembled_at_phase",
            servo_fn="build_servo_test",
            raw_fn="_build_raw_parts",
            default_params_attr="DEFAULT_PARAMS",
        )
        for slug in (
            "trex_varA_tendon_apex",
            "trex_varB_intellisaurus_gimbal",
            "trex_varC_biomech_muscular",
            "baby_varA_cute_tendon",
            "baby_varB_intellisaurus_playful",
            "baby_varC_chubby_biomech",
            "utahraptor_varA_stalker_tendon",
            "utahraptor_varB_intellisaurus_sprint",
            "utahraptor_varC_sickle_biomech",
            "allosaurus_varA_jurassic_tendon",
            "allosaurus_varB_intellisaurus_hatchet",
            "allosaurus_varC_crested_biomech",
        )
    ),
)


def _ensure_sys_path() -> None:
    for p in (str(REPO), str(CAD_DIR), str(VARIANTS_DIR)):
        if p not in sys.path:
            sys.path.insert(0, p)


def _extract_mesh(res: Dict[str, Any]) -> Any:
    return res.get("mesh") if res.get("mesh") is not None else res.get("assembled")


def _check_mesh_clean_finite(mesh: Any) -> Tuple[bool, Dict[str, Any], List[str]]:
    errs: List[str] = []
    if mesh is None:
        return False, {}, ["mesh is None"]

    verts = np.asarray(mesh.vertices)
    faces = np.asarray(mesh.faces)
    if verts.ndim != 2 or verts.shape[0] == 0 or verts.shape[1] != 3:
        errs.append(f"invalid vertices shape {verts.shape}")
    if faces.ndim != 2 or faces.shape[0] == 0 or faces.shape[1] != 3:
        errs.append(f"invalid faces shape {faces.shape}")
    if errs:
        return False, {}, errs

    verts_finite = bool(np.all(np.isfinite(verts)))
    if not verts_finite:
        errs.append("non-finite vertex coordinates")

    bounds = np.asarray(mesh.bounds, dtype=float)
    bounds_finite = bool(bounds.shape == (2, 3) and np.all(np.isfinite(bounds)))
    if not bounds_finite:
        errs.append("non-finite mesh bounds")
        return False, {"vertices": int(verts.shape[0]), "faces": int(faces.shape[0])}, errs

    extents = bounds[1] - bounds[0]
    z_min = float(bounds[0][2])
    if any(float(e) <= 0.0 for e in extents):
        errs.append(f"degenerate bbox extents {extents.tolist()}")

    info = {
        "vertices": int(verts.shape[0]),
        "faces": int(faces.shape[0]),
        "z_min_mm": round(z_min, 6),
        "bbox_x_mm": round(float(extents[0]), 3),
        "bbox_y_mm": round(float(extents[1]), 3),
        "bbox_z_mm": round(float(extents[2]), 3),
    }
    return len(errs) == 0, info, errs


def _build_raw_cache(mod: Any, spec: DinoSpec) -> Any:
    if spec.raw_fn and spec.default_params_attr:
        raw_fn = getattr(mod, spec.raw_fn, None)
        def_params = getattr(mod, spec.default_params_attr, None)
        if callable(raw_fn) and isinstance(def_params, dict):
            return raw_fn(dict(def_params))
    return None


def audit_single_dino(spec: DinoSpec) -> Dict[str, Any]:
    t0 = time.perf_counter()
    failures: List[str] = []
    modes_report: Dict[str, Dict[str, Any]] = {}
    servo_report: Dict[str, Any] = {}
    morph_report: Dict[str, Any] = {}

    try:
        mod = importlib.import_module(spec.module_name)
        pose_fn = getattr(mod, spec.pose_fn)
        servo_fn = getattr(mod, spec.servo_fn)
    except Exception as exc:
        elapsed = round(time.perf_counter() - t0, 2)
        return {
            "build_id": spec.build_id,
            "group": spec.group,
            "module": spec.module_name,
            "passed": False,
            "elapsed_s": elapsed,
            "failures": [f"import/lookup failed: {exc}"],
            "traceback": traceback.format_exc(),
            "modes": {},
            "morphology": {},
            "servo_test": {},
        }

    try:
        raw_cache = _build_raw_cache(mod, spec)
    except Exception:
        raw_cache = None

    pose_params = inspect.signature(pose_fn).parameters
    servo_params = inspect.signature(servo_fn).parameters

    # 1. Audit all 7 animated modes at phase=0.5
    for mode in ALL_7_MODES:
        mode_errs: List[str] = []
        kwargs: Dict[str, Any] = {"phase": 0.5, "gait_mode": mode}
        if "scale" in pose_params:
            kwargs["scale"] = 1.0
        if raw_cache is not None and "raw_cache" in pose_params:
            kwargs["raw_cache"] = raw_cache

        try:
            res = pose_fn(**kwargs)
            if raw_cache is None and isinstance(res, dict) and res.get("raw") is not None:
                raw_cache = res.get("raw")
        except Exception as exc:
            mode_errs.append(f"build raised {type(exc).__name__}: {exc}")
            modes_report[mode] = {"passed": False, "errors": mode_errs}
            failures.append(f"mode={mode}: {mode_errs[0]}")
            continue

        mesh = _extract_mesh(res)
        mesh_ok, mesh_info, mesh_errs = _check_mesh_clean_finite(mesh)
        mode_errs.extend(mesh_errs)

        z_min = mesh_info.get("z_min_mm")
        if z_min is None or abs(z_min) > Z_MIN_TOL_MM:
            mode_errs.append(f"Z_min={z_min} mm != 0.000 mm (tol {Z_MIN_TOL_MM})")

        telem = dict(res.get("telemetry") or {})
        telem_count = len(telem)
        if telem_count < MIN_TELEMETRY_KEYS:
            mode_errs.append(f"telemetry keys {telem_count} < {MIN_TELEMETRY_KEYS}")

        missing_omni = [k for k in REQUIRED_OMNI_KEYS if k not in telem]
        if missing_omni:
            mode_errs.append(f"missing telemetry keys: {missing_omni}")

        for k in REQUIRED_OMNI_KEYS:
            if k in telem and isinstance(telem[k], (int, float)):
                if not math.isfinite(float(telem[k])):
                    mode_errs.append(f"non-finite telemetry {k}={telem[k]}")

        pm_val = str(telem.get("posture_mode", ""))
        if pm_val != mode:
            mode_errs.append(f"posture_mode='{pm_val}' != '{mode}'")

        mode_passed = mesh_ok and len(mode_errs) == 0
        if not mode_passed:
            failures.append(f"mode={mode}: " + "; ".join(mode_errs))

        modes_report[mode] = {
            "passed": mode_passed,
            "errors": mode_errs,
            "telemetry_key_count": telem_count,
            "posture_mode": pm_val,
            "tail_pitch_deg": round(float(telem["tail_pitch_deg"]), 3) if "tail_pitch_deg" in telem else None,
            "l_hip_splay_deg": round(float(telem["l_hip_splay_deg"]), 3) if "l_hip_splay_deg" in telem else None,
            "r_hip_splay_deg": round(float(telem["r_hip_splay_deg"]), 3) if "r_hip_splay_deg" in telem else None,
            **mesh_info,
        }

    # 2 & 3. Cross-mode morphology invariants (curl_ball & lie_down vs walk)
    walk_m = modes_report.get("walk", {})
    curl_m = modes_report.get("curl_ball", {})
    lie_m = modes_report.get("lie_down", {})

    bx_walk = walk_m.get("bbox_x_mm")
    by_walk = walk_m.get("bbox_y_mm")
    bz_walk = walk_m.get("bbox_z_mm")
    bx_curl = curl_m.get("bbox_x_mm")
    by_curl = curl_m.get("bbox_y_mm")
    bz_lie = lie_m.get("bbox_z_mm")

    curl_x_ok = bx_walk is not None and bx_curl is not None and bx_curl < bx_walk
    curl_y_ok = by_walk is not None and by_curl is not None and by_curl > by_walk
    lie_z_ok = bz_walk is not None and bz_lie is not None and bz_lie < bz_walk

    if not curl_x_ok:
        failures.append(f"curl_ball X-compact failed: curl={bx_curl} vs walk={bx_walk}")
    if not curl_y_ok:
        failures.append(f"curl_ball Y-wrap widen failed: curl={by_curl} vs walk={by_walk}")
    if not lie_z_ok:
        failures.append(f"lie_down Z-lower failed: lie={bz_lie} vs walk={bz_walk}")

    morph_report = {
        "curl_x_compacts": curl_x_ok,
        "curl_y_widens": curl_y_ok,
        "lie_z_lowers": lie_z_ok,
        "bbox_x_walk_mm": bx_walk,
        "bbox_x_curl_mm": bx_curl,
        "curl_dx_mm": round(bx_curl - bx_walk, 3) if (bx_curl is not None and bx_walk is not None) else None,
        "bbox_y_walk_mm": by_walk,
        "bbox_y_curl_mm": by_curl,
        "curl_dy_mm": round(by_curl - by_walk, 3) if (by_curl is not None and by_walk is not None) else None,
        "bbox_z_walk_mm": bz_walk,
        "bbox_z_lie_mm": bz_lie,
        "lie_dz_mm": round(bz_lie - bz_walk, 3) if (bz_lie is not None and bz_walk is not None) else None,
    }

    # 4. Servo test bench verification
    servo_errs: List[str] = []
    servo_kwargs: Dict[str, Any] = {
        "tail_pitch_deg": SERVO_TAIL_PITCH_TARGET,
        "hip_splay_deg": SERVO_HIP_SPLAY_TARGET,
    }
    if raw_cache is not None and "raw_cache" in servo_params:
        servo_kwargs["raw_cache"] = raw_cache

    try:
        res_s = servo_fn(**servo_kwargs)
        mesh_s = _extract_mesh(res_s)
        s_mesh_ok, s_mesh_info, s_mesh_errs = _check_mesh_clean_finite(mesh_s)
        servo_errs.extend(s_mesh_errs)

        s_z_min = s_mesh_info.get("z_min_mm")
        if s_z_min is None or abs(s_z_min) > Z_MIN_TOL_MM:
            servo_errs.append(f"servo Z_min={s_z_min} mm != 0.000 mm")

        tel_s = dict(res_s.get("telemetry") or {})
        tp_val = tel_s.get("tail_pitch_deg")
        hs_val = tel_s.get("l_hip_splay_deg")

        if tp_val is None or abs(float(tp_val) - SERVO_TAIL_PITCH_TARGET) > SERVO_ANGLE_TOL_DEG:
            servo_errs.append(f"tail_pitch_deg={tp_val} != {SERVO_TAIL_PITCH_TARGET}")
        if hs_val is None or abs(float(hs_val) - SERVO_HIP_SPLAY_TARGET) > SERVO_ANGLE_TOL_DEG:
            servo_errs.append(f"l_hip_splay_deg={hs_val} != {SERVO_HIP_SPLAY_TARGET}")

        servo_passed = s_mesh_ok and len(servo_errs) == 0
        if not servo_passed:
            failures.append("servo_test: " + "; ".join(servo_errs))

        servo_report = {
            "passed": servo_passed,
            "errors": servo_errs,
            "tail_pitch_deg": round(float(tp_val), 3) if tp_val is not None else None,
            "l_hip_splay_deg": round(float(hs_val), 3) if hs_val is not None else None,
            "telemetry_key_count": len(tel_s),
            **s_mesh_info,
        }
    except Exception as exc:
        err_msg = f"servo_test raised {type(exc).__name__}: {exc}"
        failures.append(err_msg)
        servo_report = {"passed": False, "errors": [err_msg]}

    elapsed = round(time.perf_counter() - t0, 2)
    passed = len(failures) == 0
    return {
        "build_id": spec.build_id,
        "group": spec.group,
        "module": spec.module_name,
        "passed": passed,
        "elapsed_s": elapsed,
        "modes_passed": sum(1 for m in ALL_7_MODES if modes_report.get(m, {}).get("passed")),
        "modes_total": len(ALL_7_MODES),
        "min_telemetry_keys": min(
            (modes_report[m].get("telemetry_key_count", 0) for m in ALL_7_MODES if m in modes_report),
            default=0,
        ),
        "max_abs_z_min_mm": round(
            max(
                [abs(float(modes_report[m]["z_min_mm"])) for m in ALL_7_MODES if modes_report.get(m, {}).get("z_min_mm") is not None]
                + ([abs(float(servo_report["z_min_mm"]))] if servo_report.get("z_min_mm") is not None else []),
                default=float("nan"),
            ),
            6,
        ),
        "failures": failures,
        "modes": modes_report,
        "morphology": morph_report,
        "servo_test": servo_report,
    }


def _render_markdown(report: Dict[str, Any]) -> str:
    results = report["results"]
    passed_cnt = report["passed_count"]
    total_cnt = report["total_count"]
    overall = "PASS" if report["all_passed"] else "FAIL"

    lines: List[str] = [
        f"# Full-Fleet 18-Dinosaur `SPEC v008` Omni-Articulation Scorecard — **{passed_cnt} / {total_cnt} {overall}**",
        "",
        f"- **Timestamp (UTC):** `{report['timestamp_utc']}`",
        f"- **Total Runtime:** `{report['total_elapsed_s']:.2f} s`",
        f"- **Modes Audited (`phase=0.5`):** `{'`, `'.join(ALL_7_MODES)}`",
        f"- **Servo Bench Target:** `tail_pitch_deg={SERVO_TAIL_PITCH_TARGET}`, `hip_splay_deg={SERVO_HIP_SPLAY_TARGET}`, `Z_min == 0.000 mm`",
        f"- **Telemetry Floor:** `>= {MIN_TELEMETRY_KEYS}` keys including `tail_pitch_deg`, `l_hip_splay_deg`, `r_hip_splay_deg`, `posture_mode`",
        "",
        "## Fleet Summary Table",
        "",
        "| # | Group | Build ID | Modes | Min Keys | Max \\|Z_min\\| (mm) | `curl_ball` ΔX / ΔY (mm) | `lie_down` ΔZ (mm) | Servo (TP / HS / Z_min) | Time | Status |",
        "|---:|:---|:---|:---:|---:|---:|:---:|---:|:---:|---:|:---:|",
    ]

    for idx, r in enumerate(results, start=1):
        m = r.get("morphology") or {}
        s = r.get("servo_test") or {}
        dx = m.get("curl_dx_mm")
        dy = m.get("curl_dy_mm")
        dz = m.get("lie_dz_mm")
        curl_str = f"{dx:+.1f} / {dy:+.1f}" if (dx is not None and dy is not None) else "N/A"
        lie_str = f"{dz:+.1f}" if dz is not None else "N/A"
        tp = s.get("tail_pitch_deg")
        hs = s.get("l_hip_splay_deg")
        sz = s.get("z_min_mm")
        servo_str = (
            f"{tp:.1f}° / {hs:.1f}° / {sz:.3f}"
            if (tp is not None and hs is not None and sz is not None)
            else "ERR"
        )
        zmax = r.get("max_abs_z_min_mm")
        zmax_str = f"{zmax:.4f}" if (zmax is not None and math.isfinite(zmax)) else "ERR"
        status = "**PASS**" if r["passed"] else "**FAIL**"
        grp_short = "Flagship" if r["group"] == "Base Flagship" else "Variant"
        lines.append(
            f"| {idx} | {grp_short} | `{r['build_id']}` | {r['modes_passed']}/{r['modes_total']} "
            f"| {r['min_telemetry_keys']} | {zmax_str} | {curl_str} | {lie_str} "
            f"| {servo_str} | {r['elapsed_s']:.1f}s | {status} |"
        )

    failed_items = [r for r in results if not r["passed"]]
    if failed_items:
        lines.extend(["", "## Failures", ""])
        for r in failed_items:
            lines.append(f"### `{r['build_id']}`")
            for f in r["failures"]:
                lines.append(f"- {f}")
            lines.append("")

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit all 18 dinosaur builds against SPEC v008.")
    parser.add_argument(
        "--slug",
        type=str,
        default=None,
        help="Optional single build_id to audit (for targeted debugging).",
    )
    args = parser.parse_args()

    _ensure_sys_path()

    if args.slug:
        targets = [s for s in FLEET_18 if s.build_id == args.slug]
        if not targets:
            print(f"ERROR: Unknown build_id '{args.slug}'. Valid IDs: {[s.build_id for s in FLEET_18]}", file=sys.stderr)
            return 2
    else:
        targets = list(FLEET_18)

    t_start = time.perf_counter()
    results: List[Dict[str, Any]] = []

    print(f"=== Full-Fleet SPEC v008 Audit ({len(targets)} builds) ===", flush=True)
    for idx, spec in enumerate(targets, start=1):
        res = audit_single_dino(spec)
        results.append(res)
        m = res.get("morphology") or {}
        s = res.get("servo_test") or {}
        status = "PASS" if res["passed"] else "FAIL"
        dx = m.get("curl_dx_mm")
        dy = m.get("curl_dy_mm")
        dz = m.get("lie_dz_mm")
        dx_s = f"{dx:+.1f}" if dx is not None else "N/A"
        dy_s = f"{dy:+.1f}" if dy is not None else "N/A"
        dz_s = f"{dz:+.1f}" if dz is not None else "N/A"
        print(
            f"[{idx:02d}/{len(targets):02d}] {spec.build_id:<36} "
            f"modes={res['modes_passed']}/{res['modes_total']} "
            f"keys>={res['min_telemetry_keys']:<2} "
            f"curl(dX={dx_s},dY={dy_s}) lie(dZ={dz_s}) "
            f"servo(TP={s.get('tail_pitch_deg')},HS={s.get('l_hip_splay_deg')},Z={s.get('z_min_mm')}) "
            f"[{res['elapsed_s']:.1f}s] -> {status}",
            flush=True,
        )
        if not res["passed"]:
            for err in res["failures"]:
                print(f"       FAIL: {err}", flush=True)

    total_elapsed = round(time.perf_counter() - t_start, 2)
    passed_count = sum(1 for r in results if r["passed"])
    total_count = len(results)
    all_passed = (passed_count == total_count) and (args.slug is not None or total_count == 18)

    report = {
        "spec_version": "SPEC v008",
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_elapsed_s": total_elapsed,
        "passed_count": passed_count,
        "total_count": total_count,
        "all_passed": all_passed,
        "results": results,
    }

    if args.slug is None:
        SCORECARD_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        SCORECARD_MD.write_text(_render_markdown(report), encoding="utf-8")
        print(f"\nWrote: {SCORECARD_MD}", flush=True)
        print(f"Wrote: {SCORECARD_JSON}", flush=True)

    print(
        f"\n=== RESULT: {passed_count} / {total_count} {'PASS' if all_passed else 'FAIL'} ({total_elapsed:.2f}s) ===",
        flush=True,
    )
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
