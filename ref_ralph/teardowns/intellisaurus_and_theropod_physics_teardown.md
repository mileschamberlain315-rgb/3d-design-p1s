# Reference Tear-Down & Robotics Physics Research: `Intellisaurus` + Bipedal Theropod Biomechanics (*T. rex* vs. *Utahraptor* vs. *Allosaurus*)

- **Lane:** `ref_ralph/` (Reference Tear-Down & Robotics Physics Research — zero copied STLs; all CAD is 100% original parametric Python)
- **Cloned Repository:** `/Users/mileschamberlain/3d-design-p1s/external_refs/Intellisaurus` (from `https://github.com/JacquinBuchanan/Intellisaurus.git`)
- **Uploaded Video Inspected:** `media_1798766848070_d7ce8cc9.mov` (6 extracted frames `frame_00..05` showing seamless thick muscular *T. rex* neck & deep boxy-snouted head)

## 1. `Intellisaurus` Mechanical & Firmware Tear-Down (`external_refs/Intellisaurus/`)
- **Hardware Architecture:** Modular laser-cut spine plates (`Frame Plate 1..10`, `Left/Right Body Frame`, `Neck Holder Frame 1 & 2`) + 3D-printed geared leg joints (`Primary Gear` + `Secondary Gear` + `Washer`) + snap-on 3D-printed outer shells (`Head`, `Upper Body L/R`, `Tail 1..3`), `10× MG996R` + `1× MG90S`, `Arduino Nano` + `PCA9685` 16-ch PWM driver + `MPU6050` IMU + `2× 18650` + dual `5V 3A` regulators.
- **Key Transferable Engineering Lessons (`DinoWalk.ino`):**
  1. **Dual-Stage Serial Neck + Head Actuation (`NECK_WIRE=9` `±15°`, `HEAD_WIRE=10` `-22°..+12°`):** Separating neck base rotation from cranial pitch/yaw inside nested `Neck Holder Frame 1 & 2` gives expressive, natural head-look motion without fighting linkage geometry.
  2. **Anticipatory Weight-Shift + MPU6050 PID Balance (`Kp_LR=0.02, Kd_LR=0.17`, `FIRST_STEP_LEAN_ANGLE=12°`, `FIRST_STEP_TAIL_ANGLE=15°`, `FIRST_STEP_HEAD_ANGLE=15°`):** Shifting the tail and head laterally *before* lifting a stance foot keeps the Zero-Moment Point (ZMP) cleanly inside the stance foot polygon.
  3. **EEPROM Gear-Tooth Trim Calibration (`MotorBuildOffsets[10]`):** Accounts for `~7°` spline-tooth quantization on `25T`/`20T` servo horns.

## 2. Bipedal Theropod Robotics Physics & Weight-Moment Balance
- **See-Saw Mass-Moment Equilibrium (`COM` over Hip Acetabula):**
  $$\sum m_{\text{tail}} \cdot |x_{\text{tail}} - x_{\text{hip}}| \approx \sum m_{\text{anterior}} \cdot |x_{\text{anterior}} - x_{\text{hip}}|$$
  Keeping the longitudinal COM directly over the hip shaft (`|COM_x - hip_x| <= 12 mm`) minimizes continuous static hip holding torque and maximizes quasi-static & dynamic ZMP stability margins.
- **Dynamic Angular Momentum Regulation:** Active lateral tail wag (`opposite phase` to leg swing) cancels yaw angular momentum during bipedal strides (analogous to human arm swing), preventing yaw spin-out on slick floors.
- **Series Elastic & Torque Safety Rules:** Sizing hip servos `>= 2.0×–4.0×` peak dynamic load on dual-bearing steel dead-axles (`608ZZ` / `MR105ZZ` / `MR84ZZ`) protects gear trains from shock loads while elastic plantar toe bands store and release stride energy.

## 3. Comparative Paleontological Anatomy (3 Distinct Species Editions)

| Feature | `#006` *Tyrannosaurus rex* (`v17.0`) | `#010` *Utahraptor* (`v1.0`) | `#011` *Allosaurus* (`v1.0`) |
| :--- | :--- | :--- | :--- |
| **Skull Shape** | Massive, deep, wide-rear bone-crusher, broad blunt snout, thick D-shaped teeth, heavy brow bosses, binocular eyes | Sleek, elongated, lightweight dromaeosaurid predator skull, large fenestrae, sharp slicing teeth, binocular eyes | Narrower, lighter, deeper-arched kinetic skull, **paired lacrimal brow horns/crests**, wide-gape hatchet-bite jaw (`0°..48°`) |
| **Neck** | Short, thick, massive muscular arch flowing seamlessly into heavy skull (zero skinny gaps; nested 2-stage gimbal) | Longer, sleek, agile S-curved feathered-style neck (bilateral 2-axis gimbal) | Medium-long, muscular, flexible S-curved Jurassic predator neck (bilateral 2-axis gimbal) |
| **Forelimbs** | Tiny, robust **2-fingered** arms | **Long, powerful 3-fingered** grasping raptor arms with sharp curved claws | **Longer, heavily muscled 3-fingered** hooked forearms |
| **Feet & Claws** | Broad 3-toed traction feet (`45°` cam-slot lift + `±42°` curl) | **Signature raised hyper-extensible Digit II SICKLE CLAW (killing claw!)** + walking Digits III & IV | Agile 3-toed theropod traction feet (`45°` cam-slot lift + `±42°` curl) |
| **Tail** | Heavy, deep caudofemoralis muscular counterbalance tail | **Long, sleek, stiffened rod-tail** balance pole | Long, agile, flexible muscular tail |
