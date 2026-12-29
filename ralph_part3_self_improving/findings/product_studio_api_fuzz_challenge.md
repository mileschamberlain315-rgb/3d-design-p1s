# Wave 1 Ralph API & Sidecar Fuzz Critic Audit Report

- **Date:** 2026-12-29
- **Target:** `/home/antigravity/3d-design-p1s/product_studio` (`app/main.py`, `app/ring_db.py`, `app/chat_engine.py`, `app/generators/product_studio.py`)
- **Test Suite:** `/home/antigravity/3d-design-p1s/product_studio/tests/test_studio_api.py`
- **Runner:** `python3 -m pytest -v -s tests/test_studio_api.py` (`TestClient(app)`, live SQLite WAL-safe snapshot/restore)
- **Overall Result:** **19 PASSED, 6 FAILED** (25 collected, 0 teardown errors, 95 warnings, total wall time `122.26 s`)
- **Live Sidecar & DB Hygiene:** Verified untouched uvicorn daemon (`GET http://127.0.0.1:8000/api/state -> HTTP 200`), `ring_studio.db` `PRAGMA integrity_check = ok`, active tab cleanly restored to `p1s-trex-walking-mech` (`revision=1`, `jaw=24.0`, `pla`, `15% infill`), `uploads/` clean (`IMG_4325.jpeg` only), `SAFETY_RULES.md` & `.safety.lock` untouched.

---

## 1. Executive Summary

The core Bambu Lab P1S Product Studio flows — index shell, seeded 5-tab `p1s_products` catalog, 6-mode `/api/product_catalog`, parametric `/api/generate` with mass/physics updates, canonical `/api/chat` NLP edits, canonical `/api/checkpoint`/`undo`/`redo`/`reset_checkpoint` history cursoring, valid binary STL `/api/upload_mesh`, 6-phase `/api/physics_sweep`, 404 on invalid tab, and extreme numeric slider clamping — **all work and return watertight meshes with real physics + DFM payloads**.

However, end-to-end API testing and fuzzing uncovered **6 confirmed failing bugs** (including 2 P0 data-corruption / wrong-model bugs and 2 P1 unhandled HTTP 500 crashes) plus **5 P2/P3 API, UX, and latency rough edges** that should be fixed in Wave 2.

---

## 2. Test Matrix & Endpoint Latency Timings

| # | Test Case | Endpoint / Action | HTTP | Latency (ms) | Result | Notes |
|---|---|---|---:|---:|---|---|
| 1 | `test_01_get_index_html` | `GET /` | 200 | 105.5 | **PASS** | Contains `3D PRODUCT STUDIO` & `product_studio_addon.js` |
| 2 | `test_02_get_state_seeded_p1s_products` | `GET /api/state` | 200 | 143.9 | **PASS** | `p1s_products` folder + all 5 seeded P1S tabs present |
| 3 | `test_03_get_product_catalog` | `GET /api/product_catalog` | 200 | 27.6 | **PASS** | All 6 product modes + 6 filament specs (`pla`, `pla_white`, `petg`, `abs`, `asa`, `tpu`) |
| 4a | `test_04_tabs_select_sequence[p1s-rc-engine-hoist]` | `POST /api/tabs/select` | 200 | 190.4 | **PASS** | Watertight=True, `physics` + `dfm` present |
| 4b | `test_04_tabs_select_sequence[p1s-dx8-stand]` | `POST /api/tabs/select` | 200 | 211.5 | **PASS** | Watertight=True, `physics` + `dfm` present |
| 4c | `test_04_tabs_select_sequence[p1s-techdeck-obstacles]` | `POST /api/tabs/select` | 200 | 172.4 | **PASS** | Watertight=True, `physics` + `dfm` present |
| 4d | `test_04_tabs_select_sequence[p1s-rc-crawler-garage]` | `POST /api/tabs/select` | 200 | 218.1 | **PASS** | Watertight=True, `physics` + `dfm` present |
| 4e | `test_04_tabs_select_sequence[sandworm-master]` | `POST /api/tabs/select` | 200 | 254.6 | **FAIL** | **BUG-1 (P0):** `sandworm-master` seeded as `trex_walking_mech` (`is_product_mode=True`) instead of `sandworm_lattice`! |
| 4f | `test_04_tabs_select_sequence[p1s-trex-walking-mech]` | `POST /api/tabs/select` | 200 | 377.2 | **PASS** | Watertight=True, `physics` + `dfm` present |
| 5 | `test_05_generate_product_param_changes` | `POST /api/generate` (`jaw=36, petg, infill=20`) | 200 | 6,275.4 | **PASS** | History step incremented; printed mass increased vs PLA/15% |
| 6a | `test_06_chat[open jaw 35 deg]` | `POST /api/chat` | 200 | 7,178.4 | **PASS** | `jaw_open_deg=35.0`, `changes` non-empty |
| 6b | `test_06_chat[switch to pla white]` | `POST /api/chat` | 200 | 6,157.0 | **PASS** | `filament_type='pla_white'`, `changes` non-empty |
| 6c | `test_06_chat[25% infill]` | `POST /api/chat` | 200 | 6,161.5 | **PASS** | `infill_pct=25.0`, `changes` non-empty |
| 7a | `test_07a_history_canonical_routes_integrity` | `POST /api/checkpoint` | 200 | 206.2 | **PASS** | Named checkpoint saved (`Wave1 Test Ckpt`) |
| 7a | *(cont.)* | `POST /api/generate` (`jaw=12`) | 200 | 6,634.5 | **PASS** | Cursor advanced +1 |
| 7a | *(cont.)* | `POST /api/undo` | 200 | 6,330.5 | **PASS** | Cursor decremented; `jaw_open_deg` restored to `35.0` |
| 7a | *(cont.)* | `POST /api/redo` | 200 | 5,756.8 | **PASS** | Cursor incremented; `jaw_open_deg` restored to `12.0` |
| 7a | *(cont.)* | `POST /api/reset_checkpoint` | 200 | 6,575.4 | **PASS** | Restored checkpoint params & appended reset entry |
| 7b | `test_07b_history_prefixed_routes_audit` | `POST /api/history/{checkpoint,undo,redo,reset}` | 404 | 5.5–11.5 | **PASS (Audit)** | Confirmed `/api/history/*` aliases do not exist (see **API-1**) |
| 8a | `test_08a_upload_mesh_valid_stl_and_bogus_txt` | `POST /api/upload_mesh` (valid STL / `.txt` / empty) | 200 / 400 / 400 | 422.2 / 27.2 / 24.4 | **PASS** | Valid STL switches to `custom_stl_studio`, returns `physics`+`dfm`; `.txt` and empty `.stl` return 400 |
| 8b | `test_08b_fuzz_upload_mesh_clobbers_active_seeded_tab` | `GET /api/state` (post-upload check) | 200 | — | **FAIL** | **BUG-2 (P0):** `p1s-trex-walking-mech` DB row permanently overwritten to `custom_stl_studio`! |
| 8c | `test_08c_fuzz_upload_mesh_corrupt_stl` | `POST /api/upload_mesh` (corrupt `.stl`) | 500 | 348.1 | **FAIL** | **BUG-3 (P1):** Unhandled HTTP 500 + writes garbage file into `uploads/` |
| 9a | `test_09_physics_sweep_6_steps` | `POST /api/physics_sweep` (`steps=6`) | 200 | 25,119.7 | **PASS** | 6 phases with consistent `min <= mean <= max` margins (see **PERF-1**) |
| 9b | `test_09b_physics_sweep_clamped_bounds` | `POST /api/physics_sweep` (`steps=1`) | 200 | 15,660.0 | **PASS** | Safely clamped to `steps=4` |
| 10a | `test_10a_invalid_tab_returns_404` | `POST /api/tabs/select` (`nonexistent-tab-id-999`) | 404 | 90.9 | **PASS** | Clean 404 response |
| 10b | `test_10b_extreme_out_of_range_sliders_clamped` | `POST /api/generate` (`scale=99, infill=-50`, etc.) | 200 | 5,488.3 | **PASS** | All 11 numeric product params clamped safely without 500 |
| 10c | `test_10c_fuzz_generate_non_numeric_slider_type` | `POST /api/generate` (`infill_pct='abc'`) | 500 | 376.4 | **FAIL** | **BUG-4 (P1):** Unhandled `ValueError` -> HTTP 500 instead of 400/422 |
| 10d | `test_10d_fuzz_chat_substring_filament_collision` | `POST /api/chat` (`"open jaw 28 deg for display"`) | 200 | 5,759.8 | **FAIL** | **BUG-5 (P2):** Word `"display"` matched `"pla"` and switched `petg -> pla`! |
| 10e | `test_10e_fuzz_chat_infill_word_order` | `POST /api/chat` (`"set infill to 30%"`) | 200 | 6,135.4 | **FAIL** | **BUG-6 (P2):** Regex missed `infill <num>%` word order; `changes=[]` yet still ran 6.1 s rebuild |

---

## 3. Confirmed Bugs to Fix in Wave 2

### BUG-1 (P0 — Wrong Model / Broken Ring Vault Seed): `sandworm-master` seeded as `trex_walking_mech`
- **Where:** `app/main.py:100` (`DEFAULT_PARAMS["generator_mode"] = "trex_walking_mech"`) and `app/ring_db.py:198-200` (`master_params = dict(default_params)`).
- **Evidence:** `POST /api/tabs/select {"tab_id": "sandworm-master"}` returns `is_product_mode: True` and `generator_mode: "trex_walking_mech"` instead of `sandworm_lattice`. Clicking the Sandworm Master ring tab loads a Walking T-Rex Mech!
- **Wave 2 Fix:** Explicitly set `master_params["generator_mode"] = "sandworm_lattice"` in `app/ring_db.py` when seeding `sandworm-master`, and add a one-time DB migration in `init_ring_db` to repair existing `sandworm-master` rows that erroneously have `generator_mode == "trex_walking_mech"`.

### BUG-2 (P0 — SQLite Data Corruption): `POST /api/upload_mesh` clobbers the active seeded P1S tab
- **Where:** `app/main.py:1857-1887` (`upload_custom_mesh_endpoint`) -> `save_session_state(state)` -> `app/ring_db.py:1091` (`save_tab_build_and_history`).
- **Evidence:** Uploading a valid custom STL while `p1s-trex-walking-mech` is active overwrites `p1s-trex-walking-mech` in SQLite (`parameters_json.generator_mode = "custom_stl_studio"`, `last_build_json`, and `outputs/tabs/p1s-trex-walking-mech.stl`). Selecting another tab and returning to `p1s-trex-walking-mech` permanently serves the uploaded cube instead of the T-Rex!
- **Wave 2 Fix:** Have `POST /api/upload_mesh` create or reuse a dedicated custom tab (e.g., `custom-stl-studio` or a per-upload tab in `p1s_products`/`custom_forge`) and call `set_active_tab_id(...)` BEFORE calling `save_session_state(state)`, so seeded product tabs are never overwritten.

### BUG-3 (P1 — Unhandled HTTP 500 + File Leak): Corrupt `.stl` crashes `POST /api/upload_mesh`
- **Where:** `app/main.py:1855-1874`.
- **Evidence:** Uploading `b"NOT_A_VALID_STL_HEADER_XYZ"` as `corrupt_garbage.stl` writes the invalid file to `uploads/corrupt_garbage.stl` first, then crashes inside `trimesh.load_mesh` with an unhandled **HTTP 500** (`348.1 ms`), leaving the corrupt file on disk.
- **Wave 2 Fix:** Validate/parse the uploaded bytes with `trimesh.load` (inside `try/except`) and confirm non-empty `vertices`/`faces` BEFORE persisting to `UPLOADS_DIR`, returning `HTTP 400` with a clear error message on malformed meshes.

### BUG-4 (P1 — Unhandled HTTP 500): Non-numeric slider values crash `POST /api/generate`
- **Where:** `app/generators/product_studio.py:115-140` (`float(p.get(...))`, `int(p.get(...))`) and `app/main.py:1341-1356`.
- **Evidence:** Sending `{"parameters": {"generator_mode": "trex_walking_mech", "infill_pct": "abc"}}` triggers unhandled `ValueError` -> **HTTP 500** (`376.4 ms`).
- **Wave 2 Fix:** Add a safe numeric parser helper (or Pydantic validation / `try/except (TypeError, ValueError)`) that returns **HTTP 422 / 400** (or falls back safely to defaults) on non-numeric or `NaN`/`Inf` slider inputs.

### BUG-5 (P2 — NLP False Positive): Substring filament matching in `app/chat_engine.py`
- **Where:** `app/chat_engine.py:125-142` (`if "petg" in msg_lower:`, `elif "abs" in msg_lower:`, `elif "pla" in msg_lower:`).
- **Evidence:** Sending `"open jaw 28 deg for display"` while on `petg` matched `"pla"` inside `"display"` and silently switched the active filament from `petg` to `pla`! Words like `"plate"`, `"replace"`, `"absolutely"`, `"crabs"`, `"asa"` substrings cause identical false switches.
- **Wave 2 Fix:** Replace bare `in msg_lower` checks with word-boundary regexes (`re.search(r"\bpla\b", msg_lower)`, `r"\babs\b"`, `r"\basa\b"`, `r"\bpetg\b"`, `r"\btpu\b"`, `r"\bpla\s+white\b|\bwhite\s+pla\b"`).

### BUG-6 (P2 — NLP Coverage + Wasted Rebuild): `"set infill to 30%"` ignored & triggers 6.1 s no-op rebuild
- **Where:** `app/chat_engine.py:110` (`r"(\d+(?:\.\d+)?)\s*%?\s*infill"`) and `app/main.py:1606-1611`.
- **Evidence:** `"25% infill"` works, but `"set infill to 30%"` produces `changes: []` and leaves `infill_pct` unchanged — AND `app/main.py:1607` still runs a full 6.1 s `build_and_export_current_ring` and appends a duplicate history entry even when zero parameters changed!
- **Wave 2 Fix:**
  1. Support both word orders for infill & walls: `(?:(\d+(?:\.\d+)?)\s*%?\s*infill|infill\s*(?:to|at|=)?\s*(\d+(?:\.\d+)?)\s*%?)`.
  2. In `chat_feedback_endpoint`, if `not changes` and `updated_params == base_params`, skip the 6 s CAD rebuild (reuse `state["last_build"]`).

---

## 4. Additional API, Performance & Code-Hygiene Rough Edges (Wave 2 Backlog)

1. **API-1 — History Route Naming Mismatch (`/api/history/*` vs `/api/{checkpoint,undo,redo,reset_checkpoint}`):**
   - Frontend (`static/js/studio.js:1294-1359`) and backend (`app/main.py:1382-1535`) use `/api/checkpoint`, `/api/undo`, `/api/redo`, and `/api/reset_checkpoint`.
   - `/api/history/checkpoint`, `/api/history/undo`, `/api/history/redo`, `/api/history/reset` all return **HTTP 404**. If external clients/docs expect `/api/history/*`, register thin route aliases in `app/main.py`.
2. **PERF-1 — `POST /api/physics_sweep` takes 25.1 s for 6 steps (~4.2 s/step):**
   - `app/main.py:1921` calls `generate_product_model("trex_walking_mech", p_run)` in a loop, which executes the full 6-axis `audit_p1s_dfm` orientation optimizer on every gait step even though `physics_sweep` immediately discards `res["dfm"]`! Adding a `skip_dfm=True` flag for gait sweeps should cut sweep latency by >60%.
3. **PERF-2 — Boundary `POST /api/undo` / `POST /api/redo` & Sync 5-Format Export Overhead (~6.2 s/edit):**
   - Calling `/api/undo` at `cursor == 0` or `/api/redo` at `cursor == len - 1` (`app/main.py:1431-1479`) still triggers a full ~6 s rebuild and bumps `revision` instead of short-circuiting.
   - Exporting `.stp` + `.obj` + `.3mf` + `.glb` + `.stl` synchronously on every slider tick accounts for a major chunk of the ~6 s `/api/generate` latency; lazy/on-demand export for non-STL formats would make interactive sliders far snappier.
4. **UX-1 — Ring-Specific Copy Leaked into Product Checkpoints & History:**
   - `app/main.py:1396-1407` formats checkpoint summaries as `Saved Checkpoint: <label> (US Size 9 ...)` (`18.89 mm ID`) even when saving a checkpoint on Walking T-Rex Mech or RC Engine Hoist!
5. **CODE-1 — Dead Symbol `NameError` in Cold-Start Render Endpoints:**
   - `app/main.py:872` (`GET /api/render/blueprint-compare`) and `app/main.py:933` (`GET /api/render-view`) call `_ensure_initial_ring_generated()` when `current_ring.stl` is missing, but the function is named `ensure_initial_build()` (`app/main.py:725`). Calling either endpoint on a fresh directory without `current_ring.stl` will raise `NameError`.
6. **CODE-2 — Deprecation Warnings (95 total):**
   - `@app.on_event("startup")` in `app/main.py:724` (migrate to FastAPI `lifespan`).
   - 92 `skimage.measure._marching_cubes_lewiner` NumPy 2.5 `ar.shape = ...` deprecation warnings during mesh ops.
