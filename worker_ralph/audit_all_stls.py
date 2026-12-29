#!/usr/bin/env python3
"""Master studio STL audit across ALL designs (#001, #002, #003, #005, #006 v1.1, #006 v2.1)."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FOLDERS = [
    ("001 DX8 Stand",          "outputs/001_dx8_stand/metrics.json"),
    ("002 RC Crawler Garage",  "outputs/002_rc_crawler_garage/metrics.json"),
    ("002 Crawler v1.2 Addon", "outputs/002_rc_crawler_garage/metrics_v12.json"),
    ("003 Tech Deck Obstacles","outputs/003_techdeck_obstacles/metrics.json"),
    ("005 Static Heli Cradle", "outputs/005_static_heli_rack/metrics.json"),
    ("006 T-Rex v1.1 Bust",    "outputs/trex_plates/metrics.json"),
    ("006 T-Rex v2.1 Bipedal", "outputs/trex_v2_full_plates/metrics.json"),
    ("006 T-Rex v3.2 Organic", "outputs/trex_v3_2_organic/audit_metrics.json"),
    ("006 T-Rex v4.1 Walker",  "outputs/trex_v4_walker/metrics.json"),
]

total_stls = total_wt = total_safe = 0
total_g = 0.0
print("=" * 72)
print("  MASTER BAMBU LAB P1S STL AUDIT (ALL REPO PLATES)")
print("=" * 72)
for label, rel in FOLDERS:
    p = REPO / rel
    if not p.exists():
        print(f"  MISSING: {rel}")
        continue
    rows = json.loads(p.read_text())
    n = len(rows)
    wt = sum(1 for r in rows if r.get("watertight"))
    safe = sum(1 for r in rows if r.get("safe_240_margin", all(d <= 240.0 for d in r.get("bbox_mm", [999]))))
    g = round(sum(r.get("est_grams", r.get("est_grams_slicer_55pct_note", 0.0)) for r in rows), 1)
    total_stls += n; total_wt += wt; total_safe += safe; total_g += g
    print(f"  {label:<24} | {wt}/{n} watertight | {safe}/{n} <=240mm | ~{g:6.1f} g")
print("-" * 72)
print(f"  TOTAL                    | {total_wt}/{total_stls} watertight | {total_safe}/{total_stls} <=240mm | ~{total_g:6.1f} g")
print("=" * 72)
