# Central Design Registry (`designs/INDEX.md`)

> Single source of truth synced with `critic_ralph/reviews/` (**7 / 7 audited, 7 / 7 backed by real CAD engines/OpenSCAD/Manifold3D STLs!**), `idea-to-print/07_track/TRACKER.md`, `DIGEST.md`, and `dashboard/index.html`.

| ID | Spec | Critic Review | Stage | STL Plates | Score | Verdict | Print Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`006`** | [`006_animatronic_trex_dx8.md`](./006_animatronic_trex_dx8.md) | [`006_critic`](../critic_ralph/reviews/006_animatronic_trex_dx8_critic.md) | `04_test_print` | **12 (`v4.4/v4.5` Triple Crown: `0/3,045` collision `0.0000 mm³`, `20/20` stable, `630.3 g`)** + `v4.3` baseline | **`92.5 / 100`** | **`REVISE` (Coupon Ready)** | **`UNTESTED`** |
| **`007`** | [`007_rc_scale_engine_hoist.md`](./007_rc_scale_engine_hoist.md) | [`007_critic`](../critic_ralph/reviews/007_rc_scale_engine_hoist_critic.md) | `04_test_print` | **3 watertight (`v1.2`, `0.0000 mm³` collision)** | **`88.5 / 100`** | **`REVISE` (Coupon Ready)** | `UNTESTED` |
| **`008`** | [`008_rc_crawler_flex_ramp.md`](./008_rc_crawler_flex_ramp.md) | [`008_critic`](../critic_ralph/reviews/008_rc_crawler_flex_ramp_critic.md) | `04_test_print` | **4 watertight (`v1.0`, `<=180 mm`, `100%` DFM, `0.0000 mm³`)** | **`81.5 / 100`** | **`REVISE` (Coupon Ready)** | `UNTESTED` |
| `003` | [`003_techdeck_obstacle_pack.md`](./003_techdeck_obstacle_pack.md) | [`003_critic`](../critic_ralph/reviews/003_techdeck_obstacle_pack_critic.md) | `04_test_print` | **4 watertight (`v1.2`)** | **`83.0 / 100`** | **`REVISE` (Coupon Ready)** | `UNTESTED` |
| `002` | [`002_rc_crawler_garage_kit.md`](./002_rc_crawler_garage_kit.md) | [`002_critic`](../critic_ralph/reviews/002_rc_crawler_garage_kit_critic.md) | `04_test_print` | **5 watertight (`v1.3`, `198.93 g` / `183.48 g` kit, `100%` DFM)** | **`82.5 / 100`** | **`REVISE` (Coupon Ready)** | `UNTESTED` |
| `001` | [`001_dx8_transmitter_stand.md`](./001_dx8_transmitter_stand.md) | [`001_critic`](../critic_ralph/reviews/001_dx8_transmitter_stand_critic.md) | `04_test_print` | **3 watertight (`v1.3`)** | **`82.0 / 100`** | **`REVISE` (Coupon Ready)** | `UNTESTED` |
| `005` | [`005_static_heli_rack.md`](./005_static_heli_rack.md) | [`005_critic`](../critic_ralph/reviews/005_static_heli_rack_critic.md) | `04_test_print` | 3 watertight | **`76.0 / 100`** | **`REVISE` (Coupon Ready)** | `UNTESTED` |
| `004` | [`004_parametric_sculpted_ring.md`](./004_parametric_sculpted_ring.md) | [`004_critic`](../critic_ralph/reviews/004_parametric_sculpted_ring_critic.md) | `02_cad` | `ring_studio/` (`manifold3d 4.0` fixed!) | **`72.5 / 100`** | **`REVISE`** | `UNTESTED` |

> **Wave 2 Studio Upgrades:** Added [`product_studio/`](../product_studio/) (exact `3d_ring_creator` sidecar replica with live 3D physics + DFM engines & `40/40` passing pytest suite: `15` physics/DFM/mech + `25` FastAPI fuzz) and [`worker_ralph/cad/mech_primitives.py`](../worker_ralph/cad/mech_primitives.py) (6-part reusable P1S FDM mechanical primitives library: involute spur gear, double-shear clevis, M3 heat-set boss, print-in-place hinge, snap ball-socket, nozzle-safe claw).
