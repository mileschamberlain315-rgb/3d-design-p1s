#!/usr/bin/env python3
"""Minimal MCP Apps POC Server (`ui://product-studio/viewer.html`).

Implements the open MCP Apps extension (`io.modelcontextprotocol/ui`) plus
Antigravity surface metadata (`com.google.antigravity/ui`) over stdio JSON-RPC 2.0
with zero external MCP SDK dependency.

Run standalone:
  python3 product_studio/mcp_app_poc/server.py
"""

from __future__ import annotations

import json
import pathlib
import sys
from typing import Any, Dict, List

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
RESOURCE_URI = "ui://product-studio/viewer.html"
MIME_TYPE = "text/html;profile=mcp-app"
MAX_HTML_BYTES = 10 * 1024 * 1024


def _load_catalog() -> List[Dict[str, Any]]:
    """Return concise real studio catalog entries (all honestly marked UNTESTED)."""
    return [
        {"id": "001", "name": "Spektrum DX8 Cradle Stand v1.3.1", "score": 82.0, "plates": 3, "mass_g": 142.7, "status": "UNTESTED"},
        {"id": "002", "name": "1/10 RC Crawler Garage Kit v1.2", "score": 82.5, "plates": 5, "mass_g": 168.0, "status": "UNTESTED"},
        {"id": "003", "name": "Tech Deck Obstacle Pack v1.2", "score": 83.0, "plates": 4, "mass_g": 223.8, "status": "UNTESTED"},
        {"id": "004", "name": "Master Sandworm Sculpted Ring", "score": 72.5, "plates": 1, "mass_g": 4.0, "status": "UNTESTED"},
        {"id": "005", "name": "Static Heli Bench Cradle", "score": 76.0, "plates": 3, "mass_g": 280.9, "status": "UNTESTED"},
        {"id": "006", "name": "Bench-Ready Skeletal T-Rex v7.2.1 (15 Plates)", "score": 94.0, "plates": 15, "mass_g": 757.7, "status": "UNTESTED"},
        {"id": "007", "name": "1/10 RC Articulated Engine Hoist v1.2", "score": 88.5, "plates": 3, "mass_g": 122.2, "status": "UNTESTED"},
    ]


def build_viewer_html() -> str:
    """Single-file self-contained HTML5 MCP App view (zero external CDN deps)."""
    catalog_json = json.dumps(_load_catalog())
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>3D Product Studio — MCP App Viewer (POC)</title>
<style>
  :root {{
    color-scheme: dark;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: #0f1115;
    color: #eef1f5;
  }}
  body {{ margin: 0; padding: 14px; background: #0f1115; }}
  header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }}
  h1 {{ font-size: 16px; margin: 0; }}
  .badge {{ font-size: 11px; padding: 2px 8px; border-radius: 999px; background: #2c2012; color: #ff9a3c; border: 1px solid #6b4319; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 10px; }}
  .card {{ background: #181c24; border: 1px solid #2a3140; border-radius: 8px; padding: 10px; cursor: pointer; }}
  .card:hover {{ border-color: #ff7a18; }}
  .title {{ font-size: 13px; font-weight: 600; margin-bottom: 4px; }}
  .meta {{ font-size: 11px; color: #a7b0c0; }}
  .score {{ color: #6fe39c; font-weight: 600; }}
  .detail {{ margin-top: 12px; background: #141821; border: 1px solid #2a3140; border-radius: 8px; padding: 10px; font-size: 12px; color: #c7d0df; }}
  .note {{ margin-top: 8px; font-size: 11px; color: #8c96a8; }}
</style>
</head>
<body>
  <header>
    <h1>3D Product Studio &mdash; Bambu Lab P1S</h1>
    <span class="badge">MCP App POC &bull; UNTESTED</span>
  </header>
  <div id="grid" class="grid"></div>
  <div id="detail" class="detail">Select a design card to inspect its P1S plate count, estimated mass, Critic score, and honest print status.</div>
  <p class="note">Dual-surface UI resource (<code>{RESOURCE_URI}</code>). Works in Remote Agents &amp; Desktop without localhost port forwarding.</p>
<script>
(function () {{
  const catalog = {catalog_json};
  const grid = document.getElementById("grid");
  const detail = document.getElementById("detail");
  function renderCard(item) {{
    const el = document.createElement("div");
    el.className = "card";
    el.innerHTML =
      '<div class="title">#' + item.id + ' &mdash; ' + item.name + '</div>' +
      '<div class="meta"><span class="score">' + item.score.toFixed(1) + '/100</span> &bull; ' +
      item.plates + ' plate(s) &bull; ~' + item.mass_g.toFixed(1) + ' g &bull; ' + item.status + '</div>';
    el.addEventListener("click", () => {{
      detail.textContent = "Selected #" + item.id + " " + item.name +
        " | Critic: " + item.score.toFixed(1) + "/100 | Plates: " + item.plates +
        " | Est. mass: ~" + item.mass_g.toFixed(1) + " g | Print Status: " + item.status +
        " (no physical print log yet in idea-to-print/07_track/TRACKER.md).";
      if (window.parent && window.parent !== window) {{
        window.parent.postMessage({{
          jsonrpc: "2.0",
          method: "ui/update-model-context",
          params: {{ selectedDesignId: item.id, status: item.status }}
        }}, "*");
      }}
    }});
    return el;
  }}
  catalog.forEach((item) => grid.appendChild(renderCard(item)));
}})();
</script>
</body>
</html>
"""


def handle_request(req: Dict[str, Any]) -> Dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        result = {
            "protocolVersion": "2026-07-28",
            "serverInfo": {"name": "product-studio-mcp-app-poc", "version": "0.1.0"},
            "capabilities": {
                "resources": {"listChanged": False},
                "tools": {"listChanged": False},
                "extensions": {
                    "io.modelcontextprotocol/ui": {"mimeTypes": [MIME_TYPE]},
                    "com.google.antigravity/ui": {
                        "entrypoints": ["aux_pane", "global"],
                        "tabKeys": ["resourceUri"],
                    },
                },
            },
        }
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    if method == "resources/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "resources": [
                    {
                        "uri": RESOURCE_URI,
                        "name": "3D Product Studio Viewer",
                        "description": "Self-contained Bambu Lab P1S design catalog & DFM viewer POC.",
                        "mimeType": MIME_TYPE,
                        "_meta": {"ui": {"prefersBorder": True}},
                    }
                ]
            },
        }

    if method == "resources/read":
        uri = params.get("uri")
        if uri != RESOURCE_URI:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32002, "message": f"Unknown resource URI: {uri}"},
            }
        html = build_viewer_html()
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "contents": [
                    {
                        "uri": RESOURCE_URI,
                        "mimeType": MIME_TYPE,
                        "text": html,
                        "_meta": {
                            "ui": {
                                "prefersBorder": True,
                                "csp": {"connectDomains": [], "resourceDomains": []},
                            }
                        },
                    }
                ]
            },
        }

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": [
                    {
                        "name": "open_product_studio",
                        "description": "Open the interactive 3D Product Studio MCP App viewer (Remote Web & Desktop compatible).",
                        "inputSchema": {"type": "object", "properties": {}},
                        "_meta": {
                            "ui": {"resourceUri": RESOURCE_URI},
                            "com.google.antigravity/ui": {
                                "entrypoints": [
                                    {"type": "aux_pane", "title": "3D Product Studio", "tabKey": "resourceUri"},
                                    {"type": "global", "title": "3D Product Studio"},
                                ]
                            },
                        },
                    },
                    {
                        "name": "get_studio_catalog",
                        "description": "App-only helper returning real studio design catalog metrics.",
                        "inputSchema": {"type": "object", "properties": {}},
                        "_meta": {"ui": {"visibility": ["app"]}},
                    },
                ]
            },
        }

    if method == "tools/call":
        name = params.get("name")
        catalog = _load_catalog()
        if name == "open_product_studio":
            lines = [f"3D Product Studio Catalog ({len(catalog)} designs, all UNTESTED):"]
            for item in catalog:
                lines.append(
                    f"- #{item['id']} {item['name']}: {item['score']:.1f}/100, {item['plates']} plates, ~{item['mass_g']:.1f} g [{item['status']}]"
                )
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": "\n".join(lines)}],
                    "structuredContent": {"designs": catalog, "resourceUri": RESOURCE_URI},
                },
            }
        if name == "get_studio_catalog":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Loaded {len(catalog)} designs."}],
                    "structuredContent": {"designs": catalog},
                },
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Unknown tool: {name}"},
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Unsupported method: {method}"},
    }


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
