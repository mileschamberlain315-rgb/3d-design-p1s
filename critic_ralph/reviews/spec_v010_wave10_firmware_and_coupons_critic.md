# Independent Critic Review — Wave 10 Deliverables (`SPEC v010` Teensy 4.1 Firmware & Bambu Lab P1S Hardware Calibration Coupons)

- **Reviewer:** Wave 11 Independent Critic (`critic_ralph` Lane)
- **Date:** 2027-01-02
- **Audited Deliverables:**
  1. `worker_ralph/firmware/teensy41_apex_theropod_controller.ino` (1,436 lines, C++17 Teensy 4.1 200 Hz real-time controller)
  2. `worker_ralph/firmware/test_mit_can_and_gait.cpp` (356 lines, standalone C++17 host unit test suite)
  3. `outputs/spec_v010_coupons/coupon_v10_var{A_tight,B_nominal,C_loose}.{stl,3mf}` (6 mesh files + `v10_coupons_dfm_report.json`)
  4. `worker_ralph/cad/build_v10_apex_calibration_coupons.py` & registry honesty (`idea-to-print/07_track/TRACKER.md`, `designs/INDEX.md`)
- **Overall Score:** **`89.5 / 100`**
- **Verdict:** **`CONDITIONAL PASS`**
  - **Wave 10B Coupons (`outputs/spec_v010_coupons/`):** **`100% PASS — READY_FOR_TEST_PRINT`** (`0` P0, `0` P1; all 6 `.stl`/`.3mf` files independently verified watertight, `1` shell, `0.0%` overhangs, `13/13` open bores, exact `-0.05 / 0.00 / +0.08 mm` tolerances).
  - **Wave 10A Firmware (`teensy41_apex_theropod_controller.ino`):** **`CONDITIONAL PASS`** (`0` P0, **`2` P1**, `3` P2 — compiles cleanly with `-Wall -Wextra -Werror` and passes `10/10` host tests, but **must fix 2 P1 safety/protocol issues before live AK60-6 / STS3250 bench power-on**).

---

## 1. Executive Scorecard (`/100`)

| Audit Domain | Weight | Score | Status | Independent Verification Summary |
| :--- | :---: | :---: | :---: | :--- |
| **1. Firmware Build & Host Unit Tests** | 15 | **15.0** | **PASS** | `clang++ -std=c++17 -Wall -Wextra -Werror` compiled cleanly (`0` warnings/errors); `10/10` tests passed; `/tmp` binary deleted. |
| **2. CubeMars AK60-6 MIT-Mode CAN Protocol** | 15 | **11.5** | **P1 FAIL** | Bit layout (`16/12/12/12/12`), `0xFC/0xFD/0xFE` frames, 6-byte reply unpack, and `±9.0 N·m` clamp PASS. **P1-1:** `kMitVMin/Max` hardcoded to `±30.0 rad/s` instead of AK60-6 datasheet `±45.0 rad/s` (or `±65.0 rad/s` KV80). |
| **3. Feetech STS `SYNC_WRITE` (`0x83`) Protocol** | 10 | **10.0** | **PASS** | Header `0xFF 0xFF 0xFE`, length `4 + 7*N`, inst `0x83`, reg `0x2A`, len `0x06`, little-endian 16-bit fields, and inverted 8-bit checksum `(~sum)&0xFF` all verified exact. |
| **4. E-Stop & Fail-Safe Architecture** | 15 | **10.5** | **P1 FAIL** | RC timeout (`>250 ms`), CH6 disarm (`<=1700 us`), IMU `>22°` tilt, and AK60-6 zero-torque + `0xFD` disable PASS. **P1-2:** E-stop never sends Feetech STS torque-disable (`0x28 = 0x00`), leaving Allosaurus/Utahraptor & T-Rex knee/neck/tail servos energized! **P2-2:** `!imu.valid` bypasses tilt E-stop. |
| **5. `apex_biomechanics_v10` C++ Port Fidelity** | 15 | **13.5** | **PASS (P2)** | Across 90 independent poses (`3 species × 3 gaits × 10 phases`): `0.0000` error on heave, pitch, roll, yaw, blink (`0.92` @ `0.47`, `0.36` @ `0.85`), VOR (`0.82/0.85/0.88`), and `0` aerial mismatches. **P2-1:** `rot_xy_matrix` uses intrinsic `Rx·Ry` instead of Python's extrinsic `Ry·Rx`, causing up to `1.11°` hip / `0.90°` knee IK drift. |
| **6. `SPEC v010` Coupons Geometry & DFM (`.stl` + `.3mf`)** | 25 | **25.0** | **PASS** | All `6/6` files (`3 .stl` + `3 .3mf`) independently verified via `trimesh` + `dfm_engine.py`: `is_watertight=True`, `1` shell, `0` voids, `0.0%` OH `>45°`, `Z_min=0.0000 mm`, `105×62×9 mm`, `24.91 g`, `13/13` open bores, exact dimensions & ID pips. |
| **7. Registry Honesty (`TRACKER.md` & `INDEX.md`)** | 5 | **4.0** | **PASS (P2)** | Zero fake `SHIP` statuses; all 13 main designs + 12 `SPEC v007` variants strictly `UNTESTED`. **P2-4:** `outputs/spec_v010_coupons/` not yet linked in `TRACKER.md` for `#006/#010/#011`. |
| **TOTAL** | **100** | **89.5** | **CONDITIONAL PASS** | **0 P0 · 2 P1 · 4 P2** |

---

## 2. Independent Verification Results — Wave 10A Firmware

### 2.1 Strict Compiler & Host Unit Test Execution
Executed independently:
```bash
clang++ -std=c++17 -Wall -Wextra -Werror worker_ralph/firmware/test_mit_can_and_gait.cpp -o /tmp/test_apex_fw_critic && /tmp/test_apex_fw_critic
```
- **Result:** Exit code `0`, zero compiler warnings/errors, **`10/10 PASSED (100% PASS)`**.
- `/tmp/test_apex_fw_critic` was removed immediately after execution.

### 2.2 CubeMars AK60-6 MIT-Mode CAN Frame Audit
- **Bit Packing (`pack_mit_can_frame` / `unpack_mit_can_frame`):**
  - `buf[0..1]`: `p_des` (16-bit big-endian) — **PASS**
  - `buf[2..3]`: `v_des` (12-bit: `buf[2] << 4 | buf[3] >> 4`) — **PASS**
  - `buf[3..4]`: `kp` (12-bit: `(buf[3] & 0x0F) << 8 | buf[4]`) — **PASS**
  - `buf[5..6]`: `kd` (12-bit: `buf[5] << 4 | buf[6] >> 4`) — **PASS**
  - `buf[6..7]`: `t_ff` (12-bit: `(buf[6] & 0x0F) << 8 | buf[7]`) — **PASS**
  - Special control frames `0xFF×7 + {0xFC, 0xFD, 0xFE}` and 6-byte reply unpack (`id, p16, v12, t12`) — **PASS**
  - Strict `±9.0 N·m` software torque clamp prior to packing — **PASS**
- **Scaling Range Mismatch (`P1-1`):**
  - Firmware lines `81–82` define `kMitVMin = -30.0f`, `kMitVMax = 30.0f` (`kMitTMin/Max = ±15.0f`, `kMitPMin/Max = ±12.5f`, `Kp [0, 500]`, `Kd [0, 5]`).
  - Per the official CubeMars AK60-6 (V1.1 / V3.0) MIT-mode specification, the motor's internal CAN decoder expects **`V_MIN = -45.0f, V_MAX = +45.0f rad/s`** (with `±15.0 N·m` on standard V1.1/V3.0, or `±65.0 rad/s` & `±18.0 N·m` on KV80 variants).
  - **Impact:** Packing with `±30.0` while the AK60-6 unpacks with `±45.0` scales any nonzero `v_des` by **`1.5×`** on the motor and causes `unpack_mit_reply_frame()` to under-report actual rotor velocity by **`0.667×`**. Currently masked only because `loop()` sends `v_des = 0.0f` (midpoint `2048`).

### 2.3 Feetech STS3250 / STS3215 `SYNC_WRITE` (`0x83`) Audit
- Verified `build_sts_sync_write_packet()` against Feetech STS series protocol:
  - Header: `0xFF 0xFF 0xFE` (Broadcast ID) — **PASS**
  - Length: `4 + 7 * count` (`1` inst + `1` start addr + `1` data len + `7*N` payload + `1` checksum) — **PASS**
  - Instruction: `0x83` (`SYNC_WRITE`), Start Register: `0x2A` (`Goal Position L`), Data Length: `0x06` (`pos_L, pos_H, time_L, time_H, spd_L, spd_H`, little-endian) — **PASS**
  - Checksum: `(~sum(bytes[2..N-2])) & 0xFF` — **PASS** (corrupted-bit rejection verified)
  - Half-duplex direction pin (`kPinStsDirCtrl` HIGH -> `Serial3.write` -> `Serial3.flush()` -> LOW) — **PASS**

### 2.4 Hardware E-Stop & Fail-Safe Audit
- `evaluate_safety_estop()` correctly triggers on:
  - `now_ms - rc.last_rx_ms > 250 ms` -> `EstopReason::RcSignalLost` (unsigned wrap-safe subtraction) — **PASS**
  - `rc.ch6_arm_us <= 1700 us` -> `EstopReason::RcDisarmed` — **PASS**
  - `imu.valid && (|roll| > 22° || |pitch| > 22°)` -> `EstopReason::ImuTiltLimit` — **PASS**
- **Missing STS Torque-Disable on E-Stop (`P1-2`):**
  - In `loop()` lines `1291–1305`, `estop_active` sends zero-torque + `0xFD` disable to AK60-6 CAN hips, then executes `return;` without sending a Feetech STS Torque-Enable `0x28 = 0x00` broadcast packet (`[0xFF, 0xFF, 0xFE, 0x04, 0x03, 0x28, 0x00, 0xD0]`).
  - Result: On **Allosaurus & Utahraptor** (`uses_ak60_hips == false`), E-stop sends **zero disable commands to any actuator**; on T-Rex, knees/tail/neck remain actively holding torque.
- **Unprotected Boot/Disconnect When `!imu.valid` (`P2-2`):**
  - If BNO085 fails I2C init or drops off the bus, `imu.valid == false` silently bypasses the `>22°` tilt check instead of latching an E-stop fault.

### 2.5 Quantitative C++ vs. Python `apex_biomechanics_v10` Parity Audit
Compiled an independent C++17 comparison harness against `worker_ralph/cad/apex_biomechanics_v10.py` across **90 poses** (`3 species × 3 gaits × 10 phases`):

| Metric | Max Abs Error (C++ vs. Python) | Verdict |
| :--- | :---: | :---: |
| `body_heave_mm` | `0.000000 mm` | **EXACT PASS** |
| `body_pitch_deg` / `roll` / `yaw` | `0.000000 deg` | **EXACT PASS** |
| `foot_pitch_deg` | `0.000100 deg` | **EXACT PASS** |
| `eye_blink_01` (`0.92` @ `0.47`, `0.36` @ `0.85`) | `0.000000` | **EXACT PASS** |
| `is_aerial_flight` mismatches (`0/90`) | `0` | **EXACT PASS** |
| `VOR head_lock` (`0.82 / 0.85 / 0.88`) | `0.000000 deg` | **EXACT PASS** |
| `smooth_meta_angle` continuity & invariant | `0` violations | **EXACT PASS** |
| `hip_deg` / `knee_rel_deg` / `meta_deg` | **`1.1119°` / `0.8964°` / `0.6319°`** | **P2-1 (Rotation order)** |

- **Root Cause of `P2-1`:** `scipy.spatial.transform.Rotation.from_euler("xy", [roll, pitch])` computes **extrinsic** $R_y(\text{pitch}) \cdot R_x(\text{roll})$, whereas `rot_xy_matrix()` (lines `173–183`) computes **intrinsic** $R_x(\text{roll}) \cdot R_y(\text{pitch})$ (`max |R_scipy - R_cpp| = 0.00752` at `roll=4.5°, pitch=5.5°`).

---

## 3. Independent Verification Results — Wave 10B `SPEC v010` Calibration Coupons

Independently loaded all **6 exported files** (`3 .stl` + `3 .3mf`) in `outputs/spec_v010_coupons/` with `trimesh` and `product_studio/app/dfm_engine.py`, and measured every feature directly from horizontal mesh cross-sections (`Z = 1, 2, 4.5, 5, 6 mm`) and downward shelf/pip raycasts:

| File | WT / Winding | Shells / Voids | `OH >45°` | `Z` Bounds (mm) | BBox (mm) | PLA Mass | Open Bores | DFM Gate |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `coupon_v10_varA_tight.stl` | `True / True` | `1 / 0` | `0.0%` | `[0.0000, 9.0000]` | `105.0×62.0×9.0` | `24.91 g` | `13/13` | **PASS** |
| `coupon_v10_varA_tight.3mf` | `True / True` | `1 / 0` | `0.0%` | `[0.0000, 9.0000]` | `105.0×62.0×9.0` | `24.91 g` | `13/13` | **PASS** |
| `coupon_v10_varB_nominal.stl` | `True / True` | `1 / 0` | `0.0%` | `[0.0000, 9.0000]` | `105.0×62.0×9.0` | `24.91 g` | `13/13` | **PASS** |
| `coupon_v10_varB_nominal.3mf` | `True / True` | `1 / 0` | `0.0%` | `[0.0000, 9.0000]` | `105.0×62.0×9.0` | `24.91 g` | `13/13` | **PASS** |
| `coupon_v10_varC_loose.stl` | `True / True` | `1 / 0` | `0.0%` | `[0.0000, 9.0000]` | `105.0×62.0×9.0` | `24.91 g` | `13/13` | **PASS** |
| `coupon_v10_varC_loose.3mf` | `True / True` | `1 / 0` | `0.0%` | `[0.0000, 9.0000]` | `105.0×62.0×9.0` | `24.91 g` | `13/13` | **PASS** |

### Independent Cross-Section Dimensional Measurements (STL)

| Feature | `varA_tight` (`-0.05`) Meas (Exp) | `varB_nominal` (`0.00`) Meas (Exp) | `varC_loose` (`+0.08`) Meas (Exp) | Verdict |
| :--- | :---: | :---: | :---: | :---: |
| **608-2RS OD (`Ø22.0`, 7.0 mm deep)** | `21.944` (`21.950`) · depth `7.000` | `21.994` (`22.000`) · depth `7.000` | `22.074` (`22.080`) · depth `7.000` | **PASS** |
| **608-2RS Through-Bore (`Ø12.0`)** | `11.997` (`12.000`) | `11.997` (`12.000`) | `11.997` (`12.000`) | **PASS** |
| **6802-2RS OD (`Ø24.0`, 5.0 mm deep)** | `23.944` (`23.950`) · depth `5.000` | `23.994` (`24.000`) · depth `5.000` | `24.074` (`24.080`) · depth `5.000` | **PASS** |
| **6802-2RS Through-Bore (`Ø16.0`)** | `15.996` (`16.000`) | `15.996` (`16.000`) | `15.996` (`16.000`) | **PASS** |
| **STS3250 Pocket (`45.22×24.72 +0.25`)** | `45.420×24.920` (`45.420×24.920`) | `45.470×24.970` (`45.470×24.970`) | `45.550×25.050` (`45.550×25.050`) | **PASS** |
| **STS M2.5 Ear Bores (`Ø2.50`)** | `2.447` (`2.450`) | `2.497` (`2.500`) | `2.577` (`2.580`) | **PASS** |
| **AK60-6 M3 Clearance (`Ø3.40`)** | `3.346` (`3.350`) | `3.396` (`3.400`) | `3.476` (`3.480`) | **PASS** |
| **AK60-6 M3 Heat-Set Insert (`Ø4.20`)** | `4.146` (`4.150`) | `4.196` (`4.200`) | `4.275` (`4.280`) | **PASS** |
| **ID Pips (`Z_top = 7.80 mm`)** | `1` pip (`[7.8, 9.0, 9.0]`) | `2` pips (`[7.8, 7.8, 9.0]`) | `3` pips (`[7.8, 7.8, 7.8]`) | **PASS** |
| **Min Wall Thicknesses** | `608↔6802: 5.55 mm`, `STS↔M2.5: 2.07 mm` | `608↔6802: 5.50 mm`, `STS↔M2.5: 2.02 mm` | `608↔6802: 5.42 mm`, `STS↔M2.5: 1.94 mm` | **PASS** |

*(Note: The `-0.003` to `-0.006 mm` delta on circular bores is exact 96-segment / 48-segment inscribed-polygon chord discretization, well below Bambu Lab P1S 0.05 mm XY repeatability.)*

---

## 4. Prioritized Findings & Required Actions

### P0 Blockers: **0**
*(Coupons are immediately printable on Bambu Lab P1S; firmware compiles cleanly and passes all 10 host tests.)*

### P1 Findings (Must Fix Before Live Actuator Bench Power-On): **2**
1. **`P1-1` (`worker_ralph/firmware/teensy41_apex_theropod_controller.ino:81-82`) — AK60-6 MIT-Mode Velocity Range Mismatch:**
   - Change `kMitVMin / kMitVMax` from `±30.0f` to **`±45.0f rad/s`** (official CubeMars AK60-6 V1.1/V3.0 MIT-mode spec), and consider a compile-time selector if KV80 (`±65.0 rad/s`, `±18.0 N·m`) hardware is ordered. Update `test_mit_can_and_gait.cpp` to assert datasheet bounds.
2. **`P1-2` (`worker_ralph/firmware/teensy41_apex_theropod_controller.ino:1291-1305`) — E-Stop Leaves Feetech STS3250/STS3215 Servos Energized:**
   - Add a Feetech STS broadcast torque-disable helper (`WRITE_DATA 0x03`, reg `0x28 = 0x00`, ID `0xFE`) and send it on `Serial3` inside the `if (estop_active)` branch so Allosaurus, Utahraptor, and T-Rex knee/tail/neck servos safely go limp on E-stop. Add a unit test in `test_mit_can_and_gait.cpp`.

### P2 Findings (Non-Blocking Refinements): **4**
1. **`P2-1` (`teensy41_apex_theropod_controller.ino:173-183`) — `rot_xy_matrix` Rotation Order:** Switch from intrinsic `Rx·Ry` to extrinsic `Ry(pitch)·Rx(roll)` to eliminate the `1.11°` hip / `0.90°` knee IK divergence vs. `apex_biomechanics_v10.py`.
2. **`P2-2` (`teensy41_apex_theropod_controller.ino:1029-1033`) — IMU Fault Handling:** Treat `!imu.valid` after boot grace period as an E-stop fault (unless an explicit bench-test flag is enabled) so a disconnected BNO085 cannot silently disable `>22°` tilt protection.
3. **`P2-3` (`teensy41_apex_theropod_controller.ino:1039-1042`) — Species Max Jaw Angle:** Move `38.0°` jaw max into `SpeciesProfile` so Allosaurus's `48.0°` hatchet jaw maps across the full `1000–2000 us` PQ12-R stroke.
4. **`P2-4` (`idea-to-print/07_track/TRACKER.md`) — Coupon Registry Link:** Both `TRACKER.md` and `designs/INDEX.md` honestly mark all builds **`UNTESTED`** (`PASS`), but `TRACKER.md` should also link `outputs/spec_v010_coupons/coupon_v10_var{A,B,C}_*.stl` for `#006`, `#010`, and `#011`.

---

## 5. Mandatory Post-Loop Report (`AGENTS.md`)

- **What I Need / Wish I Had:**
  - Exact CubeMars AK60-6 hardware revision & KV rating ordered (standard V1.1/V3.0 `±45 rad/s, ±15 N·m` vs. KV80 `±65 rad/s, ±18 N·m`) to lock the final MIT CAN scaling constants.
  - Physical Bambu Lab P1S test-print photos and caliper measurements of `coupon_v10_varA_tight`, `varB_nominal`, and `varC_loose` with real 608-2RS, 6802-2RS, STS3250, and M3 heat-set inserts before any full chassis prints.
- **Anything Running Wrong or Out of Sync:**
  - `TRACKER.md` has not yet added links to the new `outputs/spec_v010_coupons/` files (still points to older `v18.2` / `v1.0` coupons for `#006/#010/#011`).
  - No cross-agent lane violations detected; all Producer files remain untouched by `critic_ralph`.
