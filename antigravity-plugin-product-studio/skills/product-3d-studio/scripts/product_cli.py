#!/usr/bin/env python3
"""
Antigravity Agent CLI for 3D Product Studio (`product_cli.py`).

Modeled 1:1 on `3d_ring_creator/.agents/skills/ring-3d-creator/scripts/ring_cli.py` so any
Antigravity agent or Ralph worker can inspect, iterate, physics-sweep, checkpoint, and upload
meshes into the live `3D Product Studio` sidecar (`http://127.0.0.1:<port>`).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional


def _base_url(port: Optional[int] = None) -> str:
    p = port or int(os.environ.get("ANTIGRAVITY_SIDECAR_WEB_PORT", os.environ.get("PORT", "8000")))
    return f"http://127.0.0.1:{p}"


def _req(method: str, path: str, payload: Optional[Dict[str, Any]] = None, port: Optional[int] = None) -> Dict[str, Any]:
    url = _base_url(port) + path
    headers = {"Accept": "application/json"}
    token = os.environ.get("ANTIGRAVITY_SIDECAR_UI_TOKEN", "").strip()
    if token:
        headers["X-Sidecar-Token"] = token
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"HTTP {e.code} {method} {url}: {body}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Connection error {method} {url}: {e}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser(description="Antigravity 3D Product Studio Sidecar CLI")
    ap.add_argument("--port", type=int, default=None, help="Sidecar HTTP port (default: ANTIGRAVITY_SIDECAR_WEB_PORT or 8000)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Show active 3D product tab, physics balance, and DFM score")
    sub.add_parser("catalog", help="List all supported P1S product modes, plates, and filaments")

    p_sel = sub.add_parser("select", help="Switch active tab by tab_id")
    p_sel.add_argument("tab_id")

    p_fb = sub.add_parser("feedback", help="Apply natural-language CAD/physics edit to live sidecar")
    p_fb.add_argument("message")

    p_sw = sub.add_parser("physics-sweep", help="Run N-phase Walking T-Rex bipedal gait stability sweep")
    p_sw.add_argument("--steps", type=int, default=8)

    p_ck = sub.add_parser("checkpoint", help="Save a named checkpoint on the active model timeline")
    p_ck.add_argument("--name", default="Agent Checkpoint")

    sub.add_parser("undo", help="Undo last CAD/physics change")
    sub.add_parser("redo", help="Redo CAD/physics change")

    args = ap.parse_args()

    if args.cmd == "status":
        st = _req("GET", "/api/state", port=args.port)
        lb = st.get("last_build") or {}
        phys = lb.get("physics") or {}
        stab = phys.get("stability") or {}
        dfm = lb.get("dfm") or {}
        print(json.dumps({
            "active_tab_id": st.get("active_tab_id"),
            "design_title": lb.get("design_title"),
            "generator_mode": lb.get("generator_mode"),
            "watertight": (lb.get("mesh_stats") or {}).get("is_watertight"),
            "bbox_mm": (lb.get("mesh_stats") or {}).get("bounding_box_mm"),
            "dfm_score_pct": dfm.get("dfm_score_pct"),
            "is_stable": stab.get("is_stable"),
            "tipping_margin_mm": stab.get("tipping_margin_mm"),
            "min_tipping_angle_deg": stab.get("min_tipping_angle_deg"),
            "total_mass_g": (phys.get("mass") or {}).get("total_g"),
            "total_tabs": len(st.get("ring_tabs") or []),
        }, indent=2))
    elif args.cmd == "catalog":
        print(json.dumps(_req("GET", "/api/product_catalog", port=args.port), indent=2))
    elif args.cmd == "select":
        res = _req("POST", "/api/tabs/select", {"tab_id": args.tab_id}, port=args.port)
        lb = res.get("build") or {}
        print(f"Switched to {res.get('active_tab_id')} — {lb.get('design_title')}")
    elif args.cmd == "feedback":
        res = _req("POST", "/api/chat", {"message": args.message}, port=args.port)
        print(res.get("reply") or "")
        print("Changes:", json.dumps(res.get("changes") or []))
    elif args.cmd == "physics-sweep":
        res = _req("POST", "/api/physics_sweep", {"steps": args.steps}, port=args.port)
        print(f"Gait Sweep: {res['stable_count']}/{res['steps']} STABLE | min={res['min_margin_mm']:+.2f} mm | max={res['max_margin_mm']:+.2f} mm")
    elif args.cmd == "checkpoint":
        res = _req("POST", "/api/checkpoint", {"name": args.name}, port=args.port)
        print(f"Checkpoint '{args.name}' saved | rev: {res.get('revision')}")
    elif args.cmd == "undo":
        res = _req("POST", "/api/undo", {}, port=args.port)
        print("Undo ok | rev:", res.get("revision"))
    elif args.cmd == "redo":
        res = _req("POST", "/api/redo", {}, port=args.port)
        print("Redo ok | rev:", res.get("revision"))


if __name__ == "__main__":
    main()
