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
