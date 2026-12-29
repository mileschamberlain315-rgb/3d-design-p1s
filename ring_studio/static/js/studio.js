import * as THREE from "./vendor/three/three.module.js";
import { OrbitControls } from "./vendor/three/OrbitControls.js";
import { STLLoader } from "./vendor/three/STLLoader.js";
import { toCreasedNormals } from "./vendor/three/BufferGeometryUtils.js";

function getSidecarToken() {
  if (window.sidecar && window.sidecar.token) return window.sidecar.token;
  try {
    return new URLSearchParams(window.location.search).get("token") || "";
  } catch (_) {
    return "";
  }
}

// Sidecar-aware fetch wrapper
async function sidecarFetch(url, options = {}) {
  const authedUrl = withSidecarToken(url);
  if (window.sidecar && typeof window.sidecar.fetch === "function") {
    return window.sidecar.fetch(authedUrl, options);
  }
  const tok = getSidecarToken();
  if (tok) {
    const headers = new Headers(options.headers || {});
    headers.set("X-Sidecar-Token", tok);
    return fetch(authedUrl, { ...options, headers });
  }
  return fetch(authedUrl, options);
}

function withSidecarToken(url) {
  if (!url) return url;
  const tok = getSidecarToken();
  if (!tok) return url;
  const sep = url.includes("?") ? "&" : "?";
  return `${url}${sep}token=${encodeURIComponent(tok)}`;
}

// Global Studio State
let appState = {
  revision: 0,
  activeTabId: "sandworm-master",
  ringTabs: [],
  activeImage: "IMG_4325.jpeg",
  availableImages: [],
  parameters: {},
  usRingSizes: {},
  materials: {},
  showGuidelines: true,
  showWireframe: false,
  autoTurntable: true,
  sectionCutActive: false,
  activeHighlightZone: null,
  activeTab: "all",
  imgZoom: 1.0,
  imgPanX: 0,
  imgPanY: 0,
  lbZoom: 1.0,
  lbPanX: 0,
  lbPanY: 0,
};

// Three.js Scene Objects
let scene, camera, renderer, controls;
let ringMesh = null;
let wireMesh = null;
let gemstoneMesh = null;
let haloGemGroup = null;
let guidelineGroup = null;
let sectionPlane = new THREE.Plane(new THREE.Vector3(0, 0, -1), 0);
const stlLoader = new STLLoader();

let toastTimer = null;
function showToast(message) {
  const toast = document.getElementById("sidecar-toast") || document.getElementById("live-sync-toast");
  if (!toast) return;
  const textEl = document.getElementById("toast-text");
  if (textEl) {
    textEl.textContent = message;
  } else {
    toast.textContent = message;
  }
  toast.classList.remove("hidden");
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.classList.add("hidden");
  }, 2600);
}

let lastReportedCanvasW = 0;
let lastReportedCanvasH = 0;

function resizeThreeViewport() {
  const container = document.getElementById("canvas-container");
  if (!container || !renderer || !camera) return;
  const rect = container.getBoundingClientRect();
  const nw = Math.round(rect.width || container.clientWidth || window.innerWidth || 640);
  const nh = Math.round(rect.height || container.clientHeight || 240);
  if (nw > 0 && nh > 0) {
    camera.aspect = nw / nh;
    camera.updateProjectionMatrix();
    renderer.setSize(nw, nh, false);
    if (scene) {
      renderer.render(scene, camera);
    }
    if (
      ringMesh &&
      rect.width > 0 &&
      rect.height > 0 &&
      (Math.abs(nw - lastReportedCanvasW) > 4 || Math.abs(nh - lastReportedCanvasH) > 4)
    ) {
      lastReportedCanvasW = nw;
      lastReportedCanvasH = nh;
      const posAttr = ringMesh.geometry && ringMesh.geometry.attributes && ringMesh.geometry.attributes.position;
      sidecarFetch("/api/client_telemetry", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          status: "ring_rendered",
          revision: appState.revision,
          vertices: posAttr ? posAttr.count : 0,
          triangles: posAttr ? Math.round(posAttr.count / 3) : 0,
          canvas_width: nw,
          canvas_height: nh,
          timestamp: new Date().toISOString(),
        }),
      }).catch(() => {});
    }
  }
}

function buildStudioEnvironmentMap(rendererInstance) {
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0x1e2533);

  const addSoftbox = (color, intensity, w, h, pos, lookAt) => {
    const geo = new THREE.PlaneGeometry(w, h);
    const col = new THREE.Color(color).multiplyScalar(intensity);
    const mat = new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(pos[0], pos[1], pos[2]);
    mesh.lookAt(lookAt[0], lookAt[1], lookAt[2]);
    envScene.add(mesh);
  };

  // Overhead warm white jewelry softbox
  addSoftbox(0xfff7e8, 3.2, 42, 42, [0, 32, 0], [0, 0, 0]);
  // Key right-front studio softbox
  addSoftbox(0xffffff, 2.8, 36, 28, [30, 18, 28], [0, 0, 0]);
  // Cool cyan/blue left rim softbox for sculptural edge definition
  addSoftbox(0x8be9fd, 2.4, 34, 28, [-32, 14, -22], [0, 0, 0]);
  // Warm gold front-fill softbox
  addSoftbox(0xf5c469, 2.0, 30, 20, [-18, 8, 32], [0, 0, 0]);
  // Floor bounce reflector
  addSoftbox(0x64748b, 1.5, 48, 48, [0, -28, 0], [0, 0, 0]);

  const pmremGenerator = new THREE.PMREMGenerator(rendererInstance);
  pmremGenerator.compileCubemapShader();
  const envTex = pmremGenerator.fromScene(envScene, 0.035).texture;
  pmremGenerator.dispose();
  return envTex;
}

function initThreeViewport() {
  const container = document.getElementById("canvas-container");
  const w = container.clientWidth || 640;
  const h = container.clientHeight || 380;

  scene = new THREE.Scene();

  camera = new THREE.PerspectiveCamera(34, w / h, 0.5, 500);
  camera.position.set(27, 23, 30);

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setSize(w, h);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.localClippingEnabled = true;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.35;
  container.appendChild(renderer.domElement);

  try {
    scene.environment = buildStudioEnvironmentMap(renderer);
  } catch (e) {
    console.warn("PMREM environment fallback:", e);
  }

  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.autoRotate = appState.autoTurntable;
  controls.autoRotateSpeed = 1.2;
  controls.target.set(0, 1.8, 0);

  // Studio 4-Point Jewelry Lighting
  const ambient = new THREE.AmbientLight(0xe2ecff, 1.15);
  scene.add(ambient);

  const keyLight = new THREE.DirectionalLight(0xfff6e6, 3.1);
  keyLight.position.set(35, 50, 40);
  scene.add(keyLight);

  const rimLight = new THREE.DirectionalLight(0x88b4ff, 2.1);
  rimLight.position.set(-40, 22, -35);
  scene.add(rimLight);

  const mawLight = new THREE.PointLight(0xffe0b2, 2.2, 85);
  mawLight.position.set(0, 32, 0);
  scene.add(mawLight);

  const frontFill = new THREE.DirectionalLight(0xdbeafe, 1.35);
  frontFill.position.set(-20, 10, 42);
  scene.add(frontFill);

  const underLight = new THREE.DirectionalLight(0x94a3b8, 1.1);
  underLight.position.set(0, -40, 15);
  scene.add(underLight);

  // Subtle reference floor grid below ring
  const grid = new THREE.GridHelper(60, 30, 0x2a3446, 0x181e29);
  grid.position.y = -15;
  scene.add(grid);

  guidelineGroup = new THREE.Group();
  scene.add(guidelineGroup);

  window.addEventListener("resize", resizeThreeViewport);

  if (typeof ResizeObserver !== "undefined") {
    const ro = new ResizeObserver(() => {
      resizeThreeViewport();
    });
    ro.observe(container);
  }

  function animate() {
    requestAnimationFrame(animate);
    controls.autoRotate = appState.autoTurntable && !appState.sectionCutActive;
    controls.update();
    renderer.render(scene, camera);
  }
  animate();
}

function buildSizeGuidelinesOverlay(buildReport) {
  while (guidelineGroup.children.length > 0) {
    const ch = guidelineGroup.children.pop();
    if (ch.geometry) ch.geometry.dispose();
    if (ch.material) ch.material.dispose();
  }

  const sizeInfo = buildReport.printability.us_size_info;
  const innerRadius = sizeInfo.inner_radius_mm;
  const bbox = buildReport.mesh_stats.bounding_box_mm;
  const bmin = buildReport.mesh_stats.bounds_min_mm;
  const bmax = buildReport.mesh_stats.bounds_max_mm;
  const zSpan = Math.max(bbox[2] + 3.0, 16.0);

  // 1. Translucent Cyan ASTM US Size Finger Mandrel Cylinder along Z axis
  const mandrelGeo = new THREE.CylinderGeometry(innerRadius, innerRadius, zSpan, 72, 1, true);
  mandrelGeo.rotateX(Math.PI / 2);
  const mandrelMat = new THREE.MeshBasicMaterial({
    color: 0x4cd4c0,
    transparent: true,
    opacity: 0.16,
    side: THREE.DoubleSide,
    depthWrite: false,
  });
  const mandrelMesh = new THREE.Mesh(mandrelGeo, mandrelMat);
  guidelineGroup.add(mandrelMesh);

  // 2. Front & Back Glowing Bore Gauge Rings at Z = +/- zSpan/2 and Z = 0
  for (const zPos of [-zSpan / 2, 0, zSpan / 2]) {
    const ringCurve = new THREE.EllipseCurve(0, 0, innerRadius, innerRadius, 0, Math.PI * 2, false, 0);
    const pts = ringCurve.getPoints(96).map((p) => new THREE.Vector3(p.x, p.y, zPos));
    const ringGeo = new THREE.BufferGeometry().setFromPoints(pts);
    const ringMat = new THREE.LineBasicMaterial({
      color: zPos === 0 ? 0xf2c46d : 0x4cd4c0,
      transparent: true,
      opacity: zPos === 0 ? 0.9 : 0.65,
    });
    guidelineGroup.add(new THREE.LineLoop(ringGeo, ringMat));
  }

  // 3. Bounding Box Envelope Frame
  const box3 = new THREE.Box3(
    new THREE.Vector3(bmin[0], bmin[1], bmin[2]),
    new THREE.Vector3(bmax[0], bmax[1], bmax[2])
  );
  const boxHelper = new THREE.Box3Helper(box3, 0x4c5d78);
  guidelineGroup.add(boxHelper);

  guidelineGroup.visible = appState.showGuidelines;
}

function paintPatinaOrHeatmapColors(geom) {
  if (!geom) return;
  const posAttr = geom.attributes.position;
  const colorAttr = geom.attributes.color;
  if (!posAttr || !colorAttr) return;

  const p = appState.parameters || {};
  const matKey = p.material_key || "oxidized_dark_silver";
  const matSpec = appState.materials[matKey] || { color_hex: "#7e889b" };
  const baseCol = new THREE.Color(matSpec.color_hex);

  const rInner = (p.inner_diameter_mm || 18.95) * 0.5;
  const innerWall = p.inner_band_thickness_mm || 1.20;
  const strutThick = p.strut_thickness_mm || 1.05;
  const rMawOuter = (p.bezel_outer_diameter_mm || 20.3) * 0.5;
  const rMawInner = rMawOuter * 0.832;
  const crownH = p.crown_height_mm || 5.95;
  const bezelTopY = rInner + crownH;
  const normAttr = geom.attributes.normal;

  if (appState.showHeatmap) {
    // 3D DFM Wall-Thickness & Casting Flow Heatmap
    const colBore = new THREE.Color("#00f5d4");      // Precision calibrated inner bore
    const colSafe = new THREE.Color("#10b981");      // Heavy structural wall (> 1.05mm)
    const colFine = new THREE.Color("#f59e0b");      // High-detail tooth/rib zone (0.85-1.05mm)
    const colThin = new THREE.Color("#ef4444");      // Ultra-fine tip (< 0.85mm)

    for (let i = 0; i < posAttr.count; i++) {
      const x = posAttr.getX(i);
      const y = posAttr.getY(i);
      const z = posAttr.getZ(i);
      const rXY = Math.hypot(x, y);
      const rXZ = Math.hypot(x, z);

      let c = colSafe;
      if (rXY <= rInner + 0.32) {
        c = colBore;
      } else if (y > rInner + innerWall * 0.5 && rXZ < rMawInner * 0.94) {
        // Inside Maw Teeth & Funnel
        c = rXZ < rMawInner * 0.42 ? colThin : colFine;
      } else if (strutThick < 0.92 && rXY > rInner + innerWall + 0.3) {
        c = colFine;
      }
      colorAttr.setXYZ(i, c.r, c.g, c.b);
    }
    colorAttr.needsUpdate = true;
    return;
  }

  // Sculptural Cavity Patina (darkens deep recesses & burnishes outer bevels)
  const usePatina = matKey === "oxidized_dark_silver" || matKey === "antique_bronze";
  const shankProf = String(p.shank_profile || "classic_signet").toLowerCase();
  const bottomW = Number(p.bottom_width_mm || 6.2) * (shankProf === "cigar_band" ? 1.36 : 1.0);
  const topW = Math.max(bottomW + 3.4, rMawOuter * 2.15);
  const bottomShell = 1.90;
  const xEq = rInner + bottomShell + (shankProf === "cathedral_arch" ? 0.95 : 0.65);
  const rBot = rInner + bottomShell;
  const xRim = rMawOuter + 0.06;
  const rRim = Math.hypot(xRim, bezelTopY);
  const sRim = bezelTopY / Math.max(1e-4, rRim);
  const c0Dome = Math.pow(0.012, 0.27);
  const s0Dome = Math.pow(0.008, 0.32);

  const outerDomeRadiusAt = (th, zVal) => {
    const s = Math.max(0.0, 0.5 * (1.0 + Math.sin(th)));
    const expW = shankProf === "cathedral_arch" ? 1.15 : 1.38;
    const baseHw = 0.5 * (bottomW + (topW - bottomW) * Math.pow(s, expW));
    const webSaddle = 0.16 * Math.pow(Math.cos(th), 4) * Math.max(0.0, 1.0 - Math.abs(Math.sin(th)) * 1.4);
    const hw = Math.max(2.2, baseHw - webSaddle);

    const sTh = Math.sin(th);
    const cTh = Math.abs(Math.cos(th));
    let baseLift = 0.0;
    if (sTh <= 0.0) {
      const rTarg = rBot + (xEq - rBot) * Math.pow(cTh, 1.38);
      const poise = 0.34 * Math.pow(Math.abs(sTh), 1.15) * Math.pow(Math.sin(2.0 * th), 2);
      baseLift = (rTarg - rInner) + poise;
    } else {
      const uSh = sTh / Math.max(0.25, sRim);
      let rTarg;
      if (uSh <= 1.0) {
        rTarg = xEq + (rRim - xEq) * Math.pow(uSh, 1.46);
      } else {
        const du = uSh - 1.0;
        const slopeRim = 1.46 * (rRim - xEq);
        rTarg = rRim + slopeRim * (du / (1.0 + 1.2 * du));
      }
      baseLift = rTarg - rInner;
    }
    const cLift = baseLift - innerWall;
    const saS = Math.min(1.0, Math.abs(zVal) / Math.max(0.4, hw));
    const sa2 = Math.max(0.0, Math.min(1.0, Math.pow(saS * (1.0 - s0Dome) + s0Dome, 1.0 / 0.32) - 0.008));
    const ca2 = Math.max(0.0, 1.0 - sa2);
    const caS = (Math.pow(ca2 + 0.012, 0.27) - c0Dome) / (1.0 - c0Dome);
    return { rDome: rInner + innerWall + Math.max(0.2, cLift) * caS, hw };
  };

  for (let i = 0; i < posAttr.count; i++) {
    if (!usePatina) {
      colorAttr.setXYZ(i, baseCol.r, baseCol.g, baseCol.b);
      continue;
    }
    const x = posAttr.getX(i);
    const y = posAttr.getY(i);
    const z = posAttr.getZ(i);
    const rXY = Math.hypot(x, y);
    const rXZ = Math.hypot(x, z);
    const th = Math.atan2(y, x);
    const { rDome, hw } = outerDomeRadiusAt(th, z);
    const domeDepth = rDome - rXY;

    let shade = 1.0;
    if (y > rInner - 0.02 && rXZ < rMawInner) {
      // Deep inside the Sandworm maw funnel: pitch-black central vortex abyss, dark tier root crevices, bright tooth arches
      const depthNorm = Math.max(0.0, Math.min(1.0, (y - rInner) / Math.max(1.0, crownH)));
      const radialNorm = Math.max(0.0, Math.min(1.0, rXZ / Math.max(1.0, rMawInner)));
      const yThroatTop = rInner + 1.13;
      const tfWall = Math.max(0.0, Math.min(1.0, (y - yThroatTop) / Math.max(1.0, bezelTopY - 0.16 - yThroatTop)));
      const rWallY = 1.65 + (rMawInner - 1.65) * Math.pow(tfWall, 0.62);
      const protrudeMm = Math.max(0.0, rWallY - rXZ);
      const creviceFactor = 0.25 + 0.75 * Math.max(0.0, Math.min(1.0, (protrudeMm - 0.02) / 0.14));
      let slotAo = 1.0;
      if (normAttr) {
        const nx = normAttr.getX(i);
        const ny = normAttr.getY(i);
        const nz = normAttr.getZ(i);
        const nTan = Math.abs(-z * nx + x * nz) / Math.max(1e-4, rXZ);
        const underside = Math.max(0.0, Math.min(1.0, -ny));
        slotAo = (1.0 - 0.52 * Math.pow(nTan, 1.35)) * (1.0 - 0.45 * Math.pow(underside, 1.2));
      }
      shade = (0.06 + 0.64 * Math.pow(depthNorm, 0.76) * (0.30 + 0.70 * Math.pow(radialNorm, 0.46)) + 0.42 * Math.pow(radialNorm, 0.70)) * creviceFactor * slotAo;
    } else if (Math.abs(y - bezelTopY) < 0.35 && rXZ >= rMawInner * 0.96 && rXZ <= rMawOuter * 1.06) {
      // Burnished circular Maw Bezel Rim highlight
      shade = 1.16;
    } else if (
      (rXY > rInner + 0.35 && rXY < rInner + innerWall + 0.65) ||
      (y > 0.0 && y < bezelTopY - 0.65 && rXZ < rMawInner + 0.92) ||
      (rXY > rInner + 0.35 && Math.abs(z) < hw - 0.16 && domeDepth > 0.22 && y < bezelTopY - 0.40)
    ) {
      // Shadowed internal gallery or Solid Core Infill recessed diamond pocket behind the lattice cage
      const pocketBlend = Math.min(1.0, Math.max(0.0, (domeDepth - 0.22) / 0.42));
      shade = 0.62 - 0.16 * pocketBlend;
    } else {
      shade = 1.04;
    }
    colorAttr.setXYZ(
      i,
      Math.min(1.0, baseCol.r * shade),
      Math.min(1.0, baseCol.g * shade),
      Math.min(1.0, baseCol.b * shade)
    );
  }
  colorAttr.needsUpdate = true;
}

async function loadRingMeshFromBuild(buildReport) {
  if (!buildReport || !buildReport.exports) {
    setLoader(false);
    return;
  }
  const stlUrl = withSidecarToken(buildReport.exports.stl);
  const matKey = buildReport.parameters.material_key || "oxidized_dark_silver";
  const matSpec = appState.materials[matKey] || {
    color_hex: "#7e889b",
    metalness: 0.78,
    roughness: 0.30,
  };

  try {
    const res = await sidecarFetch(stlUrl);
    if (!res.ok) throw new Error(`HTTP ${res.status} fetching ${stlUrl}`);
    const arrayBuffer = await res.arrayBuffer();
    const rawGeometry = stlLoader.parse(arrayBuffer);

    // Weld STL triangle soup and compute smooth normals across curved surfaces
    // while keeping architectural lattice strut edges and bezel steps crisp (~27 deg = PI * 0.15)
    const geometry = toCreasedNormals(rawGeometry, Math.PI * 0.15);

    if (ringMesh) {
      scene.remove(ringMesh);
      ringMesh.geometry.dispose();
      ringMesh.material.dispose();
    }
    if (wireMesh) {
      scene.remove(wireMesh);
      wireMesh.geometry.dispose();
      wireMesh.material.dispose();
    }
    if (gemstoneMesh) {
      scene.remove(gemstoneMesh);
      gemstoneMesh.geometry.dispose();
      gemstoneMesh.material.dispose();
      gemstoneMesh = null;
    }
    if (haloGemGroup) {
      scene.remove(haloGemGroup);
      haloGemGroup = null;
    }

    const clipPlanes = appState.sectionCutActive ? [sectionPlane] : [];

    // Initialize vertex color buffer for patina / DFM heatmap / anatomical slider highlighting
    const posAttr = geometry.attributes.position;
    const colorArr = new Float32Array(posAttr.count * 3);
    geometry.setAttribute("color", new THREE.BufferAttribute(colorArr, 3));
    paintPatinaOrHeatmapColors(geometry);

    const material = new THREE.MeshStandardMaterial({
      color: new THREE.Color(0xffffff),
      vertexColors: true,
      metalness: appState.showHeatmap ? 0.25 : matSpec.metalness,
      roughness: appState.showHeatmap ? 0.45 : matSpec.roughness,
      envMapIntensity: 1.5,
      side: THREE.DoubleSide,
      clippingPlanes: clipPlanes,
      clipShadows: true,
    });

    ringMesh = new THREE.Mesh(geometry, material);
    scene.add(ringMesh);

    // Render 3D Centerpiece Gemstone & 24-Stone Micro-Pavé Halo if active
    const gemSpec = buildReport.gemstone_spec || buildReport.parameters.gemstone_spec;
    if (gemSpec && gemSpec.enabled && gemSpec.radius_mm) {
      const gemGeo = new THREE.IcosahedronGeometry(gemSpec.radius_mm, 2);
      gemGeo.scale(1.0, 0.72, 1.0);
      const gemMat = new THREE.MeshStandardMaterial({
        color: new THREE.Color(gemSpec.color_hex || "#ff5e1a"),
        metalness: 0.15,
        roughness: 0.08,
        envMapIntensity: 2.2,
        transparent: true,
        opacity: 0.88,
        clippingPlanes: clipPlanes,
      });
      gemstoneMesh = new THREE.Mesh(gemGeo, gemMat);
      const cxyz = gemSpec.center_xyz || [0, 12, 0];
      gemstoneMesh.position.set(cxyz[0], cxyz[1], cxyz[2]);
      scene.add(gemstoneMesh);
    }

    if (gemSpec && Array.isArray(gemSpec.halo_gems) && gemSpec.halo_gems.length > 0) {
      haloGemGroup = new THREE.Group();
      const hGeo = new THREE.IcosahedronGeometry(0.30, 1);
      hGeo.scale(1.0, 0.75, 1.0);
      const hMat = new THREE.MeshStandardMaterial({
        color: new THREE.Color("#f8fafc"),
        metalness: 0.12,
        roughness: 0.04,
        envMapIntensity: 2.6,
        transparent: true,
        opacity: 0.92,
        clippingPlanes: clipPlanes,
      });
      for (const hg of gemSpec.halo_gems) {
        const hm = new THREE.Mesh(hGeo, hMat);
        hm.position.set(hg.center_xyz[0], hg.center_xyz[1], hg.center_xyz[2]);
        haloGemGroup.add(hm);
      }
      scene.add(haloGemGroup);
    }

    if (appState.activeHighlightZone) {
      applyZoneVertexHighlight(appState.activeHighlightZone);
    }

    const wireMat = new THREE.MeshBasicMaterial({
      color: 0xf2c46d,
      wireframe: true,
      transparent: true,
      opacity: 0.22,
      clippingPlanes: clipPlanes,
    });
    wireMesh = new THREE.Mesh(geometry.clone(), wireMat);
    wireMesh.visible = appState.showWireframe;
    scene.add(wireMesh);

    // Update grid Y position just below bottom of ring
    const bminY = buildReport.mesh_stats.bounds_min_mm[1];
    scene.children.forEach((c) => {
      if (c.isGridHelper) c.position.y = bminY - 1.5;
    });

    buildSizeGuidelinesOverlay(buildReport);
    resizeThreeViewport();
    if (renderer && scene && camera) {
      renderer.render(scene, camera);
    }
    setLoader(false);
    setTimeout(resizeThreeViewport, 150);
    setTimeout(resizeThreeViewport, 600);

    // Report live WebGL render telemetry to backend
    try {
      const container = document.getElementById("canvas-container");
      const vpPanel = document.querySelector(".viewport-panel");
      const gridEl = document.querySelector(".studio-grid");
      const rect = container ? container.getBoundingClientRect() : { width: 0, height: 0, top: 0, left: 0 };
      const vpRect = vpPanel ? vpPanel.getBoundingClientRect() : { width: 0, height: 0, top: 0, left: 0 };
      const canvasRect = renderer && renderer.domElement ? renderer.domElement.getBoundingClientRect() : { width: 0, height: 0 };
      const cw = Math.round(rect.width || (container && container.clientWidth) || (renderer && renderer.domElement.width) || 640);
      const ch = Math.round(rect.height || (container && container.clientHeight) || (renderer && renderer.domElement.height) || 240);
      sidecarFetch("/api/client_telemetry", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          status: "ring_rendered",
          revision: appState.revision,
          vertices: posAttr.count,
          triangles: Math.round(posAttr.count / 3),
          canvas_width: cw,
          canvas_height: ch,
          dom_metrics: {
            window_inner: [window.innerWidth, window.innerHeight],
            container_rect: [Math.round(rect.width), Math.round(rect.height), Math.round(rect.top), Math.round(rect.left)],
            container_client: [container ? container.clientWidth : -1, container ? container.clientHeight : -1],
            vp_rect: [Math.round(vpRect.width), Math.round(vpRect.height), Math.round(vpRect.top), Math.round(vpRect.left)],
            canvas_rect: [Math.round(canvasRect.width), Math.round(canvasRect.height)],
            grid_scroll_top: gridEl ? gridEl.scrollTop : -1,
            hud_faces_text: document.getElementById("hud-faces") ? document.getElementById("hud-faces").textContent : "",
            ds_weight_text: document.getElementById("ds-weight") ? document.getElementById("ds-weight").textContent : "",
            visibility_state: document.visibilityState,
            webgl_context_lost: renderer && renderer.getContext() ? renderer.getContext().isContextLost() : null,
          },
          stl_url: buildReport.exports.stl,
          timestamp: new Date().toISOString(),
        }),
      }).catch(() => {});
    } catch (_) {}
  } catch (err) {
    console.error("Failed loading STL:", err);
    setLoader(false);
  }
}

const ZONE_METADATA = {
  inner_bore: {
    label: "Inner Solid Band Bore (US Ring Size Calibration)",
    hex: "#00f5d4",
  },
  teeth_tiers: {
    label: "Concentric Sandworm Tooth Tiers (Inside Mouth)",
    hex: "#ff9f1c",
  },
  teeth_all: {
    label: "Radial Teeth Count per Concentric Ring",
    hex: "#ff595e",
  },
  teeth_tips: {
    label: "Inward Tooth Projection Length & Sharpness",
    hex: "#ff6b35",
  },
  crown_height: {
    label: "Top Crown Elevation & Deep Maw Funnel Depth",
    hex: "#c77dff",
  },
  bezel_rim: {
    label: "Top Mouth Bezel Collar & Aperture Diameter",
    hex: "#ffd166",
  },
  lattice_cage: {
    label: "Outer Lattice Cage & Carved Diamond Windows",
    hex: "#2ec4b6",
  },
  lattice_ribs: {
    label: "Structural Lattice Rib & Wall Thickness",
    hex: "#3a86ff",
  },
  bottom_width: {
    label: "Bottom Band Shank Width & Side Rim Borders",
    hex: "#ff4d6d",
  },
  full_metal: {
    label: "Full Ring Surface Metal Finish & Casting Alloy",
    hex: "#e2e8f0",
  },
};

function applyZoneVertexHighlight(zoneName) {
  appState.activeHighlightZone = zoneName;
  const pill = document.getElementById("hud-zone-pill");
  const pillDot = document.getElementById("hud-zone-dot");
  const pillText = document.getElementById("hud-zone-text");

  if (!zoneName || !ZONE_METADATA[zoneName]) {
    if (appState.showHeatmap) {
      if (pill) {
        pill.classList.remove("hidden");
        pill.style.borderColor = "#10b981";
      }
      if (pillDot) {
        pillDot.style.background = "#10b981";
        pillDot.style.boxShadow = "0 0 8px #10b981";
      }
      if (pillText) {
        pillText.textContent = "DFM Heatmap: Emerald ≥1.05mm • Amber 0.85mm • Cyan Bore";
      }
    } else if (pill) {
      pill.classList.add("hidden");
    }
  } else {
    const meta = ZONE_METADATA[zoneName];
    if (pill) {
      pill.classList.remove("hidden");
      pill.style.borderColor = meta.hex;
    }
    if (pillDot) {
      pillDot.style.background = meta.hex;
      pillDot.style.boxShadow = `0 0 8px ${meta.hex}`;
    }
    if (pillText) {
      pillText.textContent = meta.label;
    }
  }

  if (!ringMesh || !ringMesh.geometry) return;
  const geom = ringMesh.geometry;
  const posAttr = geom.attributes.position;
  const colorAttr = geom.attributes.color;
  if (!posAttr || !colorAttr) return;

  const matKey = (appState.parameters && appState.parameters.material_key) || "oxidized_dark_silver";
  const matSpec = appState.materials[matKey] || { color_hex: "#7e889b" };
  const baseCol = new THREE.Color(matSpec.color_hex);

  if (!zoneName || !ZONE_METADATA[zoneName]) {
    paintPatinaOrHeatmapColors(geom);
    return;
  }

  const p = appState.parameters || {};
  const rInner = (p.inner_diameter_mm || 18.95) * 0.5;
  const innerWall = p.inner_band_thickness_mm || 1.25;
  const rMawOuter = (p.bezel_outer_diameter_mm || 16.6) * 0.5;
  const rMawInner = rMawOuter * 0.78;
  const crownH = p.crown_height_mm || 6.2;
  const bezelTopY = rInner + crownH;
  const mawBottomY = rInner + innerWall + 0.25;
  const bottomW = p.bottom_width_mm || 6.2;
  const tiersCount = p.teeth_tiers || 5;

  const hiCol = new THREE.Color(ZONE_METADATA[zoneName].hex);
  const altCol = new THREE.Color("#ffd166");
  const dimR = baseCol.r * 0.42;
  const dimG = baseCol.g * 0.42;
  const dimB = baseCol.b * 0.42;

  for (let i = 0; i < posAttr.count; i++) {
    const x = posAttr.getX(i);
    const y = posAttr.getY(i);
    const z = posAttr.getZ(i);

    const rXY = Math.hypot(x, y);
    const rXZ = Math.hypot(x, z);

    let matched = false;
    let useAlt = false;

    if (zoneName === "inner_bore") {
      matched = rXY <= rInner + 0.42;
    } else if (zoneName === "teeth_tiers") {
      if (y > mawBottomY && y < bezelTopY - 0.22 && rXZ < rMawInner - 0.06) {
        matched = true;
        const normY = (y - mawBottomY) / Math.max(1.0, bezelTopY - mawBottomY);
        const tierIdx = Math.floor(normY * tiersCount * 1.3);
        useAlt = tierIdx % 2 === 1;
      }
    } else if (zoneName === "teeth_all" || zoneName === "teeth_tips") {
      if (y > mawBottomY && y < bezelTopY - 0.22 && rXZ < rMawInner - 0.12) {
        matched = true;
        if (zoneName === "teeth_tips" && rXZ > rMawInner * 0.68) {
          useAlt = true;
        }
      }
    } else if (zoneName === "crown_height") {
      matched = y > rInner * 0.45 && rXZ <= rMawOuter + 1.8;
    } else if (zoneName === "bezel_rim") {
      matched = y > bezelTopY - 2.1 && rXZ >= rMawInner - 0.25 && rXZ <= rMawOuter + 0.45;
    } else if (zoneName === "lattice_cage" || zoneName === "lattice_ribs") {
      const inMawCollar = y > 0 && rXZ < rMawOuter * 0.97;
      matched = rXY > rInner + innerWall + 0.12 && !inMawCollar;
    } else if (zoneName === "bottom_width") {
      matched = y < 1.2 || Math.abs(z) > bottomW * 0.44;
    } else if (zoneName === "full_metal") {
      matched = true;
    }

    if (matched) {
      if (useAlt) {
        colorAttr.setXYZ(i, altCol.r, altCol.g, altCol.b);
      } else {
        colorAttr.setXYZ(i, hiCol.r, hiCol.g, hiCol.b);
      }
    } else {
      colorAttr.setXYZ(i, dimR, dimG, dimB);
    }
  }

  colorAttr.needsUpdate = true;
}

function setLoader(visible, text = "Generating Watertight 2-Manifold CSG Ring...") {
  const loader = document.getElementById("viewport-loader");
  const ltext = document.getElementById("loader-text");
  if (ltext) ltext.textContent = text;
  if (loader) {
    loader.classList.toggle("hidden", !visible);
  }
}

function populateSelects() {
  const sizeSelect = document.getElementById("us-size-select");
  if (sizeSelect && sizeSelect.options.length === 0) {
    const keys = Object.keys(appState.usRingSizes).sort((a, b) => parseFloat(a) - parseFloat(b));
    for (const k of keys) {
      const info = appState.usRingSizes[k];
      const opt = document.createElement("option");
      opt.value = info.size;
      opt.textContent = `${info.label} — Ø ${info.inner_diameter_mm.toFixed(2)} mm`;
      sizeSelect.appendChild(opt);
    }
  }

  const matSelect = document.getElementById("material-select");
  if (matSelect && matSelect.options.length === 0) {
    for (const [k, m] of Object.entries(appState.materials)) {
      const opt = document.createElement("option");
      opt.value = k;
      opt.textContent = m.name;
      matSelect.appendChild(opt);
    }
  }

  populateSourceImageSelect();
}

function populateSourceImageSelect() {
  const imgSelect = document.getElementById("source-image-select");
  if (!imgSelect) return;
  const images = appState.availableImages && appState.availableImages.length > 0
    ? appState.availableImages
    : [appState.activeImage || "IMG_4325.jpeg"];

  imgSelect.innerHTML = "";
  for (const imgName of images) {
    const opt = document.createElement("option");
    opt.value = imgName;
    opt.textContent = imgName;
    if (imgName === appState.activeImage) opt.selected = true;
    imgSelect.appendChild(opt);
  }
}

function updateImageTransformUI() {
  const imgEl = document.getElementById("blueprint-preview");
  if (imgEl) {
    imgEl.style.transform = `translate(${appState.imgPanX}px, ${appState.imgPanY}px) scale(${appState.imgZoom})`;
  }
}

function updateLightboxTransformUI() {
  const imgEl = document.getElementById("lightbox-img") || document.getElementById("lightbox-image");
  if (imgEl) {
    imgEl.style.transform = `translate(${appState.lbPanX}px, ${appState.lbPanY}px) scale(${appState.lbZoom})`;
  }
}

function updateRoiReticleUI() {
  const reticle = document.getElementById("roi-reticle");
  if (!reticle) return;
  const p = appState.parameters || {};
  const cx = p.roi_cx !== undefined ? Number(p.roi_cx) : 0.71;
  const cy = p.roi_cy !== undefined ? Number(p.roi_cy) : 0.33;
  const sc = p.roi_scale !== undefined ? Number(p.roi_scale) : 0.35;
  reticle.style.left = `${(cx * 100).toFixed(1)}%`;
  reticle.style.top = `${(cy * 100).toFixed(1)}%`;
  const pxSize = Math.round(Math.max(42, Math.min(130, sc * 155)));
  reticle.style.width = `${pxSize}px`;
  reticle.style.height = `${pxSize}px`;
}

function syncUIWithBuild(build, chatHistory, ringHistory = null) {
  if (!build) return;
  const p = build.parameters;
  const pr = build.printability;
  const sInfo = pr.us_size_info;
  const stats = build.mesh_stats;

  // Header & Export links
  document.getElementById("watertight-text").textContent = stats.is_watertight
    ? "2-Manifold Watertight ✓"
    : "Non-Manifold Warning";
  document.getElementById("size-header-badge").textContent = `${sInfo.label} • Ø ${sInfo.inner_diameter_mm.toFixed(2)} mm`;

  document.getElementById("dl-stl").href = withSidecarToken(build.exports.stl);
  document.getElementById("dl-3mf").href = withSidecarToken(build.exports["3mf"]);
  document.getElementById("dl-obj").href = withSidecarToken(build.exports.obj);
  document.getElementById("dl-stp").href = withSidecarToken(build.exports.stp);

  // Blueprint Preview & Lightbox Image
  if (build.active_image) {
    appState.activeImage = build.active_image;
    const imgSrc = withSidecarToken(`/uploads/${build.active_image}`);
    const previewEl = document.getElementById("blueprint-preview");
    if (previewEl && previewEl.getAttribute("src") !== imgSrc) {
      previewEl.src = imgSrc;
    }
    const lbImgEl = document.getElementById("lightbox-img") || document.getElementById("lightbox-image");
    if (lbImgEl) lbImgEl.src = imgSrc;
    const fnEl = document.getElementById("blueprint-filename");
    if (fnEl) fnEl.textContent = build.active_image;
    const lbTitle = document.getElementById("lightbox-filename");
    if (lbTitle) lbTitle.textContent = `Source Sketch: ${build.active_image}`;
    populateSourceImageSelect();
  }

  const archEl = document.getElementById("blueprint-archetype");
  if (archEl) {
    const modeLabels = {
      sandworm_lattice: "Sandworm Blueprint",
      trex_walking_mech: "Walking T-Rex Mech v4.1",
      multi_view_blueprint: "Multi-View Fusion",
      sketch_relief_signet: "Polar SDF Relief",
      sketch_cutout_cage: "Openwork Cutout Cage",
      shank_wrap_360: "360° Frieze Wrap",
    };
    archEl.textContent = modeLabels[p.generator_mode] || "Sandworm Blueprint";
  }

  const featContainer = document.getElementById("detected-features-list");
  if (featContainer) {
    featContainer.innerHTML = "";
    const feats = (build.image_analysis && build.image_analysis.detected_features) || [
      "Circular Maw Bezel",
      "Concentric Teeth",
      "Outer Lattice Cage",
      "Solid Inner Band",
    ];
    for (const f of feats) {
      const span = document.createElement("span");
      span.className = "feature-tag";
      span.textContent = f;
      featContainer.appendChild(span);
    }
  }

  // Sizing Specs
  document.getElementById("bore-mm-label").textContent = `${sInfo.inner_diameter_mm.toFixed(2)} mm ID`;
  document.getElementById("spec-id").textContent = `${sInfo.inner_diameter_mm.toFixed(2)} mm`;
  document.getElementById("spec-circ").textContent = `${sInfo.inner_circumference_mm.toFixed(1)} mm`;
  document.getElementById("spec-bezel").textContent = `${(p.bezel_outer_diameter_mm || 16.4).toFixed(1)} mm`;
  document.getElementById("spec-bbox").textContent = `${stats.bounding_box_mm[0].toFixed(1)}×${stats.bounding_box_mm[1].toFixed(1)}×${stats.bounding_box_mm[2].toFixed(1)}`;

  // Highlight quick size button if matches
  document.querySelectorAll(".chip-btn").forEach((btn) => {
    const bSize = parseFloat(btn.dataset.size);
    btn.classList.toggle("active", Math.abs(bSize - parseFloat(p.us_size)) < 0.05);
  });

  // Form controls
  document.getElementById("us-size-select").value = String(p.us_size);
  document.getElementById("generator-mode-select").value = p.generator_mode || "sandworm_lattice";
  document.getElementById("material-select").value = p.material_key || "oxidized_dark_silver";

  const setSelectIfPresent = (id, val, fallback) => {
    const el = document.getElementById(id);
    if (el) el.value = val !== undefined && val !== null ? String(val) : fallback;
  };
  setSelectIfPresent("bezel-border-select", p.bezel_border_style, "smooth_step");
  setSelectIfPresent("shank-profile-select", p.shank_profile, "classic_signet");
  setSelectIfPresent("lattice-style-select", p.lattice_style, "diamond_arch");
  setSelectIfPresent("gemstone-mode-select", p.gemstone_mode, "none");
  setSelectIfPresent("relief-profile-select", p.relief_profile, "poisson_dome");
  setSelectIfPresent("symmetry-mode-select", p.symmetry_mode, "none");

  const engraveInput = document.getElementById("inner-engraving-input");
  if (engraveInput) {
    engraveInput.value = p.inner_engraving_text || "";
  }

  updateRoiReticleUI();
  refreshSourceReliefPreview();

  const setSlider = (id, valId, val, fmt) => {
    const el = document.getElementById(id);
    const vel = document.getElementById(valId);
    if (el && val !== undefined) el.value = val;
    if (vel && val !== undefined) vel.textContent = fmt(val);
  };

  setSlider("param-teeth-tiers", "val-teeth-tiers", p.teeth_tiers, (v) => `${v}`);
  setSlider("param-teeth-per-tier", "val-teeth-per-tier", p.teeth_per_tier, (v) => `${v}`);
  setSlider("param-tooth-scale", "val-tooth-scale", p.tooth_length_scale, (v) => `${Number(v).toFixed(2)}x`);
  setSlider("param-crown-height", "val-crown-height", p.crown_height_mm, (v) => `${Number(v).toFixed(1)} mm`);
  setSlider("param-maw-ratio", "val-maw-ratio", p.maw_diameter_ratio, (v) => `${Number(v).toFixed(2)}x`);
  setSlider("param-lattice-density", "val-lattice-density", p.lattice_density, (v) => `${v}`);
  setSlider("param-lattice-rows", "val-lattice-rows", p.lattice_rows ?? 4, (v) => `${v}`);
  setSlider("param-strut-thickness", "val-strut-thickness", p.strut_thickness_mm, (v) => `${Number(v).toFixed(2)} mm`);
  setSlider("param-infill-recess-depth", "val-infill-recess-depth", p.infill_recess_depth_mm ?? 0.82, (v) => `${Number(v).toFixed(2)} mm`);
  setSlider("param-inner-wall", "val-inner-wall", p.inner_band_thickness_mm ?? 1.20, (v) => `${Number(v).toFixed(2)} mm`);
  setSlider("param-bottom-width", "val-bottom-width", p.bottom_width_mm, (v) => `${Number(v).toFixed(1)} mm`);
  setSlider("param-relief-depth", "val-relief-depth", p.relief_depth_mm ?? 1.6, (v) => `${Number(v).toFixed(1)} mm`);

  const solidInfillEl = document.getElementById("param-solid-core-infill");
  if (solidInfillEl) {
    solidInfillEl.checked = Boolean(p.solid_core_infill);
  }

  const openThroatEl = document.getElementById("param-open-throat");
  if (openThroatEl) {
    openThroatEl.checked = Boolean(p.open_throat);
  }

  // Center HUD
  document.getElementById("hud-design-title").textContent = build.design_title.toUpperCase();
  document.getElementById("hud-material-name").textContent = pr.selected_material;
  document.getElementById("hud-faces").textContent = stats.faces.toLocaleString();
  document.getElementById("hud-volume").textContent = `${pr.volume_cm3.toFixed(2)} cm³`;
  document.getElementById("hud-build-ms").textContent = `${build.build_time_ms} ms`;

  document.getElementById("hud-size-label").textContent = sInfo.label;
  document.getElementById("hud-size-dims").textContent = `Inner Bore Ø ${sInfo.inner_diameter_mm.toFixed(2)} mm • Circumference ${sInfo.inner_circumference_mm.toFixed(1)} mm`;

  // Bottom Dropshipper Bar
  document.getElementById("ds-weight").textContent = `${pr.weight_grams.toFixed(2)} g`;
  document.getElementById("ds-cost").textContent = `$${pr.estimated_dropship_cost_usd.toFixed(2)} USD`;
  document.getElementById("ds-min-wall").textContent = `${Number(p.strut_thickness_mm).toFixed(2)} mm ✓`;
  const matObj = appState.materials[p.material_key || "oxidized_dark_silver"];
  if (matObj) {
    document.getElementById("ds-process").textContent = matObj.process;
  }

  // Right Panel Printability Checklist
  const checksEl = document.getElementById("printability-checks");
  if (checksEl) {
    checksEl.innerHTML = "";
    for (const ch of pr.checks) {
      const div = document.createElement("div");
      div.className = "check-item";
      div.innerHTML = `
        <div class="check-item-title">
          <span style="color:${ch.passed ? "var(--ok)" : "var(--warn)"}">${ch.passed ? "✔" : "⚠"}</span>
          <span>${ch.name}</span>
        </div>
        <div class="check-item-detail">${ch.detail}</div>
      `;
      checksEl.appendChild(div);
    }
  }

  if (Array.isArray(appState.ringTabs) && appState.activeTabId) {
    const activeTabObj = appState.ringTabs.find((t) => t.tab_id === appState.activeTabId);
    if (activeTabObj) {
      if (p.us_size !== undefined) activeTabObj.us_size = Number(p.us_size);
      if (ringHistory && Array.isArray(ringHistory.entries)) {
        activeTabObj.history_steps = ringHistory.entries.length;
      }
      renderRingTabsBar(appState.ringTabs, appState.activeTabId);
    }
  }

  if (ringHistory) {
    renderRingHistory(ringHistory);
  }
}

function refreshSourceReliefPreview() {
  const previewImg = document.getElementById("source-relief-preview-img");
  if (!previewImg || previewImg.classList.contains("hidden")) return;
  const p = appState.parameters || {};
  const cx = p.roi_cx !== undefined ? Number(p.roi_cx) : 0.71;
  const cy = p.roi_cy !== undefined ? Number(p.roi_cy) : 0.33;
  const sc = p.roi_scale !== undefined ? Number(p.roi_scale) : 0.35;
  const prof = document.getElementById("relief-profile-select")?.value || p.relief_profile || "poisson_dome";
  const sym = document.getElementById("symmetry-mode-select")?.value || p.symmetry_mode || "none";
  const q = new URLSearchParams({
    image: appState.activeImage || "IMG_4325.jpeg",
    roi_cx: String(cx),
    roi_cy: String(cy),
    roi_scale: String(sc),
    relief_profile: prof,
    symmetry_mode: sym,
    t: String(Date.now()),
  });
  previewImg.src = withSidecarToken(`/api/image/relief-preview?${q.toString()}`);
}

function renderRingHistory(ringHistory) {
  if (!ringHistory || !ringHistory.entries) return;
  const entries = ringHistory.entries;
  const cursor = ringHistory.cursor !== undefined ? ringHistory.cursor : entries.length - 1;
  const lastCkpt = ringHistory.last_checkpoint || entries[0];

  const ringNameEl = document.getElementById("history-ring-name");
  if (ringNameEl) {
    const activeTabObj = (appState.ringTabs || []).find((t) => t.tab_id === appState.activeTabId);
    ringNameEl.textContent = (activeTabObj && activeTabObj.title) || ringHistory.ring_id || appState.activeImage;
  }

  const countBadge = document.getElementById("history-count-badge");
  if (countBadge) countBadge.textContent = `${entries.length} step${entries.length === 1 ? "" : "s"}`;

  const wbCountBadge = document.getElementById("wb-history-count");
  if (wbCountBadge) wbCountBadge.textContent = `${entries.length}`;

  const ckptLabelEl = document.getElementById("active-ckpt-label");
  if (ckptLabelEl && lastCkpt) {
    ckptLabelEl.textContent = lastCkpt.checkpoint_name || `Step #${lastCkpt.step}`;
  }

  // Live Checkpoint Diff Comparison Banner
  const diffBannerEl = document.getElementById("ckpt-diff-banner");
  if (diffBannerEl && lastCkpt && entries[cursor]) {
    const curP = entries[cursor].parameters || {};
    const ckP = lastCkpt.parameters || {};
    const keysToCompare = [
      ["us_size", "Size"],
      ["generator_mode", "Mode"],
      ["bezel_border_style", "Border"],
      ["shank_profile", "Shank"],
      ["lattice_style", "Lattice"],
      ["gemstone_mode", "Gem"],
      ["teeth_tiers", "Tiers"],
      ["strut_thickness_mm", "Strut"],
      ["inner_engraving_text", "Engraving"],
    ];
    const diffs = [];
    for (const [k, lbl] of keysToCompare) {
      if (curP[k] !== undefined && ckP[k] !== undefined && String(curP[k]) !== String(ckP[k])) {
        diffs.push(`${lbl}: ${ckP[k] || "None"} → ${curP[k] || "None"}`);
      }
    }
    const ckName = lastCkpt.checkpoint_name || `Step #${lastCkpt.step}`;
    if (diffs.length === 0) {
      diffBannerEl.innerHTML = `<div class="ckpt-diff-head"><span>⚖️ Matches Save Point: ${ckName}</span><span style="color:var(--ok)">0 diffs ✓</span></div>`;
    } else {
      diffBannerEl.innerHTML = `
        <div class="ckpt-diff-head">
          <span>⚖️ Diff vs ${ckName}</span>
          <span>${diffs.length} change${diffs.length === 1 ? "" : "s"}</span>
        </div>
        <div class="ckpt-diff-pills">${diffs.map((d) => `<span class="ckpt-diff-pill">${d}</span>`).join("")}</div>
      `;
    }
  }

  const canUndo = cursor > 0;
  const canRedo = cursor < entries.length - 1;

  const undoBtn = document.getElementById("btn-undo");
  if (undoBtn) {
    undoBtn.disabled = !canUndo;
    undoBtn.textContent = canUndo ? `↩ Undo (#${entries[cursor - 1].step})` : "↩ Undo";
  }
  const wbUndoBtn = document.getElementById("wb-btn-undo");
  if (wbUndoBtn) wbUndoBtn.disabled = !canUndo;

  const redoBtn = document.getElementById("btn-redo");
  if (redoBtn) {
    redoBtn.disabled = !canRedo;
    redoBtn.textContent = canRedo ? `↪ Redo (#${entries[cursor + 1].step})` : "↪ Redo";
  }
  const wbRedoBtn = document.getElementById("wb-btn-redo");
  if (wbRedoBtn) wbRedoBtn.disabled = !canRedo;

  const listEl = document.getElementById("ring-history-list");
  if (!listEl) return;
  listEl.innerHTML = "";

  // Show newest first so latest changes are right at the top
  for (let i = entries.length - 1; i >= 0; i--) {
    const item = entries[i];
    const div = document.createElement("div");
    const isActive = i === cursor;
    div.className = `history-item${isActive ? " active" : ""}${item.is_checkpoint ? " is-ckpt" : ""}`;

    const timeStr = item.timestamp
      ? new Date(item.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })
      : "";
    const usSize = item.parameters && item.parameters.us_size ? `US ${item.parameters.us_size}` : "";
    const changes = Array.isArray(item.changes) ? item.changes : [];

    let diffHtml = "";
    if (changes.length > 0) {
      diffHtml = `<div class="history-diffs">${changes
        .map((c) => `<span class="diff-pill">${c}</span>`)
        .join("")}</div>`;
    }

    const activePill = isActive ? `<span style="color:var(--teal);font-weight:700;">● Active</span>` : `<span>${timeStr}</span>`;

    div.innerHTML = `
      <div class="history-top">
        <span class="history-step-badge">#${item.step} • ${usSize}</span>
        ${item.is_checkpoint ? `<span class="history-ckpt-tag">★ ${item.checkpoint_name || "Save Point"}</span>` : activePill}
      </div>
      <div class="history-summary">${item.summary || "Updated parameters"}</div>
      ${diffHtml}
    `;

    div.addEventListener("click", () => {
      restoreHistoryStep(item.step);
    });
    listEl.appendChild(div);
  }
}

function gatherParametersFromUI() {
  const getVal = (id, fallback) => {
    const el = document.getElementById(id);
    return el ? el.value : fallback;
  };
  const openThroatEl = document.getElementById("param-open-throat");
  const solidInfillEl = document.getElementById("param-solid-core-infill");
  const engraveEl = document.getElementById("inner-engraving-input");
  const p = appState.parameters || {};

  return {
    us_size: parseFloat(getVal("us-size-select", 9.0)),
    generator_mode: getVal("generator-mode-select", "sandworm_lattice"),
    bezel_border_style: getVal("bezel-border-select", "smooth_step"),
    shank_profile: getVal("shank-profile-select", "classic_signet"),
    lattice_style: getVal("lattice-style-select", "diamond_arch"),
    gemstone_mode: getVal("gemstone-mode-select", "none"),
    relief_profile: getVal("relief-profile-select", "poisson_dome"),
    symmetry_mode: getVal("symmetry-mode-select", "none"),
    inner_engraving_text: engraveEl ? engraveEl.value.trim().toUpperCase() : (p.inner_engraving_text || ""),
    roi_cx: p.roi_cx !== undefined ? Number(p.roi_cx) : 0.71,
    roi_cy: p.roi_cy !== undefined ? Number(p.roi_cy) : 0.33,
    roi_scale: p.roi_scale !== undefined ? Number(p.roi_scale) : 0.35,
    material_key: getVal("material-select", "oxidized_dark_silver"),
    teeth_tiers: parseInt(getVal("param-teeth-tiers", 6), 10),
    teeth_per_tier: parseInt(getVal("param-teeth-per-tier", 36), 10),
    tooth_length_scale: parseFloat(getVal("param-tooth-scale", 1.15)),
    crown_height_mm: parseFloat(getVal("param-crown-height", 6.4)),
    maw_diameter_ratio: parseFloat(getVal("param-maw-ratio", 1.0)),
    lattice_density: parseInt(getVal("param-lattice-density", 16), 10),
    lattice_rows: parseInt(getVal("param-lattice-rows", 4), 10),
    strut_thickness_mm: parseFloat(getVal("param-strut-thickness", 1.05)),
    infill_recess_depth_mm: parseFloat(getVal("param-infill-recess-depth", 0.82)),
    solid_core_infill: solidInfillEl ? Boolean(solidInfillEl.checked) : false,
    inner_band_thickness_mm: parseFloat(getVal("param-inner-wall", 1.20)),
    bottom_width_mm: parseFloat(getVal("param-bottom-width", 6.2)),
    relief_depth_mm: parseFloat(getVal("param-relief-depth", 1.6)),
    open_throat: openThroatEl ? Boolean(openThroatEl.checked) : false,
  };
}

async function triggerGenerate(paramsOverride = null, reason = "Adjusted slider") {
  setLoader(true);
  const params = paramsOverride || gatherParametersFromUI();
  try {
    const res = await sidecarFetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        parameters: params,
        image_filename: appState.activeImage,
        reason,
      }),
    });
    const data = await res.json();
    appState.revision = data.revision;
    appState.parameters = data.parameters;
    syncUIWithBuild(data.build, null, data.ring_history);
    await loadRingMeshFromBuild(data.build);
  } catch (err) {
    console.error("Generation error:", err);
    setLoader(false);
  }
}

async function sendChatFeedback(messageText) {
  if (!messageText || !messageText.trim()) return;
  setLoader(true, `Applying "${messageText.slice(0, 40)}..."`);
  try {
    const res = await sidecarFetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: messageText,
        parameters: gatherParametersFromUI(),
        image_filename: appState.activeImage,
      }),
    });
    const data = await res.json();
    appState.revision = data.revision;
    appState.parameters = data.parameters;
    syncUIWithBuild(data.build, data.chat_history, data.ring_history);
    await loadRingMeshFromBuild(data.build);
    showToast(`⚡ Applied: ${messageText.slice(0, 36)}`);
  } catch (err) {
    console.error("Chat feedback error:", err);
    setLoader(false);
  }
}

async function triggerUndo() {
  setLoader(true, "Undoing last 3D model change...");
  try {
    const res = await sidecarFetch("/api/undo", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
    });
    const data = await res.json();
    appState.revision = data.revision;
    appState.parameters = data.parameters;
    syncUIWithBuild(data.build, null, data.ring_history);
    await loadRingMeshFromBuild(data.build);
    showToast("↩ Undid last 3D change");
  } catch (err) {
    console.error("Undo error:", err);
    setLoader(false);
  }
}

async function triggerRedo() {
  setLoader(true, "Redoing 3D model step...");
  try {
    const res = await sidecarFetch("/api/redo", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
    });
    const data = await res.json();
    appState.revision = data.revision;
    appState.parameters = data.parameters;
    syncUIWithBuild(data.build, null, data.ring_history);
    await loadRingMeshFromBuild(data.build);
    showToast("↪ Redid 3D step");
  } catch (err) {
    console.error("Redo error:", err);
    setLoader(false);
  }
}

async function triggerSaveCheckpoint() {
  const nameInput = document.getElementById("ckpt-custom-name");
  const customName = nameInput && nameInput.value.trim() ? nameInput.value.trim() : null;
  try {
    const res = await sidecarFetch("/api/checkpoint", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        parameters: gatherParametersFromUI(),
        image_filename: appState.activeImage,
        checkpoint_name: customName,
      }),
    });
    const data = await res.json();
    appState.revision = data.revision;
    if (nameInput) nameInput.value = "";
    if (data.ring_history) {
      renderRingHistory(data.ring_history);
    }
    showToast(`★ Saved checkpoint${customName ? `: ${customName}` : ""}`);
  } catch (err) {
    console.error("Save checkpoint error:", err);
  }
}

async function triggerResetToCheckpoint() {
  setLoader(true, "Resetting ring to last Save Point (Checkpoint)...");
  try {
    const res = await sidecarFetch("/api/reset_checkpoint", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
    });
    const data = await res.json();
    appState.revision = data.revision;
    appState.parameters = data.parameters;
    syncUIWithBuild(data.build, null, data.ring_history);
    await loadRingMeshFromBuild(data.build);
    showToast("⏮ Reset to Save Point");
  } catch (err) {
    console.error("Reset checkpoint error:", err);
    setLoader(false);
  }
}

async function restoreHistoryStep(stepNum) {
  setLoader(true, `Restoring Ring History Step #${stepNum}...`);
  try {
    const res = await sidecarFetch("/api/restore_history", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        step: stepNum,
        image_filename: appState.activeImage,
      }),
    });
    const data = await res.json();
    appState.revision = data.revision;
    appState.parameters = data.parameters;
    syncUIWithBuild(data.build, null, data.ring_history);
    await loadRingMeshFromBuild(data.build);
    showToast(`Restored Step #${stepNum}`);
  } catch (err) {
    console.error("Restore step error:", err);
    setLoader(false);
  }
}

async function selectSourceImage(imageFilename) {
  if (!imageFilename) return;
  setLoader(true, `Loading "${imageFilename}" & its 3D Ring History...`);
  try {
    const res = await sidecarFetch("/api/select_image", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        image_filename: imageFilename,
      }),
    });
    const data = await res.json();
    appState.revision = data.revision;
    appState.activeImage = data.active_image;
    if (data.available_images) appState.availableImages = data.available_images;
    appState.parameters = data.parameters;
    appState.imgZoom = 1.0;
    appState.imgPanX = 0;
    appState.imgPanY = 0;
    updateImageTransformUI();
    syncUIWithBuild(data.build, null, data.ring_history);
    await loadRingMeshFromBuild(data.build);
    showToast(`Loaded ${imageFilename}`);
  } catch (err) {
    console.error("Select image error:", err);
    setLoader(false);
  }
}

function fileToDataURL(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = (err) => reject(err);
    reader.readAsDataURL(file);
  });
}

async function handleImageUpload(file) {
  if (!file) return;
  setLoader(true, `Analyzing "${file.name}" & Building 3D Ring...`);
  try {
    const dataUrl = await fileToDataURL(file);
    const res = await sidecarFetch("/api/upload_json", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        filename: file.name,
        data_base64: dataUrl,
        us_size: parseFloat(document.getElementById("us-size-select").value || "9"),
        generator_mode: "auto",
      }),
    });
    const data = await res.json();
    appState.revision = data.revision;
    appState.activeImage = data.active_image;
    if (data.available_images) appState.availableImages = data.available_images;
    appState.parameters = data.build.parameters;
    appState.imgZoom = 1.0;
    appState.imgPanX = 0;
    appState.imgPanY = 0;
    updateImageTransformUI();
    syncUIWithBuild(data.build, data.chat_history, data.ring_history);
    await loadRingMeshFromBuild(data.build);
    showToast(`Uploaded & generated ${data.active_image}`);
  } catch (err) {
    console.error("Upload failed:", err);
    setLoader(false);
  }
}

function bindImageInspectorEvents() {
  const viewport = document.getElementById("image-pan-stage") || document.getElementById("blueprint-viewport");
  const zoomInBtn = document.getElementById("img-zoom-in");
  const zoomOutBtn = document.getElementById("img-zoom-out");
  const zoomResetBtn = document.getElementById("img-zoom-reset");
  const fullscreenBtn = document.getElementById("img-open-lightbox") || document.getElementById("img-fullscreen-btn");
  const imgSelect = document.getElementById("source-image-select");

  if (imgSelect) {
    imgSelect.addEventListener("change", () => {
      selectSourceImage(imgSelect.value);
    });
  }

  if (zoomInBtn) {
    zoomInBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      appState.imgZoom = Math.min(5.0, +(appState.imgZoom + 0.25).toFixed(2));
      updateImageTransformUI();
    });
  }
  if (zoomOutBtn) {
    zoomOutBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      appState.imgZoom = Math.max(0.5, +(appState.imgZoom - 0.25).toFixed(2));
      if (appState.imgZoom <= 1.0) {
        appState.imgPanX = 0;
        appState.imgPanY = 0;
      }
      updateImageTransformUI();
    });
  }
  if (zoomResetBtn) {
    zoomResetBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      appState.imgZoom = 1.0;
      appState.imgPanX = 0;
      appState.imgPanY = 0;
      updateImageTransformUI();
    });
  }

  if (viewport) {
    let isDragging = false;
    let startX = 0;
    let startY = 0;

    viewport.addEventListener(
      "wheel",
      (e) => {
        e.preventDefault();
        const delta = e.deltaY < 0 ? 0.18 : -0.18;
        appState.imgZoom = Math.min(5.0, Math.max(0.5, +(appState.imgZoom + delta).toFixed(2)));
        if (appState.imgZoom <= 1.0) {
          appState.imgPanX = 0;
          appState.imgPanY = 0;
        }
        updateImageTransformUI();
      },
      { passive: false }
    );

    viewport.addEventListener("mousedown", (e) => {
      if (e.button !== 0) return;
      e.stopPropagation();
      isDragging = true;
      startX = e.clientX - appState.imgPanX;
      startY = e.clientY - appState.imgPanY;
    });

    window.addEventListener("mousemove", (e) => {
      if (!isDragging) return;
      appState.imgPanX = e.clientX - startX;
      appState.imgPanY = e.clientY - startY;
      updateImageTransformUI();
    });

    window.addEventListener("mouseup", () => {
      isDragging = false;
    });

    viewport.addEventListener("dblclick", (e) => {
      e.stopPropagation();
      openLightboxModal();
    });
  }

  // Lightbox Modal Controls
  const modal = document.getElementById("image-lightbox-modal");
  const lbClose = document.getElementById("lb-close");
  const lbZoomIn = document.getElementById("lb-zoom-in");
  const lbZoomOut = document.getElementById("lb-zoom-out");
  const lbZoomReset = document.getElementById("lb-zoom-reset");
  const lbStage = document.getElementById("lightbox-stage") || document.getElementById("lb-stage");

  function openLightboxModal() {
    if (!modal) return;
    appState.lbZoom = 1.0;
    appState.lbPanX = 0;
    appState.lbPanY = 0;
    updateLightboxTransformUI();
    modal.classList.remove("hidden");
  }

  if (fullscreenBtn) {
    fullscreenBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      openLightboxModal();
    });
  }

  if (lbClose && modal) {
    lbClose.addEventListener("click", () => modal.classList.add("hidden"));
    modal.addEventListener("click", (e) => {
      if (e.target === modal) modal.classList.add("hidden");
    });
  }

  if (lbZoomIn) {
    lbZoomIn.addEventListener("click", () => {
      appState.lbZoom = Math.min(6.0, +(appState.lbZoom + 0.35).toFixed(2));
      updateLightboxTransformUI();
    });
  }
  if (lbZoomOut) {
    lbZoomOut.addEventListener("click", () => {
      appState.lbZoom = Math.max(0.4, +(appState.lbZoom - 0.35).toFixed(2));
      updateLightboxTransformUI();
    });
  }
  if (lbZoomReset) {
    lbZoomReset.addEventListener("click", () => {
      appState.lbZoom = 1.0;
      appState.lbPanX = 0;
      appState.lbPanY = 0;
      updateLightboxTransformUI();
    });
  }

  if (lbStage) {
    let lbDrag = false;
    let lbStartX = 0;
    let lbStartY = 0;

    lbStage.addEventListener(
      "wheel",
      (e) => {
        e.preventDefault();
        const delta = e.deltaY < 0 ? 0.22 : -0.22;
        appState.lbZoom = Math.min(6.0, Math.max(0.4, +(appState.lbZoom + delta).toFixed(2)));
        updateLightboxTransformUI();
      },
      { passive: false }
    );

    lbStage.addEventListener("mousedown", (e) => {
      lbDrag = true;
      lbStartX = e.clientX - appState.lbPanX;
      lbStartY = e.clientY - appState.lbPanY;
    });

    window.addEventListener("mousemove", (e) => {
      if (!lbDrag) return;
      appState.lbPanX = e.clientX - lbStartX;
      appState.lbPanY = e.clientY - lbStartY;
      updateLightboxTransformUI();
    });

    window.addEventListener("mouseup", () => {
      lbDrag = false;
    });
  }
}

function bindWorkbenchAndResizerEvents() {
  const studioGrid = document.getElementById("studio-grid");

  // Workbench section tabs (All, Sliders, Image, History, Checks)
  document.querySelectorAll(".wb-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetTab = btn.dataset.wbTab || btn.dataset.tab || "all";
      appState.activeTab = targetTab;
      document.querySelectorAll(".wb-tab").forEach((b) => {
        b.classList.toggle("active", b === btn);
      });
      document.querySelectorAll("[data-wb-section]").forEach((sec) => {
        const secType = sec.getAttribute("data-wb-section");
        sec.classList.toggle("wb-hidden", targetTab !== "all" && secType !== targetTab);
      });
    });
  });

  // Quick Undo/Redo/Save/Reset in Sticky Workbench Bar
  const wbUndo = document.getElementById("wb-btn-undo");
  if (wbUndo) wbUndo.addEventListener("click", () => triggerUndo());

  const wbRedo = document.getElementById("wb-btn-redo");
  if (wbRedo) wbRedo.addEventListener("click", () => triggerRedo());

  const wbSave = document.getElementById("wb-btn-save");
  if (wbSave) wbSave.addEventListener("click", () => triggerSaveCheckpoint());

  const wbReset = document.getElementById("wb-btn-reset");
  if (wbReset) wbReset.addEventListener("click", () => triggerResetToCheckpoint());

  // 3D Stage Vertical Splitter Handle
  const resizer = document.getElementById("stage-resizer");
  const viewportPanel = document.getElementById("viewport-panel");
  if (resizer && viewportPanel) {
    let draggingStage = false;
    let startY = 0;
    let startH = 330;

    resizer.addEventListener("mousedown", (e) => {
      draggingStage = true;
      startY = e.clientY;
      startH = viewportPanel.getBoundingClientRect().height;
      document.body.style.userSelect = "none";
    });

    window.addEventListener("mousemove", (e) => {
      if (!draggingStage) return;
      const newH = Math.max(210, Math.min(window.innerHeight * 0.72, startH + (e.clientY - startY)));
      document.documentElement.style.setProperty("--stage-height", `${Math.round(newH)}px`);
      viewportPanel.classList.remove("expanded-stage");
      resizeThreeViewport();
    });

    window.addEventListener("mouseup", () => {
      if (draggingStage) {
        draggingStage = false;
        document.body.style.userSelect = "";
      }
    });
  }

  // Expand 3D Stage Toggle Button
  const expand3dBtn = document.getElementById("toggle-expand-3d");
  if (expand3dBtn && viewportPanel) {
    expand3dBtn.addEventListener("click", () => {
      const expanded = viewportPanel.classList.toggle("expanded-stage");
      expand3dBtn.classList.toggle("active", expanded);
      setTimeout(resizeThreeViewport, 50);
    });
  }

  // Toggle Docked Sidecar vs Wide 3-Column Layout
  const layoutBtn = document.getElementById("toggle-layout-mode");
  if (layoutBtn && studioGrid) {
    layoutBtn.addEventListener("click", () => {
      if (studioGrid.classList.contains("force-wide")) {
        studioGrid.classList.remove("force-wide");
        studioGrid.classList.add("force-docked");
        layoutBtn.textContent = "◫ Docked";
      } else if (studioGrid.classList.contains("force-docked")) {
        studioGrid.classList.remove("force-docked");
        studioGrid.classList.add("force-wide");
        layoutBtn.textContent = "◫ Wide";
      } else {
        if (window.innerWidth < 1140) {
          studioGrid.classList.add("force-wide");
          layoutBtn.textContent = "◫ Wide";
        } else {
          studioGrid.classList.add("force-docked");
          layoutBtn.textContent = "◫ Docked";
        }
      }
      setTimeout(resizeThreeViewport, 60);
    });
  }
}

function bindUIEvents() {
  // Live slider value display + rebuild on change
  const sliders = [
    ["param-teeth-tiers", "val-teeth-tiers", (v) => `${v}`, "Tooth Tiers"],
    ["param-teeth-per-tier", "val-teeth-per-tier", (v) => `${v}`, "Teeth / Tier"],
    ["param-tooth-scale", "val-tooth-scale", (v) => `${Number(v).toFixed(2)}x`, "Tooth Projection"],
    ["param-crown-height", "val-crown-height", (v) => `${Number(v).toFixed(1)} mm`, "Crown Height"],
    ["param-maw-ratio", "val-maw-ratio", (v) => `${Number(v).toFixed(2)}x`, "Maw Opening Ratio"],
    ["param-lattice-density", "val-lattice-density", (v) => `${v}`, "Lattice Windows"],
    ["param-lattice-rows", "val-lattice-rows", (v) => `${v}`, "Lattice Rows"],
    ["param-strut-thickness", "val-strut-thickness", (v) => `${Number(v).toFixed(2)} mm`, "Lattice Rib Wall"],
    ["param-infill-recess-depth", "val-infill-recess-depth", (v) => `${Number(v).toFixed(2)} mm`, "Lattice Relief Pocket Depth"],
    ["param-inner-wall", "val-inner-wall", (v) => `${Number(v).toFixed(2)} mm`, "Inner Band Wall"],
    ["param-bottom-width", "val-bottom-width", (v) => `${Number(v).toFixed(1)} mm`, "Bottom Shank Width"],
    ["param-relief-depth", "val-relief-depth", (v) => `${Number(v).toFixed(1)} mm`, "Carving Depth"],
  ];

  for (const [id, valId, fmt, label] of sliders) {
    const el = document.getElementById(id);
    const vel = document.getElementById(valId);
    if (!el || !vel) continue;
    el.addEventListener("input", () => {
      vel.textContent = fmt(el.value);
    });
    el.addEventListener("change", () => {
      triggerGenerate(null, `Adjusted ${label} (${fmt(el.value)})`);
    });
  }

  const solidInfillEl = document.getElementById("param-solid-core-infill");
  if (solidInfillEl) {
    solidInfillEl.addEventListener("change", () => {
      triggerGenerate(null, `Set Solid Core Infill (Hygienic No-Cavity) = ${solidInfillEl.checked ? "On" : "Off"}`);
    });
  }

  const openThroatEl = document.getElementById("param-open-throat");
  if (openThroatEl) {
    openThroatEl.addEventListener("change", () => {
      triggerGenerate(null, `Set Open Throat Bore = ${openThroatEl.checked ? "On" : "Off"}`);
    });
  }

  document.getElementById("us-size-select").addEventListener("change", (e) => {
    triggerGenerate(null, `Changed US Ring Size to ${e.target.value}`);
  });

  document.getElementById("generator-mode-select").addEventListener("change", (e) => {
    triggerGenerate(null, `Switched 3D mode to ${e.target.value}`);
  });

  const bindExtraSelect = (id, label) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener("change", (e) => {
      refreshSourceReliefPreview();
      triggerGenerate(null, `Changed ${label} to ${e.target.value}`);
    });
  };
  bindExtraSelect("bezel-border-select", "Bezel Border");
  bindExtraSelect("shank-profile-select", "Shank Profile");
  bindExtraSelect("lattice-style-select", "Lattice Topology");
  bindExtraSelect("gemstone-mode-select", "Gemstone Seat");
  bindExtraSelect("relief-profile-select", "Relief Solver");
  bindExtraSelect("symmetry-mode-select", "Symmetry Lock");

  // Inside-Bore 3D Custom Intaglio Engraving & Hallmarking
  const engraveInput = document.getElementById("inner-engraving-input");
  const engraveBtn = document.getElementById("apply-engraving-btn");
  if (engraveBtn && engraveInput) {
    engraveBtn.addEventListener("click", () => {
      const txt = engraveInput.value.trim().toUpperCase();
      triggerGenerate(null, txt ? `Carved inside-bore engraving: "${txt}"` : "Cleared inside-bore engraving");
    });
    engraveInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        const txt = engraveInput.value.trim().toUpperCase();
        triggerGenerate(null, txt ? `Carved inside-bore engraving: "${txt}"` : "Cleared inside-bore engraving");
      }
    });
  }
  document.querySelectorAll(".engrave-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      if (engraveInput) {
        engraveInput.value = chip.dataset.engrave || "";
      }
      const txt = (chip.dataset.engrave || "").trim().toUpperCase();
      triggerGenerate(null, txt ? `Carved inside-bore engraving: "${txt}"` : "Cleared inside-bore engraving");
    });
  });

  // Source Image Viewer Live 2D->3D Relief & Normal Map Preview Toggle
  const reliefMapToggleBtn = document.getElementById("img-relief-map-toggle");
  const reliefPreviewImg = document.getElementById("source-relief-preview-img");
  if (reliefMapToggleBtn && reliefPreviewImg) {
    reliefMapToggleBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      const hidden = reliefPreviewImg.classList.toggle("hidden");
      reliefMapToggleBtn.classList.toggle("active", !hidden);
      if (!hidden) {
        refreshSourceReliefPreview();
        showToast("🗺️ Showing live 2D→3D SDF/Poisson Heightfield & Normal Map");
      }
    });
  }

  document.getElementById("material-select").addEventListener("change", (e) => {
    triggerGenerate(null, `Switched metal finish to ${e.target.value}`);
  });

  // 2D->3D ROI Preset Chips & Draggable Reticle
  document.querySelectorAll(".roi-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.querySelectorAll(".roi-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      appState.parameters = appState.parameters || {};
      appState.parameters.roi_cx = parseFloat(chip.dataset.roiCx);
      appState.parameters.roi_cy = parseFloat(chip.dataset.roiCy);
      appState.parameters.roi_scale = parseFloat(chip.dataset.roiScale);
      updateRoiReticleUI();
      refreshSourceReliefPreview();
      const curMode = document.getElementById("generator-mode-select")?.value || "sandworm_lattice";
      if (curMode !== "sandworm_lattice") {
        triggerGenerate(null, `Updated 2D→3D ROI to ${chip.textContent}`);
      } else {
        showToast(`🎯 ROI set to ${chip.textContent} (switch to Relief / Cutout / 360° mode to sculpt)`);
      }
    });
  });

  const toggleRoiBtn = document.getElementById("img-toggle-roi");
  const roiReticle = document.getElementById("roi-reticle");
  if (toggleRoiBtn && roiReticle) {
    toggleRoiBtn.addEventListener("click", () => {
      const hidden = roiReticle.classList.toggle("hidden");
      toggleRoiBtn.classList.toggle("active", !hidden);
    });

    let draggingRoi = false;
    roiReticle.addEventListener("pointerdown", (e) => {
      e.stopPropagation();
      draggingRoi = true;
      roiReticle.setPointerCapture(e.pointerId);
    });
    roiReticle.addEventListener("pointermove", (e) => {
      if (!draggingRoi) return;
      e.stopPropagation();
      const stage = document.getElementById("image-pan-stage");
      if (!stage) return;
      const rect = stage.getBoundingClientRect();
      const nx = Math.max(0.08, Math.min(0.92, (e.clientX - rect.left) / Math.max(1, rect.width)));
      const ny = Math.max(0.08, Math.min(0.92, (e.clientY - rect.top) / Math.max(1, rect.height)));
      appState.parameters = appState.parameters || {};
      appState.parameters.roi_cx = Number(nx.toFixed(3));
      appState.parameters.roi_cy = Number(ny.toFixed(3));
      updateRoiReticleUI();
    });
    roiReticle.addEventListener("pointerup", (e) => {
      if (!draggingRoi) return;
      e.stopPropagation();
      draggingRoi = false;
      refreshSourceReliefPreview();
      const curMode = document.getElementById("generator-mode-select")?.value || "sandworm_lattice";
      if (curMode !== "sandworm_lattice") {
        triggerGenerate(null, `Moved 2D→3D Crown ROI to (${appState.parameters.roi_cx}, ${appState.parameters.roi_cy})`);
      }
    });
  }

  document.getElementById("apply-params-btn").addEventListener("click", () => {
    triggerGenerate(null, "Manual 3D CSG rebuild");
  });

  const undoBtn = document.getElementById("btn-undo");
  if (undoBtn) undoBtn.addEventListener("click", () => triggerUndo());

  const redoBtn = document.getElementById("btn-redo");
  if (redoBtn) redoBtn.addEventListener("click", () => triggerRedo());

  const saveCkptBtn = document.getElementById("btn-save-ckpt");
  if (saveCkptBtn) saveCkptBtn.addEventListener("click", () => triggerSaveCheckpoint());

  const resetCkptBtn = document.getElementById("btn-reset-ckpt");
  if (resetCkptBtn) resetCkptBtn.addEventListener("click", () => triggerResetToCheckpoint());

  // Quick US Size buttons
  document.querySelectorAll(".chip-btn").forEach((btn) => {
    btn.addEventListener("mouseenter", () => applyZoneVertexHighlight("inner_bore"));
    btn.addEventListener("mouseleave", () => applyZoneVertexHighlight(null));
    btn.addEventListener("click", () => {
      const targetSize = parseFloat(btn.dataset.size);
      document.getElementById("us-size-select").value = String(targetSize);
      triggerGenerate(null, `Selected US Size ${targetSize}`);
    });
  });

  // Interactive 3D Zone Highlighting on Slider / Control Hover & Drag
  document.querySelectorAll("[data-zone]").forEach((el) => {
    const zone = el.getAttribute("data-zone");
    el.addEventListener("mouseenter", () => applyZoneVertexHighlight(zone));
    el.addEventListener("mouseleave", () => applyZoneVertexHighlight(null));
    const inputChild = el.querySelector("input, select");
    if (inputChild) {
      inputChild.addEventListener("focus", () => applyZoneVertexHighlight(zone));
      inputChild.addEventListener("input", () => applyZoneVertexHighlight(zone));
      inputChild.addEventListener("blur", () => applyZoneVertexHighlight(null));
    }
  });

  // File Upload
  const fileInput = document.getElementById("image-upload-input");
  if (fileInput) {
    fileInput.addEventListener("change", (e) => {
      if (e.target.files && e.target.files[0]) {
        handleImageUpload(e.target.files[0]);
      }
    });
  }

  const dropZone = document.getElementById("drop-zone");
  if (dropZone && fileInput) {
    dropZone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropZone.style.borderColor = "var(--accent)";
    });
    dropZone.addEventListener("dragleave", () => {
      dropZone.style.borderColor = "var(--border)";
    });
    dropZone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropZone.style.borderColor = "var(--border)";
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleImageUpload(e.dataTransfer.files[0]);
      }
    });
  }

  const applySectionSliceState = (active) => {
    appState.sectionCutActive = Boolean(active);
    const sliceBtn = document.getElementById("toggle-slice");
    if (sliceBtn) sliceBtn.classList.toggle("active", appState.sectionCutActive);
    const sliceBar = document.getElementById("slice-plane-bar");
    if (sliceBar) sliceBar.classList.toggle("hidden", !appState.sectionCutActive);
    const planes = appState.sectionCutActive ? [sectionPlane] : [];
    if (ringMesh) ringMesh.material.clippingPlanes = planes;
    if (wireMesh) wireMesh.material.clippingPlanes = planes;
    if (gemstoneMesh) gemstoneMesh.material.clippingPlanes = planes;
    if (haloGemGroup) {
      haloGemGroup.children.forEach((m) => {
        if (m.material) m.material.clippingPlanes = planes;
      });
    }
  };

  // Viewport Camera Views
  const setViewActive = (btnId, sectionCut = false) => {
    ["view-iso", "view-top", "view-section", "view-front"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.classList.toggle("active", id === btnId);
    });
    applySectionSliceState(sectionCut);
  };

  const sliceBtn = document.getElementById("toggle-slice");
  const sliceSlider = document.getElementById("slice-plane-slider");
  const sliceVal = document.getElementById("slice-plane-val");
  const sliceCenter = document.getElementById("slice-plane-center");
  if (sliceBtn) {
    sliceBtn.addEventListener("click", () => {
      applySectionSliceState(!appState.sectionCutActive);
    });
  }
  if (sliceSlider) {
    sliceSlider.addEventListener("input", () => {
      const v = parseFloat(sliceSlider.value || "0");
      sectionPlane.constant = v;
      if (sliceVal) sliceVal.textContent = `${v.toFixed(1)} mm`;
    });
  }
  if (sliceCenter && sliceSlider) {
    sliceCenter.addEventListener("click", () => {
      sliceSlider.value = "0";
      sectionPlane.constant = 0;
      if (sliceVal) sliceVal.textContent = "0.0 mm";
    });
  }

  document.getElementById("view-iso").addEventListener("click", () => {
    setViewActive("view-iso", false);
    camera.position.set(28, 24, 32);
    controls.target.set(0, 1.5, 0);
    controls.update();
  });

  document.getElementById("view-top").addEventListener("click", () => {
    setViewActive("view-top", false);
    camera.position.set(0, 46, 0.01);
    controls.target.set(0, 4, 0);
    controls.update();
  });

  document.getElementById("view-section").addEventListener("click", () => {
    setViewActive("view-section", true);
    camera.position.set(0, 6, 44);
    controls.target.set(0, 2, 0);
    controls.update();
  });

  document.getElementById("view-front").addEventListener("click", () => {
    setViewActive("view-front", false);
    camera.position.set(0, 0, 44);
    controls.target.set(0, 0, 0);
    controls.update();
  });

  // Toggles
  document.getElementById("toggle-guidelines").addEventListener("click", (e) => {
    appState.showGuidelines = !appState.showGuidelines;
    e.currentTarget.classList.toggle("active", appState.showGuidelines);
    if (guidelineGroup) guidelineGroup.visible = appState.showGuidelines;
    document.getElementById("hud-size-guide").style.display = appState.showGuidelines ? "block" : "none";
  });

  const compareBtn = document.getElementById("btn-blueprint-compare");
  if (compareBtn) {
    compareBtn.addEventListener("click", () => {
      const modal = document.getElementById("image-lightbox-modal");
      const lbImg = document.getElementById("lightbox-img") || document.getElementById("lightbox-image");
      const lbTitle = document.getElementById("lightbox-title");
      if (lbImg && modal) {
        appState.lightboxZoom = 1.0;
        appState.lightboxPanX = 0.0;
        appState.lightboxPanY = 0.0;
        updateLightboxTransformUI();
        if (lbTitle) lbTitle.textContent = "🔍 6-Panel Blueprint vs. 3D CAD Z-Buffer Inspection Sheet (Rendering...)";
        modal.classList.remove("hidden");
        const url = withSidecarToken(`/api/render/blueprint-compare?t=${Date.now()}`);
        lbImg.onload = () => {
          if (lbTitle) lbTitle.textContent = "🔍 6-Panel Blueprint vs. 3D CAD Z-Buffer Inspection Sheet";
        };
        lbImg.src = url;
      }
    });
  }

  const heatmapBtn = document.getElementById("toggle-heatmap");
  if (heatmapBtn) {
    heatmapBtn.addEventListener("click", (e) => {
      appState.showHeatmap = !appState.showHeatmap;
      e.currentTarget.classList.toggle("active", appState.showHeatmap);
      if (ringMesh && ringMesh.geometry) {
        paintPatinaOrHeatmapColors(ringMesh.geometry);
        ringMesh.material.metalness = appState.showHeatmap ? 0.25 : 0.78;
        ringMesh.material.roughness = appState.showHeatmap ? 0.45 : 0.30;
      }
      applyZoneVertexHighlight(null);
    });
  }

  document.getElementById("toggle-wireframe").addEventListener("click", (e) => {
    appState.showWireframe = !appState.showWireframe;
    e.currentTarget.classList.toggle("active", appState.showWireframe);
    if (wireMesh) wireMesh.visible = appState.showWireframe;
  });

  document.getElementById("toggle-turntable").addEventListener("click", (e) => {
    appState.autoTurntable = !appState.autoTurntable;
    e.currentTarget.classList.toggle("active", appState.autoTurntable);
  });

  bindImageInspectorEvents();
  bindWorkbenchAndResizerEvents();
  bindRingTabEvents();
}

function renderRingFoldersBar(folders) {
  const folderEl = document.getElementById("ring-folders-list");
  if (!folderEl) return;
  if (Array.isArray(folders)) appState.ringFolders = folders;
  if (!appState.activeFolderFilter) appState.activeFolderFilter = "all";

  const allTabs = appState.ringTabs || [];
  const items = appState.ringFolders || [];
  folderEl.innerHTML = "";

  const makeFolderPill = (fid, icon, label, count, tooltip) => {
    const btn = document.createElement("button");
    btn.type = "button";
    const isAct = appState.activeFolderFilter === fid;
    btn.className = `ring-folder-pill folder-${fid}${isAct ? " active" : ""}`;
    btn.title = tooltip || label;
    btn.innerHTML = `<span class="folder-icon">${icon}</span><span class="folder-name">${label}</span><span class="folder-cnt">${count}</span>`;
    btn.addEventListener("click", () => {
      appState.activeFolderFilter = fid;
      renderRingFoldersBar(appState.ringFolders);
      renderRingTabsBar(appState.ringTabs, appState.activeTabId);
    });
    return btn;
  };

  folderEl.appendChild(
    makeFolderPill("all", "🗂", "All Rings", allTabs.length, "Show all rings across all database folders")
  );

  items.forEach((f) => {
    const cnt = allTabs.filter((t) => (t.folder_id || "custom_forge") === f.folder_id).length;
    if (cnt === 0 && f.folder_id !== "rithem_of_my_heart") return;
    const shortName =
      f.folder_id === "rithem_of_my_heart"
        ? "rithem_of_my_heart"
        : f.folder_id === "master_vault"
        ? "Master"
        : f.folder_id === "antigravity_decalog"
        ? "Decalog"
        : f.folder_id === "startrek_fleet"
        ? "Star Trek"
        : f.folder_id === "classical_myth"
        ? "Classical"
        : f.name;
    folderEl.appendChild(
      makeFolderPill(
        f.folder_id,
        f.icon || "📁",
        shortName,
        cnt,
        `${f.name} — ${f.description || ""} (${cnt} rings${f.poem_count ? `, ${f.poem_count} poems` : ""})`
      )
    );
  });
  renderTopRingDropdown();
}

function renderTopRingDropdown() {
  const ringSel = document.getElementById("top-ring-select");
  const folderSel = document.getElementById("top-folder-filter");
  const countBadge = document.getElementById("top-ring-count-badge");
  const allTabs = appState.ringTabs || [];
  const folders = appState.ringFolders || [];
  const filterFid = appState.activeFolderFilter || "all";

  if (folderSel && folders.length > 0) {
    folderSel.innerHTML = "";
    const allOpt = document.createElement("option");
    allOpt.value = "all";
    allOpt.textContent = `🗂 All Collections (${allTabs.length})`;
    folderSel.appendChild(allOpt);
    folders.forEach((f) => {
      const cnt = allTabs.filter((t) => (t.folder_id || "custom_forge") === f.folder_id).length;
      if (cnt === 0 && f.folder_id !== "rithem_of_my_heart") return;
      const opt = document.createElement("option");
      opt.value = f.folder_id;
      opt.textContent = `${f.icon || "📁"} ${f.name} (${cnt})`;
      folderSel.appendChild(opt);
    });
    folderSel.value = filterFid;
  }

  if (!ringSel) return;
  if (allTabs.length === 0) return;

  const filteredTabs =
    filterFid === "all"
      ? allTabs
      : allTabs.filter((t) => (t.folder_id || "custom_forge") === filterFid);
  const displayTabs = filteredTabs.length > 0 ? filteredTabs : allTabs;

  ringSel.innerHTML = "";

  const folderLabelMap = {
    master_vault: "◈ Dune Master Blueprint",
    antigravity_decalog: "✦ Antigravity Decalog Collection",
    startrek_fleet: "▲ Star Trek Inspired Collection",
    classical_myth: "🏛 Classical Mythology & Pre-1800 History",
    rithem_of_my_heart: "♥ Rhythm of My Heart (rithem_of_my_heart)",
    custom_forge: "🛠 Custom Ring Forge",
  };
  folders.forEach((f) => {
    if (f && f.folder_id && f.name) {
      folderLabelMap[f.folder_id] = `${f.icon || "📁"} ${f.name}`;
    }
  });

  if (filterFid === "all") {
    const groups = new Map();
    displayTabs.forEach((tab) => {
      const fid = tab.folder_id || "custom_forge";
      if (!groups.has(fid)) groups.set(fid, []);
      groups.get(fid).push(tab);
    });
    for (const [fid, groupTabs] of groups.entries()) {
      const og = document.createElement("optgroup");
      og.label = `${folderLabelMap[fid] || fid} (${groupTabs.length})`;
      groupTabs.forEach((tab, idx) => {
        const opt = document.createElement("option");
        opt.value = tab.tab_id;
        const icon = tab.icon || (tab.category === "master" ? "◈" : tab.category === "decalog" ? "✦" : "◎");
        opt.textContent = `${icon} ${tab.title} (US ${tab.us_size})`;
        if (tab.tab_id === appState.activeTabId) opt.selected = true;
        og.appendChild(opt);
      });
      ringSel.appendChild(og);
    }
  } else {
    displayTabs.forEach((tab) => {
      const opt = document.createElement("option");
      opt.value = tab.tab_id;
      const icon = tab.icon || (tab.category === "master" ? "◈" : tab.category === "decalog" ? "✦" : "◎");
      opt.textContent = `${icon} ${tab.title} (US ${tab.us_size})`;
      if (tab.tab_id === appState.activeTabId) opt.selected = true;
      ringSel.appendChild(opt);
    });
  }

  if (appState.activeTabId && displayTabs.some((t) => t.tab_id === appState.activeTabId)) {
    ringSel.value = appState.activeTabId;
  }

  if (countBadge) {
    const activeIdx = displayTabs.findIndex((t) => t.tab_id === appState.activeTabId);
    const pos = activeIdx >= 0 ? activeIdx + 1 : 1;
    countBadge.textContent = `${pos} / ${displayTabs.length}`;
  }
}

function renderRingTabsBar(tabs, activeTabId) {
  const listEl = document.getElementById("ring-tabs-list");
  if (Array.isArray(tabs)) appState.ringTabs = tabs;
  if (activeTabId) appState.activeTabId = activeTabId;
  renderTopRingDropdown();
  if (!listEl) return;

  const allItems = appState.ringTabs || [];
  const filterFid = appState.activeFolderFilter || "all";
  const items =
    filterFid === "all"
      ? allItems
      : allItems.filter((t) => (t.folder_id || "custom_forge") === filterFid);
  listEl.innerHTML = "";

  items.forEach((tab) => {
    const isAct = tab.tab_id === appState.activeTabId || Boolean(tab.is_active);
    const pill = document.createElement("div");
    pill.className = `ring-tab category-${tab.category || "custom"}${isAct ? " active" : ""}`;
    pill.setAttribute("role", "tab");
    pill.setAttribute("aria-selected", isAct ? "true" : "false");
    pill.dataset.tabId = tab.tab_id;
    pill.title = `${tab.title}${tab.subtitle ? " — " + tab.subtitle : ""} (US ${tab.us_size} • ${tab.history_steps || 1} step${(tab.history_steps || 1) === 1 ? "" : "s"})\nDouble-click to rename`;

    const iconSpan = document.createElement("span");
    iconSpan.className = "ring-tab-icon";
    iconSpan.textContent = tab.icon || (tab.category === "master" ? "◈" : tab.category === "decalog" ? "✦" : "◎");

    const titleSpan = document.createElement("span");
    titleSpan.className = "ring-tab-title";
    titleSpan.textContent = tab.title;

    const sizeSpan = document.createElement("span");
    sizeSpan.className = "ring-tab-size";
    sizeSpan.textContent = `US ${tab.us_size}`;

    pill.appendChild(iconSpan);
    pill.appendChild(titleSpan);
    pill.appendChild(sizeSpan);

    if (!tab.is_pinned && items.length > 1) {
      const closeBtn = document.createElement("button");
      closeBtn.type = "button";
      closeBtn.className = "ring-tab-close";
      closeBtn.textContent = "×";
      closeBtn.title = `Close & delete tab "${tab.title}"`;
      closeBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        deleteRingTab(tab.tab_id, tab.title);
      });
      pill.appendChild(closeBtn);
    }

    pill.addEventListener("click", () => {
      if (tab.tab_id !== appState.activeTabId) {
        selectRingTab(tab.tab_id);
      }
    });

    pill.addEventListener("dblclick", (ev) => {
      ev.stopPropagation();
      renameRingTab(tab.tab_id, tab.title);
    });

    listEl.appendChild(pill);
    if (isAct) {
      requestAnimationFrame(() => {
        try {
          pill.scrollIntoView({ behavior: "smooth", block: "nearest", inline: "nearest" });
        } catch (_) {}
      });
    }
  });
}

async function selectRingTab(tabId) {
  if (!tabId) return;
  setLoader(true, `Switching to Ring Tab "${tabId}"...`);
  try {
    const res = await sidecarFetch("/api/tabs/select", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tab_id: tabId }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed switching ring tab");

    appState.revision = data.revision;
    appState.activeTabId = data.active_tab_id;
    appState.ringTabs = data.ring_tabs || appState.ringTabs;
    appState.activeImage = data.active_image || appState.activeImage;
    appState.parameters = data.parameters || appState.parameters;

    renderRingTabsBar(appState.ringTabs, appState.activeTabId);
    syncUIWithBuild(data.last_build, null, data.ring_history);
    await loadRingMeshFromBuild(data.last_build);
    const activeObj = (appState.ringTabs || []).find((t) => t.tab_id === appState.activeTabId);
    showToast(`◈ Switched to ${activeObj ? activeObj.title : tabId}`);
  } catch (err) {
    console.error("selectRingTab error:", err);
    showToast(`⚠️ Tab switch error: ${err.message}`);
  } finally {
    setLoader(false);
  }
}

async function createNewRingTab(title, templateVal) {
  let generatorMode = "sandworm_lattice";
  let decalogSlug = null;
  if (templateVal && templateVal.startsWith("decalog:")) {
    decalogSlug = templateVal.replace("decalog:", "");
  } else if (templateVal && templateVal.startsWith("mode:")) {
    generatorMode = templateVal.replace("mode:", "");
  }

  const cleanTitle = (title || "").trim() || (decalogSlug ? `Decalog ${decalogSlug}` : "Custom Sculpted Ring");
  setLoader(true, `Creating & building new Ring Tab "${cleanTitle}"...`);
  try {
    const res = await sidecarFetch("/api/tabs/create", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: cleanTitle,
        subtitle: decalogSlug ? `Antigravity Decalog (${decalogSlug})` : "Custom 3D Ring Project",
        generator_mode: generatorMode,
        decalog_slug: decalogSlug,
        us_size: parseFloat((appState.parameters && appState.parameters.us_size) || 9.0),
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed creating new ring tab");

    appState.revision = data.revision;
    appState.activeTabId = data.active_tab_id;
    appState.ringTabs = data.ring_tabs || appState.ringTabs;
    appState.activeImage = data.active_image || appState.activeImage;
    appState.parameters = data.parameters || appState.parameters;

    renderRingTabsBar(appState.ringTabs, appState.activeTabId);
    syncUIWithBuild(data.last_build, null, data.ring_history);
    await loadRingMeshFromBuild(data.last_build);
    showToast(`✨ Created new Ring Tab "${cleanTitle}"`);
  } catch (err) {
    console.error("createNewRingTab error:", err);
    showToast(`⚠️ Create tab error: ${err.message}`);
  } finally {
    setLoader(false);
  }
}

async function duplicateCurrentRingTab() {
  const activeObj = (appState.ringTabs || []).find((t) => t.tab_id === appState.activeTabId);
  const defaultTitle = activeObj ? `${activeObj.title} (Copy)` : "Cloned Ring";
  setLoader(true, `Cloning "${activeObj ? activeObj.title : appState.activeTabId}"...`);
  try {
    const res = await sidecarFetch("/api/tabs/duplicate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        source_tab_id: appState.activeTabId,
        new_title: defaultTitle,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed duplicating ring tab");

    appState.revision = data.revision;
    appState.activeTabId = data.active_tab_id;
    appState.ringTabs = data.ring_tabs || appState.ringTabs;
    appState.parameters = data.parameters || appState.parameters;

    renderRingTabsBar(appState.ringTabs, appState.activeTabId);
    syncUIWithBuild(data.last_build, null, data.ring_history);
    await loadRingMeshFromBuild(data.last_build);
    showToast(`⧉ Cloned tab as "${defaultTitle}"`);
  } catch (err) {
    console.error("duplicateCurrentRingTab error:", err);
    showToast(`⚠️ Clone error: ${err.message}`);
  } finally {
    setLoader(false);
  }
}

async function renameRingTab(tabId, currentTitle) {
  const targetId = tabId || appState.activeTabId;
  const activeObj = (appState.ringTabs || []).find((t) => t.tab_id === targetId);
  const existingTitle = currentTitle || (activeObj ? activeObj.title : targetId);
  const nextTitle = window.prompt("Rename Ring Tab:", existingTitle);
  if (!nextTitle || !nextTitle.trim() || nextTitle.trim() === existingTitle) return;

  try {
    const res = await sidecarFetch("/api/tabs/rename", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        tab_id: targetId,
        title: nextTitle.trim(),
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed renaming ring tab");

    appState.ringTabs = data.ring_tabs || appState.ringTabs;
    renderRingTabsBar(appState.ringTabs, appState.activeTabId);
    const ringNameEl = document.getElementById("history-ring-name");
    if (ringNameEl && targetId === appState.activeTabId) {
      ringNameEl.textContent = nextTitle.trim();
    }
    showToast(`✎ Renamed tab to "${nextTitle.trim()}"`);
  } catch (err) {
    console.error("renameRingTab error:", err);
    showToast(`⚠️ Rename error: ${err.message}`);
  }
}

async function deleteRingTab(tabId, tabTitle) {
  if (!tabId) return;
  setLoader(true, `Closing tab "${tabTitle || tabId}"...`);
  try {
    const res = await sidecarFetch("/api/tabs/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tab_id: tabId }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Cannot delete ring tab");

    appState.revision = data.revision;
    appState.activeTabId = data.active_tab_id;
    appState.ringTabs = data.ring_tabs || appState.ringTabs;
    appState.activeImage = data.active_image || appState.activeImage;
    appState.parameters = data.parameters || appState.parameters;

    renderRingTabsBar(appState.ringTabs, appState.activeTabId);
    syncUIWithBuild(data.last_build, null, data.ring_history);
    await loadRingMeshFromBuild(data.last_build);
    showToast(`Closed Ring Tab "${tabTitle || tabId}"`);
  } catch (err) {
    console.error("deleteRingTab error:", err);
    showToast(`⚠️ ${err.message}`);
  } finally {
    setLoader(false);
  }
}

function bindRingTabEvents() {
  const newBtn = document.getElementById("btn-new-ring-tab");
  const cloneBtn = document.getElementById("btn-clone-ring-tab");
  const renameBtn = document.getElementById("btn-rename-ring-tab");
  const drawer = document.getElementById("new-ring-drawer");
  const titleInput = document.getElementById("new-ring-title-input");
  const tmplSelect = document.getElementById("new-ring-template-select");
  const confirmBtn = document.getElementById("btn-confirm-new-ring");
  const cancelBtn = document.getElementById("btn-cancel-new-ring");

  if (newBtn && drawer) {
    newBtn.addEventListener("click", () => {
      const isHidden = drawer.classList.contains("hidden");
      drawer.classList.toggle("hidden", !isHidden);
      if (isHidden && titleInput) {
        titleInput.value = "";
        titleInput.focus();
      }
    });
  }

  if (cancelBtn && drawer) {
    cancelBtn.addEventListener("click", () => {
      drawer.classList.add("hidden");
    });
  }

  if (confirmBtn && drawer) {
    const submitNewTab = () => {
      const title = titleInput ? titleInput.value : "";
      const tmpl = tmplSelect ? tmplSelect.value : "mode:sandworm_lattice";
      drawer.classList.add("hidden");
      createNewRingTab(title, tmpl);
    };
    confirmBtn.addEventListener("click", submitNewTab);
    if (titleInput) {
      titleInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
          e.preventDefault();
          submitNewTab();
        } else if (e.key === "Escape") {
          drawer.classList.add("hidden");
        }
      });
    }
  }

  if (cloneBtn) {
    cloneBtn.addEventListener("click", () => {
      duplicateCurrentRingTab();
    });
  }

  if (renameBtn) {
    renameBtn.addEventListener("click", () => {
      renameRingTab(appState.activeTabId);
    });
  }

  const topRingSelect = document.getElementById("top-ring-select");
  const topFolderFilter = document.getElementById("top-folder-filter");
  const prevRingBtn = document.getElementById("btn-prev-ring");
  const nextRingBtn = document.getElementById("btn-next-ring");

  if (topRingSelect) {
    topRingSelect.addEventListener("change", () => {
      const targetId = topRingSelect.value;
      if (targetId && targetId !== appState.activeTabId) {
        selectRingTab(targetId);
      }
    });
  }

  if (topFolderFilter) {
    topFolderFilter.addEventListener("change", () => {
      const fid = topFolderFilter.value || "all";
      appState.activeFolderFilter = fid;
      renderRingFoldersBar(appState.ringFolders);
      renderRingTabsBar(appState.ringTabs, appState.activeTabId);
      const allTabs = appState.ringTabs || [];
      const filtered =
        fid === "all" ? allTabs : allTabs.filter((t) => (t.folder_id || "custom_forge") === fid);
      if (filtered.length > 0 && !filtered.some((t) => t.tab_id === appState.activeTabId)) {
        selectRingTab(filtered[0].tab_id);
      }
    });
  }

  const stepRingSelection = (delta) => {
    const allTabs = appState.ringTabs || [];
    const fid = appState.activeFolderFilter || "all";
    const list =
      fid === "all" ? allTabs : allTabs.filter((t) => (t.folder_id || "custom_forge") === fid);
    const activeList = list.length > 0 ? list : allTabs;
    if (activeList.length <= 1) return;
    const curIdx = activeList.findIndex((t) => t.tab_id === appState.activeTabId);
    const nextIdx = (curIdx + delta + activeList.length) % activeList.length;
    const target = activeList[nextIdx];
    if (target && target.tab_id) {
      selectRingTab(target.tab_id);
    }
  };

  if (prevRingBtn) {
    prevRingBtn.addEventListener("click", () => stepRingSelection(-1));
  }
  if (nextRingBtn) {
    nextRingBtn.addEventListener("click", () => stepRingSelection(1));
  }
}

async function loadInitialState() {
  setLoader(true, "Loading Antigravity 3D Ring Studio Sidecar...");
  try {
    const res = await sidecarFetch("/api/state");
    const data = await res.json();

    appState.revision = data.revision;
    appState.frontendVersion = data.frontend_version || 1;
    appState.activeTabId = data.active_tab_id || "sandworm-master";
    appState.ringTabs = data.ring_tabs || [];
    appState.ringFolders = data.ring_folders || [];
    appState.activeImage = data.active_image || "IMG_4325.jpeg";
    appState.availableImages = data.available_images || [appState.activeImage];
    appState.parameters = data.parameters;
    appState.usRingSizes = data.us_ring_sizes;
    appState.materials = data.materials;

    populateSelects();
    renderRingFoldersBar(appState.ringFolders);
    renderRingTabsBar(appState.ringTabs, appState.activeTabId);
    syncUIWithBuild(data.last_build, data.chat_history, data.ring_history);
    await loadRingMeshFromBuild(data.last_build);
  } catch (err) {
    console.error("Failed loading initial state:", err);
    setLoader(false);
  }

  // Poll every 1.5s so CLI updates from the inline Antigravity Agent Chat hot-reload automatically
  setInterval(async () => {
    try {
      const r = await sidecarFetch("/api/state");
      const st = await r.json();
      if (st.frontend_version && appState.frontendVersion && st.frontend_version !== appState.frontendVersion) {
        window.location.reload();
        return;
      }
      if (
        (st.revision && st.revision !== appState.revision) ||
        (st.active_tab_id && st.active_tab_id !== appState.activeTabId) ||
        (!ringMesh && st.last_build)
      ) {
        const revChanged =
          (st.revision && st.revision !== appState.revision) ||
          (st.active_tab_id && st.active_tab_id !== appState.activeTabId);
        appState.revision = st.revision;
        appState.activeTabId = st.active_tab_id || appState.activeTabId;
        if (st.ring_tabs) appState.ringTabs = st.ring_tabs;
        if (st.ring_folders) appState.ringFolders = st.ring_folders;
        appState.activeImage = st.active_image || appState.activeImage;
        if (st.available_images) appState.availableImages = st.available_images;
        appState.parameters = st.parameters;
        if (st.materials) appState.materials = st.materials;
        renderRingFoldersBar(appState.ringFolders);
        renderRingTabsBar(appState.ringTabs, appState.activeTabId);
        syncUIWithBuild(st.last_build, st.chat_history, st.ring_history);
        await loadRingMeshFromBuild(st.last_build);
        if (revChanged) {
          showToast("🤖 Synced 3D update from Antigravity Agent");
        }
      }
    } catch (_) {
      // ignore transient network errors
    }
  }, 1500);
}

function bootStudio() {
  initThreeViewport();
  bindUIEvents();
  loadInitialState();
}

if (document.readyState === "loading") {
  window.addEventListener("DOMContentLoaded", bootStudio);
} else {
  bootStudio();
}
