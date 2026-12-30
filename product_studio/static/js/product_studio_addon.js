/**
 * 3D Product Studio Add-On (`static/js/product_studio_addon.js`)
 *
 * Keeps the exact `3d_ring_creator` UI, CSS, SQLite tabs, history, undo/redo, checkpoints,
 * and pinned Three.js WebGL viewport 100% intact while cleanly adding:
 *   1. Three.js Bambu Lab P1S 256×256 mm Build Plate Grid + 240 mm Safe Margin Frame
 *   2. Three.js 3D Rigid-Body Physics Overlay (CoM sphere, plumb line, ConvexHull support polygon)
 *   3. Compact Product Controls Panel (Plate switcher, Filament/Walls/Infill, Scale, Auto-Orient,
 *      T-Rex articulation sliders, 8-Phase Gait Stability Sweep, and Universal .STL/.OBJ/.3MF upload)
 *   4. Smart visibility toggle so Product tabs show Product controls while Ring tabs show Ring controls
 */
(function () {
  "use strict";

  const PRODUCT_MODES = new Set([
    "trex_walking_mech",
    "rc_engine_hoist",
    "dx8_stand",
    "techdeck_obstacles",
    "rc_crawler_garage",
    "custom_stl_studio",
  ]);

  const WALK_FRAME_COUNT = 24;
  const WALK_MODE_HZ = { walk: 1.5, run: 2.4 };
  const WALK_SPEED_STEPS = [0.5, 1.0, 1.5];

  const addonState = {
    showP1SBed: true,
    showPhysicsOverlay: true,
    showHardwareOverlay: true,
    walking3D: false,
    walkMode: "walk",
    walkFrameMode: null,
    walkFrames: [],
    walkFrameScale: null,
    origGeometry: null,
    walkMesh: null,
    walkRafId: null,
    walkLastFrameTs: 0,
    walkSpeed: 1.0,
    walkIdx: 0,
    p1sBedGroup: null,
    physicsGroup: null,
    hardwareGroup: null,
    lastBuild: null,
  };

  function parseBinaryStlToBufferGeo(THREE, arrayBuffer) {
    const dv = new DataView(arrayBuffer);
    const triCount = dv.getUint32(80, true);
    const positions = new Float32Array(triCount * 9);
    let off = 84;
    for (let i = 0; i < triCount; i++) {
      // Skip 12-byte normal, read 3 vertices (CAD x,y,z -> Three x,z,-y)
      off += 12;
      for (let v = 0; v < 3; v++) {
        const x = dv.getFloat32(off, true);
        const y = dv.getFloat32(off + 4, true);
        const z = dv.getFloat32(off + 8, true);
        off += 12;
        const j = i * 9 + v * 3;
        positions[j] = x;
        positions[j + 1] = z;
        positions[j + 2] = -y;
      }
      off += 2; // attribute byte count
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geo.computeVertexNormals();
    return geo;
  }

  function findMainProductMesh(scene) {
    let best = null;
    let bestCount = 0;
    scene.traverse((obj) => {
      if (!obj.isMesh || !obj.geometry || !obj.geometry.attributes || !obj.geometry.attributes.position) return;
      if (obj.parent && String(obj.parent.name || "").endsWith("_overlay")) return;
      const cnt = obj.geometry.attributes.position.count;
      if (cnt > bestCount) { bestCount = cnt; best = obj; }
    });
    return best;
  }

  function stopAndDisposeWalk3D() {
    addonState.walking3D = false;
    if (addonState.walkRafId !== null) {
      cancelAnimationFrame(addonState.walkRafId);
      addonState.walkRafId = null;
    }
    addonState.walkLastFrameTs = 0;
    const ctx = window.__STUDIO_THREE__;
    if (addonState.origGeometry && addonState.walkMesh) {
      addonState.walkMesh.geometry = addonState.origGeometry;
      if (ctx && ctx.renderer && ctx.scene && ctx.camera) ctx.renderer.render(ctx.scene, ctx.camera);
    }
    addonState.origGeometry = null;
    addonState.walkMesh = null;
    addonState.walkFrames.forEach((g) => {
      if (g && typeof g.dispose === "function") g.dispose();
    });
    addonState.walkFrames = [];
    addonState.walkFrameScale = null;
    addonState.walkFrameMode = null;
    addonState.walkIdx = 0;
    const btn = document.getElementById("toggle-walk-3d-btn");
    if (btn) {
      btn.textContent = addonState.walkMode === "run" ? "🏃 Run 3D" : "🚶 Walk 3D";
      btn.classList.remove("active");
    }
  }

  async function toggleWalk3D(btn) {
    const ctx = window.__STUDIO_THREE__;
    if (!ctx || !ctx.THREE || !ctx.scene) return;
    const { THREE, scene, renderer, camera } = ctx;

    if (addonState.walking3D) {
      addonState.walking3D = false;
      if (addonState.walkRafId !== null) {
        cancelAnimationFrame(addonState.walkRafId);
        addonState.walkRafId = null;
      }
      addonState.walkLastFrameTs = 0;
      btn.textContent = addonState.walkMode === "run" ? "🏃 Run 3D" : "🚶 Walk 3D";
      btn.classList.remove("active");
      return;
    }

    const activeScale = Number(
      (addonState.lastBuild && addonState.lastBuild.parameters && (addonState.lastBuild.parameters.product_scale || addonState.lastBuild.parameters.scale)) || 1.0
    );
    const activeMode = addonState.walkMode === "run" ? "run" : "walk";
    if (
      (addonState.walkFrameScale !== null && Math.abs(addonState.walkFrameScale - activeScale) > 0.01) ||
      (addonState.walkFrameMode !== null && addonState.walkFrameMode !== activeMode)
    ) {
      stopAndDisposeWalk3D();
    }

    addonState.walking3D = true;
    btn.classList.add("active");
    const mainMesh = findMainProductMesh(scene);
    if (!mainMesh) { btn.textContent = activeMode === "run" ? "🏃 Run 3D" : "🚶 Walk 3D"; btn.classList.remove("active"); addonState.walking3D = false; return; }
    if (!addonState.origGeometry) {
      addonState.origGeometry = mainMesh.geometry;
      addonState.walkMesh = mainMesh;
    }

    if (addonState.walkFrames.length < WALK_FRAME_COUNT) {
      const fetchFn = ctx.sidecarFetch ? ctx.sidecarFetch : window.fetch.bind(window);
      for (let k = addonState.walkFrames.length; k < WALK_FRAME_COUNT; k++) {
        if (!addonState.walking3D || addonState.walkMode !== activeMode) return;
        btn.textContent = `${activeMode === "run" ? "Run" : "Walk"} ${k + 1}/${WALK_FRAME_COUNT}…`;
        const resp = await fetchFn(`/api/trex_pose_stl?phase=${(k / WALK_FRAME_COUNT).toFixed(4)}&scale=${activeScale.toFixed(3)}&mode=${activeMode}`);
        if (!resp.ok) throw new Error("HTTP " + resp.status);
        const buf = await resp.arrayBuffer();
        if (!addonState.walking3D || addonState.walkMode !== activeMode) return;
        addonState.walkFrames[k] = parseBinaryStlToBufferGeo(THREE, buf);
      }
      addonState.walkFrameScale = activeScale;
      addonState.walkFrameMode = activeMode;
    }

    if (!addonState.walking3D || addonState.walkMode !== activeMode) return;
    btn.textContent = "⏸ Pause 3D";
    if (addonState.walkRafId !== null) {
      cancelAnimationFrame(addonState.walkRafId);
      addonState.walkRafId = null;
    }
    addonState.walkLastFrameTs = 0;

    const stepWalk3D = (now) => {
      if (!addonState.walking3D) {
        addonState.walkRafId = null;
        return;
      }
      const modeHz = WALK_MODE_HZ[addonState.walkMode] || 1.5;
      const frameIntervalMs = 1000.0 / (WALK_FRAME_COUNT * modeHz * addonState.walkSpeed);
      if (addonState.walkLastFrameTs === 0 || (now - addonState.walkLastFrameTs) >= frameIntervalMs) {
        if (addonState.walkLastFrameTs === 0 || (now - addonState.walkLastFrameTs) > frameIntervalMs * 4) {
          addonState.walkLastFrameTs = now;
        } else {
          addonState.walkLastFrameTs += frameIntervalMs;
        }
        const geo = addonState.walkFrames[addonState.walkIdx % addonState.walkFrames.length];
        addonState.walkIdx = (addonState.walkIdx + 1) % addonState.walkFrames.length;
        if (geo && addonState.walkMesh) {
          addonState.walkMesh.geometry = geo;
          if (renderer && scene && camera) renderer.render(scene, camera);
        }
      }
      addonState.walkRafId = requestAnimationFrame(stepWalk3D);
    };
    addonState.walkRafId = requestAnimationFrame(stepWalk3D);
  }

  function disposeGroup(group, scene) {
    if (!group) return;
    if (scene) scene.remove(group);
    group.traverse((obj) => {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) {
        if (Array.isArray(obj.material)) obj.material.forEach((m) => m.dispose());
        else obj.material.dispose();
      }
    });
  }

  function buildP1SBedOverlay(THREE, bedY) {
    const group = new THREE.Group();
    group.name = "p1s_bed_overlay";

    // Subtle dark PEI plate surface (256x256 mm)
    const plateGeo = new THREE.PlaneGeometry(256, 256);
    plateGeo.rotateX(-Math.PI / 2);
    const plateMat = new THREE.MeshBasicMaterial({
      color: 0x0f172a,
      transparent: true,
      opacity: 0.42,
      side: THREE.DoubleSide,
      depthWrite: false,
    });
    const plateMesh = new THREE.Mesh(plateGeo, plateMat);
    plateMesh.position.y = bedY - 0.12;
    group.add(plateMesh);

    // 16x16 grid (16 mm squares across 256 mm)
    const grid = new THREE.GridHelper(256, 16, 0x3b82f6, 0x1e293b);
    grid.position.y = bedY - 0.05;
    group.add(grid);

    // 256 mm hard envelope border (cyan)
    const hardPts = [
      new THREE.Vector3(-128, bedY, -128),
      new THREE.Vector3(128, bedY, -128),
      new THREE.Vector3(128, bedY, 128),
      new THREE.Vector3(-128, bedY, 128),
      new THREE.Vector3(-128, bedY, -128),
    ];
    const hardGeo = new THREE.BufferGeometry().setFromPoints(hardPts);
    const hardMat = new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.75 });
    group.add(new THREE.Line(hardGeo, hardMat));

    // 240 mm safe brim/purge border (amber)
    const safePts = [
      new THREE.Vector3(-120, bedY + 0.05, -120),
      new THREE.Vector3(120, bedY + 0.05, -120),
      new THREE.Vector3(120, bedY + 0.05, 120),
      new THREE.Vector3(-120, bedY + 0.05, 120),
      new THREE.Vector3(-120, bedY + 0.05, -120),
    ];
    const safeGeo = new THREE.BufferGeometry().setFromPoints(safePts);
    const safeMat = new THREE.LineBasicMaterial({ color: 0xf59e0b, transparent: true, opacity: 0.65 });
    group.add(new THREE.Line(safeGeo, safeMat));

    return group;
  }

  function buildPhysicsOverlay(THREE, physics) {
    const group = new THREE.Group();
    group.name = "physics_stability_overlay";
    if (!physics || !physics.overlay_3d) return group;

    const ov = physics.overlay_3d;
    const isStable = Boolean(physics.stability && physics.stability.is_stable);
    const accentHex = isStable ? 0x10b981 : 0xef4444;

    // Remember CAD (x, y, z) -> rotateX(-PI/2) -> Three.js (x, z, -y)
    const toThree = (cx, cy, cz) => new THREE.Vector3(cx, cz, -cy);

    const com = ov.com_xyz_mm || [0, 0, 10];
    const plumb = ov.plumb_ground_xyz_mm || [com[0], com[1], ov.bed_z_mm || 0];
    const bedZ = Number(ov.bed_z_mm || 0);

    const comPos = toThree(com[0], com[1], com[2]);
    const groundPos = toThree(plumb[0], plumb[1], bedZ + 0.25);

    // 1. Center of Mass Glowing Sphere + Outer Halo Ring
    const comSphere = new THREE.Mesh(
      new THREE.SphereGeometry(5.5, 24, 24),
      new THREE.MeshBasicMaterial({ color: accentHex })
    );
    comSphere.position.copy(comPos);
    group.add(comSphere);

    const halo = new THREE.Mesh(
      new THREE.SphereGeometry(9.0, 20, 20),
      new THREE.MeshBasicMaterial({ color: accentHex, transparent: true, opacity: 0.22, wireframe: true })
    );
    halo.position.copy(comPos);
    group.add(halo);

    // 2. Vertical Gravity Plumb Line from CoM to Build Plate
    const plumbGeo = new THREE.BufferGeometry().setFromPoints([comPos, groundPos]);
    const plumbMat = new THREE.LineBasicMaterial({ color: accentHex });
    group.add(new THREE.Line(plumbGeo, plumbMat));

    // 3. Ground Projection Target Ring at Plumb Point
    const targetGeo = new THREE.RingGeometry(3.2, 6.0, 32);
    targetGeo.rotateX(-Math.PI / 2);
    const targetMesh = new THREE.Mesh(
      targetGeo,
      new THREE.MeshBasicMaterial({ color: accentHex, side: THREE.DoubleSide })
    );
    targetMesh.position.copy(groundPos);
    group.add(targetMesh);

    // 4. ConvexHull Ground Support Polygon Loop
    const hull = ov.support_hull_xy_mm || [];
    if (hull.length >= 3) {
      const hPts = hull.map((pt) => toThree(pt[0], pt[1], bedZ + 0.35));
      hPts.push(hPts[0].clone());
      const hullGeo = new THREE.BufferGeometry().setFromPoints(hPts);
      const hullMat = new THREE.LineBasicMaterial({ color: isStable ? 0x34d399 : 0xfbbf24 });
      group.add(new THREE.Line(hullGeo, hullMat));
    }

    return group;
  }

  function buildHardwareOverlay(THREE, physics) {
    const group = new THREE.Group();
    group.name = "trex_3d_hardware_overlay";
    const items = (physics && physics.mass && Array.isArray(physics.mass.hardware_breakdown))
      ? physics.mass.hardware_breakdown
      : (physics && Array.isArray(physics.hardware_masses) ? physics.hardware_masses : []);
    if (!items.length) return group;

    const toThree = (cx, cy, cz) => new THREE.Vector3(cx, cz, -cy);

    items.forEach((hw) => {
      const name = String(hw.name || "");
      const pos = Array.isArray(hw.pos_mm) ? hw.pos_mm : [0, 0, 20];
      const p = toThree(pos[0], pos[1], pos[2]);

      let mesh;
      if (name.includes("DS3218MG")) {
        // 40.0 x 20.5 x 40.5 mm (CAD X, Y, Z -> Three X, Z, Y)
        mesh = new THREE.Mesh(
          new THREE.BoxGeometry(40.0, 40.5, 20.5),
          new THREE.MeshStandardMaterial({ color: 0x2563eb, metalness: 0.35, roughness: 0.45, transparent: true, opacity: 0.88 })
        );
      } else if (name.includes("MG996R")) {
        mesh = new THREE.Mesh(
          new THREE.BoxGeometry(40.7, 42.9, 19.7),
          new THREE.MeshStandardMaterial({ color: 0x1d4ed8, metalness: 0.35, roughness: 0.45, transparent: true, opacity: 0.88 })
        );
      } else if (name.includes("MG90S")) {
        mesh = new THREE.Mesh(
          new THREE.BoxGeometry(22.8, 28.5, 12.2),
          new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.3, roughness: 0.4, transparent: true, opacity: 0.90 })
        );
      } else if (name.includes("LiPo")) {
        mesh = new THREE.Mesh(
          new THREE.BoxGeometry(72.0, 18.0, 35.0),
          new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.25, roughness: 0.6, transparent: true, opacity: 0.90 })
        );
      } else if (name.includes("UBEC") || name.includes("Rx")) {
        const g = new THREE.Group();
        const box = new THREE.Mesh(
          new THREE.BoxGeometry(34.0, 12.0, 24.0),
          new THREE.MeshStandardMaterial({ color: 0x15803d, metalness: 0.2, roughness: 0.55, transparent: true, opacity: 0.92 })
        );
        g.add(box);
        const led = new THREE.Mesh(
          new THREE.SphereGeometry(2.6, 12, 12),
          new THREE.MeshBasicMaterial({ color: 0x4ade80 })
        );
        led.position.set(12, 7, 8);
        g.add(led);
        g.position.copy(p);
        group.add(g);
        return;
      } else if (name.includes("608ZZ") || name.includes("Bearing")) {
        const g = new THREE.Group();
        [-38, 38].forEach((sideY) => {
          const ring = new THREE.Mesh(
            new THREE.TorusGeometry(9.0, 3.0, 12, 24),
            new THREE.MeshStandardMaterial({ color: 0xe2e8f0, metalness: 0.85, roughness: 0.2 })
          );
          ring.position.set(0, 0, -sideY);
          g.add(ring);
        });
        g.position.copy(p);
        group.add(g);
        return;
      } else {
        mesh = new THREE.Mesh(
          new THREE.BoxGeometry(16, 16, 16),
          new THREE.MeshStandardMaterial({ color: 0x94a3b8, transparent: true, opacity: 0.8 })
        );
      }
      mesh.position.copy(p);
      group.add(mesh);
    });
    return group;
  }

  function updateThreeOverlays(buildReport) {
    const ctx = window.__STUDIO_THREE__;
    if (!ctx || !ctx.scene || !ctx.THREE) return;
    const { THREE, scene, renderer, camera } = ctx;

    disposeGroup(addonState.p1sBedGroup, scene);
    disposeGroup(addonState.physicsGroup, scene);
    disposeGroup(addonState.hardwareGroup, scene);
    addonState.p1sBedGroup = null;
    addonState.physicsGroup = null;
    addonState.hardwareGroup = null;

    const isProd = Boolean(buildReport && (buildReport.is_product_mode || buildReport.physics));
    if (!isProd) {
      if (renderer && scene && camera) renderer.render(scene, camera);
      return;
    }

    const bedZ = (buildReport.physics && buildReport.physics.overlay_3d && buildReport.physics.overlay_3d.bed_z_mm) || 0;
    addonState.p1sBedGroup = buildP1SBedOverlay(THREE, bedZ);
    addonState.p1sBedGroup.visible = addonState.showP1SBed;
    scene.add(addonState.p1sBedGroup);

    addonState.physicsGroup = buildPhysicsOverlay(THREE, buildReport.physics);
    addonState.physicsGroup.visible = addonState.showPhysicsOverlay;
    scene.add(addonState.physicsGroup);

    addonState.hardwareGroup = buildHardwareOverlay(THREE, buildReport.physics);
    addonState.hardwareGroup.visible = addonState.showHardwareOverlay;
    scene.add(addonState.hardwareGroup);

    if (renderer && scene && camera) renderer.render(scene, camera);
  }

  function ensureProductControlsPanel() {
    let panel = document.getElementById("product-studio-controls-card");
    if (panel) return panel;

    const slidersSection = document.getElementById("section-sliders");
    if (!slidersSection) return null;

    panel = document.createElement("div");
    panel.id = "product-studio-controls-card";
    panel.style.cssText = [
      "margin: 8px 0 10px 0",
      "padding: 10px",
      "border-radius: 8px",
      "background: rgba(15, 23, 42, 0.72)",
      "border: 1px solid rgba(56, 189, 248, 0.30)",
    ].join(";");

    panel.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <strong style="font-size:11px;letter-spacing:0.06em;color:#38bdf8;">🦖 BAMBU LAB P1S &amp; PHYSICS CONTROLS</strong>
        <label class="btn-small" style="cursor:pointer;font-size:10px;padding:3px 7px;" title="Upload any .STL, .OBJ, or .3MF file to inspect & physics-audit">
          ⬆ Upload STL/3MF
          <input type="file" id="ps-upload-mesh-input" accept=".stl,.obj,.3mf" hidden />
        </label>
      </div>

      <div id="ps-physics-banner" style="font-size:11px;padding:6px 8px;border-radius:6px;margin-bottom:8px;background:rgba(16,185,129,0.12);border:1px solid rgba(16,185,129,0.35);line-height:1.4;">
        Physics loading...
      </div>

      <div class="control-row" style="margin-bottom:6px;">
        <label for="ps-plate-select" style="font-size:11px;">Build Plate / View Mode</label>
        <select id="ps-plate-select" class="compact-select" style="width:100%;"></select>
      </div>

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:6px;">
        <div class="control-row" style="margin:0;">
          <label for="ps-filament-select" style="font-size:10px;">P1S Filament</label>
          <select id="ps-filament-select" class="compact-select" style="width:100%;">
            <option value="pla">PLA Orange (On Hand)</option>
            <option value="pla_white">PLA White (On Hand)</option>
            <option value="petg">PETG HF (Tough)</option>
            <option value="abs">ABS (High-Temp)</option>
            <option value="asa">ASA (UV Outdoor)</option>
            <option value="tpu">TPU 95A (Flex)</option>
          </select>
        </div>
        <div class="control-row" style="margin:0;">
          <label for="ps-walls-select" style="font-size:10px;">Shell Walls / Infill</label>
          <div style="display:flex;gap:4px;">
            <select id="ps-walls-select" class="compact-select" style="width:46%;">
              <option value="2">2w</option>
              <option value="3" selected>3w</option>
              <option value="4">4w</option>
              <option value="5">5w</option>
            </select>
            <select id="ps-infill-select" class="compact-select" style="width:54%;">
              <option value="8">8%</option>
              <option value="15" selected>15%</option>
              <option value="20">20%</option>
              <option value="30">30%</option>
              <option value="100">100%</option>
            </select>
          </div>
        </div>
      </div>

      <div class="slider-group" style="margin-bottom:6px;">
        <div class="slider-label">
          <span>Overall Scale (P1S Fit)</span>
          <span style="display:inline-flex;align-items:center;gap:5px;">
            <strong id="ps-val-scale">1.00x</strong>
            <button type="button" class="btn-small" id="ps-btn-scale-reset" style="font-size:10px;padding:1px 6px;" title="Reset overall scale to 1.00× default">1.0× Reset</button>
          </span>
        </div>
        <input type="range" id="ps-scale-slider" min="0.50" max="1.60" step="0.05" value="1.00" />
      </div>

      <div id="ps-trex-sliders" style="margin-top:6px;padding-top:6px;border-top:1px dashed rgba(148,163,184,0.22);">
        <div class="slider-group" style="margin-bottom:5px;">
          <div class="slider-label"><span>Walk Gait Phase (Bipedal Stride)</span><strong id="ps-val-gait">0.12</strong></div>
          <input type="range" id="ps-gait-slider" min="0.00" max="0.95" step="0.05" value="0.12" />
        </div>
        <div class="slider-group" style="margin-bottom:5px;">
          <div class="slider-label"><span>Hinged Jaw Opening Angle</span><strong id="ps-val-jaw">24°</strong></div>
          <input type="range" id="ps-jaw-slider" min="0" max="42" step="2" value="24" />
        </div>
        <div class="slider-group" style="margin-bottom:5px;">
          <div class="slider-label"><span>TR-01 Skull Width Ratio</span><strong id="ps-val-skull">63%</strong></div>
          <input type="range" id="ps-skull-slider" min="0.56" max="0.70" step="0.01" value="0.63" />
        </div>
        <div class="slider-group" style="margin-bottom:5px;">
          <div class="slider-label"><span>Foot Support Width Scale</span><strong id="ps-val-foot">1.00x</strong></div>
          <input type="range" id="ps-foot-slider" min="0.85" max="1.25" step="0.05" value="1.00" />
        </div>
        <div style="display:flex;gap:6px;margin-top:6px;">
          <button type="button" class="btn-small" id="ps-btn-gait-sweep" style="flex:1;">⚖ Run 8-Phase Physics Sweep</button>
        </div>
        <div id="ps-sweep-output" style="font-size:10px;margin-top:5px;color:#cbd5e1;display:none;"></div>
      </div>

      <div style="display:flex;gap:6px;margin-top:8px;">
        <button type="button" class="ring-tab-action-btn primary" id="ps-btn-apply" style="flex:1;justify-content:center;">↻ Rebuild &amp; Recompute Physics</button>
        <button type="button" class="ring-tab-action-btn" id="ps-btn-autoorient" title="Rotate part into the 6-axis cardinal orientation with minimal >45° overhangs & max bed contact">🧭 Auto-Orient</button>
      </div>
    `;

    // Insert right after the generator-mode-select row
    const modeSel = document.getElementById("generator-mode-select");
    const modeRow = modeSel ? modeSel.closest(".control-row") : null;
    if (modeRow && modeRow.parentNode) {
      modeRow.parentNode.insertBefore(panel, modeRow.nextSibling);
    } else {
      slidersSection.appendChild(panel);
    }

    wireProductPanelEvents(panel);
    return panel;
  }

  async function triggerProductRebuild(extraParams, reason) {
    const ctx = window.__STUDIO_THREE__;
    const curParams = Object.assign({}, (ctx && ctx.appState && ctx.appState.parameters) || {}, extraParams || {});
    const fetchFn = (ctx && ctx.sidecarFetch) ? ctx.sidecarFetch : window.fetch.bind(window);
    const loader = document.getElementById("viewport-loader");
    const ltext = document.getElementById("loader-text");
    if (ltext) ltext.textContent = "Computing Watertight 3D Mesh + Rigid-Body Physics...";
    if (loader) loader.classList.remove("hidden");
    try {
      const resp = await fetchFn("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          parameters: curParams,
          reason: reason || "Product Studio physics parameter update",
          source: "slider",
        }),
      });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const data = await resp.json();
      const build = data && data.build;
      if (build) {
        // Immediate in-place UI + overlay update; studio.bundle.js's 1.5s /api/state poller
        // automatically detects the incremented revision and runs syncUIWithBuild + loadRingMeshFromBuild
        // (refreshing ringMesh, wireMesh, history, checks, and dispatching studio:buildLoaded).
        stopAndDisposeWalk3D();
        syncProductUI(build);
        updateThreeOverlays(build);
        if (ctx && ctx.THREE && ctx.ringMesh && build.exports && build.exports.stl) {
          try {
            const stlResp = await fetchFn(build.exports.stl);
            if (stlResp.ok) {
              const stlBuf = await stlResp.arrayBuffer();
              const newGeo = parseBinaryStlToBufferGeo(ctx.THREE, stlBuf);
              const oldGeo = ctx.ringMesh.geometry;
              ctx.ringMesh.geometry = newGeo;
              if (oldGeo && typeof oldGeo.dispose === "function") oldGeo.dispose();
              if (ctx.wireMesh) {
                const oldWire = ctx.wireMesh.geometry;
                ctx.wireMesh.geometry = newGeo.clone();
                if (oldWire && typeof oldWire.dispose === "function") oldWire.dispose();
              }
              if (ctx.renderer && ctx.scene && ctx.camera) {
                ctx.renderer.render(ctx.scene, ctx.camera);
              }
            }
          } catch (meshErr) {
            console.warn("In-place STL swap deferred to poller:", meshErr);
          }
        }
      }
      if (loader) loader.classList.add("hidden");
    } catch (err) {
      console.error("Product rebuild error:", err);
      if (loader) loader.classList.add("hidden");
    }
  }

  function wireProductPanelEvents(panel) {
    const bindSlider = (id, valId, fmt) => {
      const el = panel.querySelector("#" + id);
      const vel = panel.querySelector("#" + valId);
      if (el && vel) {
        el.addEventListener("input", () => {
          vel.textContent = fmt(el.value);
        });
      }
    };
    bindSlider("ps-scale-slider", "ps-val-scale", (v) => Number(v).toFixed(2) + "x");
    bindSlider("ps-gait-slider", "ps-val-gait", (v) => Number(v).toFixed(2));
    bindSlider("ps-jaw-slider", "ps-val-jaw", (v) => Number(v).toFixed(0) + "°");
    bindSlider("ps-skull-slider", "ps-val-skull", (v) => Math.round(Number(v) * 100) + "%");
    bindSlider("ps-foot-slider", "ps-val-foot", (v) => Number(v).toFixed(2) + "x");

    const collectParams = (autoOrient) => ({
      product_plate: panel.querySelector("#ps-plate-select").value || "assembled",
      filament_type: panel.querySelector("#ps-filament-select").value || "pla",
      walls_count: parseInt(panel.querySelector("#ps-walls-select").value || "3", 10),
      infill_pct: parseFloat(panel.querySelector("#ps-infill-select").value || "15"),
      product_scale: parseFloat(panel.querySelector("#ps-scale-slider").value || "1.0"),
      gait_phase: parseFloat(panel.querySelector("#ps-gait-slider").value || "0.12"),
      jaw_open_deg: parseFloat(panel.querySelector("#ps-jaw-slider").value || "24"),
      skull_width_ratio: parseFloat(panel.querySelector("#ps-skull-slider").value || "0.63"),
      foot_width_scale: parseFloat(panel.querySelector("#ps-foot-slider").value || "1.0"),
      auto_orient_best: Boolean(autoOrient),
    });

    panel.querySelector("#ps-btn-apply").addEventListener("click", () => {
      triggerProductRebuild(collectParams(false), "Updated Bambu P1S Product & Physics parameters");
    });

    panel.querySelector("#ps-btn-autoorient").addEventListener("click", () => {
      triggerProductRebuild(collectParams(true), "Applied 6-Axis P1S Auto-Orientation Optimizer");
    });

    const scaleResetBtn = panel.querySelector("#ps-btn-scale-reset");
    if (scaleResetBtn) {
      scaleResetBtn.addEventListener("click", () => {
        const sEl = panel.querySelector("#ps-scale-slider");
        const vEl = panel.querySelector("#ps-val-scale");
        if (sEl) sEl.value = "1.00";
        if (vEl) vEl.textContent = "1.00x";
        triggerProductRebuild(
          Object.assign(collectParams(false), { product_scale: 1.0 }),
          "Reset product scale to 1.0× default"
        );
      });
    }

    panel.querySelector("#ps-plate-select").addEventListener("change", () => {
      triggerProductRebuild(collectParams(false), "Switched P1S build plate");
    });

    panel.querySelector("#ps-upload-mesh-input").addEventListener("change", async (e) => {
      const f = e.target.files && e.target.files[0];
      if (!f) return;
      const fd = new FormData();
      fd.append("file", f);
      fd.append("filament_type", panel.querySelector("#ps-filament-select").value || "pla");
      fd.append("walls_count", panel.querySelector("#ps-walls-select").value || "3");
      fd.append("infill_pct", panel.querySelector("#ps-infill-select").value || "15");
      const ctx = window.__STUDIO_THREE__;
      const fetchFn = (ctx && ctx.sidecarFetch) ? ctx.sidecarFetch : window.fetch.bind(window);
      const loader = document.getElementById("viewport-loader");
      if (loader) loader.classList.remove("hidden");
      try {
        const res = await fetchFn("/api/upload_mesh", { method: "POST", body: fd });
        if (!res.ok) throw new Error("Upload HTTP " + res.status);
        window.location.reload();
      } catch (err) {
        console.error("Custom mesh upload failed:", err);
        if (loader) loader.classList.add("hidden");
      }
    });

    panel.querySelector("#ps-btn-gait-sweep").addEventListener("click", async () => {
      const out = panel.querySelector("#ps-sweep-output");
      out.style.display = "block";
      out.textContent = "Running 8-phase bipedal stability sweep...";
      const ctx = window.__STUDIO_THREE__;
      const fetchFn = (ctx && ctx.sidecarFetch) ? ctx.sidecarFetch : window.fetch.bind(window);
      try {
        const res = await fetchFn("/api/physics_sweep", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ steps: 8, parameters: collectParams(false) }),
        });
        const data = await res.json();
        const badgeColor = data.unstable_count === 0 ? "#10b981" : "#f59e0b";
        out.innerHTML =
          `<strong style="color:${badgeColor}">Gait Sweep: ${data.stable_count}/${data.steps} phases stable</strong> ` +
          `(Min: ${data.min_margin_mm > 0 ? "+" : ""}${data.min_margin_mm} mm, Max: ${data.max_margin_mm > 0 ? "+" : ""}${data.max_margin_mm} mm)`;
      } catch (err) {
        out.textContent = "Sweep error: " + err.message;
      }
    });
  }

  function syncProductUI(buildReport) {
    addonState.lastBuild = buildReport;
    const isProd = Boolean(
      buildReport &&
        (buildReport.is_product_mode ||
          buildReport.physics ||
          PRODUCT_MODES.has(buildReport.generator_mode))
    );

    const panel = ensureProductControlsPanel();
    const sizingSec = document.getElementById("section-sizing");
    if (sizingSec) sizingSec.style.display = isProd ? "none" : "";
    if (panel) panel.style.display = isProd ? "block" : "none";

    // Hide/show ring-only controls inside #section-sliders when in Product Mode
    const slidersSec = document.getElementById("section-sliders");
    if (slidersSec) {
      const ringOnlyIds = [
        "bezel-border-select",
        "shank-profile-select",
        "lattice-style-select",
        "gemstone-mode-select",
        "relief-profile-select",
        "symmetry-mode-select",
        "material-select",
        "param-teeth-tiers",
        "param-teeth-per-tier",
        "param-tooth-scale",
        "param-crown-height",
        "param-maw-ratio",
        "param-lattice-density",
        "param-lattice-rows",
        "param-strut-thickness",
        "param-solid-core-infill",
        "param-infill-recess-depth",
        "param-inner-wall",
        "param-bottom-width",
        "param-relief-depth",
        "inner-engraving-input",
        "param-open-throat",
      ];
      for (const id of ringOnlyIds) {
        const el = document.getElementById(id);
        const row = el ? el.closest(".control-row, .slider-group, .toggle-row") : null;
        if (row) row.style.display = isProd ? "none" : "";
      }
    }

    // Relabel camera buttons & toggle Ring-only vs Product-only viewport buttons cleanly for both modes
    const viewTopBtn = document.getElementById("view-top");
    if (viewTopBtn) {
      viewTopBtn.textContent = isProd ? "Top View" : "Top Maw";
      viewTopBtn.title = isProd ? "Top Plan View" : "Top Plan View (Looking into Maw Bezel)";
    }
    const viewFrontBtn = document.getElementById("view-front");
    if (viewFrontBtn) {
      viewFrontBtn.textContent = isProd ? "Front" : "Bore Ø";
      viewFrontBtn.title = isProd ? "Front Elevation View" : "Front Finger Bore Calibration View";
    }
    const ringOnlyToolbarIds = ["toggle-guidelines", "btn-blueprint-compare", "toggle-heatmap"];
    for (const tid of ringOnlyToolbarIds) {
      const btn = document.getElementById(tid);
      if (btn) btn.style.display = isProd ? "none" : "";
    }
    const p1sBedBtn = document.getElementById("toggle-p1s-bed");
    if (p1sBedBtn) p1sBedBtn.style.display = isProd ? "" : "none";
    const physOverlayBtn = document.getElementById("toggle-physics-overlay");
    if (physOverlayBtn) physOverlayBtn.style.display = isProd ? "" : "none";
    const isTrex = isProd && buildReport && buildReport.generator_mode === "trex_walking_mech";
    const walk3dBtnEl = document.getElementById("toggle-walk-3d-btn");
    if (walk3dBtnEl) walk3dBtnEl.style.display = isTrex ? "" : "none";
    const walkSpeedBtnEl = document.getElementById("toggle-walk-speed-btn");
    if (walkSpeedBtnEl) walkSpeedBtnEl.style.display = isTrex ? "" : "none";
    const walkModeBtnEl = document.getElementById("toggle-walk-mode-btn");
    if (walkModeBtnEl) walkModeBtnEl.style.display = isTrex ? "" : "none";
    const hwOverlayBtnEl = document.getElementById("toggle-hardware-overlay");
    if (hwOverlayBtnEl) hwOverlayBtnEl.style.display = isTrex ? "" : "none";

    // Restore Ring labels / ROI controls when switching back to a Ring tab
    const dsLabelsAll = document.querySelectorAll(".dropship-metrics .ds-label");
    const targetDsLabels = isProd
      ? ["MASS (PRINT+HW)", "FILAMENT EST.", "TIPPING MARGIN", "P1S PRINT & PHYSICS"]
      : ["METAL WEIGHT", "DROPSHIP EST.", "MIN STRUT / WALL", "CASTING / PRINT PROCESS"];
    dsLabelsAll.forEach((el, idx) => {
      if (targetDsLabels[idx]) el.textContent = targetDsLabels[idx];
    });
    const roiElAll = document.getElementById("roi-reticle");
    if (roiElAll) roiElAll.style.display = isProd ? "none" : "";
    const roiPresetBarAll = document.getElementById("roi-preset-bar");
    if (roiPresetBarAll) roiPresetBarAll.style.display = isProd ? "none" : "";
    const histH2All = document.querySelector("#section-history h2");
    if (histH2All) histH2All.textContent = isProd ? "4. Change History" : "4. RING CHANGE HISTORY";
    const checksH2All = document.querySelector("#section-checks h2");
    if (checksH2All) checksH2All.textContent = isProd ? "5. P1S Printability Checks" : "5. DROPSHIPPER PRINTABILITY CHECKS";

    if (!isProd || !panel) return;

    const p = buildReport.parameters || {};
    const phys = buildReport.physics || {};
    const dfm = buildReport.dfm || {};
    const stab = phys.stability || {};
    const mass = phys.mass || {};

    // Update Physics Banner
    const banner = panel.querySelector("#ps-physics-banner");
    if (banner && phys.stability) {
      const ok = Boolean(stab.is_stable);
      banner.style.background = ok ? "rgba(16,185,129,0.14)" : "rgba(239,68,68,0.16)";
      banner.style.borderColor = ok ? "rgba(16,185,129,0.45)" : "rgba(239,68,68,0.50)";
      const sign = stab.tipping_margin_mm >= 0 ? "+" : "";
      banner.innerHTML =
        `<strong style="color:${ok ? "#34d399" : "#f87171"}">${ok ? "✔" : "⚠"} ${stab.grade}</strong> ` +
        `• Margin: <b>${sign}${stab.tipping_margin_mm} mm</b> (${sign}${stab.min_tipping_angle_deg}°)<br/>` +
        `CoM: <b>[${(phys.center_of_mass_mm || []).join(", ")}] mm</b> • Mass: <b>${mass.total_g} g</b> ` +
        `• P1S DFM: <b>${dfm.dfm_score_pct ?? "--"}%</b>`;
    }

    // Populate plate selector
    const plateSel = panel.querySelector("#ps-plate-select");
    const plates = buildReport.available_plates || [];
    if (plateSel) {
      plateSel.innerHTML = "";
      if (plates.length === 0) {
        const opt = document.createElement("option");
        opt.value = p.product_plate || "assembled";
        opt.textContent = p.product_plate || "Active Mesh";
        plateSel.appendChild(opt);
      } else {
        for (const pl of plates) {
          const opt = document.createElement("option");
          opt.value = pl.id;
          opt.textContent = pl.label;
          if (pl.id === p.product_plate) opt.selected = true;
          plateSel.appendChild(opt);
        }
      }
    }

    // Sync selectors & sliders
    const setVal = (sel, v) => {
      const el = panel.querySelector(sel);
      if (el && v !== undefined && v !== null) el.value = String(v);
    };
    setVal("#ps-filament-select", p.filament_type || "pla");
    setVal("#ps-walls-select", p.walls_count || 3);
    setVal("#ps-infill-select", Math.round(Number(p.infill_pct ?? 15)));
    setVal("#ps-scale-slider", p.product_scale ?? 1.0);
    panel.querySelector("#ps-val-scale").textContent = Number(p.product_scale ?? 1.0).toFixed(2) + "x";

    const trexBox = panel.querySelector("#ps-trex-sliders");
    if (trexBox) {
      trexBox.style.display = buildReport.generator_mode === "trex_walking_mech" ? "block" : "none";
      setVal("#ps-gait-slider", p.gait_phase ?? 0.12);
      panel.querySelector("#ps-val-gait").textContent = Number(p.gait_phase ?? 0.12).toFixed(2);
      setVal("#ps-jaw-slider", p.jaw_open_deg ?? 24);
      panel.querySelector("#ps-val-jaw").textContent = Math.round(Number(p.jaw_open_deg ?? 24)) + "°";
      setVal("#ps-skull-slider", p.skull_width_ratio ?? 0.63);
      panel.querySelector("#ps-val-skull").textContent = Math.round(Number(p.skull_width_ratio ?? 0.63) * 100) + "%";
      setVal("#ps-foot-slider", p.foot_width_scale ?? 1.0);
      panel.querySelector("#ps-val-foot").textContent = Number(p.foot_width_scale ?? 1.0).toFixed(2) + "x";
    }

    // Relabel Bottom Strip & Top HUD for Bambu Lab P1S Products
    const bbox = (buildReport.mesh_stats && buildReport.mesh_stats.bounding_box_mm) || [0, 0, 0];
    const sizeBadge = document.getElementById("size-header-badge");
    if (sizeBadge) sizeBadge.textContent = `${bbox[0].toFixed(0)}×${bbox[1].toFixed(0)}×${bbox[2].toFixed(0)} mm`;
    const hudSizeLbl = document.getElementById("hud-size-label");
    if (hudSizeLbl) hudSizeLbl.textContent = `Bambu Lab P1S (${bbox[0].toFixed(1)}×${bbox[1].toFixed(1)}×${bbox[2].toFixed(1)} mm)`;
    const hudSizeDims = document.getElementById("hud-size-dims");
    if (hudSizeDims && phys.stability) {
      hudSizeDims.textContent = `CoM [${(phys.center_of_mass_mm || []).join(", ")}] mm • Margin ${stab.tipping_margin_mm >= 0 ? "+" : ""}${stab.tipping_margin_mm} mm`;
    }
    const dsMinWall = document.getElementById("ds-min-wall");
    if (dsMinWall && phys.stability) {
      dsMinWall.textContent = `${stab.tipping_margin_mm >= 0 ? "+" : ""}${stab.tipping_margin_mm} mm ${stab.is_stable ? "✓" : "⚠"}`;
    }
    const dsProcess = document.getElementById("ds-process");
    if (dsProcess && buildReport.printability && buildReport.printability.process_summary) {
      dsProcess.textContent = buildReport.printability.process_summary;
    }

    // Footer/ROI/toolbar labels already synchronized above for both Product and Ring modes.

    const bpImg = document.getElementById("blueprint-preview");
    const bpName = document.getElementById("blueprint-filename");
    const bpArch = document.getElementById("blueprint-archetype");
    const imgSelect = document.getElementById("source-image-select");
    if (bpImg && buildReport.generator_mode === "trex_walking_mech") {
      bpImg.src = "/uploads/trex_v10_1_preview.png";
      bpImg.alt = "Walking T-Rex Mech v10.1 Preview";
      if (bpName) bpName.textContent = "trex_v10_1_preview.png";
      if (bpArch) bpArch.textContent = "Walking T-Rex Mech v10.1 (Living Apex — 15/15 100% DFM, Walk + Run)";
      if (imgSelect) {
        const match = Array.from(imgSelect.options).find((o) => o.value.includes("trex_v10_1_preview") || o.value.includes("trex_v10_0_preview") || o.value.includes("trex_v9_2_preview") || o.value.includes("trex_v9_1_preview") || o.value.includes("trex_v9_0_preview") || o.value.includes("trex_v8_3_preview") || o.value.includes("trex_v8_2_preview") || o.value.includes("trex_v8_1_preview") || o.value.includes("trex_cutaway_body_ref") || o.value.includes("trex_v4_render"));
        if (match) imgSelect.value = match.value;
      }
    } else if (bpImg && buildReport.generator_mode === "rc_engine_hoist") {
      bpImg.src = "/uploads/hoist_007_v1_1_render.png";
      bpImg.alt = "RC Engine Hoist Reference";
      if (bpName) bpName.textContent = "hoist_007_v1_1_render.png";
      if (bpArch) bpArch.textContent = "#007 RC Engine Hoist v1.2";
      if (imgSelect) {
        const match = Array.from(imgSelect.options).find((o) => o.value.includes("hoist_007"));
        if (match) imgSelect.value = match.value;
      }
    }
  }

  // Wire P1S Bed & Physics Overlay Toolbar Buttons + responsive tab strip polish
  document.addEventListener("DOMContentLoaded", () => {
    // Ensure tab strip always has >=260px breathing room alongside folder pills on 1280px displays
    const st = document.createElement("style");
    st.textContent = [
      ".ring-folders-strip { max-width: 52%; overflow-x: auto; scrollbar-width: none; }",
      ".ring-tabs-scroll { min-width: 240px; flex: 1 1 240px; }",
    ].join("\n");
    document.head.appendChild(st);

    // Inject "🔩 3D Servos" & "🚶 Walk 3D" buttons into the 3D viewport toolbar
    const physBtn = document.getElementById("toggle-physics-overlay");
    if (physBtn && !document.getElementById("toggle-hardware-overlay")) {
      const hwBtn = document.createElement("button");
      hwBtn.id = "toggle-hardware-overlay";
      hwBtn.type = "button";
      hwBtn.className = physBtn.className + " active";
      hwBtn.textContent = "🔩 3D Servos";
      hwBtn.title = "Show/hide real 3D DS3218MG, MG996R, MG90S, 2S LiPo, 8A UBEC/Rx & 608ZZ bearings on the model (display-only; STL exports stay clean)";
      hwBtn.addEventListener("click", () => {
        addonState.showHardwareOverlay = !addonState.showHardwareOverlay;
        hwBtn.classList.toggle("active", addonState.showHardwareOverlay);
        if (addonState.hardwareGroup) addonState.hardwareGroup.visible = addonState.showHardwareOverlay;
        const ctx = window.__STUDIO_THREE__;
        if (ctx && ctx.renderer && ctx.scene && ctx.camera) ctx.renderer.render(ctx.scene, ctx.camera);
      });
      physBtn.insertAdjacentElement("afterend", hwBtn);
    }
    if (physBtn && !document.getElementById("toggle-walk-3d-btn")) {
      const walk3dBtn = document.createElement("button");
      walk3dBtn.id = "toggle-walk-3d-btn";
      walk3dBtn.type = "button";
      walk3dBtn.className = physBtn.className;
      walk3dBtn.textContent = "🚶 Walk 3D";
      walk3dBtn.title = "Animate the actual 3D Walking T-Rex STL right inside this viewport (24 real posed frames @ 24 FPS)";
      walk3dBtn.addEventListener("click", () => {
        toggleWalk3D(walk3dBtn).catch((err) => {
          console.error("Walk 3D error:", err);
          walk3dBtn.textContent = "🚶 Walk 3D";
          walk3dBtn.classList.remove("active");
          addonState.walking3D = false;
        });
      });
      const anchor3d = document.getElementById("toggle-hardware-overlay") || physBtn;
      anchor3d.insertAdjacentElement("afterend", walk3dBtn);

      if (!document.getElementById("toggle-walk-speed-btn")) {
        const speedBtn = document.createElement("button");
        speedBtn.id = "toggle-walk-speed-btn";
        speedBtn.type = "button";
        speedBtn.className = physBtn.className;
        speedBtn.textContent = `${addonState.walkSpeed.toFixed(1)}×`;
        speedBtn.title = "Cycle Walk/Run 3D playback speed (0.5× slow-mo → 1.0× normal → 1.5× fast stride)";
        speedBtn.addEventListener("click", () => {
          const curIdx = WALK_SPEED_STEPS.indexOf(addonState.walkSpeed);
          addonState.walkSpeed = WALK_SPEED_STEPS[(curIdx + 1) % WALK_SPEED_STEPS.length];
          speedBtn.textContent = `${addonState.walkSpeed.toFixed(1)}×`;
        });
        walk3dBtn.insertAdjacentElement("afterend", speedBtn);

        if (!document.getElementById("toggle-walk-mode-btn")) {
          const modeBtn = document.createElement("button");
          modeBtn.id = "toggle-walk-mode-btn";
          modeBtn.type = "button";
          modeBtn.className = physBtn.className;
          modeBtn.textContent = "🚶 Walk";
          modeBtn.title = "Toggle T-Rex v10.1 Dual-Gait mode: 🚶 Walk (1.5 Hz upright stride) ↔ 🏃 Run (2.4 Hz predator sprint)";
          modeBtn.addEventListener("click", () => {
            const wasPlaying = addonState.walking3D;
            addonState.walkMode = addonState.walkMode === "walk" ? "run" : "walk";
            modeBtn.textContent = addonState.walkMode === "run" ? "🏃 Run" : "🚶 Walk";
            modeBtn.classList.toggle("active", addonState.walkMode === "run");
            stopAndDisposeWalk3D();
            if (wasPlaying) {
              toggleWalk3D(walk3dBtn).catch((err) => {
                console.error("Walk/Run 3D reload error:", err);
                walk3dBtn.textContent = addonState.walkMode === "run" ? "🏃 Run 3D" : "🚶 Walk 3D";
                walk3dBtn.classList.remove("active");
                addonState.walking3D = false;
              });
            }
          });
          speedBtn.insertAdjacentElement("afterend", modeBtn);
        }
      }
    }

    const bedBtn = document.getElementById("toggle-p1s-bed");
    if (bedBtn) {
      bedBtn.addEventListener("click", () => {
        addonState.showP1SBed = !addonState.showP1SBed;
        bedBtn.classList.toggle("active", addonState.showP1SBed);
        if (addonState.p1sBedGroup) addonState.p1sBedGroup.visible = addonState.showP1SBed;
      });
    }
    if (physBtn) {
      physBtn.addEventListener("click", () => {
        addonState.showPhysicsOverlay = !addonState.showPhysicsOverlay;
        physBtn.classList.toggle("active", addonState.showPhysicsOverlay);
        if (addonState.physicsGroup) addonState.physicsGroup.visible = addonState.showPhysicsOverlay;
      });
    }
  });

  window.addEventListener("studio:buildLoaded", (ev) => {
    const buildReport = ev && ev.detail ? ev.detail.buildReport : null;
    if (!buildReport) return;
    stopAndDisposeWalk3D();
    syncProductUI(buildReport);
    updateThreeOverlays(buildReport);
  });
})();
