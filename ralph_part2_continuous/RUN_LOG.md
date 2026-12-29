# Run Log

*(Times below are in UTC — subtract your local time offset if checking late at night.)*

| # | timestamp_utc | mode/lens | verdict | novelty | hits | topic | summary |
| :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| 1 | 2026-12-29T04:22:24+00:00 | work/discover | NEW | 3 | 5 | trex_v3_servo_mounts | Engineered v3.1 DS3218/MG996R/MG90S servo mount & jaw-pivot clevis blueprint; caught 3 SDF packaging conflicts (rear hatch, chest bay crowding, cheek/ramus hinge overlap). |
| 2 | 2026-12-29T05:00:29+00:00 | work/verify | UPDATED | 4 | 5 | trex_v3_p1s_bed_split | All 5 printable v3.1 STLs fit P1S 240mm safe bed (317-338g PLA); fixed rotations cut overhangs 3-10x; flagged truss_stand non-manifold edges & neck_rib 0mm2 bed contact |
| 3 | 2026-12-29T05:03:09+00:00 | work/challenge | NEW | 4 | 5 | filament_waste_audit | Layer slicing exposed flat 0.55x estimator & doc underestimates (#001 real 248.5g, #003 real 293.4g); through-cutouts + 3w 5-8% gyroid beat dense CAD ribs |
| 4 | 2026-12-29T05:04:44+00:00 | work/synthesize | UPDATED | 4 | 5 | trex_cloth_drape_guide | Computed exact v3.2 cloth-sleeve pattern (207.2->148.3mm W, strain +2.4% to +34.3%); flagged -0.98mm/-2.14mm ventral overlap at ribs #4-#7 |
| 5 | 2026-12-29T05:06:09+00:00 | work/maintain | UPDATED | 3 | 6 | prune_stale_metrics | 0 broken links & 0 stale 27/27 refs; flagged 6 P0-P2 sync gaps (TRACKER.md v2.1, flat 0.55x weights in TRACKER/dashboard/DIGEST, dashboard history tab, BACKLOG v3.1) |
| 6 | 2026-12-29T05:07:28+00:00 | digest | DIGESTED | 4 | 1 | executive_digest | Calm 1-page DIGEST.md synced with 32/32 watertight STLs, #006 v3.2 89.0/100, sliced #001/#003 weights & top 3 moves |
| 7 | 2026-12-29T05:09:42+00:00 | work/discover | NEW | 3 | 2 | rc_crawler_v12_upgrades | Built 2 new original watertight 1/10 RC crawler STLs (tow shackles ~3g, dual jerry-can rack ~42.9g) for #002 v1.2 |
| 8 | 2026-12-29T15:09:14+00:00 | replenish | REPLENISHED | 4 | 5 | backlog_replenish | Added 5 balanced P1S studio items across all 5 lenses (v4.1 biped balance, #007 RC hoist, #001 v1.2 cutout verify, v4 BOM, 4-lane health) |
| 9 | 2026-12-29T15:15:18+00:00 | work/verify | NEW | 4 | 4 | ring_studio_linux_test | Caught P0 manifold3d 4.0.0 crash (68 circular_segments callsites) in ring_studio rings; trex_walking_mech live-edit passed 5/5 formats unmodified |
| 10 | 2026-12-29T15:21:46+00:00 | work/challenge | NEW | 5 | 9 | trex_v4_biped_balance | v4.1 fore-aft CoM OK (+9.67mm) & hip torque OK (19 kg-cm), but lateral tipping (-23.1mm), 19mm-short 4-bar rod, LiPo/servo collision & 90deg tail hinge mismatch require v4.2 fixes |
| 11 | 2026-12-29T15:27:37+00:00 | work/synthesize | NEW | 4 | 7 | trex_v4_bom_assembly | Synthesized USD 200.76 v4.2 BOM, 16-joint M3 schedule, 8A UBEC+DX8 wiring & 12-plate queue; caught un-drilled +-Y tail ears & seg-0 yoke clash |
| 12 | 2026-12-29T15:33:07+00:00 | work/maintain | UPDATED | 4 | 9 | studio_4lane_health_audit | Safety locks, 70/70 original provenance, 49/49 active watertight STLs & 0 false SHIP pass; flagged 9 sync clusters (#007 unregistered, v4.2.1/#001 v1.3/#003 v1.2 lag, Part 3 SPEC boilerplate) |
| 13 | 2026-12-29T15:34:45+00:00 | digest | DIGESTED | 4 | 1 | executive_digest | Calm 1-page DIGEST.md synced for all 7 designs (49/49 watertight STLs), #006 v4.2.1 (611.3g, USD 200.76 BOM) & top 3 moves |
| 14 | 2026-12-29T15:42:19+00:00 | work/discover | NEW | 4 | 4 | design_007_rc_hoist | Upgraded #007 RC Engine Hoist to v1.1: <=195mm P1S packing, 4x swivel caster yokes, 16-part watertight showcase & 4-angle PLA Orange/White render |
| 15 | 2026-12-29T15:43:17+00:00 | replenish | REPLENISHED | 4 | 4 | backlog_replenish | Replenished Part 2 queue 2->6 with #008 RC flex ramp, v4.2.1 closed-chain sim, MakerWorld listing kit & ring_studio STL hygiene |
| 16 | 2026-12-29T15:48:28+00:00 | work/verify | UPDATED | 4 | 5 | dx8_v12_cutout_verify | #001 v1.3 verified 1-shell, 142.7g @3w+8% (-42.1% vs v1.1), 28.3/31.1deg arches & 5.6mm web; caught 4.4mm vs 5.2mm rail slot height clash |
| 17 | 2026-12-29T16:36:07+00:00 | work/challenge | NEW | 5 | 11 | product_studio_physics_qa | Caught 11 real bugs (incl. critical hardware bed-shift desync & inverted hip-roll sway), fixed all 11 (9/9 physics+DFM + 25/25 API pytest), engineered T-Rex v4.3 20/20 stable gait (+4.32 to +36.15 mm) |
| 18 | 2026-12-29T16:36:53+00:00 | work/synthesize | UPDATED | 5 | 6 | trex_v43_physics_synthesis | Synced 4-lane registry to T-Rex v4.3 (20/20 stable gait, ~608.9g, 12/12 wt), verified 4-angle render and live browser WebGL v4.3 (+36.15 mm green CoM overlay, 0 load errors) |
| 19 | 2026-12-29T16:46:21+00:00 | work/maintain | UPDATED | 4 | 7 | wave4_maintain_hygiene | Wave 4 hygiene audit: synced dashboard/index.html to T-Rex v4.3 (20/20 gait), #007 & product_studio_replica_live.html; verified .safety.lock SHA-256 intact, 16/16 INDEX links, 6/6 coupons, 15/15 live pytest (40 collected), replica byte-identical |
