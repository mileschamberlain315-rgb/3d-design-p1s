"""Automated tests protecting Meta-Ralph (`10/10`) and T-Rex v7.0 exact gait firmware."""

from __future__ import annotations

import importlib.util
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


def _load_mod(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_meta_ralph_critic_audit_10_of_10():
    mod = _load_mod("meta_critic_audit", "ralph_meta_loop/meta_critic_audit.py")
    rep = mod.run_meta_audit()
    assert rep["total"] == 10
    assert rep["passed"] == 10, f"Meta-Critic failed gates: {[c for c in rep['checks'] if not c['passed']]}"


def test_trex_v7_exact_gait_biomechanics_invariants():
    mod = _load_mod("trex_v7_exact_trex_gait", "worker_ralph/firmware/trex_v7_exact_trex_gait.py")
    assert mod.DUTY == 0.65
    # Run the built-in 1,000-sample biomechanics, IK, spline, Bishop-2021 tail wag & PWM self-test
    mod._run_self_test()
