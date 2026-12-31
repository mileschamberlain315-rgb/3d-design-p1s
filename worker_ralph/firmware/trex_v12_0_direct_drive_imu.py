"""
Motorized Walking & Running T-Rex v12.0 ("True Horizontal Balance + Direct-Drive")
ESP32 / PCA9685 Firmware
==================================================================================
Pure Python 3 / MicroPython-compatible (uses ONLY stdlib `math`) dual-gait
bipedal controller (`walk` 1.5 Hz + `run` 2.4 Hz) upgraded for `v12.0`'s
coaxial direct-drive `1:1` HV Brushless hip servos (`35 kg-cm`, ZERO external
spur gear reduction & ZERO outboard side gear pods — sleek `155.0 mm` width!),
true horizontal balanced predator line (level-forward `+2.08 deg` Walk /
`+2.07 deg` Run head & horizontal straight-back tail), bigger zero-skate
strides (`72.0 mm` Walk / `77.0 mm` Run), 6-axis IMU (`BNO085` / `MPU6050`)
pitch/roll PD stabilization layer, internal Ø2.4 mm Pleo cable-tendon pulley
mapper, and Spektrum DX8 / Lemon Rx `SBUS/PPM` mixer (`Sw-G` Walk/Run mode
switch + `Sw-H` pose-freeze safety interlock) matching the exact CAD
kinematics & drivetrain of `worker_ralph/cad/build_trex_v12_0_true_balance.py`:

    - Leg proportions:   TH : SH : MT = 1.13 : 1.26 : 0.701
                         FEMUR = 65.004 mm, TIBIA = 72.486 mm, META = 40.327 mm
    - Hip Drivetrain:    COAXIAL DIRECT-DRIVE 1:1 (HIP_GEAR_RATIO = 1.0, ZERO
                         external gear reduction & ZERO outboard side pods!).
                         Internal coaxial servo drive couplers (Plate 13,
                         |Y| = [19.5, 28.5] mm, Ø6.2 mm bore, 0.00% OH) + flush
                         608ZZ hip bearing retainer caps (Plate 14, |Y| <= 66.0 mm,
                         0.00% OH) slash assembled width from 184.6 -> 155.0 mm.
    - Drop-In Servo Bay: 40.0 x 20.0 x 40.5 mm standard footprint supporting:
                           * "hv_brushless" (7.4V AGFRC B53BHM / JX BLS-HV7032MG,
                             35 kg-cm @ 0.08 s/60 deg — REQUIRED for 1:1 direct-drive
                             2.4 Hz Run & full-torque 1.5 Hz Walk)
                           * "ds3218mg_budget" (6.0V DS3218MG, 20 kg-cm @ 0.14 s/60 deg
                             — Walk-only budget bench-test profile, capped <= 1.5 Hz)
    - WALK Mode (1.5 Hz): duty=0.65 (10/24 double-support, 0 airborne), hip_z=186.0 mm,
                         -1.5 deg horizontal body pitch, 8.4 deg lateral roll sway
                         (sway_off=0.340), 72.0 mm p2p stride (+34.0 -> -38.0 mm,
                         [-4.62, -4.61] mm/f zero-skate), ~28.37 mm peak swing lift
                         (29.5 mm target), +8.00 deg toe-off, +/-7.0 deg (14.0 deg p2p)
                         forearm sway, level-forward head (+2.08 deg mean, 0.41 deg p2p),
                         horizontal straight-back tail (-16.29 mm drop),
                         20/20 STABLE (+7.79 mm bare / +8.67 mm RC min margin)
    - RUN Mode (2.4 Hz):  duty=0.54 (0 airborne), hip_z=179.0 mm, +2.0 deg forward
                         predator horizontal charging crouch, 11.4 deg lateral roll sway
                         (sway_off=0.268), 77.0 mm p2p stride (+36.5 -> -40.5 mm,
                         [-5.95, -5.94] mm/f zero-skate), ~37.49 mm peak swing lift
                         (38.0 mm target), +8.50 deg toe-off, +/-14.0 deg (28.0 deg p2p)
                         forearm sway, level-forward head (+2.07 deg mean, tight 0.4 deg
                         predator gaze lock), horizontal straight-back tail (-11.98 mm),
                         20/20 STABLE RC-loaded (+0.37 mm RC min, +20.30 mm RC mean)
    - 6-Axis IMU PD:     `IMUStabilizer` (BNO085 0x4A / MPU6050 0x68) real-time pitch &
                         roll PD trim adjusting 1:1 direct-drive hip pitch, differential
                         hip roll, neck gaze-lock pitch/roll, and counter-inertia tail
    - RC Mixing:         Spektrum DX8 / Lemon Rx SBUS (172-1811) & PPM (1000-2000 us)
                         with CH7 `Sw-G` Walk/Run mode switch and CH6 `Sw-H` safety
                         pose-freeze interlock
    - PWM Output:        PCA9685 50 Hz (or 100-333 Hz HV digital), 500-2500 us
                         (1500 us center, 12-bit ticks)

Usage (Desktop Dual-Mode 24-frame Walk + 24-frame Run Self-Test):
    product_studio/.venv/bin/python worker_ralph/firmware/trex_v12_0_direct_drive_imu.py

Usage (MicroPython on ESP32 + PCA9685 + BNO085/MPU6050):
    from trex_v12_0_direct_drive_imu import (
        TrexV120DirectDriveGait, IMUStabilizer, SpektrumMixer, us_to_pca9685_ticks
    )
    gait = TrexV120DirectDriveGait(mode="run", servo_profile="hv_brushless")
    imu = IMUStabilizer(sensor_type="BNO085")
    mixer = SpektrumMixer()
    cmd = mixer.mix_ppm(thr_us=1850, steer_us=1500, jaw_us=1500, freeze_us=1000, mode_us=1950)
    imu_state = imu.update(meas_pitch_deg=6.5, meas_roll_deg=3.5,
                           target_pitch_deg=2.0, target_roll_deg=0.0,
                           pitch_rate_dps=18.0, roll_rate_dps=12.0, mode=cmd["mode"])
    pose = gait.compute_pose(phase, rc_cmd=cmd, imu_trim=imu_state)
    ticks = {ch: us_to_pca9685_ticks(us) for ch, us in pose["channel_pulses_us"].items()}
"""

import math


# ---------------------------------------------------------------------------
# Exact T-Rex v12.0 ("True Horizontal Balance + Direct-Drive") CAD Constants
# ---------------------------------------------------------------------------

HIP_SHAFT_X = -12.0
HIP_SHAFT_Z = -6.0
FOOT_CENTER_Y = 42.5
FOOT_ANKLE_Z = 28.0
SERVO_BAY_FOOTPRINT_MM = (40.0, 20.0, 40.5)

# Exact @c07arex linkage vectors (mm) in body X-Z plane
FEMUR_VEC = (27.5, -58.9)       # L = 65.004 mm (1.130)
TIBIA_VEC = (-36.2, -62.8)      # L = 72.486 mm (1.260)
META_VEC = (12.0, -38.5)        # L = 40.327 mm (0.701)

# Coaxial Direct-Drive 1:1 Hip Architecture (ZERO external spur gears or side pods!)
HIP_DRIVE_MODE = "coaxial_direct_drive_1to1"
HIP_GEAR_RATIO = 1.0            # 1:1 direct-drive — NO external gear reduction!
HIP_COUPLER_INBOARD_Y_MM = (19.5, 28.5)
HIP_COUPLER_BORE_MM = 6.2
HIP_COUPLER_OD_MM = 18.0
HIP_BEARING_CAP_Y_MM = (58.8, 66.0)
ASSEMBLED_WIDTH_MM = 155.0

# Internal Ø2.4 mm Pleo antagonistic cable-tendon routing & pulley spool geometry
PLEO_TENDON_BORE_MM = 2.4
PLEO_NECK_TENDON_Y_MM = 7.2
PLEO_NECK_TENDON_Z_MM = 6.2
PLEO_TAIL_TENDON_Z_MEAN_MM = 9.0
TENDON_PULLEY_RADIUS_MM = 12.0

# Neck & tail segment geometry
NECK_SEGMENTS = 4
NECK_BASE_OFFSET_MM = (84.5, 0.0, 11.5)
PLEO_HEAD_LOOK_PHASE_OFFSET_RAD = 0.35

TAIL_SEGMENTS = 11
TAIL_WAG_PHASE_PEAK = 0.62
TAIL_LATERAL_LAG_RAD = 0.24
TAIL_VERTICAL_LAG_RAD = 0.22

# Dual-harmonic organic jaw breathing
JAW_BASE_WALK_DEG = 12.0
JAW_BASE_RUN_DEG = 17.0         # +5.0 deg predatory open-jaw sprint posture
JAW_BREATH_H2_AMP_DEG = 2.5     # Footstrike-lagged 2nd harmonic
JAW_BREATH_H1_AMP_DEG = 0.8     # Slow organic 1st harmonic
JAW_ROAR_MAX_DEG = 38.0

# PCA9685 16-Channel PWM Constants (50 Hz default, 500-2500 us)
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

# 6-Axis IMU Hardware Constants (Mounted in chassis_core front wire bay)
IMU_I2C_ADDR = {
    "MPU6050": 0x68,
    "BNO085": 0x4A,
}


# ---------------------------------------------------------------------------
# Dual-Gait Mode Parameter Profiles (`walk` 1.5 Hz vs `run` 2.4 Hz — v12.0)
# ---------------------------------------------------------------------------

GAIT_MODES = {
    "walk": {
        "name": "walk",
        "cadence_hz": 1.5,
        "duty_factor": 0.65,                # 65% stance / 35% swing -> 10/24 double-support
        "hip_height_mm": 186.0,             # v12.0 true horizontal balance stance
        "body_pitch_base_deg": -1.5,        # Near-level horizontal torso!
        "body_pitch_amp_deg": 1.6,
        "body_bob_amp_mm": 3.6,
        "roll_amp_deg": 8.4,                # Sleek balanced lateral weight shift
        "roll_sway_offset": 0.340,
        "stance_x_start_mm": 34.0,
        "stance_x_end_mm": -38.0,           # 72.0 mm p2p stride -> [-4.62, -4.61] mm/f zero-skate!
        "swing_lift_target_mm": 29.5,       # ~28.37 mm peak lift
        "swing_lift_exp": 1.55,
        "toe_off_start_s": 0.85,
        "toe_off_peak_deg": 8.00,
        "swing_droop_exp": 1.3,
        "hip_guess_start_deg": -21.0,
        "hip_guess_span_deg": 40.0,
        "knee_stance_init_deg": 4.0,
        "knee_swing_init_deg": 14.0,
        "hip_clamp_deg": (-42.0, 42.0),
        "knee_clamp_deg": (-42.0, 52.0),
        "forearm_sway_amp_deg": 7.0,        # +/-7.0 deg (14.0 deg p2p)
        "neck_s_base_deg": (-5.5, -1.5, 3.0, 5.5),  # sum +1.5; body -1.5 + neck +1.5 + skull +2.0 = +2.0 deg!
        "skull_pitch_offset_deg": 2.0,
        "neck_counter_pitch_gain": -0.92,
        "neck_counter_roll_gain": -0.75,
        "head_look_yaw_amp_deg": 2.0,       # +/-2.0 deg inquisitive neck yaw
        "jaw_base_deg": JAW_BASE_WALK_DEG,
        "tail_wag_gain": 0.95,
        "tail_droop_base": (-0.04, 0.12),   # -0.04 - 0.12 * f -> horizontal straight-back tail!
    },
    "run": {
        "name": "run",
        "cadence_hz": 2.4,
        "duty_factor": 0.54,                # 54% stance / 46% swing -> 20/20 STABLE RC (+0.37 mm min)!
        "hip_height_mm": 179.0,             # v12.0 crouched predator sprint
        "body_pitch_base_deg": 2.0,         # +2.0 deg true forward charging horizontal crouch!
        "body_pitch_amp_deg": 1.8,
        "body_bob_amp_mm": 4.2,
        "roll_amp_deg": 11.4,
        "roll_sway_offset": 0.268,
        "stance_x_start_mm": 36.5,
        "stance_x_end_mm": -40.5,           # 77.0 mm p2p stride -> [-5.95, -5.94] mm/f zero-skate!
        "swing_lift_target_mm": 38.0,       # ~37.49 mm peak lift!
        "swing_lift_exp": 1.45,
        "toe_off_start_s": 0.82,
        "toe_off_peak_deg": 8.50,
        "swing_droop_exp": 1.25,
        "hip_guess_start_deg": -25.0,
        "hip_guess_span_deg": 46.0,
        "knee_stance_init_deg": 8.0,
        "knee_swing_init_deg": 24.0,
        "hip_clamp_deg": (-42.0, 42.0),
        "knee_clamp_deg": (-42.0, 52.0),
        "forearm_sway_amp_deg": 14.0,       # +/-14.0 deg (28.0 deg p2p!)
        "neck_s_base_deg": (-5.0, -1.5, 1.5, 3.5),  # sum -1.5; body +2.0 + neck -1.5 + skull +1.5 = +2.0 deg!
        "skull_pitch_offset_deg": 1.5,
        "neck_counter_pitch_gain": -0.94,
        "neck_counter_roll_gain": -0.80,
        "head_look_yaw_amp_deg": 0.4,       # +/-0.4 deg tight predator gaze lock
        "jaw_base_deg": JAW_BASE_RUN_DEG,
        "tail_wag_gain": 1.20,
        "tail_droop_base": (-0.36, 0.10),   # -0.36 - 0.10 * f -> straight horizontal counterbalance!
    },
}


# ---------------------------------------------------------------------------
# Drop-In Coaxial Direct-Drive Servo Actuator Profiles (40 x 20 x 40.5 mm)
# ---------------------------------------------------------------------------

SERVO_PROFILES = {
    "hv_brushless": {
        "label": "7.4V HV Brushless Direct-Drive 1:1 Tier (AGFRC B53BHM / JX BLS-HV7032MG)",
        "hip_model": "AGFRC B53BHM / JX BLS-HV7032MG (35 kg-cm Direct-Drive 1:1)",
        "voltage_v": 7.4,
        "torque_kg_cm": 35.0,               # 35 kg-cm @ 7.4V direct on hip shaft (1:1)
        "speed_s_per_60deg": 0.08,          # 750 deg/s -> supports full 2.4 Hz 77 mm Run!
        "pwm_freq_hz": 50.0,                # PCA9685 50 Hz (also rated up to 333 Hz)
        "max_recommended_cadence_hz": 2.4,
        "run_mode_supported": True,
        "neck_model": "MG996R / HV-15kg",
        "jaw_model": "MG90S",
    },
    "ds3218mg_budget": {
        "label": "6.0V Budget Bench-Walk Tier (DS3218MG 1:1 Direct-Drive, Walk Only)",
        "hip_model": "DS3218MG (20 kg-cm Direct-Drive 1:1, Walk Only)",
        "voltage_v": 6.0,
        "torque_kg_cm": 20.0,               # 20 kg-cm @ 6.0V (sufficient for gentle Walk bench tests)
        "speed_s_per_60deg": 0.14,          # 428 deg/s -> capped <= 1.5 Hz Walk
        "pwm_freq_hz": 50.0,
        "max_recommended_cadence_hz": 1.5,
        "run_mode_supported": False,        # Soft-caps run cadence when toggled to budget
        "neck_model": "MG996R",
        "jaw_model": "MG90S",
    },
}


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
# 6-Axis IMU (`BNO085` / `MPU6050`) Pitch/Roll PD Stabilization Layer
# ---------------------------------------------------------------------------

class IMUStabilizer:
    """
    Real-time 6-axis IMU (`BNO085` or `MPU6050`) Pitch/Roll PD stabilization
    layer for T-Rex v12.0 Direct-Drive Walk (1.5 Hz) and Run (2.4 Hz) modes.

    Convention (matching scipy `Rotation.from_euler('y', theta)`):
      - Positive pitch = nose pitched DOWN.
      - Positive `pitch_err = target - meas` (nose pitched UP too high) commands
        corrective hip pitch trim; negative `pitch_err` (nose stumbled DOWN too far
        past target) commands negative hip pitch trim to lift the nose back up.
    """

    def __init__(
        self,
        sensor_type="BNO085",
        deadband_deg=0.4,
        max_hip_pitch_trim_deg=6.5,
        max_hip_roll_diff_deg=5.5,
        max_neck_trim_deg=8.0,
        max_tail_trim_deg=10.0,
        alpha_comp=0.96,
    ):
        st = str(sensor_type).upper()
        self.sensor_type = st if st in IMU_I2C_ADDR else "BNO085"
        self.i2c_addr = IMU_I2C_ADDR[self.sensor_type]
        self.deadband_deg = float(deadband_deg)
        self.max_hip_pitch_trim_deg = float(max_hip_pitch_trim_deg)
        self.max_hip_roll_diff_deg = float(max_hip_roll_diff_deg)
        self.max_neck_trim_deg = float(max_neck_trim_deg)
        self.max_tail_trim_deg = float(max_tail_trim_deg)
        self.alpha_comp = _clamp(float(alpha_comp), 0.80, 0.995)

        # Mode-tuned PD gains (crisper damping for 1:1 direct-drive HV Brushless at 2.4 Hz Run)
        self.gains = {
            "walk": {
                "kp_pitch": 0.35,
                "kd_pitch": 0.045,
                "kp_roll": 0.32,
                "kd_roll": 0.040,
                "neck_pitch_gain": -0.78,
                "neck_roll_gain": -0.68,
                "tail_heave_gain": 0.50,
                "tail_yaw_gain": -0.45,
            },
            "run": {
                "kp_pitch": 0.54,
                "kd_pitch": 0.078,
                "kp_roll": 0.50,
                "kd_roll": 0.070,
                "neck_pitch_gain": -0.90,
                "neck_roll_gain": -0.80,
                "tail_heave_gain": 0.72,
                "tail_yaw_gain": -0.65,
            },
        }

        self._prev_pitch_err = 0.0
        self._prev_roll_err = 0.0
        self._est_pitch_deg = 0.0
        self._est_roll_deg = 0.0
        self._initialized = False

    def reset(self):
        self._prev_pitch_err = 0.0
        self._prev_roll_err = 0.0
        self._est_pitch_deg = 0.0
        self._est_roll_deg = 0.0
        self._initialized = False

    def fuse_accel_gyro(self, ax_g, ay_g, az_g, gx_dps, gy_dps, dt_s=0.01):
        """
        Pure-math complementary filter for raw MPU6050 accelerometer (g) and
        gyroscope (deg/s) readings -> fused `(roll_deg, pitch_deg)`.
        """
        dt = max(1e-4, float(dt_s))
        accel_roll = math.degrees(math.atan2(float(ay_g), math.hypot(float(ax_g), float(az_g)) + 1e-9))
        accel_pitch = math.degrees(math.atan2(-float(ax_g), math.hypot(float(ay_g), float(az_g)) + 1e-9))
        if not self._initialized:
            self._est_roll_deg = accel_roll
            self._est_pitch_deg = accel_pitch
            self._initialized = True
        else:
            a = self.alpha_comp
            self._est_roll_deg = a * (self._est_roll_deg + float(gx_dps) * dt) + (1.0 - a) * accel_roll
            self._est_pitch_deg = a * (self._est_pitch_deg + float(gy_dps) * dt) + (1.0 - a) * accel_pitch
        return (self._est_roll_deg, self._est_pitch_deg)

    def _deadband(self, err):
        if abs(err) <= self.deadband_deg:
            return 0.0
        return err - math.copysign(self.deadband_deg, err)

    def update(
        self,
        meas_pitch_deg,
        meas_roll_deg,
        target_pitch_deg=0.0,
        target_roll_deg=0.0,
        pitch_rate_dps=None,
        roll_rate_dps=None,
        dt_s=0.01,
        mode="walk",
        enabled=True,
    ):
        """Compute real-time PD stabilization trims for 1:1 direct-drive hips, neck, and tail."""
        if not enabled:
            return {
                "enabled": False,
                "sensor_type": self.sensor_type,
                "mode": str(mode).lower(),
                "pitch_err_deg": 0.0,
                "roll_err_deg": 0.0,
                "hip_pitch_trim_deg": 0.0,
                "hip_roll_diff_deg": 0.0,
                "neck_pitch_trim_deg": 0.0,
                "neck_roll_trim_deg": 0.0,
                "tail_heave_trim_deg": 0.0,
                "tail_yaw_trim_deg": 0.0,
            }

        m = "run" if str(mode).lower() == "run" else "walk"
        g = self.gains[m]
        dt = max(1e-4, float(dt_s))

        raw_pitch_err = float(target_pitch_deg) - float(meas_pitch_deg)
        raw_roll_err = float(target_roll_deg) - float(meas_roll_deg)
        pitch_err = self._deadband(raw_pitch_err)
        roll_err = self._deadband(raw_roll_err)

        if pitch_rate_dps is not None:
            d_pitch = -float(pitch_rate_dps)
        else:
            d_pitch = (raw_pitch_err - self._prev_pitch_err) / dt

        if roll_rate_dps is not None:
            d_roll = -float(roll_rate_dps)
        else:
            d_roll = (raw_roll_err - self._prev_roll_err) / dt

        self._prev_pitch_err = raw_pitch_err
        self._prev_roll_err = raw_roll_err

        hip_pitch_trim = _clamp(
            g["kp_pitch"] * pitch_err + g["kd_pitch"] * d_pitch,
            -self.max_hip_pitch_trim_deg,
            self.max_hip_pitch_trim_deg,
        )
        hip_roll_diff = _clamp(
            g["kp_roll"] * roll_err + g["kd_roll"] * d_roll,
            -self.max_hip_roll_diff_deg,
            self.max_hip_roll_diff_deg,
        )
        neck_pitch_trim = _clamp(
            g["neck_pitch_gain"] * pitch_err,
            -self.max_neck_trim_deg,
            self.max_neck_trim_deg,
        )
        neck_roll_trim = _clamp(
            g["neck_roll_gain"] * roll_err,
            -self.max_neck_trim_deg,
            self.max_neck_trim_deg,
        )
        tail_heave_trim = _clamp(
            g["tail_heave_gain"] * hip_pitch_trim,
            -self.max_tail_trim_deg,
            self.max_tail_trim_deg,
        )
        tail_yaw_trim = _clamp(
            g["tail_yaw_gain"] * hip_roll_diff,
            -self.max_tail_trim_deg,
            self.max_tail_trim_deg,
        )

        return {
            "enabled": True,
            "sensor_type": self.sensor_type,
            "mode": m,
            "pitch_err_deg": raw_pitch_err,
            "roll_err_deg": raw_roll_err,
            "hip_pitch_trim_deg": hip_pitch_trim,
            "hip_roll_diff_deg": hip_roll_diff,
            "neck_pitch_trim_deg": neck_pitch_trim,
            "neck_roll_trim_deg": neck_roll_trim,
            "tail_heave_trim_deg": tail_heave_trim,
            "tail_yaw_trim_deg": tail_yaw_trim,
        }


# ---------------------------------------------------------------------------
# Internal Ø2.4 mm Cable-Tendon Neck & Tail Pulley Kinematics
# ---------------------------------------------------------------------------

class TendonPulleyMapper:
    """
    Maps cumulative neck yaw/pitch and tail yaw/heave angles through the v12.0
    internal Ø2.4 mm Pleo braided cable-tendon channels into linear tendon pull
    excursions (mm) and corresponding servo pulley rotation angles (deg).
    """

    def __init__(
        self,
        pulley_radius_mm=TENDON_PULLEY_RADIUS_MM,
        neck_y_mm=PLEO_NECK_TENDON_Y_MM,
        neck_z_mm=PLEO_NECK_TENDON_Z_MM,
        tail_z_mm=PLEO_TAIL_TENDON_Z_MEAN_MM,
    ):
        self.pulley_radius_mm = float(pulley_radius_mm)
        self.neck_y_mm = float(neck_y_mm)
        self.neck_z_mm = float(neck_z_mm)
        self.tail_z_mm = float(tail_z_mm)

    def _excursion_to_pulley_deg(self, delta_mm):
        return math.degrees(float(delta_mm) / self.pulley_radius_mm)

    def map_neck_tendons(self, total_yaw_deg, total_pitch_delta_deg):
        yaw_rad = math.radians(float(total_yaw_deg))
        pitch_rad = math.radians(float(total_pitch_delta_deg))
        pull_yaw_mm = self.neck_y_mm * yaw_rad
        pull_pitch_mm = self.neck_z_mm * pitch_rad
        left_mm = pull_yaw_mm + pull_pitch_mm
        right_mm = -pull_yaw_mm + pull_pitch_mm
        return {
            "left_pull_mm": left_mm,
            "right_pull_mm": right_mm,
            "yaw_pulley_deg": self._excursion_to_pulley_deg(pull_yaw_mm),
            "pitch_pulley_deg": self._excursion_to_pulley_deg(pull_pitch_mm),
        }

    def map_tail_tendons(self, tail_yaw_cmd_deg, tail_heave_cmd_deg):
        heave_rad = math.radians(float(tail_heave_cmd_deg))
        yaw_rad = math.radians(float(tail_yaw_cmd_deg))
        dorsal_mm = self.tail_z_mm * heave_rad
        ventral_mm = -dorsal_mm
        lateral_mm = self.tail_z_mm * yaw_rad
        return {
            "dorsal_pull_mm": dorsal_mm,
            "ventral_pull_mm": ventral_mm,
            "heave_pulley_deg": self._excursion_to_pulley_deg(dorsal_mm),
            "yaw_pulley_deg": self._excursion_to_pulley_deg(lateral_mm),
        }


# ---------------------------------------------------------------------------
# Servo Channel Map (1:1 Coaxial Direct-Drive HV Brushless / Budget Walk)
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
        """Convert logical joint angle (deg) through 1:1 direct drive to clamped 500-2500 us PWM."""
        clamped_joint = _clamp(float(joint_angle_deg), self.min_deg, self.max_deg)
        servo_deg = (clamped_joint * self.gear_ratio + self.trim_deg) * self.direction
        pulse = PWM_CENTER_US + servo_deg * PWM_US_PER_DEG
        return int(round(_clamp(pulse, PWM_MIN_US, PWM_MAX_US)))


def build_servo_map(profile="hv_brushless"):
    """
    Build the 11-channel PCA9685 servo map for v12.0 coaxial direct-drive (1:1):
      - `"hv_brushless"`    : 7.4V AGFRC B53BHM / JX BLS-HV7032MG (35 kg-cm @ 0.08 s/60 deg, 1:1!)
      - `"ds3218mg_budget"` : 6.0V DS3218MG bench-walk drop-in (20 kg-cm @ 0.14 s/60 deg, 1:1!)
    ZERO external spur gear reduction (HIP_GEAR_RATIO = 1.0)!
    """
    key = profile if profile in SERVO_PROFILES else "hv_brushless"
    prof = SERVO_PROFILES[key]
    hip_model = prof["hip_model"]
    neck_model = prof["neck_model"]
    jaw_model = prof["jaw_model"]
    return {
        # Core 5-servo v12.0 chassis BOM (CH0-CH4) — 1:1 Direct-Drive Hips!
        "hip_drive_l": ServoSpec(0, "hip_drive_l", hip_model, -44.0, 44.0, gear_ratio=HIP_GEAR_RATIO, direction=1),
        "hip_drive_r": ServoSpec(1, "hip_drive_r", hip_model, -44.0, 44.0, gear_ratio=HIP_GEAR_RATIO, direction=-1),
        "neck_tendon_yaw": ServoSpec(2, "neck_tendon_yaw", neck_model, -40.0, 40.0, direction=1),
        "jaw_bowden": ServoSpec(3, "jaw_bowden", jaw_model, 0.0, 42.0, direction=1),
        "neck_tendon_pitch": ServoSpec(4, "neck_tendon_pitch", jaw_model, -30.0, 30.0, direction=1),
        # Optional active knee/toe/tail tendon channels for expanded 11-ch Mode B rigs (CH5-CH10)
        "knee_rel_l": ServoSpec(5, "knee_rel_l", hip_model, -44.0, 54.0, direction=1),
        "knee_rel_r": ServoSpec(6, "knee_rel_r", hip_model, -44.0, 54.0, direction=-1),
        "toe_curl_l": ServoSpec(7, "toe_curl_l", jaw_model, -20.0, 16.0, direction=1),
        "toe_curl_r": ServoSpec(8, "toe_curl_r", jaw_model, -20.0, 16.0, direction=-1),
        "tail_tendon_yaw": ServoSpec(9, "tail_tendon_yaw", neck_model, -35.0, 35.0, direction=1),
        "tail_tendon_heave": ServoSpec(10, "tail_tendon_heave", neck_model, -25.0, 25.0, direction=1),
    }


# ---------------------------------------------------------------------------
# Spektrum DX8 / Lemon Rx SBUS & PPM Mixer (`Sw-G` Walk/Run + `Sw-H` Freeze)
# ---------------------------------------------------------------------------

class SpektrumMixer:
    """
    Decodes Spektrum DX8 / Lemon Rx SBUS (172-1811) or PPM (1000-2000 us)
    channels into normalized dual-gait commands:
      - CH1 / Throttle : Walk/Run speed & stride scale (-1.0 reverse .. +1.0 forward)
      - CH2 / Steering : Differential L/R stride & neck/tail tendon yaw (-1..+1)
      - CH5 / Jaw      : Manual jaw open / roar blend (0.0..1.0)
      - CH6 / Sw-H     : Safety pose-freeze interlock (True = instant neutral stance)
      - CH7 / Sw-G     : Dual-Gait Walk/Run mode switch (False = "walk" 1.5 Hz, True = "run" 2.4 Hz)
    """

    def __init__(
        self,
        deadband=0.06,
        walk_min_hz=0.45,
        walk_max_hz=1.50,
        run_min_hz=1.60,
        run_max_hz=2.40,
        max_steer_yaw_deg=24.0,
    ):
        self.deadband = float(deadband)
        self.walk_min_hz = float(walk_min_hz)
        self.walk_max_hz = float(walk_max_hz)
        self.run_min_hz = float(run_min_hz)
        self.run_max_hz = float(run_max_hz)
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

    def mix_normalized(self, throttle, steering=0.0, jaw_norm=-1.0, freeze=False, run_mode=False):
        """Mix normalized sticks + Sw-G (Walk/Run) + Sw-H (Freeze) into gait command dict."""
        thr = self._apply_deadband(throttle)
        steer = self._apply_deadband(steering)
        jaw_01 = _clamp(0.5 * (float(jaw_norm) + 1.0), 0.0, 1.0)
        mode = "run" if bool(run_mode) else "walk"

        if freeze:
            return {
                "frozen": True,
                "mode": mode,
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
        if speed <= 0.0:
            cadence_hz = 0.0
        elif mode == "run":
            cadence_hz = self.run_min_hz + (self.run_max_hz - self.run_min_hz) * speed
        else:
            cadence_hz = self.walk_min_hz + (self.walk_max_hz - self.walk_min_hz) * speed

        direction = 1 if thr >= 0.0 else -1

        # Differential steering: +steer turns RIGHT (left leg longer stride, right shorter)
        steer_gain = 0.25 if mode == "run" else 0.35
        base_stride = 0.45 + 0.55 * speed if speed > 0.0 else 0.0
        stride_scale_l = _clamp(base_stride * (1.0 + steer_gain * steer), 0.0, 1.15)
        stride_scale_r = _clamp(base_stride * (1.0 - steer_gain * steer), 0.0, 1.15)

        yaw_scale = 0.65 if mode == "run" else 1.0
        neck_yaw_bias_deg = steer * self.max_steer_yaw_deg * yaw_scale
        tail_yaw_bias_deg = -0.65 * neck_yaw_bias_deg

        return {
            "frozen": False,
            "mode": mode,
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

    def mix_sbus(
        self,
        thr_sbus,
        steer_sbus=SBUS_CENTER,
        jaw_sbus=SBUS_MIN,
        freeze_sbus=SBUS_MIN,
        mode_sbus=SBUS_MIN,
    ):
        return self.mix_normalized(
            throttle=self.sbus_to_norm(thr_sbus),
            steering=self.sbus_to_norm(steer_sbus),
            jaw_norm=self.sbus_to_norm(jaw_sbus),
            freeze=(float(freeze_sbus) > 1300.0),
            run_mode=(float(mode_sbus) > 1250.0),
        )

    def mix_ppm(
        self,
        thr_us,
        steer_us=PPM_CENTER_US,
        jaw_us=PPM_MIN_US,
        freeze_us=PPM_MIN_US,
        mode_us=PPM_MIN_US,
    ):
        return self.mix_normalized(
            throttle=self.ppm_to_norm(thr_us),
            steering=self.ppm_to_norm(steer_us),
            jaw_norm=self.ppm_to_norm(jaw_us),
            freeze=(float(freeze_us) > 1700.0),
            run_mode=(float(mode_us) > 1650.0),
        )


# ---------------------------------------------------------------------------
# Exact v12.0 Direct-Drive Dual-Gait (`walk` 72 mm + `run` 77 mm) + IMU Engine
# ---------------------------------------------------------------------------

class TrexV120DirectDriveGait:
    """
    Exact T-Rex v12.0 ("True Horizontal Balance + Direct-Drive") Dual-Gait
    controller:
      - Coaxial 1:1 Direct-Drive HV Brushless hip servos (35 kg-cm, ZERO side gears)
      - Level-forward horizontal head (+2.08 deg Walk / +2.07 deg Run) & horizontal tail
      - WALK (1.5 Hz): 72.0 mm p2p / -4.62 mm/f zero-skate, 28.37 mm lift, +/-7 deg arms
      - RUN  (2.4 Hz): 77.0 mm p2p / -5.95 mm/f zero-skate, 37.49 mm lift, +/-14 deg arms
      - 6-axis BNO085/MPU6050 IMU PD trim integration & PCA9685 500-2500 us PWM output
    """

    def __init__(
        self,
        mode="walk",
        servo_profile="hv_brushless",
        leg_scale=1.0,
        servos=None,
        tendon_mapper=None,
    ):
        self.mode = "run" if str(mode).lower() == "run" else "walk"
        self.servo_profile_name = servo_profile if servo_profile in SERVO_PROFILES else "hv_brushless"
        self.servo_profile = SERVO_PROFILES[self.servo_profile_name]
        self.leg_scale = float(leg_scale)
        self.servos = servos if servos is not None else build_servo_map(self.servo_profile_name)
        self.tendon_mapper = tendon_mapper if tendon_mapper is not None else TendonPulleyMapper()

    def set_mode(self, mode):
        self.mode = "run" if str(mode).lower() == "run" else "walk"

    def set_servo_profile(self, servo_profile):
        self.servo_profile_name = servo_profile if servo_profile in SERVO_PROFILES else "hv_brushless"
        self.servo_profile = SERVO_PROFILES[self.servo_profile_name]
        self.servos = build_servo_map(self.servo_profile_name)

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
        knee_init,
        hip_clamp,
        knee_clamp,
    ):
        """
        Extended-range Damped Newton-Raphson 2-DOF IK solver for (hip_ang,
        knee_rel_ang) hitting (target_x, target_z) to < 1e-4 mm precision across
        v12.0's bigger 72.0 mm Walk and 77.0 mm Run strides.
        """
        h = float(hip_init)
        k = float(knee_init)
        eps = 0.04
        for _ in range(16):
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
            h = _clamp(h + dh, hip_clamp[0], hip_clamp[1])
            k = _clamp(k + dk, knee_clamp[0], knee_clamp[1])
        return h, k

    def _compute_leg(self, u, cfg, R_body, body_roll_deg, body_pitch_deg, side, body_bob_z, stride_scale=1.0):
        D = cfg["duty_factor"]
        ls = self.leg_scale
        u = _wrap01(u)
        z_ground = -cfg["hip_height_mm"] * ls - body_bob_z

        x_mid = 0.5 * (cfg["stance_x_start_mm"] + cfg["stance_x_end_mm"]) * ls
        x_half = 0.5 * (cfg["stance_x_start_mm"] - cfg["stance_x_end_mm"]) * ls * _clamp(stride_scale, 0.0, 1.2)
        x_start = x_mid + x_half
        x_end = x_mid - x_half

        if u < D:
            s = u / D
            x_target = x_start + (x_end - x_start) * s
            z_target = z_ground
            hip_guess = (cfg["hip_guess_start_deg"] + cfg["hip_guess_span_deg"] * s) * _clamp(stride_scale, 0.0, 1.2)
            hip_ang, knee_rel_ang = self._solve_2dof_hip_knee(
                R_body, body_roll_deg, body_pitch_deg, side, x_target, z_target,
                hip_guess, cfg["knee_stance_init_deg"], cfg["hip_clamp_deg"], cfg["knee_clamp_deg"],
            )
            ts = cfg["toe_off_start_s"]
            if s > ts:
                tp = min(1.0, (s - ts) / (1.0 - ts))
                raw_toe_curl = cfg["toe_off_peak_deg"] * (tp * tp * (3.0 - 2.0 * tp))
            else:
                raw_toe_curl = 0.0
            is_stance = True
            swing_w = 0.0
            lift_mm = 0.0
        else:
            w = (u - D) / (1.0 - D)
            w_smooth = w - math.sin(2.0 * math.pi * w) / (2.0 * math.pi)
            x_target = x_end + (x_start - x_end) * w_smooth
            lift_mm = (
                cfg["swing_lift_target_mm"]
                * ls
                * _clamp(stride_scale, 0.25, 1.2)
                * (math.sin(math.pi * w) ** cfg["swing_lift_exp"])
            )
            z_target = z_ground + lift_mm
            hip_guess = (
                (cfg["hip_guess_start_deg"] + cfg["hip_guess_span_deg"]) - cfg["hip_guess_span_deg"] * w_smooth
            ) * _clamp(stride_scale, 0.0, 1.2)
            hip_ang, knee_rel_ang = self._solve_2dof_hip_knee(
                R_body, body_roll_deg, body_pitch_deg, side, x_target, z_target,
                hip_guess, cfg["knee_swing_init_deg"], cfg["hip_clamp_deg"], cfg["knee_clamp_deg"],
            )
            raw_toe_curl = -18.0 * (math.sin(math.pi * w) ** cfg["swing_droop_exp"])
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
            "servo_ang_deg": hip_ang * HIP_GEAR_RATIO,  # 1:1 coaxial direct drive!
            "knee_rel_deg": knee_rel_ang,
            "tibia_ang_deg": tibia_ang,
            "meta_ang_deg": meta_ang,
            "raw_toe_curl_deg": raw_toe_curl,
            "sole_x_mm": sole_x,
            "sole_z_mm": sole_z,
            "target_lift_mm": lift_mm,
        }

    def compute_pose(self, phase, mode=None, rc_cmd=None, imu_trim=None):
        """
        Compute full T-Rex v12.0 Direct-Drive Walk or Run biomechanical pose,
        IMU PD trim injection, Ø2.4 mm tendon pulley excursions, and clamped
        500-2500 us PCA9685 PWM pulses at `phase in [0, 1)`.
        """
        ph01 = _wrap01(phase)
        cmd = rc_cmd or {}
        imu = imu_trim or {}

        active_mode = str(mode if mode is not None else cmd.get("mode", self.mode)).lower()
        if active_mode not in GAIT_MODES:
            active_mode = "walk"
        cfg = GAIT_MODES[active_mode]

        frozen = bool(cmd.get("frozen", False))
        stride_l = 0.0 if frozen else float(cmd.get("stride_scale_l", 1.0))
        stride_r = 0.0 if frozen else float(cmd.get("stride_scale_r", 1.0))
        neck_yaw_bias = 0.0 if frozen else float(cmd.get("neck_yaw_bias_deg", 0.0))
        tail_yaw_bias = 0.0 if frozen else float(cmd.get("tail_yaw_bias_deg", 0.0))
        jaw_roar_01 = 0.0 if frozen else _clamp(float(cmd.get("jaw_roar_01", 0.0)), 0.0, 1.0)
        motion_scale = 0.0 if frozen else min(1.0, max(stride_l, stride_r))

        # Effective cadence respects servo profile speed headroom
        req_cadence = float(cmd.get("cadence_hz", cfg["cadence_hz"])) if not frozen else 0.0
        eff_cadence_hz = min(req_cadence, self.servo_profile["max_recommended_cadence_hz"])

        # True Horizontal Predator Body Dynamics
        body_pitch_deg = cfg["body_pitch_base_deg"] + motion_scale * cfg["body_pitch_amp_deg"] * math.sin(
            4.0 * math.pi * (ph01 - 0.05)
        )
        body_bob_z = -motion_scale * cfg["body_bob_amp_mm"] * math.cos(4.0 * math.pi * (ph01 - 0.075))
        sway = -math.cos(2.0 * math.pi * (ph01 - cfg["roll_sway_offset"]))
        body_roll_deg = motion_scale * cfg["roll_amp_deg"] * sway

        R_body = _rot_xy_matrix(body_roll_deg, body_pitch_deg)

        # 2-DOF ground-lock legs (L at phase, R at phase + 0.5)
        leg_l = self._compute_leg(ph01, cfg, R_body, body_roll_deg, body_pitch_deg, 1.0, body_bob_z, stride_l)
        leg_r = self._compute_leg(ph01 + 0.5, cfg, R_body, body_roll_deg, body_pitch_deg, -1.0, body_bob_z, stride_r)

        # Ground clearance & C^1 toe-off peel -> swing droop blending
        min_sole_z = min(leg_l["sole_z_mm"], leg_r["sole_z_mm"])
        air_l = leg_l["sole_z_mm"] - min_sole_z
        air_r = leg_r["sole_z_mm"] - min_sole_z

        for leg, air_mm in ((leg_l, air_l), (leg_r, air_r)):
            leg["air_mm"] = air_mm
            if leg["is_stance"]:
                curl = leg["raw_toe_curl_deg"]
            else:
                peel_decay = cfg["toe_off_peak_deg"] * ((1.0 - min(1.0, leg["swing_w"] / 0.25)) ** 2)
                droop_gate = _clamp((air_mm - 9.0) / 8.0, 0.0, 1.0)
                curl = peel_decay + leg["raw_toe_curl_deg"] * droop_gate
            leg["toe_curl_deg"] = _clamp(curl, -18.0, 14.0)

        double_support = (max(air_l, air_r) <= 3.5)
        airborne = (not leg_l["is_stance"]) and (not leg_r["is_stance"])

        # Real-time 6-Axis IMU PD Stabilization Trim Injection (zeroed on Sw-H freeze)
        imu_hip_pitch = 0.0 if frozen else float(imu.get("hip_pitch_trim_deg", 0.0))
        imu_hip_roll = 0.0 if frozen else float(imu.get("hip_roll_diff_deg", 0.0))
        imu_neck_pitch = 0.0 if frozen else float(imu.get("neck_pitch_trim_deg", 0.0))
        imu_neck_roll = 0.0 if frozen else float(imu.get("neck_roll_trim_deg", 0.0))
        imu_tail_heave = 0.0 if frozen else float(imu.get("tail_heave_trim_deg", 0.0))
        imu_tail_yaw = 0.0 if frozen else float(imu.get("tail_yaw_trim_deg", 0.0))

        hip_cmd_l = leg_l["hip_ang_deg"] + imu_hip_pitch + imu_hip_roll
        hip_cmd_r = leg_r["hip_ang_deg"] + imu_hip_pitch - imu_hip_roll

        # Horizontal Predatory 4-Segment S-Curve Neck & Level-Forward Skull (+2.08 deg Walk / +2.07 deg Run!)
        pitch_delta = body_pitch_deg - cfg["body_pitch_base_deg"]
        counter_pitch_total = cfg["neck_counter_pitch_gain"] * pitch_delta + imu_neck_pitch
        counter_roll_total = cfg["neck_counter_roll_gain"] * body_roll_deg + imu_neck_roll
        head_look_yaw_deg = motion_scale * cfg["head_look_yaw_amp_deg"] * math.sin(
            2.0 * math.pi * ph01 + PLEO_HEAD_LOOK_PHASE_OFFSET_RAD
        )
        neck_yaw_total = neck_yaw_bias + head_look_yaw_deg

        R_ref = _rot_xy_matrix(0.0, cfg["body_pitch_base_deg"])
        neck_z_ref = _mat3_vec(R_ref, NECK_BASE_OFFSET_MM)[2]
        neck_z_now = body_bob_z + _mat3_vec(R_body, NECK_BASE_OFFSET_MM)[2]
        d_z_comp = _clamp(0.68 * (neck_z_now - neck_z_ref), -4.2, 4.2)

        skull_world_pitch_deg = (
            body_pitch_deg
            + sum(cfg["neck_s_base_deg"])
            + counter_pitch_total
            + cfg["skull_pitch_offset_deg"]
        )
        skull_world_roll_deg = body_roll_deg + counter_roll_total
        skull_world_yaw_deg = neck_yaw_total

        # True Horizontal Straight-Back 11-Segment Tail (Bishop et al. 2021 traveling wave)
        bishop_wag_rad = 2.0 * math.pi * (ph01 - TAIL_WAG_PHASE_PEAK)
        tail_seg_yaw_deg = []
        tail_seg_pitch_deg = []
        d0, d1 = cfg["tail_droop_base"]
        for i in range(TAIL_SEGMENTS):
            f = i / float(TAIL_SEGMENTS - 1)
            sway_i = motion_scale * cfg["tail_wag_gain"] * (2.4 + 2.8 * f) * math.cos(
                bishop_wag_rad - i * TAIL_LATERAL_LAG_RAD
            )
            droop_i = (d0 - d1 * f) + motion_scale * (0.25 + 0.75 * f) * math.cos(
                4.0 * math.pi * ph01 - 0.6 - i * TAIL_VERTICAL_LAG_RAD
            )
            tail_seg_yaw_deg.append(sway_i)
            tail_seg_pitch_deg.append(droop_i)

        tail_yaw_cmd_deg = _clamp(tail_yaw_bias + imu_tail_yaw + 0.55 * sum(tail_seg_yaw_deg[:5]), -30.0, 30.0)
        tail_heave_cmd_deg = _clamp(imu_tail_heave + 0.65 * sum(tail_seg_pitch_deg[:5]), -20.0, 20.0)

        neck_tendons = self.tendon_mapper.map_neck_tendons(
            total_yaw_deg=neck_yaw_total,
            total_pitch_delta_deg=counter_pitch_total + d_z_comp,
        )
        tail_tendons = self.tendon_mapper.map_tail_tendons(
            tail_yaw_cmd_deg=tail_yaw_cmd_deg,
            tail_heave_cmd_deg=tail_heave_cmd_deg,
        )

        # Dual-harmonic organic jaw breathing + predatory Run open-jaw offset + DX8 roar override
        jaw_breath = cfg["jaw_base_deg"] + motion_scale * (
            JAW_BREATH_H2_AMP_DEG * math.sin(4.0 * math.pi * ph01 - 1.5)
            + JAW_BREATH_H1_AMP_DEG * math.sin(2.0 * math.pi * ph01)
        )
        jaw_deg = jaw_breath + jaw_roar_01 * (JAW_ROAR_MAX_DEG - jaw_breath)

        # Out-of-phase forearm pendulum counter-sway (+/-7.0 deg Walk, +/-14.0 deg Run)
        arm_l_deg = motion_scale * cfg["forearm_sway_amp_deg"] * math.cos(2.0 * math.pi * ph01)
        arm_r_deg = -arm_l_deg

        # Assemble logical servo/pulley commands -> PCA9685 PWM pulses (500-2500 us)
        angles_deg = {
            "hip_drive_l": hip_cmd_l,
            "hip_drive_r": hip_cmd_r,
            "neck_tendon_yaw": neck_tendons["yaw_pulley_deg"],
            "jaw_bowden": jaw_deg,
            "neck_tendon_pitch": neck_tendons["pitch_pulley_deg"],
            "knee_rel_l": leg_l["knee_rel_deg"],
            "knee_rel_r": leg_r["knee_rel_deg"],
            "toe_curl_l": leg_l["toe_curl_deg"],
            "toe_curl_r": leg_r["toe_curl_deg"],
            "tail_tendon_yaw": tail_tendons["yaw_pulley_deg"],
            "tail_tendon_heave": tail_tendons["heave_pulley_deg"],
        }

        pulses_us = {}
        channel_pulses_us = {}
        for name, spec in self.servos.items():
            us = spec.angle_to_us(angles_deg[name])
            pulses_us[name] = us
            channel_pulses_us[spec.channel] = us

        return {
            "mode": active_mode,
            "drive_mode": HIP_DRIVE_MODE,
            "gear_ratio": HIP_GEAR_RATIO,
            "servo_profile": self.servo_profile_name,
            "cadence_hz": eff_cadence_hz,
            "phase": ph01,
            "frozen": frozen,
            "body_roll_deg": body_roll_deg,
            "body_pitch_deg": body_pitch_deg,
            "body_bob_z_mm": body_bob_z,
            "skull_world_pitch_deg": skull_world_pitch_deg,
            "skull_world_roll_deg": skull_world_roll_deg,
            "skull_world_yaw_deg": skull_world_yaw_deg,
            "head_look_yaw_deg": head_look_yaw_deg,
            "double_support": double_support,
            "airborne": airborne,
            "left": leg_l,
            "right": leg_r,
            "arm_pitch_deg": {"l": arm_l_deg, "r": arm_r_deg},
            "neck_tendons": neck_tendons,
            "tail_tendons": tail_tendons,
            "tail_seg_yaw_deg": tail_seg_yaw_deg,
            "tail_seg_pitch_deg": tail_seg_pitch_deg,
            "angles_deg": angles_deg,
            "pulses_us": pulses_us,
            "channel_pulses_us": channel_pulses_us,
        }


# ---------------------------------------------------------------------------
# Dual-Mode (24-Frame Walk + 24-Frame Run) + IMU PD + Spektrum Self-Test
# ---------------------------------------------------------------------------

def _audit_mode_table(gait, mode_name):
    cfg = GAIT_MODES[mode_name]
    print("=== MODE: {} ({:.1f} Hz | 1:1 Direct-Drive | duty={:.2f} | roll={:.1f} deg | pitch={:+.1f} deg | profile={}) ===".format(
        mode_name.upper(), cfg["cadence_hz"], cfg["duty_factor"], cfg["roll_amp_deg"],
        cfg["body_pitch_base_deg"], gait.servo_profile_name
    ))
    hdr = (
        "{:>2s} {:>5s} {:>2s} {:>6s} {:>6s} {:>6s} {:>6s} {:>6s} {:>6s} {:>5s} "
        "{:>5s} {:>5s} {:>5s} {:>5s}"
    ).format(
        "Fr", "Phase", "DS", "Roll", "LHip", "RHip", "LAir", "LToe", "SkPit", "Jaw",
        "CH0_L", "CH1_R", "CH2Nk", "CH3Jw"
    )
    print(hdr)
    print("-" * len(hdr))

    ds_frames = 0
    airborne_frames = 0
    skull_pitches = []
    skull_yaws = []
    arm_ls = []
    l_air_max = 0.0
    l_xs = []
    stance_frame_indices = []
    tail_pitch_sums = []

    for i in range(24):
        ph = i / 24.0
        pose = gait.compute_pose(ph, mode=mode_name)
        L = pose["left"]
        R = pose["right"]
        pu = pose["pulses_us"]

        assert pose["gear_ratio"] == 1.0, "v12.0 must use 1:1 direct-drive hip servos!"
        assert abs(L["servo_ang_deg"] - L["hip_ang_deg"]) < 1e-9, "1:1 direct-drive angle mismatch!"

        if pose["double_support"]:
            ds_frames += 1
        if pose["airborne"]:
            airborne_frames += 1
        skull_pitches.append(pose["skull_world_pitch_deg"])
        skull_yaws.append(pose["skull_world_yaw_deg"])
        arm_ls.append(pose["arm_pitch_deg"]["l"])
        l_air_max = max(l_air_max, L["air_mm"])
        l_xs.append(L["sole_x_mm"])
        tail_pitch_sums.append(sum(pose["tail_seg_pitch_deg"]))
        if L["is_stance"]:
            stance_frame_indices.append(i)

        for k, v in pose["angles_deg"].items():
            assert math.isfinite(v), "NaN/Inf angle {} in {} at frame {}".format(k, mode_name, i)
        for name, us in pu.items():
            assert isinstance(us, int) and PWM_MIN_US <= us <= PWM_MAX_US, (
                "PWM out of bounds for {} in {} at frame {}: {} us".format(name, mode_name, i, us)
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
                pose["skull_world_pitch_deg"],
                pose["angles_deg"]["jaw_bowden"],
                pu["hip_drive_l"],
                pu["hip_drive_r"],
                pu["neck_tendon_yaw"],
                pu["jaw_bowden"],
            )
        )

    stance_dxs = [
        l_xs[idx + 1] - l_xs[idx]
        for idx in stance_frame_indices
        if (idx + 1) in stance_frame_indices
    ]
    p2p_stride_mm = max(l_xs) - min(l_xs)
    skull_pitch_mean = sum(skull_pitches) / float(len(skull_pitches))
    skull_pitch_p2p = max(skull_pitches) - min(skull_pitches)
    skull_yaw_p2p = max(skull_yaws) - min(skull_yaws)
    arm_p2p = max(arm_ls) - min(arm_ls)
    tail_pitch_mean = sum(tail_pitch_sums) / float(len(tail_pitch_sums))

    assert airborne_frames == 0, "Expected 0 airborne frames in {}, got {}".format(mode_name, airborne_frames)
    assert 1.5 <= skull_pitch_mean <= 2.6, "Horizontal level skull pitch out of range: {:+.2f} deg".format(skull_pitch_mean)
    assert tail_pitch_mean < 0.0, "Tail must stay horizontal/gentle-down, never squirrel-up: {:+.2f} deg".format(tail_pitch_mean)

    if mode_name == "walk":
        assert ds_frames >= 8, "Walk expected >= 8 double-support frames, got {}".format(ds_frames)
        assert max(stance_dxs) < -4.55 and min(stance_dxs) > -4.68, "Walk dX not ~-4.62 mm/f: {}".format(stance_dxs)
        assert abs(p2p_stride_mm - 72.0) < 3.0, "Walk p2p stride mismatch: {:.2f}".format(p2p_stride_mm)
        assert abs(skull_yaw_p2p - 4.0) < 0.25, "Walk head-look yaw p2p mismatch: {:.2f}".format(skull_yaw_p2p)
        assert abs(arm_p2p - 14.0) < 0.1, "Walk forearm sway p2p mismatch: {:.2f}".format(arm_p2p)
        assert skull_pitch_p2p <= 0.50, "Walk skull pitch p2p too high: {:.2f}".format(skull_pitch_p2p)
    else:
        assert max(stance_dxs) < -5.88 and min(stance_dxs) > -6.02, "Run dX not ~-5.95 mm/f: {}".format(stance_dxs)
        assert abs(p2p_stride_mm - 77.0) < 4.0, "Run p2p stride mismatch: {:.2f}".format(p2p_stride_mm)
        assert l_air_max >= 36.5, "Run peak lift below 36.5 mm: {:.2f}".format(l_air_max)
        assert abs(skull_yaw_p2p - 0.8) < 0.15, "Run predator gaze yaw p2p mismatch: {:.2f}".format(skull_yaw_p2p)
        assert abs(arm_p2p - 28.0) < 0.1, "Run forearm sway p2p mismatch (expected 28.0 deg for +-14 deg): {:.2f}".format(arm_p2p)
        assert skull_pitch_p2p <= 0.45, "Run skull pitch p2p too high: {:.2f}".format(skull_pitch_p2p)

    print(
        "  -> {} PASSED: DS={}/24 | Air={}/24 | p2p={:.2f} mm | dX=[{:+.2f}, {:+.2f}] mm/f | Lift={:.2f} mm | "
        "Arm={:.1f} deg p2p | SkullPitch={:+.2f} deg (p2p {:.2f}) | TailSum={:+.2f} deg\n".format(
            mode_name.upper(), ds_frames, airborne_frames, p2p_stride_mm, min(stance_dxs), max(stance_dxs),
            l_air_max, arm_p2p, skull_pitch_mean, skull_pitch_p2p, tail_pitch_mean
        )
    )


def _run_self_test():
    print("=======================================================================================")
    print("T-Rex v12.0 (True Horizontal Balance + Direct-Drive 1:1) Walk/Run + IMU + DX8 Self-Test")
    print("=======================================================================================\n")

    gait = TrexV120DirectDriveGait(mode="walk", servo_profile="hv_brushless")
    assert gait.servos["hip_drive_l"].gear_ratio == 1.0, "CH0 must be 1:1 direct-drive"
    assert gait.servos["hip_drive_r"].gear_ratio == 1.0, "CH1 must be 1:1 direct-drive"

    _audit_mode_table(gait, "walk")
    _audit_mode_table(gait, "run")

    # Verify 6-Axis IMU (`BNO085` / `MPU6050`) Pitch/Roll PD Stabilization Layer
    imu_bno = IMUStabilizer(sensor_type="BNO085")
    trim_run = imu_bno.update(
        meas_pitch_deg=7.0,         # Stumbled +5 deg nose-down past +2.0 deg Run target
        meas_roll_deg=6.0,          # Tipping +6 deg right from 0 deg target
        target_pitch_deg=2.0,
        target_roll_deg=0.0,
        pitch_rate_dps=25.0,
        roll_rate_dps=18.0,
        mode="run",
    )
    assert trim_run["hip_pitch_trim_deg"] < -1.0, "IMU must trim hips negative to lift nose back up"
    assert trim_run["hip_roll_diff_deg"] < -1.0, "IMU must apply negative roll diff to counter right tip"
    assert trim_run["neck_pitch_trim_deg"] > 1.0, "IMU must counter-pitch neck for level gaze lock"
    pose_imu = gait.compute_pose(0.25, mode="run", imu_trim=trim_run)
    for name, us in pose_imu["pulses_us"].items():
        assert PWM_MIN_US <= us <= PWM_MAX_US, "IMU-trimmed PWM out of bounds: {}={}".format(name, us)

    imu_mpu = IMUStabilizer(sensor_type="MPU6050")
    roll_f, pitch_f = imu_mpu.fuse_accel_gyro(ax_g=0.03, ay_g=0.05, az_g=0.99, gx_dps=1.0, gy_dps=-2.0, dt_s=0.01)
    assert math.isfinite(roll_f) and math.isfinite(pitch_f), "MPU6050 complementary filter NaN"

    # Verify Drop-In Budget DS3218MG Servo Profile Toggle
    gait.set_servo_profile("ds3218mg_budget")
    assert "DS3218MG" in gait.servos["hip_drive_l"].model, "Budget profile toggle failed"
    pose_budget = gait.compute_pose(0.25, mode="run")
    assert pose_budget["cadence_hz"] <= 1.5, "Budget DS3218MG profile must cap cadence <= 1.5 Hz"
    gait.set_servo_profile("hv_brushless")
    assert "B53BHM" in gait.servos["hip_drive_l"].model, "HV Brushless profile toggle failed"

    # Verify Spektrum DX8 / Lemon Rx `Sw-G` Walk/Run & `Sw-H` Pose-Freeze Switches
    mixer = SpektrumMixer()
    cmd_walk = mixer.mix_ppm(thr_us=1900, steer_us=1650, jaw_us=1200, freeze_us=1000, mode_us=1100)
    cmd_run = mixer.mix_ppm(thr_us=1900, steer_us=1650, jaw_us=2000, freeze_us=1000, mode_us=1950)
    cmd_freeze = mixer.mix_sbus(thr_sbus=1800, steer_sbus=1800, jaw_sbus=1811, freeze_sbus=1700, mode_sbus=1750)

    assert cmd_walk["mode"] == "walk" and cmd_walk["cadence_hz"] <= 1.51, "Sw-G Walk switch failed"
    assert cmd_run["mode"] == "run" and cmd_run["cadence_hz"] >= 2.0, "Sw-G Run switch failed"
    assert cmd_run["stride_scale_l"] > cmd_run["stride_scale_r"], "Differential steering failed in Run"

    pose_run_rc = gait.compute_pose(0.25, rc_cmd=cmd_run, imu_trim=trim_run)
    assert pose_run_rc["mode"] == "run" and pose_run_rc["angles_deg"]["jaw_bowden"] >= 37.5, "Run RC mix failed"

    pose_frz = gait.compute_pose(0.25, rc_cmd=cmd_freeze, imu_trim=trim_run)
    assert pose_frz["frozen"] and abs(pose_frz["body_roll_deg"]) < 1e-6, "Sw-H freeze lock failed"
    assert abs(pose_frz["head_look_yaw_deg"]) < 1e-6, "Sw-H freeze must zero gaze yaw"
    for name, us in pose_frz["pulses_us"].items():
        assert PWM_MIN_US <= us <= PWM_MAX_US, "Frozen PWM out of bounds: {}={}".format(name, us)

    print("--- ALL v12.0 DIRECT-DRIVE 1:1 + HORIZONTAL BALANCE + IMU + SPEKTRUM CHECKS PASSED ---")
    print("  Drivetrain             : Coaxial Direct-Drive 1:1 (ZERO external side gears, 155.0 mm width)")
    print("  IMU BNO085 Run PD trim : hip_pitch={:+.2f} deg, hip_roll_diff={:+.2f} deg, neck_pitch={:+.2f} deg".format(
        trim_run["hip_pitch_trim_deg"], trim_run["hip_roll_diff_deg"], trim_run["neck_pitch_trim_deg"]
    ))
    print("  IMU MPU6050 CompFilter : roll={:+.2f} deg, pitch={:+.2f} deg (i2c=0x{:02X})".format(
        roll_f, pitch_f, imu_mpu.i2c_addr
    ))
    print("  Servo Profile Toggle   : hv_brushless (35 kg-cm, 2.4 Hz) <-> ds3218mg_budget (capped {:.1f} Hz) OK".format(
        pose_budget["cadence_hz"]
    ))
    print("  Spektrum Sw-G & Sw-H   : Sw-G Walk({:.2f} Hz)/Run({:.2f} Hz) OK | Sw-H Freeze=OK".format(
        cmd_walk["cadence_hz"], cmd_run["cadence_hz"]
    ))


if __name__ == "__main__":
    _run_self_test()
