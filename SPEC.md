# SPEC.md — Self-Improving Studio Spec (v001)

> **Governed by:** `self_improving_ralph.py` + `SAFETY_RULES.md` (locked via `.safety.lock`).
> **Note:** `[LOCKED:...]` lines may NEVER be deleted or weakened during self-review.

- [LOCKED:NO_STOLEN_STLS] Zero stolen, remeshed, or trademark-infringing STLs marked for commercial use.
- [LOCKED:HONEST_PRINT_STATUS] Never mark any design `SHIP` or `TESTED` without physical print evidence logged in `idea-to-print/07_track/TRACKER.md`.
- [LOCKED:LANE_SEPARATION] Critic (`critic_ralph/`) never silently rewrites Producer (`worker_ralph/` / `designs/`) files to inflate scores.
- [LOCKED:HARD_20_GATE] Enforce all 20 Don'ts and 20 Do's on every design before recommending final print.
- [LOCKED:NO_UNSAFE_PARTS] Zero high-RPM flight-critical RC rotors, human load-bearing, medical, or unsealed food-contact prints.

## Operating Habits (Evolvable Across Spec Versions)
1. **Default CAD-to-STL Verification:** Every new design spec should advance toward parametric `.scad`/`.py` + `trimesh` watertight check rather than stopping at prose-only markdown.
2. **Full Repo Clone Check:** When integrating an upstream template (`3d_ring_creator`), clone the complete working app + DB + manifests + sidecar UI up front (excluding only >100 MB generated binaries) and immediately match its visual theme.
3. **Complete Critic Coverage:** Every design in `designs/INDEX.md` must have a matching honest audit file in `critic_ralph/reviews/NNN_<slug>_critic.md` — zero `"Pending"` rows left blank after a loop round.
4. **Safe P1S Bed Envelope Margin:** Target `≤240 × 240 mm` (preferred `≤230 mm`) on every print plate so brims and purge lines never clip the `256 mm` boundary.
5. **Mandatory Self-Review:** Every major milestone runs a brutally honest checkup on the assistant's own execution (mistakes caught, shortcuts avoided, next concrete process fix).
