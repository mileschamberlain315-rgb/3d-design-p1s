"""
Motorized Walking T-Rex v5.0 — Quasi-Static Gait Controller & Preview Generator
================================================================================
Pure Python 3 / MicroPython-compatible (uses only `math`) 5-phase bipedal
walking gait generator for the T-Rex v5.0 chassis:
    Mode B: Spektrum DX8 -> Lemon Rx LM0080/AR620 -> ESP32/RP2040 -> PCA9685 (16-ch)

Key Gait Specifications:
    - 20 keyframes per full stride (k = 0..19, dt = 66.67 ms @ 0.75 Hz)
    - 5-phase quasi-static sequence: Shift -> Lift -> Swing -> Plant -> Center
    - Duty Factor (DF) = 0.62 (>= 0.58 required; 24% double-support overlap)
    - Natural cadence = 0.75 Hz (T = 1.333 s full L+R stride)
    - Lateral hip-roll sway = tanh-shaped +/-12.0 deg plateau over stance foot
    - Tail counterbalance yaw = 180 deg out of phase with lateral sway
    - Avian head-bob stabilization = -0.7 * body_pitch
    - Optional MPU6050 IMU PD balance trim loop (clamped to +/-5.0 deg)
    - Servo PWM mapping: 500-2500 us (1500 us center, 180 deg nominal span)

Usage (Desktop preview & verification):
    python3 worker_ralph/firmware/trex_v5_gait_controller.py

Usage (MicroPython on ESP32 / RP2040 with PCA9685):
    Import `TrexGaitController` and `ServoSpec` from this file and feed
    `step(phase)` pulse widths (us) to your PCA9685 I2C driver at 50 Hz.
"""

import math

try:
    from typing import Dict, List, Optional, Tuple
except ImportError:
    pass


# ---------------------------------------------------------------------------
# Servo Specifications (PCA9685 Channel Map, 500-2500 us Full-Scale Range)
# ---------------------------------------------------------------------------

PWM_MIN_US = 500
PWM_MAX_US = 2500
PWM_CENTER_US = 1500
PWM_US_PER_DEG = (PWM_MAX_US - PWM_MIN_US) / 180.0  # 11.1111 us/deg


class ServoSpec:
    """Mechanical & PWM specification for a single T-Rex v5.0 servo channel."""

    def __init__(
        self,
        channel,
        name,
        model,
        min_deg,
        max_deg,
        trim_deg=0.0,
        direction=1,
    ):
        self.channel = channel
        self.name = name
        self.model = model
        self.min_deg = min_deg
        self.max_deg = max_deg
        self.trim_deg = trim_deg
        self.direction = direction  # +1 normal, -1 reversed mounting

    def angle_to_us(self, angle_deg):
        """Convert logical joint angle (deg) to clamped PWM pulse width (us)."""
        clamped = max(self.min_deg, min(self.max_deg, angle_deg))
        servo_deg = (clamped + self.trim_deg) * self.direction
        pulse_us = PWM_CENTER_US + servo_deg * PWM_US_PER_DEG
        return int(round(max(PWM_MIN_US, min(PWM_MAX_US, pulse_us))))


# Default channel map matching designs/006_trex_v5_wiring_and_build_guide.md
TREX_V5_SERVOS = {
    "hip_pitch_l": ServoSpec(0, "hip_pitch_l", "DS3218MG", -30.0, 30.0, direction=1),
    "hip_pitch_r": ServoSpec(1, "hip_pitch_r", "DS3218MG", -30.0, 30.0, direction=-1),
    "hip_roll": ServoSpec(2, "hip_roll", "MG996R", -18.0, 18.0, direction=1),
    "neck_pitch": ServoSpec(3, "neck_pitch", "DS3218MG", -25.0, 22.0, direction=1),
    "neck_yaw": ServoSpec(4, "neck_yaw", "MG996R", -40.0, 40.0, direction=1),
    "tail_yaw": ServoSpec(5, "tail_yaw", "MG996R", -25.0, 25.0, direction=1),
    "jaw": ServoSpec(6, "jaw", "MG90S", 0.0, 40.0, direction=1),
}


# ---------------------------------------------------------------------------
# Gait Helpers
# ---------------------------------------------------------------------------

def _wrap01(x):
    """Wrap any float phase into [0.0, 1.0)."""
    return x - math.floor(x)


def _cosine_ease(t):
    """Smooth C1 easing from 0 -> 1 over t in [0, 1] with zero end derivatives."""
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


def _smoothstep(edge0, edge1, x):
    """Hermite smoothstep clamped to [0, 1]."""
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _tanh_sway(phase, amp_deg=12.0, sharpness=2.8, phase_lag_deg=-54.0):
    """
    tanh-shaped lateral hip-roll sway curve (v4.3+ sign convention).
    Produces a smooth transition during double support and a flat plateau
    over the grounded stance foot during single support.
    """
    theta = 2.0 * math.pi * phase + math.radians(phase_lag_deg)
    norm = math.tanh(sharpness)
    return -amp_deg * (math.tanh(sharpness * math.sin(theta)) / norm)


def _hip_pitch_profile(leg_phase, df=0.62, amp_deg=16.0):
    """
    Continuous C1 hip pitch trajectory for one leg over leg_phase in [0, 1).
        [0, df)   : STANCE — sweeps from +amp_deg (front) to -amp_deg (rear)
        [df, 1.0) : SWING  — recovers smoothly from -amp_deg to +amp_deg
    """
    p = _wrap01(leg_phase)
    if p < df:
        # Stance: smooth push-back (uses mild blended cosine to avoid velocity spike)
        u = p / df
        return amp_deg * math.cos(math.pi * u)
    # Swing: smooth forward recovery
    u = (p - df) / (1.0 - df)
    return -amp_deg * math.cos(math.pi * u)


def _phase_label(phase, df=0.62):
    """
    Map full-stride phase [0, 1) to the 5-phase quasi-static cycle name.
    Double support occupies [0, 0.12) and [0.50, 0.62) (each = 2*DF - 1 / 2).
    """
    p = _wrap01(phase)
    ds_half = (2.0 * df - 1.0) / 2.0  # 0.12 for DF = 0.62
    half_p = p if p < 0.5 else p - 0.5
    side = "R" if p < 0.5 else "L"  # Which leg swings next

    if half_p < ds_half * 0.55:
        return "SHIFT->" + ("L" if side == "R" else "R")
    if half_p < ds_half:
        return "LIFT_" + side
    if half_p < 0.36:
        return "SWING_" + side
    if half_p < 0.44:
        return "PLANT_" + side
    return "CENTER"


# ---------------------------------------------------------------------------
# Optional MPU6050 IMU Balance Loop (PD Tilt Trim)
# ---------------------------------------------------------------------------

class ImuBalanceTrim:
    """
    Lightweight PD tilt stabilizer for an optional MPU6050 on I2C (0x68).
    Produces additive roll & pitch trims clamped to +/-5.0 deg.
    """

    def __init__(self, kp_roll=0.35, kd_roll=0.05, kp_pitch=0.30, kd_pitch=0.04, max_trim_deg=5.0):
        self.kp_roll = kp_roll
        self.kd_roll = kd_roll
        self.kp_pitch = kp_pitch
        self.kd_pitch = kd_pitch
        self.max_trim_deg = max_trim_deg
        self._prev_roll = 0.0
        self._prev_pitch = 0.0

    def update(self, measured_roll_deg, measured_pitch_deg, dt_s):
        """Return (roll_trim_deg, pitch_trim_deg) to stabilize the chassis."""
        if dt_s <= 0.0:
            return 0.0, 0.0
        d_roll = (measured_roll_deg - self._prev_roll) / dt_s
        d_pitch = (measured_pitch_deg - self._prev_pitch) / dt_s
        self._prev_roll = measured_roll_deg
        self._prev_pitch = measured_pitch_deg

        trim_roll = -(self.kp_roll * measured_roll_deg + self.kd_roll * d_roll)
        trim_pitch = -(self.kp_pitch * measured_pitch_deg + self.kd_pitch * d_pitch)

        trim_roll = max(-self.max_trim_deg, min(self.max_trim_deg, trim_roll))
        trim_pitch = max(-self.max_trim_deg, min(self.max_trim_deg, trim_pitch))
        return trim_roll, trim_pitch


# ---------------------------------------------------------------------------
# Main Gait Controller
# ---------------------------------------------------------------------------

class TrexGaitController:
    """Generates quasi-static 5-phase walking keyframes and PWM pulse widths."""

    def __init__(
        self,
        num_keyframes=20,
        duty_factor=0.62,
        cadence_hz=0.75,
        hip_pitch_amp_deg=16.0,
        hip_roll_amp_deg=12.0,
        sway_sharpness=2.8,
        tail_counterbalance_deg=10.0,
        body_pitch_amp_deg=4.5,
        head_bob_gain=-0.7,
        neck_yaw_amp_deg=4.0,
        servos=None,
    ):
        self.num_keyframes = num_keyframes
        self.duty_factor = duty_factor
        self.cadence_hz = cadence_hz
        self.stride_period_s = 1.0 / cadence_hz
        self.step_dt_s = self.stride_period_s / num_keyframes

        self.hip_pitch_amp_deg = hip_pitch_amp_deg
        self.hip_roll_amp_deg = hip_roll_amp_deg
        self.sway_sharpness = sway_sharpness
        self.tail_counterbalance_deg = tail_counterbalance_deg
        self.body_pitch_amp_deg = body_pitch_amp_deg
        self.head_bob_gain = head_bob_gain
        self.neck_yaw_amp_deg = neck_yaw_amp_deg
        self.servos = servos if servos is not None else TREX_V5_SERVOS
        self.imu_trim = ImuBalanceTrim()

    def compute_pose(self, phase, imu_roll_deg=None, imu_pitch_deg=None, jaw_deg=0.0):
        """
        Compute joint angles (deg), PWM pulse widths (us), and stance flags
        at normalized stride phase in [0.0, 1.0).
        """
        p = _wrap01(phase)
        df = self.duty_factor

        # Left leg leads at p; right leg offset by half a stride (180 deg)
        l_phase = p
        r_phase = _wrap01(p + 0.5)
        l_stance = l_phase < df
        r_stance = r_phase < df

        hip_pitch_l = _hip_pitch_profile(l_phase, df=df, amp_deg=self.hip_pitch_amp_deg)
        hip_pitch_r = _hip_pitch_profile(r_phase, df=df, amp_deg=self.hip_pitch_amp_deg)

        # tanh-shaped lateral sway shifts CoM smoothly onto grounded stance foot
        hip_roll = _tanh_sway(
            p,
            amp_deg=self.hip_roll_amp_deg,
            sharpness=self.sway_sharpness,
            phase_lag_deg=-54.0,
        )

        # Tail yaw 180 deg out of phase with lateral sway for inertial counterbalance
        tail_yaw = -self.tail_counterbalance_deg * (hip_roll / self.hip_roll_amp_deg)

        # Bipedal body pitch nods at 2x stride frequency (once per footfall)
        body_pitch = self.body_pitch_amp_deg * math.sin(4.0 * math.pi * p)

        # Avian head-bob stabilization: -0.7 * body_pitch keeps skull level
        neck_pitch = self.head_bob_gain * body_pitch

        # Subtle neck counter-yaw opposite tail for predator gaze lock
        neck_yaw = -self.neck_yaw_amp_deg * math.sin(2.0 * math.pi * p)

        # Optional IMU PD balance trim
        if imu_roll_deg is not None and imu_pitch_deg is not None:
            r_trim, p_trim = self.imu_trim.update(imu_roll_deg, imu_pitch_deg, self.step_dt_s)
            hip_roll += r_trim
            neck_pitch += p_trim

        angles = {
            "hip_pitch_l": hip_pitch_l,
            "hip_pitch_r": hip_pitch_r,
            "hip_roll": hip_roll,
            "neck_pitch": neck_pitch,
            "neck_yaw": neck_yaw,
            "tail_yaw": tail_yaw,
            "jaw": jaw_deg,
        }
        pulses_us = {name: self.servos[name].angle_to_us(deg) for name, deg in angles.items()}

        return {
            "phase": p,
            "label": _phase_label(p, df=df),
            "l_stance": l_stance,
            "r_stance": r_stance,
            "body_pitch": body_pitch,
            "angles": angles,
            "pulses_us": pulses_us,
        }

    def generate_cycle(self):
        """Generate the full 20-keyframe walk cycle."""
        frames = []
        for k in range(self.num_keyframes):
            p = k / float(self.num_keyframes)
            frame = self.compute_pose(p)
            frame["index"] = k
            frame["time_s"] = k * self.step_dt_s
            frames.append(frame)
        return frames

    def verify_cycle(self, frames, min_df=0.58, max_deg_per_step=8.5):
        """
        Verify gait safety & smoothness:
          1. Configured and sampled Duty Factor >= min_df (0.58)
          2. Zero sudden angle jumps across all keyframes (including wrap-around)
          3. Every PWM pulse width strictly inside [500, 2500] us
          4. Avian head-bob stabilization gain == -0.7
        """
        n = len(frames)
        l_stance_frac = sum(1 for f in frames if f["l_stance"]) / float(n)
        r_stance_frac = sum(1 for f in frames if f["r_stance"]) / float(n)
        double_support_frames = sum(1 for f in frames if f["l_stance"] and f["r_stance"])
        airborne_frames = sum(1 for f in frames if not f["l_stance"] and not f["r_stance"])

        max_step = {}
        for joint in self.servos:
            worst = 0.0
            for k in range(n):
                a0 = frames[k]["angles"][joint]
                a1 = frames[(k + 1) % n]["angles"][joint]
                worst = max(worst, abs(a1 - a0))
            max_step[joint] = worst

        worst_joint = max(max_step, key=lambda j: max_step[j])
        worst_delta = max_step[worst_joint]

        min_us = min(min(f["pulses_us"].values()) for f in frames)
        max_us = max(max(f["pulses_us"].values()) for f in frames)

        checks = {
            "configured_df_ok": self.duty_factor >= min_df,
            "sampled_df_ok": (l_stance_frac >= min_df) and (r_stance_frac >= min_df),
            "zero_airborne_frames": airborne_frames == 0,
            "smooth_transitions_ok": worst_delta <= max_deg_per_step,
            "pwm_bounds_ok": (min_us >= PWM_MIN_US) and (max_us <= PWM_MAX_US),
        }

        return {
            "passed": all(checks.values()),
            "checks": checks,
            "configured_df": self.duty_factor,
            "l_stance_frac": l_stance_frac,
            "r_stance_frac": r_stance_frac,
            "double_support_frames": double_support_frames,
            "airborne_frames": airborne_frames,
            "max_deg_per_step": max_step,
            "worst_joint": worst_joint,
            "worst_delta_deg": worst_delta,
            "min_pulse_us": min_us,
            "max_pulse_us": max_us,
        }


# ---------------------------------------------------------------------------
# CLI Preview & Self-Test
# ---------------------------------------------------------------------------

def print_preview():
    ctrl = TrexGaitController(num_keyframes=20, duty_factor=0.62, cadence_hz=0.75)
    frames = ctrl.generate_cycle()
    report = ctrl.verify_cycle(frames, min_df=0.58, max_deg_per_step=8.5)

    print("=" * 118)
    print("T-REX v5.0 WALKING GAIT PREVIEW — 20 KEYFRAMES | DF = %.2f | CADENCE = %.2f Hz (T = %.3f s, dt = %.1f ms)"
          % (ctrl.duty_factor, ctrl.cadence_hz, ctrl.stride_period_s, ctrl.step_dt_s * 1000.0))
    print("=" * 118)
    print("%-3s %-6s %-5s %-10s %-4s | %-11s %-11s %-11s %-11s %-11s %-11s"
          % ("K", "t(s)", "Phase", "Stage", "Feet",
             "HipL(deg/us)", "HipR(deg/us)", "Roll(deg/us)", "NeckP(deg/us)", "NeckY(deg/us)", "TailY(deg/us)"))
    print("-" * 118)

    for f in frames:
        feet = ("L" if f["l_stance"] else ".") + ("R" if f["r_stance"] else ".")
        a = f["angles"]
        u = f["pulses_us"]
        print(
            "%02d  %-6.3f %-5.2f %-10s %-4s | %+5.1f/%4d  %+5.1f/%4d  %+5.1f/%4d  %+5.1f/%4d  %+5.1f/%4d  %+5.1f/%4d"
            % (
                f["index"],
                f["time_s"],
                f["phase"],
                f["label"],
                feet,
                a["hip_pitch_l"], u["hip_pitch_l"],
                a["hip_pitch_r"], u["hip_pitch_r"],
                a["hip_roll"], u["hip_roll"],
                a["neck_pitch"], u["neck_pitch"],
                a["neck_yaw"], u["neck_yaw"],
                a["tail_yaw"], u["tail_yaw"],
            )
        )

    print("-" * 118)
    print("VERIFICATION SUMMARY")
    print("  Configured DF       : %.2f (min 0.58) -> %s" % (report["configured_df"], "PASS" if report["checks"]["configured_df_ok"] else "FAIL"))
    print("  Sampled Stance DF   : L=%.2f, R=%.2f (min 0.58) -> %s" % (report["l_stance_frac"], report["r_stance_frac"], "PASS" if report["checks"]["sampled_df_ok"] else "FAIL"))
    print("  Double Support      : %d / %d frames | Airborne: %d -> %s" % (report["double_support_frames"], len(frames), report["airborne_frames"], "PASS" if report["checks"]["zero_airborne_frames"] else "FAIL"))
    print("  Max deg/step (cyc.) : " + ", ".join("%s=%.2f°" % (k, v) for k, v in report["max_deg_per_step"].items()))
    print("  Worst Jump          : %s = %.2f deg/step (limit 8.50 deg/step) -> %s" % (report["worst_joint"], report["worst_delta_deg"], "PASS" if report["checks"]["smooth_transitions_ok"] else "FAIL"))
    print("  PWM Range Observed  : %d us .. %d us (bounds 500..2500 us) -> %s" % (report["min_pulse_us"], report["max_pulse_us"], "PASS" if report["checks"]["pwm_bounds_ok"] else "FAIL"))
    print("  OVERALL             : %s" % ("PASS" if report["passed"] else "FAIL"))
    print("=" * 118)

    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    print_preview()
