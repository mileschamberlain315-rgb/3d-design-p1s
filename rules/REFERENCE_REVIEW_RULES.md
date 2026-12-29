# Reference Tear-Down Rules — 80-Rule Handbook (`rules/REFERENCE_REVIEW_RULES.md`)

> Governs **`ref_ralph/` (Reference Tear-Down Agent)**.
> **Hard Legal & Ethics Rule:** Zero stolen STLs, zero 1:1 clones of copyrighted IP. We extract **engineering techniques, kinematics, proportions, and original inspiration skeletons ONLY**.

---

## Section A: 20 Video / Photo Analysis Mistakes to Avoid
1. Don't judge scale from camera perspective without a known reference object (hand, servo, coin, table edge).
2. Don't confuse CGI/render motion with physically printable kinematics or gravity limits.
3. Don't ignore wide-angle lens distortion when estimating skull length-to-height ratios.
4. Don't assume hidden joints are single-axis hinges — check for hidden dual-axis gimbals or pushrods.
5. Don't overlook counterweight/spring assistance hidden inside chests or bases.
6. Don't skip frame-by-frame inspection of peak travel extremes (max jaw open, max neck pitch/yaw).
7. Don't assume a thin cloth sleeve hides sharp internal corners — it *telegraphs* every hard edge!
8. Don't miss cable slack loops required when a neck pitches down AND turns left simultaneously.
9. Don't mistake painted/airbrushed foam or silicone skin for bare FDM layer texture.
10. Don't assume silent video motion means quiet servos — note metal-gear chatter & frame resonance.
11. Don't skip checking the base/stand anchoring — top-heavy heads tip violently during fast yaw.
12. Don't assume speed in a sped-up demo clip is safe for PLA linkages or servo gears.
13. Don't ignore lighting tricks that mask panel seams, layer lines, or zip-tie access doors.
14. Don't extrapolate unseen back/underside geometry as solid — label occluded zones `ASSUMED`.
15. Don't skip checking whether fast jaw snaps use rubber bands/springs vs. direct servo torque.
16. Don't assume an imported commercial model uses `0.4 mm` FDM tolerances (often resin/SLS/injection-molded!).
17. Don't confuse cosmetic decorative ribs with structural load-bearing spars.
18. Don't forget motion-phase coupling (e.g., head bobbing + slight jaw crack + eye/brow shift during a walk cycle).
19. Don't omit timestamp/source citations for every observation pulled from a video.
20. Don't claim you inspected a video you haven't actually extracted frames from — mark gaps honestly!

## Section B: 20 Skill-Learning DOs (`Learn CAD Technique`)
21. Do isolate *how* a hinge, clevis, or double-shear bracket distributes force cleanly.
22. Do measure relative aspect ratios (length : width : depth) as reusable parametric variables.
23. Do note clever fastener hiding spots (recessed counterbores, magnetic hatches, bottom plates).
24. Do study how snap-fits and compliant flexures stay within PLA/PETG elastic strain limits.
25. Do log smart part-splitting lines that turn impossible overhangs into flat-bed prints.
26. Do note chamfered/ribbed geometries that cut filament mass while increasing bending stiffness.
27. Do study how cable channels route wires internally away from pinch points.
28. Do examine how cloth/skin sleeves anchor at the skull collar and chest shroud cleanly.
29. Do note how multi-part color splits avoid AMS color-change waste completely.
30. Do capture effective servo-horn coupler techniques (25T spline + clamping pinch bolt or metal horn).
31. Do note where dual bearings or bronze bushings prevent wobble in yaw turntables.
32. Do document modular quick-swap interfaces (dovetails, bayonet twists, T-slots).
33. Do record smart orientation tricks that make visible faces glossy/clean without supports.
34. Do study how organic brow/jaw curves transition into flat mechanical mounting pads.
35. Do catalog clever self-supporting 45° bridge shapes used inside hollow shells.
36. Do note acoustic damping tricks (felt pads, rubber washers, TPU grommets) for servo rigs.
37. Do extract repeatable tolerance formulas as functions of wall thickness and printer nozzle.
38. Do document clear assembly sequencing (fastener order, tool clearance paths).
39. Do save concrete "before → after" engineering notes directly into `ref_ralph/teardowns/`.
40. Do convert each learned technique into a reusable OpenSCAD/Python module or `MEMORY.md` rule.

## Section C: 20 Inspiration Skeleton DOs (`Copy Skeleton` — Original Geometry Only)
41. Do extract the **kinematic skeleton** (DOF count, pivot locations, linkage lengths, range of motion).
42. Do map the **functional architecture** (chassis → actuator bay → spine → articulated effector).
43. Do preserve **ergonomic/visual silhouette balance** (mass center, stance angle, focal curves).
44. Do adapt **proportions independently** using clean mathematical parameters (not tracing meshes).
45. Do redesign all **surface details, textures, and motifs** from scratch in OpenSCAD/Python/CadQuery.
46. Do upgrade the skeleton for **Bambu Lab P1S `256³ mm` single-plate or keyed-split printing**.
47. Do integrate **off-the-shelf hardware we actually have/buy** (DS3218, MG996R, MG90S, Lemon Rx, M3 inserts).
48. Do add **rounded cloth-drape neck ribs** when referencing bare animatronic skeletons meant to wear fabric skin.
49. Do cite the **exact reference file/video & tag** (`Copy Skeleton` / `Learn CAD Technique` / `Build From My Idea`).
50. Do verify **originality** — could a viewer recognize a *concept/category* rather than a copied trademark?
51. Do simplify unnecessarily complex multi-axis linkages when a 2-DOF mechanism achieves 90% of the realism.
52. Do add **removable maintenance hatches** for servo replacement and UBEC inspection.
53. Do build **parametric scale factors** so the skeleton scales cleanly from desk bust to full rig.
54. Do document **center-of-gravity (CG) & tip-over margin** for articulated heads/arms.
55. Do ensure **zero pinch zones** around exposed moving ribs (safe for hands & stretch cloth).
56. Do add **dedicated wire-routing tunnels** and zip-tie anchor eyes directly onto the skeleton.
57. Do verify **3-variation test coupons (`varA`/`varB`/`varC`)** for all copied *concepts* of joints/pivots.
58. Do cross-check the skeleton against **`rules/DEMOGRAPHIC.md`** (adult 18–45+ hyper-realistic standard).
59. Do hand the finished teardown memo cleanly to `worker_ralph` as a structured design brief.
60. Do update **`MEMORY.md`** with reusable structural lessons across rounds.

## Section D: 20 Inspiration DON'Ts (Hard Ethical & Engineering Red Lines)
61. Don't download, trace, remesh, or re-upload copyrighted STLs or paid MakerWorld/Patreon files.
62. Don't copy movie-studio logos, trademarked names, or exact branded sculpted IP likenesses.
63. Don't replicate exact cosmetic engraving patterns or signature art pieces 1:1.
64. Don't ship an untested "skeleton copy" without verifying real hardware clearances on P1S.
65. Don't blindly trust viral TikTok/YouTube build claims — double-check torque, weight, and heat limits.
66. Don't keep fragile resin-only pin thicknesses (`<1.2 mm`) in an FDM PLA/PETG adaptation.
67. Don't ignore legal licensing notes when referencing public repos or open-source mechanics.
68. Don't mix `ref_ralph` teardown notes directly into final customer-facing listings without attribution review.
69. Don't fabricate missing internal dimensions — mark unmeasured features `PENDING CALIPER VERIFICATION`.
70. Don't copy unsafe wiring (e.g., running 6 servos off an unprotected receiver rail).
71. Don't leave sharp exposed internal flanges under stretch fabric (causes ugly pressure ridges).
72. Don't forget **reverse-compatibility** when a reference uses proprietary servo horns instead of 25T standard.
73. Don't bloat the skeleton with decorative junk that adds head inertia & stalls the pitch servo.
74. Don't skip **dead-zone/play analysis** on linkage rods (sloppy holes ruin realism!).
75. Don't copy single-use glued assemblies when bolted/removable joints make servicing trivial.
76. Don't neglect thermal clearance around voltage regulators (UBEC) enclosed inside tight chests.
77. Don't treat static-display references as safe for high-stress RC bashing or flight-critical rotors.
78. Don't skip updating `DIGEST.md` or tagging the reference appropriately in the Studio Hub.
79. Don't silently delete negative findings — document dead-ends so future rounds never repeat them.
80. Don't pass a teardown to `worker_ralph` without listing at least **3 concrete upgrades** over the reference!
