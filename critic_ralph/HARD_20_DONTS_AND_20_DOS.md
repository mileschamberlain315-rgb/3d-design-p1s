# Hard 20 Don'ts & 20 Do's — Pre-Print Gate (`critic_ralph/HARD_20_DONTS_AND_20_DOS.md`)

> **MANDATORY GATE:** Every design audited by `critic_ralph` MUST be checked line-by-line against ALL 20 Don'ts and ALL 20 Do's below. Any **CRITICAL FAIL** blocks `SHIP` verdict regardless of the 200-rule score.

## The Hard 20 Don'ts (Must Be 0 Fails)
- [ ] **DN-01:** Non-watertight / open-edge / non-manifold mesh.
- [ ] **DN-02:** Structural wall thinner than `2.0 mm` (exceptions: micro-ring filigree ≥1.0 mm metal cast / ≥1.6 mm PLA fit-test).
- [ ] **DN-03:** Missing real millimeter (`mm`) dimensions.
- [ ] **DN-04:** Single part exceeds `256 × 256 × 256 mm` with no keyed split.
- [ ] **DN-05:** No flat base surface for Textured PEI first-layer adhesion.
- [ ] **DN-06:** Unsupported overhangs `>45°` with no support/chamfer plan.
- [ ] **DN-07:** Trapped, unremovable supports inside blind cavities or hollow shells.
- [ ] **DN-08:** Zero clearance (`0.0 mm`) on mating pegs, hinges, or servo pockets.
- [ ] **DN-09:** Skipping a small fit test (`varA`/`varB`/`varC`) before a >3-hour print.
- [ ] **DN-10:** Sharp `90°` internal stress corners on load-bearing brackets/arms.
- [ ] **DN-11:** Visible random Z-seams across hero/smooth organic faces.
- [ ] **DN-12:** More than 4 AMS colors or chaotic tiny color swaps per layer.
- [ ] **DN-13:** Multi-color plate exported ONLY as monochrome `.STL` instead of `.3MF`.
- [ ] **DN-14:** Guessed hardware/servo/ring dimensions with zero datasheet or caliper citation.
- [ ] **DN-15:** Bare PLA threads used for repeated-wear mechanical joints (no brass insert/locknut).
- [ ] **DN-16:** PLA assigned to hot-car, direct-sun, or high-load outdoor mounts (needs PETG/ABS/ASA).
- [ ] **DN-17:** Missing print time, filament grams, support type, or slicer settings.
- [ ] **DN-18:** Zero multi-angle previews / cross-section check performed.
- [ ] **DN-19:** Hiding untested assumptions or falsely claiming `TESTED` / `SHIP` without a real print.
- [ ] **DN-20:** Stolen STL, copyrighted IP/logo, safety-critical/high-RPM rotor, or sharp snags under cloth skin.

## The Hard 20 Do's (All Checked Before Final Print)
- [ ] **DO-01:** Watertight 2-manifold mesh verified (`trimesh` / `manifold3d`).
- [ ] **DO-02:** Structural walls `≥2.0 mm` (5 perimeters at `0.4 mm` nozzle).
- [ ] **DO-03:** Real `mm` dimensions verified against datasheets/calipers.
- [ ] **DO-04:** Every printable part `≤256×256×256 mm` (or split cleanly with keyed pegs).
- [ ] **DO-05:** Clean flat base surface + `0.15–0.2 mm` elephant-foot chamfer.
- [ ] **DO-06:** Overhangs `≤45°` (teardrop horizontal holes `>6 mm`).
- [ ] **DO-07:** Zero trapped supports; Support PLA used *strictly* as interface layer.
- [ ] **DO-08:** Clearances: `0.2 mm` snug fit / `0.3–0.4 mm` moving/hinge joint.
- [ ] **DO-09:** Small `varA`/`varB`/`varC` fit-test coupon plate included & ready first.
- [ ] **DO-10:** Fillets (`0.5–2.0 mm`) at all internal stress corners.
- [ ] **DO-11:** Z-seams hidden to back/sharpest corner away from hero faces.
- [ ] **DO-12:** ≤4 AMS colors grouped in large zones (Orange → White flush tuned `500–600 mm³`).
- [ ] **DO-13:** Multi-color plates exported/configured as `.3MF` in Bambu Studio.
- [ ] **DO-14:** Exact datasheet/caliper sizes cited (`DS3218`, `MG996R`, `MG90S`, `Lemon Rx`, `AR620`, ASTM rings).
- [ ] **DO-15:** Metal screws + locknuts or brass heat-set inserts at repeated-wear joints.
- [ ] **DO-16:** Right material for job (PLA looks/display, PETG toughness, ABS/ASA heat/UV).
- [ ] **DO-17:** Print time, filament (`g`), supports, layer height, walls, Gyroid infill & lid state stated.
- [ ] **DO-18:** Multi-angle previews (iso, front, side, top, section) inspected.
- [ ] **DO-19:** Honest version, changelog & `UNTESTED` status label until printed.
- [ ] **DO-20:** Original design/template + rounded smooth ribs where stretch cloth drapes.
