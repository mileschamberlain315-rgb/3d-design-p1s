# Ralph Loop Config (`ralph_loop_config.md`)

> Connects **Part 1 (`phase 1 3d design/plan_ralph.py`)** and **Part 2 (`continuous_ralph.py`)** across the 4 strictly separated agent lanes.

## Hardware Context (Pinned)
- **Printer:** Bambu Lab P1S (`256×256×256 mm` enclosed CoreXY, stock `0.4 mm` stainless nozzle)
- **Filaments On Hand:** `PLA Orange`, `PLA White`, `White Support PLA` (support-interface layer only)
- **RC Radio On Hand:** `Spektrum DX8` (`DSMX/DSM2`)
- **Recommended Low-Cost Electronics (Hero #006 T-Rex):**
  - Rx: **Lemon Rx LM0080** 6-ch DSMP/DSMX (`42×23 mm`, `2.3 g`, ~$19.99) *(Alt: **Spektrum AR620** `32.1×26.4×17.9 mm`, `8 g`, antenna-less)*
  - Neck Pitch: **DS3218MG** (`40.0×20.0×40.5 mm`, `19 kg·cm @ 5V / 21.5 kg·cm @ 6.8V`, 25T spline)
  - Neck Yaw: **MG996R** (`40.7×19.7×42.9 mm`, `9.4 kg·cm @ 4.8V / 11 kg·cm @ 6V`, metal gear)
  - Jaw + Forearms: **MG90S** (`22.8×12.2×28.5 mm`, `1.8–2.2 kg·cm`, 20T spline, metal gear)
  - Power: **Hobbywing 5V/6V 5A UBEC** + 2S LiPo (or regulated 6V 5A wall adapter for desk display)

## Loop Cadence
```
Step 1: ref_ralph     → Inspect reference_inputs/ & videos (80-rule teardown)
Step 2: worker_ralph  → Create/upgrade designs/NNN_<slug>.md + .scad/.py + STL validation + varA/varB/varC
Step 3: critic_ralph  → Score 200-rule rubric (10×20, 100 pts) + Hard 20 Don'ts/Do's gate
Step 4: Meta-Critic   → Check lane drift, sync designs/INDEX.md, update MEMORY.md & DIGEST.md
Step 5: website_ralph → Rebuild dashboard/index.html + dashboard/trex_viewer.html + sidebar artifacts
Step 6: Git Commit    → Commit round artifacts & report
```

## Hard Gate Rules Enforced Every Round
- `critic_ralph/HARD_20_DONTS_AND_20_DOS.md` — ANY critical fail blocks `SHIP`.
- Physical test print required in `idea-to-print/07_track/TRACKER.md` before upgrading status from `READY_FOR_TEST_PRINT` / `REVISE` to `SHIP`.
- `trimesh` / `manifold3d` watertightness check required for every generated `.stl`.
- `varA` / `varB` / `varC` test-print coupon required before recommending any >3-hour hero print.

## Mandatory Post-Loop Report (After EVERY Round)
1. **What I Need / Wish I Had** — caliper measurements, failed test-print photos, ring-maker params, filament choices, missing angles.
2. **Anything Running Wrong or Out of Sync** — stale `INDEX.md`, dashboard lag, rule drift, or cross-agent boundary issues.
