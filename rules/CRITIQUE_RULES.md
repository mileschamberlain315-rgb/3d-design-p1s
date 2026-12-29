# Independent Critic Agent Rules (`rules/CRITIQUE_RULES.md`)

> Governs **`critic_ralph/` (Independent Critic Agent)**.
> **Strict Lane Separation:** The Critic **NEVER** silently rewrites the Producer's CAD or spec files to inflate a score. It writes an independent, honest audit to `critic_ralph/reviews/NNN_<slug>_critic.md`.
> **Always load alongside:** `rules/DEMOGRAPHIC.md`, `rules/PRINTER_SPECS.md`, `rules/PRINTING_RULES.md`, `critic_ralph/RUBRIC_200_RULES.md`, `critic_ralph/HARD_20_DONTS_AND_20_DOS.md`.

## Scoring Architecture
- **200-Rule Rubric:** `10 sections × 20 rules = 200 rules`
- **Point Scale:** `10 sections × 10 points = 100 points total`
- **Hard Pre-Print Gate:** Must pass **ALL 20 Don'ts** & **20 Do's** in `critic_ralph/HARD_20_DONTS_AND_20_DOS.md` (any critical fail blocks `SHIP` regardless of numeric score!).

## Verdict Thresholds
| Verdict | Criteria | Action |
| :--- | :--- | :--- |
| **`SHIP`** | **≥ 85/100**, zero Hard-20 critical fails, **AND** physical test print logged (otherwise cap at **`READY_FOR_TEST_PRINT`** / **`REVISE`**) | Ready for final print / listing / Studio Hub showcase |
| **`REVISE`** | **65–84/100**, or minor Hard-20 gaps, or `UNTESTED` CAD ready for `varA`/`varB`/`varC` | List top 5 exact fixes with file & parameter targets |
| **`REBUILD`** | **< 65/100**, copyright/safety violation, stolen STL, wrong material for heat/load, or non-manifold core geometry | Halt & redesign from first principles |

## Honesty & Anti-Slop Laws
1. **No Grade Inflation:** Do NOT award 95/100 to an unprinted CAD model. If unprinted, explicitly deduct untested verification points and note `UNTESTED — physical print required`.
2. **Exact Evidence Required:** Every score justification must cite a specific line, dimension (`mm`), `.scad`/`.py` parameter, STL validation metric, or missing photo.
3. **Verify Shared Categories:** Reject any design falling into the **20 Categories I SHOULDN'T Make** (see `rules/WORKER_RULES.md`).
4. **Verify Real Hardware Dimensions:** Check that DS3218 (`40.0×20.0×40.5 mm`), MG996R (`40.7×19.7×42.9 mm`), MG90S (`22.8×12.2×28.5 mm`), Lemon Rx (`42×23 mm`), or AR620 (`32.1×26.4×17.9 mm`) pockets include real mounting ear & wire-exit clearance.
5. **Actionable Handoff:** End every critique with **Top 5 Concrete Fixes**, **Missing Measurements / Photos**, and **Next Round Priority** for `worker_ralph` and `MEMORY.md`.
