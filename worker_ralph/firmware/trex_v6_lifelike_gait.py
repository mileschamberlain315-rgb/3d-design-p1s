"""
Motorized Walking T-Rex v6.0 — Full Alive Biomechanical Gait Controller
=====================================================================
Pure Python 3 / MicroPython-compatible (uses ONLY stdlib `math`) bipedal
walking gait generator for the T-Rex v6.0 articulated chassis:
    Mode B: Spektrum DX8 -> Lemon Rx LM0080/AR620 -> ESP32/RP2040 -> PCA9685 (16-ch)

Key v6.0 Gait Specifications:
    - 20 keyframes per full stride (k = 0..19, dt = 66.67 ms @ 0.75 Hz)
    - Natural cadence = 0.75 Hz (T = 1.333 s full L+R stride)
    - Duty Factor (DF) = 0.62 (>= 0.58 required; 0 airborne frames)
    - Lateral hip-roll sway = tanh-shaped +/-12.0 deg plateau over stance foot
    - New v6.0 lifelike channels:
        1. toe_curl_l_deg / toe_curl_r_deg     (-18 deg swing tuck -> 0 deg flat -> +22 deg push-off)
        2. ankle_pitch_l_deg / ankle_pitch_r_deg (soft digitigrade ball-of-foot touchdown & lift)
        3. neck_pitch_deg                      (avian head-bob gaze lock: -0.7 * body_pitch)
           neck_yaw_deg                        (subtle predatory scan)
        4. tail_yaw_deg                        (180 deg out-of-phase lateral counter-sway)
           tail_heave_deg                      (vertical suspension-bridge bounce, 2x stride)
        5. jaw_deg                             (rhythmic breathing 4..14 deg + roar=True -> 38 deg)
    - Servo PWM mapping: 500-2500 us (1500 us center, 180 deg nominal span)

Usage (Desktop preview & verification):
    python3 worker_ralph/firmware/trex_v6_lifelike_gait.py

Usage (MicroPython on ESP32 / RP2040 with PCA9685):
    Import `TrexV6GaitController` and `TREX_V6_SERVOS` from this file and feed
    `compute_pose(phase, roar=False)["pulses_us"]` to your PCA9685 I2C driver at 50 Hz.
"""

import math


# ---------------------------------------------------------------------------
# Servo Specifications (PCA9685 Channel Map, 500-2500 us Full-Scale Range)
# ---------------------------------------------------------------------------

PWM_MIN_US = 500
PWM_MAX_US = 2500
PWM_CENTER_US = 1500
PWM_US_PER_DEG = (PWM_MAX_US - PWM_MIN_US) / 180.0  # 11.1111 us/deg

TOE_CURL_MIN_DEG = -18.0
TOE_CURL_MAX_DEG = 22.0

JAW_BREATH_MIN_DEG = 4.0
JAW_BREATH_MAX_DEG = 14.0
JAW_ROAR_DEG = 38.0


class ServoSpec:
    """Mechanical & PWM specification for a single T-Rex v6.0 servo channel."""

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


# Default channel map: channels 0..6 match v5.0 for drop-in harness compatibility;
# channels 7..11 add digitigrade ankles, articulated toes, and tail suspension heave.
TREX_V6_SERVOS = {
    "hip_pitch_l": ServoSpec(0, "hip_pitch_l", "DS3218MG", -30.0, 30.0, direction=1),
    "hip_pitch_r": ServoSpec(1, "hip_pitch_r", "DS3218MG", -30.0, 30.0, direction=-1),
    "hip_roll": ServoSpec(2, "hip_roll", "MG996R", -18.0, 18.0, direction=1),
    "neck_pitch": ServoSpec(3, "neck_pitch", "DS3218MG", -25.0, 22.0, direction=1),
    "neck_yaw": ServoSpec(4, "neck_yaw", "MG996R", -40.0, 40.0, direction=1),
    "tail_yaw": ServoSpec(5, "tail_yaw", "MG996R", -25.0, 25.0, direction=1),
    "jaw": ServoSpec(6, "jaw", "MG90S", 0.0, 40.0, direction=1),
    "ankle_pitch_l": ServoSpec(7, "ankle_pitch_l", "MG996R", -25.0, 25.0, direction=1),
    "ankle_pitch_r": ServoSpec(8, "ankle_pitch_r", "MG996R", -25.0, 25.0, direction=-1),
    "toe_curl_l": ServoSpec(9, "toe_curl_l", "MG90S", TOE_CURL_MIN_DEG, TOE_CURL_MAX_DEG, direction=1),
    "toe_curl_r": ServoSpec(10, "toe_curl_r", "MG90S", TOE_CURL_MIN_DEG, TOE_CURL_MAX_DEG, direction=-1),
    "tail_heave": ServoSpec(11, "tail_heave", "MG996R", -20.0, 20.0, direction=1),
}


# ---------------------------------------------------------------------------
# Pure-Math Trajectory Helpers
# ---------------------------------------------------------------------------

def _wrap01(x):
    """Wrap any float phase into [0.0, 1.0)."""
    return x - math.floor(x)


def _clamp(x, lo, hi):
    """Clamp float value into [lo, hi]."""
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def _cosine_interp(a, b, t):
    """Smooth C1 cosine interpolation from a -> b over normalized t in [0, 1]."""
    u = _clamp(t, 0.0, 1.0)
    w = 0.5 - 0.5 * math.cos(math.pi * u)
    return a + (b - a) * w


def _tanh_sway(phase, amp_deg=12.0, sharpness=2.8, phase_lag_deg=-54.0):
    """
    tanh-shaped lateral hip-roll sway curve.
    Produces a smooth transition during double support and a flat +/-12 deg
    plateau over the grounded stance foot during single support.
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
        return amp_deg * math.cos(math.pi * (p / df))
    return -amp_deg * math.cos(math.pi * ((p - df) / (1.0 - df)))


def _toe_curl_profile(leg_phase, df=0.62, curl_deg=TOE_CURL_MIN_DEG, push_deg=TOE_CURL_MAX_DEG):
    """
    Articulated digitigrade toe-curl profile strictly within [-18 deg, +22 deg]:
        [0.00, 0.35) : Flat stance         -> 0.0 deg
        [0.35, 0.60) : Push-off extension  -> 0.0 deg -> +22.0 deg (dorsiflexion)
        [0.60, 0.85) : Swing tuck / curl   -> +22.0 deg -> -18.0 deg (clearance)
        [0.85, 1.00) : Pre-plant uncurl    -> -18.0 deg -> 0.0 deg
    """
    p = _wrap01(leg_phase)
    push_peak = min(0.60, df - 0.02)
    flat_end = 0.35
    curl_peak = 0.85

    if p < flat_end:
        return 0.0
    if p < push_peak:
        raw = _cosine_interp(0.0, push_deg, (p - flat_end) / (push_peak - flat_end))
    elif p < curl_peak:
        raw = _cosine_interp(push_deg, curl_deg, (p - push_peak) / (curl_peak - push_peak))
    else:
        raw = _cosine_interp(curl_deg, 0.0, (p - curl_peak) / (1.0 - curl_peak))
    return _clamp(raw, TOE_CURL_MIN_DEG, TOE_CURL_MAX_DEG)


def _ankle_pitch_profile(leg_phase, df=0.62):
    """
    Soft digitigrade ankle pitch trajectory (deg):
        + = dorsiflexion (toes up / closed ankle angle)
        - = plantarflexion (ball-of-foot push-off / toes down)
    Sequence over leg_phase in [0, 1):
        [0.00, 0.10) : Soft ball-of-foot touchdown yield (0 -> -6 deg)
        [0.10, 0.35) : Mid-stance load settle (-6 -> +2 deg)
        [0.35, 0.62) : Propulsive push-off plantarflexion (+2 -> -15 deg)
        [0.62, 0.85) : Swing clearance lift (-15 -> +12 deg)
        [0.85, 1.00) : Soft pre-touchdown alignment (+12 -> 0 deg)
    """
    p = _wrap01(leg_phase)
    if p < 0.10:
        return _cosine_interp(0.0, -6.0, p / 0.10)
    if p < 0.35:
        return _cosine_interp(-6.0, 2.0, (p - 0.10) / 0.25)
    if p < df:
        return _cosine_interp(2.0, -15.0, (p - 0.35) / (df - 0.35))
    if p < 0.85:
        return _cosine_interp(-15.0, 12.0, (p - df) / (0.85 - df))
    return _cosine_interp(12.0, 0.0, (p - 0.85) / 0.15)


def _phase_label(phase, df=0.62):
    """Map full-stride phase [0, 1) to the 5-phase quasi-static stage name."""
    p = _wrap01(phase)
    ds_half = (2.0 * df - 1.0) / 2.0  # 0.12 for DF = 0.62
    half_p = p if p < 0.5 else p - 0.5
    side = "R" if p < 0.5 else "L"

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
# Main v6.0 Lifelike Gait Controller
# ---------------------------------------------------------------------------

class TrexV6GaitController:
    """
    Generates 20-keyframe lifelike T-Rex v6.0 walking poses and PCA9685
    PWM pulse widths (us) using only Python stdlib `math`.
    """

    def __init__(
        self,
        num_keyframes=20,
        duty_factor=0.62,
        cadence_hz=0.75,
        hip_pitch_amp_deg=16.0,
        hip_roll_amp_deg=12.0,
        sway_sharpness=2.8,
        tail_counterbalance_deg=12.0,
        tail_heave_amp_deg=5.5,
        tail_heave_lag_deg=35.0,
        body_pitch_amp_deg=4.5,
        head_bob_gain=-0.7,
        neck_yaw_amp_deg=4.5,
        jaw_breath_min_deg=JAW_BREATH_MIN_DEG,
        jaw_breath_max_deg=JAW_BREATH_MAX_DEG,
        jaw_roar_deg=JAW_ROAR_DEG,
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
        self.tail_heave_amp_deg = tail_heave_amp_deg
        self.tail_heave_lag_deg = tail_heave_lag_deg
        self.body_pitch_amp_deg = body_pitch_amp_deg
        self.head_bob_gain = head_bob_gain
        self.neck_yaw_amp_deg = neck_yaw_amp_deg
        self.jaw_breath_min_deg = jaw_breath_min_deg
        self.jaw_breath_max_deg = jaw_breath_max_deg
        self.jaw_roar_deg = jaw_roar_deg
        self.servos = servos if servos is not None else TREX_V6_SERVOS

    def compute_jaw_deg(self, phase, roar=False):
        """
        Slow rhythmic breathing pulse between 4 deg and 14 deg, or roar override
        to 38 deg when `roar=True`.
        """
        if roar:
            return self.jaw_roar_deg
        mid = 0.5 * (self.jaw_breath_min_deg + self.jaw_breath_max_deg)
        amp = 0.5 * (self.jaw_breath_max_deg - self.jaw_breath_min_deg)
        return mid - amp * math.cos(2.0 * math.pi * _wrap01(phase))

    def compute_pose(self, phase, roar=False, scan_offset_deg=0.0):
        """
        Compute v6.0 joint angles (deg), PWM pulse widths (us), and stance flags
        at normalized stride phase in [0.0, 1.0).
        """
        p = _wrap01(phase)
        df = self.duty_factor

        # Left leg leads at p; right leg offset by 180 deg (0.5 stride)
        l_phase = p
        r_phase = _wrap01(p + 0.5)
        l_stance = l_phase < df
        r_stance = r_phase < df

        hip_pitch_l = _hip_pitch_profile(l_phase, df=df, amp_deg=self.hip_pitch_amp_deg)
        hip_pitch_r = _hip_pitch_profile(r_phase, df=df, amp_deg=self.hip_pitch_amp_deg)

        # Articulated digitigrade ankle & toe channels
        ankle_pitch_l = _ankle_pitch_profile(l_phase, df=df)
        ankle_pitch_r = _ankle_pitch_profile(r_phase, df=df)
        toe_curl_l = _toe_curl_profile(l_phase, df=df)
        toe_curl_r = _toe_curl_profile(r_phase, df=df)

        # tanh-shaped +/-12 deg lateral sway shifts CoM over grounded stance foot
        hip_roll = _tanh_sway(
            p,
            amp_deg=self.hip_roll_amp_deg,
            sharpness=self.sway_sharpness,
            phase_lag_deg=-54.0,
        )

        # Tail yaw: exact 180 deg out-of-phase lateral counter-sway
        tail_yaw = -self.tail_counterbalance_deg * (hip_roll / self.hip_roll_amp_deg)

        # Tail heave: vertical suspension-bridge bounce at 2x stride frequency
        tail_heave = self.tail_heave_amp_deg * math.sin(
            4.0 * math.pi * p - math.radians(self.tail_heave_lag_deg)
        )

        # Body pitch nods once per footfall (2x stride frequency)
        body_pitch = self.body_pitch_amp_deg * math.sin(4.0 * math.pi * p)

        # Avian head-bob gaze lock: -0.7 * body_pitch
        neck_pitch = self.head_bob_gain * body_pitch

        # Subtle predatory neck scan (counter-yaw + optional slow look offset)
        neck_yaw = -self.neck_yaw_amp_deg * math.sin(2.0 * math.pi * p) + scan_offset_deg

        # Rhythmic breathing jaw pulse (4..14 deg) or roar override (38 deg)
        jaw = self.compute_jaw_deg(p, roar=roar)

        angles = {
            "hip_pitch_l": hip_pitch_l,
            "hip_pitch_r": hip_pitch_r,
            "hip_roll": hip_roll,
            "ankle_pitch_l": ankle_pitch_l,
            "ankle_pitch_r": ankle_pitch_r,
            "toe_curl_l": toe_curl_l,
            "toe_curl_r": toe_curl_r,
            "neck_pitch": neck_pitch,
            "neck_yaw": neck_yaw,
            "tail_yaw": tail_yaw,
            "tail_heave": tail_heave,
            "jaw": jaw,
        }
        pulses_us = {name: self.servos[name].angle_to_us(deg) for name, deg in angles.items()}

        return {
            "phase": p,
            "label": _phase_label(p, df=df),
            "l_stance": l_stance,
            "r_stance": r_stance,
            "body_pitch_deg": body_pitch,
            # Explicit v6.0 named outputs
            "toe_curl_l_deg": toe_curl_l,
            "toe_curl_r_deg": toe_curl_r,
            "ankle_pitch_l_deg": ankle_pitch_l,
            "ankle_pitch_r_deg": ankle_pitch_r,
            "neck_pitch_deg": neck_pitch,
            "neck_yaw_deg": neck_yaw,
            "tail_yaw_deg": tail_yaw,
            "tail_heave_deg": tail_heave,
            "jaw_deg": jaw,
            # Dict maps for PCA9685 loop drivers
            "angles": angles,
            "pulses_us": pulses_us,
        }

    def generate_cycle(self, roar=False):
        """Generate the full 20-keyframe lifelike walk cycle."""
        frames = []
        for k in range(self.num_keyframes):
            p = k / float(self.num_keyframes)
            frame = self.compute_pose(p, roar=roar)
            frame["index"] = k
            frame["time_s"] = k * self.step_dt_s
            frames.append(frame)
        return frames

    def verify_cycle(self, frames, min_df=0.58, max_deg_per_step=None):
        """
        Verify v6.0 gait safety, smoothness, and biomechanical bounds:
          1. Configured and sampled Duty Factor >= min_df (0.58)
          2. Zero airborne frames across the entire cycle
          3. Toe curl strictly inside [-18.0 deg, +22.0 deg]
          4. Cyclic frame-to-frame step limits (no excessive jumps)
          5. Every PWM pulse width strictly inside [500, 2500] us
          6. Avian gaze-lock ratio == -0.7 * body_pitch
          7. Tail yaw 180 deg out of phase with lateral hip roll
          8. Jaw breathing pulse within [4, 14] deg (and roar override == 38 deg)
        """
        if max_deg_per_step is None:
            # Per-channel limits reflecting real servo torque/speed envelopes
            max_deg_per_step = {
                "hip_pitch_l": 8.5,
                "hip_pitch_r": 8.5,
                "hip_roll": 8.5,
                "neck_pitch": 4.0,
                "neck_yaw": 4.0,
                "tail_yaw": 8.5,
                "tail_heave": 4.5,
                "jaw": 3.0,
                "ankle_pitch_l": 12.0,
                "ankle_pitch_r": 12.0,
                "toe_curl_l": 14.0,
                "toe_curl_r": 14.0,
            }

        n = len(frames)
        l_stance_frac = sum(1 for f in frames if f["l_stance"]) / float(n)
        r_stance_frac = sum(1 for f in frames if f["r_stance"]) / float(n)
        double_support_frames = sum(1 for f in frames if f["l_stance"] and f["r_stance"])
        airborne_frames = sum(1 for f in frames if not f["l_stance"] and not f["r_stance"])

        max_step = {}
        step_limit_ok = True
        for joint in self.servos:
            worst = 0.0
            for k in range(n):
                a0 = frames[k]["angles"][joint]
                a1 = frames[(k + 1) % n]["angles"][joint]
                worst = max(worst, abs(a1 - a0))
            max_step[joint] = worst
            limit = max_deg_per_step[joint] if isinstance(max_deg_per_step, dict) else max_deg_per_step
            if worst > limit:
                step_limit_ok = False

        worst_joint = max(max_step, key=lambda j: max_step[j])
        worst_delta = max_step[worst_joint]

        toe_vals = [f["toe_curl_l_deg"] for f in frames] + [f["toe_curl_r_deg"] for f in frames]
        toe_min = min(toe_vals)
        toe_max = max(toe_vals)
        toe_bounds_ok = (toe_min >= TOE_CURL_MIN_DEG) and (toe_max <= TOE_CURL_MAX_DEG)

        jaw_vals = [f["jaw_deg"] for f in frames]
        jaw_breath_ok = (min(jaw_vals) >= JAW_BREATH_MIN_DEG - 1e-6) and (max(jaw_vals) <= JAW_BREATH_MAX_DEG + 1e-6)
        roar_pose = self.compute_pose(0.0, roar=True)
        roar_ok = abs(roar_pose["jaw_deg"] - self.jaw_roar_deg) < 1e-6

        gaze_lock_err = max(
            abs(f["neck_pitch_deg"] - (-0.7 * f["body_pitch_deg"])) for f in frames
        )
        gaze_lock_ok = gaze_lock_err < 1e-6

        tail_phase_err = max(
            abs(f["tail_yaw_deg"] + (self.tail_counterbalance_deg / self.hip_roll_amp_deg) * f["angles"]["hip_roll"])
            for f in frames
        )
        tail_phase_ok = tail_phase_err < 1e-6

        min_us = min(min(f["pulses_us"].values()) for f in frames)
        max_us = max(max(f["pulses_us"].values()) for f in frames)
        roar_us = roar_pose["pulses_us"]["jaw"]
        pwm_ok = (min_us >= PWM_MIN_US) and (max_us <= PWM_MAX_US) and (PWM_MIN_US <= roar_us <= PWM_MAX_US)

        checks = {
            "configured_df_ok": self.duty_factor >= min_df,
            "sampled_df_ok": (l_stance_frac >= min_df) and (r_stance_frac >= min_df),
            "zero_airborne_frames": airborne_frames == 0,
            "toe_curl_bounds_ok": toe_bounds_ok,
            "smooth_transitions_ok": step_limit_ok,
            "pwm_bounds_ok": pwm_ok,
            "gaze_lock_ok": gaze_lock_ok,
            "tail_counter_sway_ok": tail_phase_ok,
            "jaw_breathing_ok": jaw_breath_ok,
            "jaw_roar_override_ok": roar_ok,
        }

        return {
            "passed": all(checks.values()),
            "checks": checks,
            "configured_df": self.duty_factor,
            "l_stance_frac": l_stance_frac,
            "r_stance_frac": r_stance_frac,
            "double_support_frames": double_support_frames,
            "airborne_frames": airborne_frames,
            "toe_min_deg": toe_min,
            "toe_max_deg": toe_max,
            "jaw_min_deg": min(jaw_vals),
            "jaw_max_deg": max(jaw_vals),
            "roar_deg": roar_pose["jaw_deg"],
            "roar_us": roar_us,
            "max_deg_per_step": max_step,
            "max_deg_per_step_limits": max_deg_per_step,
            "worst_joint": worst_joint,
            "worst_delta_deg": worst_delta,
            "min_pulse_us": min_us,
            "max_pulse_us": max_us,
            "gaze_lock_err": gaze_lock_err,
            "tail_phase_err": tail_phase_err,
        }


# ---------------------------------------------------------------------------
# CLI Preview & Self-Test
# ---------------------------------------------------------------------------

def print_preview():
    ctrl = TrexV6GaitController(num_keyframes=20, duty_factor=0.62, cadence_hz=0.75)
    frames = ctrl.generate_cycle(roar=False)
    report = ctrl.verify_cycle(frames, min_df=0.58)

    print("=" * 134)
    print("T-REX v6.0 LIFELIKE GAIT PREVIEW — 20 KEYFRAMES | DF = %.2f | CADENCE = %.2f Hz (T = %.3f s, dt = %.1f ms)"
          % (ctrl.duty_factor, ctrl.cadence_hz, ctrl.stride_period_s, ctrl.step_dt_s * 1000.0))
    print("=" * 134)
    print("%-3s %-6s %-10s %-4s | %-6s %-6s %-6s %-6s %-6s %-6s %-6s %-6s %-6s %-6s"
          % ("K", "t(s)", "Stage", "Feet",
             "HipL", "Roll", "AnkL", "AnkR", "ToeL", "ToeR", "NeckP", "NeckY", "TailY", "TailH"))
    print("-" * 134)

    for f in frames:
        feet = ("L" if f["l_stance"] else ".") + ("R" if f["r_stance"] else ".")
        a = f["angles"]
        print(
            "%02d  %-6.3f %-10s %-4s | %+5.1f  %+5.1f  %+5.1f  %+5.1f  %+5.1f  %+5.1f  %+5.1f  %+5.1f  %+5.1f  %+5.1f  (jaw=%4.1f°)"
            % (
                f["index"],
                f["time_s"],
                f["label"],
                feet,
                a["hip_pitch_l"],
                a["hip_roll"],
                f["ankle_pitch_l_deg"],
                f["ankle_pitch_r_deg"],
                f["toe_curl_l_deg"],
                f["toe_curl_r_deg"],
                f["neck_pitch_deg"],
                f["neck_yaw_deg"],
                f["tail_yaw_deg"],
                f["tail_heave_deg"],
                f["jaw_deg"],
            )
        )

    print("-" * 134)
    print("VERIFICATION SUMMARY")
    print("  Configured DF       : %.2f (min 0.58) -> %s" % (report["configured_df"], "PASS" if report["checks"]["configured_df_ok"] else "FAIL"))
    print("  Sampled Stance DF   : L=%.2f, R=%.2f (min 0.58) -> %s" % (report["l_stance_frac"], report["r_stance_frac"], "PASS" if report["checks"]["sampled_df_ok"] else "FAIL"))
    print("  Double Support      : %d / %d frames | Airborne: %d -> %s" % (report["double_support_frames"], len(frames), report["airborne_frames"], "PASS" if report["checks"]["zero_airborne_frames"] else "FAIL"))
    print("  Toe Curl Range      : %+.1f° .. %+.1f° (bounds -18.0°..+22.0°) -> %s" % (report["toe_min_deg"], report["toe_max_deg"], "PASS" if report["checks"]["toe_curl_bounds_ok"] else "FAIL"))
    print("  Head Gaze Lock Err  : %.2e deg (-0.7 * body_pitch) -> %s" % (report["gaze_lock_err"], "PASS" if report["checks"]["gaze_lock_ok"] else "FAIL"))
    print("  Tail Counter-Sway   : err=%.2e deg (180° out-of-phase) -> %s" % (report["tail_phase_err"], "PASS" if report["checks"]["tail_counter_sway_ok"] else "FAIL"))
    print("  Jaw Breath / Roar   : %.1f°..%.1f° (roar=%.1f° / %d us) -> %s" % (report["jaw_min_deg"], report["jaw_max_deg"], report["roar_deg"], report["roar_us"], "PASS" if (report["checks"]["jaw_breathing_ok"] and report["checks"]["jaw_roar_override_ok"]) else "FAIL"))
    print("  Max deg/step (cyc.) : " + ", ".join("%s=%.2f°" % (k, v) for k, v in report["max_deg_per_step"].items()))
    print("  Cyclic Smoothness   : worst=%s (%.2f°/step) -> %s" % (report["worst_joint"], report["worst_delta_deg"], "PASS" if report["checks"]["smooth_transitions_ok"] else "FAIL"))
    print("  PWM Range Observed  : %d us .. %d us (bounds 500..2500 us) -> %s" % (report["min_pulse_us"], report["max_pulse_us"], "PASS" if report["checks"]["pwm_bounds_ok"] else "FAIL"))
    print("  OVERALL             : %s" % ("PASS" if report["passed"] else "FAIL"))
    print("=" * 134)

    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    print_preview()
