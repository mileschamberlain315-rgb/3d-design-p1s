# Bambu Lab P1S Printing Rules & Testing Laws (`rules/PRINTING_RULES.md`)

> Mandatory shop floor rules: **4 Core Print-Testing Laws + 30 DOs + 30 DON'Ts**.

## The 4 Core Print-Testing Laws
1. **Cut Waste & Orient First:** Before hitting Print, optimize part orientation to minimize supports, hide Z-seams, align layer lines *perpendicular* to bending stress, and place the flattest face on the textured PEI bed.
2. **Draft Fast Before Final Quality:** Always validate fit, clearances, and servo/screw holes at **`0.24–0.28 mm` Draft (2 walls, 10% gyroid)** before committing hours and filament to **`0.12–0.16 mm` Fine**.
3. **Check Against `reference_inputs/` & `TRACKER.md`:** Log every real print result (material, temp, fit delta in mm, photos, failures) in `idea-to-print/07_track/TRACKER.md` and drop failure photos in `reference_inputs/failed_prints/` so `MEMORY.md` and `critic_ralph` learn from physical reality.
4. **The 3-Variation Test Print Rule (`varA`, `varB`, `varC`):** For any critical fit, bearing pocket, snap-fit, servo horn, or cloth-drape rib interface, print a **tiny 3-variation coupon plate** in one fast run instead of guessing and reprinting the whole model:
   - **`varA` (Tight / Baseline):** Nominal CAD clearance (e.g., `0.15–0.20 mm` radial gap)
   - **`varB` (Nominal / Recommended):** Target clearance (e.g., `0.25–0.30 mm` radial gap)
   - **`varC` (Loose / Moving):** Generous clearance (e.g., `0.35–0.45 mm` radial gap)

---

## 30 DOs on the Bambu Lab P1S
1. **DO** verify every mesh is watertight and 2-manifold (`trimesh`/`manifold3d`) before slicing.
2. **DO** design minimum structural wall thickness **≥2.0 mm** (5 perimeters at `0.4 mm` nozzle).
3. **DO** specify all dimensions in real **millimeters (`mm`)** grounded in calipers or datasheets.
4. **DO** keep single parts within **256×256×256 mm** (or split cleanly with keyed pegs/dowels).
5. **DO** include a genuinely **flat base surface** for reliable Textured PEI first-layer adhesion.
6. **DO** keep unsupported overhangs **≤45°** from vertical (or use chamfered self-supporting arches).
7. **DO** add **0.5–2.0 mm fillets/chamfers** at internal stress corners to eliminate notch cracking.
8. **DO** orient bending/load paths along XY continuous extrusion lines, never pure Z-interlayer tension.
9. **DO** use **Gyroid** or **Cubic** infill for isotropic strength (avoid Grid infill — nozzle rubs intersections).
10. **DO** use **`0.2 mm`** snug-fit clearance for press-fit/peg joints and **`0.3–0.4 mm`** for moving/hinge joints.
11. **DO** print a **small fit-test coupon (`varA`/`varB`/`varC`)** before launching a >3-hour hero print.
12. **DO** align **Z-seam** to *Back* or *Sharpest Corner* (or manual seam painting away from hero faces).
13. **DO** keep **top glass lid propped / door cracked** when printing PLA to prevent heat creep clogs.
14. **DO** keep **door & top glass fully closed** (and bed preheated 10 min) when printing ABS/ASA.
15. **DO** use **White Support PLA** *strictly* as the **support interface** (`0 mm` top Z-distance, 2–3 layers).
16. **DO** increase **Orange → White** AMS flush volume (`~500–600 mm³`) so white parts stay crisp white.
17. **DO** export multi-color / multi-part plates as **`.3MF`** to preserve Bambu Studio painting & modifiers.
18. **DO** use **brass heat-set inserts** (M2/M3/M4) or **metal screws + locknuts** at repeated-wear joints.
19. **DO** add **teardrop profiles** on horizontal screw/pivot holes `>6 mm` so top arches print cleanly.
20. **DO** use **mouse-ear brims** or outer brims (`5 mm`) on tall/narrow or sharp-cornered parts.
21. **DO** dry **PETG/TPU/Support PLA** before precision prints (wet filament ruins overhangs & tolerances).
22. **DO** wash Textured PEI plate with **warm water & dish soap** when adhesion fades (no oily fingers).
23. **DO** use **variable layer height** on curved organic surfaces (like T-Rex skull brow ridges & neck ribs).
24. **DO** separate mechanical/load-bearing parts (e.g., **PETG/ABS**) from cosmetic shells (**PLA**).
25. **DO** document **estimated print time, filament grams, support type, layer height, walls, infill** on every spec.
26. **DO** include **multi-angle rendered previews** (iso, front, side, cross-section) before calling a design ready.
27. **DO** add **drainage/assembly access slots** for screwdriver clearance and servo wire routing.
28. **DO** add **strain-relief zip-tie loops** near every moving servo cable exit.
29. **DO** check **1st-layer camera preview** after 5 minutes on every long print.
30. **DO** log every print outcome honestly in `idea-to-print/07_track/TRACKER.md` — including failures!

## 30 DON'Ts on the Bambu Lab P1S
1. **DON'T** print **PLA** with the enclosure sealed tight on hot days or long prints (heat creep jam!).
2. **DON'T** feed **TPU** through the AMS (jams the feeder/PTFE tubes — external spool only!).
3. **DON'T** print **CF/GF/glow/marble abrasive filaments** through the stock **stainless `0.4 mm` nozzle**.
4. **DON'T** print **structural parts** out of **White Support PLA** (zero interlayer toughness!).
5. **DON'T** use **Grid infill** on fast P1S speeds (nozzle impacts crossing lines → knocks parts loose).
6. **DON'T** design **trapped supports** inside hollow skulls, blind cavities, or closed rib tunnels.
7. **DON'T** leave **floating overhangs** >45° without supports or redesigning the angle.
8. **DON'T** rely on **single-wall (`0.4 mm`)** shells for functional, collectible, or RC parts.
9. **DON'T** print **sharp 90° inner corners** at servo arms or load brackets (stress riser → snaps!).
10. **DON'T** thread machine screws directly into bare PLA for joints that get disassembled repeatedly.
11. **DON'T** use **zero clearance** (`0.0 mm`) on mating pegs, hinges, or servo pockets.
12. **DON'T** print a **6-hour full assembly** before testing a 15-minute `varA`/`varB`/`varC` fit coupon.
13. **DON'T** leave **random Z-seams** scattered across smooth organic curves or visible skull faces.
14. **DON'T** print **10+ tiny color swaps per layer** (massive AMS purge poop & weak interfaces).
15. **DON'T** mix **Orange + White** without checking flush volume (causes salmon/peach color bleed).
16. **DON'T** put **PLA parts** inside hot cars, ski roof racks, or direct summer sun (warps at ~55 °C!).
17. **DON'T** print **high-RPM flight-critical RC rotors** or load-bearing structural aircraft spars.
18. **DON'T** skip **cleaning the build plate** after touching it with bare hands.
19. **DON'T** forget **chamfered elephant-foot compensation** (`0.15–0.2 mm`) on base-contacting fit joints.
20. **DON'T** run **servo wires directly over sharp printed edges** without a rounded grommet/fillet.
21. **DON'T** power **multiple high-torque servos (DS3218/MG996R)** directly from the receiver's tiny USB/logic regulator without a **5V/6V 5A UBEC**.
22. **DON'T** forget **mechanical hard-stops / travel limits** so servos can't stall against a printed rib.
23. **DON'T** export **non-manifold/open-edge STLs** without running `trimesh`/`manifold3d` validation.
24. **DON'T** hide **untested assumptions** — label every unprinted CAD revision `UNTESTED` honestly.
25. **DON'T** guess **hardware dimensions** (servos, receivers, bearings, screws) from memory — cite datasheets or calipers.
26. **DON'T** design **cloth-drape neck ribs with sharp edges or jagged tips** (snags/tears fabric & creates fake creases!).
27. **DON'T** print **tiny fragile pins vertically** in pure Z-tension (snap immediately — print pins flat or use steel rod/screw!).
28. **DON'T** skip **cooling-fan overrides** on small thin tips (causes blobby curling).
29. **DON'T** commit **unverified or stolen STLs** marked for commercial resale.
30. **DON'T** overwrite **working checkpoints** without versioning & documenting the parameter diff!
