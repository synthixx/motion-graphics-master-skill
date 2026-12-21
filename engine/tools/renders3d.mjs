// Synthixx 3D asset renderer — real WebGL (three.js), studio HDR env, transparent PNG.
// node tools/renders3d.mjs <outDir> [size]
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const OUT = path.resolve(process.argv[2] || "D:/Desktop/synthixx-asset-pack/vol2_objects");
const SIZE = +(process.argv[3] || 2560);
const NM = path.resolve("node_modules/three");
fs.mkdirSync(OUT, { recursive: true });

const PAGE = `<!doctype html><html><head><meta charset="utf-8">
<style>html,body{margin:0;background:transparent;overflow:hidden}canvas{display:block}</style>
<script type="importmap">{"imports":{"three":"/three.module.js","three/":"/jsm/"}}</script>
</head><body>
<script type="module">
import * as THREE from 'three';
import { FontLoader } from '/jsm/loaders/FontLoader.js';
import { TextGeometry } from '/jsm/geometries/TextGeometry.js';

const SIZE = ${SIZE};
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(SIZE, SIZE);
renderer.setClearAlpha(0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

/* ---------- studio environment: canvas equirect with softboxes ---------- */
function envTexture() {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 1024;
  const x = c.getContext('2d');
  const g = x.createLinearGradient(0, 0, 0, 1024);
  g.addColorStop(0.00, '#eef3fa');
  g.addColorStop(0.28, '#9fb0c6');
  g.addColorStop(0.52, '#3a4553');
  g.addColorStop(0.72, '#151a21');
  g.addColorStop(1.00, '#05070a');
  x.fillStyle = g; x.fillRect(0, 0, 2048, 1024);
  const soft = (cx, cy, rx, ry, col, a) => {
    const rg = x.createRadialGradient(cx, cy, 0, cx, cy, Math.max(rx, ry));
    rg.addColorStop(0, col); rg.addColorStop(1, 'rgba(0,0,0,0)');
    x.globalAlpha = a; x.fillStyle = rg;
    x.save(); x.translate(cx, cy); x.scale(1, ry / Math.max(rx, ry)); x.translate(-cx, -cy);
    x.beginPath(); x.arc(cx, cy, Math.max(rx, ry), 0, Math.PI * 2); x.fill(); x.restore();
    x.globalAlpha = 1;
  };
  soft(420, 190, 380, 210, '#ffffff', 1.0);      // key softbox
  soft(1500, 300, 300, 170, '#cfe4ff', 0.85);    // cool fill
  soft(1000, 820, 520, 150, '#ff7a2b', 0.75);    // warm rim / floor bounce
  soft(1780, 760, 240, 200, '#ffb066', 0.45);
  soft(120, 700, 260, 260, '#2f6bff', 0.35);
  const t = new THREE.CanvasTexture(c);
  t.mapping = THREE.EquirectangularReflectionMapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader();
const envRT = pmrem.fromEquirectangular(envTexture());

const scene = new THREE.Scene();
scene.environment = envRT.texture;

const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 200);
camera.position.set(0, 0.15, 6.6);
camera.lookAt(0, 0, 0);

const lights = new THREE.Group();
const dl = (c, i, p) => { const l = new THREE.DirectionalLight(c, i); l.position.set(...p); lights.add(l); return l; };
dl(0xffffff, 2.2, [3.4, 4.2, 4.6]);
dl(0x9fc6ff, 0.9, [-4.4, 1.4, 2.4]);
dl(0xff7a3c, 2.6, [0.6, -2.6, -3.8]);
scene.add(lights);

const mat = (o) => new THREE.MeshPhysicalMaterial(Object.assign({
  metalness: 1, roughness: 0.10, envMapIntensity: 2.2, color: 0xffffff
}, o));

const shapes = {
  knot: () => new THREE.TorusKnotGeometry(0.92, 0.30, 420, 64, 2, 3),
  hex: () => {
    const s = new THREE.Shape();
    for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2 + Math.PI / 6; const px = Math.cos(a) * 0.95, py = Math.sin(a) * 0.95; i ? s.lineTo(px, py) : s.moveTo(px, py); }
    s.closePath();
    const hole = new THREE.Path();
    for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2 + Math.PI / 6; const px = Math.cos(a) * 0.42, py = Math.sin(a) * 0.42; i ? hole.lineTo(px, py) : hole.moveTo(px, py); }
    hole.closePath(); s.holes.push(hole);
    return new THREE.ExtrudeGeometry(s, { depth: 0.30, bevelEnabled: true, bevelThickness: 0.09, bevelSize: 0.09, bevelSegments: 8, curveSegments: 24 });
  },
  ico: () => new THREE.IcosahedronGeometry(1.25, 0),
  globe: () => new THREE.SphereGeometry(1.15, 160, 160),
  obelisk: () => new THREE.CylinderGeometry(0.55, 0.78, 2.5, 6, 1),
  orb: () => new THREE.SphereGeometry(1.22, 160, 160),
  torus: () => new THREE.TorusGeometry(1.02, 0.36, 128, 260),
  capsule: () => new THREE.CapsuleGeometry(0.55, 1.35, 32, 96),
};

const VARIANTS = {
  chrome_knot: { geo: 'knot', mat: mat({ color: 0xf4f8ff, roughness: 0.045, envMapIntensity: 2.8 }), rot: [0.55, 0.75, 0.2] },
  gold_hex_emblem: { geo: 'hex', mat: mat({ color: 0xe8b25a, roughness: 0.16, envMapIntensity: 2.6 }), rot: [0.42, 0.55, 0.12] },
  steel_obelisk: { geo: 'obelisk', mat: mat({ color: 0xdfe7f2, roughness: 0.28, envMapIntensity: 2.2 }), rot: [0.10, 0.5, 0.04] },
  glass_ico: { geo: 'ico', mat: mat({ color: 0xd6ecff, metalness: 0.0, roughness: 0.02, envMapIntensity: 3.4, transparent: true, opacity: 0.55, clearcoat: 1, clearcoatRoughness: 0.02 }), rot: [0.4, 0.9, 0.2] },
  ember_orb: { geo: 'orb', mat: mat({ color: 0x232830, roughness: 0.14, envMapIntensity: 1.6, clearcoat: 1, emissive: 0x2a0b00, emissiveIntensity: 0.5 }), rot: [0, 0, 0] },
  chrome_torus: { geo: 'torus', mat: mat({ color: 0xf0f6ff, roughness: 0.035, envMapIntensity: 3.0 }), rot: [1.15, 0.3, 0.4] },
  black_capsule: { geo: 'capsule', mat: mat({ color: 0x0f1218, roughness: 0.07, envMapIntensity: 2.0, clearcoat: 1 }), rot: [0.15, 0.4, 0.1] },
};

function buildGlobe() {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(shapes.globe(), mat({ color: 0x121a26, roughness: 0.10, envMapIntensity: 2.4, clearcoat: 1, clearcoatRoughness: 0.04 })));
  g.add(new THREE.Mesh(new THREE.SphereGeometry(1.155, 64, 44), new THREE.MeshBasicMaterial({ color: 0x4de1ff, wireframe: true, transparent: true, opacity: 0.14 })));
  const ringMat = mat({ color: 0xe6eefa, roughness: 0.08, envMapIntensity: 2.6 });
  [[1.95, 0.011, [1.35, 0.2, 0.1]], [2.3, 0.009, [1.9, -0.4, 0.6]], [2.62, 0.007, [1.1, 1.2, 0.3]]].forEach(([r, t, rot]) => {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(r, t, 8, 260), ringMat);
    ring.rotation.set(...rot); g.add(ring);
  });
  g.rotation.set(0.16, 0.5, 0.10);
  return g;
}

let FONT = null;
new FontLoader().load('/fonts/helvetiker_bold.typeface.json', f => { FONT = f; window.__fontReady = true; }, undefined, e => { console.error('font fail'); window.__fontReady = 'err'; });

function textMesh(str, size, depth) {
  const geo = new TextGeometry(str, { font: FONT, size, height: depth, curveSegments: 14, bevelEnabled: true, bevelThickness: 0.045, bevelSize: 0.035, bevelSegments: 6 });
  geo.computeBoundingBox();
  const bb = geo.boundingBox;
  geo.translate(-(bb.max.x + bb.min.x) / 2, -(bb.max.y + bb.min.y) / 2, -depth / 2);
  return geo;
}

window.renderAsset = (name) => {
  while (scene.children.length) scene.remove(scene.children[0]);
  scene.add(lights);
  camera.position.set(0, 0.15, 6.6); camera.lookAt(0, 0, 0); camera.fov = 32; camera.updateProjectionMatrix();

  if (name === 'chrome_globe') { scene.add(buildGlobe()); }
  else if (name === 'text_synthixx') {
    const m = new THREE.Mesh(textMesh('SYNTHIXX', 0.72, 0.26), mat({ color: 0xf2f7ff, roughness: 0.05, envMapIntensity: 2.9 }));
    m.rotation.set(-0.10, 0.28, 0);
    scene.add(m); camera.position.set(0, 0.1, 8.4);
  } else if (name === 'text_gold') {
    const m = new THREE.Mesh(textMesh('ATLAS', 1.0, 0.30), mat({ color: 0xe8b25a, roughness: 0.14, envMapIntensity: 2.7 }));
    m.rotation.set(-0.10, 0.26, 0);
    scene.add(m); camera.position.set(0, 0.1, 7.2);
  } else if (name === 'chrome_sphere_grid') {
    const s = new THREE.Mesh(shapes.orb(), mat({ color: 0xf4f8ff, roughness: 0.04, envMapIntensity: 3.0 }));
    scene.add(s);
    const g2 = new THREE.Mesh(new THREE.SphereGeometry(1.235, 40, 28), new THREE.MeshBasicMaterial({ color: 0xff7a3c, wireframe: true, transparent: true, opacity: 0.18 }));
    scene.add(g2);
  } else {
    const v = VARIANTS[name];
    const m = new THREE.Mesh(shapes[v.geo](), v.mat);
    m.rotation.set(...v.rot);
    scene.add(m);
  }
  renderer.render(scene, camera);
  return renderer.domElement.toDataURL('image/png');
};
window.__ready = true;
</script></body></html>`;

const MIME = { ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json" };
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split("?")[0]);
  if (u === "/") { res.writeHead(200, { "content-type": "text/html" }); return res.end(PAGE); }
  let file;
  if (u === "/three.module.js") file = path.join(NM, "build/three.module.js");
  else if (u.startsWith("/fonts/")) file = path.join(NM, "examples/fonts", u.replace("/fonts/", ""));
  else file = path.join(NM, "examples/jsm", u.replace(/^\/jsm\//, ""));
  if (!fs.existsSync(file)) { res.writeHead(404); return res.end("nf"); }
  res.writeHead(200, { "content-type": MIME[path.extname(file)] || "application/octet-stream" });
  fs.createReadStream(file).pipe(res);
});
await new Promise(r => server.listen(0, "127.0.0.1", r));
const port = server.address().port;

const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader", "--use-angle=swiftshader"] });
const page = await browser.newPage({ viewport: { width: 900, height: 900 } });
page.on("pageerror", e => console.error("PAGEERROR:", e.message));
page.on("console", m => { if (m.type() === "error") console.error("CONSOLE:", m.text()); });
await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: "load" });
await page.waitForFunction("window.__ready === true", null, { timeout: 60000 });
await page.waitForFunction("window.__fontReady === true", null, { timeout: 60000 });

const names = ["chrome_knot", "gold_hex_emblem", "steel_obelisk", "glass_ico", "ember_orb", "chrome_torus", "black_capsule", "chrome_globe", "chrome_sphere_grid", "text_synthixx", "text_gold"];
let n = 0;
for (const name of names) {
  const dataUrl = await page.evaluate(nm => window.renderAsset(nm), name);
  const buf = Buffer.from(dataUrl.split(",")[1], "base64");
  const f = path.join(OUT, `${String(++n).padStart(2, "0")}_${name}.png`);
  fs.writeFileSync(f, buf);
  console.log(`ok  ${path.basename(f)}  ${Math.round(buf.length / 1024)} KB`);
}
await browser.close();
server.close();
console.log(`\n${n} renders -> ${OUT}`);
