# Brutal Independent Software & UX Critic Audit — `product_studio/`

**Target**: `/Users/mileschamberlain/3d-design-p1s/product_studio/` (`http://127.0.0.1:8000/`)
**Mode**: Read-Only Audit (zero code edits)
**Auditor**: Independent Software & UX Critic
**Date**: 2026-12-30

---

## Executive Verdict

`product_studio/` is a **capable engineering backend bolted onto a thinly disguised Ring Creator frontend**. The underlying math (Manifold3D/Trimesh watertight checks, `scipy.spatial.ConvexHull` tipping margins, servo torque safety factors, 14-plate T-Rex v7.0 generator) is genuinely strong. The **user-facing integration is leaky, contradictory, and fragile**: ring-era labels, units, history logs, checkpoints, and DOM controls bleed directly onto Bambu Lab P1S product tabs; a sticky `1.6x` slider write left the live T-Rex tab reporting a **1.04-meter, 2.41-kg, 117.9-hour print**; `dfm_engine.py` spams **36 NumPy BLAS `RuntimeWarning`s per audit**; `toggleWalk3D()` hardcodes `scale=1.0`, leaks GPU memory, and can overwrite non-T-Rex meshes with a walking dinosaur; and every rebuild nukes the page with `window.location.reload()`.

**Overall Seamlessness Grade: 5.5 / 10** — impressive demo, NOT yet a cohesive product studio.

---

## Root-Cause Deep Dives (Requested Diagnostics)

### 1. Why the Live T-Rex Tab Showed `1037.9 × 296.9 × 401.6 mm` / `2411.44 g` Instead of `scale=1.0` (`~628 mm` / `~700 g`)

**Verdict: Not a scaling math bug — it is a persistent session-state pollution bug triggered by slider history.**

Exact timeline in `product_studio/outputs/session_state.json`:
- **Step 1 (`Ckpt #1 (Initial)`, `2026-12-29T19:30:54Z`)**: `product_scale: 1.0`, `skull_width_ratio: 0.63`, `jaw_open_deg: 24.0`, `foot_width_scale: 1.0`, `gait_phase: 0.15`.
- **Step 2 (`2026-12-29T23:29:50Z`)**: `inner_diameter_mm: 645.92` (still `1.0x`).
- **Step 4 (`2026-12-29T23:34:22Z`)**: **Ring-control bleed!** History logged `"Crown Height: 5.95 mm → 6 mm, ROI Center X: 0.71 → 0.5, ROI Center Y: 0.33 → 0.5, ROI Radius: 0.35 → 0.78, Lattice Relief Pocket Depth: 0.82 mm → 0.8 mm"` directly onto the T-Rex tab.
- **Step 7 (`2026-12-30T03:48:57Z`)**: Slider drag mutated `product_scale: 1.0 → 1.6` (with `scale: 1.6` duplicated into `parameters` via `p.update(t_params)` at `product_studio.py:296`), jumping `inner_diameter_mm` (actually bbox X length!) from `629.29 mm` to `1033.07 mm`.
- **Step 8 (`2026-12-30T03:49:35Z`)**: Adjusted `skull_width_ratio: 0.61`, `jaw_open_deg: 16.0`, `foot_width_scale: 1.05`, `gait_phase: 0.45` while keeping `product_scale: 1.6` → **`1037.86 × 296.87 × 401.58 mm`**, **`2091.04 g` printed + `320.4 g` HW = `2411.44 g`**, **`~117.9 h`**, **`$41.80` filament**.
- **Steps 9–10**: Manual rebuilds re-exported the exact same `scale=1.6` state and persisted it to both `session_state.json` and SQLite `ring_tabs`.

**Compounding design flaws:**
1. **No warning / guard on `product_scale > 1.0`** when the assembled rig already exceeds the 256 mm P1S bed by 2.5× (and the slider allows up to `1.60x`, backend up to `2.0x`).
2. **Dual-key drift**: `parameters` stores *both* `product_scale` and `scale`. If one changes externally without the other, they desync.
3. **Fake metadata hijack**: `product_studio.py:303` sets `p["inner_diameter_mm"] = round(extents[0], 2)` and `main.py:422` writes `inner_circumference_mm = round(bbox_mm[1], 2)`. A T-Rex has no ring inner diameter or circumference.
4. **Immediate fix**: Reset active T-Rex tab to `Ckpt #1 (Initial)` (`scale=1.0`), stop persisting `scale` separately from `product_scale`, and add a **"Reset to 1.00x Default"** button right beside the Scale slider.

---

### 2. Every Leftover Ring-Only Label / Control Leaking onto Product Tabs

`product_studio_addon.js` hides `#section-sizing` and a hardcoded list of 22 element IDs inside `#section-sliders`, but **misses massive ring-only UI chrome across the HTML, JS, and backend**:

#### A. Visible HTML (`product_studio/static/index.html`)
| Line | Leaking Label / Control | Problem on Product Tabs |
| :--- | :--- | :--- |
| L151 | `Top Maw` camera button (`title="Top Plan View (Looking into Maw Bezel)"`) | Should say `Top Plan` in Product Mode |
| L153 | `Bore Ø` camera button (`title="Front Finger Bore Calibration View"`) | Should say `Front` in Product Mode |
| L172 | `Generating Watertight 2-Manifold CSG Ring...` (loader text) | Hardcoded Ring copy shown on non-addon reloads |
| L213–217 | `METAL WEIGHT` / `DROPSHIP EST.` / `MIN STRUT / WALL` / `CASTING / PRINT PROCESS` (`Lost-Wax Casting + Dark Patina`) | Flash on load before `syncProductUI()` overwrites `.ds-label` (FOUC!) |
| L233 | Workbench tab `✔ Checks` tooltip: `"Dropshipper Printability Checks & Inline Agent Prompt"` | Product tabs are Bambu P1S DFM & Physics checks |
| L232 | Workbench tab `🕘 History` tooltip: `"Per-Ring Change History & Checkpoints"` | Should be `"Model Change History & Checkpoints"` |
| L256 | `title="Source Ring Blueprint"` / `alt="Source Ring Blueprint"` | Hardcoded Ring alt/title |
| L273 | `CROWN ROI` reticle & `2D→3D ROI: Top View / Iso View / Center / Full` bar (L286–291) | **`#roi-preset-bar` is NEVER hidden in Product Mode!** Only `#roi-reticle` is hidden |
| L294 | `#detected-features-list` + `#img-toggle-roi` / `#img-relief-map-toggle` buttons | 2D→3D ring relief tools stay live & clickable on product renders |
| L335 | `title="Rebuild 3D Model..."` + `Undo` tooltip `"Undo last change for this ring"` (L339–341) | Ring wording in tooltips |
| L351 | `3D Generation Mode (Image→Ring Pipeline)` | Should be `3D Product / Model Mode` |
| L369–370 | `group-relief-profile` & `group-symmetry-mode` (`2D→3D Relief Reconstruction Solver`, `Polar & Mirror Symmetry Lock`) | Hidden only by ID, but `#param-open-throat` is **not** consistently separated from `#apply-engraving-btn` & `.engrave-preset-row` |
| L505 | `#group-infill-recess-depth` label/ID | Hidden, but parent toggle `#param-solid-core-infill` only toggles itself |
| L549–563 | `Inside-Bore 3D Intaglio Engraving & Hallmark` (`SHAI HULUD`, `DUNE ARRAKIS`, `925 • US 9` chips + `Carve` button) | **Still leaks if `.control-row` wrapping isn't cleanly hidden or on `studio:buildLoaded` race** |
| L574 | `4. RING CHANGE HISTORY (IMG_4325.jpeg)` | **NEVER renamed by `product_studio_addon.js`!** Shows `IMG_4325.jpeg` as the T-Rex's "ring name"! |
| L586 | `5. DROPSHIPPER PRINTABILITY CHECKS` + `CLI Skill Synced` | **NEVER renamed by `product_studio_addon.js`!** |
| L181–182 | `SANDWORM LATTICE RING` / `Matte Oxidized Dark Silver (925)` | Initial flash before JS hydrates |
| L198–199 | `US Men's Size 9` / `Inner Bore Ø 18.95 mm • Circ 59.5 mm` | Initial flash before JS hydrates |

#### B. Backend (`product_studio/app/main.py`)
| Line | Leaking Label / Logic | Impact |
| :--- | :--- | :--- |
| L114–160 | `PARAM_LABELS` mixes Ring & Product keys with no mode filtering | History diffs log `US Ring Size`, `Crown Height`, `ROI Center X/Y`, `Lattice Relief Pocket Depth` on T-Rex tabs (proven in `session_state.json` Step 4!) |
| L1430 | `save_checkpoint_endpoint`: calls `get_ring_size_info(params.get("us_size", 9.0))` | Every T-Rex checkpoint is saved as **`"Saved Checkpoint: Ckpt #2 (US Men's Size 9)"`** with `"18.95 mm ID"`! |
| L102–103 | `build_and_export_current_ring()` writes `current_ring.stl/.3mf/.obj/.stp/.glb` and `ring_trex_walking_mech_us9.stl` | Filename embeds `_us9` and `current_ring.*` even for a 1-meter T-Rex! |
| L422 | `us_size_info` stuffed with `inner_diameter_mm: bbox_mm[0]`, `inner_circumference_mm: bbox_mm[1]` | Lies to downstream UI/API consumers |
| L455–486 | `foundry_spec_sheet.json` hardcodes `"Bottom Palm Shank Center (theta = -90 deg)"`, `"Deep Sandworm Maw funnel cavity"`, `"chvorinov_solidification_modulus_mm"` | Written on every T-Rex / RC Hoist / DX8 Stand build! |
| L1489 | `active_image` defaults to `"IMG_4325.jpeg"` (a ring sketch!) | T-Rex tab literally stores its history under `ring_histories["IMG_4325.jpeg"]`! |

#### C. Frontend JS (`product_studio/static/js/studio.js`)
- `L887`: overwrites `#size-header-badge` with `${sInfo.label} • Ø ${sInfo.inner_diameter_mm.toFixed(2)} mm`
- `L1014–1015`: overwrites `#hud-size-label` & `#hud-size-dims` with `Inner Bore Ø ... • Circumference ...` (races against `product_studio_addon.js`!)
- `L1087` / `L2471`: sets `#history-ring-name` to `IMG_4325.jpeg`
- `L1748`, `L1786`: logs `"Crown Height"` / `"Changed US Ring Size to ..."`

---

### 3. `dfm_engine.py:106–107` NumPy `RuntimeWarning` Root Cause & Exact Fix

**Reproduced live** in `product_studio/.venv/bin/python` (`numpy 2.0.2`, `python 3.9.6`, macOS Apple Silicon):
- `current_ring.stl` has `46,546` vertices and `93,992` faces.
- `np.all(np.isfinite(m.vertices)) == True`, `np.all(np.isfinite(m.face_normals)) == True`, `zero-len normals == 0`, vertex bounds `[-518.93, +518.93]`.
- Yet **every single one** of the 6 iterations in `find_best_print_orientation()` emits all 3 warnings on both line 106 and line 107 (**36 warnings per DFM audit**):
  ```
  dfm_engine.py:106: RuntimeWarning: divide by zero / overflow / invalid value encountered in matmul
    v = verts0 @ R.T
  dfm_engine.py:107: RuntimeWarning: divide by zero / overflow / invalid value encountered in matmul
    n = norms0 @ R.T
  ```
- **Root Cause**: On macOS ARM64 with NumPy 2.0.2 linked against **Apple Accelerate BLAS**, `cblas_dgemm` on contiguous `(N, 3) @ (3, 3)` float64 arrays triggers **spurious hardware FPU exception flags** (`FE_DIVBYZERO | FE_OVERFLOW | FE_INVALID`) even on completely finite inputs. It does *not* produce NaN/Inf outputs — it is a known Accelerate/NumPy 2.0 matmul bug.
- **Exact Fix (zero warnings, bit-exact, 5–10× faster)**:
  Because all 6 `CARDINAL_ROTATIONS` are exact 90°/180° signed axis permutations (entries strictly in `{-1, 0, +1}`), **never call BLAS `matmul` at all**. Replace lines 104–107 in `dfm_engine.py` with direct axis indexing & sign flips:
  ```python
  CARDINAL_SWIZZLES: Dict[str, Tuple[Tuple[int, int, int], Tuple[int, int, int]]] = {
      "as_exported (+Z up)": ((0, 1, 2), (1, 1, 1)),
      "flipped (-Z up)":     ((0, 1, 2), (1, -1, -1)),
      "+X down":             ((2, 1, 0), (-1, 1, 1)),
      "-X down":             ((2, 1, 0), (1, 1, -1)),
      "+Y down":             ((0, 2, 1), (1, -1, 1)),
      "-Y down":             ((0, 2, 1), (1, 1, -1)),
  }
  # Inside loop:
  idx, sgn = CARDINAL_SWIZZLES[label]
  v = verts0[:, idx] * np.asarray(sgn, dtype=np.float64)
  n = norms0[:, idx] * np.asarray(sgn, dtype=np.float64)
  ```
  Verify the swizzle signs match `CARDINAL_ROTATIONS[label][:3, :3]` in a 1-line unit test. Zero BLAS calls, zero warnings, zero floating-point trig noise (`6.12e-17`).

---

### 4. Edge Cases in `/api/trex_pose_stl` & `toggleWalk3D()`

1. **Scale Desync (CRITICAL — P0)**: `product_studio_addon.js:97` hardcodes:
   ```js
   fetchFn(`/api/trex_pose_stl?phase=${(i / 12).toFixed(4)}&scale=1.0`)
   ```
   When the T-Rex is at `scale=1.6` (`1037.9 mm`), clicking `🚶 Walk 3D` silently **shrinks the skeleton to `~645 mm`** while the physics CoM sphere, support hull, servo boxes, and HUD stay at `1037.9 mm`!
2. **Tab-Switch Mesh Hijack (CRITICAL — P0)**: `toggleWalk3D()` never listens for `studio:buildLoaded`. If you start walking on the T-Rex tab and switch to the DX8 Stand, RC Hoist, or a Ring tab, the interval **keeps running** or `addonState.walkFrames` stays populated, and `findMainProductMesh(scene)` swaps the **wrong product's mesh** with a walking T-Rex!
3. **GPU Memory Leak (P1)**:
   - `mainMesh.geometry = geo` discards the original loaded `BufferGeometry` reference without saving or restoring it on pause, and never calls `.dispose()`.
   - `addonState.walkFrames` holds **12 full-detail `Float32Array` geometries** (`~94k` tris × `9` floats × `4` bytes ≈ **3.4 MB/frame × 12 ≈ 41 MB+ GPU/CPU**) indefinitely across tab switches and never disposes them.
4. **Frozen Overlays While Walking (P1)**: During playback, the skeleton walks in place while `physicsGroup` (CoM, plumb line, support hull) and `hardwareGroup` (servos, LiPo, UBEC) stay frozen at the initial phase.
5. **Backend Cache Ignores Parametric Edits (P1)**: `_TREX_POSE_CACHE` (`main.py:2010`) keys *only* on `slot` (0..11) and only caches `abs(scale - 1.0) < 1e-3`. It completely ignores `jaw_open_deg`, `skull_width_ratio`, `foot_width_scale`, `rib_count`, `tail_segments`, and `leg_scale`. Clicking `Walk 3D` always plays the hardcoded `DEFAULT_V7_PARAMS` dinosaur, not the user's edited T-Rex.
6. **No In-Flight Guard / AbortController (P2)**: Clicking `🚶 Walk 3D` twice quickly while loading frames `1..12` can start overlapping fetches; `walkIdx` also jumps abruptly rather than starting from the current `gait_phase` slider.
7. **Sequential Loading Waterfall (P2)**: Frames `0..11` are fetched sequentially in a `for` loop (`12` round-trips, `~18 s` cold build on the server!). With `Promise.all` (or limited concurrency `3`) + a `Cancel` state, startup is ~3× faster.
8. **Silent `mainMesh` Mis-selection (P2)**: `findMainProductMesh()` picks whichever mesh in the scene has the most vertices (`cnt > bestCount`), skipping only parents whose name ends in `"_overlay"`. If any future helper/preview mesh has more vertices, it hijacks the wrong object.

---

### 5. Unnecessary / Redundant Buttons & Toolbar Clutter

The studio has **far too many duplicated controls** fighting for horizontal space on 1280px displays:

1. **Duplicate Undo / Redo / Checkpoint / Reset bars**: They appear in **TWO** places simultaneously — `.wb-quick-actions` (`↩ Undo`, `↪ Redo`, `★ Ckpt`, `⏮ Reset`) in the sticky workbench nav AND `.ckpt-action-bar` inside `#section-sliders` (`index.html:338–343`). Remove one set (keep the sticky workbench nav).
2. **Duplicate Model/Tab Switchers**: Users see `#top-folder-filter` + `#top-ring-select` + `◀`/`▶` in the topbar **AND** `#ring-folders-list` + `#ring-tabs-list` directly below it in `#ring-tabs-bar`. One unified switcher would save ~45px of vertical chrome and reduce visual noise.
3. **10+ Viewport Toolbar Buttons crammed in one row**: `Iso`, `Top Maw`, `Section A-A`, `Bore Ø` + `▦ P1S Bed`, `⚖ Physics`, `🔩 3D Servos`, `🚶 Walk 3D`, `▶ Walk Sim`, `📏 Guides`, `🔍 Compare`, `🌡️ DFM Map`, `🔪 Slice`, `🕸 Wire`, `↻ Spin`, `⤢ 3D` = **16 buttons** in a single toolbar!
   - On Product tabs, hide Ring-only `📏 Guides` (US size mandrel), `🔍 Compare` (calls `/api/render/blueprint-compare` against `IMG_4325.jpeg`!), and `🌡️ DFM Map` (ring wall-thickness heatmap).
   - Having **both** `🚶 Walk 3D` AND `▶ Walk Sim` side by side without clear distinction confuses users (`Walk 3D` animates in-place; `Walk Sim` navigates away to `/static/walk_sim.html`, losing unsaved slider edits!).
4. **`#toggle-layout-mode` (`◫ Auto Layout`) + `#toggle-expand-3d` (`⤢ 3D`) + `.stage-resizer`**: Three overlapping layout resize affordances.
5. **Full Page Reload on Every Action**: `triggerProductRebuild()` (`product_studio_addon.js:463`) and custom mesh upload (`L533`) call `window.location.reload()`, destroying camera orbit, zoom, panel scroll position, active workbench tab, and any loaded `walkFrames`.

---

## Prioritized Fix Roadmap (P0 / P1 / P2)

### P0 — Must Fix Immediately (Correctness & Severe UX Breaks)
1. **Reset stuck T-Rex `1.6x` scale + prevent dual-key drift** (`session_state.json`, `product_studio.py`): Restore T-Rex tab to `Ckpt #1 (Initial)` (`scale=1.0`, `~628 mm` / `~700 g`), stop duplicating `scale` vs `product_scale`, and add a prominent `1.0x Reset` button beside the Scale slider.
2. **Eliminate all 36 `dfm_engine.py:106–107` NumPy BLAS `RuntimeWarning`s**: Replace `verts0 @ R.T` / `norms0 @ R.T` with exact axis-swizzle indexing (`CARDINAL_SWIZZLES`) — zero warnings, bit-exact, faster.
3. **Fix `toggleWalk3D()` scale desync, tab-switch hijack, and GPU leak** (`product_studio_addon.js`, `main.py`): Pass active `product_scale` (or stop hardcoding `scale=1.0`), auto-stop & dispose `walkFrames` on `studio:buildLoaded`, save/restore original `mainMesh.geometry`, and hide `🚶 Walk 3D` on non-T-Rex tabs.
4. **Stop `window.location.reload()` in `triggerProductRebuild()`** (`product_studio_addon.js`): Dispatch the returned JSON build report directly into the existing studio state/viewer update hook (preserving camera angle, scroll, and overlays).

### P1 — High-Impact Seamlessness & Polish
5. **Complete Ring-to-Product Label Hygiene across HTML, JS, and Backend**:
   - Hide `#roi-preset-bar`, `#detected-features-list` ROI controls, `#img-toggle-roi`, `#img-relief-map-toggle`, and engraving controls cleanly in Product Mode.
   - Rename `#section-history h2` (never show `IMG_4325.jpeg` for T-Rex!), `#section-checks h2` (`Bambu Lab P1S DFM & Physics Checks`), camera buttons (`Top Plan` / `Front`), and workbench tooltips dynamically.
   - Fix `save_checkpoint_endpoint` (`main.py:1430`) so Product checkpoints log bbox/mass/margin instead of `US Men's Size 9 (18.95 mm ID)`.
   - Filter `PARAM_LABELS` by mode so Ring params never pollute Product history diffs (and vice-versa).
   - Rename output downloads from `current_ring.*` / `ring_trex_walking_mech_us9.stl` to mode-appropriate names (e.g., `trex_walking_mech_v7.stl`), and stop overwriting `foundry_spec_sheet.json` with Sandworm casting copy.
6. **De-clutter Toolbar & Duplicate Chrome**: Remove duplicate Undo/Redo/Ckpt/Reset bar inside `#section-sliders`, hide Ring-only viewport buttons (`Compare`, `Guides`, `DFM Map`) in Product Mode, and clearly differentiate or consolidate `Walk 3D` (inline) vs `Walk Sim` (open in new tab so users don't lose state).

### P2 — Performance & Hardening
7. **Fix `_TREX_POSE_CACHE` & Walk 3D Sync**: Key pose cache on a hash of active T-Rex params (with LRU cap so RAM can't grow unbounded), fetch frames with bounded concurrency (e.g. 3), and add an `AbortController` so cancelling mid-load aborts pending HTTP requests.
8. **Fix `us_size_info` / `active_image` semantic coupling**: Give product tabs their own `ring_histories` key (by `tab_id`, not `IMG_4325.jpeg`!), and eliminate initial Ring-copy FOUC before JS runs.
9. **Sync or fade overlays during Walk 3D playback**: Dim/hide static `physicsGroup` + `hardwareGroup` while walking (or update them per frame) so floating servos don't break visual immersion.

---

## Verification Checklist After Fixes
- [ ] Live T-Rex tab boots at `scale=1.0` (`~628 mm`, `~700 g`, `~11–18 h` print) with zero `scale`/`product_scale` drift.
- [ ] Running `audit_p1s_dfm()` / `find_best_print_orientation()` on `current_ring.stl` emits **0** `RuntimeWarning`s.
- [ ] Zero occurrences of `US 9`, `US Ring Size`, `Ring Change History`, `Dropshipper Printability Checks`, `Crown Height`, `CROWN ROI`, `Top Maw`, `Bore Ø`, or `IMG_4325.jpeg` visible on any Product tab (including right after reload — no FOUC).
- [ ] Clicking `Walk 3D` preserves scale, stops cleanly on tab switch, restores original geometry, and leaks zero `BufferGeometry` objects.
- [ ] Changing a slider or plate updates the 3D scene smoothly **without** a full browser reload.
- [ ] Saving a checkpoint on a Product tab labels it with P1S dimensions/mass/margin, NOT `US Men's Size 9`.
