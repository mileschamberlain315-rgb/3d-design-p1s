# Seed Proactive Backlog: 3D P1S Studio Continuous Ralph

- [x] [discover] [p0] [topic:trex_v3_servo_mounts] Engineer exact DS3218MG / MG996R / MG90S internal servo mount brackets & jaw-pivot clevis blueprint for organic T-Rex v3.1 (`outputs/trex_v3_organic/`)
- [x] [verify] [p1] [topic:trex_v3_p1s_bed_split] Verify split-plane orientation, brim & White Support PLA interface plan so every T-Rex v3.1 STL prints cleanly on Bambu Lab P1S (`256³ mm`)
- [x] [challenge] [p1] [topic:filament_waste_audit] Stress-test #001 DX8 Stand (`344.7 g`) and #003 Tech Deck (`484.6 g`) for hollow/ribbed lightening cuts aiming for ~50% filament savings
- [x] [synthesize] [p1] [topic:trex_cloth_drape_guide] Synthesize exact 4-way stretch cloth-sleeve patterning & skull-collar anchor spec for T-Rex v3.1 smooth ribs
- [x] [maintain] [p2] [topic:prune_stale_metrics] Audit `designs/INDEX.md`, `TRACKER.md`, `MEMORY.md`, and `dashboard/index.html` for stale weights or outdated version links
- [x] [discover] [p1] [topic:rc_crawler_v12_upgrades] Design 2 new original 1/10 RC crawler scale accessories (tow shackles + jerry-can rack) in PLA Orange
- [x] [verify] [p1] [topic:ring_studio_linux_test] Verify `ring_studio/` STL export & ASTM US size calibration flow for #004
- [x] [challenge] [p1] [topic:trex_torque_margin] Verify jaw & neck-pitch lever-arm torque math (`kg·cm`) for organic T-Rex v3.2 skull + teeth weight vs DS3218MG / MG90S
- [x] [challenge] [p0] [topic:trex_v4_biped_balance] Compute static CoM, foot support polygon, hip DS3218MG stall torque, and tail counterweight math for Walking T-Rex Mech `v4.1` (`outputs/trex_v4_walker/`) so it balances on 1 foot mid-stride without tipping
- [x] [discover] [p1] [topic:design_007_rc_hoist] Design `#007` — 100% original 1/10 RC Scale Articulated Engine Hoist / Workshop Crane (PLA Orange + White, moving boom/hook, `varA/B/C` coupon, watertight P1S STLs)
- [x] [verify] [p1] [topic:dx8_v12_cutout_verify] Verify `#001 DX8 Transmitter Stand v1.2` U-base + spine/riser through-cutouts CAD build via Shapely layer-slicing (confirming `~141 g` target, `>=2.0 mm` walls, `0` supports)
- [x] [synthesize] [p1] [topic:trex_v4_bom_assembly] Synthesize complete Walking T-Rex `v4.1`/`v4.2` hardware BOM, M3 fastener lengths, servo wiring diagram (Lemon Rx + 5A UBEC + 2S LiPo + DX8 channel map), and 12-plate P1S slicing order
- [x] [maintain] [p2] [topic:studio_4lane_health_audit] Full 4-lane consistency audit across `designs/INDEX.md`, `TRACKER.md`, `critic_ralph/reviews/`, `dashboard/`, `ring_studio/`, and `outputs/` (confirming zero broken links, zero stale weights, and intact `.safety.lock`)
- [x] [discover] [p1] [topic:design_008_crawler_ramp_bridge] Design `#008` — 100% original 1/10 RC Crawler Modular Articulation Flex Ramp & Suspension Scale Bridge (PLA Orange + White, snap-fit dovetails, `varA/B/C` coupon, `<=240 mm`)
- [x] [verify] [p1] [topic:trex_v421_closed_chain_sim] Run a 20-phase Python kinematic closed-chain check on T-Rex `v4.2.1` (`83 mm` 4-bar rod + `±2.5 mm` medial-sole feet + `±5.5°` hip-roll sway) to confirm positive lateral stability margin on single-leg stance
- [x] [synthesize] [p1] [topic:makerworld_listing_kit] Synthesize MakerWorld/Printables collector listing kit (honest `UNTESTED` draft copy, Bambu Studio `.3mf` profile table, filament gram/time breakdown across `#001`–`#007`)
- [x] [maintain] [p2] [topic:ring_studio_stl_hygiene] Audit and repair the `9/13` legacy non-watertight STLs & macOS links flagged inside `ring_studio/` without breaking any upstream ring tab
- [x] [challenge] [p0] [topic:product_studio_physics_qa] Stress-test `product_studio` replica (`physics_engine.py`, `dfm_engine.py`, `/api/upload_mesh`, `/api/physics_sweep`) and eliminate every coordinate-frame, void-counting, and NLP bug
- [x] [discover] [p0] [topic:mech_primitives_library] Build reusable Bambu P1S watertight mechanical CAD primitives library (`worker_ralph/cad/mech_primitives.py`: involute gears, double-shear clevises, M3 heat-set bosses, PiP hinges, snap ball sockets, nozzle-safe claws) and verify all 6 primitives via `physics_engine` + `dfm_engine`
- [x] [synthesize] [p0] [topic:trex_v43_physics_synthesis] Synthesize T-Rex v4.3 20/20 stable bipedal gait physics report, update `designs/006_animatronic_trex.md`, `designs/INDEX.md`, `TRACKER.md`, `DIGEST.md`, and live `product_studio` replica artifact

- [x] [maintain] [p0] [topic:wave4_maintain_hygiene] Wave 4 cross-repo hygiene audit across designs/INDEX.md, TRACKER.md, dashboard/index.html, product_studio/, mech_primitives.py, and .safety.lock (sync dashboard to T-Rex v4.3 20/20 gait & product_studio_replica_live.html)
- [x] [discover] [p0] [topic:trex_v44_clearance_rebuild] Rebuild T-Rex v4.4 clearance geometry targeting 0.0000 mm3 pairwise collision across 30 shells × 5 gait phases
- [x] [maintain] [p2] [topic:ring_studio_path_cleanup] Replace the 3 executable `/Users/YI/` paths found in `ring_studio/` scripts with portable relative paths without altering upstream ring outputs
