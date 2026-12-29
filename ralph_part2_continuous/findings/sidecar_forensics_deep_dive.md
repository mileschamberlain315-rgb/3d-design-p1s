# Sidecar Forensics Deep Dive: `3d_ring_creator` vs `product_studio` vs Official Google Antigravity Docs

**Investigator:** `ralph_sidecar_forensics`  
**Date:** 2026-12-29  
**Scope:** Local repositories (`/home/antigravity/breadforthehumans/3d_ring_creator`, `/home/antigravity/3d-design-p1s`), `~/.gemini/config/sidecars/product_studio/`, and public Google Antigravity documentation (`antigravity.google/docs/*`, `antigravity.google/blog/*`, community repos).  
**Constraint check:** Zero probing of undocumented host sockets, tokens, or access controls.

---

## Executive Summary (Exact Root Causes)

There is **no broken code** in `product_studio/`'s runtime bridge (`preload.js`, `X-Sidecar-Token` middleware, `/_sidecar/*`, `_run_agentapi`, or `ANTIGRAVITY_SIDECAR_WEB_PORT`). Those sections are **100% byte-for-byte identical** to `breadforthehumans/3d_ring_creator`.

The reason `3d_ring_creator` worked for the user while `product_studio` did **not** appear as a live `sidecar://` panel comes down to **three concrete root causes**:

1. **Runtime Surface Mismatch (PRIMARY ROOT CAUSE — platform limitation, not a code bug):**
   - `SIDECAR_UI_ENTRYPOINT_AUX_PANE` (`has_web_ui: true` + `ui_config` + `sidecar://`) is a **Desktop Antigravity App only** capability (introduced in Antigravity `2.22.0`, Oct 2026).
   - Official Google Antigravity CLI Hub docs (`https://antigravity.google/docs/cli/hub/`) explicitly state:
     > *"Sidecars: All sidecars—both custom plugin UI sidecar panels and background/scheduled automation sidecars—require the desktop Antigravity App and are not started in `--hub` mode."*
   - Official Remote Agents / Plugins docs (`https://antigravity.google/docs/plugins/`) explicitly state that local-only components (local stdio servers, background sidecars) do **not** run in remote/cloud sessions.
   - Confirmed on this VM: `/home/antigravity/.gemini/antigravity/sidecar_data` **does not exist**, even though `~/.gemini/config/config.json` has `"sidecars": { "product_studio": { "enabled": true } }` and `~/.gemini/config/sidecars/product_studio/sidecar.json` is installed. No `SidecarManager` launched it in this Remote Agent environment.
   - Note: `3d_ring_creator` itself was authored on a local macOS Desktop Antigravity App (`/Users/YI/Desktop/projects/3d_ring_creator` with `/Users/YI/.conda/envs/moltworld/bin/python` per git commit `b4faaa3`), where `SidecarManager` runs natively.

2. **Schema & Portability Bugs in `sidecar.json` Manifests:**
   - `product_studio/sidecar.json` has **two schema bugs**: non-standard `"cwd"` field (not in official docs) + `"-m", "app.main"` (fails if host runs from the sidecar folder, which the official docs specify is always the command's CWD), and `"restart_policy": "on_failure"` (underscore) instead of documented `"on-failure"` (hyphen).
   - `3d_ring_creator/sidecar.json`, `3d_ring_creator/sidecars/ring_studio/sidecar.json`, `3d_ring_creator/.agents/plugins/ring-3d-creator/sidecars/ring_studio/sidecar.json`, and `3d-design-p1s/ring_studio/sidecar.json` + `ring_studio/sidecars/ring_studio/sidecar.json` also all use `"restart_policy": "on_failure"` (underscore) instead of `"on-failure"` (hyphen).
   - `antigravity-plugin-product-studio/sidecars/product_studio/sidecar.json` has **no** `"env"` and **no** `"arguments"` (`PRODUCT_STUDIO_ROOT`), so if installed standalone into `~/.gemini/config/plugins/product-3d-studio/`, `run_sidecar.py`'s upward directory search will raise `FileNotFoundError`.
   - `3d_ring_creator/.agents/plugins/ring-3d-creator/sidecars/ring_studio/sidecar.json` is in a **workspace plugin** (`.agents/plugins/`). Official docs explicitly state: *"Antigravity runs bundled sidecars only for plugins in `~/.gemini/config/plugins/<plugin-folder>/`. Sidecars in workspace plugins (`.agents/plugins/`) never run."*

3. **Undocumented / Legacy vs. Current Official Sidecar Spec Drift:**
   - Public `https://antigravity.google/docs/sidecars/` documents the **background / automation** schema: `command`, `builtin` (`"schedule"`), `args`, `restart_policy` (`"always"` | `"on-failure"` | `"never"`), `description`, `env`, `display_name`, `agent_permissions`, `arguments`.
   - Fields `auto_start`, `max_restarts`, `has_web_ui`, and `ui_config` (with `SIDECAR_UI_ENTRYPOINT_AUX_PANE`) **do not appear** in the current public `antigravity.google/docs/sidecars/` page—they belong to the Desktop Antigravity `2.22.0` UI-extension sidecar contract (confirmed across `danicat.dev`, `arthurcavallari/antigravity-sidecar-kit`, `agy-paint-studio`, `KonstantinVladimirtsev69/Antigravity-Git-Widget`, and `3d_ring_creator`).
   - Meanwhile, Antigravity's **new documented interactive UI path** (announced Nov 24, 2026) is **MCP Apps** (`io.modelcontextprotocol/ui` / SEP-1865 + `com.google.antigravity/ui` with `ui://` HTML resources).

---

## 1. Forensic Verification: `3d_ring_creator` vs `product_studio` Runtime Code

### 1.1 `static/js/preload.js` — Byte-for-Byte Identical
- `/home/antigravity/breadforthehumans/3d_ring_creator/static/js/preload.js` (183 lines, 5,571 bytes)
  - SHA-256: `490b37c808653d0291e2857d5bd85ea57f934aaafa70515c1a9fd95c691c4193`
- `/home/antigravity/3d-design-p1s/product_studio/static/js/preload.js` (183 lines, 5,571 bytes)
  - SHA-256: `490b37c808653d0291e2857d5bd85ea57f934aaafa70515c1a9fd95c691c4193`
- `diff -u` returned **0 lines** (exact copy).
- What `preload.js` does:
  - Reads `token` and `conversationId` from `window.location.search` (lines 11–16).
  - Listens for host `postMessage` events: `theme-change` (CSS variables, lines 45–49) and `workspace-change` (`workspaceUris`, lines 50–67).
  - Exposes `window.sidecar.fetch` which attaches `X-Sidecar-Token` header (lines 70–79).
  - Exposes `window.sidecar.agent.{sendMessage, startConversation, getConversationMetadata}` calling `/_sidecar/*` (lines 135–166).
  - Exposes `window.sidecar.ui.{toggleAuxPane, toggleConversation}` posting messages to `window.parent` (lines 167–180).

### 1.2 `app/main.py` Sidecar Middleware & AgentAPI Bridge — Identical
- `3d_ring_creator/app/main.py` lines **510–595** vs `product_studio/app/main.py` lines **600–685**: `diff -u` returned **0 lines**.
- Both implement:
  - `sidecar_token_auth_middleware`: checks `ANTIGRAVITY_SIDECAR_UI_TOKEN` on non-GET/HEAD/OPTIONS requests (excluding `/preload.js`) against `x-sidecar-token` header or `?token=` query param.
  - `_run_agentapi(args, project_id)`: executes `[ANTIGRAVITY_AGENTAPI_EXE, "agentapi", *args]` (or `["agentapi", *args]`) with optional `ANTIGRAVITY_PROJECT_ID`.
  - `GET /preload.js`: serves local `static/js/preload.js` with fallback to `~/.gemini/{antigravity,antigravity-ide,config}/node_modules/sidecar_sdk/preload.js`.
  - `POST /_sidecar/get-conversation-metadata`, `POST /_sidecar/send-message`, `POST /_sidecar/new-conversation`.
- Both `index.html` files load `<script src="/preload.js"></script>` at line 7 and inline `preload.js` + `styles.css` + `studio.bundle.js` on `GET /` (`3d_ring_creator/app/main.py` lines 653–687; `product_studio/app/main.py` lines 743–777).
- Both `studio.js` files are identical in lines 1–80 (`sidecarFetch` using `window.sidecar.fetch` / `X-Sidecar-Token`).
- Both `__main__` blocks read `ANTIGRAVITY_SIDECAR_WEB_PORT` (fallback `PORT`, then `8000`) and bind `127.0.0.1` (`3d_ring_creator/app/main.py` lines 1721–1727; `product_studio/app/main.py` lines 2000–2006).
- Both `app/main.py` files add `BASE_DIR` to `sys.path` at startup (`3d_ring_creator/app/main.py` lines 25–27; `product_studio/app/main.py` lines 26–28), so direct execution `python3 app/main.py` works without `-m app.main`.

### 1.3 `3d_ring_creator` Git History (Sidecar Commits)
- Commit `b4faaa39` (*"Complete 100-step CAD/DFM plan..."*, Author `young investigator <YI@Bens-MacBook-Air.local>`, Date `Sun Nov 8 23:49:11 2026 -0800`) added **three identical** `sidecar.json` files:
  - `sidecar.json`
  - `sidecars/ring_studio/sidecar.json`
  - `.agents/plugins/ring-3d-creator/sidecars/ring_studio/sidecar.json`
- All three hardcode macOS Desktop paths:
  - `"command": "/Users/YI/.conda/envs/moltworld/bin/python"`
  - `"args": ["/Users/YI/Desktop/projects/3d_ring_creator/app/main.py"]`
- `3d_ring_creator/README.md` (lines 9–10, 28) explicitly documents running on Desktop Antigravity IDE with `~/.gemini/config/sidecars/ring_studio/sidecar.json` and `sidecar://ring_studio/`.

---

## 2. Complete `sidecar.json` Schema Matrix

Official schema from `https://antigravity.google/docs/sidecars/`:
- **Documented fields:** `command`, `builtin` (`"schedule"`), `args`, `restart_policy` (`"always"` | `"on-failure"` | `"never"`, default `"always"`), `description`, `env`, `display_name`, `agent_permissions` (`workspace_uris`, `access_grants`), `arguments` (`key`, `description`, `string_arg`, `workspace_arg`).
- **Working directory:** *"The sidecar's folder also acts as the current working directory for the sidecar's command."* (`cwd` is **NOT** a documented field.)
- **Discovery locations:** `~/.gemini/config/sidecars/<id>/sidecar.json` and `~/.gemini/config/plugins/<plugin>/sidecars/<id>/sidecar.json` (`.agents/plugins/` sidecars **never** run).
- **Undocumented / Desktop UI-extension fields (v2.22.0+):** `auto_start`, `max_restarts`, `has_web_ui`, `ui_config` (`display_name`, `views[{path, entrypoint, title}]`).

| File | `command` | `args` | `cwd` (non-std!) | `env` | `restart_policy` | `display_name` / `description` | Legacy UI fields (`auto_start`, `max_restarts`, `has_web_ui`, `ui_config`) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `breadforthehumans/3d_ring_creator/sidecar.json` | `/Users/YI/.conda/envs/moltworld/bin/python` | `["/Users/YI/.../app/main.py"]` | No | No | **`"on_failure"`** (BUG) | Missing | Yes | Hardcoded macOS paths; invalid `restart_policy` |
| `breadforthehumans/3d_ring_creator/sidecars/ring_studio/sidecar.json` | `/Users/YI/.conda/envs/moltworld/bin/python` | `["/Users/YI/.../app/main.py"]` | No | No | **`"on_failure"`** (BUG) | Missing | Yes | Same |
| `breadforthehumans/3d_ring_creator/.agents/plugins/ring-3d-creator/sidecars/ring_studio/sidecar.json` | `/Users/YI/.conda/envs/moltworld/bin/python` | `["/Users/YI/.../app/main.py"]` | No | No | **`"on_failure"`** (BUG) | Missing | Yes | Same **+ `.agents/plugins/` never runs** |
| `3d-design-p1s/ring_studio/sidecar.json` | `"python3"` | `["app/main.py"]` | No | No | **`"on_failure"`** (BUG) | Missing | Yes | Invalid `restart_policy`; relative `app/main.py` |
| `3d-design-p1s/ring_studio/sidecars/ring_studio/sidecar.json` | `"python3"` | `["app/main.py"]` | No | No | **`"on_failure"`** (BUG) | Missing | Yes | Invalid `restart_policy`; `app/main.py` missing relative to `sidecars/ring_studio/` |
| `3d-design-p1s/product_studio/sidecar.json` | `"python3"` | `["-m", "app.main"]` | **YES** (BUG) | No | **`"on_failure"`** (BUG) | Missing | Yes | **Non-standard `cwd` + invalid `restart_policy` + `-m app.main` fails if CWD != `product_studio/`** |
| `3d-design-p1s/sidecars/product_studio/sidecar.json` | `"python3"` | `["run_sidecar.py"]` | No | No | `"on-failure"` (OK) | Yes | Yes | Good inside repo (upward search in `run_sidecar.py` finds `product_studio/app/main.py`) |
| `3d-design-p1s/antigravity-plugin-product-studio/sidecars/product_studio/sidecar.json` | `"python3"` | `["run_sidecar.py"]` | No | **Missing** | `"on-failure"` (OK) | Yes | Yes | **Fragile standalone:** if installed to `~/.gemini/config/plugins/` without `PRODUCT_STUDIO_ROOT` env/arg, `run_sidecar.py` raises `FileNotFoundError` |
| `~/.gemini/config/sidecars/product_studio/sidecar.json` | `"/opt/pyenv/shims/python3"` | `["run_sidecar.py"]` | No | `PRODUCT_STUDIO_ROOT=.../product_studio` | `"on-failure"` (OK) | Yes | Yes | **Schema-cleanest** for Desktop App, **never launched in Remote Agents VM** |

### Local Environment State Checked (No Sockets/Tokens Probed)
- `/home/antigravity/.gemini/config/config.json`:
  ```json
  {
    "sidecars": {
      "product_studio": {
        "enabled": true
      }
    }
  }
  ```
- `/home/antigravity/.gemini/config/sidecars/product_studio/`: contains `sidecar.json` (687 B) and executable `run_sidecar.py` (2,686 B).
- `/home/antigravity/.gemini/antigravity/sidecar_data`: **does not exist** (`No such file or directory`). Per official docs, Antigravity creates `~/.gemini/antigravity/sidecar_data/<sidecarId>/{data,logs,events}/` whenever it launches a sidecar. Its absence confirms the Remote Agent host never started the sidecar manager on this VM.

---

## 3. UI Rendering Options Across Antigravity Surfaces

| Feature | Antigravity Desktop App | Antigravity CLI `--hub` (Web UI) | Remote Agents (Cloud VM) | Antigravity CLI (TUI) |
| --- | --- | --- | --- | --- |
| **UI Sidecars (`sidecar://`, `SIDECAR_UI_ENTRYPOINT_AUX_PANE`)** | Yes (legacy/v2.22.0+ UI extension; local only) | **No** (docs explicitly state not started in `--hub`) | **No** (local-only; `sidecar_data/` absent) | No |
| **Background / `schedule` Sidecars** | Yes | No | No (use Remote Agents cron triggers instead) | No |
| **MCP Apps (`io.modelcontextprotocol/ui`, `ui://` HTML + `com.google.antigravity/ui`)** | Yes (inline chat, side panel, full page, file viewer) | Partial / plain-text fallback on non-UI clients | Plain-text fallback unless client advertises `io.modelcontextprotocol/ui` | No (plain-text only) |
| **`/generative_ui` (self-contained HTML artifact / `<agent-embed>`)** | Yes | Yes (rendered artifact) | **Yes** (works as standalone `.html` artifact / inline embed, no MCP or sidecar daemon required) | No |

### Key Takeaway on MCP Apps (`https://antigravity.google/docs/mcp-apps/`)
- MCP Apps (announced Nov 24, 2026) are Antigravity's **official successor** for interactive plugin UIs:
  - Uses open SEP-1865 (`io.modelcontextprotocol/ui`) + optional `com.google.antigravity/ui` entrypoints (inline chat, side panel, full page, custom file viewer for `*.stl` etc.).
  - Bundles a single-file `ui://` HTML resource (`text/html;profile=mcp-app`, max 10 MiB) linked via `_meta.ui.resourceUri`.
  - Default-deny sandboxed iframe (no persistent browser storage; 150 px fallback / 800 px max inline; up to 5 hidden LRU background `aux_pane`/global frames).
  - **Crucial caveat:** Only renders interactively on clients that advertise `capabilities.extensions["io.modelcontextprotocol/ui"]` during MCP `initialize` (Antigravity Desktop App). Non-UI clients receive plain-text tool output.
  - Also supports **custom file viewers** for binary formats like `.stl` (`antigravity-file://<uuid>/bracket.stl` base64 blob read up to 10 MiB).

---

## 4. Concrete Fixes to Apply

1. **Fix `3d-design-p1s/product_studio/sidecar.json`:**
   - Remove `"cwd"` (non-standard field ignored by Antigravity).
   - Change `"restart_policy": "on_failure"` → `"on-failure"`.
   - Change `"args": ["-m", "app.main"]` → `["app/main.py"]` (matches `app/main.py`'s `sys.path.insert(0, BASE_DIR)` and official CWD-is-sidecar-folder rule).
   - Add `"display_name"` and `"description"`.
2. **Fix `3d-design-p1s/ring_studio/sidecar.json` and `3d-design-p1s/ring_studio/sidecars/ring_studio/sidecar.json`:**
   - Change `"restart_policy": "on_failure"` → `"on-failure"`.
   - For `ring_studio/sidecars/ring_studio/sidecar.json`, point to `../../app/main.py` (or a portable `run_sidecar.py`) so it doesn't fail looking for `app/main.py` inside `sidecars/ring_studio/`.
3. **Harden `3d-design-p1s/antigravity-plugin-product-studio/sidecars/product_studio/sidecar.json`:**
   - Add an `arguments` entry (using `workspace_arg` or `string_arg`) or document setting `PRODUCT_STUDIO_ROOT` in `env`, so standalone plugin installs outside the repo don't hit `FileNotFoundError` in `run_sidecar.py`.
   - Note in README that `sidecars` only run when installed globally under `~/.gemini/config/plugins/<plugin>/` or `~/.gemini/config/sidecars/<id>/` (never `.agents/plugins/`).
4. **Update docs/README messaging honestly:**
   - State clearly that `sidecar://product_studio/` (`SIDECAR_UI_ENTRYPOINT_AUX_PANE`) runs on the **local Antigravity Desktop App** via `./install_sidecar.sh` (or `.\install_sidecar.ps1`), **not** inside `agy --hub` or Remote Agents cloud conversations.
   - For **Remote Agents / web chat preview**, keep using self-contained HTML artifacts (`replica.html` / `/generative_ui` `<agent-embed>`), which require no local `SidecarManager`.
   - Longer term, consider adding an **MCP App** (`mcp_config.json` + `ui://` single-file HTML viewer + `.stl` custom file viewer) so Desktop Antigravity App users get both `sidecar://` and first-class official MCP App UI support.

---

## 5. Sources Referenced
- Local repos:
  - `/home/antigravity/breadforthehumans/3d_ring_creator/` (`sidecar.json`, `sidecars/ring_studio/sidecar.json`, `.agents/plugins/ring-3d-creator/`, `app/main.py`, `static/js/preload.js`, `static/index.html`, `README.md`, `git log`)
  - `/home/antigravity/3d-design-p1s/` (`product_studio/sidecar.json`, `sidecars/product_studio/`, `antigravity-plugin-product-studio/`, `ring_studio/sidecar.json`, `install_sidecar.sh`, `install_sidecar.ps1`, `product_studio/app/main.py`, `product_studio/static/js/preload.js`)
  - `/home/antigravity/.gemini/config/sidecars/product_studio/` and `/home/antigravity/.gemini/config/config.json`
- Official documentation:
  - `https://antigravity.google/docs/sidecars/`
  - `https://antigravity.google/docs/cli/hub/`
  - `https://antigravity.google/docs/plugins/`
  - `https://antigravity.google/docs/mcp-apps/`
  - `https://antigravity.google/blog/mcp-apps-in-antigravity/`
  - `https://antigravity.google/docs/learn/extending-antigravity/`
- Community references:
  - `https://danicat.dev/posts/building-sidecars-and-ui-extensions-in-antigravity/` (Oct 13, 2026)
  - `https://github.com/arthurcavallari/antigravity-sidecar-kit`
  - `https://discuss.ai.google.dev/t/feature-request-support-sidecar-file-viewer-entrypoints-file-patterns-in-antigravity-2-0s-workspace-file-tree/201175`
