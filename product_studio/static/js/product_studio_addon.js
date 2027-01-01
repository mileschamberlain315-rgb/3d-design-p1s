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

  const SPEC_V007_VARIANTS = {
    trex_varA_tendon_apex: {
      baseEdition: "v18.2",
      species: "trex_adult",
      scale: 1.0,
      badge: "Adult T-Rex · Var A (Tendon Apex · Zero-Base Pes)",
      howItWorks:
        "<strong>How It Works (Adult T-Rex Var A · SPEC v007):</strong> 2× DS3218MG Coaxial Hips · <strong>Concealed Internal MG996R Neck Yaw &amp; Pitch</strong> driving a sleek tendon-grooved 6-seg spine · <strong>Zero-Base-Box Articulated Pes A (ArchZ 6.6 mm, 45° lift / ±42° curl)</strong> · MG90S Jaw · MG996R Tail · 15/15 Plates",
      archLabel: "Adult T-Rex Var A: Tendon Apex (SPEC v007 · Zero-Base Articulated Pes · 15/15 Plates · UNTESTED)",
    },
    trex_varB_intellisaurus_gimbal: {
      baseEdition: "v18.2",
      species: "trex_adult",
      scale: 1.0,
      badge: "Adult T-Rex · Var B (Intellisaurus Gimbal · Zero-Base Pes)",
      howItWorks:
        "<strong>How It Works (Adult T-Rex Var B · SPEC v007):</strong> 2× DS3218MG Coaxial Hips · <strong>Concealed Internal MG996R Neck Yaw &amp; Pitch</strong> w/ Nested 2-Axis Intellisaurus Gimbal · <strong>Zero-Base-Box Articulated Pes B</strong> · MG90S Jaw · MG996R Tail · 15/15 Plates",
      archLabel: "Adult T-Rex Var B: Intellisaurus Gimbal (SPEC v007 · Zero-Base Articulated Pes · 15/15 Plates · UNTESTED)",
    },
    trex_varC_biomech_muscular: {
      baseEdition: "v18.2",
      species: "trex_adult",
      scale: 1.0,
      badge: "Adult T-Rex · Var C (Biomech Muscular · Zero-Base Pes)",
      howItWorks:
        "<strong>How It Works (Adult T-Rex Var C · SPEC v007):</strong> 2× DS3218MG Coaxial Hips · <strong>Concealed Internal MG996R Neck Yaw &amp; Pitch</strong> w/ Hyper-Muscular Armored Biomech Shell · <strong>Zero-Base-Box Articulated Pes C</strong> · MG90S Jaw · MG996R Tail · 15/15 Plates",
      archLabel: "Adult T-Rex Var C: Biomech Muscular (SPEC v007 · Zero-Base Articulated Pes · 15/15 Plates · UNTESTED)",
    },
    baby_varA_cute_tendon: {
      baseEdition: "baby_hatchling",
      species: "baby_hatchling",
      scale: 0.65,
      badge: "Baby T-Rex · Var A (Cute Tendon · Zero-Base Pes)",
      howItWorks:
        "<strong>How It Works (Baby T-Rex Var A · SPEC v007):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R)</strong> + Smooth Organic Tendon Shell · <strong>Zero-Base-Box Articulated Cute Pes A (ArchZ 5.1 mm)</strong> · MG90S Jaw · MG90S Tail · 9/9 Plates",
      archLabel: "Baby T-Rex Var A: Cute Tendon (SPEC v007 · Zero-Base Articulated Pes · 9/9 Plates · UNTESTED)",
    },
    baby_varB_intellisaurus_playful: {
      baseEdition: "baby_hatchling",
      species: "baby_hatchling",
      scale: 0.65,
      badge: "Baby T-Rex · Var B (Intellisaurus Playful · Zero-Base Pes)",
      howItWorks:
        "<strong>How It Works (Baby T-Rex Var B · SPEC v007):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R)</strong> + 4-Hinge Intellisaurus Gimbal · <strong>Zero-Base-Box Articulated Cute Pes B (ArchZ 5.2 mm)</strong> · MG90S Jaw · MG90S Tail · 9/9 Plates",
      archLabel: "Baby T-Rex Var B: Intellisaurus Playful (SPEC v007 · Zero-Base Articulated Pes · 9/9 Plates · UNTESTED)",
    },
    baby_varC_chubby_biomech: {
      baseEdition: "baby_hatchling",
      species: "baby_hatchling",
      scale: 0.65,
      badge: "Baby T-Rex · Var C (Chubby Biomech · Zero-Base Pes)",
      howItWorks:
        "<strong>How It Works (Baby T-Rex Var C · SPEC v007):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R)</strong> + Chubby Armored Biomech Shell · <strong>Zero-Base-Box Articulated Cute Pes C (ArchZ 5.3 mm)</strong> · MG90S Jaw · MG90S Tail · 9/9 Plates",
      archLabel: "Baby T-Rex Var C: Chubby Biomech (SPEC v007 · Zero-Base Articulated Pes · 9/9 Plates · UNTESTED)",
    },
    utahraptor_varA_stalker_tendon: {
      baseEdition: "utahraptor",
      species: "utahraptor",
      scale: 0.65,
      badge: "Utahraptor · Var A (Stalker Tendon · Zero-Base Sickle Pes)",
      howItWorks:
        "<strong>How It Works (Utahraptor Var A · SPEC v007):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R)</strong> + Aero Stalker Tendon Spine · <strong>Zero-Base-Box Sickle-Claw Pes A (ArchZ 4.9 mm)</strong> · MG90S Jaw · MG90S Tail · 9/9 Plates",
      archLabel: "Utahraptor Var A: Stalker Tendon (SPEC v007 · Zero-Base Sickle Pes · 9/9 Plates · UNTESTED)",
    },
    utahraptor_varB_intellisaurus_sprint: {
      baseEdition: "utahraptor",
      species: "utahraptor",
      scale: 0.65,
      badge: "Utahraptor · Var B (Intellisaurus Sprint · Zero-Base Sickle Pes)",
      howItWorks:
        "<strong>How It Works (Utahraptor Var B · SPEC v007):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R)</strong> + High-Speed Intellisaurus Gimbal · <strong>Zero-Base-Box Sickle-Claw Pes B</strong> · MG90S Jaw · MG90S Tail · 9/9 Plates",
      archLabel: "Utahraptor Var B: Intellisaurus Sprint (SPEC v007 · Zero-Base Sickle Pes · 9/9 Plates · UNTESTED)",
    },
    utahraptor_varC_sickle_biomech: {
      baseEdition: "utahraptor",
      species: "utahraptor",
      scale: 0.65,
      badge: "Utahraptor · Var C (Sickle Biomech · Zero-Base Sickle Pes)",
      howItWorks:
        "<strong>How It Works (Utahraptor Var C · SPEC v007):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R)</strong> + Armored Sickle-Claw Biomech Shell · <strong>Zero-Base-Box Sickle-Claw Pes C</strong> · MG90S Jaw · MG90S Tail · 9/9 Plates",
      archLabel: "Utahraptor Var C: Sickle Biomech (SPEC v007 · Zero-Base Sickle Pes · 9/9 Plates · UNTESTED)",
    },
    allosaurus_varA_jurassic_tendon: {
      baseEdition: "allosaurus",
      species: "allosaurus",
      scale: 0.65,
      badge: "Allosaurus · Var A (Jurassic Tendon · 48° Jaw · Zero-Base Pes)",
      howItWorks:
        "<strong>How It Works (Allosaurus Var A · SPEC v007):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R)</strong> + Dorsal Tendon Flutes · <strong>MG90S 48° Hatchet Jaw</strong> · <strong>Zero-Base-Box Articulated Pes A (ArchZ 4.9 mm)</strong> · MG90S Tail · 9/9 Plates",
      archLabel: "Allosaurus Var A: Jurassic Tendon (SPEC v007 · 48° Jaw · Zero-Base Pes · 9/9 Plates · UNTESTED)",
    },
    allosaurus_varB_intellisaurus_hatchet: {
      baseEdition: "allosaurus",
      species: "allosaurus",
      scale: 0.65,
      badge: "Allosaurus · Var B (Intellisaurus Hatchet · 48° Jaw · Zero-Base Pes)",
      howItWorks:
        "<strong>How It Works (Allosaurus Var B · SPEC v007):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R)</strong> + Hatchet-Bite Intellisaurus Gimbal · <strong>MG90S 48° Hatchet Jaw</strong> · <strong>Zero-Base-Box Articulated Pes B</strong> · MG90S Tail · 9/9 Plates",
      archLabel: "Allosaurus Var B: Intellisaurus Hatchet (SPEC v007 · 48° Jaw · Zero-Base Pes · 9/9 Plates · UNTESTED)",
    },
    allosaurus_varC_crested_biomech: {
      baseEdition: "allosaurus",
      species: "allosaurus",
      scale: 0.65,
      badge: "Allosaurus · Var C (Crested Biomech · 48° Jaw · Zero-Base Pes)",
      howItWorks:
        "<strong>How It Works (Allosaurus Var C · SPEC v007):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R)</strong> + Crested Armored Carnosaur Shell · <strong>MG90S 48° Hatchet Jaw</strong> · <strong>Zero-Base-Box Articulated Pes C</strong> · MG90S Tail · 9/9 Plates",
      archLabel: "Allosaurus Var C: Crested Biomech (SPEC v007 · 48° Jaw · Zero-Base Pes · 9/9 Plates · UNTESTED)",
    },
  };

  const SPEC_V007_VARIANT_SLUGS = Object.keys(SPEC_V007_VARIANTS);

  const TREX_MODES = new Set([
    "trex_walking_mech",
    "utahraptor_v1_0",
    "allosaurus_v1_0",
    "trex_baby_hatchling",
    "trex_compact_m1",
    "trex_micro_m2",
    ...SPEC_V007_VARIANT_SLUGS,
  ]);

  const PRODUCT_MODES = new Set([
    "trex_walking_mech",
    "utahraptor_v1_0",
    "allosaurus_v1_0",
    "trex_baby_hatchling",
    "trex_compact_m1",
    "trex_micro_m2",
    ...SPEC_V007_VARIANT_SLUGS,
    "rc_engine_hoist",
    "dx8_stand",
    "techdeck_obstacles",
    "rc_crawler_garage",
    "custom_stl_studio",
  ]);

  function isTrexProduct(buildReport) {
    return Boolean(buildReport && TREX_MODES.has(buildReport.generator_mode));
  }

  function getTrexEdition(buildReport) {
    const mode = buildReport && buildReport.generator_mode;
    if (mode && SPEC_V007_VARIANTS[mode]) return mode;
    if (mode === "utahraptor_v1_0") return "utahraptor";
    if (mode === "allosaurus_v1_0") return "allosaurus";
    if (mode === "trex_baby_hatchling") return "baby_hatchling";
    if (mode === "trex_compact_m1") return "compact_m1";
    if (mode === "trex_micro_m2") return "micro_m2";
    return "v18.2";
  }

  const WALK_FRAME_COUNT = 36;
  const WALK_MODE_META = {
    walk:          { label: "🚶 Walk",            playLabel: "🚶 Walk 3D",            hz: 30.0 / 36.0 },
    run:           { label: "🏃 Run",             playLabel: "🏃 Run 3D",             hz: 42.0 / 36.0 },
    sprint:        { label: "🏃‍♂️ Full-Ext Sprint", playLabel: "🏃‍♂️ Full-Ext Sprint 3D", hz: 54.0 / 36.0 },
    squat:         { label: "🦵 Squat",           playLabel: "🦵 Squat 3D",           hz: 24.0 / 36.0 },
    lie_down:      { label: "🛌 Lie Down",        playLabel: "🛌 Lie Down 3D",        hz: 20.0 / 36.0 },
    curl_ball:     { label: "🌀 Curl Ball",       playLabel: "🌀 Curl Ball 3D",       hz: 20.0 / 36.0 },
    omni_demo:     { label: "🎯 Omni Demo",       playLabel: "🎯 Omni Demo 3D",       hz: 14.0 / 36.0 },
    super_balance: { label: "⚖️ Balance",         playLabel: "⚖️ Balance 3D",         hz: 24.0 / 36.0 },
  };
  const WALK_MODE_HZ = {
    walk: 30.0 / 36.0,
    run: 42.0 / 36.0,
    sprint: 54.0 / 36.0,
    squat: 24.0 / 36.0,
    lie_down: 20.0 / 36.0,
    curl_ball: 20.0 / 36.0,
    omni_demo: 14.0 / 36.0,
    super_balance: 24.0 / 36.0,
  };
  function getWalkModeMeta(mode) {
    return WALK_MODE_META[mode] || WALK_MODE_META.walk;
  }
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
    walkFrameEdition: null,
    walkFrames: [],
    walkFrameTelemetry: [],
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
    neckSwivelPivot: null,
    neckPitchPivot: null,
    hardwareScale: 1.0,
    clothModalOpen: false,
    clothSkinEnabled: false,
    clothSavedMaterial: null,
    clothSkinCache: null,
    servoRig: {
      hipHornL: null,
      hipHornR: null,
      hipAxle: null,
      neckYawHorn: null,
      neckPitchHorn: null,
      neckHornL: null,
      neckHornR: null,
      neckTipL: null,
      neckTipR: null,
      neckCtrlL: null,
      neckCtrlR: null,
      neckPushrodL: null,
      neckPushrodR: null,
      jawHorn: null,
      jawHorns: [],
      jawHornTip: null,
      jawPivotCrank: null,
      jawPivotTarget: null,
      jawPushrod: null,
      tailYawHorn: null,
      tailYoke: null,
      tailPulley: null,
      groups: {},
      arrows: {},
    },
    servoBench: {
      open: true,
      values: { l_hip: 0, r_hip: 0, neck_yaw: 0, neck_pitch: 0, jaw: 14, tail_yaw: 0, tail_pitch: 0, hip_splay: 0, eye_blink: 0 },
      activeServoId: null,
      testingServoId: null,
      testRafId: null,
      testStartTs: 0,
      debounceTimer: null,
      abortController: null,
      lastFetchTs: 0,
      lastFetchedKey: null,
      stlCache: new Map(),
      benchOrigGeo: null,
      benchMesh: null,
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

  function getOrCreateHatchlingClothMaterial(THREE) {
    if (addonState.clothSkinCache && addonState.clothSkinCache.material) {
      return addonState.clothSkinCache.material;
    }

    const size = 512;
    const diffCanvas = document.createElement("canvas");
    diffCanvas.width = size;
    diffCanvas.height = size;
    const dctx = diffCanvas.getContext("2d");

    const bumpCanvas = document.createElement("canvas");
    bumpCanvas.width = size;
    bumpCanvas.height = size;
    const bctx = bumpCanvas.getContext("2d");

    // 1. Neutral alabaster-stone silicone elastomer base (anatomical Papo pigments come from vertex colors)
    dctx.fillStyle = "#e4e3dc";
    dctx.fillRect(0, 0, size, size);
    bctx.fillStyle = "#686868";
    bctx.fillRect(0, 0, size, size);

    // 2. Subtle reptilian silicone skin micro-creases & organic dermal grain (zero woven cloth grid)
    let seed = 133791;
    const rand = () => {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 4294967296;
    };

    for (let f = 0; f < 42; f++) {
      const fy = rand() * size;
      const amp = 3.0 + rand() * 5.0;
      const freq = 0.02 + rand() * 0.03;
      const ph = rand() * Math.PI * 2;
      dctx.strokeStyle = f % 2 === 0 ? "rgba(28, 32, 22, 0.14)" : "rgba(232, 226, 208, 0.12)";
      dctx.lineWidth = 1.1 + rand() * 1.2;
      bctx.strokeStyle = f % 2 === 0 ? "rgba(38, 38, 38, 0.28)" : "rgba(210, 210, 210, 0.22)";
      bctx.lineWidth = 1.2 + rand() * 1.2;
      dctx.beginPath();
      bctx.beginPath();
      for (let x = 0; x <= size; x += 16) {
        const y = fy + Math.sin(x * freq + ph) * amp;
        if (x === 0) {
          dctx.moveTo(x, y);
          bctx.moveTo(x, y);
        } else {
          dctx.lineTo(x, y);
          bctx.lineTo(x, y);
        }
      }
      dctx.stroke();
      bctx.stroke();
    }

    // 3. Soft organic Papo-style pigmented mottling patches (tile-wrapped across edges)
    for (let p = 0; p < 64; p++) {
      const px = rand() * size;
      const py = rand() * size;
      const pr = 16 + rand() * 40;
      const isDark = rand() > 0.40;
      [-size, 0, size].forEach((ox) => {
        [-size, 0, size].forEach((oy) => {
          const cx = px + ox;
          const cy = py + oy;
          if (cx < -pr || cx > size + pr || cy < -pr || cy > size + pr) return;
          const grad = dctx.createRadialGradient(cx, cy, 2, cx, cy, pr);
          if (isDark) {
            grad.addColorStop(0, "rgba(30, 35, 24, 0.28)");
            grad.addColorStop(1, "rgba(30, 35, 24, 0.0)");
          } else {
            grad.addColorStop(0, "rgba(235, 224, 194, 0.20)");
            grad.addColorStop(1, "rgba(235, 224, 194, 0.0)");
          }
          dctx.fillStyle = grad;
          dctx.beginPath();
          dctx.arc(cx, cy, pr, 0, Math.PI * 2);
          dctx.fill();
        });
      });
    }

    // 4. Staggered Papo-style polygonal reptilian pebble scales (high-contrast silicone bump relief + specular dome)
    const stepX = 14;
    const stepY = 12;
    for (let row = 0; row < Math.ceil(size / stepY) + 1; row++) {
      for (let col = 0; col < Math.ceil(size / stepX) + 1; col++) {
        const jx = (rand() - 0.5) * 3.8;
        const jy = (rand() - 0.5) * 3.4;
        const cx = ((col * stepX + (row % 2) * (stepX * 0.5) + jx) % size + size) % size;
        const cy = ((row * stepY + jy) % size + size) % size;
        const rx = 4.6 + rand() * 2.8;
        const ry = 3.9 + rand() * 2.4;
        const shade = 0.84 + rand() * 0.26;

        [-size, 0, size].forEach((ox) => {
          [-size, 0, size].forEach((oy) => {
            const sx = cx + ox;
            const sy = cy + oy;
            if (sx < -rx - 2 || sx > size + rx + 2 || sy < -ry - 2 || sy > size + ry + 2) return;

            // Diffuse reptilian scale dome with deep inter-scale crease shadow
            const dg = dctx.createRadialGradient(sx - rx * 0.26, sy - ry * 0.26, 0.5, sx, sy, Math.max(rx, ry));
            const hi = Math.min(255, Math.round(246 * shade));
            const mid = Math.min(255, Math.round(198 * shade));
            dg.addColorStop(0, `rgba(${hi}, ${Math.round(hi * 0.98)}, ${Math.round(hi * 0.92)}, 0.90)`);
            dg.addColorStop(0.68, `rgba(${mid}, ${Math.round(mid * 0.96)}, ${Math.round(mid * 0.86)}, 0.86)`);
            dg.addColorStop(1, "rgba(22, 26, 18, 0.72)");
            dctx.fillStyle = dg;
            dctx.beginPath();
            dctx.ellipse(sx, sy, rx, ry, 0, 0, Math.PI * 2);
            dctx.fill();

            // Crisp silicone elastomer bump dome
            const bg = bctx.createRadialGradient(sx - rx * 0.14, sy - ry * 0.14, 0.4, sx, sy, Math.max(rx, ry));
            bg.addColorStop(0, "rgba(255,255,255,0.96)");
            bg.addColorStop(0.64, "rgba(176,176,176,0.88)");
            bg.addColorStop(1, "rgba(18,18,18,0.98)");
            bctx.fillStyle = bg;
            bctx.beginPath();
            bctx.ellipse(sx, sy, rx, ry, 0, 0, Math.PI * 2);
            bctx.fill();
          });
        });
      }
    }

    const map = new THREE.CanvasTexture(diffCanvas);
    map.wrapS = THREE.RepeatWrapping;
    map.wrapT = THREE.RepeatWrapping;
    map.repeat.set(3.6, 3.6);
    if ("colorSpace" in map && THREE.SRGBColorSpace) {
      map.colorSpace = THREE.SRGBColorSpace;
    }

    const bumpMap = new THREE.CanvasTexture(bumpCanvas);
    bumpMap.wrapS = THREE.RepeatWrapping;
    bumpMap.wrapT = THREE.RepeatWrapping;
    bumpMap.repeat.set(3.6, 3.6);

    const material = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      map,
      bumpMap,
      bumpScale: 2.35,
      vertexColors: true,
      roughness: 0.52,
      metalness: 0.06,
      side: THREE.DoubleSide,
    });

    addonState.clothSkinCache = { map, bumpMap, material };
    return material;
  }

  function applyClothSkinToGeometry(THREE, geo) {
    if (!geo || !geo.attributes || !geo.attributes.position) return;
    if (geo.userData && geo.userData._clothSkinReady && geo.attributes.uv && geo.attributes.color) {
      return;
    }
    if (!geo.attributes.normal) {
      geo.computeVertexNormals();
    }
    geo.computeBoundingBox();
    const bb = geo.boundingBox;
    if (!bb) return;

    const pos = geo.attributes.position;
    const norm = geo.attributes.normal;
    const count = pos.count;

    const minX = bb.min.x;
    const maxX = bb.max.x;
    const spanX = Math.max(1e-3, maxX - minX);
    const minY = bb.min.y;
    const maxY = bb.max.y;
    const spanY = Math.max(1e-3, maxY - minY);
    const midZ = 0.5 * (bb.min.z + bb.max.z);
    const spanZ = Math.max(1e-3, bb.max.z - bb.min.z);

    const uvs = new Float32Array(count * 2);
    const colors = new Float32Array(count * 3);

    // Papo-style pigmented scaly silicone elastomer palette:
    //   Ventral belly / lower throat: warm sandy-cream (#dfd2b3)
    //   Flanks / thighs / tail sides: muted olive-moss taupe (#686b4c)
    //   Snout / brow / cheekbones: warm bronze-olive (#736b4a)
    //   Dorsal spine / tiger-stripe bands / ridge: deep olive-charcoal (#22271d)
    //   Feet / lower toes: dark earthy umber-slate (#3a342a)
    const bellyR = 0.87, bellyG = 0.82, bellyB = 0.70;
    const flankR = 0.41, flankG = 0.42, flankB = 0.30;
    const snoutR = 0.45, snoutG = 0.42, snoutB = 0.29;
    const darkR = 0.13, darkG = 0.15, darkB = 0.11;
    const footR = 0.23, footG = 0.20, footB = 0.16;

    const uvScale = 1.0 / Math.max(48.0, spanY * 0.28);

    for (let i = 0; i < count; i++) {
      const x = pos.getX(i);
      const y = pos.getY(i);
      const z = pos.getZ(i);
      const nx = norm ? norm.getX(i) : 0;
      const ny = norm ? norm.getY(i) : 1;
      const nz = norm ? norm.getZ(i) : 0;

      // Triplanar projection UVs so pebble scales never stretch on flanks, snout, belly, or tail
      const ax = Math.abs(nx);
      const ay = Math.abs(ny);
      const az = Math.abs(nz);
      let u = 0;
      let v = 0;
      if (az >= ax && az >= ay) {
        u = x * uvScale;
        v = y * uvScale;
      } else if (ax >= ay && ax >= az) {
        u = z * uvScale;
        v = y * uvScale;
      } else {
        u = x * uvScale;
        v = z * uvScale;
      }
      uvs[i * 2] = u;
      uvs[i * 2 + 1] = v;

      const x01 = (x - minX) / spanX;
      const y01 = (y - minY) / spanY;
      const zNorm = Math.abs(z - midZ) / (spanZ * 0.5 + 1e-4);

      // Start from warm burnt-orange / amber-rust flank base, shifting warmer on snout/head
      const headWeight = Math.max(0, Math.min(1, (x01 - 0.68) / 0.28));
      let r = flankR + (snoutR - flankR) * headWeight;
      let g = flankG + (snoutG - flankG) * headWeight;
      let b = flankB + (snoutB - flankB) * headWeight;

      // Creamy pale-ochre belly & lower throat/chin shading (world-Y gradient + downward normal)
      const ventralNormal = Math.max(0, Math.min(1, (-ny + 0.18) / 0.85));
      const bellyHeightMask = Math.max(0, Math.min(1, 1.0 - (y01 - 0.26) / 0.44));
      const centerMask = Math.max(0, Math.min(1, 1.15 - zNorm * 0.92));
      const bellyWeight = Math.max(0, Math.min(0.92, ventralNormal * 0.72 + bellyHeightMask * centerMask * 0.52));
      r = r * (1 - bellyWeight) + bellyR * bellyWeight;
      g = g * (1 - bellyWeight) + bellyG * bellyWeight;
      b = b * (1 - bellyWeight) + bellyB * bellyWeight;

      // Mottled charcoal-brown dorsal ridge & organic tiger-stripes across back, tail & brow
      const dorsalNormal = Math.max(0, Math.min(1, (ny - 0.08) / 0.72));
      const heightDorsal = Math.max(0, Math.min(1, (y01 - 0.40) / 0.46));
      const stripeWave = 0.5 + 0.5 * Math.sin(x * 0.145 + Math.sin(y * 0.07 + z * 0.06) * 1.45);
      const mottleWave = 0.5 + 0.5 * Math.cos(x * 0.095 - z * 0.13 + y * 0.08);
      const stripeMask = Math.pow(stripeWave, 2.2) * (0.45 + 0.55 * mottleWave);
      const dorsalWeight = Math.max(
        0,
        Math.min(
          0.86,
          dorsalNormal * heightDorsal * 0.74 +
            stripeMask * Math.max(0, y01 - 0.16) * (1.0 - bellyWeight * 0.85) * 0.56
        )
      );
      r = r * (1 - dorsalWeight) + darkR * dorsalWeight;
      g = g * (1 - dorsalWeight) + darkG * dorsalWeight;
      b = b * (1 - dorsalWeight) + darkB * dorsalWeight;

      // Subtle earthy umber shading on lowest toes/feet
      if (y01 < 0.12) {
        const ftW = (1.0 - y01 / 0.12) * 0.55;
        r = r * (1 - ftW) + footR * ftW;
        g = g * (1 - ftW) + footG * ftW;
        b = b * (1 - ftW) + footB * ftW;
      }

      colors[i * 3] = r;
      colors[i * 3 + 1] = g;
      colors[i * 3 + 2] = b;
    }

    geo.setAttribute("uv", new THREE.BufferAttribute(uvs, 2));
    geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    geo.userData = geo.userData || {};
    geo.userData._clothSkinReady = true;
  }

  function syncActiveMeshSkin(targetMesh) {
    const ctx = window.__STUDIO_THREE__;
    if (!ctx || !ctx.THREE) return;
    const mesh = targetMesh || addonState.walkMesh || (addonState.servoBench && addonState.servoBench.benchMesh) || ctx.ringMesh || (ctx.scene && findMainProductMesh(ctx.scene));
    if (!mesh) return;

    const isTrex = isTrexProduct(addonState.lastBuild);
    if (addonState.clothSkinEnabled && isTrex) {
      const clothMat = getOrCreateHatchlingClothMaterial(ctx.THREE);
      if (mesh.material !== clothMat) {
        addonState.clothSavedMaterial = mesh.material;
        mesh.material = clothMat;
      }
      if (mesh.geometry) {
        applyClothSkinToGeometry(ctx.THREE, mesh.geometry);
      }
      if (addonState.fullBuildMode) {
        applyFullBuildCoverOpacity(addonState.fullBuildCoverOpacity);
      } else {
        clothMat.transparent = false;
        clothMat.opacity = 1.0;
        clothMat.depthWrite = true;
        clothMat.needsUpdate = true;
      }
    } else if (addonState.clothSavedMaterial && mesh.material !== addonState.clothSavedMaterial) {
      mesh.material = addonState.clothSavedMaterial;
      addonState.clothSavedMaterial = null;
      if (addonState.fullBuildMode) {
        applyFullBuildCoverOpacity(addonState.fullBuildCoverOpacity);
      } else if (mesh.material) {
        mesh.material.transparent = false;
        mesh.material.opacity = 1.0;
        mesh.material.depthWrite = true;
        mesh.material.needsUpdate = true;
      }
    }
  }

  function setClothSkinEnabled(active) {
    const next = Boolean(active);
    addonState.clothSkinEnabled = next;
    const btn = document.getElementById("toggle-cloth-view-btn");
    if (btn) {
      btn.classList.toggle("active", next);
      btn.textContent = next ? "🦎 Silicone Skin ✓" : "🦎 Silicone Skin";
    }
    syncActiveMeshSkin();
    const ctx = window.__STUDIO_THREE__;
    if (ctx && ctx.renderer && ctx.scene && ctx.camera) {
      ctx.renderer.render(ctx.scene, ctx.camera);
    }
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
    if (addonState.neckSwivelPivot) {
      addonState.neckSwivelPivot.rotation.set(0, 0, 0);
    }
    if (addonState.neckPitchPivot) {
      addonState.neckPitchPivot.rotation.set(0, 0, 0);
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
      syncActiveMeshSkin(addonState.walkMesh);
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
    addonState.walkFrameTelemetry = [];
    addonState.walkFrameScale = null;
    addonState.walkFrameMode = null;
    addonState.walkFrameEdition = null;
    addonState.walkIdx = 0;
    const btn = document.getElementById("toggle-walk-3d-btn");
    if (btn) {
      btn.textContent = getWalkModeMeta(addonState.walkMode).playLabel;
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
      btn.textContent = getWalkModeMeta(addonState.walkMode).playLabel;
      btn.classList.remove("active");
      return;
    }

    const activeScale = Number(
      (addonState.lastBuild && addonState.lastBuild.parameters && (addonState.lastBuild.parameters.product_scale || addonState.lastBuild.parameters.scale)) || 1.0
    );
    const activeMode = WALK_MODE_META[addonState.walkMode] ? addonState.walkMode : "walk";
    const activeMeta = getWalkModeMeta(activeMode);
    const activeEdition = getTrexEdition(addonState.lastBuild);
    if (
      (addonState.walkFrameScale !== null && Math.abs(addonState.walkFrameScale - activeScale) > 0.01) ||
      (addonState.walkFrameMode !== null && addonState.walkFrameMode !== activeMode) ||
      (addonState.walkFrameEdition !== null && addonState.walkFrameEdition !== activeEdition)
    ) {
      stopAndDisposeWalk3D();
    }

    addonState.walking3D = true;
    stopServoDemoLoop();
    stopServoBenchTest(false);
    btn.classList.add("active");
    const mainMesh = findMainProductMesh(scene);
    if (!mainMesh) { btn.textContent = activeMeta.playLabel; btn.classList.remove("active"); addonState.walking3D = false; return; }
    if (!addonState.origGeometry) {
      addonState.origGeometry = mainMesh.geometry;
      addonState.walkMesh = mainMesh;
    }

    if (addonState.walkFrames.length < WALK_FRAME_COUNT) {
      const fetchFn = ctx.sidecarFetch ? ctx.sidecarFetch : window.fetch.bind(window);
      for (let k = addonState.walkFrames.length; k < WALK_FRAME_COUNT; k++) {
        if (!addonState.walking3D || addonState.walkMode !== activeMode) return;
        btn.textContent = `${activeMeta.label} ${k + 1}/${WALK_FRAME_COUNT}…`;
        const resp = await fetchFn(`/api/trex_pose_stl?phase=${(k / WALK_FRAME_COUNT).toFixed(4)}&scale=${activeScale.toFixed(3)}&mode=${activeMode}&edition=${activeEdition}`);
        if (!resp.ok) throw new Error("HTTP " + resp.status);
        const tHdr = resp.headers && typeof resp.headers.get === "function"
          ? resp.headers.get("X-Trex-Pose-Telemetry")
          : null;
        let parsedTelem = null;
        if (tHdr) {
          try {
            parsedTelem = JSON.parse(tHdr);
          } catch (_) {
            parsedTelem = null;
          }
        }
        const buf = await resp.arrayBuffer();
        if (!addonState.walking3D || addonState.walkMode !== activeMode) return;
        addonState.walkFrames[k] = parseBinaryStlToBufferGeo(THREE, buf);
        addonState.walkFrameTelemetry[k] = parsedTelem;
      }
      addonState.walkFrameScale = activeScale;
      addonState.walkFrameMode = activeMode;
      addonState.walkFrameEdition = activeEdition;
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
        const walkTotalFrames = addonState.walkFrames.length || WALK_FRAME_COUNT;
        const frameIdx = addonState.walkIdx % walkTotalFrames;
        const geo = addonState.walkFrames[frameIdx];
        addonState.walkIdx = (addonState.walkIdx + 1) % walkTotalFrames;
        updateAnimatedServos(
          frameIdx / walkTotalFrames,
          addonState.walkMode,
          addonState.walkFrameTelemetry[frameIdx] || null
        );
        if (geo && addonState.walkMesh) {
          addonState.walkMesh.geometry = geo;
          syncActiveMeshSkin(addonState.walkMesh);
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

    // Red anodized 25T aluminum servo horn dead-centered on the spline shaft (S-DO-01),
    // aligned vertically downward along the femur axis (local sideSign * Z => world -Y)
    // so both the servo horn and femur drive crank rotate 1:1 with the translucent femurs.
    const hornGroup = new THREE.Group();
    hornGroup.name = sideSign < 0 ? "hipHornL" : "hipHornR";
    hornGroup.position.set(10.0, 25.8, 0);
    const hornHub = new THREE.Mesh(new THREE.CylinderGeometry(4.4, 4.4, 3.2, 16), hornRedMat);
    hornGroup.add(hornHub);
    const hornArm = new THREE.Mesh(new THREE.BoxGeometry(6.0, 2.8, 20.0), hornRedMat);
    hornArm.position.set(0, 0, sideSign * 9.0);
    hornGroup.add(hornArm);
    const hornScrew = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 3.8, 12), steelMat);
    hornGroup.add(hornScrew);
    [6.5, 11.5, 16.5].forEach((hz) => {
      const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 3.2, 10), botCapMat);
      hole.position.set(0, 0, sideSign * hz);
      hornGroup.add(hole);
    });
    // Metallic stepped coupler sleeve + femur drive crank arm coaxially coupled to spinning horn
    const couplerSleeve = new THREE.Mesh(new THREE.CylinderGeometry(5.6, 4.6, 7.2, 18), steelMat);
    couplerSleeve.position.set(0, 4.6, 0);
    hornGroup.add(couplerSleeve);
    const couplerCollar = new THREE.Mesh(new THREE.CylinderGeometry(6.8, 6.8, 2.2, 18), gunmetalMat);
    couplerCollar.position.set(0, 7.6, 0);
    hornGroup.add(couplerCollar);
    const femurCrank = new THREE.Mesh(new THREE.BoxGeometry(7.2, 3.4, 26.0), steelMat);
    femurCrank.position.set(0, 8.2, sideSign * 11.0);
    hornGroup.add(femurCrank);
    const femurPin = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 2.1, 6.5, 12), brassMat);
    femurPin.position.set(0, 9.4, sideSign * 21.5);
    hornGroup.add(femurPin);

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
    const hornTip = new THREE.Object3D();
    hornTip.name = "hornTip";
    hornTip.position.set(15.8, 1.5, 0);
    hornGroup.add(hornTip);
    const ballStud = new THREE.Mesh(new THREE.SphereGeometry(2.1, 12, 12), brassMat);
    ballStud.position.copy(hornTip.position);
    hornGroup.add(ballStud);

    g.add(hornGroup);
    g.userData.neckHorn = hornGroup;
    g.userData.hornTip = hornTip;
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
    const jawHornTip = new THREE.Object3D();
    jawHornTip.name = "jawHornTip";
    jawHornTip.position.set(11.2, 1.1, 0);
    jawHornGroup.add(jawHornTip);
    const jawBallStud = new THREE.Mesh(new THREE.SphereGeometry(1.45, 10, 10), brassGearMat);
    jawBallStud.position.copy(jawHornTip.position);
    jawHornGroup.add(jawBallStud);
    g.add(jawHornGroup);
    g.userData.jawHorn = jawHornGroup;
    g.userData.hornTip = jawHornTip;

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

  function buildMetallicPushrod(THREE, radius, colorHex) {
    // Live-articulating metallic pushrod with ball-link rod ends at both tips (pure Cylinder + Sphere + Torus)
    const r = radius || 1.35;
    const g = new THREE.Group();
    const steelMat = new THREE.MeshStandardMaterial({
      color: colorHex || 0xe2e8f0,
      roughness: 0.18,
      metalness: 0.92,
    });
    const rodEndMat = new THREE.MeshStandardMaterial({
      color: 0x1e293b,
      roughness: 0.45,
      metalness: 0.35,
    });
    const brassBallMat = new THREE.MeshStandardMaterial({
      color: 0xd4a017,
      roughness: 0.24,
      metalness: 0.88,
    });

    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1.0, 12), steelMat);
    g.add(shaft);

    const endA = new THREE.Group();
    endA.add(new THREE.Mesh(new THREE.SphereGeometry(r * 1.9, 12, 12), brassBallMat));
    const cupA = new THREE.Mesh(new THREE.TorusGeometry(r * 2.1, r * 0.62, 8, 16), rodEndMat);
    endA.add(cupA);
    g.add(endA);

    const endB = new THREE.Group();
    endB.add(new THREE.Mesh(new THREE.SphereGeometry(r * 1.9, 12, 12), brassBallMat));
    const cupB = new THREE.Mesh(new THREE.TorusGeometry(r * 2.1, r * 0.62, 8, 16), rodEndMat);
    endB.add(cupB);
    g.add(endB);

    g.userData.shaft = shaft;
    g.userData.endA = endA;
    g.userData.endB = endB;
    return g;
  }

  function updatePushrodEndpoints(THREE, rodGroup, pA, pB) {
    if (!rodGroup || !pA || !pB) return;
    const diff = pB.clone().sub(pA);
    const len = diff.length();
    if (len < 1e-3) return;
    const mid = pA.clone().add(pB).multiplyScalar(0.5);
    const dir = diff.clone().divideScalar(len);

    const shaft = rodGroup.userData.shaft;
    const endA = rodGroup.userData.endA;
    const endB = rodGroup.userData.endB;
    if (shaft) {
      shaft.position.copy(mid);
      shaft.scale.set(1, len, 1);
      shaft.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
    }
    if (endA) {
      endA.position.copy(pA);
    }
    if (endB) {
      endB.position.copy(pB);
    }
  }

  function buildCardanUniversalJoint(THREE) {
    // Central 2-DOF Cardan Universal Joint (metallic cross-pin gimbal) at the neck base
    const g = new THREE.Group();
    g.name = "neckCardanGimbal";
    const steelMat = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.22, metalness: 0.90 });
    const darkSteelMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.30, metalness: 0.82 });
    const brassMat = new THREE.MeshStandardMaterial({ color: 0xd4a017, roughness: 0.24, metalness: 0.88 });

    // Input rear yoke (body side)
    const rearHub = new THREE.Mesh(new THREE.CylinderGeometry(5.5, 5.5, 6.0, 16), darkSteelMat);
    rearHub.rotation.z = Math.PI / 2;
    rearHub.position.set(-10.5, 0, 0);
    g.add(rearHub);
    [-6.2, 6.2].forEach((zOff) => {
      const ear = new THREE.Mesh(new THREE.BoxGeometry(10.5, 3.8, 2.6), darkSteelMat);
      ear.position.set(-4.5, 0, zOff);
      g.add(ear);
    });

    // Central brass/steel cross-pin spider (2 perpendicular axes: Y yaw + Z pitch)
    const spiderCore = new THREE.Mesh(new THREE.SphereGeometry(4.4, 14, 14), brassMat);
    g.add(spiderCore);
    const pinY = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 2.1, 16.5, 12), steelMat);
    g.add(pinY);
    const pinZ = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 2.1, 16.5, 12), steelMat);
    pinZ.rotation.x = Math.PI / 2;
    g.add(pinZ);

    // Output front yoke (neck side)
    const frontHub = new THREE.Mesh(new THREE.CylinderGeometry(5.5, 5.5, 6.0, 16), steelMat);
    frontHub.rotation.z = Math.PI / 2;
    frontHub.position.set(10.5, 0, 0);
    g.add(frontHub);
    [-6.2, 6.2].forEach((yOff) => {
      const ear = new THREE.Mesh(new THREE.BoxGeometry(10.5, 2.6, 3.8), steelMat);
      ear.position.set(4.5, yOff, 0);
      g.add(ear);
    });

    return g;
  }

  function buildTailDriveYokeAndBearing(THREE) {
    // Coaxial tail drive yoke + lower thrust bearing coupling vertical tail servo horn into tail root
    const g = new THREE.Group();
    g.name = "tailDriveYoke";
    const chromeMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.16, metalness: 0.92 });
    const raceMat = new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.28, metalness: 0.84 });
    const brassMat = new THREE.MeshStandardMaterial({ color: 0xd4a017, roughness: 0.24, metalness: 0.88 });

    // Lower thrust bearing ring
    const thrustOuter = new THREE.Mesh(new THREE.TorusGeometry(8.2, 1.8, 10, 22), raceMat);
    thrustOuter.rotation.x = Math.PI / 2;
    thrustOuter.position.y = -4.5;
    g.add(thrustOuter);
    const thrustInner = new THREE.Mesh(new THREE.CylinderGeometry(5.2, 5.2, 3.6, 16), chromeMat);
    thrustInner.position.y = -4.5;
    g.add(thrustInner);

    // Coaxial vertical drive shaft + U-yoke clamping tail root spar
    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.2, 14.0, 14), chromeMat);
    g.add(shaft);
    const yokeBridge = new THREE.Mesh(new THREE.BoxGeometry(18.0, 3.4, 14.0), raceMat);
    yokeBridge.position.set(-7.0, 4.5, 0);
    g.add(yokeBridge);
    [-6.0, 6.0].forEach((zArm) => {
      const arm = new THREE.Mesh(new THREE.BoxGeometry(20.0, 4.2, 2.4), chromeMat);
      arm.position.set(-15.0, 4.5, zArm);
      g.add(arm);
    });
    const tailPin = new THREE.Mesh(new THREE.CylinderGeometry(1.8, 1.8, 16.0, 12), brassMat);
    tailPin.rotation.x = Math.PI / 2;
    tailPin.position.set(-22.5, 4.5, 0);
    g.add(tailPin);

    return g;
  }

  const SERVO_BENCH_DEFS_BY_EDITION = {
    "v18.2": [
      {
        id: "l_hip",
        label: "L-Hip",
        model: "DS3218MG",
        torque: "20 kg·cm",
        drives: "Horn → Stepped Coupler → Steel Axle + 608ZZ → Left Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#38bdf8",
      },
      {
        id: "r_hip",
        label: "R-Hip",
        model: "DS3218MG",
        torque: "20 kg·cm",
        drives: "Horn → Stepped Coupler → Steel Axle + 608ZZ → Right Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#60a5fa",
      },
      {
        id: "neck_yaw",
        label: "Neck Yaw (Internal Spine)",
        model: "MG996R Coaxial",
        torque: "11 kg·cm",
        drives: "Concealed Chest Coaxial Horn → 04b Swivel Yoke → 6-Seg Organic Internal Spine",
        min: -22,
        max: 22,
        neutral: 0,
        color: "#f97316",
      },
      {
        id: "neck_pitch",
        label: "Neck Pitch (Internal Tendon)",
        model: "MG996R Thorax",
        torque: "11 kg·cm",
        drives: "Concealed Thorax Tendon Drum → Bell-Mouthed 04b Fairleads → 6-Seg Organic Spine",
        min: -16,
        max: 16,
        neutral: 0,
        color: "#a78bfa",
      },
      {
        id: "jaw",
        label: "Jaw Bite",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Skull Micro Horn → Metallic Jaw Pushrod → Lower Jaw Pivot Crank",
        min: 0,
        max: 38,
        neutral: 14,
        color: "#22d3ee",
      },
      {
        id: "tail_yaw",
        label: "Tail Whip-Wave",
        model: "MG996R",
        torque: "11 kg·cm",
        drives: "Vertical Horn → Coaxial Tail Drive Yoke + Thrust Bearing → 11-Seg Arched Tail",
        min: -20,
        max: 20,
        neutral: 0,
        color: "#f59e0b",
      },
    ],
    "v17.0": [
      {
        id: "l_hip",
        label: "L-Hip",
        model: "DS3218MG",
        torque: "20 kg·cm",
        drives: "Horn → Stepped Coupler → Steel Axle + 608ZZ → Left Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#38bdf8",
      },
      {
        id: "r_hip",
        label: "R-Hip",
        model: "DS3218MG",
        torque: "20 kg·cm",
        drives: "Horn → Stepped Coupler → Steel Axle + 608ZZ → Right Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#60a5fa",
      },
      {
        id: "neck_yaw",
        label: "Neck Yaw (4-Hinge L/R Diff)",
        model: "2× SPT4412LV Bilateral",
        torque: "2× 12 kg·cm",
        drives: "L-Neck Pulls + R-Neck Pushes → 4-Hinge Pushrods + Head Tie-Bars + Cardan Gimbal",
        min: -22,
        max: 22,
        neutral: 0,
        color: "#f97316",
      },
      {
        id: "neck_pitch",
        label: "Neck Pitch (4-Hinge Gaze)",
        model: "2× SPT4412LV Bilateral",
        torque: "2× 12 kg·cm",
        drives: "Both L & R Servos Pull/Push → 4-Hinge Mid-Neck + Gaze-Stabilized Head Tie-Bars",
        min: -15,
        max: 15,
        neutral: 0,
        color: "#a78bfa",
      },
      {
        id: "jaw",
        label: "Jaw Bite",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Skull Micro Horn → Metallic Jaw Pushrod → Lower Jaw Pivot Crank",
        min: 0,
        max: 38,
        neutral: 14,
        color: "#22d3ee",
      },
      {
        id: "tail_yaw",
        label: "Tail Sway",
        model: "MG996R",
        torque: "11 kg·cm",
        drives: "Vertical Horn → Coaxial Tail Drive Yoke + Thrust Bearing → S-Curve Tail Root",
        min: -20,
        max: 20,
        neutral: 0,
        color: "#f59e0b",
      },
    ],
    "utahraptor": [
      {
        id: "l_hip",
        label: "L-Hip",
        model: "MG92B",
        torque: "3.5 kg·cm",
        drives: "Horn → Stepped Coupler → Ø5mm Steel Axle + MR105ZZ → Left Raptor Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#38bdf8",
      },
      {
        id: "r_hip",
        label: "R-Hip",
        model: "MG92B",
        torque: "3.5 kg·cm",
        drives: "Horn → Stepped Coupler → Ø5mm Steel Axle + MR105ZZ → Right Raptor Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#60a5fa",
      },
      {
        id: "neck_yaw",
        label: "Neck Yaw (L/R Differential)",
        model: "2× MG90S Bilateral",
        torque: "2× 2.2 kg·cm",
        drives: "L-Neck Pulls + R-Neck Pushes → Bilateral Pushrods + Cardan Gimbal (5-Seg S-Neck)",
        min: -22,
        max: 22,
        neutral: 0,
        color: "#f97316",
      },
      {
        id: "neck_pitch",
        label: "Neck Pitch (Both Pull/Push)",
        model: "2× MG90S Bilateral",
        torque: "2× 2.2 kg·cm",
        drives: "Both L & R Neck Servos Pull/Push Together → Agile 5-Seg Raptor S-Neck",
        min: -15,
        max: 15,
        neutral: 0,
        color: "#a78bfa",
      },
      {
        id: "jaw",
        label: "Raptor Jaw Bite",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Dromaeosaur Skull Horn → Metallic Jaw Pushrod → Serrated Mandible Crank",
        min: 0,
        max: 38,
        neutral: 20,
        color: "#22d3ee",
      },
      {
        id: "tail_yaw",
        label: "Counterbalance Tail Sway",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Vertical Horn → Coaxial Tail Drive Yoke + Thrust Bearing → 10-Seg Stiffened Tail",
        min: -20,
        max: 20,
        neutral: 0,
        color: "#f59e0b",
      },
    ],
    "allosaurus": [
      {
        id: "l_hip",
        label: "L-Hip",
        model: "MG92B",
        torque: "3.5 kg·cm",
        drives: "Horn → Stepped Coupler → Ø5mm Steel Axle + MR105ZZ → Left Allosaurus Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#38bdf8",
      },
      {
        id: "r_hip",
        label: "R-Hip",
        model: "MG92B",
        torque: "3.5 kg·cm",
        drives: "Horn → Stepped Coupler → Ø5mm Steel Axle + MR105ZZ → Right Allosaurus Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#60a5fa",
      },
      {
        id: "neck_yaw",
        label: "Neck Yaw (L/R Differential)",
        model: "2× MG90S Bilateral",
        torque: "2× 2.2 kg·cm",
        drives: "L-Neck Pulls + R-Neck Pushes → Bilateral Pushrods + Cardan Gimbal",
        min: -22,
        max: 22,
        neutral: 0,
        color: "#f97316",
      },
      {
        id: "neck_pitch",
        label: "Neck Pitch (Both Pull/Push)",
        model: "2× MG90S Bilateral",
        torque: "2× 2.2 kg·cm",
        drives: "Both L & R Neck Servos Pull/Push Together → 4-Seg Jurassic Predator Neck",
        min: -15,
        max: 15,
        neutral: 0,
        color: "#a78bfa",
      },
      {
        id: "jaw",
        label: "48° Hatchet-Bite Jaw",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Brow-Horned Skull Horn → Metallic Jaw Pushrod → Wide 48° Hatchet Mandible",
        min: 0,
        max: 48,
        neutral: 24,
        color: "#22d3ee",
      },
      {
        id: "tail_yaw",
        label: "Tail Counter-Sway",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Vertical Horn → Coaxial Tail Drive Yoke + Thrust Bearing → 10-Seg Allosaurus Tail",
        min: -20,
        max: 20,
        neutral: 0,
        color: "#f59e0b",
      },
    ],
    "baby_hatchling": [
      {
        id: "l_hip",
        label: "L-Hip",
        model: "MG92B",
        torque: "3.5 kg·cm",
        drives: "Horn → Stepped Coupler → Ø5mm Steel Axle + MR105ZZ → Left Baby Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#38bdf8",
      },
      {
        id: "r_hip",
        label: "R-Hip",
        model: "MG92B",
        torque: "3.5 kg·cm",
        drives: "Horn → Stepped Coupler → Ø5mm Steel Axle + MR105ZZ → Right Baby Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#60a5fa",
      },
      {
        id: "neck_yaw",
        label: "Neck Yaw (4-Hinge Bilateral)",
        model: "2× MG90S Bilateral",
        torque: "2× 2.2 kg·cm",
        drives: "L-Neck Pulls + R-Neck Pushes → 4-Hinge Bilateral Pushrods + Cardan Gimbal",
        min: -22,
        max: 22,
        neutral: 0,
        color: "#f97316",
      },
      {
        id: "neck_pitch",
        label: "Neck Pitch (4-Hinge Bilateral)",
        model: "2× MG90S Bilateral",
        torque: "2× 2.2 kg·cm",
        drives: "Both L & R Neck Servos Pull/Push → 4-Hinge Articulated Baby S-Neck",
        min: -15,
        max: 15,
        neutral: 0,
        color: "#a78bfa",
      },
      {
        id: "jaw",
        label: "Baby Jaw Bite",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Oversized Baby Skull Horn → Metallic Jaw Pushrod → Smiling Mandible Crank",
        min: 0,
        max: 38,
        neutral: 24,
        color: "#22d3ee",
      },
      {
        id: "tail_yaw",
        label: "Perky Tail Wag",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Vertical Horn → Coaxial Tail Drive Yoke + Thrust Bearing → 8-Seg Baby Tail",
        min: -20,
        max: 20,
        neutral: 0,
        color: "#f59e0b",
      },
    ],
    "compact_m1": [
      {
        id: "l_hip",
        label: "L-Hip",
        model: "MG92B",
        torque: "3.5 kg·cm",
        drives: "Horn → Stepped Coupler → Ø5mm Steel Axle → Left Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#38bdf8",
      },
      {
        id: "r_hip",
        label: "R-Hip",
        model: "MG92B",
        torque: "3.5 kg·cm",
        drives: "Horn → Stepped Coupler → Ø5mm Steel Axle → Right Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#60a5fa",
      },
      {
        id: "neck_yaw",
        label: "Neck Yaw (L/R Differential)",
        model: "2× MG90S Bilateral",
        torque: "2× 2.2 kg·cm",
        drives: "L-Neck Pulls + R-Neck Pushes → Bilateral Pushrods + Cardan Gimbal",
        min: -22,
        max: 22,
        neutral: 0,
        color: "#f97316",
      },
      {
        id: "neck_pitch",
        label: "Neck Pitch (Both Pull/Push)",
        model: "2× MG90S Bilateral",
        torque: "2× 2.2 kg·cm",
        drives: "Both L & R Neck Servos Pull/Push Together → Bilateral Pushrods",
        min: -15,
        max: 15,
        neutral: 0,
        color: "#a78bfa",
      },
      {
        id: "jaw",
        label: "Jaw Bite",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Skull Micro Horn → Metallic Jaw Pushrod → Lower Jaw Pivot Crank",
        min: 0,
        max: 38,
        neutral: 14,
        color: "#22d3ee",
      },
      {
        id: "tail_yaw",
        label: "Tail Sway",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Vertical Horn → Coaxial Tail Drive Yoke + Thrust Bearing → Tail Root",
        min: -20,
        max: 20,
        neutral: 0,
        color: "#f59e0b",
      },
    ],
    "micro_m2": [
      {
        id: "l_hip",
        label: "L-Hip",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Horn → Stepped Coupler → Ø4mm Steel Axle → Left Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#38bdf8",
      },
      {
        id: "r_hip",
        label: "R-Hip",
        model: "MG90S",
        torque: "2.2 kg·cm",
        drives: "Horn → Stepped Coupler → Ø4mm Steel Axle → Right Femur Crank",
        min: -35,
        max: 35,
        neutral: 0,
        color: "#60a5fa",
      },
      {
        id: "neck_yaw",
        label: "Neck Yaw (L/R Differential)",
        model: "2× ES9051 Bilateral",
        torque: "2× 0.8 kg·cm",
        drives: "L-Neck Pulls + R-Neck Pushes → Bilateral Pushrods + Cardan Gimbal",
        min: -22,
        max: 22,
        neutral: 0,
        color: "#f97316",
      },
      {
        id: "neck_pitch",
        label: "Neck Pitch (Both Pull/Push)",
        model: "2× ES9051 Bilateral",
        torque: "2× 0.8 kg·cm",
        drives: "Both L & R Neck Servos Pull/Push Together → Bilateral Pushrods",
        min: -15,
        max: 15,
        neutral: 0,
        color: "#a78bfa",
      },
      {
        id: "jaw",
        label: "Jaw Bite",
        model: "ES9051 4.3g",
        torque: "0.8 kg·cm",
        drives: "Skull Micro Horn → Metallic Jaw Pushrod → Lower Jaw Pivot Crank",
        min: 0,
        max: 38,
        neutral: 14,
        color: "#22d3ee",
      },
    ],
  };

  const EDITION_META = {
    "v18.2": {
      badge: "v18.2 (Organic Sculpt Spine)",
      servoCount: 6,
      howItWorks:
        "<strong>How It Works (Adult Apex v18.2 1.00×):</strong> 2× DS3218MG Coaxial Hips (Stepped Coupler + Axle) · <strong>Concealed Internal MG996R Neck Yaw (+66mm) &amp; Pitch (+15mm)</strong> driving a <strong>Hinge-Free 6-Seg Organic Internal Spine</strong> via bell-mouthed 04b fairleads · Refined 3-Toed Talons · MG90S Jaw Pushrod · MG996R 11-Seg Flared-Collar Whip-Wave Tail · Gate 5B COM +9.45 mm",
    },
    "v17.0": {
      badge: "v17.0 (Reworked Neck & Skull)",
      servoCount: 6,
      howItWorks:
        "<strong>How It Works (Adult Apex v17.0 1.00×):</strong> 2× DS3218MG Coaxial Hips (Stepped Coupler + Axle) · <strong>2× Bilateral SPT4412LV Neck Servos (L &amp; R Sides)</strong> driving the <strong>Reworked Intellisaurus 4-Hinge Neck &amp; Sculpted Skull</strong> · MG90S Jaw Pushrod · MG996R S-Curve Tail Yoke · Gate 5B COM +11.89 mm",
    },
    "utahraptor": {
      badge: "Utahraptor v1.0 #010 (Sickle Claw)",
      servoCount: 6,
      howItWorks:
        "<strong>How It Works (Utahraptor v1.0 #010):</strong> 2× MG92B Coaxial Hips + Raised 10.67 mm Digit-II Sickle Claw Feet · <strong>2× Bilateral MG90S Neck Servos (L &amp; R Sides)</strong> driving a <strong>5-Seg Agile Raptor S-Neck</strong> · MG90S Serrated Jaw · MG90S Stiffened Counterbalance Tail · 2S 500mAh LiPo",
    },
    "allosaurus": {
      badge: "Allosaurus v1.0 #011 (Brow Horns · 48° Jaw)",
      servoCount: 6,
      howItWorks:
        "<strong>How It Works (Allosaurus v1.0 #011):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R Sides)</strong> + Lacrimal Brow-Horned Skull · <strong>MG90S 48° Hatchet-Bite Jaw</strong> · MG90S Tail Counter-Sway · 2S 500mAh LiPo",
    },
    "baby_hatchling": {
      badge: "Baby Hatchling #009C (~420mm · Cute)",
      servoCount: 6,
      howItWorks:
        "<strong>How It Works (Baby Hatchling #009C Cute Edition):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R Sides)</strong> driving a <strong>4-Hinge Articulated Baby Neck</strong> + Cardan Gimbal · MG90S Oversized Baby Jaw · MG90S Perky Tail Wag · 2S 500mAh LiPo",
    },
    "compact_m1": {
      badge: "Compact M1.1 (0.65×)",
      servoCount: 6,
      howItWorks:
        "<strong>How It Works (Compact M1.1 0.65×):</strong> 2× MG92B Coaxial Hips · <strong>2× Bilateral MG90S Neck Servos (L &amp; R Sides)</strong> with Differential Pushrods + Cardan Gimbal · MG90S Jaw Pushrod · MG90S Tail Drive Yoke + Thrust Bearing",
    },
    "micro_m2": {
      badge: "Desktop Micro M2.1 (0.48×)",
      servoCount: 5,
      howItWorks:
        "<strong>How It Works (Micro M2.1 0.48×):</strong> 2× MG90S Coaxial Hips · <strong>2× Bilateral ES9051 4.3g Neck Servos (L &amp; R Sides)</strong> with Differential Pushrods + Cardan Gimbal · ES9051 Jaw Pushrod · 2S 300mAh LiPo",
    },
  };

  SPEC_V007_VARIANT_SLUGS.forEach((vslug) => {
    const vmeta = SPEC_V007_VARIANTS[vslug];
    SERVO_BENCH_DEFS_BY_EDITION[vslug] = SERVO_BENCH_DEFS_BY_EDITION[vmeta.baseEdition] || SERVO_BENCH_DEFS_BY_EDITION["v18.2"];
    EDITION_META[vslug] = {
      badge: vmeta.badge,
      servoCount: 6,
      howItWorks: vmeta.howItWorks,
    };
  });

  const OMNI_POSTURE_BENCH_DEFS = [
    {
      id: "tail_pitch",
      label: "Tail Pitch",
      model: "Omni Tendon",
      torque: "11 kg·cm",
      drives: "Vertical Tail Articulation (-28° tuck ↔ +38° counterbalance)",
      min: -28,
      max: 38,
      neutral: 0,
      color: "#fb923c",
    },
    {
      id: "hip_splay",
      label: "Hip Splay",
      model: "Omni Stance",
      torque: "20 kg·cm",
      drives: "Bilateral Hip Abduction / Wide Stance Splay (0°..+18°)",
      min: 0,
      max: 18,
      neutral: 0,
      color: "#34d399",
    },
    {
      id: "eye_blink",
      label: "👁️ Eye Blink",
      model: "Micro Eyelid",
      torque: "2.2 kg·cm",
      drives: "Articulated Upper/Lower Eyelids (0% open ↔ 100% closed)",
      min: 0,
      max: 100,
      neutral: 0,
      unit: "%",
      color: "#a855f7",
    },
  ];

  const SERVO_BENCH_QUICK_POSES = [
    {
      id: "squat",
      label: "🦵 Squat",
      title: "Deep omni squat pose (L/R Hip -35°, Neck Pitch -10°, Tail Pitch +4°, Hip Splay +8°)",
      values: { l_hip: -35, r_hip: -35, neck_pitch: -10, tail_pitch: 4, hip_splay: 8 },
    },
    {
      id: "tail_up",
      label: "🎯 Tail Up",
      title: "High counterbalance tail sweep (Tail Pitch +35°, Tail Yaw 0°, Hip Splay +6°)",
      values: { tail_pitch: 35, tail_yaw: 0, hip_splay: 6 },
    },
    {
      id: "tail_down",
      label: "🎯 Tail Down",
      title: "Low tail tuck sweep (Tail Pitch -26°, Tail Yaw 0°, Hip Splay +6°)",
      values: { tail_pitch: -26, tail_yaw: 0, hip_splay: 6 },
    },
    {
      id: "wide_splay",
      label: "🦵 Wide Splay",
      title: "Wide stance abduction splay (Hip Splay +18°, L/R Hip -18°, Tail Yaw +16°, Neck Yaw -16°)",
      values: { hip_splay: 18, l_hip: -18, r_hip: -18, tail_yaw: 16, neck_yaw: -16 },
    },
    {
      id: "roar",
      label: "🦖 Roar",
      title: "Apex roar pose (Jaw 38° / 48° Allosaurus, Neck Pitch +14°, Tail Pitch +22°, Hip Splay +10°)",
      values: { jaw: 38, neck_pitch: 14, tail_pitch: 22, hip_splay: 10 },
      allosaurusJaw: 48,
    },
    {
      id: "blink",
      label: "👁️ Blink",
      title: "Articulated eyelid blink pose (Eye Blink 100%, Neck Yaw +10°, Jaw 10°)",
      values: { eye_blink: 100, neck_yaw: 10, jaw: 10 },
    },
  ];

  function getActiveServoBenchDefs() {
    const ed = getTrexEdition(addonState.lastBuild);
    const baseDefs = SERVO_BENCH_DEFS_BY_EDITION[ed] || SERVO_BENCH_DEFS_BY_EDITION["v18.2"];
    return baseDefs.concat(OMNI_POSTURE_BENCH_DEFS);
  }

  function buildServoHighlightArrow(THREE, originVec, dirVec, lengthMm, hexColor) {
    const g = new THREE.Group();
    g.visible = false;
    const dir = dirVec.clone().normalize();
    const len = Math.max(12, lengthMm);
    const mat = new THREE.MeshBasicMaterial({
      color: hexColor,
      transparent: true,
      opacity: 0.94,
      depthTest: false,
    });
    // Glowing halo ring around servo spline
    const ring = new THREE.Mesh(new THREE.TorusGeometry(9.5, 1.45, 10, 28), mat);
    ring.position.copy(originVec);
    ring.renderOrder = 999;
    g.add(ring);

    // Shaft + arrowhead pointing toward the exact driven part (pure Cylinder + Cone, no ArrowHelper dependency)
    const headLen = Math.min(14, len * 0.34);
    const shaftLen = Math.max(4, len - headLen);
    const arrowGrp = new THREE.Group();
    arrowGrp.position.copy(originVec);
    arrowGrp.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);

    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, shaftLen, 12), mat);
    shaft.position.set(0, shaftLen * 0.5, 0);
    shaft.renderOrder = 999;
    arrowGrp.add(shaft);

    const head = new THREE.Mesh(new THREE.CylinderGeometry(0, 4.2, headLen, 14), mat);
    head.position.set(0, shaftLen + headLen * 0.5, 0);
    head.renderOrder = 999;
    arrowGrp.add(head);

    g.add(arrowGrp);
    return g;
  }

  function setServoHighlight(servoId) {
    const rig = addonState.servoRig;
    addonState.servoBench.activeServoId = servoId || null;
    if (!rig) return;
    Object.keys(rig.arrows || {}).forEach((id) => {
      const arr = rig.arrows[id];
      if (arr) arr.visible = Boolean(servoId && id === servoId);
    });
    Object.keys(rig.groups || {}).forEach((id) => {
      const grp = rig.groups[id];
      if (!grp) return;
      const isActive = Boolean(servoId && id === servoId);
      grp.traverse((obj) => {
        if (!obj.isMesh || !obj.material || !("emissive" in obj.material)) return;
        if (!obj.userData._origEmissiveHex && obj.material.emissive) {
          obj.userData._origEmissiveHex = obj.material.emissive.getHex();
          obj.userData._origEmissiveInt = obj.material.emissiveIntensity || 0;
        }
        if (isActive) {
          obj.material.emissive.setHex(id === "neck_yaw" || id === "tail_yaw" ? 0xf59e0b : 0x06b6d4);
          obj.material.emissiveIntensity = 0.55;
        } else if (obj.userData._origEmissiveHex !== undefined) {
          obj.material.emissive.setHex(obj.userData._origEmissiveHex);
          obj.material.emissiveIntensity = obj.userData._origEmissiveInt;
        }
      });
    });
    // Highlight matching row in Test Bench drawer
    const drawer = document.getElementById("ps-servo-bench-list");
    if (drawer) {
      drawer.querySelectorAll(".ps-sb-row").forEach((row) => {
        row.classList.toggle("active", Boolean(servoId && row.dataset.servoId === servoId));
      });
    }
    const ctx = window.__STUDIO_THREE__;
    if (ctx && ctx.renderer && ctx.scene && ctx.camera) {
      ctx.renderer.render(ctx.scene, ctx.camera);
    }
  }

  function buildExactServoMesh(THREE, bx, by, bz, opts) {
    const o = opts || {};
    const g = new THREE.Group();
    const bodyColor = o.bodyColor !== undefined ? o.bodyColor : 0x1e293b;
    const accentColor = o.accentColor !== undefined ? o.accentColor : 0x1d4ed8;
    const hornColor = o.hornColor !== undefined ? o.hornColor : 0xdc2626;
    const axisCad = String(o.axisCad || "+Z").toUpperCase();
    const translucent = Boolean(o.translucent);

    const bodyMat = new THREE.MeshStandardMaterial({
      color: bodyColor,
      roughness: translucent ? 0.28 : 0.58,
      metalness: translucent ? 0.14 : 0.22,
      transparent: translucent,
      opacity: translucent ? 0.80 : 1.0,
    });
    const accentMat = new THREE.MeshStandardMaterial({
      color: accentColor,
      roughness: 0.26,
      metalness: 0.72,
    });
    const brassMat = new THREE.MeshStandardMaterial({ color: 0xd4a017, roughness: 0.24, metalness: 0.88 });
    const steelMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.20, metalness: 0.90 });
    const hornMat = new THREE.MeshStandardMaterial({ color: hornColor, roughness: 0.24, metalness: 0.78 });

    // Main servo housing sized strictly to exact CAD box_mm (Three: bx=dx, by=dz, bz=dy)
    const core = new THREE.Mesh(new THREE.BoxGeometry(bx, by, bz), bodyMat);
    g.add(core);

    // Recessed anodized mid-band strictly flush inside (bx, by, bz)
    const band = new THREE.Mesh(
      new THREE.BoxGeometry(bx * 0.96, by * 0.42, bz * 0.96),
      accentMat
    );
    g.add(band);

    // Output spline mount positioned on the exact outboard spline face
    const hornMount = new THREE.Group();
    const off = o.splineOffset || new THREE.Vector3(0, 0, 0);
    if (axisCad === "+Y") {
      // CAD +Y => Three -Z face
      hornMount.position.set(
        Math.max(-bx * 0.4, Math.min(bx * 0.4, off.x)),
        Math.max(-by * 0.4, Math.min(by * 0.4, off.y)),
        -bz * 0.5
      );
      hornMount.rotation.x = -Math.PI / 2;
    } else if (axisCad === "-Y") {
      // CAD -Y => Three +Z face
      hornMount.position.set(
        Math.max(-bx * 0.4, Math.min(bx * 0.4, off.x)),
        Math.max(-by * 0.4, Math.min(by * 0.4, off.y)),
        bz * 0.5
      );
      hornMount.rotation.x = Math.PI / 2;
    } else {
      // CAD +Z => Three +Y face
      hornMount.position.set(
        Math.max(-bx * 0.4, Math.min(bx * 0.4, off.x)),
        by * 0.5,
        Math.max(-bz * 0.4, Math.min(bz * 0.4, off.z))
      );
      hornMount.rotation.set(0, 0, 0);
    }
    g.add(hornMount);

    const minDim = Math.max(6.0, Math.min(bx, by, bz));
    const splineR = Math.min(3.2, minDim * 0.16);
    const turret = new THREE.Mesh(
      new THREE.CylinderGeometry(splineR * 1.45, splineR * 1.6, 2.2, 14),
      bodyMat
    );
    turret.position.y = 1.1;
    hornMount.add(turret);

    const spline = new THREE.Mesh(
      new THREE.CylinderGeometry(splineR * 0.85, splineR * 0.85, 2.6, 14),
      brassMat
    );
    spline.position.y = 2.6;
    hornMount.add(spline);

    // Pure 1-DOF rotating servo horn (spins around local rotation.y!)
    const hornGroup = new THREE.Group();
    hornGroup.name = o.hornName || "servoHorn";
    hornGroup.position.y = 3.8;
    const armLen = o.hornArmLen || Math.max(10.0, Math.min(20.0, Math.max(bx, by, bz) * 0.48));
    const hub = new THREE.Mesh(
      new THREE.CylinderGeometry(splineR * 1.25, splineR * 1.25, 2.2, 14),
      hornMat
    );
    hornGroup.add(hub);

    const armW = Math.max(2.6, splineR * 1.5);
    if (o.isHip) {
      const sideSign = o.sideSign || 1;
      const arm = new THREE.Mesh(new THREE.BoxGeometry(armW, 2.2, armLen), hornMat);
      arm.position.set(0, 0, sideSign * (armLen * 0.45));
      hornGroup.add(arm);
      const coupler = new THREE.Mesh(
        new THREE.CylinderGeometry(splineR * 1.5, splineR * 1.3, 4.2, 14),
        steelMat
      );
      coupler.position.y = 2.6;
      hornGroup.add(coupler);
    } else {
      const arm = new THREE.Mesh(new THREE.BoxGeometry(armLen, 2.0, armW), hornMat);
      arm.position.set(armLen * 0.42, 0, 0);
      hornGroup.add(arm);
    }

    const screw = new THREE.Mesh(
      new THREE.CylinderGeometry(splineR * 0.45, splineR * 0.45, 2.8, 10),
      steelMat
    );
    hornGroup.add(screw);

    const hornTip = new THREE.Object3D();
    hornTip.name = "hornTip";
    hornTip.position.set(o.isHip ? 0 : armLen * 0.82, 1.2, o.isHip ? (o.sideSign || 1) * armLen * 0.82 : 0);
    hornGroup.add(hornTip);

    const stud = new THREE.Mesh(new THREE.SphereGeometry(Math.max(1.2, splineR * 0.6), 10, 10), brassMat);
    stud.position.copy(hornTip.position);
    hornGroup.add(stud);

    hornMount.add(hornGroup);
    g.userData.hornGroup = hornGroup;
    g.userData.hornTip = hornTip;
    return g;
  }

  function buildExactLiPoMesh(THREE, bx, by, bz) {
    const g = new THREE.Group();
    const wrapMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.48, metalness: 0.24 });
    const stripeMat = new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.34, metalness: 0.28 });
    const xt60Mat = new THREE.MeshStandardMaterial({ color: 0xeab308, roughness: 0.35, metalness: 0.15 });

    g.add(new THREE.Mesh(new THREE.BoxGeometry(bx, by, bz), wrapMat));
    g.add(new THREE.Mesh(new THREE.BoxGeometry(bx * 0.34, by * 1.01, bz * 1.01), stripeMat));

    // Compact XT60 terminal flush on front face (zero intrusion into adjacent bays)
    const xtLen = Math.min(6.0, bx * 0.12);
    const xtH = Math.min(6.0, by * 0.55);
    const xtW = Math.min(11.0, bz * 0.42);
    const xt60 = new THREE.Mesh(new THREE.BoxGeometry(xtLen, xtH, xtW), xt60Mat);
    xt60.position.set(bx * 0.5 - xtLen * 0.35, 0, 0);
    g.add(xt60);
    return g;
  }

  function buildExactRxMesh(THREE, bx, by, bz) {
    const g = new THREE.Group();
    const pcbMat = new THREE.MeshStandardMaterial({ color: 0x15803d, roughness: 0.45, metalness: 0.18 });
    const icMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.55, metalness: 0.25 });
    const goldMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, roughness: 0.25, metalness: 0.90 });

    const pcbH = Math.max(2.0, by * 0.55);
    const pcb = new THREE.Mesh(new THREE.BoxGeometry(bx, pcbH, bz), pcbMat);
    pcb.position.y = -by * 0.15;
    g.add(pcb);

    const ic = new THREE.Mesh(new THREE.BoxGeometry(bx * 0.35, by * 0.32, bz * 0.38), icMat);
    ic.position.set(-bx * 0.12, pcbH * 0.5, 0);
    g.add(ic);

    const pinCount = 5;
    for (let i = 0; i < pinCount; i++) {
      const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, by * 0.45, 6), goldMat);
      pin.position.set(bx * 0.32, pcbH * 0.45, (-0.32 + (i / (pinCount - 1)) * 0.64) * bz);
      g.add(pin);
    }

    const led = new THREE.Mesh(
      new THREE.SphereGeometry(Math.min(1.6, by * 0.22), 10, 10),
      new THREE.MeshBasicMaterial({ color: 0x4ade80 })
    );
    led.position.set(bx * 0.12, pcbH * 0.55, bz * 0.22);
    g.add(led);
    return g;
  }

  function buildExactUbecMesh(THREE, bx, by, bz) {
    const g = new THREE.Group();
    const finMat = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.30, metalness: 0.82 });
    const baseH = by * 0.62;
    const base = new THREE.Mesh(new THREE.BoxGeometry(bx, baseH, bz), finMat);
    base.position.y = -by * 0.18;
    g.add(base);
    for (let i = -2; i <= 2; i++) {
      const fin = new THREE.Mesh(new THREE.BoxGeometry(bx * 0.96, by * 0.36, Math.max(0.8, bz * 0.08)), finMat);
      fin.position.set(0, by * 0.28, (i / 2.6) * (bz * 0.42));
      g.add(fin);
    }
    return g;
  }

  function buildExactDrivetrainMesh(THREE, axleLenZ, axleR) {
    const g = new THREE.Group();
    const chromeMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.14, metalness: 0.94 });
    const raceMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.25, metalness: 0.85 });

    const hipAxleGroup = new THREE.Group();
    hipAxleGroup.name = "hipAxle";
    const axle = new THREE.Mesh(new THREE.CylinderGeometry(axleR, axleR, axleLenZ, 18), chromeMat);
    axle.rotation.x = Math.PI / 2;
    hipAxleGroup.add(axle);
    g.add(hipAxleGroup);
    g.userData.hipAxle = hipAxleGroup;

    // Two outboard ball bearings at the ends of the hip shaft
    const brgZ = axleLenZ * 0.44;
    [-brgZ, brgZ].forEach((zOff) => {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(axleR * 1.9, axleR * 0.5, 10, 20), raceMat);
      ring.position.set(0, 0, zOff);
      g.add(ring);
    });
    return g;
  }

  function buildHardwareOverlay(THREE, physics) {
    const group = new THREE.Group();
    group.name = "trex_3d_hardware_overlay";
    addonState.hardwareLabelAnchors = [];
    addonState.hardwarePivot = null;
    addonState.hardwarePivotBasePos = null;
    addonState.neckSwivelPivot = null;
    addonState.neckPitchPivot = null;
    addonState.servoRig = {
      hipHornL: null,
      hipHornR: null,
      hipAxle: null,
      neckYawHorn: null,
      neckPitchHorn: null,
      neckHornL: null,
      neckHornR: null,
      neckTipL: null,
      neckTipR: null,
      neckCtrlL: null,
      neckCtrlR: null,
      neckPushrodL: null,
      neckPushrodR: null,
      jawHorn: null,
      jawHorns: [],
      jawHornTip: null,
      jawPivotCrank: null,
      jawPivotTarget: null,
      jawPushrod: null,
      tailYawHorn: null,
      tailYoke: null,
      tailPulley: null,
      groups: {},
      arrows: {},
    };

    const items = (physics && physics.mass && Array.isArray(physics.mass.hardware_breakdown))
      ? physics.mass.hardware_breakdown
      : (physics && Array.isArray(physics.hardware_masses) ? physics.hardware_masses : []);
    if (!items.length) return group;

    // Exact STL-viewer coordinate transform: CAD (x, y, z) -> Three.js (x, z, -y)
    const toThree = (cx, cy, cz) => new THREE.Vector3(cx, cz, -cy);
    const activeEdition = getTrexEdition(addonState.lastBuild);
    const activeVariantMeta = SPEC_V007_VARIANTS[activeEdition] || null;
    const buildParams = (addonState.lastBuild && addonState.lastBuild.parameters) || {};
    const isCleanInternalSpine =
      activeEdition === "v18.2" ||
      activeEdition === "v18.1" ||
      (activeVariantMeta && activeVariantMeta.species === "trex_adult") ||
      buildParams.neck_style === "clean_internal_spine";
    addonState.servoRig.neckStyle = isCleanInternalSpine ? "clean_internal_spine" : "bilateral_pushrods";
    const editionVisualScale = activeVariantMeta
      ? activeVariantMeta.scale
      : (activeEdition === "micro_m2" ? 0.48 : (activeEdition === "compact_m1" || activeEdition === "baby_hatchling" || activeEdition === "utahraptor" || activeEdition === "allosaurus" ? 0.65 : 1.0));
    const hwScale = Number(
      (addonState.lastBuild && addonState.lastBuild.parameters && (addonState.lastBuild.parameters.product_scale || addonState.lastBuild.parameters.scale)) || 1.0
    );
    const partScale = hwScale * editionVisualScale;
    addonState.hardwareScale = hwScale;

    const getRole = (hw) => {
      if (hw.role) return String(hw.role).toLowerCase();
      const sid = String(hw.servo_id || "").toLowerCase();
      const nm = String(hw.name || "").toLowerCase();
      if (sid === "l_hip" || (nm.includes("hip") && nm.includes("left"))) return "hip_l";
      if (sid === "r_hip" || (nm.includes("hip") && nm.includes("right"))) return "hip_r";
      if (sid === "neck_yaw" || (nm.includes("neck") && nm.includes("yaw"))) return "neck_yaw";
      if (sid === "neck_pitch" || (nm.includes("neck") && nm.includes("pitch"))) return "neck_pitch";
      if (sid === "l_neck" || sid === "neck_l" || (nm.includes("neck") && nm.includes("left"))) return "neck_l";
      if (sid === "r_neck" || sid === "neck_r" || (nm.includes("neck") && nm.includes("right"))) return "neck_r";
      if (sid === "jaw" || nm.includes("jaw")) return "jaw";
      if (sid === "eyelid" || nm.includes("eyelid")) return "eyelid";
      if (sid === "tail_yaw" || nm.includes("tail")) return "tail";
      if (nm.includes("lipo")) return "lipo";
      if ((nm.includes("ubec") || nm.includes("bec")) && !nm.includes("rx")) return "ubec";
      if (nm.includes("rx") || nm.includes("imu")) return "rx";
      if (nm.includes("608zz") || nm.includes("mr105") || nm.includes("mr84") || nm.includes("bearing") || nm.includes("shaft")) return "drivetrain";
      return "misc";
    };

    const getBoxThree = (hw, role) => {
      if (Array.isArray(hw.box_mm) && hw.box_mm.length >= 3) {
        return [
          Math.max(2.0, Number(hw.box_mm[0])),
          Math.max(2.0, Number(hw.box_mm[2])),
          Math.max(2.0, Number(hw.box_mm[1])),
        ];
      }
      const fallback = {
        hip_l: [40.0, 40.5, 20.0],
        hip_r: [40.0, 40.5, 20.0],
        neck_yaw: [40.7, 40.5, 19.7],
        neck_pitch: [19.7, 40.7, 40.5],
        neck_l: [12.2, 22.8, 28.5],
        neck_r: [12.2, 22.8, 28.5],
        tail: [22.8, 28.5, 12.2],
        jaw: [22.8, 28.5, 12.2],
        lipo: [55.0, 12.5, 30.0],
        rx: [24.0, 7.0, 16.0],
        ubec: [22.0, 6.0, 12.0],
        drivetrain: [6.0, 6.0, 4.0],
      }[role] || [16.0, 16.0, 16.0];
      return fallback.map((v) => v * partScale);
    };

    // 1. Anchor hardwarePivot dead-center on exact hip-shaft drivetrain world origin
    let pivotPos = null;
    const driveItem = items.find((hw) => getRole(hw) === "drivetrain" && Array.isArray(hw.pos_mm) && hw.pos_mm.length >= 3);
    if (driveItem) {
      pivotPos = toThree(driveItem.pos_mm[0], driveItem.pos_mm[1], driveItem.pos_mm[2]);
    } else {
      const hipItems = items.filter((hw) => {
        const r = getRole(hw);
        return (r === "hip_l" || r === "hip_r") && Array.isArray(hw.pos_mm) && hw.pos_mm.length >= 3;
      });
      if (hipItems.length) {
        const sum = new THREE.Vector3();
        hipItems.forEach((hw) => sum.add(toThree(hw.pos_mm[0], hw.pos_mm[1], hw.pos_mm[2])));
        pivotPos = sum.multiplyScalar(1.0 / hipItems.length);
      } else {
        pivotPos = toThree(0, 0, 150 * partScale);
      }
    }

    const hardwarePivot = new THREE.Group();
    hardwarePivot.name = "trex_hardware_body_pivot";
    hardwarePivot.rotation.order = "XZY";
    hardwarePivot.position.copy(pivotPos);
    group.add(hardwarePivot);
    addonState.hardwarePivot = hardwarePivot;
    addonState.hardwarePivotBasePos = pivotPos.clone();

    // 2. Locate anterior neck gimbal pivot directly from CAD neck servo positions
    const neckItems = items.filter((hw) => {
      const r = getRole(hw);
      return (r === "neck_yaw" || r === "neck_pitch" || r === "neck_l" || r === "neck_r") && Array.isArray(hw.pos_mm);
    });
    let neckGimbalLocalPos = new THREE.Vector3(60.0 * partScale, 18.0 * partScale, 0);
    if (neckItems.length) {
      const sum = new THREE.Vector3();
      neckItems.forEach((hw) => sum.add(toThree(hw.pos_mm[0], hw.pos_mm[1], hw.pos_mm[2])));
      sum.multiplyScalar(1.0 / neckItems.length);
      neckGimbalLocalPos = sum.sub(pivotPos).add(new THREE.Vector3(18.0 * partScale, 0, 0));
      neckGimbalLocalPos.z = 0;
    }

    const neckSwivelPivot = new THREE.Group();
    neckSwivelPivot.name = "trex_neck_swivel_pivot";
    neckSwivelPivot.position.copy(neckGimbalLocalPos);
    hardwarePivot.add(neckSwivelPivot);
    addonState.neckSwivelPivot = neckSwivelPivot;

    if (!isCleanInternalSpine) {
      const cardanJoint = buildCardanUniversalJoint(THREE);
      cardanJoint.scale.setScalar(partScale * 0.78);
      neckSwivelPivot.add(cardanJoint);
    }

    const neckPitchLocalPos = new THREE.Vector3(0, 0, 0);
    const neckPitchPivot = new THREE.Group();
    neckPitchPivot.name = "trex_neck_pitch_pivot";
    neckPitchPivot.position.copy(neckPitchLocalPos);
    neckSwivelPivot.add(neckPitchPivot);
    addonState.neckPitchPivot = neckPitchPivot;

    const seenLabelKeys = new Set();
    const pushAnchor = (key, title, color, posVec, parentObj = hardwarePivot) => {
      if (seenLabelKeys.has(key)) return;
      seenLabelKeys.add(key);
      const anchorObj = new THREE.Object3D();
      anchorObj.name = `hw_label_anchor_${key}`;
      let localOrigin = pivotPos;
      if (parentObj === neckSwivelPivot) {
        localOrigin = pivotPos.clone().add(neckGimbalLocalPos);
      } else if (parentObj === neckPitchPivot) {
        localOrigin = pivotPos.clone().add(neckGimbalLocalPos).add(neckPitchLocalPos);
      }
      anchorObj.position.copy(posVec).sub(localOrigin);
      parentObj.add(anchorObj);
      addonState.hardwareLabelAnchors.push({ key, title, color, pos: posVec.clone(), anchorObj });
    };

    const bilateralGroup = new THREE.Group();
    bilateralGroup.name = "bilateralNeckGroup";
    let hasBilateralNeck = false;

    // 3. Place EVERY hardware component at its EXACT CAD pos_mm with its EXACT box_mm!
    items.forEach((hw) => {
      const role = getRole(hw);
      const name = String(hw.name || role);
      const pos = Array.isArray(hw.pos_mm) && hw.pos_mm.length >= 3 ? hw.pos_mm : [0, 0, 20];
      const worldPos = toThree(pos[0], pos[1], pos[2]);
      const localBodyPos = worldPos.clone().sub(pivotPos);
      const [bx, by, bz] = getBoxThree(hw, role);
      const splineOffset = (Array.isArray(hw.spline_mm) && hw.spline_mm.length >= 3)
        ? toThree(hw.spline_mm[0], hw.spline_mm[1], hw.spline_mm[2]).sub(worldPos)
        : new THREE.Vector3(0, 0, 0);

      if (role === "hip_l" || role === "hip_r") {
        const isRight = role === "hip_r";
        const sideSign = isRight ? 1 : -1;
        const sid = isRight ? "r_hip" : "l_hip";
        const axisCad = hw.axis_cad || (isRight ? "-Y" : "+Y");
        const servo = buildExactServoMesh(THREE, bx, by, bz, {
          bodyColor: 0x1e293b,
          accentColor: 0x2563eb,
          hornColor: 0xdc2626,
          axisCad,
          splineOffset,
          isHip: true,
          sideSign,
          hornName: isRight ? "hipHornR" : "hipHornL",
          hornArmLen: Math.max(12.0, Math.min(20.0, bx * 0.55)),
        });
        servo.position.copy(localBodyPos);
        hardwarePivot.add(servo);
        addonState.servoRig.groups[sid] = servo;
        if (servo.userData.hornGroup) {
          if (isRight) addonState.servoRig.hipHornR = servo.userData.hornGroup;
          else addonState.servoRig.hipHornL = servo.userData.hornGroup;
        }
        const arr = buildServoHighlightArrow(
          THREE,
          localBodyPos.clone().add(new THREE.Vector3(0, 0, sideSign * (bz * 0.5 + 4.0))),
          new THREE.Vector3(0.22, -1.0, sideSign * 0.14),
          50 * partScale,
          0x22d3ee
        );
        hardwarePivot.add(arr);
        addonState.servoRig.arrows[sid] = arr;
        pushAnchor(
          "hip_servos",
          name,
          "#3b82f6",
          worldPos.clone().add(new THREE.Vector3(0, by * 0.5 + 6.0, 0)),
          hardwarePivot
        );
      } else if (role === "neck_yaw" || role === "neck_pitch") {
        const isPitch = role === "neck_pitch";
        const axisCad = hw.axis_cad || (isPitch ? "+Y" : "+Z");
        const servo = buildExactServoMesh(THREE, bx, by, bz, {
          bodyColor: 0x111827,
          accentColor: isPitch ? 0x7c3aed : 0xea580c,
          hornColor: 0xdc2626,
          axisCad,
          splineOffset,
          hornName: isPitch ? "neckPitchHorn" : "neckYawHorn",
          hornArmLen: Math.max(12.0, Math.min(18.0, bx * 0.45)),
        });
        servo.position.copy(localBodyPos);
        hardwarePivot.add(servo);
        addonState.servoRig.groups[role] = servo;
        if (servo.userData.hornGroup) {
          if (isPitch) addonState.servoRig.neckPitchHorn = servo.userData.hornGroup;
          else addonState.servoRig.neckYawHorn = servo.userData.hornGroup;
        }
        const arr = buildServoHighlightArrow(
          THREE,
          localBodyPos.clone().add(new THREE.Vector3(0, by * 0.5 + 4.0, 0)),
          isPitch ? new THREE.Vector3(0.85, 0.52, 0) : new THREE.Vector3(0.95, 0.2, 0),
          48 * partScale,
          isPitch ? 0xa78bfa : 0xf97316
        );
        hardwarePivot.add(arr);
        addonState.servoRig.arrows[role] = arr;
        pushAnchor(
          role,
          name,
          isPitch ? "#a78bfa" : "#f97316",
          worldPos.clone().add(new THREE.Vector3(0, by * 0.5 + 6.0, 0)),
          hardwarePivot
        );
      } else if (role === "neck_l" || role === "neck_r") {
        if (!hasBilateralNeck) {
          hasBilateralNeck = true;
          hardwarePivot.add(bilateralGroup);
        }
        const isLeft = role === "neck_l";
        const sideSign = isLeft ? -1 : 1;
        const axisCad = hw.axis_cad || (isLeft ? "+Y" : "-Y");
        const servo = buildExactServoMesh(THREE, bx, by, bz, {
          bodyColor: 0x0284c7,
          accentColor: 0xf97316,
          hornColor: 0xdc2626,
          translucent: true,
          axisCad,
          splineOffset,
          hornName: isLeft ? "neckHornL" : "neckHornR",
          hornArmLen: Math.max(10.0, Math.min(16.0, Math.max(bx, by) * 0.65)),
        });
        servo.position.copy(localBodyPos);
        bilateralGroup.add(servo);
        addonState.servoRig.groups.neck_yaw = bilateralGroup;
        addonState.servoRig.groups.neck_pitch = bilateralGroup;
        if (servo.userData.hornGroup) {
          if (isLeft) {
            addonState.servoRig.neckHornL = servo.userData.hornGroup;
            addonState.servoRig.neckTipL = servo.userData.hornTip;
            addonState.servoRig.neckYawHorn = servo.userData.hornGroup;
          } else {
            addonState.servoRig.neckHornR = servo.userData.hornGroup;
            addonState.servoRig.neckTipR = servo.userData.hornTip;
            addonState.servoRig.neckPitchHorn = servo.userData.hornGroup;
          }
        }
        // Bilateral control horn anchor on moving neckPitchPivot + metallic pushrod
        const ctrlAnchor = new THREE.Object3D();
        if (Array.isArray(hw.pushrod_neck_mm) && hw.pushrod_neck_mm.length >= 3) {
          ctrlAnchor.position.copy(
            toThree(hw.pushrod_neck_mm[0], hw.pushrod_neck_mm[1], hw.pushrod_neck_mm[2])
              .sub(pivotPos)
              .sub(neckGimbalLocalPos)
          );
        } else {
          ctrlAnchor.position.set(16.0 * partScale, 8.0 * partScale, sideSign * (Math.abs(localBodyPos.z) + bz * 0.5 + 3.0));
        }
        neckPitchPivot.add(ctrlAnchor);
        const pushrod = buildMetallicPushrod(THREE, Math.max(0.75, 1.1 * partScale), 0xe2e8f0);
        pushrod.name = isLeft ? "pushrod_neck_l" : "pushrod_neck_r";
        hardwarePivot.add(pushrod);
        if (isLeft) {
          addonState.servoRig.neckCtrlL = ctrlAnchor;
          addonState.servoRig.neckPushrodL = pushrod;
          const yawArr = buildServoHighlightArrow(
            THREE,
            localBodyPos.clone().add(new THREE.Vector3(0, by * 0.5 + 4.0, 0)),
            new THREE.Vector3(0.85, 0.25, 0.45),
            44 * partScale,
            0xf97316
          );
          hardwarePivot.add(yawArr);
          addonState.servoRig.arrows.neck_yaw = yawArr;
          pushAnchor(
            "neck_bilateral_servos",
            name,
            "#f97316",
            worldPos.clone().add(new THREE.Vector3(0, by * 0.5 + 8.0, 0)),
            hardwarePivot
          );
        } else {
          addonState.servoRig.neckCtrlR = ctrlAnchor;
          addonState.servoRig.neckPushrodR = pushrod;
          const pitchArr = buildServoHighlightArrow(
            THREE,
            localBodyPos.clone().add(new THREE.Vector3(0, by * 0.5 + 4.0, 0)),
            new THREE.Vector3(0.75, 0.65, 0),
            44 * partScale,
            0xa78bfa
          );
          hardwarePivot.add(pitchArr);
          addonState.servoRig.arrows.neck_pitch = pitchArr;
        }
      } else if (role === "tail") {
        const axisCad = hw.axis_cad || "+Z";
        const servo = buildExactServoMesh(THREE, bx, by, bz, {
          bodyColor: 0x111827,
          accentColor: 0xd97706,
          hornColor: 0xdc2626,
          axisCad,
          splineOffset,
          hornName: "tailYawHorn",
          hornArmLen: Math.max(10.0, Math.min(18.0, bx * 0.45)),
        });
        servo.position.copy(localBodyPos);
        hardwarePivot.add(servo);
        addonState.servoRig.groups.tail_yaw = servo;
        if (servo.userData.hornGroup) {
          addonState.servoRig.tailYawHorn = servo.userData.hornGroup;
        }
        const arr = buildServoHighlightArrow(
          THREE,
          localBodyPos.clone().add(new THREE.Vector3(0, by * 0.5 + 5.0, 0)),
          new THREE.Vector3(-1.0, -0.08, 0),
          48 * partScale,
          0xf59e0b
        );
        hardwarePivot.add(arr);
        addonState.servoRig.arrows.tail_yaw = arr;
        pushAnchor(
          "tail_yaw_servo",
          name,
          "#f59e0b",
          worldPos.clone().add(new THREE.Vector3(0, by * 0.5 + 8.0, 0)),
          hardwarePivot
        );
      } else if (role === "jaw" || role === "eyelid") {
        const isEyelid = role === "eyelid";
        const axisCad = hw.axis_cad || "+Y";
        const servo = buildExactServoMesh(THREE, bx, by, bz, {
          bodyColor: isEyelid ? 0x7e22ce : 0x0284c7,
          accentColor: isEyelid ? 0xa855f7 : 0x22d3ee,
          hornColor: 0xf8fafc,
          translucent: true,
          axisCad,
          splineOffset,
          hornName: isEyelid ? "eyelidHorn" : "jawHorn",
          hornArmLen: Math.max(8.0, Math.min(14.0, bx * 0.52)),
        });
        const jawLocal = worldPos.clone().sub(pivotPos).sub(neckGimbalLocalPos).sub(neckPitchLocalPos);
        servo.position.copy(jawLocal);
        neckPitchPivot.add(servo);
        addonState.servoRig.groups[role] = servo;
        if (!isEyelid && servo.userData.hornGroup) {
          addonState.servoRig.jawHorn = servo.userData.hornGroup;
          addonState.servoRig.jawHorns.push(servo.userData.hornGroup);
          addonState.servoRig.jawHornTip = servo.userData.hornTip;

          const jawPivotCrank = new THREE.Group();
          jawPivotCrank.position.set(jawLocal.x + bx * 0.35, jawLocal.y - by * 0.65, jawLocal.z - bz * 0.5 - 3.0);
          const jawPivotTarget = new THREE.Object3D();
          jawPivotTarget.position.set(8.0 * partScale, 0, 0);
          jawPivotCrank.add(jawPivotTarget);
          neckPitchPivot.add(jawPivotCrank);

          const jawPushrod = buildMetallicPushrod(THREE, Math.max(0.65, 0.9 * partScale), 0x7dd3fc);
          jawPushrod.name = "pushrod_jaw";
          neckPitchPivot.add(jawPushrod);
          addonState.servoRig.jawPivotCrank = jawPivotCrank;
          addonState.servoRig.jawPivotTarget = jawPivotTarget;
          addonState.servoRig.jawPushrod = jawPushrod;

          const arr = buildServoHighlightArrow(
            THREE,
            jawLocal.clone().add(new THREE.Vector3(0, 0, -bz * 0.5 - 4.0)),
            new THREE.Vector3(0.55, -0.85, 0),
            34 * partScale,
            0x22d3ee
          );
          neckPitchPivot.add(arr);
          addonState.servoRig.arrows.jaw = arr;
        }
        pushAnchor(
          isEyelid ? "eyelid_servo" : "jaw_servo",
          name,
          isEyelid ? "#a855f7" : "#22d3ee",
          worldPos.clone().add(new THREE.Vector3(0, by * 0.5 + 6.0, 0)),
          neckPitchPivot
        );
      } else if (role === "lipo") {
        const lipo = buildExactLiPoMesh(THREE, bx, by, bz);
        lipo.position.copy(localBodyPos);
        hardwarePivot.add(lipo);
        pushAnchor(
          "lipo_battery",
          name,
          "#eab308",
          worldPos.clone().add(new THREE.Vector3(0, -by * 0.5 - 4.0, 0)),
          hardwarePivot
        );
      } else if (role === "rx") {
        const rx = buildExactRxMesh(THREE, bx, by, bz);
        rx.position.copy(localBodyPos);
        hardwarePivot.add(rx);
        pushAnchor(
          "rx_receiver",
          name,
          "#4ade80",
          worldPos.clone().add(new THREE.Vector3(0, by * 0.5 + 4.0, 0)),
          hardwarePivot
        );
      } else if (role === "ubec") {
        const ubec = buildExactUbecMesh(THREE, bx, by, bz);
        ubec.position.copy(localBodyPos);
        hardwarePivot.add(ubec);
        pushAnchor(
          "ubec_regulator",
          name,
          "#38bdf8",
          worldPos.clone().add(new THREE.Vector3(0, by * 0.5 + 4.0, 0)),
          hardwarePivot
        );
      } else if (role === "drivetrain") {
        const hipSpan = items
          .filter((h) => getRole(h) === "hip_l" || getRole(h) === "hip_r")
          .reduce((mx, h) => {
            const b = getBoxThree(h, getRole(h));
            return Math.max(mx, Math.abs(h.pos_mm[1]) + b[2] * 0.5);
          }, 34.0 * partScale);
        const axleLen = Math.max(24.0, hipSpan * 2.0 + 16.0 * partScale);
        const axleR = Math.max(1.8, Math.min(4.0, bx * 0.5));
        const drv = buildExactDrivetrainMesh(THREE, axleLen, axleR);
        drv.position.copy(localBodyPos);
        hardwarePivot.add(drv);
        if (drv.userData.hipAxle) addonState.servoRig.hipAxle = drv.userData.hipAxle;
        pushAnchor(
          "hip_axle_bearings",
          name,
          "#e2e8f0",
          worldPos.clone().add(new THREE.Vector3(0, 0, -hipSpan - 6.0)),
          hardwarePivot
        );
      } else {
        const misc = new THREE.Mesh(
          new THREE.BoxGeometry(bx, by, bz),
          new THREE.MeshStandardMaterial({ color: 0x94a3b8, transparent: true, opacity: 0.85 })
        );
        misc.position.copy(localBodyPos);
        hardwarePivot.add(misc);
      }
    });

    return group;
  }

  function applyServoRigAngles(angles, syncWalkBody) {
    const DEG2RAD = Math.PI / 180;
    const lHipDeg = Number(angles.l_hip ?? 0);
    const rHipDeg = Number(angles.r_hip ?? 0);
    const neckYawDeg = Number(angles.neck_yaw ?? 0);
    const neckPitchDeg = Number(angles.neck_pitch ?? 0);
    const jawDeg = Number(angles.jaw ?? 14);
    const tailYawDeg = Number(angles.tail_yaw ?? 0);
    const tailPitchDeg = Number(angles.tail_pitch ?? 0);
    const hipSplayDeg = Number(angles.hip_splay ?? 0);
    const hasBlinkTelem = angles.eye_blink_01 !== undefined && angles.eye_blink_01 !== null;
    const eyeBlink01 = hasBlinkTelem
      ? Number(angles.eye_blink_01)
      : (angles.eye_blink !== undefined && angles.eye_blink !== null && Number(angles.eye_blink) > 0
          ? Number(angles.eye_blink) / 100.0
          : null);
    const shockMm = angles.shock_compression_mm !== undefined && angles.shock_compression_mm !== null
      ? Number(angles.shock_compression_mm)
      : null;

    // REAL DIFFERENTIAL V-TAIL / ELEVON MIXING FOR BILATERAL 2-AXIS NECK SERVOS:
    // Use exact CAD telemetry l_neck_servo_deg / r_neck_servo_deg when supplied, else analytical mixing.
    const lNeckDeg =
      angles.l_neck_servo_deg !== undefined && angles.l_neck_servo_deg !== null
        ? Number(angles.l_neck_servo_deg)
        : (neckPitchDeg + neckYawDeg);
    const rNeckDeg =
      angles.r_neck_servo_deg !== undefined && angles.r_neck_servo_deg !== null
        ? Number(angles.r_neck_servo_deg)
        : (neckPitchDeg - neckYawDeg);

    const pivot = addonState.hardwarePivot;
    const basePos = addonState.hardwarePivotBasePos;
    const neckSwivel = addonState.neckSwivelPivot;
    const neckPitch = addonState.neckPitchPivot;

    if (pivot && basePos && !syncWalkBody) {
      pivot.position.copy(basePos);
      pivot.rotation.set(0, 0, 0);
    }
    if (neckSwivel) {
      neckSwivel.rotation.set(0, neckYawDeg * DEG2RAD, 0);
    }
    if (neckPitch) {
      neckPitch.rotation.set(0, 0, -neckPitchDeg * DEG2RAD);
    }

    const rig = addonState.servoRig;
    const isCleanSpineRig = Boolean(rig && rig.neckStyle === "clean_internal_spine");
    if (rig) {
      // STRICT 1-DOF ROTARY SERVO RULE: Every servo horn spins PURELY around its own local spline axis (rotation.y)!
      if (rig.hipHornL) rig.hipHornL.rotation.y = -lHipDeg * DEG2RAD;
      if (rig.hipHornR) rig.hipHornR.rotation.y = rHipDeg * DEG2RAD;
      if (isCleanSpineRig) {
        if (rig.neckYawHorn) rig.neckYawHorn.rotation.y = neckYawDeg * DEG2RAD;
        if (rig.neckPitchHorn) rig.neckPitchHorn.rotation.y = neckPitchDeg * DEG2RAD;
      } else {
        if (rig.neckHornL) rig.neckHornL.rotation.y = lNeckDeg * DEG2RAD;
        if (rig.neckHornR) rig.neckHornR.rotation.y = -rNeckDeg * DEG2RAD;
      }
      const jawRad = (jawDeg - 14.0) * 1.15 * DEG2RAD;
      if (Array.isArray(rig.jawHorns) && rig.jawHorns.length > 0) {
        rig.jawHorns.forEach((jh) => {
          if (jh) jh.rotation.y = jawRad;
        });
      } else if (rig.jawHorn) {
        rig.jawHorn.rotation.y = jawRad;
      }
      if (rig.jawPivotCrank) {
        rig.jawPivotCrank.rotation.z = -(jawDeg - 14.0) * DEG2RAD;
      }
      if (rig.tailYawHorn) rig.tailYawHorn.rotation.y = tailYawDeg * DEG2RAD;
      if (rig.tailYoke) rig.tailYoke.rotation.y = tailYawDeg * DEG2RAD;
      if (rig.tailPulley) rig.tailPulley.rotation.y = tailYawDeg * DEG2RAD;
    }

    if (pivot) pivot.updateMatrixWorld(true);

    // DYNAMICALLY RECOMPUTE LIVE-ARTICULATING METALLIC PUSHRODS EVERY FRAME!
    const ctx = window.__STUDIO_THREE__;
    if (ctx && ctx.THREE && rig && pivot) {
      const { THREE } = ctx;
      const tmpA = new THREE.Vector3();
      const tmpB = new THREE.Vector3();

      if (rig.neckPushrodL && rig.neckTipL && rig.neckCtrlL) {
        rig.neckTipL.getWorldPosition(tmpA);
        rig.neckCtrlL.getWorldPosition(tmpB);
        pivot.worldToLocal(tmpA);
        pivot.worldToLocal(tmpB);
        updatePushrodEndpoints(THREE, rig.neckPushrodL, tmpA, tmpB);
      }
      if (rig.neckPushrodR && rig.neckTipR && rig.neckCtrlR) {
        rig.neckTipR.getWorldPosition(tmpA);
        rig.neckCtrlR.getWorldPosition(tmpB);
        pivot.worldToLocal(tmpA);
        pivot.worldToLocal(tmpB);
        updatePushrodEndpoints(THREE, rig.neckPushrodR, tmpA, tmpB);
      }
      if (rig.jawPushrod && rig.jawHornTip && rig.jawPivotTarget && neckPitch) {
        rig.jawHornTip.getWorldPosition(tmpA);
        rig.jawPivotTarget.getWorldPosition(tmpB);
        neckPitch.worldToLocal(tmpA);
        neckPitch.worldToLocal(tmpB);
        updatePushrodEndpoints(THREE, rig.jawPushrod, tmpA, tmpB);
      }
    }

    const fmtSigned = (v) => `${v >= 0 ? "+" : ""}${v.toFixed(1)}°`;
    const hipsEl = document.getElementById("ps-fb-telem-hips");
    if (hipsEl) {
      hipsEl.textContent = isCleanSpineRig
        ? `L-Hip: ${fmtSigned(lHipDeg)} | R-Hip: ${fmtSigned(rHipDeg)} | Neck Yaw: ${fmtSigned(neckYawDeg)}`
        : `L-Hip: ${fmtSigned(lHipDeg)} | R-Hip: ${fmtSigned(rHipDeg)} | L-Neck: ${fmtSigned(lNeckDeg)} | R-Neck: ${fmtSigned(rNeckDeg)}`;
    }
    const auxEl = document.getElementById("ps-fb-telem-aux");
    if (auxEl) {
      let auxText = `Yaw: ${fmtSigned(neckYawDeg)} | Pitch: ${fmtSigned(neckPitchDeg)} | Jaw: ${jawDeg.toFixed(1)}° | Tail: ${fmtSigned(tailYawDeg)}`;
      if (Math.abs(tailPitchDeg) > 0.05) {
        auxText += ` | Tail P: ${fmtSigned(tailPitchDeg)}`;
      }
      if (Math.abs(hipSplayDeg) > 0.05) {
        auxText += ` | Splay: ${hipSplayDeg.toFixed(1)}°`;
      }
      if (eyeBlink01 !== null && Number.isFinite(eyeBlink01)) {
        auxText += ` | Blink: ${Math.round(Math.max(0, Math.min(1, eyeBlink01)) * 100)}%`;
      }
      if (shockMm !== null && Number.isFinite(shockMm)) {
        auxText += ` | Shock: ${shockMm.toFixed(1)}mm`;
      }
      auxEl.textContent = auxText;
    }
  }

  function updateAnimatedServos(phase01, mode, telemetry) {
    const phase = (((Number(phase01) || 0) % 1) + 1) % 1;
    const rawMode = mode || addonState.walkMode || "walk";
    const activeMode = WALK_MODE_META[rawMode] ? rawMode : "walk";
    const isRun = activeMode === "run" || activeMode === "sprint";
    addonState.lastServoPhase = phase;

    const DEG2RAD = Math.PI / 180;
    const twoPiPhase = 2.0 * Math.PI * phase;
    const hasTelem = Boolean(telemetry && typeof telemetry === "object" && telemetry.l_hip_deg !== undefined);

    // 1:1 EXACT CAD TELEMETRY SYNC (0.00 deg / 0.00 mm drift during Walk 3D / Run 3D),
    // with analytical fallback when scrubbing sliders or running offline Demo All Servos.
    const hipLDeg = hasTelem ? Number(telemetry.l_hip_deg) : (-24.0 * Math.sin(twoPiPhase));
    const hipRDeg = hasTelem ? Number(telemetry.r_hip_deg) : (-24.0 * Math.sin(2.0 * Math.PI * (phase + 0.5)));
    const neckYawDeg = hasTelem ? Number(telemetry.neck_yaw_deg) : ((isRun ? 15.0 : 12.0) * Math.sin(twoPiPhase + 0.15));
    const neckPitchDeg = hasTelem ? Number(telemetry.neck_pitch_deg) : ((isRun ? 4.5 : 3.0) * Math.cos(4.0 * Math.PI * phase));
    const jawCycleDeg = hasTelem ? Number(telemetry.jaw_deg) : (14.0 + 5.0 * (0.5 + 0.5 * Math.sin(twoPiPhase)));
    const tailDeg = hasTelem ? Number(telemetry.tail_yaw_deg) : (-(isRun ? 14.0 : 10.0) * Math.sin(twoPiPhase + 0.15));
    const heaveMm = hasTelem ? Number(telemetry.body_heave_mm) : (-2.2 * Math.cos(4.0 * Math.PI * phase));
    const pitchDeg = hasTelem ? Number(telemetry.body_pitch_deg) : 0.0;
    const rollDeg = hasTelem ? Number(telemetry.body_roll_deg) : (-5.0 * Math.cos(twoPiPhase));

    // Apply exact CAD heaveMm, rollDeg, AND pitchDeg to hardwarePivot (1:1 tracking with 0.00 deg / 0.00 mm drift)
    const pivot = addonState.hardwarePivot;
    const basePos = addonState.hardwarePivotBasePos;
    if (pivot && basePos) {
      const hwScale = addonState.hardwareScale || 1.0;
      if (addonState.walking3D) {
        pivot.position.set(
          basePos.x,
          basePos.y + heaveMm * hwScale,
          basePos.z
        );
        pivot.rotation.set(
          rollDeg * DEG2RAD,
          0,
          -pitchDeg * DEG2RAD
        );
      } else {
        pivot.position.copy(basePos);
        pivot.rotation.set(0, 0, 0);
      }
    }

    const activeNeck = Boolean(hasTelem || addonState.walking3D || addonState.servoDemoActive);
    const rigAngles = {
      l_hip: hipLDeg,
      r_hip: hipRDeg,
      neck_yaw: activeNeck ? neckYawDeg : 0,
      neck_pitch: activeNeck ? neckPitchDeg : 0,
      jaw: jawCycleDeg,
      tail_yaw: tailDeg,
      tail_pitch: hasTelem && telemetry.tail_pitch_deg !== undefined ? Number(telemetry.tail_pitch_deg) : 0,
      hip_splay: hasTelem
        ? Number(
            telemetry.hip_splay_deg !== undefined
              ? telemetry.hip_splay_deg
              : (telemetry.l_hip_splay_deg !== undefined || telemetry.r_hip_splay_deg !== undefined
                  ? 0.5 * (Number(telemetry.l_hip_splay_deg || 0) + Number(telemetry.r_hip_splay_deg || 0))
                  : 0)
          )
        : 0,
    };
    if (hasTelem && telemetry.l_neck_servo_deg !== undefined && telemetry.l_neck_servo_deg !== null) {
      rigAngles.l_neck_servo_deg = Number(telemetry.l_neck_servo_deg);
    }
    if (hasTelem && telemetry.r_neck_servo_deg !== undefined && telemetry.r_neck_servo_deg !== null) {
      rigAngles.r_neck_servo_deg = Number(telemetry.r_neck_servo_deg);
    }
    if (hasTelem && telemetry.eye_blink_01 !== undefined && telemetry.eye_blink_01 !== null) {
      rigAngles.eye_blink_01 = Number(telemetry.eye_blink_01);
    }
    if (hasTelem && telemetry.shock_compression_mm !== undefined && telemetry.shock_compression_mm !== null) {
      rigAngles.shock_compression_mm = Number(telemetry.shock_compression_mm);
    }
    applyServoRigAngles(rigAngles, Boolean(addonState.walking3D));

    return { hipLDeg, hipRDeg, neckYawDeg, neckPitchDeg, jawCycleDeg, tailDeg, heaveMm, pitchDeg, rollDeg };
  }

  function updateServoBenchRowUI(servoId, valDeg) {
    const rounded = Math.round(Number(valDeg) || 0);
    const slider = document.getElementById(`ps-sb-slider-${servoId}`);
    if (slider && Number(slider.value) !== rounded) {
      slider.value = String(rounded);
    }
    const readout = document.getElementById(`ps-sb-val-${servoId}`);
    if (readout) {
      if (servoId === "eye_blink") {
        readout.textContent = `${rounded}%`;
      } else {
        const prefix = servoId === "jaw" ? "" : (rounded > 0 ? "+" : "");
        readout.textContent = `${prefix}${rounded}°`;
      }
    }
  }

  async function fetchServoBenchMesh(values, immediate) {
    const ctx = window.__STUDIO_THREE__;
    if (!ctx || !ctx.THREE || !ctx.scene) return;
    const { THREE, scene, renderer, camera } = ctx;
    const bench = addonState.servoBench;

    const activeScale = Number(
      (addonState.lastBuild && addonState.lastBuild.parameters && (addonState.lastBuild.parameters.product_scale || addonState.lastBuild.parameters.scale)) || 1.0
    );
    const activeEdition = getTrexEdition(addonState.lastBuild);
    const lh = Math.round(Number(values.l_hip) || 0);
    const rh = Math.round(Number(values.r_hip) || 0);
    const ny = Math.round(Number(values.neck_yaw) || 0);
    const np = Math.round(Number(values.neck_pitch) || 0);
    const jw = Math.round(Number(values.jaw) || 14);
    const ty = Math.round(Number(values.tail_yaw) || 0);
    const tp = Math.round(Number(values.tail_pitch) || 0);
    const hs = Math.round(Number(values.hip_splay) || 0);
    const eb = Math.max(0, Math.min(1, (Number(values.eye_blink) || 0) / 100.0)).toFixed(2);
    const sc = activeScale.toFixed(3);
    const cacheKey = `${activeEdition}:${lh}:${rh}:${ny}:${np}:${jw}:${ty}:${tp}:${hs}:${eb}:${sc}`;

    if (cacheKey === bench.lastFetchedKey && !immediate) return;

    const mainMesh = bench.benchMesh || findMainProductMesh(scene);
    if (!mainMesh) return;
    if (!bench.benchOrigGeo) {
      bench.benchOrigGeo = mainMesh.geometry;
      bench.benchMesh = mainMesh;
    }

    if (bench.stlCache.has(cacheKey)) {
      bench.lastFetchedKey = cacheKey;
      mainMesh.geometry = bench.stlCache.get(cacheKey);
      syncActiveMeshSkin(mainMesh);
      if (renderer && scene && camera) renderer.render(scene, camera);
      return;
    }

    if (bench.abortController) {
      try { bench.abortController.abort(); } catch (_) {}
      bench.abortController = null;
    }
    const controller = new AbortController();
    bench.abortController = controller;

    const url = `/api/trex_servo_test_stl?l_hip=${lh}&r_hip=${rh}&neck_yaw=${ny}&neck_pitch=${np}&jaw=${jw}&tail_yaw=${ty}&tail_pitch=${tp}&hip_splay=${hs}&eye_blink=${eb}&scale=${sc}&edition=${activeEdition}`;
    const fetchFn = ctx.sidecarFetch ? ctx.sidecarFetch : window.fetch.bind(window);
    const statusEl = document.getElementById("ps-sb-status");
    if (statusEl) statusEl.textContent = "Updating 3D pose…";

    try {
      const resp = await fetchFn(url, { signal: controller.signal });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const tHdr = resp.headers && typeof resp.headers.get === "function"
        ? resp.headers.get("X-Trex-Pose-Telemetry")
        : null;
      if (tHdr) {
        try {
          const parsedTelem = JSON.parse(tHdr);
          if (parsedTelem && typeof parsedTelem === "object") {
            const hudAngles = { ...values };
            if (parsedTelem.eye_blink_01 !== undefined && parsedTelem.eye_blink_01 !== null) {
              hudAngles.eye_blink_01 = Number(parsedTelem.eye_blink_01);
            }
            if (parsedTelem.shock_compression_mm !== undefined && parsedTelem.shock_compression_mm !== null) {
              hudAngles.shock_compression_mm = Number(parsedTelem.shock_compression_mm);
            }
            applyServoRigAngles(hudAngles, false);
          }
        } catch (_) {}
      }
      const buf = await resp.arrayBuffer();
      if (controller.signal.aborted) return;
      const geo = parseBinaryStlToBufferGeo(THREE, buf);
      if (bench.stlCache.size >= 48) {
        const oldestKey = bench.stlCache.keys().next().value;
        const oldGeo = bench.stlCache.get(oldestKey);
        if (oldGeo && oldGeo !== mainMesh.geometry && typeof oldGeo.dispose === "function") {
          oldGeo.dispose();
        }
        bench.stlCache.delete(oldestKey);
      }
      bench.stlCache.set(cacheKey, geo);
      bench.lastFetchedKey = cacheKey;
      mainMesh.geometry = geo;
      syncActiveMeshSkin(mainMesh);
      if (addonState.fullBuildMode) {
        applyFullBuildCoverOpacity(addonState.fullBuildCoverOpacity);
      }
      if (renderer && scene && camera) renderer.render(scene, camera);
      if (statusEl) statusEl.textContent = "Live 3D Sync ✓";
    } catch (err) {
      if (err && err.name === "AbortError") return;
      if (statusEl) statusEl.textContent = "Ready";
    } finally {
      if (bench.abortController === controller) {
        bench.abortController = null;
      }
    }
  }

  function scheduleServoBenchFetch(delayMs) {
    const bench = addonState.servoBench;
    if (bench.debounceTimer !== null) {
      clearTimeout(bench.debounceTimer);
      bench.debounceTimer = null;
    }
    bench.debounceTimer = setTimeout(() => {
      bench.debounceTimer = null;
      fetchServoBenchMesh(bench.values, false);
    }, Math.max(0, Number(delayMs) || 120));
  }

  function stopServoBenchTest(clearHighlight) {
    const bench = addonState.servoBench;
    if (bench.testRafId !== null) {
      cancelAnimationFrame(bench.testRafId);
      bench.testRafId = null;
    }
    if (bench.debounceTimer !== null) {
      clearTimeout(bench.debounceTimer);
      bench.debounceTimer = null;
    }
    if (bench.abortController) {
      try { bench.abortController.abort(); } catch (_) {}
      bench.abortController = null;
    }
    bench.testingServoId = null;
    document.querySelectorAll(".ps-sb-test-btn").forEach((b) => {
      b.classList.remove("active");
      b.textContent = "▶ Test";
    });
    if (clearHighlight) {
      setServoHighlight(null);
    }
  }

  function disposeServoBenchCache() {
    const bench = addonState.servoBench;
    stopServoBenchTest(true);
    if (bench.benchOrigGeo && bench.benchMesh) {
      bench.benchMesh.geometry = bench.benchOrigGeo;
    }
    bench.stlCache.forEach((g) => {
      if (g && g !== bench.benchOrigGeo && typeof g.dispose === "function") g.dispose();
    });
    bench.stlCache.clear();
    bench.benchOrigGeo = null;
    bench.benchMesh = null;
    bench.lastFetchedKey = null;
  }

  function startSingleServoSweep(servoId) {
    const def = getActiveServoBenchDefs().find((d) => d.id === servoId);
    if (!def) return;
    const bench = addonState.servoBench;
    if (bench.testingServoId === servoId) {
      stopServoBenchTest(false);
      return;
    }
    // Pause Walk 3D & Demo All Servos so this single servo owns the viewport
    if (addonState.walking3D) {
      const walkBtn = document.getElementById("toggle-walk-3d-btn");
      if (walkBtn) walkBtn.click();
    }
    stopServoDemoLoop();
    stopServoBenchTest(false);

    bench.testingServoId = servoId;
    bench.testStartTs = performance.now();
    bench.lastFetchTs = 0;
    setServoHighlight(servoId);

    const btn = document.getElementById(`ps-sb-test-${servoId}`);
    if (btn) {
      btn.classList.add("active");
      btn.textContent = "⏹ Stop";
    }

    const mid = 0.5 * (def.min + def.max);
    const amp = 0.5 * (def.max - def.min);
    const sweepHz = 0.45; // smooth back-and-forth cycle (~2.2 s)

    const tick = (now) => {
      if (bench.testingServoId !== servoId) {
        bench.testRafId = null;
        return;
      }
      const elapsedSec = (now - bench.testStartTs) / 1000.0;
      const val = mid + amp * Math.sin(elapsedSec * Math.PI * 2 * sweepHz);
      // Quantize to 2-deg steps for snappy LRU cache reuse during smooth sweep
      const quantized = Math.max(def.min, Math.min(def.max, Math.round(val / 2) * 2));
      bench.values[servoId] = val;
      updateServoBenchRowUI(servoId, val);
      applyServoRigAngles(bench.values, false);

      const ctx = window.__STUDIO_THREE__;
      if (ctx && ctx.renderer && ctx.scene && ctx.camera) {
        ctx.renderer.render(ctx.scene, ctx.camera);
      }

      if (now - bench.lastFetchTs >= 140) {
        bench.lastFetchTs = now;
        const fetchVals = { ...bench.values, [servoId]: quantized };
        fetchServoBenchMesh(fetchVals, false);
      }
      bench.testRafId = requestAnimationFrame(tick);
    };
    bench.testRafId = requestAnimationFrame(tick);
  }

  function resetAllServoBench() {
    const bench = addonState.servoBench;
    stopServoBenchTest(true);
    bench.values = { l_hip: 0, r_hip: 0, neck_yaw: 0, neck_pitch: 0, jaw: 14, tail_yaw: 0, tail_pitch: 0, hip_splay: 0, eye_blink: 0 };
    getActiveServoBenchDefs().forEach((def) => {
      bench.values[def.id] = def.neutral;
      updateServoBenchRowUI(def.id, def.neutral);
    });
    applyServoRigAngles(bench.values, false);
    if (bench.benchOrigGeo && bench.benchMesh) {
      bench.benchMesh.geometry = bench.benchOrigGeo;
      bench.lastFetchedKey = null;
      syncActiveMeshSkin(bench.benchMesh);
      if (addonState.fullBuildMode) {
        applyFullBuildCoverOpacity(addonState.fullBuildCoverOpacity);
      }
    }
    document.querySelectorAll(".ps-sb-preset-btn").forEach((b) => b.classList.remove("active"));
    const statusEl = document.getElementById("ps-sb-status");
    if (statusEl) statusEl.textContent = "Neutral Reset ✓";
    const ctx = window.__STUDIO_THREE__;
    if (ctx && ctx.renderer && ctx.scene && ctx.camera) {
      ctx.renderer.render(ctx.scene, ctx.camera);
    }
  }

  function applyServoBenchQuickPose(poseId) {
    const pose = SERVO_BENCH_QUICK_POSES.find((p) => p.id === poseId);
    if (!pose) return;
    const bench = addonState.servoBench;
    if (addonState.walking3D) {
      const walkBtn = document.getElementById("toggle-walk-3d-btn");
      if (walkBtn) walkBtn.click();
    }
    stopServoDemoLoop();
    stopServoBenchTest(true);

    const ed = getTrexEdition(addonState.lastBuild);
    const isAllosaurus = ed === "allosaurus" || String(ed).startsWith("allosaurus");
    const defs = getActiveServoBenchDefs();

    bench.values = { l_hip: 0, r_hip: 0, neck_yaw: 0, neck_pitch: 0, jaw: 14, tail_yaw: 0, tail_pitch: 0, hip_splay: 0, eye_blink: 0 };
    defs.forEach((def) => {
      bench.values[def.id] = def.neutral;
    });
    Object.keys(pose.values).forEach((axisId) => {
      let targetVal = pose.values[axisId];
      if (axisId === "jaw" && isAllosaurus && typeof pose.allosaurusJaw === "number") {
        targetVal = pose.allosaurusJaw;
      }
      const def = defs.find((d) => d.id === axisId);
      if (def) {
        targetVal = Math.max(def.min, Math.min(def.max, targetVal));
      }
      bench.values[axisId] = targetVal;
    });

    defs.forEach((def) => {
      updateServoBenchRowUI(def.id, bench.values[def.id]);
    });
    document.querySelectorAll(".ps-sb-preset-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.poseId === poseId);
    });

    applyServoRigAngles(bench.values, false);
    const ctx = window.__STUDIO_THREE__;
    if (ctx && ctx.renderer && ctx.scene && ctx.camera) {
      ctx.renderer.render(ctx.scene, ctx.camera);
    }
    fetchServoBenchMesh(bench.values, true);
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
    const mesh = (ctx && ctx.ringMesh) || addonState.walkMesh || (addonState.servoBench && addonState.servoBench.benchMesh) || (ctx && ctx.scene && findMainProductMesh(ctx.scene));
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
    if (ctx && ctx.renderer && ctx.scene && ctx.camera) ctx.renderer.render(ctx.scene, ctx.camera);
  }

  function restoreFullBuildCoverMaterial() {
    const ctx = window.__STUDIO_THREE__;
    const mesh = (ctx && ctx.ringMesh) || addonState.walkMesh || (addonState.servoBench && addonState.servoBench.benchMesh) || (ctx && ctx.scene && findMainProductMesh(ctx.scene));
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

  function renderServoBenchForEdition(legendCard) {
    if (!legendCard) return;
    const ed = getTrexEdition(addonState.lastBuild);
    const meta = EDITION_META[ed] || EDITION_META["v18.2"];
    const defs = getActiveServoBenchDefs();

    const hdrBadge = legendCard.querySelector("#ps-fb-edition-title");
    if (hdrBadge) hdrBadge.textContent = `🔧 FULL BUILD X-RAY · ${meta.badge}`;
    const sbHdrLabel = legendCard.querySelector("#ps-sb-hdr-label");
    if (sbHdrLabel) sbHdrLabel.innerHTML = `🎛️ ${meta.servoCount}-SERVO TEST BENCH <small id="ps-sb-status">Ready</small>`;
    const howEl = legendCard.querySelector("#ps-fb-howitworks-body");
    if (howEl) howEl.innerHTML = meta.howItWorks;

    const listEl = legendCard.querySelector("#ps-servo-bench-list");
    if (!listEl) return;
    listEl.innerHTML = defs.map((d) => {
      const initVal = addonState.servoBench.values[d.id] ?? d.neutral;
      const valText = d.unit === "%"
        ? `${initVal}%`
        : `${d.id === "jaw" ? "" : (initVal > 0 ? "+" : "")}${initVal}°`;
      return `
        <div class="ps-sb-row" data-servo-id="${d.id}">
          <div class="ps-sb-row-top">
            <div class="ps-sb-title">
              <span class="ps-fb-dot" style="background:${d.color}"></span>
              <strong>${d.label}</strong>
              <span class="ps-sb-model">${d.model} · ${d.torque}</span>
            </div>
            <div class="ps-sb-ctrl">
              <span class="ps-sb-val" id="ps-sb-val-${d.id}">${valText}</span>
              <button type="button" class="ps-sb-test-btn" id="ps-sb-test-${d.id}" data-servo-id="${d.id}" title="Sweep ${d.label} back-and-forth and watch the 3D dinosaur move in real time">▶ Test</button>
            </div>
          </div>
          <div class="ps-sb-drives">Drives → ${d.drives}</div>
          <input type="range" class="ps-sb-slider" id="ps-sb-slider-${d.id}" data-servo-id="${d.id}" min="${d.min}" max="${d.max}" step="1" value="${initVal}" />
        </div>
      `;
    }).join("");

    defs.forEach((def) => {
      const sl = listEl.querySelector(`#ps-sb-slider-${def.id}`);
      if (sl) {
        sl.addEventListener("input", () => {
          if (addonState.walking3D) {
            const walkBtn = document.getElementById("toggle-walk-3d-btn");
            if (walkBtn) walkBtn.click();
          }
          stopServoDemoLoop();
          if (addonState.servoBench.testingServoId) {
            stopServoBenchTest(false);
          }
          const val = Number(sl.value);
          addonState.servoBench.values[def.id] = val;
          updateServoBenchRowUI(def.id, val);
          document.querySelectorAll(".ps-sb-preset-btn").forEach((b) => b.classList.remove("active"));
          setServoHighlight(def.id);
          applyServoRigAngles(addonState.servoBench.values, false);
          const ctx = window.__STUDIO_THREE__;
          if (ctx && ctx.renderer && ctx.scene && ctx.camera) {
            ctx.renderer.render(ctx.scene, ctx.camera);
          }
          scheduleServoBenchFetch(120);
        });
      }
      const testBtn = listEl.querySelector(`#ps-sb-test-${def.id}`);
      if (testBtn) {
        testBtn.addEventListener("click", () => startSingleServoSweep(def.id));
      }
    });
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
          <span id="ps-fb-edition-title">🔧 FULL BUILD X-RAY · v18.2</span>
          <div class="ps-fb-hdr-actions">
            <button type="button" id="ps-fb-bench-toggle" class="ps-fb-mini-btn active" title="Toggle Interactive Servo Test Bench drawer">🎛️ Bench</button>
            <button type="button" id="ps-fb-demo-servos" class="ps-fb-mini-btn" title="Continuously sweep active 3D servo horns">▶ Demo</button>
            <button type="button" id="ps-fb-labels-toggle" class="ps-fb-mini-btn active" title="Toggle 3D hardware callout labels">🏷 Labels</button>
            <button type="button" id="ps-fb-ref-photos" class="ps-fb-mini-btn" title="View Baby T-Rex Hatchling Reference Photos & Studio Cloth Render">📷 Ref Photos</button>
          </div>
        </div>
        <div class="ps-fb-telemetry" id="ps-fb-telemetry-bar">
          <div class="ps-fb-telem-row" id="ps-fb-telem-hips">L-Hip: +0.0° | R-Hip: +0.0° | Neck Yaw: +0.0°</div>
          <div class="ps-fb-telem-row" id="ps-fb-telem-aux">Pitch: +0.0° | Jaw: 14.0° | Tail: +0.0°</div>
        </div>
        <div class="ps-sb-drawer" id="ps-servo-bench-drawer">
          <div class="ps-sb-hdr">
            <span id="ps-sb-hdr-label">🎛️ 6-SERVO TEST BENCH <small id="ps-sb-status">Ready</small></span>
            <button type="button" id="ps-sb-reset-all" class="ps-fb-mini-btn" title="Reset all servos to neutral">↺ Reset All</button>
          </div>
          <div class="ps-sb-presets" id="ps-servo-bench-presets">
            ${SERVO_BENCH_QUICK_POSES.map((p) => `<button type="button" class="ps-sb-preset-btn" data-pose-id="${p.id}" title="${p.title}">${p.label}</button>`).join("")}
          </div>
          <div class="ps-sb-list" id="ps-servo-bench-list"></div>
        </div>
        <div class="ps-fb-slider-row">
          <div class="ps-fb-slider-meta">
            <span>Cover Opacity</span>
            <strong id="ps-fb-opacity-val">34% X-Ray</strong>
          </div>
          <input type="range" id="ps-fb-opacity-slider" min="15" max="100" step="1" value="34" />
          <div class="ps-fb-slider-ends"><span>15% X-Ray</span><span>100% Solid Cover</span></div>
        </div>
        <div class="ps-fb-howitworks" id="ps-fb-howitworks-body"></div>
      `;
      container.appendChild(legendCard);

      const benchToggle = legendCard.querySelector("#ps-fb-bench-toggle");
      const benchDrawer = legendCard.querySelector("#ps-servo-bench-drawer");
      if (benchToggle && benchDrawer) {
        benchToggle.addEventListener("click", () => {
          addonState.servoBench.open = !addonState.servoBench.open;
          benchToggle.classList.toggle("active", addonState.servoBench.open);
          benchDrawer.style.display = addonState.servoBench.open ? "block" : "none";
        });
      }

      const resetAllBtn = legendCard.querySelector("#ps-sb-reset-all");
      if (resetAllBtn) {
        resetAllBtn.addEventListener("click", () => resetAllServoBench());
      }

      legendCard.querySelectorAll(".ps-sb-preset-btn").forEach((btn) => {
        btn.addEventListener("click", () => applyServoBenchQuickPose(btn.dataset.poseId));
      });

      renderServoBenchForEdition(legendCard);

      const demoBtn = legendCard.querySelector("#ps-fb-demo-servos");
      if (demoBtn) {
        demoBtn.addEventListener("click", () => {
          stopServoBenchTest(true);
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
          lblBtn.textContent = addonState.fullBuildShowLabels ? "🏷 Labels" : "🏷 Off";
          const layer = document.getElementById("ps-full-build-labels-layer");
          if (layer) layer.style.display = (addonState.fullBuildMode && addonState.fullBuildShowLabels) ? "block" : "none";
          if (addonState.fullBuildMode && addonState.fullBuildShowLabels) {
            startFullBuildLabelLoop();
          } else {
            stopFullBuildLabelLoop();
          }
        });
      }

      const refBtn = legendCard.querySelector("#ps-fb-ref-photos");
      if (refBtn) {
        refBtn.addEventListener("click", () => {
          setClothViewModalOpen(!addonState.clothModalOpen);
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
        renderServoBenchForEdition(legendCard);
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
      stopServoBenchTest(true);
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
    modal.setAttribute("aria-label", "Baby T-Rex Hatchling Reference Photos & Studio Cloth Render");
    modal.innerHTML = `
      <div class="ps-cloth-card">
        <div class="ps-cloth-hdr">
          <span class="ps-cloth-title">📷 Baby T-Rex Hatchling Reference Photos &amp; Studio Cloth Render</span>
          <button type="button" id="ps-cloth-close-btn" class="ps-cloth-close" title="Close preview (Esc)">✕ Close</button>
        </div>
        <div class="ps-cloth-media" style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;align-items:center;">
          <figure style="margin:0;text-align:center;">
            <img class="ps-cloth-img" src="/uploads/hatchling_ref_side.jpg" alt="Baby T-Rex Hatchling Side Reference" style="max-height:48vh;width:100%;object-fit:cover;" />
            <figcaption style="font-size:10.5px;color:#94a3b8;margin-top:4px;">Target Side Look (Burnt-Amber &amp; Charcoal Stripes)</figcaption>
          </figure>
          <figure style="margin:0;text-align:center;">
            <img class="ps-cloth-img" src="/uploads/hatchling_ref_front.jpg" alt="Baby T-Rex Hatchling Front Reference" style="max-height:48vh;width:100%;object-fit:cover;" />
            <figcaption style="font-size:10.5px;color:#94a3b8;margin-top:4px;">Target Front Look (Cream-Ochre Belly &amp; Pebble Scales)</figcaption>
          </figure>
          <figure style="margin:0;text-align:center;">
            <img class="ps-cloth-img" src="/uploads/trex_v13_0_cloth_finished_render.jpg" alt="T-Rex Cloth-Finished Studio Render" style="max-height:48vh;width:100%;object-fit:cover;" />
            <figcaption style="font-size:10.5px;color:#94a3b8;margin-top:4px;">Studio Cloth-Finished Render</figcaption>
          </figure>
        </div>
        <div class="ps-cloth-caption">
          <strong>Live 3D Silicone Skin + Mechanical Rig:</strong> Click <strong>🦎 Silicone Skin</strong> in the top toolbar to drape the procedural Papo-style pigmented scaly silicone elastomer skin directly onto the live-moving 3D dinosaur! Combine with <strong>🔧 Full Build</strong> X-Ray to smoothly cross-fade (15% → 100%) between the realistic silicone skin and the internal articulated servos, shocks &amp; joint covers.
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
    const refBtn = document.getElementById("ps-fb-ref-photos");
    if (refBtn) refBtn.classList.toggle("active", next);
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
    addonState.neckSwivelPivot = null;
    addonState.neckPitchPivot = null;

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

    const isTrex = isTrexProduct(buildReport);
    if (addonState.clothSkinEnabled) {
      if (isTrex) {
        syncActiveMeshSkin();
      } else {
        setClothSkinEnabled(false);
      }
    }
    if (addonState.fullBuildMode) {
      if (isTrex) {
        const { legendCard } = ensureFullBuildDOM();
        renderServoBenchForEdition(legendCard);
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
              syncActiveMeshSkin(ctx.ringMesh);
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
    const isTrex = isProd && isTrexProduct(buildReport);
    const walk3dBtnEl = document.getElementById("toggle-walk-3d-btn");
    if (walk3dBtnEl) walk3dBtnEl.style.display = isTrex ? "" : "none";
    const walkSpeedBtnEl = document.getElementById("toggle-walk-speed-btn");
    if (walkSpeedBtnEl) walkSpeedBtnEl.style.display = isTrex ? "" : "none";
    const walkModeSelectEl = document.getElementById("walk-mode-select");
    if (walkModeSelectEl) walkModeSelectEl.style.display = isTrex ? "" : "none";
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
    if (!isTrex && addonState.clothSkinEnabled) {
      setClothSkinEnabled(false);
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
      trexBox.style.display = isTrex ? "block" : "none";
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
      bpImg.src = "/uploads/trex_v18_2_preview.png";
      bpImg.alt = "Adult Apex T-Rex v18.2 (Organic Sculpt Spine) Preview";
      if (bpName) bpName.textContent = "trex_v18_2_preview.png";
      if (bpArch) bpArch.textContent = "Adult Apex T-Rex v18.2 (Organic Sculpt Spine · 935.93 g PLA + 430.4 g RC · 15/15 Plates · 53/53 OPEN · Gate 5B COM +9.45 mm · UNTESTED)";
      if (imgSelect) {
        const opts = Array.from(imgSelect.options);
        const match =
          opts.find((o) => o.value.includes("trex_v18_2_preview")) ||
          opts.find((o) => o.value.includes("trex_v18_1_preview")) ||
          opts.find((o) => o.value.includes("trex_v17_0_preview")) ||
          opts.find((o) => o.value.includes("trex_v16_1_preview"));
        if (match) imgSelect.value = match.value;
      }
    } else if (bpImg && buildReport.generator_mode === "utahraptor_v1_0") {
      bpImg.src = "/uploads/utahraptor_v1_0_preview.png";
      bpImg.alt = "Utahraptor v1.0 #010 (Sickle Claw · 6 Servos) Preview";
      if (bpName) bpName.textContent = "utahraptor_v1_0_preview.png";
      if (bpArch) bpArch.textContent = "Utahraptor v1.0 #010 (Raised 10.67 mm Sickle Claw · 2× MG92B + 4× MG90S · 296.29 g PLA + 131.4 g RC · 9/9 Plates · 547×116×187 mm · UNTESTED)";
      if (imgSelect) {
        const match = Array.from(imgSelect.options).find((o) => o.value.includes("utahraptor_v1_0_preview"));
        if (match) imgSelect.value = match.value;
      }
    } else if (bpImg && buildReport.generator_mode === "allosaurus_v1_0") {
      bpImg.src = "/uploads/allosaurus_v1_0_preview.png";
      bpImg.alt = "Allosaurus v1.0 #011 (Brow Horns · 48° Jaw) Preview";
      if (bpName) bpName.textContent = "allosaurus_v1_0_preview.png";
      if (bpArch) bpArch.textContent = "Allosaurus v1.0 #011 (Lacrimal Brow Horns · 48° Jaw · 2× MG92B + 4× MG90S · 315.75 g PLA + 131.4 g RC · 9/9 Plates · 517×116×186 mm · UNTESTED)";
      if (imgSelect) {
        const match = Array.from(imgSelect.options).find((o) => o.value.includes("allosaurus_v1_0_preview"));
        if (match) imgSelect.value = match.value;
      }
    } else if (bpImg && buildReport.generator_mode === "trex_baby_hatchling") {
      bpImg.src = "/uploads/trex_baby_hatchling_preview.png";
      bpImg.alt = "Baby Hatchling T-Rex #009C (~420mm · Cute Edition) Preview";
      if (bpName) bpName.textContent = "trex_baby_hatchling_preview.png";
      if (bpArch) bpArch.textContent = "Baby Hatchling T-Rex #009C (~420mm Cute · 4-Hinge Neck · 2× MG92B + 4× MG90S · 338.36 g PLA + 131.4 g RC · 9/9 Plates · UNTESTED)";
      if (imgSelect) {
        const match = Array.from(imgSelect.options).find((o) => o.value.includes("trex_baby_hatchling_preview"));
        if (match) imgSelect.value = match.value;
      }
    } else if (bpImg && buildReport.generator_mode === "trex_compact_m1") {
      bpImg.src = "/uploads/trex_compact_m1_preview.png";
      bpImg.alt = "T-Rex Compact M1.1 (~65% · 2-Axis Neck) Preview";
      if (bpName) bpName.textContent = "trex_compact_m1_preview.png";
      if (bpArch) bpArch.textContent = "T-Rex Compact M1.1 (~65% · 2-Axis Neck · 2× MG92B + 4× MG90S · 316.67 g Print + 131.4 g RC · UNTESTED)";
      if (imgSelect) {
        const match = Array.from(imgSelect.options).find((o) => o.value.includes("trex_compact_m1_preview"));
        if (match) imgSelect.value = match.value;
      }
    } else if (bpImg && SPEC_V007_VARIANTS[buildReport.generator_mode]) {
      const vslug = buildReport.generator_mode;
      const vmeta = SPEC_V007_VARIANTS[vslug];
      const previewFile = `${vslug}_preview.png`;
      bpImg.src = `/uploads/${previewFile}`;
      bpImg.alt = `${vmeta.badge} Preview`;
      if (bpName) bpName.textContent = previewFile;
      if (bpArch) bpArch.textContent = vmeta.archLabel;
      if (imgSelect) {
        const match = Array.from(imgSelect.options).find((o) => o.value.includes(`${vslug}_preview`));
        if (match) imgSelect.value = match.value;
      }
    } else if (bpImg && buildReport.generator_mode === "trex_micro_m2") {
      bpImg.src = "/uploads/trex_micro_m2_preview.png";
      bpImg.alt = "T-Rex Desktop Micro M2.1 (~48% · 2-Axis Neck) Preview";
      if (bpName) bpName.textContent = "trex_micro_m2_preview.png";
      if (bpArch) bpArch.textContent = "T-Rex Desktop Micro M2.1 (~48% · 2-Axis Neck · 2× MG90S + 3× ES9051 4.3g · 199.40 g Print + 70.7 g RC · UNTESTED)";
      if (imgSelect) {
        const match = Array.from(imgSelect.options).find((o) => o.value.includes("trex_micro_m2_preview"));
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
      "#ps-full-build-legend { position: absolute; right: 12px; bottom: 12px; z-index: 6; width: 348px; max-width: calc(100% - 24px); max-height: calc(100% - 80px); overflow-y: auto; padding: 9px 11px; border-radius: 9px; background: rgba(15, 23, 42, 0.91); border: 1px solid rgba(56, 189, 248, 0.45); color: #e2e8f0; font-size: 10.5px; line-height: 1.38; backdrop-filter: blur(8px); box-shadow: 0 6px 22px rgba(0,0,0,0.52); pointer-events: auto; }",
      ".ps-sb-drawer { margin: 6px 0; padding: 7px 8px; border-radius: 7px; background: rgba(2, 6, 23, 0.78); border: 1px solid rgba(56, 189, 248, 0.32); }",
      ".ps-sb-hdr { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; font-weight: 700; font-size: 10px; letter-spacing: 0.04em; color: #38bdf8; }",
      ".ps-sb-hdr small { font-weight: 500; color: #34d399; margin-left: 4px; font-size: 9.2px; }",
      ".ps-sb-presets { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 6px; }",
      ".ps-sb-preset-btn { flex: 1 1 auto; cursor: pointer; font-size: 9.2px; font-weight: 700; padding: 3px 6px; border-radius: 5px; border: 1px solid rgba(56, 189, 248, 0.36); background: rgba(15, 23, 42, 0.88); color: #cbd5e1; white-space: nowrap; transition: border-color 0.14s ease, background 0.14s ease, color 0.14s ease; }",
      ".ps-sb-preset-btn:hover { border-color: rgba(56, 189, 248, 0.78); color: #e0f2fe; background: rgba(14, 165, 233, 0.18); }",
      ".ps-sb-preset-btn.active { border-color: rgba(52, 211, 153, 0.85); color: #6ee7b7; background: rgba(16, 185, 129, 0.2); }",
      ".ps-sb-list { display: flex; flex-direction: column; gap: 5px; max-height: 240px; overflow-y: auto; padding-right: 2px; }",
      ".ps-sb-row { padding: 5px 6px; border-radius: 6px; background: rgba(15, 23, 42, 0.78); border: 1px solid rgba(148, 163, 184, 0.2); transition: border-color 0.15s ease, background 0.15s ease; }",
      ".ps-sb-row.active { border-color: rgba(34, 211, 238, 0.85); background: rgba(8, 47, 73, 0.72); box-shadow: 0 0 0 1px rgba(34, 211, 238, 0.35); }",
      ".ps-sb-row-top { display: flex; justify-content: space-between; align-items: center; gap: 4px; }",
      ".ps-sb-title { display: inline-flex; align-items: center; gap: 5px; font-size: 10px; color: #f1f5f9; min-width: 0; }",
      ".ps-sb-model { font-size: 9px; color: #94a3b8; font-weight: 500; white-space: nowrap; }",
      ".ps-sb-ctrl { display: inline-flex; align-items: center; gap: 5px; flex-shrink: 0; }",
      ".ps-sb-val { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 9.8px; font-weight: 700; color: #38bdf8; min-width: 34px; text-align: right; font-variant-numeric: tabular-nums; }",
      ".ps-sb-test-btn { cursor: pointer; font-size: 9.2px; font-weight: 700; padding: 2px 6px; border-radius: 4px; border: 1px solid rgba(56, 189, 248, 0.45); background: rgba(14, 165, 233, 0.18); color: #7dd3fc; }",
      ".ps-sb-test-btn.active { border-color: rgba(245, 158, 11, 0.85); background: rgba(245, 158, 11, 0.24); color: #fde68a; }",
      ".ps-sb-drives { font-size: 9px; color: #94a3b8; margin: 1px 0 2px 12px; }",
      ".ps-sb-slider { width: 100%; accent-color: #22d3ee; cursor: pointer; height: 14px; margin: 0; }",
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
      "#walk-mode-select { cursor: pointer; font-size: 11px; font-weight: 600; padding: 3px 6px; border-radius: 6px; border: 1px solid rgba(56, 189, 248, 0.45); background: rgba(15, 23, 42, 0.92); color: #e2e8f0; outline: none; }",
      "#walk-mode-select:hover { border-color: rgba(56, 189, 248, 0.85); color: #ffffff; }",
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
      clothBtn.textContent = "🦎 Silicone Skin";
      clothBtn.title = "Toggle live-moving Papo-style pigmented scaly Silicone Elastomer Skin right on the 3D dinosaur (moves live with Walk 3D, Full-Ext Sprint, Squat, Lie Down, Curl Ball & Servo Test Bench; combines with Full Build X-Ray slider!)";
      clothBtn.addEventListener("click", () => {
        setClothSkinEnabled(!addonState.clothSkinEnabled);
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
          walk3dBtn.textContent = getWalkModeMeta(addonState.walkMode).playLabel;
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
        speedBtn.title = "Cycle 3D animation playback speed (0.5× slow-mo → 1.0× normal → 1.5× fast)";
        speedBtn.addEventListener("click", () => {
          const curIdx = WALK_SPEED_STEPS.indexOf(addonState.walkSpeed);
          addonState.walkSpeed = WALK_SPEED_STEPS[(curIdx + 1) % WALK_SPEED_STEPS.length];
          speedBtn.textContent = `${addonState.walkSpeed.toFixed(1)}×`;
        });
        walk3dBtn.insertAdjacentElement("afterend", speedBtn);

        if (!document.getElementById("walk-mode-select")) {
          const modeSel = document.createElement("select");
          modeSel.id = "walk-mode-select";
          modeSel.title = "Select live 3D dinosaur animation mode (Walk, Run, Full-Ext Sprint, Squat, Lie Down, Curl Ball, Omni Demo, Balance)";
          Object.keys(WALK_MODE_META).forEach((mKey) => {
            const opt = document.createElement("option");
            opt.value = mKey;
            opt.textContent = WALK_MODE_META[mKey].label;
            if (mKey === addonState.walkMode) opt.selected = true;
            modeSel.appendChild(opt);
          });
          modeSel.addEventListener("change", () => {
            const wasPlaying = addonState.walking3D;
            const nextMode = WALK_MODE_META[modeSel.value] ? modeSel.value : "walk";
            addonState.walkMode = nextMode;
            stopAndDisposeWalk3D();
            walk3dBtn.textContent = getWalkModeMeta(nextMode).playLabel;
            if (wasPlaying) {
              toggleWalk3D(walk3dBtn).catch((err) => {
                console.error("Omni-posture 3D reload error:", err);
                walk3dBtn.textContent = getWalkModeMeta(addonState.walkMode).playLabel;
                walk3dBtn.classList.remove("active");
                addonState.walking3D = false;
              });
            }
          });
          speedBtn.insertAdjacentElement("afterend", modeSel);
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
    disposeServoBenchCache();
    syncProductUI(buildReport);
    updateThreeOverlays(buildReport);
  });
})();
