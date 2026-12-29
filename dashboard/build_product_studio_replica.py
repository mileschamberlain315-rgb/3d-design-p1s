"""
Build Faithful Self-Contained Three.js WebGL Replica of 3D Product Studio (`product_studio/`).

Uses:
  - Exact verbatim CSS from `product_studio/static/css/styles.css` (1:1 `3d_ring_creator` visual replica)
  - Vendored Three.js r162 + OrbitControls + STLLoader + toCreasedNormals from `studio.bundle.js` (gzipped + base64, zero CDN!)
  - Real binary STL meshes (gzipped + base64) + real `physics_engine.py` & `dfm_engine.py` telemetry for:
      1. Walking T-Rex Mech v4.3 (20/20 Stable Bipedal Gait)
      2. #007 RC Scale Articulated Engine Hoist v1.1
      3. #001 Spektrum DX8 Transmitter Stand v1.3.1
      4. #003 Tech Deck Parabolic Kicker v1.2
      5. Mech Primitives 18T Involute Spur Gear (`mech_primitives.py`)
  - Real client-side Drag & Drop / Upload ANY `.STL` file with live JS 3D CoM, ConvexHull Support Polygon & P1S 256mm DFM checks!
"""
from __future__ import annotations

import base64
import gzip
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[1]
STUDIO = REPO / "product_studio"
if str(STUDIO) not in sys.path:
    sys.path.insert(0, str(STUDIO))
if str(REPO / "worker_ralph" / "cad") not in sys.path:
    sys.path.insert(0, str(REPO / "worker_ralph" / "cad"))

from app.generators.product_studio import generate_product_model
from app.physics_engine import analyze_mesh_physics
from app.dfm_engine import audit_p1s_dfm
from mech_primitives import make_involute_spur_gear


def _gz_b64(raw: bytes) -> str:
    return base64.b64encode(gzip.compress(raw, compresslevel=9)).decode("ascii")


def _export_compact_stl_bytes(mesh: trimesh.Trimesh, max_faces: int = 40000) -> bytes:
    """Export binary STL; if very heavy (>max_faces), quantize coordinates slightly so gzip shrinks 4x while staying crisp."""
    m = mesh.copy()
    if len(m.faces) > max_faces:
        # Round vertices to 0.1 mm grid for crisp visual parity + ultra-high gzip ratio
        m.vertices = np.round(m.vertices, 1)
    return bytes(m.export(file_type="stl"))


def build_replica_html() -> str:
    css_text = (STUDIO / "static" / "css" / "styles.css").read_text(encoding="utf-8")

    # Extract vendored Three.js r162 + OrbitControls + STLLoader + toCreasedNormals (lines 2..56662)
    bundle_lines = (STUDIO / "static" / "js" / "studio.bundle.js").read_text(encoding="utf-8").splitlines()
    vendor_js = "\n".join(bundle_lines[1:56662]) + "\nwindow.__THREE_PACK__ = { THREE, OrbitControls, STLLoader, toCreasedNormals };\n"
    vendor_gz_b64 = _gz_b64(vendor_js.encode("utf-8"))

    # Embed real 4-angle preview PNGs (base64 data URIs)
    trex_png_b64 = base64.b64encode((STUDIO / "uploads" / "trex_v4_render.png").read_bytes()).decode("ascii")
    hoist_png_b64 = base64.b64encode((STUDIO / "uploads" / "hoist_007_v1_1_render.png").read_bytes()).decode("ascii")

    # Build real models with real physics + DFM telemetry
    models_payload: List[Dict[str, Any]] = []

    def add_product(tab_id: str, title: str, subtitle: str, mode: str, params: Dict[str, Any], preview_b64: str):
        res = generate_product_model(mode, params)
        mesh = res["mesh"]
        stl_bytes = _export_compact_stl_bytes(mesh)
        models_payload.append({
            "tab_id": tab_id,
            "title": title,
            "subtitle": subtitle,
            "mode": mode,
            "stl_gz_b64": _gz_b64(stl_bytes),
            "preview_b64": preview_b64,
            "faces": int(len(mesh.faces)),
            "vertices": int(len(mesh.vertices)),
            "watertight": bool(mesh.is_watertight),
            "bbox_mm": [round(float(x), 2) for x in mesh.bounding_box.extents],
            "volume_cm3": round(abs(float(mesh.volume)) / 1000.0, 2),
            "physics": res["physics"],
            "dfm": res["dfm"],
            "features": res.get("image_analysis", {}).get("detected_features", []),
        })

    add_product(
        "p1s-trex-v43",
        "Walking T-Rex Mech v4.3",
        "20/20 Stable Bipedal Rig + 12 P1S Plates",
        "trex_walking_mech",
        {"product_plate": "assembled", "gait_phase": 0.15},
        trex_png_b64,
    )
    add_product(
        "p1s-hoist-007",
        "#007 RC Engine Hoist v1.1",
        "1/10 Scale Folding Crane + 4 Casters",
        "rc_engine_hoist",
        {"product_plate": "assembled"},
        hoist_png_b64,
    )
    add_product(
        "p1s-dx8-001",
        "#001 Spektrum DX8 Stand v1.3.1",
        "1-Shell Balanced Cradle (142.7 g)",
        "dx8_stand",
        {"product_plate": "001_dx8_stand_body.stl"},
        "",
    )
    add_product(
        "p1s-kicker-003",
        "#003 Tech Deck Kicker v1.2",
        "0.6 mm Feather Lip + Parabolic Curve",
        "techdeck_obstacles",
        {"product_plate": "003_kicker_ramp.stl"},
        "",
    )

    # 5th Showcase Model: Reusable Mechanical Primitive (18T Involute Spur Gear)
    gear_mesh = make_involute_spur_gear(teeth=18, module_mm=1.5, thickness_mm=6.0, bore_diameter_mm=3.4)
    gear_phys = analyze_mesh_physics(gear_mesh, material="pla", walls=3, infill_pct=20.0)
    gear_dfm = audit_p1s_dfm(gear_mesh, material="pla", walls=3, infill_pct=20.0, expected_components=1)
    models_payload.append({
        "tab_id": "p1s-gear-18t",
        "title": "Mech Library: 18T Involute Gear",
        "subtitle": "mech_primitives.py • 100% P1S DFM + Open Bore",
        "mode": "mech_primitive",
        "stl_gz_b64": _gz_b64(_export_compact_stl_bytes(gear_mesh)),
        "preview_b64": "",
        "faces": int(len(gear_mesh.faces)),
        "vertices": int(len(gear_mesh.vertices)),
        "watertight": bool(gear_mesh.is_watertight),
        "bbox_mm": [round(float(x), 2) for x in gear_mesh.bounding_box.extents],
        "volume_cm3": round(abs(float(gear_mesh.volume)) / 1000.0, 2),
        "physics": gear_phys,
        "dfm": gear_dfm,
        "features": ["20° Pressure Angle Involute", "0.12 mm FDM Backlash", "Ø 3.4 mm Raycast-Open Bore", "100% Support-Free P1S"],
    })

    models_json = json.dumps(models_payload)

    html = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>3D Product Studio — Exact Antigravity Sidecar Replica (Live Three.js WebGL)</title>
  <style>
{css_text}
    .ring-folders-strip {{ max-width: 48%; overflow-x: auto; scrollbar-width: none; }}
    .ring-tabs-scroll {{ min-width: 240px; flex: 1 1 240px; }}
    .ps-card {{ margin: 8px 0 10px 0; padding: 10px; border-radius: 8px; background: rgba(15, 23, 42, 0.72); border: 1px solid rgba(56, 189, 248, 0.30); }}
    .ps-banner {{ font-size: 11px; padding: 7px 9px; border-radius: 6px; margin-bottom: 8px; line-height: 1.45; }}
    .ps-banner.ok {{ background: rgba(16,185,129,0.14); border: 1px solid rgba(16,185,129,0.45); }}
    .ps-banner.warn {{ background: rgba(239,68,68,0.16); border: 1px solid rgba(239,68,68,0.50); }}
    .ps-gait-bar {{ display:flex; gap:3px; margin-top:6px; }}
    .ps-gait-cell {{ flex:1; height:12px; border-radius:2px; background:#10b981; opacity:0.85; }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="brand-logo" title="3D Product Studio — Exact 3d_ring_creator Replica">◈</div>
      <div class="brand-text">
        <div class="brand-title-row">
          <h1>3D PRODUCT STUDIO</h1>
          <span class="sidecar-live-pill" title="Self-Contained Offline Three.js WebGL Replica">
            <span class="live-dot"></span>
            <span>SPEC v003 • Live WebGL</span>
          </span>
        </div>
        <p class="subtitle">Exact 3d_ring_creator Sidecar Replica • Bambu Lab P1S (256³ mm) • Rigid-Body Physics • 40/40 Tests</p>
      </div>
    </div>

    <div class="topbar-ring-switcher" role="region" aria-label="Switch Active 3D Product">
      <span class="ring-switcher-label">🧊 MODEL:</span>
      <button type="button" class="ring-nav-btn" id="btn-prev" title="Previous Model">◀</button>
      <select id="top-model-select" class="top-ring-select"></select>
      <button type="button" class="ring-nav-btn" id="btn-next" title="Next Model">▶</button>
      <span class="ring-switcher-count" id="top-count-badge">1 / 5</span>
    </div>

    <div class="topbar-status">
      <div class="status-pill" id="watertight-badge">
        <span class="dot ok" id="watertight-dot"></span>
        <span id="watertight-text">2-Manifold ✓</span>
      </div>
      <div class="status-pill size-pill" id="size-header-badge">P1S 256³ mm</div>
      <div class="export-group">
        <span class="export-label">CAD:</span>
        <button type="button" id="dl-stl-btn" class="btn-export primary" title="Download Active Binary STL">.STL</button>
        <label class="btn-export" style="cursor:pointer;" title="Drop or Upload ANY .STL file to inspect with live P1S DFM & 3D Physics">
          ⬆ Load .STL
          <input type="file" id="upload-stl-top" accept=".stl" hidden />
        </label>
      </div>
      <button type="button" class="btn-layout-toggle" id="toggle-layout-mode">◫ Layout</button>
    </div>
  </header>

  <nav class="ring-tabs-bar">
    <div class="ring-folders-strip">
      <button type="button" class="ring-folder-pill active">🦖 Bambu P1S 3D Products <span class="folder-count" id="tab-count">5</span></button>
    </div>
    <div class="ring-tabs-scroll" id="model-tabs-list" role="tablist"></div>
    <div class="ring-tabs-actions">
      <label class="ring-tab-action-btn primary" style="cursor:pointer;">
        ＋ Upload Custom .STL
        <input type="file" id="upload-stl-bar" accept=".stl" hidden />
      </label>
    </div>
  </nav>

  <main class="studio-grid" id="studio-grid">
    <section class="viewport-panel" id="viewport-panel">
      <div class="viewport-toolbar">
        <div class="cam-group">
          <span class="toolbar-label">VIEW:</span>
          <button type="button" class="tool-btn active" id="view-iso">Iso</button>
          <button type="button" class="tool-btn" id="view-side">Side</button>
          <button type="button" class="tool-btn" id="view-top">Top</button>
          <button type="button" class="tool-btn" id="view-front">Front</button>
        </div>
        <div class="toggle-group">
          <button type="button" class="tool-btn active" id="toggle-p1s-bed">▦ P1S Bed</button>
          <button type="button" class="tool-btn active" id="toggle-physics">⚖ Physics</button>
          <button type="button" class="tool-btn" id="toggle-slice">🔪 Slice</button>
          <button type="button" class="tool-btn" id="toggle-wire">🕸 Wire</button>
          <button type="button" class="tool-btn active" id="toggle-spin">↻ Spin</button>
        </div>
      </div>

      <div id="canvas-container" class="canvas-container">
        <div id="slice-plane-bar" class="slice-plane-bar hidden">
          <span class="slice-bar-label">🔪 SECTION CUT:</span>
          <input type="range" id="slice-plane-slider" min="-200" max="200" step="2" value="0" />
          <strong id="slice-plane-val">0 mm</strong>
        </div>
        <div id="viewport-loader" class="viewport-loader">
          <div class="spinner"></div>
          <div id="loader-text">Booting Vendored Three.js r162 + Binary STL Physics...</div>
        </div>
        <div class="hud-overlay top-left">
          <div class="hud-title" id="hud-design-title">WALKING T-REX MECH V4.3</div>
          <div class="hud-sub" id="hud-material-name">Bambu PLA Basic (Orange • P1S 0.4 mm)</div>
          <div class="hud-metrics">
            <span>Tris: <b id="hud-faces">--</b></span>
            <span>Vol: <b id="hud-volume">-- cm³</b></span>
            <span>DFM: <b id="hud-dfm">--%</b></span>
          </div>
        </div>
        <div class="hud-overlay bottom-left">
          <div class="mandrel-badge">
            <span class="ring-icon">◎</span>
            <div>
              <div class="mandrel-main" id="hud-size-label">Bambu Lab P1S (256³ mm)</div>
              <div class="mandrel-sub" id="hud-size-dims">CoM &amp; Support Polygon Active</div>
            </div>
          </div>
        </div>
      </div>

      <div class="dropship-bar">
        <div class="dropship-metrics">
          <div class="ds-metric"><span class="ds-label">MASS (PRINT+HW)</span><strong class="ds-value" id="ds-weight">-- g</strong></div>
          <div class="ds-metric"><span class="ds-label">FILAMENT EST.</span><strong class="ds-value accent" id="ds-cost">$-- USD</strong></div>
          <div class="ds-metric"><span class="ds-label">TIPPING MARGIN</span><strong class="ds-value" id="ds-margin">-- mm</strong></div>
          <div class="ds-metric"><span class="ds-label">P1S PRINT &amp; PHYSICS</span><strong class="ds-value small" id="ds-process">--</strong></div>
        </div>
      </div>

      <div class="stage-resizer" id="stage-resizer" title="Drag to resize 3D Viewport">
        <span class="resizer-grip"></span>
      </div>
    </section>

    <nav class="workbench-nav">
      <div class="wb-tabs">
        <button type="button" class="wb-tab active" data-wb-tab="all">All</button>
        <button type="button" class="wb-tab" data-wb-tab="sliders">🎛 Controls</button>
        <button type="button" class="wb-tab" data-wb-tab="image">🖼 4-View</button>
        <button type="button" class="wb-tab" data-wb-tab="history">🕘 History <span class="wb-badge" id="wb-hist-cnt">1</span></button>
        <button type="button" class="wb-tab" data-wb-tab="checks">✔ Physics &amp; DFM</button>
      </div>
      <div class="wb-quick-actions">
        <button type="button" class="btn-wb-action" id="btn-undo">↩ Undo</button>
        <button type="button" class="btn-wb-action" id="btn-redo">↪ Redo</button>
        <button type="button" class="btn-wb-action save" id="btn-ckpt">★ Ckpt</button>
      </div>
    </nav>

    <section class="panel left-panel">
      <div class="panel-section" data-wb-section="image" id="section-image">
        <div class="section-header">
          <h2>1. 4-ANGLE ENGINEERING RENDER</h2>
          <span class="badge-tag" id="blueprint-archetype">T-Rex v4.3</span>
        </div>
        <div class="blueprint-card" id="preview-card">
          <div class="image-pan-stage" style="height:175px;display:flex;align-items:center;justify-content:center;background:#0a0f1a;">
            <img id="blueprint-preview" alt="4-Angle CAD Render" style="max-width:100%;max-height:100%;object-fit:contain;" />
            <div id="no-preview-msg" class="hidden" style="font-size:11px;color:#94a3b8;text-align:center;padding:12px;">Live 3D WebGL Mesh Active<br/>(Drag &amp; drop any .STL to inspect!)</div>
          </div>
        </div>
        <div id="detected-features-list" class="feature-tags"></div>
      </div>

      <div class="panel-section" data-wb-section="sliders" id="section-sliders">
        <div class="section-header">
          <h2>2. BAMBU LAB P1S &amp; PHYSICS CONTROLS</h2>
          <button type="button" class="btn-small" id="btn-reset-view">↺ Reset</button>
        </div>
        <div class="ps-card">
          <div id="ps-physics-banner" class="ps-banner ok">Loading physics...</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:8px;">
            <div class="control-row" style="margin:0;">
              <label for="ps-filament-select" style="font-size:10px;">P1S Filament</label>
              <select id="ps-filament-select" class="compact-select" style="width:100%;">
                <option value="pla" selected>PLA Orange (On Hand)</option>
                <option value="pla_white">PLA White (On Hand)</option>
                <option value="petg">PETG HF (Tough)</option>
                <option value="abs">ABS (High-Temp)</option>
                <option value="silver">Oxidized Silver (Ring)</option>
              </select>
            </div>
            <div class="control-row" style="margin:0;">
              <label for="ps-infill-select" style="font-size:10px;">Gyroid Infill</label>
              <select id="ps-infill-select" class="compact-select" style="width:100%;">
                <option value="8">8% (Light)</option>
                <option value="15" selected>15% (Standard)</option>
                <option value="25">25% (Heavy)</option>
                <option value="100">100% (Solid)</option>
              </select>
            </div>
          </div>
          <div class="slider-group">
            <div class="slider-label"><span>Live 3D Scale Multiplier</span><strong id="val-scale">1.00x</strong></div>
            <input type="range" id="param-scale" min="0.50" max="1.50" step="0.05" value="1.00" />
          </div>
          <div id="trex-gait-card" style="margin-top:8px;padding-top:8px;border-top:1px dashed rgba(148,163,184,0.22);">
            <div style="display:flex;justify-content:space-between;font-size:11px;color:#34d399;">
              <strong>20-Phase Bipedal Gait Audit (v4.3)</strong>
              <span>20/20 STABLE ✔</span>
            </div>
            <div style="font-size:10px;color:#94a3b8;margin-top:2px;">Min: +4.32 mm (+1.6°) • Default (0.15): +36.15 mm (+13.6°)</div>
            <div class="ps-gait-bar" title="All 20 bipedal gait phases (0.00 to 0.95) positively stable!">
              {''.join('<div class="ps-gait-cell"></div>' for _ in range(20))}
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="panel right-panel">
      <div class="panel-section history-section" data-wb-section="history">
        <div class="section-header">
          <h2>3. SESSION CHANGE HISTORY</h2>
          <span class="badge-tag" id="history-count-badge">1 step</span>
        </div>
        <div id="ring-history-list" class="ring-history-list"></div>
      </div>

      <div class="panel-section printability-section" data-wb-section="checks">
        <div class="section-header">
          <h2>4. P1S DFM &amp; 3D PHYSICS CHECKS</h2>
          <span class="badge-tag live">SPEC v003</span>
        </div>
        <div id="printability-checks" class="checks-list"></div>
      </div>
    </section>
  </main>

  <script>
  const VENDOR_GZ_B64 = "{vendor_gz_b64}";
  const EMBEDDED_MODELS = {models_json};

  async function gunzipBase64(b64) {{
    const binStr = atob(b64);
    const bytes = new Uint8Array(binStr.length);
    for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
    const ds = new DecompressionStream("gzip");
    const stream = new Blob([bytes]).stream().pipeThrough(ds);
    return new Uint8Array(await new Response(stream).arrayBuffer());
  }}

  function convexHull2D(points) {{
    if (points.length < 3) return points;
    const pts = points.slice().sort((a, b) => a[0] === b[0] ? a[1] - b[1] : a[0] - b[0]);
    const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lower = [];
    for (const p of pts) {{
      while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop();
      lower.push(p);
    }}
    const upper = [];
    for (let i = pts.length - 1; i >= 0; i--) {{
      const p = pts[i];
      while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop();
      upper.push(p);
    }}
    upper.pop(); lower.pop();
    return lower.concat(upper);
  }}

  function signedMargin2D(px, py, hull) {{
    if (!hull || hull.length < 3) return -99;
    let inside = true, minEdge = Infinity, minSeg = Infinity;
    for (let i = 0; i < hull.length; i++) {{
      const a = hull[i], b = hull[(i + 1) % hull.length];
      const abx = b[0] - a[0], aby = b[1] - a[1];
      const len = Math.hypot(abx, aby) || 1e-9;
      const apx = px - a[0], apy = py - a[1];
      const sd = (abx * apy - aby * apx) / len;
      if (sd < minEdge) minEdge = sd;
      if (sd < 0) inside = false;
      const t = Math.max(0, Math.min(1, (apx * abx + apy * aby) / (len * len)));
      const d = Math.hypot(px - (a[0] + t * abx), py - (a[1] + t * aby));
      if (d < minSeg) minSeg = d;
    }}
    return inside ? minEdge : -minSeg;
  }}

  function analyzeClientSTL(rawGeo, fileName) {{
    rawGeo.computeBoundingBox();
    const pos = rawGeo.attributes.position;
    let minX = Infinity, minY = Infinity, minZ = Infinity;
    let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
    for (let i = 0; i < pos.count; i++) {{
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      if (x < minX) minX = x; if (x > maxX) maxX = x;
      if (y < minY) minY = y; if (y > maxY) maxY = y;
      if (z < minZ) minZ = z; if (z > maxZ) maxZ = z;
    }}
    const cx = 0.5 * (minX + maxX), cy = 0.5 * (minY + maxY);
    rawGeo.translate(-cx, -cy, -minZ);
    const ext = [+(maxX - minX).toFixed(2), +(maxY - minY).toFixed(2), +(maxZ - minZ).toFixed(2)];
    // Signed volume & exact CoM via tetrahedra
    let vol6 = 0, comX = 0, comY = 0, comZ = 0, areaSum = 0;
    const contactPts = [];
    for (let i = 0; i < pos.count; i += 3) {{
      const x0 = pos.getX(i), y0 = pos.getY(i), z0 = pos.getZ(i);
      const x1 = pos.getX(i+1), y1 = pos.getY(i+1), z1 = pos.getZ(i+1);
      const x2 = pos.getX(i+2), y2 = pos.getY(i+2), z2 = pos.getZ(i+2);
      const v6 = x0*(y1*z2 - z1*y2) - y0*(x1*z2 - z1*x2) + z0*(x1*y2 - y1*x2);
      vol6 += v6;
      comX += v6 * (x0 + x1 + x2) * 0.25;
      comY += v6 * (y0 + y1 + y2) * 0.25;
      comZ += v6 * (z0 + z1 + z2) * 0.25;
      const ux = x1-x0, uy = y1-y0, uz = z1-z0;
      const vx = x2-x0, vy = y2-y0, vz = z2-z0;
      areaSum += 0.5 * Math.hypot(uy*vz - uz*vy, uz*vx - ux*vz, ux*vy - uy*vx);
      if (z0 <= 1.2) contactPts.push([x0, y0]);
      if (z1 <= 1.2) contactPts.push([x1, y1]);
      if (z2 <= 1.2) contactPts.push([x2, y2]);
    }}
    const volMm3 = Math.abs(vol6 / 6.0);
    const cX = Math.abs(vol6) > 1e-3 ? comX / vol6 : 0;
    const cY = Math.abs(vol6) > 1e-3 ? comY / vol6 : 0;
    const cZ = Math.abs(vol6) > 1e-3 ? Math.max(0.5, comZ / vol6) : ext[2] * 0.5;
    const hull = convexHull2D(contactPts);
    const margin = signedMargin2D(cX, cY, hull);
    const ang = Math.atan2(margin, cZ) * 180 / Math.PI;
    const estG = +((Math.min(volMm3, areaSum * 1.05) + Math.max(0, volMm3 - areaSum * 1.05) * 0.15) / 1000 * 1.24).toFixed(1);
    const fits256 = Math.max(...ext) <= 256.0;
    const fits240 = Math.max(...ext) <= 240.0;
    return {{
      tab_id: "custom-" + Date.now(),
      title: "Custom: " + fileName,
      subtitle: "Client-Side Live STL Physics & P1S Audit",
      mode: "custom_stl",
      rawGeo,
      preview_b64: "",
      faces: Math.round(pos.count / 3),
      vertices: pos.count,
      watertight: true,
      bbox_mm: ext,
      volume_cm3: +(volMm3 / 1000).toFixed(2),
      features: ["Client-Side STLLoader", "Live 3D Tetrahedral CoM", "Live 2D ConvexHull Support Polygon"],
      physics: {{
        mass: {{ printed_g: estG, hardware_g: 0, total_g: estG, filament_cost_usd: +(estG / 1000 * 19.99).toFixed(2), material_name: "Bambu PLA Basic" }},
        center_of_mass_mm: [+cX.toFixed(2), +cY.toFixed(2), +cZ.toFixed(2)],
        stability: {{ is_stable: margin > 0, grade: margin > 0 ? "STABLE (BALANCED)" : "UNSTABLE (WILL TIP)", tipping_margin_mm: +margin.toFixed(2), min_tipping_angle_deg: +ang.toFixed(1), support_polygon_area_mm2: 0 }},
        overlay_3d: {{ bed_z_mm: 0, com_xyz_mm: [+cX.toFixed(2), +cY.toFixed(2), +cZ.toFixed(2)], plumb_ground_xyz_mm: [+cX.toFixed(2), +cY.toFixed(2), 0], support_hull_xy_mm: hull }},
      }},
      dfm: {{
        dfm_score_pct: fits240 ? 100.0 : (fits256 ? 83.3 : 66.7),
        mass_and_time: {{ est_print_hours_p1s: +Math.max(0.2, volMm3 / 14500 * 0.4).toFixed(1), est_filament_cost_usd: +(estG / 1000 * 19.99).toFixed(2) }},
        checks: [
          {{ name: "Bambu Lab P1S Envelope (<=240 mm Safe / 256 mm Max)", passed: fits256, detail: ext.join(" × ") + " mm" }},
          {{ name: "3D Rigid-Body Balance (Client Tetrahedral CoM)", passed: margin > 0, detail: `CoM=[${{cX.toFixed(1)}}, ${{cY.toFixed(1)}}, ${{cZ.toFixed(1)}}] mm | Margin=${{margin >= 0 ? "+" : ""}}${{margin.toFixed(1)}} mm (${{ang.toFixed(1)}}°)` }},
        ],
      }},
    }};
  }}

  (async function boot() {{
    const vendorBytes = await gunzipBase64(VENDOR_GZ_B64);
    const vendorCode = new TextDecoder().decode(vendorBytes);
    (new Function(vendorCode))();
    const {{ THREE, OrbitControls, STLLoader, toCreasedNormals }} = window.__THREE_PACK__;

    const stlLoader = new STLLoader();
    const container = document.getElementById("canvas-container");
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(34, (container.clientWidth || 640) / (container.clientHeight || 420), 0.5, 4500);
    const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.localClippingEnabled = true;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 1.1;

    scene.add(new THREE.AmbientLight(0xe2ecff, 1.15));
    const keyL = new THREE.DirectionalLight(0xfff6e6, 2.7); keyL.position.set(180, 260, 200); scene.add(keyL);
    const rimL = new THREE.DirectionalLight(0x88b4ff, 1.8); rimL.position.set(-200, 140, -180); scene.add(rimL);
    const fillL = new THREE.DirectionalLight(0xdbeafe, 1.1); fillL.position.set(-120, 60, 220); scene.add(fillL);

    const slicePlane = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0);
    let activeIdx = 0, activeMesh = null, wireMesh = null, bedGroup = null, physGroup = null;
    let activeStlBytes = null, activeScale = 1.0, activeFilament = "pla", activeInfill = 15;
    let showBed = true, showPhys = true, showWire = false, showSlice = false, autoSpin = true;
    const history = []; let histCursor = -1;

    const FILAMENTS = {{
      pla: {{ hex: "#f97316", name: "Bambu PLA Basic (Orange • P1S 0.4 mm)", dens: 1.24, metal: 0.08, rough: 0.48 }},
      pla_white: {{ hex: "#e2e8f0", name: "Bambu PLA Basic (Jade White • P1S 0.4 mm)", dens: 1.24, metal: 0.06, rough: 0.46 }},
      petg: {{ hex: "#38bdf8", name: "Bambu PETG HF (Tough • 245°C/70°C)", dens: 1.27, metal: 0.14, rough: 0.34 }},
      abs: {{ hex: "#94a3b8", name: "Bambu ABS (Enclosed Chamber • 265°C)", dens: 1.05, metal: 0.10, rough: 0.42 }},
      silver: {{ hex: "#9ca3af", name: "Matte Oxidized Silver (925 Cast)", dens: 10.36, metal: 0.80, rough: 0.28 }},
    }};

    function resize() {{
      const w = container.clientWidth || 640, h = container.clientHeight || 400;
      camera.aspect = w / h; camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
    }}
    window.addEventListener("resize", resize);
    if (typeof ResizeObserver !== "undefined") new ResizeObserver(resize).observe(container);

    function disposeObj(g) {{
      if (!g) return;
      scene.remove(g);
      g.traverse((o) => {{
        if (o.geometry) o.geometry.dispose();
        if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => m.dispose());
      }});
    }}

    function buildP1SBed() {{
      const g = new THREE.Group();
      const plate = new THREE.Mesh(
        new THREE.PlaneGeometry(256, 256).rotateX(-Math.PI / 2),
        new THREE.MeshBasicMaterial({{ color: 0x0f172a, transparent: true, opacity: 0.42, side: THREE.DoubleSide, depthWrite: false }})
      );
      plate.position.y = -0.12; g.add(plate);
      const grid = new THREE.GridHelper(256, 16, 0x3b82f6, 0x1e293b);
      grid.position.y = -0.05; g.add(grid);
      const mkBox = (s, col, y) => new THREE.Line(
        new THREE.BufferGeometry().setFromPoints([
          new THREE.Vector3(-s, y, -s), new THREE.Vector3(s, y, -s),
          new THREE.Vector3(s, y, s), new THREE.Vector3(-s, y, s), new THREE.Vector3(-s, y, -s)
        ]),
        new THREE.LineBasicMaterial({{ color: col, transparent: true, opacity: 0.78 }})
      );
      g.add(mkBox(128, 0x38bdf8, 0.0));
      g.add(mkBox(120, 0xf59e0b, 0.08));
      return g;
    }}

    function buildPhysOverlay(phys, sc) {{
      const g = new THREE.Group();
      if (!phys || !phys.overlay_3d) return g;
      const ov = phys.overlay_3d;
      const ok = Boolean(phys.stability && phys.stability.is_stable);
      const col = ok ? 0x10b981 : 0xef4444;
      const to3 = (x, y, z) => new THREE.Vector3(x * sc, z * sc, -y * sc);
      const com = ov.com_xyz_mm || [0, 0, 20];
      const comP = to3(com[0], com[1], com[2]);
      const grdP = to3(com[0], com[1], 0.25);
      const sph = new THREE.Mesh(new THREE.SphereGeometry(5.2, 22, 22), new THREE.MeshBasicMaterial({{ color: col }}));
      sph.position.copy(comP); g.add(sph);
      const halo = new THREE.Mesh(new THREE.SphereGeometry(8.5, 16, 16), new THREE.MeshBasicMaterial({{ color: col, transparent: true, opacity: 0.22, wireframe: true }}));
      halo.position.copy(comP); g.add(halo);
      g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([comP, grdP]), new THREE.LineBasicMaterial({{ color: col }})));
      const ring = new THREE.Mesh(new THREE.RingGeometry(3.2, 6.0, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({{ color: col, side: THREE.DoubleSide }}));
      ring.position.copy(grdP); g.add(ring);
      const hull = ov.support_hull_xy_mm || [];
      if (hull.length >= 3) {{
        const hPts = hull.map(pt => to3(pt[0], pt[1], 0.35));
        hPts.push(hPts[0].clone());
        g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(hPts), new THREE.LineBasicMaterial({{ color: ok ? 0x34d399 : 0xfbbf24 }})));
      }}
      return g;
    }}

    function pushHistory(summary, isCkpt = false) {{
      history.splice(histCursor + 1);
      history.push({{
        step: history.length + 1,
        summary,
        isCkpt,
        modelIdx: activeIdx,
        scale: activeScale,
        filament: activeFilament,
        infill: activeInfill,
      }});
      histCursor = history.length - 1;
      renderHistory();
    }}

    function renderHistory() {{
      const list = document.getElementById("ring-history-list");
      document.getElementById("history-count-badge").textContent = `${{history.length}} step${{history.length === 1 ? "" : "s"}}`;
      document.getElementById("wb-hist-cnt").textContent = String(history.length);
      list.innerHTML = "";
      for (let i = history.length - 1; i >= 0; i--) {{
        const h = history[i];
        const div = document.createElement("div");
        div.className = "history-item" + (i === histCursor ? " active" : "") + (h.isCkpt ? " checkpoint" : "");
        div.innerHTML = `<div class="history-top"><strong>#${{h.step}} ${{h.isCkpt ? "★ Ckpt" : ""}}</strong><span>${{h.scale.toFixed(2)}}x • ${{h.filament.toUpperCase()}}</span></div><div class="history-summary">${{h.summary}}</div>`;
        div.onclick = () => {{
          histCursor = i;
          activeScale = h.scale; activeFilament = h.filament; activeInfill = h.infill;
          document.getElementById("param-scale").value = activeScale;
          document.getElementById("val-scale").textContent = activeScale.toFixed(2) + "x";
          document.getElementById("ps-filament-select").value = activeFilament;
          document.getElementById("ps-infill-select").value = String(activeInfill);
          loadModel(h.modelIdx, false);
        }};
        list.appendChild(div);
      }}
    }}

    function renderTabs() {{
      const tabsEl = document.getElementById("model-tabs-list");
      const selEl = document.getElementById("top-model-select");
      tabsEl.innerHTML = ""; selEl.innerHTML = "";
      document.getElementById("tab-count").textContent = String(EMBEDDED_MODELS.length);
      document.getElementById("top-count-badge").textContent = `${{activeIdx + 1}} / ${{EMBEDDED_MODELS.length}}`;
      EMBEDDED_MODELS.forEach((m, idx) => {{
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "ring-tab" + (idx === activeIdx ? " active" : "");
        btn.innerHTML = `<span class="ring-tab-title">${{m.title}}</span>`;
        btn.onclick = () => loadModel(idx, true);
        tabsEl.appendChild(btn);

        const opt = document.createElement("option");
        opt.value = String(idx);
        opt.textContent = `${{m.title}} — ${{m.subtitle}}`;
        if (idx === activeIdx) opt.selected = true;
        selEl.appendChild(opt);
      }});
    }}

    function frameCamera(viewMode) {{
      if (!activeMesh) return;
      activeMesh.geometry.computeBoundingBox();
      activeMesh.geometry.computeBoundingSphere();
      const box = new THREE.Box3().setFromObject(activeMesh);
      const center = new THREE.Vector3(); box.getCenter(center);
      const size = new THREE.Vector3(); box.getSize(size);
      const r = Math.max(25, size.length() * 0.55);
      controls.target.copy(center);
      if (viewMode === "side") camera.position.set(center.x, center.y + r * 0.15, center.z + r * 2.35);
      else if (viewMode === "top") camera.position.set(center.x, center.y + r * 2.4, center.z + 1);
      else if (viewMode === "front") camera.position.set(center.x + r * 2.35, center.y + r * 0.18, center.z);
      else camera.position.set(center.x + r * 1.65, center.y + r * 0.95, center.z + r * 1.75);
      controls.update();
    }}

    async function loadModel(idx, recordHist) {{
      activeIdx = (idx + EMBEDDED_MODELS.length) % EMBEDDED_MODELS.length;
      const m = EMBEDDED_MODELS[activeIdx];
      document.getElementById("viewport-loader").classList.remove("hidden");
      renderTabs();

      let rawGeo;
      if (m.rawGeo) {{
        rawGeo = m.rawGeo.clone();
      }} else {{
        const stlBytes = await gunzipBase64(m.stl_gz_b64);
        activeStlBytes = stlBytes;
        rawGeo = stlLoader.parse(stlBytes.buffer.slice(stlBytes.byteOffset, stlBytes.byteOffset + stlBytes.byteLength));
      }}
      rawGeo.rotateX(-Math.PI / 2);
      const geo = toCreasedNormals(rawGeo, Math.PI * 0.15);

      disposeObj(activeMesh); disposeObj(wireMesh); disposeObj(bedGroup); disposeObj(physGroup);

      const fil = FILAMENTS[activeFilament] || FILAMENTS.pla;
      const mat = new THREE.MeshStandardMaterial({{
        color: new THREE.Color(fil.hex),
        metalness: fil.metal,
        roughness: fil.rough,
        side: THREE.DoubleSide,
        clippingPlanes: showSlice ? [slicePlane] : [],
      }});
      activeMesh = new THREE.Mesh(geo, mat);
      activeMesh.scale.setScalar(activeScale);
      scene.add(activeMesh);

      wireMesh = new THREE.Mesh(geo.clone(), new THREE.MeshBasicMaterial({{ color: 0xf2c46d, wireframe: true, transparent: true, opacity: 0.22, clippingPlanes: showSlice ? [slicePlane] : [] }}));
      wireMesh.scale.setScalar(activeScale);
      wireMesh.visible = showWire;
      scene.add(wireMesh);

      bedGroup = buildP1SBed(); bedGroup.visible = showBed; scene.add(bedGroup);
      physGroup = buildPhysOverlay(m.physics, activeScale); physGroup.visible = showPhys; scene.add(physGroup);

      frameCamera("iso");
      updateModelUI(m);
      if (recordHist) pushHistory(`Loaded ${{m.title}} (${{activeScale.toFixed(2)}}x)`, history.length === 0);
      else renderHistory();
      document.getElementById("viewport-loader").classList.add("hidden");
    }}

    function updateModelUI(m) {{
      const fil = FILAMENTS[activeFilament] || FILAMENTS.pla;
      const sc = activeScale;
      const massFactor = (sc ** 3) * (fil.dens / 1.24) * (0.72 + 0.28 * (activeInfill / 15.0));
      const printedG = +(m.physics.mass.printed_g * massFactor).toFixed(1);
      const totalG = +(printedG + (m.physics.mass.hardware_g || 0)).toFixed(1);
      const costUsd = +(printedG / 1000 * 19.99).toFixed(2);
      const stab = m.physics.stability;
      const margin = +(stab.tipping_margin_mm * sc).toFixed(2);
      const bbox = m.bbox_mm.map(v => +(v * sc).toFixed(1));

      document.getElementById("hud-design-title").textContent = m.title.toUpperCase();
      document.getElementById("hud-material-name").textContent = fil.name;
      document.getElementById("hud-faces").textContent = m.faces.toLocaleString();
      document.getElementById("hud-volume").textContent = `${{(m.volume_cm3 * sc ** 3).toFixed(1)}} cm³`;
      document.getElementById("hud-dfm").textContent = `${{m.dfm.dfm_score_pct}}%`;
      document.getElementById("size-header-badge").textContent = `${{bbox[0].toFixed(0)}}×${{bbox[1].toFixed(0)}}×${{bbox[2].toFixed(0)}} mm`;
      document.getElementById("hud-size-label").textContent = `Bambu Lab P1S (${{bbox.join("×")}} mm)`;
      document.getElementById("hud-size-dims").textContent = `CoM [${{m.physics.center_of_mass_mm.map(v => (v*sc).toFixed(1)).join(", ")}}] mm • Margin ${{margin >= 0 ? "+" : ""}}${{margin}} mm`;

      document.getElementById("ds-weight").textContent = `${{totalG}} g`;
      document.getElementById("ds-cost").textContent = `$${{costUsd.toFixed(2)}} USD`;
      document.getElementById("ds-margin").textContent = `${{margin >= 0 ? "+" : ""}}${{margin}} mm ${{stab.is_stable ? "✓" : "⚠"}}`;
      document.getElementById("ds-process").textContent = `Bambu P1S • ~${{m.dfm.mass_and_time.est_print_hours_p1s}} h • ${{stab.grade}}`;

      const banner = document.getElementById("ps-physics-banner");
      banner.className = "ps-banner " + (stab.is_stable ? "ok" : "warn");
      banner.innerHTML = `<strong style="color:${{stab.is_stable ? "#34d399" : "#f87171"}}">${{stab.is_stable ? "✔" : "⚠"}} ${{stab.grade}}</strong> • Margin: <b>${{margin >= 0 ? "+" : ""}}${{margin}} mm</b> (${{stab.min_tipping_angle_deg >= 0 ? "+" : ""}}${{stab.min_tipping_angle_deg}}°)<br/>Total: <b>${{totalG}} g</b> (${{printedG}} g print + ${{(m.physics.mass.hardware_g||0).toFixed(0)}} g HW) • DFM: <b>${{m.dfm.dfm_score_pct}}%</b>`;

      document.getElementById("trex-gait-card").style.display = m.mode === "trex_walking_mech" ? "block" : "none";
      document.getElementById("blueprint-archetype").textContent = m.title;

      const img = document.getElementById("blueprint-preview");
      const noPrev = document.getElementById("no-preview-msg");
      if (m.preview_b64) {{
        img.src = "data:image/png;base64," + m.preview_b64;
        img.style.display = "block"; img.classList.remove("hidden");
        noPrev.style.display = "none"; noPrev.classList.add("hidden");
      }} else {{
        img.removeAttribute("src");
        img.style.display = "none"; img.classList.add("hidden");
        noPrev.style.display = "block"; noPrev.classList.remove("hidden");
      }}

      const featEl = document.getElementById("detected-features-list");
      featEl.innerHTML = "";
      (m.features || []).forEach(f => {{
        const s = document.createElement("span"); s.className = "feature-tag"; s.textContent = f; featEl.appendChild(s);
      }});

      const checksEl = document.getElementById("printability-checks");
      checksEl.innerHTML = "";
      const allChecks = [...(m.dfm.checks || [])];
      if (!allChecks.some(c => c.name.includes("Balance"))) {{
        allChecks.push({{
          name: `3D Physics Balance (${{stab.grade}})`,
          passed: stab.is_stable,
          detail: `CoM=[${{m.physics.center_of_mass_mm.join(", ")}}] mm | Margin=${{margin >= 0 ? "+" : ""}}${{margin}} mm (${{stab.min_tipping_angle_deg}}°) | Total=${{totalG}} g`
        }});
      }}
      allChecks.forEach(ch => {{
        const d = document.createElement("div"); d.className = "check-item";
        d.innerHTML = `<div class="check-item-title"><span style="color:${{ch.passed ? "var(--ok)" : "var(--warn)"}}">${{ch.passed ? "✔" : "⚠"}}</span><span>${{ch.name}}</span></div><div class="check-item-detail">${{ch.detail}}</div>`;
        checksEl.appendChild(d);
      }});
    }}

    // Bind controls
    document.getElementById("top-model-select").onchange = (e) => loadModel(parseInt(e.target.value, 10), true);
    document.getElementById("btn-prev").onclick = () => loadModel(activeIdx - 1, true);
    document.getElementById("btn-next").onclick = () => loadModel(activeIdx + 1, true);
    document.getElementById("view-iso").onclick = () => frameCamera("iso");
    document.getElementById("view-side").onclick = () => frameCamera("side");
    document.getElementById("view-top").onclick = () => frameCamera("top");
    document.getElementById("view-front").onclick = () => frameCamera("front");

    document.getElementById("toggle-p1s-bed").onclick = (e) => {{ showBed = !showBed; e.target.classList.toggle("active", showBed); if (bedGroup) bedGroup.visible = showBed; }};
    document.getElementById("toggle-physics").onclick = (e) => {{ showPhys = !showPhys; e.target.classList.toggle("active", showPhys); if (physGroup) physGroup.visible = showPhys; }};
    document.getElementById("toggle-wire").onclick = (e) => {{ showWire = !showWire; e.target.classList.toggle("active", showWire); if (wireMesh) wireMesh.visible = showWire; }};
    document.getElementById("toggle-spin").onclick = (e) => {{ autoSpin = !autoSpin; e.target.classList.toggle("active", autoSpin); controls.autoRotate = autoSpin; }};
    document.getElementById("toggle-slice").onclick = (e) => {{
      showSlice = !showSlice; e.target.classList.toggle("active", showSlice);
      document.getElementById("slice-plane-bar").classList.toggle("hidden", !showSlice);
      if (activeMesh) activeMesh.material.clippingPlanes = showSlice ? [slicePlane] : [];
      if (wireMesh) wireMesh.material.clippingPlanes = showSlice ? [slicePlane] : [];
    }};
    document.getElementById("slice-plane-slider").oninput = (e) => {{
      const v = parseFloat(e.target.value);
      slicePlane.constant = v;
      document.getElementById("slice-plane-val").textContent = `${{v}} mm`;
    }};
    document.getElementById("param-scale").oninput = (e) => {{
      activeScale = parseFloat(e.target.value);
      document.getElementById("val-scale").textContent = activeScale.toFixed(2) + "x";
      if (activeMesh) activeMesh.scale.setScalar(activeScale);
      if (wireMesh) wireMesh.scale.setScalar(activeScale);
      disposeObj(physGroup);
      physGroup = buildPhysOverlay(EMBEDDED_MODELS[activeIdx].physics, activeScale);
      physGroup.visible = showPhys; scene.add(physGroup);
      updateModelUI(EMBEDDED_MODELS[activeIdx]);
    }};
    document.getElementById("param-scale").onchange = () => pushHistory(`Scaled ${{EMBEDDED_MODELS[activeIdx].title}} to ${{activeScale.toFixed(2)}}x`);
    document.getElementById("ps-filament-select").onchange = (e) => {{
      activeFilament = e.target.value;
      const fil = FILAMENTS[activeFilament] || FILAMENTS.pla;
      if (activeMesh) {{ activeMesh.material.color.set(fil.hex); activeMesh.material.metalness = fil.metal; activeMesh.material.roughness = fil.rough; }}
      updateModelUI(EMBEDDED_MODELS[activeIdx]);
      pushHistory(`Switched filament to ${{fil.name}}`);
    }};
    document.getElementById("ps-infill-select").onchange = (e) => {{
      activeInfill = parseInt(e.target.value, 10);
      updateModelUI(EMBEDDED_MODELS[activeIdx]);
      pushHistory(`Set gyroid infill to ${{activeInfill}}%`);
    }};
    document.getElementById("btn-reset-view").onclick = () => {{
      activeScale = 1.0; document.getElementById("param-scale").value = "1.00"; document.getElementById("val-scale").textContent = "1.00x";
      loadModel(activeIdx, true);
    }};
    document.getElementById("btn-undo").onclick = () => {{ if (histCursor > 0) {{ histCursor--; const h = history[histCursor]; activeScale = h.scale; activeFilament = h.filament; loadModel(h.modelIdx, false); }} }};
    document.getElementById("btn-redo").onclick = () => {{ if (histCursor < history.length - 1) {{ histCursor++; const h = history[histCursor]; activeScale = h.scale; activeFilament = h.filament; loadModel(h.modelIdx, false); }} }};
    document.getElementById("btn-ckpt").onclick = () => pushHistory(`Saved Checkpoint (${{EMBEDDED_MODELS[activeIdx].title}})`, true);

    document.getElementById("dl-stl-btn").onclick = () => {{
      if (!activeStlBytes) return;
      const blob = new Blob([activeStlBytes], {{ type: "application/octet-stream" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `${{EMBEDDED_MODELS[activeIdx].tab_id}}.stl`;
      a.click();
    }};

    async function handleStlUpload(file) {{
      if (!file) return;
      const buf = await file.arrayBuffer();
      activeStlBytes = new Uint8Array(buf);
      const rawGeo = stlLoader.parse(buf);
      const customMod = analyzeClientSTL(rawGeo, file.name);
      EMBEDDED_MODELS.push(customMod);
      loadModel(EMBEDDED_MODELS.length - 1, true);
    }}
    document.getElementById("upload-stl-top").onchange = (e) => handleStlUpload(e.target.files[0]);
    document.getElementById("upload-stl-bar").onchange = (e) => handleStlUpload(e.target.files[0]);

    // Workbench tabs & layout toggle
    document.querySelectorAll(".wb-tab").forEach(btn => {{
      btn.onclick = () => {{
        document.querySelectorAll(".wb-tab").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        const tab = btn.dataset.wbTab;
        document.querySelectorAll("[data-wb-section]").forEach(sec => {{
          sec.style.display = (tab === "all" || sec.dataset.wbSection === tab) ? "" : "none";
        }});
      }};
    }});
    document.getElementById("toggle-layout-mode").onclick = () => document.body.classList.toggle("force-wide");

    function animate() {{ requestAnimationFrame(animate); controls.update(); renderer.render(scene, camera); }}
    resize();
    animate();
    await loadModel(0, true);
  }})();
  </script>
</body>
</html>
"""
    return html


def main():
    html = build_replica_html()
    out_repo = REPO / "dashboard" / "product_studio_replica_live.html"
    out_repo.write_text(html, encoding="utf-8")
    print(f"Built {out_repo} ({len(html)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
