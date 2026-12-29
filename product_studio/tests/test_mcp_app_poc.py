"""Tests for the minimal `ui://` MCP Apps POC server."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SERVER_PATH = Path(__file__).resolve().parents[1] / "mcp_app_poc" / "server.py"


def _load_server():
    spec = importlib.util.spec_from_file_location("mcp_app_poc_server", SERVER_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_mcp_app_initialize_advertises_ui_extensions():
    mod = _load_server()
    resp = mod.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    ext = resp["result"]["capabilities"]["extensions"]
    assert ext["io.modelcontextprotocol/ui"]["mimeTypes"] == ["text/html;profile=mcp-app"]
    assert "aux_pane" in ext["com.google.antigravity/ui"]["entrypoints"]
    assert "global" in ext["com.google.antigravity/ui"]["entrypoints"]


def test_mcp_app_resource_read_self_contained_html():
    mod = _load_server()
    resp = mod.handle_request(
        {"jsonrpc": "2.0", "id": 2, "method": "resources/read", "params": {"uri": mod.RESOURCE_URI}}
    )
    item = resp["result"]["contents"][0]
    assert item["mimeType"] == "text/html;profile=mcp-app"
    html = item["text"]
    assert len(html.encode("utf-8")) < mod.MAX_HTML_BYTES
    assert "https://" not in html and "http://" not in html
    assert "UNTESTED" in html
    assert item["_meta"]["ui"]["csp"]["connectDomains"] == []


def test_mcp_app_tools_and_graceful_text_fallback():
    mod = _load_server()
    tlist = mod.handle_request({"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}})
    tools = {t["name"]: t for t in tlist["result"]["tools"]}
    assert tools["open_product_studio"]["_meta"]["ui"]["resourceUri"] == mod.RESOURCE_URI
    assert tools["get_studio_catalog"]["_meta"]["ui"]["visibility"] == ["app"]

    call = mod.handle_request(
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "open_product_studio", "arguments": {}}}
    )
    res = call["result"]
    assert res["content"][0]["type"] == "text"
    assert "UNTESTED" in res["content"][0]["text"]
    assert len(res["structuredContent"]["designs"]) == 7
