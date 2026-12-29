#!/usr/bin/env python3
"""
self_improving_ralph.py — Part 3: Continuous Ralph + Self-Review
----------------------------------------------------------------
Pure Python 3 standard library. Zero AI API calls.
All real AI thinking (including spotting repeated ideas & synonyms!) is done by AGY.

The big idea:
  Work over time -> Check simple round notes -> Ask AGY to do a Self-Review ->
  Safely update SPEC.md (without touching locked SAFETY_RULES.md) ->
  Compare Version 1 vs. Version 2 -> Keep what helped or UNDO what got worse!

Why NO fancy word-counting math here?
  Word math fails on synonyms ("dentist" vs. "dental office", "bakery" vs. "pastry shop").
  AGY actually reads meaning — and as AGY gets smarter and cheaper over time,
  handing AGY the plain recent round notes only gets better!

5 Simple Safety Nets Built In:
  1. Plain Round Notes     — Saves each round in `round_notes/round_XXXX.json` + `LEDGER.jsonl`.
  2. Simple Checkup Triggers — Pauses for a Self-Review every `review_every` rounds,
                               OR early after 3 dry rounds in a row, low average
                               usefulness (0–5), or lots of repeat/empty rounds.
  3. Locked Safety Rules   — Checks `SAFETY_RULES.md` is untouched and every
                               `[LOCKED:...]` tag stays inside every new `SPEC.md`.
  4. Saved Version History — Keeps `spec_history/SPEC_v00N.md` + `SPEC_CHANGELOG.md`
                               with why each change was tried and what to watch.
  5. Compare & Undo        — `compare-versions` compares v1 vs v2 vs v3 cleanly;
                               `undo-spec` restores a better earlier version anytime.

Quick start (run in a brand-new folder OUTSIDE ralph_tutorial):
  mkdir ~/adaptive_hunter && cd ~/adaptive_hunter
  python3 /path/to/ralph_tutorial/part_3_self_improving_ralph/self_improving_ralph.py init \
    --role sales_lead_hunter --name "Adaptive Lead Hunter" --standalone
  python3 self_improving_ralph.py checkup
  python3 self_improving_ralph.py next --dry-run
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROLES_DIR = SCRIPT_DIR / "roles"
DEFAULT_SAFETY_FILE = SCRIPT_DIR / "SAFETY_RULES.md"

LENSES = ["discover", "verify", "challenge", "synthesize", "maintain"]
PRIORITIES = ["p0", "p1", "p2"]
VERDICTS = ["NEW", "UPDATED", "NO_SIGNAL", "DEAD_END", "DUPLICATE", "REPLENISHED", "SELF_REVIEW"]

LOCKED_TAG_RE = re.compile(r"\[LOCKED:[A-Z0-9_]+\]")
ITEM_RE = re.compile(r"^\s*-\s*\[(?P<mark>[ xX~])\]\s+(?P<body>.+?)\s*$")
TAG_RE = re.compile(r"\[(?P<tag>[^\[\]]+)\]")
ADJECTIVES = ["steady", "curious", "sharp", "calm", "bright", "clever", "nimble", "kind"]
NOUNS = ["scout", "owl", "otter", "badger", "compass", "lantern", "beacon", "acorn"]


# ---------------------------------------------------------------------------
# Paths, Safety Lock & Engine-Repo Guard
# ---------------------------------------------------------------------------

def get_workdir(explicit_dir: str | None = None) -> Path:
    return Path(explicit_dir).resolve() if explicit_dir else Path.cwd().resolve()


def _is_engine_repo(workdir: Path) -> bool:
    if (workdir / "part_3_self_improving_ralph").is_dir() and (workdir / "tutorials").is_dir():
        return True
    if workdir.name in ("part_1_plan_ralph", "part_2_continuous_ralph", "part_3_self_improving_ralph"):
        if (workdir / "roles").is_dir() or (workdir / "templates").is_dir():
            return True
    res = subprocess.run(
        ["git", "remote", "get-url", "origin"], cwd=workdir, capture_output=True, text=True
    )
    return res.returncode == 0 and "ralph_tutorial" in res.stdout.lower()


def guard_against_engine_dir(workdir: Path, allow_engine_dir: bool) -> None:
    if allow_engine_dir:
        return
    if _is_engine_repo(workdir):
        print(
            "🛑 Safety stop: You are inside the `ralph_tutorial` repo itself!\n"
            "   Create a separate folder for your project first:\n\n"
            "     mkdir ~/adaptive_hunter && cd ~/adaptive_hunter\n"
            "     python3 /path/to/ralph_tutorial/part_3_self_improving_ralph/self_improving_ralph.py init "
            "--role sales_lead_hunter --name \"Adaptive Hunter\" --standalone\n\n"
            "   (Pass --allow-engine-dir only if you deliberately want to override.)"
        )
        sys.exit(2)


def _paths(workdir: Path) -> dict[str, Path]:
    return {
        "spec": workdir / "SPEC.md",
        "safety": workdir / "SAFETY_RULES.md",
        "safety_lock": workdir / ".safety.lock",
        "spec_history": workdir / "spec_history",
        "changelog": workdir / "SPEC_CHANGELOG.md",
        "config": workdir / "LOOP_CONFIG.md",
        "backlog": workdir / "BACKLOG.md",
        "memory": workdir / "MEMORY.md",
        "digest": workdir / "DIGEST.md",
        "ledger": workdir / "LEDGER.jsonl",
        "run_log": workdir / "RUN_LOG.md",
        "round_notes": workdir / "round_notes",
        "reviews": workdir / "reviews",
        "findings": workdir / "findings",
        "active_mode": workdir / ".active_mode.json",
    }


def _ensure_initialized(paths: dict[str, Path]) -> None:
    if not paths["config"].exists() or not paths["spec"].exists() or not paths["safety"].exists():
        print("❌ This folder is not set up for Part 3 yet. Run `init` first.")
        sys.exit(1)


def file_fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract_locked_tags(text: str) -> set[str]:
    return set(LOCKED_TAG_RE.findall(text))


# ---------------------------------------------------------------------------
# Time & Simple Helpers
# ---------------------------------------------------------------------------

def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def format_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds")


def parse_iso(value: str) -> datetime | None:
    text = value.strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:48] or "topic"


def get_agent_id(_workdir: Path, explicit: str | None = None) -> str:
    if explicit and explicit.strip():
        return re.sub(r"[^a-zA-Z0-9_-]", "_", explicit.strip())
    return f"{random.choice(ADJECTIVES)}_{random.choice(NOUNS)}_{random.randint(10, 99)}"


def _clean_cell(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("|", "/")).strip()


# ---------------------------------------------------------------------------
# Config, Ledger, Backlog & Safety Check
# ---------------------------------------------------------------------------

def read_config(path: Path) -> dict[str, str]:
    cfg: dict[str, str] = {}
    if not path.exists():
        return cfg
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*-\s*\*\*([a-zA-Z0-9_]+):\*\*\s*(.*?)\s*$", line)
        if m:
            cfg[m.group(1)] = m.group(2)
    return cfg


def write_config(path: Path, cfg: dict[str, str]) -> None:
    ordered = [
        "role", "project_name", "owner", "spec_version", "version_start_round",
        "next_lens", "started_at", "deadline_at", "duration_hours",
        "total_rounds", "max_rounds", "daily_round_cap", "min_queue",
        "review_every", "checkup_window", "useful_floor",
        "dry_streak_limit", "dry_rate_limit", "default_cooldown_days", "stale_lock_minutes",
    ]
    lines = ["# Part 3 Self-Improving Ralph — Settings", ""]
    for k in ordered:
        if k in cfg:
            lines.append(f"- **{k}:** {cfg[k]}")
    for k, v in cfg.items():
        if k not in ordered:
            lines.append(f"- **{k}:** {v}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_ledger(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        return []
    rows: list[dict[str, object]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return rows


def append_ledger(path: Path, rec: dict[str, object]) -> None:
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def parse_backlog(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        return []
    items: list[dict[str, object]] = []
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        m = ITEM_RE.match(line)
        if not m:
            continue
        mark = m.group("mark").lower()
        body = m.group("body").strip()
        tags = TAG_RE.findall(body)
        lens, priority, topic_key, approach, agent, locked_at = LENSES[0], "p1", "", "default", "", ""
        for t in tags:
            tl = t.lower()
            if tl in LENSES:
                lens = tl
            elif tl in PRIORITIES:
                priority = tl
            elif tl.startswith("topic:"):
                topic_key = t.split(":", 1)[1].strip()
            elif tl.startswith("approach:"):
                approach = t.split(":", 1)[1].strip()
            elif tl.startswith("agent:"):
                raw_a = t.split(":", 1)[1].strip()
                if "@" in raw_a:
                    agent, locked_at = raw_a.split("@", 1)
                else:
                    agent = raw_a
        clean = re.sub(r"\s+", " ", TAG_RE.sub("", body)).strip()
        items.append({
            "line_index": idx,
            "mark": mark,
            "lens": lens,
            "priority": priority,
            "topic_key": topic_key or slugify(clean),
            "approach": approach,
            "agent": agent,
            "locked_at": locked_at,
            "text": clean,
        })
    return items


def _update_item_line(path: Path, line_index: int, new_mark: str, add_agent: str | None = None, clear_agent: bool = False) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    m = ITEM_RE.match(lines[line_index])
    if not m:
        raise ValueError(f"Line {line_index + 1} is not a backlog item.")
    body = m.group("body").strip()
    if clear_agent or add_agent:
        body = re.sub(r"\[agent:[^\[\]]+\]\s*", "", body).strip()
    if add_agent:
        body = f"[agent:{add_agent}@{format_iso(utc_now())}] {body}"
    lines[line_index] = f"- [{new_mark}] {body}"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _lock_is_stale(locked_at: str, stale_minutes: float) -> bool:
    if not locked_at:
        return False
    dt = parse_iso(locked_at)
    if not dt:
        return False
    return (utc_now() - dt).total_seconds() >= stale_minutes * 60.0


def verify_safety_rules(paths: dict[str, Path], candidate_spec_text: str | None = None) -> list[str]:
    """Check that locked SAFETY_RULES.md was not changed and all [LOCKED:...] tags remain."""
    problems: list[str] = []
    if not paths["safety"].exists() or not paths["safety_lock"].exists():
        return ["Missing SAFETY_RULES.md or .safety.lock file."]
    expected = paths["safety_lock"].read_text(encoding="utf-8").strip()
    actual = file_fingerprint(paths["safety"])
    if actual != expected:
        problems.append("SAFETY_RULES.md was edited! Locked safety rules cannot be changed by the agent.")
    needed = extract_locked_tags(paths["safety"].read_text(encoding="utf-8"))
    if candidate_spec_text is not None:
        missing = sorted(needed - extract_locked_tags(candidate_spec_text))
        if missing:
            problems.append("Proposed SPEC.md removed locked safety rule(s): " + ", ".join(missing))
    return problems


# ---------------------------------------------------------------------------
# Simple Checkup & Version Comparison (Zero Word Math — AGY Judges Meaning!)
# ---------------------------------------------------------------------------

def _round_useful_score(rec: dict[str, object]) -> float:
    return float(rec.get("useful", rec.get("novelty", 0)))


def compute_checkup(cfg: dict[str, str], rows: list[dict[str, object]]) -> dict[str, object]:
    """Compute simple plain-English counts to decide when AGY should do a Self-Review."""
    spec_ver = int(cfg.get("spec_version", "1") or "1")
    window = int(cfg.get("checkup_window", "6") or "6")
    useful_floor = float(cfg.get("useful_floor", "2.0") or "2.0")
    dry_streak_limit = int(cfg.get("dry_streak_limit", "3") or "3")
    dry_rate_limit = float(cfg.get("dry_rate_limit", "0.50") or "0.50")
    review_every = int(cfg.get("review_every", "8") or "8")

    version_work = [
        r for r in rows
        if r.get("mode") == "work" and int(r.get("spec_version", 1)) == spec_ver
    ]
    recent = version_work[-window:]

    scores = [_round_useful_score(r) for r in recent]
    avg_useful = (sum(scores) / len(scores)) if scores else None

    dry_streak = 0
    for r in reversed(version_work):
        if int(r.get("hits", 0)) == 0:
            dry_streak += 1
        else:
            break

    dry_verdicts = {"NO_SIGNAL", "DEAD_END", "DUPLICATE"}
    dry_count = sum(1 for r in recent if str(r.get("verdict", "")) in dry_verdicts)
    dry_rate = (dry_count / len(recent)) if recent else 0.0

    approach_counts = Counter(str(r.get("approach", "default")) for r in recent)
    top_approach, top_n = approach_counts.most_common(1)[0] if approach_counts else ("none", 0)
    approach_share = (top_n / len(recent)) if recent else 0.0

    reasons: list[str] = []
    if len(recent) >= 3 and avg_useful is not None and avg_useful <= useful_floor:
        reasons.append(f"Average usefulness dropped to {avg_useful:.2f}/5 (checkup trigger: {useful_floor:.2f} or lower)")
    if dry_streak >= dry_streak_limit:
        reasons.append(f"{dry_streak} dry rounds in a row with 0 good finds (trigger: {dry_streak_limit})")
    if len(recent) >= 3 and dry_rate >= dry_rate_limit:
        reasons.append(f"{dry_rate:.0%} of recent rounds came back empty or repeated (trigger: {dry_rate_limit:.0%})")
    if len(recent) >= 5 and approach_share >= 0.80 and top_approach != "default":
        reasons.append(f"Almost every recent round ({approach_share:.0%}) used the same approach: `{top_approach}`")
    if review_every > 0 and len(version_work) >= review_every:
        reasons.append(f"Scheduled checkup: completed {len(version_work)} work rounds on SPEC v{spec_ver:03d}")

    recent_for_agy = [
        {
            "round": r.get("round"),
            "approach": r.get("approach", "default"),
            "verdict": r.get("verdict"),
            "useful": _round_useful_score(r),
            "hits": r.get("hits", 0),
            "searches": r.get("searches", []),
            "friction": r.get("friction", ""),
            "summary": r.get("summary", ""),
        }
        for r in recent
    ]

    return {
        "spec_version": spec_ver,
        "version_work_rounds": len(version_work),
        "window_size": len(recent),
        "avg_useful": round(avg_useful, 2) if avg_useful is not None else None,
        "dry_streak": dry_streak,
        "dry_rate": round(dry_rate, 3),
        "top_approach": top_approach,
        "approach_share": round(approach_share, 3),
        "recent_rounds": recent_for_agy,
        "reasons": reasons,
        "self_review_needed": bool(reasons),
    }


def version_summary_rows(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    by_ver: dict[int, list[dict[str, object]]] = {}
    for r in rows:
        if r.get("mode") != "work":
            continue
        by_ver.setdefault(int(r.get("spec_version", 1)), []).append(r)

    summaries: list[dict[str, object]] = []
    prev_score: float | None = None
    for ver in sorted(by_ver):
        wrows = by_ver[ver]
        n = len(wrows)
        avg_useful = sum(_round_useful_score(r) for r in wrows) / n
        avg_hits = sum(float(r.get("hits", 0)) for r in wrows) / n
        dry_n = sum(1 for r in wrows if str(r.get("verdict", "")) in ("NO_SIGNAL", "DEAD_END", "DUPLICATE"))
        dry_pct = dry_n / n

        score = avg_useful + avg_hits * 0.5 - dry_pct * 1.5
        if n < 2:
            result = "STILL CHECKING"
        elif prev_score is None:
            result = "STARTING POINT"
        elif score >= prev_score + 0.4:
            result = "BETTER" if n >= 3 else "BETTER (early)"
        elif score <= prev_score - 0.4:
            result = "WORSE" if n >= 3 else "WORSE (early)"
        else:
            result = "ABOUT THE SAME"

        summaries.append({
            "version": ver,
            "rounds": n,
            "avg_useful": round(avg_useful, 2),
            "avg_hits": round(avg_hits, 2),
            "dry_rate": round(dry_pct, 2),
            "result": result,
        })
        if n >= 2:
            prev_score = score
    return summaries


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

def available_roles() -> list[str]:
    if not ROLES_DIR.is_dir():
        return []
    return sorted(p.name for p in ROLES_DIR.iterdir() if p.is_dir() and (p / "SPEC.md").is_file())


def cmd_roles(_args: argparse.Namespace) -> None:
    print("Available Starter Roles (Part 3):\n")
    for role in available_roles():
        print(f"  - {role}")


def cmd_init(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    workdir.mkdir(parents=True, exist_ok=True)
    guard_against_engine_dir(workdir, args.allow_engine_dir)
    paths = _paths(workdir)

    if paths["config"].exists() and not args.force:
        print(f"❌ `{paths['config']}` already exists. Pass --force to overwrite.")
        sys.exit(1)

    role_dir = ROLES_DIR / args.role
    if not role_dir.is_dir():
        print(f"❌ Unknown role `{args.role}`.")
        sys.exit(1)

    shutil.copy2(DEFAULT_SAFETY_FILE, paths["safety"])
    paths["safety_lock"].write_text(file_fingerprint(paths["safety"]) + "\n", encoding="utf-8")

    spec_text = (role_dir / "SPEC.md").read_text(encoding="utf-8")
    spec_text = spec_text.replace("{{ROLE_NAME}}", args.name.strip()).replace("{{OWNER}}", args.owner.strip())

    problems = verify_safety_rules(paths, spec_text)
    if problems:
        print("❌ Starter spec is missing locked safety rules:\n  " + "\n  ".join(problems))
        sys.exit(3)

    paths["spec"].write_text(spec_text, encoding="utf-8")
    paths["spec_history"].mkdir(parents=True, exist_ok=True)
    (paths["spec_history"] / "SPEC_v001.md").write_text(spec_text, encoding="utf-8")

    paths["changelog"].write_text(
        "# Spec History & Notes\n\n"
        "Every time the agent updates `SPEC.md`, it writes down what changed, why, and what to watch.\n\n"
        "## v001 — First Version\n"
        f"- **Date:** {format_iso(utc_now())}\n"
        f"- **Role:** `{args.role}`\n"
        "- **Why:** Starting plan.\n",
        encoding="utf-8",
    )

    shutil.copy2(role_dir / "SEED_BACKLOG.md", paths["backlog"])
    extra_mem = ""
    if args.role == "life_manager":
        extra_mem = (
            "\n## Household Basics (Optional — Fill In for Specific Advice; No Passwords/SSNs!)\n"
            "- School district / calendar type: *(e.g. public district or charter)*\n"
            "- Neighborhood / city vs. HOA trash: *(e.g. city pickup)*\n"
            "- Phone OS: *(iPhone or Android)*\n"
            "- Key renewal months: *(e.g. car tags in Feb, property tax in Mar)*\n"
        )
    elif args.role == "sales_lead_hunter":
        extra_mem = "\n## Do Not Contact / Opt-Outs\n- *(Log anyone who opted out permanently here.)*\n"
    paths["memory"].write_text(
        f"# Memory: {args.name.strip()}\n\n## Confirmed Facts\n\n## Rejected / Dead Ends\n\n## Watchlist\n\n## Owner Preferences\n" + extra_mem,
        encoding="utf-8",
    )
    paths["digest"].write_text(f"# Summary Page: {args.name.strip()}\n\n*(Updated over time.)*\n", encoding="utf-8")
    paths["ledger"].write_text("", encoding="utf-8")
    paths["run_log"].write_text(
        "# Run Log\n\n| # | version | mode/lens | approach | verdict | useful | hits | summary |\n"
        "| :--- | :--- | :--- | :--- | :--- | ---: | ---: | :--- |\n",
        encoding="utf-8",
    )
    for d in ("round_notes", "reviews", "findings"):
        paths[d].mkdir(parents=True, exist_ok=True)

    now = utc_now()
    write_config(paths["config"], {
        "role": args.role,
        "project_name": args.name.strip(),
        "owner": args.owner.strip(),
        "spec_version": "1",
        "version_start_round": "1",
        "next_lens": LENSES[0],
        "started_at": format_iso(now),
        "deadline_at": format_iso(now + timedelta(hours=args.hours)),
        "duration_hours": str(args.hours),
        "total_rounds": "0",
        "max_rounds": str(args.max_rounds),
        "daily_round_cap": str(args.daily_cap),
        "min_queue": str(args.min_queue),
        "review_every": str(args.review_every),
        "checkup_window": str(args.window),
        "useful_floor": "2.0",
        "dry_streak_limit": "3",
        "dry_rate_limit": "0.50",
        "default_cooldown_days": "14",
        "stale_lock_minutes": "45",
    })

    if args.standalone:
        if (workdir / "self_improving_ralph.py").resolve() != Path(__file__).resolve():
            shutil.copy2(Path(__file__).resolve(), workdir / "self_improving_ralph.py")

    print(f"🎉 Created `{args.name.strip()}` (SPEC v001) in: {workdir}")
    print("   Locked safety rules: SAFETY_RULES.md")
    print("   Created: SPEC.md, spec_history/SPEC_v001.md, SPEC_CHANGELOG.md, BACKLOG.md, round_notes/, reviews/")


def cmd_checkup(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)

    cfg = read_config(paths["config"])
    rows = read_ledger(paths["ledger"])
    report = compute_checkup(cfg, rows)
    problems = verify_safety_rules(paths, paths["spec"].read_text(encoding="utf-8"))
    report["safety_ok"] = not problems
    report["safety_problems"] = problems

    if args.json:
        print(json.dumps(report, indent=2))
        return

    print("=" * 68)
    print(f"  CHECKUP REPORT — SPEC v{report['spec_version']:03d}")
    print("=" * 68)
    print(f"  Safety rules    : {'OK (locked & intact)' if not problems else 'PROBLEM — needs fix!'}")
    print(f"  Work rounds     : {report['version_work_rounds']} on this version (looking at last {report['window_size']})")
    print(f"  Avg usefulness  : {report['avg_useful'] if report['avg_useful'] is not None else 'n/a'} / 5")
    print(f"  Dry streak      : {report['dry_streak']} in a row")
    print(f"  Empty/repeat %  : {report['dry_rate']:.0%}")
    print(f"  Main approach   : `{report['top_approach']}` ({report['approach_share']:.0%} of recent rounds)")

    if report["recent_rounds"]:
        print("\n  Recent searches & results (for AGY to check for repeats & synonyms!):")
        for r in report["recent_rounds"]:
            srch = "; ".join(r["searches"]) if r["searches"] else "(no searches logged)"
            print(f"    - R{r['round']} [{r['verdict']}, {r['useful']}/5, {r['hits']} hits] searches: {srch}")
            print(f"      -> {r['summary']}")

    if report["reasons"]:
        print("\n  🔔 SELF-REVIEW DUE! Why:")
        for reason in report["reasons"]:
            print(f"     - {reason}")
    else:
        print("\n  ✅ GOING WELL — Keep running normal rounds.")
    print("=" * 68)


def cmd_status(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)
    cfg = read_config(paths["config"])
    rows = read_ledger(paths["ledger"])
    items = parse_backlog(paths["backlog"])
    report = compute_checkup(cfg, rows)
    open_c = sum(1 for i in items if i["mark"] == " ")
    done_c = sum(1 for i in items if i["mark"] == "x")
    max_r = int(cfg.get("max_rounds", "0") or "0")
    total_r = int(cfg.get("total_rounds", "0") or "0")
    state = "STOPPED (max_rounds reached)" if (max_r > 0 and total_r >= max_r) else ("SELF-REVIEW DUE" if report["self_review_needed"] else "ok")
    print(
        f"Role: {cfg.get('project_name')} ({cfg.get('role')}) | SPEC v{int(cfg.get('spec_version', 1)):03d} | "
        f"rounds: {total_r}/{max_r} | open={open_c}, done={done_c} | status: {state}"
    )


def cmd_compare_versions(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)
    summaries = version_summary_rows(read_ledger(paths["ledger"]))
    if not summaries:
        print("No work rounds logged yet.")
        return
    print("| Version | Rounds | Avg Usefulness | Avg Good Finds | Empty/Repeat % | Result |")
    print("| :--- | ---: | ---: | ---: | ---: | :--- |")
    for s in summaries:
        print(
            f"| `v{s['version']:03d}` | {s['rounds']} | {s['avg_useful']:.2f}/5 | {s['avg_hits']:.2f} | "
            f"{s['dry_rate']:.0%} | **{s['result']}** |"
        )


def _format_recent_for_prompt(report: dict[str, object]) -> str:
    recent = report.get("recent_rounds") or []
    if not recent:
        return "  (No recent work rounds yet.)"
    lines = []
    for r in recent:  # type: ignore[union-attr]
        srch = "; ".join(r["searches"]) if r["searches"] else "(none logged)"
        lines.append(
            f"  - Round #{r['round']} ({r['approach']} | {r['verdict']} | useful {r['useful']}/5 | {r['hits']} finds)\n"
            f"    Searches: {srch}\n"
            f"    Summary : {r['summary']}" + (f"\n    Trouble : {r['friction']}" if r.get("friction") else "")
        )
    return "\n".join(lines)


def cmd_next(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    if not args.dry_run:
        guard_against_engine_dir(workdir, args.allow_engine_dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)

    cfg = read_config(paths["config"])
    rows = read_ledger(paths["ledger"])
    max_r = int(cfg.get("max_rounds", "0") or "0")
    total_r = int(cfg.get("total_rounds", "0") or "0")
    if max_r > 0 and total_r >= max_r:
        print(f"STOP: Reached max_rounds ({total_r}/{max_r}).")
        return
    deadline = parse_iso(cfg.get("deadline_at", ""))
    if deadline and utc_now() >= deadline:
        print(f"STOP: Time limit reached ({cfg['deadline_at']}).")
        return

    stale_min = float(cfg.get("stale_lock_minutes", "45") or "45")
    if paths["active_mode"].exists():
        am = json.loads(paths["active_mode"].read_text(encoding="utf-8"))
        if _lock_is_stale(str(am.get("started_at", "")), stale_min) and not args.dry_run:
            paths["active_mode"].unlink()
            print(f"♻️  Auto-released stale `{am.get('mode')}` lock (older than {stale_min:g} min).")
        else:
            print(f"⚠️  A `{am.get('mode')}` round is already open. Finish it or run `unlock`.")
            return

    items = parse_backlog(paths["backlog"])
    locked = [i for i in items if i["mark"] == "~"]
    if locked:
        if _lock_is_stale(str(locked[0]["locked_at"]), stale_min) and not args.dry_run:
            _update_item_line(paths["backlog"], int(locked[0]["line_index"]), " ", clear_agent=True)
            print(f"♻️  Auto-released stale lock on `{locked[0]['topic_key']}` (older than {stale_min:g} min).")
            items = parse_backlog(paths["backlog"])
        else:
            print(f"⚠️  Item already locked: {locked[0]['text']}")
            return

    checkup = compute_checkup(cfg, rows)
    open_items = [i for i in items if i["mark"] == " "]
    min_q = int(cfg.get("min_queue", "3") or "3")
    agent_id = get_agent_id(workdir, args.agent)
    extra_flag = " --allow-engine-dir" if args.allow_engine_dir else ""

    if args.force_review or checkup["self_review_needed"]:
        if args.dry_run:
            print("[DRY RUN] Would start SELF_REVIEW! Reasons: " + "; ".join(checkup["reasons"] or ["asked manually"]))
            return
        paths["active_mode"].write_text(
            json.dumps({"mode": "self_review", "lens": "-", "agent": agent_id, "topic_key": "self_review", "reviewed_spec_version": int(cfg.get("spec_version", "1")), "started_at": format_iso(utc_now())}),
            encoding="utf-8",
        )
        ver = int(cfg.get("spec_version", "1"))
        reasons_txt = "\n".join(f"  - {r}" for r in (checkup["reasons"] or ["Manual checkup requested"]))
        recent_txt = _format_recent_for_prompt(checkup)
        print("\n" + "=" * 68)
        print(f"  MODE: SELF-REVIEW — Checking SPEC v{ver:03d}")
        print("=" * 68)
        print(f"""--- COPY-PASTE PROMPT FOR A FRESH SELF-REVIEW AGENT ---
You are a fresh Self-Review Agent ({agent_id}) checking **{cfg.get('project_name')}**.
Normal work paused so you can step back and think honestly about whether our plan is working!

WHY WE PAUSED:
{reasons_txt}

RECENT ROUNDS (read these with YOUR judgment — look for repeated ideas EVEN WITH
DIFFERENT WORDS OR SYNONYMS, like "dentist" vs. "dental office" or "bakery" vs. "pastry shop"!):
{recent_txt}

ALSO READ:
1. `SPEC.md`, `SPEC_CHANGELOG.md`, `MEMORY.md`, and recent notes in `round_notes/`
2. `SAFETY_RULES.md` (you may NEVER edit or weaken these!)
3. Run `python3 self_improving_ralph.py compare-versions`

THINK THROUGH THESE 4 QUESTIONS:
1. Are we repeating the same searches or same websites under different wording/synonyms?
2. Did our current approach run dry or stop giving useful results?
3. Did an earlier version of `SPEC.md` actually work better than `v{ver:03d}`?
4. What is the **ONE** clear change (not five at once!) worth trying next?

CHOOSE ONE HONEST ACTION:
- **Option A — Try a better plan (`SPEC v{ver + 1:03d}`):** Write the updated spec to
  `reviews/proposed_spec_v{ver + 1:03d}.md` (keep every `[LOCKED:...]` line!), then run:
    python3 self_improving_ralph.py apply-spec{extra_flag} \\
      --new-spec-file reviews/proposed_spec_v{ver + 1:03d}.md \\
      --why '<why this one change should improve recent rounds>' \\
      --evidence '<exact round numbers & repeated ideas/synonyms you noticed>' \\
      --change '<1-line summary of the change>' \\
      --watch '<what better result to look for over the next few rounds>'
- **Option B — Go back to an earlier version:** If `compare-versions` shows `v{ver:03d}` got
  WORSE than an earlier version, run:
    python3 self_improving_ralph.py undo-spec --to <earlier_number> --reason '<why>'{extra_flag}
- **Option C — Keep the plan & add fresher ideas:** If `SPEC.md` is still good and we just ran
  low on fresh items, add 3–5 genuinely new items (avoiding synonyms of old ones!):
    python3 self_improving_ralph.py add-item --lens discover --priority p1 --approach <approach> --topic-key <short_label> --title "<new item>"{extra_flag}

Save a short memo to `reviews/review_v{ver:03d}_{total_r + 1}.md`, then run:
  python3 self_improving_ralph.py finish --agent {agent_id} --verdict SELF_REVIEW --useful <0-5> --hits <n> --summary '<what you decided>'{extra_flag}
--- END PROMPT ---""")
        return

    if len(open_items) < min_q:
        if args.dry_run:
            print(f"[DRY RUN] Would start REPLENISH round (open {len(open_items)} < min_queue {min_q}).")
            return
        paths["active_mode"].write_text(
            json.dumps({"mode": "replenish", "lens": "-", "agent": agent_id, "topic_key": "replenish", "started_at": format_iso(utc_now())}),
            encoding="utf-8",
        )
        print(
            f"MODE: REPLENISH — Read `SPEC.md` (v{int(cfg.get('spec_version', 1)):03d}), `MEMORY.md`, and recent `RUN_LOG.md` lines.\n"
            "Add 3–5 genuinely NEW items with `add-item` (use your judgment to skip repeats AND synonyms!), then run `finish --verdict REPLENISHED`."
        )
        return

    target_lens = cfg.get("next_lens", LENSES[0])
    same_lens = [i for i in open_items if i["lens"] == target_lens]
    pool = same_lens if same_lens else open_items
    pool.sort(key=lambda i: (PRIORITIES.index(str(i["priority"])) if i["priority"] in PRIORITIES else 9, int(i["line_index"])))
    item = pool[0]

    if args.dry_run:
        print(f"[DRY RUN] Would lock [{item['lens']}/{item['approach']}] `{item['topic_key']}`: {item['text']}")
        return

    _update_item_line(paths["backlog"], int(item["line_index"]), "~", add_agent=agent_id)
    print(f"MODE: WORK [{item['lens'].upper()}] (SPEC v{int(cfg.get('spec_version', 1)):03d}, approach=`{item['approach']}`, topic=`{item['topic_key']}`)")
    print(f"Task: {item['text']}")
    print(f"Read `SPEC.md`, `SAFETY_RULES.md`, and `MEMORY.md`.")
    print(f"Save notes to `findings/{item['topic_key']}_{item['lens']}.md`, add durable facts to `MEMORY.md`, and refresh `DIGEST.md` when a big takeaway lands.")
    print("Verdicts: NEW=fresh find · UPDATED=improved info · NO_SIGNAL=nothing new · DEAD_END=skip/bad fit · DUPLICATE=repeat")
    print(f"When done, run (--hits = count of good finds; --friction is optional):\n  python3 self_improving_ralph.py finish --agent {agent_id} --verdict <NEW|UPDATED|NO_SIGNAL|DEAD_END|DUPLICATE> --useful <0-5> --hits <good_finds> --approach {item['approach']} --searches 'q1;q2' --sources 'url1;url2' --friction '<any trouble>' --summary '1-line summary'{extra_flag}")


def cmd_finish(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    guard_against_engine_dir(workdir, args.allow_engine_dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)

    cfg = read_config(paths["config"])
    spec_ver = int(cfg.get("spec_version", "1") or "1")
    agent_id = get_agent_id(workdir, args.agent)
    mode, lens, topic_key, approach = "work", cfg.get("next_lens", LENSES[0]), "", args.approach or "default"

    if paths["active_mode"].exists():
        am = json.loads(paths["active_mode"].read_text(encoding="utf-8"))
        mode = str(am.get("mode", "self_review"))
        lens = str(am.get("lens", lens))
        topic_key = str(am.get("topic_key", mode))
        if "reviewed_spec_version" in am:
            spec_ver = int(am["reviewed_spec_version"])
        if not args.approach:
            approach = mode
        if not args.agent and am.get("agent"):
            agent_id = str(am["agent"])
        if mode == "self_review" and args.verdict != "SELF_REVIEW":
            print(f"❌ Verdict `{args.verdict}` is not valid for a self_review round (use `--verdict SELF_REVIEW`).")
            sys.exit(1)
        if mode == "replenish" and args.verdict != "REPLENISHED":
            print(f"❌ Verdict `{args.verdict}` is not valid for a replenish round (use `--verdict REPLENISHED`).")
            sys.exit(1)
        paths["active_mode"].unlink()
    else:
        locked = [i for i in parse_backlog(paths["backlog"]) if i["mark"] == "~"]
        if not locked:
            print("❌ No locked `[~]` item or active self_review/replenish round found.")
            sys.exit(1)
        item = locked[0]
        lens = str(item["lens"])
        topic_key = str(item["topic_key"])
        if not args.agent and item["agent"]:
            agent_id = str(item["agent"])
        if not args.approach:
            approach = str(item["approach"])
        if args.verdict in ("REPLENISHED", "SELF_REVIEW"):
            print(f"❌ Verdict `{args.verdict}` is only for replenish/self_review rounds.")
            sys.exit(1)
        _update_item_line(paths["backlog"], int(item["line_index"]), "x", clear_agent=True)

    new_total = int(cfg.get("total_rounds", "0") or "0") + 1
    cfg["total_rounds"] = str(new_total)
    if mode == "work":
        idx = LENSES.index(lens) if lens in LENSES else 0
        cfg["next_lens"] = LENSES[(idx + 1) % len(LENSES)]
    write_config(paths["config"], cfg)

    searches = [q.strip() for q in (args.searches or "").split(";") if q.strip()]
    sources = [s.strip() for s in (args.sources or "").split(";") if s.strip()]
    record = {
        "round": new_total,
        "timestamp": format_iso(utc_now()),
        "agent": agent_id,
        "spec_version": spec_ver,
        "mode": mode,
        "lens": lens,
        "approach": approach,
        "topic_key": topic_key,
        "verdict": args.verdict,
        "useful": max(0, min(5, int(args.useful))),
        "hits": max(0, int(args.hits)),
        "searches": searches,
        "sources": sources,
        "friction": (args.friction or "").strip(),
        "summary": (args.summary or f"Completed {mode}/{lens}.").strip(),
    }

    append_ledger(paths["ledger"], record)
    (paths["round_notes"] / f"round_{new_total:04d}.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    with paths["run_log"].open("a", encoding="utf-8") as f:
        f.write(
            f"| {new_total} | `v{spec_ver:03d}` | {mode if lens in ("", "-") else mode + "/" + lens} | `{_clean_cell(approach)}` | "
            f"{args.verdict} | {record['useful']} | {record['hits']} | {_clean_cell(str(record['summary']))} |\n"
        )

    label = mode if lens in ("", "-") else f"{mode}/{lens}"
    print(f"✅ Round #{new_total} saved (SPEC v{spec_ver:03d}, {label}, usefulness {record['useful']}/5, good finds {record['hits']}).")
    post = compute_checkup(cfg, read_ledger(paths["ledger"]))
    if mode == "work" and post["self_review_needed"]:
        print("🔔 Heads-up: Time for a Self-Review! Next `next` call will pause and ask AGY to review recent rounds:")
        for reason in post["reasons"]:
            print(f"   - {reason}")


def cmd_apply_spec(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    guard_against_engine_dir(workdir, args.allow_engine_dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)

    cand_path = Path(args.new_spec_file)
    if not cand_path.is_absolute():
        cand_path = workdir / cand_path
    if not cand_path.is_file():
        print(f"❌ New spec file not found: {cand_path}")
        sys.exit(1)

    new_text = cand_path.read_text(encoding="utf-8")
    if len(new_text.strip()) < 200:
        print("❌ Rejected: proposed SPEC.md looks too short (under 200 characters).")
        sys.exit(3)

    problems = verify_safety_rules(paths, new_text)
    if problems:
        print("🛑 SAFETY_RULE_VIOLATION — update blocked:")
        for p in problems:
            print(f"   - {p}")
        sys.exit(3)

    for label, val in [
        ("why", args.why),
        ("evidence", args.evidence),
        ("change", args.change),
        ("watch", args.watch),
    ]:
        if not val or len(val.strip()) < 8:
            print(f"❌ Rejected: `--{label}` needs a real explanation (at least 8 characters).")
            sys.exit(3)

    cfg = read_config(paths["config"])
    old_ver = int(cfg.get("spec_version", "1") or "1")
    new_ver = old_ver + 1
    total_r = int(cfg.get("total_rounds", "0") or "0")

    paths["spec_history"].mkdir(parents=True, exist_ok=True)
    (paths["spec_history"] / f"SPEC_v{new_ver:03d}.md").write_text(new_text, encoding="utf-8")
    paths["spec"].write_text(new_text, encoding="utf-8")

    cfg["spec_version"] = str(new_ver)
    cfg["version_start_round"] = str(total_r + 1)
    cfg["next_lens"] = LENSES[0]
    write_config(paths["config"], cfg)

    with paths["changelog"].open("a", encoding="utf-8") as f:
        f.write(
            f"\n## v{new_ver:03d} — {args.change.strip()} (from v{old_ver:03d})\n"
            f"- **Date:** {format_iso(utc_now())}\n"
            f"- **Starts at Round:** #{total_r + 1}\n"
            f"- **Evidence:** {args.evidence.strip()}\n"
            f"- **Why try this:** {args.why.strip()}\n"
            f"- **What to watch:** {args.watch.strip()}\n"
            f"- **Saved copy:** `spec_history/SPEC_v{new_ver:03d}.md`\n"
        )

    print(f"✨ Updated plan! `SPEC v{old_ver:03d}` → `SPEC v{new_ver:03d}` (locked safety rules checked & intact!)")
    print(f"   What to watch: {args.watch.strip()}")


def cmd_undo_spec(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    guard_against_engine_dir(workdir, args.allow_engine_dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)

    target = paths["spec_history"] / f"SPEC_v{args.to:03d}.md"
    if not target.is_file():
        print(f"❌ Saved version not found: {target}")
        sys.exit(1)

    restored = target.read_text(encoding="utf-8")
    problems = verify_safety_rules(paths, restored)
    if problems:
        print("🛑 Cannot undo — safety rule check failed:\n  " + "\n  ".join(problems))
        sys.exit(3)

    cfg = read_config(paths["config"])
    old_ver = int(cfg.get("spec_version", "1") or "1")
    new_ver = old_ver + 1
    total_r = int(cfg.get("total_rounds", "0") or "0")

    (paths["spec_history"] / f"SPEC_v{new_ver:03d}.md").write_text(restored, encoding="utf-8")
    paths["spec"].write_text(restored, encoding="utf-8")
    cfg["spec_version"] = str(new_ver)
    cfg["version_start_round"] = str(total_r + 1)
    write_config(paths["config"], cfg)

    with paths["changelog"].open("a", encoding="utf-8") as f:
        f.write(
            f"\n## v{new_ver:03d} — UNDO back to v{args.to:03d} (from v{old_ver:03d})\n"
            f"- **Date:** {format_iso(utc_now())}\n"
            f"- **Starts at Round:** #{total_r + 1}\n"
            f"- **Reason:** {args.reason.strip()}\n"
            f"- **Saved copy:** `spec_history/SPEC_v{new_ver:03d}.md`\n"
        )
    print(f"↩️  Undone! Restored `v{args.to:03d}` as `SPEC v{new_ver:03d}` (full history kept).")


def cmd_add_item(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    guard_against_engine_dir(workdir, args.allow_engine_dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)
    tkey = slugify(args.topic_key or args.title)
    if not args.force:
        for ex in parse_backlog(paths["backlog"]):
            if ex["topic_key"] == tkey:
                st_w = "already completed" if ex["mark"] == "x" else "already in BACKLOG.md"
                print(f"🛑 Skipped duplicate topic_key `{tkey}` ({st_w} — pick a new angle or pass --force).")
                sys.exit(3)
    line = f"- [ ] [{args.lens}] [{args.priority}] [approach:{args.approach}] [topic:{tkey}] {args.title.strip()}\n"
    with paths["backlog"].open("a", encoding="utf-8") as f:
        f.write(line)
    print(f"➕ Added [{args.lens}/{args.approach}] `{tkey}`: {args.title.strip()}")


def cmd_close_item(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    guard_against_engine_dir(workdir, args.allow_engine_dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)
    tkey = slugify(args.topic_key)
    for item in parse_backlog(paths["backlog"]):
        if item["topic_key"] == tkey and item["mark"] in (" ", "~"):
            _update_item_line(paths["backlog"], int(item["line_index"]), "x", clear_agent=True)
            print(f"🧹 Closed `{tkey}`: {(args.reason or 'Retired during maintenance.').strip()}")
            return
    print(f"ℹ️  No open/locked item found matching `{tkey}`.")


def cmd_unlock(args: argparse.Namespace) -> None:
    workdir = get_workdir(args.dir)
    guard_against_engine_dir(workdir, args.allow_engine_dir)
    paths = _paths(workdir)
    _ensure_initialized(paths)
    if paths["active_mode"].exists():
        paths["active_mode"].unlink()
        print("🔓 Cleared open self_review/replenish round.")
    for i in reversed(parse_backlog(paths["backlog"])):
        if i["mark"] == "~":
            _update_item_line(paths["backlog"], int(i["line_index"]), " ", clear_agent=True)
            print(f"🔓 Unlocked `{i['topic_key']}`.")


def _common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--dir")
    p.add_argument("--allow-engine-dir", action="store_true")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Part 3: Continuous Ralph + AGY Self-Review.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("roles", help="List bundled starter Roles.")

    p_init = sub.add_parser("init", help="Start a new adaptive Role folder with locked safety rules.")
    p_init.add_argument("--role", required=True, choices=available_roles() or ["social_media_researcher", "sales_lead_hunter", "life_manager"])
    p_init.add_argument("--name", required=True)
    p_init.add_argument("--owner", default="Owner")
    p_init.add_argument("--hours", type=float, default=168.0)
    p_init.add_argument("--max-rounds", type=int, default=100)
    p_init.add_argument("--daily-cap", type=int, default=12)
    p_init.add_argument("--min-queue", type=int, default=3)
    p_init.add_argument("--review-every", type=int, default=8)
    p_init.add_argument("--window", type=int, default=6)
    p_init.add_argument("--standalone", action="store_true")
    p_init.add_argument("--force", action="store_true")
    _common(p_init)

    _common(sub.add_parser("status", help="Short status line."))
    p_c = sub.add_parser("checkup", help="Show recent rounds, usefulness, dry streak & self-review status.")
    p_c.add_argument("--json", action="store_true")
    _common(p_c)
    _common(sub.add_parser("compare-versions", help="Compare usefulness, good finds, and dry rate across versions."))

    p_next = sub.add_parser("next", help="Start next WORK, REPLENISH, or SELF_REVIEW round.")
    p_next.add_argument("--dry-run", action="store_true")
    p_next.add_argument("--agent")
    p_next.add_argument("--force-review", action="store_true")
    _common(p_next)

    p_fin = sub.add_parser("finish", help="Save round notes and check whether it is time for a Self-Review.")
    p_fin.add_argument("--agent")
    p_fin.add_argument("--verdict", default="NEW", choices=VERDICTS)
    p_fin.add_argument("--useful", type=int, default=3)
    p_fin.add_argument("--hits", type=int, default=1)
    p_fin.add_argument("--approach")
    p_fin.add_argument("--searches", help="Semicolon-separated searches used this round.")
    p_fin.add_argument("--sources", help="Semicolon-separated sources checked.")
    p_fin.add_argument("--friction", help="What felt stuck, slow, or repetitive.")
    p_fin.add_argument("--summary")
    _common(p_fin)

    p_app = sub.add_parser("apply-spec", help="Save a new SPEC.md version (checks locked safety rules!).")
    p_app.add_argument("--new-spec-file", required=True)
    p_app.add_argument("--why", required=True)
    p_app.add_argument("--evidence", required=True)
    p_app.add_argument("--change", required=True)
    p_app.add_argument("--watch", required=True)
    _common(p_app)

    p_un = sub.add_parser("undo-spec", help="Go back to an earlier saved SPEC version cleanly.")
    p_un.add_argument("--to", type=int, required=True)
    p_un.add_argument("--reason", required=True)
    _common(p_un)

    p_add = sub.add_parser("add-item", help="Add a fresh item to BACKLOG.md.")
    p_add.add_argument("--lens", default="discover", choices=LENSES)
    p_add.add_argument("--priority", default="p1", choices=PRIORITIES)
    p_add.add_argument("--approach", default="default")
    p_add.add_argument("--topic-key")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--force", action="store_true")
    _common(p_add)

    p_cl = sub.add_parser("close-item", help="Close/retire a stale open item cleanly.")
    p_cl.add_argument("--topic-key", required=True)
    p_cl.add_argument("--reason", default="Retired during maintenance.")
    _common(p_cl)

    _common(sub.add_parser("unlock", help="Clear stuck lock."))
    return parser


def main() -> None:
    args = build_parser().parse_args()
    {
        "roles": cmd_roles,
        "init": cmd_init,
        "status": cmd_status,
        "checkup": cmd_checkup,
        "compare-versions": cmd_compare_versions,
        "next": cmd_next,
        "finish": cmd_finish,
        "apply-spec": cmd_apply_spec,
        "undo-spec": cmd_undo_spec,
        "add-item": cmd_add_item,
        "close-item": cmd_close_item,
        "unlock": cmd_unlock,
    }[args.command](args)


if __name__ == "__main__":
    main()
