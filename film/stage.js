// stage.js: a small photo studio for a film: thick rounded slabs that carry real interface (ui.js), one softbox, one sun, a pale ground.
//   const S = await stage({ w: 1080, h: 1920, ground: '#DCE4EE' }), card = S.slab({ w: 1.6, h: .9, d: .14, r: .12, ui: u }); S.scene.add(card);
//   S.pose = (t) => { card.position.y = track(…)(t); return { eye: [0, 1, 4], look: [0, .4, 0], fov: 30, focus: [0, .4, 0], lens: .02 }; };
//   export default { live: true, prepare: (t, q) => S.prepare(t, q), draw(g, t) { S.draw(g); /* words on top */ }, … }
// Every frame is the average of many samples; the sun, the sky, the lens and the pixel move a little for each: soft shadows, depth of field
// and clean edges come from that, not from tricks. The moves are seeded, so a frame is always the same. Units: 1 = about 10 cm; y is up.
import * as THREE from './node_modules/three/build/three.module.js';                     // start.py doctor --fix installs it
import { hash, TAU } from './film.js';
export { THREE };
export const DRAFT = 4, FINAL = 64;

/** n points that fill the unit square evenly, in an order of their own for every `seed`, so light and lens do not move together */
export const spread = (n, seed) => { const p = Array.from({ length: n }, (_, i) => [(.5 + i * .7548776662) % 1, (.5 + i * .5698402910) % 1]); for (let i = n - 1; i > 0; i--) { const j = Math.floor(hash(seed * 1009 + i) * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } return p; };
const sets = new Map(), points = (n) => { if (!sets.has(n)) sets.set(n, [1, 2, 3, 4].map((s) => spread(n, s))); return sets.get(n); };
const onDisc = ([u, v]) => [Math.sqrt(u) * Math.cos(TAU * v), Math.sqrt(u) * Math.sin(TAU * v)];

/** a slab with round corners and a round edge, exact normals, the front facing +z, uv 0-1 over its whole front */
export function slabGeometry(w, h, d, r = .1, edge = .03, n = 14, m = 7) {
  edge = Math.min(edge, d / 2 - 1e-4, r); const ring = [], P = [], N = [], U = [], I = [], L = 4 * (n + 1);
  for (const [cx, cy, a] of [[w / 2 - r, h / 2 - r, 0], [r - w / 2, h / 2 - r, 1], [r - w / 2, r - h / 2, 2], [w / 2 - r, r - h / 2, 3]]) for (let i = 0; i <= n; i++) { const q = (a + i / n) * Math.PI / 2; ring.push([cx, cy, Math.cos(q), Math.sin(q)]); }
  const put = (cx, cy, nx, ny, k, z, c, s) => { const x = cx + nx * k, y = cy + ny * k; P.push(x, y, z); N.push(nx * c, ny * c, s); U.push(x / w + .5, y / h + .5); };
  const cap = (s) => { const o = P.length / 3; put(0, 0, 0, 0, 0, s * d / 2, 0, s); for (const [x, y, a, b] of ring) put(x, y, a, b, r - edge, s * d / 2, 0, s); for (let i = 0; i < L; i++) { const a = o + 1 + i, b = o + 1 + (i + 1) % L; s > 0 ? I.push(o, a, b) : I.push(o, b, a); } };
  cap(1); const front = I.length; cap(-1); const o = P.length / 3, rows = [];
  for (const s of [1, -1]) for (let j = 0; j <= m; j++) { const a = (s > 0 ? 1 - j / m : j / m) * Math.PI / 2; rows.push([r - edge + edge * Math.cos(a), s * (d / 2 - edge + edge * Math.sin(a)), Math.cos(a), s * Math.sin(a)]); }
  for (const [k, z, c, s] of rows) for (const [x, y, a, b] of ring) put(x, y, a, b, k, z, c, s);
  for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < L; i++) { const a = o + j * L + i, b = o + j * L + (i + 1) % L; I.push(a, a + L, b, b, a + L, b + L); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
  g.addGroup(0, front, 0); g.addGroup(front, I.length - front, 1); return g;
}

/** sun: where it stands; soft: how wide its softbox is; centre + reach: the ball everything that throws a shadow fits in */
export async function stage({ w, h, ground = '#E6E8EA', sun = [-.45, .78, .5], soft = .16, centre = [0, 0, 0], reach = 4 }) {
  const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.autoClear = true; R.setClearColor(ground);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, w / h, .05, 200), C = new THREE.Vector3(...centre), uis = new Map();
  /* the sun and the sky each light an upward face with a fixed share, in every sample: the ground keeps its colour where no shadow falls */
  const SUN = .6, SKY = .28, lamp = () => { const l = new THREE.DirectionalLight(0xffffff, 1), s = l.shadow; s.mapSize.set(2048, 2048); s.radius = 2; s.bias = -.0004; s.normalBias = .012; Object.assign(s.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: .1, far: reach * 6 }); l.castShadow = true; l.target.position.copy(C); scene.add(l, l.target); return l; };
  const key = lamp(), sky = lamp(), aim = (l, x, y, z, share) => { const n = Math.hypot(x, y, z); l.position.set(x, y, z).multiplyScalar(reach * 3 / n).add(C); l.intensity = Math.PI * share * n / y; };
  const s0 = new THREE.Vector3(...sun).normalize(), sx = new THREE.Vector3(0, 0, 1).cross(s0).normalize(), sy = s0.clone().cross(sx);
  /* what the ceramic mirrors besides the sun (which is the softbox): a pale room and a narrow strip of light on the other side */
  const room = new THREE.Scene(), pane = (c, k, pw, ph, at) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); p.position.set(...at); p.lookAt(0, 0, 0); room.add(p); };
  room.background = new THREE.Color(ground).multiplyScalar(.5); pane('#FFFFFF', 3, .7, 7, [6, 2, 2.5]); const pm = new THREE.PMREMGenerator(R), none = new THREE.Scene(); none.background = new THREE.Color(0); scene.environment = pm.fromScene(room, .015).texture; scene.environmentIntensity = .42;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshLambertMaterial({ color: new THREE.Color(ground).multiplyScalar(1 / (SUN + SKY)), envMap: pm.fromScene(none).texture })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  /* the average: samples add up in floats, then one pass makes the picture */
  const float = R.extensions.has('EXT_float_blend') && R.extensions.has('EXT_color_buffer_float') ? THREE.FloatType : THREE.HalfFloatType, one = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }), sum = new THREE.WebGLRenderTarget(4, 4, { type: float, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  const flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), pass = (frag, more) => { const m = new THREE.ShaderMaterial({ uniforms: { map: { value: null }, k: { value: 1 } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `uniform sampler2D map; uniform float k; varying vec2 v; ${frag}`, depthTest: false, depthWrite: false, ...more }), s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m)); return (tex, k, to) => { m.uniforms.map.value = tex; m.uniforms.k.value = k; R.setRenderTarget(to); R.render(s, flat); }; };
  const plus = pass('void main(){ gl_FragColor=vec4(min(texture2D(map,v).rgb,vec3(6.)),1.); }', { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
  /* highlights roll off above .8 instead of clipping; the light is a touch stronger in the corner it comes from */
  const print = pass('vec3 enc(vec3 c){ return mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c)); } void main(){ vec3 c=texture2D(map,v).rgb*k; c*=1.+.05*(v.y-v.x); c=mix(c,.8+.2*(1.-exp(-(c-.8)/.2)),step(.8,c)); gl_FragColor=vec4(enc(c),1.); }');

  const S = { THREE, scene, camera: cam, canvas: R.domElement, pose: null,
    /** ceramic by default. ui: an interface from ui() on the front, `lit` = how much of it shines by itself, like a screen; `more` goes to the material */
    slab({ w, h, d = .14, r = .1, edge = .03, color = '#FBFCFE', rough = .34, coat = .55, ui, lit = .3, more } = {}) {
      const body = new THREE.MeshPhysicalMaterial({ color, roughness: rough, clearcoat: coat, clearcoatRoughness: .12, ...more }); let face = body;
      if (ui) { const map = new THREE.CanvasTexture(ui.canvas); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = R.capabilities.getMaxAnisotropy(); face = body.clone(); Object.assign(face, { roughness: .7, clearcoat: 0, specularIntensity: .4 }); face.color.set('#FFFFFF').multiplyScalar(1 - lit * .5); face.map = face.emissiveMap = map; face.emissive.set('#FFFFFF').multiplyScalar(lit); uis.set(map, [ui, ui.version]); }
      const m = new THREE.Mesh(slabGeometry(w, h, d, r, edge), [face, body]); m.castShadow = m.receiveShadow = true; return m; },
    /** samples `from` … `from + count` of a set of `of`, at time t and at k times the film's size */
    async prepare(t, { k = 1, from = 0, count = DRAFT, of = count } = {}) {
      const W = Math.round(w * k / 2) * 2, H = Math.round(h * k / 2) * 2;
      await Promise.all([...uis.values()].map(([u]) => u.prepare(t))); for (const [map, s] of uis) if (s[1] !== s[0].version || !map.version) { s[1] = s[0].version; map.needsUpdate = true; }
      const { eye, look = [0, 0, 0], fov = 30, focus = look, lens = 0 } = S.pose(t);                       // after the wait: from here to the end nothing can come between
      if (one.width !== W || one.height !== H) { R.setSize(W, H, false); one.setSize(W, H); sum.setSize(W, H); }
      cam.fov = fov; const E = new THREE.Vector3(...eye), F = new THREE.Vector3(...focus), [pix, len, su, sk] = points(of); R.setRenderTarget(sum); R.setClearColor(0, 0); R.clear(); R.setClearColor(ground, 1);
      for (let i = from; i < from + count; i++) {
        const [dx, dy] = onDisc(len[i]).map((x) => x * lens), [a, b] = onDisc(su[i]).map((x) => x * soft), [p, q] = onDisc(sk[i]).map((x) => x * .94);
        cam.position.copy(E); cam.lookAt(...look); cam.updateMatrixWorld(); const X = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), Y = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1), Z = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 2), far = Math.abs(F.clone().sub(E).dot(Z));
        cam.setViewOffset(W, H, pix[i][0] - .5, pix[i][1] - .5, W, H); cam.position.addScaledVector(X, dx).addScaledVector(Y, dy); const e = cam.projectionMatrix.elements; e[8] -= e[0] * dx / far; e[9] -= e[5] * dy / far; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();   // a real lens: what is at the focus distance does not move
        const v = s0.clone().addScaledVector(sx, a).addScaledVector(sy, b); aim(key, v.x, v.y, v.z, SUN); aim(sky, p, Math.sqrt(1 - p * p - q * q), q, SKY);
        R.setRenderTarget(one); R.render(scene, cam); R.autoClear = false; plus(one.texture, 1, sum); R.autoClear = true;
      }
      print(sum.texture, 1 / count, null); },
    /** the finished picture over the whole frame of a film */
    draw(g) { g.imageSmoothingQuality = 'high'; g.drawImage(R.domElement, 0, 0, w, h); } };
  return S;
}
