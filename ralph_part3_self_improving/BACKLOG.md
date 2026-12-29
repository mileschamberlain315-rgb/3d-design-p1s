# Backlog: 3D P1S Studio Self-Improving Ralph

- [x] [discover] [p0] [approach:cad_engineering] [topic:trex_v3_servo_mounts] Engineer internal servo mount & jaw pivot plan for organic T-Rex v3.1
- [x] [verify] [p1] [approach:trimesh_dfm] [topic:trex_v3_watertight_check] Audit `outputs/trex_v3_organic/` STLs for watertightness, thin teeth & overhang risk
- [x] [challenge] [p1] [approach:critic_200_rules] [topic:waste_reduction_001_003] Challenge #001 (`344.7 g`) & #003 (`484.6 g`) filament mass vs target collector feel
- [x] [discover] [p1] [approach:reference_teardown] [topic:dx8_mix_programming] Document Spektrum DX8 dual-rate/expo/mix setup for smooth lifelike T-Rex neck & jaw motion
- [x] [synthesize] [p1] [approach:caliper_checklist] [topic:user_caliper_card] Produce 1-page printable caliper & first-print checklist card for the user
- [x] [maintain] [p2] [approach:critic_200_rules] [topic:spec_hygiene_check] Verify zero stolen STLs, zero false `SHIP` claims, and intact `.safety.lock`
- [x] [verify] [p0] [approach:trimesh_dfm] [topic:trex_v421_dfm_reaudit] Re-audit T-Rex v4.2.1 (all 12 plates) + #001 v1.3 to confirm 0 floating shells, 0 blind voids, >=100 mm² bed contact, and drilled ±Z tail clevis ears
- [x] [challenge] [p1] [approach:critic_200_rules] [topic:crawler_002_v12_critic] Run strict 200-rule Critic + DFM audit on #002 RC Crawler Garage v1.2 (002_scale_tow_shackles_pair.stl & 002_scale_jerry_can_rack.stl)
- [x] [discover] [p1] [approach:cad_engineering] [topic:techdeck_003_v12_fixes] Engineer #003 Tech Deck Obstacles v1.2 fixing the 4.0 mm blunt kicker nose (smooth 0.4 mm feather lip), curved quarter-transition radius, and true angled locking dovetail keys
- [x] [verify] [p1] [approach:trimesh_dfm] [topic:hoist_007_dfm_check] Run full trimesh DFM + 200-rule Critic audit on new design #007 (1/10 RC Scale Articulated Engine Hoist / Workshop Crane)
- [x] [challenge] [p0] [approach:trimesh_dfm] [topic:product_studio_api_fuzz] Fuzz-test `product_studio/` FastAPI sidecar replica (`25+` tests across tabs, `/api/upload_mesh`, `/api/generate`, `/api/chat`, undo/redo/checkpoint, `/api/physics_sweep`) and verify 0 regressions
- [x] [verify] [p0] [approach:cad_engineering] [topic:trex_v43_20phase_gate] Re-verify T-Rex v4.3 12 plates (`watertight`, `<=240 mm`, `bed>=100 mm²`) + 20/20 stable bipedal gait physics + `mech_primitives.py` 6-part DFM suite to graduate `SPEC v003`

- [x] [discover] [p1] [approach:cad_engineering] [topic:hoist_007_v12_clearance_fix] Patch #007 RC Engine Hoist to v1.2 eliminating the 4 SPEC v003 assembled joint interferences (mast-boom 898.9 mm3, jib-hook 335.3 mm3, boom-piston 38.5 mm3, mast-ram 13.2 mm3)
- [x] [discover] [p0] [approach:cad_engineering] [topic:mcp_apps_product_studio_poc] Prototype a minimal MCP App server exposing ui:// (text/html;profile=mcp-app) interactive 3D Product Studio viewer for Remote Agents + Desktop compatibility
- [x] [verify] [p1] [approach:trimesh_dfm] [topic:trex_v43_pairwise_collision_check] Run pairwise manifold3d intersection audit across all 30 T-Rex v4.3 assembled shells at 5 gait phases to match #007 v1.2 0.0000 mm3 standard
- [x] [challenge] [p1] [approach:critic_200_rules] [topic:design_008_crawler_flex_ramp] Engineer & SPEC v003 audit #008 — 1/10 RC Crawler Modular Articulation Flex Ramp & Suspension Scale Bridge (PLA Orange + White, <=240 mm, varA/B/C coupon)
- [x] [discover] [p0] [approach:cad_engineering] [topic:trex_v44_clearance_fix] Eliminate the 37 pairwise intersections (86.8-88.2 cm3, led by chassis-rib 13.6 cm3, thigh-rod 77%, rib-arm 43%, skull-jaw 3.1 cm3) in T-Rex v4.4 to match #007 v1.2/#008 v1.0 0.0000 mm3 standard
- [x] [verify] [p1] [approach:critic_200_rules] [topic:design_008_critic_200_rules] Run independent 200-rule Critic review on #008 v1.0 RC Crawler Flex Ramp (`critic_ralph/reviews/008_rc_crawler_flex_ramp_critic.md`)
- [x] [maintain] [p1] [approach:trimesh_dfm] [topic:crawler_002_v13_mass_and_brim_sync] Reconcile #002 v1.2 mass drift (+30.9 g vs metrics.json) and add 3-5 mm brim/wider base for tow-shackle locking pins (50.95 mm2 bed)
- [x] [discover] [p0] [approach:cad_engineering] [topic:trex_v45_balance_polish] Tune T-Rex v4.4 hip sway / medial foot flange to achieve BOTH 0.0000 mm3 collision AND 20/20 positive bipedal stability margin
