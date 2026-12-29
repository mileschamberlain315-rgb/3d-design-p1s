# 200-Rule Design & Printability Rubric (`critic_ralph/RUBRIC_200_RULES.md`)

> **Scoring:** `10 Sections × 20 Rules = 200 Rules` · **`10 Sections × 10 Points = 100 Points Total`** (`0.5 pt` per rule pass).

## Section 1: Originality, IP Safety & Category Fit (10 pts · Rules 001–020)
001. 100% original geometry or own parametric template.
002. Zero stolen/repackaged commercial STLs.
003. Zero copyrighted logos, trademarks, or exact movie IP likenesses.
004. Fits one of the 20 SHOULD-make categories (`rules/WORKER_RULES.md`).
005. Avoids all 20 SHOULD-NOT-make categories.
006. Not an oversaturated generic trinket (unique angle/hook).
007. Attribution/source notes present if inspired by a reference video/photo.
008. Clear `Copy Skeleton` / `Learn CAD Technique` / `Build From My Idea` tag logged.
009. At least 3 concrete engineering upgrades over any inspiration reference.
010. Respects static-only rule for RC planes/helicopters (no high-RPM flight-critical parts).
011. Not a safety-critical/human-load-bearing device.
012. Not medical or unsealed food-contact.
013. Targets adults 18–45+ (not <3 yrs choking-hazard toys).
014. Clear version number & changelog entry.
015. Clean unique design ID (`NNN_<slug>`).
016. Proper licensing metadata stated.
017. Honest "inspired by" disclaimer where applicable.
018. Does not imitate another maker's exact signature texture 1:1.
019. Commercial viability / collector willingness-to-pay rationale stated.
020. Aligned with studio brand aesthetic (high-end, engineered, matte/clean).

## Section 2: Buyer Appeal & Demographic Fit (`rules/DEMOGRAPHIC.md`) (10 pts · Rules 021–040)
021. Solves a real collector, hobbyist, or desk-setup desire.
022. Hyper-realistic or intentional high-end industrial proportions (never cartoonish unless specified).
023. Crisp visual silhouette recognizable from 360°.
024. Proper display stance, balance, and visual weight.
025. Matches scale conventions (1/10–1/24 RC, 1:9–1:12 Tech Deck, ASTM US ring sizes, etc.).
026. Color zones fit AMS / on-hand PLA Orange & PLA White (or clearly notes paint/PETG upgrade).
027. Hides ugly hardware/wires where collectors look first.
028. Smooth rounded finish on skin/cloth-drape contact surfaces (zero sharp snags!).
029. Feels substantial/solid in hand (no hollow flimsy rattle).
030. Value proposition justified vs. mass-produced injection-molded alternatives.
031. Easy for buyer to understand assembly/use.
032. Giftability / display-shelf readiness addressed.
033. Multi-part modular customization opportunity noted.
034. Clear finish recommendation (bare matte, sanded/primed, weathered, oxidized cast metal).
035. Zero visible cheap toy tropes (bloated chunky snaps, garish random colors).
036. Thoughtful ergonomics (finger grip, transmitter balance, ring comfort-fit bore).
037. Clean proportion ratios documented.
038. Matches audience pain points from `MEMORY.md` / `DIGEST.md`.
039. Photo/render hero angle defined clearly.
040. Ready to explain in a 2-line collector pitch.

## Section 3: Mesh Integrity & CAD Architecture (10 pts · Rules 041–060)
041. Parametric source file exists (`.scad`, `.py`/CadQuery, or `manifold3d`).
042. Watertight, closed 2-manifold mesh confirmed (`trimesh.is_watertight == True`).
043. Zero inverted normals / consistent outward winding.
044. Zero non-manifold edges or stray floating shells (unless intentional multi-part plate).
045. Zero degenerate zero-area triangles.
046. Self-intersections eliminated via boolean union / `manifold3d`.
047. Key variables parameterized cleanly at top of script (wall, clearance, servo dims, scale).
048. Real millimeter (`mm`) units explicitly enforced.
049. Exported mesh resolution sufficient for smooth curves (no obvious low-poly faceting on hero curves).
050. STL / 3MF / OBJ / STP export targets defined and generated where applicable.
051. Clean modular functions/sub-assemblies for easy revision.
052. Reproducible build command documented in spec.
053. Bounding box dimensions explicitly printed/verified.
054. Volume (`cm³`) and estimated filament mass (`g`) computed.
055. Symmetric features mathematically mirrored (no crooked manual offsets).
056. Zero hardcoded magic numbers without inline comments.
057. Source code parses & compiles cleanly with zero errors.
058. Parameter diff tracked vs. previous version.
059. Named checkpoint saved before major geometric refactors.
060. Cross-section inspection feasible/performed for internal cavities.

## Section 4: Bambu Lab P1S Build Volume & Orientation (10 pts · Rules 061–080)
061. Every printable part fits within `256 × 256 × 256 mm` (safe target `≤240 mm`).
062. Oversized assemblies split cleanly with keyed pegs, dovetails, or bolt flanges.
063. Part orientation explicitly specified in spec.
064. Flat base contact plane exists for reliable Textured PEI adhesion.
065. Layer orientation aligns continuous XY perimeters with primary bending loads.
066. Tall/narrow parts flagged for brim or mouse-ears.
067. Zero parts unnecessarily floating off the build plate.
068. Multi-part plate spacing leaves `≥3–5 mm` gap for brims/cooling.
069. Z-seam placement defined (back/sharpest corner/hidden face).
070. Hero visual face oriented away from bed scarring or heavy supports.
071. Small delicate pins printed flat or replaced with metal hardware (never vertical Z-tension).
072. Variable layer height recommended for organic curves if appropriate.
073. Clearance left for Bambu P1S prime/purge line & calibration corner.
074. Chamber state stated explicitly (PLA: lid vented/door cracked; ABS/ASA: closed!).
075. Build plate surface specified (Textured PEI, clean dish-soap prep).
076. Draft vs. Final print settings both specified.
077. Exact estimated print time documented.
078. Exact estimated filament weight (`g`) documented.
079. Infill pattern is **Gyroid** or **Cubic** (never Grid!).
080. Cooling fan / overhang slowdown noted for thin tips.

## Section 5: Structural Strength, Walls & Overhangs (10 pts · Rules 081–100)
081. Structural wall thickness **≥2.0 mm** (≥5 walls @ `0.4 mm` nozzle) — or explicitly justified `≥1.6 mm` for micro-rings.
082. Unsupported overhangs **≤45°** from vertical wherever possible.
083. Self-supporting chamfers/teardrops used on horizontal holes `>6 mm`.
084. Internal stress corners have `0.5–2.0 mm` fillets (zero sharp 90° risers).
085. Base corners chamfered (`0.15–0.2 mm`) for elephant-foot compensation.
086. Adequate rib/gusset bracing around servo ears and load arms.
087. Zero trapped unremovable supports inside blind cavities/skulls.
088. White Support PLA specified **ONLY** as support interface (`0 mm` top Z-distance), never structural.
089. Support style & removal access path documented.
090. Bridging spans kept practical (`≤25–30 mm` for clean undersides).
091. Thin unsupported spikes/teeth thickened to survive `0.4 mm` extrusion.
092. Minimum embossed detail width `≥0.8 mm` (2× nozzle).
093. Minimum engraved depth `≥0.6 mm` for crisp readability.
094. Center of gravity (CG) & tip-over stability addressed for upright/cantilevered designs.
095. Fatigue/creep considered for continuously loaded clips or joints.
096. Vibration/resonance damping considered for motorized rigs.
097. Drop/handling toughness reasonable for collector shipping.
098. Zero fragile razor-thin feather edges along cloth contact zones.
099. Wall thickness transition smooth (avoids sink/shrink defects).
100. Weight-saving cutouts preserve load path continuity (e.g., truss/ribbed neck).

## Section 6: Tolerances, Joints & Fasteners (10 pts · Rules 101–120)
101. Snug press-fit / dowel peg clearance explicitly set to **`0.15–0.25 mm`** (target `0.20 mm`).
102. Moving / hinge / sliding joint clearance explicitly set to **`0.30–0.40 mm`**.
103. Zero blind `0.0 mm` zero-clearance mates anywhere in CAD.
104. Repeated-wear threads use **brass heat-set inserts** (M2/M3/M4) or **metal screws + locknuts**.
105. Heat-set insert boss OD/wall meets spec (≥1.6× insert OD outer wall).
106. Counterbore/hex-nut pocket clearances verified with real tool access.
107. Screwdriver / Allen-key straight access path preserved to every fastener.
108. Captive pivot pins or shoulder bolts prevent axial wobble.
109. Mechanical hard-stops protect joints from over-travel.
110. Snap-fit flex arms respect PLA/PETG elastic strain & print orientation.
111. **3-Variation Test Print (`varA`, `varB`, `varC`)** designed for critical joints/pockets.
112. Tolerance offsets clearly documented as named parameters.
113. Backlash/slop minimized in animatronic linkage rods.
114. Bearing/bushing seats specified accurately where high yaw loads occur.
115. Mating parts keyed/indexed asymmetrically to prevent backwards assembly.
116. Glue channels / registration bosses provided for permanent cosmetic seams.
117. Cloth-sleeve anchor lip/groove/collar prevents fabric slipping during motion.
118. Ring inner bore uses comfort-fit chamfer calibrated to ASTM US size chart.
119. Fastener lengths & counts itemized in BOM.
120. Disassembly for repair/servo swap is possible without breaking the print.

## Section 7: Materials, AMS Color & Slicing Strategy (10 pts · Rules 121–140)
121. Primary filament matches environment (PLA = display/indoor; PETG = moderate heat/tough; ABS/ASA = car/outdoor/UV).
122. On-hand inventory leveraged accurately (PLA Orange, PLA White, White Support PLA interface).
123. Zero abrasive filaments assigned to stock stainless `0.4 mm` nozzle.
124. Zero TPU routed through AMS (external spool note included if TPU used).
125. ≤4 AMS colors per plate.
126. Color boundaries placed in large clean zones (minimizes purge poop).
127. Orange → White AMS flush volume warning noted (`450–600 mm³`).
128. Multi-color plates specify **`.3MF`** export (not just monochrome `.STL`).
129. Cosmetic shells separated from mechanical cores when beneficial.
130. Layer height chosen intentionally (`0.12 mm` fine / `0.16–0.20 mm` standard / `0.24–0.28 mm` draft).
131. Nozzle temp & bed temp match filament spec.
132. Support interface gap (`0 mm` with Support PLA; `0.2 mm` same-material) stated.
133. Seam/ironing settings noted where flat top finishes matter.
134. Filament drying note included for hygroscopic materials (PETG/TPU/Support PLA).
135. Material cost estimate calculated (approx. `$/kg` × grams).
136. Warping mitigation stated (brim, chamber preheat for ABS/ASA, clean PEI).
137. Shrinkage compensation noted for ABS/ASA precision fits (`~0.5–0.8%`).
138. Waste/purge estimate realistic & minimized.
139. Paint/post-processing compatibility noted (PLA White primes cleanly).
140. Exact Bambu Studio profile baseline named (e.g., `0.20mm Standard @BBL X1C/P1S`).

## Section 8: Electronics, Kinematics & Real Hardware Fit (10 pts · Rules 141–160)
*(For non-electronic static designs, score N/A rules as pass only when the spec explicitly confirms "Static — zero electronics required" and verifies any physical mating object.)*
141. Real hardware datasheets cited (exact mm dimensions, not guesses).
142. **DS3218** pocket verified (`40.0×20.0×40.5 mm` body + tabs + wire exit + clearance).
143. **MG996R** pocket verified (`40.7×19.7×42.9 mm` body + tabs + wire exit + clearance).
144. **MG90S** pocket verified (`22.8×12.2×28.5 mm` body + ears + horn clearance).
145. **Receiver** bay verified (**Lemon Rx LM0080** `42×23 mm` or **Spektrum AR620** `32.1×26.4×17.9 mm`).
146. **UBEC 5V/6V 5A** power regulation included (never stalling big servos off logic rail!).
147. Wire routing tunnels & slack loops clear full pitch/yaw/jaw sweep.
148. Strain-relief zip-tie loops near moving cable exits.
149. Zero sharp printed edges rubbing wire insulation.
150. Torque margin calculated for neck pitch/jaw load vs. servo rating (`kg·cm`).
151. **Spektrum DX8** channel map documented (CH1–CH6/CH8 assignments + travel limits).
152. Motion kinematics verified collision-free at min/max extremes.
153. Power supply / LiPo voltage & polarity safety notes included.
154. Cooling/airflow around UBEC & stalled-servo thermal risk noted.
155. Access hatch included for bind button, servo centering & wiring check.
156. Servo horn spline compatibility noted (25T metal for DS3218/MG996R; 20T for MG90S).
157. Mating object dimensions marked `VERIFIED DATASHEET` or `PENDING CALIPER VERIFICATION`.
158. Battery/wall-plug cable exit grommet sized with clearance.
159. Acoustic rattle/gear noise damping considered.
160. Full BOM with realistic low-cost pricing included.

## Section 9: Visual Verification, Renders & Documentation (10 pts · Rules 161–180)
161. Multi-angle preview renders/viewer provided (iso, front, side, top, rear/bottom).
162. Cross-section / internal view proves zero trapped voids or collisions.
163. Clay/neutral shading or clean silhouette inspection performed.
164. Overhang/DFM inspection performed (no hidden steep downward blobs).
165. Interactive 3D viewer updated (Studio Hub / T-Rex 3D Viewer / Ring Studio sidecar).
166. Dimensions table clearly formatted in markdown.
167. Assembly sequence numbered step-by-step.
168. Slicer checklist copy-pasteable into Bambu Studio.
169. File links valid (zero broken relative paths).
170. Clean naming convention across `.md`, `.scad`, `.py`, `.stl`, `.3mf`.
171. Known failure modes listed honestly in a Risks section.
172. Open questions / caliper requests surfaced clearly.
173. Status badge honest (`DRAFT`, `CAD_READY`, `READY_FOR_TEST_PRINT`, `SHIP`).
174. Print status honest (`UNTESTED` until real print logged in `TRACKER.md`).
175. Synced with `designs/INDEX.md`.
176. Synced with `dashboard/index.html` & sidebar artifact.
177. Test-print coupon (`varA`/`varB`/`varC`) documented with pass/fail acceptance criteria.
178. Next revision goals queued clearly.
179. Post-loop report includes **What I Need / Wish I Had**.
180. Post-loop report includes **Anything Running Wrong or Out of Sync**.

## Section 10: Continuous Improvement, Tracking & Test Evidence (10 pts · Rules 181–200)
181. Logged in `idea-to-print/07_track/TRACKER.md` with stage status.
182. Linked to relevant `phase 1 3d design/artifacts/` plan if applicable.
183. Draws lessons from `MEMORY.md` (avoids previously flagged mistakes).
184. Incorporates relevant `reference_inputs/` feedback or failed-print evidence.
185. Prior critic feedback items addressed explicitly (diffed!).
186. No regressions on previously passing Hard-20 rules.
187. Clear quantitative metrics tracked (weight, time, wall mm, clearance mm, torque ratio).
188. Iterative `varA`/`varB`/`varC` outcome captured (or pending flagged honestly).
189. Clean git commit history with descriptive round message.
190. Strictly respects 4-agent lane separation (`ref_ralph` / `worker_ralph` / `critic_ralph` / `website_ralph`).
191. Does not silently inflate scores without physical evidence.
192. Meta-Critic / `DIGEST.md` captures key takeaway from this design.
193. Reusable CAD module factored out when helpful to future designs.
194. Caliper delta table ready for real-world tuning.
195. Filament waste reduction loop documented.
196. Listing/pricing readiness checked if targeting Etsy/MakerWorld/direct sale.
197. Packaging/shipping robustness considered for delicate parts.
198. Support-free optimization attempted before resorting to supports.
199. Clear stop/go recommendation (`SHIP` / `REVISE` / `REBUILD`).
200. Honest confidence rating (`LOW` / `MEDIUM` / `HIGH`) based on actual physical tests.
