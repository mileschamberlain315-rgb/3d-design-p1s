#!/usr/bin/env python3
"""
Ralph-Style Autonomous Improvement Loop for 3D Ring Creator (`loop.py`).

Runs a continuous, quality-gated two-stage agentic loop powered by the
Antigravity CLI (`agy`) with `--dangerously-skip-permissions`:

  Stage 1 (Visual & Quantitative Discovery -> Plan `TODO.md`):
    Captures a live baseline telemetry snapshot (`status` + `validate_mesh.py`),
    archives prior completed TODOs, and invokes
    `agy --dangerously-skip-permissions -p <plan_prompt>` to perform a panel-by-panel
    visual inspection (`blueprint`, `patina`, `clay`, `overhang`, `sides`) alongside
    codebase & DFM analysis, writing a tightly-scoped, high-leverage specification
    into `TODO.md`.

  Stage 2 (Disciplined Execution -> Visual & DFM Verification -> Quality Gate):
    Reads `TODO.md`, snapshots `outputs/current_ring.stl` as a pre-iteration baseline
    for before/after visual diffing (`--compare-stl`), and invokes
    `agy --dangerously-skip-permissions -p <enact_prompt>` to enact each task,
    verify via `ring_cli.py selftest` + multi-angle PNG inspection, mark tasks `[x]`
    with measured evidence, and save a named checkpoint.

  Stage 2B (Automated Host Quality Gate & Self-Healing Remediation):
    After Stage 2 finishes, `loop.py` independently runs `ring_cli.py selftest`,
    compares post-iteration metrics against the pre-iteration baseline snapshot,
    and checks `TODO.md` completion. If any quality gate fails or tasks remain
    incomplete while runtime budget remains, `loop.py` automatically launches a
    targeted remediation pass (`Stage 2B`) with the exact failure diagnostics.

Usage:
  # Run continuous infinite Ralph loop:
  /Users/YI/.conda/envs/moltworld/bin/python loop.py

  # Run for 60 minutes with high-quality checks:
  /Users/YI/.conda/envs/moltworld/bin/python loop.py --max-minutes 60

  # Run a fixed number of iterations (e.g. 2 iterations):
  /Users/YI/.conda/envs/moltworld/bin/python loop.py --iterations 2

  # Preview the exact commands, live telemetry snapshot & prompts without executing `agy`:
  /Users/YI/.conda/envs/moltworld/bin/python loop.py --dry-run
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Tuple


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_TODO_FILE = PROJECT_ROOT / "TODO.md"
LOG_DIR = PROJECT_ROOT / "outputs" / "ralph_loop_logs"
TODO_ARCHIVE_DIR = LOG_DIR / "todo_archive"
CONDA_PYTHON = "/Users/YI/.conda/envs/moltworld/bin/python"
RING_CLI = PROJECT_ROOT / ".agents" / "skills" / "ring-3d-creator" / "scripts" / "ring_cli.py"
VALIDATE_MESH_CLI = (
    PROJECT_ROOT / ".agents" / "skills" / "ring-3d-creator" / "scripts" / "validate_mesh.py"
)
GLOBAL_PLUGIN_SCRIPTS_DIR = (
    Path.home()
    / ".gemini"
    / "config"
    / "plugins"
    / "ring-3d-creator"
    / "skills"
    / "ring-3d-creator"
    / "scripts"
)


def resolve_agy_binary(explicit_path: Optional[str] = None) -> str:
    """Locate the Antigravity CLI (`agy`) binary."""
    if explicit_path:
        return explicit_path
    found = shutil.which("agy")
    if found:
        return found
    fallback = Path.home() / ".local" / "bin" / "agy"
    if fallback.exists():
        return str(fallback)
    return "agy"


def capture_live_baseline_snapshot() -> Dict[str, Any]:
    """Run `ring_cli.py status` + `validate_mesh.py outputs/current_ring.stl` for a complete baseline."""
    combined: Dict[str, Any] = {"status": "unavailable"}
    try:
        status_proc = subprocess.run(
            [CONDA_PYTHON, str(RING_CLI), "status"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        if status_proc.returncode == 0 and status_proc.stdout.strip():
            combined["ring_status"] = json.loads(status_proc.stdout)
            combined["status"] = "ok"

        current_stl = PROJECT_ROOT / "outputs" / "current_ring.stl"
        if current_stl.exists():
            us_size = (
                (combined.get("ring_status") or {})
                .get("parameters", {})
                .get("us_size", 9.0)
            )
            val_proc = subprocess.run(
                [
                    CONDA_PYTHON,
                    str(VALIDATE_MESH_CLI),
                    str(current_stl),
                    "--us-size",
                    str(us_size),
                ],
                cwd=str(PROJECT_ROOT),
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            if val_proc.returncode == 0 and val_proc.stdout.strip():
                combined["mesh_validation"] = json.loads(val_proc.stdout)
                combined["status"] = "ok"
    except Exception as exc:
        return {"status": "error", "error": str(exc)}
    return combined


def format_snapshot_summary(snapshot: Dict[str, Any]) -> str:
    """Format key baseline metrics from `ring_cli.py status` + `validate_mesh.py` for prompt injection."""
    if not snapshot or snapshot.get("status") != "ok":
        return "Live baseline snapshot unavailable (run `ring_cli.py status` to inspect)."

    ring_status = snapshot.get("ring_status") or {}
    params = ring_status.get("parameters") or {}
    history = ring_status.get("history") or {}
    val = snapshot.get("mesh_validation") or {}
    calib = val.get("us_size_calibration") or {}
    struct = val.get("structural_stability") or {}
    recoater = struct.get("dmls_recoater_audit") or {}
    mech = struct.get("mechanical_strength_audit") or {}
    thermo = struct.get("casting_and_sintering_thermodynamics") or {}
    bbox = val.get("bounding_box_mm") or [0.0, 0.0, 0.0]
    x_over_z = round(bbox[0] / bbox[2], 3) if len(bbox) == 3 and bbox[2] > 0 else 0.0
    bezel_od = params.get("bezel_outer_diameter_mm", 20.3)
    bezel_over_x = round(bezel_od / bbox[0], 3) if len(bbox) == 3 and bbox[0] > 0 else 0.0

    lines = [
        f"- **Revision & Checkpoint**: `revision={ring_status.get('revision')}`, "
        f"`last_checkpoint=\"{history.get('last_checkpoint')}\"`",
        f"- **Active Mode & Size**: `mode={params.get('generator_mode', 'sandworm_lattice')}`, "
        f"`us_size={params.get('us_size', 9.0)}` (Target ID `{calib.get('target_inner_diameter_mm', params.get('inner_diameter_mm', 18.95))} mm`, "
        f"Measured ID `{val.get('measured_inner_diameter_mm', 18.95)} mm`, "
        f"Deviation `{calib.get('deviation_mm', 0.0)} mm`)",
        f"- **Mesh Topology**: `is_watertight={val.get('is_watertight')}`, "
        f"`connected_components={val.get('connected_components')}`, "
        f"`zero_floating_islands={val.get('zero_floating_islands')}`, "
        f"`faces={val.get('faces')}`, `vertices={val.get('vertices')}`, "
        f"`volume_mm3={val.get('volume_mm3')}`",
        f"- **Bounding Box & Blueprint Proportions**: "
        f"`X={bbox[0]} mm`, `Y={bbox[1]} mm`, `Z={bbox[2]} mm`, "
        f"`X/Z={x_over_z}` (target `1.20`), `Bezel/X={bezel_over_x}` (target `0.78`), "
        f"`bezel_outer_diameter_mm={bezel_od} mm`",
        f"- **Metal 3D Print DFM & Structural Stability**: "
        f"`dfm_readiness_score_100={val.get('dfm_readiness_score_100')}/100`, "
        f"`maw_support_free_pct={val.get('maw_support_free_pct')}%`, "
        f"`gallery_ceiling_support_free_pct={struct.get('gallery_ceiling_support_free_pct')}%`, "
        f"`overall_self_supporting_faces_pct={val.get('overall_self_supporting_faces_pct')}%`, "
        f"`max_adjacent_slice_jump_pct={recoater.get('max_adjacent_slice_jump_pct')}%`, "
        f"`crown_to_shank_modulus_ratio={thermo.get('crown_to_shank_modulus_ratio')}`, "
        f"`investment_core_vent_windows={thermo.get('investment_core_vent_windows')}`, "
        f"`euler_strut_buckling_safety_factor={mech.get('euler_strut_buckling_safety_factor')}`, "
        f"`spine_root_cantilever_safety_factor={mech.get('spine_root_cantilever_safety_factor')}`",
    ]
    return "\n".join(lines)


def summarize_recent_completed_tasks(todo_path: Path, max_items: int = 12) -> str:
    """Collect recently completed `- [x]` task titles from `TODO.md` and archived TODO files."""
    completed_titles: List[str] = []
    candidate_files: List[Path] = []
    if TODO_ARCHIVE_DIR.exists():
        candidate_files.extend(sorted(TODO_ARCHIVE_DIR.glob("*.md"), reverse=True)[:3])
    if todo_path.exists():
        candidate_files.insert(0, todo_path)

    seen = set()
    for path in candidate_files:
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if line.startswith(("- [x]", "- [X]", "* [x]", "* [X]")):
                cleaned = re.sub(r"^[-*]\s*\[[xX]\]\s*", "", line).strip()
                if cleaned and cleaned not in seen:
                    seen.add(cleaned)
                    completed_titles.append(f"- [x] {cleaned}")
                    if len(completed_titles) >= max_items:
                        break
        if len(completed_titles) >= max_items:
            break

    if not completed_titles:
        return "No previously archived Ralph loop tasks yet."
    return "\n".join(completed_titles)


def archive_todo_if_needed(todo_path: Path, iteration: int, iter_ts: str) -> Optional[Path]:
    """Archive existing `TODO.md` into `outputs/ralph_loop_logs/todo_archive/` before overwriting."""
    if not todo_path.exists():
        return None
    content = todo_path.read_text(encoding="utf-8").strip()
    if not content:
        return None
    TODO_ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    archive_path = TODO_ARCHIVE_DIR / f"iter_{iteration:03d}_{iter_ts}_pre_todo.md"
    archive_path.write_text(content + "\n", encoding="utf-8")
    return archive_path


def snapshot_baseline_stl(iteration: int) -> Optional[Path]:
    """Copy `outputs/current_ring.stl` before Stage 2 so Stage 2 can run `--compare-stl` visual diffs."""
    current_stl = PROJECT_ROOT / "outputs" / "current_ring.stl"
    if not current_stl.exists():
        return None
    baseline_stl = LOG_DIR / f"iter_{iteration:03d}_baseline.stl"
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(current_stl, baseline_stl)
    return baseline_stl


def sync_global_skill_scripts() -> None:
    """Keep global plugin skill scripts synchronized with workspace `.agents/skills/.../scripts/`."""
    if not GLOBAL_PLUGIN_SCRIPTS_DIR.exists():
        return
    for script_path in (RING_CLI, VALIDATE_MESH_CLI):
        target_path = GLOBAL_PLUGIN_SCRIPTS_DIR / script_path.name
        if script_path.exists():
            try:
                if not target_path.exists() or not script_path.samefile(target_path):
                    shutil.copy2(script_path, target_path)
            except Exception:
                pass


def build_plan_prompt(
    iteration: int,
    todo_path: Path,
    baseline_snapshot: Dict[str, Any],
    recent_completed_summary: str,
    focus: Optional[str] = None,
    stage_timeout_sec: int = 0,
) -> str:
    """Build Stage 1 prompt: perform visual + DFM + code audit and write a rigorous `TODO.md`."""
    focus_block = ""
    if focus and focus.strip():
        focus_block = (
            f"\n### Special Focus Directive for Iteration #{iteration}\n"
            f"Prioritize high-impact improvements related to: **{focus.strip()}**\n"
        )

    budget_note = (
        f"Stage 1 timeout budget: `{stage_timeout_sec}s` (~`{stage_timeout_sec // 60} min`). "
        if stage_timeout_sec > 0
        else "Run efficiently so Stage 2 has maximum time for execution and visual verification. "
    )

    snapshot_block = format_snapshot_summary(baseline_snapshot)
    inspect_png = PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_plan_blueprint.png"
    patina_png = PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_plan_patina.png"
    overhang_png = PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_plan_overhang.png"

    return f"""You are running **Stage 1 (Visual & Technical Discovery -> Planning — Iteration #{iteration})** of the Ralph Autonomous Improvement Loop for **3D Ring Studio** (`{PROJECT_ROOT}`).

### 1. Environment & Non-Negotiable Quality Standards
1. Always use the `moltworld` conda environment Python binary: `{CONDA_PYTHON}`.
2. {budget_note}Your sole deliverable in Stage 1 is a deeply researched, mathematically and geometrically specific `{todo_path}` file. Do **NOT** modify `.py` source files in Stage 1.
3. **Zero Fake / Hardcoded Telemetry Rule**: Never propose tasks that hardcode return values in `validate_mesh.py` or `ring_cli.py`, and never propose trivial comment/docstring-only edits. Every task must deliver a real, measurable improvement in 3D CSG geometry (`app/generators/sandworm_ring.py`, `app/generators/image_to_ring.py`), multi-angle rendering/inspection (`app/vision/visual_inspector.py`), CAD export (`app/exporters.py`), or live mesh-derived DFM validation (`validate_mesh.py`).
4. **Preserve Prior Gains**: Do not repeat or undo previously completed improvements listed below.

### 2. Live Pre-Iteration Baseline Telemetry
{snapshot_block}

### 3. Recently Completed Tasks from Prior Loop Iterations (Do Not Repeat)
{recent_completed_summary}
{focus_block}
### 4. Mandatory Stage 1 Audit Protocol (Execute Step-by-Step)
1. **Render & Visually Inspect the Current Ring Across All Camera Angles**:
   - Run:
     - `{CONDA_PYTHON} {RING_CLI} inspect --out {inspect_png}`
     - `{CONDA_PYTHON} {RING_CLI} view --presets section_aa,bottom_shank,top_maw,maw_closeup,iso,shoulder_closeup --shading patina --out {patina_png}`
     - `{CONDA_PYTHON} {RING_CLI} view --presets section_aa,bottom_shank,top_maw,maw_closeup,iso,shoulder_closeup --shading overhang --out {overhang_png}`
   - Call `read_file` on `{inspect_png}`, `{patina_png}`, and `{overhang_png}` (and `{PROJECT_ROOT / "IMG_4325.jpeg"}` if needed).
   - Critically examine every single panel:
     - **Panel 1 (`SECTION A-A`)**: Dual-wall gallery separation (`INNER SOLID BAND` vs `OUTER LATTICEWORK CAGE`), conical Maw pedestal transition (`<= 45 deg` self-supporting draft with zero flat horizontal ledges), central ribbed pharynx column, and sweeping baleen spine profiles.
     - **Panel 2 (`BOTTOM SHANK & PALM VIEW`)**: Comfort-fit inner bore court curvature, $C^2$ bullnose entry bevels, palm lattice window graduation, and anti-spin bottom thickness balance.
     - **Panel 3 & 4 (`TOP PLAN VIEW` & `MAW SPINES MACRO`)**: Concentric stepped bezel collar crispness, radial baleen tooth curvature, multi-harmonic radial tip staggering into the pitch-black abyssal throat, and zero tooth root fusion/clipping.
     - **Panel 5 & 6 (`ISOMETRIC 3/4` & `SHOULDER & BEZEL MACRO`)**: Conformal diamond & boundary triangular cutouts wrapping cleanly across the upper front/back arches and shoulders right up to the bezel rim with uniform strut widths and zero sliver holes.
2. **Audit the Source Code**:
   - Inspect `{PROJECT_ROOT / "app/generators/sandworm_ring.py"}`, `{PROJECT_ROOT / "app/vision/visual_inspector.py"}`, `{PROJECT_ROOT / "app/exporters.py"}`, `{PROJECT_ROOT / "app/main.py"}`, and `{VALIDATE_MESH_CLI}` to pinpoint exact line numbers, equations, and bottlenecks.

### 5. Write `{todo_path}` Using This Exact High-Quality Specification Schema
Overwrite `{todo_path}` with a clean Markdown specification containing **3 to 5 high-impact, tightly-scoped tasks** (sized so Stage 2 can implement, render, visually verify, and self-test all of them within 15–20 minutes):

```markdown
# Ralph Loop Improvement TODO — Iteration #{iteration}

## 1. Visual & Quantitative Audit Summary
- **Baseline Snapshot**: <1-2 lines citing current faces, build_time_ms, blueprint_fidelity_pct, dfm_readiness_score_100, overhang_pcts>
- **Panel-by-Panel Visual Critique**:
  - `Panel 1 (SECTION A-A)`: <exact observation>
  - `Panel 2 (BOTTOM SHANK)`: <exact observation>
  - `Panel 3 & 4 (TOP MAW & SPINES MACRO)`: <exact observation>
  - `Panel 5 & 6 (ISOMETRIC & SHOULDER MACRO)`: <exact observation>

## 2. Prioritized Enactment Checklist (3 to 5 High-Impact Tasks)

- [ ] **Task 1: <Concise, Specific Engineering Title>**
  - **Pillar**: <Sculptural Quality | Finish & Ergonomics | 3D Metal Print DFM | Buildability & CAD Pipeline>
  - **Root Cause / Opportunity**: <What specific visual detail or code/metric limitation was found and why it matters>
  - **Target Files & Symbols**: `<relative/path.py>` (`<function_or_class_name>`, lines `Lxxx-Lyyy`)
  - **Exact Geometric / Algorithmic Specification**: <Concrete math, radii/angles in mm/deg, CSG boolean operation, or vectorization logic>
  - **Acceptance & Verification Gate**: <Exact metric target + which panel in `patina`/`clay`/`overhang`/`blueprint` must visibly improve, plus non-regression on `ring_cli.py selftest`>
```

Remember: Do **NOT** edit `.py` files in Stage 1. Write `{todo_path}` and finish cleanly.
"""


def build_enact_prompt(
    iteration: int,
    todo_path: Path,
    todo_contents: str,
    baseline_snapshot: Dict[str, Any],
    baseline_stl_path: Optional[Path],
    stage_timeout_sec: int = 0,
) -> str:
    """Build Stage 2 prompt: read `TODO.md`, enact every task with visual diffing & non-regression gates."""
    snapshot_block = format_snapshot_summary(baseline_snapshot)
    budget_note = (
        f"Stage 2 timeout budget: `{stage_timeout_sec}s` (~`{stage_timeout_sec // 60} min`). "
        "Pace your edits and verification so all tasks are completed, visually inspected, and marked `[x]` before the budget expires."
        if stage_timeout_sec > 0
        else "Work systematically through each task, verifying as you go."
    )

    blueprint_out = PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_blueprint.png"
    patina_out = PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_patina.png"
    clay_out = PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_clay.png"
    overhang_out = PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_overhang.png"
    compare_out = PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_compare_diff.png"

    compare_cmd_line = ""
    if baseline_stl_path and baseline_stl_path.exists():
        compare_cmd_line = (
            f"\n     - `{CONDA_PYTHON} {RING_CLI} view --compare-stl {baseline_stl_path} "
            f"--shading patina --out {compare_out}`"
        )

    return f"""You are running **Stage 2 (Disciplined Execution & Verification — Iteration #{iteration})** of the Ralph Autonomous Improvement Loop for **3D Ring Studio** (`{PROJECT_ROOT}`).

### 1. Environment & Non-Regression Guardrails
1. Always use the `moltworld` conda environment Python binary: `{CONDA_PYTHON}`.
2. {budget_note}
3. **Strict Non-Regression Contract (Must Hold After Your Changes)**:
   - `is_watertight == True`, `is_winding_consistent == True`, `connected_components == 1`
   - Multi-size ASTM bore accuracy across `US 4.0`, `US 9.0`, `US 13.0`: `inner_bore_deviation_mm == 0.0`
   - `dfm_readiness_score_100 == 100` and `all_100_steps_verified == True` in `{CONDA_PYTHON} {RING_CLI} selftest`
   - `maw_overhang_support_free_pct >= 99.0%` and `gallery_ceiling_support_free_pct >= 95.0%`
   - `overall_blueprint_fidelity_pct >= 99.0%`
   - **Zero Hardcoded Metrics**: Never hardcode validation return values; all telemetry must be computed dynamically from the actual 3D mesh.
   - If you update `.agents/skills/ring-3d-creator/scripts/ring_cli.py` or `validate_mesh.py`, keep them synchronized with `{GLOBAL_PLUGIN_SCRIPTS_DIR}`.

### 2. Pre-Iteration Baseline Telemetry Snapshot (Beat or Preserve)
{snapshot_block}

### 3. `{todo_path}` Specification to Enact
```markdown
{todo_contents.strip()}
```

### 4. Mandatory Stage 2 Execution & Verification Workflow
1. **Enact Every Pending `- [ ]` Task Cleanly**:
   - Implement each `- [ ]` task in `{todo_path}` with clean, vectorized, well-structured code.
   - After editing Python files, verify syntax immediately with `{CONDA_PYTHON} -m py_compile <modified_files>`.

2. **Run Full Geometric, Multi-Size & DFM Self-Test**:
   - Run `{CONDA_PYTHON} {RING_CLI} selftest` and verify `status == "ok"` and `all_100_steps_verified == true`.

3. **Render Multi-Angle Inspection Sheets & Before/After Diff Sheet**:
   - Run:
     - `{CONDA_PYTHON} {RING_CLI} inspect --out {blueprint_out}`
     - `{CONDA_PYTHON} {RING_CLI} view --presets section_aa,bottom_shank,top_maw,maw_closeup,iso,shoulder_closeup --shading patina --out {patina_out}`
     - `{CONDA_PYTHON} {RING_CLI} view --presets section_aa,bottom_shank,top_maw,maw_closeup,iso,shoulder_closeup --shading clay --out {clay_out}`
     - `{CONDA_PYTHON} {RING_CLI} view --presets section_aa,bottom_shank,top_maw,maw_closeup,iso,shoulder_closeup --shading overhang --out {overhang_out}`{compare_cmd_line}
   - **Mandatory Visual Self-Audit**: Call `read_file` on `{blueprint_out}`, `{patina_out}`, `{clay_out}`, and `{overhang_out}` (plus `{compare_out}` if generated).
   - Verify that:
     - `1. SECTION A-A` shows a clean dual-wall hollow gallery, smooth self-supporting conical Maw pedestal without horizontal overhang steps, and curved baleen spines.
     - `3. TOP PLAN VIEW` and `4. MAW SPINES MACRO` show crisp concentric bezel steps, organic curved baleen teeth, and a pitch-black central throat pit with zero bright center artifact.
     - `5. ISOMETRIC 3/4` and `6. SHOULDER & BEZEL MACRO` show clean diamond & boundary windows with zero clipped sliver holes or ragged edges.
   - If any visual defect or metric regression appears, fix the root cause immediately and re-run step 2 & 3.

4. **Update `{todo_path}` & Save Versioned Checkpoint**:
   - Edit `{todo_path}` to mark every completed task `- [x]` and add an indented `- **Verified**:` bullet under each task recording the exact post-change metrics and visual confirmation.
   - Save a named checkpoint:
     `{CONDA_PYTHON} {RING_CLI} checkpoint --name "Ralph Loop Iteration #{iteration} Complete"`
"""


def build_remediation_prompt(
    iteration: int,
    todo_path: Path,
    todo_contents: str,
    gate_failures: List[str],
    selftest_output: str,
    stage_timeout_sec: int = 0,
) -> str:
    """Build Stage 2B self-healing prompt when the automated post-Stage 2 quality gate detects issues."""
    failures_bullet_list = "\n".join(f"- **FAILURE**: {msg}" for msg in gate_failures)
    return f"""You are running **Stage 2B (Automated Quality Gate Remediation — Iteration #{iteration})** for **3D Ring Studio** (`{PROJECT_ROOT}`).

After Stage 2 finished, the host-level Automated Quality Gate in `loop.py` inspected your workspace and detected the following unfinished items or quality regressions:

### Detected Quality Gate Failures
{failures_bullet_list}

### Latest `ring_cli.py selftest` Output
```
{selftest_output[-3500:] if selftest_output else "(no output)"}
```

### Current `{todo_path}` Contents
```markdown
{todo_contents.strip()}
```

### Your Task (Fix All Quality Gate Failures Immediately)
1. Always use `{CONDA_PYTHON}`.
2. Resolve every failure listed above:
   - If any `- [ ]` tasks in `{todo_path}` remain unimplemented or unchecked, finish implementing/verifying them and mark them `- [x]` with a `- **Verified**:` note in `{todo_path}`.
   - If `ring_cli.py selftest` or any DFM/watertightness/bore metric failed, fix the geometry or validation logic immediately.
3. Re-run:
   - `{CONDA_PYTHON} {RING_CLI} selftest`
   - `{CONDA_PYTHON} {RING_CLI} inspect --out {PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_blueprint.png"}`
   - `{CONDA_PYTHON} {RING_CLI} view --presets section_aa,bottom_shank,top_maw,maw_closeup,iso,shoulder_closeup --shading patina --out {PROJECT_ROOT / "outputs" / f"ralph_iter_{iteration:03d}_patina.png"}`
   - Call `read_file` on the updated PNGs to visually confirm the fix.
4. Save checkpoint:
   `{CONDA_PYTHON} {RING_CLI} checkpoint --name "Ralph Loop Iteration #{iteration} Quality Gate Verified"`
"""


def validate_todo_structure(todo_path: Path) -> Tuple[bool, List[str]]:
    """Validate that Stage 1 produced a well-formed, actionable `TODO.md` file."""
    issues: List[str] = []
    if not todo_path.exists():
        return False, [f"{todo_path} does not exist."]
    text = todo_path.read_text(encoding="utf-8").strip()
    if len(text) < 200:
        issues.append(f"{todo_path.name} is too short ({len(text)} chars); expected detailed specification.")
    counts = count_todo_items(text)
    if counts["pending"] == 0:
        issues.append(f"{todo_path.name} has 0 pending `- [ ]` tasks.")
    elif counts["pending"] > 10:
        issues.append(
            f"{todo_path.name} has {counts['pending']} pending tasks (recommended 3 to 5 tightly-scoped tasks)."
        )
    return len(issues) == 0, issues


def verify_post_enact_quality_gate(
    todo_path: Path,
    baseline_snapshot: Dict[str, Any],
    dry_run: bool = False,
) -> Tuple[bool, List[str], Dict[str, Any], str]:
    """
    Host-level automated verification gate executed by `loop.py` after Stage 2.
    Checks:
      1. All `- [ ]` items in `TODO.md` are marked `- [x]`.
      2. `ring_cli.py selftest` exits 0 with `all_100_steps_verified: true`.
      3. Key DFM, watertightness, and blueprint fidelity metrics meet non-regression thresholds.
    """
    if dry_run:
        return True, [], {"status": "dry_run"}, "[DRY RUN]"

    failures: List[str] = []
    if not todo_path.exists():
        failures.append(f"TODO file {todo_path} is missing after Stage 2.")
    else:
        counts = count_todo_items(todo_path.read_text(encoding="utf-8"))
        if counts["pending"] > 0:
            failures.append(
                f"{counts['pending']} task(s) in {todo_path.name} are still unchecked (`- [ ]`) "
                f"({counts['completed']}/{counts['total']} completed)."
            )
        if counts["total"] == 0:
            failures.append(f"{todo_path.name} contains 0 checkbox tasks.")

    selftest_stdout = ""
    selftest_data: Dict[str, Any] = {}
    try:
        proc = subprocess.run(
            [CONDA_PYTHON, str(RING_CLI), "selftest"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        selftest_stdout = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
        if proc.returncode != 0:
            failures.append(f"`ring_cli.py selftest` exited with non-zero code {proc.returncode}.")
        elif proc.stdout.strip():
            selftest_data = json.loads(proc.stdout)
            if selftest_data.get("status") != "ok" or not selftest_data.get("all_100_steps_verified"):
                failures.append("`ring_cli.py selftest` did not report `all_100_steps_verified: true`.")
            if not selftest_data.get("step_ap214_closed_brep_verified", True):
                failures.append("`ring_cli.py selftest` reported `step_ap214_closed_brep_verified: false`.")
            dfm_summary = selftest_data.get("dfm_validation_summary") or {}
            dfm_score = dfm_summary.get(
                "dfm_readiness_score_100",
                selftest_data.get("dfm_readiness_score_100", 0),
            )
            if int(dfm_score or 0) < 100:
                failures.append(f"DFM readiness score dropped below 100: {dfm_score}.")
    except Exception as exc:
        failures.append(f"Exception while running `ring_cli.py selftest`: {exc}")

    post_snapshot = capture_live_baseline_snapshot()
    if post_snapshot.get("status") == "ok":
        val = post_snapshot.get("mesh_validation") or {}
        calib = val.get("us_size_calibration") or {}
        struct = val.get("structural_stability") or {}
        if not val.get("is_watertight"):
            failures.append("Current ring mesh is NOT watertight (`is_watertight: False`).")
        if int(val.get("connected_components", 0)) != 1:
            failures.append(
                f"Expected 1 connected component, got {val.get('connected_components')}."
            )
        if abs(float(calib.get("deviation_mm", 0.0))) > 0.05:
            failures.append(
                f"Inner bore deviation `{calib.get('deviation_mm')} mm` exceeds 0.05 mm."
            )
        if float(val.get("maw_support_free_pct", 0.0)) < 99.0:
            failures.append(
                f"Maw support-free overhang `{val.get('maw_support_free_pct')}%` dropped below 99.0%."
            )
        if float(struct.get("gallery_ceiling_support_free_pct", 0.0)) < 95.0:
            failures.append(
                f"Gallery ceiling support-free pct `{struct.get('gallery_ceiling_support_free_pct')}%` dropped below 95.0%."
            )

    sync_global_skill_scripts()
    return len(failures) == 0, failures, post_snapshot, selftest_stdout


def build_agy_command(
    agy_bin: str,
    prompt: str,
    workspace_dir: Path,
    model: Optional[str] = None,
    effort: Optional[str] = None,
    timeout_sec: int = 0,
    output_format: str = "text",
) -> List[str]:
    """Construct the `agy` CLI command with `--dangerously-skip-permissions`."""
    cmd: List[str] = [
        agy_bin,
        "--dangerously-skip-permissions",
        "--add-dir",
        str(workspace_dir),
    ]
    if model:
        cmd.extend(["--model", model])
    if effort:
        cmd.extend(["--effort", effort])
    if timeout_sec > 0:
        cmd.extend(["--print-timeout", f"{timeout_sec}s"])
    if output_format and output_format != "text":
        cmd.extend(["--output-format", output_format])
    cmd.extend(["-p", prompt])
    return cmd


def run_agy_stage(
    stage_name: str,
    cmd: List[str],
    cwd: Path,
    log_path: Path,
    dry_run: bool = False,
) -> Tuple[int, float, str]:
    """Execute a single `agy` CLI stage with live terminal streaming and file logging."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    header = (
        f"================================================================================\n"
        f"[{dt.datetime.now().isoformat(timespec='seconds')}] STAGE: {stage_name}\n"
        f"Working Directory: {cwd}\n"
        f"Log File: {log_path}\n"
        f"Command: {' '.join(cmd[:-1])} <PROMPT ({len(cmd[-1])} chars)>\n"
        f"================================================================================\n"
    )
    print(header, flush=True)

    if dry_run:
        dry_content = header + "\n--- PROMPT ---\n" + cmd[-1] + "\n"
        log_path.write_text(dry_content, encoding="utf-8")
        print(cmd[-1], flush=True)
        return 0, 0.0, "[DRY RUN]"

    start_t = time.monotonic()
    captured_chunks: List[str] = []

    with log_path.open("w", encoding="utf-8") as log_file:
        log_file.write(header)
        log_file.write("\n--- PROMPT ---\n" + cmd[-1] + "\n\n--- OUTPUT ---\n")
        log_file.flush()

        proc = subprocess.Popen(
            cmd,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            env={**os.environ, "PYTHONUNBUFFERED": "1"},
        )

        assert proc.stdout is not None
        try:
            for line in proc.stdout:
                sys.stdout.write(line)
                sys.stdout.flush()
                log_file.write(line)
                log_file.flush()
                captured_chunks.append(line)
        except KeyboardInterrupt:
            print(f"\n[!] KeyboardInterrupt during {stage_name}; terminating agy process...", flush=True)
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            raise

        return_code = proc.wait()

    elapsed_s = round(time.monotonic() - start_t, 2)
    footer = (
        f"\n--------------------------------------------------------------------------------\n"
        f"[{dt.datetime.now().isoformat(timespec='seconds')}] Finished {stage_name} "
        f"(exit_code={return_code}, elapsed={elapsed_s:.2f}s)\n"
        f"--------------------------------------------------------------------------------\n"
    )
    print(footer, flush=True)
    with log_path.open("a", encoding="utf-8") as log_file:
        log_file.write(footer)

    return return_code, elapsed_s, "".join(captured_chunks)


def count_todo_items(todo_text: str) -> Dict[str, int]:
    """Count pending `- [ ]` and completed `- [x]` items in the todo markdown."""
    pending = 0
    completed = 0
    for raw_line in todo_text.splitlines():
        line = raw_line.strip()
        if line.startswith("- [ ]") or line.startswith("* [ ]"):
            pending += 1
        elif (
            line.startswith("- [x]")
            or line.startswith("- [X]")
            or line.startswith("* [x]")
            or line.startswith("* [X]")
        ):
            completed += 1
    return {"pending": pending, "completed": completed, "total": pending + completed}


def append_loop_history(record: Dict[str, object]) -> None:
    """Append a structured JSONL telemetry entry for each loop iteration."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    history_file = LOG_DIR / "loop_history.jsonl"
    with history_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Ralph-style long-running autonomous loop using Antigravity CLI (`agy`) "
            "with `--dangerously-skip-permissions` and automated DFM/visual quality gates."
        )
    )
    parser.add_argument(
        "-n",
        "--iterations",
        type=int,
        default=0,
        help="Number of full plan->enact iterations to run (0 = run indefinitely, default: 0).",
    )
    parser.add_argument(
        "--max-minutes",
        type=float,
        default=0.0,
        help="Maximum total wall-clock runtime in minutes before stopping cleanly (0 = unlimited, default: 0).",
    )
    parser.add_argument(
        "--todo-file",
        type=Path,
        default=DEFAULT_TODO_FILE,
        help=f"Path to the markdown TODO file shared between Stage 1 and Stage 2 (default: {DEFAULT_TODO_FILE}).",
    )
    parser.add_argument(
        "--phase",
        choices=["both", "plan", "enact"],
        default="both",
        help="Run both stages ('both'), only Stage 1 ('plan'), or only Stage 2 ('enact').",
    )
    parser.add_argument(
        "--focus",
        type=str,
        default=None,
        help="Optional focus directive injected into the Stage 1 planning prompt.",
    )
    parser.add_argument(
        "--resume-pending",
        action="store_true",
        default=True,
        help="If `TODO.md` already has pending `- [ ]` tasks at the start of an iteration, enact them before planning new ones (default: True).",
    )
    parser.add_argument(
        "--no-resume-pending",
        dest="resume_pending",
        action="store_false",
        help="Always run Stage 1 (`PLAN`) even if `TODO.md` has pending `- [ ]` tasks.",
    )
    parser.add_argument(
        "--sleep",
        type=float,
        default=5.0,
        help="Seconds to sleep between loop iterations (default: 5.0).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=0,
        help="Optional per-stage timeout in seconds passed to `agy --print-timeout` (0 = auto-managed).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Optional `--model` argument passed to `agy`.",
    )
    parser.add_argument(
        "--effort",
        choices=["low", "medium", "high", "xhigh", "max"],
        default=None,
        help="Optional `--effort` reasoning level passed to `agy`.",
    )
    parser.add_argument(
        "--agy-bin",
        type=str,
        default=None,
        help="Explicit path to the `agy` CLI binary (auto-detected if omitted).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print and log the Stage 1 and Stage 2 `agy` commands and prompts without executing `agy`.",
    )
    parser.add_argument(
        "--mode",
        choices=["improve", "heart"],
        default="improve",
        help="Loop mode: 'improve' (CAD/DFM improvement loop) or 'heart' (`rithem_of_my_heart` introspective poetry & ring loop).",
    )
    parser.add_argument(
        "--heart",
        action="store_true",
        help="Shortcut for `--mode heart` (launch the `rithem_of_my_heart` introspective Antigravity Ralph loop).",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    if args.heart or args.mode == "heart":
        import heart_ralph_loop

        fwd: List[str] = []
        if args.iterations:
            fwd.extend(["--iterations", str(args.iterations)])
        if args.max_minutes:
            fwd.extend(["--max-minutes", str(args.max_minutes)])
        if args.sleep:
            fwd.extend(["--sleep", str(args.sleep)])
        if args.timeout:
            fwd.extend(["--timeout", str(args.timeout)])
        if args.model:
            fwd.extend(["--model", args.model])
        if args.effort:
            fwd.extend(["--effort", args.effort])
        if args.agy_bin:
            fwd.extend(["--agy-bin", args.agy_bin])
        if args.dry_run:
            fwd.append("--dry-run")
        return heart_ralph_loop.main(fwd)

    agy_bin = resolve_agy_binary(args.agy_bin)
    todo_path = args.todo_file.resolve()
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    TODO_ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

    stop_requested = False

    def _handle_sig(signum: int, _frame: object) -> None:
        nonlocal stop_requested
        stop_requested = True
        print(
            f"\n[!] Signal {signum} received — will stop cleanly after current step completes.",
            flush=True,
        )

    signal.signal(signal.SIGINT, _handle_sig)
    signal.signal(signal.SIGTERM, _handle_sig)

    loop_start_monotonic = time.monotonic()
    max_seconds = max(0.0, float(args.max_minutes) * 60.0)

    def _remaining_seconds() -> Optional[float]:
        if max_seconds <= 0.0:
            return None
        return max(0.0, max_seconds - (time.monotonic() - loop_start_monotonic))

    print(
        f"================================================================================\n"
        f"RALPH AUTONOMOUS IMPROVEMENT LOOP — 3D RING STUDIO (QUALITY-GATED EDITION)\n"
        f"  Project Root   : {PROJECT_ROOT}\n"
        f"  AGY Binary     : {agy_bin} (--dangerously-skip-permissions)\n"
        f"  Conda Python   : {CONDA_PYTHON}\n"
        f"  TODO File      : {todo_path}\n"
        f"  Log Directory  : {LOG_DIR}\n"
        f"  Iterations     : {'INFINITE (Ctrl+C to stop)' if args.iterations == 0 else args.iterations}\n"
        f"  Max Duration   : {'UNLIMITED' if max_seconds <= 0 else f'{args.max_minutes:.1f} min ({int(max_seconds)}s)'}\n"
        f"  Phase Mode     : {args.phase}\n"
        f"  Resume Pending : {args.resume_pending}\n"
        f"  Dry Run        : {args.dry_run}\n"
        f"================================================================================",
        flush=True,
    )

    iteration = 0
    try:
        while not stop_requested:
            rem = _remaining_seconds()
            if rem is not None and rem <= 0.0:
                print(
                    f"\n[+] Reached maximum runtime budget ({args.max_minutes:.1f} min). Exiting loop cleanly.",
                    flush=True,
                )
                break

            iteration += 1
            if args.iterations > 0 and iteration > args.iterations:
                print(f"\n[+] Reached target iteration count ({args.iterations}). Exiting loop.", flush=True)
                break

            iter_ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
            baseline_snapshot = capture_live_baseline_snapshot()
            recent_completed = summarize_recent_completed_tasks(todo_path)

            existing_counts = (
                count_todo_items(todo_path.read_text(encoding="utf-8"))
                if todo_path.exists()
                else {"pending": 0, "completed": 0, "total": 0}
            )
            skip_plan_due_to_pending = (
                args.phase == "both"
                and args.resume_pending
                and existing_counts["pending"] > 0
                and not args.dry_run
            )

            plan_rc = 0
            plan_elapsed = 0.0
            enact_rc = 0
            enact_elapsed = 0.0
            remediate_rc = 0
            remediate_elapsed = 0.0

            # ------------------------------------------------------------------
            # STAGE 1: Discover & Plan -> Write TODO.md
            # ------------------------------------------------------------------
            if args.phase in ("both", "plan") and not skip_plan_due_to_pending:
                rem = _remaining_seconds()
                stage1_timeout = args.timeout
                if rem is not None:
                    if rem <= 15.0:
                        print("\n[+] Less than 15s remaining in runtime budget; stopping before Stage 1.", flush=True)
                        break
                    # Reserve at least 65% of remaining time for Stage 2 when running both stages
                    plan_share = int(rem * 0.35) if args.phase == "both" else int(rem)
                    plan_share = max(60, min(int(rem), plan_share))
                    stage1_timeout = plan_share if stage1_timeout <= 0 else min(stage1_timeout, int(rem))

                if not args.dry_run:
                    archive_todo_if_needed(todo_path, iteration, iter_ts)

                plan_prompt = build_plan_prompt(
                    iteration=iteration,
                    todo_path=todo_path,
                    baseline_snapshot=baseline_snapshot,
                    recent_completed_summary=recent_completed,
                    focus=args.focus,
                    stage_timeout_sec=stage1_timeout,
                )
                plan_cmd = build_agy_command(
                    agy_bin=agy_bin,
                    prompt=plan_prompt,
                    workspace_dir=PROJECT_ROOT,
                    model=args.model,
                    effort=args.effort,
                    timeout_sec=stage1_timeout,
                )
                plan_log = LOG_DIR / f"iter_{iteration:03d}_{iter_ts}_stage1_plan.log"
                plan_rc, plan_elapsed, _ = run_agy_stage(
                    stage_name=f"Iteration #{iteration} — Stage 1: Plan & Write {todo_path.name}",
                    cmd=plan_cmd,
                    cwd=PROJECT_ROOT,
                    log_path=plan_log,
                    dry_run=args.dry_run,
                )

                if args.dry_run and not todo_path.exists():
                    sample_todo = (
                        f"# Ralph Loop Improvement TODO — Iteration #{iteration} (Dry-Run Seed)\n\n"
                        f"- [ ] **Task 1: Verify Maw Tooth Curvature & Abyssal Throat Staggering**\n"
                        f"  - Target: `app/generators/sandworm_ring.py` (`_build_sculpted_maw_tooth`)\n"
                        f"  - Verification: Run `{CONDA_PYTHON} {RING_CLI} selftest` and inspect `patina` sheet.\n"
                    )
                    todo_path.write_text(sample_todo, encoding="utf-8")

                todo_valid, todo_issues = validate_todo_structure(todo_path)
                if not todo_valid:
                    print(
                        f"[!] Stage 1 TODO validation notice: {'; '.join(todo_issues)}",
                        flush=True,
                    )
            elif skip_plan_due_to_pending:
                print(
                    f"[*] Resuming {existing_counts['pending']} pending `- [ ]` task(s) already in "
                    f"{todo_path.name} (skipping Stage 1 planning for Iteration #{iteration}).",
                    flush=True,
                )

            if stop_requested:
                break

            # ------------------------------------------------------------------
            # STAGE 2: Read TODO.md & Enact Improvements
            # ------------------------------------------------------------------
            todo_before_counts = {"pending": 0, "completed": 0, "total": 0}
            todo_after_counts = {"pending": 0, "completed": 0, "total": 0}
            gate_passed = True
            gate_failures: List[str] = []

            if args.phase in ("both", "enact"):
                rem = _remaining_seconds()
                stage2_timeout = args.timeout
                if rem is not None:
                    if rem <= 15.0:
                        print("\n[+] Less than 15s remaining in runtime budget; stopping before Stage 2.", flush=True)
                        break
                    stage2_timeout = int(rem) if stage2_timeout <= 0 else min(stage2_timeout, int(rem))

                if not todo_path.exists():
                    print(
                        f"[!] Warning: {todo_path} does not exist after Stage 1; skipping Stage 2 for iteration #{iteration}.",
                        flush=True,
                    )
                else:
                    todo_contents = todo_path.read_text(encoding="utf-8")
                    todo_before_counts = count_todo_items(todo_contents)
                    print(
                        f"[*] Loaded {todo_path.name} for Stage 2: "
                        f"{todo_before_counts['pending']} pending / "
                        f"{todo_before_counts['completed']} completed items.",
                        flush=True,
                    )

                    baseline_stl_path = None if args.dry_run else snapshot_baseline_stl(iteration)
                    enact_prompt = build_enact_prompt(
                        iteration=iteration,
                        todo_path=todo_path,
                        todo_contents=todo_contents,
                        baseline_snapshot=baseline_snapshot,
                        baseline_stl_path=baseline_stl_path,
                        stage_timeout_sec=stage2_timeout,
                    )
                    enact_cmd = build_agy_command(
                        agy_bin=agy_bin,
                        prompt=enact_prompt,
                        workspace_dir=PROJECT_ROOT,
                        model=args.model,
                        effort=args.effort,
                        timeout_sec=stage2_timeout,
                    )
                    enact_log = LOG_DIR / f"iter_{iteration:03d}_{iter_ts}_stage2_enact.log"
                    enact_rc, enact_elapsed, _ = run_agy_stage(
                        stage_name=f"Iteration #{iteration} — Stage 2: Read {todo_path.name} & Enact Improvements",
                        cmd=enact_cmd,
                        cwd=PROJECT_ROOT,
                        log_path=enact_log,
                        dry_run=args.dry_run,
                    )

                    # ----------------------------------------------------------
                    # STAGE 2B: Automated Host Quality Gate & Remediation Pass
                    # ----------------------------------------------------------
                    gate_passed, gate_failures, post_snapshot, selftest_out = (
                        verify_post_enact_quality_gate(
                            todo_path=todo_path,
                            baseline_snapshot=baseline_snapshot,
                            dry_run=args.dry_run,
                        )
                    )
                    if gate_passed:
                        print(
                            f"[+] Automated Quality Gate PASSED for Iteration #{iteration} "
                            f"(selftest=OK, watertight=True, DFM=100/100, all TODO items [x]).",
                            flush=True,
                        )
                    else:
                        print(
                            f"[!] Automated Quality Gate detected {len(gate_failures)} issue(s) after Stage 2:\n"
                            + "\n".join(f"    - {msg}" for msg in gate_failures),
                            flush=True,
                        )
                        rem = _remaining_seconds()
                        can_remediate = not stop_requested and (rem is None or rem > 45.0)
                        if can_remediate:
                            remediate_timeout = args.timeout
                            if rem is not None:
                                remediate_timeout = (
                                    int(rem)
                                    if remediate_timeout <= 0
                                    else min(remediate_timeout, int(rem))
                                )
                            remediate_prompt = build_remediation_prompt(
                                iteration=iteration,
                                todo_path=todo_path,
                                todo_contents=todo_path.read_text(encoding="utf-8"),
                                gate_failures=gate_failures,
                                selftest_output=selftest_out,
                                stage_timeout_sec=remediate_timeout,
                            )
                            remediate_cmd = build_agy_command(
                                agy_bin=agy_bin,
                                prompt=remediate_prompt,
                                workspace_dir=PROJECT_ROOT,
                                model=args.model,
                                effort=args.effort,
                                timeout_sec=remediate_timeout,
                            )
                            remediate_log = (
                                LOG_DIR / f"iter_{iteration:03d}_{iter_ts}_stage2b_remediate.log"
                            )
                            remediate_rc, remediate_elapsed, _ = run_agy_stage(
                                stage_name=f"Iteration #{iteration} — Stage 2B: Automated Quality Gate Remediation",
                                cmd=remediate_cmd,
                                cwd=PROJECT_ROOT,
                                log_path=remediate_log,
                                dry_run=args.dry_run,
                            )
                            gate_passed, gate_failures, post_snapshot, _ = (
                                verify_post_enact_quality_gate(
                                    todo_path=todo_path,
                                    baseline_snapshot=baseline_snapshot,
                                    dry_run=args.dry_run,
                                )
                            )
                            print(
                                f"[*] Post-Remediation Quality Gate Status: "
                                f"{'PASSED' if gate_passed else f'FAILED ({len(gate_failures)} issue(s))'}",
                                flush=True,
                            )

                    if todo_path.exists():
                        todo_after_counts = count_todo_items(todo_path.read_text(encoding="utf-8"))

            append_loop_history(
                {
                    "iteration": iteration,
                    "timestamp": dt.datetime.now().isoformat(timespec="seconds"),
                    "phase_mode": args.phase,
                    "dry_run": args.dry_run,
                    "skipped_plan_for_pending_todo": skip_plan_due_to_pending,
                    "todo_file": str(todo_path),
                    "stage1_exit_code": plan_rc,
                    "stage1_elapsed_s": plan_elapsed,
                    "stage2_exit_code": enact_rc,
                    "stage2_elapsed_s": enact_elapsed,
                    "stage2b_remediate_exit_code": remediate_rc,
                    "stage2b_remediate_elapsed_s": remediate_elapsed,
                    "todo_counts_before_enact": todo_before_counts,
                    "todo_counts_after_enact": todo_after_counts,
                    "quality_gate_passed": gate_passed,
                    "quality_gate_failures": gate_failures,
                }
            )

            if args.iterations > 0 and iteration >= args.iterations:
                print(f"\n[+] Completed all {args.iterations} requested iteration(s).", flush=True)
                break

            if not stop_requested and args.sleep > 0:
                print(f"[*] Sleeping {args.sleep:.1f}s before Iteration #{iteration + 1}...", flush=True)
                time.sleep(args.sleep)

    except KeyboardInterrupt:
        print("\n[!] Loop interrupted by user. Exiting cleanly.", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
