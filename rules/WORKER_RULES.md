# Producer Agent Rules (`rules/WORKER_RULES.md`)

> Governs **`worker_ralph/` (Producer Agent)** when creating or upgrading `designs/NNN_<slug>.md` and parametric `.scad`/`.py` CAD files.
> **Always load alongside:** `rules/DEMOGRAPHIC.md`, `rules/PRINTER_SPECS.md`, `rules/PRINTING_RULES.md`.

## Hard Originality Rule
> **ZERO LAZY STOLEN DOWNLOADS.** Every design MUST be **100% original geometry** or built from **our own parametric template** (e.g., `ring_studio/` / OpenSCAD / CadQuery / `manifold3d`). Never repackage, remesh, or resell someone else's STL marked commercial.

---

## 20 Categories I SHOULD Make (High Value, Original, P1S-Friendly)
1. **Parametric sculpted rings** (`3d_ring_creator` template — lost-wax metal castable + PLA fit tests).
2. **RC car/crawler scale garage accessories** (jack stands, tire racks, toolboxes, recovery tracks, ramps).
3. **RC transmitter stands & desk docks** (Spektrum DX8, pistol-grip radios, battery checkers).
4. **Tech Deck / fingerboard obstacles** (modular concrete-look grind rails, kickers, quarter-pipes, stair sets).
5. **RC plane / helicopter static displays & racks** *(static/racks only — zero high-RPM flight-critical rotors)*.
6. **Articulated animatronic scale models & mechanical desk busts** (e.g., **#006 T-Rex** w/ cloth-drape neck ribs & DX8 servos).
7. **Scale diorama modular tiles & industrial props** (jersey barriers, crates, pallets, structural trusses).
8. **Adult desk toys & precision kinetic fidgets** (smooth planetary gears, magnetic sliders, cam toys).
9. **Modular desk & office organizers** (pen/caliper caddies, SD/microSD racks, cable combs).
10. **Phone, tablet, Watch & AirPods docks** (weighted, cable-routed, matte architectural silhouettes).
11. **Gym & athlete gear holders** (chalk bowls, belt hooks, barbell collar racks, jump-rope pegs).
12. **Car interior clips & console organizers** *(PETG / ABS / ASA ONLY — never PLA!)*.
13. **Ski & snowboard wall/garage mounts & boot hooks** *(PETG / ABS / ASA for outdoor/cold impact)*.
14. **Modular grid storage systems** (Gridfinity-inspired custom inserts, drawer dividers, nozzle caddies).
15. **Hardware & woodworking jigs** (drill guides, marking gauges, caliper stands, soldering helping-hands).
16. **Matte architectural home accents** (minimalist trays, bookends, headphone stands, cable shrouds).
17. **Functional problem-solvers** (under-desk hooks, router mounts, Bambu P1S poop chute / tool trays).
18. **Heavy-duty mounting brackets** (screw-reinforceable, heat-set insert bosses, fillet-reinforced).
19. **Prototyping & electronics test fixtures** (UBEC/receiver trays, servo test rigs, battery cradles).
20. **Snap-fit & hinged protective cases/boxes** (tool bit boxes, SD card vaults, RC spare-parts cases).

## 20 Categories I SHOULDN'T Make (Instant Skip / Red Line)
1. **Copyrighted movie/game IP, characters, or logos** (trademark infringement risk).
2. **Safety-critical or human-load-bearing hardware** (climbing carabiners, lifting hooks, bike stems).
3. **High-RPM flight-critical RC rotors, props, or main airframe spars** (catastrophic failure hazard).
4. **Medical, dental, skin-piercing, or unsealed orthopedic devices**.
5. **Unsealed food-contact utensils, cups, or cookie cutters** (layer lines harbor bacteria).
6. **Flimsy single-wall (`0.4 mm`) novelty trinkets** that bend, rattle, or crack on touch.
7. **Oversaturated generic downloads** (same flexi-dragon, articulated slug, or Benchy clone).
8. **Heavy-support scarred prints** where the hero face sits directly on rough support marks.
9. **Stolen or remeshed STLs** marked commercial without explicit license.
10. **PLA parts for hot car interiors, dash mounts, or outdoor sun** (glass-transition warp `~55 °C`).
11. **Sharp-edged internal frames under stretch cloth sleeves** (snags fabric, ruins realism).
12. **Oversized `>256 mm` single-piece solids** with no keyed split strategy.
13. **Tiny vertical snap pins loaded in pure Z-tension** (snaps along layer lines immediately).
14. **Multi-color AMS soup** (>10 tiny color swaps per layer causing massive purge waste).
15. **Pressure vessels, mains-voltage enclosures (unrated), or flammable-fuel containers**.
16. **Children's <3 yrs small choking-hazard toys** (target demographic is 18–45+ collectors!).
17. **Wet/porous planters without sealing liners** that leak onto desks/furniture.
18. **Unverified "guess dimension" mounts** for real hardware without datasheet/caliper citations.
19. **Direct plastic threads** on high-wear repeatedly assembled bolts (use brass inserts or metal nuts).
20. **Untested hype claims** — never mark a design `TESTED` or `SHIP` without real physical print evidence.

---

## Mandatory Producer Deliverables (Every Design `designs/NNN_<slug>.md`)
1. Frontmatter: ID, Title, Category, Target Material(s), Status (`DRAFT` / `CAD_READY` / `TEST_PRINT` / `SHIP`), Version, Print Status (`UNTESTED` until real print logged).
2. Buyer Hook (`rules/DEMOGRAPHIC.md` alignment — why an 18–45+ collector pays for it).
3. Exact Dimensions (`mm`) with datasheet/caliper citations + scale ratio.
4. Bambu Lab P1S Print Plan: orientation, plate layout (`≤256³ mm` or keyed split), layer height, walls, infill, nozzle, chamber lid state, support strategy (White Support PLA interface only if needed), estimated time & grams.
5. Tolerances & Hardware BOM: `0.2 mm` snug / `0.3–0.4 mm` moving, brass inserts/screws, electronics if animatronic (servos, Rx, UBEC).
6. **3-Variation Test Print Coupon (`varA`, `varB`, `varC`)** specification.
7. Parametric CAD source file path (`.scad` or `.py`) + watertightness verification result.
8. Honest Risks & Open Measurements (`PENDING CALIPER VERIFICATION` where needed).
