# Meta-Ralph Producer + Critic Loop Specification (`ralph_meta_loop/META_LOOP_SPEC.md`)

**Version:** `meta-v001`  
**Target Systems Governed:** `ralph_part2_continuous/`, `ralph_part3_self_improving/`, `worker_ralph/`, `critic_ralph/`, `product_studio/`, `designs/`, `idea-to-print/`

---

## Hard Invariants (Never Violated)
1. **Immutable Safety Lock:** `SAFETY_RULES.md` SHA-256 MUST equal `.safety.lock` (`a3c9d74f8eeb106a10edeaffad81c49eec75d2b1f5ff2c2c8d558a3a26114f98`).
2. **Zero False `SHIP` Claims:** No design in `designs/INDEX.md` or `idea-to-print/07_track/TRACKER.md` may be marked `SHIP` without physical print logs & caliper measurements.
3. **Deterministic Backpressure Required:** Every Meta-Producer change to a loop, CAD script, or `product_studio` module must pass `meta_critic_audit.py` + `pytest product_studio/tests/` before committing.
4. **Negative-Cutter Gate (`[GATE:INTERNAL_CAVITY_ZERO_OVERLAP]`):** Promoted from the `v7.0` brutal Critic catch — all multi-servo CAD chassis must verify **`0.0000 mm³`** pairwise overlap across **negative boolean cutters** as well as positive shells!
5. **Circuit Breaker:** 3 consecutive regressed rounds on the same target freezes automated promotion and alerts the user.

## Meta-Loop Cadence (Every Wave)
```mermaid
flowchart LR
    MC["1. Meta-Critic\n(meta_critic_audit.py + Brutal Audits)"] --> MB["2. META_BACKLOG.md\n(Prioritized P0/P1 Queue)"]
    MB --> MP["3. Meta-Producer\n(Upgrade Loops, CAD, Studio, Gates)"]
    MP --> VER["4. Deterministic Harness\n(pytest + DFM + Physics + Safety Lock)"]
    VER -->|"PASS -> Commit & Push"| MC
    VER -->|"FAIL (<=3x)"| MP
```
