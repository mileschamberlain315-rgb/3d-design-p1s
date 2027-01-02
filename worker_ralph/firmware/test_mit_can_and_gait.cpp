/**
 * @file test_mit_can_and_gait.cpp
 * @brief Standalone C++17 Host Unit Test Suite for Teensy 4.1 Apex Theropod Controller (Wave 10A)
 *
 * Compiles and tests the exact production C++ code inside
 * `teensy41_apex_theropod_controller.ino` with zero code duplication:
 *   1. CubeMars AK60-6 MIT-Mode 8-byte CAN pack/unpack roundtrip, control frames (0xFC/0xFD/0xFE),
 *      6-byte reply unpack, and strict +/-9.0 N*m torque clamp
 *   2. Feetech STS3250/STS3215 1 Mbps SYNC_WRITE (0x83) packet builder & checksum verification
 *   3. C-infinity smooth_meta_angle continuity & collision-free invariant
 *   4. VOR head stabilization gain (0.82 T-Rex, 0.85 Allosaurus, 0.88 Utahraptor)
 *   5. Organic eyelid blink curve peak (> 0.8 at phase = 0.47) & KST X08H PWM mapping
 *   6. Hardware E-stop triggers (RC signal loss, CH6 disarm, >22 deg IMU tilt) & zero-torque cutoff
 *   7. SLIP CoM heave/rebound, traveling-wave tail phase lag, and 2-DOF leg IK convergence
 *
 * Build & Run:
 *   clang++ -std=c++17 -Wall -Wextra -Werror worker_ralph/firmware/test_mit_can_and_gait.cpp -o /tmp/test_apex_fw && /tmp/test_apex_fw
 */

#define APEX_HOST_TEST
#include "teensy41_apex_theropod_controller.ino"

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iomanip>
#include <iostream>

namespace {

int g_tests_run = 0;
int g_tests_passed = 0;

void check(bool cond, const char* name, const char* detail = "") {
  ++g_tests_run;
  if (cond) {
    ++g_tests_passed;
    std::cout << "[PASS] " << name;
    if (detail[0] != '\0') {
      std::cout << " (" << detail << ")";
    }
    std::cout << "\n";
  } else {
    std::cerr << "[FAIL] " << name;
    if (detail[0] != '\0') {
      std::cerr << " (" << detail << ")";
    }
    std::cerr << "\n";
  }
}

void test_mit_can_pack_unpack() {
  using namespace apex_fw;

  const MitCommand cases[] = {
      { 0.0f,    0.0f,    0.0f,    0.0f,   0.0f  },
      { 1.5708f, -4.25f,  60.0f,   1.85f,  4.50f },
      {-3.1416f, 18.75f,  125.0f,  3.20f, -8.75f },
      { 6.2832f, -44.50f, 250.0f,  4.95f,  9.00f },
      {-12.40f,  45.00f,  500.0f,  0.50f, -9.00f },
      { 12.50f, -45.00f,  0.0f,    5.00f,  0.00f },
  };

  float max_p_err  = 0.0f;
  float max_v_err  = 0.0f;
  float max_kp_abs = 0.0f;
  float max_kp_rel = 0.0f;
  float max_kd_err = 0.0f;
  float max_t_err  = 0.0f;

  for (const auto& cmd : cases) {
    std::array<uint8_t, 8> buf{};
    pack_mit_can_frame(cmd, false, buf);
    const MitCommand dec = unpack_mit_can_frame(buf);

    max_p_err  = std::max(max_p_err,  std::fabs(dec.p_des - cmd.p_des));
    max_v_err  = std::max(max_v_err,  std::fabs(dec.v_des - cmd.v_des));
    max_kp_abs = std::max(max_kp_abs, std::fabs(dec.kp    - cmd.kp));
    max_kp_rel = std::max(max_kp_rel, std::fabs(dec.kp    - cmd.kp) / (kMitKpMax - kMitKpMin));
    max_kd_err = std::max(max_kd_err, std::fabs(dec.kd    - cmd.kd));
    max_t_err  = std::max(max_t_err,  std::fabs(dec.t_ff  - cmd.t_ff));
  }

  // Note: 12-bit velocity over [-45, +45] rad/s has half-LSB = 90 / 8190 = 0.01099 rad/s;
  //       12-bit Kp over [0, 500] has half-LSB = 500 / 8190 = 0.06105 (0.000122 normalized).
  const float v_half_lsb  = 0.5f * (kMitVMax  - kMitVMin)  / 4095.0f;
  const float kp_half_lsb = 0.5f * (kMitKpMax - kMitKpMin) / 4095.0f;
  const bool v_bounds_ok  = (kMitVMin == -45.0f) && (kMitVMax == 45.0f);
  char msg[256];
  std::snprintf(msg, sizeof(msg),
                "v_range=[%.1f,+%.1f] rad/s, max err: p=%.5f rad, v=%.5f rad/s, kp=%.5f (norm=%.5f), kd=%.5f, t=%.5f N*m",
                kMitVMin, kMitVMax, max_p_err, max_v_err, max_kp_abs, max_kp_rel, max_kd_err, max_t_err);
  const bool ok_roundtrip = v_bounds_ok &&
                            (max_p_err < 0.01f) &&
                            (max_v_err <= v_half_lsb + 1e-4f) &&
                            (max_kp_rel < 0.01f) && (max_kp_abs <= kp_half_lsb + 1e-4f) &&
                            (max_kd_err < 0.01f) &&
                            (max_t_err < 0.01f);
  check(ok_roundtrip, "MIT-Mode CAN 8-byte pack/unpack roundtrip (+/-45.0 rad/s datasheet)", msg);

  // Strict +/-9.0 N*m torque clamp verification
  std::array<uint8_t, 8> clamp_pos{}, clamp_neg{};
  pack_mit_can_frame(MitCommand{0.5f, 1.0f, 50.0f, 1.0f,  14.5f}, false, clamp_pos);
  pack_mit_can_frame(MitCommand{0.5f, 1.0f, 50.0f, 1.0f, -14.5f}, false, clamp_neg);
  const MitCommand dec_pos = unpack_mit_can_frame(clamp_pos);
  const MitCommand dec_neg = unpack_mit_can_frame(clamp_neg);
  const bool ok_clamp = (std::fabs(dec_pos.t_ff - 9.0f) < 0.01f) &&
                        (std::fabs(dec_neg.t_ff + 9.0f) < 0.01f);
  std::snprintf(msg, sizeof(msg), "+14.5 -> %.4f N*m, -14.5 -> %.4f N*m", dec_pos.t_ff, dec_neg.t_ff);
  check(ok_clamp, "MIT-Mode strict +/-9.0 N*m torque clamp", msg);

  // Control frames 0xFC / 0xFD / 0xFE
  const auto f_en  = make_mit_control_frame(kMitCmdEnable);
  const auto f_dis = make_mit_control_frame(kMitCmdDisable);
  const auto f_zro = make_mit_control_frame(kMitCmdSetZero);
  const bool ok_ctrl = (f_en[0] == 0xFFU && f_en[6] == 0xFFU && f_en[7] == 0xFCU) &&
                       (f_dis[7] == 0xFDU) && (f_zro[7] == 0xFEU);
  check(ok_ctrl, "MIT-Mode control frames (0xFC Enable, 0xFD Disable, 0xFE Zero)");

  // 6-byte reply frame unpack (with +/-45.0 rad/s velocity scaling)
  const uint16_t p_i = float_to_uint(1.25f, kMitPMin, kMitPMax, 16U);
  const uint16_t v_i = float_to_uint(-38.50f, kMitVMin, kMitVMax, 12U);
  const uint16_t t_i = float_to_uint(6.25f, kMitTMin, kMitTMax, 12U);
  const uint8_t reply[6] = {
      static_cast<uint8_t>(kCanIdHipLeft),
      static_cast<uint8_t>(p_i >> 8U),
      static_cast<uint8_t>(p_i & 0xFFU),
      static_cast<uint8_t>(v_i >> 4U),
      static_cast<uint8_t>(((v_i & 0x0FU) << 4U) | (t_i >> 8U)),
      static_cast<uint8_t>(t_i & 0xFFU)
  };
  const MitFeedback fb = unpack_mit_reply_frame(reply);
  const bool ok_reply = (fb.motor_id == kCanIdHipLeft) &&
                        (std::fabs(fb.pos_rad - 1.25f) < 0.01f) &&
                        (std::fabs(fb.vel_rad_s + 38.50f) <= v_half_lsb + 1e-4f) &&
                        (std::fabs(fb.torque_nm - 6.25f) < 0.01f);
  check(ok_reply, "MIT-Mode 6-byte feedback reply unpack (+/-45.0 rad/s)");
}

void test_sts_sync_write_checksum() {
  using namespace apex_fw;

  const StsServoTarget targets[3] = {
      {3U, deg_to_sts_steps( 15.0f), 0U, 2600U},
      {4U, deg_to_sts_steps(-22.5f), 0U, 2600U},
      {7U, deg_to_sts_steps(  0.0f), 0U, 2400U},
  };
  uint8_t pkt[64]{};
  const std::size_t len = build_sts_sync_write_packet(targets, 3U, pkt, sizeof(pkt));
  const bool valid_len = (len == 7U + 3U * 7U + 1U);
  const bool valid_hdr = (pkt[0] == 0xFFU && pkt[1] == 0xFFU && pkt[2] == 0xFEU &&
                          pkt[4] == 0x83U && pkt[5] == 0x2AU && pkt[6] == 0x06U);
  const bool valid_cs  = verify_sts_packet_checksum(pkt, len);

  // Flip a payload bit and confirm checksum catches corruption
  pkt[10] ^= 0x04U;
  const bool catches_corrupt = !verify_sts_packet_checksum(pkt, len);

  char msg[128];
  std::snprintf(msg, sizeof(msg), "len=%zu bytes, checksum=0x%02X, corruption_detected=%s",
                len, pkt[len - 1U], catches_corrupt ? "true" : "false");
  check(valid_len && valid_hdr && valid_cs && catches_corrupt,
        "Feetech STS3250/STS3215 SYNC_WRITE packet & checksum", msg);

  // Broadcast WRITE_DATA (0x03) torque-disable packet (ID 0xFE, reg 0x28 = 0x00)
  uint8_t dis_pkt[8]{};
  const std::size_t dis_len = sts_build_broadcast_torque_disable(dis_pkt);
  const uint8_t expected_cs = static_cast<uint8_t>((~(0xFEU + 0x04U + 0x03U + 0x28U + 0x00U)) & 0xFFU);
  const bool dis_bytes_ok = (dis_len == 8U) &&
                            (dis_pkt[0] == 0xFFU) && (dis_pkt[1] == 0xFFU) &&
                            (dis_pkt[2] == 0xFEU) && (dis_pkt[3] == 0x04U) &&
                            (dis_pkt[4] == 0x03U) && (dis_pkt[5] == 0x28U) &&
                            (dis_pkt[6] == 0x00U) && (dis_pkt[7] == expected_cs) &&
                            verify_sts_packet_checksum(dis_pkt, dis_len);
  std::snprintf(msg, sizeof(msg), "bytes=[%02X %02X %02X %02X %02X %02X %02X %02X]",
                dis_pkt[0], dis_pkt[1], dis_pkt[2], dis_pkt[3],
                dis_pkt[4], dis_pkt[5], dis_pkt[6], dis_pkt[7]);
  check(dis_bytes_ok, "Feetech STS broadcast torque-disable (0x03, reg 0x28=0x00) packet & checksum", msg);
}

void test_smooth_meta_angle_continuity() {
  using namespace apex_fw;

  constexpr float step = 0.25f;
  float prev = smooth_meta_angle(-60.0f);
  float prev_slope = 0.0f;
  float max_step_jump = 0.0f;
  float max_slope_jump = 0.0f;
  bool invariant_ok = true;
  bool has_prev_slope = false;

  for (float t = -60.0f + step; t <= 80.0f; t += step) {
    const float cur = smooth_meta_angle(t);
    const float hard_min = std::max(-0.58f * t, t - 73.5f);
    if (cur < hard_min - 1e-5f) {
      invariant_ok = false;
    }
    const float diff = std::fabs(cur - prev);
    const float slope = (cur - prev) / step;
    max_step_jump = std::max(max_step_jump, diff);
    if (has_prev_slope) {
      max_slope_jump = std::max(max_slope_jump, std::fabs(slope - prev_slope));
    }
    prev = cur;
    prev_slope = slope;
    has_prev_slope = true;
  }

  // Smooth C-infinity transition across the kink at t = 73.5 / 1.58 = 46.52 deg
  char msg[160];
  std::snprintf(msg, sizeof(msg), "max_jump=%.4f deg, max_d2=%.4f/step, invariant=%s",
                max_step_jump, max_slope_jump, invariant_ok ? "OK" : "FAIL");
  check(invariant_ok && max_step_jump < 0.30f && max_slope_jump < 0.10f,
        "smooth_meta_angle C-infinity continuity & collision invariant", msg);
}

void test_vor_head_stabilization() {
  using namespace apex_fw;

  const SpeciesId species_ids[3] = {
      SpeciesId::TrexAk60,
      SpeciesId::AllosaurusSts,
      SpeciesId::UtahraptorSts
  };
  const float expected_gains[3] = {0.82f, 0.85f, 0.88f};

  bool all_ok = true;
  float max_err = 0.0f;
  constexpr float test_body_pitch = 6.0f;
  constexpr float test_body_yaw   = -8.0f;

  for (int s = 0; s < 3; ++s) {
    const SpeciesProfile sp = get_species_profile(species_ids[s]);
    std::array<SegYawPitch, 8> neck{};
    const uint8_t n = compute_neck_vor_angles(0.25f, test_body_pitch, test_body_yaw, 0.0f, 0.0f, sp, neck);

    float sum_p = 0.0f, sum_y = 0.0f;
    for (uint8_t i = 0; i < n; ++i) {
      sum_p += neck[i].pitch_deg;
      sum_y += neck[i].yaw_deg;
    }

    const float exp_p = -expected_gains[s] * test_body_pitch;
    const float exp_y = -expected_gains[s] * test_body_yaw;
    const float err_p = std::fabs(sum_p - exp_p);
    const float err_y = std::fabs(sum_y - exp_y);
    max_err = std::max(max_err, std::max(err_p, err_y));

    if (std::fabs(sp.head_lock_pitch - expected_gains[s]) > 1e-5f || err_p > 1e-3f || err_y > 1e-3f) {
      all_ok = false;
    }
  }

  char msg[160];
  std::snprintf(msg, sizeof(msg), "gains=0.82/0.85/0.88, max_vor_sum_err=%.6f deg", max_err);
  check(all_ok, "VOR head stabilization gain across all 3 species", msg);
}

void test_organic_eyelid_blink() {
  using namespace apex_fw;

  const float peak_047 = compute_natural_eye_blink_01(0.47f);
  const float nict_085 = compute_natural_eye_blink_01(0.85f);
  const float base_000 = compute_natural_eye_blink_01(0.00f);
  const uint16_t pwm_peak = eyelid_01_to_kst_us(peak_047);

  char msg[160];
  std::snprintf(msg, sizeof(msg), "phase(0.47)=%.4f, phase(0.85)=%.4f, phase(0.00)=%.4f, KST_PWM=%u us",
                peak_047, nict_085, base_000, pwm_peak);
  const bool ok = (peak_047 > 0.80f) && (nict_085 > 0.30f) && (base_000 < 0.05f) && (pwm_peak > 1800U);
  check(ok, "Organic eyelid blink peak (>0.8 at phase=0.47) & KST PWM", msg);
}

void test_estop_safety_cutoff() {
  using namespace apex_fw;

  const RcInputRaw healthy_rc{1700U, 1500U, 1500U, 1000U, 1500U, 1900U, 1000U};
  const ImuState   healthy_imu{3.5f, -4.2f, 0.0f, 0.0f, 0.0f, true};

  const EstopReason r_ok = evaluate_safety_estop(healthy_rc, 1050U, healthy_imu);

  // 1. Lost RC signal (>250 ms)
  const EstopReason r_lost = evaluate_safety_estop(healthy_rc, 1300U, healthy_imu);

  // 2. Disarmed CH6
  RcInputRaw disarmed_rc = healthy_rc;
  disarmed_rc.ch6_arm_us = 1100U;
  const EstopReason r_disarm = evaluate_safety_estop(disarmed_rc, 1050U, healthy_imu);

  // 3. >22 deg IMU tilt
  ImuState tilted_imu = healthy_imu;
  tilted_imu.roll_deg = 23.5f;
  const EstopReason r_tilt = evaluate_safety_estop(healthy_rc, 1050U, tilted_imu);

  // 4. Disconnected / invalid IMU while armed (!imu.valid -> ImuFault E-stop)
  ImuState invalid_imu = healthy_imu;
  invalid_imu.valid = false;
  const EstopReason r_imu_fault = evaluate_safety_estop(healthy_rc, 1050U, invalid_imu);

  // 5. Zero-torque MIT CAN cutoff when estop_active == true
  std::array<uint8_t, 8> estop_buf{};
  pack_mit_can_frame(MitCommand{2.0f, 5.0f, 80.0f, 2.5f, 8.5f}, true, estop_buf);
  const MitCommand dec = unpack_mit_can_frame(estop_buf);
  const float v_half_lsb = 0.5f * (kMitVMax - kMitVMin) / 4095.0f;
  const bool zero_torque_ok = (std::fabs(dec.p_des) < 0.01f) &&
                              (std::fabs(dec.v_des) <= v_half_lsb + 1e-4f) &&
                              (std::fabs(dec.kp)    < 0.01f) &&
                              (std::fabs(dec.kd)    < 0.01f) &&
                              (std::fabs(dec.t_ff)  < 0.01f);

  const bool all_ok = (r_ok == EstopReason::None) &&
                      (r_lost == EstopReason::RcSignalLost) &&
                      (r_disarm == EstopReason::RcDisarmed) &&
                      (r_tilt == EstopReason::ImuTiltLimit) &&
                      (r_imu_fault == EstopReason::ImuFault) &&
                      zero_torque_ok;
  char msg[160];
  std::snprintf(msg, sizeof(msg), "imu_fault=%u, kp=%.4f, kd=%.4f, t_ff=%.4f N*m under E-stop",
                static_cast<unsigned>(r_imu_fault), dec.kp, dec.kd, dec.t_ff);
  check(all_ok, "Hardware E-stop triggers (RC loss / disarm / >22 deg tilt / !imu.valid) & zero-torque cutoff", msg);
}

void test_rot_xy_and_species_jaw_pwm() {
  using namespace apex_fw;

  // Verify rot_xy_matrix computes extrinsic Ry(pitch) * Rx(roll) matching scipy Rotation.from_euler("xy", ...)
  const float roll = 4.5f, pitch = 5.5f;
  const Mat3 R = rot_xy_matrix(roll, pitch);
  const float rx = roll * kDegToRad, ry = pitch * kDegToRad;
  const float cx = std::cos(rx), sx = std::sin(rx);
  const float cy = std::cos(ry), sy = std::sin(ry);
  const float err = std::max({
      std::fabs(R.m[0][0] - cy),      std::fabs(R.m[0][1] - sx * sy), std::fabs(R.m[0][2] - cx * sy),
      std::fabs(R.m[1][0] - 0.0f),    std::fabs(R.m[1][1] - cx),      std::fabs(R.m[1][2] + sx),
      std::fabs(R.m[2][0] + sy),      std::fabs(R.m[2][1] - sx * cy), std::fabs(R.m[2][2] - cx * cy)
  });

  // Verify species-specific max_jaw_deg (38 T-Rex, 48 Allosaurus, 42 Utahraptor) PQ12-R PWM mapping
  const SpeciesProfile trex = get_species_profile(SpeciesId::TrexAk60);
  const SpeciesProfile allo = get_species_profile(SpeciesId::AllosaurusSts);
  const SpeciesProfile rapt = get_species_profile(SpeciesId::UtahraptorSts);
  const bool jaw_ok = (trex.max_jaw_deg == 38.0f) &&
                      (allo.max_jaw_deg == 48.0f) &&
                      (rapt.max_jaw_deg == 42.0f) &&
                      (jaw_deg_to_pq12_us(38.0f, trex.max_jaw_deg) == 2000U) &&
                      (jaw_deg_to_pq12_us(24.0f, allo.max_jaw_deg) == 1500U) &&
                      (jaw_deg_to_pq12_us(48.0f, allo.max_jaw_deg) == 2000U) &&
                      (jaw_deg_to_pq12_us(42.0f, rapt.max_jaw_deg) == 2000U);

  char msg[160];
  std::snprintf(msg, sizeof(msg), "rot_xy_err=%.6f, jaw_max=%.0f/%.0f/%.0f deg",
                err, trex.max_jaw_deg, allo.max_jaw_deg, rapt.max_jaw_deg);
  check((err < 1e-6f) && jaw_ok, "Extrinsic Ry*Rx rotation parity & species-specific PQ12-R jaw PWM", msg);
}

void test_slip_tail_and_ik() {
  using namespace apex_fw;

  // Utahraptor sprint has ballistic aerial flight (DF = 0.36 < 0.50)
  const SpeciesProfile raptor = get_species_profile(SpeciesId::UtahraptorSts);
  bool saw_aerial = false;
  float min_heave = 0.0f, max_heave = 0.0f;
  for (int i = 0; i < 20; ++i) {
    const float ph = static_cast<float>(i) / 20.0f;
    const SlipBodyState st = compute_slip_body_dynamics(ph, raptor, GaitMode::Sprint);
    saw_aerial = saw_aerial || st.is_aerial_flight;
    min_heave = std::min(min_heave, st.body_heave_mm);
    max_heave = std::max(max_heave, st.body_heave_mm);
  }

  // Traveling-wave tail produces progressive phase-lagged segment angles
  std::array<SegYawPitch, 12> tail{};
  const uint8_t n_tail = compute_tail_traveling_wave(0.25f, raptor, GaitMode::Sprint, 0.0f, 0.0f, tail);
  const bool tail_ok = (n_tail == 10U) && (std::fabs(tail[9].yaw_deg) > std::fabs(tail[0].yaw_deg));

  // T-Rex walk 2-DOF IK stance ground-lock check
  const SpeciesProfile trex = get_species_profile(SpeciesId::TrexAk60);
  const SlipBodyState trex_st = compute_slip_body_dynamics(0.20f, trex, GaitMode::Walk);
  const Mat3 R_body = rot_xy_matrix(trex_st.body_roll_deg, trex_st.body_pitch_deg);
  const LegIkResult leg = compute_v10_leg_angles(
      0.20f, R_body, trex_st.body_roll_deg, trex_st.body_pitch_deg, +1.0f,
      trex_st.body_heave_mm, 1.0f, 0.0f, trex, GaitMode::Walk);
  float fx = 0.0f, fz = 0.0f, m_ang = 0.0f;
  foot_sole_xz_world_v10(R_body, trex_st.body_roll_deg, trex_st.body_pitch_deg, +1.0f,
                         leg.hip_deg, leg.knee_rel_deg, trex, fx, fz, m_ang);
  const float sole_z_world = trex.hip_z_mm[0] + trex_st.body_heave_mm + fz;

  char msg[160];
  std::snprintf(msg, sizeof(msg), "raptor_aerial=%s, heave=[%.1f, +%.1f]mm, trex_stance_z=%.4fmm",
                saw_aerial ? "true" : "false", min_heave, max_heave, sole_z_world);
  check(saw_aerial && min_heave < -5.0f && max_heave > 5.0f && tail_ok && std::fabs(sole_z_world) < 0.25f,
        "SLIP ballistic heave/rebound, traveling-wave tail & 2-DOF leg IK ground lock", msg);
}

}  // namespace

int main() {
  std::cout << "========================================================================\n";
  std::cout << "APEX THEROPOD TEENSY 4.1 FIRMWARE (WAVE 10A) — C++17 HOST UNIT TESTS\n";
  std::cout << "========================================================================\n";

  test_mit_can_pack_unpack();
  test_sts_sync_write_checksum();
  test_smooth_meta_angle_continuity();
  test_vor_head_stabilization();
  test_organic_eyelid_blink();
  test_estop_safety_cutoff();
  test_rot_xy_and_species_jaw_pwm();
  test_slip_tail_and_ik();

  std::cout << "------------------------------------------------------------------------\n";
  std::cout << "SUMMARY: " << g_tests_passed << "/" << g_tests_run << " PASSED ("
            << (g_tests_passed == g_tests_run ? "100% PASS" : "FAILED") << ")\n";
  std::cout << "========================================================================\n";

  return (g_tests_passed == g_tests_run) ? EXIT_SUCCESS : EXIT_FAILURE;
}
