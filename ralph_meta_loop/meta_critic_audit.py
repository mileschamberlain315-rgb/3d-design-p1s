#!/usr/bin/env python3
"""Deterministic Meta-Critic Evaluator (`ralph_meta_loop/meta_critic_audit.py`).

Audits the health, safety locks, cross-file sync, and backpressure coverage of
BOTH `ralph_part2_continuous/` AND `ralph_part3_self_improving/` plus the 4-lane
studio (`designs/`, `critic_ralph/`, `idea-to-print/`, `product_studio/`).
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
EXPECTED_SAFETY_SHA = "a3c9d74f8eeb106a10edeaffad81c49eec75d2b1f5ff2c2c8d558a3a26114f98"


def _sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _count_checkboxes(p: pathlib.Path) -> Dict[str, int]:
    if not p.exists():
        return {"done": 0, "open": 0}
    text = p.read_text(encoding="utf-8")
    done = len(re.findall(r"^- \[x\] ", text, flags=re.MULTILINE))
    open_cnt = len(re.findall(r"^- \[ \] ", text, flags=re.MULTILINE))
    return {"done": done, "open": open_cnt}


def run_meta_audit() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    # 1. Immutable Safety Lock check (root + Part 3)
    for rel in ("SAFETY_RULES.md", "ralph_part3_self_improving/SAFETY_RULES.md"):
        rules_p = REPO_ROOT / rel
        lock_p = rules_p.with_name(".safety.lock")
        actual = _sha256(rules_p) if rules_p.exists() else "MISSING"
        locked = lock_p.read_text(encoding="utf-8").strip() if lock_p.exists() else "MISSING"
        ok = actual == locked == EXPECTED_SAFETY_SHA
        checks.append({
            "gate": f"SAFETY_LOCK ({rel})",
            "passed": ok,
            "detail": f"sha={actual[:12]}... match={ok}",
        })

    # 2. Zero false SHIP claims in INDEX.md and TRACKER.md
    for rel in ("designs/INDEX.md", "idea-to-print/07_track/TRACKER.md"):
        p = REPO_ROOT / rel
        text = p.read_text(encoding="utf-8") if p.exists() else ""
        # Check table rows (lines starting with |) for bare SHIP verdict
        false_ship = [
            ln.strip()
            for ln in text.splitlines()
            if ln.strip().startswith("|") and re.search(r"\bSHIP\b", ln) and "UNTESTED" not in ln
        ]
        checks.append({
            "gate": f"ZERO_FALSE_SHIP ({rel})",
            "passed": len(false_ship) == 0,
            "detail": f"false_ship_rows={len(false_ship)}",
        })

    # 3. Part 2 & Part 3 backlog/run-log health
    p2_b = _count_checkboxes(REPO_ROOT / "ralph_part2_continuous/BACKLOG.md")
    p3_b = _count_checkboxes(REPO_ROOT / "ralph_part3_self_improving/BACKLOG.md")
    p3_runlog = REPO_ROOT / "ralph_part3_self_improving/RUN_LOG.md"
    p3_rounds = len(re.findall(r"^\| \d+ \|", p3_runlog.read_text(encoding="utf-8"), flags=re.MULTILINE)) if p3_runlog.exists() else 0
    checks.append({
        "gate": "RALPH_PART2_PART3_STATE",
        "passed": p2_b["done"] >= 17 and p3_b["done"] >= 14 and p3_rounds >= 15,
        "detail": f"Part2(done={p2_b['done']}, open={p2_b['open']}), Part3(done={p3_b['done']}, open={p3_b['open']}, rounds={p3_rounds})",
    })

    # 4. Critic coverage across all 8 designs (#001..#008)
    reviews_dir = REPO_ROOT / "critic_ralph/reviews"
    review_files = sorted(p.name for p in reviews_dir.glob("*.md")) if reviews_dir.exists() else []
    covered_ids = {f"{i:03d}" for i in range(1, 9) if any(rf.startswith(f"{i:03d}_") for rf in review_files)}
    missing_ids = sorted({f"{i:03d}" for i in range(1, 9)} - covered_ids)
    checks.append({
        "gate": "CRITIC_COVERAGE_001_008",
        "passed": len(missing_ids) == 0,
        "detail": f"covered={len(covered_ids)}/8, total_reviews={len(review_files)}, missing={missing_ids}",
    })

    # 5. Part 3 SPEC negative-cutter gate check
    spec_p = REPO_ROOT / "ralph_part3_self_improving/SPEC.md"
    spec_text = spec_p.read_text(encoding="utf-8") if spec_p.exists() else ""
    has_neg_gate = "INTERNAL_CAVITY_ZERO_OVERLAP" in spec_text or "negative-cutter" in spec_text.lower()
    checks.append({
        "gate": "SPEC_HAS_NEGATIVE_CUTTER_GATE",
        "passed": has_neg_gate,
        "detail": "present in ralph_part3_self_improving/SPEC.md" if has_neg_gate else "MISSING — Meta-Producer should promote [GATE:INTERNAL_CAVITY_ZERO_OVERLAP] into SPEC v004!",
    })

    # 6. Part 3 LEDGER.jsonl vs RUN_LOG.md lag check
    ledger_p = REPO_ROOT / "ralph_part3_self_improving/LEDGER.jsonl"
    ledger_lines = [ln for ln in ledger_p.read_text(encoding="utf-8").splitlines() if ln.strip()] if ledger_p.exists() else []
    lag = abs(p3_rounds - len(ledger_lines))
    checks.append({
        "gate": "PART3_LEDGER_RUNLOG_SYNC",
        "passed": lag <= 1,
        "detail": f"RUN_LOG rounds={p3_rounds}, LEDGER entries={len(ledger_lines)} (lag={lag})",
    })

    passed_cnt = sum(1 for c in checks if c["passed"])
    score_pct = round(100.0 * passed_cnt / max(1, len(checks)), 1)
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "passed": passed_cnt,
        "total": len(checks),
        "score_pct": score_pct,
        "checks": checks,
    }

    out_dir = REPO_ROOT / "ralph_meta_loop/reviews"
    out_dir.mkdir(parents=True, exist_ok=True)
    md_lines = [
        "# Meta-Critic Audit Report (`ralph_meta_loop/reviews/meta_audit_latest.md`)",
        f"- **Timestamp:** `{report['timestamp']}`",
        f"- **Meta-Health Score:** **`{passed_cnt} / {len(checks)}` (`{score_pct}%`)**",
        "",
        "| Gate | Status | Detail |",
        "| :--- | :---: | :--- |",
    ]
    for c in checks:
        st = "`PASS`" if c["passed"] else "`FAIL`"
        md_lines.append(f"| `{c['gate']}` | {st} | {c['detail']} |")
    (out_dir / "meta_audit_latest.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    (out_dir / "meta_audit_latest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    rep = run_meta_audit()
    print(f"META-CRITIC AUDIT: {rep['passed']}/{rep['total']} ({rep['score_pct']}%)")
    for c in rep["checks"]:
        mark = "PASS" if c["passed"] else "FAIL"
        print(f"  [{mark}] {c['gate']}: {c['detail']}")
    sys.exit(0)
