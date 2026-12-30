"""
Motorized Walking T-Rex v7.0 — Exact "How T. rex walked" Biomechanics Firmware
=============================================================================
Pure Python 3 / MicroPython-compatible (uses ONLY stdlib `math`) bipedal gait
controller implementing the exact equations extracted from the "How T. rex
walked" Claude artifact (van Bijlert 2021, Hutchinson 2004/2005/2011, Sellers
2017, Bishop et al. 2021, Boeye 2026):

    - Bone ratios:       TH : SH : MT : TL = 1.13 : 1.26 : 0.70 : 0.58
    - Desktop scaling:   hip_height_mm = 195.0 (artifact ref: 2.8 m)
    - Duty factor:       DUTY = 0.65 (65% stance / 35% swing, ~30% double support,
                         0 airborne frames)
    - Hip vertical bob:  hipY = 2.8 - 0.025 * cos(4*pi*(p - 0.075))
    - CoM offset:        0.55 m forward of hips (~19.6% of hip height)
    - Toe pitch spline:  monotone cubic Hermite (Fritsch-Carlson), deg
    - Metatarsal lean:   monotone cubic Hermite (Fritsch-Carlson), deg
    - 2-link IK:         exact law-of-cosines femur/tibia solver
    - Tail lateral wag:  Bishop et al. 2021: bend = 0.32 * cos(2*pi*(ph - 0.62))
                         (bends toward whichever leg is stretched BACK, NOT lifted!)
    - Tail vert. heave:  0.006 * (x + 0.4)^2 * cos(4*pi*p - 0.6) (1x/step)
    - Neck S-curve/bob:  0.025 * (x - 1.6) * cos(4*pi*p - 1.2) (1x/step)
    - Muscle telemetry:  caudofemoralis, femorotibialis, gastrocnemius,
                         digital_flexors, hip_flexors, tibialis_cranialis
    - PWM output:        500-2500 us (1500 us center, 180 deg nominal span)

Usage (Desktop verification & 8-frame gait dump):
    python3 worker_ralph/firmware/trex_v7_exact_trex_gait.py

Usage (MicroPython on ESP32 / RP2040 with PCA9685):
    from trex_v7_exact_trex_gait import TrexV7ExactGait, TREX_V7_SERVOS
    gait = TrexV7ExactGait(hip_height_mm=195.0, cadence_hz=0.75)
    pose = gait.compute_pose(phase)
    pulses_us = pose["pulses_us"]
"""

import math


# ---------------------------------------------------------------------------
# Real T. rex Artifact Constants (Verbatim)
# ---------------------------------------------------------------------------

# Bone proportions (real T. rex, meters at reference hip height 2.8 m)
TH_RATIO = 1.13  # Femur (thigh)
SH_RATIO = 1.26  # Tibia/Fibula (shin)
MT_RATIO = 0.70  # Metatarsus (raised digitigrade heel segment)
TL_RATIO = 0.58  # Pedal phalanges (toe length)

REF_HIP_HEIGHT_M = 2.8
REF_HIP_BOB_AMP_M = 0.025
REF_HIP_BOB_PHASE_OFFSET = 0.075
REF_COM_OFFSET_M = 0.55       # ~19.6% of hip height forward of hips
REF_STRIDE_M = 3.88
REF_CYCLE_S = 3.03            # ~0.33 Hz full-size
REF_SPEED_MPS = 1.3           # 2.9 mph

DUTY = 0.65                   # 65% stance / 35% swing, ~30% double support

# Bishop et al. 2021 tail lateral wag & vertical heave / neck S-curve
TAIL_WAG_AMP_RAD = 0.32
TAIL_WAG_PHASE_PEAK = 0.62    # Peaks when near (left) leg is stretched BACK
TAIL_HEAVE_COEFF = 0.006
TAIL_HEAVE_PHASE_LAG = 0.6
NECK_BOB_COEFF = 0.025
NECK_BOB_PHASE_LAG = 1.2

# Default reference coordinates along the T. rex spine (meters, hip at x=0)
REF_TAIL_TIP_X_M = -3.4
REF_HEAD_X_M = 2.6

# Exact periodic spline control points: [phase, degrees]
PITCH_KNOTS = [
    [0.00, -8.0],
    [0.05, 0.0],
    [0.50, 0.0],
    [0.65, -32.0],
    [0.74, -58.0],
    [0.86, -30.0],
    [0.95, -8.0],
]

LEAN_KNOTS = [
    [0.00, 33.0],
    [0.15, 25.0],
    [0.33, 12.0],
    [0.50, 0.0],
    [0.65, -26.0],
    [0.71, -30.0],
    [0.79, 2.0],
    [0.87, 30.0],
    [0.95, 37.0],
]

# 8 classic gait frames for clear biomechanical inspection
GAIT_FRAMES = (
    (0.000, "Toes touch down"),
    (0.075, "Weight moves over"),
    (0.150, "Far foot lifts"),
    (0.325, "Tallest point"),
    (0.500, "Far foot lands"),
    (0.650, "Push-off"),
    (0.740, "Fold and swing"),
    (0.860, "Reach"),
)

# ---------------------------------------------------------------------------
# Servo PWM Specifications (PCA9685 16-ch, 500-2500 us)
# ---------------------------------------------------------------------------

PWM_MIN_US = 500
PWM_MAX_US = 2500
PWM_CENTER_US = 1500
PWM_US_PER_DEG = (PWM_MAX_US - PWM_MIN_US) / 180.0  # 11.1111 us/deg


class ServoSpec:
    """Mechanical & PWM specification for a single T-Rex v7.0 servo channel."""

    def __init__(self, channel, name, model, min_deg, max_deg, trim_deg=0.0, direction=1):
        self.channel = channel
        self.name = name
        self.model = model
        self.min_deg = min_deg
        self.max_deg = max_deg
        self.trim_deg = trim_deg
        self.direction = direction

    def angle_to_us(self, angle_deg):
        """Convert logical joint angle (deg) to clamped 500-2500 us PWM pulse."""
        clamped = _clamp(angle_deg, self.min_deg, self.max_deg)
        servo_deg = (clamped + self.trim_deg) * self.direction
        pulse = PWM_CENTER_US + servo_deg * PWM_US_PER_DEG
        return int(round(_clamp(pulse, PWM_MIN_US, PWM_MAX_US)))


TREX_V7_SERVOS = {
    "hip_pitch_l": ServoSpec(0, "hip_pitch_l", "DS3218MG", -55.0, 55.0, direction=1),
    "hip_pitch_r": ServoSpec(1, "hip_pitch_r", "DS3218MG", -55.0, 55.0, direction=-1),
    "knee_pitch_l": ServoSpec(2, "knee_pitch_l", "DS3218MG", -90.0, 10.0, direction=1),
    "knee_pitch_r": ServoSpec(3, "knee_pitch_r", "DS3218MG", -90.0, 10.0, direction=-1),
    "ankle_lean_l": ServoSpec(4, "ankle_lean_l", "MG996R", -45.0, 45.0, direction=1),
    "ankle_lean_r": ServoSpec(5, "ankle_lean_r", "MG996R", -45.0, 45.0, direction=-1),
    "toe_pitch_l": ServoSpec(6, "toe_pitch_l", "MG90S", -65.0, 15.0, direction=1),
    "toe_pitch_r": ServoSpec(7, "toe_pitch_r", "MG90S", -65.0, 15.0, direction=-1),
    "tail_yaw": ServoSpec(8, "tail_yaw", "MG996R", -25.0, 25.0, direction=1),
    "tail_heave": ServoSpec(9, "tail_heave", "MG996R", -20.0, 20.0, direction=1),
    "neck_pitch": ServoSpec(10, "neck_pitch", "DS3218MG", -25.0, 25.0, direction=1),
    "jaw": ServoSpec(11, "jaw", "MG90S", 0.0, 40.0, direction=1),
}


# ---------------------------------------------------------------------------
# Pure-Math Helpers & Monotone Cubic Hermite Spline (Fritsch-Carlson)
# ---------------------------------------------------------------------------

def _wrap01(x):
    """Wrap any phase into [0.0, 1.0)."""
    return x - math.floor(x)


def _clamp(x, lo, hi):
    """Clamp x to [lo, hi]."""
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


class PeriodicMonotoneCubicSpline:
    """
    Fritsch-Carlson monotone cubic Hermite spline interpolator on a periodic
    domain [0.0, 1.0). Guarantees no overshoot/undershoot between knots and
    smooth wrap-around continuity across phase 1.0 -> 0.0.
    """

    def __init__(self, knots):
        if len(knots) < 2:
            raise ValueError("Need at least 2 knots for spline interpolation.")

        # Sort knots by phase in [0, 1)
        pts = sorted([(float(p), float(v)) for p, v in knots], key=lambda kv: kv[0])
        xs = [p for p, _ in pts]
        ys = [v for _, v in pts]

        # Close the period explicitly if last knot is < 1.0
        if xs[-1] < 1.0:
            xs.append(xs[0] + 1.0)
            ys.append(ys[0])

        self.xs = xs
        self.ys = ys
        n = len(xs) - 1  # number of intervals

        # Secant slopes delta_k and interval widths h_k
        hs = [xs[i + 1] - xs[i] for i in range(n)]
        deltas = [(ys[i + 1] - ys[i]) / hs[i] for i in range(n)]

        # Initialize interior tangents using weighted harmonic/average rule
        ms = [0.0] * (n + 1)
        for i in range(1, n):
            if deltas[i - 1] * deltas[i] <= 0.0:
                ms[i] = 0.0
            else:
                ms[i] = 0.5 * (deltas[i - 1] + deltas[i])

        # Periodic endpoint tangent matching
        if deltas[n - 1] * deltas[0] <= 0.0:
            ms[0] = 0.0
            ms[n] = 0.0
        else:
            m_end = 0.5 * (deltas[n - 1] + deltas[0])
            ms[0] = m_end
            ms[n] = m_end

        # Fritsch-Carlson monotonicity constraint (alpha^2 + beta^2 <= 9)
        for i in range(n):
            d = deltas[i]
            if d == 0.0:
                ms[i] = 0.0
                ms[i + 1] = 0.0
            else:
                a = ms[i] / d
                b = ms[i + 1] / d
                s2 = a * a + b * b
                if s2 > 9.0:
                    tau = 3.0 / math.sqrt(s2)
                    ms[i] = tau * a * d
                    ms[i + 1] = tau * b * d

        self.hs = hs
        self.ms = ms

    def __call__(self, phase):
        """Evaluate spline at any phase (wrapped periodically into [0, 1))."""
        x = _wrap01(phase)
        xs = self.xs
        # Shift x into [xs[0], xs[-1]) if first knot > 0
        if x < xs[0]:
            x += 1.0

        # Binary-free linear scan (knots <= 12, fast on MicroPython)
        lo = 0
        n = len(xs) - 1
        while lo < n - 1 and x >= xs[lo + 1]:
            lo += 1

        h = self.hs[lo]
        t = (x - xs[lo]) / h
        t2 = t * t
        t3 = t2 * t

        # Hermite basis functions
        h00 = 2.0 * t3 - 3.0 * t2 + 1.0
        h10 = t3 - 2.0 * t2 + t
        h01 = -2.0 * t3 + 3.0 * t2
        h11 = t3 - t2

        return (
            h00 * self.ys[lo]
            + h10 * h * self.ms[lo]
            + h01 * self.ys[lo + 1]
            + h11 * h * self.ms[lo + 1]
        )


# Pre-built artifact splines
TOE_PITCH_SPLINE = PeriodicMonotoneCubicSpline(PITCH_KNOTS)
METATARSAL_LEAN_SPLINE = PeriodicMonotoneCubicSpline(LEAN_KNOTS)


# ---------------------------------------------------------------------------
# Exact 2-Link Law-of-Cosines IK & Kinematics
# ---------------------------------------------------------------------------

def solve_2link_ik(hip_x, hip_y, ankle_x, ankle_y, th_len, sh_len):
    """
    Exact 2-link law-of-cosines inverse kinematics for femur (TH) and tibia (SH).

    Coordinate frame (sagittal plane):
        +x = forward (direction of travel)
        +y = upward (vertical from ground plane y = 0)

    For a theropod / avian hip-knee-ankle Z-leg, the knee points FORWARD (+x).

    Returns dict with:
        knee_x, knee_y      : knee joint coordinates
        hip_pitch_deg       : femur angle from straight down (+ = swung forward)
        knee_bend_deg       : signed knee flexion angle (negative = flexed back)
        reach_dist          : Euclidean hip-to-ankle distance
        max_reach           : th_len + sh_len
        saturated           : True if target had to be clamped to workspace
    """
    dx = ankle_x - hip_x
    dy = ankle_y - hip_y  # negative when ankle is below hip
    raw_dist = math.sqrt(dx * dx + dy * dy)

    min_reach = abs(th_len - sh_len) + 1e-6
    max_reach = th_len + sh_len - 1e-6
    saturated = (raw_dist > max_reach) or (raw_dist < min_reach)
    d = _clamp(raw_dist, min_reach, max_reach)

    # Angle of vector hip->ankle measured from straight down (-y), + = forward (+x)
    base_angle = math.atan2(dx, -dy)

    # Law of cosines: angle at hip between hip->ankle line and femur (TH)
    cos_alpha = (th_len * th_len + d * d - sh_len * sh_len) / (2.0 * th_len * d)
    cos_alpha = _clamp(cos_alpha, -1.0, 1.0)
    alpha = math.acos(cos_alpha)

    # Theropod knee points FORWARD (+x), so add alpha to base_angle
    femur_angle = base_angle + alpha

    knee_x = hip_x + th_len * math.sin(femur_angle)
    knee_y = hip_y - th_len * math.cos(femur_angle)

    # Law of cosines: interior angle at knee
    cos_gamma = (th_len * th_len + sh_len * sh_len - d * d) / (2.0 * th_len * sh_len)
    cos_gamma = _clamp(cos_gamma, -1.0, 1.0)
    interior_knee = math.acos(cos_gamma)
    knee_bend_rad = -(math.pi - interior_knee)  # negative = bent backward

    return {
        "knee_x": knee_x,
        "knee_y": knee_y,
        "hip_pitch_deg": math.degrees(femur_angle),
        "knee_bend_deg": math.degrees(knee_bend_rad),
        "reach_dist": raw_dist,
        "max_reach": th_len + sh_len,
        "saturated": saturated,
    }


def _swing_lift_profile(s, peak_lift_m):
    """
    Smooth ground-clearance arch for ball-of-foot (MTP joint) during swing.
    s in [0, 1]: normalized swing progress (0 = toe-off, 1 = touchdown).
    Uses sin^2 for zero vertical velocity at both liftoff and touchdown.
    """
    u = _clamp(s, 0.0, 1.0)
    val = math.sin(math.pi * u)
    return peak_lift_m * val * val


def compute_muscle_activations(leg_phase, duty=DUTY):
    """
    Compute normalized [0.0, 1.0] muscle-activation telemetry for one leg
    consistent with real theropod gait biomechanics (Hutchinson 2004/2005,
    Bishop et al. 2021):
        - caudofemoralis     : primary femoral retractor (stance propulsion)
        - femorotibialis     : knee extensor (weight acceptance / anti-gravity)
        - gastrocnemius      : ankle extensor (late stance & push-off)
        - digital_flexors    : toe flexors (ground grip during stance & push-off)
        - hip_flexors        : protractor (late push-off & swing initiation)
        - tibialis_cranialis : ankle/toe dorsiflexor (swing ground clearance)
    """
    p = _wrap01(leg_phase)
    in_stance = p < duty

    if in_stance:
        s = p / duty  # 0..1 across stance
        # Caudofemoralis fires through stance, peaking around 35-55% stance
        caudofemoralis = 0.25 + 0.75 * math.sin(math.pi * _clamp(s, 0.0, 1.0))
        # Femorotibialis peaks during early-to-mid stance weight acceptance
        femorotibialis = 0.20 + 0.80 * math.exp(-((s - 0.30) / 0.28) ** 2)
        # Gastrocnemius ramps sharply toward push-off
        gastrocnemius = 0.10 + 0.90 * math.exp(-((s - 0.72) / 0.24) ** 2)
        # Digital flexors grip substrate through flat stance -> push-off
        digital_flexors = 0.15 + 0.85 * math.sin(math.pi * _clamp(s ** 0.85, 0.0, 1.0))
        # Hip flexors quiet during most of stance, pre-activate right before toe-off
        hip_flexors = 0.05 + 0.35 * math.exp(-((s - 0.96) / 0.10) ** 2)
        # Tibialis cranialis quiet in stance, brief pre-load at touchdown
        tibialis_cranialis = 0.05 + 0.30 * math.exp(-(s / 0.08) ** 2)
    else:
        w = (p - duty) / (1.0 - duty)  # 0..1 across swing
        caudofemoralis = 0.05 + 0.15 * math.exp(-((w - 0.95) / 0.12) ** 2)
        femorotibialis = 0.08 + 0.22 * math.exp(-((w - 0.88) / 0.16) ** 2)
        gastrocnemius = 0.05
        digital_flexors = 0.04
        # Hip flexors fire strongly in early-to-mid swing to protract leg
        hip_flexors = 0.20 + 0.80 * math.sin(math.pi * _clamp(w ** 0.8, 0.0, 1.0))
        # Tibialis cranialis peaks mid-swing for foot clearance
        tibialis_cranialis = 0.15 + 0.85 * math.sin(math.pi * _clamp(w, 0.0, 1.0))

    return {
        "caudofemoralis": round(_clamp(caudofemoralis, 0.0, 1.0), 4),
        "femorotibialis": round(_clamp(femorotibialis, 0.0, 1.0), 4),
        "gastrocnemius": round(_clamp(gastrocnemius, 0.0, 1.0), 4),
        "digital_flexors": round(_clamp(digital_flexors, 0.0, 1.0), 4),
        "hip_flexors": round(_clamp(hip_flexors, 0.0, 1.0), 4),
        "tibialis_cranialis": round(_clamp(tibialis_cranialis, 0.0, 1.0), 4),
    }


# ---------------------------------------------------------------------------
# Main Controller Class
# ---------------------------------------------------------------------------

class TrexV7ExactGait:
    """
    Exact T-Rex v7.0 biomechanical gait controller scaled to desktop robot size.
    """

    def __init__(
        self,
        hip_height_mm=195.0,
        cadence_hz=0.75,
        duty=DUTY,
        servos=None,
    ):
        self.hip_height_mm = float(hip_height_mm)
        self.scale_m_to_mm = self.hip_height_mm / REF_HIP_HEIGHT_M
        self.cadence_hz = float(cadence_hz)
        self.duty = float(duty)
        self.servos = servos if servos is not None else TREX_V7_SERVOS

        # Scaled segment lengths (mm) preserving exact TH:SH:MT:TL = 1.13:1.26:0.70:0.58
        self.th_mm = TH_RATIO * self.scale_m_to_mm
        self.sh_mm = SH_RATIO * self.scale_m_to_mm
        self.mt_mm = MT_RATIO * self.scale_m_to_mm
        self.tl_mm = TL_RATIO * self.scale_m_to_mm

        # Balance point (CoM) ~19.6% of hip height forward of hip joint
        self.com_offset_mm = REF_COM_OFFSET_M * self.scale_m_to_mm

        # Full-stride travel (artifact scaled to desktop mm)
        self.stride_mm = REF_STRIDE_M * self.scale_m_to_mm
        self.swing_lift_mm = 0.24 * self.scale_m_to_mm

    def hip_height_at(self, phase):
        """
        Inverted-pendulum hip vertical bob (2x per stride):
            hipY = 2.8 - 0.025 * cos(4*pi*(p - 0.075))   [meters, full-size]
        Tallest at p = 0.325 and 0.825; lowest at p = 0.075 and 0.575.
        """
        p = _wrap01(phase)
        hip_y_m = REF_HIP_HEIGHT_M - REF_HIP_BOB_AMP_M * math.cos(
            4.0 * math.pi * (p - REF_HIP_BOB_PHASE_OFFSET)
        )
        return hip_y_m * self.scale_m_to_mm

    def tail_lateral_wag_rad(self, phase):
        """
        Bishop et al. 2021 counter-rotation tail wag (1x per stride):
            bend = 0.32 * cos(2*pi*(ph - 0.62))
        Positive = bends toward LEFT (near) leg; negative = toward RIGHT (far) leg.
        Peaks toward whichever leg is stretched BACK (ph=0.62 left, ph=0.12 right),
        NOT toward the lifted swing leg!
        """
        ph = _wrap01(phase)
        return TAIL_WAG_AMP_RAD * math.cos(2.0 * math.pi * (ph - TAIL_WAG_PHASE_PEAK))

    def tail_vertical_heave_mm(self, phase, spine_x_m=REF_TAIL_TIP_X_M):
        """
        Ligament-suspended tail vertical bounce (1x per step, lagging hip heave):
            z = 0.006 * (x + 0.4)^2 * cos(4*pi*p - 0.6)
        """
        p = _wrap01(phase)
        dx = spine_x_m + 0.4
        heave_m = TAIL_HEAVE_COEFF * (dx * dx) * math.cos(
            4.0 * math.pi * p - TAIL_HEAVE_PHASE_LAG
        )
        return heave_m * self.scale_m_to_mm

    def neck_vertical_bob_mm(self, phase, spine_x_m=REF_HEAD_X_M):
        """
        Linear forward gaze-stabilizing neck S-curve / head bob (1x per step):
            z = 0.025 * (x - 1.6) * cos(4*pi*p - 1.2)
        """
        p = _wrap01(phase)
        bob_m = NECK_BOB_COEFF * (spine_x_m - 1.6) * math.cos(
            4.0 * math.pi * p - NECK_BOB_PHASE_LAG
        )
        return bob_m * self.scale_m_to_mm

    def _solve_leg(self, leg_phase, hip_y_mm):
        """Solve full digitigrade kinematics + muscles for a single leg."""
        ph = _wrap01(leg_phase)
        in_stance = ph < self.duty

        toe_pitch_deg = TOE_PITCH_SPLINE(ph)
        mt_lean_deg = METATARSAL_LEAN_SPLINE(ph)

        # Ball-of-foot (MTP joint) horizontal position relative to hip.
        # Foot travels from +half_stance (touchdown) to -half_stance (push-off).
        half_stance = 0.5 * self.stride_mm * self.duty
        if in_stance:
            s = ph / self.duty
            mtp_x = half_stance * (1.0 - 2.0 * s)
            mtp_y = 0.0
        else:
            w = (ph - self.duty) / (1.0 - self.duty)
            # Smooth cosine recovery from rear toe-off back to front touchdown
            mtp_x = -half_stance * math.cos(math.pi * w)
            mtp_y = _swing_lift_profile(w, self.swing_lift_mm)

        # Ankle joint sits MT length above/behind MTP according to lean angle.
        # Positive lean pitches metatarsal so ankle sits behind MTP (closer to hip
        # at touchdown); negative lean pitches ankle ahead of MTP (closer to hip
        # at push-off).
        lean_rad = math.radians(mt_lean_deg)
        ankle_x = mtp_x - self.mt_mm * math.sin(lean_rad)
        ankle_y = mtp_y + self.mt_mm * math.cos(lean_rad)

        # Toe tip from MTP joint and toe pitch spline
        pitch_rad = math.radians(toe_pitch_deg)
        toe_tip_x = mtp_x + self.tl_mm * math.cos(pitch_rad)
        toe_tip_y = mtp_y + self.tl_mm * math.sin(pitch_rad)

        ik = solve_2link_ik(
            hip_x=0.0,
            hip_y=hip_y_mm,
            ankle_x=ankle_x,
            ankle_y=ankle_y,
            th_len=self.th_mm,
            sh_len=self.sh_mm,
        )

        muscles = compute_muscle_activations(ph, self.duty)

        return {
            "phase": ph,
            "in_stance": in_stance,
            "toe_pitch_deg": toe_pitch_deg,
            "mt_lean_deg": mt_lean_deg,
            "hip_pitch_deg": ik["hip_pitch_deg"],
            "knee_bend_deg": ik["knee_bend_deg"],
            "ankle_x_mm": ankle_x,
            "ankle_y_mm": ankle_y,
            "knee_x_mm": ik["knee_x"],
            "knee_y_mm": ik["knee_y"],
            "mtp_x_mm": mtp_x,
            "mtp_y_mm": mtp_y,
            "toe_tip_x_mm": toe_tip_x,
            "toe_tip_y_mm": toe_tip_y,
            "reach_mm": ik["reach_dist"],
            "max_reach_mm": ik["max_reach"],
            "ik_saturated": ik["saturated"],
            "muscles": muscles,
        }

    def compute_pose(self, phase, roar=False):
        """
        Compute the full T-Rex v7.0 biomechanical pose, muscle telemetry,
        and clamped 500-2500 us servo PWM pulses for stride phase in [0, 1).
        """
        p = _wrap01(phase)
        p_r = _wrap01(p + 0.5)

        hip_y_mm = self.hip_height_at(p)
        left = self._solve_leg(p, hip_y_mm)
        right = self._solve_leg(p_r, hip_y_mm)

        tail_wag_rad = self.tail_lateral_wag_rad(p)
        tail_yaw_deg = math.degrees(tail_wag_rad)

        tail_heave_mm = self.tail_vertical_heave_mm(p)
        # Convert tip heave over ~3.4 m tail length to angular pitch (deg)
        tail_heave_deg = math.degrees(
            math.atan2(tail_heave_mm, abs(REF_TAIL_TIP_X_M) * self.scale_m_to_mm)
        )

        neck_bob_mm = self.neck_vertical_bob_mm(p)
        # Convert head vertical displacement over ~1.0 m neck lever arm to pitch (deg)
        neck_pitch_deg = math.degrees(
            math.atan2(neck_bob_mm, 1.0 * self.scale_m_to_mm)
        )

        # Gentle breathing jaw or full roar
        jaw_deg = 38.0 if roar else (9.0 + 4.0 * math.sin(2.0 * math.pi * p))

        angles_deg = {
            "hip_pitch_l": left["hip_pitch_deg"],
            "hip_pitch_r": right["hip_pitch_deg"],
            "knee_pitch_l": left["knee_bend_deg"],
            "knee_pitch_r": right["knee_bend_deg"],
            "ankle_lean_l": left["mt_lean_deg"],
            "ankle_lean_r": right["mt_lean_deg"],
            "toe_pitch_l": left["toe_pitch_deg"],
            "toe_pitch_r": right["toe_pitch_deg"],
            "tail_yaw": tail_yaw_deg,
            "tail_heave": tail_heave_deg,
            "neck_pitch": neck_pitch_deg,
            "jaw": jaw_deg,
        }

        pulses_us = {}
        for name, spec in self.servos.items():
            pulses_us[name] = spec.angle_to_us(angles_deg[name])

        return {
            "phase": p,
            "hip_y_mm": hip_y_mm,
            "double_support": left["in_stance"] and right["in_stance"],
            "airborne": (not left["in_stance"]) and (not right["in_stance"]),
            "left": left,
            "right": right,
            "tail_wag_rad": tail_wag_rad,
            "tail_yaw_deg": tail_yaw_deg,
            "tail_heave_mm": tail_heave_mm,
            "neck_bob_mm": neck_bob_mm,
            "angles_deg": angles_deg,
            "pulses_us": pulses_us,
        }


# ---------------------------------------------------------------------------
# Self-Test & 8-Frame Gait Verification
# ---------------------------------------------------------------------------

def _run_self_test():
    gait = TrexV7ExactGait(hip_height_mm=195.0, cadence_hz=0.75)

    print("=== T-Rex v7.0 Exact Biomechanics Gait Controller ===")
    print("Proportions TH:SH:MT:TL = {:.2f}:{:.2f}:{:.2f}:{:.2f}".format(
        TH_RATIO, SH_RATIO, MT_RATIO, TL_RATIO
    ))
    print("Desktop lengths (mm): TH={:.2f}, SH={:.2f}, MT={:.2f}, TL={:.2f} | hip_height={:.1f} mm".format(
        gait.th_mm, gait.sh_mm, gait.mt_mm, gait.tl_mm, gait.hip_height_mm
    ))
    print("Duty factor: {:.2f} | CoM forward offset: {:.2f} mm ({:.1f}% of hip height)".format(
        gait.duty, gait.com_offset_mm, 100.0 * gait.com_offset_mm / gait.hip_height_mm
    ))
    print()

    # 1. Print 8 classic gait frames + muscle telemetry + PWM sample
    print("--- 8 Classic Gait Frames ---")
    hdr = "{:<18s} {:>6s} {:>7s} {:>6s} {:>6s} {:>7s} {:>7s} {:>7s} {:>7s} {:>7s}".format(
        "Frame", "Phase", "HipYmm", "LStnc", "RStnc", "LPitch", "LLean", "LHip", "LKnee", "TailYaw"
    )
    print(hdr)
    print("-" * len(hdr))
    for p, label in GAIT_FRAMES:
        pose = gait.compute_pose(p)
        L = pose["left"]
        R = pose["right"]
        print("{:<18s} {:6.3f} {:7.2f} {:>6s} {:>6s} {:7.1f} {:7.1f} {:7.1f} {:7.1f} {:7.1f}".format(
            label,
            p,
            pose["hip_y_mm"],
            "Y" if L["in_stance"] else "-",
            "Y" if R["in_stance"] else "-",
            L["toe_pitch_deg"],
            L["mt_lean_deg"],
            L["hip_pitch_deg"],
            L["knee_bend_deg"],
            pose["tail_yaw_deg"],
        ))

    print()
    print("--- Muscle-Activation Telemetry (Left Leg, 0..1) ---")
    mhdr = "{:<18s} {:>8s} {:>8s} {:>8s} {:>8s} {:>8s} {:>8s}".format(
        "Frame", "CaudoFem", "FemTib", "Gastroc", "DigFlex", "HipFlex", "TibCran"
    )
    print(mhdr)
    print("-" * len(mhdr))
    for p, label in GAIT_FRAMES:
        m = gait.compute_pose(p)["left"]["muscles"]
        print("{:<18s} {:8.3f} {:8.3f} {:8.3f} {:8.3f} {:8.3f} {:8.3f}".format(
            label,
            m["caudofemoralis"],
            m["femorotibialis"],
            m["gastrocnemius"],
            m["digital_flexors"],
            m["hip_flexors"],
            m["tibialis_cranialis"],
        ))

    print()
    print("--- Sample PWM Pulses @ p=0.000 (Toes touch down, us) ---")
    sample_pulses = gait.compute_pose(0.0)["pulses_us"]
    for name in sorted(sample_pulses.keys()):
        print("  {:<14s}: {:4d} us".format(name, sample_pulses[name]))

    # 2. Dense verification across 1000 stride samples
    n_samples = 1000
    airborne_count = 0
    double_support_count = 0
    stance_l_count = 0
    ik_sat_count = 0
    max_knee_step = 0.0
    max_hip_step = 0.0
    prev_hip = None
    prev_knee = None

    for i in range(n_samples):
        p = float(i) / n_samples
        pose = gait.compute_pose(p)
        L = pose["left"]
        R = pose["right"]

        if pose["airborne"]:
            airborne_count += 1
        if pose["double_support"]:
            double_support_count += 1
        if L["in_stance"]:
            stance_l_count += 1
        if L["ik_saturated"] or R["ik_saturated"]:
            ik_sat_count += 1

        # Finite & realistic joint checks
        for leg in (L, R):
            for k in ("hip_pitch_deg", "knee_bend_deg", "mt_lean_deg", "toe_pitch_deg"):
                val = leg[k]
                assert math.isfinite(val), "Non-finite {} at p={}".format(k, p)
            assert -90.0 <= leg["knee_bend_deg"] <= 0.0, "Unrealistic knee bend at p={}: {}".format(
                p, leg["knee_bend_deg"]
            )

        if prev_hip is not None:
            max_hip_step = max(max_hip_step, abs(L["hip_pitch_deg"] - prev_hip))
            max_knee_step = max(max_knee_step, abs(L["knee_bend_deg"] - prev_knee))
        prev_hip = L["hip_pitch_deg"]
        prev_knee = L["knee_bend_deg"]

        # Valid PWM pulse bounds
        for ch_name, us in pose["pulses_us"].items():
            assert PWM_MIN_US <= us <= PWM_MAX_US, "PWM out of bounds for {}: {} us".format(ch_name, us)

    measured_duty = stance_l_count / float(n_samples)
    measured_ds = double_support_count / float(n_samples)

    assert abs(measured_duty - DUTY) < 0.005, "Duty mismatch: {}".format(measured_duty)
    assert airborne_count == 0, "Expected 0 airborne frames, got {}".format(airborne_count)
    assert ik_sat_count == 0, "IK saturated on {} / {} samples".format(ik_sat_count, n_samples)

    # 3. Bishop et al. 2021 tail wag direction check:
    #    - At p=0.62, LEFT leg is stretched BACK -> tail wag must peak POSITIVE (toward left)
    #    - At p=0.12, RIGHT leg is stretched BACK -> tail wag must peak NEGATIVE (toward right)
    #    - At p=0.825 (left leg lifted mid-swing), wag must NOT peak positive
    wag_left_back = gait.tail_lateral_wag_rad(0.62)
    wag_right_back = gait.tail_lateral_wag_rad(0.12)
    wag_left_lifted = gait.tail_lateral_wag_rad(0.825)
    assert wag_left_back > 0.31, "Tail must bend toward stretched-back left leg: {}".format(wag_left_back)
    assert wag_right_back < -0.31, "Tail must bend toward stretched-back right leg: {}".format(wag_right_back)
    assert abs(wag_left_lifted) < abs(wag_left_back) * 0.5, "Tail should NOT peak toward lifted leg"

    # 4. Spline exact knot checks (no overshoot on flat stance)
    assert abs(TOE_PITCH_SPLINE(0.05) - 0.0) < 1e-6
    assert abs(TOE_PITCH_SPLINE(0.25) - 0.0) < 1e-6
    assert abs(TOE_PITCH_SPLINE(0.50) - 0.0) < 1e-6
    assert abs(TOE_PITCH_SPLINE(0.74) - (-58.0)) < 1e-6
    assert abs(METATARSAL_LEAN_SPLINE(0.00) - 33.0) < 1e-6
    assert abs(METATARSAL_LEAN_SPLINE(0.71) - (-30.0)) < 1e-6

    print()
    print("--- Self-Test PASSED ---")
    print("  Measured DUTY         : {:.3f} (target {:.2f})".format(measured_duty, DUTY))
    print("  Double-support overlap: {:.1f}%".format(100.0 * measured_ds))
    print("  Airborne frames       : {} / {}".format(airborne_count, n_samples))
    print("  IK saturated samples  : {} / {}".format(ik_sat_count, n_samples))
    print("  Max step (1/1000 cyc) : hip={:.2f} deg, knee={:.2f} deg".format(max_hip_step, max_knee_step))
    print("  Bishop 2021 tail wag  : left_back={:+.3f} rad, right_back={:+.3f} rad, left_lifted={:+.3f} rad".format(
        wag_left_back, wag_right_back, wag_left_lifted
    ))
    print("  PWM bounds            : ALL within {}-{} us".format(PWM_MIN_US, PWM_MAX_US))


if __name__ == "__main__":
    _run_self_test()
