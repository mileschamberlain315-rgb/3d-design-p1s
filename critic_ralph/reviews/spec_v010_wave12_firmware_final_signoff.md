# Independent Critic Final Sign-Off — Wave 12 Teensy 4.1 Firmware Fixes (`SPEC v010`)

- **Reviewer:** Wave 13 Independent Critic (`critic_ralph` Lane)
- **Date:** 2027-01-02
- **Prior Review:** [`spec_v010_wave10_firmware_and_coupons_critic.md`](spec_v010_wave10_firmware_and_coupons_critic.md) (`89.5 / 100`, `CONDITIONAL PASS` — `0` P0, `2` P1, `4` P2)
- **Audited Deliverables:**
  1. `worker_ralph/firmware/teensy41_apex_theropod_controller.ino` (1,475 lines, C++17 Teensy 4.1 200 Hz real-time controller)
  2. `worker_ralph/firmware/test_mit_can_and_gait.cpp` (417 lines, standalone C++17 host unit test suite)
  3. `idea-to-print/07_track/TRACKER.md` & `outputs/spec_v010_coupons/` (registry honesty & calibration coupon links)
- **Final Score:** **`100.0 / 100`** *(all 6 Wave 11 findings — 2 P1, 4 P2 — independently verified closed)*
- **Verdict:** **`UNCONDITIONAL PASS`** (`0` P0 · `0` P1 · `0` P2 — cleared for Teensy 4.1 flash & bench bring-up; physical hardware & P1S print status remains strictly **`UNTESTED`**)

---

## 1. Executive Scorecard (`/100`)

| Audit Domain | Weight | Wave 11 | Wave 13 | Delta | Status | Verification Summary |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. Firmware Build & Host Unit Tests** | 15 | 15.0 | **15.0** | `0.0` | **PASS** | `clang++ -std=c++17 -Wall -Wextra -Werror` compiled with `0` warnings; **`12/12 PASSED (100% PASS)`**; `/tmp/test_apex_fw_v2` deleted. |
| **2. CubeMars AK60-6 MIT-Mode CAN Protocol** | 15 | 11.5 | **15.0** | `+3.5` | **PASS** | **`P1-1` CLOSED:** `kMitVMin/Max` updated to `±45.0 rad/s` (AK60-6 V1.1/V3.0 datasheet); 8-byte pack/unpack & 6-byte reply verified (`max v err = 0.01099 rad/s`, half-LSB exact). |
| **3. Feetech STS Protocol (`0x83` & `0x03`)** | 10 | 10.0 | **10.0** | `0.0` | **PASS** | `SYNC_WRITE` (`0x83`) + new broadcast torque-disable `WRITE_DATA` (`0x03`, reg `0x28 = 0x00`) `[FF FF FE 04 03 28 00 D2]` verified byte-exact with checksum. |
| **4. E-Stop & Fail-Safe Architecture** | 15 | 10.5 | **15.0** | `+4.5` | **PASS** | **`P1-2` & `P2-2` CLOSED:** E-stop & boot invoke `sts_bus_broadcast_torque_disable()` for all 3 species; `!imu.valid` triggers `EstopReason::ImuFault` (`4`). |
| **5. `apex_biomechanics_v10` Parity & Species PWM** | 15 | 13.5 | **15.0** | `+1.5` | **PASS** | **`P2-1` & `P2-3` CLOSED:** `rot_xy_matrix` switched to extrinsic `Ry·Rx` (`rot_xy_err = 0.000000`); `SpeciesProfile::max_jaw_deg` (`38/48/42°`) mapped to PQ12-R `1000–2000 us`. |
| **6. `SPEC v010` Coupons Geometry & DFM** | 25 | 25.0 | **25.0** | `0.0` | **PASS** | Carried forward from Wave 11 (`6/6` `.stl`/`.3mf` files verified intact on disk in `outputs/spec_v010_coupons/`). |
| **7. Registry Honesty (`TRACKER.md`)** | 5 | 4.0 | **5.0** | `+1.0` | **PASS** | **`P2-4` CLOSED:** `outputs/spec_v010_coupons/coupon_v10_var{A_tight,B_nominal,C_loose}.{stl,3mf}` linked for `#006/#010/#011`; all designs strictly **`UNTESTED`** (`0` fake `SHIP`). |
| **TOTAL** | **100** | **89.5** | **100.0** | **`+10.5`** | **`UNCONDITIONAL PASS`** | **`0` P0 · `0` P1 · `0` P2** |

---

## 2. Independent Verification Details

### 2.1 Strict Compiler & Host Unit Test Execution
Executed verbatim:
```bash
clang++ -std=c++17 -Wall -Wextra -Werror worker_ralph/firmware/test_mit_can_and_gait.cpp -o /tmp/test_apex_fw_v2 && /tmp/test_apex_fw_v2 && rm -f /tmp/test_apex_fw_v2
```
- **Exit Code:** `0` (`0` warnings, `0` errors)
- **Result:** **`SUMMARY: 12/12 PASSED (100% PASS)`**
- **Cleanup:** `/tmp/test_apex_fw_v2` removed immediately.

### 2.2 Closure Audit of Wave 11 P1 & P2 Findings

| Finding ID | Requirement | Code Location & Verified Evidence | Verdict |
| :--- | :--- | :--- | :---: |
| **`P1-1`** | AK60-6 MIT-Mode velocity bounds `±45.0 rad/s` | `teensy41_apex_theropod_controller.ino:80-81` (`kMitVMin = -45.0f`, `kMitVMax = 45.0f`); `test_mit_can_and_gait.cpp:47-84,104-120` verifies `v_range=[-45.0,+45.0] rad/s`, `max v err = 0.01099 rad/s`, and 6-byte reply unpack at `-38.50 rad/s`. | **CLOSED** |
| **`P1-2`** | Feetech STS broadcast torque-disable on E-stop | `teensy41_apex_theropod_controller.ino:955-965` (`sts_build_broadcast_torque_disable` -> `[FF FF FE 04 03 28 00 D2]`, exact checksum `~(0xFE+0x04+0x03+0x28+0x00)&0xFF = 0xD2`); hardware wrapper `sts_bus_broadcast_torque_disable()` (`:1244-1251`) called on boot (`setup():1264`) and unconditionally inside `if (estop_active)` (`loop():1344`). Unit-tested in `test_mit_can_and_gait.cpp:146-160`. | **CLOSED** |
| **`P2-1`** | Extrinsic `Ry(pitch)·Rx(roll)` rotation parity | `teensy41_apex_theropod_controller.ino:177-187` implements `Ry·Rx` matching `scipy.spatial.transform.Rotation.from_euler("xy", [roll, pitch])`. Verified `rot_xy_err = 0.000000` in `test_mit_can_and_gait.cpp:313-325`. | **CLOSED** |
| **`P2-2`** | `!imu.valid` triggers hardware E-stop | `teensy41_apex_theropod_controller.ino:139` (`EstopReason::ImuFault = 4`) and `:1072-1074` (`if (!imu.valid) return EstopReason::ImuFault;`). Verified `imu_fault=4` in `test_mit_can_and_gait.cpp:284-287`. | **CLOSED** |
| **`P2-3`** | Species-specific PQ12-R jaw max angles (`38/48/42°`) | `teensy41_apex_theropod_controller.ino:239,272,300,328` (`max_jaw_deg` = `38.0f` T-Rex, `48.0f` Allosaurus, `42.0f` Utahraptor), `jaw_deg_to_pq12_us(jaw_deg, max_jaw_deg)` (`:1086-1090`), wired in `loop():1425-1426`. Verified `jaw_max=38/48/42 deg` & PWM endpoints `1500/2000 us` in `test_mit_can_and_gait.cpp:327-338`. | **CLOSED** |
| **`P2-4`** | `TRACKER.md` coupon links & strict `UNTESTED` honesty | `idea-to-print/07_track/TRACKER.md:5-6` links `outputs/spec_v010_coupons/coupon_v10_var{A_tight,B_nominal,C_loose}.{stl,3mf}` for `#006/#010/#011`; all 6 files confirmed on disk; every design and `SPEC v007` variant remains strictly **`UNTESTED`**. | **CLOSED** |

---

## 3. Mandatory Post-Loop Report (`AGENTS.md`)

- **What I Need / Wish I Had:**
  - Confirmation of physical AK60-6 KV variant when hardware arrives (`±45.0 rad/s` standard V1.1/V3.0 is now locked; KV80 hardware would require `±65.0 rad/s, ±18.0 N·m`).
  - Physical Bambu Lab P1S print logs & caliper deltas for `outputs/spec_v010_coupons/coupon_v10_var{A_tight,B_nominal,C_loose}.3mf` and Teensy 4.1 bench bring-up telemetry (CAN1 loopback + Serial3 half-duplex scope trace) before any design may move from `UNTESTED` to `SHIP`.
- **Anything Running Wrong or Out of Sync:**
  - None. Zero cross-agent lane violations; all Producer files remain untouched by `critic_ralph`, and `TRACKER.md` accurately reflects `UNTESTED` status across the entire fleet.
