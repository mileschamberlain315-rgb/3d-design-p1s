# Ralph Loops & Self-Improving Meta-Critic Research (`ralph_meta_loop/`)

**Date:** 2026-12-30  
**Scope:** Synthesis of Geoff Huntley's Ralph Wiggum Loop, `breadforthehumans/ralph_tutorial` (Part 1–3), and industrial bi-level Meta-Critic / Producer-Evaluator architectures applied to our `3d-design-p1s` Bambu Lab P1S robotics studio.

---

## 1. Core Principles of the Ralph Wiggum Loop (Geoffrey Huntley)
1. **Fresh Context Every Iteration (Zero Context Rot):** Instead of endlessly compacting one bloated conversation, terminate and respawn a fresh agent per atomic task slice so every round starts sharp.
2. **State Lives on Disk, Never in Chat Memory:** All progress persists in versioned repository files (`BACKLOG.md`, `RUN_LOG.md`, `LEDGER.jsonl`, `MEMORY.md`, `DIGEST.md`) and Git commits.
3. **Deterministic Backpressure (Eval Harness):** Agents never self-grade on vibes alone. Every task must survive hard external resistance:
   - Python unit tests (`pytest` — currently `55/55`)
   - Exact `manifold3d` boolean collision checks (`0.0000 mm³` positive AND negative cutters!)
   - `dfm_engine.py` watertightness, P1S `<=240 mm` envelope, `0` sealed voids, `0` floating shells
   - `physics_engine.py` rigid-body `20/20` bipedal stability with real RC hardware masses
   - Möller–Trumbore raycast through-bore verification

---

## 2. Bi-Level Self-Improving Architecture (Meta-Ralph on Top of Part 3)

| Layer | Folder | Role | What It Optimizes |
| :--- | :--- | :--- | :--- |
| **Inner Execution Loop** | `worker_ralph/`, `critic_ralph/`, `ralph_part2_continuous/` | Designs CAD, writes firmware, runs 200-rule Critic audits | Individual products (`#001`–`#008`), `product_studio/` |
| **Self-Improving SPEC Loop** | `ralph_part3_self_improving/` | Evolves `SPEC.md` (`v001 → v003 → v004`) when inner gates miss real failure modes | Verification gates (`[GATE:CAD_DFM_ASSERT]`, `[GATE:COLLISION_FREE_PIP]`, etc.) |
| **Outer Meta-Ralph Loop (NEW)** | **`ralph_meta_loop/`** | **Meta-Producer + Meta-Critic auditing Part 2 & Part 3 themselves!** | Loop health, drift prevention, stale ledger/metric sync, gate coverage, and harness reliability |

---

## 3. Anti-Drift & Anti-Reward-Hacking Controls (Non-Negotiable)
1. **Immutable Safety Lock (`.safety.lock`):** No inner or outer loop may modify `SAFETY_RULES.md`, `.safety.lock`, or bypass `UNTESTED` / `SHIP` physical print gates.
2. **Role Separation (Producer ≠ Evaluator ≠ Meta-Critic):**
   - **Producer** builds CAD/code/UI without touching Critic reviews or safety locks.
   - **Independent Critic** verifies against executable physics/DFM/collision harnesses, never blindly trusting Producer metrics.
   - **Meta-Critic (`meta_critic_audit.py`)** audits cross-loop consistency (ledger staleness, dry-round ratio, missing tests, negative-cutter blind spots) and queues surgical upgrades in `META_BACKLOG.md`.
3. **Monotonic Improvement Rule:** A new `SPEC` version or CAD revision only replaces the active default when it **strictly passes every previous gate PLUS the newly added gate** (e.g., `v7.1` fixed the `2,074.8 mm³` negative-cutter blind spot that `v7.0`'s positive-shell gate missed!).
4. **Circuit Breaker:** If any loop produces **3 consecutive failed/regressed rounds** on the same target, freeze automated promotion and log a blocking diagnostic in `META_RUN_LOG.md`.
