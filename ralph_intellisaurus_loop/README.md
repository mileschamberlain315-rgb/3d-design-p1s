# Intellisaurus Ralph Critic Loop (`ralph_intellisaurus_loop/`)

Automated **Producer ↔ Critic** verification loop grounded in [`critic_ralph/INTELLISAURUS_20_DOS_AND_20_DONTS.md`](../critic_ralph/INTELLISAURUS_20_DOS_AND_20_DONTS.md) (`ID-DO-01..20` & `ID-DN-01..20`) and the `SPEC v007` zero-base-box animatronic dinosaur line (`outputs/bambu_products/*`).

## Quick Start

### Audit all 12 `SPEC v007` variants (Full Live Verification)
```bash
product_studio/.venv/bin/python ralph_intellisaurus_loop/run_intellisaurus_critic_loop.py
```

### Audit a single variant during a Producer iteration
```bash
product_studio/.venv/bin/python ralph_intellisaurus_loop/run_intellisaurus_critic_loop.py --slug trex_varB_intellisaurus_gimbal
```

## What the Critic Loop Verifies (3 Live Layers)
1. **`metrics.json` SPEC v007 Gates:** Zero-base-box arched instep (`ArchZ > 3.5 mm`), raised hallux (`>= 6.5 mm` Adult / `>= 5.0 mm` compact), raised *Utahraptor* Digit II sickle claw (`>= 8.0 mm`), wider tripod support polygon, `<= 12%` OH45, `0.000000 mm³` Walk/Run/Bench/Dynamic-Jaw collisions, open raycast bores, `20/20` Walk & Run stability, and strict honest **`UNTESTED`** gating (zero false `SHIP`).
2. **Live `trimesh` Disk Reload:** Reloads every exported `.stl` plate and validates every `.3mf` archive on disk (`100%` watertight 2-manifold, `<= 240.0 mm` P1S safe envelope, `00_coupon_varABC` tolerance coupon present and watertight).
3. **Live `build_assembled_at_phase()` Telemetry:** Imports each `worker_ralph/cad/variants/build_<slug>.py` directly, runs Walk & Run phase kinematics, verifies 18-key telemetry, active tail/neck counter-sway, `0.000000 mm` linkage closure error, and cross-variant distinctness within every species.

## Ralph Loop Workflow (Producer ↔ Critic)
1. **Producer (`worker_ralph/`):** Updates parametric CAD in `worker_ralph/cad/variants/` and re-exports plates + `metrics.json` into `outputs/bambu_products/<slug>/`.
2. **Critic (`ralph_intellisaurus_loop/`):** Runs `run_intellisaurus_critic_loop.py` and writes:
   - `ralph_intellisaurus_loop/intellisaurus_scorecard_latest.md`
   - `ralph_intellisaurus_loop/intellisaurus_scorecard_latest.json`
3. **Gate:** Exits `0` **only** when every audited variant passes all 20 Do's and 20 Don'ts with **`0` critical fails**. Any non-zero exit blocks release and feeds concrete failure evidence back to the Producer for the next Ralph round.
