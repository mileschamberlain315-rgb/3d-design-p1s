# Sidecar + MCP App Dual-Surface Blueprint

**Author:** `ralph_mcp_apps_architect`  
**Date:** 2026-12-29  
**Scope:** Architecture & migration blueprint for `3d-design-p1s/product_studio` across Antigravity Desktop App, Antigravity Web / Remote Agents, and CLI surfaces.  
**Sources:** Live official Google Antigravity docs (`https://antigravity.google/docs/mcp-apps/`, `https://antigravity.google/docs/sidecars/`, `https://antigravity.google/blog/mcp-apps-in-antigravity/`) and the open MCP Apps extension (`SEP-1865`, `io.modelcontextprotocol/ui`).

---

## 1. Official MCP Apps Specification Summary (Verified)

Antigravity implements the open **MCP Apps extension** (`io.modelcontextprotocol/ui`, originally `SEP-1865`, folded into the `2026-07-28` MCP spec) plus Antigravity-specific surface extensions (`com.google.antigravity/ui`).

| Contract Element | Exact Specification |
| --- | --- |
| **Extension IDs** | Standard: `io.modelcontextprotocol/ui` (advertised with `mimeTypes: ["text/html;profile=mcp-app"]`).<br>Antigravity: `com.google.antigravity/ui` (advertised with `{"entrypoints": ["aux_pane", "global", "file"], "tabKeys": ["resourceUri"]}`). |
| **Resource URI Scheme** | `ui://<namespace>/<view>.html` (e.g., `ui://product-studio/viewer.html`).<br>File viewer tools receive an opaque per-view URI: `antigravity-file://<uuid>/<filename>` (max 10 MiB). |
| **MIME Type** | **`text/html;profile=mcp-app`** (must be a valid single-file HTML5 document, served as `text` or base64 `blob`). |
| **Tool `_meta` Keys** | `_meta.ui.resourceUri` (nested object; replaces deprecated flat `_meta["ui/resourceUri"]`).<br>`_meta.ui.visibility` (e.g., `["app"]` to hide helper tools from the model in UI hosts).<br>`_meta["com.google.antigravity/ui"].entrypoints`: array of `{ type: "aux_pane" \| "global" \| "file", title?, tabKey?: "resourceUri", extensions?: string[] }`. |
| **Resource `_meta.ui` Keys** | `csp`: `{ connectDomains, resourceDomains, frameDomains, baseUriDomains }` (bare origins only).<br>`permissions`: optional device features (`camera`, `microphone`, `geolocation`, `clipboardWrite`).<br>`domain`: optional dedicated origin URI.<br>`prefersBorder`: boolean hint for container border. |
| **CSP & Sandbox Rules** | **Default-deny isolated iframe** with **no persistent browser storage** (`localStorage`/cookies/parent DOM blocked). Without `csp`, host enforces `connect-src 'none'`. Web hosts use a **double iframe** (cross-origin outer sandbox proxy + inner HTML). Antigravity requires **bare origins only** in `_meta.ui.csp` and explicitly recommends **preferring `tools/call` over `connectDomains`**. |
| **Host Bridge (`@modelcontextprotocol/ext-apps`)** | JSON-RPC over `postMessage`: `tools/call`, `resources/read`, `ui/message`, `ui/update-model-context`, `ui/notifications/initialized`.<br>Antigravity extras: `com.google.antigravity/toggle-aux-pane`, `com.google.antigravity/resources/write` (local only, 10 MiB cap), and `_meta: { "com.google.antigravity/message": { "target": "new" } }` in `ui/message`. |
| **Antigravity Host Limits** | • HTML & `antigravity-file://` R/W: **10 MiB**<br>• Persisted `CallToolResult`: **1 MiB** (stream large STL/3MF meshes via app-only `tools/call`)<br>• Concurrent `tools/call`: **4 per view** (aborts on close)<br>• Hidden background frames: **5 (LRU)**<br>• Inline card height: **150 px fallback** (100 ms), **800 px max**<br>• Teardown: **no `ui/resource-teardown` event** — persist edits eagerly<br>• Graceful degradation: always return plain-text `content` alongside `structuredContent` for CLI/IDE clients. |
| **Packaging & Validation** | `mcp_config.json` at plugin root (`${PLUGIN_ROOT}` / `${PLUGIN_DATA}` for local stdio, or `serverUrl` for remote Streamable HTTP HTTPS). Validate with `agy plugin validate <path> --strict`. |

---

## 2. Dual-Surface Comparison: Which Path Works Where?

| Dimension | 1. Native Desktop Sidecar (`SIDECAR_UI_ENTRYPOINT_AUX_PANE`) | 2. Interactive HTML Artifact (`<agent-embed>` / standalone `.html`) | 3. Hosted MCP App (`ui://` via Remote HTTPS MCP Server) |
| --- | --- | --- | --- |
| **Antigravity Desktop App** | **YES** (local `~/.gemini/config/sidecars/` or global plugin only; `.agents/plugins/` never runs) | **YES** (renders inline or in artifact pane) | **YES** (inline chat, `aux_pane` side panel, `global` full-page, `file` viewer) |
| **Antigravity Web / Remote Agents** | **NO** — host does not launch `SidecarManager` in remote VMs (`sidecar_data/` absent) or `--hub` mode | **YES (works today)** — zero daemon, zero port forwarding, zero MCP setup | **Official target path** — renders when client advertises `io.modelcontextprotocol/ui`; plain-text fallback otherwise |
| **Antigravity CLI / IDE** | **NO** | Artifact file only (no iframe) | Plain-text fallback (`content` array) |
| **Live Backend / Tool Calls** | Full local FastAPI + Python/CAD/physics (`127.0.0.1:$PORT`, `X-Sidecar-Token`, `agentapi`) | **Static / client-side only** (pre-baked JSON/meshes, no live server mutation) | **Live bidirectional** via `tools/call` against remote Streamable HTTP (`serverUrl`) MCP server |
| **File Persistence & Storage** | Direct local filesystem access | Read-only snapshot unless user downloads | `resources/read` / `com.google.antigravity/resources/write` (local) or server-side DB/object store |
| **Security / CSP Model** | Localhost token middleware (`X-Sidecar-Token`) | Sandboxed artifact frame | Double-iframe sandbox + default-deny `_meta.ui.csp` (`connect-src 'none'` by default) |
| **Best Role in `product_studio`** | Local maker workstation running live Bambu Lab P1S slicing, CadQuery builds, and `agentapi` | Instant shareable physics/DFM/3D-mesh previews inside any chat today | Cross-surface plugin (`serverUrl`) exposing live CAD inspection, DFM audit, and `.stl`/`.3mf` viewer |

---

## 3. Honest Recommendation & Phased Architecture

1. **Keep the Native Desktop Sidecar clean for local users** (`sidecars/product_studio/` and `antigravity-plugin-product-studio/`):
   - Use `run_sidecar.py` (relative upward search + `PRODUCT_STUDIO_ROOT` env/arg override).
   - Never use non-standard `"cwd"` or `"restart_policy": "on_failure"` (must be `"on-failure"`).
   - Do not expect sidecars to launch inside Remote Agents or `.agents/plugins/`.

2. **Use Interactive HTML Artifacts (`<agent-embed>` / standalone `.html`) today in Remote Web**:
   - Export self-contained physics sweeps, CoM/support-polygon charts, and Three.js mesh viewers with pre-embedded JSON payloads so Remote Agent users get immediate interactive visuals without a running server.

3. **Build the Hosted MCP App (`ui://`) as the unified future surface**:
   - Package an MCP server using **Streamable HTTP (`serverUrl` over HTTPS)** in `mcp_config.json`.
   - Serve a single-file `ui://product-studio/viewer.html` resource (`mimeType: "text/html;profile=mcp-app"`, `< 10 MiB`, no external CDN dependency unless declared in bare-origin `_meta.ui.csp.resourceDomains`).
   - Expose:
     - **Model-callable viewer tool** with `_meta.ui.resourceUri` + `_meta["com.google.antigravity/ui"].entrypoints: [{ "type": "aux_pane", "title": "3D Product Studio", "tabKey": "resourceUri" }, { "type": "global", "title": "3D Product Studio" }]`.
     - **Separate file viewer tool** with `{ "type": "file", "title": "P1S Mesh Viewer", "extensions": [".stl", ".3mf", ".obj"] }` (stays hidden from the model).
     - **App-only helper tool** (`_meta.ui.visibility: ["app"]`) to chunk/fetch mesh geometry > 1 MiB past the persisted `CallToolResult` limit.
     - Always return concise plain-text summaries in `content` alongside `structuredContent` so CLI and non-UI clients work cleanly.

---

## 4. Known Manifest Debt Found by `test_sidecar_manifests.py`

Running `pytest -v product_studio/tests/test_sidecar_manifests.py` validates every `sidecar.json`, `plugin.json`, and `run_sidecar.py` in `/home/antigravity/3d-design-p1s`. At the time of writing:

- `product_studio/sidecar.json`, `sidecars/product_studio/sidecar.json`, `antigravity-plugin-product-studio/sidecars/product_studio/sidecar.json`, `ring_studio/sidecar.json`, `ring_studio/sidecars/ring_studio/sidecar.json`, both `plugin.json` files, and both `run_sidecar.py` scripts **PASS** all checks.
- **1 vendored reference file FAILS** — `ring_studio/.agents/plugins/ring-3d-creator/sidecars/ring_studio/sidecar.json`:
  - `restart_policy` is `"on_failure"` (invalid; must be `"on-failure"`).
  - `command` and `args` hardcode `/Users/YI/...` macOS paths.
  - Note: it also lives inside `.agents/plugins/`, which Antigravity docs confirm never executes bundled sidecars.
