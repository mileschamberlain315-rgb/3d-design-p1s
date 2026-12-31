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
    fullBuildMode: false,
    fullBuildCoverOpacity: 0.34,
    fullBuildShowLabels: true,
    fullBuildRafId: null,
    fullBuildSavedMaterial: null,
    hardwareLabelAnchors: [],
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
    hardwarePivot: null,
    hardwarePivotBasePos: null,
    thoraxSwivelPivot: null,
    hardwareScale: 1.0,
    clothModalOpen: false,
    servoRig: {
      hipHornL: null,
      hipHornR: null,
      hipAxle: null,
      waistHorn: null,
      neckHorn: null,
      jawHorn: null,
      jawHorns: [],
      tailPulley: null,
    },
    servoDemoActive: false,
    servoDemoRafId: null,
    servoDemoStartTs: 0,
    lastServoPhase: 0.12,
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

  function resetHardwarePivotPose() {
    const pivot = addonState.hardwarePivot;
    const base = addonState.hardwarePivotBasePos;
    if (addonState.thoraxSwivelPivot) {
      addonState.thoraxSwivelPivot.rotation.set(0, 0, 0);
    }
    if (pivot && base) {
      pivot.position.copy(base);
      pivot.rotation.set(0, 0, 0);
      pivot.updateMatrixWorld(true);
    }
  }

  function stopAndDisposeWalk3D() {
    addonState.walking3D = false;
    if (addonState.walkRafId !== null) {
      cancelAnimationFrame(addonState.walkRafId);
      addonState.walkRafId = null;
    }
    addonState.walkLastFrameTs = 0;
    resetHardwarePivotPose();
    const ctx = window.__STUDIO_THREE__;
    if (addonState.origGeometry && addonState.walkMesh) {
      addonState.walkMesh.geometry = addonState.origGeometry;
      if (ctx && ctx.renderer && ctx.scene && ctx.camera) ctx.renderer.render(ctx.scene, ctx.camera);
    } else if (ctx && ctx.renderer && ctx.scene && ctx.camera) {
      ctx.renderer.render(ctx.scene, ctx.camera);
    }
    if (addonState.fullBuildMode && addonState.fullBuildShowLabels) {
      updateFullBuildLabelsOnce();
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
    stopServoDemoLoop();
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
        const frameIdx = addonState.walkIdx % addonState.walkFrames.length;
        const geo = addonState.walkFrames[frameIdx];
        addonState.walkIdx = (addonState.walkIdx + 1) % addonState.walkFrames.length;
        updateAnimatedServos(frameIdx / WALK_FRAME_COUNT, addonState.walkMode);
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

  function addPwmLead(THREE, parent, basePts, radius) {
    const wireColors = [0x78350f, 0xdc2626, 0xf97316]; // brown, red, orange
    const r = radius || 0.7;
    wireColors.forEach((hex, idx) => {
      const offsetZ = (idx - 1) * (r * 2.05);
      const curvePts = basePts.map((pt) => new THREE.Vector3(pt[0], pt[1], pt[2] + offsetZ));
      const curve = new THREE.CatmullRomCurve3(curvePts);
      const tubeGeo = new THREE.TubeGeometry(curve, 12, r, 6, false);
      const tubeMat = new THREE.MeshStandardMaterial({ color: hex, roughness: 0.55, metalness: 0.08 });
      parent.add(new THREE.Mesh(tubeGeo, tubeMat));
    });
  }

  function buildHVHipServo(THREE, sideSign) {
    // Realistic HV Brushless / DS3218MG servo (40.0 x 40.5 x 20.5 mm)
    const g = new THREE.Group();
    const darkCapMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.65, metalness: 0.18 });
    const botCapMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.7, metalness: 0.15 });
    const finMat = new THREE.MeshStandardMaterial({ color: 0x1d4ed8, roughness: 0.24, metalness: 0.80 });
    const gunmetalMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.30, metalness: 0.78 });
    const brassMat = new THREE.MeshStandardMaterial({ color: 0xd4a017, roughness: 0.25, metalness: 0.88 });
    const steelMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.20, metalness: 0.90 });
    const hornRedMat = new THREE.MeshStandardMaterial({ color: 0xdc2626, roughness: 0.22, metalness: 0.82 });

    // Lower cap, anodized center heatsink core, upper gear cap
    const lowerCap = new THREE.Mesh(new THREE.BoxGeometry(40.0, 9.5, 20.5), botCapMat);
    lowerCap.position.y = -15.5;
    g.add(lowerCap);

    const midCore = new THREE.Mesh(new THREE.BoxGeometry(39.4, 20.0, 19.6), finMat);
    midCore.position.y = -0.5;
    g.add(midCore);

    // Ribbed aluminum heatsink fins along left/right faces
    for (let i = -3; i <= 3; i++) {
      const fin = new THREE.Mesh(new THREE.BoxGeometry(40.6, 1.35, 21.1), gunmetalMat);
      fin.position.y = -0.5 + i * 2.75;
      g.add(fin);
    }

    const upperCap = new THREE.Mesh(new THREE.BoxGeometry(40.0, 11.0, 20.5), darkCapMat);
    upperCap.position.y = 14.8;
    g.add(upperCap);

    // Mounting flanges with 4 screw bosses
    const flange = new THREE.Mesh(new THREE.BoxGeometry(54.0, 2.8, 20.5), darkCapMat);
    flange.position.y = 9.5;
    g.add(flange);
    [-23.8, 23.8].forEach((fx) => {
      [-5.2, 5.2].forEach((fz) => {
        const bolt = new THREE.Mesh(new THREE.CylinderGeometry(1.55, 1.55, 3.8, 8), steelMat);
        bolt.position.set(fx, 9.8, fz);
        g.add(bolt);
      });
    });

    // Output spline turret (brass + steel 25T spline)
    const turretBase = new THREE.Mesh(new THREE.CylinderGeometry(6.2, 6.8, 4.0, 18), darkCapMat);
    turretBase.position.set(10.0, 21.6, 0);
    g.add(turretBase);

    const spline = new THREE.Mesh(new THREE.CylinderGeometry(3.0, 3.0, 4.6, 16), brassMat);
    spline.position.set(10.0, 24.4, 0);
    g.add(spline);

    // Red anodized 25T aluminum servo horn dead-centered on the spline shaft (S-DO-01)
    const hornGroup = new THREE.Group();
    hornGroup.name = sideSign < 0 ? "hipHornL" : "hipHornR";
    hornGroup.position.set(10.0, 25.8, 0);
    const hornHub = new THREE.Mesh(new THREE.CylinderGeometry(4.4, 4.4, 3.2, 16), hornRedMat);
    hornGroup.add(hornHub);
    const hornArm = new THREE.Mesh(new THREE.BoxGeometry(20.0, 2.8, 6.0), hornRedMat);
    hornArm.position.set(9.0, 0, 0);
    hornGroup.add(hornArm);
    const hornScrew = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 3.8, 12), steelMat);
    hornGroup.add(hornScrew);
    [6.5, 11.5, 16.5].forEach((hx) => {
      const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 3.2, 10), botCapMat);
      hole.position.set(hx, 0, 0);
      hornGroup.add(hole);
    });
    g.add(hornGroup);
    g.userData.hornGroup = hornGroup;

    // 3-wire braided PWM lead (brown/red/orange) exiting grommet toward Rx bay
    addPwmLead(THREE, g, [
      [19.5, -13.0, 0],
      [27.0, -16.5, -sideSign * 4.0],
      [34.0, -21.0, -sideSign * 9.5],
      [40.0, -24.0, -sideSign * 14.0],
    ], 0.72);

    return g;
  }

  function buildMG996RServo(THREE, options) {
    // Classic black MG996R servo (40.7 x 42.9 x 19.7 mm); supports red 25T horn for Waist Swivel
    const opts = options || {};
    const useRedHorn = Boolean(opts.redHorn);
    const g = new THREE.Group();
    const blackBodyMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.62, metalness: 0.16 });
    const seamMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.5, metalness: 0.35 });
    const brassMat = new THREE.MeshStandardMaterial({ color: 0xd4a017, roughness: 0.25, metalness: 0.85 });
    const steelMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.22, metalness: 0.88 });
    const hornMat = useRedHorn
      ? new THREE.MeshStandardMaterial({ color: 0xdc2626, roughness: 0.22, metalness: 0.82 })
      : new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.38, metalness: 0.05 });
    const holeMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.7, metalness: 0.15 });

    const body = new THREE.Mesh(new THREE.BoxGeometry(40.7, 38.0, 19.7), blackBodyMat);
    g.add(body);

    // Molded seam band + label badge
    const seam = new THREE.Mesh(new THREE.BoxGeometry(41.1, 1.4, 20.1), seamMat);
    seam.position.y = 8.5;
    g.add(seam);

    // Mounting tabs + 4 screws
    const tabs = new THREE.Mesh(new THREE.BoxGeometry(54.2, 2.6, 19.7), blackBodyMat);
    tabs.position.y = 10.0;
    g.add(tabs);
    [-24.0, 24.0].forEach((tx) => {
      [-5.0, 5.0].forEach((tz) => {
        const scr = new THREE.Mesh(new THREE.CylinderGeometry(1.4, 1.4, 3.6, 8), steelMat);
        scr.position.set(tx, 10.2, tz);
        g.add(scr);
      });
    });

    // Silver/brass spline shaft + 25T servo horn (red aluminum for Waist Swivel, white for Neck)
    const boss = new THREE.Mesh(new THREE.CylinderGeometry(5.6, 6.2, 3.8, 16), blackBodyMat);
    boss.position.set(10.0, 20.5, 0);
    g.add(boss);
    const spline = new THREE.Mesh(new THREE.CylinderGeometry(2.9, 2.9, 4.5, 16), brassMat);
    spline.position.set(10.0, 23.4, 0);
    g.add(spline);

    const hornGroup = new THREE.Group();
    hornGroup.name = useRedHorn ? "waistHorn" : "neckHorn";
    hornGroup.position.set(10.0, 25.2, 0);
    const hornHub = new THREE.Mesh(new THREE.CylinderGeometry(4.2, 4.2, 2.8, 16), hornMat);
    hornGroup.add(hornHub);
    const hornArm = new THREE.Mesh(new THREE.BoxGeometry(19.5, 2.5, 5.6), hornMat);
    hornArm.position.set(8.5, 0, 0);
    hornGroup.add(hornArm);
    const hornPin = new THREE.Mesh(new THREE.CylinderGeometry(1.4, 1.4, 3.4, 10), steelMat);
    hornGroup.add(hornPin);
    if (useRedHorn) {
      [6.2, 11.0, 15.8].forEach((hx) => {
        const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 2.9, 10), holeMat);
        hole.position.set(hx, 0, 0);
        hornGroup.add(hole);
      });
    }
    g.add(hornGroup);
    g.userData.neckHorn = hornGroup;
    if (useRedHorn) g.userData.waistHorn = hornGroup;

    addPwmLead(THREE, g, [
      [-19.5, -12.0, 0],
      [-26.0, -18.0, 3.0],
      [-28.0, -28.0, 4.5],
    ], 0.65);

    return g;
  }

  function buildMG90SMicroServo(THREE) {
    // Realistic translucent-blue MG90S micro servo (22.8 x 28.5 x 12.2 mm)
    const g = new THREE.Group();
    const blueClearMat = new THREE.MeshStandardMaterial({
      color: 0x0284c7,
      roughness: 0.22,
      metalness: 0.12,
      transparent: true,
      opacity: 0.72,
    });
    const nylonCapMat = new THREE.MeshStandardMaterial({ color: 0xf1f5f9, roughness: 0.42, metalness: 0.05 });
    const brassGearMat = new THREE.MeshStandardMaterial({ color: 0xd97706, roughness: 0.28, metalness: 0.88 });

    const caseMesh = new THREE.Mesh(new THREE.BoxGeometry(22.8, 22.5, 12.2), blueClearMat);
    g.add(caseMesh);

    // Visible internal miniature metal gear stack inside translucent housing
    [-3.0, 2.5, 6.2].forEach((gx, idx) => {
      const gear = new THREE.Mesh(new THREE.CylinderGeometry(2.8 - idx * 0.25, 2.8 - idx * 0.25, 3.0, 12), brassGearMat);
      gear.position.set(gx, 6.5 - idx * 1.1, 0);
      g.add(gear);
    });

    // Mounting ears + white nylon gear cap
    const ears = new THREE.Mesh(new THREE.BoxGeometry(32.2, 2.2, 12.2), blueClearMat);
    ears.position.y = 4.5;
    g.add(ears);

    const gearCap = new THREE.Mesh(new THREE.CylinderGeometry(4.6, 5.0, 3.4, 14), nylonCapMat);
    gearCap.position.set(5.5, 12.8, 0);
    g.add(gearCap);

    // White micro servo arm (articulated sub-group for live jaw animation)
    const jawHornGroup = new THREE.Group();
    jawHornGroup.name = "jawHorn";
    jawHornGroup.position.set(5.5, 15.2, 0);
    const armHub = new THREE.Mesh(new THREE.CylinderGeometry(2.8, 2.8, 2.2, 12), nylonCapMat);
    jawHornGroup.add(armHub);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(14.0, 1.8, 3.8), nylonCapMat);
    arm.position.set(5.5, 0, 0);
    jawHornGroup.add(arm);
    const armScrew = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 2.6, 10), brassGearMat);
    jawHornGroup.add(armScrew);
    g.add(jawHornGroup);
    g.userData.jawHorn = jawHornGroup;

    addPwmLead(THREE, g, [
      [-11.0, -7.5, 0],
      [-18.0, -11.0, 2.0],
      [-26.0, -14.0, 3.0],
    ], 0.45);

    return g;
  }

  function buildLiPoBattery(THREE) {
    // 2S 1500mAh LiPo pack (72 x 18 x 35 mm) + yellow XT60 + 14AWG leads + white 3-pin JST-XH
    const g = new THREE.Group();
    const wrapMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.50, metalness: 0.22 });
    const stripeMat = new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.35, metalness: 0.25 });
    const xt60Mat = new THREE.MeshStandardMaterial({ color: 0xeab308, roughness: 0.35, metalness: 0.15 });
    const brassMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, roughness: 0.25, metalness: 0.88 });
    const redLeadMat = new THREE.MeshStandardMaterial({ color: 0xdc2626, roughness: 0.48, metalness: 0.08 });
    const blkLeadMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.55, metalness: 0.08 });
    const jstWhiteMat = new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.4, metalness: 0.05 });

    const pack = new THREE.Mesh(new THREE.BoxGeometry(72.0, 18.0, 35.0), wrapMat);
    g.add(pack);

    // Spec band around center of LiPo pack
    const band = new THREE.Mesh(new THREE.BoxGeometry(24.0, 18.4, 35.4), stripeMat);
    g.add(band);

    // Heavy-gauge red & black silicone power leads to yellow XT60 plug
    const redCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(35.5, 2.0, 6.0),
      new THREE.Vector3(44.0, 3.0, 7.5),
      new THREE.Vector3(50.5, 2.0, 5.5),
    ]);
    const blkCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(35.5, 2.0, -6.0),
      new THREE.Vector3(44.0, 3.0, -7.5),
      new THREE.Vector3(50.5, 2.0, -5.5),
    ]);
    g.add(new THREE.Mesh(new THREE.TubeGeometry(redCurve, 12, 1.85, 8, false), redLeadMat));
    g.add(new THREE.Mesh(new THREE.TubeGeometry(blkCurve, 12, 1.85, 8, false), blkLeadMat));

    // Yellow XT60 connector block + brass bullet terminals
    const xt60 = new THREE.Mesh(new THREE.BoxGeometry(14.5, 8.2, 15.8), xt60Mat);
    xt60.position.set(57.5, 2.0, 0);
    g.add(xt60);
    [-3.6, 3.6].forEach((bz) => {
      const pin = new THREE.Mesh(new THREE.CylinderGeometry(1.7, 1.7, 3.2, 12), brassMat);
      pin.rotation.z = Math.PI / 2;
      pin.position.set(65.0, 2.0, bz);
      g.add(pin);
    });

    // White 3-pin JST-XH balance plug + thin leads
    const balCurve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(35.5, -3.5, -12.0),
      new THREE.Vector3(42.0, -4.5, -16.5),
      new THREE.Vector3(47.5, -4.0, -18.5),
    ]);
    g.add(new THREE.Mesh(new THREE.TubeGeometry(balCurve, 10, 0.75, 6, false), jstWhiteMat));
    const jstPlug = new THREE.Mesh(new THREE.BoxGeometry(7.2, 5.2, 9.5), jstWhiteMat);
    jstPlug.position.set(50.5, -4.0, -19.5);
    g.add(jstPlug);

    return g;
  }

  function buildRxUbecImu(THREE) {
    // Green Lemon Rx PCB + glowing LED + black antenna + finned 8A UBEC + purple/blue 6-Axis IMU
    const g = new THREE.Group();
    const pcbGreenMat = new THREE.MeshStandardMaterial({ color: 0x15803d, roughness: 0.45, metalness: 0.18 });
    const icDarkMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.55, metalness: 0.25 });
    const goldMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, roughness: 0.25, metalness: 0.90 });
    const ubecFinMat = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.30, metalness: 0.80 });
    const imuPurpleMat = new THREE.MeshStandardMaterial({ color: 0x6366f1, roughness: 0.38, metalness: 0.25 });

    // Lemon Rx green PCB
    const rxPcb = new THREE.Mesh(new THREE.BoxGeometry(30.0, 3.6, 20.0), pcbGreenMat);
    rxPcb.position.set(-4.0, 0, -4.0);
    g.add(rxPcb);

    const rxIc = new THREE.Mesh(new THREE.BoxGeometry(8.5, 2.2, 8.5), icDarkMat);
    rxIc.position.set(-6.0, 2.6, -4.0);
    g.add(rxIc);

    // Gold servo header pins
    for (let i = 0; i < 6; i++) {
      const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 5.0, 6), goldMat);
      pin.position.set(6.5, 3.4, -10.5 + i * 2.5);
      g.add(pin);
    }

    // Glowing status LED + subtle halo
    const led = new THREE.Mesh(new THREE.SphereGeometry(2.1, 12, 12), new THREE.MeshBasicMaterial({ color: 0x4ade80 }));
    led.position.set(4.0, 3.2, 2.5);
    g.add(led);
    const ledHalo = new THREE.Mesh(
      new THREE.SphereGeometry(3.8, 12, 12),
      new THREE.MeshBasicMaterial({ color: 0x4ade80, transparent: true, opacity: 0.28 })
    );
    ledHalo.position.copy(led.position);
    g.add(ledHalo);

    // Black receiver antenna stub
    const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 1.1, 24.0, 10), icDarkMat);
    ant.position.set(-16.5, 12.0, -11.5);
    ant.rotation.z = 0.22;
    g.add(ant);

    // Finned 8A UBEC regulator module beside Rx
    const ubecBase = new THREE.Mesh(new THREE.BoxGeometry(24.0, 6.5, 14.0), ubecFinMat);
    ubecBase.position.set(2.0, 1.2, 15.0);
    g.add(ubecBase);
    for (let f = -2; f <= 2; f++) {
      const fin = new THREE.Mesh(new THREE.BoxGeometry(24.2, 3.2, 1.2), ubecFinMat);
      fin.position.set(2.0, 5.4, 15.0 + f * 2.7);
      g.add(fin);
    }

    // Small blue/purple BNO085/MPU6050 6-Axis IMU breakout board
    const imuPcb = new THREE.Mesh(new THREE.BoxGeometry(14.5, 2.2, 12.0), imuPurpleMat);
    imuPcb.position.set(-18.0, 2.4, 11.0);
    g.add(imuPcb);
    const imuChip = new THREE.Mesh(new THREE.BoxGeometry(4.2, 1.4, 4.2), icDarkMat);
    imuChip.position.set(-18.0, 4.0, 11.0);
    g.add(imuChip);

    return g;
  }

  function buildDrivetrainHardware(THREE) {
    // Ø8 mm chrome steel hip axle + 4× 608ZZ ball bearings + 2× M3×200mm stainless tie-rods + Pleo braided tendons
    const g = new THREE.Group();
    const chromeMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.14, metalness: 0.94 });
    const raceMat = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.22, metalness: 0.88 });
    const shieldMat = new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.32, metalness: 0.78 });
    const steelRodMat = new THREE.MeshStandardMaterial({ color: 0xd1d5db, roughness: 0.22, metalness: 0.90 });
    const tendonMat = new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.45, metalness: 0.35 });

    // Ø8 mm steel hip axle spanning L <-> R (Three Z axis) inside articulated group with keyway collars
    const hipAxleGroup = new THREE.Group();
    hipAxleGroup.name = "hipAxle";
    const axle = new THREE.Mesh(new THREE.CylinderGeometry(4.0, 4.0, 98.0, 20), chromeMat);
    axle.rotation.x = Math.PI / 2;
    hipAxleGroup.add(axle);
    // Visible keyway splines & hex drive collars so shaft rotation is unmistakable in X-Ray
    const keywayMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.35, metalness: 0.85 });
    const keywayStrip = new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.4, 88.0), keywayMat);
    keywayStrip.position.set(0, 3.8, 0);
    hipAxleGroup.add(keywayStrip);
    [-33, 33].forEach((cz) => {
      const collar = new THREE.Mesh(new THREE.CylinderGeometry(6.2, 6.2, 5.2, 6), raceMat);
      collar.rotation.x = Math.PI / 2;
      collar.position.set(0, 0, cz);
      hipAxleGroup.add(collar);
      const setPin = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 8.2, 8), tendonMat);
      setPin.position.set(0, 3.2, cz);
      hipAxleGroup.add(setPin);
    });
    g.add(hipAxleGroup);
    g.userData.hipAxle = hipAxleGroup;

    // 4× steel 608ZZ ball bearings (2 inner journals ±24 mm, 2 outer haunch shroud seats ±42 mm)
    [-42, -24, 24, 42].forEach((zOff) => {
      const bGrp = new THREE.Group();
      bGrp.position.set(0, 0, zOff);

      const outerRace = new THREE.Mesh(new THREE.TorusGeometry(9.5, 2.2, 12, 24), raceMat);
      bGrp.add(outerRace);

      const innerRace = new THREE.Mesh(new THREE.TorusGeometry(5.2, 1.3, 10, 20), chromeMat);
      bGrp.add(innerRace);

      const shield = new THREE.Mesh(new THREE.CylinderGeometry(9.2, 9.2, 3.0, 20), shieldMat);
      shield.rotation.x = Math.PI / 2;
      bGrp.add(shield);

      g.add(bGrp);
    });

    // 2× M3 × 200 mm stainless tie-rods with hex nuts (spanning front-to-back along X)
    [-16, 16].forEach((zRod) => {
      const rod = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 148.0, 10), steelRodMat);
      rod.rotation.z = Math.PI / 2;
      rod.position.set(8.0, 14.0, zRod);
      g.add(rod);

      [-64.0, 80.0].forEach((nx) => {
        const nut = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.2, 2.8, 6), chromeMat);
        nut.rotation.z = Math.PI / 2;
        nut.position.set(nx, 14.0, zRod);
        g.add(nut);
      });
    });

    // Braided Pleo neck & tail tendon lines
    const neckTendon = new THREE.CatmullRomCurve3([
      new THREE.Vector3(38.0, 16.0, 0),
      new THREE.Vector3(74.0, 32.0, 0),
      new THREE.Vector3(106.0, 50.0, 0),
    ]);
    g.add(new THREE.Mesh(new THREE.TubeGeometry(neckTendon, 16, 0.9, 6, false), tendonMat));

    // Articulated Metallic Tail Tendon Pulley Wheel at rear pelvis/tail root + 2 glowing braided tendon lines
    const tailPulleyGroup = new THREE.Group();
    tailPulleyGroup.name = "tailPulley";
    tailPulleyGroup.position.set(-24.0, 8.0, 0);

    const pulleyWheel = new THREE.Mesh(new THREE.CylinderGeometry(7.2, 7.2, 3.2, 24), chromeMat);
    tailPulleyGroup.add(pulleyWheel);
    const pulleyGroove = new THREE.Mesh(new THREE.TorusGeometry(7.1, 0.95, 10, 24), shieldMat);
    pulleyGroove.rotation.x = Math.PI / 2;
    tailPulleyGroup.add(pulleyGroove);
    const pulleyHub = new THREE.Mesh(new THREE.CylinderGeometry(2.8, 2.8, 4.2, 14), tendonMat);
    tailPulleyGroup.add(pulleyHub);
    // Visible cross-bar & index pins so pulley oscillation is crystal clear
    const pulleySpoke = new THREE.Mesh(new THREE.BoxGeometry(11.5, 1.4, 1.8), shieldMat);
    pulleySpoke.position.y = 1.9;
    tailPulleyGroup.add(pulleySpoke);
    [-4.8, 4.8].forEach((pz) => {
      const anchorPin = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 4.0, 10), raceMat);
      anchorPin.position.set(0, 0.4, pz);
      tailPulleyGroup.add(anchorPin);
    });

    const glowingTendonMat = new THREE.MeshStandardMaterial({
      color: 0xfbbf24,
      emissive: 0xf59e0b,
      emissiveIntensity: 0.55,
      roughness: 0.35,
      metalness: 0.25,
    });
    [-5.8, 5.8].forEach((zOff) => {
      const tCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-24.0, 8.0, zOff),
        new THREE.Vector3(-72.0, 10.0, zOff * 0.72),
        new THREE.Vector3(-124.0, 12.0, zOff * 0.28),
      ]);
      // Attach braided tail tendons to static frame so ONLY the grooved capstan wheel spins (no helicopter-blade sweep!)
      g.add(new THREE.Mesh(new THREE.TubeGeometry(tCurve, 16, 0.95, 6, false), glowingTendonMat));
    });
    g.add(tailPulleyGroup);
    g.userData.tailPulley = tailPulleyGroup;

    return g;
  }

  function buildHardwareOverlay(THREE, physics) {
    const group = new THREE.Group();
    group.name = "trex_3d_hardware_overlay";
    addonState.hardwareLabelAnchors = [];
    addonState.hardwarePivot = null;
    addonState.hardwarePivotBasePos = null;
    addonState.thoraxSwivelPivot = null;
    addonState.servoRig = {
      hipHornL: null,
      hipHornR: null,
      hipAxle: null,
      waistHorn: null,
      neckHorn: null,
      jawHorn: null,
      jawHorns: [],
      tailPulley: null,
    };

    const items = (physics && physics.mass && Array.isArray(physics.mass.hardware_breakdown))
      ? physics.mass.hardware_breakdown
      : (physics && Array.isArray(physics.hardware_masses) ? physics.hardware_masses : []);
    if (!items.length) return group;

    const toThree = (cx, cy, cz) => new THREE.Vector3(cx, cz, -cy);
    const hwScale = Number(
      (addonState.lastBuild && addonState.lastBuild.parameters && (addonState.lastBuild.parameters.product_scale || addonState.lastBuild.parameters.scale)) || 1.0
    );
    addonState.hardwareScale = hwScale;

    // Locate T-Rex hip pivot in bed-shifted Three.js coordinates (CAD X = -12.0 mm, Z = -6.0 mm)
    // so the entire pelvis hardware assembly pitches, rolls, yaws, and heaves around the real hip shaft.
    let pivotPos = null;
    const bearingItem = items.find((hw) => {
      const n = String(hw.name || "");
      return n.includes("608ZZ") || n.includes("Bearing");
    });
    if (bearingItem && Array.isArray(bearingItem.pos_mm) && bearingItem.pos_mm.length >= 3) {
      pivotPos = toThree(bearingItem.pos_mm[0], 0, bearingItem.pos_mm[2]);
    } else {
      const hipItems = items.filter((hw) => String(hw.name || "").includes("DS3218MG") && Array.isArray(hw.pos_mm));
      const srcItems = hipItems.length ? hipItems : items.filter((hw) => Array.isArray(hw.pos_mm));
      if (srcItems.length) {
        const sum = new THREE.Vector3();
        srcItems.forEach((hw) => {
          sum.add(toThree(hw.pos_mm[0], hw.pos_mm[1], hw.pos_mm[2]));
        });
        pivotPos = sum.multiplyScalar(1.0 / srcItems.length);
      } else {
        pivotPos = toThree(0, 0, 180 * hwScale);
      }
    }

    const hardwarePivot = new THREE.Group();
    hardwarePivot.name = "trex_hardware_body_pivot";
    hardwarePivot.rotation.order = "XZY";
    hardwarePivot.position.copy(pivotPos);
    group.add(hardwarePivot);
    addonState.hardwarePivot = hardwarePivot;
    addonState.hardwarePivotBasePos = pivotPos.clone();

    // Child pivot at the vertical waist hinge (CAD X = +18.0 mm => +30.0 mm ahead of hip shaft X = -12.0 mm)
    // Holds all front-torso electronics (neck pitch/yaw servos, jaw MG90S, Rx/IMU) so they swivel side-to-side in yaw!
    const WAIST_HINGE_DX_MM = 30.0;
    const waistHingeLocalPos = new THREE.Vector3(WAIST_HINGE_DX_MM * hwScale, 0, 0);
    const thoraxSwivelPivot = new THREE.Group();
    thoraxSwivelPivot.name = "trex_thorax_swivel_pivot";
    thoraxSwivelPivot.position.copy(waistHingeLocalPos);
    hardwarePivot.add(thoraxSwivelPivot);
    addonState.thoraxSwivelPivot = thoraxSwivelPivot;

    const seenLabelKeys = new Set();
    const pushAnchor = (key, title, color, posVec, parentObj = hardwarePivot) => {
      if (seenLabelKeys.has(key)) return;
      seenLabelKeys.add(key);
      const anchorObj = new THREE.Object3D();
      anchorObj.name = `hw_label_anchor_${key}`;
      const localOrigin = parentObj === thoraxSwivelPivot
        ? pivotPos.clone().add(waistHingeLocalPos)
        : pivotPos;
      anchorObj.position.copy(posVec).sub(localOrigin);
      parentObj.add(anchorObj);
      addonState.hardwareLabelAnchors.push({ key, title, color, pos: posVec.clone(), anchorObj });
    };

    const mountWaistSwivelServo = (srcPosThree) => {
      const waistPart = buildMG996RServo(THREE, { redHorn: true });
      // Rotate 180 deg around Y so the output spline (local +10 mm X) sits coaxially at the waist hinge (X = +18.0 mm)
      waistPart.rotation.y = Math.PI;
      waistPart.scale.setScalar(hwScale);
      const waistY = srcPosThree ? (srcPosThree.y - pivotPos.y) : (16.0 * hwScale);
      waistPart.position.set((WAIST_HINGE_DX_MM + 10.0) * hwScale, waistY, 0);
      hardwarePivot.add(waistPart);
      if (waistPart.userData && waistPart.userData.waistHorn) {
        addonState.servoRig.waistHorn = waistPart.userData.waistHorn;
      }
      pushAnchor(
        "waist_servo",
        "Waist Swivel MG996R (Vertical Yaw)",
        "#ef4444",
        pivotPos.clone().add(new THREE.Vector3(WAIST_HINGE_DX_MM * hwScale, waistY + 26.0 * hwScale, 0)),
        hardwarePivot
      );
    };

    let hasWaistSwivelServo = false;

    items.forEach((hw) => {
      const name = String(hw.name || "");
      const pos = Array.isArray(hw.pos_mm) ? hw.pos_mm : [0, 0, 20];
      const p = toThree(pos[0], pos[1], pos[2]);

      let part;
      let targetParent = hardwarePivot;
      let customPos = null;

      if (name.includes("DS3218MG")) {
        const sideSign = name.toLowerCase().includes("right") ? 1 : -1;
        part = buildHVHipServo(THREE, sideSign);
        // S-DO-01 / S-DONT-01: Mount hip servo sideways so its output spline points
        // strictly along the lateral hip shaft axis (+/-Z in Three.js) and the horn
        // spins purely 1-DOF around its local spline axis (rotation.y) in the sagittal plane!
        part.rotation.x = sideSign * (Math.PI / 2);
        // Coaxial lock onto hip shaft (CAD X = -12.0 mm, Z = -6.0 mm => hardwarePivot origin):
        // Spline sits at local +10.0 mm X, so body center at local -10.0 mm X gives 0.0 mm disconnect.
        const lateralZ = Math.abs(p.z - pivotPos.z) > 1.0 ? (p.z - pivotPos.z) : (sideSign * 19.7 * hwScale);
        customPos = new THREE.Vector3(-10.0 * hwScale, 0.0, lateralZ);
        if (part.userData && part.userData.hornGroup) {
          if (sideSign < 0) addonState.servoRig.hipHornL = part.userData.hornGroup;
          else addonState.servoRig.hipHornR = part.userData.hornGroup;
        }
        pushAnchor(
          "hip_servos",
          "L/R Hip DS3218MG (Coaxial X=-12, 1-DOF)",
          "#3b82f6",
          pivotPos.clone().add(new THREE.Vector3(0, 18 * hwScale, lateralZ)),
          hardwarePivot
        );
      } else if (name.includes("MG996R")) {
        const lowerName = name.toLowerCase();
        if (lowerName.includes("waist") || lowerName.includes("swivel")) {
          hasWaistSwivelServo = true;
          mountWaistSwivelServo(p);
          return;
        }
        part = buildMG996RServo(THREE);
        targetParent = thoraxSwivelPivot;
        if (part.userData && part.userData.neckHorn) {
          addonState.servoRig.neckHorn = part.userData.neckHorn;
        }
        pushAnchor(
          "neck_servo",
          "MG996R Neck Pitch/Yaw Servo",
          "#94a3b8",
          p.clone().add(new THREE.Vector3(6 * hwScale, 18 * hwScale, 0)),
          thoraxSwivelPivot
        );
      } else if (name.includes("MG90S")) {
        part = buildMG90SMicroServo(THREE);
        targetParent = thoraxSwivelPivot;
        // S-DO-01: Mount MG90S sideways so its output spline points laterally (+Z in Three.js)
        // and its horn spins purely 1-DOF around its spline axis (local rotation.y) driving the jaw pushrod!
        part.rotation.x = Math.PI / 2;
        if (part.userData && part.userData.jawHorn) {
          if (!addonState.servoRig.jawHorn || name.toLowerCase().includes("jaw")) {
            addonState.servoRig.jawHorn = part.userData.jawHorn;
          }
          addonState.servoRig.jawHorns.push(part.userData.jawHorn);
        }
        pushAnchor(
          "jaw_servo",
          "MG90S Jaw / Arm Servos",
          "#38bdf8",
          p.clone().add(new THREE.Vector3(6 * hwScale, 10 * hwScale, 0)),
          thoraxSwivelPivot
        );
      } else if (name.includes("LiPo")) {
        part = buildLiPoBattery(THREE);
        pushAnchor(
          "lipo_battery",
          "2S 1500mAh LiPo (7.4V) + XT60",
          "#eab308",
          p.clone().add(new THREE.Vector3(0, -6 * hwScale, 0)),
          hardwarePivot
        );
      } else if (name.includes("UBEC") || name.includes("Rx") || name.includes("IMU")) {
        part = buildRxUbecImu(THREE);
        targetParent = thoraxSwivelPivot;
        pushAnchor(
          "rx_ubec_imu",
          "Lemon Rx + 8A UBEC + 6-Axis IMU",
          "#4ade80",
          p.clone().add(new THREE.Vector3(0, 4 * hwScale, 0)),
          thoraxSwivelPivot
        );
      } else if (name.includes("608ZZ") || name.includes("Bearing")) {
        part = buildDrivetrainHardware(THREE);
        if (part.userData) {
          if (part.userData.hipAxle) addonState.servoRig.hipAxle = part.userData.hipAxle;
          if (part.userData.tailPulley) addonState.servoRig.tailPulley = part.userData.tailPulley;
        }
        pushAnchor(
          "hip_axle_bearings",
          "Ø8mm Steel Hip Axle + 608ZZ Bearings",
          "#e2e8f0",
          p.clone().add(new THREE.Vector3(0, 0, -34 * hwScale)),
          hardwarePivot
        );
      } else {
        part = new THREE.Mesh(
          new THREE.BoxGeometry(16, 16, 16),
          new THREE.MeshStandardMaterial({ color: 0x94a3b8, transparent: true, opacity: 0.85 })
        );
        if ((p.x - pivotPos.x) > waistHingeLocalPos.x) {
          targetParent = thoraxSwivelPivot;
        }
      }
      part.scale.setScalar(hwScale);
      if (customPos) {
        part.position.copy(customPos);
      } else if (targetParent === thoraxSwivelPivot) {
        part.position.copy(p).sub(pivotPos).sub(waistHingeLocalPos);
      } else {
        part.position.copy(p).sub(pivotPos);
      }
      targetParent.add(part);
    });

    // Always ensure the dedicated vertical Waist-Swivel MG996R servo is present at X = +18.0 mm
    if (!hasWaistSwivelServo) {
      mountWaistSwivelServo(null);
    }

    return group;
  }

  function updateAnimatedServos(phase01, mode) {
    const phase = (((Number(phase01) || 0) % 1) + 1) % 1;
    const activeMode = (mode || addonState.walkMode || "walk") === "run" ? "run" : "walk";
    const isRun = activeMode === "run";
    addonState.lastServoPhase = phase;

    const DEG2RAD = Math.PI / 180;
    const theta = phase * Math.PI * 2;

    // 1. L/R Coaxial DS3218MG Hip Servo Horns (±24° Walk / ±30° Run, 180° out of phase)
    const hipAmpDeg = isRun ? 30.0 : 24.0;
    const hipLDeg = hipAmpDeg * Math.sin(theta);
    const hipRDeg = -hipLDeg;

    // 1b. Vertical Waist-Swivel MG996R Servo + Thorax Swivel Pivot (±7.5° Walk / ±11.5° Run)
    const waistYawAmpDeg = isRun ? 11.5 : 7.5;
    const waistYawDeg = waistYawAmpDeg * Math.sin(theta + 0.10);

    // 2. Gaze-stabilized MG996R Neck / Sway Servo Horn (side-to-side yaw + 2× bob pitch)
    const neckYawDeg = (isRun ? 9.5 : 6.5) * Math.sin(theta - 0.35);
    const neckPitchDeg = (isRun ? 5.0 : 3.2) * Math.cos(theta * 2.0);

    // 3. MG90S Jaw Servo Horn (breathing / roar cycle around current jaw_open_deg)
    const jawSlider = document.getElementById("ps-jaw-slider");
    const baseJawDeg = jawSlider
      ? Number(jawSlider.value)
      : Number(
          (addonState.lastBuild &&
            addonState.lastBuild.parameters &&
            addonState.lastBuild.parameters.jaw_open_deg) ??
            24
        );
    const jawCycleDeg = Math.max(
      0,
      Math.min(42, baseJawDeg + (isRun ? 8.5 : 5.5) * Math.sin(theta - 0.4))
    );

    // 4. Tail Tendon Pulley Wheel (horizontal traveling-wave yaw counter-balance)
    const tailDeg = (isRun ? 14.5 : 10.5) * Math.sin(theta + Math.PI * 0.65);

    // 5. Sync entire internal hardware assembly (pelvis + swiveling front thorax) to walking/running T-Rex!
    const pivot = addonState.hardwarePivot;
    const basePos = addonState.hardwarePivotBasePos;
    const thoraxPivot = addonState.thoraxSwivelPivot;
    if (pivot && basePos) {
      const hwScale = addonState.hardwareScale || 1.0;
      if (addonState.walking3D) {
        const bodyBobMm = (isRun ? -4.2 : -4.0) * Math.cos(2.0 * (theta - 0.075 * Math.PI * 2));
        const runDropMm = isRun ? -5.0 : 0.0;
        const bodyPitchDeg = isRun
          ? -6.5 + 3.0 * Math.sin(2.0 * (theta - 0.05 * Math.PI * 2))
          : -1.5 + 2.2 * Math.sin(2.0 * (theta - 0.05 * Math.PI * 2));
        const sway = -Math.cos(theta - (isRun ? 0.295 : 0.340) * Math.PI * 2);
        const bodyRollDeg = (isRun ? 12.2 : 9.0) * sway;
        const bodyYawDeg = (isRun ? 3.2 : 2.0) * Math.sin(theta);

        pivot.position.set(
          basePos.x,
          basePos.y + (bodyBobMm + runDropMm) * hwScale,
          basePos.z
        );
        pivot.rotation.set(
          bodyRollDeg * DEG2RAD,
          bodyYawDeg * DEG2RAD,
          bodyPitchDeg * DEG2RAD
        );
      } else {
        pivot.position.copy(basePos);
        pivot.rotation.set(0, 0, 0);
      }
      if (thoraxPivot) {
        thoraxPivot.rotation.set(
          0,
          (addonState.walking3D || addonState.servoDemoActive) ? (waistYawDeg * DEG2RAD) : 0,
          0
        );
      }
      pivot.updateMatrixWorld(true);
    }

    const rig = addonState.servoRig;
    if (rig) {
      // STRICT 1-DOF ROTARY SERVO RULE (S-DO-01 / S-DONT-01):
      // Every servo horn spins PURELY around its own local spline axis (rotation.y)!
      // Zero illegal 2-axis flapping, zero up/down floating through servo housings!
      if (rig.hipHornL) rig.hipHornL.rotation.y = -hipLDeg * DEG2RAD;
      if (rig.hipHornR) rig.hipHornR.rotation.y = hipRDeg * DEG2RAD;
      if (rig.waistHorn) rig.waistHorn.rotation.y = waistYawDeg * DEG2RAD;
      // S-DO-02: hipAxle is a stationary Ø8 mm steel dead-axle carrying 608ZZ bearings so L & R legs rotate independently 180° out of phase!
      if (rig.neckHorn) {
        rig.neckHorn.rotation.y = neckYawDeg * DEG2RAD;
      }
      const jawRad = (jawCycleDeg - 18.0) * 1.15 * DEG2RAD;
      if (Array.isArray(rig.jawHorns) && rig.jawHorns.length > 0) {
        rig.jawHorns.forEach((jh) => {
          if (jh) jh.rotation.y = jawRad;
        });
      } else if (rig.jawHorn) {
        rig.jawHorn.rotation.y = jawRad;
      }
      if (rig.tailPulley) rig.tailPulley.rotation.y = tailDeg * DEG2RAD;
    }

    // Update Live Servo Telemetry Readout inside #ps-full-build-legend
    const fmtSigned = (v) => `${v >= 0 ? "+" : ""}${v.toFixed(1)}°`;
    const hipsEl = document.getElementById("ps-fb-telem-hips");
    if (hipsEl) {
      hipsEl.textContent = `L-Hip: ${fmtSigned(hipLDeg)} | R-Hip: ${fmtSigned(hipRDeg)} | Waist: ${fmtSigned(waistYawDeg)}`;
    }
    const auxEl = document.getElementById("ps-fb-telem-aux");
    if (auxEl) {
      auxEl.textContent = `Neck: ${fmtSigned(neckYawDeg)} | Jaw: ${jawCycleDeg.toFixed(1)}° | Tail: ${fmtSigned(tailDeg)}`;
    }

    return { hipLDeg, hipRDeg, waistYawDeg, neckYawDeg, neckPitchDeg, jawCycleDeg, tailDeg };
  }

  function stopServoDemoLoop() {
    addonState.servoDemoActive = false;
    if (addonState.servoDemoRafId !== null) {
      cancelAnimationFrame(addonState.servoDemoRafId);
      addonState.servoDemoRafId = null;
    }
    addonState.servoDemoStartTs = 0;
    const demoBtn = document.getElementById("ps-fb-demo-servos");
    if (demoBtn) {
      demoBtn.classList.remove("active");
      demoBtn.textContent = "▶ Demo All Servos";
    }
  }

  function startServoDemoLoop() {
    if (addonState.walking3D) {
      // Walk/Run 3D is already driving updateAnimatedServos in exact frame sync
      return;
    }
    stopServoDemoLoop();
    addonState.servoDemoActive = true;
    addonState.servoDemoStartTs = performance.now() - addonState.lastServoPhase * (1000 / ((WALK_MODE_HZ[addonState.walkMode] || 1.5) * addonState.walkSpeed));
    const demoBtn = document.getElementById("ps-fb-demo-servos");
    if (demoBtn) {
      demoBtn.classList.add("active");
      demoBtn.textContent = "⏸ Stop Demo";
    }
    const tick = (now) => {
      if (!addonState.servoDemoActive || addonState.walking3D) {
        if (addonState.walking3D) stopServoDemoLoop();
        else addonState.servoDemoRafId = null;
        return;
      }
      const modeHz = WALK_MODE_HZ[addonState.walkMode] || 1.5;
      const elapsedSec = (now - addonState.servoDemoStartTs) / 1000.0;
      const phase = ((elapsedSec * modeHz * addonState.walkSpeed) % 1 + 1) % 1;
      updateAnimatedServos(phase, addonState.walkMode);
      const ctx = window.__STUDIO_THREE__;
      if (ctx && ctx.renderer && ctx.scene && ctx.camera) {
        ctx.renderer.render(ctx.scene, ctx.camera);
      }
      addonState.servoDemoRafId = requestAnimationFrame(tick);
    };
    addonState.servoDemoRafId = requestAnimationFrame(tick);
  }

  function applyFullBuildCoverOpacity(opacityVal) {
    const ctx = window.__STUDIO_THREE__;
    const mesh = ctx && ctx.ringMesh;
    if (!mesh || !mesh.material) return;
    const mat = mesh.material;
    if (!addonState.fullBuildSavedMaterial || addonState.fullBuildSavedMaterial.mat !== mat) {
      addonState.fullBuildSavedMaterial = {
        mat,
        transparent: Boolean(mat.transparent),
        opacity: typeof mat.opacity === "number" ? mat.opacity : 1.0,
        depthWrite: typeof mat.depthWrite === "boolean" ? mat.depthWrite : true,
      };
    }
    const clamped = Math.max(0.15, Math.min(1.0, Number(opacityVal)));
    const isTranslucent = clamped < 0.99;
    mat.transparent = isTranslucent;
    mat.opacity = clamped;
    mat.depthWrite = !isTranslucent;
    mat.needsUpdate = true;
    if (ctx.renderer && ctx.scene && ctx.camera) ctx.renderer.render(ctx.scene, ctx.camera);
  }

  function restoreFullBuildCoverMaterial() {
    const ctx = window.__STUDIO_THREE__;
    const mesh = ctx && ctx.ringMesh;
    const saved = addonState.fullBuildSavedMaterial;
    if (mesh && mesh.material) {
      const mat = mesh.material;
      if (saved && saved.mat === mat) {
        mat.transparent = saved.transparent;
        mat.opacity = saved.opacity;
        mat.depthWrite = saved.depthWrite;
      } else {
        mat.transparent = false;
        mat.opacity = 1.0;
        mat.depthWrite = true;
      }
      mat.needsUpdate = true;
    }
    addonState.fullBuildSavedMaterial = null;
    if (ctx && ctx.renderer && ctx.scene && ctx.camera) ctx.renderer.render(ctx.scene, ctx.camera);
  }

  function ensureFullBuildDOM() {
    const container = document.getElementById("canvas-container");
    if (!container) return { labelsLayer: null, legendCard: null };

    let labelsLayer = document.getElementById("ps-full-build-labels-layer");
    if (!labelsLayer) {
      labelsLayer = document.createElement("div");
      labelsLayer.id = "ps-full-build-labels-layer";
      labelsLayer.style.display = "none";
      labelsLayer.innerHTML = `<svg id="ps-full-build-svg" class="ps-fb-svg"></svg><div id="ps-full-build-pills"></div>`;
      container.appendChild(labelsLayer);
    }

    let legendCard = document.getElementById("ps-full-build-legend");
    if (!legendCard) {
      legendCard = document.createElement("div");
      legendCard.id = "ps-full-build-legend";
      legendCard.style.display = "none";
      legendCard.innerHTML = `
        <div class="ps-fb-legend-hdr">
          <span>🔧 FULL BUILD X-RAY</span>
          <div class="ps-fb-hdr-actions">
            <button type="button" id="ps-fb-demo-servos" class="ps-fb-mini-btn" title="Continuously sweep all 3D servo horns, hip axle & tail tendon pulley">▶ Demo All Servos</button>
            <button type="button" id="ps-fb-labels-toggle" class="ps-fb-mini-btn active" title="Toggle 3D hardware callout labels">🏷 Labels: ON</button>
          </div>
        </div>
        <div class="ps-fb-telemetry" id="ps-fb-telemetry-bar">
          <div class="ps-fb-telem-row" id="ps-fb-telem-hips">L-Hip: +0.0° | R-Hip: -0.0° | Waist: +0.0°</div>
          <div class="ps-fb-telem-row" id="ps-fb-telem-aux">Neck: +0.0° | Jaw: 24.0° | Tail: +0.0°</div>
        </div>
        <div class="ps-fb-slider-row">
          <div class="ps-fb-slider-meta">
            <span>Cover Opacity</span>
            <strong id="ps-fb-opacity-val">34% X-Ray</strong>
          </div>
          <input type="range" id="ps-fb-opacity-slider" min="15" max="100" step="1" value="34" />
          <div class="ps-fb-slider-ends"><span>15% X-Ray</span><span>100% Solid Cover</span></div>
        </div>
        <div class="ps-fb-howitworks">
          <strong>How It Works (v14.1):</strong> Coaxial DS3218MG Hips (X=-12) → Vertical Waist-Swivel MG996R (X=+18) → 45° Cam-Slot Foot-Pitch + Plantar Toe-Curl Hooks → Zero Body X-Surge
        </div>
      `;
      container.appendChild(legendCard);

      const demoBtn = legendCard.querySelector("#ps-fb-demo-servos");
      if (demoBtn) {
        demoBtn.addEventListener("click", () => {
          if (addonState.walking3D) {
            const walkBtn = document.getElementById("toggle-walk-3d-btn");
            if (walkBtn) walkBtn.click();
            return;
          }
          if (addonState.servoDemoActive) stopServoDemoLoop();
          else startServoDemoLoop();
        });
      }

      const opSlider = legendCard.querySelector("#ps-fb-opacity-slider");
      const opVal = legendCard.querySelector("#ps-fb-opacity-val");
      if (opSlider) {
        opSlider.addEventListener("input", () => {
          const pct = parseInt(opSlider.value, 10) || 34;
          addonState.fullBuildCoverOpacity = pct / 100.0;
          if (opVal) opVal.textContent = pct >= 99 ? "100% Solid" : `${pct}% X-Ray`;
          if (addonState.fullBuildMode) applyFullBuildCoverOpacity(addonState.fullBuildCoverOpacity);
        });
      }

      const lblBtn = legendCard.querySelector("#ps-fb-labels-toggle");
      if (lblBtn) {
        lblBtn.addEventListener("click", () => {
          addonState.fullBuildShowLabels = !addonState.fullBuildShowLabels;
          lblBtn.classList.toggle("active", addonState.fullBuildShowLabels);
          lblBtn.textContent = addonState.fullBuildShowLabels ? "🏷 Labels: ON" : "🏷 Labels: OFF";
          const layer = document.getElementById("ps-full-build-labels-layer");
          if (layer) layer.style.display = (addonState.fullBuildMode && addonState.fullBuildShowLabels) ? "block" : "none";
          if (addonState.fullBuildMode && addonState.fullBuildShowLabels) {
            startFullBuildLabelLoop();
          } else {
            stopFullBuildLabelLoop();
          }
        });
      }
    }

    return { labelsLayer, legendCard };
  }

  function rebuildFullBuildCalloutNodes() {
    const { labelsLayer } = ensureFullBuildDOM();
    if (!labelsLayer) return;
    const svg = labelsLayer.querySelector("#ps-full-build-svg");
    const pillsHost = labelsLayer.querySelector("#ps-full-build-pills");
    if (!svg || !pillsHost) return;

    svg.innerHTML = "";
    pillsHost.innerHTML = "";

    const ns = "http://www.w3.org/2000/svg";
    addonState.hardwareLabelAnchors.forEach((anchor, idx) => {
      const line = document.createElementNS(ns, "line");
      line.setAttribute("class", "ps-fb-leader");
      line.setAttribute("stroke", anchor.color || "#38bdf8");
      line.setAttribute("stroke-width", "1.4");
      line.setAttribute("stroke-dasharray", "3 2");
      line.dataset.idx = String(idx);
      svg.appendChild(line);

      const dot = document.createElementNS(ns, "circle");
      dot.setAttribute("r", "3.6");
      dot.setAttribute("fill", anchor.color || "#38bdf8");
      dot.setAttribute("stroke", "#0f172a");
      dot.setAttribute("stroke-width", "1.2");
      dot.dataset.idx = String(idx);
      svg.appendChild(dot);

      const pill = document.createElement("div");
      pill.className = "ps-fb-callout";
      pill.dataset.idx = String(idx);
      pill.innerHTML = `<span class="ps-fb-dot" style="background:${anchor.color || "#38bdf8"}"></span><span>${anchor.title}</span>`;
      pillsHost.appendChild(pill);
    });
  }

  function stopFullBuildLabelLoop() {
    if (addonState.fullBuildRafId !== null) {
      cancelAnimationFrame(addonState.fullBuildRafId);
      addonState.fullBuildRafId = null;
    }
  }

  function updateFullBuildLabelsOnce() {
    const ctx = window.__STUDIO_THREE__;
    const container = document.getElementById("canvas-container");
    const labelsLayer = document.getElementById("ps-full-build-labels-layer");
    if (!ctx || !ctx.camera || !container || !labelsLayer) return;

    const w = container.clientWidth;
    const h = container.clientHeight;
    if (w <= 0 || h <= 0) return;

    const svg = labelsLayer.querySelector("#ps-full-build-svg");
    const pillsHost = labelsLayer.querySelector("#ps-full-build-pills");
    if (!svg || !pillsHost) return;

    const lines = svg.querySelectorAll("line.ps-fb-leader");
    const dots = svg.querySelectorAll("circle");
    const pills = pillsHost.querySelectorAll(".ps-fb-callout");
    if (!pills.length) return;

    // Project 3D anchors into 2D viewport pixel coordinates (tracking moving hardwarePivot in real time)
    if (addonState.hardwareGroup) {
      addonState.hardwareGroup.updateMatrixWorld(true);
    }
    const worldPos = ctx.THREE ? new ctx.THREE.Vector3() : null;
    const proj = addonState.hardwareLabelAnchors.map((anchor, idx) => {
      let srcVec = anchor.pos;
      if (worldPos && anchor.anchorObj && typeof anchor.anchorObj.getWorldPosition === "function") {
        anchor.anchorObj.getWorldPosition(worldPos);
        srcVec = worldPos;
      }
      const v = srcVec.clone().project(ctx.camera);
      const sx = (v.x * 0.5 + 0.5) * w;
      const sy = (-v.y * 0.5 + 0.5) * h;
      const inFront = v.z >= -1 && v.z <= 1;
      return { idx, sx, sy, inFront, side: sx < w * 0.5 ? "left" : "right" };
    });

    // Separate left and right columns vertically so callouts never overlap
    const minTop = 76;
    const minGap = 28;
    const layoutColumn = (list, maxBot) => {
      list.sort((a, b) => a.sy - b.sy);
      let prevY = minTop - minGap;
      list.forEach((item) => {
        let ly = Math.max(minTop, item.sy);
        if (ly < prevY + minGap) ly = prevY + minGap;
        item.ly = ly;
        prevY = ly;
      });
      // Push upward if last item overflows bottom margin
      if (list.length > 0 && list[list.length - 1].ly > maxBot) {
        let nextY = maxBot;
        for (let i = list.length - 1; i >= 0; i--) {
          if (list[i].ly > nextY) list[i].ly = nextY;
          nextY = list[i].ly - minGap;
        }
      }
    };

    const leftCol = proj.filter((p) => p.inFront && p.side === "left");
    const rightCol = proj.filter((p) => p.inFront && p.side === "right");
    layoutColumn(leftCol, Math.max(minTop + 40, h - 72));
    layoutColumn(rightCol, Math.max(minTop + 40, h - 220)); // Leave space for bottom-right legend + telemetry card

    const padX = 12;
    proj.forEach((item) => {
      const line = lines[item.idx];
      const dot = dots[item.idx];
      const pill = pills[item.idx];
      if (!line || !dot || !pill) return;

      if (!item.inFront) {
        line.style.display = "none";
        dot.style.display = "none";
        pill.style.display = "none";
        return;
      }

      line.style.display = "";
      dot.style.display = "";
      pill.style.display = "inline-flex";

      const isLeft = item.side === "left";
      const pillW = pill.offsetWidth || 175;
      const lx = isLeft ? padX : Math.max(padX, w - padX - pillW);
      const ly = Math.max(minTop, Math.min(h - 26, item.ly));
      const anchorEdgeX = isLeft ? lx + pillW : lx;

      pill.style.transform = `translate3d(${Math.round(lx)}px, ${Math.round(ly - 11)}px, 0)`;
      dot.setAttribute("cx", item.sx.toFixed(1));
      dot.setAttribute("cy", item.sy.toFixed(1));
      line.setAttribute("x1", item.sx.toFixed(1));
      line.setAttribute("y1", item.sy.toFixed(1));
      line.setAttribute("x2", anchorEdgeX.toFixed(1));
      line.setAttribute("y2", ly.toFixed(1));
    });
  }

  function startFullBuildLabelLoop() {
    stopFullBuildLabelLoop();
    if (!addonState.fullBuildMode || !addonState.fullBuildShowLabels) return;
    const tick = () => {
      if (!addonState.fullBuildMode || !addonState.fullBuildShowLabels) {
        addonState.fullBuildRafId = null;
        return;
      }
      updateFullBuildLabelsOnce();
      addonState.fullBuildRafId = requestAnimationFrame(tick);
    };
    addonState.fullBuildRafId = requestAnimationFrame(tick);
  }

  function setFullBuildMode(active) {
    const next = Boolean(active);
    addonState.fullBuildMode = next;

    const fbBtn = document.getElementById("toggle-full-build-btn");
    if (fbBtn) fbBtn.classList.toggle("active", next);

    const { labelsLayer, legendCard } = ensureFullBuildDOM();

    if (next) {
      // Force realistic 3D hardware overlay visible
      addonState.showHardwareOverlay = true;
      const hwBtn = document.getElementById("toggle-hardware-overlay");
      if (hwBtn) hwBtn.classList.add("active");
      if (addonState.hardwareGroup) addonState.hardwareGroup.visible = true;

      // Apply semi-transparent X-ray cover opacity
      applyFullBuildCoverOpacity(addonState.fullBuildCoverOpacity);

      // Show legend card & 3D-projected callouts
      if (legendCard) {
        legendCard.style.display = "block";
        const pct = Math.round(addonState.fullBuildCoverOpacity * 100);
        const opSlider = legendCard.querySelector("#ps-fb-opacity-slider");
        const opVal = legendCard.querySelector("#ps-fb-opacity-val");
        if (opSlider) opSlider.value = String(pct);
        if (opVal) opVal.textContent = pct >= 99 ? "100% Solid" : `${pct}% X-Ray`;
      }
      rebuildFullBuildCalloutNodes();
      updateAnimatedServos(addonState.lastServoPhase, addonState.walkMode);
      if (labelsLayer) labelsLayer.style.display = addonState.fullBuildShowLabels ? "block" : "none";
      if (addonState.fullBuildShowLabels) startFullBuildLabelLoop();
    } else {
      // Cleanly restore 100% opaque solid cover, hide labels & legend, stop RAF loops
      stopServoDemoLoop();
      stopFullBuildLabelLoop();
      restoreFullBuildCoverMaterial();
      if (labelsLayer) labelsLayer.style.display = "none";
      if (legendCard) legendCard.style.display = "none";
    }
  }

  function ensureClothViewModal() {
    let modal = document.getElementById("ps-cloth-view-modal");
    if (modal) return modal;
    modal = document.createElement("div");
    modal.id = "ps-cloth-view-modal";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-label", "T-Rex v14.1 Cloth-Finished 3D Render Preview");
    modal.innerHTML = `
      <div class="ps-cloth-card">
        <div class="ps-cloth-hdr">
          <span class="ps-cloth-title">🦖 T-Rex v14.1 — Cloth-Finished Skin Render Preview</span>
          <button type="button" id="ps-cloth-close-btn" class="ps-cloth-close" title="Close preview (Esc)">✕ Close</button>
        </div>
        <div class="ps-cloth-media">
          <img class="ps-cloth-img" src="/uploads/trex_v13_0_cloth_finished_render.jpg" alt="T-Rex v14.1 Cloth-Finished 3D Render" />
        </div>
        <div class="ps-cloth-caption">
          <strong>Tailored Cloth-Skin Draping (v14.1):</strong> The stretch-textured cloth skin drapes seamlessly over the beefy <strong>v14.1 coaxial-driven moving legs</strong> and <strong>organic boat-hull underbelly</strong>, clears the <strong>45° articulated bird-of-prey feet</strong>, and flexes naturally across the <strong>vertical waist-swivel rib cage</strong> (±7.5° Walk / ±11.5° Run) while concealing the internal DS3218MG hip &amp; MG996R waist servos.
        </div>
      </div>
    `;
    document.body.appendChild(modal);
    modal.addEventListener("click", (ev) => {
      if (ev.target === modal) setClothViewModalOpen(false);
    });
    const closeBtn = modal.querySelector("#ps-cloth-close-btn");
    if (closeBtn) {
      closeBtn.addEventListener("click", () => setClothViewModalOpen(false));
    }
    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape" && addonState.clothModalOpen) {
        setClothViewModalOpen(false);
      }
    });
    return modal;
  }

  function setClothViewModalOpen(open) {
    const next = Boolean(open);
    addonState.clothModalOpen = next;
    const modal = ensureClothViewModal();
    modal.classList.toggle("open", next);
    const btn = document.getElementById("toggle-cloth-view-btn");
    if (btn) btn.classList.toggle("active", next);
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
    addonState.hardwarePivot = null;
    addonState.hardwarePivotBasePos = null;
    addonState.thoraxSwivelPivot = null;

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
    addonState.hardwareGroup.visible = addonState.showHardwareOverlay || addonState.fullBuildMode;
    scene.add(addonState.hardwareGroup);

    const initPhase = Number(
      (buildReport.parameters && buildReport.parameters.gait_phase) ?? addonState.lastServoPhase ?? 0.12
    );
    updateAnimatedServos(initPhase, addonState.walkMode);

    const isTrex = Boolean(buildReport && buildReport.generator_mode === "trex_walking_mech");
    if (addonState.fullBuildMode) {
      if (isTrex) {
        applyFullBuildCoverOpacity(addonState.fullBuildCoverOpacity);
        rebuildFullBuildCalloutNodes();
        if (addonState.fullBuildShowLabels) startFullBuildLabelLoop();
      } else {
        setFullBuildMode(false);
      }
    }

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

    const gaitSliderEl = panel.querySelector("#ps-gait-slider");
    if (gaitSliderEl) {
      gaitSliderEl.addEventListener("input", () => {
        updateAnimatedServos(parseFloat(gaitSliderEl.value) || 0, addonState.walkMode);
        const ctx = window.__STUDIO_THREE__;
        if (ctx && ctx.renderer && ctx.scene && ctx.camera) ctx.renderer.render(ctx.scene, ctx.camera);
      });
    }
    const jawSliderEl = panel.querySelector("#ps-jaw-slider");
    if (jawSliderEl) {
      jawSliderEl.addEventListener("input", () => {
        updateAnimatedServos(addonState.lastServoPhase, addonState.walkMode);
        const ctx = window.__STUDIO_THREE__;
        if (ctx && ctx.renderer && ctx.scene && ctx.camera) ctx.renderer.render(ctx.scene, ctx.camera);
      });
    }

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
    const fullBuildBtnEl = document.getElementById("toggle-full-build-btn");
    if (fullBuildBtnEl) fullBuildBtnEl.style.display = isTrex ? "" : "none";
    const clothViewBtnEl = document.getElementById("toggle-cloth-view-btn");
    if (clothViewBtnEl) clothViewBtnEl.style.display = isTrex ? "" : "none";
    if (!isTrex && addonState.fullBuildMode) {
      setFullBuildMode(false);
    }
    if (!isTrex && addonState.clothModalOpen) {
      setClothViewModalOpen(false);
    }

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
      bpImg.src = "/uploads/trex_v14_1_preview.png";
      bpImg.alt = "Walking T-Rex Mech v14.1 Preview";
      if (bpName) bpName.textContent = "trex_v14_1_preview.png";
      if (bpArch) bpArch.textContent = "Walking T-Rex Mech v14.1 (45° Articulated Feet · Zero Body X-Surge · Organic Underbelly · True 2-Piece Waist-Swivel · UNTESTED)";
      if (imgSelect) {
        const match = Array.from(imgSelect.options).find((o) => o.value.includes("trex_v14_1_preview") || o.value.includes("trex_v13_1_preview") || o.value.includes("trex_v12_1_preview") || o.value.includes("trex_v12_0_preview") || o.value.includes("trex_v11_1_preview") || o.value.includes("trex_v11_0_preview") || o.value.includes("trex_v10_1_preview") || o.value.includes("trex_v10_0_preview") || o.value.includes("trex_v9_2_preview") || o.value.includes("trex_v9_1_preview") || o.value.includes("trex_v9_0_preview") || o.value.includes("trex_v8_3_preview") || o.value.includes("trex_v8_2_preview") || o.value.includes("trex_v8_1_preview") || o.value.includes("trex_cutaway_body_ref") || o.value.includes("trex_v4_render"));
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
    // + Scoped styling for Full Build X-Ray 3D callout labels & floating legend card
    const st = document.createElement("style");
    st.textContent = [
      ".ring-folders-strip { max-width: 52%; overflow-x: auto; scrollbar-width: none; }",
      ".ring-tabs-scroll { min-width: 240px; flex: 1 1 240px; }",
      "#ps-full-build-labels-layer { position: absolute; inset: 0; pointer-events: none; z-index: 5; overflow: hidden; }",
      ".ps-fb-svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }",
      ".ps-fb-callout { position: absolute; top: 0; left: 0; display: inline-flex; align-items: center; gap: 6px; padding: 3px 8px; border-radius: 999px; background: rgba(15, 23, 42, 0.86); border: 1px solid rgba(56, 189, 248, 0.42); color: #f1f5f9; font-size: 10.5px; font-weight: 600; white-space: nowrap; box-shadow: 0 2px 8px rgba(0,0,0,0.45); backdrop-filter: blur(5px); will-change: transform; }",
      ".ps-fb-dot { width: 7px; height: 7px; border-radius: 50%; flex: 0 0 7px; }",
      "#ps-full-build-legend { position: absolute; right: 12px; bottom: 12px; z-index: 6; width: 312px; max-width: calc(100% - 24px); padding: 9px 11px; border-radius: 9px; background: rgba(15, 23, 42, 0.88); border: 1px solid rgba(56, 189, 248, 0.42); color: #e2e8f0; font-size: 10.5px; line-height: 1.38; backdrop-filter: blur(8px); box-shadow: 0 6px 20px rgba(0,0,0,0.45); pointer-events: auto; }",
      ".ps-fb-legend-hdr { display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 6px; font-weight: 700; font-size: 10.5px; letter-spacing: 0.05em; color: #38bdf8; }",
      ".ps-fb-hdr-actions { display: inline-flex; align-items: center; gap: 4px; }",
      ".ps-fb-mini-btn { cursor: pointer; font-size: 9.8px; font-weight: 600; padding: 2px 6px; border-radius: 5px; border: 1px solid rgba(148,163,184,0.35); background: rgba(30,41,59,0.85); color: #cbd5e1; white-space: nowrap; }",
      ".ps-fb-mini-btn.active { border-color: rgba(56,189,248,0.65); color: #38bdf8; background: rgba(14,165,233,0.16); }",
      ".ps-fb-telemetry { margin-bottom: 6px; padding: 5px 7px; border-radius: 6px; background: rgba(2, 6, 23, 0.72); border: 1px solid rgba(56, 189, 248, 0.28); font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 9.8px; line-height: 1.45; font-variant-numeric: tabular-nums; }",
      ".ps-fb-telem-row { color: #e2e8f0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }",
      "#ps-fb-telem-hips { color: #38bdf8; font-weight: 600; }",
      "#ps-fb-telem-aux { color: #34d399; }",
      ".ps-fb-slider-row { margin-bottom: 6px; }",
      ".ps-fb-slider-meta { display: flex; justify-content: space-between; font-size: 10px; margin-bottom: 2px; color: #cbd5e1; }",
      ".ps-fb-slider-meta strong { color: #38bdf8; }",
      "#ps-fb-opacity-slider { width: 100%; accent-color: #38bdf8; cursor: pointer; margin: 1px 0; }",
      ".ps-fb-slider-ends { display: flex; justify-content: space-between; font-size: 9px; color: #94a3b8; }",
      ".ps-fb-howitworks { padding-top: 6px; border-top: 1px solid rgba(148,163,184,0.22); font-size: 9.8px; color: #cbd5e1; }",
      ".ps-fb-howitworks strong { color: #34d399; }",
      "#ps-cloth-view-modal { position: fixed; inset: 0; z-index: 9999; display: none; align-items: center; justify-content: center; padding: 20px; background: rgba(2, 6, 23, 0.80); backdrop-filter: blur(8px); }",
      "#ps-cloth-view-modal.open { display: flex; }",
      ".ps-cloth-card { position: relative; width: min(860px, 94vw); max-height: 90vh; display: flex; flex-direction: column; overflow: hidden; border-radius: 14px; background: #0f172a; border: 1px solid rgba(56, 189, 248, 0.45); box-shadow: 0 24px 60px rgba(0, 0, 0, 0.65); color: #e2e8f0; }",
      ".ps-cloth-hdr { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 11px 16px; border-bottom: 1px solid rgba(148, 163, 184, 0.22); background: rgba(15, 23, 42, 0.96); }",
      ".ps-cloth-title { font-size: 13px; font-weight: 700; letter-spacing: 0.03em; color: #38bdf8; }",
      ".ps-cloth-close { cursor: pointer; border: 1px solid rgba(148, 163, 184, 0.35); background: rgba(30, 41, 59, 0.9); color: #e2e8f0; border-radius: 7px; padding: 3px 9px; font-size: 12px; font-weight: 700; }",
      ".ps-cloth-close:hover { border-color: rgba(248, 113, 113, 0.7); color: #fca5a5; }",
      ".ps-cloth-media { display: flex; align-items: center; justify-content: center; background: #020617; padding: 12px; overflow: hidden; }",
      ".ps-cloth-img { max-width: 100%; max-height: 64vh; width: auto; height: auto; border-radius: 8px; object-fit: contain; box-shadow: 0 8px 28px rgba(0, 0, 0, 0.55); }",
      ".ps-cloth-caption { padding: 12px 16px 14px; font-size: 12px; line-height: 1.5; color: #cbd5e1; border-top: 1px solid rgba(148, 163, 184, 0.18); background: rgba(15, 23, 42, 0.94); }",
      ".ps-cloth-caption strong { color: #34d399; }",
    ].join("\n");
    document.head.appendChild(st);

    // Inject "🔩 3D Servos", "🔧 Full Build" & "🚶 Walk 3D" buttons into the 3D viewport toolbar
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
    if (physBtn && !document.getElementById("toggle-full-build-btn")) {
      const fbBtn = document.createElement("button");
      fbBtn.id = "toggle-full-build-btn";
      fbBtn.type = "button";
      fbBtn.className = physBtn.className;
      fbBtn.textContent = "🔧 Full Build";
      fbBtn.title = "Toggle Fully-Built X-Ray + Labeled Hardware Inspector (translucent cover, realistic internal servos/axle/LiPo/Rx/IMU, live 3D callouts & opacity slider)";
      fbBtn.addEventListener("click", () => {
        setFullBuildMode(!addonState.fullBuildMode);
      });
      const anchorHw = document.getElementById("toggle-hardware-overlay") || physBtn;
      anchorHw.insertAdjacentElement("afterend", fbBtn);
    }
    if (physBtn && !document.getElementById("toggle-cloth-view-btn")) {
      const clothBtn = document.createElement("button");
      clothBtn.id = "toggle-cloth-view-btn";
      clothBtn.type = "button";
      clothBtn.className = physBtn.className;
      clothBtn.textContent = "🦖 Cloth View";
      clothBtn.title = "Preview the photorealistic finished cloth-skinned T-Rex v14.1 render";
      clothBtn.addEventListener("click", () => {
        setClothViewModalOpen(!addonState.clothModalOpen);
      });
      const anchorFb = document.getElementById("toggle-full-build-btn") || document.getElementById("toggle-hardware-overlay") || physBtn;
      anchorFb.insertAdjacentElement("afterend", clothBtn);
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
      const anchor3d = document.getElementById("toggle-cloth-view-btn") || document.getElementById("toggle-full-build-btn") || document.getElementById("toggle-hardware-overlay") || physBtn;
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
          modeBtn.title = "Toggle T-Rex v14.1 Dual-Gait mode: 🚶 Walk (45° feet, 0 mm X-surge, 14.9° waist swivel) ↔ 🏃 Run (45° feet, 22.9° waist swivel, 20/20 STABLE)";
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
