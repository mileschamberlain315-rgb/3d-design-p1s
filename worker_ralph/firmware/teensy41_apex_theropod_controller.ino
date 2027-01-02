/**
 * @file teensy41_apex_theropod_controller.ino
 * @brief Teensy 4.1 200 Hz Real-Time Apex Theropod Locomotion & Actuator Controller (Wave 10A)
 *
 * Production-grade embedded robotics firmware supporting all 3 museum-grade studio species:
 *   - SPECIES_TREX_AK60      : Tyrannosaurus rex (Adult Apex) — CubeMars AK60-6 MIT-Mode CAN hips
 *                              + Feetech STS3250/STS3215 1 Mbps half-duplex TTL knees/tail/neck
 *   - SPECIES_ALLOSAURUS_STS : Allosaurus fragilis (Jurassic Pursuit Runner) — STS3250/STS3215 bus
 *   - SPECIES_UTAHRAPTOR_STS : Utahraptor ostrommaysi (Hyper-Cursorial Dromaeosaurid) — STS3250/STS3215 bus
 *
 * Subsystems:
 *   1. CubeMars AK60-6 MIT-Mode CAN Driver (FlexCAN_T4, 1 Mbps):
 *      - Exact 8-byte MIT pack/unpack (p_des 16-bit, v_des 12-bit, kp 12-bit, kd 12-bit, t_ff 12-bit)
 *      - Control frames: Enable (0xFC), Disable (0xFD), Set Zero (0xFE)
 *      - Strict +/-9.0 N*m torque clamp + instant zero-torque E-stop on RC loss or >22 deg IMU tilt
 *   2. Feetech STS3250 / STS3215 1 Mbps Half-Duplex TTL Driver:
 *      - SYNC_WRITE (0x83) packet builder with verified 8-bit inverted checksum
 *   3. PWM Actuator Drivers:
 *      - Actuonix PQ12-R linear jaw actuator (50 Hz, 1000-2000 us)
 *      - KST X08H Plus eyelid servo (organic periodic blink + manual RC override)
 *   4. BNO085 9-DOF IMU Active Balance + Vestibulo-Ocular Reflex (VOR) Head Lock:
 *      - 0.82 (T-Rex) / 0.85 (Allosaurus) / 0.88 (Utahraptor) counter-pitch & counter-yaw head lock
 *      - Active hip-roll / hip-pitch PD damping trim + >22 deg tilt hardware E-stop
 *   5. Spektrum AR620 DSMX 6-Channel RC Input + 250 ms Failsafe Watchdog:
 *      - CH1: Throttle / speed (idle -> walk / run / sprint)
 *      - CH2: Steering / yaw
 *      - CH3: Torso pitch / crouch offset
 *      - CH4: Jaw / roar manual override (+ high-end eyelid squint override)
 *      - CH5: 3-position gait mode switch (Walk / Run / Sprint)
 *      - CH6: Hardware E-stop arm/disarm switch
 *   6. Exact C++17 Port of apex_biomechanics_v10:
 *      - C-infinity smooth_meta_angle, SLIP heave/rebound, damped LM 2-DOF leg IK,
 *        traveling-wave tail sin(2*pi*phase - k*i), VOR neck, and organic eyelid blink curve.
 *
 * Host Unit Test Mode:
 *   Define APEX_HOST_TEST before including this file to compile and unit-test all pure C++
 *   protocol, safety, and biomechanics modules on a desktop host with clang++/g++.
 */

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>

#ifndef APEX_HOST_TEST
  #include <Arduino.h>
  #include <FlexCAN_T4.h>
  #include <Servo.h>
  #include <Wire.h>
  #include <Adafruit_BNO08x.h>
#endif

// ============================================================================
// 1. SPECIES SELECTION & SYSTEM CONSTANTS
// ============================================================================
#define SPECIES_TREX_AK60      1
#define SPECIES_ALLOSAURUS_STS 2
#define SPECIES_UTAHRAPTOR_STS 3

#ifndef APEX_ACTIVE_SPECIES
  #define APEX_ACTIVE_SPECIES SPECIES_TREX_AK60
#endif

namespace apex_fw {

constexpr float kPi                = 3.14159265358979323846f;
constexpr float kTwoPi             = 6.28318530717958647692f;
constexpr float kDegToRad          = kPi / 180.0f;
constexpr float kRadToDeg          = 180.0f / kPi;

constexpr uint32_t kLoopFreqHz     = 200U;
constexpr uint32_t kLoopPeriodUs   = 1000000U / kLoopFreqHz;  // 5000 us
constexpr float    kLoopDtS        = 1.0f / static_cast<float>(kLoopFreqHz);

// Safety interlocks
constexpr float    kAk60MaxTorqueNm    = 9.0f;   // Strict +/-9.0 N*m software safety clamp
constexpr float    kImuMaxTiltDeg      = 22.0f;  // Instant E-stop if |roll| or |pitch| > 22 deg
constexpr uint32_t kRcTimeoutMs        = 250U;   // Instant E-stop on lost RC signal (>250 ms)

// CubeMars AK60-6 MIT-Mode CAN Scaling Constants (official V1.1 / V3.0 datasheet)
// Position: 16-bit [-12.5, +12.5] rad
// Velocity: 12-bit [-45.0, +45.0] rad/s (CubeMars AK60-6 V1.1/V3.0 MIT-mode spec)
// Kp:       12-bit [  0.0, 500.0] N*m/rad
// Kd:       12-bit [  0.0,   5.0] N*m*s/rad
// Torque:   12-bit [-15.0, +15.0] N*m (clamped to +/-9.0 N*m before packing)
constexpr float kMitPMin  = -12.5f;
constexpr float kMitPMax  =  12.5f;
constexpr float kMitVMin  = -45.0f;
constexpr float kMitVMax  =  45.0f;
constexpr float kMitKpMin =   0.0f;
constexpr float kMitKpMax = 500.0f;
constexpr float kMitKdMin =   0.0f;
constexpr float kMitKdMax =   5.0f;
constexpr float kMitTMin  = -15.0f;
constexpr float kMitTMax  =  15.0f;

// CubeMars MIT Control Command Bytes (bytes 0..6 = 0xFF, byte 7 = cmd)
constexpr uint8_t kMitCmdEnable  = 0xFCU;
constexpr uint8_t kMitCmdDisable = 0xFDU;
constexpr uint8_t kMitCmdSetZero = 0xFEU;

// CAN IDs for T-Rex AK60-6 Hip Actuators
constexpr uint32_t kCanIdHipLeft  = 0x01U;
constexpr uint32_t kCanIdHipRight = 0x02U;

// Feetech STS3250 / STS3215 Protocol Constants (1 Mbps half-duplex TTL)
constexpr uint32_t kStsBaudRate      = 1000000U;
constexpr uint8_t  kStsHeader0       = 0xFFU;
constexpr uint8_t  kStsHeader1       = 0xFFU;
constexpr uint8_t  kStsBroadcastId   = 0xFEU;
constexpr uint8_t  kStsInstWriteData = 0x03U;
constexpr uint8_t  kStsInstSyncWrite = 0x83U;
constexpr uint8_t  kStsRegTorqueEn   = 0x28U;
constexpr uint8_t  kStsRegGoalPosL   = 0x2AU;
constexpr uint8_t  kStsSyncDataLen   = 6U;  // pos_L, pos_H, time_L, time_H, speed_L, speed_H
constexpr uint16_t kStsCenterSteps   = 2048U;
constexpr float    kStsStepsPerDeg   = 4096.0f / 360.0f;

// PWM Servo Bounds (Actuonix PQ12-R jaw & KST X08H Plus eyelid)
constexpr uint16_t kPwmMinUs         = 1000U;
constexpr uint16_t kPwmCenterUs      = 1500U;
constexpr uint16_t kPwmMaxUs         = 2000U;

// Enumerations
enum class SpeciesId : uint8_t {
  TrexAk60      = SPECIES_TREX_AK60,
  AllosaurusSts = SPECIES_ALLOSAURUS_STS,
  UtahraptorSts = SPECIES_UTAHRAPTOR_STS
};

enum class GaitMode : uint8_t {
  Walk   = 0,
  Run    = 1,
  Sprint = 2
};

enum class TailProfile : uint8_t {
  CaudofemoralisHeavy   = 0,  // T-Rex
  SinuousPursuit        = 1,  // Allosaurus
  DromaeosauridRudder   = 2   // Utahraptor
};

enum class EstopReason : uint8_t {
  None         = 0,
  RcDisarmed   = 1,
  RcSignalLost = 2,
  ImuTiltLimit = 3,
  ImuFault     = 4
};

// ============================================================================
// 2. MATH UTILITIES & EXACT C++ PORT OF APEX_BIOMECHANICS_V10
// ============================================================================
inline float clampf(float v, float lo, float hi) {
  return (v < lo) ? lo : ((v > hi) ? hi : v);
}

inline float wrap01(float x) {
  float r = std::fmod(x, 1.0f);
  return (r < 0.0f) ? (r + 1.0f) : r;
}

inline float smootherstep_c2(float t) {
  t = clampf(t, 0.0f, 1.0f);
  return t * t * t * (t * (6.0f * t - 15.0f) + 10.0f);
}

inline float smooth_max(float a, float b, float eps = 4.5f) {
  return 0.5f * (a + b) + 0.5f * std::hypot(a - b, eps);
}

/**
 * C-infinity collision-free metatarsus angle replacing hard max(-0.58*tibia, tibia-73.5).
 * Strictly satisfies meta_ang >= tibia_ang - 73.5 everywhere with zero derivative kink.
 */
inline float smooth_meta_angle(float tibia_ang_deg, float eps = 4.5f) {
  return smooth_max(-0.58f * tibia_ang_deg, tibia_ang_deg - 73.5f, eps);
}

inline void rot2_xz(float deg, float vx, float vz, float& out_x, float& out_z) {
  const float a = deg * kDegToRad;
  const float ca = std::cos(a);
  const float sa = std::sin(a);
  out_x = vx * ca + vz * sa;
  out_z = -vx * sa + vz * ca;
}

struct Mat3 {
  float m[3][3];
};

inline Mat3 rot_xy_matrix(float roll_deg, float pitch_deg) {
  // Extrinsic XY Euler: R = Ry(pitch) * Rx(roll), matching scipy Rotation.from_euler("xy", [roll, pitch])
  const float rx = roll_deg * kDegToRad;
  const float ry = pitch_deg * kDegToRad;
  const float cx = std::cos(rx), sx = std::sin(rx);
  const float cy = std::cos(ry), sy = std::sin(ry);
  Mat3 r{};
  r.m[0][0] = cy;   r.m[0][1] = sx * sy; r.m[0][2] = cx * sy;
  r.m[1][0] = 0.0f; r.m[1][1] = cx;      r.m[1][2] = -sx;
  r.m[2][0] = -sy;  r.m[2][1] = sx * cy; r.m[2][2] = cx * cy;
  return r;
}

inline void mat3_mul_vec(const Mat3& r, float x, float y, float z,
                         float& ox, float& oy, float& oz) {
  ox = r.m[0][0] * x + r.m[0][1] * y + r.m[0][2] * z;
  oy = r.m[1][0] * x + r.m[1][1] * y + r.m[1][2] * z;
  oz = r.m[2][0] * x + r.m[2][1] * y + r.m[2][2] * z;
}

inline Mat3 mat3_mul(const Mat3& a, const Mat3& b) {
  Mat3 c{};
  for (int i = 0; i < 3; ++i) {
    for (int j = 0; j < 3; ++j) {
      c.m[i][j] = a.m[i][0] * b.m[0][j] + a.m[i][1] * b.m[1][j] + a.m[i][2] * b.m[2][j];
    }
  }
  return c;
}

// ============================================================================
// 3. SPECIES BIOMECHANICS V10 PROFILES
// ============================================================================
struct SpeciesProfile {
  SpeciesId   id;
  bool        uses_ak60_hips;
  float       hip_shaft_x, hip_shaft_z;
  float       femur_x, femur_z;
  float       tibia_x, tibia_z;
  float       meta_x, meta_z;
  float       foot_ankle_z;
  float       toe_hinge_x, toe_hinge_z;
  float       foot_center_y;
  float       toe_reach_mm;
  float       heel_len_mm;

  // Indexed by GaitMode: [0]=Walk, [1]=Run, [2]=Sprint
  float       hip_z_mm[3];
  float       duty_factor[3];
  float       pelvic_roll_deg[3];
  float       pelvic_yaw_deg[3];
  float       heave_comp_mm[3];
  float       heave_rebound_mm[3];
  float       surge_mm[3];
  float       pitch_base_deg[3];
  float       pitch_amp_deg[3];
  float       stride_x_start_mm[3];
  float       stride_x_end_mm[3];
  float       swing_lift_mm[3];
  float       pushoff_pitch_deg[3];
  float       swing_toe_curl_deg[3];
  float       tail_yaw_amp_deg[3];
  float       tail_pitch_amp_deg[3];
  float       cadence_max_hz[3];

  uint8_t     tail_segments;
  uint8_t     neck_segments;
  float       tail_k_wave_rad;
  TailProfile tail_profile;
  float       head_lock_pitch;
  float       head_lock_yaw;
  float       sickle_claw_elevated_deg;
  float       max_jaw_deg;
};

inline SpeciesProfile get_species_profile(SpeciesId id) {
  switch (id) {
    case SpeciesId::AllosaurusSts:
      return SpeciesProfile{
          SpeciesId::AllosaurusSts, false,
          -8.0f, -4.0f,
          19.25f, -41.23f,
          -25.34f, -43.96f,
          8.40f, -26.95f,
          19.2f, 12.2f, 4.4f, 36.5f, 44.5f, 27.0f,
          {128.0f, 126.0f, 126.0f},
          {0.58f, 0.45f, 0.37f},
          {3.6f, 4.4f, 4.8f},
          {5.5f, 6.8f, 7.5f},
          {3.0f, 5.2f, 5.8f},
          {1.6f, 4.5f, 7.5f},
          {2.4f, 4.8f, 6.5f},
          {0.5f, 3.8f, 5.5f},
          {1.1f, 1.2f, 1.1f},
          {18.0f, 20.0f, 19.0f},
          {-25.0f, -30.0f, -31.0f},
          {22.0f, 27.0f, 27.0f},
          {27.0f, 33.0f, 37.0f},
          {-24.0f, -26.0f, -28.0f},
          {13.5f, 17.0f, 20.0f},
          {2.2f, 3.0f, 3.6f},
          {1.6f, 2.5f, 3.2f},
          10U, 5U, 0.28f, TailProfile::SinuousPursuit,
          0.85f, 0.85f, 0.0f, 48.0f
      };

    case SpeciesId::UtahraptorSts:
      return SpeciesProfile{
          SpeciesId::UtahraptorSts, false,
          -8.0f, -4.0f,
          20.90f, -44.764f,
          -27.512f, -47.728f,
          9.12f, -29.26f,
          19.6f, 12.2f, 4.4f, 36.5f, 45.8f, 27.0f,
          {138.0f, 136.0f, 136.0f},
          {0.56f, 0.42f, 0.36f},
          {3.1f, 3.9f, 4.3f},
          {6.0f, 7.5f, 8.5f},
          {3.4f, 5.8f, 7.4f},
          {1.8f, 5.2f, 7.8f},
          {2.8f, 5.5f, 7.8f},
          {1.0f, 4.0f, 5.4f},
          {1.0f, 1.2f, 1.1f},
          {20.0f, 21.0f, 22.0f},
          {-27.0f, -33.0f, -36.0f},
          {26.0f, 32.0f, 34.0f},
          {28.0f, 35.0f, 38.0f},
          {-26.0f, -28.0f, -30.0f},
          {14.0f, 18.0f, 22.0f},
          {2.0f, 2.8f, 3.5f},
          {1.7f, 2.7f, 3.6f},
          10U, 5U, 0.34f, TailProfile::DromaeosauridRudder,
          0.88f, 0.88f, 42.0f, 42.0f
      };

    case SpeciesId::TrexAk60:
    default:
      return SpeciesProfile{
          SpeciesId::TrexAk60, true,
          -12.0f, -6.0f,
          27.5f, -58.9f,
          -36.2f, -62.8f,
          12.0f, -38.5f,
          28.0f, 18.0f, 5.5f, 42.5f, 74.0f, 43.5f,
          {184.0f, 179.0f, 179.0f},
          {0.60f, 0.52f, 0.51f},
          {3.4f, 4.1f, 4.4f},
          {4.2f, 5.0f, 5.5f},
          {4.2f, 6.0f, 6.2f},
          {2.0f, 3.0f, 2.8f},
          {2.5f, 4.5f, 6.0f},
          {-0.8f, 2.5f, 5.0f},
          {1.3f, 1.4f, 1.1f},
          {26.0f, 28.0f, 27.0f},
          {-34.0f, -40.0f, -40.0f},
          {32.0f, 36.0f, 32.5f},
          {26.0f, 31.0f, 34.0f},
          {-20.0f, -22.0f, -24.0f},
          {11.5f, 14.5f, 16.5f},
          {2.8f, 3.6f, 4.2f},
          {1.5f, 2.2f, 2.6f},
          11U, 6U, 0.22f, TailProfile::CaudofemoralisHeavy,
          0.82f, 0.82f, 0.0f, 38.0f
      };
  }
}

// ============================================================================
// 4. SLIP COM DYNAMICS, FOOT/TOE, 2-DOF LEG IK, TAIL WAVE, VOR NECK & BLINK
// ============================================================================
struct SlipBodyState {
  float duty_factor;
  float body_heave_mm;
  float body_surge_mm;
  float body_pitch_deg;
  float body_roll_deg;
  float body_yaw_deg;
  bool  is_aerial_flight;
};

inline SlipBodyState compute_slip_body_dynamics(float phase,
                                                const SpeciesProfile& sp,
                                                GaitMode mode) {
  const uint8_t gm = static_cast<uint8_t>(mode);
  const float ph = wrap01(phase);
  const float D = sp.duty_factor[gm];
  const float t_half = wrap01(2.0f * ph);
  const float d_half = 2.0f * D;
  const float slip_angle = 4.0f * kPi * (ph - 0.5f * D);

  const float comp = sp.heave_comp_mm[gm];
  const float reb = sp.heave_rebound_mm[gm];

  float heave_mm = 0.0f;
  if (d_half < 0.995f) {
    if (t_half < d_half) {
      const float s_st = t_half / d_half;
      heave_mm = -comp * std::pow(std::sin(kPi * s_st), 1.35f);
    } else {
      const float s_fl = (t_half - d_half) / (1.0f - d_half);
      heave_mm = reb * std::pow(std::sin(kPi * s_fl), 1.35f);
    }
  } else {
    heave_mm = -0.5f * (comp - reb) - 0.5f * (comp + reb) * std::cos(slip_angle);
  }

  const float surge_mm = -sp.surge_mm[gm] * std::sin(slip_angle);

  float pitch_deg = sp.pitch_base_deg[gm] - sp.pitch_amp_deg[gm] * std::cos(slip_angle - 0.35f);
  if (mode == GaitMode::Sprint) {
    pitch_deg = clampf(pitch_deg, 4.0f, 7.0f);
  }

  const float roll_deg = sp.pelvic_roll_deg[gm] * std::cos(kTwoPi * (ph - 0.5f * D));
  const float yaw_deg  = sp.pelvic_yaw_deg[gm] * std::cos(kTwoPi * (ph - 0.10f));

  const bool in_l_stance = (ph < D);
  const bool in_r_stance = (wrap01(ph + 0.5f) < D);

  return SlipBodyState{
      D, heave_mm, surge_mm, pitch_deg, roll_deg, yaw_deg,
      (!in_l_stance && !in_r_stance)
  };
}

/**
 * Organic C-infinity periodic predator eyelid blink pulse across the gait cycle:
 *   - Primary crisp blink peaking at ~0.92 near phase = 0.47
 *   - Secondary nictitating-membrane blink peaking at ~0.36 near phase = 0.85
 */
inline float compute_natural_eye_blink_01(float phase) {
  const float ph = wrap01(phase);
  const float d1 = wrap01(ph - 0.47f + 0.5f) - 0.5f;
  const float d2 = wrap01(ph - 0.85f + 0.5f) - 0.5f;
  const float primary = 0.92f * std::exp(-(d1 / 0.045f) * (d1 / 0.045f));
  const float nictitating = 0.36f * std::exp(-(d2 / 0.032f) * (d2 / 0.032f));
  return clampf(primary + nictitating, 0.0f, 1.0f);
}

struct FootToeAngles {
  float foot_pitch_deg;
  float toe_curl_deg;
  float z_comp_mm;
};

inline FootToeAngles compute_v10_foot_and_toe_angles(float u,
                                                     float duty,
                                                     const SpeciesProfile& sp,
                                                     GaitMode mode) {
  const uint8_t gm = static_cast<uint8_t>(mode);
  u = wrap01(u);
  const float D = clampf(duty, 0.32f, 0.75f);
  const float push_peak = sp.pushoff_pitch_deg[gm];
  const float curl_down_peak = sp.swing_toe_curl_deg[gm];

  if (u < D) {
    const float s = u / D;
    const float push_start = (mode == GaitMode::Sprint) ? 0.58f : 0.72f;
    if (s <= push_start) {
      return FootToeAngles{0.0f, 0.0f, 0.0f};
    }
    const float t_push = (s - push_start) / (1.0f - push_start);
    const float tp = (mode == GaitMode::Sprint)
                         ? (0.5f - 0.5f * std::cos(kPi * t_push))
                         : smootherstep_c2(t_push);
    const float foot_pitch = push_peak * tp;
    const float toe_curl = foot_pitch;
    const float th = foot_pitch * kDegToRad;
    const float mtp_drop = (sp.toe_hinge_x + 1.5f) * std::sin(th) +
                           (sp.foot_ankle_z - sp.toe_hinge_z) * (std::cos(th) - 1.0f);
    return FootToeAngles{foot_pitch, toe_curl, (mtp_drop > 0.0f) ? mtp_drop : 0.0f};
  }

  const float w = (u - D) / (1.0f - D);
  const float follow_peak = std::min(44.0f, push_peak + 5.0f);
  const float dorsi_peak = (mode == GaitMode::Walk) ? -10.0f : -12.0f;

  float foot_pitch = 0.0f;
  if (w <= 0.08f) {
    const float t = smootherstep_c2(w / 0.08f);
    foot_pitch = push_peak + (follow_peak - push_peak) * t;
  } else if (w <= 0.42f) {
    const float t = smootherstep_c2((w - 0.08f) / 0.34f);
    foot_pitch = follow_peak * (1.0f - t) + dorsi_peak * t;
  } else if (w <= 0.78f) {
    foot_pitch = dorsi_peak;
  } else {
    const float t = smootherstep_c2((w - 0.78f) / 0.22f);
    foot_pitch = dorsi_peak * (1.0f - t);
  }

  const float curl_follow = std::min(42.0f, push_peak + 4.0f);
  float toe_curl = 0.0f;
  if (w <= 0.08f) {
    const float t = smootherstep_c2(w / 0.08f);
    toe_curl = push_peak + (curl_follow - push_peak) * t;
  } else if (w <= 0.48f) {
    const float t = smootherstep_c2((w - 0.08f) / 0.40f);
    toe_curl = curl_follow * (1.0f - t) + curl_down_peak * t;
  } else if (w <= 0.66f) {
    toe_curl = curl_down_peak;
  } else if (w <= 0.94f) {
    const float t = smootherstep_c2((w - 0.66f) / 0.28f);
    toe_curl = curl_down_peak * (1.0f - t);
  } else {
    toe_curl = 0.0f;
  }

  const float th_f = foot_pitch * kDegToRad;
  const float th_t = (foot_pitch - toe_curl) * kDegToRad;
  const float mtp_z_rel = -sp.toe_hinge_x * std::sin(th_f) -
                          (sp.foot_ankle_z - sp.toe_hinge_z) * std::cos(th_f);
  const float tip_z_rel = mtp_z_rel - sp.toe_reach_mm * std::sin(th_t) -
                          sp.toe_hinge_z * std::cos(th_t);
  const float heel_z_rel = sp.heel_len_mm * std::sin(th_f) - sp.foot_ankle_z * std::cos(th_f);
  const float lowest_rel = std::min(mtp_z_rel - sp.toe_hinge_z, std::min(tip_z_rel, heel_z_rel));
  const float z_comp = std::max(0.0f, (-lowest_rel) - sp.foot_ankle_z);

  return FootToeAngles{foot_pitch, toe_curl, z_comp};
}

inline void foot_sole_xz_world_v10(const Mat3& R_body,
                                   float body_roll_deg,
                                   float body_pitch_deg,
                                   float side,
                                   float hip_ang,
                                   float knee_rel_ang,
                                   const SpeciesProfile& sp,
                                   float& out_x_rel,
                                   float& out_z_rel,
                                   float& out_meta_ang) {
  const float tibia_ang = hip_ang + knee_rel_ang;
  out_meta_ang = smooth_meta_angle(tibia_ang);

  float dx_f, dz_f, dx_t, dz_t, dx_m, dz_m;
  rot2_xz(hip_ang, sp.femur_x, sp.femur_z, dx_f, dz_f);
  rot2_xz(tibia_ang, sp.tibia_x, sp.tibia_z, dx_t, dz_t);
  rot2_xz(out_meta_ang, sp.meta_x, sp.meta_z, dx_m, dz_m);

  float ax, ay, az;
  mat3_mul_vec(R_body,
               sp.hip_shaft_x + dx_f + dx_t + dx_m,
               side * sp.foot_center_y,
               sp.hip_shaft_z + dz_f + dz_t + dz_m,
               ax, ay, az);

  const Mat3 R_ft = rot_xy_matrix(-body_roll_deg, -body_pitch_deg);
  const Mat3 R_sole = mat3_mul(R_body, R_ft);
  float sx, sy, sz;
  mat3_mul_vec(R_sole, 0.0f, 0.0f, -sp.foot_ankle_z, sx, sy, sz);

  out_x_rel = ax + sx;
  out_z_rel = az + sz;
}

struct LegIkResult {
  float hip_deg;
  float knee_rel_deg;
  float meta_deg;
  float foot_pitch_deg;
  float toe_curl_deg;
  bool  is_stance;
};

inline LegIkResult solve_2dof_leg_ik_v10(const Mat3& R_body,
                                         float body_roll_deg,
                                         float body_pitch_deg,
                                         float side,
                                         float target_x,
                                         float target_z_rel,
                                         const SpeciesProfile& sp,
                                         float hip_init,
                                         float knee_init) {
  float h = clampf(hip_init, -40.0f, 42.0f);
  float k = clampf(knee_init, -38.0f, 43.2f);
  constexpr float eps = 0.04f;
  float lam = 1e-3f;

  for (int iter = 0; iter < 18; ++iter) {
    float fx, fz, m_tmp;
    foot_sole_xz_world_v10(R_body, body_roll_deg, body_pitch_deg, side, h, k, sp, fx, fz, m_tmp);
    const float ex = target_x - fx;
    const float ez = target_z_rel - fz;
    const float err2 = ex * ex + ez * ez;
    if (err2 < 1e-6f) {
      break;
    }

    float fx_h, fz_h, fx_k, fz_k;
    foot_sole_xz_world_v10(R_body, body_roll_deg, body_pitch_deg, side, h + eps, k, sp, fx_h, fz_h, m_tmp);
    foot_sole_xz_world_v10(R_body, body_roll_deg, body_pitch_deg, side, h, k + eps, sp, fx_k, fz_k, m_tmp);

    const float j00 = (fx_h - fx) / eps;
    const float j10 = (fz_h - fz) / eps;
    const float j01 = (fx_k - fx) / eps;
    const float j11 = (fz_k - fz) / eps;

    const float a00 = j00 * j00 + j10 * j10 + lam;
    const float a01 = j00 * j01 + j10 * j11;
    const float a11 = j01 * j01 + j11 * j11 + lam;
    const float b0  = j00 * ex + j10 * ez;
    const float b1  = j01 * ex + j11 * ez;
    const float det = a00 * a11 - a01 * a01;
    if (std::fabs(det) < 1e-10f) {
      break;
    }

    float dh = (a11 * b0 - a01 * b1) / det;
    float dk = (-a01 * b0 + a00 * b1) / det;
    const float step_norm = std::hypot(dh, dk);
    if (step_norm > 8.0f) {
      dh *= 8.0f / step_norm;
      dk *= 8.0f / step_norm;
    }

    const float h_new = clampf(h + dh, -40.0f, 42.0f);
    const float k_new = clampf(k + dk, -38.0f, 43.2f);
    float fx_n, fz_n;
    foot_sole_xz_world_v10(R_body, body_roll_deg, body_pitch_deg, side, h_new, k_new, sp, fx_n, fz_n, m_tmp);
    const float err2_n = (target_x - fx_n) * (target_x - fx_n) + (target_z_rel - fz_n) * (target_z_rel - fz_n);
    if (err2_n < err2) {
      h = h_new;
      k = k_new;
      lam = std::max(1e-5f, lam * 0.5f);
    } else {
      lam = std::min(10.0f, lam * 4.0f);
    }
  }

  return LegIkResult{h, k, smooth_meta_angle(h + k), 0.0f, 0.0f, true};
}

inline LegIkResult compute_v10_leg_angles(float u,
                                          const Mat3& R_body,
                                          float body_roll_deg,
                                          float body_pitch_deg,
                                          float side,
                                          float body_heave_mm,
                                          float stride_scale,
                                          float hip_z_offset_mm,
                                          const SpeciesProfile& sp,
                                          GaitMode mode) {
  const uint8_t gm = static_cast<uint8_t>(mode);
  u = wrap01(u);
  const float D = clampf(sp.duty_factor[gm], 0.32f, 0.75f);
  const float hip_z_eff = sp.hip_z_mm[gm] + hip_z_offset_mm;
  const float z_ground_rel = -hip_z_eff - body_heave_mm;

  const FootToeAngles ft = compute_v10_foot_and_toe_angles(u, D, sp, mode);
  const FootToeAngles ft_toeoff = compute_v10_foot_and_toe_angles(D - 1e-4f, D, sp, mode);

  const float x_start = sp.stride_x_start_mm[gm] * stride_scale;
  const float x_end   = sp.stride_x_end_mm[gm] * stride_scale;
  const float lift_pk = sp.swing_lift_mm[gm] * clampf(stride_scale, 0.25f, 1.15f);

  LegIkResult res{};
  if (u < D) {
    const float s = u / D;
    const float s_blend = 0.90f * s + 0.10f * smootherstep_c2(s);
    const float x_target = x_start + (x_end - x_start) * s_blend;
    const float z_target_rel = z_ground_rel + ft.z_comp_mm;
    res = solve_2dof_leg_ik_v10(R_body, body_roll_deg, body_pitch_deg, side,
                                x_target, z_target_rel, sp,
                                -18.0f + 44.0f * s_blend,
                                10.0f - 16.0f * std::pow(s_blend, 1.5f));
    res.is_stance = true;
  } else {
    const float w = (u - D) / (1.0f - D);
    const float w_x = 0.5f - 0.5f * std::cos(kPi * w);
    const float x_target = x_end + (x_start - x_end) * w_x -
                           0.05f * std::fabs(x_start - x_end) * std::pow(std::sin(kPi * w), 1.5f);
    const float toeoff_fade = 1.0f - smootherstep_c2(std::min(1.0f, w / 0.45f));
    const float lift_env = std::pow(std::sin(kPi * w), 1.35f) * (1.05f - 0.25f * w);
    const float base_lift = ft_toeoff.z_comp_mm * toeoff_fade + lift_pk * lift_env;
    const float min_safe_lift = ft.z_comp_mm + 2.5f * std::pow(std::sin(kPi * w), 1.15f);
    const float ankle_lift_mm = smooth_max(base_lift, min_safe_lift, 3.0f);
    const float z_swing_floor = -hip_z_eff - std::min(0.0f, body_heave_mm);
    res = solve_2dof_leg_ik_v10(R_body, body_roll_deg, body_pitch_deg, side,
                                x_target, z_swing_floor + ankle_lift_mm, sp,
                                22.0f - 44.0f * w_x,
                                10.0f + 24.0f * std::sin(kPi * w));
    res.is_stance = false;
  }

  res.foot_pitch_deg = ft.foot_pitch_deg;
  res.toe_curl_deg   = ft.toe_curl_deg;
  return res;
}

struct SegYawPitch {
  float yaw_deg;
  float pitch_deg;
};

/**
 * Traveling-wave tail: sin(2*pi*phase + 0.12 - k_wave * i) with species stiffness envelope.
 */
template <std::size_t MaxSegs>
inline uint8_t compute_tail_traveling_wave(float gait_phase,
                                           const SpeciesProfile& sp,
                                           GaitMode mode,
                                           float yaw_bias_deg,
                                           float pitch_bias_deg,
                                           std::array<SegYawPitch, MaxSegs>& out) {
  const uint8_t n = std::min<uint8_t>(sp.tail_segments, static_cast<uint8_t>(MaxSegs));
  const uint8_t gm = static_cast<uint8_t>(mode);
  const float ph = wrap01(gait_phase);
  const float th = kTwoPi * ph;

  float raw_env[MaxSegs]{};
  float env_sum = 0.0f;
  for (uint8_t i = 0; i < n; ++i) {
    const float f = (n > 1U) ? (static_cast<float>(i) / static_cast<float>(n - 1U)) : 0.0f;
    float env = 1.0f;
    if (sp.tail_profile == TailProfile::DromaeosauridRudder) {
      if (i <= 4U) {
        env = 0.28f + 0.06f * static_cast<float>(i);
      } else {
        const float denom = (n > 5U) ? static_cast<float>(n - 5U) : 1.0f;
        env = 0.95f + 0.85f * (static_cast<float>(i - 4U) / denom);
      }
    } else if (sp.tail_profile == TailProfile::CaudofemoralisHeavy) {
      env = 0.55f + 0.75f * std::pow(f, 1.15f);
    } else {
      env = 0.45f + 0.90f * std::pow(f, 1.10f);
    }
    raw_env[i] = env;
    env_sum += env;
  }

  const float yaw_amp = std::max(sp.tail_yaw_amp_deg[gm], 8.0f);
  const float pitch_amp = std::max(sp.tail_pitch_amp_deg[gm], 2.5f);

  for (uint8_t i = 0; i < n; ++i) {
    const float w_i = raw_env[i] / env_sum;
    const float yaw_i = -yaw_amp * w_i * std::sin(th + 0.12f - sp.tail_k_wave_rad * static_cast<float>(i))
                        + yaw_bias_deg * w_i;
    const float pitch_i = pitch_amp * w_i * std::sin(2.0f * th - 1.5f * sp.tail_k_wave_rad * static_cast<float>(i))
                          + pitch_bias_deg * w_i;
    out[i].yaw_deg   = clampf(yaw_i, -22.0f, 22.0f);
    out[i].pitch_deg = clampf(pitch_i, -16.0f, 16.0f);
  }
  return n;
}

/**
 * Vestibulo-Ocular Reflex (VOR) head/neck stabilization:
 * Counter-rotates cervical chain by -head_lock_pitch * body_pitch and -head_lock_yaw * body_yaw
 * (0.82 T-Rex, 0.85 Allosaurus, 0.88 Utahraptor) so the skull glides level during locomotion.
 */
template <std::size_t MaxSegs>
inline uint8_t compute_neck_vor_angles(float gait_phase,
                                       float body_pitch_deg,
                                       float body_yaw_deg,
                                       float user_yaw_bias_deg,
                                       float user_pitch_bias_deg,
                                       const SpeciesProfile& sp,
                                       std::array<SegYawPitch, MaxSegs>& out) {
  const uint8_t n = std::min<uint8_t>(sp.neck_segments, static_cast<uint8_t>(MaxSegs));
  float raw_w[MaxSegs]{};
  float w_sum = 0.0f;
  for (uint8_t i = 0; i < n; ++i) {
    const float f = (n > 1U) ? (static_cast<float>(i) / static_cast<float>(n - 1U)) : 0.0f;
    raw_w[i] = 0.65f + 0.70f * f;
    w_sum += raw_w[i];
  }

  const float eff_pitch = user_pitch_bias_deg - sp.head_lock_pitch * body_pitch_deg;
  const float eff_yaw   = user_yaw_bias_deg   - sp.head_lock_yaw   * body_yaw_deg;

  const float th = kTwoPi * wrap01(gait_phase);
  float raw_p[MaxSegs]{};
  float raw_y[MaxSegs]{};
  float mean_p = 0.0f;
  float mean_y = 0.0f;
  for (uint8_t i = 0; i < n; ++i) {
    raw_p[i] = 0.45f * std::sin(2.0f * th - 0.35f * static_cast<float>(i));
    raw_y[i] = 0.55f * std::sin(th - 0.30f * static_cast<float>(i));
    mean_p += raw_p[i];
    mean_y += raw_y[i];
  }
  mean_p /= static_cast<float>(n);
  mean_y /= static_cast<float>(n);

  for (uint8_t i = 0; i < n; ++i) {
    const float wi = raw_w[i] / w_sum;
    out[i].yaw_deg   = clampf(eff_yaw   * wi + (raw_y[i] - mean_y), -24.0f, 24.0f);
    out[i].pitch_deg = clampf(eff_pitch * wi + (raw_p[i] - mean_p), -16.0f, 16.0f);
  }
  return n;
}

// ============================================================================
// 5. CUBEMARS AK60-6 MIT-MODE CAN PACK / UNPACK & SAFETY DRIVER
// ============================================================================
struct MitCommand {
  float p_des;  // rad    [-12.5, +12.5]
  float v_des;  // rad/s  [-45.0, +45.0]
  float kp;     // N*m/rd [  0.0, 500.0]
  float kd;     // N*m*s  [  0.0,   5.0]
  float t_ff;   // N*m    [-15.0, +15.0] (clamped to +/-9.0 N*m in safety pack)
};

struct MitFeedback {
  uint8_t motor_id;
  float   pos_rad;
  float   vel_rad_s;
  float   torque_nm;
};

inline uint16_t float_to_uint(float x, float x_min, float x_max, uint8_t bits) {
  const float span = x_max - x_min;
  const float clamped = clampf(x, x_min, x_max);
  const uint32_t max_int = (1UL << bits) - 1UL;
  const float scaled = ((clamped - x_min) * static_cast<float>(max_int)) / span;
  const long rounded = std::lround(scaled);
  return static_cast<uint16_t>(clampf(static_cast<float>(rounded), 0.0f, static_cast<float>(max_int)));
}

inline float uint_to_float(uint16_t x_int, float x_min, float x_max, uint8_t bits) {
  const float span = x_max - x_min;
  const uint32_t max_int = (1UL << bits) - 1UL;
  return (static_cast<float>(x_int) * span) / static_cast<float>(max_int) + x_min;
}

/**
 * Pack CubeMars AK60-6 MIT-Mode 8-byte CAN command frame.
 * Enforces strict +/-9.0 N*m torque clamp and instant zero-torque override on estop_active.
 */
inline void pack_mit_can_frame(const MitCommand& raw_cmd,
                               bool estop_active,
                               std::array<uint8_t, 8>& out_buf) {
  MitCommand cmd = raw_cmd;
  if (estop_active) {
    cmd.p_des = 0.0f;
    cmd.v_des = 0.0f;
    cmd.kp    = 0.0f;
    cmd.kd    = 0.0f;
    cmd.t_ff  = 0.0f;
  } else {
    cmd.t_ff = clampf(cmd.t_ff, -kAk60MaxTorqueNm, kAk60MaxTorqueNm);
  }

  const uint16_t p_int  = float_to_uint(cmd.p_des, kMitPMin,  kMitPMax,  16U);
  const uint16_t v_int  = float_to_uint(cmd.v_des, kMitVMin,  kMitVMax,  12U);
  const uint16_t kp_int = float_to_uint(cmd.kp,    kMitKpMin, kMitKpMax, 12U);
  const uint16_t kd_int = float_to_uint(cmd.kd,    kMitKdMin, kMitKdMax, 12U);
  const uint16_t t_int  = float_to_uint(cmd.t_ff,  kMitTMin,  kMitTMax,  12U);

  out_buf[0] = static_cast<uint8_t>(p_int >> 8U);
  out_buf[1] = static_cast<uint8_t>(p_int & 0xFFU);
  out_buf[2] = static_cast<uint8_t>(v_int >> 4U);
  out_buf[3] = static_cast<uint8_t>(((v_int & 0x0FU) << 4U) | (kp_int >> 8U));
  out_buf[4] = static_cast<uint8_t>(kp_int & 0xFFU);
  out_buf[5] = static_cast<uint8_t>(kd_int >> 4U);
  out_buf[6] = static_cast<uint8_t>(((kd_int & 0x0FU) << 4U) | (t_int >> 8U));
  out_buf[7] = static_cast<uint8_t>(t_int & 0xFFU);
}

/**
 * Unpack CubeMars AK60-6 MIT-Mode 8-byte CAN command frame (for verification & telemetry).
 */
inline MitCommand unpack_mit_can_frame(const std::array<uint8_t, 8>& buf) {
  const uint16_t p_int  = static_cast<uint16_t>((static_cast<uint16_t>(buf[0]) << 8U) | buf[1]);
  const uint16_t v_int  = static_cast<uint16_t>((static_cast<uint16_t>(buf[2]) << 4U) | (buf[3] >> 4U));
  const uint16_t kp_int = static_cast<uint16_t>((static_cast<uint16_t>(buf[3] & 0x0FU) << 8U) | buf[4]);
  const uint16_t kd_int = static_cast<uint16_t>((static_cast<uint16_t>(buf[5]) << 4U) | (buf[6] >> 4U));
  const uint16_t t_int  = static_cast<uint16_t>((static_cast<uint16_t>(buf[6] & 0x0FU) << 8U) | buf[7]);

  return MitCommand{
      uint_to_float(p_int,  kMitPMin,  kMitPMax,  16U),
      uint_to_float(v_int,  kMitVMin,  kMitVMax,  12U),
      uint_to_float(kp_int, kMitKpMin, kMitKpMax, 12U),
      uint_to_float(kd_int, kMitKdMin, kMitKdMax, 12U),
      uint_to_float(t_int,  kMitTMin,  kMitTMax,  12U)
  };
}

/**
 * Unpack 6-byte CubeMars AK60-6 MIT-mode reply frame (motor ID, pos 16b, vel 12b, torque 12b).
 */
inline MitFeedback unpack_mit_reply_frame(const uint8_t buf[6]) {
  const uint8_t  id    = buf[0];
  const uint16_t p_int = static_cast<uint16_t>((static_cast<uint16_t>(buf[1]) << 8U) | buf[2]);
  const uint16_t v_int = static_cast<uint16_t>((static_cast<uint16_t>(buf[3]) << 4U) | (buf[4] >> 4U));
  const uint16_t t_int = static_cast<uint16_t>((static_cast<uint16_t>(buf[4] & 0x0FU) << 8U) | buf[5]);
  return MitFeedback{
      id,
      uint_to_float(p_int, kMitPMin, kMitPMax, 16U),
      uint_to_float(v_int, kMitVMin, kMitVMax, 12U),
      uint_to_float(t_int, kMitTMin, kMitTMax, 12U)
  };
}

/**
 * Build CubeMars AK60-6 special control frame: 0xFC (enable), 0xFD (disable), 0xFE (zero).
 */
inline std::array<uint8_t, 8> make_mit_control_frame(uint8_t cmd_byte) {
  return std::array<uint8_t, 8>{0xFFU, 0xFFU, 0xFFU, 0xFFU, 0xFFU, 0xFFU, 0xFFU, cmd_byte};
}

// ============================================================================
// 6. FEETECH STS3250 / STS3215 1 Mbps HALF-DUPLEX TTL SYNC-WRITE BUILDER
// ============================================================================
struct StsServoTarget {
  uint8_t  id;
  uint16_t position_steps;  // 0..4095 (2048 = 0 deg)
  uint16_t time_ms;         // 0 = max speed
  uint16_t speed_steps_s;   // steps/sec (0..4095)
};

inline uint16_t deg_to_sts_steps(float angle_deg) {
  const float steps = static_cast<float>(kStsCenterSteps) + angle_deg * kStsStepsPerDeg;
  return static_cast<uint16_t>(std::lround(clampf(steps, 0.0f, 4095.0f)));
}

inline uint8_t compute_sts_checksum(const uint8_t* pkt_from_id, std::size_t len_from_id) {
  uint32_t sum = 0U;
  for (std::size_t i = 0; i < len_from_id; ++i) {
    sum += pkt_from_id[i];
  }
  return static_cast<uint8_t>((~sum) & 0xFFU);
}

/**
 * Build a Feetech STS3250/STS3215 SYNC_WRITE (0x83) packet for up to N servos.
 * Frame layout:
 *   [0xFF, 0xFF, 0xFE, LEN, 0x83, 0x2A, 0x06,
 *    (ID, POS_L, POS_H, TIME_L, TIME_H, SPD_L, SPD_H) * N,
 *    CHECKSUM]
 * Returns total packet byte length, or 0 on buffer overflow / empty input.
 */
inline std::size_t build_sts_sync_write_packet(const StsServoTarget* targets,
                                               std::size_t count,
                                               uint8_t* out_buf,
                                               std::size_t out_cap) {
  if (targets == nullptr || count == 0U) {
    return 0U;
  }
  const std::size_t payload_per_servo = 1U + kStsSyncDataLen;  // 7 bytes
  const std::size_t total_len = 7U + count * payload_per_servo + 1U;
  if (total_len > out_cap || (4U + count * payload_per_servo) > 254U) {
    return 0U;
  }

  out_buf[0] = kStsHeader0;
  out_buf[1] = kStsHeader1;
  out_buf[2] = kStsBroadcastId;
  out_buf[3] = static_cast<uint8_t>(4U + count * payload_per_servo);  // Length field
  out_buf[4] = kStsInstSyncWrite;
  out_buf[5] = kStsRegGoalPosL;
  out_buf[6] = kStsSyncDataLen;

  std::size_t idx = 7U;
  for (std::size_t i = 0; i < count; ++i) {
    const StsServoTarget& t = targets[i];
    out_buf[idx++] = t.id;
    out_buf[idx++] = static_cast<uint8_t>(t.position_steps & 0xFFU);
    out_buf[idx++] = static_cast<uint8_t>((t.position_steps >> 8U) & 0xFFU);
    out_buf[idx++] = static_cast<uint8_t>(t.time_ms & 0xFFU);
    out_buf[idx++] = static_cast<uint8_t>((t.time_ms >> 8U) & 0xFFU);
    out_buf[idx++] = static_cast<uint8_t>(t.speed_steps_s & 0xFFU);
    out_buf[idx++] = static_cast<uint8_t>((t.speed_steps_s >> 8U) & 0xFFU);
  }

  // Checksum covers bytes [2 .. idx-1] (ID through last parameter byte)
  out_buf[idx] = compute_sts_checksum(&out_buf[2], idx - 2U);
  return idx + 1U;
}

/**
 * Build a Feetech STS3250/STS3215 broadcast WRITE_DATA (0x03) torque-disable packet:
 *   [0xFF, 0xFF, 0xFE, 0x04, 0x03, 0x28, 0x00, checksum]
 * Immediately de-energizes all servos on the bus (ID 0xFE, reg 0x28 Torque Enable = 0x00).
 */
inline std::size_t sts_build_broadcast_torque_disable(uint8_t out_pkt[8]) {
  out_pkt[0] = kStsHeader0;       // 0xFF
  out_pkt[1] = kStsHeader1;       // 0xFF
  out_pkt[2] = kStsBroadcastId;   // 0xFE (broadcast)
  out_pkt[3] = 0x04U;             // Length = inst(1) + addr(1) + data(1) + checksum(1)
  out_pkt[4] = kStsInstWriteData; // 0x03 (WRITE_DATA)
  out_pkt[5] = kStsRegTorqueEn;   // 0x28 (Torque Enable)
  out_pkt[6] = 0x00U;             // 0x00 (Disable torque)
  out_pkt[7] = compute_sts_checksum(&out_pkt[2], 5U);
  return 8U;
}

inline bool verify_sts_packet_checksum(const uint8_t* pkt, std::size_t pkt_len) {
  if (pkt == nullptr || pkt_len < 6U) {
    return false;
  }
  if (pkt[0] != kStsHeader0 || pkt[1] != kStsHeader1) {
    return false;
  }
  const uint8_t expected = compute_sts_checksum(&pkt[2], pkt_len - 3U);
  return pkt[pkt_len - 1U] == expected;
}

// ============================================================================
// 7. BNO085 IMU ACTIVE BALANCE, RC MIXER, PWM MAPPERS & SAFETY SUPERVISOR
// ============================================================================
struct ImuState {
  float roll_deg;
  float pitch_deg;
  float yaw_deg;
  float roll_rate_dps;
  float pitch_rate_dps;
  bool  valid;
};

struct ImuBalanceTrim {
  float hip_pitch_trim_deg;
  float hip_roll_diff_deg;
  float tail_pitch_trim_deg;
  float tail_yaw_trim_deg;
};

inline ImuBalanceTrim compute_imu_balance_trim(const ImuState& imu,
                                               float target_pitch_deg,
                                               float target_roll_deg,
                                               GaitMode mode) {
  if (!imu.valid) {
    return ImuBalanceTrim{0.0f, 0.0f, 0.0f, 0.0f};
  }
  const bool fast = (mode != GaitMode::Walk);
  const float kp_p = fast ? 0.52f : 0.35f;
  const float kd_p = fast ? 0.075f : 0.045f;
  const float kp_r = fast ? 0.48f : 0.32f;
  const float kd_r = fast ? 0.068f : 0.040f;

  auto deadband = [](float e) -> float {
    constexpr float db = 0.4f;
    if (std::fabs(e) <= db) return 0.0f;
    return e - std::copysign(db, e);
  };

  const float p_err = deadband(target_pitch_deg - imu.pitch_deg);
  const float r_err = deadband(target_roll_deg  - imu.roll_deg);

  const float hip_p = clampf(kp_p * p_err - kd_p * imu.pitch_rate_dps, -6.5f, 6.5f);
  const float hip_r = clampf(kp_r * r_err - kd_r * imu.roll_rate_dps,  -5.5f, 5.5f);

  return ImuBalanceTrim{
      hip_p,
      hip_r,
      clampf(0.60f * hip_p, -10.0f, 10.0f),
      clampf(-0.55f * hip_r, -10.0f, 10.0f)
  };
}

struct RcInputRaw {
  uint16_t ch1_throttle_us;  // 1000..2000 us
  uint16_t ch2_steer_us;     // 1000..2000 us
  uint16_t ch3_pitch_us;     // 1000..2000 us
  uint16_t ch4_jaw_us;       // 1000..2000 us
  uint16_t ch5_gait_us;      // <1300 Walk, 1300..1700 Run, >1700 Sprint
  uint16_t ch6_arm_us;       // >1700 ARMED, else DISARMED (E-stop)
  uint32_t last_rx_ms;
};

struct RcCommand {
  bool     armed;
  GaitMode gait_mode;
  float    throttle;         // [-1, +1]
  float    steer;            // [-1, +1]
  float    pitch_crouch;     // [-1, +1]
  float    jaw_roar_01;      // [ 0, +1]
  float    cadence_hz;
  float    stride_scale_l;
  float    stride_scale_r;
};

inline float rc_us_to_norm(uint16_t us) {
  const float v = (static_cast<float>(us) - 1500.0f) / 500.0f;
  const float c = clampf(v, -1.0f, 1.0f);
  constexpr float db = 0.06f;
  if (std::fabs(c) < db) return 0.0f;
  return std::copysign((std::fabs(c) - db) / (1.0f - db), c);
}

inline RcCommand decode_spektrum_rc(const RcInputRaw& raw, const SpeciesProfile& sp) {
  RcCommand cmd{};
  cmd.armed = (raw.ch6_arm_us > 1700U);

  if (raw.ch5_gait_us > 1700U) {
    cmd.gait_mode = GaitMode::Sprint;
  } else if (raw.ch5_gait_us > 1300U) {
    cmd.gait_mode = GaitMode::Run;
  } else {
    cmd.gait_mode = GaitMode::Walk;
  }

  cmd.throttle     = rc_us_to_norm(raw.ch1_throttle_us);
  cmd.steer        = rc_us_to_norm(raw.ch2_steer_us);
  cmd.pitch_crouch = rc_us_to_norm(raw.ch3_pitch_us);
  cmd.jaw_roar_01  = clampf((static_cast<float>(raw.ch4_jaw_us) - 1000.0f) / 1000.0f, 0.0f, 1.0f);

  const float speed = std::fabs(cmd.throttle);
  const uint8_t gm = static_cast<uint8_t>(cmd.gait_mode);
  cmd.cadence_hz = (speed > 0.0f) ? (0.45f + (sp.cadence_max_hz[gm] - 0.45f) * speed) : 0.0f;

  const float base_stride = (speed > 0.0f) ? (0.45f + 0.55f * speed) : 0.0f;
  const float steer_gain  = (cmd.gait_mode == GaitMode::Walk) ? 0.35f : 0.25f;
  cmd.stride_scale_l = clampf(base_stride * (1.0f + steer_gain * cmd.steer), 0.0f, 1.15f);
  cmd.stride_scale_r = clampf(base_stride * (1.0f - steer_gain * cmd.steer), 0.0f, 1.15f);
  return cmd;
}

inline EstopReason evaluate_safety_estop(const RcInputRaw& rc,
                                         uint32_t now_ms,
                                         const ImuState& imu) {
  if (now_ms - rc.last_rx_ms > kRcTimeoutMs) {
    return EstopReason::RcSignalLost;
  }
  if (rc.ch6_arm_us <= 1700U) {
    return EstopReason::RcDisarmed;
  }
  if (!imu.valid) {
    return EstopReason::ImuFault;
  }
  if (std::fabs(imu.roll_deg) > kImuMaxTiltDeg ||
      std::fabs(imu.pitch_deg) > kImuMaxTiltDeg) {
    return EstopReason::ImuTiltLimit;
  }
  return EstopReason::None;
}

/**
 * Map jaw angle [0..max_jaw_deg] to Actuonix PQ12-R linear actuator PWM [1000..2000 us].
 * Species max_jaw_deg: 38.0 deg (T-Rex), 48.0 deg (Allosaurus), 42.0 deg (Utahraptor).
 */
inline uint16_t jaw_deg_to_pq12_us(float jaw_deg, float max_jaw_deg = 38.0f) {
  const float denom = (max_jaw_deg > 1.0f) ? max_jaw_deg : 38.0f;
  const float frac = clampf(jaw_deg / denom, 0.0f, 1.0f);
  return static_cast<uint16_t>(std::lround(1000.0f + frac * 1000.0f));
}

/**
 * Map eyelid closure [0..1] (organic blink OR manual RC override) to KST X08H Plus PWM [1000..2000 us].
 */
inline uint16_t eyelid_01_to_kst_us(float blink_01) {
  const float frac = clampf(blink_01, 0.0f, 1.0f);
  return static_cast<uint16_t>(std::lround(1000.0f + frac * 1000.0f));
}

}  // namespace apex_fw

// ============================================================================
// 8. TEENSY 4.1 HARDWARE LAYER (EXCLUDED DURING DESKTOP HOST UNIT TESTS)
// ============================================================================
#ifndef APEX_HOST_TEST

namespace {

// Teensy 4.1 Pin Assignments
constexpr uint8_t kPinStsDirCtrl   = 12U;  // Half-duplex TTL TX/RX direction pin (Serial3)
constexpr uint8_t kPinPwmJawPq12   = 2U;   // Actuonix PQ12-R linear jaw PWM
constexpr uint8_t kPinPwmEyeKst    = 3U;   // KST X08H Plus eyelid PWM
constexpr uint8_t kPinEstopLed     = 13U;  // Onboard LED: solid=ARMED, fast blink=E-STOP

// Spektrum AR620 6-channel PWM input pins (hardware interrupt capture)
constexpr uint8_t kRcPins[6] = {4U, 5U, 6U, 7U, 8U, 9U};

FlexCAN_T4<CAN1, RX_SIZE_256, TX_SIZE_16> g_can1;
Adafruit_BNO08x g_bno085(-1);
sh2_SensorValue_t g_bno_val;
Servo g_jaw_servo;
Servo g_eye_servo;

volatile uint32_t g_rc_rise_us[6]  = {0};
volatile uint16_t g_rc_pulse_us[6] = {1500U, 1500U, 1500U, 1000U, 1000U, 1000U};
volatile uint32_t g_rc_last_ms     = 0U;

apex_fw::SpeciesProfile g_species = apex_fw::get_species_profile(
    static_cast<apex_fw::SpeciesId>(APEX_ACTIVE_SPECIES));
apex_fw::ImuState       g_imu{0.0f, 0.0f, 0.0f, 0.0f, 0.0f, false};
apex_fw::MitFeedback    g_hip_fb_l{};
apex_fw::MitFeedback    g_hip_fb_r{};

float    g_gait_phase      = 0.0f;
bool     g_motors_enabled  = false;
uint32_t g_last_loop_us    = 0U;
uint32_t g_loop_count      = 0U;
uint32_t g_overrun_count   = 0U;

template <uint8_t Ch>
void rc_isr() {
  const uint32_t now = micros();
  if (digitalReadFast(kRcPins[Ch]) == HIGH) {
    g_rc_rise_us[Ch] = now;
  } else {
    const uint32_t width = now - g_rc_rise_us[Ch];
    if (width >= 850U && width <= 2150U) {
      g_rc_pulse_us[Ch] = static_cast<uint16_t>(width);
      g_rc_last_ms = millis();
    }
  }
}

void can_send_frame(uint32_t id, const std::array<uint8_t, 8>& data) {
  CAN_message_t msg{};
  msg.id  = id;
  msg.len = 8U;
  std::memcpy(msg.buf, data.data(), 8U);
  g_can1.write(msg);
}

void ak60_send_control(uint8_t cmd_byte) {
  const auto frame = apex_fw::make_mit_control_frame(cmd_byte);
  can_send_frame(apex_fw::kCanIdHipLeft, frame);
  can_send_frame(apex_fw::kCanIdHipRight, frame);
}

void poll_can_feedback() {
  CAN_message_t rx{};
  while (g_can1.read(rx)) {
    if (rx.len >= 6U) {
      const auto fb = apex_fw::unpack_mit_reply_frame(rx.buf);
      if (fb.motor_id == apex_fw::kCanIdHipLeft) {
        g_hip_fb_l = fb;
      } else if (fb.motor_id == apex_fw::kCanIdHipRight) {
        g_hip_fb_r = fb;
      }
    }
  }
}

void poll_bno085_imu() {
  while (g_bno085.getSensorEvent(&g_bno_val)) {
    if (g_bno_val.sensorId == SH2_ARVR_STABILIZED_RV) {
      const float qr = g_bno_val.un.arvrStabilizedRV.real;
      const float qi = g_bno_val.un.arvrStabilizedRV.i;
      const float qj = g_bno_val.un.arvrStabilizedRV.j;
      const float qk = g_bno_val.un.arvrStabilizedRV.k;

      const float sinr_cosp = 2.0f * (qr * qi + qj * qk);
      const float cosr_cosp = 1.0f - 2.0f * (qi * qi + qj * qj);
      g_imu.roll_deg = std::atan2(sinr_cosp, cosr_cosp) * apex_fw::kRadToDeg;

      const float sinp = apex_fw::clampf(2.0f * (qr * qj - qk * qi), -1.0f, 1.0f);
      g_imu.pitch_deg = std::asin(sinp) * apex_fw::kRadToDeg;

      const float siny_cosp = 2.0f * (qr * qk + qi * qj);
      const float cosy_cosp = 1.0f - 2.0f * (qj * qj + qk * qk);
      g_imu.yaw_deg = std::atan2(siny_cosp, cosy_cosp) * apex_fw::kRadToDeg;
      g_imu.valid = true;
    } else if (g_bno_val.sensorId == SH2_GYROSCOPE_CALIBRATED) {
      g_imu.roll_rate_dps  = g_bno_val.un.gyroscope.x * apex_fw::kRadToDeg;
      g_imu.pitch_rate_dps = g_bno_val.un.gyroscope.y * apex_fw::kRadToDeg;
    }
  }
}

void sts_bus_sync_write(const apex_fw::StsServoTarget* targets, std::size_t count) {
  uint8_t tx_buf[128]{};
  const std::size_t len = apex_fw::build_sts_sync_write_packet(targets, count, tx_buf, sizeof(tx_buf));
  if (len == 0U) {
    return;
  }
  digitalWriteFast(kPinStsDirCtrl, HIGH);
  Serial3.write(tx_buf, len);
  Serial3.flush();
  digitalWriteFast(kPinStsDirCtrl, LOW);
}

void sts_bus_broadcast_torque_disable() {
  uint8_t tx_buf[8]{};
  const std::size_t len = apex_fw::sts_build_broadcast_torque_disable(tx_buf);
  digitalWriteFast(kPinStsDirCtrl, HIGH);
  Serial3.write(tx_buf, len);
  Serial3.flush();
  digitalWriteFast(kPinStsDirCtrl, LOW);
}

}  // namespace

void setup() {
  Serial.begin(115200);
  pinMode(kPinEstopLed, OUTPUT);
  digitalWriteFast(kPinEstopLed, LOW);

  // 1. Feetech STS3250/STS3215 1 Mbps half-duplex TTL on Serial3
  pinMode(kPinStsDirCtrl, OUTPUT);
  digitalWriteFast(kPinStsDirCtrl, LOW);
  Serial3.begin(apex_fw::kStsBaudRate);
  sts_bus_broadcast_torque_disable();

  // 2. CubeMars AK60-6 MIT-Mode CAN1 at 1 Mbps (T-Rex)
  if (g_species.uses_ak60_hips) {
    g_can1.begin();
    g_can1.setBaudRate(1000000U);
    ak60_send_control(apex_fw::kMitCmdDisable);
  }

  // 3. PWM servos: Actuonix PQ12-R (jaw) & KST X08H Plus (eyelid)
  g_jaw_servo.attach(kPinPwmJawPq12, apex_fw::kPwmMinUs, apex_fw::kPwmMaxUs);
  g_eye_servo.attach(kPinPwmEyeKst,  apex_fw::kPwmMinUs, apex_fw::kPwmMaxUs);
  g_jaw_servo.writeMicroseconds(apex_fw::kPwmMinUs);
  g_eye_servo.writeMicroseconds(apex_fw::kPwmMinUs);

  // 4. BNO085 9-DOF IMU over I2C (400 kHz)
  Wire.begin();
  Wire.setClock(400000U);
  if (g_bno085.begin_I2C(0x4AU, &Wire)) {
    g_bno085.enableReport(SH2_ARVR_STABILIZED_RV, 5000U);     // 200 Hz quaternion
    g_bno085.enableReport(SH2_GYROSCOPE_CALIBRATED, 5000U);   // 200 Hz gyro
  }

  // 5. Spektrum AR620 6-channel RC interrupts
  for (uint8_t i = 0; i < 6U; ++i) {
    pinMode(kRcPins[i], INPUT_PULLDOWN);
  }
  attachInterrupt(digitalPinToInterrupt(kRcPins[0]), rc_isr<0>, CHANGE);
  attachInterrupt(digitalPinToInterrupt(kRcPins[1]), rc_isr<1>, CHANGE);
  attachInterrupt(digitalPinToInterrupt(kRcPins[2]), rc_isr<2>, CHANGE);
  attachInterrupt(digitalPinToInterrupt(kRcPins[3]), rc_isr<3>, CHANGE);
  attachInterrupt(digitalPinToInterrupt(kRcPins[4]), rc_isr<4>, CHANGE);
  attachInterrupt(digitalPinToInterrupt(kRcPins[5]), rc_isr<5>, CHANGE);

  g_last_loop_us = micros();
}

void loop() {
  const uint32_t now_us = micros();
  if (now_us - g_last_loop_us < apex_fw::kLoopPeriodUs) {
    return;
  }
  if (now_us - g_last_loop_us > apex_fw::kLoopPeriodUs + 500U) {
    ++g_overrun_count;
  }
  g_last_loop_us = now_us;
  ++g_loop_count;

  // Poll sensors & feedback
  poll_bno085_imu();
  if (g_species.uses_ak60_hips) {
    poll_can_feedback();
  }

  // Snapshot RC inputs atomically
  apex_fw::RcInputRaw rc_raw{};
  noInterrupts();
  rc_raw.ch1_throttle_us = g_rc_pulse_us[0];
  rc_raw.ch2_steer_us    = g_rc_pulse_us[1];
  rc_raw.ch3_pitch_us    = g_rc_pulse_us[2];
  rc_raw.ch4_jaw_us      = g_rc_pulse_us[3];
  rc_raw.ch5_gait_us     = g_rc_pulse_us[4];
  rc_raw.ch6_arm_us      = g_rc_pulse_us[5];
  rc_raw.last_rx_ms      = g_rc_last_ms;
  interrupts();

  const uint32_t now_ms = millis();
  const apex_fw::EstopReason estop = apex_fw::evaluate_safety_estop(rc_raw, now_ms, g_imu);
  const bool estop_active = (estop != apex_fw::EstopReason::None);

  if (estop_active) {
    digitalWriteFast(kPinEstopLed, ((g_loop_count / 20U) & 1U) ? HIGH : LOW);
    if (g_species.uses_ak60_hips) {
      std::array<uint8_t, 8> zero_frame{};
      apex_fw::pack_mit_can_frame(apex_fw::MitCommand{0.0f, 0.0f, 0.0f, 0.0f, 0.0f}, true, zero_frame);
      can_send_frame(apex_fw::kCanIdHipLeft, zero_frame);
      can_send_frame(apex_fw::kCanIdHipRight, zero_frame);
      if (g_motors_enabled) {
        ak60_send_control(apex_fw::kMitCmdDisable);
        g_motors_enabled = false;
      }
    }
    // Immediately de-energize ALL Feetech STS3250/STS3215 servos via broadcast 0x28 = 0x00
    sts_bus_broadcast_torque_disable();
    return;
  }

  // Armed: enable AK60-6 MIT motors on rising arm transition
  digitalWriteFast(kPinEstopLed, HIGH);
  if (g_species.uses_ak60_hips && !g_motors_enabled) {
    ak60_send_control(apex_fw::kMitCmdEnable);
    g_motors_enabled = true;
  }

  // Decode RC & advance gait phase
  const apex_fw::RcCommand rc = apex_fw::decode_spektrum_rc(rc_raw, g_species);
  const float dir = (rc.throttle >= 0.0f) ? 1.0f : -1.0f;
  g_gait_phase = apex_fw::wrap01(g_gait_phase + dir * rc.cadence_hz * apex_fw::kLoopDtS);

  // 1. SLIP Center-of-Mass Dynamics
  const apex_fw::SlipBodyState slip = apex_fw::compute_slip_body_dynamics(
      g_gait_phase, g_species, rc.gait_mode);

  const float target_pitch_deg = slip.body_pitch_deg + rc.pitch_crouch * 8.0f;
  const float hip_crouch_mm    = rc.pitch_crouch * -14.0f;

  // 2. BNO085 Active Balance PD Trim
  const apex_fw::ImuBalanceTrim imu_trim = apex_fw::compute_imu_balance_trim(
      g_imu, target_pitch_deg, slip.body_roll_deg, rc.gait_mode);

  // 3. Ground-Locked 2-DOF + Metatarsal-Toe IK
  const apex_fw::Mat3 R_body = apex_fw::rot_xy_matrix(slip.body_roll_deg, target_pitch_deg);
  const apex_fw::LegIkResult leg_l = apex_fw::compute_v10_leg_angles(
      g_gait_phase, R_body, slip.body_roll_deg, target_pitch_deg, +1.0f,
      slip.body_heave_mm, rc.stride_scale_l, hip_crouch_mm, g_species, rc.gait_mode);
  const apex_fw::LegIkResult leg_r = apex_fw::compute_v10_leg_angles(
      apex_fw::wrap01(g_gait_phase + 0.5f), R_body, slip.body_roll_deg, target_pitch_deg, -1.0f,
      slip.body_heave_mm, rc.stride_scale_r, hip_crouch_mm, g_species, rc.gait_mode);

  const float hip_l_deg = leg_l.hip_deg + imu_trim.hip_pitch_trim_deg + imu_trim.hip_roll_diff_deg;
  const float hip_r_deg = leg_r.hip_deg + imu_trim.hip_pitch_trim_deg - imu_trim.hip_roll_diff_deg;

  // 4. Traveling-Wave Tail & VOR Stabilized Neck
  std::array<apex_fw::SegYawPitch, 12> tail_segs{};
  const uint8_t tail_n = apex_fw::compute_tail_traveling_wave(
      g_gait_phase, g_species, rc.gait_mode,
      -rc.steer * 16.0f + imu_trim.tail_yaw_trim_deg,
      imu_trim.tail_pitch_trim_deg,
      tail_segs);

  std::array<apex_fw::SegYawPitch, 8> neck_segs{};
  const uint8_t neck_n = apex_fw::compute_neck_vor_angles(
      g_gait_phase,
      g_imu.valid ? g_imu.pitch_deg : target_pitch_deg,
      slip.body_yaw_deg,
      rc.steer * 22.0f,
      0.0f,
      g_species,
      neck_segs);

  // 5. Command Hips (AK60-6 MIT CAN for T-Rex, or STS3250 bus for Allosaurus / Utahraptor)
  apex_fw::StsServoTarget sts_targets[16]{};
  std::size_t sts_count = 0U;

  if (g_species.uses_ak60_hips) {
    const float kp_hip = (rc.gait_mode == apex_fw::GaitMode::Walk) ? 45.0f : 65.0f;
    const float kd_hip = (rc.gait_mode == apex_fw::GaitMode::Walk) ? 1.8f  : 2.4f;

    std::array<uint8_t, 8> frame_l{}, frame_r{};
    apex_fw::pack_mit_can_frame(
        apex_fw::MitCommand{hip_l_deg * apex_fw::kDegToRad, 0.0f, kp_hip, kd_hip, 0.0f},
        false, frame_l);
    apex_fw::pack_mit_can_frame(
        apex_fw::MitCommand{-hip_r_deg * apex_fw::kDegToRad, 0.0f, kp_hip, kd_hip, 0.0f},
        false, frame_r);
    can_send_frame(apex_fw::kCanIdHipLeft, frame_l);
    can_send_frame(apex_fw::kCanIdHipRight, frame_r);
  } else {
    sts_targets[sts_count++] = {1U, apex_fw::deg_to_sts_steps(hip_l_deg),  0U, 2400U};
    sts_targets[sts_count++] = {2U, apex_fw::deg_to_sts_steps(-hip_r_deg), 0U, 2400U};
  }

  // Knees (IDs 3, 4), Tail proximal/distal tendons (IDs 5, 6), Neck yaw/pitch VOR (IDs 7, 8)
  sts_targets[sts_count++] = {3U, apex_fw::deg_to_sts_steps(leg_l.knee_rel_deg),  0U, 2600U};
  sts_targets[sts_count++] = {4U, apex_fw::deg_to_sts_steps(-leg_r.knee_rel_deg), 0U, 2600U};

  float tail_yaw_sum = 0.0f, tail_pitch_sum = 0.0f;
  for (uint8_t i = 0; i < tail_n; ++i) {
    tail_yaw_sum   += tail_segs[i].yaw_deg;
    tail_pitch_sum += tail_segs[i].pitch_deg;
  }
  sts_targets[sts_count++] = {5U, apex_fw::deg_to_sts_steps(tail_yaw_sum),   0U, 2200U};
  sts_targets[sts_count++] = {6U, apex_fw::deg_to_sts_steps(tail_pitch_sum), 0U, 2200U};

  float neck_yaw_sum = 0.0f, neck_pitch_sum = 0.0f;
  for (uint8_t i = 0; i < neck_n; ++i) {
    neck_yaw_sum   += neck_segs[i].yaw_deg;
    neck_pitch_sum += neck_segs[i].pitch_deg;
  }
  sts_targets[sts_count++] = {7U, apex_fw::deg_to_sts_steps(neck_yaw_sum),   0U, 2400U};
  sts_targets[sts_count++] = {8U, apex_fw::deg_to_sts_steps(neck_pitch_sum), 0U, 2400U};

  sts_bus_sync_write(sts_targets, sts_count);

  // 6. PWM Actuators: Actuonix PQ12-R Jaw + KST X08H Plus Eyelid Blink
  const float jaw_auto_deg = (rc.gait_mode == apex_fw::GaitMode::Sprint ? 12.0f :
                             (rc.gait_mode == apex_fw::GaitMode::Run ? 8.0f : 4.0f)) +
                             4.0f * (0.5f - 0.5f * std::cos(2.0f * apex_fw::kTwoPi * g_gait_phase));
  const float jaw_cmd_deg  = std::max(jaw_auto_deg, rc.jaw_roar_01 * g_species.max_jaw_deg);
  g_jaw_servo.writeMicroseconds(apex_fw::jaw_deg_to_pq12_us(jaw_cmd_deg, g_species.max_jaw_deg));

  const float auto_blink   = apex_fw::compute_natural_eye_blink_01(g_gait_phase);
  const float manual_squint = (rc.jaw_roar_01 > 0.85f) ? ((rc.jaw_roar_01 - 0.85f) / 0.15f) : 0.0f;
  const float eyelid_cmd   = std::max(auto_blink, manual_squint);
  g_eye_servo.writeMicroseconds(apex_fw::eyelid_01_to_kst_us(eyelid_cmd));
}

#endif  // APEX_HOST_TEST
