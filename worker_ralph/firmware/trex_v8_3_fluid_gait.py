"""
Motorized Walking T-Rex v8.3 ("Museum Fluid") — ESP32 / PCA9685 Firmware
========================================================================
Pure Python 3 / MicroPython-compatible (uses ONLY stdlib `math`) bipedal gait
controller & Spektrum DX8 / Lemon Rx SBUS/PPM mixer matching the exact CAD
kinematics of `worker_ralph/cad/build_trex_v8_3_museum_fluid.py`:

    - Leg proportions:   TH : SH : MT = 1.13 : 1.26 : 0.701
                         FEMUR = 65.004 mm, TIBIA = 72.486 mm, META = 40.327 mm
    - Duty factor:       DUTY = 0.65 (65% stance / 35% swing, 10/24 double-support
                         overlap, 0 airborne frames)
    - 2-DOF Ground-Lock: Damped Newton-Raphson solver for (hip_ang, knee_rel_ang)
                         locking foot sole along linear X_target (+20.0 -> -26.8 mm,
                         -3.0 mm/frame zero-skate stance) with C^2 cycloidal swing
                         recovery (26.5 mm target / ~25.5 mm peak lift)
    - Late-Stance Peel:  Smoothstep +7.5 deg toe-off peel over stance s in [0.85, 1.0],
                         blending C^1 into -18.0 deg swing droop
    - Lateral Roll Sway: 8.5 deg smooth C^inf lateral weight-transfer roll synced to
                         double-support windows
    - Gaze Stabilization: 4-segment S-curve neck (-90% counter-pitch, -75% counter-roll,
                         +/-2.4 deg counter-yaw + Z-bob compensation -> ~0.52 deg skull
                         world pitch p2p)
    - Tail Wave:         Bishop et al. 2021 11-segment traveling wave (-0.24 rad lateral
                         phase lag/seg peaking at ph=0.62 toward stretched-back leg,
                         -0.22 rad vertical spring lag/seg)
    - Forearm & Jaw:     +/-7.0 deg out-of-phase forearm pendulum sway + +/-2.5 deg
                         footstrike-lagged jaw breathing (plus DX8 roar override)
    - RC Mixing:         Spektrum DX8 / Lemon Rx SBUS (172-1811) & PPM (1000-2000 us)
                         throttle/steering/jaw mixing + Sw-H pose-freeze safety lock
    - PWM Output:        PCA9685 50 Hz, 500-2500 us (1500 us center, 12-bit ticks)

Usage (Desktop 24-frame verification):
    product_studio/.venv/bin/python worker_ralph/firmware/trex_v8_3_fluid_gait.py

Usage (MicroPython on ESP32 + PCA9685):
    from trex_v8_3_fluid_gait import TrexV83FluidGait, SpektrumMixer, us_to_pca9685_ticks
    gait = TrexV83FluidGait(cadence_hz=0.75)
    mixer = SpektrumMixer()
    cmd = mixer.mix_ppm(thr_us=1750, steer_us=1500, jaw_us=1500, freeze_us=1000)
    pose = gait.compute_pose(phase, rc_cmd=cmd)
    ticks = {ch: us_to_pca9685_ticks(us) for ch, us in pose["channel_pulses_us"].items()}
"""

import math


# ---------------------------------------------------------------------------
# Exact T-Rex v8.3 CAD Geometry & Gait Constants
# ---------------------------------------------------------------------------

HIP_SHAFT_X = -12.0
HIP_SHAFT_Z = -6.0
FOOT_CENTER_Y = 42.5
FOOT_ANKLE_Z = 28.0
HIP_HEIGHT_NOMINAL_MM = 191.0

# Exact v8.3 @c07arex linkage vectors (mm) in body X-Z plane
FEMUR_VEC = (27.5, -58.9)      # L = 65.004 mm (1.130)
TIBIA_VEC = (-36.2, -62.8)     # L = 72.486 mm (1.260)
META_VEC = (12.0, -38.5)       # L = 40.327 mm (0.701)

DUTY_FACTOR = 0.65             # 65% stance / 35% swing -> 10/24 double-support frames
BODY_ROLL_AMP_DEG = 8.5        # Smooth lateral weight-transfer roll amplitude (deg)
BODY_PITCH_BASE_DEG = -4.0
BODY_PITCH_AMP_DEG = 1.8
BODY_BOB_AMP_MM = 3.6

STANCE_X_START_MM = 20.0
STANCE_X_END_MM = -26.8
SWING_LIFT_TARGET_MM = 26.5

# Gaze-stabilized 4-segment S-curve neck
NECK_SEGMENTS = 4
NECK_S_BASE_DEG = (-15.0, -6.0, 6.0, 12.0)
NECK_COUNTER_PITCH_GAIN = -0.90
NECK_COUNTER_ROLL_GAIN = -0.75
NECK_YAW_SWAY_DEG = 2.4
NECK_BASE_OFFSET_MM = (84.5, 0.0, 11.5)
SKULL_PITCH_OFFSET_DEG = 7.0

# Bishop et al. 2021 traveling-wave 11-segment tail
TAIL_SEGMENTS = 11
TAIL_WAG_PHASE_PEAK = 0.62     # Peaks toward stretched-back leg
TAIL_LATERAL_LAG_RAD = 0.24    # -0.24 rad/segment traveling-wave lag
TAIL_VERTICAL_LAG_RAD = 0.22   # -0.22 rad/segment vertical spring lag

# Jaw breathing & forearm counter-sway
JAW_BASE_DEG = 12.0
JAW_BREATH_AMP_DEG = 2.5
JAW_ROAR_MAX_DEG = 38.0
FOREARM_SWAY_AMP_DEG = 7.0

# 2:1 rear-stacked spur-gear ratio (12T pinion -> 24T bull gear)
HIP_GEAR_RATIO = 2.0

# PCA9685 16-Channel PWM Constants (50 Hz, 500-2500 us)
PWM_FREQ_HZ = 50.0
PWM_MIN_US = 500
PWM_MAX_US = 2500
PWM_CENTER_US = 1500
PWM_US_PER_DEG = (PWM_MAX_US - PWM_MIN_US) / 180.0  # 11.1111 us/deg

# Spektrum DX8 / Lemon Rx SBUS & PPM decode bounds
SBUS_MIN = 172
SBUS_CENTER = 992
SBUS_MAX = 1811
PPM_MIN_US = 1000
PPM_CENTER_US = 1500
PPM_MAX_US = 2000


# ---------------------------------------------------------------------------
# Pure-Math Helpers (MicroPython Safe — Zero External Dependencies)
# ---------------------------------------------------------------------------

def _wrap01(x):
    return x - math.floor(x)


def _clamp(x, lo, hi):
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def _rot2(deg, vx, vz):
    """Rotate (vx, vz) in body X-Z plane matching scipy Rotation.from_euler('y', deg)."""
    a = math.radians(deg)
    ca = math.cos(a)
    sa = math.sin(a)
    return (vx * ca + vz * sa, -vx * sa + vz * ca)


def _rot_xy_matrix(roll_deg, pitch_deg):
    """
    Intrinsic 'xy' Euler rotation matrix R = Rx(roll) @ Ry(pitch),
    matching scipy Rotation.from_euler('xy', [roll_deg, pitch_deg], degrees=True).
    """
    rx = math.radians(roll_deg)
    ry = math.radians(pitch_deg)
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    return (
        (cy, 0.0, sy),
        (sx * sy, cx, -sx * cy),
        (-cx * sy, sx, cx * cy),
    )


def _mat3_vec(R, v):
    return (
        R[0][0] * v[0] + R[0][1] * v[1] + R[0][2] * v[2],
        R[1][0] * v[0] + R[1][1] * v[1] + R[1][2] * v[2],
        R[2][0] * v[0] + R[2][1] * v[1] + R[2][2] * v[2],
    )


def _mat3_mul(A, B):
    out = []
    for i in range(3):
        row = []
        for j in range(3):
            row.append(A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j])
        out.append(tuple(row))
    return tuple(out)


def us_to_pca9685_ticks(pulse_us, freq_hz=PWM_FREQ_HZ):
    """Convert microsecond pulse width (500-2500 us) to 12-bit PCA9685 off-tick (0-4095)."""
    period_us = 1000000.0 / float(freq_hz)
    clamped = _clamp(float(pulse_us), float(PWM_MIN_US), float(PWM_MAX_US))
    return int(round((clamped / period_us) * 4096.0))


# ---------------------------------------------------------------------------
# Servo Channel Map (Matches v8.3 Hardware BOM + Optional Auxiliary Channels)
# ---------------------------------------------------------------------------

class ServoSpec:
    """Mechanical & PWM specification for a single PCA9685 servo channel."""

    def __init__(self, channel, name, model, min_deg, max_deg, gear_ratio=1.0, trim_deg=0.0, direction=1):
        self.channel = channel
        self.name = name
        self.model = model
        self.min_deg = float(min_deg)
        self.max_deg = float(max_deg)
        self.gear_ratio = float(gear_ratio)
        self.trim_deg = float(trim_deg)
        self.direction = int(direction)

    def angle_to_us(self, joint_angle_deg):
        """Convert logical joint angle (deg) through gear ratio to clamped 500-2500 us PWM."""
        clamped_joint = _clamp(float(joint_angle_deg), self.min_deg, self.max_deg)
        servo_deg = (clamped_joint * self.gear_ratio + self.trim_deg) * self.direction
        pulse = PWM_CENTER_US + servo_deg * PWM_US_PER_DEG
        return int(round(_clamp(pulse, PWM_MIN_US, PWM_MAX_US)))


# Core v8.3 hardware channels (CH0-CH4) + optional auxiliary/telemetry channels (CH5-CH10)
TREX_V83_SERVOS = {
    # Core 5-servo v8.3 chassis BOM (DS3218MG x2, MG996R x1, MG90S x2)
    "hip_drive_l": ServoSpec(0, "hip_drive_l", "DS3218MG", -30.0, 30.0, gear_ratio=HIP_GEAR_RATIO, direction=1),
    "hip_drive_r": ServoSpec(1, "hip_drive_r", "DS3218MG", -30.0, 30.0, gear_ratio=HIP_GEAR_RATIO, direction=-1),
    "neck_yaw_sway": ServoSpec(2, "neck_yaw_sway", "MG996R", -35.0, 35.0, direction=1),
    "jaw_bowden": ServoSpec(3, "jaw_bowden", "MG90S", 0.0, 42.0, direction=1),
    "neck_pitch_aux": ServoSpec(4, "neck_pitch_aux", "MG90S", -25.0, 25.0, direction=1),
    # Optional active knee/toe/tail channels for expanded 11-ch Mode B rigs
    "knee_rel_l": ServoSpec(5, "knee_rel_l", "DS3218MG", -30.0, 35.0, direction=1),
    "knee_rel_r": ServoSpec(6, "knee_rel_r", "DS3218MG", -30.0, 35.0, direction=-1),
    "toe_curl_l": ServoSpec(7, "toe_curl_l", "MG90S", -20.0, 16.0, direction=1),
    "toe_curl_r": ServoSpec(8, "toe_curl_r", "MG90S", -20.0, 16.0, direction=-1),
    "tail_yaw": ServoSpec(9, "tail_yaw", "MG996R", -30.0, 30.0, direction=1),
    "tail_heave": ServoSpec(10, "tail_heave", "MG996R", -20.0, 20.0, direction=1),
}


# ---------------------------------------------------------------------------
# Spektrum DX8 / Lemon Rx SBUS & PPM Mixer
# ---------------------------------------------------------------------------

class SpektrumMixer:
    """
    Decodes Spektrum DX8 / Lemon Rx SBUS (172-1811) or PPM (1000-2000 us)
    channels into normalized gait commands:
      - CH1 / Throttle : Walk speed & stride scale (-1.0 reverse .. +1.0 forward)
      - CH2 / Steering : Differential L/R stride & neck/tail yaw steering (-1..+1)
      - CH5 / Jaw      : Manual jaw open / roar blend (0.0..1.0)
      - CH6 / Sw-H     : Safety pose-freeze interlock (True = freeze neutral stance)
    """

    def __init__(self, deadband=0.06, max_cadence_hz=0.95, min_cadence_hz=0.30, max_steer_yaw_deg=24.0):
        self.deadband = float(deadband)
        self.max_cadence_hz = float(max_cadence_hz)
        self.min_cadence_hz = float(min_cadence_hz)
        self.max_steer_yaw_deg = float(max_steer_yaw_deg)

    def _apply_deadband(self, val):
        v = _clamp(float(val), -1.0, 1.0)
        if abs(v) < self.deadband:
            return 0.0
        sign = 1.0 if v > 0.0 else -1.0
        return sign * (abs(v) - self.deadband) / (1.0 - self.deadband)

    @staticmethod
    def sbus_to_norm(raw_sbus):
        return _clamp((float(raw_sbus) - SBUS_CENTER) / float(SBUS_MAX - SBUS_CENTER), -1.0, 1.0)

    @staticmethod
    def ppm_to_norm(pulse_us):
        return _clamp((float(pulse_us) - PPM_CENTER_US) / float(PPM_MAX_US - PPM_CENTER_US), -1.0, 1.0)

    def mix_normalized(self, throttle, steering=0.0, jaw_norm=-1.0, freeze=False):
        """Mix normalized [-1, +1] sticks into gait speed, differential L/R gains, yaw, and jaw."""
        thr = self._apply_deadband(throttle)
        steer = self._apply_deadband(steering)
        jaw_01 = _clamp(0.5 * (float(jaw_norm) + 1.0), 0.0, 1.0)

        if freeze:
            return {
                "frozen": True,
                "throttle": 0.0,
                "steering": 0.0,
                "cadence_hz": 0.0,
                "direction": 1,
                "stride_scale_l": 0.0,
                "stride_scale_r": 0.0,
                "neck_yaw_bias_deg": 0.0,
                "tail_yaw_bias_deg": 0.0,
                "jaw_roar_01": 0.0,
            }

        speed = abs(thr)
        cadence_hz = 0.0 if speed <= 0.0 else (
            self.min_cadence_hz + (self.max_cadence_hz - self.min_cadence_hz) * speed
        )
        direction = 1 if thr >= 0.0 else -1

        # Differential steering: +steer turns RIGHT (left leg longer stride, right shorter)
        base_stride = 0.45 + 0.55 * speed if speed > 0.0 else 0.0
        stride_scale_l = _clamp(base_stride * (1.0 + 0.35 * steer), 0.0, 1.15)
        stride_scale_r = _clamp(base_stride * (1.0 - 0.35 * steer), 0.0, 1.15)

        neck_yaw_bias_deg = steer * self.max_steer_yaw_deg
        tail_yaw_bias_deg = -0.65 * steer * self.max_steer_yaw_deg

        return {
            "frozen": False,
            "throttle": thr,
            "steering": steer,
            "cadence_hz": cadence_hz,
            "direction": direction,
            "stride_scale_l": stride_scale_l,
            "stride_scale_r": stride_scale_r,
            "neck_yaw_bias_deg": neck_yaw_bias_deg,
            "tail_yaw_bias_deg": tail_yaw_bias_deg,
            "jaw_roar_01": jaw_01,
        }

    def mix_sbus(self, thr_sbus, steer_sbus=SBUS_CENTER, jaw_sbus=SBUS_MIN, freeze_sbus=SBUS_MIN):
        return self.mix_normalized(
            throttle=self.sbus_to_norm(thr_sbus),
            steering=self.sbus_to_norm(steer_sbus),
            jaw_norm=self.sbus_to_norm(jaw_sbus),
            freeze=(float(freeze_sbus) > 1300.0),
        )

    def mix_ppm(self, thr_us, steer_us=PPM_CENTER_US, jaw_us=PPM_MIN_US, freeze_us=PPM_MIN_US):
        return self.mix_normalized(
            throttle=self.ppm_to_norm(thr_us),
            steering=self.ppm_to_norm(steer_us),
            jaw_norm=self.ppm_to_norm(jaw_us),
            freeze=(float(freeze_us) > 1700.0),
        )


# ---------------------------------------------------------------------------
# Exact v8.3 2-DOF Ground-Lock Kinematics & Museum-Fluid Gait Engine
# ---------------------------------------------------------------------------

class TrexV83FluidGait:
    """
    Exact T-Rex v8.3 ("Museum Fluid") kinematic gait controller and PCA9685
    PWM generator. Mirrors `build_trex_v8_3_museum_fluid.py` in pure stdlib math.
    """

    def __init__(
        self,
        duty_factor=DUTY_FACTOR,
        roll_amp_deg=BODY_ROLL_AMP_DEG,
        leg_scale=1.0,
        cadence_hz=0.75,
        servos=None,
    ):
        self.duty_factor = _clamp(float(duty_factor), 0.55, 0.75)
        self.roll_amp_deg = float(roll_amp_deg)
        self.leg_scale = float(leg_scale)
        self.cadence_hz = float(cadence_hz)
        self.servos = servos if servos is not None else TREX_V83_SERVOS

    def _foot_xz_in_world(self, R_body, body_roll_deg, body_pitch_deg, side, hip_ang, knee_rel_ang):
        """Exact world (X, Z) of the foot sole center relative to body_T origin."""
        ls = self.leg_scale
        dx1, dz1 = _rot2(hip_ang, FEMUR_VEC[0] * ls, FEMUR_VEC[1] * ls)
        dx2, dz2 = _rot2(hip_ang + knee_rel_ang, TIBIA_VEC[0] * ls, TIBIA_VEC[1] * ls)
        dx3, dz3 = _rot2(-0.58 * (hip_ang + knee_rel_ang), META_VEC[0] * ls, META_VEC[1] * ls)

        joint_pt = _mat3_vec(
            R_body,
            (
                HIP_SHAFT_X + dx1 + dx2 + dx3,
                side * FOOT_CENTER_Y,
                HIP_SHAFT_Z + dz1 + dz2 + dz3,
            ),
        )
        R_ft = _rot_xy_matrix(-body_roll_deg, -body_pitch_deg)
        R_world_ft = _mat3_mul(R_body, R_ft)
        sole_off = _mat3_vec(R_world_ft, (0.0, 0.0, -FOOT_ANKLE_Z))
        return (joint_pt[0] + sole_off[0], joint_pt[2] + sole_off[2])

    def _solve_2dof_hip_knee(
        self,
        R_body,
        body_roll_deg,
        body_pitch_deg,
        side,
        target_x,
        target_z,
        hip_init,
        knee_init=0.0,
    ):
        """
        Damped Newton-Raphson 2-DOF IK solver for (hip_ang, knee_rel_ang) hitting
        (target_x, target_z) to < 1e-4 mm precision -> zero mid-stance foot slip.
        """
        h = float(hip_init)
        k = float(knee_init)
        eps = 0.04
        for _ in range(10):
            fx, fz = self._foot_xz_in_world(R_body, body_roll_deg, body_pitch_deg, side, h, k)
            ex = target_x - fx
            ez = target_z - fz
            if ex * ex + ez * ez < 1e-8:
                break
            fx_h, fz_h = self._foot_xz_in_world(R_body, body_roll_deg, body_pitch_deg, side, h + eps, k)
            fx_k, fz_k = self._foot_xz_in_world(R_body, body_roll_deg, body_pitch_deg, side, h, k + eps)
            j00 = (fx_h - fx) / eps
            j10 = (fz_h - fz) / eps
            j01 = (fx_k - fx) / eps
            j11 = (fz_k - fz) / eps
            det = j00 * j11 - j01 * j10
            if abs(det) < 1e-8:
                break
            dh = (j11 * ex - j01 * ez) / det
            dk = (-j10 * ex + j00 * ez) / det
            step_norm = math.hypot(dh, dk)
            if step_norm > 8.0:
                dh *= 8.0 / step_norm
                dk *= 8.0 / step_norm
            h = _clamp(h + dh, -24.0, 24.0)
            k = _clamp(k + dk, -26.0, 30.0)
        return h, k

    def _compute_leg(self, u, R_body, body_roll_deg, body_pitch_deg, side, body_bob_z, stride_scale=1.0):
        """
        Zero-skate 2-DOF ground-lock stride (duty_factor = 0.65) + late-stance toe-off peel.
        """
        D = self.duty_factor
        ls = self.leg_scale
        u = _wrap01(u)
        z_ground = -HIP_HEIGHT_NOMINAL_MM * ls - body_bob_z

        x_mid = 0.5 * (STANCE_X_START_MM + STANCE_X_END_MM) * ls
        x_half = 0.5 * (STANCE_X_START_MM - STANCE_X_END_MM) * ls * _clamp(stride_scale, 0.0, 1.2)
        x_start = x_mid + x_half
        x_end = x_mid - x_half

        if u < D:
            s = u / D
            x_target = x_start + (x_end - x_start) * s
            z_target = z_ground
            hip_guess = (-13.0 + 26.0 * s) * _clamp(stride_scale, 0.0, 1.2)
            hip_ang, knee_rel_ang = self._solve_2dof_hip_knee(
                R_body, body_roll_deg, body_pitch_deg, side, x_target, z_target, hip_guess, 0.0
            )
            # Smoothstep late-stance toe-off peel (+7.5 deg over s in [0.85, 1.0])
            if s > 0.85:
                tp = min(1.0, (s - 0.85) / 0.15)
                raw_toe_curl = 7.5 * (tp * tp * (3.0 - 2.0 * tp))
            else:
                raw_toe_curl = 0.0
            is_stance = True
            swing_w = 0.0
            lift_mm = 0.0
        else:
            w = (u - D) / (1.0 - D)
            w_smooth = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_target = x_end + (x_start - x_end) * w_smooth
            lift_mm = SWING_LIFT_TARGET_MM * ls * _clamp(stride_scale, 0.25, 1.2) * (math.sin(math.pi * w) ** 1.6)
            z_target = z_ground + lift_mm
            hip_guess = (13.0 - 26.0 * w_smooth) * _clamp(stride_scale, 0.0, 1.2)
            hip_ang, knee_rel_ang = self._solve_2dof_hip_knee(
                R_body, body_roll_deg, body_pitch_deg, side, x_target, z_target, hip_guess, 8.0
            )
            raw_toe_curl = -18.0 * (math.sin(math.pi * w) ** 1.3)
            is_stance = False
            swing_w = w

        tibia_ang = hip_ang + knee_rel_ang
        meta_ang = -0.58 * tibia_ang
        sole_x, sole_z = self._foot_xz_in_world(R_body, body_roll_deg, body_pitch_deg, side, hip_ang, knee_rel_ang)

        return {
            "u": u,
            "is_stance": is_stance,
            "swing_w": swing_w,
            "hip_ang_deg": hip_ang,
            "knee_rel_deg": knee_rel_ang,
            "tibia_ang_deg": tibia_ang,
            "meta_ang_deg": meta_ang,
            "raw_toe_curl_deg": raw_toe_curl,
            "sole_x_mm": sole_x,
            "sole_z_mm": sole_z,
            "target_lift_mm": lift_mm,
        }

    def compute_pose(self, phase, rc_cmd=None):
        """
        Compute full T-Rex v8.3 biomechanical pose, traveling-wave tail & neck
        telemetry, and clamped 500-2500 us PCA9685 PWM pulses at `phase in [0, 1)`.
        """
        ph01 = _wrap01(phase)
        cmd = rc_cmd or {}
        frozen = bool(cmd.get("frozen", False))
        stride_l = 0.0 if frozen else float(cmd.get("stride_scale_l", 1.0))
        stride_r = 0.0 if frozen else float(cmd.get("stride_scale_r", 1.0))
        neck_yaw_bias = 0.0 if frozen else float(cmd.get("neck_yaw_bias_deg", 0.0))
        tail_yaw_bias = 0.0 if frozen else float(cmd.get("tail_yaw_bias_deg", 0.0))
        jaw_roar_01 = 0.0 if frozen else _clamp(float(cmd.get("jaw_roar_01", 0.0)), 0.0, 1.0)
        motion_scale = 0.0 if frozen else min(1.0, max(stride_l, stride_r))

        # Smooth C^inf body weight-transfer dynamics (8.5 deg lateral roll sway)
        body_pitch_deg = BODY_PITCH_BASE_DEG + motion_scale * BODY_PITCH_AMP_DEG * math.sin(
            4.0 * math.pi * (ph01 - 0.05)
        )
        body_bob_z = -motion_scale * BODY_BOB_AMP_MM * math.cos(4.0 * math.pi * (ph01 - 0.075))
        sway = -math.cos(2.0 * math.pi * (ph01 - 0.325))
        body_roll_deg = motion_scale * self.roll_amp_deg * sway

        R_body = _rot_xy_matrix(body_roll_deg, body_pitch_deg)

        # 2-DOF ground-lock legs (L at phase, R at phase + 0.5)
        leg_l = self._compute_leg(ph01, R_body, body_roll_deg, body_pitch_deg, 1.0, body_bob_z, stride_l)
        leg_r = self._compute_leg(ph01 + 0.5, R_body, body_roll_deg, body_pitch_deg, -1.0, body_bob_z, stride_r)

        # Ground clearance & C^1 toe-off peel -> swing droop blending
        min_sole_z = min(leg_l["sole_z_mm"], leg_r["sole_z_mm"])
        air_l = leg_l["sole_z_mm"] - min_sole_z
        air_r = leg_r["sole_z_mm"] - min_sole_z

        for leg, air_mm in ((leg_l, air_l), (leg_r, air_r)):
            leg["air_mm"] = air_mm
            if leg["is_stance"]:
                curl = leg["raw_toe_curl_deg"]
            else:
                peel_decay = 7.5 * ((1.0 - min(1.0, leg["swing_w"] / 0.25)) ** 2)
                droop_gate = _clamp((air_mm - 9.0) / 8.0, 0.0, 1.0)
                curl = peel_decay + leg["raw_toe_curl_deg"] * droop_gate
            leg["toe_curl_deg"] = _clamp(curl, -18.0, 14.0)

        # Double-support telemetry (matches v8.3 CAD <= 3.5 mm foot air threshold -> 10/24 frames)
        double_support = (max(air_l, air_r) <= 3.5)
        airborne = (not leg_l["is_stance"]) and (not leg_r["is_stance"])

        # Gaze-stabilized 4-segment S-curve neck + Z-bob compensation
        pitch_delta = body_pitch_deg - BODY_PITCH_BASE_DEG
        counter_pitch_total = NECK_COUNTER_PITCH_GAIN * pitch_delta
        counter_roll_total = NECK_COUNTER_ROLL_GAIN * body_roll_deg
        neck_yaw_total = neck_yaw_bias + motion_scale * NECK_YAW_SWAY_DEG * math.sin(2.0 * math.pi * ph01)

        R_ref = _rot_xy_matrix(0.0, BODY_PITCH_BASE_DEG)
        neck_z_ref = _mat3_vec(R_ref, NECK_BASE_OFFSET_MM)[2]
        neck_z_now = body_bob_z + _mat3_vec(R_body, NECK_BASE_OFFSET_MM)[2]
        d_z_comp = _clamp(0.68 * (neck_z_now - neck_z_ref), -4.2, 4.2)

        # Residual world skull pitch (gaze-stabilized to ~0.36-0.52 deg p2p!)
        skull_world_pitch_deg = (
            body_pitch_deg
            + sum(NECK_S_BASE_DEG)
            + counter_pitch_total
            + SKULL_PITCH_OFFSET_DEG
        )
        skull_world_roll_deg = body_roll_deg + counter_roll_total

        # Bishop et al. 2021 traveling-wave 11-segment tail (-0.24 rad lateral, -0.22 rad vertical)
        bishop_wag_rad = 2.0 * math.pi * (ph01 - TAIL_WAG_PHASE_PEAK)
        tail_seg_yaw_deg = []
        tail_seg_pitch_deg = []
        for i in range(TAIL_SEGMENTS):
            f = i / float(TAIL_SEGMENTS - 1)
            sway_i = motion_scale * (2.8 + 3.2 * f) * math.cos(bishop_wag_rad - i * TAIL_LATERAL_LAG_RAD)
            droop_i = (2.2 - 2.0 * f) + motion_scale * (0.4 + 1.3 * f) * math.cos(
                4.0 * math.pi * ph01 - 0.6 - i * TAIL_VERTICAL_LAG_RAD
            )
            tail_seg_yaw_deg.append(sway_i)
            tail_seg_pitch_deg.append(droop_i)

        # Root-equivalent single-servo tail yaw & heave commands
        tail_yaw_cmd_deg = _clamp(tail_yaw_bias + 0.55 * sum(tail_seg_yaw_deg[:5]), -30.0, 30.0)
        tail_heave_cmd_deg = _clamp(0.65 * sum(tail_seg_pitch_deg[:5]) - 5.0, -20.0, 20.0)

        # Footstrike-lagged jaw breathing (+/-2.5 deg) + DX8 roar blend
        jaw_breath = JAW_BASE_DEG + motion_scale * JAW_BREATH_AMP_DEG * math.sin(4.0 * math.pi * ph01 - 1.5)
        jaw_deg = jaw_breath + jaw_roar_01 * (JAW_ROAR_MAX_DEG - jaw_breath)

        # Out-of-phase forearm pendulum counter-sway (+/-7.0 deg)
        arm_l_deg = motion_scale * FOREARM_SWAY_AMP_DEG * math.cos(2.0 * math.pi * ph01)
        arm_r_deg = -arm_l_deg

        # Assemble logical joint commands -> PCA9685 PWM pulses (500-2500 us)
        angles_deg = {
            "hip_drive_l": leg_l["hip_ang_deg"],
            "hip_drive_r": leg_r["hip_ang_deg"],
            "neck_yaw_sway": neck_yaw_total,
            "jaw_bowden": jaw_deg,
            "neck_pitch_aux": counter_pitch_total + d_z_comp,
            "knee_rel_l": leg_l["knee_rel_deg"],
            "knee_rel_r": leg_r["knee_rel_deg"],
            "toe_curl_l": leg_l["toe_curl_deg"],
            "toe_curl_r": leg_r["toe_curl_deg"],
            "tail_yaw": tail_yaw_cmd_deg,
            "tail_heave": tail_heave_cmd_deg,
        }

        pulses_us = {}
        channel_pulses_us = {}
        for name, spec in self.servos.items():
            us = spec.angle_to_us(angles_deg[name])
            pulses_us[name] = us
            channel_pulses_us[spec.channel] = us

        return {
            "phase": ph01,
            "frozen": frozen,
            "body_roll_deg": body_roll_deg,
            "body_pitch_deg": body_pitch_deg,
            "body_bob_z_mm": body_bob_z,
            "skull_world_pitch_deg": skull_world_pitch_deg,
            "skull_world_roll_deg": skull_world_roll_deg,
            "double_support": double_support,
            "airborne": airborne,
            "left": leg_l,
            "right": leg_r,
            "arm_pitch_deg": {"l": arm_l_deg, "r": arm_r_deg},
            "tail_seg_yaw_deg": tail_seg_yaw_deg,
            "tail_seg_pitch_deg": tail_seg_pitch_deg,
            "angles_deg": angles_deg,
            "pulses_us": pulses_us,
            "channel_pulses_us": channel_pulses_us,
        }


# ---------------------------------------------------------------------------
# 24-Frame Self-Test & Spektrum DX8 / Lemon Rx Verification
# ---------------------------------------------------------------------------

def _run_self_test():
    gait = TrexV83FluidGait(duty_factor=DUTY_FACTOR, roll_amp_deg=BODY_ROLL_AMP_DEG, cadence_hz=0.75)
    mixer = SpektrumMixer()

    print("=== T-Rex v8.3 (Museum Fluid) ESP32 / PCA9685 Firmware Self-Test ===")
    print("Duty={:.2f} | RollAmp={:.1f} deg | TailLag=(-0.24 lat, -0.22 vert) rad | JawBreath=+/-{:.1f} deg".format(
        gait.duty_factor, gait.roll_amp_deg, JAW_BREATH_AMP_DEG
    ))
    print()

    hdr = (
        "{:>2s} {:>5s} {:>2s} {:>6s} {:>6s} {:>6s} {:>6s} {:>6s} {:>6s} {:>5s} "
        "{:>5s} {:>5s} {:>5s} {:>5s}"
    ).format(
        "Fr", "Phase", "DS", "Roll", "LHip", "RHip", "LAir", "LToe", "TailY", "Jaw",
        "CH0_L", "CH1_R", "CH2Nk", "CH3Jw"
    )
    print(hdr)
    print("-" * len(hdr))

    ds_frames = 0
    airborne_frames = 0
    skull_pitches = []
    body_rolls = []
    jaw_angles = []
    l_air_max = 0.0
    l_xs = []

    for i in range(24):
        ph = i / 24.0
        pose = gait.compute_pose(ph)
        L = pose["left"]
        R = pose["right"]
        pu = pose["pulses_us"]

        if pose["double_support"]:
            ds_frames += 1
        if pose["airborne"]:
            airborne_frames += 1
        skull_pitches.append(pose["skull_world_pitch_deg"])
        body_rolls.append(pose["body_roll_deg"])
        jaw_angles.append(pose["angles_deg"]["jaw_bowden"])
        l_air_max = max(l_air_max, L["air_mm"])
        l_xs.append(L["sole_x_mm"])

        # Assert finite values & strict 500-2500 us PWM bounds on every channel
        for k, v in pose["angles_deg"].items():
            assert math.isfinite(v), "NaN/Inf angle {} at frame {}".format(k, i)
        for name, us in pu.items():
            assert isinstance(us, int) and PWM_MIN_US <= us <= PWM_MAX_US, (
                "PWM out of bounds for {} at frame {}: {} us".format(name, i, us)
            )
            ticks = us_to_pca9685_ticks(us)
            assert 80 <= ticks <= 600, "PCA9685 12-bit tick out of 50Hz range: {}".format(ticks)

        print(
            "{:2d} {:5.3f} {:>2s} {:+6.2f} {:+6.2f} {:+6.2f} {:6.2f} {:+6.2f} {:+6.2f} {:5.1f} "
            "{:5d} {:5d} {:5d} {:5d}".format(
                i,
                ph,
                "Y" if pose["double_support"] else "-",
                pose["body_roll_deg"],
                L["hip_ang_deg"],
                R["hip_ang_deg"],
                L["air_mm"],
                L["toe_curl_deg"],
                pose["angles_deg"]["tail_yaw"],
                pose["angles_deg"]["jaw_bowden"],
                pu["hip_drive_l"],
                pu["hip_drive_r"],
                pu["neck_yaw_sway"],
                pu["jaw_bowden"],
            )
        )

    # Biomechanical & kinematic invariants
    skull_pitch_p2p = max(skull_pitches) - min(skull_pitches)
    roll_p2p = max(body_rolls) - min(body_rolls)
    jaw_p2p = max(jaw_angles) - min(jaw_angles)
    stance_dxs = [l_xs[i + 1] - l_xs[i] for i in range(15)]

    assert airborne_frames == 0, "Expected 0 airborne frames, got {}".format(airborne_frames)
    assert ds_frames >= 8, "Expected >= 8 double-support frames of 24, got {}".format(ds_frames)
    assert skull_pitch_p2p <= 0.60, "Skull gaze pitch p2p too high: {:.3f} deg".format(skull_pitch_p2p)
    assert abs(roll_p2p - 2.0 * BODY_ROLL_AMP_DEG) < 0.6, "Roll p2p mismatch: {:.2f}".format(roll_p2p)
    assert abs(jaw_p2p - 2.0 * JAW_BREATH_AMP_DEG) < 0.25, "Jaw breath p2p mismatch: {:.2f}".format(jaw_p2p)
    assert max(stance_dxs) < -2.5 and min(stance_dxs) > -3.5, "Stance dX not zero-skate: {}".format(stance_dxs)

    # Spektrum DX8 / Lemon Rx SBUS & PPM mixing checks
    cmd_fwd_turn = mixer.mix_sbus(thr_sbus=1650, steer_sbus=1400, jaw_sbus=1811, freeze_sbus=172)
    pose_rc = gait.compute_pose(0.25, rc_cmd=cmd_fwd_turn)
    assert cmd_fwd_turn["stride_scale_l"] > cmd_fwd_turn["stride_scale_r"], "Right turn must lengthen left stride"
    assert pose_rc["angles_deg"]["jaw_bowden"] >= 37.5, "Full jaw roar command failed"
    for name, us in pose_rc["pulses_us"].items():
        assert PWM_MIN_US <= us <= PWM_MAX_US, "RC-mixed PWM out of bounds: {}={}".format(name, us)

    cmd_freeze = mixer.mix_ppm(thr_us=1900, steer_us=1900, jaw_us=2000, freeze_us=1950)
    pose_frz = gait.compute_pose(0.25, rc_cmd=cmd_freeze)
    assert pose_frz["frozen"] and abs(pose_frz["body_roll_deg"]) < 1e-6, "Sw-H freeze lock failed"

    print()
    print("--- 24-Frame Self-Test PASSED (0 NaNs, ALL PWM in 500-2500 us) ---")
    print("  Double-support frames : {}/24 | Airborne: {}/24".format(ds_frames, airborne_frames))
    print("  Stance dX/frame       : [{:+.3f}, {:+.3f}] mm/f (zero-skate lock)".format(min(stance_dxs), max(stance_dxs)))
    print("  Peak swing lift       : {:.2f} mm | Roll p2p: {:.2f} deg (+/-{:.1f})".format(
        l_air_max, roll_p2p, BODY_ROLL_AMP_DEG
    ))
    print("  Skull pitch p2p       : {:.2f} deg (gaze-stabilized) | Jaw breath p2p: {:.2f} deg".format(
        skull_pitch_p2p, jaw_p2p
    ))
    print("  Spektrum SBUS/PPM mix : OK (diff steer L={:.2f} > R={:.2f}, roar={:.1f} deg, Sw-H freeze=OK)".format(
        cmd_fwd_turn["stride_scale_l"], cmd_fwd_turn["stride_scale_r"], pose_rc["angles_deg"]["jaw_bowden"]
    ))


if __name__ == "__main__":
    _run_self_test()
