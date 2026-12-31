# Design #006 — Walking T-Rex Mech (`v13.1` True 2-Piece Physical Waist-Swivel)

- **ID:** `006_walking_trex_mech` *(parent spec: [`006_animatronic_trex_dx8.md`](./006_animatronic_trex_dx8.md); prior build guide: [`006_trex_v12_0_complete_build_guide.md`](./006_trex_v12_0_complete_build_guide.md))*
- **Version:** `v13.1` (`outputs/trex_v13_1_true_swivel/`) | **Stage:** `04_test_print` | **Print Status:** **`UNTESTED`** *(never `SHIP` without physical P1S print logged in [`idea-to-print/07_track/TRACKER.md`](../idea-to-print/07_track/TRACKER.md))*
- **Verified Telemetry Source:** [`outputs/trex_v13_1_true_swivel/metrics.json`](../outputs/trex_v13_1_true_swivel/metrics.json) (`product_studio/app/dfm_engine.py`, PLA, 3 walls, 15% infill, reloaded STLs)
- **Self-Improving Loop History:** `v13.0` → Independent Critic [`68.5 / 100 FAIL`](../critic_ralph/reviews/006_trex_v13_0_functional_swivel_critic.md) (1-piece fused brick chassis, `425.26 mm³` Run arm-vs-leg collision, 3 DFM failures, skinny `6.4 mm` calves, pancake heel puck, duplicate jaw bay) → **`v13.1` full physical rebuild passing ALL `SPEC v004` gates**.

---

## `v13.1` True 2-Piece Physical Waist-Swivel + Coaxial Servos + Sculpted 3D Feet + Cloth-Ready Legs

### Verified Key Metrics (`outputs/trex_v13_1_true_swivel/metrics.json`)
- **Mass & Print Time:** **`737.81 g`** polymer (`0.0 g` drift) + `320.40 g` RC hardware = **`1,058.21 g`** RC-loaded · **`43.27 h`** total across `15` P1S plates (`52` watertight shells, `0` sealed voids, `0` floating parts, all `≤ 207.7 mm` safe `240 mm` margin).
- **Assembled Envelope:** **`711.3 × 156.1 × 244.0 mm`** (`127,898` tris).
- **100% Support-Free P1S DFM:** **`15 / 15` plates @ `100.0%` DFM**, **`max_oh45 = 9.13%`** (`11_tail_segments`), `min_component_bed = 174.6 mm²` (`09_c07arex_linkages_plate`).
- **Zero Collisions (Cutters + Assembled Walk & Run):** Negative-cutter overlap **`0.000000 mm³`**, 7-phase assembled **Walk `0.000000 mm³`** (`0` hits) & **Run `0.000000 mm³`** (`0` hits), `max_linkage_closure_err = 0.0 mm`.
- **Through-Bores:** **`48 / 48` (`100.0%`)** raycast-OPEN bores (including arm shoulder `M3` bore).
- **Dual-Gait Bipedal Stability (`20/20` STABLE in BOTH Walk & Run):**
  - **Walk:** `20/20` polymer (`min +6.66 mm`, mean `+23.65 mm`) & **`20/20` RC-loaded (`min +6.54 mm`, mean `+22.65 mm`)**, `72.0 mm` p2p stride (`69.23 mm` stance sweep, `[-4.62, -4.61] mm/f` forward verified), `28.37 mm` swing lift, `10/24` double-support, **`14.92°` p2p waist yaw (`±7.5°`)**, `+2.34°` mean skull pitch (`0.91°` p2p, `3.0 mm` Z-bob).
  - **Run:** `20/20` polymer (`min +6.43 mm`, mean `+23.10 mm`) & **`20/20` RC-loaded (`min +4.54 mm`, mean `+22.47 mm`)**, `75.0 mm` p2p stride (`69.44 mm` stance sweep, `[-5.79, -5.78] mm/f` forward verified, `0.0 mm` stance air), `37.49 mm` swing lift, **`22.88°` p2p waist yaw (`±11.5°`)**, `20.0°` p2p forearm sway, `+2.94°` mean skull pitch.

### Mechanical & Sculpting Upgrades in `v13.1`
1. **True 2-Piece Physical Waist-Swivel Chassis (`trex_v13_1_04_chassis_core.stl` — `2` components, `195.08 g`, `8.24%` OH45, `1,224.5 mm²` min bed):**
   - Physically split into **`04a_pelvis_core`** + **`04b_thorax_swivel_core`** around `X = +18.0 mm`.
   - **Dual-Shear Load Isolation:** Coaxial vertical `MG996R` (`body [8.0, 0.0, 10.0]`) drives upper `25T` horn pocket on `04b` (`Z = +37.5..+43.5 mm`) paired with a coaxial lower `608ZZ` + `M4` thrust pivot (`04a` `Z = -21.5..-14.5` / `04b` `Z = -28.5..-23.0 mm`) so pitch/radial loads bypass servo gears.
   - **Integral Neck Clevis Ears:** Built directly onto `04b_thorax_swivel_core` (`X = +68.0..+84.5 mm`, `M3.5` open bore, `0.0 mm` gap to `neck_0`).
2. **Coaxial Direct-Drive Hips & Single Jaw Servo Bay (Zero Ghost Bays):**
   - L/R `DS3218MG` hip servos (`body [-22.0, ±21.8, -6.0]`) place output splines coaxially at **`X = -12.0, Y = ±24.0, Z = -6.0 mm`** (`0.0 mm` fore-aft gap).
   - **Stepped Coaxial Hip Drive Couplers (`13_hip_drive_couplers.stl`, `3.48 g`, `2.69%` OH45):** `Ø6.2 mm` `25T` spline bore stepping to `Ø8.1 mm` D-flat keyed hip axle + radial `M3` grub-screw bore (`|Y| = 26.25 mm`), paired with flush `608ZZ` bearing retainer caps (`14_hip_bearing_caps.stl`, `5.76 g`, `0.00%` OH45).
   - **Single Direct-Drive `MG90S` Jaw Servo Bay:** Located exclusively inside `01_skull_upper` cranium (`X = -4.0, Z = +28.5` local coords); duplicate chassis ghost bay deleted.
3. **Seamless Sculpted 3D Feet (`10_feet_pair.stl`, `50.85 g`, `2.97%` OH45, `1,246.6 mm²` min bed):** Continuous sloped dorsal metatarsal instep enveloping ankle clevis ears, narrowed knuckle seam, and blended hallux dewclaw.
4. **Beefy Cloth-Ready Lower Legs & Torso Clamshells:**
   - `08_tibia_metatarsus_pair.stl` widened from `6.4 mm` blades to **`15.7 mm` thick** contoured anatomical calf/metatarsus shells (`25.50 g`, `0.00%` OH45, `788.3 mm²` min bed) for snag-free stretch-cloth draping.
   - `05_torso_clamshells_L_R.stl` flanged to **`349.6 mm²` min bed** and **`5.65%` OH45** (`40.56 g`); `06_forearms_pair.stl` re-mounted to clear femur/knee bellcranks at `0.000000 mm³` collision in both Walk & Run (`5.80 g`, `0.00%` OH45).

### 15-Plate P1S Print Table (`outputs/trex_v13_1_true_swivel/`)
| Plate File | Comps | BBox (`mm`) | Mass (`g`) | Time (`h`) | `OH45` | Min Bed (`mm²`) | DFM |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | :---: |
| `trex_v13_1_00_coupon_varABC.stl` | 1 | `96.0 × 36.0 × 18.0` | `17.26` | `1.03` | `0.76%` | `3456.0` | `100.0%` |
| `trex_v13_1_01_skull_upper.stl` | 1 | `61.1 × 84.5 × 124.0` | `71.61` | `4.48` | `4.87%` | `1713.0` | `100.0%` |
| `trex_v13_1_02_jaw_lower.stl` | 1 | `113.9 × 61.7 × 24.1` | `28.13` | `1.66` | `8.36%` | `2706.0` | `100.0%` |
| `trex_v13_1_03_neck_pack.stl` | 4 | `56.8 × 143.3 × 78.7` | `65.39` | `3.95` | `8.62%` | `220.9` | `100.0%` |
| `trex_v13_1_04_chassis_core.stl` *(04a+04b)* | 2 | `207.7 × 84.0 × 97.5` | `195.08` | `11.24` | `8.24%` | `1224.5` | `100.0%` |
| `trex_v13_1_05_torso_clamshells_L_R.stl` | 2 | `156.0 × 49.7 × 53.0` | `40.56` | `2.47` | `5.65%` | `349.6` | `100.0%` |
| `trex_v13_1_06_forearms_pair.stl` | 2 | `87.5 × 49.2 × 7.0` | `5.80` | `0.35` | `0.00%` | `605.6` | `100.0%` |
| `trex_v13_1_07_thighs_pair.stl` | 2 | `131.7 × 89.6 × 15.0` | `46.95` | `2.67` | `4.05%` | `3743.9` | `100.0%` |
| `trex_v13_1_08_tibia_metatarsus_pair.stl` | 4 | `111.3 × 139.6 × 15.7` | `25.50` | `1.48` | `0.00%` | `788.3` | `100.0%` |
| `trex_v13_1_09_c07arex_linkages_plate.stl` | 13 | `186.9 × 141.1 × 5.0` | `24.90` | `1.40` | `0.00%` | `174.6` | `100.0%` |
| `trex_v13_1_10_feet_pair.stl` | 4 | `132.7 × 123.6 × 35.0` | `50.85` | `2.97` | `2.97%` | `1246.6` | `100.0%` |
| `trex_v13_1_11_tail_segments.stl` | 11 | `195.0 × 154.8 × 49.8` | `129.75` | `7.42` | `9.13%` | `184.2` | `100.0%` |
| `trex_v13_1_12_belly_tray.stl` | 1 | `76.0 × 58.0 × 20.0` | `26.79` | `1.57` | `0.00%` | `4373.3` | `100.0%` |
| `trex_v13_1_13_hip_drive_couplers.stl` | 2 | `46.8 × 18.4 × 9.0` | `3.48` | `0.23` | `2.69%` | `208.8` | `100.0%` |
| `trex_v13_1_14_hip_bearing_caps.stl` | 2 | `68.4 × 29.2 × 7.2` | `5.76` | `0.35` | `0.00%` | `410.7` | `100.0%` |
| **TOTAL (`15 / 15` Support-Free)** | **52** | **All `≤ 207.7 mm`** | **`737.81 g`** | **`43.27 h`** | **Max `9.13%`** | **Min `174.6`** | **`15/15` ✅** |
