"""
Authoritative Real Actuator Catalog & Inverse-Dynamics Joint Physics (`worker_ralph/cad/real_actuator_catalog.py`).

Provides verified electromechanical datasheets for QDD planetary actuators, smart bus servos,
micro linear actuators, CNC aluminum micro servos, legacy hobby servos, and support electronics
(LiPo packs, MCUs, IMUs, receivers, UBECs), plus a first-principles inverse-dynamics joint solver
with ground reaction force (GRF) multipliers, limb rotational inertia, bearing friction, linear
motor torque-speed curves, and peak current draw estimation.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional


GRAVITY_M_S2: float = 9.80665
NM_PER_KG_CM: float = 0.0980665  # 1 kg*cm = 0.0980665 N*m

GRF_MULTIPLIERS: Dict[str, float] = {
    "static": 1.0,
    "walk": 1.35,
    "run": 2.2,
    "sprint": 2.8,
}

DEFAULT_GAIT_ALPHA_RAD_S2: Dict[str, float] = {
    "static": 0.0,
    "walk": 8.0,
    "run": 22.0,
    "sprint": 40.0,
}

DEFAULT_GAIT_REQ_SPEED_DEG_S: Dict[str, float] = {
    "static": 30.0,
    "walk": 90.0,
    "run": 180.0,
    "sprint": 260.0,
}

BEARING_FRICTION_COEFFS: Dict[str, float] = {
    "608-2RS": 0.03,
    "6804-2RS": 0.03,
    "ball_bearing": 0.03,
    "bearing": 0.03,
    "iglidur": 0.08,
    "pla_bushing": 0.15,
    "bushing": 0.15,
}


REAL_ACTUATOR_CATALOG: Dict[str, Dict[str, Any]] = {
    # -----------------------------------------------------------------------
    # 1. Industrial / Apex Robotics Actuators
    # -----------------------------------------------------------------------
    "CubeMars_AK60_6": {
        "name": "CubeMars AK60-6 v1.1 (1:6 QDD Planetary)",
        "category": "actuator",
        "actuator_type": "qdd_planetary",
        "shape": "qdd_drum",
        "diameter_mm": 79.0,
        "depth_mm": 43.0,
        "box_mm": [79.0, 43.0, 79.0],
        "mass_g": 380.0,
        "rated_torque_nm": 3.0,
        "peak_torque_nm": 9.0,
        "stall_kg_cm": 91.7,
        "noload_rpm": 320.0,
        "sec_per_60deg": 0.031,
        "voltage_v": 24.0,
        "min_voltage_v": 18.0,
        "peak_current_a": 24.0,
        "gear_ratio": 6.0,
        "encoder_bits": 14,
        "bus": "CAN",
    },
    "MyActuator_RMD_X4_3": {
        "name": "MyActuator RMD-X4-3 (1:6 QDD Planetary)",
        "category": "actuator",
        "actuator_type": "qdd_planetary",
        "shape": "qdd_drum",
        "diameter_mm": 54.0,
        "depth_mm": 44.0,
        "box_mm": [54.0, 44.0, 54.0],
        "mass_g": 300.0,
        "rated_torque_nm": 1.5,
        "peak_torque_nm": 3.0,
        "stall_kg_cm": 30.6,
        "noload_rpm": 200.0,
        "sec_per_60deg": 0.050,
        "voltage_v": 24.0,
        "min_voltage_v": 18.0,
        "peak_current_a": 8.0,
        "gear_ratio": 6.0,
        "encoder_bits": 16,
        "bus": "CAN",
    },
    "Feetech_STS3250": {
        "name": "Feetech STS3250 (12V 50kg-cm Smart Bus Servo)",
        "category": "actuator",
        "actuator_type": "smart_bus_servo",
        "shape": "smart_bus_servo",
        "box_mm": [45.22, 24.72, 35.0],
        "mass_g": 74.5,
        "rated_torque_nm": 1.63,
        "peak_torque_nm": 4.90,
        "stall_kg_cm": 50.0,
        "noload_rpm": 75.2,
        "sec_per_60deg": 0.133,
        "voltage_v": 12.0,
        "min_voltage_v": 9.0,
        "peak_current_a": 3.8,
        "bus": "TTL_1Mbps",
    },
    "Feetech_STS3215": {
        "name": "Feetech STS3215 (12V 30kg-cm Smart Bus Servo)",
        "category": "actuator",
        "actuator_type": "smart_bus_servo",
        "shape": "smart_bus_servo",
        "box_mm": [45.2, 24.7, 35.0],
        "mass_g": 55.0,
        "rated_torque_nm": 1.0,
        "peak_torque_nm": 2.94,
        "stall_kg_cm": 30.0,
        "noload_rpm": 45.0,
        "sec_per_60deg": 0.222,
        "voltage_v": 12.0,
        "min_voltage_v": 9.0,
        "peak_current_a": 2.7,
        "bus": "TTL_1Mbps",
    },
    "Actuonix_PQ12_R_63": {
        "name": "Actuonix PQ12-R 63:1 Micro Linear Servo",
        "category": "actuator",
        "actuator_type": "linear_actuator",
        "shape": "linear_actuator",
        "box_mm": [42.0, 15.0, 21.0],
        "stroke_mm": 20.0,
        "mass_g": 21.0,
        "max_force_n": 45.0,
        "max_speed_mm_s": 15.0,
        # Equivalent rotary figures at a standard 20 mm clevis crank arm (tau = 45 N * 0.02 m = 0.90 N*m)
        "rated_torque_nm": 0.45,
        "peak_torque_nm": 0.90,
        "stall_kg_cm": 9.18,
        "noload_rpm": 7.16,
        "voltage_v": 6.0,
        "min_voltage_v": 4.8,
        "peak_current_a": 0.55,
        "bus": "PWM",
    },
    "KST_X08H_Plus": {
        "name": "KST X08H Plus CNC Aluminum Micro Servo",
        "category": "actuator",
        "actuator_type": "cnc_micro_servo",
        "shape": "cnc_micro_servo",
        "box_mm": [23.5, 8.0, 16.8],
        "mass_g": 9.0,
        "rated_torque_nm": 0.18,
        "peak_torque_nm": 0.52,
        "stall_kg_cm": 5.3,
        "noload_rpm": 111.0,
        "sec_per_60deg": 0.09,
        "voltage_v": 8.4,
        "min_voltage_v": 4.8,
        "peak_current_a": 0.9,
        "bus": "PWM",
    },
    "EMAX_ES08MD_II": {
        "name": "EMAX ES08MD II Metal-Gear Micro Servo",
        "category": "actuator",
        "actuator_type": "micro_servo",
        "shape": "micro_servo",
        "box_mm": [23.0, 11.5, 24.0],
        "mass_g": 12.0,
        "rated_torque_nm": 0.10,
        "peak_torque_nm": 0.196,
        "stall_kg_cm": 2.0,
        "noload_rpm": 100.0,
        "sec_per_60deg": 0.10,
        "voltage_v": 6.0,
        "min_voltage_v": 4.8,
        "peak_current_a": 0.6,
        "bus": "PWM",
    },
    # -----------------------------------------------------------------------
    # 2. Legacy Hobby Servos
    # -----------------------------------------------------------------------
    "DS3218MG": {
        "name": "DS3218MG 20kg Waterproof Metal-Gear Servo",
        "category": "actuator",
        "actuator_type": "hobby_standard_servo",
        "shape": "standard_servo",
        "box_mm": [40.0, 20.0, 40.5],
        "mass_g": 60.0,
        "rated_torque_nm": 0.95,
        "peak_torque_nm": 1.86,
        "stall_kg_cm": 19.0,
        "noload_rpm": 62.5,
        "sec_per_60deg": 0.16,
        "voltage_v": 6.0,
        "min_voltage_v": 4.8,
        "peak_current_a": 2.5,
        "bus": "PWM",
    },
    "MG996R": {
        "name": "TowerPro MG996R Standard Metal-Gear Servo",
        "category": "actuator",
        "actuator_type": "hobby_standard_servo",
        "shape": "standard_servo",
        "box_mm": [40.7, 19.7, 42.9],
        "mass_g": 55.0,
        "rated_torque_nm": 0.55,
        "peak_torque_nm": 1.08,
        "stall_kg_cm": 11.0,
        "noload_rpm": 58.8,
        "sec_per_60deg": 0.17,
        "voltage_v": 6.0,
        "min_voltage_v": 4.8,
        "peak_current_a": 2.5,
        "bus": "PWM",
    },
    "MG92B": {
        "name": "TowerPro MG92B High-Torque Micro Servo",
        "category": "actuator",
        "actuator_type": "hobby_micro_servo",
        "shape": "micro_servo",
        "box_mm": [22.8, 12.0, 31.0],
        "mass_g": 13.8,
        "rated_torque_nm": 0.17,
        "peak_torque_nm": 0.343,
        "stall_kg_cm": 3.5,
        "noload_rpm": 125.0,
        "sec_per_60deg": 0.08,
        "voltage_v": 6.0,
        "min_voltage_v": 4.8,
        "peak_current_a": 0.8,
        "bus": "PWM",
    },
    "MG90S": {
        "name": "TowerPro MG90S Metal-Gear Micro Servo",
        "category": "actuator",
        "actuator_type": "hobby_micro_servo",
        "shape": "micro_servo",
        "box_mm": [22.8, 12.2, 28.5],
        "mass_g": 13.4,
        "rated_torque_nm": 0.10,
        "peak_torque_nm": 0.216,
        "stall_kg_cm": 2.2,
        "noload_rpm": 100.0,
        "sec_per_60deg": 0.10,
        "voltage_v": 6.0,
        "min_voltage_v": 4.8,
        "peak_current_a": 0.7,
        "bus": "PWM",
    },
    # -----------------------------------------------------------------------
    # 3. Support Electronics (Power, MCU, IMU, Receiver, UBEC)
    # -----------------------------------------------------------------------
    "LiPo_6S_2200mAh_50C": {
        "name": "6S 22.2V 2200mAh 50C LiPo Battery Pack",
        "category": "electronics",
        "actuator_type": "battery",
        "shape": "lipo_6s",
        "box_mm": [105.0, 35.0, 46.0],
        "mass_g": 345.0,
        "voltage_v": 22.2,
        "cells": 6,
        "capacity_mah": 2200.0,
        "c_rating": 50.0,
        "max_continuous_a": 110.0,
        "bus": "POWER",
    },
    "LiPo_3S_2200mAh_50C": {
        "name": "3S 11.1V 2200mAh 50C LiPo Battery Pack",
        "category": "electronics",
        "actuator_type": "battery",
        "shape": "battery_pack",
        "box_mm": [105.0, 34.0, 24.0],
        "mass_g": 185.0,
        "voltage_v": 11.1,
        "cells": 3,
        "capacity_mah": 2200.0,
        "c_rating": 50.0,
        "max_continuous_a": 110.0,
        "bus": "POWER",
    },
    "LiPo_2S_1500mAh_35C": {
        "name": "2S 7.4V 1500mAh 35C LiPo Battery Pack",
        "category": "electronics",
        "actuator_type": "battery",
        "shape": "battery_pack",
        "box_mm": [72.0, 34.0, 16.0],
        "mass_g": 92.0,
        "voltage_v": 7.4,
        "cells": 2,
        "capacity_mah": 1500.0,
        "c_rating": 35.0,
        "max_continuous_a": 52.5,
        "bus": "POWER",
    },
    "Teensy_4_1_CAN": {
        "name": "PJRC Teensy 4.1 + Dual CAN Transceiver",
        "category": "electronics",
        "actuator_type": "mcu",
        "shape": "mcu_board",
        "box_mm": [61.0, 18.0, 8.0],
        "mass_g": 11.0,
        "voltage_v": 5.0,
        "peak_current_a": 0.25,
        "bus": "CAN_TTL_PWM",
    },
    "BNO085_IMU": {
        "name": "Adafruit BNO085 9-DOF Sensor Fusion IMU",
        "category": "electronics",
        "actuator_type": "imu",
        "shape": "imu_breakout",
        "box_mm": [25.5, 20.5, 4.0],
        "mass_g": 3.2,
        "voltage_v": 3.3,
        "peak_current_a": 0.03,
        "bus": "I2C_SPI",
    },
    "Spektrum_AR620": {
        "name": "Spektrum AR620 6-Channel DSMX Receiver",
        "category": "electronics",
        "actuator_type": "receiver",
        "shape": "rc_receiver",
        "box_mm": [32.1, 26.4, 17.9],
        "mass_g": 8.0,
        "voltage_v": 6.0,
        "peak_current_a": 0.08,
        "bus": "DSMX_PWM",
    },
    "Buck_12V_10A": {
        "name": "12V 10A Synchronous Step-Down Buck Converter",
        "category": "electronics",
        "actuator_type": "buck_regulator",
        "shape": "buck_12v",
        "box_mm": [45.0, 25.0, 12.0],
        "mass_g": 28.0,
        "voltage_v": 12.0,
        "max_continuous_a": 10.0,
        "peak_current_a": 12.0,
        "bus": "POWER",
    },
    "Dual_UBEC_10A": {
        "name": "Dual-Output 10A Switching UBEC (6V/7.4V)",
        "category": "electronics",
        "actuator_type": "ubec",
        "shape": "ubec_regulator",
        "box_mm": [45.0, 24.0, 10.0],
        "mass_g": 24.0,
        "voltage_v": 6.0,
        "max_continuous_a": 10.0,
        "peak_current_a": 15.0,
        "bus": "POWER",
    },
}


# Substring alias table ordered from most specific to least specific
_ALIAS_PATTERNS: List[tuple[str, str]] = [
    ("ak606", "CubeMars_AK60_6"),
    ("cubemars", "CubeMars_AK60_6"),
    ("rmd_x4_3", "MyActuator_RMD_X4_3"),
    ("rmdx43", "MyActuator_RMD_X4_3"),
    ("rmdx4", "MyActuator_RMD_X4_3"),
    ("myactuator", "MyActuator_RMD_X4_3"),
    ("sts3250", "Feetech_STS3250"),
    ("sts3215", "Feetech_STS3215"),
    ("pq12", "Actuonix_PQ12_R_63"),
    ("actuonix", "Actuonix_PQ12_R_63"),
    ("x08h", "KST_X08H_Plus"),
    ("kstx08", "KST_X08H_Plus"),
    ("es08md", "EMAX_ES08MD_II"),
    ("ds3218", "DS3218MG"),
    ("mg996", "MG996R"),
    ("mg92b", "MG92B"),
    ("mg90s", "MG90S"),
    ("6s2200", "LiPo_6S_2200mAh_50C"),
    ("lipo6s", "LiPo_6S_2200mAh_50C"),
    ("3s2200", "LiPo_3S_2200mAh_50C"),
    ("2200mah", "LiPo_3S_2200mAh_50C"),
    ("2s1500", "LiPo_2S_1500mAh_35C"),
    ("1500mah", "LiPo_2S_1500mAh_35C"),
    ("teensy", "Teensy_4_1_CAN"),
    ("bno085", "BNO085_IMU"),
    ("ar620", "Spektrum_AR620"),
    ("buck12v", "Buck_12V_10A"),
    ("12v10a", "Buck_12V_10A"),
    ("ubec10a", "Dual_UBEC_10A"),
    ("dualubec", "Dual_UBEC_10A"),
]


def _normalize_token(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def lookup_actuator(name_or_key: Optional[str]) -> Optional[Dict[str, Any]]:
    """
    Resolve an exact catalog key or descriptive label (e.g. 'DS3218MG @ 6V', 'Feetech STS3250',
    'MyActuator RMD-X4-3') to a copy of its authoritative datasheet dict with `'key'` populated.
    Returns None if no match exists.
    """
    if not name_or_key:
        return None
    raw = str(name_or_key).strip()
    if raw in REAL_ACTUATOR_CATALOG:
        spec = dict(REAL_ACTUATOR_CATALOG[raw])
        spec["key"] = raw
        return spec

    norm = _normalize_token(raw)
    for k, v in REAL_ACTUATOR_CATALOG.items():
        if _normalize_token(k) == norm:
            spec = dict(v)
            spec["key"] = k
            return spec

    for pattern, canonical_key in _ALIAS_PATTERNS:
        if pattern in norm:
            spec = dict(REAL_ACTUATOR_CATALOG[canonical_key])
            spec["key"] = canonical_key
            return spec
    return None


def get_actuator_spec(key: str) -> Dict[str, Any]:
    """Strict/alias lookup that raises KeyError when the component is unknown."""
    found = lookup_actuator(key)
    if found is None:
        raise KeyError(f"Unknown actuator/component in REAL_ACTUATOR_CATALOG: {key!r}")
    return found


def list_catalog_keys(category: Optional[str] = None) -> List[str]:
    """List keys in REAL_ACTUATOR_CATALOG, optionally filtered by category ('actuator' or 'electronics')."""
    if category is None:
        return list(REAL_ACTUATOR_CATALOG.keys())
    return [k for k, v in REAL_ACTUATOR_CATALOG.items() if v.get("category") == category]


def compute_inverse_dynamics_joint(
    load_mass_g: float,
    lever_arm_mm: float,
    actuator: Optional[Any] = None,
    gait_mode: str = "walk",
    grf_mult: Optional[float] = None,
    limb_inertia_kg_m2: Optional[float] = None,
    alpha_peak_rad_s2: Optional[float] = None,
    req_speed_deg_s: Optional[float] = None,
    bearing_type: str = "608-2RS",
    friction_coeff: Optional[float] = None,
    stall_kg_cm_override: Optional[float] = None,
    noload_rpm_override: Optional[float] = None,
    peak_current_a_override: Optional[float] = None,
) -> Dict[str, Any]:
    """
    First-principles inverse-dynamics joint audit:
      - Static gravity torque: tau_static = m_kg * g * lever_m
      - Ground reaction force impact multiplier: GRF_mult (1.0 static, 1.35 walk, 2.2 run, 2.8 sprint)
      - Inertial acceleration torque: tau_inertial = I_limb * alpha_peak
      - Friction/bearing loss: tau_fric = mu * (tau_static * GRF_mult + tau_inertial)
        (0.03 for 608-2RS ball bearings vs 0.15 for PLA bushings)
      - Loaded angular velocity from linear motor torque-speed curve:
        omega_avail = omega_noload * max(0.0, 1.0 - tau_peak / tau_stall), checked against omega_req
      - Peak current draw I_peak_A and thermal/stall safety factor (SF = tau_stall / tau_peak).
    """
    spec: Optional[Dict[str, Any]] = None
    if isinstance(actuator, dict):
        spec = dict(actuator)
    elif isinstance(actuator, str):
        spec = lookup_actuator(actuator)

    mode_key = (gait_mode or "walk").strip().lower()
    if mode_key not in GRF_MULTIPLIERS:
        mode_key = "walk"

    grf = float(grf_mult) if grf_mult is not None else GRF_MULTIPLIERS[mode_key]
    alpha_peak = (
        float(alpha_peak_rad_s2)
        if alpha_peak_rad_s2 is not None
        else DEFAULT_GAIT_ALPHA_RAD_S2[mode_key]
    )
    omega_req_deg_s = (
        float(req_speed_deg_s)
        if req_speed_deg_s is not None
        else DEFAULT_GAIT_REQ_SPEED_DEG_S[mode_key]
    )

    if friction_coeff is not None:
        mu_fric = max(0.0, float(friction_coeff))
    else:
        b_key = (bearing_type or "608-2RS").strip()
        mu_fric = BEARING_FRICTION_COEFFS.get(
            b_key,
            BEARING_FRICTION_COEFFS.get(b_key.lower(), 0.03),
        )

    m_kg = max(0.0, float(load_mass_g)) / 1000.0
    lever_m = max(1e-4, float(lever_arm_mm)) / 1000.0

    # 1. Static gravity torque
    tau_static_nm = m_kg * GRAVITY_M_S2 * lever_m

    # 2. Ground reaction force impact torque
    tau_grf_nm = tau_static_nm * grf

    # 3. Inertial acceleration torque (default slender-limb inertia I = 0.65 * m * L^2)
    i_limb = (
        max(0.0, float(limb_inertia_kg_m2))
        if limb_inertia_kg_m2 is not None
        else (m_kg * (lever_m ** 2) * 0.65)
    )
    tau_inertial_nm = i_limb * max(0.0, alpha_peak)

    # 4. Bearing / joint friction loss
    tau_fric_nm = (tau_grf_nm + tau_inertial_nm) * mu_fric

    # Total peak dynamic torque
    tau_peak_nm = tau_grf_nm + tau_inertial_nm + tau_fric_nm
    tau_static_kg_cm = tau_static_nm / NM_PER_KG_CM
    tau_peak_kg_cm = tau_peak_nm / NM_PER_KG_CM

    # Actuator capability parameters
    if stall_kg_cm_override is not None:
        stall_kg_cm = max(0.01, float(stall_kg_cm_override))
    elif spec is not None and spec.get("stall_kg_cm") is not None:
        stall_kg_cm = max(0.01, float(spec["stall_kg_cm"]))
    elif spec is not None and spec.get("peak_torque_nm") is not None:
        stall_kg_cm = max(0.01, float(spec["peak_torque_nm"]) / NM_PER_KG_CM)
    else:
        stall_kg_cm = 10.0

    tau_stall_nm = stall_kg_cm * NM_PER_KG_CM

    if noload_rpm_override is not None:
        noload_rpm = max(1.0, float(noload_rpm_override))
    elif spec is not None and spec.get("noload_rpm") is not None:
        noload_rpm = max(1.0, float(spec["noload_rpm"]))
    elif spec is not None and spec.get("sec_per_60deg") is not None:
        noload_rpm = 60.0 / (6.0 * max(1e-3, float(spec["sec_per_60deg"])))
    else:
        noload_rpm = 60.0  # conservative 360 deg/s default

    if peak_current_a_override is not None:
        stall_current_a = max(0.05, float(peak_current_a_override))
    elif spec is not None and spec.get("peak_current_a") is not None:
        stall_current_a = max(0.05, float(spec["peak_current_a"]))
    else:
        # Heuristic fallback scaled by torque rating when actuator is unknown
        stall_current_a = max(0.4, min(6.0, stall_kg_cm * 0.12))

    # 5. Linear motor torque-speed curve: omega_avail = omega_noload * max(0, 1 - tau_peak / tau_stall)
    omega_noload_deg_s = noload_rpm * 6.0  # 1 RPM = 6 deg/s
    load_ratio = tau_peak_nm / max(1e-9, tau_stall_nm)
    omega_avail_deg_s = omega_noload_deg_s * max(0.0, 1.0 - load_ratio)
    omega_avail_rad_s = math.radians(omega_avail_deg_s)
    omega_req_rad_s = math.radians(omega_req_deg_s)
    speed_ok = bool(omega_avail_deg_s >= omega_req_deg_s)

    # 6. Peak current draw & safety factors
    no_load_current_a = stall_current_a * 0.12
    i_peak_a = no_load_current_a + (stall_current_a - no_load_current_a) * min(1.0, load_ratio)
    static_sf = stall_kg_cm / max(1e-6, tau_static_kg_cm)
    dynamic_sf = stall_kg_cm / max(1e-6, tau_peak_kg_cm)

    actuator_key = spec.get("key") if spec else None
    actuator_type = spec.get("actuator_type", "custom_servo") if spec else "custom_servo"
    actuator_shape = spec.get("shape", "standard_servo") if spec else "standard_servo"

    return {
        "actuator_key": actuator_key,
        "actuator_type": actuator_type,
        "actuator_shape": actuator_shape,
        "gait_mode": mode_key,
        "grf_mult": round(grf, 3),
        "bearing_type": bearing_type,
        "friction_coeff": round(mu_fric, 4),
        "limb_inertia_kg_m2": round(i_limb, 6),
        "alpha_peak_rad_s2": round(alpha_peak, 2),
        "tau_static_nm": round(tau_static_nm, 4),
        "tau_grf_nm": round(tau_grf_nm, 4),
        "tau_inertial_nm": round(tau_inertial_nm, 4),
        "tau_fric_nm": round(tau_fric_nm, 4),
        "tau_peak_nm": round(tau_peak_nm, 4),
        "tau_stall_nm": round(tau_stall_nm, 4),
        "static_req_kg_cm": round(tau_static_kg_cm, 2),
        "dynamic_req_kg_cm": round(tau_peak_kg_cm, 2),
        "stall_kg_cm": round(stall_kg_cm, 2),
        "static_safety_factor": round(static_sf, 2),
        "dynamic_safety_factor": round(dynamic_sf, 2),
        "noload_speed_deg_s": round(omega_noload_deg_s, 1),
        "loaded_speed_deg_s": round(omega_avail_deg_s, 1),
        "loaded_speed_rad_s": round(omega_avail_rad_s, 3),
        "req_speed_deg_s": round(omega_req_deg_s, 1),
        "req_speed_rad_s": round(omega_req_rad_s, 3),
        "speed_ok": speed_ok,
        "peak_current_a": round(i_peak_a, 2),
        "stall_current_a": round(stall_current_a, 2),
        "thermal_ok": bool(dynamic_sf >= 1.5),
    }
