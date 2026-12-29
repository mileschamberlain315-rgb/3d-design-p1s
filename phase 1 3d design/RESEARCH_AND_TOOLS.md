# Research & Real 6-Stage 3D Stack (`phase 1 3d design/RESEARCH_AND_TOOLS.md`)

> Real tools only — zero hype, zero fake benchmarks. Tailored for a **Bambu Lab P1S (`256³ mm`, `0.4 mm` nozzle)** + **Spektrum DX8** studio.

## The 6-Stage AI-Assisted 3D Design Stack
| Stage | Goal | Real Tools Used | Studio Output |
| :--- | :--- | :--- | :--- |
| **1. Idea & Reference** | Validate collector demand, extract kinematics/proportions (zero stolen STLs) | Google Drive (`3d prints photos`), `ffmpeg` keyframe extraction, `ref_ralph` 80-rule teardown, MakerWorld trend checks | `ref_ralph/teardowns/*.md`, `designs/NNN_<slug>.md` |
| **2. CAD & Parametric Ring Maker** | Build 100% original watertight 2-manifold geometry in real `mm` | **OpenSCAD** (parametric mechanical/ribs), **CadQuery** (precision STEP/fillets), **Fusion 360** (free hobby / complex organic-mech), **Blender** (sculpting skull surfaces), **`trimesh` + `manifold3d`** (`ring_studio/` CSG & watertight checks) | `.scad`, `.py`, `.stl`, `.obj`, `.3mf`, `.stp` |
| **3. Slicing in Bambu Studio** | Orient flat, tune overhangs, White Support PLA interface, minimize AMS poop | **Bambu Studio** (P1S `0.20 mm Standard`, `0.12 mm Fine`, `0.24 mm Draft`, Gyroid infill, seam painting, `500–600 mm³` Orange→White flush) | Plate `.3MF` files with time & gram estimates |
| **4. Test Print (`varA`/`varB`/`varC`)** | Catch tolerance bugs in 20–40 min before launching multi-hour prints | **Bambu Lab P1S** + Textured PEI plate + digital calipers | Fast coupon plates (`outputs/trex_plates/*coupon*`) |
| **5. Inspect & Iterate** | Measure real fit deltas, photograph defects, update CAD & `MEMORY.md` | `critic_ralph` (200-rule rubric + Hard 20 gate), `reference_inputs/failed_prints/`, `ring_studio/` multi-angle viewer | `critic_ralph/reviews/*_critic.md`, revised `v1.x` CAD |
| **6. List, Sell & Track** | Track cost/time/yield, showcase original designs, manage catalog | **MakerWorld**, Etsy / Shopify (original designs only), `idea-to-print/07_track/TRACKER.md`, `dashboard/index.html` | Tracked print history, live Studio Hub |

---

## 10 Real 3D-Printing Educators & Engineers to Study
| # | Name / Channel | Specialty | What We Learn for This Studio |
| :--- | :--- | :--- | :--- |
| 1 | **Angus Deveson** (*Maker's Muse*) | Functional tolerances, print-in-place hinges, clearance testing | Inspiration for `varA`/`varB`/`varC` fit coupons & support-free 45° angles |
| 2 | **James Bruton** (*XRobots*) | 3D-printed animatronics, robots, servo rigs, RC integration | Mechanical linkage design, high-torque servo mounting & balanced armatures |
| 3 | **Thomas Sanladerer** (*Made with Layer*) | Engineering tests, filament strength, extrusion & hardware deep dives | Material selection (PLA vs PETG vs ABS/ASA) & honest durability testing |
| 4 | **Devin Montes** (*Make Anything*) | Clever industrial design, snap-fits, color-layer tricks | Collector-grade silhouettes & clever orientation hacks |
| 5 | **Joel Telling** (*3D Printing Nerd*) | Multi-material printing, large builds, Bambu Lab workflows | Practical P1S/AMS workflows & multi-plate troubleshooting |
| 6 | **Chuck Hellebuyck** (*CHEP*) | Slicer tuning, bed adhesion, fast draft profiles | Draft-vs-final slicing discipline & minimizing wasted filament |
| 7 | **Christopher Hoffman** (*Hoffman Engineering*) | Mechanical engineering, CAD-to-print optimization, electronics | Precision CAD enclosures, heat-set insert bosses & sensor mounts |
| 8 | **Daniel Norée** (*OpenRC*) | 3D-printable RC cars, assemblies, fastener integration | RC drivetrain/chassis tolerances & serviceable bolted joints |
| 9 | **Bill & Britt Doran** (*Punished Props*) | Prop finishing, sanding/priming, painting, skin/fabric over frames | Finishing PLA White shells & draping stretch cloth realistically over ribs |
| 10 | **Anton Månsson** (*3D Print - Tech Design*) | CAD-along tutorials, specialized filament testing | Parametric modeling habits & clean edge filleting |

---

## Recommended Low-Cost RC Electronics (Spektrum DX8 Compatible)
| Subsystem | Recommended Part | Verified Dimensions & Specs | Est. Cost (USD) | Why It Wins |
| :--- | :--- | :--- | :--- | :--- |
| **Receiver (Value Pick)** | **Lemon Rx LM0080** 6-ch DSMP/DSMX | `42 × 23 mm`, `2.3 g`, `3.5–8.5 V`, DSMX/DSM2 | `~$19.99` | Cheapest reliable full-range 6-ch Rx that binds directly to Spektrum DX8 |
| **Receiver (Brand Alt)** | **Spektrum AR620** 6-ch DSMX | `32.1 × 26.4 × 17.9 mm`, `8 g`, `3.5–9 V`, internal antenna | `~$45–55` | Antenna-less compact housing, genuine Spektrum telemetry |
| **Neck Pitch Servo** | **DS3218MG** 20 kg digital metal-gear | `40.0 × 20.0 × 40.5 mm`, `~60 g`, `19 kg·cm @ 5V / 21.5 @ 6.8V`, 25T | `~$12–17` | Huge torque margin for cantilevered skull + cloth sleeve |
| **Neck Yaw Servo** | **MG996R** metal-gear standard | `40.7 × 19.7 × 42.9 mm`, `55 g`, `9.4 @ 4.8V / 11 kg·cm @ 6V` | `~$5–9` | Proven low-cost torque for horizontal turntable yaw |
| **Jaw & Forearms (×3)** | **MG90S** metal-gear micro | `22.8 × 12.2 × 28.5 mm`, `13.4 g`, `1.8 @ 4.8V / 2.2 kg·cm @ 6V`, 20T | `~$3–5 ea` | Light enough to tuck near skull hinge & chest sides with metal durability |
| **Servo Power Supply** | **Hobbywing 5A UBEC** (5V/6V/7.4V) + 2S LiPo (or 6V 5A wall PSU) | `5A continuous` switching regulator | `~$10–15` | Prevents brownout resets when DS3218 + MG996R move together |
