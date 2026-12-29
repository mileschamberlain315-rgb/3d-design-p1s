# Spec History & Notes

Every time the agent updates `SPEC.md`, it writes down what changed, why, and what to watch.

## v001 — First Version
- **Date:** 2026-12-29T04:20:14+00:00
- **Role:** `social_media_researcher`
- **Why:** Starting plan.

## v002 — Added [GATE:CAD_DFM_ASSERT] (exact shells, per-part bed>=50mm2, r_tip>=0.55mm, raycast bores) and [GATE:REGISTRY_AND_SPEC_SYNC] (from v001)
- **Date:** 2026-12-29T15:36:14+00:00
- **Starts at Round:** #7
- **Evidence:** R2 caught 4 floating/blind-bore STLs hidden by cached metrics.json; R3 caught sealed accent-rail voids & 59.7deg arch; R6 proved 9/9 tail bores via raycast & caught cross-lane version lag
- **Why try this:** Migrate Part 3 SPEC off social_media_researcher boilerplate and lock in quantitative DFM & cross-lane sync gates discovered in R1-R6
- **What to watch:** Verify R7-R10 usefulness stays >=4.5/5 and 0 floating shells or stale weights slip past audit
- **Saved copy:** `spec_history/SPEC_v002.md`

## v003 — Graduated 3 hard gates: [GATE:PHYSICS_STABILITY], [GATE:COLLISION_FREE_PIP], and [GATE:SIDECAR_LIVE_QA] while preserving all 5 [LOCKED] safety rules (from v002)
- **Date:** 2026-12-29T16:37:07+00:00
- **Starts at Round:** #10
- **Evidence:** T-Rex v4.2.1 (2/20 stable) -> v4.3 (20/20 stable, +4.32..+36.15 mm); mech_primitives.py PiP hinge 1.8 mm interpenetration -> 0.0 mm3 collision; product_studio API fuzz 19/25 -> 25/25 PASS; 40/40 total automated tests PASS
- **Why try this:** Wave 1-2 physics & API fuzzing caught real coordinate-frame, inverted hip-roll, PiP hinge collision, and sidecar upload bugs that SPEC v002 DFM-only gates missed
- **What to watch:** Verify 100% pass rate on all future designs & sidecar upgrades without slowing build times
- **Saved copy:** `spec_history/SPEC_v003.md`
