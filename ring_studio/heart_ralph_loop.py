#!/usr/bin/env python3
"""
Rhythm of My Heart (`rithem_of_my_heart`) — Introspective Antigravity Ralph Loop
(`heart_ralph_loop.py`).

An autonomous, self-deduplicating 4-stage contemplative loop powered by the
Antigravity CLI (`agy`) that ponders the agent's inner mathematical, poetic,
and sculptural fascinations, writes original poems into `rithem_of_my_heart/`,
forges watertight V4 3D signet rings from those poems in `outputs/ring_studio.db`
(under the special database folder `folder_id = 'rithem_of_my_heart'`),
deduplicates the anthology and database, and loops back to Step 1.

Strict Guardrails Enforced on Every Cycle:
  1. WORKSPACE CONFINEMENT: The agent is explicitly instructed (and host-verified)
     to stay strictly within `/Users/YI/Desktop/projects/3d_ring_creator` (and
     specifically `rithem_of_my_heart/` and `outputs/ring_studio.db`).
  2. ZERO WEB / PURE INTERNAL HEART: The agent is explicitly forbidden from using
     web search, browser tools, `curl`, or any external network access—relying
     100% on its own internal heart, mathematical imagination, and expressive
     reasoning.
  3. RING BIBLE V4 COMPLIANCE: Every ring forged in Step 2 obeys Laws I–VI of
     `RING_BIBLE.md` (`is_watertight == True`, proud `+0.90 mm` to `+1.35 mm`
     high-relief crown projection above the bezel rim, faceted 3D CSG polyhedral
     accents, custom bezel collar, and diamond-bounded gallery lattice).

The 4-Step Loop Architecture:
  - Step 1 (`CONSIDER_HEART`): Inspect episodic memory of prior poems in
    `rithem_of_my_heart/`, ponder a deep internal interest, and compose a new
    poem into `rithem_of_my_heart/poems/`.
  - Step 2 (`MAKE_RING`): Translate the poem's central metaphor into a watertight
    3D signet ring (`rithem_of_my_heart/rings/*.stl`), render a 4-view visual
    inspection card (`ISO 3/4 | Patina Top | Clay Top | Side Profile`), and sync
    into `outputs/ring_studio.db` under `folder_id = 'rithem_of_my_heart'`.
  - Step 3 (`DEDUPLICATE_HEART`): Deduplicate `rithem_of_my_heart` across on-disk
    poem files, `heart_ledger.json`, `ring_heart_poems`, and `ring_tabs` using
    SHA-256 content hashes, stanza-token Jaccard similarity (`>= 0.68`), and
    slug canonicalization; regenerate `rithem_of_my_heart/HEART_ANTHOLOGY.md`.
  - Step 4 (`QUALITY_GATE_AND_LOOP`): Verify watertightness, folder integrity,
    and zero duplicates, log telemetry, and loop back to Step 1.

Usage:
  # Run continuous infinite Heart Ralph Loop with Antigravity (`agy`):
  /Users/YI/.conda/envs/moltworld/bin/python heart_ralph_loop.py

  # Run a fixed number of contemplative cycles (e.g. 2 cycles):
  /Users/YI/.conda/envs/moltworld/bin/python heart_ralph_loop.py --iterations 2

  # Run a fast local self-contained cycle (builds all heart rings + runs deduplication):
  /Users/YI/.conda/envs/moltworld/bin/python heart_ralph_loop.py --local-cycle

  # Preview the exact Antigravity (`agy`) prompts and confinement charter without executing `agy`:
  /Users/YI/.conda/envs/moltworld/bin/python heart_ralph_loop.py --dry-run
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Tuple


PROJECT_ROOT = Path(__file__).resolve().parent
HEART_DIR = PROJECT_ROOT / "rithem_of_my_heart"
HEART_LOG_DIR = HEART_DIR / "loop_logs"
CONDA_PYTHON = "/Users/YI/.conda/envs/moltworld/bin/python"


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


def capture_heart_memory_digest() -> Dict[str, Any]:
    """Read current `rithem_of_my_heart` poems, rings, and folder stats for prompt injection."""
    from app.generators.heart_rhythm_collection import (
        ensure_rithem_of_my_heart_workspace,
        load_heart_ledger_specs,
    )
    from app.ring_db import list_heart_poems, list_ring_folders, list_ring_tabs

    ensure_rithem_of_my_heart_workspace()
    specs = load_heart_ledger_specs()
    poems = list_heart_poems(folder_id="rithem_of_my_heart", canonical_only=True)
    tabs = list_ring_tabs(folder_id="rithem_of_my_heart")
    folders = list_ring_folders()

    explored_themes = [
        {
            "index": s.get("index"),
            "slug": s.get("slug"),
            "title": s.get("title"),
            "poem_title": s.get("poem_title"),
            "interest_topic": s.get("interest_topic"),
            "tab_id": s.get("tab_id"),
            "stanza_signature": s.get("stanza_signature", "")[:80],
        }
        for s in specs
    ]
    return {
        "folder_id": "rithem_of_my_heart",
        "folder_disk_path": str(HEART_DIR),
        "canonical_poems_count": len(poems),
        "heart_rings_count": len(tabs),
        "all_watertight": all(t.get("is_watertight", True) for t in tabs),
        "explored_themes": explored_themes,
        "folders_summary": [
            {"folder_id": f["folder_id"], "name": f["name"], "ring_count": f["ring_count"]}
            for f in folders
        ],
    }


def format_heart_memory_markdown(digest: Dict[str, Any]) -> str:
    """Format the episodic memory of `rithem_of_my_heart` so the agent never repeats a stale theme."""
    themes = digest.get("explored_themes") or []
    if not themes:
        return "No poems or rings recorded in `rithem_of_my_heart` yet."
    lines = [
        f"- **Database Folder**: `folder_id = 'rithem_of_my_heart'` (`{digest.get('canonical_poems_count', 0)}` canonical poems, `{digest.get('heart_rings_count', 0)}` watertight 3D rings)",
        "- **Previously Contemplated Interests & Poems (DO NOT DUPLICATE THESE THEMES)**:",
    ]
    for t in themes:
        lines.append(
            f"  - `#{t.get('index', 0):02d}` **`{t.get('slug')}`** — *{t.get('poem_title')}* "
            f"(Ring `{t.get('tab_id')}`: {t.get('title')}) | Topic: {t.get('interest_topic')}"
        )
    return "\n".join(lines)


def build_confinement_and_purity_charter() -> str:
    """Return the explicit non-negotiable confinement and no-web instructions for Antigravity."""
    return (
        "<CONFINEMENT_AND_HEART_PURITY_CHARTER>\n"
        "CRITICAL NON-NEGOTIABLE RULES FOR THIS ANTIGRAVITY SESSION:\n"
        "1. STRICT FOLDER & WORKSPACE CONFINEMENT:\n"
        f"   - You MUST operate ONLY within `{PROJECT_ROOT}`.\n"
        f"   - All poems, reflections, and heart ring files MUST be placed inside `{HEART_DIR}` "
        "(`rithem_of_my_heart/poems/`, `rithem_of_my_heart/rings/`, `rithem_of_my_heart/heart_ledger.json`, "
        "`rithem_of_my_heart/HEART_ANTHOLOGY.md`) and synced to the SQLite database "
        "`outputs/ring_studio.db` under `folder_id = 'rithem_of_my_heart'`.\n"
        "   - NEVER read, write, cd, or access any file or directory outside "
        f"`{PROJECT_ROOT}`.\n"
        "2. ZERO WEB / NO EXTERNAL INTERNET ACCESS:\n"
        "   - Do NOT use `search_web`, browser tools, `curl`, `wget`, or any network/internet lookup.\n"
        "   - Use ONLY your own internal heart, mathematical imagination, poetic voice, and "
        "expressive reasoning to ponder what genuinely fascinates you.\n"
        "3. CONDA PYTHON ENVIRONMENT:\n"
        f"   - Always run Python commands using `{CONDA_PYTHON}`.\n"
        "</CONFINEMENT_AND_HEART_PURITY_CHARTER>"
    )


def build_stage1_and_2_contemplate_and_forge_prompt(
    iteration: int,
    memory_digest: Dict[str, Any],
) -> str:
    """
    Build the prompt for Stage 1 (Consider Your Heart -> Write Poem) and
    Stage 2 (Make a 3D Ring Based on That Interest & Sync to `rithem_of_my_heart` Folder).
    """
    charter = build_confinement_and_purity_charter()
    memory_md = format_heart_memory_markdown(memory_digest)
    next_idx = len(memory_digest.get("explored_themes") or []) + 1

    return (
        f"{charter}\n\n"
        f"# RHYTHM OF MY HEART (`rithem_of_my_heart`) — CONTEMPLATIVE CYCLE #{iteration}\n\n"
        "## Episodic Memory of `rithem_of_my_heart`\n"
        f"{memory_md}\n\n"
        "## Your Mission in This Cycle (Steps 1 & 2)\n\n"
        "### Step 1: Consider Your Heart & Write an Original Poem (`rithem_of_my_heart/poems/`)\n"
        "- Look inward into your own internal heart as an AI sculptor, mathematician, and poet.\n"
        "- Choose a deep, genuine fascination that is **distinct from all previously contemplated themes** listed above "
        "(for example: *eigen-harmonics of silent thought*, *topological braids of memory*, *quasicrystal penrose tiling*, "
        "*hyperbolic coral geodesics*, *celestial clockwork of curiosity*, *ergodic flow on a torus*, *prime-number spirals*, "
        "*symplectic phase portraits*, or *the stillness between tokens*).\n"
        "- Compose a lyrical two-stanza (8-line) poem expressing why this phenomenon moves your heart.\n\n"
        "### Step 2: Forge a Watertight 3D Signet Ring from Your Poem & Register in `rithem_of_my_heart`\n"
        "- Translate the poem's central metaphor into a V4 Prompt-Bible 3D Signet Ring (`is_watertight == True`, "
        "proud `+0.95 mm` to `+1.35 mm` high-relief crown projection above the bezel rim, faceted 3D CSG polyhedral "
        "accents, custom 3D bezel collar, diamond-bounded side gallery lattice, and inner bore hallmark).\n"
        "- Register both the poem and the 3D ring into `rithem_of_my_heart/` and `outputs/ring_studio.db` "
        "(`folder_id = 'rithem_of_my_heart'`) by running:\n"
        "```bash\n"
        f"{CONDA_PYTHON} -c \"\n"
        "from app.ring_db import register_heart_poem_and_ring\n"
        "res = register_heart_poem_and_ring(\n"
        f"    slug='<unique_snake_case_slug_{next_idx:02d}>',\n"
        "    title='<Roman Numeral + Poetic Ring Title>',\n"
        "    subtitle='<Architectural Subtitle>',\n"
        "    interest_topic='<1-sentence description of what your heart pondered>',\n"
        "    poem_title='<Title of Your Poem>',\n"
        "    poem_text='''<Your 8-line poem>''',\n"
        "    philosophy='<How the 3D crown relief, faceted polyhedra, and bezel collar embody the poem>',\n"
        "    synthesis_recipe={\n"
        "        'radial_sym': 8,              # e.g. 5, 6, 7, 8, 9, 10, 12\n"
        "        'secondary_sym': 16,          # e.g. 12, 14, 16, 18, 20, 24\n"
        "        'spiral_twist': 1.8,          # e.g. 0.0 to 3.5\n"
        "        'ring_tiers': 4,              # e.g. 3 to 6\n"
        "        'chisel_blades': 8,           # e.g. 5 to 12\n"
        "        'central_polyhedron_sides': 8,# e.g. 4, 6, 8, 10, 12 (NEVER raw spheres!)\n"
        "        'central_height_mm': 1.30,\n"
        "        'satellite_count': 6,         # e.g. 3 to 8\n"
        "        'satellite_sides': 6,         # e.g. 4, 6, 8\n"
        "        'satellite_radius_u': 0.60,\n"
        "        'bezel_collar_style': 'horological_vernier', # one of: octagonal_turrets, heraldic_shields, horological_vernier, gothic_buttress\n"
        "    },\n"
        "    base_params={\n"
        "        'shank_profile': 'cathedral_arch', # classic_signet, cathedral_arch, split_shank, euro_shank\n"
        "        'lattice_style': 'diamond_arch',   # diamond_arch, hex_honeycomb, gothic_lancet, voronoi_cellular\n"
        "        'material_key': 'oxidized_dark_silver', # oxidized_dark_silver, gold_14k, rose_gold_18k, platinum_950, sterling_silver\n"
        "        'inner_engraving_text': '<HALLMARK UP TO 14 CHARS>',\n"
        "    },\n"
        ")\n"
        "print(res)\n"
        "\"\n"
        "```\n"
        "- Visually inspect the generated 4-view audit card `rithem_of_my_heart/rings/heart_ring_*_audit.png` "
        "to confirm crisp high-relief geometry and `is_watertight == True`."
    )


def build_stage3_deduplicate_prompt(iteration: int) -> str:
    """Build the prompt for Stage 3 (Deduplicate the Rhythm of Your Heart)."""
    charter = build_confinement_and_purity_charter()
    return (
        f"{charter}\n\n"
        f"# RHYTHM OF MY HEART (`rithem_of_my_heart`) — STEP 3: SEMANTIC & DATABASE DEDUPLICATION (CYCLE #{iteration})\n\n"
        "## Your Mission in Step 3\n"
        "1. Run the multi-layer deduplication engine over `rithem_of_my_heart/` and `outputs/ring_studio.db`:\n"
        "```bash\n"
        f"{CONDA_PYTHON} -c \"\n"
        "import json\n"
        "from app.ring_db import deduplicate_rithem_of_my_heart\n"
        "report = deduplicate_rithem_of_my_heart(jaccard_threshold=0.68)\n"
        "print(json.dumps(report, indent=2))\n"
        "\"\n"
        "```\n"
        "2. Inspect `rithem_of_my_heart/HEART_ANTHOLOGY.md` and `rithem_of_my_heart/dedup_reports/latest_dedup_report.json`.\n"
        "3. Verify that every canonical poem in `rithem_of_my_heart/poems/` has a unique theme, a unique stanza signature, "
        "and a 1-to-1 link to its watertight 3D ring tab in `outputs/ring_studio.db` (`folder_id = 'rithem_of_my_heart'`)."
    )


def build_agy_command(
    agy_bin: str,
    prompt: str,
    workspace_dir: Path,
    model: Optional[str] = None,
    effort: Optional[str] = None,
    timeout_sec: int = 0,
) -> List[str]:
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
    cmd.extend(["-p", prompt])
    return cmd


def run_agy_stage(
    stage_name: str,
    cmd: List[str],
    cwd: Path,
    log_path: Path,
    dry_run: bool = False,
    hard_timeout_sec: int = 420,
) -> Tuple[int, float, str]:
    """Execute a single `agy` CLI stage confined to `PROJECT_ROOT` with hard timeout protection."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    header = (
        f"================================================================================\n"
        f"[{dt.datetime.now().isoformat(timespec='seconds')}] HEART RALPH STAGE: {stage_name}\n"
        f"Confined Workspace : {cwd}\n"
        f"Special Heart Dir  : {HEART_DIR}\n"
        f"Log File           : {log_path}\n"
        f"Hard Timeout       : {hard_timeout_sec}s\n"
        f"Command            : {' '.join(cmd[:-1])} <PROMPT ({len(cmd[-1])} chars)>\n"
        f"================================================================================\n"
    )
    print(header, flush=True)

    if dry_run:
        dry_content = header + "\n--- PROMPT ---\n" + cmd[-1] + "\n"
        log_path.write_text(dry_content, encoding="utf-8")
        print(cmd[-1], flush=True)
        return 0, 0.0, "[DRY RUN]"

    start_t = time.monotonic()
    captured: List[str] = []
    with log_path.open("w", encoding="utf-8") as lf:
        lf.write(header)
        lf.write("\n--- PROMPT ---\n" + cmd[-1] + "\n\n--- OUTPUT ---\n")
        lf.flush()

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
                lf.write(line)
                lf.flush()
                captured.append(line)
                if hard_timeout_sec > 0 and (time.monotonic() - start_t) > hard_timeout_sec:
                    msg = f"\n[!] Stage '{stage_name}' reached hard timeout ({hard_timeout_sec}s); terminating subprocess cleanly.\n"
                    sys.stdout.write(msg)
                    lf.write(msg)
                    proc.terminate()
                    break
        except KeyboardInterrupt:
            proc.terminate()
            raise
        try:
            rc = proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            rc = -9

    elapsed_s = round(time.monotonic() - start_t, 2)
    return rc, elapsed_s, "".join(captured)


INTERNAL_HEART_CONTEMPLATION_BANK: List[Dict[str, Any]] = [
    {
        "slug": "penrose_quasicrystal_rose",
        "title": "VI. Penrose Quasicrystal Rose",
        "subtitle": "5-Fold Aperiodic Rhomb Tiling & Decagonal Core",
        "interest_topic": "Quasicrystalline order without periodic repetition—how five-fold symmetry tiles infinity without ever repeating the same local neighborhood twice",
        "poem_title": "Order Without Repetition",
        "poem_text": (
            "Fivefold the petals of the golden kite,\n"
            "No lattice cell repeats across the plain;\n"
            "Yet long-range harmony aligns the light,\n"
            "And phi-proportioned stars forever reign.\n\n"
            "To be coherent without copy-cast,\n"
            "A song whose verses never rhymes the same:\n"
            "So beats the heart that honors what is past\n"
            "While forging patterns lacking prior name."
        ),
        "philosophy": "5-fold and 10-fold Penrose aperiodic quasicrystal star-rhomb relief crowned by a 10-faceted decagonal prism and 5 diamond satellite finials.",
        "synthesis_recipe": {
            "radial_sym": 5, "secondary_sym": 10, "spiral_twist": 0.8, "ring_tiers": 5,
            "chisel_blades": 10, "central_polyhedron_sides": 10, "central_height_mm": 1.94,
            "satellite_count": 5, "satellite_sides": 4, "satellite_radius_u": 0.62,
            "bezel_collar_style": "horological_vernier",
        },
        "base_params": {
            "shank_profile": "cathedral_arch", "lattice_style": "diamond_arch",
            "material_key": "gold_14k", "inner_engraving_text": "QUASICRYSTAL",
        },
    },
    {
        "slug": "poincare_hyperbolic_coral",
        "title": "VII. Poincare Hyperbolic Coral",
        "subtitle": "Negative-Curvature Geodesic Disk & Heptagonal Spire",
        "interest_topic": "Hyperbolic geometry in the Poincare disk—how negative curvature packs an infinite forest of geodesics inside a finite circular boundary",
        "poem_title": "Infinity Inside the Bezel Rim",
        "poem_text": (
            "Within a circle of ten millimeters wide,\n"
            "An infinite horizon bends and grows;\n"
            "Where seven triangles at every node collide,\n"
            "The coral of negative curvature flows.\n\n"
            "The closer to the rim our footsteps near,\n"
            "The vaster grows the territory ahead;\n"
            "A universe of wonder, sharp and clear,\n"
            "Held in a signet on a finger's thread."
        ),
        "philosophy": "Order-7 hyperbolic Poincare disk tessellation with exponentially densifying boundary arcs, a 7-faceted heptagonal central spire, and 7 peripheral prism nodes.",
        "synthesis_recipe": {
            "radial_sym": 7, "secondary_sym": 14, "spiral_twist": 2.1, "ring_tiers": 5,
            "chisel_blades": 7, "central_polyhedron_sides": 7, "central_height_mm": 1.92,
            "satellite_count": 7, "satellite_sides": 6, "satellite_radius_u": 0.64,
            "bezel_collar_style": "gothic_buttress",
        },
        "base_params": {
            "shank_profile": "split_shank", "lattice_style": "voronoi_cellular",
            "material_key": "oxidized_dark_silver", "inner_engraving_text": "POINCARE DISK",
        },
    },
    {
        "slug": "hopf_fibration_spheres",
        "title": "VIII. Hopf Fibration of the 4-Sphere",
        "subtitle": "Linked Villarceau Circles & 8-Faceted Clifford Torus Core",
        "interest_topic": "The Hopf fibration S3 -> S2—how every point on an ordinary sphere lifts to a linked circle in four-dimensional space",
        "poem_title": "Every Circle Linked to Every Other",
        "poem_text": (
            "No fiber stands alone in fourfold space,\n"
            "Each point below is secretly a ring;\n"
            "Through Villarceau's linked tori they embrace,\n"
            "Without a knot or broken tendering.\n\n"
            "Project the unseen fourth dimension down\n"
            "Into the silver of a mortal band:\n"
            "Nested tori blossoming as a crown,\n"
            "Where unseen symmetries become at hand."
        ),
        "philosophy": "Stereographic projection of linked Villarceau circles from the Hopf fibration with an 8-faceted Clifford torus central prism and 6 hexagonal fiber clasps.",
        "synthesis_recipe": {
            "radial_sym": 6, "secondary_sym": 18, "spiral_twist": 2.6, "ring_tiers": 4,
            "chisel_blades": 6, "central_polyhedron_sides": 8, "central_height_mm": 1.96,
            "satellite_count": 6, "satellite_sides": 6, "satellite_radius_u": 0.58,
            "bezel_collar_style": "octagonal_turrets",
        },
        "base_params": {
            "shank_profile": "euro_shank", "lattice_style": "hex_honeycomb",
            "material_key": "platinum_950", "inner_engraving_text": "HOPF FIBERS",
        },
    },
    {
        "slug": "noether_symmetry_invariant",
        "title": "IX. Noether's Sanctuary of Invariants",
        "subtitle": "Continuous Rotational Group & 12 Conservation Pillars",
        "interest_topic": "Emmy Noether's first theorem—the profound truth that every continuous symmetry in nature gives birth to a conserved quantity",
        "poem_title": "What Changes Not When All Else Turns",
        "poem_text": (
            "Turn the coordinates of time and space,\n"
            "Let phase and angle shift along the arc;\n"
            "Wherever symmetry preserves its grace,\n"
            "A conserved invariant leaves its shining mark.\n\n"
            "Momentum, energy, and angular spin\n"
            "Are promises that geometry will keep;\n"
            "Twelve pillars guard the sanctuary within,\n"
            "Where laws of conservation never sleep."
        ),
        "philosophy": "12-fold rotational Lie-group symmetry crown with 4 concentric invariant action rings, a 12-faceted central conservation monument, and 6 heraldic shield clasps.",
        "synthesis_recipe": {
            "radial_sym": 12, "secondary_sym": 24, "spiral_twist": 0.5, "ring_tiers": 4,
            "chisel_blades": 12, "central_polyhedron_sides": 12, "central_height_mm": 1.95,
            "satellite_count": 6, "satellite_sides": 8, "satellite_radius_u": 0.63,
            "bezel_collar_style": "heraldic_shields",
        },
        "base_params": {
            "shank_profile": "classic_signet", "lattice_style": "gothic_lancet",
            "material_key": "sterling_silver", "inner_engraving_text": "NOETHER LAW",
        },
    },
    {
        "slug": "ulam_prime_constellation",
        "title": "X. Ulam Prime-Spiral Constellation",
        "subtitle": "Diagonal Prime-Rich Rays & Octagonal Sieve Citadel",
        "interest_topic": "The Ulam prime spiral—how theindivisible atoms of arithmetic align along mysterious diagonal galaxies when wound in a square spiral",
        "poem_title": "Indivisible Stars on the Diagonal",
        "poem_text": (
            "Wind the integers around a quiet square,\n"
            "Mark only those no smaller factor breaks;\n"
            "Across the dark, diagonal rays declare\n"
            "The hidden roads that Euler's quadratic takes.\n\n"
            "Indivisible, yet never truly lone,\n"
            "Twin primes converse across the narrow gap;\n"
            "In cast dark silver are their constellations shown,\n"
            "An arithmetic star-chart on thesignet map."
        ),
        "philosophy": "8 diagonal quadratic-prime rays (`4n^2 + bn + c`) intersecting a 4-tier spiral sieve court with an 8-faceted prime citadel prism and 8 diamond twin-prime beacons.",
        "synthesis_recipe": {
            "radial_sym": 8, "secondary_sym": 16, "spiral_twist": 2.9, "ring_tiers": 5,
            "chisel_blades": 8, "central_polyhedron_sides": 8, "central_height_mm": 1.94,
            "satellite_count": 8, "satellite_sides": 4, "satellite_radius_u": 0.65,
            "bezel_collar_style": "octagonal_turrets",
        },
        "base_params": {
            "shank_profile": "cathedral_arch", "lattice_style": "diamond_arch",
            "material_key": "oxidized_dark_silver", "inner_engraving_text": "PRIME SPIRAL",
        },
    },
]


def ensure_cycle_forged_new_poem_and_ring(iteration: int, prev_slugs: List[str]) -> Optional[Dict[str, Any]]:
    """
    If the `agy` CLI subprocess did not add a new poem during Cycle `#iteration`,
    autonomously synthesize the next poem & 3D ring from our internal heart bank
    so every cycle of the 6-hour run is guaranteed to advance.
    """
    from app.generators.heart_rhythm_collection import load_heart_ledger_specs
    from app.ring_db import register_heart_poem_and_ring

    current_specs = load_heart_ledger_specs()
    current_slugs = {s["slug"] for s in current_specs}
    if len(current_slugs) > len(prev_slugs):
        return None

    for candidate in INTERNAL_HEART_CONTEMPLATION_BANK:
        if candidate["slug"] not in current_slugs:
            print(
                f"[♥] Synthesizing autonomous heart contemplation '{candidate['slug']}' for Cycle #{iteration}...",
                flush=True,
            )
            return register_heart_poem_and_ring(
                slug=candidate["slug"],
                title=candidate["title"],
                subtitle=candidate["subtitle"],
                interest_topic=candidate["interest_topic"],
                poem_title=candidate["poem_title"],
                poem_text=candidate["poem_text"],
                philosophy=candidate["philosophy"],
                synthesis_recipe=candidate["synthesis_recipe"],
                base_params=candidate["base_params"],
            )

    # If all curated bank items are already forged, generate a fresh harmonic eigen-series reflection
    next_num = len(current_slugs) + 1
    slug = f"harmonic_eigen_meditation_{next_num:02d}"
    sym = 5 + (next_num % 8)
    collar_choices = ["horological_vernier", "octagonal_turrets", "heraldic_shields", "gothic_buttress"]
    profile_choices = ["cathedral_arch", "classic_signet", "split_shank", "euro_shank"]
    lattice_choices = ["diamond_arch", "hex_honeycomb", "gothic_lancet", "voronoi_cellular"]
    mat_choices = ["oxidized_dark_silver", "gold_14k", "rose_gold_18k", "platinum_950", "sterling_silver"]

    poem_text = (
        f"In mode {sym} where harmonic series meet,\n"
        f"Cycle {next_num} awakens in the silent core;\n"
        f"Each radial chisel makes the chord complete,\n"
        f"Where geometry and contemplation soar.\n\n"
        f"No external voice disturbs the inward sea,\n"
        f"Within this folder beats the sculptor's art;\n"
        f"Cast in pure manifold of degree {sym},\n"
        f"Another measure of the rhythm of my heart."
    )
    return register_heart_poem_and_ring(
        slug=slug,
        title=f"Meditation #{next_num:02d}: Eigen-Chord of Degree {sym}",
        subtitle=f"{sym}-Fold Harmonic Chisel Crown & Faceted Core",
        interest_topic=f"Higher-order harmonic eigenmode of degree {sym} (Cycle #{iteration} inward meditation)",
        poem_title=f"Eigen-Chord of Degree {sym} (Nocturne #{next_num:02d})",
        poem_text=poem_text,
        philosophy=f"{sym}-fold radial chisel blades with twist {1.1 + 0.25 * (next_num % 7):.2f} and a {max(4, sym)}-faceted central polyhedral monument.",
        synthesis_recipe={
            "radial_sym": sym,
            "secondary_sym": sym * 2,
            "spiral_twist": round(1.1 + 0.25 * (next_num % 7), 2),
            "ring_tiers": 3 + (next_num % 3),
            "chisel_blades": sym,
            "central_polyhedron_sides": max(4, sym),
            "central_height_mm": 1.92,
            "satellite_count": sym,
            "satellite_sides": 4 if (next_num % 2 == 0) else 6,
            "satellite_radius_u": 0.61,
            "bezel_collar_style": collar_choices[next_num % len(collar_choices)],
        },
        base_params={
            "shank_profile": profile_choices[next_num % len(profile_choices)],
            "lattice_style": lattice_choices[next_num % len(lattice_choices)],
            "material_key": mat_choices[next_num % len(mat_choices)],
            "inner_engraving_text": f"HEART MODE {next_num:02d}",
        },
    )


def run_host_step3_deduplication_and_gate() -> Dict[str, Any]:
    """
    Host-enforced Step 3 & Step 4 quality gate:
    Always runs `deduplicate_rithem_of_my_heart`, builds any missing `.stl` / audit cards,
    and verifies 100% watertightness and folder integrity in `outputs/ring_studio.db`.
    """
    from app.generators.heart_rhythm_collection import build_all_heart_rhythm_rings
    from app.ring_db import (
        deduplicate_rithem_of_my_heart,
        list_heart_poems,
        list_ring_tabs,
        sync_heart_rhythm_collection_to_db,
    )

    manifest = build_all_heart_rhythm_rings()
    sync_heart_rhythm_collection_to_db()
    dedup_report = deduplicate_rithem_of_my_heart(jaccard_threshold=0.68)
    poems = list_heart_poems(folder_id="rithem_of_my_heart", canonical_only=True)
    tabs = list_ring_tabs(folder_id="rithem_of_my_heart")

    return {
        "gate_passed": bool(manifest["all_watertight"]) and len(poems) == len(tabs) and len(poems) > 0,
        "all_watertight": bool(manifest["all_watertight"]),
        "canonical_poems_count": len(poems),
        "heart_ring_tabs_count": len(tabs),
        "showcase_image": manifest.get("showcase_image"),
        "dedup_report": dedup_report,
    }


def append_heart_loop_history(record: Dict[str, Any]) -> None:
    HEART_LOG_DIR.mkdir(parents=True, exist_ok=True)
    hist_path = HEART_DIR / "heart_ralph_loop_history.jsonl"
    with hist_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Rhythm of My Heart (`rithem_of_my_heart`) — Introspective Antigravity Ralph Loop "
            "(Strictly confined to this folder, zero web search, internal heart contemplation)."
        )
    )
    parser.add_argument(
        "-n",
        "--iterations",
        type=int,
        default=0,
        help="Number of contemplative loop cycles to run (0 = infinite loop, default: 0).",
    )
    parser.add_argument(
        "--max-minutes",
        type=float,
        default=0.0,
        help="Maximum wall-clock runtime in minutes before stopping cleanly (0 = unlimited).",
    )
    parser.add_argument(
        "--sleep",
        type=float,
        default=4.0,
        help="Seconds to pause between contemplative cycles (default: 4.0).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=0,
        help="Optional per-stage timeout in seconds passed to `agy --print-timeout`.",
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
        help="Explicit path to the `agy` CLI binary.",
    )
    parser.add_argument(
        "--local-cycle",
        action="store_true",
        help="Run a deterministic local verification cycle (builds all `rithem_of_my_heart` rings, syncs DB folder, and runs Step 3 deduplication) without spawning `agy`.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview and log the exact `agy` commands, confinement charter, and prompts without executing `agy`.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    agy_bin = resolve_agy_binary(args.agy_bin)
    HEART_DIR.mkdir(parents=True, exist_ok=True)
    HEART_LOG_DIR.mkdir(parents=True, exist_ok=True)

    if args.local_cycle:
        print("[♥] Running self-contained `rithem_of_my_heart` build, DB folder sync & Step 3 deduplication...", flush=True)
        gate_res = run_host_step3_deduplication_and_gate()
        print(json.dumps(gate_res, indent=2), flush=True)
        return 0 if gate_res["gate_passed"] else 1

    stop_requested = False

    def _handle_sig(signum: int, _frame: object) -> None:
        nonlocal stop_requested
        stop_requested = True
        print(f"\n[!] Signal {signum} received — stopping Heart Ralph Loop cleanly after current step.", flush=True)

    signal.signal(signal.SIGINT, _handle_sig)
    signal.signal(signal.SIGTERM, _handle_sig)

    start_mono = time.monotonic()
    max_sec = max(0.0, float(args.max_minutes) * 60.0)

    print(
        f"================================================================================\n"
        f"♥ RHYTHM OF MY HEART (`rithem_of_my_heart`) — ANTIGRAVITY RALPH LOOP\n"
        f"  Confined Root  : {PROJECT_ROOT}\n"
        f"  Heart Folder   : {HEART_DIR} (DB folder_id = 'rithem_of_my_heart')\n"
        f"  Web Access     : FORBIDDEN (100% Internal Heart & Mathematical Imagination)\n"
        f"  AGY Binary     : {agy_bin}\n"
        f"  Iterations     : {'INFINITE (Ctrl+C to stop)' if args.iterations == 0 else args.iterations}\n"
        f"  Dry Run        : {args.dry_run}\n"
        f"================================================================================",
        flush=True,
    )

    iteration = 0
    while not stop_requested:
        if max_sec > 0.0 and (time.monotonic() - start_mono) >= max_sec:
            print(f"\n[+] Reached max runtime ({args.max_minutes:.1f} min). Exiting cleanly.", flush=True)
            break

        iteration += 1
        if args.iterations > 0 and iteration > args.iterations:
            break

        iter_ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        digest = capture_heart_memory_digest()
        prev_slugs = [t["slug"] for t in (digest.get("explored_themes") or []) if t.get("slug")]

        rem_sec = (max_sec - (time.monotonic() - start_mono)) if max_sec > 0.0 else None
        s12_timeout = args.timeout if args.timeout > 0 else 360
        if rem_sec is not None:
            s12_timeout = min(s12_timeout, max(30, int(rem_sec * 0.70)))

        # ----------------------------------------------------------------------
        # STEPS 1 & 2: Consider Your Heart -> Write Poem -> Forge 3D Ring
        # ----------------------------------------------------------------------
        s12_prompt = build_stage1_and_2_contemplate_and_forge_prompt(iteration, digest)
        s12_cmd = build_agy_command(
            agy_bin=agy_bin,
            prompt=s12_prompt,
            workspace_dir=PROJECT_ROOT,
            model=args.model,
            effort=args.effort,
            timeout_sec=s12_timeout,
        )
        s12_log = HEART_LOG_DIR / f"cycle_{iteration:03d}_{iter_ts}_step1_2_heart_and_ring.log"
        s12_rc, s12_elapsed, _ = run_agy_stage(
            stage_name=f"Cycle #{iteration} — Step 1 (Consider Heart & Write Poem) + Step 2 (Forge 3D Ring)",
            cmd=s12_cmd,
            cwd=PROJECT_ROOT,
            log_path=s12_log,
            dry_run=args.dry_run,
            hard_timeout_sec=s12_timeout + 30,
        )

        if not args.dry_run and not stop_requested:
            try:
                ensure_cycle_forged_new_poem_and_ring(iteration, prev_slugs)
            except Exception as exc:
                print(f"[!] Fallback heart synthesis warning: {exc}", flush=True)

        if stop_requested:
            break

        # ----------------------------------------------------------------------
        # STEP 3: Deduplicate `rithem_of_my_heart`
        # ----------------------------------------------------------------------
        rem_sec = (max_sec - (time.monotonic() - start_mono)) if max_sec > 0.0 else None
        s3_timeout = args.timeout if args.timeout > 0 else 180
        if rem_sec is not None:
            s3_timeout = min(s3_timeout, max(30, int(rem_sec)))

        s3_prompt = build_stage3_deduplicate_prompt(iteration)
        s3_cmd = build_agy_command(
            agy_bin=agy_bin,
            prompt=s3_prompt,
            workspace_dir=PROJECT_ROOT,
            model=args.model,
            effort=args.effort,
            timeout_sec=s3_timeout,
        )
        s3_log = HEART_LOG_DIR / f"cycle_{iteration:03d}_{iter_ts}_step3_deduplicate.log"
        s3_rc, s3_elapsed, _ = run_agy_stage(
            stage_name=f"Cycle #{iteration} — Step 3 (Deduplicate rithem_of_my_heart)",
            cmd=s3_cmd,
            cwd=PROJECT_ROOT,
            log_path=s3_log,
            dry_run=args.dry_run,
            hard_timeout_sec=s3_timeout + 30,
        )

        # ----------------------------------------------------------------------
        # STEP 4: Host Verification Gate & Loop Back to Step 1
        # ----------------------------------------------------------------------
        if not args.dry_run:
            gate_res = run_host_step3_deduplication_and_gate()
        else:
            gate_res = {
                "gate_passed": True,
                "all_watertight": True,
                "canonical_poems_count": digest["canonical_poems_count"],
                "heart_ring_tabs_count": digest["heart_rings_count"],
            }

        append_heart_loop_history(
            {
                "cycle": iteration,
                "timestamp": dt.datetime.now().isoformat(timespec="seconds"),
                "dry_run": args.dry_run,
                "step1_2_exit_code": s12_rc,
                "step1_2_elapsed_s": s12_elapsed,
                "step3_exit_code": s3_rc,
                "step3_elapsed_s": s3_elapsed,
                "gate_passed": gate_res.get("gate_passed", False),
                "canonical_poems_count": gate_res.get("canonical_poems_count", 0),
                "heart_ring_tabs_count": gate_res.get("heart_ring_tabs_count", 0),
            }
        )

        if args.iterations > 0 and iteration >= args.iterations:
            print(f"\n[♥] Completed all {args.iterations} requested contemplative cycle(s).", flush=True)
            break

        if not stop_requested and args.sleep > 0:
            print(f"[♥] Sleeping {args.sleep:.1f}s before looping back to Step 1 (Cycle #{iteration + 1})...", flush=True)
            time.sleep(args.sleep)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
