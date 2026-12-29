# Phase 1 Worker Rules (`phase 1 3d design/WORKER_RULES.md`)

1. Complete **1 step per fresh worker run** — never hand-wave future steps.
2. Read `STATE.md` and only the dependency files listed in `[deps:...]` for your locked step.
3. Write concrete, real engineering/business deliverables directly to `artifacts/SXXX.md`.
4. Always cite real Bambu Lab P1S limits (`256×256×256 mm`, `0.4 mm` stainless nozzle, PLA Orange/White/Support-PLA interface) and `rules/DEMOGRAPHIC.md` (18–45+ collectors).
5. Finish cleanly with:
   `python3 plan_ralph.py finish --step SXXX --verify-artifact --summary '...'`
6. If human input (caliper measurement, quote, login, photo) is genuinely required, mark `[!]` honestly with `--status blocked` instead of hallucinating.
