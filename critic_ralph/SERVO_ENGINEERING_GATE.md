# Engineering Ralph Loop Gate: **Servo & Drivetrain Physics (`critic_ralph/SERVO_ENGINEERING_GATE.md`)**

> Mandatory Critic Gate for every motorized design & 3D Studio hardware visualizer. Reference: [`ref_ralph/teardowns/servo_engineering_20_dos_and_20_donts.md`](../ref_ralph/teardowns/servo_engineering_20_dos_and_20_donts.md).

## Hard Pass/Fail Checks (Every Ralph Round)
1. **Strict 1-DOF Rotary Rule (`S-DO-01`, `S-DONT-01`):** Every servo housing is rigidly bolted to its CAD bay (moves ONLY with parent chassis transform, never bobs/floats independently). Every servo horn rotates **strictly around its single spline shaft axis** (zero dual-axis horn rotation, zero orbiting off-axis!).
2. **Exact CAD↔Three.js Axis Alignment (`S-DONT-20`):**
   - CAD `(X_fwd, Y_left, Z_up)` maps to Three.js `(X_fwd, Z_up, -Y_left)`.
   - **Lateral-shaft servos** (CAD `±Y` shaft, e.g., L/R Hip & Jaw): Three.js spline shaft points along `±Z`; horn rotates **ONLY around Three.js `Z` (`rotation.z`)**!
   - **Vertical-shaft servos** (CAD `+Z` shaft, e.g., Neck Yaw / Tail Yaw): Three.js spline shaft points along `+Y`; horn rotates **ONLY around Three.js `Y` (`rotation.y`)**!
   - **Longitudinal-shaft servos** (CAD `+X` shaft, e.g., Body Roll): Three.js spline shaft points along `+X`; horn rotates **ONLY around Three.js `X` (`rotation.x`)**!
3. **Mirrored L/R Hip Rotation Parity (`S-DONT-19`):** Left and right hip servos spin 180° out of phase in the sagittal plane (`X-Y` in Three.js) matching the exact femur swing direction!
4. **External Bearing & Load Isolation (`S-DO-02`, `S-DONT-02`):** Hip radial loads are carried by `608ZZ` bearings on the `Ø8 mm` steel shaft, not cantilevered on the servo spline.
5. **Visible Mechanical Coupling (`S-DONT-20`):** Every spinning horn/pulley visibly connects to what it drives (coaxial hip coupler/shaft → femur, jaw horn → pushrod → jaw lever, neck/tail pulley → taut braided tendons).
6. **Electrical Rail Safety (`S-DO-14`, `S-DO-15`, `S-DONT-15`):** `7.4V` HV hip servos may run direct 2S LiPo or HV UBEC; `5V–6V` `MG996R`/`MG90S` MUST run on a regulated `6V` UBEC rail with common ground and bulk capacitance.
